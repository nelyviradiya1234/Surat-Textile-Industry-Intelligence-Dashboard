"""
=============================================================================
Rajasthani Poshak Business Intelligence — Analysis & Charts
Author  : Nely Viradiya
Purpose : Analyse sales, margins, design trends and generate charts
Run     : python analysis.py  (after generate_data.py)
=============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

os.makedirs("output_charts", exist_ok=True)
sns.set_theme(style="whitegrid")
COLORS = ["#C0392B", "#E67E22", "#F1C40F", "#27AE60", "#2980B9",
          "#8E44AD", "#1ABC9C", "#E74C3C"]
plt.rcParams.update({"font.family": "DejaVu Sans", "figure.dpi": 150})

# ── Load Data ──────────────────────────────────────────────────────────────────
print("=" * 65)
print("  Rajasthani Poshak Business Intelligence — Nely Viradiya")
print("=" * 65)
print("\n[1/7] Loading data...")

sales   = pd.read_csv("data/sales_data.csv", parse_dates=["Date"])
fabric  = pd.read_csv("data/fabric_purchases.csv", parse_dates=["Date"])
monthly = pd.read_csv("data/monthly_summary.csv")

print(f"      Orders loaded : {len(sales):,}")
print(f"      Date range    : {sales['Date'].min().date()} to {sales['Date'].max().date()}")

# =============================================================================
# CHART 1 — Monthly Revenue & Profit Over Time
# =============================================================================
print("\n[2/7] Chart 1 — Revenue & Profit over time...")

monthly_ts = sales.groupby(sales["Date"].dt.to_period("M")).agg(
    Revenue=("Total_Revenue_Rs", "sum"),
    Profit =("Total_Profit_Rs",  "sum")
).reset_index()
monthly_ts["Date"] = monthly_ts["Date"].dt.to_timestamp()

fig, ax = plt.subplots(figsize=(14, 5))
ax.fill_between(monthly_ts["Date"], monthly_ts["Revenue"], alpha=0.15, color="#C0392B")
ax.fill_between(monthly_ts["Date"], monthly_ts["Profit"],  alpha=0.25, color="#27AE60")
ax.plot(monthly_ts["Date"], monthly_ts["Revenue"], color="#C0392B", linewidth=2,   label="Revenue")
ax.plot(monthly_ts["Date"], monthly_ts["Profit"],  color="#27AE60", linewidth=2,   label="Profit")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
ax.set_title("Monthly Revenue & Profit (2022–2024)", fontsize=14, fontweight="bold")
ax.set_xlabel("Month"); ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig("output_charts/1_revenue_profit_over_time.png", bbox_inches="tight")
plt.close()
print("      Saved: 1_revenue_profit_over_time.png")

# =============================================================================
# CHART 2 — Best Selling Designs by Season (Heatmap)
# =============================================================================
print("\n[3/7] Chart 2 — Design popularity by season heatmap...")

design_season = sales.groupby(["Season", "Design"])["Quantity_Sold"].sum().reset_index()
pivot = design_season.pivot(index="Design", columns="Season", values="Quantity_Sold").fillna(0)
season_order = ["Winter", "Summer", "Monsoon", "Festival", "Wedding"]
pivot = pivot[[s for s in season_order if s in pivot.columns]]

fig, ax = plt.subplots(figsize=(12, 7))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd",
            linewidths=0.5, ax=ax, cbar_kws={"label": "Units Sold"})
ax.set_title("Design Popularity by Season\n(Units Sold)", fontsize=14, fontweight="bold")
ax.set_xlabel("Season"); ax.set_ylabel("Design")
plt.tight_layout()
plt.savefig("output_charts/2_design_season_heatmap.png", bbox_inches="tight")
plt.close()
print("      Saved: 2_design_season_heatmap.png")

# =============================================================================
# CHART 3 — Colour Performance by Season
# =============================================================================
print("\n[4/7] Chart 3 — Colour performance by season...")

colour_season = sales.groupby(["Season", "Colour"])["Total_Revenue_Rs"].sum().reset_index()
top_colours   = sales.groupby("Colour")["Total_Revenue_Rs"].sum().nlargest(6).index
colour_season = colour_season[colour_season["Colour"].isin(top_colours)]

fig, ax = plt.subplots(figsize=(13, 6))
seasons = ["Winter", "Summer", "Monsoon", "Festival", "Wedding"]
x      = np.arange(len(seasons))
width  = 0.13
for i, colour in enumerate(top_colours):
    data = []
    for s in seasons:
        val = colour_season[(colour_season["Season"]==s) & (colour_season["Colour"]==colour)]["Total_Revenue_Rs"]
        data.append(val.values[0] if len(val) else 0)
    ax.bar(x + i*width, data, width, label=colour, color=COLORS[i], alpha=0.85)

ax.set_xticks(x + width * 2.5)
ax.set_xticklabels(seasons)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
ax.set_title("Top 6 Colours — Revenue by Season", fontsize=14, fontweight="bold")
ax.legend(fontsize=8, ncol=3); ax.set_ylabel("Revenue (₹)")
plt.tight_layout()
plt.savefig("output_charts/3_colour_season_revenue.png", bbox_inches="tight")
plt.close()
print("      Saved: 3_colour_season_revenue.png")

# =============================================================================
# CHART 4 — Fabric Cost vs Profit Margin
# =============================================================================
print("\n[5/7] Chart 4 — Fabric cost vs profit margin tracker...")

fabric_perf = sales.groupby("Fabric_Type").agg(
    Avg_Cost   =("Total_Cost_Rs",    "mean"),
    Avg_Revenue=("Total_Revenue_Rs", "mean"),
    Avg_Margin =("Profit_Margin_Pct","mean"),
    Total_Units=("Quantity_Sold",    "sum"),
).reset_index().sort_values("Avg_Margin", ascending=True)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("Fabric Cost vs Profit Margin Analysis", fontsize=14, fontweight="bold")

# Left — margin bar
bars = axes[0].barh(fabric_perf["Fabric_Type"], fabric_perf["Avg_Margin"],
                     color=COLORS[:len(fabric_perf)], edgecolor="white")
axes[0].bar_label(bars, fmt="{:.1f}%", padding=4, fontsize=9)
axes[0].set_title("Average Profit Margin by Fabric"); axes[0].set_xlabel("Profit Margin (%)")

# Right — cost vs revenue scatter
axes[1].scatter(fabric_perf["Avg_Cost"], fabric_perf["Avg_Revenue"],
                s=fabric_perf["Total_Units"]/5, c=COLORS[:len(fabric_perf)], alpha=0.8)
for _, row in fabric_perf.iterrows():
    axes[1].annotate(row["Fabric_Type"], (row["Avg_Cost"], row["Avg_Revenue"]),
                     fontsize=8, ha="left", va="bottom")
axes[1].set_title("Avg Cost vs Avg Revenue per Order")
axes[1].set_xlabel("Avg Cost (₹)"); axes[1].set_ylabel("Avg Revenue (₹)")
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}"))
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}"))

plt.tight_layout()
plt.savefig("output_charts/4_fabric_cost_margin.png", bbox_inches="tight")
plt.close()
print("      Saved: 4_fabric_cost_margin.png")

# =============================================================================
# CHART 5 — Demand Forecasting (ML — Linear Regression)
# =============================================================================
print("\n[6/7] Chart 5 — Demand forecasting with ML...")

from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, r2_score

# Prepare features
forecast_df = sales.groupby(sales["Date"].dt.to_period("M")).agg(
    Units=("Quantity_Sold","sum")
).reset_index()
forecast_df["Month_Num"]  = np.arange(len(forecast_df))
forecast_df["Month_Sin"]  = np.sin(2 * np.pi * forecast_df["Date"].dt.month / 12)
forecast_df["Month_Cos"]  = np.cos(2 * np.pi * forecast_df["Date"].dt.month / 12)

X = forecast_df[["Month_Num", "Month_Sin", "Month_Cos"]]
y = forecast_df["Units"]

# Train on 80%, test on 20%
split = int(len(forecast_df) * 0.8)
model = LinearRegression()
model.fit(X[:split], y[:split])
y_pred = model.predict(X)

mae = mean_absolute_error(y[split:], y_pred[split:])
r2  = r2_score(y[split:], y_pred[split:])

# Forecast next 6 months
future_nums  = np.arange(len(forecast_df), len(forecast_df)+6)
future_months= pd.period_range(forecast_df["Date"].iloc[-1]+1, periods=6, freq="M")
future_sin   = np.sin(2 * np.pi * future_months.month / 12)
future_cos   = np.cos(2 * np.pi * future_months.month / 12)
X_future     = np.column_stack([future_nums, future_sin, future_cos])
y_future     = model.predict(X_future)

fig, ax = plt.subplots(figsize=(14, 5))
dates_ts = forecast_df["Date"].dt.to_timestamp()
ax.plot(dates_ts, y,                   color="#2980B9", linewidth=2,   label="Actual Demand")
ax.plot(dates_ts, y_pred,              color="#E67E22", linewidth=1.5,
        linestyle="--", label="Model Fit")
future_ts = future_months.to_timestamp()
ax.plot(future_ts, y_future,           color="#C0392B", linewidth=2.5,
        linestyle="-", marker="o", label="Forecast (Next 6 Months)")
ax.fill_between(future_ts, y_future*0.88, y_future*1.12,
                alpha=0.15, color="#C0392B", label="Confidence Range")
ax.axvline(dates_ts.iloc[-1], color="gray", linestyle=":", alpha=0.7)
ax.text(dates_ts.iloc[-1], ax.get_ylim()[1]*0.92, " Forecast starts",
        fontsize=8, color="gray")
ax.set_title(f"Demand Forecasting — Next 6 Months\n(MAE: {mae:.0f} units | R²: {r2:.2f})",
             fontsize=14, fontweight="bold")
ax.set_ylabel("Units Sold"); ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig("output_charts/5_demand_forecast.png", bbox_inches="tight")
plt.close()
print(f"      Saved: 5_demand_forecast.png  |  R²={r2:.2f}  MAE={mae:.0f} units")

# =============================================================================
# CHART 6 — Top 10 Design+Colour Combinations
# =============================================================================
print("\n[7/7] Chart 6 — Best design + colour combinations...")

combo = sales.groupby(["Design","Colour"]).agg(
    Revenue=("Total_Revenue_Rs","sum"),
    Units  =("Quantity_Sold",   "sum"),
    Margin =("Profit_Margin_Pct","mean")
).reset_index()
combo["Label"] = combo["Design"] + "\n" + combo["Colour"]
top10 = combo.nlargest(10, "Revenue")

fig, ax = plt.subplots(figsize=(13, 6))
bars = ax.barh(top10["Label"], top10["Revenue"],
               color=COLORS[:len(top10)], edgecolor="white", alpha=0.9)
ax.bar_label(bars, fmt=lambda x: f"₹{x/1000:.0f}K", padding=4, fontsize=8)
ax.set_title("Top 10 Best-Selling Design & Colour Combinations",
             fontsize=14, fontweight="bold")
ax.set_xlabel("Total Revenue (₹)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
ax.invert_yaxis()
plt.tight_layout()
plt.savefig("output_charts/6_top_combinations.png", bbox_inches="tight")
plt.close()
print("      Saved: 6_top_combinations.png")

# =============================================================================
# SUMMARY REPORT
# =============================================================================
print("\n" + "=" * 65)
print("  BUSINESS SUMMARY REPORT")
print("=" * 65)

total_rev    = sales["Total_Revenue_Rs"].sum()
total_profit = sales["Total_Profit_Rs"].sum()
avg_margin   = sales["Profit_Margin_Pct"].mean()
best_design  = sales.groupby("Design")["Quantity_Sold"].sum().idxmax()
best_colour  = sales.groupby("Colour")["Total_Revenue_Rs"].sum().idxmax()
best_season  = sales.groupby("Season")["Total_Revenue_Rs"].sum().idxmax()
best_fabric  = sales.groupby("Fabric_Type")["Profit_Margin_Pct"].mean().idxmax()

print(f"\n  Total Revenue (2022-2024) : ₹{total_rev:>12,.0f}")
print(f"  Total Profit              : ₹{total_profit:>12,.0f}")
print(f"  Average Profit Margin     : {avg_margin:>11.1f}%")
print(f"\n  Best Selling Design       : {best_design}")
print(f"  Best Revenue Colour       : {best_colour}")
print(f"  Best Season               : {best_season}")
print(f"  Highest Margin Fabric     : {best_fabric}")

print(f"\n  Forecast (Next 6 months)  :")
for i, (m, u) in enumerate(zip(future_months, y_future)):
    print(f"    {str(m):>10}  →  ~{int(u):,} units expected")

print("\n" + "=" * 65)
print(f"  All 6 charts saved to ./output_charts/")
print("=" * 65)
print("\nNext step: run  streamlit run dashboard.py\n")
