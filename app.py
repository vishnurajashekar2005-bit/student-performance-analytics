import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import io
import os

st.title("Student Performance Analytics and Management System")

if os.path.exists("StudentPerformanceFactors.csv"):
    df = pd.read_csv("StudentPerformanceFactors.csv")
else:
    df = pd.read_excel("StudentPerformanceFactors.xlsx")

df_clean = df.copy()
for col in df_clean.columns:
    if df_clean[col].isnull().sum() > 0:
        if pd.api.types.is_numeric_dtype(df_clean[col]):
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        else:
            df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])

df_clean["Study_Efficiency"] = (df_clean["Exam_Score"] / df_clean["Hours_Studied"].replace(0, np.nan)).fillna(0).round(2)

def get_category(score):
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    else:
        return "Needs Improvement"

df_clean["Performance_Category"] = df_clean["Exam_Score"].apply(get_category)

menu = st.sidebar.selectbox("Select Module", ["1. NumPy and Pandas", "2. Data Exploration and Visualization", "3. Database Programming and GUI"])

if menu == "1. NumPy and Pandas":
    st.header("1. NumPy and Pandas")

    st.subheader("First 10 Student Records")
    st.dataframe(df.head(10))

    st.subheader("Dataset Information")
    buffer = io.StringIO()
    df.info(buf=buffer)
    st.text(buffer.getvalue())

    st.subheader("Missing Values Handling")
    miss = pd.DataFrame({"Before": df.isnull().sum(), "After": df_clean.isnull().sum()})
    st.dataframe(miss)

    st.subheader("NumPy Calculations")
    scores = np.array(df_clean["Exam_Score"])
    hours = np.array(df_clean["Hours_Studied"])

    st.write("Mean of Exam_Score:", round(float(np.mean(scores)), 2))
    st.write("Median of Exam_Score:", round(float(np.median(scores)), 2))
    st.write("Standard Deviation of Exam_Score:", round(float(np.std(scores)), 2))
    st.write("Minimum Hours_Studied:", int(np.min(hours)))
    st.write("Maximum Hours_Studied:", int(np.max(hours)))
    st.write("Number of students scoring above 80:", int(np.sum(scores > 80)))

    st.subheader("New Columns")
    st.dataframe(df_clean[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10))

elif menu == "2. Data Exploration and Visualization":
    st.header("2. Data Exploration and Visualization")

    st.subheader("Overall Student Statistics")
    c1, c2, c3 = st.columns(3)
    c1.metric("Average Exam Score", round(float(df_clean["Exam_Score"].mean()), 2))
    c2.metric("Average Attendance", round(float(df_clean["Attendance"].mean()), 2))
    c3.metric("Average Study Hours", round(float(df_clean["Hours_Studied"].mean()), 2))

    st.sidebar.subheader("Filters")
    g_list = list(df_clean["Gender"].unique())
    p_list = list(df_clean["Parental_Involvement"].unique())
    r_list = list(df_clean["Access_to_Resources"].unique())
    m_list = list(df_clean["Motivation_Level"].unique())

    sel_gender = st.sidebar.multiselect("Gender", g_list, default=g_list)
    sel_parent = st.sidebar.multiselect("Parental Involvement", p_list, default=p_list)
    sel_res = st.sidebar.multiselect("Access to Resources", r_list, default=r_list)
    sel_mot = st.sidebar.multiselect("Motivation Level", m_list, default=m_list)

    fdf = df_clean[df_clean["Gender"].isin(sel_gender)]
    fdf = fdf[fdf["Parental_Involvement"].isin(sel_parent)]
    fdf = fdf[fdf["Access_to_Resources"].isin(sel_res)]
    fdf = fdf[fdf["Motivation_Level"].isin(sel_mot)]

    if len(fdf) > 0:
        st.subheader("Bar Chart: Average Exam Score by Gender")
        fig1, ax1 = plt.subplots()
        g_avg = fdf.groupby("Gender")["Exam_Score"].mean()
        ax1.bar(g_avg.index, g_avg.values, color="skyblue")
        ax1.set_xlabel("Gender")
        ax1.set_ylabel("Average Exam Score")
        ax1.set_title("Average Exam Score Based on Gender")
        st.pyplot(fig1)

        st.subheader("Pie Chart: Performance Categories")
        fig2, ax2 = plt.subplots()
        cats = fdf["Performance_Category"].value_counts()
        ax2.pie(cats.values, labels=cats.index, autopct="%1.1f%%")
        ax2.set_title("Distribution of Students Across Performance Categories")
        st.pyplot(fig2)

        st.subheader("Histogram: Examination Scores")
        fig3, ax3 = plt.subplots()
        ax3.hist(fdf["Exam_Score"], bins=15, color="lightgreen", edgecolor="black")
        ax3.set_xlabel("Exam Score")
        ax3.set_ylabel("Number of Students")
        ax3.set_title("Distribution of Student Examination Scores")
        st.pyplot(fig3)

        st.subheader("Scatter Plot: Hours Studied vs Exam Score")
        fig4, ax4 = plt.subplots()
        ax4.scatter(fdf["Hours_Studied"], fdf["Exam_Score"], color="purple", alpha=0.5)
        ax4.set_xlabel("Hours Studied")
        ax4.set_ylabel("Exam Score")
        ax4.set_title("Hours Studied vs Exam Scores")
        st.pyplot(fig4)

        st.subheader("Average Exam Score by Parental Involvement")
        p_table = fdf.groupby("Parental_Involvement")["Exam_Score"].mean().reset_index()
        p_table.columns = ["Parental Involvement", "Average Exam Score"]
        st.dataframe(p_table)

        st.subheader("Download Filtered Data")
        csv = fdf.to_csv(index=False).encode("utf-8")
        st.download_button("Download CSV", data=csv, file_name="filtered_students.csv", mime="text/csv")
    else:
        st.warning("No records found for selected filters.")

elif menu == "3. Database Programming and GUI":
    st.header("3. Database Programming and GUI")

    conn = sqlite3.connect("student_performance.db")
    cur = conn.cursor()

    cur.execute("PRAGMA table_info(students)")
    cols = [c[1] for c in cur.fetchall()]
    if cols and ("Age" not in cols or "Sleep_Hours" not in cols):
        cur.execute("DROP TABLE students")
        conn.commit()

    cur.execute("""CREATE TABLE IF NOT EXISTS students (
        Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Hours_Studied INTEGER,
        Attendance INTEGER,
        Parental_Involvement TEXT,
        Access_to_Resources TEXT,
        Extracurricular_Activities TEXT,
        Sleep_Hours INTEGER,
        Previous_Scores INTEGER,
        Motivation_Level TEXT,
        Internet_Access TEXT,
        Tutoring_Sessions INTEGER,
        Family_Income TEXT,
        Teacher_Quality TEXT,
        School_Type TEXT,
        Peer_Influence TEXT,
        Physical_Activity INTEGER,
        Learning_Disabilities TEXT,
        Parental_Education_Level TEXT,
        Distance_from_Home TEXT,
        Gender TEXT,
        Age INTEGER DEFAULT NULL,
        Exam_Score INTEGER
    )""")
    conn.commit()

    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        rows = []
        for i, r in df_clean.iterrows():
            rows.append((
                int(r["Hours_Studied"]), int(r["Attendance"]), r["Parental_Involvement"],
                r["Access_to_Resources"], r["Extracurricular_Activities"], int(r["Sleep_Hours"]),
                int(r["Previous_Scores"]), r["Motivation_Level"], r["Internet_Access"],
                int(r["Tutoring_Sessions"]), r["Family_Income"], r["Teacher_Quality"],
                r["School_Type"], r["Peer_Influence"], int(r["Physical_Activity"]),
                r["Learning_Disabilities"], r["Parental_Education_Level"], r["Distance_from_Home"],
                r["Gender"], None, int(r["Exam_Score"])
            ))
        cur.executemany("""INSERT INTO students (
            Hours_Studied, Attendance, Parental_Involvement, Access_to_Resources,
            Extracurricular_Activities, Sleep_Hours, Previous_Scores, Motivation_Level,
            Internet_Access, Tutoring_Sessions, Family_Income, Teacher_Quality,
            School_Type, Peer_Influence, Physical_Activity, Learning_Disabilities,
            Parental_Education_Level, Distance_from_Home, Gender, Age, Exam_Score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", rows)
        conn.commit()

    op = st.selectbox("Select CRUD Operation", ["Create", "Read", "Update", "Delete", "Search"])

    if op == "Create":
        st.subheader("Add New Student Record")
        gender = st.selectbox("Gender", ["Male", "Female"])
        age = st.number_input("Age", min_value=10, max_value=100, value=18)
        hours = st.number_input("Hours Studied", min_value=0, max_value=100, value=15)
        att = st.number_input("Attendance", min_value=0, max_value=100, value=80)
        parental = st.selectbox("Parental Involvement", ["Low", "Medium", "High"])
        resources = st.selectbox("Access to Resources", ["Low", "Medium", "High"])
        motivation = st.selectbox("Motivation Level", ["Low", "Medium", "High"])
        score = st.number_input("Exam Score", min_value=0, max_value=100, value=70)

        if st.button("Add Student"):
            cur.execute("""INSERT INTO students (
                Hours_Studied, Attendance, Parental_Involvement, Access_to_Resources,
                Extracurricular_Activities, Sleep_Hours, Previous_Scores, Motivation_Level,
                Internet_Access, Tutoring_Sessions, Family_Income, Teacher_Quality,
                School_Type, Peer_Influence, Physical_Activity, Learning_Disabilities,
                Parental_Education_Level, Distance_from_Home, Gender, Age, Exam_Score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (int(hours), int(att), parental, resources, "No", 7, 70, motivation, "Yes", 1, "Medium", "Medium", "Public", "Neutral", 3, "No", "High School", "Near", gender, int(age), int(score)))
            conn.commit()
            st.success(f"Student added with Student ID: {cur.lastrowid}")
            res = pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(cur.lastrowid,))
            st.dataframe(res)

    elif op == "Read":
        st.subheader("All Student Records")
        data = pd.read_sql_query("SELECT * FROM students", conn)
        st.dataframe(data)

    elif op == "Update":
        st.subheader("Update Student Record")
        sid = st.number_input("Enter Student ID to Update", min_value=1, step=1)
        new_gender = st.selectbox("New Gender", ["Male", "Female"])
        new_age = st.number_input("New Age", min_value=10, max_value=100, value=18)
        new_hours = st.number_input("New Hours Studied", min_value=0, max_value=100, value=20)
        new_att = st.number_input("New Attendance", min_value=0, max_value=100, value=85)
        new_score = st.number_input("New Exam Score", min_value=0, max_value=100, value=75)

        if st.button("Update Student"):
            cur.execute("UPDATE students SET Gender = ?, Age = ?, Hours_Studied = ?, Attendance = ?, Exam_Score = ? WHERE Student_ID = ?",
            (new_gender, int(new_age), int(new_hours), int(new_att), int(new_score), int(sid)))
            conn.commit()
            if cur.rowcount > 0:
                st.success("Student record updated successfully.")
                res = pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(int(sid),))
                st.dataframe(res)
            else:
                st.error("Student ID not found.")

    elif op == "Delete":
        st.subheader("Delete Student Record")
        did = st.number_input("Enter Student ID to Delete", min_value=1, step=1)
        if st.button("Delete Student"):
            cur.execute("DELETE FROM students WHERE Student_ID = ?", (int(did),))
            conn.commit()
            if cur.rowcount > 0:
                st.success("Student record deleted successfully.")
                res = pd.read_sql_query("SELECT * FROM students ORDER BY Student_ID DESC LIMIT 10", conn)
                st.dataframe(res)
            else:
                st.error("Student ID not found.")

    elif op == "Search":
        st.subheader("Search Student by Student ID")
        search_id = st.number_input("Enter Student ID", min_value=1, step=1)
        if st.button("Search"):
            res = pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(int(search_id),))
            if not res.empty:
                st.dataframe(res)
            else:
                st.warning("No student found with that Student ID.")

    conn.close()