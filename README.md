# 📄 Plain-English Bill & Contract Explainer

An AI-powered consumer advocacy web application that translates confusing utility bills, medical invoices, bank notices, and rental agreements into plain, everyday language—while automatically flagging hidden fees, surcharges, and strict deadlines.

🔗 **Live Demo:** [<YOUR_STREAMLIT_APP_URL>](https://bill-explainer-44gq2lw6fgkeu6br8ryxrb.streamlit.app)

---

## ✨ Key Features

- **Multimodal Document Parsing:** Natively processes PDFs, smartphone photos (JPG/PNG) of paper bills, and pasted text without requiring external OCR pipelines.
- **Structured TL;DR & Key Metrics:** Extracts document type, provider, exact amount due (with regional currency inference), due dates, and a 3-bullet plain-English summary.
- **Automated Red-Flag Detector:** Identifies and prioritizes hidden surcharges (e.g., fuel/true-up adjustments), auto-renewal traps, lock-in penalties, and late fees.
- **Line-by-Line Jargon Breakdown:** Explains complex billing codes and legal clauses in simple terms.
- **Document-Grounded Follow-Up Q&A:** Interactive chat interface allowing users to ask specific questions anchored strictly to their uploaded document.
- **One-Click Sample Documents:** Built-in sample electricity bill, hospital invoice, and rental lease clause for instant testing.

---

## 🛠️ Tech Stack & Architecture

- **LLM & Multimodal Engine:** Google Gemini (`gemini-3.5-flash-lite`) via the `google-genai` SDK
- **Structured Outputs & Validation:** `Pydantic` schemas enforcing strict JSON extraction (`DocumentAnalysis`, `RedFlag`, `LineItem`)
- **Frontend & Deployment:** `Streamlit` & Streamlit Community Cloud

### Project Structure

```text
bill-explainer/
├── app.py              # Streamlit UI, sample documents, and session state Q&A
├── analyzer.py         # Gemini API integration, Pydantic schemas, and system prompts
├── requirements.txt    # Python dependencies
└── .gitignore          # Excludes virtual environments, secrets, and local test bills
```

---

## 🚀 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd bill-explainer
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your Gemini API key and run:**
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   streamlit run app.py
   ```
