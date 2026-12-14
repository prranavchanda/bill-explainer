import os
from typing import List, Optional
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# 1. Define the structured output schema
class RedFlag(BaseModel):
    title: str = Field(description="Short title of the warning, e.g., 'Late Payment Penalty' or 'Auto-Renewal Clause'")
    explanation: str = Field(description="Plain-English explanation of why this matters and how much it could cost")
    severity: str = Field(description="High, Medium, or Low")

class LineItem(BaseModel):
    item: str = Field(description="Name of the charge, fee, or contract term")
    amount: Optional[str] = Field(description="Dollar/currency amount if applicable, otherwise 'N/A'")
    plain_english: str = Field(description="Simple, jargon-free explanation of what this actually means")

class DocumentAnalysis(BaseModel):
    document_type: str = Field(description="e.g., Electricity Bill, Medical Invoice, Credit Card Statement, Rental Lease")
    provider_or_sender: str = Field(description="Name of the company, hospital, or landlord")
    total_amount_due: str = Field(description="Total amount to pay with currency symbol, or 'No payment due' for contracts")
    due_date: str = Field(description="Exact due date or effective deadline, or 'Not specified'")
    tldr_summary: List[str] = Field(description="3 short, simple bullet points summarizing the entire document")
    red_flags: List[RedFlag] = Field(description="Hidden fees, penalties, price hikes, or strict deadlines to watch out for")
    jargon_breakdown: List[LineItem] = Field(description="Key charges or confusing legal/billing terms translated simply")
    recommended_next_steps: List[str] = Field(description="Clear, actionable steps the user should take right now")

# 2. System prompt tuned for everyday clarity
SYSTEM_PROMPT = """
You are a helpful consumer advocate who explains confusing bills, invoices, financial statements, 
and contracts to everyday people in plain, simple language.

Rules:
- Avoid legal or financial jargon. Explain things as if talking to a friend.
- Be vigilant about spotting hidden fees, rate increases, auto-renewal traps, and strict deadlines.
- Always preserve exact numbers, dates, and currency symbols from the document.
- If a field does not apply to the document (e.g., a contract with no immediate bill), state that clearly.
"""

def analyze_document(
    file_bytes: Optional[bytes] = None,
    mime_type: Optional[str] = None,
    raw_text: Optional[str] = None,
) -> DocumentAnalysis:
    """Analyzes a PDF, image, or raw pasted text using Gemini 2.5 Flash."""
    client = genai.Client()

    contents = []
    if file_bytes and mime_type:
        contents.append(types.Part.from_bytes(data=file_bytes, mime_type=mime_type))
    if raw_text:
        contents.append(f"Document Text:\n{raw_text}")

    contents.append(
        "Analyze this document and extract all key details, warnings, and plain-English explanations."
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=DocumentAnalysis,
            temperature=0.1,
        ),
    )
    return DocumentAnalysis.model_validate_json(response.text)


def ask_followup(
    question: str,
    analysis_summary: str,
    file_bytes: Optional[bytes] = None,
    mime_type: Optional[str] = None,
    raw_text: Optional[str] = None,
) -> str:
    """Answers follow-up user questions grounded strictly in the uploaded document."""
    client = genai.Client()

    contents = []
    if file_bytes and mime_type:
        contents.append(types.Part.from_bytes(data=file_bytes, mime_type=mime_type))
    if raw_text:
        contents.append(f"Document Text:\n{raw_text}")

    contents.append(
        f"Previous Analysis Context:\n{analysis_summary}\n\n"
        f"User Question: {question}\n"
        "Answer clearly in 2–4 plain-English sentences based only on the document."
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
        ),
    )
    return response.text

