
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import io
import re
from contextlib import contextmanager
from datetime import datetime

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="EduScope | Student Opportunity Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_FILE = "eduscope.db"

CATEGORIES = {
    "Summer Programs": "☀️",
    "Competitions": "🏆",
    "Extracurricular Activities": "🎨",
    "Admitted Students": "🎓"
}

# =====================================================
# 2. DATABASE CONNECTION
# =====================================================

@contextmanager
def db_connection():
    conn = sqlite3.connect(DB_FILE)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialise_database():
    with db_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS databases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_data BLOB NOT NULL,
                uploaded_by TEXT,
                uploaded_at TEXT
            )
        """)


initialise_database()

# =====================================================
# 3. PASSWORD SECURITY
# =====================================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    ).hex()

    return hashed, salt


def verify_password(password, stored_hash, salt):

    hashed, _ = hash_password(password, salt)

    return secrets.compare_digest(
        hashed,
        stored_hash
    )


# =====================================================
# 4. USER MANAGEMENT
# =====================================================

def total_users():

    with db_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


def create_user(name, email, password, role):

    hashed, salt = hash_password(password)

    try:
        with db_connection() as conn:

            conn.execute("""
                INSERT INTO users
                (name, email, password, salt, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name.strip(),
                email.strip().lower(),
                hashed,
                salt,
                role,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))

        return True

    except sqlite3.IntegrityError:
        return False


def authenticate(email, password):

    with db_connection() as conn:

        user = conn.execute("""
            SELECT name, email, password, salt, role
            FROM users
            WHERE email = ?
        """, (email.strip().lower(),)).fetchone()

    if user:

        if verify_password(password, user[2], user[3]):

            return {
                "name": user[0],
                "email": user[1],
                "role": user[4]
            }

    return None


def get_all_users():

    with db_connection() as conn:

        return conn.execute("""
            SELECT name, email, role, created_at
            FROM users
            ORDER BY id
        """).fetchall()


# =====================================================
# 5. EXCEL DATABASE MANAGEMENT
# =====================================================

def save_database(category, filename, file_data, uploaded_by):

    with db_connection() as conn:

        conn.execute("""
            INSERT INTO databases
            (category, filename, file_data, uploaded_by, uploaded_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            category,
            filename,
            sqlite3.Binary(file_data),
            uploaded_by,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))


def get_databases(category=None):

    with db_connection() as conn:

        if category:

            return conn.execute("""
                SELECT id, filename, uploaded_at, uploaded_by
                FROM databases
                WHERE category = ?
                ORDER BY id DESC
            """, (category,)).fetchall()

        return conn.execute("""
            SELECT id, category, filename, uploaded_at, uploaded_by
            FROM databases
            ORDER BY id DESC
        """).fetchall()


def get_file(file_id):

    with db_connection() as conn:

        return conn.execute("""
            SELECT filename, file_data
            FROM databases
            WHERE id = ?
        """, (file_id,)).fetchone()


def delete_database(file_id):

    with db_connection() as conn:

        conn.execute(
            "DELETE FROM databases WHERE id = ?",
            (file_id,)
        )


# =====================================================
# 6. CUSTOM COLOUR DESIGN
# =====================================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #F5F8FC;
    color: #26364B;
}

/* Main content */

[data-testid="stMain"] {
    background-color: #F5F8FC;
}

/* General text */

.stApp p,
.stApp label,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {
    color: #26364B;
}

/* Sidebar - light blue */

[data-testid="stSidebar"] {
    background-color: #EAF1F8;
    border-right: 1px solid #D6E1ED;
}

[data-testid="stSidebar"] * {
    color: #17365D !important;
}

/* Sidebar radio navigation */

[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: transparent;
    border-radius: 8px;
    padding: 9px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: #D6E5F5;
}

/* Input fields */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #26364B !important;
    border: 1px solid #C5D2E0 !important;
    border-radius: 8px !important;
}

/* Select boxes */

.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #26364B !important;
    border-color: #C5D2E0 !important;
}

/* Dropdown options */

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background-color: #FFFFFF !important;
}

[data-baseweb="popover"] *,
[data-baseweb="menu"] * {
    color: #26364B !important;
}

/* Selected dropdown values */

.stSelectbox [data-baseweb="select"] *,
.stMultiSelect [data-baseweb="select"] * {
    color: #26364B !important;
}

/* File uploader */

[data-testid="stFileUploader"] {
    background-color: #FFFFFF;
    border: 1px dashed #9BB4CF;
    border-radius: 10px;
    padding: 10px;
}

[data-testid="stFileUploader"] * {
    color: #26364B !important;
}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {
    background-color: #3269AE;
    color: #FFFFFF !important;
    border: 1px solid #3269AE;
    border-radius: 8px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button *,
.stFormSubmitButton > button * {
    color: #FFFFFF !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #214D85;
    border-color: #214D85;
    color: #FFFFFF !important;
}

/* Download button */

.stDownloadButton > button {
    background-color: #E5EFF9;
    color: #17365D !important;
    border: 1px solid #B7CBE0;
    border-radius: 8px;
    font-weight: 600;
}

.stDownloadButton > button * {
    color: #17365D !important;
}

/* Cards */

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE5EF;
    border-radius: 12px;
}

/* Tabs */

.stTabs [data-baseweb="tab-list"] {
    background-color: #EAF1F8;
    border-radius: 9px;
    gap: 5px;
}

.stTabs [data-baseweb="tab"] {
    background-color: transparent;
    color: #17365D !important;
    border-radius: 8px;
}

.stTabs [data-baseweb="tab"] * {
    color: #17365D !important;
}

.stTabs [aria-selected="true"] {
    background-color: #FFFFFF !important;
    border-bottom: 3px solid #3269AE !important;
}

/* Metrics */

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE5EF;
    padding: 14px;
    border-radius: 10px;
}

/* Dataframes */

[data-testid="stDataFrame"] {
    border: 1px solid #DCE5EF;
    border-radius: 8px;
}

/* Headings */

.main-heading {
    color: #17365D;
    font-size: 34px;
    font-weight: 700;
}

.subtitle {
    color: #64758B;
    font-size: 16px;
}

/* Footer */

.footer {
    text-align: center;
    color: #75859A;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 7. SESSION STATE
# =====================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


def go_to_page(page):
    st.session_state.page = page


# =====================================================
# 8. FIRST ADMIN ACCOUNT SETUP
# =====================================================

if total_users() == 0:

    st.markdown(
        "<h1 style='text-align:center;color:#2457A6;'>🎓 EduScope</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<h3 style='text-align:center;color:#26364B;'>"
        "Create Your Admin Account</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#64758B;'>"
        "Set up your administrator account to get started."
        "</p>",
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        with st.container(border=True):

            with st.form("initial_admin"):

                name = st.text_input("Admin Name")
                email = st.text_input("Admin Email")

                password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create Admin Account",
                    use_container_width=True
                )

                if submitted:

                    if not all([name, email, password, confirm]):
                        st.error("Please complete all fields.")

                    elif not re.fullmatch(
                        r"[^@\s]+@[^@\s]+\.[^@\s]+",
                        email.strip()
                    ):
                        st.error("Please enter a valid email address.")

                    elif len(password) < 10:
                        st.error(
                            "Password must contain at least 10 characters."
                        )

                    elif password != confirm:
                        st.error("Passwords do not match.")

                    else:

                        create_user(
                            name,
                            email,
                            password,
                            "Admin"
                        )

                        st.success(
                            "Admin account created successfully!"
                        )

                        st.rerun()

    st.stop()


# =====================================================
# 9. LOGIN PAGE
# =====================================================

if not st.session_state.logged_in:

    st.markdown(
        "<h1 style='text-align:center;color:#2457A6;'>🎓 EduScope</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#64758B;'>"
        "Connecting Students with Opportunities."
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        with st.container(border=True):

            st.subheader("Welcome Back!")
            st.write("Sign in to access your account.")

            with st.form("login_form"):

                email = st.text_input("Email Address")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "Sign In",
                    use_container_width=True
                )

                if login_button:

                    user = authenticate(email, password)

                    if user:

                        st.session_state.logged_in = True
                        st.session_state.user = user
                        st.session_state.page = "Dashboard"

                        st.rerun()

                    else:
                        st.error("Incorrect email or password.")

    st.markdown(
        '<div class="footer">'
        'EduScope | Student Opportunity Platform'
        '</div>',
        unsafe_allow_html=True
    )

    st.stop()


# =====================================================
# 10. USER INFORMATION
# =====================================================

user = st.session_state.user
role = user["role"]


# =====================================================
# 11. SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown("# 🎓 EduScope")

    st.caption("Connecting Students with Opportunities.")

    st.divider()

    st.write(f"Welcome, **{user['name']}**")

    st.caption(f"Account: {role}")

    st.divider()

    pages = [
        "Dashboard",
        "Summer Programs",
        "Competitions",
        "Extracurricular Activities",
        "Admitted Students"
    ]

    if role == "Admin":
        pages += [
            "Add Database",
            "Manage Users"
        ]

    st.radio(
        "Navigation",
        pages,
        key="page",
        label_visibility="collapsed"
    )

    st.divider()

    if st.button("🚪 Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.user = None
        st.session_state.page = "Dashboard"

        st.rerun()


page = st.session_state.page


# =====================================================
# 12. DASHBOARD
# =====================================================

if page == "Dashboard":

    st.markdown(
        '<div class="main-heading">Welcome to EduScope</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Connecting Students with Opportunities.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Opportunity Databases")

    st.write(
        "Explore different student opportunity databases "
        "from one centralised platform."
    )

    all_files = get_databases()

    file_counts = {
        category: len(get_databases(category))
        for category in CATEGORIES
    }

    columns = st.columns(2)

    descriptions = {
        "Summer Programs":
            "Explore summer schools, academic programmes and enrichment opportunities.",

        "Competitions":
            "Explore academic competitions, challenges and student contests.",

        "Extracurricular Activities":
            "Explore activities, leadership programmes and student development.",

        "Admitted Students":
            "Explore admitted student information and admission-related records."
    }

    for index, category in enumerate(CATEGORIES):

        with columns[index % 2]:

            with st.container(border=True):

                st.subheader(
                    f"{CATEGORIES[category]} {category}"
                )

                st.write(descriptions[category])

                st.caption(
                    f"Uploaded Excel files: {file_counts[category]}"
                )

                st.button(
                    "Explore Database",
                    key=f"dashboard_{index}",
                    use_container_width=True,
                    on_click=go_to_page,
                    args=(category,)
                )

            st.write("")

    st.divider()

    st.subheader("Platform Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Database Files", len(all_files))
    c2.metric("Database Categories", len(CATEGORIES))
    c3.metric("Your Account", role)


# =====================================================
# 13. DATABASE EXPLORER
# =====================================================

elif page in CATEGORIES:

    st.markdown(
        f'<div class="main-heading">'
        f'{CATEGORIES[page]} {page}'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Browse, search, filter and download opportunity records.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    files = get_databases(page)

    if not files:

        st.info(
            f"No Excel database has been uploaded in {page} yet."
        )

        if role == "Admin":

            st.button(
                "Go to Add Database",
                on_click=go_to_page,
                args=("Add Database",)
            )

    else:

        file_options = {
            f"{item[1]} (File ID: {item[0]})": item[0]
            for item in files
        }

        selected_file = st.selectbox(
            "Select Excel Database",
            list(file_options.keys())
        )

        file_id = file_options[selected_file]

        file_record = get_file(file_id)

        if file_record:

            filename, file_bytes = file_record

            try:

                excel = pd.ExcelFile(
                    io.BytesIO(file_bytes)
                )

                st.write("**Select Worksheet / Category**")

                sheet = st.selectbox(
                    "Available worksheets",
                    excel.sheet_names,
                    label_visibility="collapsed"
                )

                df = pd.read_excel(
                    io.BytesIO(file_bytes),
                    sheet_name=sheet
                )

                df = df.dropna(how="all")

                st.divider()

                st.subheader("Database Overview")

                a, b = st.columns(2)

                a.metric("Total Records", len(df))
                b.metric("Total Columns", len(df.columns))

                # -----------------------------
                # SEARCH
                # -----------------------------

                st.subheader("Search Records")

                search_term = st.text_input(
                    "Search by name, subject, keyword or any other information",
                    placeholder="Type your search..."
                )

                filtered_df = df.copy()

                if search_term:

                    mask = filtered_df.astype(
                        "string"
                    ).fillna("").apply(
                        lambda column: column.str.contains(
                            search_term,
                            case=False,
                            regex=False
                        )
                    ).any(axis=1)

                    filtered_df = filtered_df[mask]

                # -----------------------------
                # COLUMN FILTERS
                # -----------------------------

                st.subheader("Filter Records")

                filter_columns = st.multiselect(
                    "Choose columns for filtering",
                    list(df.columns),
                    key=f"filters_{file_id}_{sheet}"
                )

                for index, column in enumerate(filter_columns):

                    values = sorted(
                        df[column]
                        .dropna()
                        .astype(str)
                        .unique()
                        .tolist()
                    )

                    selected_values = st.multiselect(
                        f"Select {column}",
                        values,
                        key=f"filter_value_{file_id}_{sheet}_{index}"
                    )

                    if selected_values:

                        filtered_df = filtered_df[
                            filtered_df[column]
                            .astype(str)
                            .isin(selected_values)
                        ]

                # -----------------------------
                # COLUMN VISIBILITY
                # -----------------------------

                st.subheader("Choose Visible Columns")

                selected_columns = st.multiselect(
                    "Select the columns you want to display",
                    list(df.columns),
                    default=list(df.columns),
                    key=f"columns_{file_id}_{sheet}"
                )

                st.divider()

                display_df = filtered_df[selected_columns]

                st.write(
                    f"**{len(filtered_df)} records found.**"
                )

                if selected_columns:

                    st.dataframe(
                        display_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    # CSV DOWNLOAD

                    csv_data = display_df.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    # EXCEL DOWNLOAD

                    excel_output = io.BytesIO()

                    with pd.ExcelWriter(
                        excel_output,
                        engine="openpyxl"
                    ) as writer:

                        display_df.to_excel(
                            writer,
                            index=False,
                            sheet_name="Filtered Records"
                        )

                    d1, d2 = st.columns(2)

                    with d1:

                        st.download_button(
                            "⬇️ Download CSV",
                            csv_data,
                            file_name="eduscope_filtered.csv",
                            mime="text/csv",
                            use_container_width=True
                        )

                    with d2:

                        st.download_button(
                            "⬇️ Download Excel",
                            excel_output.getvalue(),
                            file_name="eduscope_filtered.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )

                else:

                    st.warning(
                        "Please select at least one column to display."
                    )

            except Exception as error:

                st.error(
                    f"Unable to read the Excel database: {error}"
                )


# =====================================================
# 14. ADMIN - ADD DATABASE
# =====================================================

elif page == "Add Database" and role == "Admin":

    st.markdown(
        '<div class="main-heading">Add Database</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Upload and manage your four opportunity databases.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.info(
        "Choose the correct tab below. Each tab accepts "
        "Excel files for its own database category."
    )

    # Four separate upload tabs

    upload_tabs = st.tabs([
        "☀️ Summer Programs",
        "🏆 Competitions",
        "🎨 Extracurricular Activities",
        "🎓 Admitted Students"
    ])

    for index, category in enumerate(CATEGORIES):

        with upload_tabs[index]:

            st.subheader(
                f"{CATEGORIES[category]} Upload {category}"
            )

            st.write(
                f"Upload the Excel workbook belonging to {category}."
            )

            with st.form(
                key=f"upload_form_{index}"
            ):

                uploaded_file = st.file_uploader(
                    f"Choose {category} Excel File",
                    type=["xlsx", "xls"],
                    key=f"file_uploader_{index}"
                )

                upload_button = st.form_submit_button(
                    "Upload Excel Database",
                    use_container_width=True
                )

                if upload_button:

                    if uploaded_file is None:

                        st.error(
                            "Please select an Excel file first."
                        )

                    else:

                        try:

                            file_data = uploaded_file.getvalue()

                            # Validate Excel workbook and worksheets

                            excel = pd.ExcelFile(
                                io.BytesIO(file_data)
                            )

                            if not excel.sheet_names:
                                st.error(
                                    "The workbook does not contain worksheets."
                                )

                            else:

                                save_database(
                                    category,
                                    uploaded_file.name,
                                    file_data,
                                    user["email"]
                                )

                                st.success(
                                    f"{uploaded_file.name} uploaded successfully!"
                                )

                                st.write(
                                    "Detected worksheets:",
                                    ", ".join(excel.sheet_names)
                                )

                        except Exception as error:

                            st.error(
                                f"Upload failed: {error}"
                            )

            st.divider()

            st.subheader("Uploaded Files")

            category_files = get_databases(category)

            if category_files:

                for item in category_files:

                    file_id, filename, uploaded_at, uploaded_by = item

                    with st.container(border=True):

                        st.write(f"**{filename}**")

                        st.caption(
                            f"Uploaded: {uploaded_at} | "
                            f"By: {uploaded_by}"
                        )

                        confirm_key = f"confirm_delete_{file_id}"

                        if st.button(
                            "Delete File",
                            key=f"delete_{file_id}"
                        ):

                            st.session_state[confirm_key] = True

                        if st.session_state.get(
                            confirm_key,
                            False
                        ):

                            st.warning(
                                "Are you sure you want to delete this database?"
                            )

                            yes, no = st.columns(2)

                            with yes:

                                if st.button(
                                    "Confirm Delete",
                                    key=f"confirm_yes_{file_id}"
                                ):

                                    delete_database(file_id)

                                    st.session_state.pop(
                                        confirm_key,
                                        None
                                    )

                                    st.success("Database deleted.")
                                    st.rerun()

                            with no:

                                if st.button(
                                    "Cancel",
                                    key=f"confirm_no_{file_id}"
                                ):

                                    st.session_state.pop(
                                        confirm_key,
                                        None
                                    )

                                    st.rerun()

            else:

                st.info(
                    f"No {category} files uploaded yet."
                )


# =====================================================
# 15. ADMIN - MANAGE USERS
# =====================================================

elif page == "Manage Users" and role == "Admin":

    st.markdown(
        '<div class="main-heading">Manage Users</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Create and manage counsellor access.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Create Counsellor Account")

    with st.container(border=True):

        with st.form("create_counsellor"):

            name = st.text_input("Counsellor Name")

            email = st.text_input("Counsellor Email")

            password = st.text_input(
                "Temporary Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Counsellor Account",
                use_container_width=True
            )

            if submitted:

                if not all([name, email, password]):

                    st.error("Please complete all fields.")

                elif not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    email.strip()
                ):

                    st.error("Please enter a valid email address.")

                elif len(password) < 10:

                    st.error(
                        "Password must contain at least 10 characters."
                    )

                elif create_user(
                    name,
                    email,
                    password,
                    "Counsellor"
                ):

                    st.success(
                        "Counsellor account created successfully!"
                    )

                else:

                    st.error(
                        "This email address is already registered."
                    )

    st.divider()

    st.subheader("Registered Users")

    users = get_all_users()

    users_df = pd.DataFrame(
        users,
        columns=[
            "Name",
            "Email",
            "Role",
            "Created At"
        ]
    )

    st.dataframe(
        users_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Only Admin accounts can create new user accounts."
    )


# =====================================================
# 16. FOOTER
# =====================================================

st.divider()

st.markdown(
    '<div class="footer">'
    '© 2026 EduScope | Connecting Students with Opportunities.'
    '</div>',
    unsafe_allow_html=True
)
