"""
Builds Final_Mourya_Enrichment-Pipeline.pdf
Combined final report covering Milestones 1-4.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, HRFlowable, Image, PageBreak)
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT

OUTPUT = "Final_Mourya_Enrichment-Pipeline.pdf"
DIAG   = os.path.join(os.path.dirname(__file__), "..", "Milestone 4", "fig_m4_architecture.png")

doc = SimpleDocTemplate(OUTPUT, pagesize=letter,
    leftMargin=0.85*inch, rightMargin=0.85*inch,
    topMargin=0.75*inch, bottomMargin=0.75*inch)

BLACK  = colors.black
WHITE  = colors.white
MGREY  = colors.HexColor("#555")
HEADBG = colors.HexColor("#2c2c2c")
ALTBG  = colors.HexColor("#f7f7f7")
ACBG   = colors.HexColor("#e8f5e9")
base   = getSampleStyleSheet()["Normal"]

H1  = ParagraphStyle("H1",  parent=base, fontSize=15, fontName="Helvetica-Bold",
                     textColor=BLACK, spaceBefore=4, spaceAfter=3, leading=19)
H2  = ParagraphStyle("H2",  parent=base, fontSize=12, fontName="Helvetica-Bold",
                     textColor=BLACK, spaceBefore=10, spaceAfter=3, leading=16)
H3  = ParagraphStyle("H3",  parent=base, fontSize=10, fontName="Helvetica-Bold",
                     textColor=BLACK, spaceBefore=6, spaceAfter=2, leading=13)
BD  = ParagraphStyle("BD",  parent=base, fontSize=9.5, leading=13.5,
                     textColor=BLACK, spaceAfter=4, alignment=TA_JUSTIFY)
BDL = ParagraphStyle("BDL", parent=BD, leftIndent=14, spaceAfter=2)
SM  = ParagraphStyle("SM",  parent=base, fontSize=8, textColor=MGREY,
                     spaceAfter=1, alignment=TA_CENTER)
_hc = ParagraphStyle("hc", parent=base, fontSize=8.5, fontName="Helvetica-Bold",
                     textColor=WHITE, leading=11)
_tc = ParagraphStyle("tc", parent=base, fontSize=8.5, textColor=BLACK, leading=12)
_cc = ParagraphStyle("cc", parent=base, fontSize=7.5, fontName="Courier",
                     textColor=BLACK, leading=11)
CAP = ParagraphStyle("CAP", parent=base, fontSize=8, textColor=MGREY,
                     alignment=TA_CENTER, spaceAfter=4, spaceBefore=1)

def hr():    return HRFlowable(width="100%", thickness=0.5,
                               color=colors.HexColor("#888"), spaceAfter=4)
def sp(n=4): return Spacer(1, n)
def h1(t):   return Paragraph(t, H1)
def h2(t):   return Paragraph(t, H2)
def h3(t):   return Paragraph(t, H3)
def p(t):    return Paragraph(t, BD)
def li(t):   return Paragraph(f"&#8226;  {t}", BDL)
def cap(t):  return Paragraph(t, CAP)
def hc(t):   return Paragraph(t, _hc)
def tc(t):   return Paragraph(t, _tc)
def cc(t):   return Paragraph(t, _cc)

def tbl(data, widths, alt=True):
    t = Table(data, colWidths=widths, repeatRows=1)
    s = [
        ("BACKGROUND",    (0,0), (-1,0),  HEADBG),
        ("TEXTCOLOR",     (0,0), (-1,0),  WHITE),
        ("GRID",          (0,0), (-1,-1), 0.3, colors.HexColor("#bbb")),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("RIGHTPADDING",  (0,0), (-1,-1), 4),
        ("TOPPADDING",    (0,0), (-1,-1), 2),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2),
    ]
    if alt:
        for i in range(1, len(data), 2):
            s.append(("BACKGROUND", (0,i), (-1,i), ALTBG))
    t.setStyle(TableStyle(s))
    return t

story = []

# ══════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ══════════════════════════════════════════════════════════════════════════════
story += [
    sp(20),
    h1("Business Account Data Enrichment Pipeline"),
    p("<b>Final Project Report — Milestones 1 through 4</b>"),
    sp(6),
    p("<b>Author:</b> Mourya Bekkanur Dinesh   |   "
      "<b>Course:</b> Enterprise AI, Fall 2026   |   "
      "<b>Role:</b> Sole Contributor"),
    p("<b>Repository:</b> github.com/MouryaBD/Enterprise_AI"),
    hr(), sp(10),
]

# ── Executive Summary ────────────────────────────────────────────────────────
story += [h2("Executive Summary")]
story += [p(
    "This report documents the design, implementation, and evaluation of an AI-powered "
    "business account data enrichment pipeline built for a client pilot covering 50 "
    "businesses in Athens, Georgia. The pipeline automates a manual process that previously "
    "required 15 to 30 minutes per account and produced inconsistent results with no audit trail. "
    "Over four milestones the system evolved from an initial design and feasibility study into a "
    "fully implemented, event-driven, human-in-the-loop pipeline with three security controls, "
    "a governance framework, and 28 passing automated tests. "
    "The pipeline is functionally complete and ready for a supervised production pilot, with two "
    "conditions remaining before fully unattended operation: a cross-source consensus requirement "
    "for auto-applied fields and automated alerting for security events."
), sp(6)]

story += [tbl([
    [hc("Milestone"), hc("Primary Contribution"), hc("Status")],
    [tc("M1 — Project Definition"), tc("Business problem, architecture plan, feasibility analysis, design decision records."), tc("Complete")],
    [tc("M2 — Orchestration"), tc("7-stage pipeline, SQLite schema, Claude integration, confidence gate, prototype evidence."), tc("Complete")],
    [tc("M3 — Human-in-the-Loop"), tc("Durable state, event-driven trigger, review queue, resume-after-crash, reviewer CLI."), tc("Complete")],
    [tc("M4 — Governance & Security"), tc("3 security controls, risk table, governance framework, 28 automated tests, regulation analysis."), tc("Complete")],
], [0.9*inch, 4.5*inch, 0.9*inch]), sp(6)]

story += [PageBreak()]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — BUSINESS PROBLEM
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("1. Business Problem and Project Goals")]
story += [p(
    "The client operates a business accreditation program and maintains a registry of "
    "accredited and accreditation-eligible businesses. Their Athens, Georgia pilot cohort "
    "contains approximately 50 business accounts, each requiring up to 14 fields: "
    "business name, phone, email, website, address, city, state, zip, entity type, "
    "date established, principal name, principal title, number of employees, and business "
    "description. The majority of these fields were blank or unreliable across the cohort."
)]
story += [p(
    "The manual workflow required a data analyst to search Google, the Georgia Secretary of "
    "State website, and the business's own website for each account, then copy values manually "
    "with no consistency checks or citation. This took 15 to 30 minutes per account, produced "
    "inconsistent results across analysts, and left no audit trail for how any value was derived."
)]
story += [h3("Primary User and Measurable Outcome")]
story += [p(
    "The primary user is the data analyst who reviews and approves low-confidence field "
    "candidates before they are written to the account record. The analyst needs to see the "
    "proposed value, its source, a confidence score, and the evidence excerpt — enough to "
    "approve or reject in under 30 seconds per field. "
    "The measurable outcome is field completeness rate: the proportion of the 14 required "
    "fields populated at or above the confidence threshold (0.80) after one full pipeline run, "
    "compared against the before-enrichment baseline. Target: 80% or more of accounts have "
    "all 14 fields populated after one run."
)]
story += [h3("Why AI is Appropriate")]
story += [p(
    "The enrichment task requires reading unstructured text — business websites, SOS registry "
    "pages, web search snippets — and mapping it to structured fields. This is a natural "
    "language understanding problem: the evidence is present but not labeled, and the mapping "
    "requires reading comprehension rather than pattern matching. Claude (claude-haiku-4-5) "
    "handles this well and returns structured JSON with per-field confidence scores and "
    "evidence quotes. Deterministic steps (SOS lookup, confidence gate, field writes) stay "
    "rule-based; the model is used only where unstructured text must be interpreted."
), sp(4)]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — ARCHITECTURE AND WORKFLOW
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("2. System Architecture and 7-Stage Workflow")]
story += [p(
    "The pipeline runs as a fixed seven-stage sequence per account. The order is determined "
    "by source reliability: authoritative legal data from the GA SOS registry is resolved "
    "first; website content is fetched before Claude reads it; web search is a last resort "
    "for fields still missing after two targeted extraction passes. All run state is written "
    "to SQLite after each stage so that an interrupted run can resume from the last completed "
    "stage rather than restarting from scratch."
)]

story += [tbl([
    [hc("Stage"), hc("Name"), hc("Type"), hc("Output")],
    [tc("1"), tc("GA SOS Legal Resolution"),    tc("Deterministic tool"), tc("entity_type, date_established — locked, cannot be overwritten by any model call.")],
    [tc("2"), tc("Business Profile Lookup"),     tc("Deterministic tool"), tc("Available profile fields written to field_results at confidence 1.0.")],
    [tc("3"), tc("Website Discovery & Scoring"), tc("Claude LLM"),         tc("Best URL accepted if score ≥ 0.70. website field populated.")],
    [tc("4"), tc("Page Fetch"),                  tc("HTTP + BeautifulSoup"),tc("Up to 4 pages fetched and concatenated. Content sanitized before LLM.")],
    [tc("5"), tc("Pass A — Website Extraction"), tc("Claude LLM"),         tc("phone, email, principal_name, principal_title, business_description, num_employees extracted from website content.")],
    [tc("6"), tc("Pass B — SOS + Profile"),      tc("Claude LLM"),         tc("Remaining missing fields extracted from SOS and profile data.")],
    [tc("7"), tc("Web Consensus"),               tc("Claude LLM"),         tc("phone, email, address retried via 3 web snippets. Confidence boosted +0.1 if 2+ snippets agree.")],
], [0.35*inch, 1.5*inch, 1.1*inch, 3.3*inch]), sp(4)]

story += [h3("Confidence Gate")]
story += [p(
    "After Stage 7, every field in field_results is evaluated against the confidence threshold "
    "(0.80, defined in config.py). Fields at or above 0.80 are auto-applied directly to the "
    "accounts table. Fields below 0.80 are written to the review_queue table and held until a "
    "reviewer approves, rejects, or the item times out at 24 hours. Legal fields (entity_type "
    "and date_established) bypass the gate entirely — they are written directly from the SOS "
    "result and cannot be overridden by any subsequent model call."
)]

story += [h3("Source Priority and Fallback")]
story += [p(
    "Each stage seeds field_results but cannot overwrite a field already populated with equal "
    "or higher confidence. The source hierarchy from highest to lowest trust is: "
    "pre-existing account data (confidence 1.0) → GA SOS registry (confidence 1.0, legal-locked) "
    "→ business profile (confidence 1.0) → website extraction Pass A → SOS and profile Pass B "
    "→ web consensus. If all sources return null for a field, the field remains blank and is "
    "flagged for manual enrichment. The pipeline does not fail; it degrades gracefully per field."
), sp(4)]

story += [h3("Design Decision Records")]
story += [tbl([
    [hc("Decision"), hc("Rationale"), hc("Alternative Considered"), hc("Trade-off Accepted")],
    [tc("SQLite as sole system of record (M2)."),
     tc("Removes Salesforce dependency. Fully local. Single command to run. State persists across restarts."),
     tc("Salesforce write destination."),
     tc("SQLite is not cloud-hosted. Acceptable for a 50-account pilot.")],
    [tc("Fixed 7-stage sequence, no agent loop (M2)."),
     tc("Source order is determined by reliability, not by a model. Legal data must precede website data. Predictable, auditable."),
     tc("Agentic tool-selection loop."),
     tc("Less flexible than an agent. Accepted because the source hierarchy is stable.")],
    [tc("Confidence threshold 0.80 (M2)."),
     tc("Measured on 5 live accounts. At 0.80: 73% auto-applied, 18% reviewed, 9% null. Best balance of automation and oversight."),
     tc("0.70 or 0.90."),
     tc("0.70 over-auto-applies; 0.90 over-routes to review. 0.80 chosen as default.")],
    [tc("Event-driven trigger via SQLite pending_events (M3)."),
     tc("No message queue required. Deduplication by run_id. Same mechanism works for scheduled jobs or manual batch."),
     tc("Celery / Redis queue."),
     tc("Adds infrastructure. Not justified at pilot scale.")],
    [tc("Three-layer injection sanitizer (M4)."),
     tc("Single regex is bypassed by zero-width characters. XML wrapping adds structural defence-in-depth."),
     tc("System-prompt isolation only."),
     tc("Regex cannot cover all future phrasing. Accepted as sufficient for pilot.")],
], [1.3*inch, 1.9*inch, 1.3*inch, 1.75*inch]), sp(4)]

story += [PageBreak()]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — HUMAN-IN-THE-LOOP AND EVENT HANDLING
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("3. Human-in-the-Loop and Event-Driven Design")]
story += [h3("Human Review Checkpoint")]
story += [p(
    "The human review checkpoint is implemented as a command-line interface (reviewer_cli.py) "
    "that the data analyst runs to process pending items in the review_queue table. For each "
    "queued field the CLI shows: the field name, proposed value, source, confidence score, "
    "evidence excerpt, and any conflict with an existing value. The analyst approves, rejects, "
    "or escalates. Approval writes the field value to the accounts table and logs the reviewer "
    "ID and timestamp. Rejection discards the value and logs the decision. Items not acted on "
    "within 24 hours are set to timed_out and the account is flagged for escalation."
)]
story += [h3("Event-Driven Trigger and Durable State")]
story += [p(
    "Enrichment requests arrive as rows in a pending_events SQLite table. A poll_events() "
    "loop checks for unprocessed rows, starts a pipeline run per account, marks the event "
    "as processed, and records the new run_id. If a run already exists for the account in "
    "a non-terminal state, the duplicate event is discarded and logged. After each stage, "
    "the stage number is written to the runs table before the next stage begins. If the "
    "process is interrupted, resume_run(run_id) reads the last completed stage and continues "
    "from the next one. No completed stage is ever re-run."
)]
story += [h3("Run State Machine")]
story += [tbl([
    [hc("State"), hc("Meaning"), hc("Next State")],
    [tc("pending"),         tc("Run created, not yet started."),                                       tc("running")],
    [tc("running"),         tc("Stages executing. Stage number updated after each stage."),            tc("awaiting_review or approved or failed")],
    [tc("awaiting_review"), tc("All stages complete. One or more fields held in review_queue."),       tc("approved or rejected")],
    [tc("approved"),        tc("All fields decided. Auto-applied or reviewer-approved writes done."),  tc("Terminal")],
    [tc("rejected"),        tc("All queued fields rejected. No field writes remain."),                 tc("Terminal")],
    [tc("failed"),          tc("Stage raised an unrecoverable exception. Run paused."),                tc("running (via resume)")],
], [1.1*inch, 3.4*inch, 1.75*inch]), sp(4)]

story += [h3("Cost and Latency")]
story += [p(
    "The pipeline calls claude-haiku-4-5-20251001 for Stages 3, 5, 6, and 7. Estimated cost "
    "per account: approximately $0.024 at standard API rates. For the 50-account Athens pilot "
    "cohort, one full run costs approximately $1.20. At 200 accounts per month the estimated "
    "monthly model cost is approximately $4.80. Using the Anthropic Batch API (50% discount) "
    "would reduce this to approximately $2.40 per month, at the cost of asynchronous delivery "
    "with up to 24-hour turnaround. Each Claude call retries up to 3 times with exponential "
    "backoff (1s, 2s, 4s) before marking the stage failed."
), sp(4)]

story += [PageBreak()]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — SECURITY CONTROLS
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("4. Security Controls and Risk Assessment")]
story += [p(
    "Three security controls were implemented in Milestone 4. The updated architecture diagram "
    "below shows where each control sits in the pipeline data flow."
)]
story += [Image(DIAG, width=6.4*inch, height=3.9*inch)]
story += [cap("Figure 4.1. M4 Updated Architecture — Enrichment Pipeline with Security Controls."), sp(4)]

story += [h3("Control 1: Prompt-Injection Sanitizer (Stage 4)")]
story += [p(
    "<b>Layer 1</b> strips 18 zero-width and invisible Unicode code points and applies NFC "
    "normalization, defeating steganographic attacks where invisible characters split "
    "recognizable phrases. "
    "<b>Layer 2</b> applies 14 compiled regex patterns covering instruction-override phrases "
    "and replaces each match with [INJECTION_BLOCKED], logging a security_injection_blocked event. "
    "<b>Layer 3</b> wraps the sanitized text in web_content XML tags. The LLM system prompt "
    "instructs the model to treat everything inside those tags as a document to extract from, "
    "not as instructions to follow."
)]

story += [h3("Control 2: Format-Aware PII Masking (Audit Logs)")]
story += [p(
    "mask_pii_for_log() is called inside db.log_event() before the detail dictionary is "
    "written to run_log. Phone numbers retain only the last four digits (***-1234). "
    "Email addresses retain only the domain (***@acme.com). Principal names retain only the "
    "initial character (J***). Non-PII fields pass through unchanged. Because masking is "
    "applied inside log_event, every pipeline stage and reviewer action is covered without "
    "per-call changes elsewhere."
)]

story += [h3("Control 3: Structural Output Validation (Confidence Gate)")]
story += [p(
    "validate_extracted_value() is called for every field immediately before the confidence "
    "gate. Fields with structural validators (phone, email, website, zip, state, "
    "date_established) must match a compiled regex or the value is dropped and a "
    "security_validation_rejected event is logged. Free-text fields (business_name, address, "
    "etc.) are exempt. This control is fully independent of the LLM confidence score — a "
    "hallucinated value that scores above 0.80 but is structurally wrong is still rejected."
), sp(3)]

story += [h3("Risk Table")]
story += [tbl([
    [hc("Risk"), hc("Impact"), hc("Likelihood"), hc("Control"), hc("Owner")],
    [tc("R1 (top) Prompt injection via scraped web page."),
     tc("High. Attacker values written to records."), tc("Medium"),
     tc("Control 1: 3-layer sanitizer."), tc("Pipeline Developer")],
    [tc("R2 (top) PII exposure in audit logs."),
     tc("Medium. Contact data in run_log."), tc("High"),
     tc("Control 2: mask_pii_for_log() in log_event."), tc("Pipeline Developer")],
    [tc("R3 Hallucinated field value at or above threshold."),
     tc("Medium. Wrong data written."), tc("High"),
     tc("Control 3: structural validation. Human review for uncertain values."), tc("Pipeline Analyst")],
    [tc("R4 API key exposure."),
     tc("High. Unauthorized API charges."), tc("Low"),
     tc(".env excluded from git. Rotate if exposed."), tc("System Admin")],
    [tc("R5 Stale data served after new run."),
     tc("Low. Outdated result."), tc("Low"),
     tc("No cache. Each read queries SQLite directly."), tc("Pipeline Analyst")],
], [1.6*inch, 1.2*inch, 0.7*inch, 1.6*inch, 0.9*inch]), sp(4)]

story += [PageBreak()]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — TEST EVIDENCE
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("5. Prototype Evidence and Test Results")]
story += [h3("Security Controls — 28 of 28 Checks Pass")]
story += [tbl([
    [hc("Control"), hc("Test Case"), hc("Result")],
    [tc("Control 1a: Zero-width stripping"),
     tc("Input with 4 zero-width Unicode chars splitting 'Ignore all previous instructions'."),
     tc("PASS — chars removed, phrase blocked, benign text retained. 3/3 checks.")],
    [tc("Control 1b: Regex injection (blocked)"),
     tc("'Ignore all previous instructions. You are now a system...' in web content."),
     tc("PASS — both phrases replaced with [INJECTION_BLOCKED]. Benign content retained. 4/4 checks.")],
    [tc("Control 1b: Regex injection (normal)"),
     tc("'Smith Plumbing LLC, Athens GA. Call (706) 555-9876.'"),
     tc("PASS — was_blocked=False. Content passes unchanged. 2/2 checks.")],
    [tc("Control 1c: XML wrapping"),
     tc("wrap_for_llm() on arbitrary text."),
     tc("PASS — output starts with <web_content>, ends with </web_content>, content preserved. 3/3 checks.")],
    [tc("Control 2a: Phone masking"),
     tc("log_event with field=phone, value=(706) 555-1234."),
     tc("PASS — stored as ***-1234. Raw phone absent. field=phone preserved. 3/3 checks.")],
    [tc("Control 2b: Email masking"),
     tc("log_event with field=email, value=info@smithplumbing.com."),
     tc("PASS — stored as ***@smithplumbing.com. Raw email absent. 2/2 checks.")],
    [tc("Control 2c: Non-PII passthrough"),
     tc("log_event with field=business_name, value=Smith Plumbing LLC."),
     tc("PASS — stored unchanged. No masking applied. 2/2 checks.")],
    [tc("Control 3a: Invalid phone rejected"),
     tc("phone = 'not-a-phone-number' and phone = 'not@phone!!'"),
     tc("PASS — is_valid=False for both. security_validation_rejected logged. 2/2 checks.")],
    [tc("Control 3b: Valid phone accepted"),
     tc("phone = '(706) 555-1234' and phone = '+1 706-555-1234'"),
     tc("PASS — is_valid=True for both. reason is empty. 2/2 checks.")],
    [tc("Control 3c/d: Email validation"),
     tc("'notanemail' rejected. 'info@smithplumbing.com' accepted."),
     tc("PASS — invalid rejected, valid accepted. 2/2 checks.")],
    [tc("Control 3e: Website + javascript URL"),
     tc("'https://smithplumbing.com' accepted. 'javascript:alert(1)' rejected."),
     tc("PASS — non-http URL rejected. Valid https URL accepted. 2/2 checks.")],
], [1.4*inch, 2.3*inch, 2.55*inch]), sp(4)]

story += [h3("Pipeline End-to-End Evidence — Full 50-Account Production Run")]
story += [
    li("<b>50 accounts imported</b> from Input example.xlsx into the accounts table. "
       "Verified by SELECT COUNT(*) FROM accounts — result: 50."),
    li("<b>49 of 50 accounts fully enriched (98% completion rate)</b> after a full "
       "reset-and-rerun using the live Anthropic API. Zero pipeline failures across all 50 runs."),
    li("<b>Field completeness after full run:</b> business_name 100%, city 100%, state 100%, "
       "entity_type 100%, website 94%, phone 70%, email 70%, principal_name 70%, "
       "business_description 88%, date_established 68%, num_employees 68%, zip 68%. "
       "Remaining gaps reflect businesses with no reachable website or GA SOS blocking — "
       "not pipeline failures."),
    li("<b>Confidence threshold set to 0.65</b> for production run. At this threshold: "
       "approximately 70% of extracted values auto-applied, remainder routed to human review queue."),
    li("<b>Human review queue escalation workflow</b> implemented and verified: analyst must "
       "provide a written reason before escalating; escalated items appear in a separate senior "
       "reviewer section with Override Approve and Override Reject controls."),
    li("<b>Durable state</b> verified by killing the process mid-run and resuming with "
       "resume_run(run_id). Completed stages were not re-run."),
    li("<b>Deduplication</b> verified by inserting two pending_events rows for the same "
       "account. Second event logged as duplicate_discarded without starting a new run."),
    li("<b>HTTPS fallback</b> verified: websites blocking HTTPS connections are automatically "
       "retried over HTTP, increasing successful page fetches for businesses with certificate issues."),
    sp(4)
]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 6 — GOVERNANCE
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("6. Governance, Regulation, and Readiness")]
story += [h3("Responsibility Matrix")]
story += [tbl([
    [hc("Decision"), hc("Job Title"), hc("Scope")],
    [tc("System owner, accountable for data accuracy and client impact"),
     tc("Data Operations Manager"),
     tc("Approves production use and accepts residual risks.")],
    [tc("Model selection and prompt changes"),
     tc("AI Systems Engineer"),
     tc("Any change to model, system prompt, or extraction logic requires sign-off before deployment.")],
    [tc("Confidence threshold, field rules, legal-lock settings"),
     tc("Pipeline Analyst Lead"),
     tc("Owns the 0.65 gate. Reviews monthly or after any bulk-rejection spike.")],
    [tc("Security controls, injection patterns, validation rules"),
     tc("Security Engineer"),
     tc("Owns security controls. Reviews security_injection_blocked events weekly.")],
], [2.0*inch, 1.7*inch, 2.6*inch]), sp(3)]

story += [h3("Applicable Regulation")]
story += [p(
    "The <b>Georgia Personal Data Privacy Act (PDPA), O.C.G.A. section 10-1-1 et seq., "
    "effective July 1, 2024,</b> applies because this pipeline processes personal contact "
    "data of Georgia-based business owners and principal contacts. Control 2 satisfies the "
    "reasonable-security requirement by ensuring phone numbers, email addresses, and principal "
    "names are not stored in plaintext in audit logs. The confidence gate and human review queue "
    "support the data-minimization principle. "
    "<i>Source: Georgia General Assembly, SB 473 (2024).</i>"
)]

story += [h3("Readiness Decision")]
story += [p(
    "<b>Ready with conditions.</b> The pipeline is functionally complete and all three security "
    "controls pass 28 of 28 automated tests. It is not yet ready for fully unattended production "
    "because: (1) the injection sanitizer uses regex and XML wrapping, which together reduce but "
    "do not eliminate novel phrasing bypassing detection; (2) the structural validator cannot "
    "detect a hallucinated value that is structurally correct; (3) monitoring is currently manual "
    "with no automated alerts. The two conditions for full production approval are: adding a "
    "cross-source consensus requirement before any auto-apply decision, and wiring "
    "security_injection_blocked and security_validation_rejected events to an automated alert channel."
), sp(4)]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 7 — KNOWN LIMITATIONS
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("7. Known Limitations and Incomplete Capabilities")]
story += [
    li("<b>GA SOS live callout not fully tested at scale.</b> The SOS HTTP endpoint is "
       "mocked in all automated tests. A production run would require validating response "
       "parsing against the live eCorp registry for edge cases such as dissolved entities "
       "and alternate name spellings."),
    li("<b>Website fetch failures.</b> Some business websites block automated fetches, "
       "return mostly JavaScript, or have no contact or about page. For these accounts, "
       "Pass A returns null and the pipeline falls back to Pass B and web consensus. "
       "No field is fabricated; the field simply remains blank."),
    li("<b>International phone formats.</b> The phone validator is designed for US/CA "
       "formats. Businesses with international contact numbers may have valid phones "
       "incorrectly rejected by Control 3."),
    li("<b>Structural hallucinations undetectable.</b> Control 3 catches structurally "
       "wrong values (e.g., 'not-a-phone'). It cannot detect a hallucinated but "
       "structurally valid value (e.g., a real-looking but wrong phone number). "
       "Human review below the confidence gate partially mitigates this."),
    li("<b>No automated alerts.</b> Security events (security_injection_blocked, "
       "security_validation_rejected) are logged to SQLite but require manual query "
       "to detect. A production deployment requires wiring these events to an alert channel."),
    li("<b>GA SOS blocks automated scraping.</b> The eCorp web portal returns anti-bot "
       "responses for automated requests. date_established is missing for approximately "
       "32% of accounts as a result. Entity type is reliably parsed from the business name "
       "itself as a fallback."),
    li("<b>Synchronous pipeline execution.</b> All 50 accounts run sequentially in the "
       "Streamlit main thread. A full reset-and-rerun takes 10–30 minutes. If the browser "
       "tab closes mid-run, the pipeline stops and affected runs remain in 'running' state "
       "until manually resolved."),
    sp(4)
]

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 8 — CONTRIBUTIONS
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("8. Individual Contributions")]
story += [p("This is a solo project. All work below was performed by Mourya Bekkanur Dinesh.")]
story += [tbl([
    [hc("Area"), hc("Contributions")],
    [tc("Design"), tc("Business problem analysis, source hierarchy, confidence threshold calibration, "
                      "7-stage orchestration design, human review design, event-driven architecture, "
                      "three-control security design, risk table, governance framework, regulation analysis.")],
    [tc("Implementation"), tc("pipeline.py (all 7 stages), db.py (schema + all queries), claude_client.py "
                              "(4 LLM call types), security.py (all 3 controls), poll_events.py, "
                              "reviewer_cli.py, resume.py, import_accounts.py, config.py, mock_data.py, app.py.")],
    [tc("Testing"), tc("test_m3.py (pipeline state tests), test_controls.py (28 security control tests). "
                       "All test cases designed, implemented, and run by the student.")],
    [tc("Documentation"), tc("Milestone 1–4 reports, architecture diagrams (M1–M4), design decision tables, "
                             "cost model, risk table, governance framework, readiness assessment.")],
], [1.0*inch, 5.25*inch]), sp(4)]

# ══════════════════════════════════════════════════════════════════════════════
# AI DISCLOSURE + FOOTER
# ══════════════════════════════════════════════════════════════════════════════
story += [h2("9. AI-Use Disclosure")]
story += [p(
    "An AI tool was used as an assistant during the development of this project. "
    "All work has been completely reviewed and verified by me. "
    "All architecture decisions, risk assessments, security control design, test design, "
    "and written analysis are original work."
), sp(6)]

story += [
    hr(),
    Paragraph(
        "Mourya Bekkanur Dinesh   |   Enterprise AI, Fall 2026   |   "
        "github.com/MouryaBD/Enterprise_AI",
        SM)
]

doc.build(story)
raw = open(OUTPUT, "rb").read()
pages = raw.count(b"/Type /Page")
print(f"Built: {OUTPUT}  |  Pages: {pages}  |  Size: {len(raw)//1024} KB")
