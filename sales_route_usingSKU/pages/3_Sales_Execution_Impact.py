import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------------------------
# Page Title & Context
# -------------------------------------------------
st.title("Sales Execution Impact")

st.markdown("""
This page evaluates **how efficiently field execution converts effort into sales value**.
Rather than repeating success/failure counts, it focuses on **execution quality, ROI, and leverage** —  
answering *where coaching, expansion, or rationalization will have the biggest impact*.
""")

df = st.session_state.get("df")
if df is None or df.empty:
    st.warning("No data available. Please upload and preprocess the dataset.")
    st.stop()

sku_cols = ["Gillette", "Venus", "OldSpice"]
# -------------------------------------------------
# STANDARDIZE SUCCESS FLAG
# -------------------------------------------------
df["VisitCode"] = df["VisitStatus"].str.strip().str[0].str.upper()
df["IsSuccess"] = df["VisitCode"].map({
    "S": 1,
    "E": 1,
    "N": 0,
    "X": 0
}).fillna(0).astype(int)

# -------------------------------------------------
# Ensure Cluster exists; fallback to DistributorCode
# -------------------------------------------------
if "Cluster" not in df.columns:
    st.warning("Cluster column not found. Using DistributorCode as cluster fallback.")
    df["Cluster"] = df["DistributorCode"].astype(str)

# -------------------------------------------------
# Pre-calculations
# -------------------------------------------------
df["Total_Sales"] = df[sku_cols].sum(axis=1)

# =================================================
# 1️⃣ EXECUTION EFFICIENCY MATRIX
# =================================================
execution_eff = (
    df.groupby("Cluster")
    .agg(
        AvgSalesPerVisit=("Total_Sales", "mean"),
        SuccessRate=("IsSuccess", "mean"),
        VisitCount=("StoreID", "count")
    )
)

st.subheader("Execution Efficiency Matrix")

fig, ax = plt.subplots(figsize=(8, 6))

ax.scatter(
    execution_eff["SuccessRate"],
    execution_eff["AvgSalesPerVisit"],
    s=execution_eff["VisitCount"] * 5,
    alpha=0.7
)

ax.axhline(execution_eff["AvgSalesPerVisit"].median(), linestyle="--", alpha=0.4)
ax.axvline(execution_eff["SuccessRate"].median(), linestyle="--", alpha=0.4)

ax.set_xlabel("Visit Success Rate")
ax.set_ylabel("Average Sales per Visit")
ax.set_title("Execution Efficiency by Distributor Cluster")

st.pyplot(fig)

st.markdown("""
**How to read this chart**

- **Top-right**: High success & high value → *Execution excellence (expand & replicate)*
- **Top-left**: High value but low success → *Coaching opportunity*
- **Bottom-right**: Good conversion but low value → *SKU / pricing potential*
- **Bottom-left**: Low ROI → *Route consolidation or deprioritization*

**Why this matters:**  
This matrix directly links execution quality to commercial outcomes,
helping leadership decide **where effort truly pays off**.
""")

# =================================================
# 2️⃣ SALES LIFT ATTRIBUTABLE TO SUCCESSFUL CALLS
# =================================================
cluster_sales = (
    df.groupby(["Cluster", "IsSuccess"])[sku_cols]
    .sum()
    .unstack(fill_value=0)
)

# Ensure both success states exist for all SKUs
for status in [0, 1]:
    for sku in sku_cols:
        if (sku, status) not in cluster_sales.columns:
            cluster_sales[(sku, status)] = 0

cluster_sales = cluster_sales.sort_index(axis=1)

sales_lift = (
    cluster_sales.xs(1, level=1, axis=1) -
    cluster_sales.xs(0, level=1, axis=1)
)

st.subheader("Sales Lift Attributable to Successful Calls")
st.bar_chart(sales_lift)

st.markdown("""
**What this shows**

- Incremental sales gained when visits succeed vs fail
- Higher bars = **greater execution leverage**
- SKU-wise lift highlights where **execution quality matters most**

**Business insight:**  
Clusters with **high lift but low success rates** are the fastest
paths to incremental revenue through **better execution**, not more visits.
""")

# =================================================
# 3️⃣ EXECUTION ROI RANKING
# =================================================
st.subheader("Execution ROI Ranking by Cluster")

roi_df = execution_eff.sort_values(
    ["AvgSalesPerVisit", "SuccessRate"],
    ascending=False
)

st.dataframe(roi_df.reset_index())

st.markdown("""
**How to use this table**

- Top clusters = *high ROI execution zones*
- Middle clusters = *optimize selectively*
- Bottom clusters = *review visit frequency & routing*

**Leadership takeaway:**  
This ranking shifts decision-making from **coverage volume**
to **return on field effort**, enabling smarter resource allocation.
""")

# -------------------------------------------------
# Action tags based on median splits
# -------------------------------------------------
def action_tag(row):
    if row["AvgSalesPerVisit"] > execution_eff["AvgSalesPerVisit"].median() and row["SuccessRate"] < execution_eff["SuccessRate"].median():
        return "Coach"
    elif row["AvgSalesPerVisit"] > execution_eff["AvgSalesPerVisit"].median():
        return "Expand"
    else:
        return "Maintain"

execution_eff["Action"] = execution_eff.apply(action_tag, axis=1)

# -------------------------------------------------
# What-if slider for incremental sales
# -------------------------------------------------
improve = st.slider("What if success improves by (%)", 0, 20, 5)

uplift_estimate = sales_lift.sum().sum() * (improve / 100)

st.metric(
    "Estimated Incremental Sales Opportunity",
    f"{uplift_estimate:,.0f}"
)

# -------------------------------------------------
# Final Page Summary
# -------------------------------------------------
st.markdown("""
---
### Overall Business Takeaway

- Execution quality drives **sales efficiency**, not visit count
- Improving success in the *right clusters* delivers outsized returns
- This view enables **coaching, expansion, and rationalization** decisions
from a single, integrated lens
""")
