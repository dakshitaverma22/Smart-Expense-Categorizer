
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from google import genai
import os

st.set_page_config(
    page_title="Smart Expense Categorizer",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Smart Expense Categorizer")
st.caption("AI Powered Personal Expense Management System")

FILE = "smart_expenses.csv"

if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(
        columns=["Expense", "AI Analysis"]
    )

st.sidebar.header("AI Settings")
api_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password"
)

menu = st.sidebar.selectbox(
    "Choose Feature",
    [
        "Dashboard",
        "Add Expense",
        "Expense History",
        "AI Saving Suggestions"
    ]
)

if menu == "Dashboard":

    st.subheader("Expense Dashboard")

    if len(df) > 0:

        amounts = pd.to_numeric(
            df["Expense"].str.extract(
                r'(\d+(?:\.\d+)?)'
            )[0],
            errors="coerce"
        ).fillna(0)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Spending", f"₹{amounts.sum():,.2f}")
        col2.metric("Transactions", len(df))
        col3.metric(
            "Average Expense",
            f"₹{amounts.mean():,.2f}"
        )

        st.subheader("Expense Records")
        display_df = df.copy()
        display_df["Amount"] = amounts
        st.dataframe(display_df, use_container_width=True)

        st.subheader("Spending Chart")

        fig, ax = plt.subplots()
        amounts.plot(kind="bar", ax=ax)
        ax.set_ylabel("Amount (₹)")
        ax.set_xlabel("Transaction")
        st.pyplot(fig)

    else:
        st.info("No expenses added yet.")

elif menu == "Add Expense":

    st.subheader("Add New Expense")

    expense = st.text_input(
        "Describe your expense",
        placeholder="Example: I spent 250 rupees on lunch"
    )

    if st.button("Analyze & Save Expense"):

        if not api_key:
            st.error("Please enter your Gemini API Key.")

        elif not expense:
            st.warning("Please enter an expense.")

        else:
            try:
                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"""
                    Analyze this expense: {expense}

                    Give:
                    Category:
                    Amount:
                    Description:
                    Spending Type (Need or Want):
                    """
                )

                analysis = response.text

                new_row = pd.DataFrame([{
                    "Expense": expense,
                    "AI Analysis": analysis
                }])

                df = pd.concat(
                    [df, new_row],
                    ignore_index=True
                )

                df.to_csv(FILE, index=False)

                st.success("Expense saved successfully!")
                st.write(analysis)

            except Exception as e:
                st.error(f"Error: {e}")

elif menu == "Expense History":

    st.subheader("All Expense Records")

    if len(df) > 0:

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download CSV Report",
            df.to_csv(index=False),
            "Smart_Expense_Report.csv",
            "text/csv"
        )

        excel_file = "Smart_Expense_Report.xlsx"
        df.to_excel(excel_file, index=False)

        with open(excel_file, "rb") as file:
            st.download_button(
                "Download Excel Report",
                file,
                excel_file
            )

    else:
        st.info("No records available.")

elif menu == "AI Saving Suggestions":

    st.subheader("AI Smart Saving Advisor")

    if st.button("Generate Saving Suggestions"):

        if not api_key:
            st.error("Enter your Gemini API Key first.")

        elif len(df) == 0:
            st.warning("Add expenses first.")

        else:
            try:
                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"""
                    Analyze these expense records:
                    {df.to_string(index=False)}

                    Suggest practical budgeting improvements.
                    Identify spending patterns and possible savings.
                    Keep suggestions educational and realistic.
                    """
                )

                st.write(response.text)

            except Exception as e:
                st.error(f"Error: {e}")

st.sidebar.markdown("---")
st.sidebar.caption("Smart Expense Categorizer | AI Project")


elif menu == "Monthly Budget":

    st.subheader("Monthly Budget Tracker")

    budget = st.number_input(
        "Set Monthly Budget (₹)",
        min_value=0,
        value=10000
    )

    if len(df) > 0:

        amounts = pd.to_numeric(
            df["Expense"].str.extract(
                r'(\d+(?:\.\d+)?)'
            )[0],
            errors="coerce"
        ).fillna(0)

        total = amounts.sum()
        remaining = budget - total

        st.metric("Total Spending", f"₹{total:,.2f}")
        st.metric("Remaining Budget", f"₹{remaining:,.2f}")

        if budget > 0:
            st.progress(min(total / budget, 1.0))

        if remaining < 0:
            st.warning("Budget exceeded!")
        else:
            st.success("You are within budget!")

    else:
        st.info("Add expenses first.")

    st.subheader("📅 Monthly Budget Tracker")

    budget = st.number_input(
        "Set Your Monthly Budget (₹)",
        min_value=0,
        value=10000,
        step=500
    )

    if len(df) > 0:

        amounts = pd.to_numeric(
            df["Expense"].str.extract(
                r'(\d+(?:\.\d+)?)'
            )[0],
            errors="coerce"
        ).fillna(0)

        total_spent = amounts.sum()
        remaining = budget - total_spent

        st.metric("Monthly Budget", f"₹{budget:,.2f}")
        st.metric("Total Spent", f"₹{total_spent:,.2f}")
        st.metric("Remaining Budget", f"₹{remaining:,.2f}")

        progress = min(total_spent / budget, 1.0) if budget > 0 else 0

        st.progress(progress)

        if remaining < 0:
            st.warning("You have exceeded your budget!")
        else:
            st.success("You are within your budget!")

    else:
        st.info("Add expenses to track your budget.")
