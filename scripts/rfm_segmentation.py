"""
rfm_segmentation.py
Computes RFM scores, segments customers, and exports rfm_segments.csv.
Run: python scripts/rfm_segmentation.py
"""

import pandas as pd
import numpy as np
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/processed_sales.csv")
SAVE_PATH = os.path.join(os.path.dirname(__file__), "../data/rfm_segments.csv")

# ── Segment label mapping ─────────────────────────────────────────────────────
SEGMENT_MAP = {
    r"5[45]":  "Champions",
    r"[34][45]": "Loyal Customers",
    r"[45][123]": "Potential Loyalists",
    r"5[123]":  "Recent Customers",
    r"[34][123]": "Promising",
    r"[23][34]": "Need Attention",
    r"[12][45]": "At Risk",
    r"[12][123]": "Lost",
}

SEGMENT_COLORS = {
    "Champions":          "#2ecc71",
    "Loyal Customers":    "#27ae60",
    "Potential Loyalists":"#3498db",
    "Recent Customers":   "#1abc9c",
    "Promising":          "#f39c12",
    "Need Attention":     "#e67e22",
    "At Risk":            "#e74c3c",
    "Lost":               "#c0392b",
}


def load(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order Date"])
    print(f"✅  Loaded {len(df):,} rows")
    return df


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    snapshot_date = df["Order Date"].max() + pd.Timedelta(days=1)
    print(f"📅  Snapshot date: {snapshot_date.date()}")

    rfm = (
        df.groupby("Customer ID")
        .agg(
            Customer_Name=("Customer Name", "first"),
            Segment=("Segment", "first"),
            Region=("Region", "first"),
            Recency=("Order Date", lambda x: (snapshot_date - x.max()).days),
            Frequency=("Order ID", "nunique"),
            Monetary=("Sales", "sum"),
        )
        .reset_index()
    )
    rfm["Monetary"] = rfm["Monetary"].round(2)
    print(f"👥  Unique customers: {len(rfm):,}")
    return rfm


def score_rfm(rfm: pd.DataFrame) -> pd.DataFrame:
    rfm = rfm.copy()

    # Recency: lower = better → reverse labels
    rfm["R_Score"] = pd.qcut(rfm["Recency"],  q=5, labels=[5, 4, 3, 2, 1], duplicates="drop")
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5])
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"),  q=5, labels=[1, 2, 3, 4, 5])

    rfm["RFM_Score"]  = rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str)
    rfm["RFM_Total"]  = rfm[["R_Score", "F_Score", "M_Score"]].astype(int).sum(axis=1)
    return rfm


def assign_segment(rfm_score: str) -> str:
    import re
    for pattern, label in SEGMENT_MAP.items():
        if re.match(pattern, rfm_score):
            return label
    return "Others"


def label_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    rfm["Customer_Segment"] = rfm["RFM_Score"].apply(assign_segment)
    rfm["Segment_Color"]    = rfm["Customer_Segment"].map(SEGMENT_COLORS)
    return rfm


def print_summary(rfm: pd.DataFrame):
    print("\n── Segment Distribution ────────────────────────────")
    summary = (
        rfm.groupby("Customer_Segment")
        .agg(Count=("Customer ID", "count"),
             Avg_Recency=("Recency", "mean"),
             Avg_Frequency=("Frequency", "mean"),
             Avg_Monetary=("Monetary", "mean"))
        .round(1)
        .sort_values("Count", ascending=False)
    )
    print(summary.to_string())

    total_revenue = rfm["Monetary"].sum()
    print(f"\n💰  Total Revenue (all customers): ${total_revenue:,.2f}")

    top = rfm[rfm["Customer_Segment"] == "Champions"]
    champ_rev = top["Monetary"].sum()
    print(f"🏆  Champions Revenue: ${champ_rev:,.2f}  ({champ_rev/total_revenue*100:.1f}% of total)")


def save(rfm: pd.DataFrame, path: str):
    rfm.to_csv(path, index=False)
    print(f"\n💾  RFM segments saved → {path}")


def main():
    print("=" * 55)
    print("  RFM CUSTOMER SEGMENTATION")
    print("=" * 55)

    df  = load(DATA_PATH)
    rfm = compute_rfm(df)
    rfm = score_rfm(rfm)
    rfm = label_segments(rfm)
    print_summary(rfm)
    save(rfm, SAVE_PATH)

    print("\n✅  RFM segmentation complete!")


if __name__ == "__main__":
    main()
