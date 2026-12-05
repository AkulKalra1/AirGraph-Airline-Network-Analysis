"""
style.py
---------
Look-and-feel only. Nothing in this file touches the data or the graph logic:
it just injects CSS and renders a few HTML blocks (hero banner, page headers,
airport card, path chips) so the dashboard looks polished.
"""

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #111315; --card: #1A1D21; --card2: #16191C; --line: #2E333A;
  --text: #F1F3F5; --muted: #A3ABB5; --accent: #FBBF24; --accent2: #FB923C;
  --orange: #FB923C; --green: #34D399; --red: #FF5C7A;
}
html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }
.stApp { background: var(--bg); }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }
header[data-testid="stHeader"] { background: transparent; }

/* ---------- hero + page headers ---------- */
.ag-hero { position: relative; overflow: hidden; border: 1px solid var(--line); border-radius: 20px;
  padding: 34px 38px; margin-bottom: 22px;
  background: linear-gradient(160deg, var(--card), var(--card2)); border-left: 4px solid var(--accent); }
.ag-hero h1 { margin:0; font-size: 2.6rem; font-weight: 800; letter-spacing:-.02em;
  color:#fff; }
.ag-hero p { margin:.5rem 0 0; color: var(--muted); font-size: 1.05rem; max-width: 760px; }
.ag-chips { display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }
.ag-chip { border:1px solid var(--line); background: rgba(17,19,21,.65); color: var(--text);
  padding: 6px 14px; border-radius: 999px; font-size:.85rem; font-weight:600; }
.ag-chip b { color: var(--accent); }
.ag-page { border:1px solid var(--line); border-radius:16px; padding:18px 24px; margin-bottom:18px;
  background: linear-gradient(160deg, var(--card), var(--card2)); border-left: 4px solid var(--accent); }
.ag-page h2 { margin:0; font-size:1.7rem; font-weight:700; letter-spacing:-.01em; color: var(--text); }
.ag-page p { margin:.3rem 0 0; color: var(--muted); font-size:.95rem; }

/* ---------- headings ---------- */
h3 { font-weight:700 !important; letter-spacing:-.01em; color: var(--text); padding-top:.4rem; }
h3:before { content:""; display:inline-block; width:4px; height:1.05em; margin-right:10px; vertical-align:-3px;
  border-radius:3px; background: var(--accent); }
hr { border-color: var(--line) !important; }

/* ---------- KPI cards ---------- */
[data-testid="stMetric"] { background: linear-gradient(160deg, var(--card), var(--card2)); border:1px solid var(--line);
  border-radius:16px; padding:16px 18px; position:relative; overflow:hidden; transition: transform .15s, border-color .15s; }
[data-testid="stMetric"]:hover { transform: translateY(-2px); border-color: rgba(251,191,36,.55); }
[data-testid="stMetric"]:before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px;
  background: var(--accent); }
[data-testid="stMetricLabel"] p { color: var(--muted) !important; font-size:.78rem !important; font-weight:600;
  text-transform:uppercase; letter-spacing:.06em; }
[data-testid="stMetricValue"] { font-size:1.85rem !important; font-weight:800 !important; color: var(--text);
  white-space: normal !important; line-height:1.15; }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] { background: linear-gradient(180deg,#1A1D21,#111315); border-right:1px solid var(--line); }
[data-testid="stSidebar"] .block-container { padding-top: 1rem; }
.ag-brand { display:flex; align-items:center; gap:12px; padding: 6px 4px 2px; }
.ag-logo { width:42px; height:42px; border-radius:12px; display:flex; align-items:center; justify-content:center;
  font-size:15px; font-weight:800; letter-spacing:.02em; color:#1A1205; background: var(--accent); }
.ag-brand b { font-size:1.35rem; font-weight:800; letter-spacing:-.02em; color: var(--text); }
.ag-brand small { display:block; color: var(--muted); font-size:.72rem; font-weight:500; line-height:1.25; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:4px; }
[data-testid="stSidebar"] [role="radiogroup"] label { border:1px solid transparent; border-radius:12px; padding:9px 12px;
  width:100%; transition: all .15s; cursor:pointer; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(251,191,36,.08); border-color: var(--line); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: rgba(251,191,36,.12);
  border-color: rgba(251,191,36,.45); }
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display:none; }
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child { display:none; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] { margin-top: 18px; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color: var(--muted); font-size:.75rem; font-weight:700; text-transform:uppercase; letter-spacing:.08em; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-weight:600; font-size:.95rem; }

/* ---------- buttons, inputs ---------- */
.stButton > button { background: var(--accent); color:#1A1205; font-weight:700;
  letter-spacing:.04em; border:0; border-radius:10px; padding:.65rem 1.6rem; box-shadow:0 2px 10px rgba(0,0,0,.35);
  transition: transform .15s, box-shadow .15s; }
.stButton > button:hover { transform: translateY(-1px); background:#FCD34D; box-shadow:0 4px 14px rgba(0,0,0,.45); color:#1A1205; border:0; }
[data-baseweb="select"] > div, [data-testid="stMultiSelect"] > div { border-radius:12px !important; }

/* ---------- figures, tables, misc ---------- */
[data-testid="stImage"] img { border-radius:16px; border:1px solid var(--line); box-shadow:0 10px 40px rgba(0,0,0,.35); }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
[data-testid="stAlert"] { border-radius:14px; border:1px solid var(--line); }
/* neutral info boxes (instead of Streamlit's default blue) */
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: var(--card) !important;
  border-left: 4px solid var(--accent); border-radius:12px; }
[data-testid="stAlertContentInfo"], [data-testid="stAlertContentInfo"] p { color: var(--text) !important; }
[data-testid="stExpander"] { border:1px solid var(--line) !important; border-radius:14px; background: var(--card); }
[data-testid="stCaptionContainer"] { color: var(--muted); }

/* ---------- airport card + path chips ---------- */
.ag-card { background: linear-gradient(160deg, var(--card), var(--card2)); border:1px solid var(--line); border-radius:16px; padding:18px 22px; }
.ag-row { display:flex; justify-content:space-between; gap:16px; padding:9px 0; border-bottom:1px dashed var(--line); }
.ag-row:last-child { border-bottom:0; }
.ag-row span { color: var(--muted); font-size:.88rem; }
.ag-row b { color: var(--text); text-align:right; font-weight:600; }
.ag-path { display:flex; flex-wrap:wrap; align-items:center; gap:10px; margin:6px 0 14px; }
.ag-node { background: linear-gradient(135deg, rgba(251,146,60,.25), rgba(251,146,60,.10)); border:1px solid rgba(251,146,60,.7);
  color:#FFD9B8; font-weight:800; padding:8px 16px; border-radius:12px; font-size:1.05rem; letter-spacing:.03em; }
.ag-arrow { color: var(--muted); font-size:1.2rem; }
.ag-footer { margin-top:34px; padding-top:14px; border-top:1px solid var(--line); text-align:center; color: var(--muted); font-size:.8rem; }
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_brand():
    st.sidebar.markdown(
        "<div class='ag-brand'><div class='ag-logo'>AG</div>"
        "<div><b>AirGraph</b><small>Airline Route Network<br>Visualization &amp; Analysis</small></div></div>",
        unsafe_allow_html=True,
    )


def hero(title, subtitle, chips):
    chip_html = "".join(f"<span class='ag-chip'><b>{v}</b> {k}</span>" for k, v in chips)
    st.markdown(
        f"<div class='ag-hero'><h1>{title}</h1><p>{subtitle}</p><div class='ag-chips'>{chip_html}</div></div>",
        unsafe_allow_html=True,
    )


def page_header(title, subtitle=""):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(f"<div class='ag-page'><h2>{title}</h2>{sub}</div>", unsafe_allow_html=True)


def info_card(rows):
    """rows: list of (label, value) -> a clean key/value card."""
    body = "".join(f"<div class='ag-row'><span>{k}</span><b>{v}</b></div>" for k, v in rows)
    st.markdown(f"<div class='ag-card'>{body}</div>", unsafe_allow_html=True)


def path_chips(path):
    parts = []
    for i, code in enumerate(path):
        parts.append(f"<span class='ag-node'>{code}</span>")
        if i < len(path) - 1:
            parts.append("<span class='ag-arrow'>→</span>")
    st.markdown(f"<div class='ag-path'>{''.join(parts)}</div>", unsafe_allow_html=True)


def footer():
    st.markdown(
        "<div class='ag-footer'>AirGraph · DSE3151 Graph Visualization · Built with Python, NetworkX, Matplotlib &amp; Streamlit</div>",
        unsafe_allow_html=True,
    )
