
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "bank.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            account_no INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            pin TEXT NOT NULL,
            balance REAL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_no INTEGER,
            type TEXT,
            amount REAL,
            date_time TEXT
        )
    """)

    conn.commit()
    conn.close()
    print("Database Ready")

def create_tables():
    create_database()

if __name__ == "__main__":
    create_database()
