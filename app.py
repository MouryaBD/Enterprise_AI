"""
Streamlit UI — Business Account Enrichment Pipeline
Run with: streamlit run app.py
"""
import os, sys, json, uuid, datetime, sqlite3, io, secrets
sys.path.insert(0, os.path.dirname(__file__))
import config, db
import streamlit as st
import pandas as pd


def _fmt_ts(iso: str, show_date: bool = False) -> str:
    """Convert a UTC ISO-8601 string to local time. Shows 'Dec 3, 12:37 AM' or '12:37 AM'."""
    if not iso or iso == '—':
        return '—'
    try:
        s = iso[:19]  # strip microseconds / tz suffix
        dt_utc = datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.timezone.utc)
        dt_local = dt_utc.astimezone()
        today = datetime.datetime.now().date()
        if show_date or dt_local.date() != today:
            return dt_local.strftime("%b %-d, %-I:%M %p")
        return dt_local.strftime("%-I:%M %p")
    except Exception:
        return iso[:19]

st.set_page_config(page_title="Enrichment Pipeline", layout="wide", initial_sidebar_state="expanded")

# ── DB must be initialised before anything touches it ────────────────────
db.create_db()

# ── Session defaults ──────────────────────────────────────────────────────
for k, v in [("logged_in", False), ("user", None), ("theme", "light"), ("api_key", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── Restore login from URL param on refresh (SQLite-backed) ──────────────
if not st.session_state["logged_in"]:
    _tok = st.query_params.get("sid")
    if _tok:
        _sdata = db.load_session(_tok)
        if _sdata:
            st.session_state["logged_in"] = True
            st.session_state["user"]      = _sdata["user"]
            st.session_state["theme"]     = _sdata.get("theme", "light")
            if _sdata.get("api_key"):
                st.session_state["api_key"] = _sdata["api_key"]

# Restore key: session_state → os.environ (survives Streamlit reruns within same process)
def _save_key():
    raw = st.session_state.get("_api_key_widget", "").strip()
    if raw:
        os.environ["ANTHROPIC_API_KEY"] = raw
        st.session_state["api_key"] = raw

_stored = st.session_state.get("api_key", "").strip()
if _stored:
    os.environ["ANTHROPIC_API_KEY"] = _stored

api_set = bool(os.environ.get("ANTHROPIC_API_KEY"))

# ── Users store (pilot — extend with DB auth for production) ──────────────
USERS = {
    "admin":   {"password": "admin123",    "name": "Mourya",        "role": "Administrator", "initials": "MB"},
    "analyst": {"password": "analyst123",  "name": "Data Analyst",  "role": "Analyst",       "initials": "DA"},
    "viewer":  {"password": "viewer123",   "name": "Read Only",     "role": "Viewer",        "initials": "RO"},
}

# ══════════════════════════════════════════════════════════════════════════
# THEME
# ══════════════════════════════════════════════════════════════════════════
def _theme():
    is_dark = st.session_state["theme"] == "dark"
    return {
        "dark":       is_dark,
        "bg":         "#09090B"  if is_dark else "#FFFFFF",
        "sidebar_bg": "#0C0C0E"  if is_dark else "#FFFFFF",
        "surface":    "#111113"  if is_dark else "#FFFFFF",
        "surface2":   "#18181B"  if is_dark else "#F9F9F9",
        "border":     "#27272A"  if is_dark else "#E4E4E7",
        "border2":    "#3F3F46"  if is_dark else "#D4D4D8",
        "text1":      "#FAFAFA"  if is_dark else "#111827",
        "text2":      "#A1A1AA"  if is_dark else "#374151",
        "text3":      "#71717A"  if is_dark else "#4B5563",
        "text4":      "#52525B"  if is_dark else "#6B7280",
        "nav_text":   "#71717A"  if is_dark else "#374151",
        "accent":     "#3B82F6",
        "green":      "#22C55E",
        "yellow":     "#EAB308",
        "red":        "#EF4444",
        "input_bg":   "#18181B"  if is_dark else "#FFFFFF",
        "hover":      "rgba(255,255,255,0.05)" if is_dark else "rgba(0,0,0,0.05)",
        "active_nav": "rgba(255,255,255,0.08)" if is_dark else "rgba(59,130,246,0.1)",
        "badge_text_dark": is_dark,
    }

def inject_css(T):
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*, html, body, [class*="css"] {{ font-family: 'Inter', system-ui, sans-serif; }}
.stApp {{ background: {T['bg']}; }}
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding: 32px 40px 48px; max-width: 100%; }}

/* ── Top accent stripe ───────────────────────────────────────── */
.stApp::before {{
    content: '';
    display: block;
    position: fixed;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #3B82F6 0%, #6366F1 50%, #8B5CF6 100%);
    z-index: 9999;
}}

/* ── Sidebar ─────────────────────────────────────────────────── */
[data-testid="stSidebar"] {{
    background: {T['sidebar_bg']};
    border-right: 1px solid {T['border']};
    min-width: 240px !important; max-width: 240px !important;
}}
[data-testid="stSidebar"] > div {{ padding: 0 !important; }}
[data-testid="stSidebar"] section {{ padding: 0 !important; }}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] .stRadio > label {{
    display: none !important;
}}
[data-testid="stSidebar"] .stRadio {{ margin: 0 !important; }}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] {{ gap: 2px !important; }}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label {{
    display: flex !important; align-items: center !important;
    padding: 9px 18px !important; margin: 0 !important;
    border-radius: 0 !important; border: none !important;
    color: {T['nav_text']} !important; background: transparent !important;
    font-size: 0.85rem !important; font-weight: 500 !important;
    cursor: pointer !important; transition: all 0.12s ease !important;
    border-left: 2px solid transparent !important;
}}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:hover {{
    color: {T['text1']} !important; background: {T['hover']} !important;
    border-left-color: {T['border2']} !important;
}}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:has(input:checked) {{
    color: {T['accent']} !important; background: {T['active_nav']} !important;
    border-left: 2px solid {T['accent']} !important; padding-left: 16px !important;
    font-weight: 600 !important;
}}
[data-testid="stSidebar"] .stRadio input[type="radio"] {{ display: none !important; }}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label > div:first-child {{ display: none !important; }}

[data-testid="stSidebar"] .stTextInput input {{
    background: {T['input_bg']} !important; border: 1px solid {T['border2']} !important;
    border-radius: 8px !important; color: {T['text1']} !important; font-size: 0.82rem !important;
}}
[data-testid="stSidebar"] .stTextInput label {{ display: none !important; }}

/* ── Default buttons ─────────────────────────────────────────── */
.stButton > button {{
    background: {T['surface2']} !important; color: {T['text2']} !important;
    border: 1px solid {T['border2']} !important; border-radius: 8px !important;
    font-size: 0.83rem !important; font-weight: 500 !important;
    padding: 7px 16px !important; transition: all 0.14s ease !important;
    box-shadow: none !important; letter-spacing: -0.1px !important;
}}
.stButton > button:hover {{
    background: {T['surface']} !important; color: {T['text1']} !important;
    border-color: {T['accent']} !important;
    box-shadow: 0 0 0 1px {T['accent']}40 !important;
}}

/* ── Primary buttons (type="primary") ───────────────────────── */
.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
    color: #FFFFFF !important; border: none !important;
    box-shadow: 0 4px 14px rgba(59,130,246,0.32) !important;
    font-weight: 600 !important;
}}
.stButton > button[kind="primary"]:hover {{
    background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
    box-shadow: 0 8px 24px rgba(59,130,246,0.44) !important;
    transform: translateY(-1px) !important;
    border: none !important;
}}
.stButton > button[kind="primary"]:active {{
    transform: translateY(0) !important;
}}

/* ── Inputs & selects ────────────────────────────────────────── */
.stTextInput input, .stSelectbox > div > div {{
    background: {T['input_bg']} !important; border: 1.5px solid {T['border2']} !important;
    border-radius: 8px !important; color: {T['text1']} !important; font-size: 0.85rem !important;
    transition: border-color 0.15s, box-shadow 0.15s !important;
}}
.stTextInput input:focus, .stSelectbox > div > div:focus-within {{
    border-color: {T['accent']} !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
}}
.stTextInput label {{ font-size: 0.75rem !important; color: {T['text4']} !important; font-weight: 600 !important; letter-spacing: 0.3px !important; }}
.stSelectbox label {{ font-size: 0.75rem !important; color: {T['text4']} !important; font-weight: 600 !important; letter-spacing: 0.3px !important; }}

/* ── Expanders (Streamlit 1.4x uses details/summary) ────────── */
[data-testid="stExpander"] {{
    border: 1px solid {T['border']} !important;
    border-radius: 10px !important;
    overflow: hidden !important;
    margin-bottom: 12px !important;
    background: {T['surface']} !important;
}}
[data-testid="stExpander"] summary {{
    background: {T['surface']} !important;
    color: {T['text1']} !important;
    font-size: 0.86rem !important;
    font-weight: 600 !important;
    padding: 14px 18px !important;
    cursor: pointer !important;
    list-style: none !important;
    transition: background 0.12s !important;
    border-radius: 10px !important;
}}
[data-testid="stExpander"] summary:hover {{
    background: {T['surface2']} !important;
}}
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary div {{
    color: {T['text1']} !important;
    font-weight: 600 !important;
}}
[data-testid="stExpander"] summary svg {{
    color: {T['text3']} !important;
    fill: {T['text3']} !important;
}}
[data-testid="stExpanderDetails"] {{
    background: {T['surface']} !important;
    border-top: 1px solid {T['border']} !important;
    padding: 20px !important;
}}
/* Legacy selectors for older Streamlit versions */
.streamlit-expanderHeader {{
    background: {T['surface']} !important; border: 1px solid {T['border']} !important;
    border-radius: 10px 10px 0 0 !important; color: {T['text1']} !important;
    font-size: 0.86rem !important; font-weight: 600 !important; padding: 14px 18px !important;
}}
.streamlit-expanderContent {{
    background: {T['surface']} !important; border: 1px solid {T['border']} !important;
    border-top: none !important; border-radius: 0 0 10px 10px !important; padding: 20px !important;
}}

/* ── Alerts ──────────────────────────────────────────────────── */
.stAlert {{ border-radius: 8px !important; font-size: 0.84rem !important; }}
div[data-testid="stAlert"] {{ border-radius: 8px !important; }}

/* ── Download button ─────────────────────────────────────────── */
[data-testid="stDownloadButton"] > button {{
    background: {T['surface']} !important; border: 1.5px solid {T['border2']} !important;
    color: {T['text2']} !important; border-radius: 8px !important;
    font-size: 0.83rem !important; font-weight: 500 !important; padding: 7px 16px !important;
    transition: all 0.14s !important;
}}
[data-testid="stDownloadButton"] > button:hover {{
    border-color: {T['accent']} !important; color: {T['accent']} !important;
    background: {T['surface2']} !important;
}}

/* ── Spinner ─────────────────────────────────────────────────── */
.stSpinner > div {{ border-top-color: {T['accent']} !important; }}

/* ── Scrollbar ───────────────────────────────────────────────── */
::-webkit-scrollbar {{ width: 5px; height: 5px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: {T['border2']}; border-radius: 3px; }}

/* ── Table row hover ─────────────────────────────────────────── */
tbody tr {{ transition: background 0.1s; }}
tbody tr:hover td {{ background: {T['hover']} !important; }}

/* ── Chart transparent ───────────────────────────────────────── */
[data-testid="stArrowVegaLiteChart"] {{ background: transparent !important; }}
.js-plotly-plot, .plotly {{ background: transparent !important; }}
.svg-container {{ background: transparent !important; }}

/* ── Light-mode overrides ────────────────────────────────────── */
{'div[style*="background:#FFFFFF"], div[style*="background:#F9F9F9"] { color: #111827 !important; }' if not T['dark'] else ''}
[data-testid="stSidebar"] * {{ color: inherit; }}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] div {{ color: inherit; }}
[data-testid="stSidebar"] .streamlit-expanderHeader {{ color: {T['text2']} !important; }}

/* ── Column gaps ─────────────────────────────────────────────── */
[data-testid="stHorizontalBlock"] {{ gap: 16px !important; }}
</style>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
# UI HELPERS
# ══════════════════════════════════════════════════════════════════════════
def card(T, content, padding="22px 26px"):
    shadow = "0 2px 8px rgba(0,0,0,0.25),0 1px 2px rgba(0,0,0,0.15)" if T["dark"] else "0 1px 4px rgba(0,0,0,0.07),0 1px 2px rgba(0,0,0,0.04)"
    return (f'<div style="background:{T["surface"]};border:1px solid {T["border"]};border-radius:12px;'
            f'padding:{padding};margin-bottom:18px;box-shadow:{shadow}">{content}</div>')

def section_label(T, text):
    return (f'<div style="font-size:0.65rem;font-weight:700;text-transform:uppercase;'
            f'letter-spacing:1px;color:{T["text4"]};margin-bottom:16px">{text}</div>')

def page_title(T, text, sub=""):
    s = f'<div style="font-size:0.83rem;font-weight:400;color:{T["text3"]};margin-top:4px">{sub}</div>' if sub else ""
    return (f'<div style="margin-bottom:30px;padding-bottom:20px;border-bottom:1px solid {T["border"]}">'
            f'<h1 style="margin:0;font-size:1.7rem;font-weight:800;color:{T["text1"]};letter-spacing:-0.6px;line-height:1.1">'
            f'{text}</h1>{s}</div>')

def kpi(T, label, value, sub="", sub_color=None, top_color=None):
    sub_c = sub_color or T["text4"]
    top_c = top_color or T["border2"]
    shadow = "0 2px 8px rgba(0,0,0,0.2)" if T["dark"] else "0 1px 4px rgba(0,0,0,0.06)"
    return (f'<div style="background:{T["surface"]};border:1px solid {T["border"]};'
            f'border-top:3px solid {top_c};border-radius:12px;padding:22px 24px;flex:1;min-width:0;'
            f'box-shadow:{shadow}">'
            f'<div style="font-size:0.63rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;'
            f'color:{T["text4"]};margin-bottom:12px">{label}</div>'
            f'<div style="font-size:2.1rem;font-weight:800;color:{T["text1"]};line-height:1;margin-bottom:6px;letter-spacing:-0.5px">{value}</div>'
            f'<div style="font-size:0.76rem;color:{sub_c};font-weight:500">{sub}</div></div>')

def kpi_row(*cards):
    return f'<div style="display:flex;gap:14px;margin-bottom:22px">{"".join(cards)}</div>'

def badge(T, text, kind="gray"):
    _dark = T["dark"]
    styles = {
        "green":  ("#14532D" if _dark else "#DCFCE7", "#4ADE80" if _dark else "#16A34A", "#166534" if _dark else "#BBF7D0"),
        "blue":   ("#1E3A5F" if _dark else "#DBEAFE", "#60A5FA" if _dark else "#2563EB", "#1D4ED8" if _dark else "#BFDBFE"),
        "yellow": ("#422006" if _dark else "#FEF9C3", "#FCD34D" if _dark else "#CA8A04", "#78350F" if _dark else "#FEF08A"),
        "red":    ("#450A0A" if _dark else "#FEE2E2", "#F87171" if _dark else "#DC2626", "#7F1D1D" if _dark else "#FECACA"),
        "gray":   ("#18181B" if _dark else "#F4F4F5", "#71717A" if _dark else "#52525B", "#3F3F46" if _dark else "#E4E4E7"),
        "purple": ("#2E1065" if _dark else "#F3E8FF", "#C084FC" if _dark else "#9333EA", "#6B21A8" if _dark else "#E9D5FF"),
    }
    bg, fg, border = styles.get(kind, styles["gray"])
    return (f'<span style="display:inline-flex;align-items:center;font-size:0.68rem;font-weight:600;'
            f'padding:2px 8px;border-radius:4px;background:{bg};color:{fg};border:1px solid {border};'
            f'letter-spacing:0.3px;white-space:nowrap;text-transform:uppercase">{text}</span>')

STATUS_KIND = {"pending":"blue","in_progress":"yellow","enriched":"green","needs_review":"yellow","failed":"red"}
RUN_KIND    = {"pending":"blue","running":"yellow","awaiting_review":"yellow","approved":"green",
               "rejected":"red","escalated":"red","failed":"red"}
EVENT_KIND  = {"approved":"green","auto_applied":"green","stage_complete":"blue","stage_skipped":"gray",
               "review_requested":"yellow","run_failed":"red","rejected":"red","escalated":"red",
               "timed_out":"red","security_injection_blocked":"red","security_validation_rejected":"red"}

def pill(T, text):
    return (f'<span style="font-family:ui-monospace,monospace;font-size:0.72rem;color:{T["accent"]};'
            f'background:rgba(59,130,246,0.1);padding:2px 7px;border-radius:4px;white-space:nowrap">{text}</span>')

def tbl_header(T, *cols):
    ths = "".join(
        f'<th style="text-align:{c[1] if len(c)>1 else "left"};font-size:0.65rem;font-weight:600;'
        f'text-transform:uppercase;letter-spacing:0.7px;color:{T["text4"]};padding:9px 12px;'
        f'border-bottom:1px solid {T["border"]};white-space:nowrap">{c[0]}</th>'
        for c in [(c,) if isinstance(c, str) else c for c in cols]
    )
    return f'<thead><tr>{ths}</tr></thead>'

def tbl_cell(T, content, align="left", style=""):
    return (f'<td style="text-align:{align};padding:11px 14px;'
            f'border-bottom:1px solid {T["border"]};vertical-align:middle;{style}">{content}</td>')

def field_block(T, label, value, locked=False):
    lock_badge = f'<span style="font-size:0.58rem;background:{T["accent"]}20;color:{T["accent"]};border:1px solid {T["accent"]}40;border-radius:3px;padding:1px 5px;margin-left:6px;font-weight:700">LOCKED</span>' if locked else ""
    color = T["text1"] if value else T["border2"]
    display = value or "—"
    return (f'<div style="background:{T["surface2"]};border:1px solid {T["border"]};border-radius:8px;'
            f'padding:11px 14px;margin-bottom:8px;transition:border-color 0.1s">'
            f'<div style="font-size:0.61rem;font-weight:700;text-transform:uppercase;letter-spacing:0.7px;'
            f'color:{T["text4"]};margin-bottom:4px;display:flex;align-items:center">{label}{lock_badge}</div>'
            f'<div style="font-size:0.83rem;color:{color};word-break:break-all;font-weight:{"500" if value else "400"}">{display}</div></div>')

def dot(T, color, label):
    return (f'<div style="display:flex;align-items:center;gap:7px;margin-bottom:4px">'
            f'<div style="width:5px;height:5px;border-radius:50%;background:{color};flex-shrink:0"></div>'
            f'<span style="font-size:0.72rem;color:{T["text4"]}">{label}</span></div>')


# ══════════════════════════════════════════════════════════════════════════
# DB HELPERS
# ══════════════════════════════════════════════════════════════════════════
def _conn():
    c = sqlite3.connect(config.DB_PATH); c.row_factory = sqlite3.Row; return c

def get_accounts():
    with _conn() as c: return [dict(r) for r in c.execute("SELECT * FROM accounts ORDER BY business_name")]

def get_runs():
    with _conn() as c: return [dict(r) for r in c.execute("SELECT * FROM runs ORDER BY created_at DESC")]

def enqueue_pending():
    aids = db.get_pending_accounts()
    if not aids: return 0
    with _conn() as c:
        n = 0
        for aid in aids:
            if not c.execute("SELECT 1 FROM pending_events WHERE account_id=? AND processed=0",(aid,)).fetchone():
                c.execute("INSERT INTO pending_events VALUES(?,?,?,?,0)",
                          [str(uuid.uuid4()),aid,"new_enrichment_request",datetime.datetime.utcnow().isoformat()])
                n += 1
        c.commit()
    return n

def excel_export(accounts: list) -> bytes:
    df = pd.DataFrame(accounts)
    cols = ["account_id","business_name","phone","email","website","address","city","state",
            "zip","entity_type","date_established","principal_name","principal_title",
            "num_employees","business_description","enrichment_status","enriched_at"]
    df = df[[c for c in cols if c in df.columns]]
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="Accounts")
    return buf.getvalue()


# ══════════════════════════════════════════════════════════════════════════
# LOGIN PAGE
# ══════════════════════════════════════════════════════════════════════════
def show_login():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    *, html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }

    .stApp { background: #EDF2F7 !important; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 0 !important; max-width: 100% !important; }

    /* Form is the card — styles everything including widgets inside it */
    [data-testid="stForm"] {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 20px !important;
        padding: 48px 44px 40px !important;
        box-shadow: 0 4px 32px rgba(0,0,0,0.09), 0 1px 4px rgba(0,0,0,0.04) !important;
        position: relative !important;
        overflow: hidden !important;
    }
    /* Gradient accent bar at top of card */
    [data-testid="stForm"]::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: linear-gradient(90deg, #3B82F6 0%, #6366F1 50%, #8B5CF6 100%);
    }

    /* Light-theme inputs */
    .stTextInput input {
        background: #F8FAFC !important;
        border: 1.5px solid #E2E8F0 !important;
        border-radius: 10px !important;
        color: #1A202C !important;
        font-size: 0.9rem !important;
        height: 44px !important;
        transition: border-color 0.15s, box-shadow 0.15s !important;
    }
    .stTextInput input:focus {
        border-color: #3B82F6 !important;
        background: #FFFFFF !important;
        box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
        outline: none !important;
    }
    .stTextInput input::placeholder { color: #A0AEC0 !important; }
    .stTextInput label {
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        color: #4A5568 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }

    /* Full-width blue submit button */
    .stFormSubmitButton > button {
        width: 100% !important;
        background: #3B82F6 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-size: 0.92rem !important;
        font-weight: 700 !important;
        height: 46px !important;
        box-shadow: 0 4px 14px rgba(59,130,246,0.35) !important;
        transition: all 0.2s ease !important;
        letter-spacing: -0.1px !important;
    }
    .stFormSubmitButton > button:hover {
        background: #2563EB !important;
        box-shadow: 0 8px 24px rgba(59,130,246,0.45) !important;
        transform: translateY(-1px) !important;
    }
    .stFormSubmitButton > button:active { transform: translateY(0) !important; }
    .stAlert { border-radius: 10px !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div style="height:8vh"></div>', unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        with st.form("login_form"):
            st.markdown("""
            <div style="text-align:center; margin-bottom:30px">
              <div style="font-size:2rem; font-weight:800; color:#1A202C; letter-spacing:-0.8px; line-height:1.1">
                Enrichment Pipeline
              </div>
              <div style="font-size:0.8rem; color:#A0AEC0; margin-top:8px; font-weight:500;">
                Athens, GA
              </div>
              <div style="height:1px; background:#EDF2F7; margin-top:26px;"></div>
            </div>
            """, unsafe_allow_html=True)

            username = st.text_input("Username", placeholder="Enter your username", key="login_user")
            st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pass")
            st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

            submitted = st.form_submit_button("Sign in", use_container_width=True)

            if submitted:
                user = USERS.get(username)
                if user and user["password"] == password:
                    udata = {"username": username, **{k: v for k, v in user.items() if k != "password"}}
                    tok = secrets.token_urlsafe(32)
                    db.save_session(tok, {"user": udata, "theme": "light", "api_key": ""})
                    st.session_state["logged_in"] = True
                    st.session_state["user"] = udata
                    st.query_params["sid"] = tok
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        st.markdown("""
        <div style="text-align:center; margin-top:16px;">
          <span style="font-size:0.7rem; color:#CBD5E0;">admin &nbsp;/&nbsp; admin123</span>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
# GUARD: show login if not authenticated
# ══════════════════════════════════════════════════════════════════════════
if not st.session_state["logged_in"]:
    show_login()
    st.stop()


# ══════════════════════════════════════════════════════════════════════════
# MAIN APP (authenticated)
# ══════════════════════════════════════════════════════════════════════════
T   = _theme()
U   = st.session_state["user"]
inject_css(T)

# ── SIDEBAR ───────────────────────────────────────────────────────────────
with st.sidebar:
    # Brand
    st.markdown(f"""
    <div style="padding:16px 18px 14px;border-bottom:1px solid {T['border']}">
      <div style="font-size:1.15rem;font-weight:800;color:{T['text1']};letter-spacing:-0.5px;line-height:1.1">Enrichment Pipeline</div>
      <div style="font-size:0.7rem;color:{T['text4']};margin-top:3px;font-weight:500">Athens, GA</div>
    </div>
    <div style="height:6px"></div>
    """, unsafe_allow_html=True)

    page = st.radio("Navigation", ["Dashboard","Accounts","Run Enrichment","Review Queue","Run Logs"],
                    label_visibility="collapsed")

    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:8px 16px"></div>', unsafe_allow_html=True)

    # API key — on_change applies immediately without a button click
    st.markdown(f'<div style="padding:0 16px 4px;font-size:0.68rem;font-weight:600;text-transform:uppercase;letter-spacing:0.6px;color:{T["text4"]}">API Key</div>', unsafe_allow_html=True)
    if not api_set:
        st.text_input("API Key", type="password", placeholder="Paste sk-ant-… and press Enter",
                      label_visibility="collapsed", key="_api_key_widget", on_change=_save_key)
        st.markdown(f'<div style="padding:2px 16px 8px;font-size:0.7rem;color:{T["text4"]}">Press Enter to apply</div>', unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="padding:0 16px 10px">
          <div style="display:flex;align-items:center;gap:6px">
            <div style="width:6px;height:6px;border-radius:50%;background:{T['green']}"></div>
            <span style="font-size:0.76rem;color:{T['green']};font-weight:500">Connected</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # Status
    st.markdown(
        f'<div style="padding:0 16px 12px">'
        + dot(T, T["green"] if api_set else T["yellow"], "Live API" if api_set else "Mock mode")
        + dot(T, T["green"],   config.DB_PATH)
        + dot(T, T["accent"],  f"Threshold {config.CONFIDENCE_THRESHOLD}")
        + '</div>',
        unsafe_allow_html=True
    )

    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:0 16px 12px"></div>', unsafe_allow_html=True)

    # Theme toggle
    st.markdown(f'<div style="padding:0 16px 8px;font-size:0.68rem;font-weight:600;text-transform:uppercase;letter-spacing:0.6px;color:{T["text4"]}">Appearance</div>', unsafe_allow_html=True)
    col_a, col_b = st.sidebar.columns(2)
    if col_a.button("Dark",  key="btn_dark",  use_container_width=True):
        st.session_state["theme"] = "dark";  st.rerun()
    if col_b.button("Light", key="btn_light", use_container_width=True):
        st.session_state["theme"] = "light"; st.rerun()

    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:12px 16px 0"></div>', unsafe_allow_html=True)

    # User profile
    st.markdown(f"""
    <div style="padding:14px 16px 20px">
      <div style="display:flex;align-items:center;gap:10px">
        <div style="width:30px;height:30px;border-radius:50%;background:{T['accent']};display:flex;align-items:center;
                    justify-content:center;font-size:0.7rem;font-weight:700;color:#fff;flex-shrink:0">{U['initials']}</div>
        <div style="min-width:0">
          <div style="font-size:0.8rem;font-weight:600;color:{T['text1']};white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{U['name']}</div>
          <div style="font-size:0.68rem;color:{T['text4']}">{U['role']}</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Sign out", key="signout", use_container_width=True):
        _tok = st.query_params.get("sid")
        if _tok:
            db.delete_session(_tok)
        st.query_params.clear()
        st.session_state["logged_in"] = False
        st.session_state["user"]      = None
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════
# PAGE — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════
if page == "Dashboard":
    st.markdown(page_title(T, "Dashboard"), unsafe_allow_html=True)

    accounts = get_accounts()
    runs     = get_runs()
    reviews  = db.get_all_pending_reviews()
    total    = len(accounts)
    enriched = sum(1 for a in accounts if a["enrichment_status"] == "enriched")
    pending  = sum(1 for a in accounts if a["enrichment_status"] == "pending")
    failed   = sum(1 for a in accounts if a["enrichment_status"] == "failed")
    pct      = f"{enriched/total*100:.0f}% complete" if total else "—"

    st.markdown(kpi_row(
        kpi(T, "Total Accounts", total,         "Athens, GA pilot"),
        kpi(T, "Enriched",       enriched,       pct,                  T["green"],  T["green"]),
        kpi(T, "Pending",        pending,        "Awaiting pipeline" if pending else "All processed",
            T["yellow"] if pending else T["text4"], T["yellow"] if pending else T["border2"]),
        kpi(T, "Need Review",    len(reviews),   "Action required" if reviews else "Queue clear",
            T["yellow"] if reviews else T["text4"], T["yellow"] if reviews else T["border2"]),
        kpi(T, "Failed",         failed,         "Check logs" if failed else "No failures",
            T["red"] if failed else T["text4"],  T["red"] if failed else T["border2"]),
    ), unsafe_allow_html=True)

    # Field completeness — full width
    rows_html = ""
    if accounts and total:
        for f in config.ALL_FIELDS:
            filled = sum(1 for a in accounts if a.get(f))
            pv = filled / total * 100
            bc = T["green"] if pv >= 80 else T["accent"] if pv >= 40 else T["yellow"]
            rows_html += (f'<tr>'
                          f'<td style="color:{T["text2"]};font-size:0.8rem;padding:5px 0;width:170px;font-weight:500">{f}</td>'
                          f'<td style="color:{T["text1"]};font-size:0.8rem;padding:5px 10px;text-align:right;width:30px;font-weight:600">{filled}</td>'
                          f'<td style="padding:5px 0"><div style="height:5px;background:{T["border"]};border-radius:3px">'
                          f'<div style="height:5px;width:{pv:.0f}%;background:{bc};border-radius:3px;'
                          f'box-shadow:0 0 6px {bc}60"></div></div></td>'
                          f'<td style="color:{bc};font-size:0.72rem;text-align:right;padding:5px 0 5px 10px;width:36px;font-weight:700">{pv:.0f}%</td>'
                          f'</tr>')
    st.markdown(card(T,
        section_label(T, "Field Completeness") +
        f'<table style="width:100%;border-collapse:collapse">{rows_html}</table>'
    ), unsafe_allow_html=True)

    rows_html = ""
    for r in runs[:10]:
        rows_html += (f'<tr>'
                      + tbl_cell(T, pill(T, r['run_id'][:8]+'…'))
                      + tbl_cell(T, r['account_id'], style=f'color:{T["text3"]};font-size:0.82rem')
                      + tbl_cell(T, str(r['stage'])+'/7', 'center', f'color:{T["text4"]};font-size:0.82rem')
                      + tbl_cell(T, badge(T, r['state'], RUN_KIND.get(r['state'],'gray')))
                      + tbl_cell(T, _fmt_ts(r['created_at']), style=f'color:{T["text4"]};font-size:0.74rem')
                      + '</tr>')
    tbl = (f'<table style="width:100%;border-collapse:collapse">'
           + tbl_header(T,"Run ID","Account",("Stage","center"),"Status","Created")
           + f'<tbody>{rows_html}</tbody></table>')
    st.markdown(card(T,
        section_label(T,"Recent Runs") + (tbl if runs else f'<p style="color:{T["text4"]};font-size:0.84rem">No runs yet.</p>')
    ), unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
# PAGE — ACCOUNTS
# ══════════════════════════════════════════════════════════════════════════
elif page == "Accounts":
    st.markdown(page_title(T, "Accounts"), unsafe_allow_html=True)

    accounts = get_accounts()
    if not accounts:
        st.warning("No accounts found.")
        st.code('python import_accounts.py --file "Input example.xlsx"')
        st.stop()

    # Filters + Export
    col1, col2, col3 = st.columns([3, 1.2, 1], gap="medium")
    search        = col1.text_input("Search", placeholder="Search by name or account ID")
    status_filter = col2.selectbox("Status", ["All","pending","enriched","needs_review","failed"])
    with col3:
        st.markdown('<div style="height:24px"></div>', unsafe_allow_html=True)
        st.download_button(
            "Export Excel",
            data=excel_export(accounts),
            file_name=f"accounts_{datetime.date.today()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    filtered = accounts
    if search:
        q = search.lower()
        filtered = [a for a in filtered if
                    q in (a.get("business_name") or "").lower() or
                    q in (a.get("account_id") or "").lower()]
    if status_filter != "All":
        filtered = [a for a in filtered if (a.get("enrichment_status") or "pending") == status_filter]

    nf = len(config.ALL_FIELDS)
    rows_html = ""
    for a in filtered:
        filled = sum(1 for f in config.ALL_FIELDS if a.get(f))
        pv     = filled / nf * 100
        bc     = T["green"] if pv >= 80 else T["accent"] if pv >= 40 else T["yellow"]
        bar    = (f'<div style="display:flex;align-items:center;gap:8px">'
                  f'<div style="width:72px;height:5px;background:{T["border"]};border-radius:3px;flex-shrink:0">'
                  f'<div style="height:5px;width:{pv:.0f}%;background:{bc};border-radius:3px;box-shadow:0 0 5px {bc}50"></div></div>'
                  f'<span style="color:{bc};font-size:0.73rem;font-weight:700">{filled}/{nf}</span></div>')
        rows_html += (f'<tr>'
                      + tbl_cell(T, pill(T, a['account_id'][:12]+'…'))
                      + tbl_cell(T, a.get('business_name') or '—', style=f'color:{T["text1"]};font-weight:500;font-size:0.84rem')
                      + tbl_cell(T, badge(T, a.get('enrichment_status','pending'), STATUS_KIND.get(a.get('enrichment_status','pending'),'gray')))
                      + tbl_cell(T, bar)
                      + tbl_cell(T, _fmt_ts(a.get('enriched_at') or '—'), style=f'color:{T["text4"]};font-size:0.74rem')
                      + '</tr>')

    st.markdown(card(T,
        section_label(T, f"{len(filtered)} of {len(accounts)} accounts") +
        f'<table style="width:100%;border-collapse:collapse">'
        + tbl_header(T,"ID","Business Name","Status","Completeness","Enriched At")
        + f'<tbody>{rows_html}</tbody></table>'
    ), unsafe_allow_html=True)

    # Detail — dropdown shows business name
    if filtered:
        st.markdown(card(T, section_label(T, "Account Detail")), unsafe_allow_html=True)
        selected_acc = st.selectbox(
            "Select account",
            filtered,
            format_func=lambda a: a.get("business_name") or a["account_id"],
        )
        acc = db.get_account(selected_acc["account_id"])
        if acc:
            cols = st.columns(3)
            for i, f in enumerate(config.ALL_FIELDS):
                cols[i % 3].markdown(
                    field_block(T, f, acc.get(f), f in config.LEGAL_FIELDS),
                    unsafe_allow_html=True
                )
            with _conn() as c:
                rh = [dict(r) for r in c.execute(
                    "SELECT run_id,stage,state,created_at FROM runs WHERE account_id=? ORDER BY created_at DESC",
                    (selected_acc["account_id"],)
                )]
            if rh:
                rows_html = "".join(
                    f'<tr>'
                    + tbl_cell(T, pill(T, r['run_id'][:8]+'…'))
                    + tbl_cell(T, str(r['stage'])+'/7','center',f'color:{T["text4"]};font-size:0.82rem')
                    + tbl_cell(T, badge(T, r['state'], RUN_KIND.get(r['state'],'gray')))
                    + tbl_cell(T, _fmt_ts(r['created_at']),'left',f'color:{T["text4"]};font-size:0.74rem')
                    + '</tr>'
                    for r in rh
                )
                st.markdown(card(T,
                    section_label(T,"Run History") +
                    f'<table style="width:100%;border-collapse:collapse">'
                    + tbl_header(T,"Run ID",("Stage","center"),"State","Created")
                    + f'<tbody>{rows_html}</tbody></table>'
                ), unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
# PAGE — RUN ENRICHMENT
# ══════════════════════════════════════════════════════════════════════════
elif page == "Run Enrichment":
    st.markdown(page_title(T, "Run Enrichment"), unsafe_allow_html=True)

    pending_accs = db.get_pending_accounts()
    mode_txt   = "Live — Claude API" if api_set else "Mock — set API key"
    mode_color = T["green"] if api_set else T["yellow"]

    st.markdown(kpi_row(
        kpi(T, "Pending",          len(pending_accs), "Accounts awaiting enrichment", top_color=T["accent"]),
        kpi(T, "Pipeline Mode",    mode_txt,          config.MODEL, mode_color, mode_color),
        kpi(T, "Confidence Gate",  config.CONFIDENCE_THRESHOLD, "Auto-apply threshold"),
    ), unsafe_allow_html=True)

    if not api_set:
        st.warning("API key not set — pipeline runs in mock mode. Enter your Anthropic API key in the sidebar.")

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown(card(T,
            section_label(T, "Run All Pending") +
            f'<p style="color:{T["text3"]};font-size:0.84rem;margin:0 0 0">Process all <strong style="color:{T["text1"]}">{len(pending_accs)}</strong> pending account(s) through the 7-stage enrichment pipeline.</p>'
        ), unsafe_allow_html=True)
        if st.button("Run All Pending", disabled=not pending_accs, key="run_all", type="primary", use_container_width=True):
            with st.spinner("Running pipeline…"):
                n = enqueue_pending()
                from poll_events import poll_events
                poll_events()
            st.success(f"Done — {n} event(s) processed.")
            st.rerun()

        st.markdown(f'<div style="height:12px"></div>', unsafe_allow_html=True)
        st.markdown(card(T,
            section_label(T, "Reset & Re-run") +
            f'<p style="color:{T["text3"]};font-size:0.84rem;margin:0">Already enriched? Reset all accounts to pending and re-run with the live API.</p>'
        ), unsafe_allow_html=True)
        if st.button("Reset All & Re-run", key="reset_all", use_container_width=True):
            with _conn() as c:
                c.execute("UPDATE accounts SET enrichment_status='pending', enriched_at=NULL")
                c.commit()
            with st.spinner("Resetting and running pipeline on all accounts…"):
                n = enqueue_pending()
                from poll_events import poll_events
                poll_events()
            st.success(f"Done — {n} accounts re-processed with live API.")
            st.rerun()

    with col_b:
        all_accs = get_accounts()
        st.markdown(card(T,
            section_label(T, "Run Single Account") +
            f'<p style="color:{T["text3"]};font-size:0.84rem;margin:0">Select an account to run individually through the full pipeline.</p>'
        ), unsafe_allow_html=True)
        sel_acc = st.selectbox("Account", all_accs, key="run_single",
                               format_func=lambda a: a.get("business_name") or a["account_id"])
        st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
        if st.button("Run Selected", key="run_one", type="primary", use_container_width=True):
            sid = sel_acc["account_id"]
            with st.spinner(f"Running {sel_acc.get('business_name', sid)}…"):
                existing = db.check_duplicate_run(sid)
                if existing:
                    st.warning(f"Active run exists: {existing[:8]}…")
                else:
                    run_id = db.create_run(sid)
                    db.update_state(run_id, "running")
                    from pipeline import run_pipeline
                    try:
                        run_pipeline(sid, run_id)
                        final = db.get_run(run_id)
                        st.success(f"Complete — {final['state']} — {run_id[:8]}…")
                    except Exception as e:
                        st.error(f"Failed: {e}")
            st.rerun()

    runs = get_runs()
    if runs:
        rows_html = "".join(
            f'<tr>'
            + tbl_cell(T, pill(T, r['run_id'][:8]+'…'))
            + tbl_cell(T, r['account_id'], style=f'color:{T["text2"]};font-size:0.82rem')
            + tbl_cell(T, str(r['stage'])+'/7','center',f'color:{T["text4"]};font-size:0.82rem')
            + tbl_cell(T, badge(T, r['state'], RUN_KIND.get(r['state'],'gray')))
            + tbl_cell(T, _fmt_ts(r['created_at']), style=f'color:{T["text4"]};font-size:0.74rem')
            + '</tr>'
            for r in runs[:20]
        )
        st.markdown(card(T,
            section_label(T,"Active / Recent Runs") +
            f'<table style="width:100%;border-collapse:collapse">'
            + tbl_header(T,"Run ID","Account",("Stage","center"),"Status","Created")
            + f'<tbody>{rows_html}</tbody></table>'
        ), unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
# PAGE — REVIEW QUEUE
# ══════════════════════════════════════════════════════════════════════════
elif page == "Review Queue":
    st.markdown(page_title(T, "Review Queue", "Low-confidence extractions awaiting decision"), unsafe_allow_html=True)

    reviewer_id = st.sidebar.text_input("Reviewer ID", value=U["username"])
    reviews = db.get_all_pending_reviews()
    now     = datetime.datetime.now(datetime.timezone.utc)
    active, expired = [], []
    for r in reviews:
        try:
            exp = datetime.datetime.fromisoformat(r["expires_at"])
            if exp.tzinfo is None: exp = exp.replace(tzinfo=datetime.timezone.utc)
        except: exp = now
        (expired if now > exp else active).append(r)

    with _conn() as c:
        done = c.execute("SELECT COUNT(*) FROM review_queue WHERE status IN ('approved','rejected','escalated')").fetchone()[0]

    st.markdown(kpi_row(
        kpi(T,"Pending",   len(active),  "Action required" if active else "Queue clear",
            T["yellow"] if active else T["text4"], T["yellow"] if active else T["border2"]),
        kpi(T,"Timed Out", len(expired), "Needs escalation" if expired else "None",
            T["red"] if expired else T["text4"], T["red"] if expired else T["border2"]),
        kpi(T,"Decided",   done,         "Resolved items", top_color=T["green"]),
    ), unsafe_allow_html=True)

    if expired:
        st.warning(f"{len(expired)} item(s) have timed out.")
        if st.button("Escalate All Timed Out"):
            for r in expired:
                db.update_review_decision(r["id"],"timed_out",reviewer_id)
                db.log_event(r["run_id"],"timed_out",{"field":r["field_name"]})
                db.update_state(r["run_id"],"escalated")
            st.rerun()

    if not active:
        st.markdown(card(T,
            f'<div style="text-align:center;padding:2rem 0">'
            f'<div style="font-size:0.9rem;font-weight:600;color:{T["text3"]};margin-bottom:4px">Review queue is clear</div>'
            f'<div style="font-size:0.82rem;color:{T["text4"]}">No items awaiting human review.</div></div>'
        ), unsafe_allow_html=True)
        st.stop()

    for r in active:
        acc  = db.get_account(r["account_id"])
        biz  = (acc.get("business_name","") if acc else "") or r["account_id"]
        cur  = (acc.get(r["field_name"]) if acc else None) or "—"
        cp   = r["confidence_score"] * 100
        cc   = T["green"] if cp >= 70 else T["yellow"] if cp >= 50 else T["red"]

        with st.expander(f"{r['field_name'].upper()}   ·   {biz}   ·   {cp:.0f}% confidence", expanded=True):
            c1, c2 = st.columns(2, gap="large")
            with c1:
                st.markdown(
                    field_block(T,"Field",          r["field_name"])    +
                    field_block(T,"Proposed Value", r["proposed_value"])+
                    field_block(T,"Current Value",  cur),
                    unsafe_allow_html=True
                )
            with c2:
                st.markdown(
                    field_block(T,"Source",     r["source"]) +
                    field_block(T,"Confidence", f"{cp:.0f}%  (threshold {config.CONFIDENCE_THRESHOLD*100:.0f}%)") +
                    field_block(T,"Expires",    (r["expires_at"] or "—")[:19] + " UTC"),
                    unsafe_allow_html=True
                )
            st.markdown(
                f'<div style="background:{T["surface2"]};border:1px solid {T["border"]};'
                f'border-left:2px solid {T["accent"]};border-radius:6px;padding:10px 14px;'
                f'margin:12px 0;font-size:0.82rem;color:{T["text3"]}">'
                f'<div style="font-size:0.62rem;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;'
                f'color:{T["text4"]};margin-bottom:4px">Evidence</div>"{r["evidence_excerpt"]}"</div>',
                unsafe_allow_html=True
            )
            b1, b2, b3 = st.columns(3)
            if b1.button("Approve",  key=f"a_{r['id']}", type="primary", use_container_width=True):
                db.write_field(r["account_id"],r["field_name"],r["proposed_value"])
                db.update_review_decision(r["id"],"approved",reviewer_id)
                db.log_event(r["run_id"],"approved",{"field":r["field_name"],"reviewer":reviewer_id})
                pl = db.get_pending_reviews(r["run_id"])
                if not pl:
                    ar = db.get_all_reviews_for_run(r["run_id"])
                    db.update_state(r["run_id"],"approved" if any(x["status"]=="approved" for x in ar) else "rejected")
                st.rerun()
            if b2.button("Reject",   key=f"r_{r['id']}", use_container_width=True):
                db.update_review_decision(r["id"],"rejected",reviewer_id)
                db.log_event(r["run_id"],"rejected",{"field":r["field_name"]})
                pl = db.get_pending_reviews(r["run_id"])
                if not pl:
                    ar = db.get_all_reviews_for_run(r["run_id"])
                    db.update_state(r["run_id"],"approved" if any(x["status"]=="approved" for x in ar) else "rejected")
                st.rerun()
            # Escalate — requires a reason before submitting
            if b3.button("Escalate", key=f"e_{r['id']}", use_container_width=True):
                st.session_state[f"esc_open_{r['id']}"] = True

            if st.session_state.get(f"esc_open_{r['id']}"):
                st.markdown(
                    f'<div style="background:{T["surface2"]};border:1px solid {T["yellow"]};'
                    f'border-left:3px solid {T["yellow"]};border-radius:6px;padding:10px 14px;'
                    f'margin:8px 0;font-size:0.82rem;font-weight:600;color:{T["yellow"]}">',
                    unsafe_allow_html=True
                )
                note = st.text_area(
                    "Reason for escalation (required — this will be visible to the senior reviewer)",
                    key=f"esc_note_{r['id']}",
                    placeholder="e.g. Proposed phone number doesn't match the business address area code. Needs senior verification.",
                    height=90
                )
                st.markdown('</div>', unsafe_allow_html=True)
                ec1, ec2 = st.columns(2)
                if ec1.button("Confirm Escalation", key=f"ec_{r['id']}", type="primary", use_container_width=True):
                    if not note.strip():
                        st.error("Please enter a reason before escalating.")
                    else:
                        db.update_review_decision(r["id"], "escalated", reviewer_id,
                                                  escalation_note=note.strip())
                        db.update_state(r["run_id"], "escalated")
                        db.log_event(r["run_id"], "escalated",
                                     {"field": r["field_name"], "note": note.strip()[:80]})
                        st.session_state.pop(f"esc_open_{r['id']}", None)
                        st.rerun()
                if ec2.button("Cancel", key=f"ecc_{r['id']}", use_container_width=True):
                    st.session_state.pop(f"esc_open_{r['id']}", None)
                    st.rerun()


# ── Escalated items — senior review ──────────────────────────────────────
escalated = db.get_escalated_reviews()
if escalated:
    st.markdown(f'<div style="height:18px"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div style="font-size:0.7rem;font-weight:700;letter-spacing:1.5px;'
        f'text-transform:uppercase;color:{T["yellow"]};margin-bottom:8px">'
        f'Escalated — Awaiting Senior Review ({len(escalated)})</div>',
        unsafe_allow_html=True
    )
    for r in escalated:
        acc = db.get_account(r["account_id"])
        biz = (acc.get("business_name","") if acc else "") or r["account_id"]
        cp  = r["confidence_score"] * 100
        with st.expander(
            f"ESCALATED · {r['field_name'].upper()}  ·  {biz}  ·  {cp:.0f}% confidence",
            expanded=True
        ):
            st.markdown(
                f'<div style="background:{T["surface2"]};border:1px solid {T["yellow"]};'
                f'border-left:3px solid {T["yellow"]};border-radius:6px;'
                f'padding:10px 14px;margin-bottom:12px;font-size:0.82rem">'
                f'<div style="font-size:0.62rem;font-weight:700;text-transform:uppercase;'
                f'letter-spacing:0.5px;color:{T["yellow"]};margin-bottom:4px">Analyst\'s Reason for Escalation</div>'
                f'<div style="color:{T["text1"]}">{r.get("escalation_note") or "No reason provided."}</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            c1, c2 = st.columns(2, gap="large")
            with c1:
                st.markdown(
                    field_block(T, "Field",          r["field_name"])     +
                    field_block(T, "Proposed Value", r["proposed_value"]) +
                    field_block(T, "Source",         r["source"]),
                    unsafe_allow_html=True
                )
            with c2:
                st.markdown(
                    field_block(T, "Confidence", f"{cp:.0f}%") +
                    field_block(T, "Escalated by", r.get("reviewer_id","—")) +
                    field_block(T, "Escalated at", _fmt_ts(r.get("decided_at",""))),
                    unsafe_allow_html=True
                )
            st.markdown(
                f'<div style="background:{T["surface2"]};border:1px solid {T["border"]};'
                f'border-left:2px solid {T["accent"]};border-radius:6px;padding:10px 14px;'
                f'margin:8px 0;font-size:0.82rem;color:{T["text3"]}">'
                f'<div style="font-size:0.62rem;font-weight:600;text-transform:uppercase;'
                f'letter-spacing:0.5px;color:{T["text4"]};margin-bottom:4px">Evidence</div>'
                f'"{r["evidence_excerpt"]}"</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                f'<div style="font-size:0.75rem;color:{T["text4"]};margin:4px 0 8px">'
                f'As senior reviewer you can override and write the value, or permanently reject it.</div>',
                unsafe_allow_html=True
            )
            sb1, sb2 = st.columns(2)
            if sb1.button("Override — Approve & Write", key=f"sa_{r['id']}", type="primary", use_container_width=True):
                db.write_field(r["account_id"], r["field_name"], r["proposed_value"])
                db.resolve_escalation(r["id"], "approved", reviewer_id)
                db.log_event(r["run_id"], "approved",
                             {"field": r["field_name"], "reviewer": reviewer_id, "via": "senior_override"})
                db.update_state(r["run_id"], "approved")
                st.rerun()
            if sb2.button("Override — Reject Permanently", key=f"sr_{r['id']}", use_container_width=True):
                db.resolve_escalation(r["id"], "rejected", reviewer_id)
                db.log_event(r["run_id"], "rejected",
                             {"field": r["field_name"], "reviewer": reviewer_id, "via": "senior_override"})
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════
# PAGE — RUN LOGS
# ══════════════════════════════════════════════════════════════════════════
elif page == "Run Logs":
    st.markdown(page_title(T, "Run Logs"), unsafe_allow_html=True)

    runs = get_runs()
    if not runs:
        st.info("No runs yet.")
        st.stop()

    # Group runs with business names for display
    with _conn() as c:
        name_map = {r["account_id"]: r["business_name"] for r in
                    c.execute("SELECT account_id,business_name FROM accounts")}

    opts = {
        f"{name_map.get(r['account_id'], r['account_id'])}  ·  {r['state']}  ·  {_fmt_ts(r['created_at'], show_date=True)}": r["run_id"]
        for r in runs
    }
    sel_label  = st.selectbox("Run", list(opts.keys()))
    sel_run_id = opts[sel_label]

    run = db.get_run(sel_run_id)
    acc = db.get_account(run["account_id"])
    biz_name = acc.get("business_name","") if acc else run["account_id"]

    st.markdown(kpi_row(
        kpi(T,"Account",    biz_name,              run["account_id"]),
        kpi(T,"Stage",      str(run['stage'])+"/7","Last completed", top_color=T["accent"]),
        kpi(T,"State",      run['state'],           ""),
        kpi(T,"Legal Lock", "Locked" if run['legal_locked'] else "Unlocked", "SOS fields"),
    ), unsafe_allow_html=True)

    log = db.get_run_log(sel_run_id)
    rows_html = ""
    for e in log:
        try:    d = json.loads(e["detail"]) if e["detail"] else {}
        except: d = {"raw": e["detail"]}
        ds = json.dumps(d) if d else "—"
        rows_html += (f'<tr>'
                      + tbl_cell(T, _fmt_ts(e['timestamp']), style=f'color:{T["text4"]};font-size:0.72rem;white-space:nowrap')
                      + tbl_cell(T, badge(T, e['event'], EVENT_KIND.get(e['event'],'blue')))
                      + tbl_cell(T, ds, style=f'color:{T["text4"]};font-size:0.76rem;max-width:380px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap')
                      + '</tr>')
    st.markdown(card(T,
        section_label(T, f"Event Log — {len(log)} events") +
        (f'<table style="width:100%;border-collapse:collapse">'
         + tbl_header(T,"Timestamp","Event","Detail")
         + f'<tbody>{rows_html}</tbody></table>'
         if log else f'<p style="color:{T["text4"]};font-size:0.84rem">No events logged.</p>')
    ), unsafe_allow_html=True)

    reviews = db.get_all_reviews_for_run(sel_run_id)
    if reviews:
        rows_html = ""
        for r in reviews:
            rows_html += (f'<tr>'
                          + tbl_cell(T, r['field_name'], style=f'color:{T["text2"]};font-size:0.82rem')
                          + tbl_cell(T, r['proposed_value'], style=f'color:{T["text1"]};font-size:0.82rem')
                          + tbl_cell(T, f"{r['confidence_score']:.2f}",'center',f'color:{T["text3"]};font-size:0.82rem')
                          + tbl_cell(T, r['source'], style=f'color:{T["text4"]};font-size:0.78rem')
                          + tbl_cell(T, badge(T, r['status'], RUN_KIND.get(r['status'],'gray')))
                          + tbl_cell(T, r.get('reviewer_id') or '—', style=f'color:{T["text4"]};font-size:0.78rem')
                          + tbl_cell(T, _fmt_ts(r.get('decided_at') or '—'), style=f'color:{T["text4"]};font-size:0.74rem')
                          + '</tr>')
        st.markdown(card(T,
            section_label(T,"Review Decisions") +
            f'<table style="width:100%;border-collapse:collapse">'
            + tbl_header(T,"Field","Proposed",("Conf.","center"),"Source","Decision","Reviewer","Decided At")
            + f'<tbody>{rows_html}</tbody></table>'
        ), unsafe_allow_html=True)
