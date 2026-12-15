from collections import Counter
from datetime import datetime, timezone
import streamlit as st
from triage import EXAMPLES
from drafting import analyse

CASES = {
    "Frustrated supplier · 75%": (
        "Hi team, I'm getting a bit frustrated. I've spent nearly an hour filling out "
        "the packaging information for our products and the progress bar is still showing "
        "75%. I have no idea what I'm missing. Can someone please help me?"
    ),
    **EXAMPLES,
}

st.set_page_config(page_title="Supplier desk", page_icon="📦", layout="wide")
st.caption("SUPPLIER DESK  /  INDEPENDENT PORTFOLIO DEMO  •  SYNTHETIC DATA ONLY")
st.title("Packaging support")
st.caption("Designed and built by Fabrizio Lucci")
st.caption("Optional OpenAI drafting · Human review required · No messages sent · Session only")
state = st.session_state
history = state.setdefault("history", [])
desk, insights = st.tabs(["Review desk", "Product signals"])

def record(reject):
    _, ticket, result = state.pop("pending")
    reply = state.reply
    edited = reply != result["draft"]
    if reject:
        decision = "Rejected"
    elif result["route"] == "Escalate":
        decision = "Escalated"
    else:
        decision = "Corrected" if edited else "Approved"
    history.append(dict(**result, ticket=ticket, reviewed_text=reply,
                        decision=decision, edited=edited,
                        time=datetime.now(timezone.utc).isoformat()))
    state.notice = f"{decision} · Review #{len(history)} recorded. Nothing sent."


with desk:
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.subheader("Supplier ticket")
        sample = st.selectbox("Example", list(CASES))
        ticket = st.text_area("English message", CASES[sample], height=155,
                              max_chars=800, key=sample)
        use_ai = st.checkbox("Generate with OpenAI", key="use_ai",
                             on_change=lambda: state.pop("pending", None))
        st.caption("When enabled, analysis may send this fictional ticket to OpenAI and incur API charges. No personal data.")
        if st.button("Analyse ticket", type="primary", disabled=not ticket.strip()):
            state.pending = (sample, ticket, analyse(ticket, use_ai))
            state.reply = state.pending[2]["draft"]
    with right:
        st.subheader("Operator review")
        pending = state.get("pending")
        if pending and pending[:2] == (sample, ticket):
            result = pending[2]
            st.markdown(f"**{result['route']}** · {result['category']} · {result['priority']} priority")
            st.caption(result["mode"])
            st.info(result["evidence"])
            if result["source"]:
                st.markdown(f"[Read Phantm’s public guidance]({result['source']})")
            reply = st.text_area("Proposed reply", key="reply", height=175, max_chars=1200)
            yes, no = st.columns(2)
            escalate = result["route"] == "Escalate"
            yes.button("Log escalation" if escalate else "Approve draft",
                       type="primary", disabled=not reply.strip(), on_click=record, args=(False,))
            no.button("Reject draft", on_click=record, args=(True,))
        elif "notice" in state:
            st.success(state.pop("notice"))
        else:
            st.write("Analyse the ticket to check the evidence and review a draft.")

with insights:
    st.subheader("Reviewed tickets")
    st.caption("Synthetic session • Each logged decision counts once, including repeat submissions.")
    total = len(history)
    counts = Counter(row["category"] for row in history)
    decisions = Counter(row["decision"] for row in history)
    candidates = sum(row["route"] == "Guide" and row["decision"] == "Approved" for row in history)
    a, b, c = st.columns(3)
    a.metric("Reviews", total)
    b.metric("Draft automation potential", f"{candidates/total:.0%}" if total else "—")
    c.metric("Illustrative time saved", f"{4*candidates} min")
    st.caption(f"Assume 6 min manually and 2 min for unchanged guidance approvals. Other cases stay at 6 min. Estimated handling time {6*total - 4*candidates} min vs {6*total} min manually. No measured outcomes.")
    st.write(" · ".join(f"{key} {decisions[key]}" for key in ("Approved","Corrected","Rejected","Escalated")))
    if total:
        st.bar_chart({"Category": list(counts), "Tickets": list(counts.values())},
                     x="Category", y="Tickets", horizontal=True, height=220)
        if counts["Absent layer"] >= 2:
            st.info("Repeated symptom — suppliers report absent layers. Hypothesis — the existing option may be hard to find. Check distinct suppliers and compare repeat contacts before and after showing a packing example. Phantm already documented this issue. No confirmed cause in this session.")
        elif max(counts.values()) >= 2:
            st.info("Repeated category. Compare the original messages and verify the affected step before attributing a cause.")
        with st.expander("Review history · latest first"):
            for row in reversed(history):
                st.json(row)
