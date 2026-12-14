import streamlit as st
from analyzer import analyze_document, ask_followup

st.set_page_config(page_title="Plain-English Bill & Contract Explainer", page_icon="📄", layout="wide")

st.title("📄 Plain-English Bill & Contract Explainer")
st.caption("Upload a confusing bill, medical invoice, or contract—or try a sample—to get a jargon-free breakdown and red-flag check.")

SAMPLE_DOCUMENTS = {
    "⚡ Electricity Bill with Hidden Fuel Adjustment (India)": (
        "SOUTHERN POWER DISTRIBUTION COMPANY LTD\n"
        "Consumer No: 104928371 | Billing Date: 10-Dec-2026 | Due Date: 24-Dec-2026\n"
        "Units Consumed: 315 kWh (Tariff Category: LT-I Domestic)\n"
        "Energy Charges: 1,890.00\n"
        "Fixed Charges: 110.00\n"
        "Customer Charges: 85.00\n"
        "Electricity Duty: 18.90\n"
        "FPPCA / True-Up Surcharge (FY 2024-25 Arrears): 412.50\n"
        "Total Payable Before Due Date: 2,516.40\n"
        "Note: Late payment attracts 1.5% monthly surcharge plus disconnection notice after 15 days."
    ),
    "🏥 Hospital Outpatient & Lab Invoice": (
        "CITY CARE MULTISPECIALTY HOSPITAL - PATIENT BILLING SUMMARY\n"
        "Invoice #INV-88421 | Date: 12-Dec-2026 | Payment Due: Immediate upon discharge\n"
        "1. Specialist Consultation (Dr. R. Sharma): ₹1,200.00\n"
        "2. Comprehensive Metabolic & Lipid Panel: ₹3,450.00\n"
        "3. Consumables & Biomedical Waste Handling Fee: ₹950.00\n"
        "4. Out-of-Network Diagnostic Processing Surcharge (18%): ₹621.00\n"
        "5. Administrative File & Registration Fee: ₹500.00\n"
        "Total Billed: ₹6,721.00 | Insurance Pre-Auth Applied: ₹0.00 (Non-network lab)\n"
        "Disclaimer: Unpaid balances after 7 days are automatically referred to third-party recovery."
    ),
    "🏠 Residential Rental Lease Renewal Clause": (
        "RESIDENTIAL LEASE AGREEMENT - SECTION 14 (RENEWAL & LOCK-IN)\n"
        "Landlord: Metro Heights Properties | Monthly Rent: ₹28,000 | Security Deposit: ₹1,12,000\n"
        "14.1 Lock-in Period: Tenant agrees to a mandatory 11-month lock-in period. Early termination "
        "by Tenant forfeits 100% of the Security Deposit as liquidated damages.\n"
        "14.2 Auto-Renewal & Escalation: Unless Tenant delivers written notice via registered post at least "
        "60 days prior to expiration, this lease automatically renews for another 11 months with an "
        "automatic 10% rent escalation (₹30,800/month).\n"
        "14.3 Move-Out Painting Deduction: Regardless of wall condition, a flat painting and deep-cleaning "
        "fee of ₹18,500 shall be deducted from the Security Deposit upon vacating."
    ),
}

if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "doc_payload" not in st.session_state:
    st.session_state.doc_payload = {}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

def run_analysis(file_bytes=None, mime_type=None, raw_text=None):
    with st.spinner("Reading fine print and checking for hidden fees..."):
        try:
            result = analyze_document(file_bytes=file_bytes, mime_type=mime_type, raw_text=raw_text)
            if file_bytes and mime_type:
                st.session_state.doc_payload = {"file_bytes": file_bytes, "mime_type": mime_type}
            else:
                st.session_state.doc_payload = {"raw_text": raw_text}
            st.session_state.analysis = result
            st.session_state.chat_history = []
        except Exception as e:
            st.error(f"Something went wrong: {e}")

tab_sample, tab_upload, tab_paste = st.tabs([
    "✨ Try a Sample",
    "📁 Upload File (PDF / Image)",
    "📋 Paste Text",
])

with tab_sample:
    selected_sample = st.selectbox("Pick a sample document to test immediately:", list(SAMPLE_DOCUMENTS.keys()))
    with st.expander("Preview sample document text", expanded=False):
        st.code(SAMPLE_DOCUMENTS[selected_sample], language="text")
    if st.button("🚀 Analyze Sample Document", type="primary", use_container_width=True):
        run_analysis(raw_text=SAMPLE_DOCUMENTS[selected_sample])

with tab_upload:
    uploaded_file = st.file_uploader("Choose a PDF, JPG, or PNG file", type=["pdf", "jpg", "jpeg", "png"])
    if st.button("🔍 Explain Uploaded File", type="primary", use_container_width=True):
        if not uploaded_file:
            st.warning("Please upload a PDF or image file first.")
        else:
            run_analysis(file_bytes=uploaded_file.read(), mime_type=uploaded_file.type)

with tab_paste:
    pasted_text = st.text_area(
        "Paste your bill notice, email, or contract clause here",
        height=180,
        placeholder="e.g., Dear Customer, your promotional rate expires on...",
    )
    if st.button("🔍 Explain Pasted Text", type="primary", use_container_width=True):
        if not pasted_text.strip():
            st.warning("Please paste some text first.")
        else:
            run_analysis(raw_text=pasted_text.strip())

if st.session_state.analysis:
    res = st.session_state.analysis
    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Document Type", res.document_type)
    col2.metric("From", res.provider_or_sender)
    col3.metric("Total Amount Due", res.total_amount_due)
    col4.metric("Due Date / Deadline", res.due_date)

    left_col, right_col = st.columns(2)
    with left_col:
        st.subheader("💡 Quick Summary (TL;DR)")
        for item in res.tldr_summary:
            st.markdown(f"- {item}")

    with right_col:
        st.subheader("✅ Recommended Next Steps")
        for step in res.recommended_next_steps:
            st.markdown(f"- {step}")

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

    st.subheader("📖 Charges & Terms in Plain English")
    for line in res.jargon_breakdown:
        amount_badge = f" — **{line.amount}**" if line.amount and line.amount != "N/A" else ""
        with st.expander(f"{line.item}{amount_badge}", expanded=True):
            st.write(line.plain_english)

    st.divider()
    st.subheader("💬 Ask a Follow-Up Question")
    for role, text in st.session_state.chat_history:
        with st.chat_message(role):
            st.write(text)

    user_q = st.chat_input("e.g., How do I avoid the auto-renewal hike? Why is the FPPCA charge so high?")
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
