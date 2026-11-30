"""
Generates fig_m4_architecture.png for the M4 report.
No .py file names appear inside boxes.
Clean orthogonal arrows, no overlapping boxes.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

W, H = 17, 11
fig, ax = plt.subplots(figsize=(W, H))
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor("white")

# ── Colour palette ──────────────────────────────────────────────────────────
C_INPUT   = "#E8A020"
C_INPUT_Z = "#FFF3E0"
C_LLM     = "#00897B"
C_API     = "#1565C0"
C_C1_EC   = "#1565C0"
C_C3_EC   = "#6A1B9A"
C_GATE    = "#37474F"
C_REVIEW  = "#78909C"
C_C2_EC   = "#2E7D32"
C_SQLITE  = "#F57F17"
C_UI      = "#AD1457"
WHITE     = "white"


def rbox(ax, cx, cy, w, h, title, sub=None,
         fc="#ffffff", ec="#444444", lw=1.6, fontsize=9.5, subfontsize=8):
    rx, ry = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((rx, ry), w, h,
        boxstyle="round,pad=0.07", fc=fc, ec=ec, lw=lw, alpha=0.93, zorder=3))
    ty = cy + (0.18 if sub else 0)
    ax.text(cx, ty, title, ha="center", va="center", fontsize=fontsize,
            fontweight="bold", color=WHITE, zorder=4, multialignment="center")
    if sub:
        ax.text(cx, cy - 0.28, sub, ha="center", va="center",
                fontsize=subfontsize, color=WHITE, zorder=4,
                multialignment="center", style="italic")


def zone_rect(ax, cx, cy, w, h, label, fc, ec, lw=1.8, ls="--", alpha=0.22):
    rx, ry = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((rx, ry), w, h,
        boxstyle="round,pad=0.07", fc=fc, ec=ec, lw=lw,
        ls=ls, alpha=alpha, zorder=1))
    ax.text(rx + 0.12, ry + h - 0.12, label,
            ha="left", va="top", fontsize=7.5, color=ec,
            fontweight="bold", zorder=2)


def harrow(ax, x0, y, x1, c="#555", lw=1.3, lbl=None, dy=0.14):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text((x0+x1)/2, y+dy, lbl, ha="center", va="bottom",
                fontsize=6.8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


def varrow(ax, x, y0, y1, c="#555", lw=1.3, lbl=None, dx=0.12):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text(x+dx, (y0+y1)/2, lbl, ha="left", va="center",
                fontsize=6.8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


def L_hv(ax, x0, y0, x1, y1, c="#555", lw=1.3, lbl=None):
    """Horizontal then vertical."""
    ax.plot([x0, x1], [y0, y0], color=c, lw=lw, zorder=5)
    ax.annotate("", xy=(x1, y1), xytext=(x1, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text((x0+x1)/2, y0+0.12, lbl, ha="center", va="bottom",
                fontsize=6.8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


def L_vh(ax, x0, y0, x1, y1, c="#555", lw=1.3, lbl=None):
    """Vertical then horizontal."""
    ax.plot([x0, x0], [y0, y1], color=c, lw=lw, zorder=5)
    ax.annotate("", xy=(x1, y1), xytext=(x0, y1),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text(x0+0.12, (y0+y1)/2, lbl, ha="left", va="center",
                fontsize=6.8, color=c, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.5))


# ── Title ───────────────────────────────────────────────────────────────────
ax.text(W/2, H-0.28,
        "M4: Updated Architecture — Enrichment Pipeline with Security Controls",
        ha="center", va="top", fontsize=12, fontweight="bold", color="#1a1a1a")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 1  UNTRUSTED INPUTS  y=9.1
# ══════════════════════════════════════════════════════════════════════════════
R1 = 9.1
zone_rect(ax, cx=7.0, cy=R1, w=12.4, h=1.5,
          label="Untrusted Input Boundary",
          fc=C_INPUT_Z, ec=C_INPUT, lw=2.0, alpha=0.35)

rbox(ax, 1.4, R1, 2.4, 1.1, "xlsx / User Input",   "account IDs, names",    C_INPUT, "#BF6A00")
rbox(ax, 4.0, R1, 2.4, 1.1, "GA SOS Scrape",        "entity_type, date",     C_INPUT, "#BF6A00")
rbox(ax, 6.6, R1, 2.4, 1.1, "DuckDuckGo Search",    "URL candidates",        C_INPUT, "#BF6A00")
rbox(ax, 9.2, R1, 2.4, 1.1, "Website Page Fetch",   "raw HTML text",         C_INPUT, "#BF6A00")
rbox(ax, 15.1, R1, 2.8, 1.1, "Reviewer Decision",   "approve / reject",      C_INPUT, "#BF6A00")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 2  CLAUDE LLM + ANTHROPIC API + CONTROL 1  y=6.9
# ══════════════════════════════════════════════════════════════════════════════
R2 = 6.9

# Control 1 zone (right half of canvas)
zone_rect(ax, cx=11.6, cy=R2, w=7.6, h=2.0,
          label="Control 1: Injection Sanitizer",
          fc="#E3F2FD", ec=C_C1_EC, lw=2.0, alpha=0.45)

ax.text(11.6, R2+0.38, "Layer 1: Strip 18 zero-width Unicode chars (NFC normalization)",
        ha="center", va="center", fontsize=8, color=C_C1_EC, zorder=4)
ax.text(11.6, R2-0.02, "Layer 2: 14 regex patterns → [INJECTION_BLOCKED]",
        ha="center", va="center", fontsize=8, color=C_C1_EC, zorder=4)
ax.text(11.6, R2-0.42, "Layer 3: Wrap in <web_content> XML tags",
        ha="center", va="center", fontsize=8, color=C_C1_EC, zorder=4)

# Claude LLM box
rbox(ax, 3.0, R2, 4.2, 1.6, "Claude LLM",
     "claude-haiku-4-5\nPass A · Pass B · Web Consensus",
     C_LLM, "#005046", fontsize=10.5, subfontsize=8.5)

# Anthropic API — to the right of LLM, same row
rbox(ax, 7.5, R2, 2.6, 1.3, "Anthropic API",
     "Outbound HTTPS only", C_API, "#0D47A1", fontsize=9)

# LLM ↔ API
harrow(ax, x0=5.1, y=R2+0.2, x1=6.2, c=C_API, lw=1.4, lbl="request")
harrow(ax, x0=6.2, y=R2-0.2, x1=5.1, c=C_API, lw=1.4, lbl="response")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 3  CONTROL 3 + CONFIDENCE GATE + REVIEW  y=4.8
# ══════════════════════════════════════════════════════════════════════════════
R3 = 4.8

zone_rect(ax, cx=2.5, cy=R3, w=4.2, h=1.9,
          label="Control 3: Output Validation",
          fc="#F3E5F5", ec=C_C3_EC, lw=2.0, alpha=0.45)
ax.text(2.5, R3,
        "validate_extracted_value()\nphone, email, website\nzip, state, date",
        ha="center", va="center", fontsize=8.5, color=C_C3_EC, zorder=4,
        multialignment="center")

rbox(ax, 7.5, R3, 3.2, 1.4, "Confidence Gate",
     "threshold ≥ 0.80", C_GATE, "#263238", fontsize=10)

rbox(ax, 13.0, R3, 3.4, 1.4, "Human Review Queue",
     "review_queue in SQLite", C_REVIEW, "#455A64", fontsize=10)

# ══════════════════════════════════════════════════════════════════════════════
# ROW 4  CONTROL 2 PII MASKING  y=3.1
# ══════════════════════════════════════════════════════════════════════════════
R4 = 3.1
zone_rect(ax, cx=8.5, cy=R4, w=16.6, h=1.1,
          label="Control 2: PII Masking — mask_pii_for_log() applied inside log_event()",
          fc="#E8F5E9", ec=C_C2_EC, lw=2.0, alpha=0.45)
ax.text(8.5, R4-0.08,
        "phone: (706) 555-1234  →  ***-1234     "
        "email: info@acme.com  →  ***@acme.com     "
        "name: John S  →  J***",
        ha="center", va="center", fontsize=9, color=C_C2_EC, zorder=4,
        fontfamily="monospace")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 5  SQLITE + UI  y=1.5
# ══════════════════════════════════════════════════════════════════════════════
R5 = 1.6
rbox(ax, 4.5, R5, 6.0, 2.2, "enrichment.db  (SQLite)",
     "accounts · run_log · review_queue\npending_events\nSENSITIVE DATA STORE",
     C_SQLITE, "#E65100", fontsize=10, subfontsize=8.5)

rbox(ax, 13.0, R5, 6.0, 2.2, "Streamlit UI / CLI",
     "Enrichment dashboard\nReview interface · Resume & event polling",
     C_UI, "#880E4F", fontsize=10, subfontsize=8.5)

# ══════════════════════════════════════════════════════════════════════════════
# ARROWS
# ══════════════════════════════════════════════════════════════════════════════

# -- Row 1 → Row 2 (untrusted data into LLM and Control 1) --
# Website Page Fetch → Control 1 (stage 4)
varrow(ax, x=9.2, y0=R1-0.55, y1=R2+1.0, c=C_C1_EC, lw=1.5, lbl="scraped HTML")
# Data sources → LLM
L_vh(ax, x0=4.0, y0=R1-0.55, x1=2.4, y1=R2+0.8, c="#999", lw=1.2, lbl="SOS data")
L_vh(ax, x0=6.6, y0=R1-0.55, x1=3.0, y1=R2+0.8, c="#999", lw=1.2)
varrow(ax, x=1.4, y0=R1-0.55, y1=R2+0.8, c="#999", lw=1.2, lbl="account seed")

# Control 1 → LLM (sanitized + wrapped)
harrow(ax, x0=7.8, y=R2, x1=5.1, c=C_C1_EC, lw=1.6, lbl="sanitized + wrapped")

# -- Row 2 → Row 3 --
# LLM → Control 3
varrow(ax, x=3.0, y0=R2-0.8, y1=R3+0.95, c=C_C3_EC, lw=1.5, lbl="extracted fields")
# Control 3 → Confidence Gate
harrow(ax, x0=4.6, y=R3, x1=5.9, c=C_C3_EC, lw=1.5, lbl="valid fields only")

# -- Row 3 → Review / Gate --
# Gate → Human Review Queue (< 0.80)
harrow(ax, x0=9.1, y=R3, x1=11.3, c=C_REVIEW, lw=1.4, lbl="< 0.80 → review")
# Reviewer Decision → Human Review Queue
L_vh(ax, x0=15.1, y0=R1-0.55, x1=13.0, y1=R3+0.7, c="#999", lw=1.2, lbl="approved")

# -- Row 3 → Row 4 → Row 5 (auto-apply path) --
# Gate → PII Masking zone → SQLite
varrow(ax, x=7.5, y0=R3-0.7, y1=R4+0.55, c=C_C2_EC, lw=1.5, lbl="≥ 0.80 auto-apply")
varrow(ax, x=5.5, y0=R4-0.55, y1=R5+1.1, c=C_SQLITE, lw=1.5, lbl="masked events")

# Human Review Queue → PII Masking → SQLite
L_hv(ax, x0=13.0, y0=R3-0.7, x1=9.5, y1=R4+0.55, c=C_C2_EC, lw=1.3, lbl="approved writes")
L_hv(ax, x0=9.5, y0=R4-0.55, x1=4.5, y1=R5+1.1, c=C_SQLITE, lw=1.3)

# -- SQLite ↔ Streamlit UI --
harrow(ax, x0=7.5, y=R5+0.3, x1=10.0, c=C_UI, lw=1.4, lbl="read accounts / queue")
harrow(ax, x0=10.0, y=R5-0.3, x1=7.5, c=C_SQLITE, lw=1.2, lbl="write decision")

# ══════════════════════════════════════════════════════════════════════════════
# LEGEND
# ══════════════════════════════════════════════════════════════════════════════
items = [
    mpatches.Patch(fc=C_INPUT_Z, ec=C_INPUT,  lw=1.4, ls="--", label="Untrusted Input Boundary"),
    mpatches.Patch(fc="#E3F2FD", ec=C_C1_EC,  lw=1.4, ls="--", label="Control 1: Injection Sanitizer"),
    mpatches.Patch(fc="#F3E5F5", ec=C_C3_EC,  lw=1.4, ls="--", label="Control 3: Output Validation"),
    mpatches.Patch(fc="#E8F5E9", ec=C_C2_EC,  lw=1.4, ls="--", label="Control 2: PII Masking"),
    mpatches.Patch(fc=C_SQLITE,  ec="#E65100", lw=1.4,          label="Sensitive data store (SQLite)"),
]
ax.legend(handles=items, loc="lower right", fontsize=7.5,
          framealpha=0.92, ncol=5, bbox_to_anchor=(1.0, 0.0),
          handlelength=1.6, handleheight=1.0)

plt.tight_layout(pad=0.3)
fig.savefig("fig_m4_architecture.png", dpi=180, bbox_inches="tight",
            facecolor="white")
print("Saved fig_m4_architecture.png")
