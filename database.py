import sqlite3
from pathlib import Path
from contextlib import closing

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "tickettown.db"


def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    DB_PATH.parent.mkdir(exist_ok=True)

    with closing(get_connection()) as conn:
        schema = BASE_DIR / "schema.sql"
        conn.executescript(schema.read_text())

        tables = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        ).fetchall()

        print("Database created successfully!")
        print("Tables created:")

        for table in tables:
            print(table[0])


if __name__ == "__main__":
    initialize_database()
