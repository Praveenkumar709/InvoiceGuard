from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    vendor = Column(String(255), default="")
    invoice_number = Column(String(120), default="")
    invoice_date = Column(String(40), default="")
    due_date = Column(String(40), default="")
    currency = Column(String(8), default="INR")
    subtotal = Column(Float, nullable=True)
    tax = Column(Float, nullable=True)
    total = Column(Float, nullable=True)
    line_items_json = Column(Text, default="[]")
    extracted_json = Column(Text, default="{}")
    warnings_json = Column(Text, default="[]")
    confidence_json = Column(Text, default="{}")
    raw_text = Column(Text, default="")
    status = Column(String(40), default="NEEDS_REVIEW")
    review_note = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
