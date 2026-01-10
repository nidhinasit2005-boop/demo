# import streamlit as st
# st.title("FitTRACK")
# st.write("welcome to FitTRACK,your personal fitness tracking app!")

import streamlit as st
import sqlite3
import datetime
import pandas as pd

# ---------- Database Connection ----------
def get_connection():
    conn = sqlite3.connect("FitTRACK.db", check_same_thread=False)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            gender TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            wid INTEGER PRIMARY KEY AUTOINCREMENT,
            userid INTEGER,
            data TEXT,
            exercise TEXT,
            duration INTEGER,
            calories_burned INTEGER,
            FOREIGN KEY(userid) REFERENCES users(id)
        )
    """)

    conn.commit()
    return conn


conn = get_connection()
cur = conn.cursor()

# ---------- UI ----------
st.set_page_config(page_title="FitTRACK", layout="centered")
st.title("🏋️ FitTRACK – Fitness Tracker")

menu = st.sidebar.selectbox(
    "Menu",
    ["Register User", "Log Exercise", "View User Progress", "View All Users"]
)

# ---------- Register User ----------
if menu == "Register User":
    st.subheader("🧑 Register New User")

    with st.form("register_form"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1, max_value=120)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        submit = st.form_submit_button("Register")

    if submit:
        cur.execute(
            "INSERT INTO users(name, age, gender) VALUES (?, ?, ?)",
            (name, age, gender)
        )
        conn.commit()
        st.success(f"User **{name}** registered successfully!")

# ---------- Log Exercise ----------
elif menu == "Log Exercise":
    st.subheader("🏃 Log Exercise")

    users = cur.execute("SELECT id, name FROM users").fetchall()
    if not users:
        st.warning("No users found. Please register a user first.")
    else:
        user_dict = {f"{u[1]} (ID {u[0]})": u[0] for u in users}
        user_selected = st.selectbox("Select User", user_dict.keys())
        uid = user_dict[user_selected]

        exercise = st.text_input("Exercise Name")
        duration = st.number_input("Duration (minutes)", min_value=1)
        calories = st.number_input("Calories Burned", min_value=1)

        if st.button("Save Exercise"):
            data = datetime.date.today().strftime("%Y-%m-%d")
            cur.execute("""
                INSERT INTO workouts(userid, date, exercise, duration, calories_burned)
                VALUES (?, ?, ?, ?, ?)
            """, (uid, data, exercise, duration, calories))
            conn.commit()
            st.success("Exercise logged successfully!")

# ---------- View Progress ----------
elif menu == "View User Progress":
    st.subheader("📊 User Workout Progress")

    users = cur.execute("SELECT id, name FROM users").fetchall()
    if not users:
        st.warning("No users available.")
    else:
        user_dict = {f"{u[1]} (ID {u[0]})": u[0] for u in users}
        user_selected = st.selectbox("Select User", user_dict.keys())
        uid = user_dict[user_selected]

        rows = cur.execute(
            "SELECT data, exercise, duration, calories_burned FROM workouts WHERE userid=?",
            (uid,)
        ).fetchall()

        if rows:
            df = pd.DataFrame(
                rows,
                columns=["Data", "Exercise", "Duration (min)", "Calories Burned"]
            )
            st.dataframe(df)
        else:
            st.info("No workouts found for this user.")

# ---------- View All Users ----------
elif menu == "View All Users":
    st.subheader("👥 Registered Users")

    rows = cur.execute("SELECT * FROM users").fetchall()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Name", "Age", "Gender"])
        st.dataframe(df)
    else:
        st.info("No users registered yet.")
