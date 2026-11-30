"""
Generates fig_m4_architecture.png for the M4 report.
Arial font, larger text, clean orthogonal arrows, no .py file names.
All arrows use visible colours — no grey.
No overlapping boxes. C1→LLM arrow routed above the API box.
Control 2 zone given full breathing room.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Arial"
plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]

W, H = 18, 13
fig, ax = plt.subplots(figsize=(W, H))
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor("white")

# ── Colour palette ──────────────────────────────────────────────────────────
C_INPUT   = "#E8A020"
C_INPUT_Z = "#FFF3E0"
C_LLM     = "#00897B"
C_API_BOX = "#1565C0"
C_C1_EC   = "#1565C0"
C_C3_EC   = "#6A1B9A"
C_GATE    = "#37474F"
C_REVIEW  = "#78909C"
C_C2_EC   = "#2E7D32"
C_SQLITE  = "#F57F17"
C_UI      = "#AD1457"
C_DATA    = "#455A64"   # dark slate — data-flow arrows
WHITE     = "white"


def rbox(ax, cx, cy, w, h, title, sub=None,
         fc="#ffffff", ec="#444444", lw=1.8, fontsize=11, subfontsize=9.5):
    rx, ry = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((rx, ry), w, h,
        boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=lw, alpha=0.93, zorder=3))
    ty = cy + (0.22 if sub else 0)
    ax.text(cx, ty, title, ha="center", va="center", fontsize=fontsize,
            fontweight="bold", color=WHITE, zorder=4, multialignment="center")
    if sub:
        ax.text(cx, cy - 0.32, sub, ha="center", va="center",
                fontsize=subfontsize, color=WHITE, zorder=4,
                multialignment="center", style="italic")


def zone_rect(ax, cx, cy, w, h, label, fc, ec, lw=2.0, ls="--", alpha=0.22):
    rx, ry = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((rx, ry), w, h,
        boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=lw,
        ls=ls, alpha=alpha, zorder=1))
    ax.text(rx + 0.14, ry + h - 0.14, label,
            ha="left", va="top", fontsize=9, color=ec,
            fontweight="bold", zorder=2)


def harrow(ax, x0, y, x1, c="#444", lw=1.6, lbl=None, dy=0.17):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text((x0 + x1) / 2, y + dy, lbl, ha="center", va="bottom",
                fontsize=8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


def varrow(ax, x, y0, y1, c="#444", lw=1.6, lbl=None, dx=0.14):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text(x + dx, (y0 + y1) / 2, lbl, ha="left", va="center",
                fontsize=8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


def L_hv(ax, x0, y0, x1, y1, c="#444", lw=1.5, lbl=None):
    """Horizontal then vertical L-arrow."""
    ax.plot([x0, x1], [y0, y0], color=c, lw=lw, zorder=5)
    ax.annotate("", xy=(x1, y1), xytext=(x1, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text((x0 + x1) / 2, y0 + 0.14, lbl, ha="center", va="bottom",
                fontsize=8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


def L_vh(ax, x0, y0, x1, y1, c="#444", lw=1.5, lbl=None):
    """Vertical then horizontal L-arrow."""
    ax.plot([x0, x0], [y0, y1], color=c, lw=lw, zorder=5)
    ax.annotate("", xy=(x1, y1), xytext=(x0, y1),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text(x0 + 0.14, (y0 + y1) / 2, lbl, ha="left", va="center",
                fontsize=8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


# ── Title ───────────────────────────────────────────────────────────────────
ax.text(W / 2, H - 0.28,
        "M4: Updated Architecture \u2014 Enrichment Pipeline with Security Controls",
        ha="center", va="top", fontsize=14, fontweight="bold", color="#1a1a1a")

# ══════════════════════════════════════════════════════════════════════════════
# ROW POSITIONS  (generous spacing so no zone overlaps)
# R1=11.0  R2=8.6  R3=6.3  R4=4.4  R5=2.2
# Vertical gaps between box edges:
#   R1 bottom → R2 top  ≈ 0.75
#   R2 bottom → R3 top  ≈ 0.70
#   R3 bottom → R4 top  ≈ 0.60
#   R4 bottom → R5 top  ≈ 0.60
# ══════════════════════════════════════════════════════════════════════════════
R1 = 11.0
R2 = 8.6
R3 = 6.3
R4 = 4.4
R5 = 2.2

# ══════════════════════════════════════════════════════════════════════════════
# ROW 1  UNTRUSTED INPUTS
# ══════════════════════════════════════════════════════════════════════════════
zone_rect(ax, cx=7.3, cy=R1, w=13.2, h=1.6,
          label="Untrusted Input Boundary",
          fc=C_INPUT_Z, ec=C_INPUT, lw=2.2, alpha=0.38)

rbox(ax, 1.4,  R1, 2.4, 1.2, "xlsx / User Input",    "account IDs, names",          C_INPUT, "#BF6A00")
rbox(ax, 4.1,  R1, 2.4, 1.2, "GA SOS Scrape",         "entity_type, date",           C_INPUT, "#BF6A00")
rbox(ax, 6.8,  R1, 2.4, 1.2, "DuckDuckGo Search",     "URL candidates",              C_INPUT, "#BF6A00")
rbox(ax, 9.5,  R1, 2.4, 1.2, "Website Page Fetch",    "raw HTML text",               C_INPUT, "#BF6A00")
rbox(ax, 15.9, R1, 3.0, 1.2, "Reviewer Decision",     "approve / reject / escalate", C_INPUT, "#BF6A00")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 2  CLAUDE LLM | ANTHROPIC API | CONTROL 1 ZONE
# LLM:      cx=2.8, w=4.2  → x ∈ [0.7, 4.9]
# API:      cx=6.6, w=2.6  → x ∈ [5.3, 7.9]   (gap from LLM: 0.4)
# C1 zone:  cx=13.2, w=9.0 → x ∈ [8.7, 17.7]  (gap from API: 0.8)
# ══════════════════════════════════════════════════════════════════════════════
zone_rect(ax, cx=13.2, cy=R2, w=9.0, h=2.1,
          label="Control 1: Injection Sanitizer",
          fc="#E3F2FD", ec=C_C1_EC, lw=2.2, alpha=0.48)

ax.text(13.2, R2 + 0.46, "Layer 1: Strip 18 zero-width Unicode chars (NFC normalization)",
        ha="center", va="center", fontsize=10, color=C_C1_EC, zorder=4)
ax.text(13.2, R2 + 0.00, "Layer 2: 14 regex patterns \u2192 [INJECTION_BLOCKED]",
        ha="center", va="center", fontsize=10, color=C_C1_EC, zorder=4)
ax.text(13.2, R2 - 0.46, "Layer 3: Wrap in <web_content> XML tags (defence-in-depth)",
        ha="center", va="center", fontsize=10, color=C_C1_EC, zorder=4)

rbox(ax, 2.8, R2, 4.2, 1.7, "Claude LLM",
     "claude-haiku-4-5\nPass A \u00b7 Pass B \u00b7 Web Consensus",
     C_LLM, "#005046", fontsize=12, subfontsize=10)

rbox(ax, 6.6, R2, 2.6, 1.4, "Anthropic API",
     "Outbound HTTPS only", C_API_BOX, "#0D47A1", fontsize=10, subfontsize=9)

# LLM ↔ API
harrow(ax, x0=4.9, y=R2 + 0.25, x1=5.3, c=C_API_BOX, lw=1.6, lbl="request")
harrow(ax, x0=5.3, y=R2 - 0.25, x1=4.9, c=C_API_BOX, lw=1.6, lbl="response")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 3  CONTROL 3 | CONFIDENCE GATE | HUMAN REVIEW QUEUE
# C3 zone:  cx=2.5, w=4.4  → x ∈ [0.3, 4.7]
# Gate:     cx=8.0, w=3.4  → x ∈ [6.3, 9.7]   (gap: 1.6)
# Review:   cx=13.8, w=3.8 → x ∈ [11.9, 15.7] (gap: 2.2)
# ══════════════════════════════════════════════════════════════════════════════
zone_rect(ax, cx=2.5, cy=R3, w=4.4, h=2.0,
          label="Control 3: Output Validation",
          fc="#F3E5F5", ec=C_C3_EC, lw=2.2, alpha=0.48)
ax.text(2.5, R3,
        "validate_extracted_value()\nphone, email, website\nzip, state, date",
        ha="center", va="center", fontsize=10, color=C_C3_EC, zorder=4,
        multialignment="center")

rbox(ax, 8.0, R3, 3.4, 1.5, "Confidence Gate",
     "threshold \u2265 0.80", C_GATE, "#263238", fontsize=11, subfontsize=9.5)

rbox(ax, 13.8, R3, 3.8, 1.5, "Human Review Queue",
     "review_queue in SQLite", C_REVIEW, "#455A64", fontsize=11, subfontsize=9.5)

# ══════════════════════════════════════════════════════════════════════════════
# ROW 4  CONTROL 2 PII MASKING — full width, well-spaced
# Top edge: R4+0.65 = 5.05  Bottom edge: R4-0.65 = 3.75
# R3 bottom: R3-0.75 = 5.55  → gap above C2: 0.50 ✓
# R5 top:    R5+1.2  = 3.40  → gap below C2: 0.35 ✓
# ══════════════════════════════════════════════════════════════════════════════
zone_rect(ax, cx=9.0, cy=R4, w=17.6, h=1.3,
          label="Control 2: PII Masking \u2014 mask_pii_for_log() applied inside log_event()",
          fc="#E8F5E9", ec=C_C2_EC, lw=2.2, alpha=0.48)
ax.text(9.0, R4 - 0.1,
        "phone: (706) 555-1234  \u2192  ***-1234          "
        "email: info@acme.com  \u2192  ***@acme.com          "
        "name: John S  \u2192  J***",
        ha="center", va="center", fontsize=10, color=C_C2_EC,
        fontweight="bold", zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
# ROW 5  SQLITE | STREAMLIT UI
# SQLite: cx=4.5, w=6.6 → x ∈ [1.2, 7.8]
# UI:     cx=13.8, w=6.4 → x ∈ [10.6, 17.0]  gap: 2.8
# ══════════════════════════════════════════════════════════════════════════════
rbox(ax, 4.5, R5, 6.6, 2.4, "enrichment.db  (SQLite)",
     "accounts \u00b7 run_log \u00b7 review_queue\npending_events\nSENSITIVE DATA STORE",
     C_SQLITE, "#E65100", fontsize=11, subfontsize=9.5)

rbox(ax, 13.8, R5, 6.4, 2.4, "Streamlit UI / CLI",
     "Enrichment dashboard\nReview interface \u00b7 Resume & event polling",
     C_UI, "#880E4F", fontsize=11, subfontsize=9.5)

# ══════════════════════════════════════════════════════════════════════════════
# ARROWS
# ══════════════════════════════════════════════════════════════════════════════

# ── Row 1 → Row 2 ────────────────────────────────────────────────────────────
# Website Page Fetch → Control 1 (stage 4 scraped HTML)
varrow(ax, x=9.5, y0=R1 - 0.6, y1=R2 + 1.05, c=C_C1_EC, lw=1.8, lbl="scraped HTML")

# GA SOS → LLM
L_vh(ax, x0=4.1, y0=R1 - 0.6, x1=2.3, y1=R2 + 0.85, c=C_DATA, lw=1.5, lbl="SOS data")

# DuckDuckGo → LLM
L_vh(ax, x0=6.8, y0=R1 - 0.6, x1=3.2, y1=R2 + 0.85, c=C_DATA, lw=1.5)

# xlsx → LLM
varrow(ax, x=1.4, y0=R1 - 0.6, y1=R2 + 0.85, c=C_DATA, lw=1.5, lbl="account seed")

# ── Control 1 → LLM: route ABOVE the Anthropic API box ──────────────────────
# API box top: R2 + 1.4/2 = 8.6 + 0.7 = 9.3
# LLM  box top: R2 + 1.7/2 = 8.6 + 0.85 = 9.45
# Route the elbow at R2 + 1.1 = 9.7 — clearly above both
_ELBOW = R2 + 1.1
ax.plot([8.7, 8.7], [R2, _ELBOW],   color=C_C1_EC, lw=1.8, zorder=5)  # up
ax.plot([8.7, 4.9], [_ELBOW, _ELBOW], color=C_C1_EC, lw=1.8, zorder=5)  # left
ax.annotate("", xy=(4.9, R2 + 0.5), xytext=(4.9, _ELBOW),
            arrowprops=dict(arrowstyle="-|>", color=C_C1_EC, lw=1.8), zorder=5)
ax.text(6.8, _ELBOW + 0.13, "sanitized + wrapped", ha="center", va="bottom",
        fontsize=8, color=C_C1_EC, zorder=6,
        bbox=dict(fc="white", ec="none", pad=0.5))

# ── Row 2 → Row 3 ────────────────────────────────────────────────────────────
# LLM → Control 3 (extracted fields)
varrow(ax, x=2.8, y0=R2 - 0.85, y1=R3 + 1.0, c=C_C3_EC, lw=1.8, lbl="extracted fields")

# Control 3 → Confidence Gate
harrow(ax, x0=4.7, y=R3, x1=6.3, c=C_C3_EC, lw=1.8, lbl="valid fields only")

# ── Row 3 routing ─────────────────────────────────────────────────────────────
# Gate → Human Review Queue
harrow(ax, x0=9.7, y=R3, x1=11.9, c=C_REVIEW, lw=1.6, lbl="< 0.80 \u2192 review")

# Reviewer Decision → Human Review Queue
L_vh(ax, x0=15.9, y0=R1 - 0.6, x1=13.8, y1=R3 + 0.75, c=C_DATA, lw=1.5, lbl="decision")

# ── Row 3 → Row 4 → Row 5 (auto-apply path) ──────────────────────────────────
# Gate → PII Masking zone
varrow(ax, x=8.0, y0=R3 - 0.75, y1=R4 + 0.65, c=C_C2_EC, lw=1.8, lbl="\u2265 0.80 auto-apply")

# PII Masking → SQLite (masked log events)
varrow(ax, x=5.0, y0=R4 - 0.65, y1=R5 + 1.2, c=C_SQLITE, lw=1.6, lbl="masked log events")

# Human Review Queue → PII Masking (approved writes)
L_hv(ax, x0=13.8, y0=R3 - 0.75, x1=10.5, y1=R4 + 0.65, c=C_C2_EC, lw=1.5, lbl="approved writes")

# PII Masking → SQLite (approved path)
L_hv(ax, x0=10.5, y0=R4 - 0.65, x1=4.5, y1=R5 + 1.2, c=C_SQLITE, lw=1.4)

# ── Row 5: SQLite ↔ Streamlit UI ─────────────────────────────────────────────
harrow(ax, x0=7.8, y=R5 + 0.4, x1=10.6, c=C_UI,     lw=1.6, lbl="read accounts / queue")
harrow(ax, x0=10.6, y=R5 - 0.3, x1=7.8, c=C_SQLITE, lw=1.5, lbl="write decision")

# ══════════════════════════════════════════════════════════════════════════════
# LEGEND
# ══════════════════════════════════════════════════════════════════════════════
items = [
    mpatches.Patch(fc=C_INPUT_Z, ec=C_INPUT,  lw=1.6, ls="--", label="Untrusted Input Boundary"),
    mpatches.Patch(fc="#E3F2FD", ec=C_C1_EC,  lw=1.6, ls="--", label="Control 1: Injection Sanitizer"),
    mpatches.Patch(fc="#F3E5F5", ec=C_C3_EC,  lw=1.6, ls="--", label="Control 3: Output Validation"),
    mpatches.Patch(fc="#E8F5E9", ec=C_C2_EC,  lw=1.6, ls="--", label="Control 2: PII Masking"),
    mpatches.Patch(fc=C_SQLITE,  ec="#E65100", lw=1.6,          label="Sensitive data store (SQLite)"),
]
ax.legend(handles=items, loc="lower right", fontsize=9,
          framealpha=0.93, ncol=5, bbox_to_anchor=(1.0, 0.0),
          handlelength=1.8, handleheight=1.1,
          prop={"family": "Arial", "size": 9})

plt.tight_layout(pad=0.3)
fig.savefig("fig_m4_architecture.png", dpi=180, bbox_inches="tight",
            facecolor="white")
print("Saved fig_m4_architecture.png")
