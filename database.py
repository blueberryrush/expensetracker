import sqlite3
from datetime import date

DB_NAME = "expenses.db"


def _connect():
    return sqlite3.connect(DB_NAME)


def _table_columns(cursor):
    cursor.execute("PRAGMA table_info(expenses)")
    return {row[1] for row in cursor.fetchall()}


def init_db():
    """Create the expenses table and safely add a date column if missing."""
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount INTEGER,
            category TEXT,
            date TEXT
        )
        """
    )

    # Safe migration for existing databases created before the date column
    columns = _table_columns(cursor)
    if "date" not in columns:
        cursor.execute("ALTER TABLE expenses ADD COLUMN date TEXT")
        # Backfill older rows so filters and charts keep working
        cursor.execute(
            "UPDATE expenses SET date = ? WHERE date IS NULL OR date = ''",
            (date.today().isoformat(),),
        )

    conn.commit()
    conn.close()


def add_amount_to_db(amount, category, expense_date=None):
    if expense_date is None:
        expense_date = date.today()
    if hasattr(expense_date, "isoformat"):
        expense_date = expense_date.isoformat()

    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)",
        (amount, category, expense_date),
    )
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return new_id


def get_all_expenses():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, amount, category, date FROM expenses ORDER BY date DESC, id DESC"
    )
    rows = cursor.fetchall()
    conn.close()

    expenses_list = []
    for row in rows:
        expenses_list.append(
            {
                "id": row[0],
                "amount": row[1],
                "category": row[2],
                "date": row[3] or date.today().isoformat(),
            }
        )
    return expenses_list


def delete_expense_from_db(expense_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()


def update_expense_in_db(expense_id, new_amount, new_category, new_date=None):
    if new_date is None:
        new_date = date.today()
    if hasattr(new_date, "isoformat"):
        new_date = new_date.isoformat()

    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE expenses SET amount = ?, category = ?, date = ? WHERE id = ?",
        (new_amount, new_category, new_date, expense_id),
    )
    conn.commit()
    conn.close()
