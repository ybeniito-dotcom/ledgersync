import csv
import json
import os
import random
from datetime import date, timedelta
from io import BytesIO

import qrcode
from faker import Faker
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

SEED = 42
random.seed(SEED)
fake = Faker("en_IN")
Faker.seed(SEED)

CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
STATE_CODES = ["33", "27", "29", "07", "36", "32", "24"]
HSN_CODES = ["8471", "8517", "998314", "392690", "850440", "731815"]
GST_RATES = [5.0, 12.0, 18.0, 28.0]

OUT_DIR = os.path.join("data", "invoices_v1")
os.makedirs(OUT_DIR, exist_ok=True)


def compute_gstin_checksum(first_14: str) -> str:
    total = 0
    for i, ch in enumerate(first_14):
        cp = CHARSET.index(ch)
        factor = 2 if i % 2 == 1 else 1
        prod = cp * factor
        total += (prod // 36) + (prod % 36)
    return CHARSET[(36 - (total % 36)) % 36]


def make_valid_gstin(state_code: str) -> str:
    letters = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=5))
    digits = "".join(random.choices("0123456789", k=4))
    last_pan = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    entity = random.choice("12345")
    first_14 = f"{state_code}{letters}{digits}{last_pan}{entity}Z"
    return first_14 + compute_gstin_checksum(first_14)


def draw_invoice_pdf(inv: dict, pdf_path: str):
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "TAX INVOICE")

    c.setFont("Helvetica", 11)
    y = height - 90
    lines = [
        f"Vendor Name: {inv['vendor_name']}",
        f"Vendor GSTIN: {inv['vendor_gstin']}",
        f"Buyer GSTIN: {inv['buyer_gstin']}",
        f"Invoice No: {inv['invoice_no']}",
        f"Invoice Date: {inv['date']}",
        f"HSN Code: {inv['hsn']}",
        "-" * 60,
        f"Taxable Value: Rs. {inv['taxable_value']:.2f}",
        f"CGST: Rs. {inv['cgst']:.2f}",
        f"SGST: Rs. {inv['sgst']:.2f}",
        f"IGST: Rs. {inv['igst']:.2f}",
        f"Grand Total: Rs. {inv['total']:.2f}",
    ]
    for line in lines:
        c.drawString(50, y, line)
        y -= 22

    # Add e-invoice style QR code on ~60% of invoices
    if inv["has_qr"]:
        qr_payload = json.dumps({
            "SellerGstin": inv["vendor_gstin"],
            "BuyerGstin": inv["buyer_gstin"],
            "DocNo": inv["invoice_no"],
            "DocDt": inv["date"],
            "TotInvVal": inv["total"],
        })
        qr_img = qrcode.make(qr_payload)
        buf = BytesIO()
        qr_img.save(buf, format="PNG")
        buf.seek(0)
        c.drawImage(ImageReader(buf), width - 170, height - 180, width=120, height=120)

    c.showPage()
    c.save()


def main(num_invoices: int = 40):
    buyer_gstin = make_valid_gstin("33")  # Buyer in Tamil Nadu
    vendors = [
        {"name": fake.company(), "gstin": make_valid_gstin(random.choice(STATE_CODES))}
        for _ in range(10)
    ]

    rows = []
    start_date = date(2026, 1, 1)

    for i in range(1, num_invoices + 1):
        vendor = random.choice(vendors)
        inv_no = f"INV-2026-{i:04d}"
        inv_date = (start_date + timedelta(days=random.randint(0, 180))).isoformat()
        hsn = random.choice(HSN_CODES)
        taxable = round(random.uniform(1000.0, 50000.0), 2)
        rate = random.choice(GST_RATES)

        # Intra-state (Tamil Nadu -> Tamil Nadu) = CGST + SGST; else IGST
        if vendor["gstin"][:2] == "33":
            cgst = round(taxable * (rate / 2) / 100.0, 2)
            sgst = cgst
            igst = 0.0
        else:
            cgst = 0.0
            sgst = 0.0
            igst = round(taxable * rate / 100.0, 2)

        total = round(taxable + cgst + sgst + igst, 2)
        has_qr = random.random() < 0.6
        filename = f"{inv_no}.pdf"

        inv = {
            "invoice_no": inv_no,
            "vendor_name": vendor["name"],
            "vendor_gstin": vendor["gstin"],
            "buyer_gstin": buyer_gstin,
            "date": inv_date,
            "hsn": hsn,
            "taxable_value": taxable,
            "cgst": cgst,
            "sgst": sgst,
            "igst": igst,
            "total": total,
            "has_qr": has_qr,
            "file_name": filename,
        }
        draw_invoice_pdf(inv, os.path.join(OUT_DIR, filename))
        rows.append(inv)

    gt_path = os.path.join("data", "ground_truth.csv")
    with open(gt_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Done! Generated {len(rows)} invoices in '{OUT_DIR}' and saved '{gt_path}'.")


if __name__ == "__main__":
    main(40)