# preprocess_data.py
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/traffic_stops.csv")

def preprocess_data(file_path=DATA_PATH):
    df = pd.read_csv(file_path)

    # 1. Drop empty columns
    df = df.dropna(axis=1, how="all")

    # 2. Basic fillna strategy
    df = df.fillna({
        "driver_gender": "unknown",
        "driver_race": "unknown",
        "violation": "unknown",
        "stop_outcome": "unknown",
        "stop_duration": "unknown",
        "vehicle_number": "unknown"
    })

    # 3. Create stop_datetime if columns exist
    if "stop_date" in df.columns and "stop_time" in df.columns:
        df["stop_datetime"] = pd.to_datetime(df["stop_date"].astype(str) + " " + df["stop_time"].astype(str), errors="coerce")
    # If only one timestamp column exists try parse it
    if "stop_datetime" in df.columns:
        df["stop_datetime"] = pd.to_datetime(df["stop_datetime"], errors="coerce")

    # 4. Ensure booleans
    for col in ["is_arrested", "drugs_related_stop", "search_conducted"]:
        if col in df.columns:
            df[col] = df[col].astype(bool)

    # 5. Ensure integer age
    if "driver_age" in df.columns:
        df["driver_age"] = pd.to_numeric(df["driver_age"], errors="coerce").astype('Int64')

    return df

if __name__ == "__main__":
    df = preprocess_data()
    print(df.head())
    print("Rows:", len(df))
