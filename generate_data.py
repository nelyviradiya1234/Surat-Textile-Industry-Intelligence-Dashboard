"""
=============================================================================
Rajasthani Poshak Business v2 — Enhanced Data Generator
Author  : Nely Viradiya
Purpose : Generates sales, inventory, customer, festival & competitor data
Run     : python generate_data.py   (run this FIRST)
=============================================================================
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)
os.makedirs("data", exist_ok=True)

# ── Config ────────────────────────────────────────────────────────────────────
DESIGNS      = ["Leheriya", "Bandhani", "Gota Patti", "Mirror Work", "Phulkari",
                "Block Print", "Zari Border", "Kantha Embroidery"]
COLOURS      = ["Royal Blue", "Rani Pink", "Maroon", "Mustard Yellow", "Emerald Green",
                "Orange", "Purple", "Ivory White", "Deep Red", "Turquoise"]
SIZES        = ["S", "M", "L", "XL", "XXL"]
FABRIC_TYPES = ["Pure Cotton", "Silk Blend", "Georgette", "Chanderi", "Net"]
STATES       = ["Rajasthan", "Gujarat", "Maharashtra", "Delhi", "Uttar Pradesh",
                "Madhya Pradesh", "Punjab", "Karnataka", "Tamil Nadu", "West Bengal"]
AGE_GROUPS   = ["18-24", "25-34", "35-44", "45-54", "55+"]
MONTHS       = pd.date_range("2022-01-01", "2024-12-31", freq="MS")

MONTH_SEASON = {
    1:"Winter", 2:"Winter", 3:"Summer", 4:"Summer",
    5:"Summer", 6:"Monsoon", 7:"Monsoon", 8:"Monsoon",
    9:"Festival", 10:"Festival", 11:"Wedding", 12:"Wedding"
}

# Festival calendar with boost multipliers
FESTIVALS = {
    "Navratri":     {"months":[9,10],  "boost":2.2, "top_design":"Leheriya",    "top_colour":"Royal Blue"},
    "Diwali":       {"months":[10,11], "boost":2.5, "top_design":"Gota Patti",  "top_colour":"Deep Red"},
    "Holi":         {"months":[3],     "boost":1.8, "top_design":"Bandhani",    "top_colour":"Rani Pink"},
    "Teej":         {"months":[7,8],   "boost":1.6, "top_design":"Leheriya",    "top_colour":"Emerald Green"},
    "Wedding Season":{"months":[11,12],"boost":2.3, "top_design":"Kantha Embroidery","top_colour":"Maroon"},
    "Gangaur":      {"months":[3,4],   "boost":1.5, "top_design":"Block Print", "top_colour":"Orange"},
}

SEASON_DESIGN_BOOST = {
    "Winter":   {"Gota Patti":1.8,"Zari Border":1.6,"Mirror Work":1.4},
    "Summer":   {"Leheriya":1.7,"Block Print":1.5,"Bandhani":1.4},
    "Monsoon":  {"Bandhani":1.6,"Block Print":1.3,"Leheriya":1.2},
    "Festival": {"Gota Patti":2.0,"Mirror Work":1.8,"Zari Border":1.9},
    "Wedding":  {"Gota Patti":2.2,"Kantha Embroidery":2.0,"Zari Border":1.8},
}

SEASON_COLOUR_BOOST = {
    "Winter":   {"Maroon":1.8,"Deep Red":1.6,"Royal Blue":1.4},
    "Summer":   {"Ivory White":1.7,"Turquoise":1.5,"Mustard Yellow":1.4},
    "Monsoon":  {"Emerald Green":1.5,"Orange":1.3,"Rani Pink":1.2},
    "Festival": {"Royal Blue":1.8,"Rani Pink":1.7,"Orange":1.9},
    "Wedding":  {"Maroon":2.0,"Deep Red":1.9,"Purple":1.7},
}

FABRIC_COST = {
    "Pure Cotton":120, "Silk Blend":280, "Georgette":180, "Chanderi":220, "Net":150
}

STATE_AGE_BIAS = {
    "Rajasthan":{"35-44":0.35,"45-54":0.25},
    "Gujarat":  {"25-34":0.35,"35-44":0.30},
    "Delhi":    {"18-24":0.30,"25-34":0.35},
    "Maharashtra":{"25-34":0.30,"35-44":0.30},
}

# ── Competitors ───────────────────────────────────────────────────────────────
COMPETITORS = ["RajwadaFashions", "EthnicHub", "Meesho Seller A", "Meesho Seller B"]

# =============================================================================
# 1. SALES + CUSTOMER DATA
# =============================================================================
print("Generating sales & customer data...")

sales_rows = []
order_id   = 1000

for month in MONTHS:
    season = MONTH_SEASON[month.month]
    base_orders = 120 if season in ["Festival","Wedding"] else 70

    # Festival boost
    festival_boost = 1.0
    active_festival = None
    for fest, info in FESTIVALS.items():
        if month.month in info["months"]:
            festival_boost  = info["boost"]
            active_festival = fest
            break

    n_orders = int((base_orders + np.random.randint(-10,20)) * (festival_boost * 0.6 + 0.4))

    for _ in range(n_orders):
        design = np.random.choice(DESIGNS)
        colour = np.random.choice(COLOURS)
        size   = np.random.choice(SIZES, p=[0.10,0.25,0.30,0.25,0.10])
        fabric = np.random.choice(FABRIC_TYPES)
        state  = np.random.choice(STATES,
                    p=[0.25,0.20,0.15,0.12,0.10,0.05,0.04,0.04,0.03,0.02])

        # Age group bias by state
        age_probs = [0.15,0.30,0.28,0.17,0.10]
        if state in STATE_AGE_BIAS:
            for ag, prob in STATE_AGE_BIAS[state].items():
                idx = AGE_GROUPS.index(ag)
                age_probs[idx] = prob
        age_probs = [p/sum(age_probs) for p in age_probs]
        age_group = np.random.choice(AGE_GROUPS, p=age_probs)

        d_boost = SEASON_DESIGN_BOOST.get(season,{}).get(design,1.0)
        c_boost = SEASON_COLOUR_BOOST.get(season,{}).get(colour,1.0)
        boost   = d_boost * c_boost * (festival_boost**0.3)
        quantity= max(1, int(np.random.randint(2,12)*boost))

        fabric_cost_pm = FABRIC_COST[fabric]
        fabric_used    = np.random.uniform(2.5,4.0)
        fabric_cost    = round(fabric_cost_pm * fabric_used, 2)
        stitching_cost = np.random.randint(80,160)
        machine_cost   = np.random.randint(50,120)
        other_cost     = np.random.randint(30,80)
        total_cost     = fabric_cost + stitching_cost + machine_cost + other_cost

        markup = np.random.uniform(1.4,1.8)
        if season in ["Festival","Wedding"]: markup += 0.2
        if active_festival:                  markup += 0.1
        selling_price  = round(total_cost * markup, 2)
        profit         = round(selling_price - total_cost, 2)
        profit_margin  = round((profit / selling_price)*100, 2)
        returned       = 1 if np.random.random() < 0.05 else 0
        rating         = np.random.choice([3,4,4,5,5,5]) if not returned else np.random.choice([1,2,3])

        sales_rows.append({
            "Order_ID":          f"ORD{order_id}",
            "Date":              month + pd.DateOffset(days=np.random.randint(0,28)),
            "Month":             month.strftime("%B"),
            "Year":              month.year,
            "Season":            season,
            "Festival":          active_festival if active_festival else "None",
            "Design":            design,
            "Colour":            colour,
            "Size":              size,
            "Fabric_Type":       fabric,
            "Customer_State":    state,
            "Customer_Age_Group":age_group,
            "Quantity_Sold":     quantity,
            "Fabric_Cost_Rs":    round(fabric_cost,2),
            "Stitching_Cost_Rs": stitching_cost,
            "Machine_Cost_Rs":   machine_cost,
            "Other_Cost_Rs":     other_cost,
            "Total_Cost_Rs":     round(total_cost,2),
            "Selling_Price_Rs":  selling_price,
            "Total_Revenue_Rs":  round(selling_price*quantity,2),
            "Total_Profit_Rs":   round(profit*quantity,2),
            "Profit_Margin_Pct": profit_margin,
            "Platform":          "Meesho",
            "Returned":          returned,
            "Customer_Rating":   rating,
        })
        order_id += 1

sales_df = pd.DataFrame(sales_rows)
sales_df.to_csv("data/sales_data.csv", index=False)
print(f"  Sales data: {len(sales_df):,} orders saved")

# =============================================================================
# 2. INVENTORY DATA
# =============================================================================
print("Generating inventory data...")

inv_rows = []
for design in DESIGNS:
    for fabric in FABRIC_TYPES:
        sold = sales_df[(sales_df["Design"]==design) & (sales_df["Fabric_Type"]==fabric)]["Quantity_Sold"].sum()
        produced    = int(sold * np.random.uniform(1.05, 1.20))
        in_stock    = produced - int(sold)
        reorder_pt  = int(produced * 0.15)
        status      = "Low Stock" if in_stock < reorder_pt else ("Overstock" if in_stock > produced*0.4 else "OK")
        inv_rows.append({
            "Design":        design,
            "Fabric_Type":   fabric,
            "Total_Produced":produced,
            "Total_Sold":    int(sold),
            "In_Stock":      max(0, in_stock),
            "Reorder_Point": reorder_pt,
            "Stock_Status":  status,
            "Cost_Per_Unit": round(FABRIC_COST[fabric]*3.2 + 200, 2),
            "Inventory_Value_Rs": round(max(0,in_stock) * (FABRIC_COST[fabric]*3.2+200), 2),
        })

inv_df = pd.DataFrame(inv_rows)
inv_df.to_csv("data/inventory.csv", index=False)
print(f"  Inventory data: {len(inv_df)} SKUs saved")

# =============================================================================
# 3. COMPETITOR PRICING
# =============================================================================
print("Generating competitor pricing data...")

comp_rows = []
for design in DESIGNS:
    our_price = sales_df[sales_df["Design"]==design]["Selling_Price_Rs"].mean()
    for comp in COMPETITORS:
        factor = np.random.uniform(0.85, 1.20)
        comp_rows.append({
            "Design":          design,
            "Competitor":      comp,
            "Their_Price_Rs":  round(our_price * factor, 2),
            "Our_Price_Rs":    round(our_price, 2),
            "Price_Diff_Rs":   round(our_price - our_price*factor, 2),
            "Price_Diff_Pct":  round((1 - factor)*100, 1),
            "We_Are":          "Cheaper" if factor > 1 else "More Expensive",
        })

comp_df = pd.DataFrame(comp_rows)
comp_df.to_csv("data/competitor_pricing.csv", index=False)
print(f"  Competitor data: {len(comp_df)} records saved")

# =============================================================================
# 4. FESTIVAL CALENDAR IMPACT
# =============================================================================
print("Generating festival calendar data...")

fest_rows = []
for month in MONTHS:
    season = MONTH_SEASON[month.month]
    month_sales = sales_df[sales_df["Date"].dt.to_period("M") == month.to_period("M")]
    active_fest = "None"
    boost = 1.0
    for fest, info in FESTIVALS.items():
        if month.month in info["months"]:
            active_fest = fest
            boost = info["boost"]
            break
    fest_rows.append({
        "Month":          month.strftime("%b %Y"),
        "Date":           month,
        "Season":         season,
        "Festival":       active_fest,
        "Festival_Boost": boost,
        "Total_Orders":   len(month_sales),
        "Total_Revenue":  round(month_sales["Total_Revenue_Rs"].sum(), 2),
        "Total_Profit":   round(month_sales["Total_Profit_Rs"].sum(), 2),
        "Avg_Rating":     round(month_sales["Customer_Rating"].mean(), 2),
    })

fest_df = pd.DataFrame(fest_rows)
fest_df.to_csv("data/festival_calendar.csv", index=False)
print(f"  Festival calendar: {len(fest_df)} months saved")

# =============================================================================
# 5. FABRIC PURCHASES
# =============================================================================
print("Generating fabric purchase data...")

fabric_rows = []
for month in MONTHS:
    for fabric in FABRIC_TYPES:
        metres = np.random.randint(50,300)
        cost_pm = FABRIC_COST[fabric] * np.random.uniform(0.9,1.1)
        fabric_rows.append({
            "Month":             month.strftime("%B %Y"),
            "Date":              month,
            "Fabric_Type":       fabric,
            "Metres_Bought":     metres,
            "Cost_Per_Metre_Rs": round(cost_pm,2),
            "Total_Cost_Rs":     round(metres*cost_pm,2),
            "Supplier":          np.random.choice(["Surat Market","Ahmedabad Supplier",
                                                    "Mumbai Wholesale","Local Weaver"]),
        })

fab_df = pd.DataFrame(fabric_rows)
fab_df.to_csv("data/fabric_purchases.csv", index=False)
print(f"  Fabric purchases: {len(fab_df)} records saved")
# =============================================================================
# 6. MONTHLY SUMMARY (Fix for analysis.py error)
# =============================================================================
print("Generating monthly summary data...")
monthly_summary = sales_df.groupby(['Year', 'Month', 'Season']).agg(
    Total_Revenue_Rs=('Total_Revenue_Rs', 'sum'),
    Total_Profit_Rs=('Total_Profit_Rs', 'sum'),
    Total_Orders=('Order_ID', 'count')
).reset_index()

monthly_summary.to_csv("data/monthly_summary.csv", index=False)
print("  Monthly summary: Saved to data/monthly_summary.csv")
print(f"""
All data files saved to /data/ folder:
  sales_data.csv           — {len(sales_df):,} orders
  inventory.csv            — {len(inv_df)} SKUs
  competitor_pricing.csv   — {len(comp_df)} records
  festival_calendar.csv    — {len(fest_df)} months
  fabric_purchases.csv     — {len(fab_df)} records
  data/monthly_summary.csv — {len(monthly_summary)} orders


Next: python analysis.py
""")
