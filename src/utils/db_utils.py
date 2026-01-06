import sqlite3
from pathlib import Path


def initialize_database(conn: sqlite3.Connection):
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON;")

    schema_path = Path(__file__).resolve().parents[2] / "schema.sql"

    if not schema_path.exists():
        raise FileNotFoundError(f"schema.sql not found at {schema_path}")

    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    try:
        cursor.executescript(schema_sql)
    except sqlite3.Error as e:
        raise RuntimeError(f"Failed to initialize database schema: {e}")

    conn.commit()
