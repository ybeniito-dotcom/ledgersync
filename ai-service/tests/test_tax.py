from app.validators.tax import validate_tax_math, validate_date, validate_hsn


def test_valid_intrastate_tax():
    res = validate_tax_math(1000.0, cgst=90.0, sgst=90.0, igst=0.0, total=1180.0)
    assert res["valid"] is True


def test_valid_interstate_tax_with_rounding():
    res = validate_tax_math(1000.0, cgst=0.0, sgst=0.0, igst=180.40, total=1180.0)
    assert res["valid"] is True


def test_invalid_mixed_igst_and_cgst():
    res = validate_tax_math(1000.0, cgst=90.0, sgst=90.0, igst=180.0, total=1360.0)
    assert res["valid"] is False


def test_invalid_cgst_sgst_mismatch():
    res = validate_tax_math(1000.0, cgst=90.0, sgst=50.0, igst=0.0, total=1140.0)
    assert res["valid"] is False


def test_invalid_total_mismatch():
    res = validate_tax_math(1000.0, cgst=90.0, sgst=90.0, igst=0.0, total=1250.0)
    assert res["valid"] is False


def test_valid_date():
    assert validate_date("2025-10-15")["valid"] is True


def test_invalid_date_format():
    assert validate_date("15-10-2025")["valid"] is False


def test_future_date_invalid():
    assert validate_date("2099-01-01")["valid"] is False


def test_valid_hsn_codes():
    for code in ["8471", "847130", "84713010"]:
        assert validate_hsn(code)["valid"] is True


def test_invalid_hsn_codes():
    for code in ["12", "12345", "ABCD", ""]:
        assert validate_hsn(code)["valid"] is False