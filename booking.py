from datetime import date
from pricing import DynamicPricing


class BookingSystem:

    def __init__(self, conn):
        self.conn = conn
        self.pricing = DynamicPricing()

    def view_venues(self):
        return self.conn.execute(
            "SELECT venue_id, venue_name, city FROM venues"
        ).fetchall()

    def view_shows(self, venue_id):
        return self.conn.execute(
            """
            SELECT show_id, show_name, show_date,
                   show_time, base_price_paise / 100.0
            FROM shows
            WHERE venue_id = ?
            """,
            (venue_id,)
        ).fetchall()

    def available_seats(self, show_id):
        return self.conn.execute(
            """
            SELECT s.seat_id, s.seat_number, s.seat_type
            FROM seats s
            JOIN shows sh ON s.venue_id = sh.venue_id
            WHERE sh.show_id = ?
            AND NOT EXISTS (
                SELECT 1 FROM bookings b
                WHERE b.seat_id = s.seat_id
                AND b.show_id = sh.show_id
                AND b.status = 'Confirmed'
            )
            """,
            (show_id,)
        ).fetchall()

    def view_customers(self):
        return self.conn.execute(
            """
            SELECT customer_id, customer_name
            FROM customers
            ORDER BY customer_id
            LIMIT 10
            """
        ).fetchall()

    def get_price(self, show_id, seat_id):
        result = self.conn.execute(
            """
            SELECT sh.show_date, sh.base_price_paise,
                   s.seat_type, h.holiday_date IS NOT NULL
            FROM shows sh
            JOIN seats s ON sh.venue_id = s.venue_id
            LEFT JOIN holidays h
                ON sh.show_date = h.holiday_date
            WHERE sh.show_id = ? AND s.seat_id = ?
            """,
            (show_id, seat_id)
        ).fetchone()

        if result is None:
            raise ValueError("Invalid show or seat ID.")

        show_date, base_price, seat_type, holiday = result

        price = self.pricing.calculate(
            base_price, show_date, seat_type, bool(holiday)
        )

        return show_date, price

    def create_booking(self, customer_id, show_id, seat_id):
        with self.conn:
            self.conn.execute("BEGIN IMMEDIATE")
            show_date, price = self.get_price(show_id, seat_id)

            booking_date = min(
                date.today().isoformat(), show_date
            )

            cursor = self.conn.execute(
                """
                INSERT INTO bookings
                (customer_id, show_id, seat_id,
                 booking_date, amount_paise, status)
                VALUES (?, ?, ?, ?, ?, 'Confirmed')
                """,
                (customer_id, show_id, seat_id,
                 booking_date, price)
            )

        return cursor.lastrowid, price

    def view_booking(self, booking_id):
        return self.conn.execute(
            """
            SELECT b.booking_id, c.customer_name,
                   sh.show_name, v.venue_name,
                   s.seat_number, sh.show_date,
                   b.amount_paise / 100.0, b.status
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            JOIN shows sh ON b.show_id = sh.show_id
            JOIN venues v ON sh.venue_id = v.venue_id
            JOIN seats s ON b.seat_id = s.seat_id
            WHERE b.booking_id = ?
            """,
            (booking_id,)
        ).fetchall()

    def update_booking(self, booking_id, new_seat_id):
        with self.conn:
            self.conn.execute("BEGIN IMMEDIATE")

            result = self.conn.execute(
                """
                SELECT show_id FROM bookings
                WHERE booking_id = ?
                AND status = 'Confirmed'
                """,
                (booking_id,)
            ).fetchone()

            if result is None:
                raise ValueError("Confirmed booking not found.")

            _, price = self.get_price(
                result[0], new_seat_id
            )

            self.conn.execute(
                """
                UPDATE bookings
                SET seat_id = ?, amount_paise = ?
                WHERE booking_id = ?
                """,
                (new_seat_id, price, booking_id)
            )

        return price

    def cancel_booking(self, booking_id):
        with self.conn:
            cursor = self.conn.execute(
                """
                UPDATE bookings
                SET status = 'Cancelled', amount_paise = 0
                WHERE booking_id = ?
                AND status = 'Confirmed'
                """,
                (booking_id,)
            )

            if cursor.rowcount == 0:
                raise ValueError("Confirmed booking not found.")

    def delete_booking(self, booking_id):
        with self.conn:
            cursor = self.conn.execute(
                """
                DELETE FROM bookings
                WHERE booking_id = ?
                AND status IN ('Cancelled', 'Failed')
                """,
                (booking_id,)
            )

            if cursor.rowcount == 0:
                raise ValueError(
                    "Cancel the booking before deleting it."
                )
