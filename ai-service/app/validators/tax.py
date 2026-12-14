import re
from datetime import date, datetime

VALID_GST_RATES = {0.0, 5.0, 12.0, 18.0, 28.0}
HSN_REGEX = re.compile(r"^\d{4}(\d{2})?(\d{2})?$") 


def validate_tax_math(
    taxable_value: float,
    cgst: float,
    sgst: float,
    igst: float,
    total: float,
    tolerance: float = 1.0,
) -> dict:
    if taxable_value < 0 or cgst < 0 or sgst < 0 or igst < 0 or total < 0:
        return {"valid": False, "reason": "Negative amounts are not allowed"}

    # Intra-state (CGST + SGST) and Inter-state (IGST) cannot both be > 0
    if igst > 0 and (cgst > 0 or sgst > 0):
        return {"valid": False, "reason": "Cannot have both IGST and CGST/SGST"}

    # CGST and SGST must match within tolerance
    if abs(cgst - sgst) > tolerance:
        return {"valid": False, "reason": f"CGST ({cgst}) and SGST ({sgst}) must be equal"}

    expected_total = taxable_value + cgst + sgst + igst
    diff = abs(expected_total - total)
    if diff > tolerance:
        return {
            "valid": False,
            "reason": f"Total mismatch: expected {expected_total:.2f}, got {total:.2f}",
        }

    return {"valid": True, "reason": "Valid tax math"}


def validate_date(date_str: str) -> dict:
    if not date_str or not isinstance(date_str, str):
        return {"valid": False, "reason": "Empty or invalid date"}

    try:
        parsed = datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except ValueError:
        return {"valid": False, "reason": "Date must be in YYYY-MM-DD format"}

    if parsed > date.today():
        return {"valid": False, "reason": "Invoice date cannot be in the future"}

    return {"valid": True, "reason": "Valid date"}


def validate_hsn(hsn: str) -> dict:
    if not hsn or not isinstance(hsn, str):
        return {"valid": False, "reason": "Empty or non-string HSN"}

    cleaned = hsn.strip()
    if not HSN_REGEX.match(cleaned):
        return {"valid": False, "reason": "HSN must be 4, 6, or 8 digits"}

    return {"valid": True, "reason": "Valid HSN"}