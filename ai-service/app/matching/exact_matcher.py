import pandas as pd


def run_exact_match(invoices_csv: str, purchase_csv: str, tolerance: float = 1.0) -> pd.DataFrame:
    inv = pd.read_csv(invoices_csv)
    pur = pd.read_csv(purchase_csv)

    # Normalize keys (strip spaces + uppercase)
    for df in (inv, pur):
        df["vendor_gstin"] = df["vendor_gstin"].astype(str).str.strip().str.upper()
        df["invoice_no"] = df["invoice_no"].astype(str).str.strip().str.upper()

    merged = pd.merge(
        inv,
        pur,
        on=["vendor_gstin", "invoice_no"],
        how="left",
        suffixes=("_inv", "_pur"),
        indicator=True,
    )

    def classify(row):
        if row["_merge"] == "left_only":
            return "missing_in_purchase"
        diff = abs(row["total_inv"] - row["total_pur"])
        if diff > tolerance:
            return "amount_mismatch"
        return "exact_match"

    merged["match_status"] = merged.apply(classify, axis=1)
    merged["amount_diff"] = (merged["total_inv"] - merged["total_pur"]).fillna(merged["total_inv"]).round(2)
    return merged


if __name__ == "__main__":
    report = run_exact_match("data/ground_truth.csv", "data/purchase_register.csv")
    print("\n=== FIRST MATCH REPORT ===")
    print(report["match_status"].value_counts())

    print("\n=== MISMATCHED / MISSING ITEMS ===")
    issues = report[report["match_status"] != "exact_match"]
    print(issues[["invoice_no", "vendor_gstin", "total_inv", "total_pur", "match_status", "amount_diff"]].to_string(index=False))