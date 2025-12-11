# People ETL Pipeline (Python → PostgreSQL)

This project is a simple end-to-end batch ETL pipeline built in Python.  
It reads a synthetic people dataset from CSV, cleans it with pandas, loads it into PostgreSQL, and logs each pipeline run.

## Tech Stack

- Python (pandas, SQLAlchemy)
- PostgreSQL (local)
- SQL (information_schema for metadata checks)

## Data Flow

1. **Extract**
   - Read `people-100000.csv` into a pandas DataFrame.

2. **Transform**
   - Remove duplicate rows.
   - Inspect and count missing values.
   - Fill missing `Phone` values with a default placeholder (`000-000-0000`).
   - Add `created_at` timestamp column for audit / incremental loading.

3. **Load**
   - Connect to PostgreSQL database `practice_db`.
   - If `people` table exists, optionally do an incremental-style load.
   - Append cleaned records into `people` table.

4. **Monitoring / Logging**
   - After each run, insert a row into `pipeline_logs` with:
     - timestamp
     - rows_read
     - duplicates_removed
     - nulls_filled
     - rows_loaded
     - status (Success / Failed)

## How to Run Locally

1. Create PostgreSQL database `practice_db`.
2. Install Python dependencies:

#pip install pandas sqlalchemy psycopg2-binary

3. Update the connection string in `people_etl.py` with your local Postgres credentials:

4. Place `people-100000.csv` in the `data/` folder or update the CSV path in the script.
5. Run:
    
## Verification Queries (PostgreSQL)

SELECT COUNT(*) FROM people;
SELECT * FROM people LIMIT 5;

SELECT * FROM pipeline_logs ORDER BY timestamp DESC LIMIT 5;

text
undefined