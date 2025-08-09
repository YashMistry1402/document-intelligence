"""Extract structured data from documents using LLMs."""
import json, os, argparse
import pdfplumber
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "ollama"),
                base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"))
MODEL = os.getenv("MODEL", "qwen2.5:1.5b")

SCHEMAS = {
    "invoice": {
        "supplier": "string", "invoice_number": "string",
        "date": "YYYY-MM-DD", "due_date": "YYYY-MM-DD",
        "amount_ex_gst": "number", "gst": "number", "total": "number",
        "description": "string"
    },
    "payslip": {
        "employer": "string", "employee": "string",
        "pay_period_start": "YYYY-MM-DD", "pay_period_end": "YYYY-MM-DD",
        "gross_pay": "number", "tax": "number", "net_pay": "number",
        "superannuation": "number"
    },
    "statement": {
        "bank": "string", "account_number": "string (last 4 digits only)",
        "period_start": "YYYY-MM-DD", "period_end": "YYYY-MM-DD",
        "opening_balance": "number", "closing_balance": "number",
        "transactions": [{"date": "YYYY-MM-DD", "description": "string", "amount": "number"}]
    }
}

def extract_text(pdf_path: str) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        return "\n".join(p.extract_text() or "" for p in pdf.pages)

def extract_fields(text: str, doc_type: str) -> dict:
    schema = json.dumps(SCHEMAS.get(doc_type, {}), indent=2)
    prompt = f"""Extract the following fields from this document and return as JSON.
Only include fields present in the document. Use null for missing fields.

Schema:
{schema}

Document text:
{text[:3000]}

Return only valid JSON, no explanation."""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0
    )
    content = response.choices[0].message.content.strip()
    # strip markdown code block if present
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"): content = content[4:]
    return json.loads(content)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--type", required=True, choices=list(SCHEMAS.keys()))
    args = parser.parse_args()
    text = extract_text(args.file)
    result = extract_fields(text, args.type)
    print(json.dumps(result, indent=2))
