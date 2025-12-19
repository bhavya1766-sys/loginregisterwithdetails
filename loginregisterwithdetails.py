import streamlit as st
import pandas as pd
from supabase import create_client

# Supabase Configuration
SUPABASE_URL = "https://fbmqbxfutwdnkdkshzqg.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZibXFieGZ1dHdkbmtka3NoenFnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjYxMTI5NzgsImV4cCI6MjA4MTY4ODk3OH0.p9TxQrA2YAgpNDB-55ePbACcsur_FsOf_F1Hk_psF7U"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Session State
if "user" not in st.session_state:
    st.session_state.user = None

# Streamlit UI
st.title("HDFC BANK (Supabase)")

menu = ["LOGIN", "REGISTER", "VIEW"]
choice = st.sidebar.selectbox("Menu", menu)

#LOGIN
if choice == "LOGIN":
    st.subheader("Login")

    acc = int(st.number_input("Account Number", step=1))

    if st.button("Login"):
        data = supabase.table("emp").select("*").eq("account", acc).execute()

        if data.data:
            st.session_state.user = data.data[0]
            st.success("Login Successful")
        else:
            st.error("Invalid Account Number")

#HOME PAGE
if st.session_state.user:
    user = st.session_state.user
    st.subheader(f"Welcome {user['name']}")

    option = st.selectbox(
        "Choose Option",
        ["Check Balance", "Deposit", "Withdraw"]
    )

    # Check Balance
    if option == "Check Balance":
        st.info(f"Balance: ₹{user['balance']}")

    # Deposit
    if option == "Deposit":
        amt = st.number_input("Enter Amount", min_value=1)
        if st.button("Deposit"):
            new_bal = user["balance"] + amt
            supabase.table("emp").update(
                {"balance": new_bal}
            ).eq("account", user["account"]).execute()
            st.session_state.user["balance"] = new_bal
            st.success("Amount Deposited")

    # Withdraw
    if option == "Withdraw":
        amt = st.number_input("Enter Amount", min_value=1)
        if st.button("Withdraw"):
            if amt <= user["balance"]:
                new_bal = user["balance"] - amt
                supabase.table("emp").update(
                    {"balance": new_bal}
                ).eq("account", user["account"]).execute()
                st.session_state.user["balance"] = new_bal
                st.success("Amount Withdrawn")
            else:
                st.error("Insufficient Balance")

#REGISTER
if choice == "REGISTER":
    st.subheader("Register user")

    name = st.text_input("Enter Name")
    age = st.number_input("Age", min_value=18)
    account = int(st.number_input("Account Number"))
    bal = st.number_input("Balance", min_value=500)

    if st.button("Save"):
        supabase.table("emp").insert({
            "name": name,
            "age": age,
            "account": account,
            "balance": bal
        }).execute()
        st.success("User Added Successfully")

#VIEW
if choice == "VIEW":
    st.subheader("View user")
    data = supabase.table("emp").select("*").execute()
    df = pd.DataFrame(data.data)
    st.dataframe(df)
