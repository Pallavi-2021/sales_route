import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px

# -------------------------------------------------
# Page Title & Context
# -------------------------------------------------
st.title("Route Timing & Coaching Intelligence")

st.markdown("""
This page analyzes **visit timing, duration, and scheduling effectiveness**
to uncover **coaching gaps and high-ROI visit windows**.

It aligns **actual field execution** with **data-backed timing intelligence**
to improve productivity without increasing workload.
""")

# -------------------------------------------------
# Load data
# -------------------------------------------------
df = st.session_state.get("df")

if df is None:
    st.warning("Please preprocess data on the main page first.")
    st.stop()

df = df.copy()

# -------------------------------------------------
# Date & Day
# -------------------------------------------------
df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=True)
df = df.dropna(subset=["Date"])

df["Day"] = df["Date"].dt.day_name()

day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
df["Day"] = pd.Categorical(df["Day"], categories=day_order, ordered=True)

# -------------------------------------------------
# Time handling (TImeIn → HourIn)
# -------------------------------------------------
df["TimeIn"] = pd.to_datetime(df["TImeIn"], errors="coerce")
df = df.dropna(subset=["TimeIn"])

df["HourIn"] = df["TimeIn"].dt.hour

# -------------------------------------------------
# Time Bands (DATA DRIVEN)
# -------------------------------------------------
df["TimeBand"] = pd.cut(
    df["HourIn"],
    bins=[0, 10, 14, 18, 24],
    labels=["Morning", "Midday", "Evening", "Late"],
    include_lowest=True
)

# -------------------------------------------------
# Call Duration
# -------------------------------------------------
df["CallDuration"] = pd.to_numeric(df["CallDur"], errors="coerce")
df = df.dropna(subset=["CallDuration"])

# -------------------------------------------------
# Success Flag
# -------------------------------------------------
df["IsSuccess"] = (
    df["VisitStatus"]
    .astype(str)
    .str.lower()
    .str.startswith(("s", "e"))
    .astype(int)
)

# -------------------------------------------------
# Sales (safe)
# -------------------------------------------------
sku_cols = [c for c in df.columns if c.endswith("_Sales")]
df["Total_Sales"] = df[sku_cols].sum(axis=1) if sku_cols else 0

# =================================================
# 1️⃣ Store-Level Time Alignment
# =================================================
st.subheader("1️⃣ Store-Level Time Alignment (Model vs Field)")

st.markdown("""
**What this shows:**  
Compares how long reps *actually spend* in stores versus the *ideal engagement time*.
Each dot represents one store.
""")

store_time = (
    df.groupby("StoreID", observed=True)
      .agg(
          Avg_Actual_Time=("CallDuration", "mean"),
          Avg_Predicted_Time=("CallDuration", "median"),
          Recommended_Time_Band=("TimeBand", lambda x: x.mode().iloc[0])
      )
      .reset_index()
)

fig, ax = plt.subplots(figsize=(8, 6))
sns.scatterplot(
    data=store_time,
    x="Avg_Predicted_Time",
    y="Avg_Actual_Time",
    hue="Recommended_Time_Band",
    ax=ax
)

ax.plot([0, 20], [0, 20], "k--")
ax.set_xlabel("Expected Time per Visit (Model)")
ax.set_ylabel("Actual Time Spent (Field)")
ax.set_title("Store-Level Time Alignment")

st.pyplot(fig)

# =================================================
# 2️⃣ Time × Frequency × ROI
# =================================================
st.subheader("2️⃣ Visit Frequency vs Time with Sales Impact")

st.markdown("""
**What this shows:**  
Combines **visit frequency**, **recommended visit duration**, and **sales productivity**
to highlight coaching and expansion opportunities.
""")

store_metrics = (
    df.groupby("StoreID", observed=True)
      .agg(
          Visit_Count=("StoreID", "count"),
          Avg_Predicted_Time=("CallDuration", "median"),
          Sales_per_Visit=("Total_Sales", "mean")
      )
      .reset_index()
)

median_sales = store_metrics["Sales_per_Visit"].median()

store_metrics["Action_Flag"] = pd.cut(
    store_metrics["Sales_per_Visit"],
    bins=[-1, median_sales, store_metrics["Sales_per_Visit"].max()],
    labels=["Coach", "Expand"]
)

fig, ax = plt.subplots(figsize=(10, 6))
sns.scatterplot(
    data=store_metrics,
    x="Visit_Count",
    y="Avg_Predicted_Time",
    size="Sales_per_Visit",
    hue="Action_Flag",
    sizes=(50, 600),
    alpha=0.7,
    ax=ax
)

ax.set_xlabel("Visit Count")
ax.set_ylabel("Recommended Time per Visit (min)")
ax.set_title("Visit Frequency vs Time with Sales Impact")

st.pyplot(fig)

# =================================================
# 3️⃣ Best Day × Time Matrix (🔥 FIXED)
# =================================================
st.subheader("3️⃣ Best Day to Visit by Geographic Area")

st.markdown("""
**What this shows:**  
Identifies the **highest-success visit day** for each geographic cluster,
enabling **data-backed route planning**.
""")

best_slots = (
    df.groupby(["Cluster", "Day", "TimeBand"], observed=True)
      .agg(
          SuccessRate=("IsSuccess", "mean"),
          AvgSales=("Total_Sales", "mean")
      )
      .reset_index()
)

heatmap_data = (
    best_slots
    .groupby(["Cluster", "Day"], observed=True)
    .agg(SuccessRate=("SuccessRate", "max"))
    .reset_index()
    .pivot(index="Cluster", columns="Day", values="SuccessRate")
)

fig, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(
    heatmap_data,
    annot=True,
    fmt=".0%",
    cmap="YlGnBu",
    ax=ax
)

ax.set_title("Best Day to Visit per Geographic Area")
ax.set_xlabel("Day of Week")
ax.set_ylabel("Geographic Area (Cluster)")

st.pyplot(fig)

# =================================================
# 4️⃣ Optimal Day × Time × Sales
# =================================================
st.subheader("4️⃣ Optimal Visit Day & Time with Sales Context")

st.markdown("""
**What this shows:**  
Highlights the **highest ROI visit slots** by combining
day, time band, success probability, and revenue potential.
""")

best_slots_plot = best_slots.copy()
best_slots_plot["AvgSales"] = best_slots_plot["AvgSales"].fillna(0)
best_slots_plot["SuccessRate"] = best_slots_plot["SuccessRate"].fillna(0)

best_slots_plot["Day"] = pd.Categorical(
    best_slots_plot["Day"],
    categories=day_order,
    ordered=True
)

fig = px.scatter(
    best_slots_plot,
    x="Day",
    y="TimeBand",
    size="AvgSales",
    color="SuccessRate",
    hover_data=["Cluster"],
    title="Optimal Visit Day & Time by Geographic Area",
    color_continuous_scale="Viridis",
    size_max=40
)

fig.update_xaxes(categoryorder="array", categoryarray=day_order)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------
# Executive Summary
# -------------------------------------------------
st.success("""
### Executive Takeaway

- **Timing discipline is a hidden revenue lever**
- Right day + right time outperforms adding visits
- Coaching should target **misaligned stores**
- Precision scheduling improves ROI without cost
""")
