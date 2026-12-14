import re

GSTIN_REGEX = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")
CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def compute_gstin_checksum(first_14: str) -> str:
    total = 0
    for i, ch in enumerate(first_14):
        code_point = CHARSET.index(ch)
        factor = 2 if i % 2 == 1 else 1
        product = code_point * factor
        total += (product // 36) + (product % 36)
    check_code_point = (36 - (total % 36)) % 36
    return CHARSET[check_code_point]

def validate_gstin(gstin: str) -> dict:
    if not gstin or not isinstance(gstin, str):
        return {"valid": False, "reason": "Empty or non-string GSTIN"}

    cleaned = gstin.strip().upper()
    if len(cleaned) != 15:
        return {"valid": False, "reason": "GSTIN must be 15 characters"}

    if not GSTIN_REGEX.match(cleaned):
        return {"valid": False, "reason": "Invalid GSTIN format"}

    state_code = int(cleaned[:2])
    if not (1 <= state_code <= 38):
        return {"valid": False, "reason": "Invalid state code"}

    expected = compute_gstin_checksum(cleaned[:14])
    if cleaned[14] != expected:
        return {"valid": False, "reason": f"Invalid checksum (expected {expected})"}

    return {"valid": True, "reason": "Valid GSTIN"}