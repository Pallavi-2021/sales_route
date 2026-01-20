import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import st_folium
from sklearn.cluster import KMeans

st.title("Geographic Sales & Execution Clustering")

st.markdown("""
This view converts raw store-level location data into **actionable geographic clusters**.
Clusters group nearby stores with similar sales intensity and execution behavior, enabling
region-level planning instead of store-by-store noise.
""")

df = st.session_state.get("df")
if df is None:
    st.stop()

# -------------------------------
# Use STORE coordinates (stable)
# -------------------------------
lat_col = "StoreLatitude"
lon_col = "StoreLongitude"

geo_df = df.dropna(subset=[lat_col, lon_col]).copy()

# -------------------------------
# Aggregate sales proxy (random SKU total already exists)
# -------------------------------
sku_cols = ["Gillette", "Venus", "OldSpice"]
geo_df["Total_Sales"] = geo_df[sku_cols].sum(axis=1)

# -------------------------------
# KMeans clustering
# -------------------------------
k = st.slider("Number of geographic clusters", 3, 8, 5)

X = geo_df[[lat_col, lon_col, "Total_Sales"]]
kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
geo_df["Cluster"] = kmeans.fit_predict(X)

# -------------------------------
# Cluster summary
# -------------------------------
cluster_summary = (
    geo_df.groupby("Cluster")
    .agg(
        Stores=("StoreID", "nunique"),
        Total_Sales=("Total_Sales", "sum"),
        Avg_Sales=("Total_Sales", "mean")
    )
    .reset_index()
)

st.subheader("Cluster Summary")
st.dataframe(cluster_summary)

# -------------------------------
# Map
# -------------------------------
m = folium.Map(
    location=[geo_df[lat_col].mean(), geo_df[lon_col].mean()],
    zoom_start=7,
    tiles="CartoDB positron"
)

colors = ["blue", "green", "orange", "red", "purple", "cadetblue"]

for _, row in geo_df.iterrows():
    folium.CircleMarker(
        location=[row[lat_col], row[lon_col]],
        radius=4,
        color=colors[row["Cluster"] % len(colors)],
        fill=True,
        fill_opacity=0.6,
        popup=f"""
        Store: {row['StoreName']}<br>
        Cluster: {row['Cluster']}<br>
        Sales: {int(row['Total_Sales'])}
        """
    ).add_to(m)

st.subheader("Geographic Cluster Map")
st_folium(m, width=1100, height=600)



