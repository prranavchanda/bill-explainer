from analyzer import analyze_document

with open("sample_bill.pdf", "rb") as f:
    result = analyze_document(f.read(), mime_type="application/pdf")

print(f"Type: {result.document_type} | From: {result.provider_or_sender}")
print(f"Amount Due: {result.total_amount_due} | Due Date: {result.due_date}\n")

print("--- TL;DR ---")
for bullet in result.tldr_summary:
    print(f"• {bullet}")

print("\n--- RED FLAGS ---")
for flag in result.red_flags:
    print(f"[{flag.severity}] {flag.title}: {flag.explanation}")
