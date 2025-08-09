# Document Intelligence

Extract structured data from PDFs using LLMs — invoices, payslips, statements, contracts.

## Features
- PDF text extraction
- LLM-powered field extraction (amounts, dates, names, references)
- Schema validation on output
- Batch processing with SQLite deduplication
- Supports local (Ollama) and cloud (OpenAI) LLMs

## Supported Document Types
- Invoices → supplier, amount, due date, line items
- Payslips → gross, net, tax, pay period
- Bank statements → transactions list
- Contracts → parties, dates, key clauses

## Usage
```bash
python src/extract.py --file invoice.pdf --type invoice
```
