
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from datetime import date
import os
import json
from auth import auth_screen

# -------------------------------
# 1. PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Smart Expense Analyzer",
    page_icon="💰",
    layout="wide"

)

st.markdown("""
<style>

/* Main website background */
.stApp {
    background-color: #E9EDF3;
    color: #171B24;
}

/* Main content */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #111827;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Headings */
h1, h2, h3 {
    color: #111827;
    font-weight: 700;
}

/* Input boxes */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #171B24 !important;
    color: #FFFFFF !important;
    border: 1px solid #374151 !important;
    border-radius: 8px !important;
}

/* Input placeholder */
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #D1D5DB !important;
}

/* Input labels */
.stTextInput label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stTextArea label {
    color: #171B24 !important;
    font-weight: 600;
}

/* Dropdown */
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #171B24;
    color: #FFFFFF;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    font-weight: 600;
}

/* Button hover */
.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #1D4ED8;
    color: #FFFFFF;
    border: none;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #D1D5DB;
}

/* Data tables */
div[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Login and Sign Up Tabs */
/* Login and Sign Up Tabs - Visibility Fix */

.stTabs [data-baseweb="tab-list"] {
    background-color: #FFFFFF !important;
}

.stTabs [data-baseweb="tab"] {
    color: #171B24 !important;
    background-color: #FFFFFF !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

.stTabs [data-baseweb="tab"] * {
    color: #171B24 !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: #DBEAFE !important;
    color: #1D4ED8 !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] * {
    color: #1D4ED8 !important;
}

.stTabs [data-baseweb="tab"]:hover,
.stTabs [data-baseweb="tab"]:focus {
    color: #1D4ED8 !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: #2563EB !important;
}

/* Success and warning */
div[data-testid="stAlert"] {
    border-radius: 10px;
}
/* Dashboard metric text */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D1D5DB !important;
}

div[data-testid="stMetric"] label {
    color: #111827 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 700 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #15803D !important;
}

/* Make progress percentage readable */
div[data-testid="stProgress"] {
    color: #111827 !important;
}
</style>
""", unsafe_allow_html=True)

# Login and registration system
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.get("authenticated", False):
    auth_screen()
    st.stop()

# Separate expense file for each user
FILE = f"expenses_{st.session_state.username}.csv"
BUDGET_FILE = "budgets.json"


def load_user_budget(username):
    if not os.path.exists(BUDGET_FILE):
        return 10000

    try:
        with open(BUDGET_FILE, "r") as file:
            budgets = json.load(file)

        return int(budgets.get(username, 10000))

    except (json.JSONDecodeError, ValueError, OSError):
        return 10000


def save_user_budget(username, amount):
    budgets = {}

    if os.path.exists(BUDGET_FILE):
        try:
            with open(BUDGET_FILE, "r") as file:
                budgets = json.load(file)
        except (json.JSONDecodeError, OSError):
            budgets = {}

    budgets[username] = int(amount)

    with open(BUDGET_FILE, "w") as file:
        json.dump(budgets, file, indent=4)

# Logout button
with st.sidebar:
    st.write(f"Welcome, {st.session_state.username}!")

    if st.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.rerun()

CATEGORIES = [
    "Food", "Travel", "Shopping",
    "Education", "Bills", "Other"
]


# -------------------------------
# 2. READ EXPENSE DATA
# -------------------------------

def load_data():
    if not os.path.exists(FILE):
        pd.DataFrame(
            columns=["Date", "Category", "Amount", "Description"]
        ).to_csv(FILE, index=False)

    df = pd.read_csv(FILE)

    if df.empty:
        return df

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )
    df["Amount"] = pd.to_numeric(
        df["Amount"], errors="coerce"
    )

    df = df.dropna(
        subset=["Date", "Amount"]
    )

    return df


# -------------------------------
# 3. WEBSITE HEADER
# -------------------------------

st.title("💰 Smart Personal Expense Analyzer")

st.write(
    "Manage, analyze and predict your personal expenses "
    "using Python and Machine Learning."
)

df = load_data()


# -------------------------------
# 4. SIDEBAR NAVIGATION
# -------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a page",
    [
        "Dashboard",
        "Add Expense",
        "View Expenses",
        "Reports & Prediction"
    ]
)

username = st.session_state.username

budget_key = f"monthly_budget_{username}"

if budget_key not in st.session_state:
    st.session_state[budget_key] = load_user_budget(username)

username = st.session_state.username

budget_key = f"monthly_budget_{username}"

if budget_key not in st.session_state:
    st.session_state[budget_key] = load_user_budget(username)

budget = st.sidebar.number_input(
    "Monthly Budget (Rs.)",
    min_value=0,
    step=500,
    key=budget_key
)

save_user_budget(username, budget)


# -------------------------------
# 5. DASHBOARD
# -------------------------------


if page == "Dashboard":

    st.title("Dashboard")
    st.caption("Your money. Your insights. Your control.")

    if df.empty:
        st.info("No expenses available. Add your first expense!")
    else:
        # Current month calculation
        current_month = pd.Period(date.today(), freq="M")

        monthly_total = df.loc[
            df["Date"].dt.to_period("M") == current_month,
            "Amount"
        ].sum()

        total = df["Amount"].sum()

        remaining = budget - monthly_total

        usage = (
            monthly_total / budget
            if budget > 0 else 0
        )

        average = df["Amount"].mean()

        # Dashboard KPI Cards
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "TOTAL EXPENSES",
            f"₹{total:,.0f}"
        )

        col2.metric(
            "MONTHLY EXPENSES",
            f"₹{monthly_total:,.0f}"
        )

        col3.metric(
            "REMAINING BUDGET",
            f"₹{remaining:,.0f}"
        )

        col4.metric(
            "BUDGET USED",
            f"{usage * 100:.1f}%"
        )

        st.divider()

        # Budget progress
        st.subheader("Monthly Budget Overview")

        st.progress(min(max(float(usage), 0.0), 1.0))

        if remaining < 0:
            st.error(
                f"Budget exceeded by ₹{abs(remaining):,.2f}"
            )
        elif usage >= 0.8:
            st.warning(
                "You have used 80% or more of your monthly budget."
            )
        else:
            st.success(
                f"You have ₹{remaining:,.2f} remaining."
            )

        st.divider()

        # Monthly expense chart
        left, right = st.columns(2)

        with left:
            st.subheader("Monthly Spending")

            monthly_data = df.groupby(
                df["Date"].dt.to_period("M")
            )["Amount"].sum()

            monthly_data.index = monthly_data.index.astype(str)

            st.bar_chart(
                monthly_data,
                color="#2563EB"
            )

        # Category chart
        with right:
            st.subheader("Category-wise Spending")

            category_data = df.groupby(
                "Category"
            )["Amount"].sum().sort_values(
                ascending=False
            )

            fig, ax = plt.subplots(figsize=(6, 4))

            colors = [
                "#2563EB",
                "#16A34A",
                "#E90101",
                "#64748B",
                "#000000",
                "#7EAEE5"
            ]

            ax.pie(
                category_data.values,
                labels=category_data.index,
                autopct="%1.1f%%",
                colors=colors[:len(category_data)],
                startangle=90
            )

            ax.set_title("Expense Distribution")

            st.pyplot(fig)
            plt.close(fig)

        st.divider()

        # Recent transactions
        st.subheader("Recent Transactions")

        recent = df.sort_values(
            "Date",
            ascending=False
        ).head(5)

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Average recorded transaction: ₹{average:,.2f}"
        )


# -------------------------------
# 6. ADD EXPENSE
# -------------------------------

elif page == "Add Expense":

    st.header("Add New Expense")

    with st.form("expense_form"):

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        category = st.selectbox(
            "Select Category",
            CATEGORIES
        )

        amount = st.number_input(
            "Amount (Rs.)",
            min_value=0.0,
            step=10.0
        )

        description = st.text_input(
            "Description"
        )

        submitted = st.form_submit_button(
            "Save Expense"
        )

        if submitted:

            if amount <= 0:
                st.error("Enter an amount greater than zero.")

            else:
                new_data = pd.DataFrame([{
                    "Date": expense_date.strftime("%Y-%m-%d"),
                    "Category": category,
                    "Amount": amount,
                    "Description": description
                }])

                new_data.to_csv(
                    FILE,
                    mode="a",
                    header=not os.path.exists(FILE)
                    or os.path.getsize(FILE) == 0,
                    index=False
                )

                st.success("Expense added successfully!")
                st.rerun()


# -------------------------------
# 7. VIEW EXPENSES
# -------------------------------

elif page == "View Expenses":
    st.header("All Expense Records")

    if df.empty:
        st.info("No records found.")

    else:
        df = df.reset_index(drop=True)
        df["ID"] = df.index + 1

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Edit or Delete Expense")

        expense_id = st.selectbox(
            "Select Expense ID",
            df["ID"].tolist()
        )

        selected = df[df["ID"] == expense_id].iloc[0]

        st.write("Selected Expense Details")

        with st.form("edit_expense_form"):
            edit_date = st.date_input(
                "Date",
                value=selected["Date"].date()
            )

            edit_category = st.selectbox(
                "Category",
                CATEGORIES,
                index=CATEGORIES.index(selected["Category"])
                if selected["Category"] in CATEGORIES else 0
            )

            edit_amount = st.number_input(
                "Amount",
                min_value=0.0,
                value=float(selected["Amount"]),
                step=10.0
            )

            edit_description = st.text_input(
                "Description",
                value=str(selected["Description"])
            )

            update_button = st.form_submit_button("Update Expense")

            if update_button:
                if edit_amount <= 0:
                    st.error("Amount must be greater than zero.")
                else:
                    df.loc[expense_id - 1, "Date"] = pd.Timestamp(edit_date)
                    df.loc[expense_id - 1, "Category"] = edit_category
                    df.loc[expense_id - 1, "Amount"] = edit_amount
                    df.loc[expense_id - 1, "Description"] = edit_description

                    df[["Date", "Category", "Amount", "Description"]].to_csv(
                        FILE, index=False
                    )

                    st.success("Expense updated successfully!")
                    st.rerun()

        if st.button("Delete Selected Expense"):
            df = df[df["ID"] != expense_id]

            df[["Date", "Category", "Amount", "Description"]].to_csv(
                FILE, index=False
            )

            st.success("Expense deleted successfully!")
            st.rerun()

# -------------------------------
# 8. REPORTS AND VISUALIZATION
# -------------------------------

elif page == "Reports & Prediction":

    st.header("Expense Reports")

    if df.empty:
        st.info("Add expenses to generate reports.")

    else:
        category_data = df.groupby(
            "Category"
        )["Amount"].sum().sort_values(
            ascending=False
        )

        st.subheader("Category-wise Expenses")

        st.bar_chart(category_data)

        st.subheader("Expense Distribution")

        fig, ax = plt.subplots()

        ax.pie(
            category_data.values,
            labels=category_data.index,
            autopct="%1.1f%%"
        )

        ax.set_title("Category-wise Expense Distribution")

        st.pyplot(fig)
        plt.close(fig)

        # -------------------------------
        # 9. MACHINE LEARNING PREDICTION
        # -------------------------------

        st.divider()

        st.header("🤖 Machine Learning Prediction")

        monthly = df.groupby(
            df["Date"].dt.to_period("M")
        )["Amount"].sum().sort_index()

        if len(monthly) < 3:

            st.warning(
                "At least 3 months of expense data is required "
                "for prediction."
            )

        else:
            all_months = pd.period_range(
                start=monthly.index.min(),
                end=monthly.index.max(),
                freq="M"
            )

            monthly = monthly.reindex(
                all_months, fill_value=0
            )

            X = np.arange(
                len(monthly)
            ).reshape(-1, 1)

            y = monthly.values

            model = LinearRegression()

            model.fit(X, y)

            next_month = np.array([
                [len(monthly)]
            ])

            prediction = model.predict(
                next_month
            )[0]

            prediction = max(0, prediction)

            next_date = all_months[-1] + 1

            st.metric(
                "Predicted Next Month Expense",
                f"Rs. {prediction:,.2f}"
            )

            st.write(
                "Prediction Month:",
                str(next_date)
            )

            # Actual and predicted chart

            chart_data = pd.DataFrame({
                "Actual Expenses": y
            }, index=all_months.astype(str))

            chart_data.loc[
                str(next_date), "Actual Expenses"
            ] = np.nan

            chart_data["Predicted Expenses"] = np.nan

            chart_data.loc[
                str(next_date), "Predicted Expenses"
            ] = prediction

            st.line_chart(chart_data)

            st.caption(
                "Prediction is based on a basic Linear Regression "
                "model trained on historical monthly spending."
            )
