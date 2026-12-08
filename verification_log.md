# InvoiceGuard — Verification Log

**Testing date:** 8 December 2026

## Test 1 — Normal invoice extraction

**File:** `01_normal_invoice.pdf`

**Expected:** Extract vendor, invoice number, dates, line items and totals.

**Actual result:**
- Vendor: ABC Office Supplies
- Invoice number: INV-1001
- Subtotal: ₹600
- Tax: ₹108
- Total: ₹708
- Two line items extracted correctly.

**Result:** PASS

## Test 2 — Duplicate invoice detection

**File:** `02_duplicate_of_01.pdf`

**Expected:** Identify an invoice with an existing vendor and invoice number.

**Actual result:** The application displayed a possible duplicate warning for ABC Office Supplies and invoice INV-1001.

**Result:** PASS

## Test 3 — Incorrect invoice total

**File:** `03_total_mismatch.pdf`

**Expected:** Detect a mismatch between subtotal, tax and total.

**Actual result:**
- Subtotal: ₹1,000
- Tax: ₹180
- Extracted total: ₹1,250
- Expected total: ₹1,180

The application correctly displayed a subtotal-plus-tax mismatch warning.

**Result:** PASS

## Test 4 — Missing invoice information

**File:** `04_missing_fields.pdf`

**Expected:** Identify missing required invoice information.

**Actual result:**
- Vendor: Green Valley Traders
- Invoice number: Missing
- Due date: Missing
- Subtotal: ₹450
- Tax: ₹81
- Total: ₹531
- No line items extracted.

The application correctly flagged the missing invoice number and assigned low confidence to missing fields.

**Result:** PASS — with extraction limitations

## Test 5 — Ambiguous invoice format

**File:** `05_ambiguous_format.pdf`

**Expected:** Extract information from a less conventional invoice layout.

**Actual result:**
- Vendor: North Star Services
- Invoice number: NS/26-05
- Invoice date: 03/12/26
- Due date: 10/12/26
- Subtotal: ₹1,250
- Tax: ₹225
- Total: ₹1,475
- One line item extracted.

The arithmetic check passed. The short date format requires manual verification because it may be interpreted differently depending on date conventions.

**Result:** PARTIAL PASS — manual date verification required

## Overall observations

- Normal invoice extraction works for the tested sample.
- Duplicate invoice detection works for the tested duplicate.
- Arithmetic mismatch detection works.
- Missing invoice information is flagged.
- Unusual invoice layouts can be processed, but ambiguous dates require human verification.
- Rule-based fallback extraction was used. Gemini AI extraction was not enabled during these tests.
- Human review remains necessary before recording an approval decision.

**Important:** InvoiceGuard records review decisions only. It does not initiate payments.