from storage import load_data, save_data

from database import init_db, get_all_expenses, add_amount_to_db, delete_expense_from_db, update_expense_in_db

init_db()

def build_category_totals(expenses):
    totals = {}
    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]
        totals[category] = totals.get(category, 0) + amount
    return totals

def get_valid_amount():
    while True:
        try:
            amount = (int(input("Enter the amount: ")))
            if amount<=0:
                print("Amount must be greater than zero. Please try again.")
                continue
            return amount
        except ValueError:
            print("Invalid input. Please enter a number.")

def get_valid_category():
    while True:
        category = input("Enter the category: ")
        if category.strip():
            return category.strip()
        else:
            print("Category cannot be empty. Please try again.")
            
def add_expense(expenses, category_totals):
    print("You selected to add expense.")
    
    amount = get_valid_amount()
    category = get_valid_category()

    new_id = add_amount_to_db(amount, category)
    expenses.append({
        "id": new_id,
        "amount": amount,
        "category": category
    })
    category_totals[category] = category_totals.get(category, 0) + amount

def view_expense(expenses, category_totals):
    if not expenses:
        print("No expenses recorded yet.")
    else:
        print("You selected view expense.")
    
        for index, expense in enumerate(expenses,start = 1):
            print(index, ". ₹", expense["amount"], "-",expense["category"])
    
        print("Total expense: ₹", sum(expense["amount"] for expense in expenses))
        print("\nCategory-wise totals:")
        for category, total in category_totals.items():
            print(f"- {category}: ₹{total}")

def delete_expense(expenses, category_totals):
    if not expenses:
        print("No expenses recorded yet.")
        return
    for index, expense in enumerate(expenses, start=1):
        print(index, ". ₹", expense["amount"], "-", expense["category"])
    while True:
        try:
            choice = int(input("Enter the expense number to delete: "))
            if choice < 1 or choice > len(expenses):
                raise IndexError
            index = choice - 1
            deleted_expense = expenses.pop(index)
            expense_id = deleted_expense["id"]
            delete_expense_from_db(expense_id)
            deleted_category = deleted_expense["category"]
            category_totals[deleted_category] -= deleted_expense["amount"]
            print("Deleted ₹", deleted_expense["amount"], "-", deleted_category)
            break
        except (ValueError, IndexError):
            print("Invalid input. Please enter a valid expense number.")

def edit_expense(expenses, category_totals):
    if not expenses:
        print("No expenses recorded yet.")
        return
    for index,expense in enumerate(expenses,start=1):
        print(index,". ₹",expense["amount"],"-",expense["category"])
    while True:
        try:
            choice = int(input("Enter the expense number to edit: "))
            if choice <1 or choice > len(expenses):
                raise IndexError
            index = choice -1
            expense_to_edit = expenses[index]
            old_amount = expense_to_edit["amount"]
            old_category = expense_to_edit["category"]
            break
        except (ValueError, IndexError):
            print("Invalid input. Please enter a valid expense number.")
    new_amount = get_valid_amount()
    new_category = get_valid_category()
    expense_to_edit["amount"] = new_amount
    expense_to_edit["category"] = new_category
    expense_id = expense_to_edit["id"]
    update_expense_in_db(expense_id, new_amount, new_category)
    category_totals[old_category] -= old_amount
    category_totals[new_category] = category_totals.get(new_category,0)+new_amount
    print("Edited ₹", old_amount, "-", old_category, "to ₹", new_amount)
        
expenses = get_all_expenses()
category_totals = build_category_totals(expenses)

while True:
    print("====EXPENSE TRACKER====")
    print()
    print("1. Add Expense")
    print("2. View Expense")
    print("3. Delete Expense")
    print("4. Edit expense")
    print("5. Exit")
    print()

    try:
        a = int(input("Enter your choice: "))
    except ValueError:
        print("Invalid input. Please enter a number.")
        continue

    if a==1:
        add_expense(expenses, category_totals)
    elif a==2:
        view_expense(expenses, category_totals)
    elif a==3:
        delete_expense(expenses, category_totals)
    elif a==4:
        edit_expense(expenses, category_totals)
    elif a==5:
        print("Goodbyee!!")
        break
    else:
        print("Invalid choice. Please try again.")

