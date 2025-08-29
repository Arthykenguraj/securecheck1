# load_data.py
from preprocess_data import preprocess_data
from db_utils import engine
import pandas as pd

def load_to_db(df):
    # Use pandas to_sql; works for sqlite and many DBs via SQLAlchemy
    df_to_store = df[[
        "stop_datetime","country_name","driver_gender","driver_age","driver_race",
        "violation","search_conducted","search_type","stop_outcome","is_arrested",
        "stop_duration","drugs_related_stop","vehicle_number"
    ]].copy()
    # some DBs need explicit dtype mapping for booleans in sqlite -> ints; pandas handles most cases
    df_to_store.to_sql("traffic_stops", engine, if_exists="append", index=False)
    print("✅ Data written to DB")

if __name__ == "__main__":
    df = preprocess_data()
    load_to_db(df)
