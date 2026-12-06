import random
from datetime import date
from contextlib import closing
from faker import Faker
from database import get_connection
from pricing import DynamicPricing

fake = Faker("en_IN")
Faker.seed(32)
random.seed(32)

pricing = DynamicPricing()


def seed_database():
    with closing(get_connection()) as conn, conn:
        cursor = conn.cursor()

        # Insert 25 venues
        for i in range(1, 26):
            cursor.execute(
                """
                INSERT INTO venues
                (venue_id, venue_name, city, address)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(venue_id) DO NOTHING
                """,
                (i, f"TicketTown Venue {i}",
                 "Delhi", f"Demo Location {i}, Delhi")
            )

        # Insert 1500 customers
        for i in range(1, 1501):
            cursor.execute(
                """
                INSERT INTO customers
                (customer_id, customer_name, email, phone)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(customer_id) DO NOTHING
                """,
                (i, fake.name(), f"customer{i}@example.com",
                 f"00000{i:05d}")
            )

        # Insert 50 seats per venue
        for venue_id in range(1, 26):
            for number in range(1, 51):
                seat_id = (venue_id - 1) * 50 + number
                seat_type = (
                    "Premium" if number <= 10 else "Regular"
                )

                cursor.execute(
                    """
                    INSERT INTO seats
                    (seat_id, venue_id, seat_number, seat_type)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(seat_id) DO NOTHING
                    """,
                    (seat_id, venue_id, f"S{number}", seat_type)
                )

        # Insert initial public holiday
        cursor.execute(
            """
            INSERT OR IGNORE INTO holidays
            VALUES (?, ?)
            """,
            ("2026-01-26", "Republic Day")
        )

        holidays = {
            row[0] for row in cursor.execute(
                "SELECT holiday_date FROM holidays"
            )
        }

        # Insert 750 shows and 15000 bookings
        show_id = 0
        booking_id = 0

        for venue_id in range(1, 26):
            for day in range(1, 31):
                show_id += 1
                show_date = date(2026, 1, day).isoformat()

                base_price = random.choice(
                    [20000, 25000, 30000, 35000, 40000]
                )

                cursor.execute(
                    """
                    INSERT INTO shows
                    (show_id, venue_id, show_name, show_date,
                     show_time, base_price_paise)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(show_id) DO NOTHING
                    """,
                    (show_id, venue_id, f"Event {show_id}",
                     show_date, "18:00", base_price)
                )

                # Select 20 different seats for each show
                seat_numbers = random.sample(range(1, 51), 20)

                for number in seat_numbers:
                    booking_id += 1
                    seat_id = (venue_id - 1) * 50 + number

                    seat_type = (
                        "Premium" if number <= 10 else "Regular"
                    )

                    status = random.choices(
                        ["Confirmed", "Cancelled", "Failed"],
                        weights=[90, 5, 5]
                    )[0]

                    amount = pricing.calculate(
                        base_price,
                        show_date,
                        seat_type,
                        show_date in holidays
                    )

                    if status != "Confirmed":
                        amount = 0

                    cursor.execute(
                        """
                        INSERT INTO bookings
                        (booking_id, customer_id, show_id,
                         seat_id, booking_date, amount_paise,
                         status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(booking_id) DO NOTHING
                        """,
                        (booking_id, random.randint(1, 1500),
                         show_id, seat_id, show_date,
                         amount, status)
                    )

        print("Synthetic data inserted successfully!")

        for table in [
            "venues", "customers", "seats",
            "shows", "bookings", "holidays"
        ]:
            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")


if __name__ == "__main__":
    seed_database()
