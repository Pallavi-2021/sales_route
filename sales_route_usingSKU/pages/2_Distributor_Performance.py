import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.title("Distributor Performance & SKU Impact Analysis")

st.markdown("""
This page evaluates **how distributors (clusters) perform across SKUs**,  
how execution success translates into sales, and where **incremental uplift**
can be unlocked by improving visit quality.
""")

df = st.session_state.get("df")
if df is None or df.empty:
    st.warning("No data available. Please upload and preprocess the dataset.")
    st.stop()

sku_cols = ["Gillette", "Venus", "OldSpice"]

# -------------------------------------------------
# Standardize success flag
# -------------------------------------------------
df["VisitCode"] = df["VisitStatus"].astype(str).str.strip().str[0].str.upper()
df["IsSuccess"] = df["VisitCode"].map({
    "S": 1, "E": 1, "N": 0, "X": 0
}).fillna(0).astype(int)

# -------------------------------------------------
# Ensure Cluster
# -------------------------------------------------
if "Cluster" not in df.columns:
    st.warning("Cluster column not found. Using DistributorCode as cluster fallback.")
    df["Cluster"] = df["DistributorCode"].astype(str)

# =========================================================
# 1️⃣ Heatmap (UNCHANGED)
# =========================================================
st.subheader("1️⃣ Heatmap Analysis of SKU Performance by Distributor Clusters")

heatmap_df = df.groupby("Cluster")[sku_cols].sum()

fig, ax = plt.subplots(figsize=(10,6))
sns.heatmap(heatmap_df, annot=True, fmt=".0f", cmap="YlGnBu", ax=ax)
st.pyplot(fig)

# =========================================================
# 2️⃣ Comparative Distributor Performance (UNCHANGED)
# =========================================================
st.subheader("2️⃣ Comparative Distributor Performance — Total SKU Sales")

product_2 = st.selectbox("Select Product (Graph 2)", ["All"] + sku_cols, key="g2")

cols_2 = sku_cols if product_2 == "All" else [product_2]
bar_df = df.groupby("Cluster")[cols_2].sum()

fig2, ax2 = plt.subplots(figsize=(12,6))
bar_df.plot(kind="bar", ax=ax2)
st.pyplot(fig2)

st.download_button(
    "📥 Export Graph 2 Data",
    bar_df.reset_index().to_csv(index=False),
    file_name=f"graph2_total_sales_{product_2}.csv",
    mime="text/csv"
)

# =========================================================
# 3️⃣ Success vs Failure — FIXED (MULTI-SKU FOR ALL)
# =========================================================
st.subheader("3️⃣ Distributor-Level Impact of Successful vs Unsuccessful Sales")

product_3 = st.selectbox("Select Product (Graph 3)", ["All"] + sku_cols, key="g3")

if product_3 == "All":
    success_df = (
        df[df["IsSuccess"] == 1]
        .groupby("Cluster")[sku_cols]
        .sum()
    )
    fail_df = (
        df[df["IsSuccess"] == 0]
        .groupby("Cluster")[sku_cols]
        .sum()
    )

    fig3, axes = plt.subplots(1, 2, figsize=(16,6))
    success_df.plot(kind="bar", ax=axes[0], title="Successful Calls — SKU Sales")
    fail_df.plot(kind="bar", ax=axes[1], title="Unsuccessful Calls — SKU Sales")
    st.pyplot(fig3)

    export_3 = success_df.add_suffix("_Success").join(
        fail_df.add_suffix("_Fail")
    ).reset_index()

else:
    cluster_success = (
        df.groupby(["Cluster", "IsSuccess"])[product_3]
          .sum()
          .unstack(fill_value=0)
    )

    fig3, axes = plt.subplots(1, 2, figsize=(16,6))
    cluster_success[1].plot(kind="bar", ax=axes[0], title="Successful Calls")
    cluster_success[0].plot(kind="bar", ax=axes[1], title="Unsuccessful Calls")
    st.pyplot(fig3)

    export_3 = cluster_success.reset_index()

st.download_button(
    "📥 Export Graph 3 Data",
    export_3.to_csv(index=False),
    file_name=f"graph3_success_vs_fail_{product_3}.csv",
    mime="text/csv"
)

# =========================================================
# 4️⃣ Sales Lift — FIXED (MULTI-SKU FOR ALL)
# =========================================================
st.subheader("4️⃣ Sales Lift Attributable to Successful Calls by Distributor")

product_4 = st.selectbox("Select Product (Graph 4)", ["All"] + sku_cols, key="g4")

if product_4 == "All":
    success_sales = (
        df[df["IsSuccess"] == 1]
        .groupby("Cluster")[sku_cols]
        .sum()
    )
    fail_sales = (
        df[df["IsSuccess"] == 0]
        .groupby("Cluster")[sku_cols]
        .sum()
    )

    sales_lift = success_sales - fail_sales

    fig4, ax4 = plt.subplots(figsize=(14,6))
    sales_lift.plot(kind="bar", ax=ax4)
    ax4.set_title("Sales Lift from Successful Calls — SKU-wise")
    st.pyplot(fig4)

    export_4 = sales_lift.reset_index()

else:
    lift_df = (
        df.groupby(["Cluster", "IsSuccess"])[product_4]
          .sum()
          .unstack(fill_value=0)
    )
    lift_df["Sales_Lift"] = lift_df[1] - lift_df[0]

    fig4, ax4 = plt.subplots(figsize=(14,6))
    lift_df["Sales_Lift"].plot(kind="bar", ax=ax4)
    st.pyplot(fig4)

    export_4 = lift_df.reset_index()

st.download_button(
    "📥 Export Graph 4 Data",
    export_4.to_csv(index=False),
    file_name=f"graph4_sales_lift_{product_4}.csv",
    mime="text/csv"
)

# =========================================================
# Executive takeaway (UNCHANGED)
# =========================================================
st.success("""
### Executive Takeaway

• SKU performance varies materially by distributor cluster  
• Successful visits are the **primary driver of incremental revenue**  
• Sales losses from unsuccessful visits are relatively small but consistent  
• Prioritizing execution quality in **high-lift distributors** delivers the
highest ROI without increasing field resources
""")

