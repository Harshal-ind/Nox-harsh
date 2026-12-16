
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from datetime import datetime
import os

FILE = "expenses.csv"
BUDGET = 10000

# 1. Create CSV file if it does not exist
def initialize_file():
    if not os.path.exists(FILE):
        df = pd.DataFrame(
            columns=["Date", "Category", "Amount", "Description"]
        )
        df.to_csv(FILE, index=False)


# 2. Add a new expense
def add_expense():
    date = input("Enter date (YYYY-MM-DD): ")

    try:
        datetime.strptime(date, "%Y-%m-%d")
        amount = float(input("Enter expense amount: "))

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

        print("Categories: Food, Travel, Shopping, Education, Bills, Other")
        category = input("Enter category: ").strip().title()

        allowed = [
            "Food", "Travel", "Shopping",
            "Education", "Bills", "Other"
        ]

        if category not in allowed:
            print("Invalid category!")
            return

        description = input("Enter description: ")

        new_data = pd.DataFrame([{
            "Date": date,
            "Category": category,
            "Amount": amount,
            "Description": description
        }])

        new_data.to_csv(FILE, mode="a",
                        header=False, index=False)

        print("Expense added successfully!")

    except ValueError:
        print("Please enter a valid date and amount.")


# 3. View all expenses
def view_expenses():
    df = pd.read_csv(FILE)

    if df.empty:
        print("No expenses recorded.")
    else:
        print(df.to_string(index=False))


# 4. Analyze expenses
def analyze_expenses():
    df = pd.read_csv(FILE)

    if df.empty:
        print("No data available.")
        return

    total = np.sum(df["Amount"])
    average = np.mean(df["Amount"])

    print("\n----- EXPENSE REPORT -----")
    print("Total Expenses: Rs.", round(total, 2))
    print("Average Expense: Rs.", round(average, 2))

    category_total = df.groupby(
        "Category"
    )["Amount"].sum().sort_values(ascending=False)

    print("\nCategory-wise Expenses:")
    print(category_total)

    print("\nHighest Spending Category:",
          category_total.idxmax())

    if total > BUDGET:
        print("Warning: Your spending has exceeded Rs.", BUDGET)
    else:
        print("You are within your demo budget.")

    # Pie chart
    category_total.plot(
        kind="pie", autopct="%1.1f%%",
        figsize=(7, 7)
    )
    plt.title("Expense Distribution")
    plt.ylabel("")
    plt.show()

    # Bar chart
    category_total.plot(
        kind="bar", figsize=(8, 5)
    )
    plt.title("Category-wise Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount (Rs.)")
    plt.tight_layout()
    plt.show()


# 5. Monthly expense prediction using ML
def predict_expenses():
    df = pd.read_csv(FILE)

    if df.empty:
        print("No expense data available.")
        return

    df["Date"] = pd.to_datetime(df["Date"])

    monthly = df.groupby(
        df["Date"].dt.to_period("M")
    )["Amount"].sum().sort_index()

    # Fill missing months with zero
    monthly = monthly.asfreq("M", fill_value=0)

    if len(monthly) < 3:
        print("At least 3 months of data required.")
        return

    # Convert monthly data into numerical values
    X = np.arange(len(monthly)).reshape(-1, 1)
    y = monthly.values

    # Train model
    model = LinearRegression()
    model.fit(X, y)

    # Predict next month
    next_month = np.array([[len(monthly)]])
    prediction = model.predict(next_month)[0]

    prediction = max(0, prediction)

    next_date = monthly.index[-1] + 1

    print("\n----- ML PREDICTION -----")
    print("Predicted Expense Month:", next_date)
    print("Predicted Expenses: Rs.", round(prediction, 2))

    # Display actual and predicted values
    plt.figure(figsize=(8, 5))
    plt.plot(
        monthly.index.astype(str), y,
        marker="o", label="Actual Expenses"
    )
    plt.scatter(
        [str(next_date)], [prediction],
        color="red", label="Predicted Expense"
    )

    plt.title("Monthly Expense Prediction")
    plt.xlabel("Month")
    plt.ylabel("Expenses (Rs.)")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.show()


# 6. Main menu
def main():
    initialize_file()

    while True:
        print("\n===== SMART PERSONAL EXPENSE ANALYZER =====")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Analyze Expenses")
        print("4. Predict Next Month Expense")
        print("5. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_expense()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            analyze_expenses()

        elif choice == "4":
            predict_expenses()

        elif choice == "5":
            print("Thank you for using Expense Analyzer!")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
