# app.py
import streamlit as st
import pandas as pd
from sqlalchemy import text
from scripts.db_utils import engine
from datetime import datetime
import joblib
from pathlib import Path

MODEL_PATH = Path("models/violation_model.joblib")

st.set_page_config(page_title="SecureCheck", layout="wide")
st.title("🚔 SecureCheck: Police Post Logs")

# ---- Sidebar navigation ----
page = st.sidebar.selectbox("Go to", ["Add New Log", "Advanced Insights", "View Logs"])

# ---- Add New Log ----
if page == "Add New Log":
    st.header("➕ Add New Police Log & Predict Outcome/Violation")
    with st.form("log_form"):
        stop_date = st.date_input("Stop Date", value=datetime.today())
        stop_time = st.time_input("Stop Time", value=datetime.now().time())
        country_name = st.text_input("Country Name", value="Unknown")
        driver_gender = st.selectbox("Driver Gender", ["male","female","unknown"])
        driver_age = st.number_input("Driver Age", min_value=16, max_value=100, value=30)
        driver_race = st.text_input("Driver Race", value="Unknown")
        search_conducted = st.checkbox("Search Conducted?")
        search_type = st.text_input("Search Type (if any)", value="")
        drugs_related_stop = st.checkbox("Drug-related stop?")
        stop_duration = st.selectbox("Stop Duration", ["0-5 Min","6-15 Min","16-30 Min","30+ Min"])
        vehicle_number = st.text_input("Vehicle Number", value="")
        submitted = st.form_submit_button("Add Log & Predict")

    if submitted:
        stop_dt = datetime.combine(stop_date, stop_time)
        insert_sql = text("""
        INSERT INTO traffic_stops
        (stop_datetime,country_name,driver_gender,driver_age,driver_race,violation,search_conducted,search_type,stop_outcome,is_arrested,stop_duration,drugs_related_stop,vehicle_number)
        VALUES (:stop_datetime,:country_name,:driver_gender,:driver_age,:driver_race,:violation,:search_conducted,:search_type,:stop_outcome,:is_arrested,:stop_duration,:drugs_related_stop,:vehicle_number)
        """)
        # if you have a model to predict violation/outcome, substitute here; for now store as unknown
        params = {
            "stop_datetime": stop_dt,
            "country_name": country_name,
            "driver_gender": driver_gender,
            "driver_age": driver_age,
            "driver_race": driver_race,
            "violation": "unknown",
            "search_conducted": bool(search_conducted),
            "search_type": search_type,
            "stop_outcome": "unknown",
            "is_arrested": False,
            "stop_duration": stop_duration,
            "drugs_related_stop": bool(drugs_related_stop),
            "vehicle_number": vehicle_number
        }
        with engine.begin() as conn:
            conn.execute(insert_sql, params)
        st.success("✅ Log added to database")

        # Optional: model prediction if model exists
        if MODEL_PATH.exists():
            model = joblib.load(MODEL_PATH)
            # Prepare sample vector - depends on how model was trained
            row = pd.DataFrame([{
                "driver_age": driver_age,
                "driver_gender": driver_gender,
                "driver_race": driver_race,
                "stop_duration": stop_duration,
                "search_conducted": int(search_conducted),
                "drugs_related_stop": int(drugs_related_stop)
            }])
            pred = model.predict(row)[0]
            st.info(f"🔮 Predicted violation/outcome: {pred}")

# ---- View Logs ----
elif page == "View Logs":
    st.header("📋 Recent Logs")
    query = "SELECT * FROM traffic_stops ORDER BY stop_datetime DESC LIMIT 200"
    df = pd.read_sql(query, engine)
    st.dataframe(df)

# ---- Advanced Insights ----
elif page == "Advanced Insights":
    st.header("📊 Advanced Insights")
    query_options = {
        "Top 5 Search Types": """SELECT COALESCE(search_type,'None') as search_type, COUNT(*) as count FROM traffic_stops GROUP BY search_type ORDER BY count DESC LIMIT 5""",
        "Stops by Hour": """SELECT STRFTIME('%H', stop_datetime) as hour, COUNT(*) as cnt FROM traffic_stops GROUP BY hour ORDER BY cnt DESC""",
        "Arrest Rate by Age Group": """
            SELECT
              CASE WHEN driver_age < 25 THEN '<25'
                   WHEN driver_age BETWEEN 25 AND 40 THEN '25-40'
                   ELSE '40+' END AS age_group,
              ROUND(100.0 * SUM(CASE WHEN is_arrested THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate
            FROM traffic_stops
            GROUP BY age_group
        """
    }
    choice = st.selectbox("Select a Query to Run", list(query_options.keys()))
    if st.button("Run Query"):
        sql = query_options[choice]
        df = pd.read_sql(sql, engine)
        st.dataframe(df)
        # Simple chart for first numeric column if found
        try:
            if df.shape[1] >= 2:
                st.bar_chart(df.set_index(df.columns[0]))
        except Exception as e:
            st.write("Chart error:", e)
