
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import hmac
import io
import re
from datetime import datetime


# ==========================================================
# 1. APP CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="EduScope",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_FILE = "eduscope.db"

CATEGORIES = {
    "Summer Programs": {
        "icon": "🌞",
        "description": "Explore summer schools, academic programs and research opportunities."
    },
    "Competitions": {
        "icon": "🏆",
        "description": "Explore academic, creative and other competitions."
    },
    "Extracurricular Activities": {
        "icon": "🎨",
        "description": "Explore activities beyond classroom learning."
    },
    "Admitted Students": {
        "icon": "🎓",
        "description": "Browse admitted student information."
    }
}


# ==========================================================
# 2. RESPONSIVE LIGHT DESIGN
# ==========================================================

st.markdown("""
<style>

/* -------------------------
   MAIN BACKGROUND
-------------------------- */

.stApp {
    background: #F7FAFD;
    color: #526B83;
}

[data-testid="stAppViewContainer"] {
    background: #F7FAFD;
}

[data-testid="stHeader"] {
    background: rgba(247, 250, 253, 0.95);
}

/* Main content width and spacing */

.block-container {
    max-width: 1450px;
    padding: 2rem 2rem 3rem 2rem;
}

/* -------------------------
   TEXT AND HEADINGS
-------------------------- */

h1, h2, h3, h4, h5 {
    color: #587B9E !important;
    font-weight: 650 !important;
}

p, label, li {
    color: #607991;
}

small {
    color: #7890A7;
}

/* -------------------------
   SIDEBAR
-------------------------- */

[data-testid="stSidebar"] {
    background: #EDF4FB;
    border-right: 1px solid #DCE8F3;
}

[data-testid="stSidebar"] > div:first-child {
    background: #EDF4FB;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #587B9E !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #607991 !important;
}

/* Sidebar navigation */

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    border-radius: 9px;
    padding: 7px 9px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #587B9E !important;
}

/* -------------------------
   CARDS
-------------------------- */

.edu-card {
    background: #FFFFFF;
    border: 1px solid #E0EAF4;
    border-radius: 15px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 3px 12px rgba(130, 160, 190, 0.06);
    margin-bottom: 10px;
}

.edu-card h3 {
    color: #587B9E !important;
    font-size: 19px;
    margin: 0 0 10px 0;
}

.edu-card p {
    color: #71889F !important;
    font-size: 14px;
    line-height: 1.6;
}

/* -------------------------
   BUTTONS
-------------------------- */

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: #E4EFFA !important;
    color: #4F7398 !important;
    border: 1px solid #C9DCEC !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
    min-height: 42px;
    box-shadow: none !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #D8E9F8 !important;
    color: #45698E !important;
    border-color: #B7D1E8 !important;
}

.stButton > button:focus,
.stDownloadButton > button:focus {
    outline: 2px solid #A9C9E5 !important;
    outline-offset: 2px;
}

/* -------------------------
   INPUT FIELDS
-------------------------- */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: #FFFFFF !important;
    color: #526B83 !important;
    border: 1px solid #CEDDEB !important;
    border-radius: 8px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #8A9EB1 !important;
}

/* -------------------------
   SELECT BOXES
-------------------------- */

div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-color: #CEDDEB !important;
    color: #526B83 !important;
}

div[data-baseweb="select"] span {
    color: #526B83 !important;
}

/* Dropdown menu */

div[data-baseweb="popover"] {
    background: #FFFFFF !important;
    border: 1px solid #DCE8F3 !important;
    border-radius: 9px !important;
}

div[data-baseweb="menu"] {
    background: #FFFFFF !important;
}

div[data-baseweb="option"] {
    background: #FFFFFF !important;
    color: #526B83 !important;
}

div[data-baseweb="option"]:hover {
    background: #EAF3FB !important;
    color: #4F7398 !important;
}

/* Multi-select tags */

span[data-baseweb="tag"] {
    background: #E4EFFA !important;
    color: #4F7398 !important;
}

/* -------------------------
   TABS
-------------------------- */

.stTabs [data-baseweb="tab-list"] {
    background: #EEF4FA;
    padding: 5px;
    border-radius: 10px;
    gap: 5px;
}

.stTabs [data-baseweb="tab"] {
    color: #587B9E !important;
    background: transparent !important;
    border-radius: 8px;
}

.stTabs [aria-selected="true"] {
    background: #FFFFFF !important;
    color: #4F7398 !important;
}

/* -------------------------
   FILE UPLOADER
-------------------------- */

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1px dashed #BDD2E6;
    border-radius: 12px;
    padding: 12px;
}

[data-testid="stFileUploader"] section {
    background: #FFFFFF;
}

[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span {
    color: #607991 !important;
}

/* -------------------------
   DATA TABLE
-------------------------- */

[data-testid="stDataFrame"] {
    border: 1px solid #E0EAF4;
    border-radius: 10px;
    overflow: hidden;
}

/* -------------------------
   METRICS
-------------------------- */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E0EAF4;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stMetricLabel"] {
    color: #71889F !important;
}

[data-testid="stMetricValue"] {
    color: #587B9E !important;
}

/* -------------------------
   ALERTS
-------------------------- */

.stAlert {
    border-radius: 10px;
}

/* Dividers */

hr {
    border-color: #E0EAF4 !important;
}

/* -------------------------
   MOBILE RESPONSIVENESS
-------------------------- */

@media screen and (max-width: 768px) {

    .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem;
    }

    h1 {
        font-size: 1.7rem !important;
    }

    h2 {
        font-size: 1.4rem !important;
    }

    h3 {
        font-size: 1.15rem !important;
    }

    .edu-card {
        padding: 16px;
        min-height: auto;
    }

    .stButton > button,
    .stDownloadButton > button {
        width: 100%;
        min-height: 44px;
    }

    [data-testid="stMetric"] {
        padding: 10px;
    }

    .stTabs [data-baseweb="tab-list"] {
        flex-wrap: wrap;
    }

    .stTabs [data-baseweb="tab"] {
        font-size: 12px;
    }

}

/* -------------------------
   TABLET AND SMALL LAPTOP
-------------------------- */

@media screen and (min-width: 769px) and (max-width: 1100px) {

    .block-container {
        padding: 1.5rem;
    }

}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. DATABASE SETUP
# ==========================================================

def connect_db():
    return sqlite3.connect(DB_FILE, check_same_thread=False)


def initialize_database():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS databases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            filename TEXT NOT NULL,
            file_data BLOB NOT NULL,
            uploaded_by TEXT,
            uploaded_at TEXT
        )
    """)

    # Support older EduScope database versions
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]

    if "is_active" not in columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN is_active INTEGER DEFAULT 1
        """)

    conn.commit()
    conn.close()


initialize_database()


# ==========================================================
# 4. PASSWORD FUNCTIONS
# ==========================================================

def create_password_hash(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    ).hex()

    return password_hash, salt


def verify_password(password, stored_hash, salt):

    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    ).hex()

    return hmac.compare_digest(entered_hash, stored_hash)


# ==========================================================
# 5. USER MANAGEMENT
# ==========================================================

def user_count():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    result = cursor.fetchone()[0]

    conn.close()
    return result


def create_user(name, email, password, role):

    password_hash, salt = create_password_hash(password)

    conn = connect_db()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO users
            (name, email, password_hash, salt, role, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?)
        """, (
            name.strip(),
            email.strip().lower(),
            password_hash,
            salt,
            role,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_user(email):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, password_hash, salt, role, is_active
        FROM users
        WHERE email = ?
    """, (email.strip().lower(),))

    result = cursor.fetchone()
    conn.close()

    return result


def get_user_by_id(user_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, role, is_active
        FROM users
        WHERE id = ?
    """, (user_id,))

    result = cursor.fetchone()
    conn.close()

    return result


def get_all_users():

    conn = connect_db()

    df = pd.read_sql_query("""
        SELECT id, name, email, role, is_active, created_at
        FROM users
        ORDER BY id
    """, conn)

    conn.close()
    return df


def change_account_status(user_id, status):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET is_active = ?
        WHERE id = ? AND role = 'Counsellor'
    """, (status, user_id))

    conn.commit()
    conn.close()


def remove_counsellor(user_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM users
        WHERE id = ? AND role = 'Counsellor'
    """, (user_id,))

    conn.commit()
    conn.close()


# ==========================================================
# 6. DATABASE FILE MANAGEMENT
# ==========================================================

def save_database(category, uploaded_file, admin_email):

    file_data = uploaded_file.getvalue()

    try:
        excel = pd.ExcelFile(io.BytesIO(file_data))

        if not excel.sheet_names:
            return False, "No worksheets found in the Excel file."

    except Exception:
        return False, "Please upload a valid Excel workbook."

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO databases
        (category, filename, file_data, uploaded_by, uploaded_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        category,
        uploaded_file.name,
        file_data,
        admin_email,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    return True, "Database uploaded successfully."


def get_database_list(category=None):

    conn = connect_db()

    if category:

        df = pd.read_sql_query("""
            SELECT id, category, filename, uploaded_by, uploaded_at
            FROM databases
            WHERE category = ?
            ORDER BY uploaded_at DESC
        """, conn, params=(category,))

    else:

        df = pd.read_sql_query("""
            SELECT id, category, filename, uploaded_by, uploaded_at
            FROM databases
            ORDER BY uploaded_at DESC
        """, conn)

    conn.close()
    return df


def get_database_file(database_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT filename, file_data
        FROM databases
        WHERE id = ?
    """, (database_id,))

    result = cursor.fetchone()
    conn.close()

    return result


def remove_database(database_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM databases WHERE id = ?",
        (database_id,)
    )

    conn.commit()
    conn.close()


def get_database_count(category):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM databases WHERE category = ?",
        (category,)
    )

    result = cursor.fetchone()[0]
    conn.close()

    return result


# ==========================================================
# 7. SESSION STATE
# ==========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "navigation" not in st.session_state:
    st.session_state.navigation = "Dashboard"


def navigate_to(page):

    st.session_state.page = page
    st.session_state.navigation = page


def sync_navigation():

    st.session_state.page = st.session_state.navigation


def logout():

    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.page = "Dashboard"
    st.session_state.navigation = "Dashboard"

    st.rerun()


# Check whether the account still exists and is active

if st.session_state.logged_in:

    active_user = get_user_by_id(st.session_state.user_id)

    if active_user is None or active_user[4] != 1:

        st.session_state.logged_in = False
        st.session_state.user_id = None

        st.session_state.page = "Dashboard"
        st.session_state.navigation = "Dashboard"

        st.warning(
            "Your account is inactive or has been deleted. Please contact Admin."
        )

        st.rerun()


# ==========================================================
# 8. FIRST ADMIN ACCOUNT
# ==========================================================

def first_admin_setup():

    st.title("🎓 EduScope")
    st.subheader("Create Your Admin Account")

    st.write(
        "Welcome! Create the first Admin account to start using EduScope."
    )

    with st.container():

        with st.form("first_admin_form"):

            name = st.text_input("Admin Name")
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")
            confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Admin Account",
                use_container_width=True
            )

            if submitted:

                if not name.strip() or not email.strip():
                    st.error("Please enter your name and email.")

                elif not re.match(
                    r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                    email
                ):
                    st.error("Enter a valid email address.")

                elif len(password) < 10:
                    st.error("Password must have at least 10 characters.")

                elif password != confirm:
                    st.error("Passwords do not match.")

                else:

                    success = create_user(
                        name,
                        email,
                        password,
                        "Admin"
                    )

                    if success:
                        st.success("Admin account created successfully.")
                        st.rerun()

                    else:
                        st.error("This email is already registered.")


# ==========================================================
# 9. LOGIN PAGE
# ==========================================================

def login_page():

    st.title("🎓 EduScope")
    st.subheader("Student Opportunity Platform")

    st.write(
        "Welcome back! Log in to explore student opportunities."
    )

    with st.container():

        st.markdown("### Login to your account")

        with st.form("login_form"):

            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                user = get_user(email)

                if user is None:

                    st.error("Account not found.")

                elif user[6] != 1:

                    st.error("Your account is disabled. Contact Admin.")

                elif verify_password(password, user[3], user[4]):

                    st.session_state.logged_in = True
                    st.session_state.user_id = user[0]

                    navigate_to("Dashboard")
                    st.rerun()

                else:

                    st.error("Incorrect email or password.")


# ==========================================================
# 10. DASHBOARD
# ==========================================================

def dashboard_page():

    st.title("Dashboard")

    st.write(
        "Explore the available student opportunity databases."
    )

    categories = list(CATEGORIES.items())

    for start in range(0, len(categories), 2):

        columns = st.columns(2)

        for position, column in enumerate(columns):

            index = start + position

            if index >= len(categories):
                continue

            category, details = categories[index]

            icon = details["icon"]
            description = details["description"]

            total = get_database_count(category)

            with column:

                st.markdown(f"""
                <div class="edu-card">
                    <h3>{icon} {category}</h3>
                    <p>{description}</p>
                    <p><b>Uploaded files:</b> {total}</p>
                </div>
                """, unsafe_allow_html=True)

                st.button(
                    f"Explore {category}",
                    key=f"explore_{index}",
                    use_container_width=True,
                    on_click=navigate_to,
                    args=(category,)
                )


# ==========================================================
# 11. DATABASE EXPLORER
# ==========================================================

def database_explorer(category):

    st.title(category)

    st.write(
        "Search, filter, view and download opportunity information."
    )

    files = get_database_list(category)

    if files.empty:

        st.info("No database has been uploaded in this category yet.")
        return

    file_options = {
        f"{row['filename']} | {row['uploaded_at']}": row["id"]
        for _, row in files.iterrows()
    }

    selected_file = st.selectbox(
        "Select Database",
        list(file_options.keys())
    )

    database_id = file_options[selected_file]

    file_record = get_database_file(database_id)

    if file_record is None:

        st.error("Database file not found.")
        return

    filename, file_data = file_record

    try:

        excel = pd.ExcelFile(io.BytesIO(file_data))

    except Exception:

        st.error("Unable to open the selected Excel file.")
        return

    st.markdown("### Select Worksheet")

    sheet_name = st.selectbox(
        "Choose a worksheet",
        excel.sheet_names
    )

    try:

        df = pd.read_excel(
            io.BytesIO(file_data),
            sheet_name=sheet_name
        )

    except Exception as error:

        st.error(f"Unable to read worksheet: {error}")
        return

    if df.empty:

        st.warning("This worksheet does not contain any records.")
        return

    # Overview

    st.markdown("### Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Worksheets", len(excel.sheet_names))

    st.divider()

    # Search

    st.markdown("### Search")

    search = st.text_input(
        "Search across all columns",
        placeholder="Enter a program name, keyword, subject..."
    )

    filtered_df = df.copy()

    if search.strip():

        mask = filtered_df.astype(str).apply(
            lambda column: column.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[mask]

    # Filters

    st.markdown("### Filters")

    filter_columns = st.multiselect(
        "Select filter columns",
        options=list(df.columns)
    )

    for column in filter_columns:

        available_values = (
            df[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_values = st.multiselect(
            f"Select values for {column}",
            options=available_values,
            key=f"filter_{database_id}_{sheet_name}_{column}"
        )

        if selected_values:

            filtered_df = filtered_df[
                filtered_df[column].fillna("").astype(str).isin(
                    selected_values
                )
            ]

    st.divider()

    # Display columns

    st.markdown("### Choose Display Columns")

    display_columns = st.multiselect(
        "Select the columns you want to see",
        options=list(df.columns),
        default=list(df.columns)
    )

    if not display_columns:

        st.warning("Select at least one column to display.")
        return

    display_df = filtered_df[display_columns]

    # Table

    st.markdown("### Database Records")

    st.caption(
        f"Showing {len(display_df)} records from {len(df)} total records."
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # Downloads

    st.markdown("### Download Data")

    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        display_df.to_excel(
            writer,
            index=False,
            sheet_name="Filtered Data"
        )

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name=f"{category}_{sheet_name}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "Download Excel",
            data=excel_buffer.getvalue(),
            file_name=f"{category}_{sheet_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


# ==========================================================
# 12. ADMIN - ADD DATABASE
# ==========================================================

def add_database_page():

    st.title("Add Database")

    st.write(
        "Upload and manage Excel workbooks for each opportunity category."
    )

    tabs = st.tabs(list(CATEGORIES.keys()))

    for category, tab in zip(CATEGORIES.keys(), tabs):

        with tab:

            st.markdown(f"### Upload {category}")

            uploaded_file = st.file_uploader(
                "Choose an Excel workbook",
                type=["xlsx", "xls"],
                key=f"upload_{category}"
            )

            if uploaded_file is not None:

                st.info(f"Selected file: {uploaded_file.name}")

                if st.button(
                    "Upload Database",
                    key=f"upload_button_{category}"
                ):

                    success, message = save_database(
                        category,
                        uploaded_file,
                        st.session_state.user_email
                    )

                    if success:

                        st.success(message)
                        st.rerun()

                    else:

                        st.error(message)

            st.divider()

            st.markdown("### Uploaded Files")

            uploaded_files = get_database_list(category)

            if uploaded_files.empty:

                st.info("No files uploaded yet.")

            else:

                st.dataframe(
                    uploaded_files[
                        ["filename", "uploaded_by", "uploaded_at"]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

                options = {
                    f"{row['filename']} (ID: {row['id']})": row["id"]
                    for _, row in uploaded_files.iterrows()
                }

                selected_delete = st.selectbox(
                    "Select a file to delete",
                    list(options.keys()),
                    key=f"delete_{category}"
                )

                confirm = st.checkbox(
                    "I confirm that I want to delete this file.",
                    key=f"confirm_{category}"
                )

                if st.button(
                    "Delete Selected File",
                    key=f"delete_button_{category}"
                ):

                    if confirm:

                        remove_database(options[selected_delete])

                        st.success("Database deleted successfully.")
                        st.rerun()

                    else:

                        st.warning("Please confirm before deleting.")


# ==========================================================
# 13. ADMIN - MANAGE COUNSELLOR ACCOUNTS
# ==========================================================

def manage_users_page():

    st.title("Manage Counsellor Accounts")

    st.write(
        "Only Admin can create, disable and delete Counsellor accounts."
    )

    st.markdown("### Create New Counsellor")

    with st.form("create_counsellor_form"):

        name = st.text_input("Counsellor Name")
        email = st.text_input("Counsellor Email")

        password = st.text_input(
            "Temporary Password",
            type="password"
        )

        confirm = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Create Counsellor Account",
            use_container_width=True
        )

        if submitted:

            if not name.strip() or not email.strip():

                st.error("Enter the counsellor name and email.")

            elif not re.match(
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                email
            ):

                st.error("Enter a valid email address.")

            elif len(password) < 10:

                st.error("Password must contain at least 10 characters.")

            elif password != confirm:

                st.error("Passwords do not match.")

            else:

                success = create_user(
                    name,
                    email,
                    password,
                    "Counsellor"
                )

                if success:

                    st.success("Counsellor account created successfully.")
                    st.rerun()

                else:

                    st.error("This email address is already registered.")

    st.divider()

    st.markdown("### Existing Counsellor Accounts")

    users = get_all_users()

    counsellors = users[
        users["role"] == "Counsellor"
    ].copy()

    if counsellors.empty:

        st.info("No Counsellor accounts have been created.")
        return

    counsellors["Status"] = counsellors["is_active"].map({
        1: "Active",
        0: "Disabled"
    })

    st.dataframe(
        counsellors[
            ["name", "email", "Status", "created_at"]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("### Update Account Access")

    account_options = {
        f"{row['name']} - {row['email']}": row["id"]
        for _, row in counsellors.iterrows()
    }

    selected_account = st.selectbox(
        "Select Counsellor",
        list(account_options.keys())
    )

    selected_id = account_options[selected_account]

    selected_user = counsellors[
        counsellors["id"] == selected_id
    ].iloc[0]

    if selected_user["is_active"] == 1:

        if st.button("Disable Account"):

            change_account_status(selected_id, 0)

            st.success("Counsellor account disabled.")
            st.rerun()

    else:

        if st.button("Enable Account"):

            change_account_status(selected_id, 1)

            st.success("Counsellor account enabled.")
            st.rerun()

    st.divider()

    st.markdown("### Delete Account")

    st.warning(
        "Deleting an account permanently removes that Counsellor's login."
    )

    confirm_delete = st.checkbox(
        "I confirm that I want to permanently delete this account."
    )

    if st.button("Delete Counsellor Account"):

        if confirm_delete:

            remove_counsellor(selected_id)

            st.success("Counsellor account deleted.")
            st.rerun()

        else:

            st.warning("Please confirm before deleting.")


# ==========================================================
# 14. MAIN APPLICATION
# ==========================================================

if user_count() == 0:

    first_admin_setup()

elif not st.session_state.logged_in:

    login_page()

else:

    current_user = get_user_by_id(
        st.session_state.user_id
    )

    user_name = current_user[1]
    user_email = current_user[2]
    user_role = current_user[3]

    st.session_state.user_email = user_email

    # SIDEBAR

    with st.sidebar:

        st.markdown("# 🎓 EduScope")

        st.caption("Student Opportunity Platform")

        st.divider()

        st.markdown(f"**Welcome, {user_name}**")

        st.caption(f"Account: {user_role}")

        st.divider()

        available_pages = [
            "Dashboard",
            "Summer Programs",
            "Competitions",
            "Extracurricular Activities",
            "Admitted Students"
        ]

        if user_role == "Admin":

            available_pages.extend([
                "Add Database",
                "Manage Users"
            ])

        if st.session_state.navigation not in available_pages:

            st.session_state.navigation = "Dashboard"
            st.session_state.page = "Dashboard"

        st.radio(
            "Navigation",
            available_pages,
            key="navigation",
            on_change=sync_navigation
        )

        st.divider()

        st.button(
            "Logout",
            use_container_width=True,
            on_click=logout
        )

    # PAGE DISPLAY

    page = st.session_state.page

    if page == "Dashboard":

        dashboard_page()

    elif page in CATEGORIES:

        database_explorer(page)

    elif page == "Add Database" and user_role == "Admin":

        add_database_page()

    elif page == "Manage Users" and user_role == "Admin":

        manage_users_page()

    else:

        st.error("You do not have permission to access this page.")
