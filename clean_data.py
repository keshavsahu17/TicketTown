import pandas as pd
from contextlib import closing
from database import BASE_DIR, get_connection

RAW_FILE = BASE_DIR / "data" / "raw_bookings.csv"
CLEAN_FILE = BASE_DIR / "data" / "clean_bookings.csv"


def generate_raw_data(conn):
    df = pd.read_sql_query(
        """
        SELECT b.*, sh.show_time, v.venue_name
        FROM bookings b
        JOIN shows sh ON b.show_id = sh.show_id
        JOIN venues v ON sh.venue_id = v.venue_id
        ORDER BY b.booking_id
        """,
        conn
    )

    # Introduce 100 missing show times
    df.loc[df.index[:100], "show_time"] = None

    # Introduce 150 inconsistent venue names
    rows = df.index[100:250]

    df.loc[rows, "venue_name"] = (
        df.loc[rows, "venue_name"].str.upper() + "  "
    )

    # Introduce 100 duplicate records
    df = pd.concat(
        [df, df.iloc[250:350]],
        ignore_index=True
    )

    df.to_csv(RAW_FILE, index=False)

    print("Raw dataset generated!")


def clean_bookings(conn):
    df = pd.read_csv(RAW_FILE)

    print("\nRecords before cleaning:", len(df))
    print("Duplicate records:", df.duplicated().sum())
    print("Missing show times:", df["show_time"].isna().sum())

    # Remove duplicates
    df = df.drop_duplicates()

    if df["booking_id"].duplicated().any():
        raise ValueError("Conflicting booking IDs found.")

    # Get correct information from SQLite
    reference = pd.read_sql_query(
        """
        SELECT sh.show_id, sh.show_date,
               sh.show_time AS correct_time,
               v.venue_name AS correct_venue
        FROM shows sh
        JOIN venues v ON sh.venue_id = v.venue_id
        """,
        conn
    )

    # Merge datasets
    df = df.merge(
        reference,
        on="show_id",
        how="left",
        validate="many_to_one"
    )

    if df["correct_venue"].isna().any():
        raise ValueError("Unknown show ID found.")

    # Count inconsistent venue names
    incorrect_names = df["venue_name"].ne(
        df["correct_venue"]
    ).fillna(True).sum()

    print("Inconsistent venue names:", incorrect_names)

    # Restore correct show times and venue names
    df["show_time"] = df["correct_time"]
    df["venue_name"] = df["correct_venue"]

    df = df.drop(
        columns=["correct_time", "correct_venue"]
    )

    # Date handling and feature engineering
    dates = pd.to_datetime(df["show_date"])

    df["weekday"] = dates.dt.day_name()
    df["is_weekend"] = dates.dt.day_of_week >= 5

    df["revenue_paise"] = df["amount_paise"].where(
        df["status"] == "Confirmed", 0
    )

    # Save cleaned dataset
    df.to_csv(CLEAN_FILE, index=False)

    print("\nRecords after cleaning:", len(df))
    print("Remaining duplicates:", df.duplicated().sum())
    print("Remaining missing times:", df["show_time"].isna().sum())
    print("Cleaned dataset saved successfully!")

    # Revenue analysis using groupby
    revenue = df.groupby(
        ["venue_name", "weekday"],
        as_index=False
    )["revenue_paise"].sum()

    revenue["revenue_rupees"] = (
        revenue["revenue_paise"] / 100
    )

    revenue.to_csv(
        BASE_DIR / "data" / "revenue_preview.csv",
        index=False
    )

    print("\nRevenue by Venue and Weekday:")
    print(revenue.head(10).to_string(index=False))

    return df


if __name__ == "__main__":
    with closing(get_connection()) as conn:
        if not RAW_FILE.exists():
            generate_raw_data(conn)

        clean_bookings(conn)
