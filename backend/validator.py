def verify_invoice(data: dict, existing_invoice_numbers: list[tuple[str, str]]) -> tuple[list[str], dict]:
    warnings = []
    confidence = {}
    required = ["vendor", "invoice_number", "invoice_date", "total"]
    for field in required:
        value = data.get(field)
        if value in (None, "", []):
            warnings.append(f"Missing required field: {field.replace('_', ' ')}.")
            confidence[field] = "low"
        else:
            confidence[field] = "medium"

    vendor = (data.get("vendor") or "").strip().casefold()
    number = (data.get("invoice_number") or "").strip().casefold()
    if vendor and number and (vendor, number) in existing_invoice_numbers:
        warnings.append("Possible duplicate: this vendor and invoice number already exist.")

    items = data.get("line_items") or []
    item_sum = 0.0
    all_amounts_present = bool(items)
    for item in items:
        amount = item.get("amount")
        qty = item.get("quantity")
        price = item.get("unit_price")
        if amount is None and qty is not None and price is not None:
            amount = qty * price
        if amount is None:
            all_amounts_present = False
        else:
            item_sum += float(amount)

    subtotal = data.get("subtotal")
    tax = data.get("tax")
    total = data.get("total")
    if subtotal is not None and all_amounts_present and abs(item_sum - float(subtotal)) > 0.02:
        warnings.append(f"Line-item sum ({item_sum:.2f}) does not match subtotal ({float(subtotal):.2f}).")
    if subtotal is not None and tax is not None and total is not None:
        expected = float(subtotal) + float(tax)
        if abs(expected - float(total)) > 0.02:
            warnings.append(f"Subtotal + tax ({expected:.2f}) does not match total ({float(total):.2f}).")
    elif total is None:
        warnings.append("Total could not be verified because it is missing.")

    if data.get("total") is not None and float(data["total"]) <= 0:
        warnings.append("Total must be greater than zero.")

    for field in ["vendor", "invoice_number", "invoice_date", "due_date", "subtotal", "tax", "total"]:
        confidence.setdefault(field, "low" if data.get(field) in (None, "") else "medium")

    return warnings, confidence
