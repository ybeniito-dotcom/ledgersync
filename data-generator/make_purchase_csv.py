import pandas as pd

df = pd.read_csv("data/ground_truth.csv")

# Purchase register columns mattum eduthukalam
purchase = df[["vendor_gstin", "invoice_no", "date", "taxable_value", "total"]].copy()

# Planted errors for testing:
# 1. Drop 2 invoices (missing in purchase register)
purchase = purchase.iloc[:-2].copy()

# 2. Change total amount on 2 rows (amount mismatch)
purchase.loc[0, "total"] = round(purchase.loc[0, "total"] + 500.0, 2)
purchase.loc[1, "total"] = round(purchase.loc[1, "total"] - 250.0, 2)

# 3. Typo in 1 invoice number (won't match exact matcher)
purchase.loc[2, "invoice_no"] = purchase.loc[2, "invoice_no"] + "-ERR"

purchase.to_csv("data/purchase_register.csv", index=False)
print(f"Saved data/purchase_register.csv with {len(purchase)} rows (planted errors included).")