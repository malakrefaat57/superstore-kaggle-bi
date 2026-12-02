from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Kaggle Superstore BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = (
    Path(__file__).parent / "data" / "Sample - Superstore.csv"
    if (Path(__file__).parent / "data" / "Sample - Superstore.csv").exists()
    else Path(__file__).parent / "Sample - Superstore.csv"
)

@st.cache_data
def load_data() -> pd.DataFrame:
    try:
        raw = pd.read_csv(DATA_PATH, encoding="utf-8")
    except UnicodeDecodeError:
        raw = pd.read_csv(DATA_PATH, encoding="latin1")

    raw["Order Date"] = pd.to_datetime(raw["Order Date"])
    raw["Ship Date"] = pd.to_datetime(raw["Ship Date"])
    raw["Year"] = raw["Order Date"].dt.year
    raw["YearMonth"] = raw["Order Date"].dt.to_period("M").astype(str)
    raw["Ship Days"] = (raw["Ship Date"] - raw["Order Date"]).dt.days
    return raw


df = load_data()

# --- Sidebar Filters (4 filters) ---
st.sidebar.header("🎛️ Filters")

years = sorted(df["Year"].dropna().unique().tolist())
regions = sorted(df["Region"].dropna().unique().tolist())
categories = sorted(df["Category"].dropna().unique().tolist())
ship_modes = sorted(df["Ship Mode"].dropna().unique().tolist())

sel_years = st.sidebar.multiselect("Order Year", years, default=years)
sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
sel_categories = st.sidebar.multiselect("Category", categories, default=categories)
sel_ship_modes = st.sidebar.multiselect("Ship Mode", ship_modes, default=ship_modes)

filtered = df[
    df["Year"].isin(sel_years)
    & df["Region"].isin(sel_regions)
    & df["Category"].isin(sel_categories)
    & df["Ship Mode"].isin(sel_ship_modes)
].copy()

if filtered.empty:
    st.warning("No orders match your current filters. Select at least one option in every sidebar filter.")
    st.stop()

# --- Header & 4 KPI Cards ---
st.title("📊 Kaggle Superstore BI Dashboard")
st.caption("Interactive analysis of real Superstore orders (2014–2017): sales, profit margins, shipping speed, and discounting.")

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
margin_pct = (total_profit / total_sales * 100) if total_sales else 0.0
avg_ship_days = filtered["Ship Days"].mean()
unique_orders = filtered["Order ID"].nunique()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"${total_sales:,.0f}", f"{unique_orders:,} unique orders")
k2.metric("Net Profit", f"${total_profit:,.0f}", f"{margin_pct:.1f}% margin")
k3.metric("Profit Margin", f"{margin_pct:.1f}%", f"{margin_pct - 12.5:+.1f} pts vs 12.5% baseline")
k4.metric("Avg Ship Time", f"{avg_ship_days:.1f} days", f"{len(filtered):,} line items")

st.divider()

# --- Automated Business Insights ---
sub_summary = (
    filtered.groupby("Sub-Category", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Avg_Discount=("Discount", "mean"),
    )
)
sub_summary["Margin_Pct"] = (sub_summary["Profit"] / sub_summary["Sales"].replace(0, pd.NA)) * 100
sub_summary["Margin_Pct"] = sub_summary["Margin_Pct"].fillna(0.0)

top_sub = sub_summary.sort_values("Profit", ascending=False).iloc[0]
low_sub = sub_summary.sort_values("Profit", ascending=True).iloc[0]

i1, i2 = st.columns(2)
with i1:
    st.success(
        f"**Top Profit Sub-Category:** **{top_sub['Sub-Category']}** generated "
        f"**${top_sub['Profit']:,.0f}** net profit ({top_sub['Margin_Pct']:.1f}% margin)."
    )
with i2:
    if low_sub["Profit"] < 0 or low_sub["Margin_Pct"] < 5.0:
        st.warning(
            f"**Margin Watchlist:** **{low_sub['Sub-Category']}** sits at **${low_sub['Profit']:,.0f}** profit "
            f"({low_sub['Margin_Pct']:.1f}% margin) with an average discount of **{low_sub['Avg_Discount'] * 100:.1f}%**."
        )
    else:
        st.info(
            f"**Lowest Profit Sub-Category in Selection:** **{low_sub['Sub-Category']}** at "
            f"**${low_sub['Profit']:,.0f}** ({low_sub['Margin_Pct']:.1f}% margin)."
        )

# --- Chart 1: Dual-Axis Monthly Sales & Profit Margin ---
monthly = (
    filtered.groupby("YearMonth", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    .sort_values("YearMonth")
)
monthly["Margin_Pct"] = (monthly["Profit"] / monthly["Sales"].replace(0, pd.NA)) * 100
monthly["Margin_Pct"] = monthly["Margin_Pct"].fillna(0.0)

fig_monthly = make_subplots(specs=[[{"secondary_y": True}]])
fig_monthly.add_trace(
    go.Bar(x=monthly["YearMonth"], y=monthly["Sales"], name="Sales ($)", marker_color="#3B82F6"),
    secondary_y=False,
)
fig_monthly.add_trace(
    go.Scatter(
        x=monthly["YearMonth"],
        y=monthly["Margin_Pct"],
        name="Profit Margin (%)",
        mode="lines+markers",
        line=dict(color="#10B981", width=3),
    ),
    secondary_y=True,
)
fig_monthly.update_layout(
    title="Monthly Sales vs. Profit Margin (%)",
    hovermode="x unified",
    template="plotly_dark",
    height=370,
)
fig_monthly.update_yaxes(title_text="Sales ($)", secondary_y=False)
fig_monthly.update_yaxes(title_text="Profit Margin (%)", secondary_y=True)
st.plotly_chart(fig_monthly, use_container_width=True)

# --- Chart 2 & Chart 3 ---
left, right = st.columns(2)

with left:
    fig_sub = px.bar(
        sub_summary.sort_values("Sales", ascending=True),
        x="Sales",
        y="Sub-Category",
        orientation="h",
        color="Margin_Pct",
        color_continuous_scale="Tealgrn",
        text_auto=".3s",
        title="Sub-Category Sales Ranked & Colored by Margin %",
        labels={"Sales": "Sales ($)", "Sub-Category": "Sub-Category", "Margin_Pct": "Margin %"},
        template="plotly_dark",
    )
    st.plotly_chart(fig_sub, use_container_width=True)

with right:
    reg_sub = (
        filtered.groupby(["Region", "Category", "Sub-Category"], as_index=False)
        .agg(
            Avg_Discount_Pct=("Discount", lambda s: s.mean() * 100),
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
        )
    )
    reg_sub["Bubble_Size"] = reg_sub["Profit"].clip(lower=100)
    fig_disc = px.scatter(
        reg_sub,
        x="Avg_Discount_Pct",
        y="Profit",
        size="Bubble_Size",
        color="Category",
        hover_name="Sub-Category",
        hover_data={"Region": True, "Sales": ":$,.0f", "Profit": ":$,.0f", "Bubble_Size": False},
        trendline="ols",
        title="Average Discount (%) vs. Net Profit",
        labels={"Avg_Discount_Pct": "Average Discount (%)", "Profit": "Net Profit ($)"},
        template="plotly_dark",
    )
    st.plotly_chart(fig_disc, use_container_width=True)

# --- Filtered Table & CSV Download ---
st.subheader("Filtered Orders & CSV Export")
export_cols = [
    "Order ID",
    "Order Date",
    "Ship Date",
    "Ship Days",
    "Ship Mode",
    "Region",
    "State",
    "City",
    "Segment",
    "Category",
    "Sub-Category",
    "Quantity",
    "Discount",
    "Sales",
    "Profit",
]
st.dataframe(filtered[export_cols].sort_values("Order Date", ascending=False), use_container_width=True, hide_index=True)
st.download_button(
    "Download Filtered CSV",
    filtered[export_cols].to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered_orders.csv",
    mime="text/csv",
)
