"""THREATWISE PromptWars 2026 prototype."""

from __future__ import annotations

import streamlit as st

from threatwise.engine import assess_content
from threatwise.storage import HistoryStore


st.set_page_config(page_title="THREATWISE | Personal Cyber Safety", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.stApp { background: radial-gradient(circle at 82% 0%, #163456 0%, #0b1421 31%, #080c13 75%); }
[data-testid="stSidebar"] { background: #0a111d; border-right: 1px solid #29405c; }
.hero { padding: 1.5rem 1.6rem; border: 1px solid #34587d; border-radius: 18px; background: linear-gradient(120deg, rgba(22,57,95,.82), rgba(12,25,40,.8)); margin-bottom: 1.25rem; }
.eyebrow { color: #76b9ff; font-size: .76rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; }
.hero h1 { margin: .25rem 0 .4rem; } .hero p { margin: 0; color: #c3d4e8; }
.stButton > button[kind="primary"] { background: linear-gradient(90deg, #db465a, #f17079); border: 0; font-weight: 700; }
</style>""", unsafe_allow_html=True)


@st.cache_resource
def history() -> HistoryStore:
    return HistoryStore()


def hero(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def show_assessment(assessment) -> None:
    icons = {"LOW": "🟢", "MEDIUM": "🟠", "HIGH": "🔴"}
    st.subheader("Assessment")
    first, second, third = st.columns(3)
    first.metric("Risk", f"{icons[assessment.risk.name]} {assessment.risk.name}")
    second.metric("Evidence score", assessment.score)
    third.metric("Confidence", assessment.confidence)
    st.caption(f"Source: {assessment.source}. {assessment.limitations}")
    st.markdown(f"**Likely pattern:** {assessment.category}")
    st.subheader("Observable evidence")
    if assessment.findings:
        for finding in assessment.findings:
            st.write(f"**{finding.label}:** {finding.explanation}")
    else:
        st.info("No strong automated signals were detected. Unexpected requests can still deserve independent verification.")
    if assessment.ai_context:
        st.subheader("AI-assisted context")
        st.info(assessment.ai_context)
    st.subheader("Safer next steps")
    for index, step in enumerate(assessment.next_steps, 1):
        st.write(f"{index}. {step}")


def scanner() -> None:
    hero("Cross-channel safety", "🛡️ THREATWISE", "Explainable risk support for suspicious messages, emails, links, and offers. Links are never opened or fetched.")
    input_type = st.selectbox("What are you checking?", ["Message", "Email", "URL", "Offer"])
    content = st.text_area("Paste the content", height=220, placeholder="Paste a message, email, URL, or offer. THREATWISE will only analyze what you provide.")
    left, right = st.columns(2)
    with left:
        use_ai = st.checkbox("Add optional local AI context", value=True)
    with right:
        save = st.checkbox("Save this scan locally", help="History is stored only on this device and can be deleted from the dashboard.")
    if st.button("Analyze safely", type="primary", use_container_width=True):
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
