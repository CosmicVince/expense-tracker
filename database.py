import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("expenses.db")


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY,
                expense_date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                description TEXT NOT NULL DEFAULT ''
            )
        """)
        connection.commit()

def insert_expense(expense_date, category, amount_cents, description=""):
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.execute(
            """
            INSERT INTO expenses (expense_date, category, amount_cents, description)
            VALUES (?, ?, ?, ?)
            """,
            (expense_date, category, amount_cents, description),
        )
        connection.commit()

def get_expenses():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        return connection.execute("""
            SELECT expense_date, category, amount_cents, description
            FROM expenses
            ORDER BY id
        """).fetchall()


def get_total_cents():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        rows = connection.execute("SELECT amount_cents FROM expenses")
        return sum(amount_cents for (amount_cents,) in rows)