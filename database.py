import sqlite3
import os
import sys
import shutil

from pathlib import Path
from datetime import date
from contextlib import contextmanager
# -------------------------------------------------
# DATABASE LOCATION
# -------------------------------------------------

if getattr(sys, "frozen", False):
    # Installed / packaged application
    local_app_data = Path(
        os.environ.get(
            "LOCALAPPDATA",
            str(Path.home() / "AppData" / "Local")
        )
    )
    database_directory = local_app_data / "FinSight"
    database_directory.mkdir(parents=True, exist_ok=True)

    DATABASE_PATH = database_directory / "finsight.db"
    # Copy the bundled demonstration database only
    # when the user does not already have a database.
    if not DATABASE_PATH.exists():
        bundled_database = (
            Path(sys._MEIPASS) / "finsight.db"
        )

        if bundled_database.exists():
            shutil.copy2(bundled_database, DATABASE_PATH)

else:
    # Development application: keep using the existing DB.
    DATABASE_PATH = (
        Path(__file__).resolve().parent / "finsight.db"
    )

@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                transaction_type TEXT NOT NULL
                    CHECK(transaction_type IN ('income', 'expense')),
                amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
                transaction_date TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                month TEXT NOT NULL,
                limit_cents INTEGER NOT NULL CHECK(limit_cents > 0),
                UNIQUE(category, month)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS savings_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_cents INTEGER NOT NULL CHECK(target_cents > 0),
                saved_cents INTEGER NOT NULL DEFAULT 0
                    CHECK(saved_cents >= 0),
                created_date TEXT NOT NULL
            )
        """)


def add_transaction(
    description,
    category,
    transaction_type,
    amount,
    transaction_date=None
):
    description = description.strip()
    category = category.strip()

    if not description or not category:
        raise ValueError("Description and category are required.")

    if transaction_type not in ("income", "expense"):
        raise ValueError("Transaction type must be income or expense.")

    amount = float(amount)

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if transaction_date is None:
        transaction_date = date.today().isoformat()

    date.fromisoformat(transaction_date)
    amount_cents = round(amount * 100)

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO transactions (
                description, category, transaction_type,
                amount_cents, transaction_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            description, category, transaction_type,
            amount_cents, transaction_date
        ))


def get_all_transactions():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM transactions
            ORDER BY transaction_date DESC, id DESC
        """).fetchall()

    return [dict(row) for row in rows]


def delete_transaction(transaction_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,)
        )


def get_financial_summary():
    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'income'
                    THEN amount_cents ELSE 0 END
                ), 0) AS income,
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'expense'
                    THEN amount_cents ELSE 0 END
                ), 0) AS expenses
            FROM transactions
        """).fetchone()

    income = row["income"]
    expenses = row["expenses"]

    return {
        "income": income,
        "expenses": expenses,
        "balance": income - expenses
    }


def set_monthly_budget(category, amount, month):
    category = category.strip()
    amount = float(amount)

    if not category or amount <= 0:
        raise ValueError("Enter a valid category and budget amount.")

    amount_cents = round(amount * 100)

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO budgets (category, month, limit_cents)
            VALUES (?, ?, ?)
            ON CONFLICT(category, month)
            DO UPDATE SET limit_cents = excluded.limit_cents
        """, (category, month, amount_cents))


def get_monthly_budgets(month):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                b.category,
                b.limit_cents,
                COALESCE(SUM(t.amount_cents), 0) AS spent_cents
            FROM budgets b
            LEFT JOIN transactions t
                ON t.category = b.category
                AND t.transaction_type = 'expense'
                AND substr(t.transaction_date, 1, 7) = b.month
            WHERE b.month = ?
            GROUP BY b.id, b.category, b.limit_cents
            ORDER BY b.category
        """, (month,)).fetchall()

    return [dict(row) for row in rows]


def get_monthly_summary(month):
    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'income'
                    THEN amount_cents ELSE 0 END
                ), 0) AS income,
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'expense'
                    THEN amount_cents ELSE 0 END
                ), 0) AS expenses
            FROM transactions
            WHERE substr(transaction_date, 1, 7) = ?
        """, (month,)).fetchone()

    income = row["income"]
    expenses = row["expenses"]

    return {
        "income": income,
        "expenses": expenses,
        "balance": income - expenses,
        "savings_rate": (
            ((income - expenses) / income) * 100
            if income > 0 else 0
        )
    }


def get_expense_breakdown(month):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT category, SUM(amount_cents) AS total_cents
            FROM transactions
            WHERE transaction_type = 'expense'
                AND substr(transaction_date, 1, 7) = ?
            GROUP BY category
            ORDER BY total_cents DESC
        """, (month,)).fetchall()

    return [dict(row) for row in rows]


def get_monthly_trends(number_of_months=6):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                substr(transaction_date, 1, 7) AS month,
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'income'
                    THEN amount_cents ELSE 0 END
                ), 0) AS income,
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'expense'
                    THEN amount_cents ELSE 0 END
                ), 0) AS expenses
            FROM transactions
            WHERE transaction_date >= date('now', ?)
            GROUP BY substr(transaction_date, 1, 7)
            ORDER BY month
        """, (f"-{number_of_months - 1} months",)).fetchall()

    return [dict(row) for row in rows]


# SAVINGS GOALS

def create_savings_goal(name, target_amount):
    name = name.strip()
    target_amount = float(target_amount)

    if not name:
        raise ValueError("Goal name is required.")

    if target_amount <= 0:
        raise ValueError("Target amount must be greater than zero.")

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO savings_goals (
                name, target_cents, saved_cents, created_date
            )
            VALUES (?, ?, 0, ?)
        """, (
            name,
            round(target_amount * 100),
            date.today().isoformat()
        ))


def get_savings_goals():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM savings_goals
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


def add_savings(goal_id, amount):
    amount = float(amount)

    if amount <= 0:
        raise ValueError("Savings amount must be greater than zero.")

    with get_connection() as connection:
        goal = connection.execute("""
            SELECT target_cents, saved_cents
            FROM savings_goals
            WHERE id = ?
        """, (goal_id,)).fetchone()

        if goal is None:
            raise ValueError("Savings goal not found.")

        new_saved = goal["saved_cents"] + round(amount * 100)

        connection.execute("""
            UPDATE savings_goals
            SET saved_cents = ?
            WHERE id = ?
        """, (new_saved, goal_id))


def delete_savings_goal(goal_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM savings_goals WHERE id = ?",
            (goal_id,)
        )


if __name__ == "__main__":
    initialize_database()
    print("FinSight database is ready.")
    print(f"Database location: {DATABASE_PATH}")