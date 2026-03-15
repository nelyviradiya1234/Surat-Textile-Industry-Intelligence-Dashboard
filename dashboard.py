"""
=============================================================================
Rajasthani Poshak Business Intelligence — Streamlit Dashboard
Author  : Nely Viradiya
Run     : streamlit run dashboard.py
=============================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings("ignore")

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Rajasthani Poshak BI Dashboard",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem; font-weight: bold;
        color: #C0392B; text-align: center; margin-bottom: 0;
    }
    .sub-header {
        font-size: 1rem; color: #888;
        text-align: center; margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #fff8f0; border-left: 4px solid #C0392B;
        padding: 1rem; border-radius: 8px;
    }
    .stMetric label { font-size: 0.85rem !important; color: #666; }
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    sales   = pd.read_csv("data/sales_data.csv",       parse_dates=["Date"])
    fabric  = pd.read_csv("data/fabric_purchases.csv", parse_dates=["Date"])
    monthly = pd.read_csv("data/monthly_summary.csv")
    return sales, fabric, monthly

sales, fabric, monthly = load_data()

# ── Sidebar Filters ───────────────────────────────────────────────────────────
st.sidebar.image("https://via.placeholder.com/280x80/C0392B/white?text=Rajasthani+Poshak", width=280)
st.sidebar.markdown("## 🧵 Filters")

years    = ["All"] + sorted(sales["Year"].unique().tolist())
seasons  = ["All"] + sorted(sales["Season"].unique().tolist())
designs  = ["All"] + sorted(sales["Design"].unique().tolist())

sel_year   = st.sidebar.selectbox("Year",   years)
sel_season = st.sidebar.selectbox("Season", seasons)
sel_design = st.sidebar.selectbox("Design", designs)

st.sidebar.markdown("---")
st.sidebar.markdown("**Built by:** Nely Viradiya")
st.sidebar.markdown("**B.Tech AI & Data Science**")
st.sidebar.markdown("**SCET, Surat**")

# Apply filters
df = sales.copy()
if sel_year   != "All": df = df[df["Year"]   == int(sel_year)]
if sel_season != "All": df = df[df["Season"] == sel_season]
if sel_design != "All": df = df[df["Design"] == sel_design]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="main-header">🧵 Rajasthani Poshak — Business Intelligence Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Sales Analysis | Design Trends | Profit Margins | Demand Forecasting | Meesho Platform</p>', unsafe_allow_html=True)
st.markdown("---")

# ── KPI Cards ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

total_rev    = df["Total_Revenue_Rs"].sum()
total_profit = df["Total_Profit_Rs"].sum()
avg_margin   = df["Profit_Margin_Pct"].mean()
total_orders = len(df)
return_rate  = df["Returned"].mean() * 100

k1.metric("💰 Total Revenue",     f"₹{total_rev/100000:.2f} L")
k2.metric("📈 Total Profit",      f"₹{total_profit/100000:.2f} L")
k3.metric("🎯 Avg Profit Margin", f"{avg_margin:.1f}%")
k4.metric("📦 Total Orders",      f"{total_orders:,}")
k5.metric("↩️ Return Rate",       f"{return_rate:.1f}%")

st.markdown("---")

# ── Row 1: Revenue Over Time + Design Heatmap ─────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("📊 Monthly Revenue & Profit")
    monthly_ts = df.groupby(df["Date"].dt.to_period("M")).agg(
        Revenue=("Total_Revenue_Rs","sum"),
        Profit =("Total_Profit_Rs", "sum")
    ).reset_index()
    monthly_ts["Date"] = monthly_ts["Date"].dt.to_timestamp().dt.strftime("%b %Y")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly_ts["Date"], y=monthly_ts["Revenue"],
                             fill="tozeroy", name="Revenue",
                             line=dict(color="#C0392B", width=2)))
    fig.add_trace(go.Scatter(x=monthly_ts["Date"], y=monthly_ts["Profit"],
                             fill="tozeroy", name="Profit",
                             line=dict(color="#27AE60", width=2)))
    fig.update_layout(height=320, margin=dict(t=10,b=10),
                      yaxis_tickformat="₹,.0f", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🏆 Top Designs by Revenue")
    top_designs = df.groupby("Design")["Total_Revenue_Rs"].sum().reset_index()
    top_designs = top_designs.sort_values("Total_Revenue_Rs", ascending=True)
    fig = px.bar(top_designs, x="Total_Revenue_Rs", y="Design",
                 orientation="h", color="Total_Revenue_Rs",
                 color_continuous_scale="Reds",
                 labels={"Total_Revenue_Rs": "Revenue (₹)", "Design": ""})
    fig.update_layout(height=320, margin=dict(t=10,b=10),
                      coloraxis_showscale=False,
                      xaxis_tickformat="₹,.0f")
    st.plotly_chart(fig, use_container_width=True)

# ── Row 2: Design-Season Heatmap + Colour Performance ─────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("🌡️ Design Popularity by Season")
    heat_data = df.groupby(["Season","Design"])["Quantity_Sold"].sum().reset_index()
    pivot = heat_data.pivot(index="Design", columns="Season", values="Quantity_Sold").fillna(0)
    fig = px.imshow(pivot, color_continuous_scale="YlOrRd",
                    text_auto=".0f", aspect="auto")
    fig.update_layout(height=350, margin=dict(t=10,b=10))
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("🎨 Colour Revenue by Season")
    colour_data = df.groupby(["Season","Colour"])["Total_Revenue_Rs"].sum().reset_index()
    fig = px.bar(colour_data, x="Season", y="Total_Revenue_Rs",
                 color="Colour", barmode="group",
                 labels={"Total_Revenue_Rs":"Revenue (₹)"},
                 color_discrete_sequence=px.colors.qualitative.Bold)
    fig.update_layout(height=350, margin=dict(t=10,b=10),
                      yaxis_tickformat="₹,.0f", legend=dict(font=dict(size=9)))
    st.plotly_chart(fig, use_container_width=True)

# ── Row 3: Fabric Margin + Top Combinations ───────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("🧶 Fabric Profit Margin Tracker")
    fabric_margin = df.groupby("Fabric_Type").agg(
        Avg_Margin  =("Profit_Margin_Pct","mean"),
        Avg_Cost    =("Total_Cost_Rs","mean"),
        Total_Revenue=("Total_Revenue_Rs","sum")
    ).reset_index().sort_values("Avg_Margin", ascending=False)

    fig = px.scatter(fabric_margin,
                     x="Avg_Cost", y="Avg_Margin",
                     size="Total_Revenue", color="Fabric_Type",
                     text="Fabric_Type",
                     labels={"Avg_Cost":"Avg Cost per Order (₹)",
                             "Avg_Margin":"Profit Margin (%)"},
                     color_discrete_sequence=px.colors.qualitative.Safe)
    fig.update_traces(textposition="top center", textfont_size=9)
    fig.update_layout(height=350, margin=dict(t=10,b=10),
                      showlegend=False, xaxis_tickformat="₹,.0f")
    st.plotly_chart(fig, use_container_width=True)

with col6:
    st.subheader("💎 Top Design + Colour Combos")
    combo = df.groupby(["Design","Colour"])["Total_Revenue_Rs"].sum().reset_index()
    combo["Combo"] = combo["Design"] + " × " + combo["Colour"]
    top10 = combo.nlargest(10, "Total_Revenue_Rs")
    fig = px.bar(top10, x="Total_Revenue_Rs", y="Combo",
                 orientation="h", color="Total_Revenue_Rs",
                 color_continuous_scale="Oranges",
                 labels={"Total_Revenue_Rs":"Revenue (₹)", "Combo":""})
    fig.update_layout(height=350, margin=dict(t=10,b=10),
                      coloraxis_showscale=False,
                      xaxis_tickformat="₹,.0f",
                      yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

# ── Row 4: Demand Forecasting ──────────────────────────────────────────────────
st.markdown("---")
st.subheader("🔮 Demand Forecasting — What to Produce Next Month")

forecast_df = sales.groupby(sales["Date"].dt.to_period("M")).agg(
    Units=("Quantity_Sold","sum")
).reset_index()
forecast_df["Month_Num"] = np.arange(len(forecast_df))
forecast_df["Month_Sin"] = np.sin(2 * np.pi * forecast_df["Date"].dt.month / 12)
forecast_df["Month_Cos"] = np.cos(2 * np.pi * forecast_df["Date"].dt.month / 12)

X = forecast_df[["Month_Num","Month_Sin","Month_Cos"]]
y = forecast_df["Units"]
model = LinearRegression().fit(X, y)
y_fit = model.predict(X)

months_ahead = st.slider("Forecast how many months ahead?", 3, 12, 6)

future_nums   = np.arange(len(forecast_df), len(forecast_df)+months_ahead)
future_months = pd.period_range(forecast_df["Date"].iloc[-1]+1, periods=months_ahead, freq="M")
future_sin    = np.sin(2 * np.pi * future_months.month / 12)
future_cos    = np.cos(2 * np.pi * future_months.month / 12)
X_future      = np.column_stack([future_nums, future_sin, future_cos])
y_future      = model.predict(X_future)

dates_str   = forecast_df["Date"].dt.strftime("%b %Y").tolist()
future_str  = [str(m.strftime("%b %Y")) for m in future_months.to_timestamp()]

fig = go.Figure()
fig.add_trace(go.Scatter(x=dates_str, y=y.tolist(),
                          name="Actual Demand", line=dict(color="#2980B9", width=2)))
fig.add_trace(go.Scatter(x=dates_str, y=y_fit.tolist(),
                          name="Model Fit", line=dict(color="#E67E22", width=1.5, dash="dash")))
fig.add_trace(go.Scatter(x=future_str, y=y_future.tolist(),
                          name="Forecast", line=dict(color="#C0392B", width=3),
                          mode="lines+markers", marker=dict(size=8)))
fig.add_trace(go.Scatter(
    x=future_str + future_str[::-1],
    y=(y_future*1.12).tolist() + (y_future*0.88).tolist()[::-1],
    fill="toself", fillcolor="rgba(192,57,43,0.1)",
    line=dict(color="rgba(255,255,255,0)"), name="Confidence Range"
))
fig.update_layout(height=380, hovermode="x unified",
                  yaxis_title="Units to Produce",
                  legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig, use_container_width=True)

# Forecast table
st.markdown("#### 📋 Production Plan")
forecast_table = pd.DataFrame({
    "Month":           future_str,
    "Expected Units":  [f"{int(u):,}" for u in y_future],
    "Min (Plan Low)":  [f"{int(u*0.88):,}" for u in y_future],
    "Max (Plan High)": [f"{int(u*1.12):,}" for u in y_future],
})
st.dataframe(forecast_table, use_container_width=True, hide_index=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center style='color:#aaa;font-size:0.8rem;'>"
    "Rajasthani Poshak Business Intelligence Dashboard | "
    "Built by Nely Viradiya | B.Tech AI & Data Science, SCET Surat"
    "</center>", unsafe_allow_html=True
)
