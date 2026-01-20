import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# =====================================================
# Page Title & Context
# =====================================================
st.title(" Geographic Cross-Sell Opportunities")

st.markdown("""
This page identifies **stores that underperform on a selected SKU despite being
located in high-performing areas**.  
These stores represent **high-confidence cross-sell opportunities**, where demand
is already proven nearby and underperformance is likely execution-driven.
""")

# =====================================================
# Load data
# =====================================================
df = st.session_state.get("df")
if df is None:
    st.stop()

# =====================================================
# SKU selection
# =====================================================
sku = st.selectbox(
    "Select SKU for Cross-Sell Analysis",
    ["Gillette", "Venus", "OldSpice"]
)

other_skus = [c for c in ["Gillette", "Venus", "OldSpice"] if c != sku]

# =====================================================
# Area definition (Distributor as geography proxy)
# =====================================================
area_avg = (
    df.groupby("DistributorCode")[sku]
    .mean()
    .rename("Area_Avg")
)

store_perf = (
    df.groupby(
        ["DistributorCode", "StoreID", "StoreName",
         "StoreLatitude", "StoreLongitude"]
    )[[sku] + other_skus]
    .mean()
    .reset_index()
)

store_perf = store_perf.merge(
    area_avg,
    on="DistributorCode",
    how="left"
)

# =====================================================
# Performance classification
# =====================================================
conditions = [
    store_perf[sku] >= 1.2 * store_perf["Area_Avg"],
    store_perf[sku] < 0.5 * store_perf["Area_Avg"]
]

choices = [
    "SKU Dominates in Store",
    "High Cross-Sell Opportunity"
]

store_perf["Performance_Flag"] = np.select(
    conditions,
    choices,
    default="Average / In-Line"
)

# =====================================================
# Explicit color mapping
# =====================================================
color_map = {
    "SKU Dominates in Store": "#2ca02c",          # Green
    "High Cross-Sell Opportunity": "#ff7f0e",     # Orange
    "Average / In-Line": "#1f77b4"                # Blue
}

# =====================================================
# Geographic visualization
# =====================================================
fig = px.scatter_mapbox(
    store_perf,
    lat="StoreLatitude",
    lon="StoreLongitude",
    color="Performance_Flag",
    size=sku,
    zoom=4,
    mapbox_style="carto-positron",
    hover_name="StoreName",
    hover_data={
        "DistributorCode": True,
        sku: ":.1f",
        "Area_Avg": ":.1f",
        "StoreLatitude": False,
        "StoreLongitude": False
    },
    color_discrete_map=color_map,
    title=f"Geographic Cross-Sell Opportunity — {sku.replace('_Sales','')}",
    labels={
        sku: "Store Sales",
        "Area_Avg": "Area Average Sales"
    }
)

st.plotly_chart(fig, use_container_width=True)

# =====================================================
# WHAT DOES CROSS-SELL MEAN — CLIENT CLARITY BLOCK
# =====================================================
st.markdown("""
### What does “cross-sell” mean here?

This analysis does **not** compare different SKUs within the same store basket.

Instead, it identifies **stores that underperform on the selected SKU despite being
surrounded by strong sellers of that same SKU**.

For example:
- If most stores in an area sell **Gillette** strongly
- But a few nearby stores sell very little Gillette 
➡️ Those stores are **high-confidence cross-sell targets for Gillette**

This indicates **execution gaps** (visibility, assortment, focus),
**not weak customer demand**.
""")

# =====================================================
# How to read the map
# =====================================================
st.markdown("""
### How to read this map

- 🟢 **Green — SKU Dominates in Store**  
  This store sells the selected SKU **better than nearby stores**.

- 🟠 **Orange — High Cross-Sell Opportunity**  
  This store sells the selected SKU **far below area potential**.  
  Priority targets for focused cross-selling actions.

- 🔵 **Blue — Average / In-Line**  
  Store performance broadly matches local market potential.
""")

# =====================================================
# OPTIONAL ADVANCED UPGRADE — SKU-to-SKU CROSS-SELL
# =====================================================
st.subheader(" Advanced View: What Can This SKU Cross-Sell With?")

st.markdown("""
This view identifies stores where **other SKUs perform strongly**,
but the selected SKU underperforms — indicating **assortment or focus gaps**.

Example:  
If **Venus & OldSpice sell well**, but **Gillette is weak**,  
then Gillette is a strong **add-on opportunity** in those stores.
""")

store_perf["Other_SKU_Strength"] = store_perf[other_skus].mean(axis=1)

fig2 = px.scatter(
    store_perf,
    x="Other_SKU_Strength",
    y=sku,
    color="Performance_Flag",
    size=sku,
    color_discrete_map=color_map,
    hover_name="StoreName",
    labels={
        "Other_SKU_Strength": "Average Sales of Other SKUs",
        sku: f"{sku.replace('_Sales','')} Sales"
    },
    title=f"{sku.replace('_Sales','')} Cross-Sell vs Other SKU Strength"
)

fig2.add_shape(
    type="line",
    x0=store_perf["Other_SKU_Strength"].min(),
    y0=store_perf["Other_SKU_Strength"].min(),
    x1=store_perf["Other_SKU_Strength"].max(),
    y1=store_perf["Other_SKU_Strength"].max(),
    line=dict(dash="dash", color="gray")
)

st.plotly_chart(fig2, use_container_width=True)

# =====================================================
# Business takeaway
# =====================================================
st.info("""
**Business takeaway:**  
This page highlights **where demand already exists but execution is missing**.
By focusing cross-sell efforts on these stores, teams can unlock
incremental sales with **minimal risk and high confidence**.
""")
