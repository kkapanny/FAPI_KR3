import sqlite3
from pathlib import Path


DB_NAME = Path(__file__).parent / "database.sqlite"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn