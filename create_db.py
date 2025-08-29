# create_db.py
from db_utils import engine
from sqlalchemy import text

schema_sql = """
CREATE TABLE IF NOT EXISTS traffic_stops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stop_datetime TIMESTAMP,
    country_name TEXT,
    driver_gender TEXT,
    driver_age INTEGER,
    driver_race TEXT,
    violation TEXT,
    search_conducted BOOLEAN,
    search_type TEXT,
    stop_outcome TEXT,
    is_arrested BOOLEAN,
    stop_duration TEXT,
    drugs_related_stop BOOLEAN,
    vehicle_number TEXT
);
"""

# For sqlite, AUTOINCREMENT used; SQLAlchemy will accept. For PostgreSQL use SERIAL in SQL
with engine.connect() as conn:
    conn.execute(text(schema_sql))
    # create a couple of indexes for performance
    try:
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_stop_dt ON traffic_stops(stop_datetime);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_violation ON traffic_stops(violation);"))
    except Exception:
        pass

print("✅ Schema created")
