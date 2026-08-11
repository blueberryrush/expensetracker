import json
def save_data(expenses):
    with open("expenses.json", "w") as file:
        json.dump(expenses, file, indent=4)
    print("Data saved successfully!!")

def load_data():
    try:
        with open("expenses.json", "r") as file:
            return json.load(file) # Reads the file and gives back the list
    except FileNotFoundError:
        return []
