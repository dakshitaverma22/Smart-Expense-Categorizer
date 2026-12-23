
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
        columns=["Date", "Expense", "AI Analysis"]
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
        "AI Saving Suggestions",
        "Monthly Budget"
    ]
)

if menu == "Dashboard":

    st.subheader("Expense Dashboard")

    if len(df) > 0:

        amounts = pd.to_numeric(
            df["Expense"].astype(str).str.extract(
                r'(\d+(?:\.\d+)?)'
            )[0],
            errors="coerce"
        ).fillna(0)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Spending", f"₹{amounts.sum():,.2f}")
        col2.metric("Transactions", len(df))
        col3.metric("Average Expense", f"₹{amounts.mean():,.2f}")

        st.dataframe(df, use_container_width=True)

        fig, ax = plt.subplots()
        amounts.plot(kind="bar", ax=ax)
        ax.set_ylabel("Amount (₹)")
        st.pyplot(fig)

    else:
        st.info("No expenses added yet.")

elif menu == "Add Expense":

    st.subheader("Add New Expense")

    expense = st.text_input(
        "Describe your expense",
        placeholder="I spent 250 rupees on lunch"
    )

    if st.button("Analyze & Save Expense"):

        if not api_key:
            st.error("Enter Gemini API Key.")

        elif not expense:
            st.warning("Enter an expense.")

        else:
            try:
                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"""
                    Analyze this expense: {expense}
                    Identify Category, Amount,
                    Description and Spending Type (Need or Want).
                    """
                )

                analysis = response.text

                new_row = pd.DataFrame([{
                    "Date": pd.Timestamp.today().strftime("%Y-%m-%d"),
                    "Expense": expense,
                    "AI Analysis": analysis
                }])

                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(FILE, index=False)

                st.success("Expense saved successfully!")
                st.write(analysis)

            except Exception as e:
                st.error(str(e))

elif menu == "Expense History":

    st.subheader("Expense History")

    if len(df) > 0:

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download CSV",
            df.to_csv(index=False),
            "Smart_Expense_Report.csv",
            "text/csv"
        )

        st.download_button(
            "Download Excel",
            df.to_excel("Smart_Expense_Report.xlsx", index=False) or open("Smart_Expense_Report.xlsx", "rb").read(),
            "Smart_Expense_Report.xlsx"
        )

    else:
        st.info("No records available.")

elif menu == "AI Saving Suggestions":

    st.subheader("AI Smart Saving Advisor")

    if st.button("Generate Saving Suggestions"):

        if not api_key:
            st.error("Enter Gemini API Key.")

        elif len(df) == 0:
            st.warning("Add expenses first.")

        else:
            try:
                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"Analyze these expenses and suggest practical saving tips: {df.to_string(index=False)}"
                )

                st.write(response.text)

            except Exception as e:
                st.error(str(e))

elif menu == "Monthly Budget":

    st.subheader("Monthly Budget Tracker")

    budget = st.number_input(
        "Set Monthly Budget (₹)",
        min_value=0,
        value=10000,
        step=500
    )

    if len(df) > 0:

        amounts = pd.to_numeric(
            df["Expense"].astype(str).str.extract(
                r'(\d+(?:\.\d+)?)'
            )[0],
            errors="coerce"
        ).fillna(0)

        total = amounts.sum()
        remaining = budget - total

        col1, col2, col3 = st.columns(3)

        col1.metric("Monthly Budget", f"₹{budget:,.2f}")
        col2.metric("Total Spent", f"₹{total:,.2f}")
        col3.metric("Remaining", f"₹{remaining:,.2f}")

        progress = min(total / budget, 1.0) if budget > 0 else 0
        st.progress(progress)

        if remaining < 0:
            st.warning("Budget exceeded!")
        else:
            st.success("You are within your budget!")

    else:
        st.info("Add expenses first.")

st.sidebar.markdown("---")
st.sidebar.caption("Smart Expense Categorizer | AI Project")

