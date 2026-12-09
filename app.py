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
        return pd.read_csv(path)
    return pd.DataFrame(columns=columns)

def save_csv(df, filename):
    df.to_csv(f"data/{filename}", index=False)

def ask_groq(question):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "llama-3.3-70b-versatile",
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

# --- SIDEBAR - FIXED NAME ---
st.sidebar.title("Student Profile")
name = st.sidebar.text_input("Your Name", value="", placeholder="Type your name here")
student_class = st.sidebar.selectbox("Class", ["9th", "10th", "11th", "12th", "University"])
if name:
    st.sidebar.success(f"Hello, {name} 👋")
else:
    st.sidebar.info("Please type your name above")

menu = st.sidebar.radio("Go To", ["Dashboard", "Attendance", "Notes", "Expenses", "AI Helper (Groq)"])

# --- DASHBOARD ---
if menu == "Dashboard":
    st.header("📊 Dashboard")
    if name:
        st.write(f"Welcome back, **{name}**!")
    att_df = load_csv("attendance.csv", ["Date", "Subject", "Status"])
    exp_df = load_csv("expenses.csv", ["Date", "Item", "Amount"])
    notes_df = load_csv("notes.csv", ["Title", "Note"])
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Classes", len(att_df))
    col2.metric("Total Expenses", f"Rs {exp_df['Amount'].sum() if len(exp_df)>0 else 0}")
    col3.metric("Notes Saved", len(notes_df))
    if len(att_df) > 0:
        st.subheader("Attendance Chart")
        st.bar_chart(att_df["Status"].value_counts())
    if len(exp_df) > 0:
        st.subheader("Expense Chart")
        st.bar_chart(exp_df.set_index("Item")["Amount"])

# --- ATTENDANCE ---
elif menu == "Attendance":
    st.header("✅ Attendance")
    subject = st.selectbox("Subject", ["English", "Math", "Computer", "Urdu", "Islamiyat", "Physics", "Chemistry", "Biology"])
    status = st.radio("Status", ["Present", "Absent", "Leave"], horizontal=True)
    today = st.date_input("Date", date.today())
    if st.button("Save Attendance"):
        df = load_csv("attendance.csv", ["Date", "Subject", "Status"])
        new = pd.DataFrame([{"Date": today, "Subject": subject, "Status": status}])
        df = pd.concat([df, new], ignore_index=True)
        save_csv(df, "attendance.csv")
        st.success("Attendance Saved!")
        st.balloons()
    st.dataframe(load_csv("attendance.csv", ["Date", "Subject", "Status"]), use_container_width=True)

# --- NOTES ---
elif menu == "Notes":
    st.header("📝 My Notes")
    title = st.text_input("Note Title")
    note = st.text_area("Write Note")
    if st.button("Save Note"):
        if title:
            df = load_csv("notes.csv", ["Title", "Note"])
            new = pd.DataFrame([{"Title": title, "Note": note}])
            df = pd.concat([df, new], ignore_index=True)
            save_csv(df, "notes.csv")
            st.success("Note Saved!")
        else:
            st.warning("Please write a title first")
    st.dataframe(load_csv("notes.csv", ["Title", "Note"]), use_container_width=True)

# --- EXPENSES ---
elif menu == "Expenses":
    st.header("💸 Expense Tracker")
    item = st.text_input("Item", placeholder="Chai, Rickshaw, Photocopy")
    amount = st.number_input("Amount Rs", min_value=0, step=10)
    today = st.date_input("Date", date.today())
    if st.button("Add Expense"):
        df = load_csv("expenses.csv", ["Date", "Item", "Amount"])
        new = pd.DataFrame([{"Date": today, "Item": item, "Amount": amount}])
        df = pd.concat([df, new], ignore_index=True)
        save_csv(df, "expenses.csv")
        st.success("Expense Added!")
    df = load_csv("expenses.csv", ["Date", "Item", "Amount"])
    st.dataframe(df, use_container_width=True)
    if len(df) > 0:
        st.metric("Total Spent", f"Rs {df['Amount'].sum()}")

# --- AI HELPER ---
elif menu == "AI Helper (Groq)":
    st.header("🤖 AI Helper - Powered by Groq")
    st.write("Ask anything about your study. Groq is super fast!")

    col1, col2, col3 = st.columns(3)
    if col1.button("Explain Topic"):
        st.session_state.q = "Explain Photosynthesis in simple English + Urdu"
    if col2.button("Make Timetable"):
        st.session_state.q = "Make a study timetable for 10th class student"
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
