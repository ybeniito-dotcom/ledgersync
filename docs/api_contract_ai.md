# LedgerSync AI Service API Contract (Node.js <-> Python FastAPI)

**Auth Rule:** Every request from Node.js must include header `x-api-key: <INTERNAL_API_KEY>`.

---

## 1. GET `/health`
**Response (`200 OK`):**
```json
{
  "status": "ok",
  "service": "ledgersync-ai",
  "models": { "matcher": "none", "vendor_risk": "none" }
}
{
  "fields": {
    "invoice_no": "INV-2026-0001",
    "vendor_name": "ABC Tech Pvt Ltd",
    "vendor_gstin": "33AAACA1234A1Z5",
    "date": "2026-02-15",
    "hsn": "8471",
    "taxable_value": 10000.0,
    "cgst": 900.0,
    "sgst": 900.0,
    "igst": 0.0,
    "total": 11800.0
  },
  "method": "qr",
  "confidence": 0.98,
  "validators": {
    "gstin": { "valid": true, "reason": "Valid GSTIN" },
    "tax_math": { "valid": true, "reason": "Valid tax math" },
    "date": { "valid": true, "reason": "Valid date" },
    "hsn": { "valid": true, "reason": "Valid HSN" }
  }
}
{
  "invoices": [],
  "purchase_records": [],
  "gstr2b_records": [],
  "method": "rule"
}
{
  "results": [
    {
      "invoice_no": "INV-2026-0001",
      "status": "matched",
      "score": 1.0,
      "method": "rule"
    }
  ]
}
{
  "discrepancies": [
    {
      "invoice_no": "INV-2026-0002",
      "type": "missing_in_2b",
      "rupees_at_risk": 1800.0,
      "severity": "high",
      "explanation": "Invoice found in purchase register but missing in GSTR-2B."
    }
  ]
}
{
  "draft_text": "Hi Vendor, Invoice INV-2026-0002 (Rs. 1,800 ITC) is missing in our GSTR-2B...",
  "tool_trace": ["get_invoice", "classify_discrepancy", "draft_message"],
  "numbers_verified": true
}
