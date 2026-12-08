# InvoiceGuard — Questions and Assumptions

## Questions for the Council / Accounts Payable Team

1. **Duplicate invoices:** Should an invoice be considered a duplicate only when both vendor name and invoice number match, or should invoice amount and invoice date also be considered?

2. **Missing information:** If an invoice has no invoice number or due date, should it always require manual review, or can the clerk request clarification from the supplier?

3. **Date formats:** Which date format should be treated as the standard — DD/MM/YYYY or MM/DD/YYYY?

4. **Tax calculations:** Are there specific tax rules, rounding methods or GST categories that the system should validate?

5. **Invoice approval:** Which roles are authorized to approve invoices, and should approval require a second reviewer for high-value invoices?

6. **Currency:** Should the application support only INR or also invoices in other currencies?

7. **Document retention:** How long should uploaded invoices and their extracted information be stored?

## Assumptions Made in the Prototype

1. Each uploaded invoice is treated as a separate record.
2. Vendor name and invoice number are used for basic duplicate detection.
3. Subtotal plus tax is expected to equal the invoice total for the tested invoices.
4. Missing invoice information is flagged for human review.
5. Ambiguous dates are not treated as fully verified.
6. Extracted information is a suggestion and must be checked against the original document.
7. The application does not initiate payments.
8. Human approval is required before an invoice can be recorded as approved.
9. INR is used as the currency in the sample invoices.
10. Rule-based extraction is used as a fallback when Gemini AI is not configured.

## Known Limitations

- Rule-based extraction may not work accurately for every invoice layout.
- Scanned documents may require OCR support and appropriate OCR software installation.
- Line items may not be extracted from complex or unusual tables.
- Date interpretation can be ambiguous.
- The prototype does not connect to a real accounting or payment system.
- Gemini AI extraction was not enabled during the recorded tests.

## Future Improvements

- Improve extraction using an AI model with structured output.
- Add better OCR and table extraction for scanned invoices.
- Allow clerks to edit extracted fields before making a decision.
- Improve duplicate detection using normalized vendor names and invoice details.
- Add user authentication and role-based access control.
- Add audit logs for edits and review decisions.
- Support multiple currencies and configurable tax rules.