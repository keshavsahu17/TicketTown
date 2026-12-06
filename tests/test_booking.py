import sqlite3
from contextlib import closing

import pytest

from database import BASE_DIR, get_connection
from booking import BookingSystem
from pricing import DynamicPricing


@pytest.fixture
def conn():
    with closing(get_connection(":memory:")) as db:
        db.executescript(
            (BASE_DIR / "schema.sql").read_text()
        )

        db.executescript("""
            INSERT INTO venues VALUES
                (1, 'Demo Venue', 'Delhi', 'Demo Address'),
                (2, 'Other Venue', 'Delhi', 'Other Address');

            INSERT INTO customers VALUES
                (1, 'Test Customer', 'test@example.com',
                 '0000000000');

            INSERT INTO shows VALUES
                (1, 1, 'Test Movie', '2026-01-03',
                 '18:00', 20000);

            INSERT INTO seats VALUES
                (1, 1, 'S1', 'Regular'),
                (2, 1, 'S2', 'Premium'),
                (3, 2, 'S1', 'Regular');
        """)

        yield db


@pytest.fixture
def system(conn):
    return BookingSystem(conn)


@pytest.mark.parametrize(
    "show_date, seat_type, holiday, expected",
    [
        ("2026-01-01", "Regular", False, 20000),
        ("2026-01-03", "Regular", False, 24000),
        ("2026-08-15", "Regular", True, 26000),
        ("2026-08-15", "Premium", True, 32500),
    ]
)
def test_dynamic_pricing(
    show_date, seat_type, holiday, expected
):
    pricing = DynamicPricing()

    assert pricing.calculate(
        20000, show_date, seat_type, holiday
    ) == expected


def test_create_booking(system):
    booking_id, price = system.create_booking(1, 1, 1)

    assert booking_id > 0
    assert price == 24000
    assert system.view_booking(booking_id)


def test_double_booking(system):
    system.create_booking(1, 1, 1)

    with pytest.raises(sqlite3.IntegrityError):
        system.create_booking(1, 1, 1)


def test_invalid_customer(system):
    with pytest.raises(sqlite3.IntegrityError):
        system.create_booking(999, 1, 1)


def test_wrong_venue_trigger(conn):
    with pytest.raises(
        sqlite3.IntegrityError,
        match="Seat belongs to another venue"
    ):
        with conn:
            conn.execute("""
                INSERT INTO bookings
                (customer_id, show_id, seat_id,
                 booking_date, amount_paise, status)
                VALUES (1, 1, 3, '2026-01-03',
                        24000, 'Confirmed')
            """)


def test_update_booking(system):
    booking_id, _ = system.create_booking(1, 1, 1)

    new_price = system.update_booking(booking_id, 2)

    assert new_price == 30000


def test_update_rollback(system, conn):
    booking_id, _ = system.create_booking(1, 1, 1)
    system.create_booking(1, 1, 2)

    with pytest.raises(sqlite3.IntegrityError):
        system.update_booking(booking_id, 2)

    result = conn.execute(
        """
        SELECT seat_id, amount_paise
        FROM bookings WHERE booking_id = ?
        """,
        (booking_id,)
    ).fetchone()

    assert result == (1, 24000)


def test_cancel_booking(system):
    booking_id, _ = system.create_booking(1, 1, 1)

    system.cancel_booking(booking_id)

    available = system.available_seats(1)

    assert any(seat[0] == 1 for seat in available)

    new_id, _ = system.create_booking(1, 1, 1)

    assert new_id != booking_id


def test_delete_booking(system):
    booking_id, _ = system.create_booking(1, 1, 1)

    with pytest.raises(ValueError):
        system.delete_booking(booking_id)

    system.cancel_booking(booking_id)
    system.delete_booking(booking_id)

    assert system.view_booking(booking_id) == []
