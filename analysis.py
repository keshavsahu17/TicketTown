import pandas as pd
from contextlib import closing
from database import BASE_DIR, get_connection


def create_view(conn):
    conn.executescript("""
        DROP VIEW IF EXISTS revenue_by_venue_weekday;

        CREATE VIEW revenue_by_venue_weekday AS
        SELECT
            v.venue_name,
            CASE strftime('%w', sh.show_date)
                WHEN '0' THEN 'Sunday'
                WHEN '1' THEN 'Monday'
                WHEN '2' THEN 'Tuesday'
                WHEN '3' THEN 'Wednesday'
                WHEN '4' THEN 'Thursday'
                WHEN '5' THEN 'Friday'
                WHEN '6' THEN 'Saturday'
            END AS weekday,
            SUM(
                CASE WHEN b.status = 'Confirmed'
                THEN b.amount_paise ELSE 0 END
            ) AS revenue_paise
        FROM bookings b
        JOIN shows sh ON b.show_id = sh.show_id
        JOIN venues v ON sh.venue_id = v.venue_id
        GROUP BY v.venue_name, weekday;
    """)

    print("SQL view created successfully!")


def revenue_analysis(conn):
    df = pd.read_sql_query(
        """
        SELECT venue_name, weekday, revenue_paise
        FROM revenue_by_venue_weekday
        ORDER BY venue_name, weekday
        """,
        conn
    )

    df["revenue_rupees"] = df["revenue_paise"] / 100

    print("\n1. REVENUE BY VENUE AND WEEKDAY")
    print(df.head(10).to_string(index=False))

    df.to_csv(
        BASE_DIR / "data" / "sql_revenue.csv",
        index=False
    )

    return df


def venue_ranking(conn):
    query = """
        WITH venue_revenue AS (
            SELECT venue_name,
                   SUM(revenue_paise) / 100.0 AS revenue
            FROM revenue_by_venue_weekday
            GROUP BY venue_name
        )
        SELECT venue_name, revenue,
               RANK() OVER (
                   ORDER BY revenue DESC
               ) AS revenue_rank
        FROM venue_revenue
        ORDER BY revenue_rank
    """

    df = pd.read_sql_query(query, conn)

    print("\n2. VENUE REVENUE RANKING")
    print(df.head(10).to_string(index=False))

    df.to_csv(
        BASE_DIR / "data" / "venue_ranking.csv",
        index=False
    )


def holiday_analysis(conn):
    query = """
        SELECT
            CASE
                WHEN h.holiday_date IS NOT NULL
                THEN 'Public Holiday'
                ELSE 'Normal Day'
            END AS day_type,
            COUNT(DISTINCT sh.show_date) AS total_days,
            COUNT(b.booking_id) AS total_bookings,
            SUM(
                CASE WHEN b.status = 'Confirmed'
                THEN 1 ELSE 0 END
            ) AS confirmed_bookings,
            ROUND(
                SUM(
                    CASE WHEN b.status = 'Confirmed'
                    THEN 1 ELSE 0 END
                ) * 1.0 / COUNT(DISTINCT sh.show_date),
                2
            ) AS confirmed_per_day,
            SUM(
                CASE WHEN b.status = 'Confirmed'
                THEN b.amount_paise ELSE 0 END
            ) / 100.0 AS revenue
        FROM bookings b
        JOIN shows sh ON b.show_id = sh.show_id
        LEFT JOIN holidays h
            ON sh.show_date = h.holiday_date
        GROUP BY day_type
    """

    df = pd.read_sql_query(query, conn)

    print("\n3. HOLIDAY VS NORMAL DAY ANALYSIS")
    print(df.to_string(index=False))

    df.to_csv(
        BASE_DIR / "data" / "holiday_analysis.csv",
        index=False
    )


def index_analysis(conn):
    conn.execute(
        "DROP INDEX IF EXISTS idx_booking_date"
    )

    query = """
        EXPLAIN QUERY PLAN
        SELECT booking_id, amount_paise
        FROM bookings
        WHERE booking_date = ?
    """

    print("\n4. INDEX PERFORMANCE ANALYSIS")

    print("\nBefore creating index:")

    for row in conn.execute(query, ("2026-01-26",)):
        print(row)

    conn.execute("""
        CREATE INDEX idx_booking_date
        ON bookings(booking_date)
    """)

    conn.commit()

    print("\nAfter creating index:")

    for row in conn.execute(query, ("2026-01-26",)):
        print(row)


def verify_with_pandas(sql_df):
    df = pd.read_csv(
        BASE_DIR / "data" / "clean_bookings.csv"
    )

    pandas_df = df.groupby(
        ["venue_name", "weekday"],
        as_index=False
    )["revenue_paise"].sum()

    columns = [
        "venue_name", "weekday", "revenue_paise"
    ]

    sql_result = sql_df[columns].sort_values(
        ["venue_name", "weekday"]
    ).reset_index(drop=True)

    pandas_result = pandas_df.sort_values(
        ["venue_name", "weekday"]
    ).reset_index(drop=True)

    pd.testing.assert_frame_equal(
        sql_result,
        pandas_result,
        check_dtype=False,
        check_exact=True
    )

    print("\n5. SQL AND PANDAS VERIFICATION")
    print("SQL total:", sql_result["revenue_paise"].sum() / 100)
    print("Pandas total:", pandas_result["revenue_paise"].sum() / 100)
    print("Verification successful: All results match!")


def main():
    with closing(get_connection()) as conn:
        create_view(conn)
        sql_df = revenue_analysis(conn)
        venue_ranking(conn)
        holiday_analysis(conn)
        index_analysis(conn)
        verify_with_pandas(sql_df)

    print("\nAll SQL analyses completed successfully!")


if __name__ == "__main__":
    main()
