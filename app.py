import streamlit as st
import pandas as pd
import os
import requests
from datetime import date

st.set_page_config(page_title="Student App - Groq AI", page_icon="🎓")
st.title("🎓 Student App with Groq AI")
st.caption("Attendance • Notes • Expenses • AI Helper")

# --- GROQ API KEY ---
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except:
    GROQ_API_KEY = ""

os.makedirs("data", exist_ok=True)

def load_csv(filename, columns):
    path = f"data/{filename}"
    if os.path.exists(path):
        try:
            df = pd.read_csv(path)
            for col in columns:
                if col not in df.columns:
                    df[col] = ""
            return df
        except:
            return pd.DataFrame(columns=columns)
    return pd.DataFrame(columns=columns)

def save_csv(df, filename):
    df.to_csv(f"data/{filename}", index=False)

def ask_groq(question):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": ""model": "llama-3.1-8b-instant",",
        "messages": [
            {"role": "system", "content": "You are a helpful study teacher for Pakistani students. Explain in simple English and easy Urdu. Give short, clear answers."},
            {"role": "user", "content": question}
        ],
        "temperature": 0.7,
        "max_tokens": 1000
    }
    res = requests.post(url, headers=headers, json=payload, timeout=30)
    if res.status_code == 200:
        return res.json()["choices"][0]["message"]["content"]
    else:
        return f"Error: {res.status_code} - {res.text}"

# --- SIDEBAR - NAME + ROLL NO + CLASS ---
st.sidebar.title("Student Profile")
name = st.sidebar.text_input("Your Name", value="", placeholder="Type your name here")
roll_no = st.sidebar.text_input("Roll No", value="", placeholder="e.g. 101, 202")
student_class = st.sidebar.selectbox("Class", ["1st Year", "2nd Year"])

if name and roll_no:
    st.sidebar.success(f"Hello, {name} 👋\nRoll No: {roll_no} | Class: {student_class}")
elif name:
    st.sidebar.warning("Please type your Roll No also")
else:
    st.sidebar.warning("Please type your Name and Roll No")

menu = st.sidebar.radio("Go To", ["Dashboard", "Attendance", "Notes", "Expenses", "AI Helper (Groq)"])

if not name or not roll_no:
    st.info("👆 Please type your Name and Roll No in the left sidebar first, then your own data will show.")
    st.stop()

def my_data(df):
    if len(df) == 0:
        return df
    for c in ["Class", "Roll No"]:
        if c not in df.columns:
            df[c] = ""
    # Convert Roll No to string for safe compare
    df["Roll No"] = df["Roll No"].astype(str)
    return df[(df["Name"] == name) & (df["Class"] == student_class) & (df["Roll No"] == str(roll_no))]

# --- DASHBOARD ---
if menu == "Dashboard":
    st.header(f"📊 Dashboard - {name} | Roll: {roll_no} | {student_class}")
    att_df = my_data(load_csv("attendance.csv", ["Name", "Roll No", "Class", "Date", "Subject", "Status"]))
    exp_df = my_data(load_csv("expenses.csv", ["Name", "Roll No", "Class", "Date", "Item", "Amount"]))
    notes_df = my_data(load_csv("notes.csv", ["Name", "Roll No", "Class", "Title", "Note"]))

    col1, col2, col3 = st.columns(3)
    col1.metric("Your Classes", len(att_df))
    col2.metric("Your Expenses", f"Rs {exp_df['Amount'].sum() if len(exp_df)>0 else 0}")
    col3.metric("Your Notes", len(notes_df))

    if len(att_df) > 0:
        st.subheader(f"Your Attendance - {student_class}")
        st.bar_chart(att_df["Status"].value_counts())
        st.dataframe(att_df, use_container_width=True)
    else:
        st.info(f"No attendance yet for {name} (Roll {roll_no}) in {student_class}. Go to Attendance tab.")

    if len(exp_df) > 0:
        st.subheader("Your Expenses")
        st.bar_chart(exp_df.set_index("Item")["Amount"])

# --- ATTENDANCE ---
elif menu == "Attendance":
    st.header(f"✅ Attendance - {name} | Roll: {roll_no} | {student_class}")
    subject = st.selectbox("Subject", ["English", "Math", "Computer", "Urdu", "Islamiyat", "Physics", "Chemistry", "Biology"])
    status = st.radio("Status", ["Present", "Absent", "Leave"], horizontal=True)
    today = st.date_input("Date", date.today())
    if st.button("Save Attendance"):
        df = load_csv("attendance.csv", ["Name", "Roll No", "Class", "Date", "Subject", "Status"])
        new = pd.DataFrame([{"Name": name, "Roll No": roll_no, "Class": student_class, "Date": today, "Subject": subject, "Status": status}])
        df = pd.concat([df, new], ignore_index=True)
        save_csv(df, "attendance.csv")
        st.success(f"Saved for {name} - Roll {roll_no} - {student_class}!")
        st.balloons()
    df_mine = my_data(load_csv("attendance.csv", ["Name", "Roll No", "Class", "Date", "Subject", "Status"]))
    st.subheader(f"Attendance of {name} - Roll {roll_no}")
    st.dataframe(df_mine, use_container_width=True)

# --- NOTES ---
elif menu == "Notes":
    st.header(f"📝 Notes - {name} | Roll: {roll_no} | {student_class}")
    title = st.text_input("Note Title")
    note = st.text_area("Write Note")
    if st.button("Save Note"):
        if title:
            df = load_csv("notes.csv", ["Name", "Roll No", "Class", "Title", "Note"])
            new = pd.DataFrame([{"Name": name, "Roll No": roll_no, "Class": student_class, "Title": title, "Note": note}])
            df = pd.concat([df, new], ignore_index=True)
            save_csv(df, "notes.csv")
            st.success(f"Note Saved for {name} - Roll {roll_no}!")
        else:
            st.warning("Please write a title first")
    df_mine = my_data(load_csv("notes.csv", ["Name", "Roll No", "Class", "Title", "Note"]))
    st.subheader(f"Notes of {name} - Roll {roll_no}")
    st.dataframe(df_mine, use_container_width=True)

# --- EXPENSES ---
elif menu == "Expenses":
    st.header(f"💸 Expenses - {name} | Roll: {roll_no} | {student_class}")
    item = st.text_input("Item", placeholder="Chai, Rickshaw, Photocopy")
    amount = st.number_input("Amount Rs", min_value=0, step=10)
    today = st.date_input("Date", date.today())
    if st.button("Add Expense"):
        df = load_csv("expenses.csv", ["Name", "Roll No", "Class", "Date", "Item", "Amount"])
        new = pd.DataFrame([{"Name": name, "Roll No": roll_no, "Class": student_class, "Date": today, "Item": item, "Amount": amount}])
        df = pd.concat([df, new], ignore_index=True)
        save_csv(df, "expenses.csv")
        st.success(f"Expense Added for {name} - Roll {roll_no}!")
    df_mine = my_data(load_csv("expenses.csv", ["Name", "Roll No", "Class", "Date", "Item", "Amount"]))
    st.subheader(f"Expenses of {name} - Roll {roll_no}")
    st.dataframe(df_mine, use_container_width=True)
    if len(df_mine) > 0:
        st.metric("Your Total Spent", f"Rs {df_mine['Amount'].sum()}")

# --- AI HELPER ---
elif menu == "AI Helper (Groq)":
    st.header("🤖 AI Helper - Powered by Groq")
    st.write(f"Hello {name} (Roll {roll_no}, {student_class}), Ask anything about your study!")

    col1, col2, col3 = st.columns(3)
    if col1.button("Explain Topic"):
        st.session_state.q = "Explain Photosynthesis in simple English + Urdu"
    if col2.button("Make Timetable"):
        st.session_state.q = f"Make a study timetable for {student_class} student"
    if col3.button("Exam Tips"):
        st.session_state.q = "Give me exam tips to get 90% marks"

    question = st.text_input("Your Question", value=st.session_state.get("q", ""), placeholder="e.g. Explain gravity in easy words")
    if st.button("Ask Groq AI ⚡"):
        if not GROQ_API_KEY:
            st.error("GROQ_API_KEY not found. Add it in Streamlit Cloud Secrets.")
        elif not question:
            st.warning("Please type a question")
        else:
            with st.spinner("Groq is thinking..."):
                st.markdown(ask_groq(question))
