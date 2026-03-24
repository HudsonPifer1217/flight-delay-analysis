"""
combine_data.py
---------------
Merges all monthly BTS On-Time Performance CSV files into a single master CSV.
Place the raw monthly CSV files in the data/ directory, then run this script
from the project root before running create_parquet.py.

Usage:
    python scripts/combine_data.py
"""
from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "data"
OUTPUT_CSV = BASE_DIR / "data" / "master_flights.csv"

def main():
    pattern = str(INPUT_DIR / "*.csv")
    con = duckdb.connect(database=":memory:")

    con.execute(f"""
        CREATE TABLE all_flights AS
        SELECT *
        FROM read_csv_auto('{pattern}',
                           union_by_name=true,
                           header=true,
                           sample_size=-1);
    """)

    print("Rows:", con.execute("SELECT COUNT(*) FROM all_flights").fetchone()[0])
    
    con.execute(f"COPY all_flights TO '{str(OUTPUT_CSV)}' (HEADER, DELIMITER ',');")
    print("Wrote:", OUTPUT_CSV.resolve())

if __name__ == "__main__":
    main()
