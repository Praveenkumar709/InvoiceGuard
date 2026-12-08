import json, os
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import Invoice
from document_reader import read_document
from extractor import extract_invoice
from validator import verify_invoice

Base.metadata.create_all(bind=engine)
app = FastAPI(title="InvoiceGuard API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)
MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
ALLOWED = {".pdf", ".png", ".jpg", ".jpeg"}

def serialize(row):
    return {
        "id": row.id, "filename": row.filename, "vendor": row.vendor,
        "invoice_number": row.invoice_number, "invoice_date": row.invoice_date,
        "due_date": row.due_date, "currency": row.currency,
        "subtotal": row.subtotal, "tax": row.tax, "total": row.total,
        "line_items": json.loads(row.line_items_json or "[]"),
        "warnings": json.loads(row.warnings_json or "[]"),
        "confidence": json.loads(row.confidence_json or "{}"),
        "status": row.status, "review_note": row.review_note,
        "created_at": row.created_at.isoformat() if row.created_at else None
    }

@app.get("/")
def root():
    return {"message": "InvoiceGuard API is running", "docs": "/docs"}

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/invoices")
def list_invoices(db: Session = Depends(get_db)):
    rows = db.query(Invoice).order_by(Invoice.id.desc()).all()
    return [serialize(row) for row in rows]

@app.get("/api/invoices/{invoice_id}")
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    row = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not row:
        raise HTTPException(404, "Invoice not found")
    return serialize(row)

@app.post("/api/invoices")
async def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(400, "Only PDF, JPG and PNG files are supported.")
    content = await file.read()
    if not content:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(content) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"File exceeds the {MAX_MB} MB limit.")
    try:
        raw_text = read_document(file.filename, content)
    except Exception as exc:
        raise HTTPException(422, f"Could not read document: {str(exc)}")
    if not raw_text.strip():
        raise HTTPException(422, "No readable text found. Check scan quality or OCR installation.")
    data, extraction_method = extract_invoice(raw_text)
    existing = db.query(Invoice).all()
    existing_pairs = [(r.vendor.strip().casefold(), r.invoice_number.strip().casefold()) for r in existing]
    warnings, confidence = verify_invoice(data, existing_pairs)
    if extraction_method != "gemini":
        warnings.append("AI extraction was not used; review all extracted fields carefully.")
    status = "NEEDS_REVIEW" if warnings else "READY_FOR_HUMAN_APPROVAL"
    row = Invoice(
        filename=file.filename[:255], vendor=data.get("vendor", ""),
        invoice_number=data.get("invoice_number", ""),
        invoice_date=data.get("invoice_date", ""), due_date=data.get("due_date", ""),
        currency=data.get("currency", "INR"), subtotal=data.get("subtotal"),
        tax=data.get("tax"), total=data.get("total"),
        line_items_json=json.dumps(data.get("line_items", [])),
        extracted_json=json.dumps(data), warnings_json=json.dumps(warnings),
        confidence_json=json.dumps(confidence), raw_text=raw_text[:30000],
        status=status, review_note=f"Extraction method: {extraction_method}"
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    result = serialize(row)
    result["extraction_method"] = extraction_method
    return result

@app.put("/api/invoices/{invoice_id}/review")
def review_invoice(invoice_id: int, payload: dict, db: Session = Depends(get_db)):
    row = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not row:
        raise HTTPException(404, "Invoice not found")
    decision = payload.get("decision")
    if decision not in {"APPROVED_BY_CLERK", "REJECTED_BY_CLERK", "NEEDS_REVIEW"}:
        raise HTTPException(400, "Invalid review decision.")
    # Human approval is recorded, but this prototype does not initiate payment.
    row.status = decision
    row.review_note = str(payload.get("note", ""))[:1000]
    db.commit()
    db.refresh(row)
    return serialize(row)

@app.put("/api/invoices/{invoice_id}")
def update_invoice(invoice_id: int, payload: dict, db: Session = Depends(get_db)):
    row = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not row:
        raise HTTPException(404, "Invoice not found")
    editable = ["vendor", "invoice_number", "invoice_date", "due_date", "currency", "subtotal", "tax", "total"]
    for field in editable:
        if field in payload:
            setattr(row, field, payload[field])
    if "line_items" in payload:
        row.line_items_json = json.dumps(payload["line_items"])
    data = {field: getattr(row, field) for field in editable}
    data["line_items"] = json.loads(row.line_items_json or "[]")
    existing = db.query(Invoice).filter(Invoice.id != invoice_id).all()
    pairs = [(r.vendor.strip().casefold(), r.invoice_number.strip().casefold()) for r in existing]
    warnings, confidence = verify_invoice(data, pairs)
    row.warnings_json = json.dumps(warnings)
    row.confidence_json = json.dumps(confidence)
    row.status = "NEEDS_REVIEW" if warnings else "READY_FOR_HUMAN_APPROVAL"
    db.commit()
    db.refresh(row)
    return serialize(row)
