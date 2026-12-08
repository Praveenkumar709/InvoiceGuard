
import os
import re
import json

from google import genai
from schemas import InvoiceData


PROMPT = """You extract invoice data for an accounts-payable clerk.

Return ONLY valid JSON matching this schema:
{
 "vendor": string,
 "invoice_number": string,
 "invoice_date": string,
 "due_date": string,
 "currency": string,
 "subtotal": number|null,
 "tax": number|null,
 "total": number|null,
 "line_items": [
   {
     "description": string,
     "quantity": number|null,
     "unit_price": number|null,
     "amount": number|null
   }
 ]
}

Use ISO dates YYYY-MM-DD when unambiguous.
Do not guess missing values. Use empty strings or null.
Preserve printed amounts and currency.
Do not confuse the word INVOICE with an invoice number.
Prefer Grand Total over other total labels.
Extract every printed line item.

Invoice text:
"""


def _basic_extract(text: str) -> dict:

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    def find(pattern):
        match = re.search(pattern, text, re.I | re.M)
        return match.group(1).strip() if match else ""

    def find_money(label_pattern):
        pattern = (
            r"^\s*(?:" + label_pattern +
            r")\s*[:\-]?\s*(?:₹|Rs\.?|INR)?\s*"
            r"([0-9,]+(?:\.[0-9]{1,2})?)\s*$"
        )
        match = re.search(pattern, text, re.I | re.M)

        if not match:
            return None

        try:
            return float(match.group(1).replace(",", ""))
        except ValueError:
            return None

    # Vendor: use the first meaningful line, skipping invoice headings.
    vendor = ""

    for line in lines:
        if line.upper() not in ("INVOICE", "TAX INVOICE"):
            vendor = line[:255]
            break

    # Invoice number: require an explicit number/no/# label.
    invoice_no = find(
    r"(?:invoice\s*(?:number|no\.?|#)|\binv\b)"
    r"\s*[:#-]?\s*([A-Z0-9][A-Z0-9/-]*)"
)
    # Dates
    invoice_date = find(
        r"(?:invoice\s*date|date)"
        r"\s*[:#-]?\s*"
        r"([0-9]{4}[-/.][0-9]{1,2}[-/.][0-9]{1,2}|"
        r"[0-9]{1,2}[-/.][0-9]{1,2}[-/.][0-9]{2,4})"
    )

    due_date = find(
        r"(?:due\s*date|payment\s*due)"
        r"\s*[:#-]?\s*"
        r"([0-9]{4}[-/.][0-9]{1,2}[-/.][0-9]{1,2}|"
        r"[0-9]{1,2}[-/.][0-9]{1,2}[-/.][0-9]{2,4})"
    )

    # Amounts: each label is matched independently.
    subtotal = find_money(r"sub\s*total|subtotal")
    tax = find_money(r"tax|gst|vat")

    # Prefer Grand Total, then Amount Due, then a standalone Total.
    total = find_money(r"grand\s*total")

    if total is None:
        total = find_money(r"amount\s*due")

    if total is None:
        total = find_money(r"total")

    # Currency
    if "₹" in text or "INR" in text.upper() or "RS." in text.upper():
        currency = "INR"
    elif "$" in text or "USD" in text.upper():
        currency = "USD"
    elif "€" in text or "EUR" in text.upper():
        currency = "EUR"
    elif "£" in text or "GBP" in text.upper():
        currency = "GBP"
    else:
        currency = "INR"

    # Extract line items.
    line_items = []

    amount_pattern = r"(?:₹|Rs\.?)?\s*([0-9,]+\.\d{1,2})"

    item_pattern = re.compile(
        r"^\s*(.+?)\s{2,}"
        r"(\d+(?:\.\d+)?)\s+"
        + amount_pattern +
        r"\s+"
        + amount_pattern +
        r"\s*$"
    )

    for line in lines:
        match = item_pattern.match(line)

        if not match:
            continue

        description = match.group(1).strip()

        # Skip table headings.
        if description.lower() in ("description", "item"):
            continue

        try:
            quantity = float(match.group(2))
            unit_price = float(match.group(3).replace(",", ""))
            amount = float(match.group(4).replace(",", ""))

            line_items.append({
                "description": description,
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount
            })

        except (ValueError, TypeError):
            continue

    return {
        "vendor": vendor,
        "invoice_number": invoice_no,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "currency": currency,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "line_items": line_items
    }


def extract_invoice(text: str) -> tuple[dict, str]:

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if api_key:
        try:
            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
                contents=PROMPT + text[:25000],
                config={"response_mime_type": "application/json"}
            )

            data = json.loads(response.text)
            validated = InvoiceData.model_validate(data)

            return validated.model_dump(), "gemini"

        except Exception as exc:
            data = _basic_extract(text)

            return data, "fallback_after_ai_error: " + str(exc)[:180]

    return _basic_extract(text), "basic_fallback_no_api_key"
