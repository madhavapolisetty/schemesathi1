"""Scheme Saath – Your Government Scheme Finder (Streamlit app)."""
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
for dotenv_path in (ROOT / ".env", ROOT / "_.env"):
    if dotenv_path.exists():
        load_dotenv(dotenv_path=dotenv_path, override=True)
        break

if not os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY") and not os.getenv("GOOGLE_GENAI_API_KEY"):
    alt_env = ROOT / "_.env"
    if alt_env.exists():
        load_dotenv(dotenv_path=alt_env, override=True)

from backend.chatbot import SchemeChatbot, SETUP_MESSAGE  # noqa: E402
from backend.data_loader import sync_database  # noqa: E402
from backend.database import get_all_schemes, log_search  # noqa: E402
from backend.scheme_matcher import ADDITIONAL, ELIGIBLE, NOT_ELIGIBLE, group_results, match_schemes  # noqa: E402
from utils.helpers import (CATEGORIES, DISCLAIMER, EDUCATION, GENDERS, OCCUPATIONS, STATES, YES_NO,  # noqa: E402
                           esc, format_inr, safe_url, status_color, validate_profile)

st.set_page_config(page_title="Scheme Saath", page_icon="🇮🇳", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
:root {
  --bg-1: #040816;
  --bg-2: #0b1220;
  --bg-3: #111827;
  --panel: rgba(15, 23, 42, 0.72);
  --panel-strong: rgba(17, 24, 39, 0.9);
  --panel-soft: rgba(30, 41, 59, 0.72);
  --line: rgba(148, 163, 184, 0.18);
  --text: #e5edf9;
  --text-soft: #b6c6dc;
  --text-faint: #8aa0bd;
  --accent: #7dd3fc;
  --accent-2: #8b5cf6;
  --success: #34d399;
  --warning: #fbbf24;
  --danger: #f87171;
  --shadow: 0 24px 70px rgba(2,6,23,0.58);
}
html, body, [class*="css"], .stApp {
  font-family: 'Inter', sans-serif;
  background:
    radial-gradient(circle at top left, rgba(125, 211, 252, 0.18), transparent 18%),
    radial-gradient(circle at top right, rgba(139, 92, 246, 0.16), transparent 20%),
    linear-gradient(180deg, #050a14 0%, #0b1220 34%, #111827 100%);
  color: var(--text);
}
.stApp {
  color: var(--text);
}
#MainMenu, footer { visibility: hidden; }
.block-container {
  padding-top: 1.5rem;
  max-width: 1200px;
}
section[data-testid="stSidebar"] {
  background: rgba(7, 12, 22, 0.82);
  border-right: 1px solid var(--line);
  backdrop-filter: blur(18px) saturate(1.3);
  box-shadow: inset -1px 0 0 rgba(255,255,255,0.04);
}
section[data-testid="stSidebar"] > div { padding-top: .8rem; }
section[data-testid="stSidebar"] * { color: var(--text) !important; }
section[data-testid="stSidebar"] .stRadio label {
  color: var(--text) !important;
  font-size: 1.05rem;
  font-weight: 700;
}
section[data-testid="stSidebar"] .stRadio [role="radio"] { border-color: rgba(255,255,255,0.7); }
section[data-testid="stSidebar"] .stRadio [role="radio"]::before { background: var(--accent); }
section[data-testid="stSidebar"] .stMarkdownContainer p,
section[data-testid="stSidebar"] .stMarkdownContainer div,
section[data-testid="stSidebar"] .stCaptionContainer,
section[data-testid="stSidebar"] .stMarkdownContainer h3,
section[data-testid="stSidebar"] .stMarkdownContainer h4 {
  color: var(--text) !important;
}
[data-testid="stSidebarNavLink"] {
  border-radius: 12px;
  transition: all .2s ease;
}
[data-testid="stSidebarNavLink"]:hover {
  background: rgba(125, 211, 252, 0.08);
  transform: translateX(2px);
}
[data-testid="stSidebarNavLink"] > div { padding-top: .3rem; padding-bottom: .3rem; }
.ss-hero {
  background: linear-gradient(135deg, rgba(13, 20, 38, 0.92), rgba(28, 38, 81, 0.9), rgba(52, 72, 170, 0.8));
  border: 1px solid rgba(148,163,184,0.16);
  color: #fff;
  border-radius: 28px;
  padding: 2.5rem 2.2rem;
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(12px);
  box-shadow: var(--shadow);
}
.ss-hero::before {
  content: "";
  position: absolute;
  inset: -15% -10% auto auto;
  width: 280px;
  height: 280px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(125,211,252,0.22), rgba(255,255,255,0.06) 35%, transparent 70%);
}
.ss-hero::after {
  content: "";
  position: absolute;
  left: -30px;
  bottom: -60px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  background: rgba(139, 92, 246, 0.14);
}
.ss-hero h1 {
  color: #fff;
  font-size: 2.6rem;
  margin: 0 0 .5rem 0;
  font-weight: 800;
}
.ss-hero p { color: #dfe9ff; font-size: 1.08rem; margin: 0; }
.ss-bar {
  height: 6px;
  border-radius: 999px;
  margin-top: 1.15rem;
  width: 170px;
  background: linear-gradient(90deg,#FF9933 0 33%,#fff 33% 66%,#138808 66% 100%);
  box-shadow: 0 12px 30px rgba(125,211,252,0.15);
}
.ss-feature {
  background: linear-gradient(180deg, rgba(17,24,39,0.86), rgba(15,23,42,0.68));
  border: 1px solid rgba(148,163,184,0.18);
  border-radius: 22px;
  padding: 1.25rem;
  height: 100%;
  box-shadow: 0 16px 35px rgba(15,23,42,0.28);
  backdrop-filter: blur(12px) saturate(1.15);
}
.ss-feature .ic { font-size: 1.9rem; }
.ss-feature h4 {
  color: #eff6ff;
  margin: .55rem 0 .25rem;
  font-weight: 800;
}
.ss-feature p { color: var(--text-soft); font-size: .92rem; margin: 0; }
.ss-pill {
  display: inline-block;
  padding: .22rem .72rem;
  border-radius: 999px;
  font-size: .72rem;
  font-weight: 800;
  background: rgba(125, 211, 252, 0.08);
  border: 1px solid rgba(125, 211, 252, 0.18);
  color: #a5f3fc;
  margin-right: .45rem;
}
.ss-status {
  display: inline-block;
  padding: .26rem .72rem;
  border-radius: 999px;
  font-size: .74rem;
  font-weight: 800;
  color: #fff;
  box-shadow: 0 10px 24px rgba(2,6,23,0.25);
}
.ss-title {
  color: #f8fbff;
  font-weight: 800;
  font-size: 1.18rem;
  margin: .55rem 0 .1rem;
}
.ss-note {
  background: linear-gradient(180deg, rgba(120, 75, 0, 0.22), rgba(251, 191, 36, 0.08));
  border: 1px solid rgba(251, 191, 36, 0.22);
  border-left: 4px solid #fbbf24;
  padding: .9rem 1rem;
  border-radius: 14px;
  color: #fde68a;
  font-size: .9rem;
}
.ss-ai {
  background: linear-gradient(180deg, rgba(17, 24, 39, 0.86), rgba(15, 23, 42, 0.72));
  border: 1px solid rgba(52, 211, 153, 0.2);
  border-left: 4px solid #34d399;
  padding: 1rem 1.2rem;
  border-radius: 14px;
  color: #d1fae5;
  box-shadow: 0 12px 28px rgba(16,185,129,.08);
}
.ss-alert {
  background: linear-gradient(180deg, rgba(37,99,235,0.16), rgba(15,23,42,0.72));
  border: 1px solid rgba(125,211,252,0.22);
  border-radius: 14px;
  padding: 1rem 1.1rem;
  color: #dbeafe;
  font-weight: 700;
}
.ss-metric {
  background: linear-gradient(180deg, rgba(15,23,42,0.9), rgba(15,23,42,0.7));
  border: 1px solid rgba(148,163,184,0.15);
  border-radius: 18px;
  padding: 1rem 1.1rem;
  height: 100%;
  box-shadow: 0 16px 35px rgba(15,23,42,.18);
  backdrop-filter: blur(12px);
}
.ss-metric .label {
  font-size: .74rem;
  font-weight: 800;
  letter-spacing: .06em;
  text-transform: uppercase;
  color: var(--text-faint);
}
.ss-metric .value {
  font-size: 2rem;
  font-weight: 800;
  color: #f8fbff;
  line-height: 1.1;
  margin-top: .25rem;
}
.ss-metric .icon { font-size: 1.2rem; margin-right: .35rem; }
.ss-section { margin-top: 1rem; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: 22px !important;
  border: 1px solid rgba(148,163,184,0.18) !important;
  background: rgba(15,23,42,0.76) !important;
  box-shadow: 0 16px 30px rgba(2,6,23,0.25);
}
.stButton > button, .stFormSubmitButton > button {
  border-radius: 14px;
  font-weight: 800;
  transition: all .18s ease;
  border: 1px solid rgba(148,163,184,0.22);
  box-shadow: 0 12px 30px rgba(59,130,246,.18);
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
  transform: translateY(-1px) scale(1.01);
  box-shadow: 0 14px 32px rgba(125, 211, 252, 0.18);
}
.stFormSubmitButton > button {
  background: linear-gradient(135deg,#0ea5e9 0%,#2563eb 50%,#7c3aed 100%);
  color: #fff;
  border: none;
  padding: .72rem 1.7rem;
}
button[kind="primary"] {
  background: linear-gradient(135deg,#0ea5e9 0%,#2563eb 100%);
  color: #fff;
  border: none;
}
button[kind="secondary"] {
  border:1px solid rgba(148,163,184,.35);
  background: rgba(15,23,42,0.75);
  color: #e2e8f0;
}
section[data-testid="stSidebar"] .stButton > button { width:100%; }
[data-testid="stChatMessageContent"], .stChatMessage, .stChatInput {
  border-radius: 16px;
  backdrop-filter: blur(12px);
}
[data-testid="stChatMessageContent"] {
  background: rgba(15,23,42,0.76);
  border: 1px solid rgba(148,163,184,0.16);
}
input, select, .stNumberInput input, .stSelectbox select, .stTextInput input {
  background: rgba(15, 23, 42, 0.8) !important;
  color: #f8fbff !important;
  border: 1px solid rgba(148,163,184,0.18) !important;
}
label, .stNumberInput label, .stSelectbox label, .stTextInput label {
  color: #e5edf9 !important;
  font-weight: 600 !important;
}
[data-testid="stFormSubmitButton"] button {
  width: 100%;
  max-width: 200px;
}
@media (max-width: 768px) {
  .ss-hero { padding: 1.8rem 1.2rem; }
  .ss-hero h1 { font-size: 2.1rem; }
  .ss-metric .value { font-size: 1.5rem; }
}
:root {
  --bg-1: #f5f8f5;
  --bg-2: #eef3ef;
  --bg-3: #ffffff;
  --panel: #ffffff;
  --panel-strong: #ffffff;
  --panel-soft: #edf4ef;
  --line: #dce6df;
  --text: #20332c;
  --text-soft: #4c6258;
  --text-faint: #63796f;
  --accent: #176b4b;
  --accent-2: #dd762f;
  --success: #176b4b;
  --warning: #a45b12;
  --danger: #b23a36;
  --shadow: 0 12px 32px rgba(27, 57, 43, 0.08);
}
html, body, [class*="css"], .stApp {
  font-family: 'IBM Plex Sans', sans-serif;
  color: var(--text);
}
.stApp, [data-testid="stAppViewContainer"] {
  background-color: #f5f8f5;
  background-image:
    linear-gradient(rgba(255,255,255,.55), rgba(255,255,255,.55)),
    repeating-linear-gradient(0deg, transparent 0 35px, rgba(35,91,63,.025) 36px),
    repeating-linear-gradient(90deg, transparent 0 35px, rgba(35,91,63,.025) 36px);
  color: #20332c !important;
}
[data-testid="stMain"], [data-testid="stMainBlockContainer"] {
  color: #20332c !important;
}
.block-container { max-width: 1160px; padding-top: 2rem; padding-bottom: 4rem; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li, [data-testid="stMarkdownContainer"] span,
.stCaption, [data-testid="stCaptionContainer"] {
  color: #344a40;
}
h1, h2, h3, h4, h5, h6 { color: #183d30 !important; font-weight: 700 !important; }
a, [data-testid="stMarkdownContainer"] a { color: #176b4b !important; }
a:hover { color: #b85e22 !important; }
section[data-testid="stSidebar"] {
  background: #153d32;
  border-right: 1px solid #285849;
  box-shadow: none;
}
section[data-testid="stSidebar"] * { color: #f2f7f3 !important; }
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #c4d6ca !important; }
section[data-testid="stSidebar"] .stRadio label { font-size: .96rem; font-weight: 500; }
section[data-testid="stSidebar"] .stRadio [role="radio"] { border-color: #b7d0c0; }
section[data-testid="stSidebar"] .stRadio [role="radio"]::before { background: #f2a261; }
section[data-testid="stSidebar"] hr { border-color: rgba(235,247,239,.22); }
.ss-hero {
  background: #174b39;
  border: 0;
  border-left: 6px solid #e7833e;
  border-radius: 8px;
  padding: 2.25rem 2rem;
  box-shadow: 0 14px 32px rgba(24,61,48,.14);
}
.ss-hero::before, .ss-hero::after { display: none; }
.ss-hero h1 { color: #fff !important; font-size: 2.35rem; }
.ss-hero p { color: #e0eee5; }
.ss-bar { border-radius: 2px; box-shadow: none; }
.ss-feature {
  background: #fff;
  border: 1px solid #dce6df;
  border-top: 3px solid #24704e;
  border-radius: 8px;
  box-shadow: 0 5px 16px rgba(27,57,43,.045);
  backdrop-filter: none;
}
.ss-feature h4 { color: #183d30; }
.ss-feature p { color: #52665c; }
.ss-pill {
  background: #edf4ef;
  border-color: #d8e6dc;
  color: #285d44;
  border-radius: 4px;
}
.ss-title { color: #183d30; }
.ss-note {
  background: #fff8eb;
  border-color: #f0d4a9;
  border-left-color: #dc7a2c;
  border-radius: 8px;
  color: #66451e;
}
.ss-ai {
  background: #edf6ef;
  border-color: #cce2d2;
  border-left-color: #27764f;
  border-radius: 8px;
  color: #254c37;
  box-shadow: none;
}
.ss-alert {
  background: #edf4f8;
  border-color: #c9dce6;
  border-radius: 8px;
  color: #294d60;
}
.ss-metric {
  background: #fff;
  border: 1px solid #dce6df;
  border-radius: 8px;
  box-shadow: 0 5px 16px rgba(27,57,43,.045);
  backdrop-filter: none;
}
.ss-metric .label { color: #63796f; letter-spacing: .04em; }
.ss-metric .value { color: #183d30; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: 8px !important;
  border-color: #dce6df !important;
  background: #fff !important;
  box-shadow: 0 5px 16px rgba(27,57,43,.045);
}
.stButton > button, .stFormSubmitButton > button, [data-testid="stLinkButton"] a {
  border-radius: 6px;
  font-weight: 600;
  box-shadow: none;
  transition: background-color .16s ease, border-color .16s ease, transform .16s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover,
[data-testid="stLinkButton"] a:hover {
  transform: translateY(-1px);
  box-shadow: 0 5px 12px rgba(27,57,43,.12);
}
button[kind="primary"], .stFormSubmitButton > button {
  background: #176b4b;
  color: #fff;
  border: 1px solid #176b4b;
}
button[kind="primary"]:hover, .stFormSubmitButton > button:hover {
  background: #10563b;
  border-color: #10563b;
  color: #fff;
}
button[kind="secondary"], [data-testid="stLinkButton"] a {
  background: #fff;
  border: 1px solid #cbd9d0;
  color: #28533e;
}
[data-testid="stChatMessage"] { background: transparent !important; }
[data-testid="stChatMessageContent"] {
  background: #fff !important;
  border: 1px solid #dce6df !important;
  border-radius: 8px !important;
  color: #263b31 !important;
  box-shadow: 0 4px 12px rgba(27,57,43,.045);
  backdrop-filter: none;
}
[data-testid="stChatMessageContent"] p,
[data-testid="stChatMessageContent"] li,
[data-testid="stChatMessageContent"] span { color: #263b31 !important; }
[data-testid="stChatMessageContent"] a { color: #176b4b !important; }
[data-testid="stChatInput"] {
  background: #fff !important;
  border: 1px solid #cbd9d0 !important;
  border-radius: 8px !important;
  box-shadow: 0 5px 16px rgba(27,57,43,.08);
}
[data-testid="stChatInput"] textarea,
textarea, input, .stNumberInput input, .stTextInput input {
  background: #fff !important;
  color: #20332c !important;
  border-color: #cbd9d0 !important;
}
[data-testid="stChatInput"] textarea::placeholder,
input::placeholder, textarea::placeholder { color: #71847a !important; }
[data-baseweb="select"] > div { background: #fff !important; border-color: #cbd9d0 !important; }
[data-baseweb="select"] * { color: #20332c !important; }
label, .stNumberInput label, .stSelectbox label, .stTextInput label,
.stCheckbox label { color: #344a40 !important; font-weight: 600 !important; }
[data-testid="stAlert"] { border-radius: 8px; }
[data-testid="stAlert"] p, [data-testid="stAlert"] li { color: #344a40 !important; }
[data-testid="stBottom"] { background: #f5f8f5 !important; }
*:focus-visible { outline-color: #dd762f !important; }
@media (max-width: 768px) {
  .block-container { padding: 1.2rem 1rem 3rem; }
  .ss-hero { padding: 1.6rem 1.2rem; }
  .ss-hero h1 { font-size: 1.8rem; }
  .ss-feature { margin-bottom: .5rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource
def _init():
    return sync_database()


@st.cache_resource
def _get_bot(api_key: str, model: str):
    return SchemeChatbot(api_key=api_key, model=model)


def _bot():
    key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_GENAI_API_KEY") or "").strip()
    model = (os.getenv("GEMINI_MODEL") or "gemini-2.0-flash").strip()
    return _get_bot(key, model)


try:
    _init()
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not load the scheme database: {exc}")
    st.stop()

PAGES = ["Home", "Find Schemes", "My Schemes", "AI Assistant", "About"]
ss = st.session_state
ss.setdefault("profile", None)
ss.setdefault("results", None)
ss.setdefault("summary", None)
ss.setdefault("chat", [])
if "_goto" in ss:
    ss["nav"] = ss.pop("_goto")


def go(page):
    ss["_goto"] = page


with st.sidebar:
    st.markdown("### 🇮🇳 Scheme Saath")
    st.caption("Your Government Scheme Finder")
    st.radio("Navigate", PAGES, key="nav", label_visibility="collapsed")
    st.markdown("---")
    st.caption("🔒 We never ask for Aadhaar, bank or other sensitive details.")
    st.caption(DISCLAIMER)

page = ss.get("nav", "Home")
schemes = get_all_schemes()


def disclaimer():
    st.markdown(f"<div class='ss-note'>⚠️ {esc(DISCLAIMER)}</div>", unsafe_allow_html=True)


def metric_card(label, value, icon, tone="default"):
    color = {"green": "#138808", "amber": "#E07B00", "red": "#B42318", "blue": "#1F3C88", "default": "#1F3C88"}.get(tone, "#1F3C88")
    st.markdown(
        f"<div class='ss-metric'><div class='label'><span class='icon'>{icon}</span>{esc(label)}</div><div class='value' style='color:{color};'>{esc(value)}</div></div>",
        unsafe_allow_html=True,
    )


def scheme_card(r, idx):
    s = r["scheme"]
    color = status_color(r["status"])
    with st.container(border=True):
        st.markdown(
            f"<span class='ss-pill'>{esc(s['level'])}</span><span class='ss-pill'>{esc(s.get('category_tag', ''))}</span>"
            f"<span class='ss-status' style='background:{color}'>{esc(r['status'])}</span>"
            f"<div class='ss-title'>{esc(s['name'])}</div>", unsafe_allow_html=True)
        st.write(s["description"])
        st.markdown("**Why this result**")
        for reason in r["reasons"]:
            st.markdown(f"- {reason}")
        if r["missing"]:
            st.markdown("**Information needed:** " + ", ".join(r["missing"]))
        if r["status"] != NOT_ELIGIBLE and r["other_criteria"]:
            st.markdown("**Still to be verified with the authority**")
            for c in r["other_criteria"]:
                st.markdown(f"- {c}")
        with st.expander("Benefits, documents & how to apply"):
            st.markdown(f"**Benefits:** {s['benefits']}")
            st.markdown("**Eligibility (as published):**")
            for e in s.get("eligibility_text", []):
                st.markdown(f"- {e}")
            st.markdown("**Documents usually required:**")
            for d in s["documents"]:
                st.markdown(f"- {d}")
            st.markdown(f"**How to apply:** {s['procedure']}")
            lv = s.get("last_verified") or "Not yet verified"
            st.caption(f"Last verified: {lv}. {s.get('verification_status', '')}")
        c1, c2, _ = st.columns([1, 1, 2])
        if safe_url(s["official_website"]):
            c1.link_button("Apply / Official site", safe_url(s["official_website"]), key=f"apply{idx}{s['id']}")
        if safe_url(s["source_url"]):
            c2.link_button("Source", safe_url(s["source_url"]), key=f"src{idx}{s['id']}")


# ---------------------------------------------------------------- HOME
if page == "Home":
    st.markdown("""<div class='ss-hero'><h1>🇮🇳 Scheme Saath</h1>
      <p>Your Government Scheme Finder — discover Central and State schemes you may be eligible for.</p>
      <div class='ss-bar'></div></div>""", unsafe_allow_html=True)
    st.write("")
    cols = st.columns(4)
    feats = [("📝", "Share your details", "Age, state, income, occupation — no Aadhaar or bank info."),
             ("⚙️", "Rule-based matching", "Transparent Python rules decide eligibility, not AI guesses."),
             ("🧾", "Clear scheme cards", "Benefits, documents, how to apply and official links."),
             ("🤖", "Ask the AI assistant", "Compare schemes and ask follow-ups in plain language.")]
    for col, (ic, t, d) in zip(cols, feats):
        col.markdown(f"<div class='ss-feature'><div class='ic'>{ic}</div><h4>{t}</h4><p>{d}</p></div>", unsafe_allow_html=True)
    st.write("")
    cta = st.columns([1.4, 1, 1.2])
    with cta[0]:
        st.button("Find My Schemes →", type="primary", use_container_width=True, on_click=go, args=("Find Schemes",))
    st.write("")
    disclaimer()

# ---------------------------------------------------------------- FIND
elif page == "Find Schemes":
    st.markdown("## 📝 Tell us about yourself")
    st.caption("Used only to match schemes. Nothing personal is stored.")
    with st.form("profile_form"):
        c1, c2, c3 = st.columns(3)
        age = c1.number_input("Age (of the applicant)", 0, 120, 30)
        gender = c2.selectbox("Gender", GENDERS)
        state = c3.selectbox("State / UT", STATES, index=STATES.index("Karnataka"))
        c4, c5, c6 = st.columns(3)
        income = c4.number_input("Annual family income (₹)", 0, 100_000_000, 200_000, step=10_000)
        skip_income = c4.checkbox("I prefer not to share income")
        occupation = c5.selectbox("Occupation", OCCUPATIONS)
        education = c6.selectbox("Highest education", EDUCATION, index=2)
        c7, c8 = st.columns(2)
        category = c7.selectbox("Social category", CATEGORIES)
        disability = c8.selectbox("Person with disability?", YES_NO)
        st.markdown("**A few scheme-specific questions**")
        c9, c10, c11 = st.columns(3)
        rural = c9.selectbox("Live in a rural area?", YES_NO)
        land_owner = c10.selectbox("Own agricultural land?", YES_NO)
        no_pucca_house = c11.selectbox("Without a pucca (permanent) house?", YES_NO)
        submitted = st.form_submit_button("Find My Schemes")

    if submitted:
        profile = dict(age=int(age), gender=gender, state=state, income=None if skip_income else int(income),
                       occupation=occupation, education=education, category=category, disability=disability,
                       rural=rural, land_owner=land_owner, no_pucca_house=no_pucca_house)
        errors = validate_profile(profile)
        if errors:
            for e in errors:
                st.error(e)
        else:
            with st.spinner("Analysing your profile..."):
                results = match_schemes(schemes, profile)
                groups = group_results(results)
                log_search(state, occupation, len(groups[ELIGIBLE]), len(groups[ADDITIONAL]))
                bot = _bot()
                ss.summary = bot.explain_results(profile, results, schemes) if bot.available else None
            ss.profile, ss.results = profile, results
            ss.chat = []
            go("My Schemes")
            st.rerun()
    disclaimer()

# ---------------------------------------------------------------- DASHBOARD
elif page == "My Schemes":
    st.markdown("## 🎯 Your recommended schemes")
    if not ss.results:
        st.info("You haven't searched yet.")
        st.button("Find My Schemes", on_click=go, args=("Find Schemes",))
    else:
        groups = group_results(ss.results)
        st.markdown("<div class='ss-section'></div>", unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        with m1:
            metric_card("Potentially eligible", str(len(groups[ELIGIBLE])), "✅", "green")
        with m2:
            metric_card("Need more info", str(len(groups[ADDITIONAL])), "❓", "amber")
        with m3:
            metric_card("Not eligible", str(len(groups[NOT_ELIGIBLE])), "⛔", "red")
        bot = _bot()
        st.write("")
        if ss.summary:
            st.markdown("**AI summary**")
            st.markdown(f"<div class='ss-ai'>{esc(ss.summary).replace(chr(10), '<br>')}</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='ss-alert'>Add your Gemini API key to get an AI summary of these results. Get a free key at <a href='https://aistudio.google.com/apikey' target='_blank'>aistudio.google.com</a>, add it to <code>.env</code> as <code>GEMINI_API_KEY=...</code> and restart the app.</div>", unsafe_allow_html=True)
        st.write("")
        disclaimer()
        st.write("")
        tabs = st.tabs([f"Potentially eligible ({len(groups[ELIGIBLE])})",
                        f"More info needed ({len(groups[ADDITIONAL])})",
                        f"Not eligible ({len(groups[NOT_ELIGIBLE])})"])
        for tab, key in zip(tabs, (ELIGIBLE, ADDITIONAL, NOT_ELIGIBLE)):
            with tab:
                if not groups[key]:
                    st.caption("No schemes in this group.")
                for i, r in enumerate(groups[key]):
                    scheme_card(r, i)
        st.button("💬 Ask the AI assistant about these", on_click=go, args=("AI Assistant",))

# ---------------------------------------------------------------- CHAT
elif page == "AI Assistant":
    st.markdown("## 🤖 AI Assistant")
    bot = _bot()
    if not bot.available:
        st.warning(bot.error or SETUP_MESSAGE)
    else:
        st.caption("Answers use only the verified scheme data in this app. Eligibility is decided by the rule engine.")
        samples = ["Compare PM-KISAN and Atal Pension Yojana", "What documents do I need for my top scheme?",
                   "Explain how to apply for PMJJBY and PMSBY"]
        st.markdown("<div class='ss-section'></div>", unsafe_allow_html=True)
        cols = st.columns(len(samples))
        for col, q in zip(cols, samples):
            if col.button(q, use_container_width=True):
                ss["pending"] = q
        for m in ss.chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])
        question = st.chat_input("Ask about a scheme, eligibility or how to apply...") or ss.pop("pending", None)
        if question:
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    answer = bot.ask(question, ss.chat, schemes, ss.profile, ss.results)
                st.markdown(answer)
            ss.chat += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        if ss.profile is None:
            st.caption("Tip: run *Find Schemes* first so the assistant can use your matching results.")
        disclaimer()

# ---------------------------------------------------------------- ABOUT
else:
    st.markdown("## ℹ️ About Scheme Saath")
    st.write("Scheme Saath helps Indian citizens discover Central and State Government schemes they may qualify for.")
    st.markdown("""
**How it works**
1. You enter basic details (no Aadhaar, bank or other sensitive data).
2. A rule-based Python engine compares them with each scheme's published criteria.
3. Results are grouped as *Potentially eligible*, *Additional information required* or *Not eligible*, with reasons.
4. Gemini AI explains the results and answers questions using only the verified data in this app.

**Data & accuracy**
- The starter dataset covers 16 schemes and is based on public descriptions from official government sources.
- Entries are marked **not yet verified** until checked against the live official source. Rules, amounts and links change - always confirm on the official website.
- 'Potentially eligible' is never a guarantee. Some conditions (e.g. official beneficiary lists) can only be checked by the authority.
""")
    st.caption(f"Schemes in database: {len(schemes)}")
    disclaimer()
