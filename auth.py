
import streamlit as st
import csv
import os
import hashlib
import secrets
import hmac

USER_FILE = "users.csv"


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()


def get_users():
    if not os.path.exists(USER_FILE):
        return []

    with open(USER_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_user(username, password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    file_exists = os.path.exists(USER_FILE)

    with open(USER_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["username", "salt", "password_hash"]
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "username": username,
            "salt": salt,
            "password_hash": password_hash
        })


def auth_screen():

    st.title("💰 Smart Expense Analyzer")
    st.subheader("Welcome! Manage your money smartly.")

    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        st.subheader("Login to your account")

        with st.form("login_form"):
            username = st.text_input("Username or Email").strip().lower()
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login")

            if login_button:
                users = get_users()

                user = next(
                    (u for u in users if u["username"] == username),
                    None
                )

                if user:
                    entered_hash = hash_password(password, user["salt"])

                    if hmac.compare_digest(
                        entered_hash, user["password_hash"]
                    ):
                        st.session_state.authenticated = True
                        st.session_state.username = username
                        st.rerun()
                    else:
                        st.error("Incorrect password.")
                else:
                    st.error("Account not found. Please sign up.")

    with signup_tab:
        st.subheader("Create a new account")

        with st.form("signup_form"):
            new_username = st.text_input("Create Username or Email").strip().lower()
            new_password = st.text_input(
                "Create Password", type="password"
            )
            confirm_password = st.text_input(
                "Confirm Password", type="password"
            )
            signup_button = st.form_submit_button("Create Account")

            if signup_button:
                users = get_users()

                if not new_username or not new_password:
                    st.error("Please fill in all fields.")

                elif len(new_password) < 8:
                    st.error("Password must contain at least 8 characters.")

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                elif any(u["username"] == new_username for u in users):
                    st.error("This username already exists.")

                else:
                    save_user(new_username, new_password)
                    st.session_state.authenticated = True
                    st.session_state.username = new_username
                    st.success("Account created successfully!")
                    st.rerun()
