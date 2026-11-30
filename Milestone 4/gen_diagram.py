"""
Generates fig_m4_architecture.png for the M4 report.
Arial font, larger text, clean orthogonal arrows, no .py file names.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

# Use Arial globally
plt.rcParams["font.family"] = "Arial"
plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]

W, H = 18, 12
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
         fc="#ffffff", ec="#444444", lw=1.8, fontsize=11, subfontsize=9.5):
    rx, ry = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((rx, ry), w, h,
        boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=lw, alpha=0.93, zorder=3))
    ty = cy + (0.22 if sub else 0)
    ax.text(cx, ty, title, ha="center", va="center", fontsize=fontsize,
            fontweight="bold", color=WHITE, zorder=4, multialignment="center",
            fontfamily="Arial")
    if sub:
        ax.text(cx, cy - 0.32, sub, ha="center", va="center",
                fontsize=subfontsize, color=WHITE, zorder=4,
                multialignment="center", style="italic", fontfamily="Arial")


def zone_rect(ax, cx, cy, w, h, label, fc, ec, lw=2.0, ls="--", alpha=0.22):
    rx, ry = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((rx, ry), w, h,
        boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=lw,
        ls=ls, alpha=alpha, zorder=1))
    ax.text(rx + 0.14, ry + h - 0.14, label,
            ha="left", va="top", fontsize=9, color=ec,
            fontweight="bold", zorder=2, fontfamily="Arial")


def harrow(ax, x0, y, x1, c="#555", lw=1.5, lbl=None, dy=0.16):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text((x0+x1)/2, y+dy, lbl, ha="center", va="bottom",
                fontsize=8, color=c, zorder=6, fontfamily="Arial",
                bbox=dict(fc="white", ec="none", pad=0.5))


def varrow(ax, x, y0, y1, c="#555", lw=1.5, lbl=None, dx=0.14):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text(x+dx, (y0+y1)/2, lbl, ha="left", va="center",
                fontsize=8, color=c, zorder=6, fontfamily="Arial",
                bbox=dict(fc="white", ec="none", pad=0.5))


def L_hv(ax, x0, y0, x1, y1, c="#555", lw=1.4, lbl=None):
    """Horizontal then vertical."""
    ax.plot([x0, x1], [y0, y0], color=c, lw=lw, zorder=5)
    ax.annotate("", xy=(x1, y1), xytext=(x1, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text((x0+x1)/2, y0+0.14, lbl, ha="center", va="bottom",
                fontsize=8, color=c, zorder=6, fontfamily="Arial",
                bbox=dict(fc="white", ec="none", pad=0.5))


def L_vh(ax, x0, y0, x1, y1, c="#555", lw=1.4, lbl=None):
    """Vertical then horizontal."""
    ax.plot([x0, x0], [y0, y1], color=c, lw=lw, zorder=5)
    ax.annotate("", xy=(x1, y1), xytext=(x0, y1),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=lw), zorder=5)
    if lbl:
        ax.text(x0+0.14, (y0+y1)/2, lbl, ha="left", va="center",
                fontsize=8, color=c, zorder=6, fontfamily="Arial",
                bbox=dict(fc="white", ec="none", pad=0.5))


# ── Title ───────────────────────────────────────────────────────────────────
ax.text(W/2, H-0.28,
        "M4: Updated Architecture \u2014 Enrichment Pipeline with Security Controls",
        ha="center", va="top", fontsize=14, fontweight="bold",
        color="#1a1a1a", fontfamily="Arial")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 1  UNTRUSTED INPUTS  y=9.9
# ══════════════════════════════════════════════════════════════════════════════
R1 = 9.9
zone_rect(ax, cx=7.3, cy=R1, w=13.0, h=1.6,
          label="Untrusted Input Boundary",
          fc=C_INPUT_Z, ec=C_INPUT, lw=2.2, alpha=0.38)

rbox(ax, 1.4,  R1, 2.4, 1.2, "xlsx / User Input",   "account IDs, names",          C_INPUT, "#BF6A00")
rbox(ax, 4.1,  R1, 2.4, 1.2, "GA SOS Scrape",        "entity_type, date",           C_INPUT, "#BF6A00")
rbox(ax, 6.8,  R1, 2.4, 1.2, "DuckDuckGo Search",    "URL candidates",              C_INPUT, "#BF6A00")
rbox(ax, 9.5,  R1, 2.4, 1.2, "Website Page Fetch",   "raw HTML text",               C_INPUT, "#BF6A00")
rbox(ax, 15.8, R1, 3.0, 1.2, "Reviewer Decision",    "approve / reject / escalate", C_INPUT, "#BF6A00")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 2  CLAUDE LLM + ANTHROPIC API + CONTROL 1  y=7.6
# ══════════════════════════════════════════════════════════════════════════════
R2 = 7.6

# Control 1 zone
zone_rect(ax, cx=12.3, cy=R2, w=8.0, h=2.1,
          label="Control 1: Injection Sanitizer",
          fc="#E3F2FD", ec=C_C1_EC, lw=2.2, alpha=0.48)

ax.text(12.3, R2+0.45, "Layer 1: Strip 18 zero-width Unicode chars (NFC normalization)",
        ha="center", va="center", fontsize=10, color=C_C1_EC, zorder=4, fontfamily="Arial")
ax.text(12.3, R2+0.00, "Layer 2: 14 regex patterns \u2192 [INJECTION_BLOCKED]",
        ha="center", va="center", fontsize=10, color=C_C1_EC, zorder=4, fontfamily="Arial")
ax.text(12.3, R2-0.45, "Layer 3: Wrap in <web_content> XML tags",
        ha="center", va="center", fontsize=10, color=C_C1_EC, zorder=4, fontfamily="Arial")

# Claude LLM
rbox(ax, 3.1, R2, 4.4, 1.7, "Claude LLM",
     "claude-haiku-4-5\nPass A \u00b7 Pass B \u00b7 Web Consensus",
     C_LLM, "#005046", fontsize=12, subfontsize=10)

# Anthropic API — beside LLM
rbox(ax, 7.9, R2, 2.8, 1.4, "Anthropic API",
     "Outbound HTTPS only", C_API, "#0D47A1", fontsize=10, subfontsize=9)

# LLM ↔ API
harrow(ax, x0=5.3, y=R2+0.25, x1=6.5, c=C_API, lw=1.5, lbl="request")
harrow(ax, x0=6.5, y=R2-0.25, x1=5.3, c=C_API, lw=1.5, lbl="response")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 3  CONTROL 3 + CONFIDENCE GATE + REVIEW  y=5.4
# ══════════════════════════════════════════════════════════════════════════════
R3 = 5.4

zone_rect(ax, cx=2.6, cy=R3, w=4.4, h=2.0,
          label="Control 3: Output Validation",
          fc="#F3E5F5", ec=C_C3_EC, lw=2.2, alpha=0.48)
ax.text(2.6, R3,
        "validate_extracted_value()\nphone, email, website\nzip, state, date",
        ha="center", va="center", fontsize=10, color=C_C3_EC, zorder=4,
        multialignment="center", fontfamily="Arial")

rbox(ax, 7.9, R3, 3.4, 1.5, "Confidence Gate",
     "threshold \u2265 0.80", C_GATE, "#263238", fontsize=11, subfontsize=9.5)

rbox(ax, 13.8, R3, 3.6, 1.5, "Human Review Queue",
     "review_queue in SQLite", C_REVIEW, "#455A64", fontsize=11, subfontsize=9.5)

# ══════════════════════════════════════════════════════════════════════════════
# ROW 4  CONTROL 2 PII MASKING  y=3.6
# ══════════════════════════════════════════════════════════════════════════════
R4 = 3.6
zone_rect(ax, cx=9.0, cy=R4, w=17.6, h=1.2,
          label="Control 2: PII Masking \u2014 mask_pii_for_log() applied inside log_event()",
          fc="#E8F5E9", ec=C_C2_EC, lw=2.2, alpha=0.48)
ax.text(9.0, R4-0.08,
        "phone: (706) 555-1234  \u2192  ***-1234          "
        "email: info@acme.com  \u2192  ***@acme.com          "
        "name: John S  \u2192  J***",
        ha="center", va="center", fontsize=10, color=C_C2_EC, zorder=4,
        fontfamily="Arial", fontweight="bold")

# ══════════════════════════════════════════════════════════════════════════════
# ROW 5  SQLITE + UI  y=1.8
# ══════════════════════════════════════════════════════════════════════════════
R5 = 1.8
rbox(ax, 4.6, R5, 6.6, 2.4, "enrichment.db  (SQLite)",
     "accounts \u00b7 run_log \u00b7 review_queue\npending_events\nSENSITIVE DATA STORE",
     C_SQLITE, "#E65100", fontsize=11, subfontsize=9.5)

rbox(ax, 13.8, R5, 6.4, 2.4, "Streamlit UI / CLI",
     "Enrichment dashboard\nReview interface \u00b7 Resume & event polling",
     C_UI, "#880E4F", fontsize=11, subfontsize=9.5)

# ══════════════════════════════════════════════════════════════════════════════
# ARROWS
# ══════════════════════════════════════════════════════════════════════════════

# Website Page Fetch → Control 1
varrow(ax, x=9.5, y0=R1-0.6, y1=R2+1.05, c=C_C1_EC, lw=1.8, lbl="scraped HTML")

# Data sources → LLM
L_vh(ax, x0=4.1, y0=R1-0.6, x1=2.5, y1=R2+0.85, c="#999", lw=1.3, lbl="SOS data")
L_vh(ax, x0=6.8, y0=R1-0.6, x1=3.1, y1=R2+0.85, c="#999", lw=1.3)
varrow(ax, x=1.4, y0=R1-0.6, y1=R2+0.85, c="#999", lw=1.3, lbl="account seed")

# Control 1 → LLM
harrow(ax, x0=8.3, y=R2, x1=5.3, c=C_C1_EC, lw=1.8, lbl="sanitized + wrapped")

# LLM → Control 3
varrow(ax, x=3.1, y0=R2-0.85, y1=R3+1.0, c=C_C3_EC, lw=1.8, lbl="extracted fields")

# Control 3 → Confidence Gate
harrow(ax, x0=4.8, y=R3, x1=6.2, c=C_C3_EC, lw=1.8, lbl="valid fields only")

# Gate → Human Review Queue
harrow(ax, x0=9.6, y=R3, x1=12.0, c=C_REVIEW, lw=1.6, lbl="< 0.80 \u2192 review")

# Reviewer Decision → Human Review Queue
L_vh(ax, x0=15.8, y0=R1-0.6, x1=13.8, y1=R3+0.75, c="#999", lw=1.3, lbl="decision")

# Gate → PII Masking
varrow(ax, x=7.9, y0=R3-0.75, y1=R4+0.6, c=C_C2_EC, lw=1.8, lbl="\u2265 0.80 auto-apply")

# PII Masking → SQLite
varrow(ax, x=5.5, y0=R4-0.6, y1=R5+1.2, c=C_SQLITE, lw=1.6, lbl="masked log events")

# Human Review Queue → PII Masking
L_hv(ax, x0=13.8, y0=R3-0.75, x1=10.0, y1=R4+0.6, c=C_C2_EC, lw=1.4, lbl="approved writes")
L_hv(ax, x0=10.0, y0=R4-0.6, x1=4.6, y1=R5+1.2, c=C_SQLITE, lw=1.4)

# SQLite ↔ Streamlit UI
harrow(ax, x0=7.9, y=R5+0.4, x1=10.6, c=C_UI, lw=1.6, lbl="read accounts / queue")
harrow(ax, x0=10.6, y=R5-0.3, x1=7.9, c=C_SQLITE, lw=1.4, lbl="write decision")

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
leg = ax.legend(handles=items, loc="lower right", fontsize=9,
                framealpha=0.93, ncol=5, bbox_to_anchor=(1.0, 0.0),
                handlelength=1.8, handleheight=1.1,
                prop={"family": "Arial", "size": 9})

plt.tight_layout(pad=0.3)
fig.savefig("fig_m4_architecture.png", dpi=180, bbox_inches="tight",
            facecolor="white")
print("Saved fig_m4_architecture.png")
