
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import io
import re
from datetime import datetime

# --------------------------------------------------
# APP CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="EduScope | Student Opportunity Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_FILE = "eduscope.db"

DATABASE_CATEGORIES = [
    "Summer Programs",
    "Competitions",
    "Extracurricular Activities",
    "Admitted Students"
]

# --------------------------------------------------
# LIGHT THEME - NO DARK COLOURS
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #F7FAFD;
    color: #607D99;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #EDF5FC;
    border-right: 1px solid #DCEAF6;
}

[data-testid="stSidebar"] * {
    color: #6485A5 !important;
}

/* Headings */
h1, h2, h3, h4 {
    color: #6689AC !important;
}

/* Normal text */
p, label, span, div {
    font-weight: 400;
}

/* Cards */
.edu-card {
    background-color: #FFFFFF;
    border: 1px solid #E2EDF7;
    border-radius: 15px;
    padding: 22px;
    min-height: 135px;
    box-shadow: 0 2px 8px rgba(130, 160, 190, 0.07);
}

.edu-card h3 {
    color: #6689AC;
    font-size: 20px;
    margin-bottom: 10px;
}

.edu-card p {
    color: #7892AA;
    font-size: 14px;
}

/* Buttons - pastel blue */
.stButton > button,
.stDownloadButton > button {
    background-color: #E3EFFB !important;
    color: #527CA3 !important;
    border: 1px solid #C9DDF0 !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
    min-height: 40px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #D5E7F8 !important;
    color: #456F96 !important;
    border-color: #B9D2EA !important;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #58738E !important;
    border: 1px solid #D4E2EF !important;
    border-radius: 8px !important;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #58738E !important;
    border-color: #D4E2EF !important;
}

/* Dropdown options */
div[data-baseweb="popover"],
div[data-baseweb="menu"],
ul[data-testid="stSelectboxVirtualDropdown"] {
    background-color: #FFFFFF !important;
}

div[data-baseweb="option"] {
    background-color: #FFFFFF !important;
    color: #58738E !important;
}

div[data-baseweb="option"]:hover {
    background-color: #EAF3FC !important;
    color: #527CA3 !important;
}

/* Selected items */
.stMultiSelect span[data-baseweb="tag"] {
    background-color: #E3EFFB !important;
    color: #527CA3 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background-color: #F0F6FC;
    border-radius: 10px;
    padding: 5px;
}

.stTabs [data-baseweb="tab"] {
    color: #6689AC !important;
}

.stTabs [aria-selected="true"] {
    background-color: #FFFFFF !important;
    color: #527CA3 !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background-color: #FFFFFF;
    border: 1px dashed #BFD5E9;
    border-radius: 12px;
    padding: 10px;
}

[data-testid="stFileUploader"] * {
    color: #6485A5 !important;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #E2EDF7;
    border-radius: 10px;
}

/* Alerts */
.stAlert {
    border-radius: 10px;
}

/* Horizontal divider */
hr {
    border-color: #DFEAF4;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    return sqlite3.connect(DB_FILE, check_same_thread=False)


def initialize_database():
    conn = get_connection()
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

    # Migration for older EduScope databases
    cursor.execute("PRAGMA table_info(users)")
    existing_columns = [row[1] for row in cursor.fetchall()]

    if "is_active" not in existing_columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN is_active INTEGER DEFAULT 1
        """)

    conn.commit()
    conn.close()


initialize_database()


# --------------------------------------------------
# PASSWORD SECURITY
# --------------------------------------------------

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    ).hex()


def create_password_hash(password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)
    return password_hash, salt


def verify_password(password, stored_hash, salt):
    return secrets.compare_digest(
        hash_password(password, salt),
        stored_hash
    )


# --------------------------------------------------
# USER FUNCTIONS
# --------------------------------------------------

def get_user_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def create_user(name, email, password, role):
    password_hash, salt = create_password_hash(password)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users
            (name, email, password_hash, salt, role, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?)
        """, (
            name,
            email.lower().strip(),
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


def get_user_by_email(email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, password_hash, salt, role, is_active
        FROM users
        WHERE email = ?
    """, (email.lower().strip(),))

    user = cursor.fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, role, is_active
        FROM users
        WHERE id = ?
    """, (user_id,))

    user = cursor.fetchone()
    conn.close()
    return user


def get_all_users():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT id, name, email, role, is_active, created_at
        FROM users
        ORDER BY id
    """, conn)
    conn.close()
    return df


def update_user_status(user_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET is_active = ?
        WHERE id = ? AND role = 'Counsellor'
    """, (status, user_id))

    conn.commit()
    conn.close()


def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM users
        WHERE id = ? AND role = 'Counsellor'
    """, (user_id,))

    conn.commit()
    conn.close()


# --------------------------------------------------
# DATABASE FILE FUNCTIONS
# --------------------------------------------------

def save_database(category, uploaded_file, admin_email):
    file_data = uploaded_file.getvalue()

    try:
        excel_file = pd.ExcelFile(io.BytesIO(file_data))
        if not excel_file.sheet_names:
            return False, "The Excel file does not contain any worksheets."
    except Exception:
        return False, "Please upload a valid Excel workbook."

    conn = get_connection()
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


def get_databases(category=None):
    conn = get_connection()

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
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT filename, file_data
        FROM databases
        WHERE id = ?
    """, (database_id,))

    result = cursor.fetchone()
    conn.close()
    return result


def delete_database(database_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM databases WHERE id = ?",
        (database_id,)
    )

    conn.commit()
    conn.close()


def count_databases(category):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM databases WHERE category = ?",
        (category,)
    )

    count = cursor.fetchone()[0]
    conn.close()
    return count


# --------------------------------------------------
# SESSION MANAGEMENT
# --------------------------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "selected_database" not in st.session_state:
    st.session_state.selected_database = None


def logout():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.page = "Dashboard"
    st.session_state.selected_database = None
    st.rerun()


# No automatic time-based logout is configured.
# Account access remains available until Admin disables or deletes it.

if st.session_state.logged_in:
    current_user = get_user_by_id(st.session_state.user_id)

    if current_user is None or current_user[4] != 1:
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.page = "Dashboard"
        st.warning("Your account is no longer active. Please contact the Admin.")
        st.rerun()


# --------------------------------------------------
# FIRST ADMIN SETUP
# --------------------------------------------------

def first_admin_setup():
    st.markdown("<h1>🎓 EduScope</h1>", unsafe_allow_html=True)
    st.markdown("### Create your Admin account")
    st.write("Set up the first Admin account to start using EduScope.")

    with st.form("first_admin_form"):
        name = st.text_input("Admin Name")
        email = st.text_input("Admin Email")
        password = st.text_input("Create Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button("Create Admin Account")

        if submitted:
            if not name.strip() or not email.strip():
                st.error("Please enter your name and email.")
            elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
                st.error("Please enter a valid email address.")
            elif len(password) < 10:
                st.error("Password must contain at least 10 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                created = create_user(
                    name.strip(),
                    email,
                    password,
                    "Admin"
                )

                if created:
                    st.success("Admin account created. Please log in.")
                    st.rerun()
                else:
                    st.error("This email is already registered.")


# --------------------------------------------------
# LOGIN PAGE
# --------------------------------------------------

def login_page():
    st.markdown("<h1>🎓 Welcome to EduScope</h1>", unsafe_allow_html=True)
    st.markdown("#### Student Opportunity Platform")
    st.write("Log in to explore student opportunities.")

    left, center, right = st.columns([1, 1.3, 1])

    with center:
        st.markdown("""
        <div class="edu-card">
            <h3>Login to your account</h3>
            <p>Access the EduScope opportunity database.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:
                user = get_user_by_email(email)

                if user is None:
                    st.error("Account not found.")

                elif user[6] != 1:
                    st.error("Your account is inactive. Contact the Admin.")

                elif verify_password(password, user[3], user[4]):
                    st.session_state.logged_in = True
                    st.session_state.user_id = user[0]
                    st.session_state.page = "Dashboard"
                    st.rerun()

                else:
                    st.error("Incorrect email or password.")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

def dashboard_page():
    st.title("Dashboard")
    st.write("Explore the available student opportunity databases.")

    categories = [
        ("Summer Programs", "Explore summer schools, research and academic programmes.", "🌞"),
        ("Competitions", "Explore academic, creative and other competitions.", "🏆"),
        ("Extracurricular Activities", "Explore activities beyond classroom learning.", "🎨"),
        ("Admitted Students", "Browse admitted student information.", "🎓")
    ]

    for row_start in range(0, len(categories), 2):
        columns = st.columns(2)

        for index, column in enumerate(columns):
            item_index = row_start + index

            if item_index >= len(categories):
                continue

            category, description, emoji = categories[item_index]
            total = count_databases(category)

            with column:
                st.markdown(f"""
                <div class="edu-card">
                    <h3>{emoji} {category}</h3>
                    <p>{description}</p>
                    <p><b>Uploaded files:</b> {total}</p>
                </div>
                """, unsafe_allow_html=True)

                if st.button(
                    f"Explore {category}",
                    key=f"explore_{item_index}",
                    use_container_width=True
                ):
                    st.session_state.page = category
                    st.rerun()


# --------------------------------------------------
# DATABASE EXPLORER
# --------------------------------------------------

def database_explorer(category):
    st.title(category)
    st.write("Browse, search, filter and download database information.")

    databases = get_databases(category)

    if databases.empty:
        st.info("No database has been uploaded in this category yet.")
        return

    database_options = {
        f"{row['filename']} (Uploaded: {row['uploaded_at']})": row["id"]
        for _, row in databases.iterrows()
    }

    selected_file = st.selectbox(
        "Select Database File",
        options=list(database_options.keys()),
        key=f"file_{category}"
    )

    database_id = database_options[selected_file]
    file_record = get_database_file(database_id)

    if not file_record:
        st.error("The selected database could not be found.")
        return

    filename, file_data = file_record

    try:
        excel = pd.ExcelFile(io.BytesIO(file_data))
    except Exception:
        st.error("Unable to read this Excel workbook.")
        return

    st.markdown("### Select Worksheet")

    sheet_name = st.selectbox(
        "Choose a worksheet",
        excel.sheet_names,
        key=f"sheet_{database_id}"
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
        st.warning("This worksheet is empty.")
        return

    st.markdown("### Database Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Worksheet", sheet_name)

    st.divider()

    # SEARCH
    st.markdown("### Search")

    search_text = st.text_input(
        "Search across all columns",
        key=f"search_{database_id}_{sheet_name}",
        placeholder="Enter a name, keyword, subject or other information..."
    )

    filtered_df = df.copy()

    if search_text.strip():
        search_mask = filtered_df.astype(str).apply(
            lambda column: column.str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[search_mask]

    # FILTERS
    st.markdown("### Filters")

    filter_columns = st.multiselect(
        "Select columns to filter",
        options=list(filtered_df.columns),
        key=f"filter_columns_{database_id}_{sheet_name}"
    )

    for column in filter_columns:
        available_values = (
            filtered_df[column]
            .fillna("")
            .astype(str)
            .unique()
            .tolist()
        )

        selected_values = st.multiselect(
            f"Filter by {column}",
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

    # DISPLAY COLUMNS
    st.markdown("### Display Columns")

    selected_columns = st.multiselect(
        "Choose which columns you want to see",
        options=list(filtered_df.columns),
        default=list(filtered_df.columns),
        key=f"display_{database_id}_{sheet_name}"
    )

    if not selected_columns:
        st.warning("Please select at least one column to display.")
        return

    display_df = filtered_df[selected_columns]

    st.markdown("### Database Records")

    st.caption(
        f"Showing {len(display_df)} records out of {len(df)} total records."
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # DOWNLOADS
    st.markdown("### Download Data")

    csv_data = display_df.to_csv(index=False).encode("utf-8-sig")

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


# --------------------------------------------------
# ADMIN - ADD DATABASE
# --------------------------------------------------

def add_database_page():
    st.title("Add Database")
    st.write("Upload Excel workbooks into the appropriate database category.")

    tabs = st.tabs(DATABASE_CATEGORIES)

    for category, tab in zip(DATABASE_CATEGORIES, tabs):

        with tab:
            st.markdown(f"### Upload {category}")

            uploaded_file = st.file_uploader(
                f"Choose an Excel file for {category}",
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
            st.markdown(f"#### Uploaded {category} Files")

            files_df = get_databases(category)

            if files_df.empty:
                st.info("No files uploaded yet.")
            else:
                st.dataframe(
                    files_df[["filename", "uploaded_by", "uploaded_at"]],
                    use_container_width=True,
                    hide_index=True
                )

                file_options = {
                    f"{row['filename']} (ID: {row['id']})": row["id"]
                    for _, row in files_df.iterrows()
                }

                selected_to_delete = st.selectbox(
                    "Select a file to delete",
                    options=list(file_options.keys()),
                    key=f"delete_select_{category}"
                )

                confirm_delete = st.checkbox(
                    "I confirm that I want to delete this database file.",
                    key=f"confirm_delete_{category}"
                )

                if st.button(
                    "Delete Selected File",
                    key=f"delete_button_{category}"
                ):
                    if confirm_delete:
                        delete_database(
                            file_options[selected_to_delete]
                        )
                        st.success("Database file deleted.")
                        st.rerun()
                    else:
                        st.warning("Please confirm before deleting.")


# --------------------------------------------------
# ADMIN - MANAGE COUNSELLORS
# --------------------------------------------------

def manage_users_page():
    st.title("Manage Counsellor Accounts")
    st.write("Only Admin can create and manage Counsellor accounts.")

    st.markdown("### Create New Counsellor Account")

    with st.form("create_counsellor_form"):
        name = st.text_input("Counsellor Name")
        email = st.text_input("Counsellor Email")
        password = st.text_input(
            "Temporary Password",
            type="password"
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button("Create Counsellor Account")

        if submitted:
            if not name.strip() or not email.strip():
                st.error("Please enter the counsellor name and email.")
            elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
                st.error("Please enter a valid email address.")
            elif len(password) < 10:
                st.error("Password must contain at least 10 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                created = create_user(
                    name.strip(),
                    email,
                    password,
                    "Counsellor"
                )

                if created:
                    st.success("Counsellor account created successfully.")
                    st.rerun()
                else:
                    st.error("An account with this email already exists.")

    st.divider()

    st.markdown("### Existing Accounts")

    users_df = get_all_users()

    counsellors = users_df[
        users_df["role"] == "Counsellor"
    ].copy()

    if counsellors.empty:
        st.info("No Counsellor accounts have been created yet.")
        return

    counsellors["Account Status"] = counsellors["is_active"].map({
        1: "Active",
        0: "Disabled"
    })

    st.dataframe(
        counsellors[
            ["name", "email", "Account Status", "created_at"]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Update Counsellor Access")

    account_options = {
        f"{row['name']} - {row['email']}": row["id"]
        for _, row in counsellors.iterrows()
    }

    selected_account = st.selectbox(
        "Select Counsellor",
        options=list(account_options.keys())
    )

    selected_id = account_options[selected_account]

    selected_user = counsellors[
        counsellors["id"] == selected_id
    ].iloc[0]

    if selected_user["is_active"] == 1:
        if st.button("Disable Counsellor Account"):
            update_user_status(selected_id, 0)
            st.success("Counsellor account disabled.")
            st.rerun()
    else:
        if st.button("Enable Counsellor Account"):
            update_user_status(selected_id, 1)
            st.success("Counsellor account enabled.")
            st.rerun()

    st.divider()

    st.markdown("### Delete Counsellor Account")

    st.warning("Deleting an account permanently removes that user account.")

    confirm_delete = st.checkbox(
        "I confirm that I want to permanently delete this account."
    )

    if st.button("Delete Counsellor Account"):
        if confirm_delete:
            delete_user(selected_id)
            st.success("Counsellor account deleted.")
            st.rerun()
        else:
            st.warning("Please confirm before deleting.")


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if get_user_count() == 0:
    first_admin_setup()

elif not st.session_state.logged_in:
    login_page()

else:
    current_user = get_user_by_id(st.session_state.user_id)

    st.session_state.user_email = current_user[2]
    user_name = current_user[1]
    user_role = current_user[3]

    # SIDEBAR
    with st.sidebar:
        st.markdown("## 🎓 EduScope")
        st.caption("Student Opportunity Platform")

        st.divider()

        st.write(f"**Welcome, {user_name}**")
        st.caption(f"Account type: {user_role}")

        st.divider()

        pages = [
            "Dashboard",
            "Summer Programs",
            "Competitions",
            "Extracurricular Activities",
            "Admitted Students"
        ]

        if user_role == "Admin":
            pages.extend([
                "Add Database",
                "Manage Users"
            ])

        selected_page = st.radio(
            "Navigation",
            pages,
            key="navigation"
        )

        st.session_state.page = selected_page

        st.divider()

        if st.button("Logout", use_container_width=True):
            logout()

    # PAGE ROUTING
    if st.session_state.page == "Dashboard":
        dashboard_page()

    elif st.session_state.page in DATABASE_CATEGORIES:
        database_explorer(st.session_state.page)

    elif st.session_state.page == "Add Database":
        if user_role == "Admin":
            add_database_page()
        else:
            st.error("You do not have permission to access this page.")

    elif st.session_state.page == "Manage Users":
        if user_role == "Admin":
            manage_users_page()
        else:
            st.error("You do not have permission to access this page.")
