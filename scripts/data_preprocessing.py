"""
data_preprocessing.py
Cleans and enriches the raw sales CSV, then saves a processed version.
Run: python scripts/data_preprocessing.py
"""

import pandas as pd
import numpy as np
import os

RAW_PATH  = os.path.join(os.path.dirname(__file__), "../data/superstore_sales.csv")
SAVE_PATH = os.path.join(os.path.dirname(__file__), "../data/processed_sales.csv")


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order Date", "Ship Date"])
    print(f"✅  Loaded {len(df):,} rows from {path}")
    return df


def inspect(df: pd.DataFrame):
    print("\n── Shape ──────────────────────────────")
    print(df.shape)
    print("\n── dtypes ─────────────────────────────")
    print(df.dtypes)
    print("\n── Missing values ──────────────────────")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.sum() else "  None 🎉")
    print("\n── Numeric summary ─────────────────────")
    print(df[["Sales", "Quantity", "Discount", "Profit"]].describe().round(2))


def clean(df: pd.DataFrame) -> pd.DataFrame:
    # Drop full-duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    print(f"\n🗑   Dropped {before - len(df)} duplicate rows")

    # Fill missing strings with 'Unknown'
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].fillna("Unknown")

    # Fill missing numerics with column median
    num_cols = df.select_dtypes(include=[np.number]).columns
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    # Remove negative Sales (data entry errors)
    neg = df["Sales"] <= 0
    print(f"🗑   Dropping {neg.sum()} rows with non-positive Sales")
    df = df[~neg]

    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Temporal features
    df["Year"]         = df["Order Date"].dt.year
    df["Month"]        = df["Order Date"].dt.month
    df["Quarter"]      = df["Order Date"].dt.quarter
    df["Month_Name"]   = df["Order Date"].dt.strftime("%b")
    df["Year_Month"]   = df["Order Date"].dt.to_period("M").astype(str)

    # Shipping duration
    df["Ship_Days"]    = (df["Ship Date"] - df["Order Date"]).dt.days.clip(lower=0)

    # Derived KPIs
    df["Profit_Margin"]  = (df["Profit"] / df["Sales"]).replace([np.inf, -np.inf], 0).round(4)
    df["Revenue_per_Unit"] = (df["Sales"] / df["Quantity"]).round(2)
    df["Is_Profitable"]  = df["Profit"] > 0

    print("\n🔧  Engineered features: Year, Month, Quarter, Year_Month, Ship_Days,")
    print("                        Profit_Margin, Revenue_per_Unit, Is_Profitable")
    return df


def save(df: pd.DataFrame, path: str):
    df.to_csv(path, index=False)
    print(f"\n💾  Processed data saved → {path}")
    print(f"    Final shape: {df.shape}")


def main():
    print("=" * 55)
    print("  SALES DATA — PREPROCESSING PIPELINE")
    print("=" * 55)

    df = load_data(RAW_PATH)
    inspect(df)
    df = clean(df)
    df = engineer_features(df)
    save(df, SAVE_PATH)

    print("\n✅  Preprocessing complete!")


if __name__ == "__main__":
    main()
