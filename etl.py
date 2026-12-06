import os
import logging
from datetime import datetime
from contextlib import closing

import pandas as pd
from dotenv import load_dotenv

from database import BASE_DIR, get_connection

load_dotenv(BASE_DIR / ".env")

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

logging.basicConfig(
    filename=LOG_DIR / f"etl_{timestamp}.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def extract():
    file_path = BASE_DIR / os.getenv(
        "HOLIDAY_CSV", "data/holidays_2026.csv"
    )

    df = pd.read_csv(file_path)

    logging.info("Extracted %s holiday records", len(df))

    return df


def transform(df):
    df = df.copy()

    df["holiday_date"] = pd.to_datetime(
        df["holiday_date"], errors="coerce"
    )

    df["holiday_name"] = df["holiday_name"].str.strip()

    before = len(df)

    df = df.dropna(
        subset=["holiday_date", "holiday_name"]
    )

    df = df[df["holiday_name"] != ""]

    df = df.drop_duplicates(subset=["holiday_date"])

    df["holiday_date"] = (
        df["holiday_date"].dt.strftime("%Y-%m-%d")
    )

    logging.info(
        "Removed %s invalid or duplicate records",
        before - len(df)
    )

    return df


def load(df):
    with closing(get_connection()) as conn, conn:
        before = conn.execute(
            "SELECT COUNT(*) FROM holidays"
        ).fetchone()[0]

        conn.executemany(
            """
            INSERT OR IGNORE INTO holidays
            (holiday_date, holiday_name)
            VALUES (?, ?)
            """,
            df[["holiday_date", "holiday_name"]]
            .itertuples(index=False, name=None)
        )

        after = conn.execute(
            "SELECT COUNT(*) FROM holidays"
        ).fetchone()[0]

    logging.info("New records inserted: %s", after - before)
    logging.info("Total holidays: %s", after)

    print("New holidays inserted:", after - before)
    print("Total holidays in database:", after)


def run_etl():
    try:
        logging.info("ETL pipeline started")

        df = extract()
        print("Extracted records:", len(df))

        df = transform(df)
        print("Cleaned records:", len(df))

        load(df)

        logging.info("ETL pipeline completed")

        print("ETL pipeline completed successfully!")

    except Exception:
        logging.exception("ETL pipeline failed")
        raise


if __name__ == "__main__":
    run_etl()
