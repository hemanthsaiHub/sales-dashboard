"""
visualizations.py
Generates and saves static analysis charts to /outputs.
Run: python scripts/visualizations.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/processed_sales.csv")
RFM_PATH  = os.path.join(os.path.dirname(__file__), "../data/rfm_segments.csv")
OUT_DIR   = os.path.join(os.path.dirname(__file__), "../outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# ── Style ─────────────────────────────────────────────────────────────────────
PALETTE = ["#2c3e50", "#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6", "#1abc9c", "#e67e22"]
sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.1)
plt.rcParams.update({"figure.dpi": 150, "savefig.bbox": "tight"})


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    df  = pd.read_csv(DATA_PATH, parse_dates=["Order Date"])
    rfm = pd.read_csv(RFM_PATH)
    print(f"✅  Data loaded — sales: {len(df):,} rows | rfm: {len(rfm):,} customers")
    return df, rfm


# ── Chart helpers ─────────────────────────────────────────────────────────────
def fmt_k(x, _):
    return f"${x/1_000:.0f}K" if x >= 1_000 else f"${x:.0f}"


def save_fig(name: str):
    path = os.path.join(OUT_DIR, name)
    plt.savefig(path)
    plt.close()
    print(f"  💾  {name}")


# ── 1. Monthly Revenue Trend ──────────────────────────────────────────────────
def plot_monthly_trend(df: pd.DataFrame):
    monthly = df.groupby("Year_Month")["Sales"].sum().reset_index()
    monthly = monthly.sort_values("Year_Month")

    fig, ax = plt.subplots(figsize=(14, 4))
    ax.fill_between(monthly["Year_Month"], monthly["Sales"], alpha=0.15, color=PALETTE[2])
    ax.plot(monthly["Year_Month"], monthly["Sales"], color=PALETTE[2], lw=2.5, marker="o", markersize=4)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_xticks(range(0, len(monthly), 3))
    ax.set_xticklabels(monthly["Year_Month"].iloc[::3], rotation=45, ha="right", fontsize=9)
    ax.set_title("Monthly Revenue Trend", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month"); ax.set_ylabel("Revenue")
    save_fig("01_monthly_revenue_trend.png")


# ── 2. Sales by Category ──────────────────────────────────────────────────────
def plot_category_sales(df: pd.DataFrame):
    cat = df.groupby("Category")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=True)

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(cat.index, cat["Sales"], color=PALETTE[:3], edgecolor="white")
    ax.barh(cat.index, cat["Profit"], color=[c + "88" for c in PALETTE[:3]], edgecolor="white", label="Profit")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    for bar in bars:
        ax.text(bar.get_width() + 500, bar.get_y() + bar.get_height()/2,
                fmt_k(bar.get_width(), None), va="center", fontsize=9)
    ax.set_title("Sales & Profit by Category", fontsize=13, fontweight="bold")
    ax.legend()
    save_fig("02_category_sales.png")


# ── 3. Regional Performance ───────────────────────────────────────────────────
def plot_regional(df: pd.DataFrame):
    reg = df.groupby("Region")[["Sales", "Profit"]].sum().reset_index()

    x  = np.arange(len(reg))
    w  = 0.35
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - w/2, reg["Sales"],  w, label="Sales",  color=PALETTE[2])
    ax.bar(x + w/2, reg["Profit"], w, label="Profit", color=PALETTE[3])
    ax.set_xticks(x); ax.set_xticklabels(reg["Region"])
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_title("Regional Sales vs Profit", fontsize=13, fontweight="bold")
    ax.legend()
    save_fig("03_regional_performance.png")


# ── 4. Top 10 Products ────────────────────────────────────────────────────────
def plot_top_products(df: pd.DataFrame):
    top = df.groupby("Sub-Category")["Sales"].sum().nlargest(10).sort_values()

    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [PALETTE[1] if v == top.max() else PALETTE[0] for v in top.values]
    ax.barh(top.index, top.values, color=colors, edgecolor="white")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_title("Top 10 Sub-Categories by Revenue", fontsize=13, fontweight="bold")
    for i, v in enumerate(top.values):
        ax.text(v + 200, i, fmt_k(v, None), va="center", fontsize=9)
    save_fig("04_top_products.png")


# ── 5. Customer Segment Distribution ─────────────────────────────────────────
def plot_rfm_segments(rfm: pd.DataFrame):
    seg  = rfm["Customer_Segment"].value_counts()
    colors = rfm.drop_duplicates("Customer_Segment").set_index("Customer_Segment")["Segment_Color"].to_dict()

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Pie
    axes[0].pie(seg.values, labels=seg.index, autopct="%1.1f%%",
                colors=[colors.get(s, "#aaa") for s in seg.index],
                startangle=140, pctdistance=0.82)
    axes[0].set_title("Customer Segments", fontsize=13, fontweight="bold")

    # Bar — avg monetary
    avg_m = rfm.groupby("Customer_Segment")["Monetary"].mean().sort_values(ascending=True)
    axes[1].barh(avg_m.index, avg_m.values,
                 color=[colors.get(s, "#aaa") for s in avg_m.index])
    axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    axes[1].set_title("Avg Revenue per Segment", fontsize=13, fontweight="bold")

    plt.tight_layout()
    save_fig("05_customer_segments.png")


# ── 6. Discount vs Profit Scatter ─────────────────────────────────────────────
def plot_discount_profit(df: pd.DataFrame):
    sample = df.sample(min(1500, len(df)), random_state=42)

    fig, ax = plt.subplots(figsize=(8, 5))
    sc = ax.scatter(sample["Discount"], sample["Profit"],
                    c=sample["Profit"], cmap="RdYlGn",
                    alpha=0.5, edgecolors="none", s=18)
    plt.colorbar(sc, ax=ax, label="Profit ($)")
    ax.axhline(0, color="black", lw=0.8, ls="--")
    ax.set_xlabel("Discount"); ax.set_ylabel("Profit ($)")
    ax.set_title("Discount vs Profit (sample 1,500)", fontsize=13, fontweight="bold")
    save_fig("06_discount_vs_profit.png")


# ── 7. Quarterly Revenue Heatmap ──────────────────────────────────────────────
def plot_quarterly_heatmap(df: pd.DataFrame):
    pivot = df.groupby(["Year", "Quarter"])["Sales"].sum().unstack("Quarter")
    pivot.columns = [f"Q{c}" for c in pivot.columns]

    fig, ax = plt.subplots(figsize=(8, 3))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd", ax=ax,
                linewidths=0.5, cbar_kws={"label": "Revenue ($)"})
    ax.set_title("Revenue Heatmap — Year × Quarter", fontsize=13, fontweight="bold")
    save_fig("07_quarterly_heatmap.png")


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("=" * 55)
    print("  GENERATING VISUALIZATIONS")
    print("=" * 55)

    df, rfm = load()
    print("\nPlotting charts:")
    plot_monthly_trend(df)
    plot_category_sales(df)
    plot_regional(df)
    plot_top_products(df)
    plot_rfm_segments(rfm)
    plot_discount_profit(df)
    plot_quarterly_heatmap(df)

    print(f"\n✅  All charts saved to → {OUT_DIR}")


if __name__ == "__main__":
    main()
