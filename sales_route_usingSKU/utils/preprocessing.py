import pandas as pd
import numpy as np
from sklearn.cluster import KMeans

np.random.seed(11)

def preprocess_data(uploaded_file):

    # ---------------------------
    # Load
    # ---------------------------
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # ---------------------------
    # Success Flag
    # ---------------------------
    df["IsSuccess"] = df["VisitStatus"].astype(str).str.lower().isin(
        ["success", "completed", "done"]
    ).astype(int)

    # ---------------------------
    # Call Duration
    # ---------------------------
    df["CallDur_Calc"] = df["CallDur"].fillna(0)

    # ---------------------------
    # Time Features
    # ---------------------------
    df["Date"] = pd.to_datetime(
    df["Date"],
    dayfirst=True,
    errors="coerce"
)

    df["DayOfWeek"] = df["Date"].dt.dayofweek
    df["HourIn"] = pd.to_datetime(
    df["TImeIn"],
    errors="coerce",
    format="mixed"
).dt.hour.fillna(12)


    # ---------------------------
    # GPS Error
    # ---------------------------
    df["GPS_Error_km"] = (
        (df["VisitLatitude"] - df["StoreLatitude"])**2 +
        (df["VisitLongitude"] - df["StoreLongitude"])**2
    ) ** 0.5

    # ---------------------------
    # Visit Counts
    # ---------------------------
    df["SR_Visit_Count"] = df.groupby("SRCode")["StoreID"].transform("count")
    df["Store_Visit_Count"] = df.groupby("StoreID")["SRCode"].transform("count")

    # ---------------------------
    # Numeric Encoding
    # ---------------------------
    df["StatusCode_Num"] = df["IsSuccess"]
    df["Distributor_Num"] = df["DistributorCode"].astype("category").cat.codes

    # ---------------------------
    # Synthetic SKU Sales
    # ---------------------------
    def assign_sku_sales(success):
        if success == 1:
            return pd.Series({
                "Gillette": np.random.randint(60,180),
                "Venus": np.random.randint(100,250),
                "OldSpice": np.random.randint(50,160)
            })
        else:
            return pd.Series({
                "Gillette": np.random.randint(0,15),
                "Venus": np.random.randint(0,20),
                "OldSpice": np.random.randint(0,10)
            })

    sku_df = df["IsSuccess"].apply(assign_sku_sales)
    df = pd.concat([df, sku_df], axis=1)

    df["Total_Sales"] = df[
        ["Gillette","Venus","OldSpice"]
    ].sum(axis=1)

    # ---------------------------
    # Geographic Clustering
    # ---------------------------
    coords = df[["VisitLatitude","VisitLongitude"]].dropna()
    if len(coords) > 5:
        kmeans = KMeans(n_clusters=5, random_state=42)
        df.loc[coords.index, "Cluster"] = kmeans.fit_predict(coords)
    else:
        df["Cluster"] = 0

    return df
