"""
people_etl.py

Batch ETL pipeline:
- Extracts people CSV
- Cleans data (duplicates, nulls, audit column)
- Loads into PostgreSQL (practice_db.people)
- Logs each run into pipeline_logs
"""

import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime

# -----------------------------
# Step 1: Extract
# -----------------------------
data = pd.read_csv(r"C:\Users\myshr\Downloads\people-100000.csv")

# -----------------------------
# Step 2: Transform
# -----------------------------
dup_count = data.duplicated().sum()
data = data.drop_duplicates(keep="first")
null_counts = data.isnull().sum()
data['Phone'] = data['Phone'].fillna('000-000-0000')

# Add synthetic created_at timestamp
data['created_at'] = datetime.now()

# -----------------------------
# Step 3: Connect to Postgres
# -----------------------------
engine = create_engine(
    "postgresql+psycopg2://postgres:Mishra%40123@localhost:5432/practice_db"
)

# -----------------------------
# Step 4: Safe Incremental Load
# -----------------------------
with engine.connect() as conn:
    try:
        # Check if table exists and column is present
        result = conn.execute(text("""
            SELECT column_name FROM information_schema.columns
            WHERE table_name = 'people' AND column_name = 'created_at'
        """))
        column_exists = result.fetchone() is not None

        if column_exists:
            result = conn.execute(text("SELECT MAX(created_at) FROM people"))
            max_date = result.scalar()
            new_data = data[data['created_at'] > max_date]
        else:
            new_data = data  # Table exists but no created_at column
    except Exception:
        new_data = data  # Table doesn't exist yet

# -----------------------------
# Step 5: Load with Error Handling
# -----------------------------
try:
    new_data.to_sql('people', con=engine, if_exists='append', index=False)
    load_status = "Success"
except Exception as e:
    load_status = f"Failed: {e}"

# -----------------------------
# Step 6: Monitoring / Logging
# -----------------------------
log_entry = {
    "timestamp": datetime.now(),
    "rows_read": len(data),
    "duplicates_removed": dup_count,
    "nulls_filled": int(null_counts.sum()),
    "rows_loaded": len(new_data),
    "status": load_status
}

log_df = pd.DataFrame([log_entry])
log_df.to_sql('pipeline_logs', con=engine, if_exists='append', index=False)

# -----------------------------
# Step 7: Close Connection
# -----------------------------
engine.dispose()
print("ETL pipeline completed with status:", load_status)
