import streamlit as st
# Importing all your hard work from database.py!
from database import init_db, get_all_expenses, add_amount_to_db, delete_expense_from_db, update_expense_in_db

# 1. Page Config
st.set_page_config(page_title="Expense Tracker", page_icon="💳", layout="wide")

# 2. Custom CSS for the Mocha Glassmorphism Theme
background_css = """
<style>
/* Gradient background from Beige to Chocolate */
.stApp {
    background: linear-gradient(135deg, #F5F5DC 0%, #A0522D 50%, #3E1F0F 100%);
    background-size: cover;
    background-attachment: fixed;
}

/* Glassmorphism box */
.block-container {
    background: rgba(40, 20, 10, 0.65);
    backdrop-filter: blur(10px);
    padding: 2rem;
    border-radius: 15px;
    color: #F5F5DC; 
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: rgba(62, 31, 15, 0.8);
}
</style>
"""
st.markdown(background_css, unsafe_allow_html=True)

# 3. Initialize DB and Fetch Data
init_db()
expenses = get_all_expenses()

# ==========================================
# SIDEBAR: ADD, EDIT, DELETE CONTROLS
# ==========================================
with st.sidebar:
    st.header("➕ Add New Expense")
    with st.form("add_expense_form", clear_on_submit=True):
        new_amount = st.number_input("Amount (₹)", min_value=1, step=100)
        new_category = st.text_input("Category (e.g., Food, Travel)")
        submit_add = st.form_submit_button("Add Expense")
        
        if submit_add:
            if new_category.strip() == "":
                st.error("Category cannot be empty!")
            else:
                add_amount_to_db(new_amount, new_category)
                st.rerun()
                
    st.markdown("---")
    
    # EDIT & DELETE SECTION
    st.header("⚙️ Manage Expenses")
    if expenses:
        # Create a dictionary to easily map selectbox strings to expense data
        expense_options = {f"₹{e['amount']} - {e['category']} (ID: {e['id']})": e for e in expenses}
        
        # Dropdown to select an expense
        selected_option = st.selectbox("Select an expense:", list(expense_options.keys()))
        selected_expense = expense_options[selected_option]
        
        with st.form("manage_expense_form"):
            st.write("Edit Details:")
            edit_amount = st.number_input("New Amount (₹)", value=int(selected_expense["amount"]), min_value=1, step=100)
            edit_category = st.text_input("New Category", value=selected_expense["category"])
            
            # Put buttons side by side
            col1, col2 = st.columns(2)
            with col1:
                submit_update = st.form_submit_button("💾 Update")
            with col2:
                submit_delete = st.form_submit_button("🗑️ Delete")
                
            if submit_update:
                if edit_category.strip() == "":
                    st.error("Category cannot be empty!")
                else:
                    update_expense_in_db(selected_expense["id"], edit_amount, edit_category)
                    st.rerun()
                    
            if submit_delete:
                delete_expense_from_db(selected_expense["id"])
                st.rerun()
    else:
        st.info("No expenses to manage yet.")

# ==========================================
# MAIN PAGE: DASHBOARD & ANALYTICS
# ==========================================
st.title("💸 My Expense Tracker")
st.markdown("---")

if expenses:
    # Calculate totals
    total_amount = sum(expense["amount"] for expense in expenses)
    
    # Metric Cards
    colA, colB = st.columns(2)
    with colA:
        st.metric(label="Total Spent", value=f"₹ {total_amount}")
    with colB:
        st.metric(label="Total Transactions", value=f"{len(expenses)}")
        
    st.markdown("---")
    
    # Visual Analytics (Bar Chart)
    st.markdown("### 📊 Expense Breakdown")
    category_totals = {}
    for exp in expenses:
        cat = exp["category"]
        category_totals[cat] = category_totals.get(cat, 0) + exp["amount"]
        
    st.bar_chart(category_totals)
    st.markdown("---")
    
    # Data Table
    st.markdown("### 📋 Transaction History")
    st.dataframe(
        expenses, 
        use_container_width=True,
        hide_index=True,
        column_config={
            "id": None, 
            "amount": st.column_config.NumberColumn("Amount", format="₹ %d"),
            "category": "Category"
        }
    )
else:
    st.info("Your dashboard is empty. Add an expense from the sidebar to get started!")