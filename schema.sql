PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS venues (
    venue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    venue_name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    city TEXT NOT NULL DEFAULT 'Delhi',
    address TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS shows (
    show_id INTEGER PRIMARY KEY AUTOINCREMENT,
    venue_id INTEGER NOT NULL,
    show_name TEXT NOT NULL,
    show_date TEXT NOT NULL,
    show_time TEXT NOT NULL,
    base_price_paise INTEGER NOT NULL CHECK (base_price_paise > 0),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS seats (
    seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    venue_id INTEGER NOT NULL,
    seat_number TEXT NOT NULL,
    seat_type TEXT NOT NULL
        CHECK (seat_type IN ('Regular', 'Premium')),
    UNIQUE (venue_id, seat_number),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    show_id INTEGER NOT NULL,
    seat_id INTEGER NOT NULL,
    booking_date TEXT NOT NULL,
    amount_paise INTEGER NOT NULL CHECK (amount_paise >= 0),
    status TEXT NOT NULL DEFAULT 'Confirmed'
        CHECK (status IN ('Confirmed', 'Cancelled', 'Failed')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (show_id) REFERENCES shows(show_id),
    FOREIGN KEY (seat_id) REFERENCES seats(seat_id)
);

CREATE TABLE IF NOT EXISTS holidays (
    holiday_date TEXT PRIMARY KEY NOT NULL,
    holiday_name TEXT NOT NULL
);

-- Prevent double booking of the same seat for the same show
CREATE UNIQUE INDEX IF NOT EXISTS unique_confirmed_seat
ON bookings (show_id, seat_id)
WHERE status = 'Confirmed';

-- Ensure the seat belongs to the show's venue
CREATE TRIGGER IF NOT EXISTS validate_booking
BEFORE INSERT ON bookings
WHEN (SELECT venue_id FROM seats WHERE seat_id = NEW.seat_id)
    != (SELECT venue_id FROM shows WHERE show_id = NEW.show_id)
BEGIN
    SELECT RAISE(ABORT, 'Seat belongs to another venue');
END;

CREATE TRIGGER IF NOT EXISTS validate_booking_update
BEFORE UPDATE OF show_id, seat_id ON bookings
WHEN (SELECT venue_id FROM seats WHERE seat_id = NEW.seat_id)
    != (SELECT venue_id FROM shows WHERE show_id = NEW.show_id)
BEGIN
    SELECT RAISE(ABORT, 'Seat belongs to another venue');
END;

CREATE TRIGGER IF NOT EXISTS protect_show_venue
BEFORE UPDATE OF venue_id ON shows
WHEN NEW.venue_id != OLD.venue_id
AND EXISTS (
    SELECT 1 FROM bookings WHERE show_id = OLD.show_id
)
BEGIN
    SELECT RAISE(ABORT, 'Show already has bookings');
END;

CREATE TRIGGER IF NOT EXISTS protect_seat_venue
BEFORE UPDATE OF venue_id ON seats
WHEN NEW.venue_id != OLD.venue_id
AND EXISTS (
    SELECT 1 FROM bookings WHERE seat_id = OLD.seat_id
)
BEGIN
    SELECT RAISE(ABORT, 'Seat already has bookings');
END;