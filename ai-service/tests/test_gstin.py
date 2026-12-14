import pytest
from app.validators.gstin import validate_gstin, compute_gstin_checksum

VALID_PREFIXES = [
    "33AAACA1234A1Z",  # Tamil Nadu
    "27BBBBB2345B2Z",  # Maharashtra
    "29CCCCC3456C1Z",  # Karnataka
    "07DDDDD4567D3Z",  # Delhi
    "06EEEEE5678E1Z",  # Haryana
    "36FFFFF6789F2Z",  # Telangana
    "32GGGGG7890G1Z",  # Kerala
    "19HHHHH8901H4Z",  # West Bengal
    "24IIIII9012I1Z",  # Gujarat
    "09JJJJJ0123J5Z",  # Uttar Pradesh
]

@pytest.mark.parametrize("prefix", VALID_PREFIXES)
def test_10_valid_gstins(prefix):
    gstin = prefix + compute_gstin_checksum(prefix)
    res = validate_gstin(gstin)
    assert res["valid"] is True


def _wrong_checksum_gstin(prefix: str) -> str:
    good = compute_gstin_checksum(prefix)
    bad = "0" if good != "0" else "1"
    return prefix + bad


INVALID_GSTINS = [
    "",                                                    # 1. Empty
    "33AAACA1234",                                         # 2. Too short
    "33AAACA1234A1Z55",                                    # 3. Too long
    "99AAACA1234A1Z" + compute_gstin_checksum("99AAACA1234A1Z"),  # 4. State code > 38
    "00AAACA1234A1Z" + compute_gstin_checksum("00AAACA1234A1Z"),  # 5. State code 00
    "33123451234A1Z5",                                     # 6. Digits in PAN letters
    "33AAACA1234A1A5",                                     # 7. 14th char not Z
    "33AAACA1234A0Z5",                                     # 8. 13th char is 0
    "33AAACA1234A1Z@",                                     # 9. Special character
    _wrong_checksum_gstin("33AAACA1234A1Z"),               # 10. Wrong checksum
]

@pytest.mark.parametrize("bad_gstin", INVALID_GSTINS)
def test_10_invalid_gstins(bad_gstin):
    res = validate_gstin(bad_gstin)
    assert res["valid"] is False