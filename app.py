import streamlit as st
from analyzer import analyze_document, ask_followup

st.set_page_config(page_title="Plain-English Bill & Contract Explainer", page_icon="📄", layout="wide")

st.title("📄 Plain-English Bill & Contract Explainer")
st.caption("Upload a confusing bill, medical invoice, or contract—or paste text—to get a jargon-free breakdown and red-flag check.")

# Initialize session state to store results across reruns
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "doc_payload" not in st.session_state:
    st.session_state.doc_payload = {}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- Input Section ---
tab_upload, tab_paste = st.tabs(["📁 Upload File (PDF / Image)", "📋 Paste Text"])

uploaded_file = None
pasted_text = ""

with tab_upload:
    uploaded_file = st.file_uploader(
        "Choose a PDF, JPG, or PNG file",
        type=["pdf", "jpg", "jpeg", "png"],
    )

with tab_paste:
    pasted_text = st.text_area(
        "Paste your bill notice, email, or contract clause here",
        height=180,
        placeholder="e.g., Dear Customer, your promotional rate expires on...",
    )

if st.button("🔍 Explain Document", type="primary", use_container_width=True):
    if not uploaded_file and not pasted_text.strip():
        st.warning("Please upload a file or paste some text first.")
    else:
        with st.spinner("Reading fine print and checking for hidden fees..."):
            try:
                if uploaded_file:
                    file_bytes = uploaded_file.read()
                    mime_type = uploaded_file.type
                    result = analyze_document(file_bytes=file_bytes, mime_type=mime_type)
                    st.session_state.doc_payload = {"file_bytes": file_bytes, "mime_type": mime_type}
                else:
                    result = analyze_document(raw_text=pasted_text.strip())
                    st.session_state.doc_payload = {"raw_text": pasted_text.strip()}

                st.session_state.analysis = result
                st.session_state.chat_history = []  # Reset chat for new document
            except Exception as e:
                st.error(f"Something went wrong: {e}")

# --- Results Display ---
if st.session_state.analysis:
    res = st.session_state.analysis
    st.divider()

    # 1. Top Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Document Type", res.document_type)
    col2.metric("From", res.provider_or_sender)
    col3.metric("Total Amount Due", res.total_amount_due)
    col4.metric("Due Date / Deadline", res.due_date)

    # 2. TL;DR Summary & Next Steps
    left_col, right_col = st.columns(2)
    with left_col:
        st.subheader("💡 Quick Summary (TL;DR)")
        for item in res.tldr_summary:
            st.markdown(f"- {item}")

    with right_col:
        st.subheader("✅ Recommended Next Steps")
        for step in res.recommended_next_steps:
            st.markdown(f"- {step}")

    # 3. Red Flags & Warnings
    st.subheader("🚩 Red Flags & Things to Watch Out For")
    if not res.red_flags:
        st.success("No major red flags or hidden penalties detected!")
    else:
        for flag in res.red_flags:
            sev = flag.severity.lower()
            msg = f"**{flag.title} ({flag.severity} Priority):** {flag.explanation}"
            if "high" in sev:
                st.error(msg)
            elif "medium" in sev:
                st.warning(msg)
            else:
                st.info(msg)

    # 4. Line-by-Line Jargon Breakdown
    st.subheader("📖 Charges & Terms in Plain English")
    for line in res.jargon_breakdown:
        amount_badge = f" — **{line.amount}**" if line.amount and line.amount != "N/A" else ""
        with st.expander(f"{line.item}{amount_badge}", expanded=True):
            st.write(line.plain_english)

    # 5. Follow-up Q&A Chat
    st.divider()
    st.subheader("💬 Ask a Follow-Up Question")
    for role, text in st.session_state.chat_history:
        with st.chat_message(role):
            st.write(text)

    user_q = st.chat_input("e.g., How do I cancel before the fee kicks in? Why is tax so high?")
    if user_q:
        st.session_state.chat_history.append(("user", user_q))
        with st.chat_message("user"):
            st.write(user_q)

        with st.chat_message("assistant"):
            with st.spinner("Checking document..."):
                answer = ask_followup(
                    question=user_q,
                    analysis_summary=res.model_dump_json(),
                    **st.session_state.doc_payload,
                )
                st.write(answer)
                st.session_state.chat_history.append(("assistant", answer))
