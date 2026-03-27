"""
app.py  —  Sales Performance & Customer Segmentation Dashboard
Run: streamlit run dashboard/app.py
"""

import os
import sys
import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ── Path setup ────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed_sales.csv")
RFM_PATH  = os.path.join(BASE_DIR, "data", "rfm_segments.csv")

PALETTE = {
    "primary":   "#2c3e50",
    "accent":    "#e74c3c",
    "blue":      "#3498db",
    "green":     "#2ecc71",
    "orange":    "#f39c12",
    "purple":    "#9b59b6",
    "teal":      "#1abc9c",
}

SEGMENT_COLORS = {
    "Champions":           "#2ecc71",
    "Loyal Customers":     "#27ae60",
    "Potential Loyalists": "#3498db",
    "Recent Customers":    "#1abc9c",
    "Promising":           "#f39c12",
    "Need Attention":      "#e67e22",
    "At Risk":             "#e74c3c",
    "Lost":                "#c0392b",
    "Others":              "#95a5a6",
}

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 18px 22px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.07);
        border-left: 4px solid;
        margin-bottom: 10px;
    }
    .metric-label { font-size: 0.8rem; color: #7f8c8d; text-transform: uppercase; letter-spacing: 0.06em; }
    .metric-value { font-size: 1.9rem; font-weight: 700; color: #2c3e50; margin: 2px 0; }
    .metric-delta { font-size: 0.78rem; }
    .positive { color: #27ae60; } .negative { color: #e74c3c; }
    h1 { color: #2c3e50; } h2, h3 { color: #34495e; }
    .section-header { font-size: 1.05rem; font-weight: 600; color: #2c3e50;
                      border-bottom: 2px solid #e74c3c; padding-bottom: 5px; margin-bottom: 14px; }
</style>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    if not os.path.exists(DATA_PATH):
        st.error("❌  Processed data not found. Run `python scripts/data_preprocessing.py` first.")
        st.stop()
    df  = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])
    rfm = pd.read_csv(RFM_PATH) if os.path.exists(RFM_PATH) else pd.DataFrame()
    return df, rfm

df_full, rfm_full = load_data()


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR — Filters
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🔍 Filters")

    years = sorted(df_full["Year"].unique())
    sel_years = st.multiselect("Year", years, default=years)

    regions   = sorted(df_full["Region"].unique())
    sel_regions = st.multiselect("Region", regions, default=regions)

    categories = sorted(df_full["Category"].unique())
    sel_cats   = st.multiselect("Category", categories, default=categories)

    segments_list = sorted(df_full["Segment"].unique())
    sel_segs  = st.multiselect("Customer Segment", segments_list, default=segments_list)

    st.markdown("---")
    st.markdown("### 📅 Date Range")
    min_date = df_full["Order Date"].min().date()
    max_date = df_full["Order Date"].max().date()
    date_range = st.date_input("Select range", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)

# ── Apply filters ─────────────────────────────────────────────────────────────
mask = (
    df_full["Year"].isin(sel_years) &
    df_full["Region"].isin(sel_regions) &
    df_full["Category"].isin(sel_cats) &
    df_full["Segment"].isin(sel_segs)
)
if len(date_range) == 2:
    mask &= (df_full["Order Date"].dt.date >= date_range[0]) & \
            (df_full["Order Date"].dt.date <= date_range[1])
df = df_full[mask].copy()


# ══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.title("📊 Sales Performance Dashboard")
st.markdown(f"**{len(df):,} transactions** after filters | Data range: "
            f"{df['Order Date'].min().strftime('%b %Y')} → {df['Order Date'].max().strftime('%b %Y')}")
st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
#  KPI CARDS
# ══════════════════════════════════════════════════════════════════════════════
def kpi_card(label: str, value: str, delta: str, color: str, delta_positive: bool = True):
    cls = "positive" if delta_positive else "negative"
    st.markdown(f"""
    <div class="metric-card" style="border-color:{color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-delta {cls}">{delta}</div>
    </div>""", unsafe_allow_html=True)


total_revenue  = df["Sales"].sum()
total_profit   = df["Profit"].sum()
profit_margin  = (total_profit / total_revenue * 100) if total_revenue else 0
total_orders   = df["Order ID"].nunique()
avg_order_val  = total_revenue / total_orders if total_orders else 0
total_customers= df["Customer ID"].nunique()

# Compare with previous year for delta
prev_df   = df_full[df_full["Year"] == (max(sel_years) - 1)] if sel_years else df_full
prev_rev  = prev_df["Sales"].sum()
rev_delta = ((total_revenue - prev_rev) / prev_rev * 100) if prev_rev else 0

c1, c2, c3, c4, c5 = st.columns(5)
with c1: kpi_card("Total Revenue",     f"${total_revenue/1e6:.2f}M", f"{rev_delta:+.1f}% YoY", PALETTE["blue"])
with c2: kpi_card("Total Profit",      f"${total_profit/1e3:.1f}K",  f"{profit_margin:.1f}% margin", PALETTE["green"], total_profit > 0)
with c3: kpi_card("Total Orders",      f"{total_orders:,}",           f"Avg ${avg_order_val:.0f}/order", PALETTE["orange"])
with c4: kpi_card("Unique Customers",  f"{total_customers:,}",        "Active buyers", PALETTE["purple"])
with c5: kpi_card("Profit Margin",     f"{profit_margin:.1f}%",       "Overall", PALETTE["teal"], profit_margin > 0)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
#  ROW 1 — Revenue Trend  +  Sales by Category
# ══════════════════════════════════════════════════════════════════════════════
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown('<p class="section-header">📈 Monthly Revenue & Profit Trend</p>', unsafe_allow_html=True)
    monthly = df.groupby("Year_Month")[["Sales", "Profit"]].sum().reset_index().sort_values("Year_Month")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["Year_Month"], y=monthly["Sales"],
                             name="Revenue", fill="tozeroy", fillcolor="rgba(52,152,219,0.15)",
                             line=dict(color=PALETTE["blue"], width=2.5)))
    fig.add_trace(go.Scatter(x=monthly["Year_Month"], y=monthly["Profit"],
                             name="Profit", line=dict(color=PALETTE["green"], width=2, dash="dot")))
    fig.update_layout(height=310, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=1.05),
                      xaxis=dict(tickangle=-45, tickmode="linear", dtick=3),
                      yaxis=dict(tickprefix="$"))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="section-header">🗂 Sales by Category</p>', unsafe_allow_html=True)
    cat = df.groupby("Category")[["Sales", "Profit"]].sum().reset_index()

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Sales",  x=cat["Category"], y=cat["Sales"],
                         marker_color=PALETTE["blue"], opacity=0.85))
    fig.add_trace(go.Bar(name="Profit", x=cat["Category"], y=cat["Profit"],
                         marker_color=PALETTE["green"], opacity=0.85))
    fig.update_layout(barmode="group", height=310, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=1.05),
                      yaxis=dict(tickprefix="$"))
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ROW 2 — Regional Map  +  Top Products
# ══════════════════════════════════════════════════════════════════════════════
col3, col4 = st.columns([2, 3])

with col3:
    st.markdown('<p class="section-header">🌎 Regional Performance</p>', unsafe_allow_html=True)
    reg = df.groupby("Region").agg(Sales=("Sales","sum"), Profit=("Profit","sum"),
                                    Orders=("Order ID","nunique")).reset_index()
    reg["Profit_Margin"] = (reg["Profit"] / reg["Sales"] * 100).round(1)

    fig = px.bar(reg.sort_values("Sales"), x="Sales", y="Region", orientation="h",
                 color="Profit_Margin", color_continuous_scale="RdYlGn",
                 hover_data={"Orders": True, "Profit_Margin": ":.1f"},
                 labels={"Sales": "Revenue ($)", "Profit_Margin": "Margin %"})
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                      coloraxis_colorbar=dict(title="Margin %"))
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.markdown('<p class="section-header">🏆 Top 10 Sub-Categories</p>', unsafe_allow_html=True)
    top10 = df.groupby("Sub-Category")[["Sales","Profit"]].sum().nlargest(10, "Sales").reset_index()
    top10["Color"] = top10["Profit"].apply(lambda x: PALETTE["green"] if x > 0 else PALETTE["accent"])

    fig = go.Figure(go.Bar(
        x=top10["Sales"], y=top10["Sub-Category"], orientation="h",
        marker_color=top10["Color"],
        customdata=top10[["Profit"]],
        hovertemplate="Sales: $%{x:,.0f}<br>Profit: $%{customdata[0]:,.0f}<extra></extra>"
    ))
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                      xaxis=dict(tickprefix="$"),
                      yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ROW 3 — RFM Customer Segments
# ══════════════════════════════════════════════════════════════════════════════
if not rfm_full.empty:
    st.markdown("---")
    st.markdown('<p class="section-header">👥 RFM Customer Segmentation</p>', unsafe_allow_html=True)

    col5, col6, col7 = st.columns([2, 2, 3])

    seg_counts = rfm_full["Customer_Segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Count"]

    with col5:
        fig = px.pie(seg_counts, names="Segment", values="Count",
                     color="Segment", color_discrete_map=SEGMENT_COLORS,
                     hole=0.45)
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                          legend=dict(font_size=10))
        fig.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        seg_stats = rfm_full.groupby("Customer_Segment").agg(
            Customers=("Customer ID","count"),
            Avg_Revenue=("Monetary","mean"),
            Avg_Frequency=("Frequency","mean"),
            Avg_Recency=("Recency","mean"),
        ).round(1).reset_index().sort_values("Avg_Revenue", ascending=False)

        st.dataframe(
            seg_stats.rename(columns={
                "Customer_Segment": "Segment",
                "Avg_Revenue": "Avg Rev ($)",
                "Avg_Frequency": "Avg Orders",
                "Avg_Recency": "Recency (d)",
            }),
            hide_index=True, height=280
        )

    with col7:
        fig = px.scatter(rfm_full, x="Recency", y="Monetary", size="Frequency",
                         color="Customer_Segment", color_discrete_map=SEGMENT_COLORS,
                         hover_name="Customer_Name",
                         hover_data={"Frequency": True, "Recency": True, "Monetary": ":.0f"},
                         labels={"Monetary": "Revenue ($)", "Recency": "Days Since Last Order"},
                         opacity=0.75)
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                          legend=dict(title="", font_size=10, orientation="v"))
        st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ROW 4 — Discount Analysis  +  Quarterly Heatmap
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
col8, col9 = st.columns(2)

with col8:
    st.markdown('<p class="section-header">💸 Discount vs Profit</p>', unsafe_allow_html=True)
    sample = df.sample(min(1200, len(df)), random_state=42)
    fig = px.scatter(sample, x="Discount", y="Profit", color="Category",
                     color_discrete_sequence=list(PALETTE.values()),
                     opacity=0.55, size_max=6,
                     labels={"Profit": "Profit ($)"})
    fig.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.5)
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)

with col9:
    st.markdown('<p class="section-header">🗓 Revenue Heatmap (Year × Quarter)</p>', unsafe_allow_html=True)
    heat = df.groupby(["Year", "Quarter"])["Sales"].sum().reset_index()
    heat["Quarter"] = "Q" + heat["Quarter"].astype(str)
    heat_pivot = heat.pivot(index="Year", columns="Quarter", values="Sales")

    fig = px.imshow(heat_pivot, color_continuous_scale="YlOrRd", aspect="auto",
                    labels={"color": "Revenue ($)"},
                    text_auto=".2s")
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  RAW DATA EXPLORER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
with st.expander("🗃  Raw Data Explorer"):
    st.dataframe(df.head(500), use_container_width=True, height=320)
    csv = df.to_csv(index=False).encode()
    st.download_button("⬇️  Download filtered CSV", csv, "filtered_sales.csv", "text/csv")

st.markdown("---")
st.caption("Sales Dashboard  •  Built with Python & Streamlit  •  Data Analyst Portfolio Project")
