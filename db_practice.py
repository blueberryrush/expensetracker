import sqlite3

# 1. Connect to a database file (this will create practice.db in your folder)
conn = sqlite3.connect("practice.db")

# 2. Create a cursor (our SQL robot)
cursor = conn.cursor()

# 3. Write our first SQL command: Create a table
# A table is like an Excel sheet. We define the columns: id, amount, and category.
cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount INTEGER,
        category TEXT
    )
""")

# 4. Insert some dummy data
cursor.execute("INSERT INTO expenses (amount, category) VALUES (300, 'Food')")
cursor.execute("INSERT INTO expenses (amount, category) VALUES (700, 'Travel')")

# 5. Save (commit) the changes
conn.commit()

print("Database created and data inserted!")
data = cursor.execute("SELECT * FROM expenses").fetchall()
# --- YOUR TURN ---
# 6. How do we get the data back out?
# Use cursor.execute() with the SQL command "SELECT * FROM expenses"
# Then use .fetchall() to grab the results and print them.