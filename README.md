# TicketTown - Booking and Seat Management System

## Student Details
- Name: Keshav Sahu
- Roll No: 55
- Course: MCA 2026-28
- University: ITM Skills University
- Subject: Programming with Python & Relational Database
- Case Study: 32
- Variant: B

## Project Overview

TicketTown is a Python and SQLite-based ticket booking
system designed for movie and event venues in Delhi.

The system prevents double booking, manages seat
availability, calculates dynamic ticket prices and
analyses revenue by venue and weekday.

## Technologies Used

- Python 3
- SQLite
- Pandas
- Faker
- Pytest
- Flake8
- Python-dotenv
- Git and GitHub

## Features

- Menu-driven command-line application
- CRUD operations
- Object-oriented programming
- Normalized database (3NF)
- Foreign keys and constraints
- Double-booking prevention
- Transaction commit and rollback
- Dynamic ticket pricing
- Synthetic data generation
- Pandas data cleaning
- Re-runnable holiday ETL pipeline
- SQL joins, CTE and window functions
- SQL views and indexing
- Automated testing and logging

## Database Tables

1. Venues
2. Shows
3. Customers
4. Seats
5. Bookings
6. Holidays

## Dynamic Pricing Rules

- Weekdays: Base price
- Weekends: 20% surcharge
- Public holidays: 30% surcharge
- Premium seats: Rs. 50 additional charge
- Holiday pricing overrides weekend pricing

## Installation on macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## How to Run

```bash
python database.py
python etl.py
python seed.py
```

Refresh the generated raw CSV snapshot:

```bash
rm -f data/raw_bookings.csv
python clean_data.py
python analysis.py
python main.py
```

## Testing

```bash
python -m pytest -v
python -m flake8 *.py tests --count --statistics
```

## Recorded Project Results

- Venues: 25
- Customers: 1500
- Seats: 1250
- Shows: 750
- Synthetic bookings: 15000
- Bookings after demonstration: 15001
- Holiday records: 17
- Duplicate records removed: 100
- Missing show times restored: 100
- Venue names corrected: 150
- Total revenue: Rs. 43,76,250
- Highest revenue venue: TicketTown Venue 2
- Pytest: 12 tests passed
- Flake8: 0 violations
- SQL and Pandas results: Verified

## Limitations

- Uses synthetic data.
- No real payment gateway integration.
- Booking records cover January 2026.
- Holiday analysis uses a local CSV file.
- Only one public holiday occurs in the booking period.
- Historical shows are used for demonstration purposes.

## AI Disclosure

ChatGPT was used to assist with project planning,
code generation, debugging and documentation.
The project was executed and tested locally.