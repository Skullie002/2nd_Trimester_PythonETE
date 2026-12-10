import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import sqlite3
import numpy as np
import io

st.title("Student Performance Analytics and Management System")
data = pd.read_csv("StudentPerformanceFactors.csv")
tab1, tab2, tab3 = st.tabs(["NumPy & Pandas", "Dashboard", "Database"])

# Part 1
with tab1:
    # First 10 rows
    st.subheader("First 10 Records")
    st.dataframe(data.head(10))
    # Dataset info
    st.subheader("Dataset Info")
    info_box = io.StringIO()
    data.info(buf=info_box)
    st.text(info_box.getvalue())
    # Missing values
    st.subheader("Missing Values")
    st.write(data.isnull().sum())
    for col in data.columns:
        if data[col].isnull().sum() > 0:
            data[col] = data[col].fillna(data[col].mode()[0])
    st.write("After cleaning:", data.isnull().sum().sum())
    # NumPy stats
    scores = np.array(data["Exam_Score"])
    hours = np.array(data["Hours_Studied"])
    st.subheader("NumPy Stats")
    st.write("Mean:", round(np.mean(scores), 2), "| Median:", np.median(scores), "| Std:", round(np.std(scores), 2))
    st.write("Min Hours:", np.min(hours), "| Max Hours:", np.max(hours))
    st.write("Scores > 80:", int(np.sum(scores > 80)))
    # New columns
    data["Study_Efficiency"] = data["Exam_Score"] / data["Hours_Studied"]
    data["Performance_Category"] = np.where(data["Exam_Score"] >= 80, "Excellent", np.where(data["Exam_Score"] >= 60, "Good", "Needs Improvement"))
    st.dataframe(data[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10))
    st.write(data["Performance_Category"].value_counts())

# Part 2
with tab2:
    # Filters
    gen = st.selectbox("Gender", ["All"] + list(data["Gender"].unique()))
    par = st.selectbox("Parental Involvement", ["All"] + list(data["Parental_Involvement"].unique()))
    res = st.selectbox("Access to Resources", ["All"] + list(data["Access_to_Resources"].unique()))
    mot = st.selectbox("Motivation Level", ["All"] + list(data["Motivation_Level"].unique()))
    filtered = data.copy()
    if gen != "All": filtered = filtered[filtered["Gender"] == gen]
    if par != "All": filtered = filtered[filtered["Parental_Involvement"] == par]
    if res != "All": filtered = filtered[filtered["Access_to_Resources"] == res]
    if mot != "All": filtered = filtered[filtered["Motivation_Level"] == mot]
    # Overall stats
    st.write("Avg Score:", round(filtered["Exam_Score"].mean(), 2), "| Avg Attendance:", round(filtered["Attendance"].mean(), 2), "| Avg Hours:", round(filtered["Hours_Studied"].mean(), 2))
    # Bar chart
    fig1, ax1 = plt.subplots()
    filtered.groupby("Gender")["Exam_Score"].mean().plot(kind="bar", ax=ax1, title="Avg Score by Gender")
    st.pyplot(fig1)
    # Pie chart
    fig2, ax2 = plt.subplots()
    filtered["Performance_Category"].value_counts().plot(kind="pie", autopct="%1.1f%%", ax=ax2, title="Performance Categories")
    st.pyplot(fig2)
    # Histogram
    fig3, ax3 = plt.subplots()
    ax3.hist(filtered["Exam_Score"], bins=15)
    ax3.set_title("Exam Score Distribution")
    st.pyplot(fig3)
    # Scatter plot
    fig4, ax4 = plt.subplots()
    ax4.scatter(filtered["Hours_Studied"], filtered["Exam_Score"])
    ax4.set_title("Hours Studied vs Exam Score")
    st.pyplot(fig4)
    # Summary table
    st.subheader("Avg Score by Parental Involvement")
    st.table(filtered.groupby("Parental_Involvement")["Exam_Score"].mean().reset_index())
    # CSV download
    st.download_button("Download CSV", filtered.to_csv(index=False), "filtered_students.csv", "text/csv")

# Part 3
with tab3:
    # DB setup
    conn = sqlite3.connect("student_performance.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS student (Student_ID INTEGER PRIMARY KEY AUTOINCREMENT, Gender TEXT, Hours_Studied REAL, Attendance REAL, Exam_Score REAL)")
    conn.commit()
    # Insert CSV
    if c.execute("SELECT COUNT(*) FROM student").fetchone()[0] == 0:
        for _, row in data.iterrows():
            c.execute("INSERT INTO student (Gender, Hours_Studied, Attendance, Exam_Score) VALUES (?, ?, ?, ?)", (row["Gender"], float(row["Hours_Studied"]), float(row["Attendance"]), float(row["Exam_Score"])))
        conn.commit()
    # Create
    st.subheader("Add Student")
    gender1 = st.selectbox("Gender", ["Male", "Female"], key="g1")
    hrs1 = st.number_input("Hours Studied", 0.0, 50.0, 10.0, key="h1")
    att1 = st.number_input("Attendance", 0.0, 100.0, 80.0, key="at1")
    score1 = st.number_input("Exam Score", 0.0, 100.0, 75.0, key="s1")
    if st.button("Add"):
        c.execute("INSERT INTO student (Gender, Hours_Studied, Attendance, Exam_Score) VALUES (?, ?, ?, ?)", (gender1, hrs1, att1, score1))
        conn.commit()
        st.success("Added")
    # Search
    st.subheader("Search Student")
    find_id = st.number_input("Student ID", 1, step=1, key="fid")
    if st.button("Search"):
        ans = c.execute("SELECT * FROM student WHERE Student_ID = ?", (find_id,)).fetchone()
        st.write(ans if ans else "Not found")
    # Update
    st.subheader("Update Student")
    upd_id = st.number_input("ID to Update", 1, step=1, key="uid")
    gender2 = st.selectbox("New Gender", ["Male", "Female"], key="g2")
    hrs2 = st.number_input("New Hours", 0.0, 50.0, 15.0, key="h2")
    att2 = st.number_input("New Attendance", 0.0, 100.0, 85.0, key="at2")
    score2 = st.number_input("New Score", 0.0, 100.0, 80.0, key="s2")
    if st.button("Update"):
        c.execute("UPDATE student SET Gender=?, Hours_Studied=?, Attendance=?, Exam_Score=? WHERE Student_ID=?", (gender2, hrs2, att2, score2, upd_id))
        conn.commit()
        st.success("Updated")
    # Delete
    st.subheader("Delete Student")
    del_id = st.number_input("ID to Delete", 1, step=1, key="did")
    if st.button("Delete"):
        c.execute("DELETE FROM student WHERE Student_ID = ?", (del_id,))
        conn.commit()
        st.success("Deleted")
    # Read all
    st.subheader("All Students")
    st.dataframe(pd.read_sql_query("SELECT * FROM student", conn))
    conn.close()