import streamlit as st
import pandas as pd
import numpy as np

# -------------------------------
# Page configuration
# -------------------------------
st.set_page_config(
    page_title="Sales Route Intelligence Dashboard",
    layout="wide"
)

st.title("Sales Route Intelligence & Execution Analytics")

st.markdown("""
### Why this dashboard?
This application brings together **sales performance**, **execution quality**, and **geographic intelligence**
into a **single decision platform**.

It helps leadership understand:
- Where sales are happening
- Why certain routes convert better
- How execution quality drives revenue
- Which geographies need focus
- Where cross-sell opportunities exist
""")

# -------------------------------
# Helper: preprocessing function
# -------------------------------
def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # ---- Standardize column names ----
    df.columns = df.columns.str.strip()

    # ---- Date handling (safe for mixed formats) ----
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce",
            dayfirst=True
        )
        df["DayOfWeek"] = df["Date"].dt.dayofweek

    # ---- Time handling ----
    if "TimeIn" in df.columns:
        df["TimeIn"] = pd.to_datetime(
            df["TimeIn"], errors="coerce"
        )
        df["HourIn"] = df["TimeIn"].dt.hour

    # ---- Call duration ----
    if "CallDur" in df.columns:
        df["CallDuration"] = pd.to_numeric(
            df["CallDur"], errors="coerce"
        )

    # ---- Visit success mapping ----
    if "VisitStatus" in df.columns:
        df["IsSuccess"] = df["VisitStatus"].astype(str).str.lower().isin(
            ["success", "successful", "1", "true"]
        ).astype(int)
    else:
        df["IsSuccess"] = 0

    # ---- Visit counts ----
    df["SR_Visit_Count"] = df.groupby("SRCode")["StoreID"].transform("count")
    df["Store_Visit_Count"] = df.groupby("StoreID")["StoreID"].transform("count")

    # ---- GPS error calculation ----
    if {"VisitLatitude","VisitLongitude","StoreLatitude","StoreLongitude"}.issubset(df.columns):
        df["GPS_Error_km"] = np.sqrt(
            (df["VisitLatitude"] - df["StoreLatitude"])**2 +
            (df["VisitLongitude"] - df["StoreLongitude"])**2
        )
    else:
        df["GPS_Error_km"] = 0

    # ---- Assign distributor cluster (temporary) ----
    if "DistributorCode" in df.columns:
        df["Cluster"] = df["DistributorCode"].astype(str)
    else:
        df["Cluster"] = "Unknown"

    # ---- Generate simulated SKU sales (for demo) ----
    np.random.seed(11)

    def assign_sku_sales(success):
        if success == 1:
            return pd.Series({
                "Gillette": np.random.randint(60, 180),
                "Venus": np.random.randint(100, 250),
                "OldSpice": np.random.randint(50, 160)
            })
        else:
            return pd.Series({
                "Gillette": np.random.randint(0, 15),
                "Venus": np.random.randint(0, 20),
                "OldSpice": np.random.randint(0, 10)
            })

    sku_df = df["IsSuccess"].apply(assign_sku_sales)
    df = pd.concat([df, sku_df], axis=1)

    # ---- Total sales ----
    df["Total_Sales"] = (
        df["Gillette"] +
        df["Venus"] +
        df["OldSpice"]
    )

    return df


# -------------------------------
# File upload
# -------------------------------
uploaded_file = st.file_uploader(
    " Upload Sales Route Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        raw_df = pd.read_csv(uploaded_file)
    else:
        raw_df = pd.read_excel(uploaded_file)

    st.subheader("Raw Data Preview")
    st.dataframe(raw_df.head())

    # -------------------------------
    # Preprocess button
    # -------------------------------
    if st.button(" Run Preprocessing"):
        processed_df = preprocess_data(raw_df)

        st.session_state["df"] = processed_df
        st.session_state["preprocessed"] = True

        st.success("Data preprocessing completed successfully!")

        st.subheader("Processed Data Preview")
        st.dataframe(processed_df.head())

        st.info("""
        You can now navigate using the left menu:
        - Distributor Performance
        - Sales Execution Impact
        - Model Explainability
        - Geo Clustering & Maps
        - Route Timing & Coaching Intelligence
        - Time Optimization
        - Cross-Sell Opportunities
        """)
else:
    st.warning("Please upload a dataset to begin.")

