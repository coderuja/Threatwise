"""THREATWISE PromptWars 2026 prototype."""

from __future__ import annotations

import streamlit as st

from threatwise.engine import assess_content
from threatwise.storage import HistoryStore


st.set_page_config(page_title="THREATWISE | Personal Cyber Safety", page_icon="🛡️", layout="wide")
st.markdown("""<style>
:root { --ink: #060d1c; --panel: rgba(11, 28, 54, .82); --line: rgba(97, 188, 255, .25); --cyan: #64dcff; --blue: #297cff; --danger: #ff5364; }
.stApp { background-color: var(--ink); background-image: radial-gradient(circle at 80% 4%, rgba(49, 115, 255, .35), transparent 29rem), linear-gradient(rgba(94, 166, 255, .045) 1px, transparent 1px), linear-gradient(90deg, rgba(94, 166, 255, .045) 1px, transparent 1px); background-size: auto, 38px 38px, 38px 38px; color: #eaf5ff; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #071225, #09172a 62%, #06101f); border-right: 1px solid rgba(104, 193, 255, .22); }
[data-testid="stSidebar"] h1 { color: #dff6ff; letter-spacing: .06em; }
[data-testid="stSidebar"] .stRadio label { border-radius: 9px; padding: .28rem .35rem; transition: .2s ease; }
[data-testid="stSidebar"] .stRadio label:hover { background: rgba(86, 190, 255, .1); }
[data-testid="stMainBlockContainer"] { max-width: 1220px; padding-top: 2rem; }
.tw-hero { position: relative; overflow: hidden; min-height: 250px; margin: 0 0 1.45rem; padding: 2rem 2.1rem; border: 1px solid rgba(110, 206, 255, .34); border-radius: 22px; background: linear-gradient(112deg, rgba(8, 25, 55, .96) 0%, rgba(11, 49, 99, .82) 55%, rgba(8, 24, 58, .78) 100%); box-shadow: 0 18px 55px rgba(0,0,0,.28), inset 0 0 55px rgba(46, 159, 255, .08); }
.tw-hero:before { content: ""; position: absolute; inset: 0; opacity: .42; background: repeating-linear-gradient(90deg, transparent 0 36px, rgba(100,220,255,.09) 37px 38px), linear-gradient(145deg, transparent 40%, rgba(71, 173, 255, .12) 41%, transparent 42%); pointer-events: none; }
.tw-copy { position: relative; z-index: 1; max-width: 66%; }
.tw-kicker { color: var(--cyan); font-size: .72rem; font-weight: 800; letter-spacing: .17em; text-transform: uppercase; }
.tw-hero h1 { margin: .4rem 0 .65rem; font-size: clamp(2rem, 4vw, 3.3rem); line-height: 1; letter-spacing: -.045em; color: #f4fbff; }
.tw-hero p { margin: 0; max-width: 44rem; color: #c4d9ef; font-size: 1.04rem; }
.tw-chip-row { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: 1.15rem; }
.tw-chip { border: 1px solid rgba(124, 212, 255, .34); background: rgba(40, 125, 211, .14); color: #d9f4ff; border-radius: 999px; padding: .3rem .62rem; font-size: .76rem; }
.tw-orbit { position: absolute; z-index: 1; right: 7%; top: 50%; width: 164px; height: 164px; transform: translateY(-50%); border: 2px solid rgba(156, 232, 255, .7); border-radius: 50%; box-shadow: 0 0 0 17px rgba(64, 172, 255, .08), 0 0 52px rgba(54, 177, 255, .55); display: grid; place-items: center; color: #f8fdff; font-size: 4rem; text-shadow: 0 0 22px #62cfff; }
.tw-orbit:before, .tw-orbit:after { content: ""; position: absolute; border: 1px solid rgba(126, 222, 255, .38); border-radius: 50%; }
.tw-orbit:before { width: 205px; height: 205px; border-left-color: transparent; transform: rotate(32deg); }
.tw-orbit:after { width: 130px; height: 130px; border-right-color: transparent; transform: rotate(-36deg); }
.tw-panel { border: 1px solid var(--line); border-radius: 16px; padding: 1.2rem; background: linear-gradient(160deg, rgba(16, 41, 76, .88), rgba(8, 21, 43, .88)); box-shadow: inset 0 1px rgba(255,255,255,.035); }
.tw-panel h3 { margin: 0 0 .75rem; color: #ecf8ff; }
.tw-status { display: flex; align-items: center; gap: .65rem; padding: .72rem 0; border-bottom: 1px solid rgba(124, 212, 255, .12); color: #b9d4ea; font-size: .88rem; }
.tw-status:last-child { border-bottom: 0; } .tw-dot { width: 8px; height: 8px; border-radius: 50%; background: #58edbd; box-shadow: 0 0 12px #58edbd; }
.stButton > button[kind="primary"] { background: linear-gradient(90deg, #e84962, #ff6976) !important; box-shadow: 0 8px 25px rgba(241, 73, 96, .22); border: 0 !important; font-weight: 800 !important; letter-spacing: .01em; }
.stTextArea textarea, .stSelectbox [data-baseweb="select"] > div { background: rgba(7, 20, 41, .86) !important; border-color: rgba(108, 203, 255, .26) !important; color: #e9f7ff !important; }
[data-testid="stMetric"] { padding: 1rem; border: 1px solid rgba(100, 205, 255, .18); border-radius: 14px; background: rgba(9, 29, 58, .58); }
@media (max-width: 760px) { .tw-copy { max-width: 100%; } .tw-orbit { opacity: .22; right: -2%; } .tw-hero { min-height: 220px; padding: 1.5rem; } }
</style>""", unsafe_allow_html=True)


@st.cache_resource
def history() -> HistoryStore:
    return HistoryStore()


def hero(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'''<section class="tw-hero"><div class="tw-copy"><div class="tw-kicker">{kicker}</div><h1>{title}</h1><p>{subtitle}</p><div class="tw-chip-row"><span class="tw-chip">EXPLAINABLE SIGNALS</span><span class="tw-chip">LOCAL-FIRST</span><span class="tw-chip">NO LINK FETCHING</span></div></div><div class="tw-orbit">🛡️</div></section>''',
        unsafe_allow_html=True,
    )


def show_assessment(assessment) -> None:
    icons = {"LOW": "🟢", "MEDIUM": "🟠", "HIGH": "🔴"}
    st.markdown("### Threat assessment")
    first, second, third = st.columns(3)
    first.metric("Risk", f"{icons[assessment.risk.name]} {assessment.risk.name}")
    second.metric("Evidence score", assessment.score)
    third.metric("Confidence", assessment.confidence)
    st.caption(f"Source: {assessment.source}. {assessment.limitations}")
    st.markdown(f"**Likely pattern:** {assessment.category}")
    st.markdown("### Observable evidence")
    if assessment.findings:
        for finding in assessment.findings:
            st.write(f"**{finding.label}:** {finding.explanation}")
    else:
        st.info("No strong automated signals were detected. Unexpected requests can still deserve independent verification.")
    if assessment.ai_context:
        st.subheader("AI-assisted context")
        st.info(assessment.ai_context)
    st.markdown("### Safer next steps")
    for index, step in enumerate(assessment.next_steps, 1):
        st.write(f"{index}. {step}")


def scanner() -> None:
    hero("Cross-channel safety network", "THREATWISE", "Know what a suspicious message is asking you to do before you click, pay, or share private information.")
    scan_column, intel_column = st.columns([1.7, .75], gap="large")
    with scan_column:
        st.markdown("### Run a threat scan")
        input_type = st.selectbox("Scan source", ["Message", "Email", "URL", "Offer"])
        content = st.text_area("Paste suspicious content", height=235, placeholder="Paste a message, email, URL, or offer. THREATWISE analyzes only what you provide.")
        left, right = st.columns(2)
        with left:
            use_ai = st.checkbox("Add optional local AI context", value=True)
        with right:
            save = st.checkbox("Save in local history", help="History stays on this device and can be deleted from the dashboard.")
    with intel_column:
        st.markdown('''<div class="tw-panel"><h3>Protection status</h3><div class="tw-status"><span class="tw-dot"></span>Rule engine online</div><div class="tw-status"><span class="tw-dot"></span>Link fetching disabled</div><div class="tw-status"><span class="tw-dot"></span>History is opt-in</div><div class="tw-status"><span class="tw-dot"></span>AI context is optional</div></div>''', unsafe_allow_html=True)
        st.caption("THREATWISE assesses risk signals. It never claims a sender or link is confirmed malicious.")
    if st.button("Run protected scan  →", type="primary", use_container_width=True):
        if not content.strip():
            st.warning("Paste content before scanning.")
        else:
            with st.spinner("Reviewing observable safety signals…"):
                assessment = assess_content(content.strip(), include_ai=use_ai)
            if save:
                history().save(input_type, content.strip(), assessment)
                st.success("Saved in local history.")
            show_assessment(assessment)


def dashboard() -> None:
    hero("Local-only history", "Security dashboard", "Review scans you explicitly chose to save. Export or permanently delete them at any time.")
    store = history()
    summary = store.summary()
    columns = st.columns(3)
    for column, level in zip(columns, ("HIGH", "MEDIUM", "LOW")):
        column.metric(f"{level.title()} risk", summary[level])
    recent = store.recent()
    if not recent:
        st.info("No local history yet.")
        return
    st.dataframe(recent, hide_index=True, use_container_width=True)
    st.download_button("Export history as CSV", store.export_csv(), "threatwise-history.csv", "text/csv", use_container_width=True)
    with st.expander("Privacy controls"):
        st.warning("Deleting history permanently removes saved content and reports from this device.")
        confirmed = st.checkbox("I understand this cannot be undone.")
        if st.button("Delete all local history", disabled=not confirmed, type="primary"):
            store.clear()
            st.rerun()


def recovery() -> None:
    hero("Contain, recover, learn", "Incident recovery", "Practical next steps after a suspicious interaction. Contact your provider through a verified channel if money or account access is at risk.")
    event = st.selectbox("What happened?", ["I clicked a suspicious link", "I shared an OTP, password, or PIN", "I sent money", "I suspect an account takeover"])
    guides = {
        "I clicked a suspicious link": ["Close the page and do not enter more information or download files.", "Change any password you entered through the provider's official site.", "Run a trusted device security scan and install updates."],
        "I shared an OTP, password, or PIN": ["Reset the affected password from the official app or site.", "End other sessions and enable multi-factor authentication.", "Contact official support—not a number in the suspicious message."],
        "I sent money": ["Contact the bank or payment provider immediately through its official app or verified number.", "Keep transaction details and screenshots as evidence.", "Use your local official fraud-reporting channel for further help."],
        "I suspect an account takeover": ["Use a known-safe device to reset the password.", "Review recovery email, phone number, sessions, forwarding rules, and recent transactions.", "Warn contacts if the account could send messages on your behalf."],
    }
    for number, step in enumerate(guides[event], 1):
        st.write(f"{number}. {step}")


def awareness() -> None:
    hero("Build safer habits", "Awareness center", "A single signal is not proof. Risk rises when pressure, money, credentials, and unknown links appear together.")
    answer = st.radio("An urgent account message asks for an OTP. What is the safest first step?", ["Reply with the OTP", "Open its link to check", "Use the official app or a known official contact channel"], index=None)
    if answer:
        if answer.startswith("Use the official"):
            st.success("Correct. Do not use the unverified message's link or contact details.")
        else:
            st.error("That could put the account at risk. Verify independently through an official channel.")


with st.sidebar:
    st.title("THREATWISE")
    page = st.radio("Navigate", ["Threat Scanner", "Security Dashboard", "Incident Recovery", "Awareness Center"])
    st.caption("AI assists interpretation; it does not verify threat intelligence.")

{"Threat Scanner": scanner, "Security Dashboard": dashboard, "Incident Recovery": recovery, "Awareness Center": awareness}[page]()
