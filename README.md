# InvoiceGuard — The Invoice That Almost Got Paid

**Built by:** Banoth Praveen Kumar

InvoiceGuard is a prototype invoice verification application designed to help accounts-payable teams identify possible invoice errors before payment.

It extracts invoice information, checks totals, detects possible duplicates and highlights missing or inconsistent information. Every invoice requires human review. The application does not initiate payments.

## 1. Problem Statement

Accounts teams receive supplier invoices in different formats, including PDFs and scanned documents. Manually entering invoice details can introduce errors and increase the risk of duplicate payments.

InvoiceGuard aims to reduce this risk by automating initial extraction and validation while keeping the final decision with a human clerk.

## 2. Key Features

- Upload PDF, JPG and PNG invoices.
- Extract vendor, invoice number, dates, currency and totals.
- Extract line items when the document format permits.
- Validate subtotal, tax and total calculations.
- Detect possible duplicate invoices using vendor name and invoice number.
- Flag missing required fields.
- Display extraction confidence indicators.
- Allow clerks to review and edit extracted information.
- Record human review outcomes.
- Keep payment execution outside the application.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| Database | SQLite |
| PDF text extraction | PyMuPDF |
| OCR support | Tesseract |
| Optional AI extraction | Gemini API |
| Frontend development server | Vite |

## 4. Project Structure

```text
InvoiceGuard/
├── backend/
│   ├── main.py
│   ├── extractor.py
│   ├── document_reader.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── index.html
├── test_invoices/
│   ├── 01_normal_invoice.pdf
│   ├── 02_duplicate_of_01.pdf
│   ├── 03_total_mismatch.pdf
│   ├── 04_missing_fields.pdf
│   └── 05_ambiguous_format.pdf
├── README.md
├── questions_assumptions.md
└── verification_log.md
```

## 5. Requirements

- Python 3.10 or newer
- Node.js 18 or newer
- npm
- Tesseract OCR for scanned-document OCR
- Gemini API key is optional

## 6. Installation and Setup

### Backend — Windows PowerShell

Open a terminal and run:

```powershell
cd InvoiceGuard\backend

py -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Start the FastAPI backend:

```powershell
python -m uvicorn main:app --reload --port 8000
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### Frontend — Open a second PowerShell terminal

```powershell
cd InvoiceGuard\frontend

npm install

npm run dev
```

Frontend URL: http://localhost:5173

Keep both terminals running while using the application.

## 7. Optional AI Configuration

Gemini integration is optional.

To enable it, configure `GEMINI_API_KEY` in the backend environment file.

The API key must remain on the backend and must never be committed to GitHub or exposed in frontend code.

When Gemini is not configured, InvoiceGuard uses its rule-based fallback extractor.

**Testing disclosure:** The five sample invoice tests documented in this project were performed using the rule-based fallback. Gemini AI extraction was not enabled during those tests.

## 8. Verification and Testing

Five sample invoices were uploaded and checked:

| Test file | Scenario | Observed result |
|---|---|---|
| 01_normal_invoice.pdf | Normal invoice | Correct fields and two line items extracted |
| 02_duplicate_of_01.pdf | Duplicate invoice | Possible duplicate warning displayed |
| 03_total_mismatch.pdf | Incorrect total | Arithmetic mismatch detected |
| 04_missing_fields.pdf | Missing information | Missing invoice number flagged |
| 05_ambiguous_format.pdf | Unusual invoice format | Fields extracted; date needs manual verification |

See `verification_log.md` for detailed observations and limitations.

## 9. Questions and Assumptions

The prototype uses provisional business rules because no council answers were supplied with the challenge.

See `questions_assumptions.md` for the questions, assumptions, known limitations and future improvements.

## 10. Human-in-the-Loop Approach

InvoiceGuard does not automatically authorize payments.

The application presents extracted information and validation warnings to a clerk. The clerk must inspect the original document and decide whether to keep the invoice for review, reject it or record a human approval decision.

A recorded approval is only a prototype review outcome. No payment is initiated.

## 11. AI Usage Disclosure

ChatGPT was used during development to help plan the architecture, scaffold and review code, explain extraction approaches and identify edge cases.

The code was adapted and tested locally. Five sample invoices were manually uploaded and their displayed extraction and validation results were checked.

Gemini was not enabled during the recorded tests. Rule-based fallback extraction was used.

The developer is responsible for reviewing and understanding the submitted implementation.

## 12. Known Limitations

- Rule-based extraction may not handle every invoice layout.
- Complex tables may not produce complete line-item extraction.
- Ambiguous date formats require manual verification.
- OCR results depend on scan quality and OCR configuration.
- Duplicate detection is a basic signal and does not prove fraud.
- The prototype uses a local SQLite database.
- Authentication, production-grade authorization and payment-system integration are not implemented.

## 13. Future Improvements

- Improve AI-based structured extraction.
- Add stronger OCR and table recognition.
- Add supplier master-data validation.
- Improve duplicate detection.
- Add authentication and role-based access.
- Introduce detailed audit logging.
- Support multiple currencies and configurable tax rules.
- Add automated backend and frontend tests.
- Deploy using a managed database and secure document storage.

## 14. Demo Recording

**Demo video:** Add the screen-recording link here after recording and uploading it.

The demonstration should cover invoice upload, extraction, validation warnings, duplicate detection, field review and the human decision workflow.

---

**Project:** InvoiceGuard  
**Developer:** Banoth Praveen Kumar