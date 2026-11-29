"""Thread-safe banking operations used by the GUI and tests."""
import threading
from database import get_connection

# A shared lock protects critical sections in this classroom application.
BANK_LOCK = threading.RLock()

class BankingError(Exception):
    """Raised when a banking operation cannot be completed."""

def list_accounts():
    with BANK_LOCK:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT account_id, customer_name, balance FROM accounts ORDER BY account_id"
            ).fetchall()
            return [dict(row) for row in rows]

def get_balance(account_id):
    with BANK_LOCK:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT balance FROM accounts WHERE account_id = ?", (account_id,)
            ).fetchone()
            if row is None:
                raise BankingError("Account not found.")
            return float(row["balance"])

def get_transactions(limit=100):
    with BANK_LOCK:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT transaction_id, account_id, transaction_type, amount,
                       details, transaction_time
                FROM transactions
                ORDER BY transaction_id DESC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(row) for row in rows]

def _record(conn, account_id, kind, amount, details):
    conn.execute("""
        INSERT INTO transactions(account_id, transaction_type, amount, details)
        VALUES (?, ?, ?, ?)
    """, (account_id, kind, amount, details))

def deposit(account_id, amount):
    amount = float(amount)
    if amount <= 0:
        raise BankingError("Enter an amount greater than zero.")
    with BANK_LOCK:
        with get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            cursor = conn.execute(
                "UPDATE accounts SET balance = balance + ? WHERE account_id = ?",
                (amount, account_id),
            )
            if cursor.rowcount == 0:
                raise BankingError("Account not found.")
            _record(conn, account_id, "DEPOSIT", amount, "Cash deposit")
    return get_balance(account_id)

def withdraw(account_id, amount):
    amount = float(amount)
    if amount <= 0:
        raise BankingError("Enter an amount greater than zero.")
    with BANK_LOCK:
        with get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            cursor = conn.execute("""
                UPDATE accounts
                SET balance = balance - ?
                WHERE account_id = ? AND balance >= ?
            """, (amount, account_id, amount))
            if cursor.rowcount == 0:
                exists = conn.execute(
                    "SELECT 1 FROM accounts WHERE account_id = ?", (account_id,)
                ).fetchone()
                if not exists:
                    raise BankingError("Account not found.")
                raise BankingError("Insufficient balance.")
            _record(conn, account_id, "WITHDRAWAL", amount, "ATM withdrawal")
    return get_balance(account_id)

def transfer(source_id, destination_id, amount):
    amount = float(amount)
    if amount <= 0:
        raise BankingError("Enter an amount greater than zero.")
    if source_id == destination_id:
        raise BankingError("Choose two different accounts.")
    with BANK_LOCK:
        with get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            source = conn.execute(
                "SELECT 1 FROM accounts WHERE account_id = ?", (source_id,)
            ).fetchone()
            destination = conn.execute(
                "SELECT 1 FROM accounts WHERE account_id = ?", (destination_id,)
            ).fetchone()
            if not source or not destination:
                raise BankingError("Source or destination account not found.")
            cursor = conn.execute("""
                UPDATE accounts SET balance = balance - ?
                WHERE account_id = ? AND balance >= ?
            """, (amount, source_id, amount))
            if cursor.rowcount == 0:
                raise BankingError("Insufficient balance for transfer.")
            conn.execute(
                "UPDATE accounts SET balance = balance + ? WHERE account_id = ?",
                (amount, destination_id),
            )
            _record(conn, source_id, "TRANSFER OUT", amount, f"Sent to account {destination_id}")
            _record(conn, destination_id, "TRANSFER IN", amount, f"Received from account {source_id}")
    return get_balance(source_id), get_balance(destination_id)
