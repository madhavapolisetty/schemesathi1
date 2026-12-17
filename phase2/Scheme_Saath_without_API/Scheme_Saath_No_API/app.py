"""Scheme Saath – Your Government Scheme Finder (Streamlit app)."""
import os
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
from backend.chatbot import SchemeChatbot, SETUP_MESSAGE  # noqa: E402
from backend.data_loader import sync_database  # noqa: E402
from backend.database import get_all_schemes, log_search  # noqa: E402
from backend.scheme_matcher import ADDITIONAL, ELIGIBLE, NOT_ELIGIBLE, group_results, match_schemes  # noqa: E402
from utils.helpers import (CATEGORIES, DISCLAIMER, EDUCATION, GENDERS, OCCUPATIONS, STATES, YES_NO,  # noqa: E402
                           esc, format_inr, safe_url, status_color, validate_profile)

st.set_page_config(page_title="Scheme Saath", page_icon="🇮🇳", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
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

/* ---- Usability layer ---- */
:focus-visible { outline: 2px solid var(--accent) !important; outline-offset: 2px; }
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] { gap: .25rem; }
section[data-testid="stSidebar"] .stRadio label {
  padding: .55rem .8rem; border-radius: 12px; width: 100%;
  font-size: 1rem; font-weight: 600; transition: background .15s ease;
}
section[data-testid="stSidebar"] .stRadio label:hover { background: rgba(125,211,252,.10); }
section[data-testid="stSidebar"] .stRadio label:has(input:checked) {
  background: linear-gradient(90deg, rgba(56,189,248,.22), rgba(139,92,246,.14));
  box-shadow: inset 3px 0 0 var(--accent);
}
section[data-testid="stSidebar"] .stRadio label > div:first-child { display: none; }
.ss-steps { display: flex; gap: .5rem; margin: 0 0 1.1rem; flex-wrap: wrap; }
.ss-step { display: flex; align-items: center; gap: .5rem; padding: .35rem .85rem .35rem .4rem;
  border-radius: 999px; border: 1px solid var(--line); color: var(--text-faint);
  font-size: .82rem; font-weight: 700; background: rgba(15,23,42,.6); }
.ss-step .n { width: 1.5rem; height: 1.5rem; border-radius: 50%; display: grid; place-items: center;
  background: rgba(148,163,184,.18); font-size: .78rem; }
.ss-step.active { color: #fff; border-color: rgba(125,211,252,.5); background: rgba(56,189,248,.14); }
.ss-step.active .n { background: var(--accent); color: #04121f; }
.ss-step.done { color: var(--success); }
.ss-step.done .n { background: var(--success); color: #04121f; }
.ss-chip { display: inline-block; padding: .2rem .65rem; margin: 0 .35rem .35rem 0; border-radius: 999px;
  background: rgba(148,163,184,.12); border: 1px solid var(--line); color: var(--text-soft); font-size: .8rem; }
.ss-badges { display: flex; gap: .6rem; flex-wrap: wrap; margin-top: 1.2rem; position: relative; z-index: 1; }
.ss-badge { padding: .3rem .8rem; border-radius: 999px; font-size: .8rem; font-weight: 700;
  background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.18); color: #eaf2ff; }
.ss-num { width: 2rem; height: 2rem; border-radius: 50%; display: grid; place-items: center; font-weight: 800;
  background: linear-gradient(135deg,#0ea5e9,#7c3aed); color: #fff; margin-bottom: .5rem; }
.ss-empty { text-align: center; padding: 2.2rem 1rem; color: var(--text-soft); }
.ss-empty .big { font-size: 2.4rem; }
.ss-help { color: var(--text-faint); font-size: .85rem; margin: -.2rem 0 .6rem; }
.stTabs [data-baseweb="tab"] { font-weight: 700; padding: .6rem 1rem; }
[data-testid="stForm"] { border-radius: 22px; border: 1px solid var(--line); padding: 1.2rem 1.4rem; background: rgba(15,23,42,.55); }
[data-testid="stFormSubmitButton"] button { max-width: none; }
.stButton > button { min-height: 2.8rem; }
@media (max-width: 768px) { .ss-steps { gap: .3rem; } .ss-step { font-size: .74rem; } }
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
    return _get_bot("", "")


try:
    _init()
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not load the scheme database: {exc}")
    st.stop()

PAGES = ["Home", "Find Schemes", "My Schemes", "AI Assistant", "About"]
NAV_LABELS = {"Home": "🏠  Home", "Find Schemes": "📝  Find Schemes", "My Schemes": "🎯  My Schemes",
              "AI Assistant": "💬  Ask Saath", "About": "ℹ️  About"}
ss = st.session_state
ss.setdefault("profile", None)
ss.setdefault("results", None)
ss.setdefault("summary", None)
ss.setdefault("chat", [])
if "_goto" in ss:
    ss["nav"] = ss.pop("_goto")


def go(page):
    ss["_goto"] = page


def profile_chips(p):
    inc = "Income not shared" if p.get("income") is None else format_inr(p["income"])
    items = [f"{p['age']} yrs", p["gender"], p["state"], p["occupation"], inc, p["category"]]
    return "".join(f"<span class='ss-chip'>{esc(str(i))}</span>" for i in items)


with st.sidebar:
    st.markdown("### 🇮🇳 Scheme Saath")
    st.caption("Your Government Scheme Finder")
    st.radio("Navigate", PAGES, key="nav", format_func=NAV_LABELS.get, label_visibility="collapsed")
    if ss.profile:
        st.markdown("---")
        st.caption("YOUR PROFILE")
        st.markdown(profile_chips(ss.profile), unsafe_allow_html=True)
        st.button("✏️ Edit details", on_click=go, args=("Find Schemes",), use_container_width=True)
    st.markdown("---")
    st.caption("🔒 We never ask for Aadhaar, bank or other sensitive details.")
    st.caption(DISCLAIMER)

page = ss.get("nav", "Home")
schemes = get_all_schemes()


def disclaimer():
    st.markdown(f"<div class='ss-note'>⚠️ {esc(DISCLAIMER)}</div>", unsafe_allow_html=True)


def stepper(active):
    """active: 1 = details, 2 = results, 3 = ask."""
    names = ["Your details", "Your matches", "Ask questions"]
    out = []
    for i, n in enumerate(names, 1):
        cls = "active" if i == active else ("done" if i < active else "")
        out.append(f"<div class='ss-step {cls}'><span class='n'>{'✓' if i < active else i}</span>{n}</div>")
    st.markdown("<div class='ss-steps'>" + "".join(out) + "</div>", unsafe_allow_html=True)


def metric_card(label, value, icon, tone="default"):
    color = {"green": "#34d399", "amber": "#fbbf24", "red": "#f87171"}.get(tone, "#7dd3fc")
    st.markdown(
        f"<div class='ss-metric'><div class='label'><span class='icon'>{icon}</span>{esc(label)}</div>"
        f"<div class='value' style='color:{color};'>{esc(value)}</div></div>", unsafe_allow_html=True)


def empty_state(icon, title, text):
    st.markdown(f"<div class='ss-empty'><div class='big'>{icon}</div><h3>{esc(title)}</h3><p>{esc(text)}</p></div>",
                unsafe_allow_html=True)


def scheme_card(r, idx):
    s = r["scheme"]
    color = status_color(r["status"])
    icon = {ELIGIBLE: "✅", ADDITIONAL: "❓", NOT_ELIGIBLE: "⛔"}[r["status"]]
    with st.container(border=True):
        st.markdown(
            f"<span class='ss-pill'>{esc(s['level'])}</span><span class='ss-pill'>{esc(s.get('category_tag', ''))}</span>"
            f"<span class='ss-status' style='background:{color}'>{icon} {esc(r['status'])}</span>"
            f"<div class='ss-title'>{esc(s['name'])}</div>", unsafe_allow_html=True)
        st.write(s["description"])
        st.info(f"**Benefit:** {s['benefits']}", icon="💰")
        st.markdown("**Why this result**")
        for reason in r["reasons"]:
            st.markdown(f"- {reason}")
        if r["missing"]:
            st.markdown("**Information needed:** " + ", ".join(r["missing"]))
            st.caption("Go to Edit details and answer these (instead of “Not sure”) for a firmer result.")
        if r["status"] != NOT_ELIGIBLE and r["other_criteria"]:
            with st.expander("Still to be verified with the authority"):
                for c in r["other_criteria"]:
                    st.markdown(f"- {c}")
        with st.expander("📄 Documents, eligibility & how to apply"):
            st.markdown("**Eligibility (as published):**")
            for e in s.get("eligibility_text", []):
                st.markdown(f"- {e}")
            st.markdown("**Documents usually required:**")
            for d in s["documents"]:
                st.markdown(f"- {d}")
            st.markdown(f"**How to apply:** {s['procedure']}")
            st.caption(f"Last verified: {s.get('last_verified') or 'Not yet verified'}. {s.get('verification_status', '')}")
        c1, c2, c3 = st.columns([1.2, 1, 1.4])
        if safe_url(s["official_website"]):
            c1.link_button("Apply / Official site ↗", safe_url(s["official_website"]), key=f"apply{idx}{s['id']}")
        if safe_url(s["source_url"]):
            c2.link_button("Source ↗", safe_url(s["source_url"]), key=f"src{idx}{s['id']}")
        if c3.button("💬 Ask about this", key=f"ask{idx}{s['id']}{r['status']}"):
            ss["pending"] = f"Tell me about {s['name']}"
            go("AI Assistant")
            st.rerun()


def _ix(options, value, default=0):
    return options.index(value) if value in options else default


# ---------------------------------------------------------------- HOME
if page == "Home":
    st.markdown("""<div class='ss-hero'><h1>🇮🇳 Scheme Saath</h1>
      <p>Find the Central and State government schemes you may be eligible for — in about a minute.</p>
      <div class='ss-bar'></div>
      <div class='ss-badges'><span class='ss-badge'>🔒 No Aadhaar or bank details</span>
      <span class='ss-badge'>⚙️ Transparent rules, not AI guesses</span>
      <span class='ss-badge'>📚 {n} schemes covered</span></div></div>""".replace("{n}", str(len(schemes))),
                unsafe_allow_html=True)
    st.write("")
    cta = st.columns([1.4, 1, 1.2])
    with cta[0]:
        if ss.results:
            st.button("View my matches →", type="primary", use_container_width=True, on_click=go, args=("My Schemes",))
        else:
            st.button("Find My Schemes →", type="primary", use_container_width=True, on_click=go, args=("Find Schemes",))
    with cta[1]:
        if ss.results:
            st.button("Update my details", use_container_width=True, on_click=go, args=("Find Schemes",))
    st.markdown("#### How it works")
    cols = st.columns(3)
    steps = [("Tell us a little", "Age, state, income and occupation. Pick “Not sure” whenever you don't know."),
             ("See your matches", "Schemes are sorted into likely, need-more-info and not-eligible, each with clear reasons."),
             ("Get ready to apply", "See benefits, required documents, how to apply and the official link — or ask the assistant.")]
    for i, (col, (t, d)) in enumerate(zip(cols, steps), 1):
        col.markdown(f"<div class='ss-feature'><div class='ss-num'>{i}</div><h4>{t}</h4><p>{d}</p></div>",
                     unsafe_allow_html=True)
    st.write("")
    disclaimer()

# ---------------------------------------------------------------- FIND
elif page == "Find Schemes":
    stepper(1)
    st.markdown("## 📝 Tell us about yourself")
    st.caption("Takes about a minute. Used only to match schemes — nothing personal is stored. "
               "Not sure about something? Choose “Not sure” and we'll tell you what's missing.")
    pf = ss.profile or {}
    with st.form("profile_form"):
        st.markdown("**1 · About you**")
        c1, c2, c3 = st.columns(3)
        age = c1.number_input("Age (of the applicant)", 0, 120, pf.get("age", 30))
        gender = c2.selectbox("Gender", GENDERS, index=_ix(GENDERS, pf.get("gender")))
        state = c3.selectbox("State / UT", STATES, index=_ix(STATES, pf.get("state"), STATES.index("Karnataka")))
        c7, c8 = st.columns(2)
        category = c7.selectbox("Social category", CATEGORIES, index=_ix(CATEGORIES, pf.get("category")),
                                help="Some schemes are reserved for SC / ST / OBC / EWS. Choose “Prefer not to say” to skip.")
        disability = c8.selectbox("Person with disability?", YES_NO, index=_ix(YES_NO, pf.get("disability")))
        st.markdown("**2 · Work, education & income**")
        c5, c6, c4 = st.columns(3)
        occupation = c5.selectbox("Occupation", OCCUPATIONS, index=_ix(OCCUPATIONS, pf.get("occupation")))
        education = c6.selectbox("Highest education", EDUCATION, index=_ix(EDUCATION, pf.get("education"), 2))
        income = c4.number_input("Annual family income (₹)", 0, 100_000_000,
                                 pf.get("income") if pf.get("income") is not None else 200_000, step=10_000,
                                 help="Total yearly income of all earning family members.")
        skip_income = c4.checkbox("I prefer not to share income", value=bool(pf) and pf.get("income") is None)
        st.markdown("**3 · A few scheme-specific questions**")
        c9, c10, c11 = st.columns(3)
        rural = c9.selectbox("Live in a rural area?", YES_NO, index=_ix(YES_NO, pf.get("rural")))
        land_owner = c10.selectbox("Own agricultural land?", YES_NO, index=_ix(YES_NO, pf.get("land_owner")))
        no_pucca_house = c11.selectbox("Without a pucca (permanent) house?", YES_NO,
                                       index=_ix(YES_NO, pf.get("no_pucca_house")),
                                       help="A pucca house has permanent walls and roof (brick, cement, concrete).")
        submitted = st.form_submit_button("Find My Schemes →", type="primary", use_container_width=True)

    if submitted:
        profile = dict(age=int(age), gender=gender, state=state, income=None if skip_income else int(income),
                       occupation=occupation, education=education, category=category, disability=disability,
                       rural=rural, land_owner=land_owner, no_pucca_house=no_pucca_house)
        errors = validate_profile(profile)
        if errors:
            for e in errors:
                st.error(e)
        else:
            with st.spinner("Checking your profile against all schemes..."):
                results = match_schemes(schemes, profile)
                groups = group_results(results)
                log_search(state, occupation, len(groups[ELIGIBLE]), len(groups[ADDITIONAL]))
                ss.summary = _bot().explain_results(profile, results, schemes)
            ss.profile, ss.results = profile, results
            ss.chat = []
            go("My Schemes")
            st.rerun()
    disclaimer()

# ---------------------------------------------------------------- DASHBOARD
elif page == "My Schemes":
    stepper(2)
    st.markdown("## 🎯 Your recommended schemes")
    if not ss.results:
        empty_state("🔍", "No matches yet", "Answer a few quick questions and we'll find schemes for you.")
        st.button("Find My Schemes →", type="primary", on_click=go, args=("Find Schemes",))
    else:
        groups = group_results(ss.results)
        top = st.columns([4, 1.2])
        top[0].markdown(profile_chips(ss.profile), unsafe_allow_html=True)
        top[1].button("✏️ Edit details", on_click=go, args=("Find Schemes",), use_container_width=True)
        m1, m2, m3 = st.columns(3)
        with m1:
            metric_card("Potentially eligible", str(len(groups[ELIGIBLE])), "✅", "green")
        with m2:
            metric_card("Need more info", str(len(groups[ADDITIONAL])), "❓", "amber")
        with m3:
            metric_card("Not eligible", str(len(groups[NOT_ELIGIBLE])), "⛔", "red")
        st.write("")
        if ss.summary:
            with st.container(border=True):
                st.markdown("**📋 Summary**")
                st.markdown(ss.summary)
        disclaimer()
        st.write("")
        tabs = st.tabs([f"✅ Likely ({len(groups[ELIGIBLE])})",
                        f"❓ Need more info ({len(groups[ADDITIONAL])})",
                        f"⛔ Not eligible ({len(groups[NOT_ELIGIBLE])})"])
        hints = {ELIGIBLE: "Start here — these match your details.",
                 ADDITIONAL: "Choose a definite answer instead of “Not sure” to firm these up.",
                 NOT_ELIGIBLE: "Based on the details you gave. Edit them if anything was wrong."}
        for tab, key in zip(tabs, (ELIGIBLE, ADDITIONAL, NOT_ELIGIBLE)):
            with tab:
                st.caption(hints[key])
                if not groups[key]:
                    empty_state("📭", "Nothing here", "No schemes in this group.")
                for i, r in enumerate(groups[key]):
                    scheme_card(r, i)
        st.button("💬 Ask the assistant about these →", type="primary", on_click=go, args=("AI Assistant",))

# ---------------------------------------------------------------- CHAT
elif page == "AI Assistant":
    stepper(3)
    st.markdown("## 💬 Ask Saath")
    st.caption("Answers come from the scheme dataset bundled with this app — no internet or API key needed. "
               "Eligibility is decided by the rule engine.")
    bot = _bot()
    top_name = None
    if ss.results:
        elig = group_results(ss.results)[ELIGIBLE]
        top_name = elig[0]["scheme"]["name"].split(" (")[0] if elig else None
    samples = ["Compare PM-KISAN and Atal Pension Yojana", "Explain how to apply for PMJJBY and PMSBY"]
    samples.insert(1, f"What documents do I need for {top_name}?" if top_name else "Which schemes help street vendors?")
    if not ss.chat:
        st.markdown("<div class='ss-help'>Try one of these, or type your own question below:</div>", unsafe_allow_html=True)
        for col, q in zip(st.columns(len(samples)), samples):
            if col.button(q, use_container_width=True):
                ss["pending"] = q
    else:
        if st.button("🗑️ Clear chat"):
            ss.chat = []
            st.rerun()
    for m in ss.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    question = st.chat_input("Ask about a scheme, its benefits, documents or how to apply…") or ss.pop("pending", None)
    if question:
        shown = question
        if top_name:
            for phrase in ("my top scheme", "my first scheme", "top scheme"):
                question = question.replace(phrase, top_name)
        with st.chat_message("user"):
            st.markdown(shown)
        with st.chat_message("assistant"):
            with st.spinner("Looking it up…"):
                answer = bot.ask(question, ss.chat, schemes, ss.profile, ss.results)
            st.markdown(answer)
        ss.chat += [{"role": "user", "content": shown}, {"role": "assistant", "content": answer}]
    if ss.profile is None:
        st.info("Tip: complete **Find Schemes** first so the assistant can use your matches.", icon="💡")
        st.button("📝 Find my schemes", on_click=go, args=("Find Schemes",))
    disclaimer()

# ---------------------------------------------------------------- ABOUT
else:
    st.markdown("## ℹ️ About Scheme Saath")
    st.write("Scheme Saath helps Indian citizens discover Central and State Government schemes they may qualify for.")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("""**How it works**
1. You enter basic details (no Aadhaar, bank or other sensitive data).
2. A rule-based Python engine compares them with each scheme's published criteria.
3. Results are grouped as *Potentially eligible*, *Additional information required* or *Not eligible*, with reasons.
4. A local keyword-based assistant answers questions from the bundled scheme dataset. No external AI API is used.""")
    with c2:
        with st.container(border=True):
            st.markdown(f"""**Data & accuracy**
- The starter dataset covers **{len(schemes)} schemes**, based on public descriptions from official government sources.
- Entries are marked **not yet verified** until checked against the live official source. Rules, amounts and links change — always confirm on the official website.
- “Potentially eligible” is never a guarantee. Some conditions (e.g. official beneficiary lists) can only be checked by the authority.""")
    st.write("")
    disclaimer()
