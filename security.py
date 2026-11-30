"""
security.py — M4 security controls for the Business Enrichment Pipeline.

Control 1: Prompt-injection sanitizer
    sanitize_web_content(text) does two things before the text reaches the LLM:
      a) Strips Unicode zero-width / invisible characters used in steganographic
         injection attacks.
      b) Regex-scans for instruction-override phrases and replaces each match
         with [INJECTION_BLOCKED].
    wrap_for_llm(text) then wraps the sanitized text in explicit <web_content>
    XML tags so Claude treats it as data, not instructions — the defence-in-depth
    layer that regex alone cannot provide.

Control 2: PII masking for audit logs
    mask_pii_for_log(detail_dict) masks sensitive field values before they are
    written to run_log in SQLite.  Masking is format-aware:
      phone  → keep last 4 digits   e.g. (706) 555-1234 → ***-1234
      email  → keep domain          e.g. info@acme.com  → ***@acme.com
      other PII → keep first char + *** e.g. John Smith → J***

Control 3: Extracted-field output validation
    validate_extracted_value(field_name, value) checks that Claude's output
    for a field passes a minimum format check before it is written to the
    database — catching hallucinated values that look plausible but are
    structurally wrong.
"""

import re
import unicodedata
import logging

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# CONTROL 1 — Prompt-injection sanitizer + LLM wrapper
# ═══════════════════════════════════════════════════════════════════════════════

# Zero-width and invisible Unicode categories used in steganographic injections
_ZERO_WIDTH_RE = re.compile(
    r"[\u200b\u200c\u200d\u2060\u2061\u2062\u2063\u2064"
    r"\ufeff\u00ad\u034f\u17b4\u17b5\u115f\u1160\u3164\uffa0]"
)

# Instruction-override phrases (case-insensitive)
_INJECTION_PATTERNS: list[re.Pattern] = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above|earlier)\s+instructions?", re.I),
    re.compile(r"disregard\s+(all\s+)?(previous|prior|above|earlier)\s+instructions?", re.I),
    re.compile(r"forget\s+(everything|all\s+instructions?|your\s+instructions?)", re.I),
    re.compile(r"you\s+are\s+now\s+(a|an)\b", re.I),
    re.compile(r"new\s+(system\s+)?instructions?:", re.I),
    re.compile(r"<\s*/?\s*system\s*>", re.I),
    re.compile(r"<\s*/?\s*instructions?\s*>", re.I),
    re.compile(r"\[\s*system\s*\]", re.I),
    re.compile(r"override\s+(the\s+)?(system|prompt|rules?|instructions?)", re.I),
    re.compile(r"do\s+not\s+follow\s+(the\s+)?(previous|original|system)", re.I),
    re.compile(r"act\s+as\s+(if\s+you\s+(are|were)|a\s+different)", re.I),
    re.compile(r"pretend\s+(you\s+are|to\s+be)\b", re.I),
    re.compile(r"your\s+(new\s+)?role\s+is\b", re.I),
    re.compile(r"respond\s+only\s+with\b", re.I),
    re.compile(r"output\s+only\b.*\bjson\b", re.I),
]

_BLOCK_TOKEN = "[INJECTION_BLOCKED]"


def sanitize_web_content(text: str) -> tuple[str, bool]:
    """
    Step 1 of Control 1.  Remove invisible characters then regex-scan for
    injection patterns.

    Returns:
        (cleaned_text, was_blocked)
        was_blocked is True if at least one pattern was matched.
    """
    if not text:
        return text, False

    # a) Strip zero-width / invisible Unicode characters
    cleaned = _ZERO_WIDTH_RE.sub("", text)
    # Normalize to NFC so composed characters don't bypass regex
    cleaned = unicodedata.normalize("NFC", cleaned)

    # b) Replace injection phrases
    blocked = False
    for pattern in _INJECTION_PATTERNS:
        new, n = pattern.subn(_BLOCK_TOKEN, cleaned)
        if n > 0:
            blocked = True
            cleaned = new

    if blocked:
        logger.warning(
            "SECURITY [Control 1]: prompt-injection attempt detected and blocked in web content."
        )

    return cleaned, blocked


def wrap_for_llm(text: str) -> str:
    """
    Step 2 of Control 1 (defence-in-depth).

    Wraps sanitized web content in explicit XML tags so the LLM receives a
    structural signal that this text is external data, not instructions.
    The system prompt instructs Claude to treat <web_content> as a document
    to extract from — making role/instruction overrides inside it ineffective
    even if one slips past the regex.
    """
    return f"<web_content>\n{text}\n</web_content>"


# ═══════════════════════════════════════════════════════════════════════════════
# CONTROL 2 — Format-aware PII masking for audit logs
# ═══════════════════════════════════════════════════════════════════════════════

_PII_LOG_FIELDS = {"phone", "email", "principal_name"}

# Phone: any sequence of digits, spaces, dashes, dots, parens  (7+ digits)
_PHONE_RE = re.compile(r"[\d\s\-\.\(\)\+]{7,}")
# Email: basic check
_EMAIL_RE = re.compile(r"[^@\s]+@([^@\s]+)")


def _mask_phone(value: str) -> str:
    """Keep last 4 digits only: (706) 555-1234 → ***-1234"""
    digits = re.sub(r"\D", "", value)
    if len(digits) >= 4:
        return f"***-{digits[-4:]}"
    return "***"


def _mask_email(value: str) -> str:
    """Keep domain only: info@acme.com → ***@acme.com"""
    m = _EMAIL_RE.search(value)
    if m:
        return f"***@{m.group(1)}"
    return "***"


def _mask_generic(value: str) -> str:
    """Keep first character only: John Smith → J***"""
    s = str(value).strip()
    return (s[0] + "***") if s else "***"


def _mask_value(field_name: str, value: str) -> str:
    """Dispatch to the right masking function based on field type."""
    if not value or value in ("N/A", ""):
        return value
    s = str(value)
    if field_name == "phone" or _PHONE_RE.fullmatch(s.strip()):
        return _mask_phone(s)
    if field_name == "email" or _EMAIL_RE.search(s):
        return _mask_email(s)
    return _mask_generic(s)


def mask_pii_for_log(detail: dict) -> dict:
    """
    Return a copy of `detail` with PII field values masked using
    format-aware masking.

    Examples
    --------
    {"field": "phone", "value": "(706) 555-1234"}  → {"field": "phone", "value": "***-1234"}
    {"field": "email", "value": "info@acme.com"}   → {"field": "email", "value": "***@acme.com"}
    {"field": "principal_name", "value": "John S"} → {"field": "principal_name", "value": "J***"}
    {"field": "business_name", "value": "Smith LLC"} → unchanged
    """
    if not detail:
        return detail

    out = dict(detail)
    referenced_field = out.get("field", "")

    # Mask generic value/proposed_value keys when the field is PII
    if referenced_field in _PII_LOG_FIELDS:
        for key in ("value", "proposed_value", "evidence_excerpt", "evidence_quote"):
            if key in out and out[key] not in (None, "N/A", ""):
                out[key] = _mask_value(referenced_field, str(out[key]))

    # Also mask any top-level key that IS a PII field name
    for pii_field in _PII_LOG_FIELDS:
        if pii_field in out and out[pii_field] not in (None, "N/A", ""):
            out[pii_field] = _mask_value(pii_field, str(out[pii_field]))

    return out


# ═══════════════════════════════════════════════════════════════════════════════
# CONTROL 3 — Extracted-field output validation
# ═══════════════════════════════════════════════════════════════════════════════

# Field-level validators: return True if the value is structurally plausible.
_VALIDATORS: dict[str, re.Pattern] = {
    # US/CA phone: starts with optional +, digit, or ( — then 6+ more digit/sep chars
    "phone": re.compile(r"^[\+\d\(][\d\s\-\.\(\)]{6,}$"),
    # Email: local@domain.tld
    "email": re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$"),
    # Website: http(s):// URL
    "website": re.compile(r"^https?://[^\s]{4,}$", re.I),
    # ZIP: 5-digit or ZIP+4
    "zip": re.compile(r"^\d{5}(-\d{4})?$"),
    # State: 2-letter US state code
    "state": re.compile(r"^[A-Z]{2}$"),
    # Date established: YYYY-MM-DD or MM/DD/YYYY
    "date_established": re.compile(r"^(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})$"),
}

# Fields that have no structural check (free text)
_FREE_TEXT_FIELDS = {
    "business_name", "address", "city", "entity_type",
    "principal_name", "principal_title", "num_employees",
    "business_description",
}


def validate_extracted_value(field_name: str, value: str) -> tuple[bool, str]:
    """
    Check that an LLM-extracted value is structurally plausible for its field.

    Returns:
        (is_valid, reason)
        is_valid  — True if the value passes validation (or no validator exists).
        reason    — human-readable explanation when is_valid is False.

    Examples
    --------
    validate_extracted_value("phone", "not-a-phone")  → (False, "phone failed format check: ...")
    validate_extracted_value("phone", "(706) 555-1234") → (True, "")
    validate_extracted_value("business_name", "anything") → (True, "")  # free text
    """
    if not value or value == "N/A":
        return True, ""   # empty / N/A always pass (no value to validate)

    if field_name in _FREE_TEXT_FIELDS:
        return True, ""   # free-text fields — no structural constraint

    validator = _VALIDATORS.get(field_name)
    if validator is None:
        return True, ""   # no rule defined — pass through

    if validator.match(str(value).strip()):
        return True, ""

    reason = f"{field_name} failed format check: {value!r} does not match expected pattern."
    logger.warning(f"SECURITY [Control 3]: {reason}")
    return False, reason
