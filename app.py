
import sqlite3
import re
import bcrypt
import streamlit as st
from pathlib import Path
from datetime import datetime
from langchain_ollama import ChatOllama
from scripts.generation import build_qa_chain
# ==========================================
# 1. APP CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart HR Assistant",
    page_icon="👩‍💼",
    layout="centered"
)


DB_PATH = Path(__file__).resolve().parent / "database" / "hr_database.db"


@st.cache_resource(show_spinner="Preparing HR Assistant...")
def get_policy_qa_chain():
    return build_qa_chain()


@st.cache_resource
def get_employee_llm():
    return ChatOllama(
        model="llama3.2:1b",
        temperature=0,
        num_predict=180,
        num_ctx=2048,
        keep_alive="10m"
    )




def is_employee_data_question(question):
    if re.search(r'\bEMP\d{4}\b', question.upper()):
        return True
    question = question.lower()

    # Policy questions must go to Policy RAG
    policy_keywords = [
        "can employees",
        "employees can",
        "employees cannot",
        "may employees",
        "are employees allowed",
        "is it allowed",
        "company policy",
        "hr policy",
        "annual leave policy",
        "leave policy",
        "request more annual leave",
    ]

    if any(keyword in question for keyword in policy_keywords):
        return False

    employee_keywords = [
        # Profile
        "my profile",
        "my department",
        "my job title",
        "my email",
        "my hire date",
        "my personal information",

        # Work arrangement
        "my work mode",
        "current work mode",
        "my work arrangement",
        "how many days do i work remotely",
        "what is my current work arrangement",
        "what is my work arrangement",
        "current work arrangement",
        "where do i work",
        "am i remote or office based",

        # Leave balances
        "my leave balance",
        "my remaining leave",
        "my remaining annual leave",
        "my annual leave days",
        "my sick leave days",
        "my emergency leave days",
        "how much leave do i have",
        "how many days do i have left",

        # Leave requests
        "my leave requests",
        "my requests",
        "status of my leave",

        # Arabic
        "رصيد إجازاتي",
        "رصيد الاجازات",
        "رصيد الإجازات",
        "نظام عملي",
        "بياناتي",
        "وظيفتي",
        "قسمي"
    ]

    return any(
        keyword in question
        for keyword in employee_keywords
    )



def answer_employee_question(question, employee_id):

    # Security check: block requests about other employees
    employee_ids = re.findall(
        r'\bEMP\d{4}\b',
        question.upper()
    )

    for requested_id in employee_ids:
        if requested_id != employee_id.upper():
            return "Access denied. You can only access your own employee data."

    employee_context = get_employee_context(employee_id)

    llm = get_employee_llm()

    prompt = f"""
You are a private HR assistant.

Answer the employee's question using ONLY the employee data below.

IMPORTANT RULES:
- The employee data belongs only to the currently logged-in employee.
- Do not invent missing information.
- If the information is not available, say so.
- Do not reveal information about other employees.
- Answer clearly and briefly.
- Answer in the same language as the question.

EMPLOYEE DATA:
{employee_context}

EMPLOYEE QUESTION:
{question}
"""

    response = llm.invoke(prompt)

    return response.content

st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #F3F6FA;
    color: #14243A;
}

/* General Text */
.stApp p,
.stApp label,
.stApp span,
.stApp li,
.stApp .stMarkdown {
    color: #14243A;
}

/* Hide Streamlit Menu */
#MainMenu, footer {
    visibility: hidden;
}

/* Page Layout */
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1, h2, h3, h4 {
    color: #14243A !important;
    font-weight: 700 !important;
}

/* Buttons */
.stButton > button {
    background-color: #13A89E;
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 0.6rem 1.2rem;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #0E827B;
    color: white !important;
}

/* Inputs */
.stTextInput input {
    border-radius: 10px;
    color: #14243A !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E5EAF0;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(20,36,58,0.05);
}

/* Dashboard Metric Cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E5EAF0;
    padding: 20px;
    border-radius: 16px;
    min-height: 125px;
    box-shadow: 0 3px 12px rgba(20,36,58,0.05);
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 7px 20px rgba(20,36,58,0.10);
    border-color: #13A89E;
}
/* Tabs */
.stTabs [aria-selected="true"] {
    color: #13A89E !important;
}

/* ===== PROFESSIONAL NAVIGATION SIDEBAR ===== */

[data-testid="stSidebar"] {
    min-width: 280px !important;
    max-width: 280px !important;
    background: linear-gradient(180deg, #102B46 0%, #183D59 100%);
    border-right: 1px solid #254B65;
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.5rem 1rem;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #FFFFFF !important;
}

/* Navigation Buttons */
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    min-height: 48px;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    color: #DCE8F2 !important;
    font-weight: 600;
    text-align: left;
    transition: all 0.2s ease;
}

/* Hover */
[data-testid="stSidebar"] .stButton > button:hover {
    background: #24516B;
    border-color: #3B7185;
    color: #FFFFFF !important;
    transform: translateX(3px);
}

/* Active Navigation Button */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #13A89E;
    color: #FFFFFF !important;
    border: 1px solid #35C4B7;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

[data-testid="stSidebar"] hr {
    border-color: #36566E;
}

/* Dividers */
hr {
    border-color: #DCE3EC;
}

/* Main Header - Dark Background */
.main-header h1 {
    color: white !important;
}

.main-header p {
    color: #B8D8D5 !important;
}
/* ===== DASHBOARD DESIGN ===== */

.dashboard-hero {
    background: linear-gradient(120deg, #102B46 0%, #176B78 100%);
    padding: 32px;
    border-radius: 18px;
    margin-bottom: 28px;
    box-shadow: 0 8px 24px rgba(16, 43, 70, 0.12);
}

.dashboard-hero h2 {
    color: #FFFFFF !important;
    font-size: 28px;
    margin: 0 0 10px 0;
}

.dashboard-hero p {
    color: #D4E9EB !important;
    font-size: 15px;
    margin: 5px 0;
}

.dashboard-section {
    font-size: 22px;
    font-weight: 700;
    color: #14243A;
    margin: 25px 0 18px 0;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5EAF0;
    border-radius: 16px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 4px 15px rgba(20,36,58,0.05);
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: #13A89E;
    box-shadow: 0 8px 20px rgba(20,36,58,0.09);
}
/* Dashboard Cards */
.info-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border-left: 5px solid #13A89E;
    box-shadow: 0 4px 15px rgba(20,36,58,0.06);
    margin-bottom: 15px;
}

.info-card h4 {
    color: #43536A !important;
    font-size: 14px;
}

.info-card p {
    color: #14243A !important;
    font-size: 23px;
    font-weight: bold;
}

/* Section Titles */
.section-title {
    color: #14243A !important;
    font-size: 22px;
    font-weight: bold;
    margin-top: 25px;
    margin-bottom: 15px;
}
/* Force Main Header Title to White */
.stApp div.main-header h1 {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    margin: 0 !important;
}

.stApp div.main-header p {
    color: #B8D8D5 !important;
}
/* Fix Dashboard Welcome Title */
.stApp .dashboard-hero h2 {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


# ==========================================
# 3. REGISTER FUNCTION
# ==========================================

def register_user(employee_id, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Check if employee exists
        cursor.execute(
            "SELECT employee_id FROM Employees WHERE employee_id = ?",
            (employee_id,)
        )

        employee = cursor.fetchone()

        if employee is None:
            return False, "Employee ID does not exist."

        # Check if employee already has an account
        cursor.execute(
            "SELECT user_id FROM Users WHERE employee_id = ?",
            (employee_id,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            return False, "This employee already has an account."

        # Hash password
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        )

        # Save account
        cursor.execute("""
            INSERT INTO Users (employee_id, password_hash)
            VALUES (?, ?)
        """, (employee_id, password_hash.decode("utf-8")))

        conn.commit()

        return True, "Account created successfully!"

    except sqlite3.Error:
        conn.rollback()
        return False, "A database error occurred."

    finally:
        conn.close()



# ==========================================
# 4. LOGIN FUNCTION
# ==========================================

def login_user(employee_id, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                Users.password_hash,
                Employees.full_name,
                Users.role
            FROM Users
            JOIN Employees
            ON Users.employee_id = Employees.employee_id
            WHERE Users.employee_id = ?
        """, (employee_id,))

        user = cursor.fetchone()

        if user is None:
            return False, None, None

        stored_hash = user[0].encode("utf-8")
        full_name = user[1]
        role = user[2]

        if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
            return True, full_name, role

        return False, None, None

    except (sqlite3.Error, ValueError):
        return False, None, None

    finally:
        conn.close()


# ==========================================
# EMPLOYEE PROFILE
# ==========================================

def get_employee_profile(employee_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                employee_id,
                full_name,
                email,
                gender,
                date_of_birth,
                marital_status,
                department,
                job_title,
                hire_date,
                employment_status,
                country,
                office_location
            FROM Employees
            WHERE employee_id = ?
        """, (employee_id,))

        employee = cursor.fetchone()

        if employee is None:
            return None

        columns = [
            "employee_id",
            "full_name",
            "email",
            "gender",
            "date_of_birth",
            "marital_status",
            "department",
            "job_title",
            "hire_date",
            "employment_status",
            "country",
            "office_location"
        ]

        return dict(zip(columns, employee))

    finally:
        conn.close()


# ==========================================
# WORK ARRANGEMENT
# ==========================================

def get_work_arrangement(employee_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                work_mode,
                office_days_per_week,
                remote_days_per_week,
                effective_from
            FROM Work_Arrangements
            WHERE employee_id = ?
            ORDER BY effective_from DESC, arrangement_id DESC
            LIMIT 1
        """, (employee_id,))

        return cursor.fetchone()

    finally:
        conn.close()


# ==========================================
# LEAVE BALANCES
# ==========================================

def get_leave_balances(employee_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                LT.leave_name,
                LB.total_days,
                LB.used_days,
                LB.remaining_days,
                LB.year
            FROM Leave_Balances LB
            JOIN Leave_Types LT
                ON LB.leave_type_id = LT.leave_type_id
            WHERE LB.employee_id = ?
            ORDER BY LB.year DESC, LT.leave_name
        """, (employee_id,))

        return cursor.fetchall()

    finally:
        conn.close()




# ==========================================
# GET LEAVE TYPES
# ==========================================

def get_leave_types():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                leave_type_id,
                leave_name,
                annual_allowance_days,
                is_paid,
                requires_approval,
                description
            FROM Leave_Types
            ORDER BY leave_name
        """)

        return cursor.fetchall()

    finally:
        conn.close()
# ==========================================
# VALIDATE LEAVE BALANCE
# ==========================================

def validate_leave_balance(employee_id, leave_type_id, requested_days):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Get Leave Type
        cursor.execute("""
            SELECT leave_name
            FROM Leave_Types
            WHERE leave_type_id = ?
        """, (leave_type_id,))

        leave_type = cursor.fetchone()

        if not leave_type:
            return False, "Invalid leave type."

        leave_name = leave_type[0]

        # Unpaid Leave does not require a leave balance
        if leave_name == "Unpaid Leave":
            return True, "No balance required."

        # Maternity and Paternity require HR eligibility review
        if leave_name in ("Maternity Leave", "Paternity Leave"):
            return True, "HR eligibility review required."

        # Get Current Year Balance
        current_year = datetime.now().year

        cursor.execute("""
            SELECT remaining_days
            FROM Leave_Balances
            WHERE employee_id = ?
              AND leave_type_id = ?
              AND year = ?
        """, (employee_id, leave_type_id, current_year))

        balance = cursor.fetchone()

        if not balance:
            return False, "No leave balance record found."

        remaining_days = balance[0]

        if requested_days > remaining_days:
            return False, (
                f"Insufficient balance. "
                f"Available: {remaining_days} days."
            )

        return True, "Leave balance is sufficient."

    finally:
        conn.close()
# ==========================================
# LEAVE REQUESTS
# ==========================================

def get_leave_requests(employee_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                LT.leave_name,
                LR.start_date,
                LR.end_date,
                LR.requested_days,
                LR.request_status,
                LR.requested_at
            FROM Leave_Requests LR
            JOIN Leave_Types LT
                ON LR.leave_type_id = LT.leave_type_id
            WHERE LR.employee_id = ?
            ORDER BY LR.requested_at DESC
        """, (employee_id,))

        return cursor.fetchall()

    finally:
        conn.close()


def get_employee_context(employee_id):

    profile = get_employee_profile(employee_id)
    work = get_work_arrangement(employee_id)
    balances = get_leave_balances(employee_id)
    requests = get_leave_requests(employee_id)

    context = []

    # Employee Profile
    if profile:
        context.append("EMPLOYEE PROFILE:")

        for key, value in profile.items():
            context.append(f"{key}: {value}")

    # Work Arrangement
    if work:
        context.append("\nWORK ARRANGEMENT:")
        context.append(
            f"Work mode: {work[0]}\n"
            f"Office days per week: {work[1]}\n"
            f"Remote days per week: {work[2]}\n"
            f"Effective from: {work[3]}"
        )

    # Leave Balances
    if balances:
        context.append("\nLEAVE BALANCES:")
        for balance in balances:
            context.append(
                f"Leave type: {balance[0]}, "
                f"Total: {balance[1]}, "
                f"Used: {balance[2]}, "
                f"Remaining: {balance[3]}, "
                f"Year: {balance[4]}"
            )

    # Leave Requests
    if requests:
        context.append("\nLEAVE REQUESTS:")
        for request in requests:
            context.append(
                f"Leave type: {request[0]}, "
                f"Start: {request[1]}, "
                f"End: {request[2]}, "
                f"Days: {request[3]}, "
                f"Status: {request[4]}"
            )

    return "\n".join(context)

# ==========================================
# SUBMIT LEAVE REQUEST WITH DUPLICATE CHECK
# ==========================================

def submit_leave_request(
    employee_id,
    leave_type_id,
    start_date,
    end_date,
    requested_days,
    reason
):
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()

    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

    if start_date < datetime.now().date():
        return False, "Leave request cannot be submitted for past dates."

    if end_date < start_date:
        return False, "End date cannot be before start date."

    actual_days = (end_date - start_date).days + 1

    if requested_days != actual_days:
        return False, "Requested days do not match the selected date range."

    if requested_days <= 0:
        return False, "Requested days must be greater than zero."

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Check for overlapping active requests
        cursor.execute("""
            SELECT request_id
            FROM Leave_Requests
            WHERE employee_id = ?
              AND request_status IN ('Pending', 'Approved')
              AND NOT (
                  end_date < ?
                  OR start_date > ?
              )
        """, (
            employee_id,
            start_date,
            end_date
        ))

        existing_request = cursor.fetchone()

        if existing_request:
            return False, (
                "You already have a pending or approved "
                "leave request overlapping these dates."
            )

        # Insert new request
        cursor.execute("""
            INSERT INTO Leave_Requests (
                employee_id,
                leave_type_id,
                start_date,
                end_date,
                requested_days,
                reason,
                request_status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'Pending')
        """, (
            employee_id,
            leave_type_id,
            start_date,
            end_date,
            requested_days,
            reason
        ))

        conn.commit()

        return True, "Leave request submitted successfully."

    except Exception as e:
        print(f"Error submitting leave request: {e}")
        return False, "Failed to submit leave request."

    finally:
        conn.close()


   
# ==========================================
# 5. SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "employee_id" not in st.session_state:
    st.session_state.employee_id = None

if "full_name" not in st.session_state:
    st.session_state.full_name = None


# ==========================================
# 6. APP HEADER
# ==========================================



st.markdown("""
<div class="main-header" style="
    background: linear-gradient(120deg, #14243A, #244B64);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
">
    <h1>Smart HR Assistant</h1>
    <p>Your Intelligent Human Resources Workspace</p>
</div>
""", unsafe_allow_html=True)

st.divider()


# ==========================================
# 7. AUTHENTICATED PAGE
# ==========================================


if st.session_state.logged_in:

    employee = get_employee_profile(
        st.session_state.employee_id
    )

    if employee is None:

        st.error("Employee profile not found.")

    else:
        # Sidebar
        with st.sidebar:

            st.markdown("""
                <div style="text-align:center; padding:15px 5px;">
                    <h2 style="color:white !important;">HR Assistant</h2>
                    <p style="color:#B8D8D5;">Employee Portal</p>
                </div>
                <hr style="border-color:#496078;">
            """, unsafe_allow_html=True)

            st.markdown("### 👤 My Profile")
            st.write(f"**{st.session_state.full_name}**")
            st.caption(f"Employee ID: {st.session_state.employee_id}")

            st.markdown("---")
            st.markdown("### 🧭 Navigation")

            pages = [
                ("🏠  Dashboard", "Dashboard"),
                ("👤  My Profile", "My Profile"),
                ("💼  Work Information", "Work Information"),
                ("🌴  Leave Management", "Leave Management"),
                ("🤖  HR Assistant", "HR Assistant")
            ]

            if "selected_page" not in st.session_state:
                st.session_state.selected_page = "Dashboard"

            for label, page in pages:
                if st.button(
                    label,
                    key=f"nav_{page}",
                    use_container_width=True,
                    type=(
                        "primary"
                        if st.session_state.selected_page == page
                        else "secondary"
                    )
                ):
                    st.session_state.selected_page = page
                    st.rerun()

            selected_page = st.session_state.selected_page

            st.markdown("---")
            st.caption("Smart HR Assistant | 2026")

        if selected_page == "Dashboard":

            st.markdown(
                f"""
                <div class="dashboard-hero">
                    <h2>Welcome back, {employee['full_name']}! 👋</h2>
                    <p>Here is your employee overview and work summary.</p>
                    <p>
                        Employee ID: {employee['employee_id']}
                        &nbsp; | &nbsp;
                        Role: {st.session_state.role}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="dashboard-section">Employee Overview</div>',
                unsafe_allow_html=True
            )

            # Get Work Arrangement
            work_arrangement = get_work_arrangement(employee["employee_id"])

            work_mode = (
                work_arrangement[0]
                if work_arrangement
                else "Not Set"
            )

            # Get Annual Leave Balance
            leave_balances = get_leave_balances(employee["employee_id"])

            current_year = datetime.now().year

            annual_remaining = 0

            for leave in leave_balances:
                if leave[0] == "Annual Leave" and leave[4] == current_year:
                    annual_remaining = leave[3]
                    break

            # Dashboard Cards
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("🏢 Department", employee["department"] or "—")

            with col2:
                st.metric("👤 Job Title", employee["job_title"] or "—")

            with col3:
                st.metric("🏠 Work Mode", work_mode)

            with col4:
                st.metric("🌴 Annual Leave", f"{annual_remaining} Days")

            st.divider()
        if selected_page == "My Profile":

            st.title("👤 My Profile")
            st.caption("View your personal information and employee details.")

            st.markdown("---")

            st.subheader("Personal Information")

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):
                    st.caption("FULL NAME")
                    st.markdown(f"### {employee['full_name'] or '—'}")

                with st.container(border=True):
                    st.caption("EMAIL ADDRESS")
                    st.markdown(f"**{employee['email'] or '—'}**")

                with st.container(border=True):
                    st.caption("GENDER")
                    st.markdown(f"**{employee['gender'] or '—'}**")

            with col2:

                with st.container(border=True):
                    st.caption("DATE OF BIRTH")
                    st.markdown(f"**{employee['date_of_birth'] or '—'}**")

                with st.container(border=True):
                    st.caption("MARITAL STATUS")
                    st.markdown(f"**{employee['marital_status'] or '—'}**")

                with st.container(border=True):
                    st.caption("EMPLOYEE ID")
                    st.markdown(f"**{employee['employee_id'] or '—'}**")

            st.divider()
        if selected_page == "Work Information":

            st.title("💼 Work Information")
            st.caption("View your employment details and work arrangement.")

            st.markdown("---")

            st.subheader("Employment Details")

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):
                    st.caption("DEPARTMENT")
                    st.markdown(f"### {employee['department'] or '—'}")

                with st.container(border=True):
                    st.caption("JOB TITLE")
                    st.markdown(f"**{employee['job_title'] or '—'}**")

                with st.container(border=True):
                    st.caption("HIRE DATE")
                    st.markdown(f"**{employee['hire_date'] or '—'}**")

            with col2:

                with st.container(border=True):
                    st.caption("EMPLOYMENT STATUS")
                    st.markdown(f"**{employee['employment_status'] or '—'}**")

                with st.container(border=True):
                    st.caption("COUNTRY")
                    st.markdown(f"**{employee['country'] or '—'}**")

                with st.container(border=True):
                    st.caption("OFFICE LOCATION")
                    st.markdown(f"**{employee['office_location'] or '—'}**")

            st.divider()

            st.subheader("🏢 Work Arrangement")

            work = get_work_arrangement(
                st.session_state.employee_id
            )

            if work:

                work_mode, office_days, remote_days, effective_from = work

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Work Mode", work_mode)

                with col2:
                    st.metric("Office Days / Week", office_days)

                with col3:
                    st.metric("Remote Days / Week", remote_days)

                st.caption(f"Effective From: {effective_from}")

            else:
                st.info("No work arrangement found.")

            st.divider()
        
        if selected_page == "Leave Management":

            st.title("🌴 Leave Management")
            st.caption(
                "Manage your leave balances and requests."
            )

            st.markdown("---")

            # ==================================
            # LEAVE BALANCES
            # ==================================

            st.subheader("📊 Leave Balances")

            leave_balances = get_leave_balances(
                st.session_state.employee_id
            )

            if leave_balances:

                selected_year = max(
                    row[4] for row in leave_balances
                )

                current_year_balances = [
                    row for row in leave_balances
                    if row[4] == selected_year
                ]

                st.caption(
                    f"Your leave balances for {selected_year}"
                )

                for leave_name, total, used, remaining, year in current_year_balances:

                    with st.container(border=True):

                        st.markdown(f"**{leave_name}**")

                        if total > 0:
                            progress = min(max(used / total, 0), 1)
                        else:
                            progress = 0

                        st.progress(progress)

                        col1, col2, col3 = st.columns(3)

                        with col1:
                            st.metric("Total Days", total)

                        with col2:
                            st.metric("Used Days", used)

                        with col3:
                            st.metric("Remaining Days", remaining)

                        st.caption(
                            f"{progress * 100:.1f}% of leave balance used"
                        )

            else:
                st.info("No leave balance records found.")

            st.divider()

            # ==================================
            # LEAVE REQUESTS
            # ==================================

            st.subheader("📋 My Leave Requests")

            leave_requests = get_leave_requests(
                st.session_state.employee_id
            )

            if leave_requests:

                for request in leave_requests:

                    leave_name, start_date, end_date, requested_days, status, requested_at = request

                    with st.container(border=True):

                        col1, col2 = st.columns([3, 1])

                        with col1:
                            st.markdown(f"**{leave_name}**")

                        with col2:

                            status_color = {
                                "Pending": "orange",
                                "Approved": "green",
                                "Rejected": "red"
                            }.get(status, "gray")

                            st.badge(status, color=status_color)

                        st.divider()

                        col1, col2 = st.columns(2)

                        with col1:
                            st.caption("START DATE")
                            st.write(start_date)

                            st.caption("REQUESTED DAYS")
                            st.write(requested_days)

                        with col2:
                            st.caption("END DATE")
                            st.write(end_date)

                            st.caption("REQUESTED AT")
                            st.write(requested_at)

            else:
                st.info("You have no leave requests.")

            st.divider()

            # ==================================
            # APPLY FOR LEAVE
            # ==================================

            st.subheader("📝 Apply for Leave")

            st.caption(
                "Complete the form below to submit a new leave request."
            )

            leave_types = get_leave_types()

            if leave_types:

                leave_options = {
                    leave[1]: leave[0]
                    for leave in leave_types
                }

                with st.container(border=True):

                    with st.form("apply_leave_form"):

                        selected_leave = st.selectbox(
                            "Leave Type",
                            options=list(leave_options.keys())
                        )

                        col1, col2 = st.columns(2)

                        with col1:
                            start_date = st.date_input(
                                "Start Date"
                            )

                        with col2:
                            end_date = st.date_input(
                                "End Date"
                            )

                        reason = st.text_area(
                            "Reason for Leave",
                            placeholder="Enter your reason..."
                        )

                        submit_button = st.form_submit_button(
                            "Submit Leave Request",
                            use_container_width=True
                        )

                        if submit_button:

                            if end_date < start_date:
                                st.error(
                                    "End Date cannot be before Start Date."
                                )

                            elif not reason.strip():
                                st.error(
                                    "Please enter a reason for your leave."
                                )

                            else:

                                requested_days = (
                                    end_date - start_date
                                ).days + 1

                                leave_type_id = leave_options[
                                    selected_leave
                                ]

                                allowed, message = validate_leave_balance(
                                    st.session_state.employee_id,
                                    leave_type_id,
                                    requested_days
                                )

                                if not allowed:
                                    st.error(message)

                                else:

                                    success, message = submit_leave_request(
                                        st.session_state.employee_id,
                                        leave_type_id,
                                        start_date.isoformat(),
                                        end_date.isoformat(),
                                        requested_days,
                                        reason
                                    )

                                    if success:
                                        st.success(message)
                                        st.info(
                                            "Your request is Pending HR approval."
                                        )
                                        st.rerun()

                                    else:
                                        st.error(message)

            else:
                st.info("No leave types are currently available.")

# ==========================================
#         HR AI ASSISTANT CHAT
# ==========================================
        if selected_page == "HR Assistant":

            st.markdown(
                """
                <div class="dashboard-hero">
                    <h2>🤖 HR AI Assistant</h2>
                    <p>Your intelligent assistant for company policies and employee information.</p>
                    <p>Ask questions and get answers based on your HR knowledge base.</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="dashboard-section">Chat with HR Assistant</div>',
                unsafe_allow_html=True
            )
            employee_id = st.session_state.employee_id

            chat_key = f"chat_messages_{employee_id}"

            if chat_key not in st.session_state:
                st.session_state[chat_key] = []

            # Display conversation history
            for message in st.session_state[chat_key]:

                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

                    if message.get("sources"):
                        with st.expander("📚 View Sources"):
                            for source in message["sources"]:
                                st.write(source)

            # Employee enters a question
            user_query = st.chat_input(
                "Ask your HR Assistant..."
            )

            if user_query:

                st.session_state[chat_key].append({
                    "role": "user",
                    "content": user_query
                })

                with st.chat_message("user"):
                    st.markdown(user_query)

                with st.chat_message("assistant"):

                    with st.spinner("Searching HR policies..."):

                        try:
                            
                            if is_employee_data_question(user_query):

                                answer = answer_employee_question(
                                    user_query,
                                    st.session_state.employee_id
                                )

                                sources = ["Private Employee Database"]

                            else:

                                qa_chain = get_policy_qa_chain()

                                response = qa_chain.invoke({
                                    "question": user_query
                                })

                                answer = response["result"]

                                sources = []
                                seen_sources = set()

                                for document in response.get("source_documents", []):

                                    source = document.metadata.get("source", "Unknown")
                                    page = document.metadata.get("page", "Unknown")

                                    source_text = f"File: {source} | Page: {page}"

                                    if source_text not in seen_sources:
                                        seen_sources.add(source_text)
                                        sources.append(source_text)


                            st.markdown(answer)

                            if sources:
                                with st.expander("📚 View Sources"):
                                    for source in sources:
                                        st.write(source)

                            st.session_state[chat_key].append({

                                "role": "assistant",
                                "content": answer,
                                "sources": sources
                            })

                        except Exception as error:
                            st.error(f"AI Assistant Error: {error}")
        # Logout
        if st.button("Logout", use_container_width=True):

            st.session_state.logged_in = False
            st.session_state.employee_id = None
            st.session_state.full_name = None

            st.rerun()



# ==========================================
# 8. REGISTER AND LOGIN PAGES
# ==========================================

else:

    register_tab, login_tab = st.tabs(
        ["Create Account", "Login"]
    )

    # --------------------------------------
    # REGISTER
    # --------------------------------------

    with register_tab:

        st.subheader("Create Employee Account")

        with st.form("register_form"):

            reg_employee_id = st.text_input(
                "Employee ID"
            ).strip()

            reg_password = st.text_input(
                "Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if register_button:

                if not reg_employee_id or not reg_password:
                    st.error("Please fill in all required fields.")

                elif reg_password != confirm_password:
                    st.error("Passwords do not match.")

                elif len(reg_password.encode("utf-8")) > 72:
                    st.error("Password must not exceed 72 bytes.")

                elif len(reg_password) < 8:
                    st.error("Password must be at least 8 characters.")

                else:
                    success, message = register_user(
                        reg_employee_id,
                        reg_password
                    )

                    if success:
                        st.success(message)
                        st.info("You can now log in.")

                    else:
                        st.error(message)
        

    # --------------------------------------
    # LOGIN
    # --------------------------------------

    with login_tab:

        st.subheader("Employee Login")

        with st.form("login_form"):

            login_employee_id = st.text_input(
                "Employee ID",
                key="login_employee_id"
            ).strip()

            login_password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if login_button:

                    if not login_employee_id or not login_password:
                        st.error("Please enter Employee ID and Password.")

                    else:
                        success, full_name, role = login_user(
                                        login_employee_id,
                                        login_password
                                    )

                    if success:

                        st.session_state.logged_in = True
                        st.session_state.employee_id = login_employee_id
                        st.session_state.full_name = full_name
                        st.session_state.role = role

                        st.rerun()

                    else:
                        st.error("Invalid Employee ID or Password.")
