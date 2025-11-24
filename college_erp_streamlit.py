# college_erp_streamlit.py
import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
import base64
from pathlib import Path

# Page configuration - MUST BE FIRST STREAMLIT COMMAND
st.set_page_config(page_title="College ERP - MET", layout="wide", page_icon="🎓")

# -------- CONFIG - set your DB credentials here --------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": 
    "password",
    "database": "college_erp",
    "raise_on_warnings": True
}
# -------------------------------------------------------

# Custom CSS for MET-style theme
# --- MET Bhujbal Knowledge City Custom Theme CSS ---
st.markdown("""
<style>
/* Main background */
.main {
    background-color: #F9F9F9;
    font-family: 'Segoe UI', sans-serif;
}

/* Header styling */
.header-bar {
    background-color: rgba(225, 65, 57, 0.989);
    color: white;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.6rem 2rem;
    border-bottom: 3px solid #9E9E9E;
}
.header-bar img {
    height: 55px;
    margin-right: 10px;
}
.header-left {
    display: flex;
    align-items: center;
    gap: 10px;
}
.header-text h1 {
    margin: 0;
    font-size: 1.8rem;
    font-weight: bold;
}
.header-text h2 {
    margin: 0;
    font-size: 1.2rem;
    font-weight: 500;
}
.header-subtitle {
    background-color: #F1F1F1;
    color: #333;
    text-align: left;
    padding: 0.4rem 2rem;
    border-bottom: 1px solid #BDBDBD;
    font-size: 1rem;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background-color: rgba(225, 65, 57, 0.989);
}
section[data-testid="stSidebar"] * {
    color: white !important;
    font-family: 'Segoe UI', sans-serif;
}
section[data-testid="stSidebar"] .stSelectbox label {
    color: white !important;
}

/* Buttons */
div.stButton > button {
    background-color: #A5D6A7;
    color: black;
    border-radius: 6px;
    border: none;
    font-weight: 600;
}
div.stButton > button:hover {
    background-color: #81C784;
    color: black;
}

/* Data table and metrics */
.dataframe-container, .stDataFrame {
    border-radius: 8px;
    background-color: white;
    padding: 0.5rem;
    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
}
.metric-card {
    background-color: #FFFFFF;
    border-left: 6px solid rgba(225, 65, 57, 0.989);
    padding: 1rem;
    border-radius: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        st.error(f"DB connection error: {e}")
        return None

def run_query(query, params=None, fetch=False):
    conn = get_connection()
    if not conn:
        return None
    cur = conn.cursor()
    try:
        cur.execute(query, params or ())
        if fetch:
            rows = cur.fetchall()
            cols = [c[0] for c in cur.description] if cur.description else []
            return pd.DataFrame(rows, columns=cols)
        conn.commit()
        return True
    except Error as e:
        st.error(f"SQL error: {e}")
        return None
    finally:
        cur.close()

def call_proc(proc_name, params=()):
    conn = get_connection()
    if not conn:
        return None
    cur = conn.cursor()
    try:
        cur.callproc(proc_name, params)
        conn.commit()
        # Collect any SELECT results returned by procedure (if any)
        results = []
        for result in cur.stored_results():
            rows = result.fetchall()
            cols = [c[0] for c in result.description] if result.description else []
            results.append(pd.DataFrame(rows, columns=cols))
        return results
    except Error as e:
        st.error(f"Procedure error: {e}")
        return None
    finally:
        cur.close()


# MET-style Header (like the screenshot)
# --- MET Bhujbal Knowledge City Header with Logo ---
logo_path = Path("met.png")

if logo_path.exists():
    with open(logo_path, "rb") as f:
        logo_data = f.read()
    logo_base64 = base64.b64encode(logo_data).decode()
    logo_html = f'<img src="data:image/png;base64,{logo_base64}" alt="MET Logo" style="height:95px; border-radius:2px; margin-right:10px;">'
else:
    logo_html = '<div style="width:55px; height:55px; background:#E14139; color:white; display:flex; align-items:center; justify-content:center; font-weight:bold; border-radius:6px;">MET</div>'

# --- MET Header Layout ---
st.markdown(f"""
<div class="header-bar" style="
    display: flex; 
    align-items: center; 
    justify-content: space-between; 
    background-color: rgba(225, 65, 57, 0.989);
    color: white; 
    padding: 10px 25px; 
    border-radius: 8px;
">
    <div style="display: flex; align-items: center;">
        {logo_html}
        <div>
            <h1 style="margin:0; font-size:1.5rem;">Bhujbal Knowledge City</h1>
            <h2 style="margin:0; font-size:1.1rem;">Institute of Engineering</h2>
        </div>
    </div>
    <div style="font-size:1.2rem; font-weight:500;">Computer Engineering</div>
</div>

<div style="
    margin-top:5px; 
    background-color:#f5f5f5; 
    border-left:4px solid rgba(225,65,57,0.989);
    padding:8px 15px; 
    border-radius:6px;
    color:#222;
">
    <b>Name:</b> Thete Aditya Bhaurav &nbsp;&nbsp;
    <b>Roll No:</b> N01022300108 &nbsp;&nbsp;
    <b>Class:</b> Third Year B &nbsp;&nbsp;
    <b>Batch:</b> B-56
</div>
""", unsafe_allow_html=True)

# Sidebar navigation with MET-like structure
# --- Sidebar Program Sections ---
st.sidebar.title("🎓 Programs Offered")
st.sidebar.markdown("""
- **Diploma**  
- **Pharmacy**  
- **MBA**  
- **Polytechnic**  
- **11/12 Science**  
- **Architecture**  
- **CBSE School**  
- **Engineering**  
""")

# --- Main ERP Menu ---
st.sidebar.markdown("---")
st.sidebar.title("📊 ERP System")

menu = [
    "🏠 Overview",
    "🏛️ Departments", 
    "👨‍🏫 Faculty",
    "🎓 Students",
    "📚 Courses",
    "📝 Enrollments",
    "✅ Attendance",
    "📊 Marks",
    "💰 Fees", 
    "👥 Profile Approvals",
    "📈 Reports"
]
choice = st.sidebar.selectbox("Navigation Menu", menu)

# Remove emoji from choice for processing
clean_choice = choice.split(' ', 1)[1] if ' ' in choice else choice

# Content area based on selection
if clean_choice == "Overview":
    st.subheader("🏠 Institute Overview")
    
    # Key metrics in card layout
    st.markdown("### 📊 Key Metrics")
    counts = {}
    for t in ["Department","Faculty","Student","Course","Enrollment","Attendance","Fee"]:
        df = run_query(f"SELECT COUNT(*) as cnt FROM {t}", fetch=True)
        counts[t] = int(df['cnt'][0]) if df is not None and not df.empty else 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">🏛️ Departments</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Department"]}</h1>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">👨‍🏫 Faculty</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Faculty"]}</h1>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">🎓 Students</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Student"]}</h1>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">📚 Courses</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Course"]}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    col5, col6, col7 = st.columns(3)
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">📝 Enrollments</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Enrollment"]}</h1>
        </div>
        """, unsafe_allow_html=True)
    with col6:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">✅ Attendance</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Attendance"]}</h1>
        </div>
        """, unsafe_allow_html=True)
    with col7:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #2E4057; margin:0;">💰 Fee Records</h3>
            <h1 style="color: #2E4057; margin:0;">{counts["Fee"]}</h1>
        </div>
        """, unsafe_allow_html=True)

elif clean_choice == "Departments":
    st.subheader("🏛️ Department Management")
    
    with st.container():
        st.markdown("### ➕ Add New Department")
        with st.form("dept_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Department Name")
            with col2:
                code = st.text_input("Department Code")
            submitted = st.form_submit_button("Add Department", use_container_width=True)
            if submitted:
                if not name or not code:
                    st.error("❌ Both fields are required")
                else:
                    run_query("INSERT INTO Department (dept_name, dept_code) VALUES (%s,%s)", (name, code))
                    st.success("✅ Department added successfully")
    
    st.markdown("### 📋 Department List")
    df = run_query("SELECT dept_id, dept_name, dept_code, head_of_dept FROM Department", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Faculty":
    st.subheader("👨‍🏫 Faculty Management")
    
    with st.container():
        st.markdown("### ➕ Add Faculty Member")
        with st.form("fac_form", clear_on_submit=True):
            depts = run_query("SELECT dept_id, dept_name FROM Department", fetch=True)
            dept_opts = ["None"] + [f"{int(r['dept_id'])} - {r['dept_name']}" for _, r in depts.iterrows()] if depts is not None and not depts.empty else ["None"]
            
            col1, col2 = st.columns(2)
            with col1:
                empid = st.text_input("Employee ID")
                name = st.text_input("Name")
                email = st.text_input("Email")
                phone = st.text_input("Phone")
            with col2:
                dept_sel = st.selectbox("Department", options=dept_opts)
                designation = st.text_input("Designation")
                office = st.text_input("Office Room")
                joining = st.date_input("Joining Date")
            
            submitted = st.form_submit_button("Add Faculty", use_container_width=True)
            if submitted:
                dept_id = None
                if dept_sel != "None":
                    dept_id = int(dept_sel.split(" - ")[0])
                run_query("""INSERT INTO Faculty (employee_id, name, email, phone, dept_id, designation, office_room, joining_date)
                             VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                          (empid, name, email, phone, dept_id, designation, office, joining))
                st.success("✅ Faculty member added successfully")
    
    st.markdown("### 📋 Faculty List")
    df = run_query("SELECT faculty_id, employee_id, name, email, dept_id, designation, is_active FROM Faculty", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Students":
    st.subheader("🎓 Student Management")
    
    with st.container():
        st.markdown("### ➕ Add New Student")
        with st.form("stu_form", clear_on_submit=True):
            depts = run_query("SELECT dept_id, dept_name FROM Department", fetch=True)
            dept_opts = ["None"] + [f"{int(r['dept_id'])} - {r['dept_name']}" for _, r in depts.iterrows()] if depts is not None and not depts.empty else ["None"]
            
            col1, col2 = st.columns(2)
            with col1:
                roll = st.text_input("University Roll No")
                name = st.text_input("Name")
                email = st.text_input("Email")
                phone = st.text_input("Phone")
                dob = st.date_input("Date of Birth")
            with col2:
                dept_sel = st.selectbox("Department", options=dept_opts)
                adm_year = st.number_input("Admission Year", min_value=2000, max_value=2100, value=2024)
                sem = st.number_input("Current Semester", min_value=1, max_value=12, value=1)
                cgpa = st.number_input("CGPA", min_value=0.0, max_value=10.0, value=0.0, format="%.2f")
            
            addr = st.text_area("Address")
            
            submitted = st.form_submit_button("Add Student", use_container_width=True)
            if submitted:
                dept_id = None
                if dept_sel != "None":
                    dept_id = int(dept_sel.split(" - ")[0])
                run_query("""INSERT INTO Student (university_rollno, name, email, phone, date_of_birth, address, dept_id, admission_year, current_semester, cgpa)
                             VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                          (roll, name, email, phone, dob, addr, dept_id, adm_year, sem, cgpa))
                st.success("✅ Student added successfully (Pending approval by default)")
    
    st.markdown("### 📋 Student List")
    df = run_query("SELECT student_id, university_rollno, name, email, dept_id, admission_year, current_semester, profile_status FROM Student", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Courses":
    st.subheader("📚 Course Management")
    
    with st.container():
        st.markdown("### ➕ Add New Course")
        with st.form("course_form", clear_on_submit=True):
            fac = run_query("SELECT faculty_id, name FROM Faculty", fetch=True)
            fac_opts = ["None"] + [f"{int(r['faculty_id'])} - {r['name']}" for _, r in fac.iterrows()] if fac is not None and not fac.empty else ["None"]
            depts = run_query("SELECT dept_id, dept_name FROM Department", fetch=True)
            dept_opts = ["None"] + [f"{int(r['dept_id'])} - {r['dept_name']}" for _, r in depts.iterrows()] if depts is not None and not depts.empty else ["None"]
            
            col1, col2 = st.columns(2)
            with col1:
                code = st.text_input("Course Code")
                name = st.text_input("Course Name")
                credits = st.number_input("Credits", min_value=1, max_value=10, value=3)
                dept_sel = st.selectbox("Department", options=dept_opts)
            with col2:
                fac_sel = st.selectbox("Faculty", options=fac_opts)
                sem = st.number_input("Semester", min_value=1, max_value=12, value=1)
                maxs = st.number_input("Max Students", min_value=1, max_value=500, value=60)
                ctype = st.selectbox("Type", options=["Core","Elective","Lab","Project"])
            
            submitted = st.form_submit_button("Add Course", use_container_width=True)
            if submitted:
                dept_id = None
                fac_id = None
                if dept_sel != "None":
                    dept_id = int(dept_sel.split(" - ")[0])
                if fac_sel != "None":
                    fac_id = int(fac_sel.split(" - ")[0])
                run_query("""INSERT INTO Course (course_code, course_name, credits, dept_id, faculty_id, semester, max_students, course_type)
                             VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                          (code, name, credits, dept_id, fac_id, sem, maxs, ctype))
                st.success("✅ Course added successfully")
    
    st.markdown("### 📋 Course List")
    df = run_query("""SELECT c.course_id, c.course_code, c.course_name, c.credits, c.semester, c.max_students, c.course_type, f.name as faculty
                      FROM Course c LEFT JOIN Faculty f ON c.faculty_id = f.faculty_id""", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Enrollments":
    st.subheader("📝 Course Enrollments")
    
    with st.container():
        st.markdown("### ➕ Enroll Student in Course")
        with st.form("enr_form", clear_on_submit=True):
            studs = run_query("SELECT student_id, name FROM Student", fetch=True)
            courses = run_query("SELECT course_id, course_name FROM Course", fetch=True)
            s_opts = ["None"] + [f"{int(r['student_id'])} - {r['name']}" for _, r in studs.iterrows()] if studs is not None and not studs.empty else ["None"]
            c_opts = ["None"] + [f"{int(r['course_id'])} - {r['course_name']}" for _, r in courses.iterrows()] if courses is not None and not courses.empty else ["None"]
            
            col1, col2 = st.columns(2)
            with col1:
                ssel = st.selectbox("Student", options=s_opts)
                sem = st.number_input("Semester", min_value=1, max_value=12, value=1)
            with col2:
                csel = st.selectbox("Course", options=c_opts)
                ay = st.number_input("Academic Year", min_value=2000, max_value=2100, value=2024)
            
            submitted = st.form_submit_button("Enroll Student", use_container_width=True)
            if submitted:
                if "None" in (ssel, csel):
                    st.error("❌ Please select both student and course")
                else:
                    sid = int(ssel.split(" - ")[0]); cid = int(csel.split(" - ")[0])
                    res = run_query("""INSERT INTO Enrollment (student_id, course_id, semester, academic_year)
                                       VALUES (%s,%s,%s,%s)""", (sid, cid, sem, ay))
                    if res:
                        st.success("✅ Student enrolled successfully")
    
    st.markdown("### 📋 Enrollment List")
    df = run_query("""SELECT e.enroll_id, e.student_id, s.name as student_name, e.course_id, c.course_name, e.semester, e.academic_year, e.status
                      FROM Enrollment e JOIN Student s ON e.student_id=s.student_id JOIN Course c ON e.course_id=c.course_id""", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Attendance":
    st.subheader("✅ Attendance Management")
    
    with st.container():
        st.markdown("### ➕ Record Attendance")
        with st.form("att_form", clear_on_submit=True):
            studs = run_query("SELECT student_id, name FROM Student", fetch=True)
            courses = run_query("SELECT course_id, course_name FROM Course", fetch=True)
            facs = run_query("SELECT faculty_id, name FROM Faculty", fetch=True)
            s_opts = ["None"] + [f"{int(r['student_id'])} - {r['name']}" for _, r in studs.iterrows()] if studs is not None and not studs.empty else ["None"]
            c_opts = ["None"] + [f"{int(r['course_id'])} - {r['course_name']}" for _, r in courses.iterrows()] if courses is not None and not courses.empty else ["None"]
            f_opts = ["None"] + [f"{int(r['faculty_id'])} - {r['name']}" for _, r in facs.iterrows()] if facs is not None and not facs.empty else ["None"]
            
            col1, col2 = st.columns(2)
            with col1:
                ssel = st.selectbox("Student", options=s_opts)
                csel = st.selectbox("Course", options=c_opts)
            with col2:
                date = st.date_input("Class Date")
                status = st.selectbox("Status", options=["Present","Absent","Late"])
                recorder = st.selectbox("Recorded by (faculty)", options=f_opts)
            
            submitted = st.form_submit_button("Record Attendance", use_container_width=True)
            if submitted:
                if "None" in (ssel, csel, recorder):
                    st.error("❌ Please select student, course and faculty")
                else:
                    sid = int(ssel.split(" - ")[0]); cid = int(csel.split(" - ")[0]); fid = int(recorder.split(" - ")[0])
                    # Call stored procedure AddAttendance
                    res = call_proc("AddAttendance", (sid, cid, date, status, fid))
                    if res is not None:
                        st.success("✅ Attendance recorded/updated successfully")
    
    st.markdown("### 📋 Attendance Records")
    df = run_query("""SELECT a.attendance_id, a.student_id, s.name as student_name, a.course_id, c.course_name, a.class_date, a.status, a.recorded_by
                      FROM Attendance a JOIN Student s ON a.student_id=s.student_id JOIN Course c ON a.course_id=c.course_id""", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Marks":
    st.subheader("📊 Marks Management")
    
    with st.container():
        st.markdown("### ➕ Add/Update Marks")
        with st.form("marks_form", clear_on_submit=True):
            enrs = run_query("""SELECT e.enroll_id, e.student_id, s.name as student_name, e.course_id, c.course_name, e.semester, e.academic_year
                               FROM Enrollment e JOIN Student s ON e.student_id=s.student_id JOIN Course c ON e.course_id=c.course_id""", fetch=True)
            en_opts = ["None"] + [f"{int(r['enroll_id'])} - {r['student_name']} - {r['course_name']} ({int(r['semester'])}/{int(r['academic_year'])})" for _, r in enrs.iterrows()] if enrs is not None and not enrs.empty else ["None"]
            
            enroll_sel = st.selectbox("Enrollment", options=en_opts)
            
            col1, col2 = st.columns(2)
            with col1:
                marks = st.number_input("Marks Obtained", min_value=0.0, value=0.0, format="%.2f")
            with col2:
                total = st.number_input("Total Marks", min_value=1.0, value=100.0, format="%.2f")
            
            submitted = st.form_submit_button("Add/Update Marks", use_container_width=True)
            if submitted:
                if enroll_sel == "None":
                    st.error("❌ Please select an enrollment")
                else:
                    enroll_id = int(enroll_sel.split(" - ")[0])
                    # fetch student_id, course_id, sem, ay for that enrollment
                    df_en = run_query("SELECT student_id, course_id, semester, academic_year FROM Enrollment WHERE enroll_id=%s", (enroll_id,), fetch=True)
                    if df_en is not None and not df_en.empty:
                        sid = int(df_en.at[0,'student_id']); cid = int(df_en.at[0,'course_id'])
                        sem = int(df_en.at[0,'semester']); ay = int(df_en.at[0,'academic_year'])
                        res = call_proc("AddMarks", (sid, cid, float(marks), float(total), sem, ay))
                        if res is not None:
                            st.success("✅ Marks updated successfully via stored procedure")
    
    st.markdown("### 📋 Student Marks View")
    df = run_query("SELECT * FROM StudentMarksView", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)

elif clean_choice == "Fees":
    st.subheader("💰 Fee Management")
    
    with st.container():
        st.markdown("### ➕ Add Fee Record")
        with st.form("fee_form", clear_on_submit=True):
            studs = run_query("SELECT student_id, name FROM Student", fetch=True)
            s_opts = ["None"] + [f"{int(r['student_id'])} - {r['name']}" for _, r in studs.iterrows()] if studs is not None and not studs.empty else ["None"]
            
            col1, col2 = st.columns(2)
            with col1:
                ssel = st.selectbox("Student", options=s_opts)
                sem = st.number_input("Semester", min_value=1, max_value=12, value=1)
                ay = st.number_input("Academic Year", min_value=2000, max_value=2100, value=2024)
            with col2:
                tuition = st.number_input("Tuition", min_value=0.0, value=0.0, format="%.2f")
                hostel = st.number_input("Hostel", min_value=0.0, value=0.0, format="%.2f")
                misc = st.number_input("Misc", min_value=0.0, value=0.0, format="%.2f")
            
            col3, col4 = st.columns(2)
            with col3:
                paid = st.number_input("Paid Amount", min_value=0.0, value=0.0, format="%.2f")
            with col4:
                due = st.date_input("Due Date")
            
            submitted = st.form_submit_button("Add Fee Record", use_container_width=True)
            if submitted:
                if ssel == "None":
                    st.error("❌ Please select a student")
                else:
                    sid = int(ssel.split(" - ")[0])
                    total = tuition + hostel + misc
                    status = "Paid" if paid >= total else ("Partial" if paid>0 else "Pending")
                    run_query("""INSERT INTO Fee (student_id, semester, academic_year, tuition_fee, hostel_fee, misc_fee, total_amount, paid_amount, due_date, payment_status)
                                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                             (sid, sem, ay, tuition, hostel, misc, total, paid, due, status))
                    st.success("✅ Fee record added successfully")
    
    st.markdown("### 📋 Fee Records")
    df = run_query("""SELECT f.fee_id, f.student_id, s.name as student_name, f.semester, f.academic_year, f.total_amount, f.paid_amount, f.payment_status FROM Fee f JOIN Student s ON f.student_id=s.student_id""", fetch=True)
    if df is not None:
        st.dataframe(df, use_container_width=True)
    
    # Update fee payment section
    st.markdown("### ✏️ Update Fee Payment")
    fees_df = run_query("SELECT fee_id, student_id, total_amount, paid_amount, payment_status FROM Fee", fetch=True)
    fee_opts = ["None"] + [f"{int(r['fee_id'])} - student:{int(r['student_id'])} - {r['payment_status']}" for _, r in fees_df.iterrows()] if fees_df is not None and not fees_df.empty else ["None"]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        sel_fee = st.selectbox("Select Fee Record", options=fee_opts)
    with col2:
        new_paid = st.number_input("New Paid Amount", min_value=0.0, value=0.0, format="%.2f")
    with col3:
        new_status = st.selectbox("Payment Status", options=["Paid","Partial","Pending"])
    
    if st.button("Update Fee Payment", use_container_width=True):
        if sel_fee == "None":
            st.error("❌ Please select a fee record")
        else:
            fid = int(sel_fee.split(" - ")[0])
            res = call_proc("UpdateFeePayment", (fid, float(new_paid), new_status))
            if res is not None:
                st.success("✅ Fee updated successfully via procedure")

elif clean_choice == "Profile Approvals":
    st.subheader("👥 Student Profile Approvals")
    
    st.markdown("### ⏳ Pending Approvals")
    pending = run_query("SELECT student_id, university_rollno, name, email, profile_status FROM Student WHERE profile_status='Pending'", fetch=True)
    if pending is not None and not pending.empty:
        for _, row in pending.iterrows():
            with st.container():
                st.markdown(f"**{int(row['student_id'])} - {row['name']}** ({row['university_rollno']})")
                cols = st.columns([1, 1, 2, 1])
                
                # faculty selection
                facs = run_query("SELECT faculty_id, name FROM Faculty", fetch=True)
                fac_opts = [f"{int(r['faculty_id'])} - {r['name']}" for _, r in facs.iterrows()] if facs is not None and not facs.empty else []
                pick = cols[2].selectbox(f"Select reviewer for {int(row['student_id'])}", options=fac_opts, key=f"fac_pick_{int(row['student_id'])}")
                
                if cols[0].button("✅ Approve", key=f"ap_{int(row['student_id'])}", use_container_width=True):
                    if not pick:
                        st.error("❌ No faculty available for approval")
                    else:
                        fid = int(pick.split(" - ")[0])
                        # call stored proc
                        res = call_proc("ApproveStudentProfile", (int(row['student_id']), fid, "Approved", "Approved via UI"))
                        if res is not None:
                            st.success("✅ Profile approved successfully")
                            st.rerun()
                if cols[1].button("❌ Reject", key=f"rej_{int(row['student_id'])}", use_container_width=True):
                    if not pick:
                        st.error("❌ No faculty available for rejection")
                    else:
                        fid = int(pick.split(" - ")[0])
                        res = call_proc("ApproveStudentProfile", (int(row['student_id']), fid, "Rejected", "Rejected via UI"))
                        if res is not None:
                            st.success("✅ Profile rejected")
                            st.rerun()
            st.markdown("---")
    else:
        st.info("ℹ️ No pending profile approvals")
    
    st.markdown("### 📋 Approval History")
    log = run_query("""SELECT a.approval_id, a.student_id, s.name as student_name, a.faculty_id, f.name as faculty_name, a.status, a.comments, a.reviewed_at
                       FROM StudentProfileApproval a
                       LEFT JOIN Student s ON a.student_id=s.student_id
                       LEFT JOIN Faculty f ON a.faculty_id=f.faculty_id ORDER BY a.reviewed_at DESC""", fetch=True)
    if log is not None:
        st.dataframe(log, use_container_width=True)

elif clean_choice == "Reports":
    st.subheader("📈 Reports & Analytics")
    
    vchoice = st.selectbox("Select Report", options=[
        "StudentWeeklyAttendance", "StudentMonthlyAttendance", "StudentMarksView", "StudentCGPA"
    ])
    
    df = run_query(f"SELECT * FROM {vchoice}", fetch=True)
    if df is not None:
        st.markdown(f"### {vchoice} Report")
        st.dataframe(df, use_container_width=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            st.download_button(
                "📥 Download CSV", 
                df.to_csv(index=False), 
                file_name=f"{vchoice}.csv",
                mime="text/csv",
                use_container_width=True
            )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9rem;">
    <p>MET Bhujbal Knowledge City - Institute of Engineering | College ERP System v2.0</p>
</div>
""", unsafe_allow_html=True)