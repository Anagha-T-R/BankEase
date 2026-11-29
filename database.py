"""SQLite database setup for BankEase."""
from pathlib import Path
from contextlib import contextmanager
import sqlite3

DB_PATH = Path(__file__).with_name("bankease.db")

@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    try:
        with connection:
            yield connection
    finally:
        connection.close()

def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_id INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                balance REAL NOT NULL CHECK(balance >= 0)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL,
                details TEXT,
                transaction_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(account_id) REFERENCES accounts(account_id)
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO accounts(account_id, customer_name, balance) VALUES (?, ?, ?)",
                [
                    (1001, "Anagha", 25000.00),
                    (1002, "Rahul", 30000.00),
                    (1003, "Priya", 20000.00),
                ],
            )

def reset_demo_database():
    """Reset sample data. Intended only for classroom demonstrations."""
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions")
        conn.execute("DELETE FROM accounts")
        conn.executemany(
            "INSERT INTO accounts(account_id, customer_name, balance) VALUES (?, ?, ?)",
            [
                (1001, "Anagha", 25000.00),
                (1002, "Rahul", 30000.00),
                (1003, "Priya", 20000.00),
            ],
        )
