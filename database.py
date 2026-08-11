import sqlite3

def init_db():
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount INTEGER,
            category TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_amount_to_db(amount, category):
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO expenses (amount, category) VALUES (?, ?)", (amount, category))
    new_id = cursor.lastrowid  # Get the ID of the newly inserted expense
    conn.commit()
    conn.close()
    return new_id

def get_all_expenses():
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    data = cursor.execute("SELECT * FROM expenses")
    rows = data.fetchall()
    conn.close()
    expenses_list = []
    for row in rows:
        data_dict = {
            "id": row[0],
            "amount": row[1],
            "category": row[2]
        }
        expenses_list.append(data_dict)
    return expenses_list

def delete_expense_from_db(expense_id):
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    DELETE_QUERY = "DELETE FROM expenses WHERE id = ?"
    cursor.execute(DELETE_QUERY, (expense_id,))
    conn.commit()
    conn.close()

def update_expense_in_db(expense_id, new_amount, new_category):
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    UPDATE_QUERY = "UPDATE expenses SET amount = ?, category = ? WHERE id = ?"
    cursor.execute(UPDATE_QUERY, (new_amount, new_category, expense_id))
    conn.commit()
    conn.close()