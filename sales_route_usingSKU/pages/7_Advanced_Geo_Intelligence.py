import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.title("Advanced Sales, Execution & Geo-Intelligence Dashboard")

st.markdown("""
This integrated dashboard brings together **sales performance, field execution,
and geographic intelligence** into a single view. It helps leadership understand
**what is happening, where it is happening, and how effectively execution
translates into results**.
""")

df = st.session_state.get("df")
if df is None:
    st.stop()

# -------------------------------------
# Column mapping (fixed for your dataset)
# -------------------------------------
lat_col = "StoreLatitude"
lon_col = "StoreLongitude"
sku_cols = ["Gillette", "Venus", "OldSpice"]
df = df.dropna(subset=[lat_col, lon_col]).copy()
df["Total_Sales"] = df[sku_cols].sum(axis=1)

# -------------------------------------
# 1️⃣ Geographic Cluster Map
# -------------------------------------
st.subheader("Geographic Cluster Map")

fig_cluster = px.scatter_mapbox(
    df,
    lat=lat_col,
    lon=lon_col,
    color="Cluster",
    size="Total_Sales",
    zoom=5,
    size_max=18,
    mapbox_style="carto-positron",
    hover_data=["StoreName", "Total_Sales", "Cluster"]
)
st.plotly_chart(fig_cluster, use_container_width=True)

st.markdown("""
**What this shows:**  
Stores grouped into geographic clusters with similar sales behavior.  
**Why it matters:**  
Helps identify structurally similar markets and prioritize cluster-specific strategies.
""")

# -------------------------------------
# 2️⃣ Sales Heat Map
# -------------------------------------
st.subheader(" Sales Heat Map")

fig_heat = px.density_mapbox(
    df,
    lat=lat_col,
    lon=lon_col,
    z="Total_Sales",
    radius=20,
    zoom=5,
    mapbox_style="carto-positron"
)
st.plotly_chart(fig_heat, use_container_width=True)

st.markdown("""
**What this shows:**  
Geographic concentration of total sales.  
**Why it matters:**  
Identifies core revenue corridors and under-served regions.
""")

# -------------------------------------
# 3️⃣ Execution Map
# -------------------------------------
st.subheader("Execution Map (Visit Outcomes)")

df["VisitOutcome"] = df["VisitStatus"].astype(str)

fig_exec = px.scatter_mapbox(
    df,
    lat=lat_col,
    lon=lon_col,
    color="VisitOutcome",
    zoom=5,
    mapbox_style="carto-positron",
    hover_data=["StoreName", "VisitOutcome"]
)
st.plotly_chart(fig_exec, use_container_width=True)

st.markdown("""
**What this shows:**  
Green vs red execution patterns across geography.  
**Why it matters:**  
Quickly highlights pockets of strong and weak execution quality.
""")

# -------------------------------------
# 4️⃣ Sales Opportunity Map
# -------------------------------------
st.subheader("Sales Opportunity Map")

fig_opp = px.scatter_mapbox(
    df,
    lat=lat_col,
    lon=lon_col,
    size="Total_Sales",
    color="Total_Sales",
    zoom=5,
    size_max=22,
    mapbox_style="carto-positron",
    hover_data=["StoreName", "Total_Sales"]
)
st.plotly_chart(fig_opp, use_container_width=True)

st.markdown("""
**What this shows:**  
Store-level sales potential by size and color intensity.  
**Why it matters:**  
Helps prioritize field effort on high-impact locations.
""")
