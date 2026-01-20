import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

st.title("Geo-Based Visit Timing Optimization")

st.markdown("""
This analysis identifies **when** sales representatives should visit stores to
maximize **conversion probability and sales impact**, based on historical
visit outcomes by **day of week** and **time of day**.
""")

df = st.session_state.get("df")
if df is None or df.empty:
    st.warning("No data available. Please upload and preprocess the dataset.")
    st.stop()

# ----------------------------------
# Date & Time Parsing (Robust)
# ----------------------------------
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
df["HourIn"] = pd.to_datetime(df["TImeIn"], errors="coerce").dt.hour
df = df.dropna(subset=["Date", "HourIn"])

df["DayOfWeek"] = df["Date"].dt.day_name()

# ----------------------------------
# Time Bands
# ----------------------------------
def time_band(hour):
    if hour < 11:
        return "Morning"
    elif hour < 15:
        return "Midday"
    else:
        return "Late"

df["TimeBand"] = df["HourIn"].apply(time_band)

# ----------------------------------
# Success Mapping (S/E = success, N/X = fail)
# ----------------------------------
df["VisitCode"] = df["VisitStatus"].str.strip().str[0].str.upper()
df["IsSuccess"] = df["VisitCode"].map({"S":1, "E":1, "N":0, "X":0}).fillna(0).astype(int)

# ----------------------------------
# Total Sales
# ----------------------------------
sku_cols = ["Gillette", "Venus", "OldSpice"]
for col in sku_cols:
    if col not in df.columns:
        df[col] = 0
df["Total_Sales"] = df[sku_cols].sum(axis=1)

# ----------------------------------
# Aggregate Metrics
# ----------------------------------
timing_df = (
    df.groupby(["DayOfWeek", "TimeBand"])
    .agg(
        SuccessRate=("IsSuccess", "mean"),
        AvgSales=("Total_Sales", "mean"),
        VisitCount=("StoreID", "count")
    )
    .reset_index()
)

# Sort weekdays
weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]
timing_df["DayOfWeek"] = pd.Categorical(
    timing_df["DayOfWeek"], categories=weekday_order, ordered=True
)

# ----------------------------------
# 🔥 Heatmap: Success Rate
# ----------------------------------
st.subheader("Order Success Heatmap (Day × Time Band)")

success_pivot = timing_df.pivot(
    index="DayOfWeek", columns="TimeBand", values="SuccessRate"
)

fig, ax = plt.subplots(figsize=(8, 4))
sns.heatmap(
    success_pivot,
    annot=True,
    fmt=".0%",
    cmap="YlGn",
    linewidths=0.5,
    ax=ax
)
ax.set_title("Visit Success Rate by Day & Time")
st.pyplot(fig)

st.markdown("""
**How to read this:**  
Darker cells indicate **higher probability of successful visits**.
This directly informs **optimal scheduling windows** for field teams.
""")

# ----------------------------------
# 💰 Heatmap: Average Sales
# ----------------------------------
st.subheader("Average Sales Value Heatmap (Day × Time Band)")

sales_pivot = timing_df.pivot(
    index="DayOfWeek", columns="TimeBand", values="AvgSales"
)

fig, ax = plt.subplots(figsize=(8, 4))
sns.heatmap(
    sales_pivot,
    annot=True,
    fmt=".0f",
    cmap="OrRd",
    linewidths=0.5,
    ax=ax
)
ax.set_title("Average Sales by Day & Time")
st.pyplot(fig)

st.markdown("""
**Why this matters:**  
Some time slots may be successful but generate **lower value**.
This ensures teams optimize for **both conversion and revenue**.
""")

# ----------------------------------
# 📋 Top Performing Time Slots
# ----------------------------------
st.subheader("Best Performing Visit Slots")

st.dataframe(
    timing_df.sort_values(
        ["SuccessRate", "AvgSales"],
        ascending=False
    ).head(10)
)

st.markdown("""
### Business Takeaway
- **Morning slots** often show consistent performance
- Certain day–time combinations unlock **high success windows**
- Enables **data-backed route scheduling**, not guesswork
""")
