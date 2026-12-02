"""Pull the DoorDash dataset from Kaggle and load it into DOORDASH.RAW.DELIVERIES."""
import os
from datetime import datetime, timezone

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv
from kaggle.api.kaggle_api_extended import KaggleApi
from snowflake.connector.pandas_tools import write_pandas

DATASET = "dharun4772/doordash-eta-prediction"
RAW_DIR = "data/raw"
CSV_PATH = os.path.join(RAW_DIR, "historical_data.csv")


def download():
    # Uses the token in C:\Users\<you>\.kaggle\kaggle.json
    api = KaggleApi()
    api.authenticate()
    api.dataset_download_files(DATASET, path=RAW_DIR, unzip=True)
    print(f"Downloaded {DATASET} to {RAW_DIR}")


def load():
    # Read every column as text: RAW keeps the data exactly as delivered.
    # Converting types (and handling 'NA' strings) is dbt staging's job.
    df = pd.read_csv(CSV_PATH, dtype=str, keep_default_na=False)
    df.columns = [c.upper() for c in df.columns]   # Snowflake prefers uppercase names
    df["LOADED_AT"] = datetime.now(timezone.utc).isoformat()
    print(f"Read {len(df):,} rows")

    load_dotenv()   # reads the Snowflake login from .env
    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        private_key_file=os.environ["SNOWFLAKE_PRIVATE_KEY_PATH"],
        role=os.environ.get("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database="DOORDASH",
        schema="RAW",
    )
    try:
        ok, _, nrows, _ = write_pandas(
            conn, df, "DELIVERIES", auto_create_table=True, overwrite=True
        )
        print(f"Loaded {nrows:,} rows into DOORDASH.RAW.DELIVERIES (success={ok})")
    finally:
        conn.close()


if __name__ == "__main__":
    download()
    load()