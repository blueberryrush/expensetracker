from datetime import date, datetime
from io import StringIO

import altair as alt
import pandas as pd
import streamlit as st

from database import (
    init_db,
    get_all_expenses,
    add_amount_to_db,
    delete_expense_from_db,
    update_expense_in_db,
)

st.set_page_config(
    page_title="Holy Expenses",
    page_icon=":material/account_balance_wallet:",
    layout="wide",
)

MONTHLY_BUDGET = 15_000
QUICK_CATEGORIES = ["Food", "Travel", "Rent", "Shopping", "Bills", "Health", "Other"]
CATEGORY_ART = {
    "Food": "🍽️",
    "Travel": "✈️",
    "Rent": "🏠",
    "Shopping": "🛍️",
    "Bills": "🧾",
    "Health": "🩺",
    "Other": "✨",
}


def category_label(name: str) -> str:
    icon = CATEGORY_ART.get(name, "📌")
    for key, art in CATEGORY_ART.items():
        if key.lower() in name.lower():
            icon = art
            break
    return f"{icon} {name}"


def parse_expense_date(value) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return date.today()


def show_money_flow_splash() -> None:
    st.session_state.setdefault("money_splash_shown", False)
    if st.session_state.money_splash_shown:
        return

    st.session_state.money_splash_shown = True
    st.html(
        """
        <style>
          #holy-money-splash {
            position: fixed;
            inset: 0;
            z-index: 99999;
            pointer-events: none;
            overflow: hidden;
            background: radial-gradient(
              ellipse at center,
              rgba(15, 118, 110, 0.18) 0%,
              rgba(238, 242, 246, 0.55) 55%,
              transparent 75%
            );
            animation: holySplashFade 2.8s ease-in forwards;
          }
          .holy-coin {
            position: absolute;
            bottom: -10%;
            font-size: 2.4rem;
            opacity: 0;
            animation-name: holyMoneyRise;
            animation-timing-function: ease-out;
            animation-fill-mode: forwards;
          }
          .holy-coin:nth-child(1)  { left: 8%;  animation-duration: 2.2s; animation-delay: 0.05s; }
          .holy-coin:nth-child(2)  { left: 18%; animation-duration: 2.5s; animation-delay: 0.18s; font-size: 1.8rem; }
          .holy-coin:nth-child(3)  { left: 28%; animation-duration: 2.1s; animation-delay: 0.08s; }
          .holy-coin:nth-child(4)  { left: 38%; animation-duration: 2.6s; animation-delay: 0.28s; font-size: 2rem; }
          .holy-coin:nth-child(5)  { left: 48%; animation-duration: 2.3s; animation-delay: 0.12s; font-size: 2.8rem; }
          .holy-coin:nth-child(6)  { left: 58%; animation-duration: 2.4s; animation-delay: 0.22s; }
          .holy-coin:nth-child(7)  { left: 68%; animation-duration: 2.0s; animation-delay: 0.15s; font-size: 1.9rem; }
          .holy-coin:nth-child(8)  { left: 78%; animation-duration: 2.5s; animation-delay: 0.30s; }
          .holy-coin:nth-child(9)  { left: 88%; animation-duration: 2.2s; animation-delay: 0.10s; font-size: 2.2rem; }
          .holy-coin:nth-child(10) { left: 42%; animation-duration: 2.7s; animation-delay: 0.35s; font-size: 1.7rem; }
          .holy-coin:nth-child(11) { left: 62%; animation-duration: 2.1s; animation-delay: 0.40s; }
          .holy-coin:nth-child(12) { left: 22%; animation-duration: 2.4s; animation-delay: 0.45s; font-size: 2.1rem; }
          @keyframes holyMoneyRise {
            0%   { transform: translateY(0) rotate(-12deg) scale(0.6); opacity: 0; }
            15%  { opacity: 1; }
            70%  { opacity: 1; }
            100% { transform: translateY(-115vh) rotate(18deg) scale(1.15); opacity: 0; }
          }
          @keyframes holySplashFade {
            0%, 75% { opacity: 1; visibility: visible; }
            100%    { opacity: 0; visibility: hidden; }
          }
        </style>
        <div id="holy-money-splash" aria-hidden="true">
          <span class="holy-coin">💸</span>
          <span class="holy-coin">💰</span>
          <span class="holy-coin">💵</span>
          <span class="holy-coin">💸</span>
          <span class="holy-coin">🤑</span>
          <span class="holy-coin">💰</span>
          <span class="holy-coin">💵</span>
          <span class="holy-coin">💸</span>
          <span class="holy-coin">💰</span>
          <span class="holy-coin">💵</span>
          <span class="holy-coin">💸</span>
          <span class="holy-coin">🤑</span>
        </div>
        """,
        width="content",
    )


def expenses_to_dataframe(expenses: list[dict]) -> pd.DataFrame:
    if not expenses:
        return pd.DataFrame(columns=["id", "amount", "category", "date"])
    df = pd.DataFrame(expenses)
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    return df


def build_category_pie(df: pd.DataFrame):
    pie_df = (
        df.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )
    pie_df["slice"] = pie_df["category"].map(category_label)
    pie_df["share"] = pie_df["amount"] / pie_df["amount"].sum()

    base = alt.Chart(pie_df).encode(
        theta=alt.Theta("amount:Q", stack=True),
        color=alt.Color(
            "slice:N",
            legend=alt.Legend(title="Category"),
            scale=alt.Scale(scheme="tealblues"),
        ),
        order=alt.Order("amount:Q", sort="descending"),
        tooltip=[
            alt.Tooltip("slice:N", title="Category"),
            alt.Tooltip("amount:Q", title="Spent (₹)", format=",.0f"),
            alt.Tooltip("share:Q", title="Share", format=".1%"),
        ],
    )
    arcs = base.mark_arc(outerRadius=140, innerRadius=55, stroke="#EEF2F6", strokeWidth=2)
    labels = base.mark_text(radius=165, size=18).encode(text="slice:N")
    return (arcs + labels).properties(height=360, title="Spending by category")


def build_month_chart(df: pd.DataFrame):
    month_df = df.copy()
    month_df["month"] = pd.to_datetime(month_df["date"]).dt.to_period("M").astype(str)
    month_totals = (
        month_df.groupby("month", as_index=False)["amount"]
        .sum()
        .sort_values("month")
    )
    chart = (
        alt.Chart(month_totals)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#0F766E")
        .encode(
            x=alt.X("month:N", title="Month", sort=None),
            y=alt.Y("amount:Q", title="Spent (₹)"),
            tooltip=[
                alt.Tooltip("month:N", title="Month"),
                alt.Tooltip("amount:Q", title="Spent (₹)", format=",.0f"),
            ],
        )
        .properties(height=320, title="Month-wise spendings")
    )
    return chart, month_totals


show_money_flow_splash()
init_db()
expenses = get_all_expenses()
df_all = expenses_to_dataframe(expenses)

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.header(":material/add_circle: Add expense")
    with st.form("add_expense_form", clear_on_submit=True, border=True):
        new_amount = st.number_input("Amount (₹)", min_value=1, step=100)
        new_category = st.text_input("Category", placeholder="e.g. Food, Travel")
        quick = st.pills("Quick pick", QUICK_CATEGORIES, selection_mode="single")
        new_date = st.date_input("Date", value=date.today())
        submit_add = st.form_submit_button(
            "Add expense", type="primary", icon=":material/add:"
        )

        if submit_add:
            category = new_category.strip() or (quick or "").strip()
            if not category:
                st.error("Category cannot be empty.")
            else:
                add_amount_to_db(new_amount, category, new_date)
                st.toast(f"Added ₹{new_amount} · {category}", icon="💸")
                st.rerun()

    st.subheader(":material/tune: Manage")
    if expenses:
        expense_options = {
            f"₹{e['amount']} — {e['category']} · {e['date']} (#{e['id']})": e
            for e in expenses
        }
        selected_option = st.selectbox(
            "Select an expense",
            list(expense_options.keys()),
            key="manage_select",
        )
        selected_expense = expense_options[selected_option]

        with st.form("manage_expense_form", border=True):
            edit_amount = st.number_input(
                "Amount (₹)",
                value=int(selected_expense["amount"]),
                min_value=1,
                step=100,
            )
            edit_category = st.text_input(
                "Category", value=selected_expense["category"]
            )
            edit_date = st.date_input(
                "Date",
                value=parse_expense_date(selected_expense["date"]),
            )
            col1, col2 = st.columns(2)
            with col1:
                submit_update = st.form_submit_button(
                    "Update", icon=":material/save:", width="stretch"
                )
            with col2:
                submit_delete = st.form_submit_button(
                    "Delete", icon=":material/delete:", width="stretch"
                )

            if submit_update:
                if not edit_category.strip():
                    st.error("Category cannot be empty.")
                else:
                    update_expense_in_db(
                        selected_expense["id"],
                        edit_amount,
                        edit_category.strip(),
                        edit_date,
                    )
                    st.toast("Expense updated", icon="✅")
                    st.rerun()

            if submit_delete:
                delete_expense_from_db(selected_expense["id"])
                st.toast("Expense deleted", icon="🗑️")
                st.rerun()
    else:
        st.caption("No expenses to manage yet.")

# ==========================================
# MAIN
# ==========================================
st.title("Holy Expenses")
st.caption("Track spending with dates, budgets, and clear category insights.")

if df_all.empty:
    st.info(
        "Your dashboard is empty. Add an expense from the sidebar to get started.",
        icon=":material/info:",
    )
    st.stop()

today = date.today()
this_month_mask = df_all["date"].apply(
    lambda d: d is not pd.NaT and d.year == today.year and d.month == today.month
)
spent_this_month = int(df_all.loc[this_month_mask, "amount"].sum())
budget_ratio = min(spent_this_month / MONTHLY_BUDGET, 1.0) if MONTHLY_BUDGET else 0.0

st.subheader(":material/savings: Monthly budget")
budget_cols = st.columns([3, 1])
with budget_cols[0]:
    st.progress(
        budget_ratio,
        text=f"₹{spent_this_month:,} of ₹{MONTHLY_BUDGET:,} used this month",
    )
with budget_cols[1]:
    remaining = MONTHLY_BUDGET - spent_this_month
    if remaining >= 0:
        st.metric("Left", f"₹ {remaining:,}")
    else:
        st.metric("Over budget", f"₹ {abs(remaining):,}")

# Search & filters
st.subheader(":material/filter_alt: Search & filters")
filter_row = st.container(horizontal=True, vertical_alignment="bottom")
with filter_row:
    search_query = st.text_input(
        "Search category",
        placeholder="Type a category name…",
        key="category_search",
    )
    time_scope = st.segmented_control(
        "Date range",
        ["This Month", "All Time"],
        default="All Time",
        key="time_scope",
    )
    sort_mode = st.segmented_control(
        "Sort",
        ["Newest", "Highest", "Lowest", "A–Z"],
        default="Newest",
        key="sort_mode",
    )

filtered_df = df_all.copy()
if time_scope == "This Month":
    filtered_df = filtered_df.loc[this_month_mask].copy()

if search_query.strip():
    needle = search_query.strip().lower()
    filtered_df = filtered_df[
        filtered_df["category"].str.lower().str.contains(needle, na=False)
    ]

if sort_mode == "Highest":
    filtered_df = filtered_df.sort_values("amount", ascending=False)
elif sort_mode == "Lowest":
    filtered_df = filtered_df.sort_values("amount", ascending=True)
elif sort_mode == "A–Z":
    filtered_df = filtered_df.sort_values("category", key=lambda s: s.str.lower())
else:
    filtered_df = filtered_df.sort_values(["date", "id"], ascending=[False, False])

filtered_total = int(filtered_df["amount"].sum()) if not filtered_df.empty else 0
total_amount = int(df_all["amount"].sum())
avg_amount = total_amount // len(df_all) if len(df_all) else 0
top_category = (
    df_all.groupby("category")["amount"].sum().idxmax() if not df_all.empty else "—"
)

overview, history, insights = st.tabs(
    [
        ":material/dashboard: Overview",
        ":material/receipt_long: History",
        ":material/insights: Insights",
    ]
)

with overview:
    with st.container(horizontal=True):
        st.metric("Total spent", f"₹ {total_amount:,}", border=True)
        st.metric("Transactions", f"{len(df_all)}", border=True)
        st.metric("Average", f"₹ {avg_amount:,}", border=True)
        st.metric("Top category", top_category, border=True)

    st.caption(
        f"Showing {len(filtered_df)} of {len(df_all)} transactions · "
        f"filtered total ₹{filtered_total:,}"
    )

    chart_view = st.segmented_control(
        "Chart view",
        ["Category pie", "Category bars", "Month-wise"],
        default="Category pie",
        key="chart_view",
    )

    with st.container(border=True):
        if filtered_df.empty:
            st.caption("No data for the selected filters.")
        elif chart_view == "Category pie":
            st.altair_chart(build_category_pie(filtered_df), width="stretch")
            st.caption(
                "Each slice is labeled with a category drawing "
                "(food, travel, rent, and so on)."
            )
        elif chart_view == "Category bars":
            bar_df = (
                filtered_df.groupby("category", as_index=False)["amount"]
                .sum()
                .sort_values("amount", ascending=False)
            )
            bar_df["label"] = bar_df["category"].map(category_label)
            st.bar_chart(bar_df, x="label", y="amount", color="#0F766E")
        else:
            month_chart, month_totals = build_month_chart(filtered_df)
            st.altair_chart(month_chart, width="stretch")
            st.dataframe(
                month_totals.rename(columns={"month": "Month", "amount": "Spent (₹)"}),
                hide_index=True,
                width="stretch",
                column_config={
                    "Spent (₹)": st.column_config.NumberColumn(format="₹ %d"),
                },
            )

with history:
    st.subheader("Transaction history")
    export_df = filtered_df.copy()
    if not export_df.empty:
        export_df["date"] = export_df["date"].astype(str)
        csv_buffer = StringIO()
        export_df[["id", "date", "category", "amount"]].to_csv(csv_buffer, index=False)
        st.download_button(
            label="Download CSV",
            data=csv_buffer.getvalue(),
            file_name=f"holy_expenses_{today.isoformat()}.csv",
            mime="text/csv",
            icon=":material/download:",
        )

    if filtered_df.empty:
        st.warning("No transactions match your filters.", icon=":material/filter_alt:")
    else:
        display_df = filtered_df.copy()
        display_df["category"] = display_df["category"].map(category_label)
        st.dataframe(
            display_df,
            hide_index=True,
            width="stretch",
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "amount": st.column_config.NumberColumn("Amount", format="₹ %d"),
                "category": "Category",
                "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
            },
        )

with insights:
    st.subheader("Spending share")
    scope_df = filtered_df if not filtered_df.empty else df_all
    scope_total = int(scope_df["amount"].sum())
    category_totals = scope_df.groupby("category")["amount"].sum().sort_values(
        ascending=False
    )
    rows = []
    for cat, tot in category_totals.items():
        share = round(100 * tot / scope_total, 1) if scope_total else 0
        rows.append(
            {
                "Category": category_label(cat),
                "Amount": int(tot),
                "Share %": share,
            }
        )

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch",
        column_config={
            "Amount": st.column_config.NumberColumn("Amount", format="₹ %d"),
            "Share %": st.column_config.ProgressColumn(
                "Share %",
                min_value=0,
                max_value=100,
                format="%.1f%%",
            ),
        },
    )

    if len(category_totals) >= 2:
        biggest = category_totals.iloc[0]
        smallest = category_totals.iloc[-1]
        st.caption(
            f"Your highest category is {biggest / smallest:.1f}× your lowest "
            "in the current filter view."
        )
