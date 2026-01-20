import streamlit as st
import pandas as pd

# ==================================================
# Page Title
# ==================================================
st.title("Sales Route Analysis — Overview")

# ==================================================
# Load data
# ==================================================
df = st.session_state.get("df")

if df is None or df.empty:
    st.warning("Please upload and preprocess the dataset to view insights.")
    st.stop()

df = df.copy()  # avoid chained assignment issues

# ==================================================
# STEP 1: Identify Visit Status column SAFELY
# ==================================================
possible_status_cols = [
    "VisitStatus",
    "Visit_Status",
    "StatusCode",
    "Status_Code"
]

status_col = next(
    (c for c in possible_status_cols if c in df.columns),
    None
)

if status_col is None:
    st.error(
        "No visit status column found.\n\n"
        "Expected one of: VisitStatus, Visit_Status, StatusCode, Status_Code"
    )
    st.stop()

# ==================================================
# STEP 2: Create IsSuccess (BULLETPROOF)
# ==================================================
# Convert everything to string and clean
df["__visit_raw__"] = (
    df[status_col]
    .astype(str)
    .str.strip()
    .str.upper()
)

# Extract FIRST LETTER ONLY (handles messy labels)
df["__visit_code__"] = df["__visit_raw__"].str[0]

success_map = {
    "S": 1,  # Successful call (planned)
    "E": 1,  # Extra successful call (unplanned)
    "N": 0,  # Unsuccessful call (planned)
    "X": 0   # Extra unsuccessful call (unplanned)
}

df["IsSuccess"] = (
    df["__visit_code__"]
    .map(success_map)
)

# If mapping failed completely → STOP & EXPLAIN
if df["IsSuccess"].isna().all():
    st.error(
        " Visit success mapping failed.\n\n"
        "None of the visit status values matched expected codes (S, E, N, X).\n"
        "Please check raw VisitStatus values."
    )

    with st.expander("Raw Visit Status Values"):
        st.dataframe(
            df[status_col]
            .value_counts()
            .rename_axis("Raw Value")
            .reset_index(name="Count")
        )

    st.stop()

# Fill remaining unknowns as unsuccessful (safe)
df["IsSuccess"] = df["IsSuccess"].fillna(0).astype(int)

# ==================================================
# STEP 3: SKU columns (safe existence check)
# ==================================================
sku_cols = ["Gillette", "Venus", "OldSpice"]
sku_cols = [c for c in sku_cols if c in df.columns]

if not sku_cols:
    st.error("No SKU sales columns found.")
    st.stop()

# ==================================================
# STEP 4: Executive Metrics (CORRECT)
# ==================================================
total_visits = len(df)
successful_visits = df["IsSuccess"].sum()
success_rate = (successful_visits / total_visits) * 100

total_sales = df[sku_cols].sum().sum()
avg_sales_per_visit = df[sku_cols].sum(axis=1).mean()

# ==================================================
# Executive Snapshot
# ==================================================
st.subheader("Executive Snapshot")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Visits", f"{total_visits:,}")
col2.metric("Visit Success Rate", f"{success_rate:.1f}%")
col3.metric("Total SKU Sales", f"{total_sales:,.0f}")
col4.metric("Avg Sales / Visit", f"{avg_sales_per_visit:,.1f}")

# ==================================================
# Data Coverage & Quality
# ==================================================
with st.expander("Data Coverage & Quality"):
    st.write(
        f"**Store Location Coverage:** "
        f"{(df['StoreLatitude'].notna().mean() * 100):.1f}%"
    )
    st.write(
        f"**Visit Duration Captured:** "
        f"{(df['CallDur'].notna().mean() * 100):.1f}%"
    )
    st.write(
        f"**Distributors Covered:** "
        f"{df['DistributorCode'].nunique():,}"
    )

# ==================================================
# Visit Status Transparency (CLIENT SAFE)
# ==================================================
with st.expander("Visit Success Definition Used"):
    st.markdown("""
**Visit classification logic applied in this analysis**

- **S** → Successful call (planned)  
- **E** → Extra successful call (unplanned)  
- **N** → Unsuccessful call (planned)  
- **X** → Extra unsuccessful call (unplanned)  

Both **S** and **E** are treated as **successful outcomes**.
""")

# ==================================================
# Debug (REMOVE LATER)
# ==================================================
with st.expander(" Debug: Visit Code Distribution"):
    st.dataframe(
        df["__visit_code__"]
        .value_counts()
        .rename_axis("Visit Code")
        .reset_index(name="Count")
    )

# ==================================================
# Narrative
# ==================================================
st.markdown("""
### What this analysis does

Sales Route Analysis evaluates **how field teams move across territories**,  
**execute store visits**, and **convert effort into measurable sales outcomes**.

By combining:
- GPS-based store and visit location data  
- Visit execution quality (success, duration)  
- SKU-level sales performance  

this dashboard identifies:
- High-performing routes and clusters  
- Execution gaps impacting revenue  
- Missed commercial opportunities
""")

st.info("""
**Key idea**

This is not just a coverage or tracking dashboard.

It directly links **execution quality** with **sales impact**, enabling smarter
route planning, better visit prioritization, and higher productivity from the
same field resources.
""")

