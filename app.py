
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import io
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EduScope | Student Opportunities",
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

# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection():
    return sqlite3.connect(DB_FILE)

def initialise_database():
    with get_connection() as conn:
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

# ==========================================
# 3. PASSWORD SECURITY
# ==========================================

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        310000
    ).hex()

    return hashed, salt

def verify_password(password, stored_hash, salt):
    hashed, _ = hash_password(password, salt)
    return secrets.compare_digest(hashed, stored_hash)

# ==========================================
# 4. USER MANAGEMENT
# ==========================================

def total_users():
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

def create_user(name, email, password, role):
    hashed, salt = hash_password(password)

    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO users
                (name, email, password, salt, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name,
                email.lower().strip(),
                hashed,
                salt,
                role,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))
        return True
    except sqlite3.IntegrityError:
        return False

def authenticate(email, password):
    with get_connection() as conn:
        user = conn.execute("""
            SELECT name, email, password, salt, role
            FROM users
            WHERE email = ?
        """, (email.lower().strip(),)).fetchone()

    if user and verify_password(password, user[2], user[3]):
        return {
            "name": user[0],
            "email": user[1],
            "role": user[4]
        }

    return None

# ==========================================
# 5. DATABASE FILE MANAGEMENT
# ==========================================

def save_database(category, filename, file_data, uploaded_by):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO databases
            (category, filename, file_data, uploaded_by, uploaded_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            category,
            filename,
            file_data,
            uploaded_by,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

def get_databases(category=None):
    with get_connection() as conn:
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
    with get_connection() as conn:
        return conn.execute("""
            SELECT filename, file_data
            FROM databases
            WHERE id = ?
        """, (file_id,)).fetchone()

def delete_database(file_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM databases WHERE id = ?",
            (file_id,)
        )

# ==========================================
# 6. CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #F4F7FB;
    color: #203047;
}

/* Main text */

h1, h2, h3, h4, p, label {
    color: #203047;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #142D4E;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Sidebar radio buttons */

[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: transparent;
    border-radius: 8px;
    padding: 8px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: #29496D;
}

/* Buttons */

.stButton > button {
    background-color: #2457A6;
    color: #FFFFFF !important;
    border: 1px solid #2457A6;
    border-radius: 8px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button:hover {
    background-color: #173D7A;
    color: #FFFFFF !important;
    border-color: #173D7A;
}

/* Input fields */

.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #203047 !important;
    border-color: #A9B8CA !important;
}

/* Dropdown menu */

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background-color: #FFFFFF !important;
}

[data-baseweb="menu"] * {
    color: #203047 !important;
}

/* Cards */

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE4EF;
    border-radius: 12px;
}

/* Headings */

.main-heading {
    color: #17365D;
    font-size: 36px;
    font-weight: 700;
}

.subtitle {
    color: #526579;
    font-size: 16px;
}

/* Login card */

.login-card {
    background-color: #FFFFFF;
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #DCE4EF;
}

/* Footer */

.footer {
    text-align: center;
    color: #718096;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 7. SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

# ==========================================
# 8. FIRST ADMIN SETUP
# ==========================================

if total_users() == 0:

    st.markdown(
        '<h1 style="text-align:center;color:#2457A6;">🎓 EduScope</h1>',
        unsafe_allow_html=True
    )

    st.markdown(
        "<h3 style='text-align:center;'>Create Your Admin Account</h3>",
        unsafe_allow_html=True
    )

    st.info(
        "Welcome! Create the first administrator account "
        "to start managing EduScope."
    )

    with st.form("initial_admin"):
        name = st.text_input("Admin Name")
        email = st.text_input("Admin Email")
        password = st.text_input("Create Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button(
            "Create Admin Account",
            use_container_width=True
        )

        if submitted:
            if not all([name, email, password, confirm]):
                st.error("Please complete all fields.")
            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")
            elif len(password) < 10:
                st.error("Password must contain at least 10 characters.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                create_user(name, email, password, "Admin")
                st.success("Admin account created! Please log in.")
                st.rerun()

    st.stop()

# ==========================================
# 9. LOGIN PAGE
# ==========================================

if not st.session_state.logged_in:

    st.markdown(
        '<h1 style="text-align:center;color:#2457A6;">🎓 EduScope</h1>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p style="text-align:center;color:#526579;">'
        'Connecting Students with Opportunities.'
        '</p>',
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
        '<div class="footer">EduScope | Student Opportunity Platform</div>',
        unsafe_allow_html=True
    )

    st.stop()

# ==========================================
# 10. LOGGED-IN USER INFORMATION
# ==========================================

user = st.session_state.user
role = user["role"]

# ==========================================
# 11. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown("# 🎓 EduScope")

    st.caption("Student Opportunity Platform")

    st.divider()

    st.write(f"Welcome, {user['name']}")

    st.caption(f"Account type: {role}")

    st.divider()

    pages = [
        "Dashboard",
        "Summer Programs",
        "Competitions",
        "Extracurricular Activities",
        "Admitted Students"
    ]

    if role == "Admin":
        pages.append("Manage Databases")
        pages.append("Manage Users")

    selected_page = st.radio(
        "Navigation",
        pages,
        key="navigation",
        index=pages.index(st.session_state.page)
        if st.session_state.page in pages else 0
    )

    st.session_state.page = selected_page

    st.divider()

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.session_state.page = "Dashboard"
        st.rerun()

# ==========================================
# 12. DASHBOARD
# ==========================================

page = st.session_state.page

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
        "Explore student opportunities through our centralised platform."
    )

    cards = st.columns(2)

    descriptions = {
        "Summer Programs": "Summer schools and academic enrichment programmes.",
        "Competitions": "Academic competitions, challenges and contests.",
        "Extracurricular Activities": "Leadership, activities and student development.",
        "Admitted Students": "Admission-related student information."
    }

    for i, category in enumerate(CATEGORIES):

        with cards[i % 2]:

            with st.container(border=True):

                st.subheader(
                    f"{CATEGORIES[category]} {category}"
                )

                st.write(descriptions[category])

                count = len(get_databases(category))

                st.caption(f"Uploaded files: {count}")

                if st.button(
                    "Explore Database",
                    key=f"open_{i}",
                    use_container_width=True
                ):
                    st.session_state.page = category
                    st.rerun()

    st.divider()

    st.subheader("Platform Overview")

    all_files = get_databases()

    c1, c2, c3 = st.columns(3)

    c1.metric("Database Files", len(all_files))
    c2.metric("Categories", len(CATEGORIES))
    c3.metric("Account Role", role)

# ==========================================
# 13. DATABASE EXPLORER
# ==========================================

elif page in CATEGORIES:

    st.markdown(
        f'<div class="main-heading">{CATEGORIES[page]} {page}</div>',
        unsafe_allow_html=True
    )

    st.write("Browse, search and filter available records.")

    files = get_databases(page)

    if not files:

        st.info(
            "No database has been uploaded in this category yet."
        )

        if role == "Admin":
            st.write("Go to Manage Databases to upload an Excel file.")

    else:

        file_options = {
            f"{item[1]} (Uploaded: {item[2]})": item[0]
            for item in files
        }

        selected_file = st.selectbox(
            "Select Database",
            list(file_options.keys())
        )

        file_id = file_options[selected_file]
        file_record = get_file(file_id)

        filename = file_record[0]
        file_bytes = file_record[1]

        try:

            excel = pd.ExcelFile(io.BytesIO(file_bytes))

            sheet = st.selectbox(
                "Select Worksheet / Category",
                excel.sheet_names
            )

            df = pd.read_excel(
                io.BytesIO(file_bytes),
                sheet_name=sheet
            )

            df = df.dropna(how="all")

            st.divider()

            st.subheader("Database Records")

            a, b = st.columns(2)

            a.metric("Total Records", len(df))
            b.metric("Total Columns", len(df.columns))

            # Search

            search_term = st.text_input(
                "🔎 Search all records",
                placeholder="Enter a programme name, subject or keyword"
            )

            filtered_df = df.copy()

            if search_term:
                mask = filtered_df.astype(str).apply(
                    lambda column: column.str.contains(
                        search_term,
                        case=False,
                        na=False,
                        regex=False
                    )
                ).any(axis=1)

                filtered_df = filtered_df[mask]

            # Column filtering

            st.subheader("Filters")

            filter_column = st.selectbox(
                "Choose a column to filter",
                ["None"] + list(df.columns)
            )

            if filter_column != "None":

                values = sorted(
                    df[filter_column]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                selected_values = st.multiselect(
                    "Select values",
                    values
                )

                if selected_values:
                    filtered_df = filtered_df[
                        filtered_df[filter_column]
                        .astype(str)
                        .isin(selected_values)
                    ]

            # Column selection

            st.subheader("Choose Visible Columns")

            selected_columns = st.multiselect(
                "Select columns to display",
                list(df.columns),
                default=list(df.columns)
            )

            st.divider()

            st.write(
                f"Showing **{len(filtered_df)}** matching records."
            )

            st.dataframe(
                filtered_df[selected_columns],
                use_container_width=True,
                hide_index=True
            )

            # Download

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "⬇️ Download Filtered CSV",
                csv_data,
                file_name=f"{page.replace(' ', '_')}_filtered.csv",
                mime="text/csv",
                use_container_width=True
            )

            excel_output = io.BytesIO()

            with pd.ExcelWriter(
                excel_output,
                engine="openpyxl"
            ) as writer:

                filtered_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Filtered Records"
                )

            st.download_button(
                "⬇️ Download Filtered Excel",
                excel_output.getvalue(),
                file_name=f"{page.replace(' ', '_')}_filtered.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        except Exception as error:
            st.error(f"Unable to read this Excel file: {error}")

# ==========================================
# 14. ADMIN - MANAGE DATABASES
# ==========================================

elif page == "Manage Databases" and role == "Admin":

    st.markdown(
        '<div class="main-heading">Manage Databases</div>',
        unsafe_allow_html=True
    )

    st.write("Upload and manage opportunity Excel databases.")

    st.subheader("Upload New Database")

    with st.form("upload_database"):

        category = st.selectbox(
            "Select Database Category",
            list(CATEGORIES.keys())
        )

        uploaded_file = st.file_uploader(
            "Choose Excel File",
            type=["xlsx", "xls"]
        )

        upload_button = st.form_submit_button(
            "Upload Database",
            use_container_width=True
        )

        if upload_button:

            if uploaded_file is None:
                st.error("Please select an Excel file.")

            else:

                try:
                    check = pd.ExcelFile(uploaded_file)

                    uploaded_file.seek(0)

                    save_database(
                        category,
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        user["email"]
                    )

                    st.success(
                        f"{uploaded_file.name} uploaded successfully!"
                    )

                except Exception as error:
                    st.error(f"Upload failed: {error}")

    st.divider()

    st.subheader("Uploaded Database Files")

    all_files = get_databases()

    if all_files:

        for item in all_files:

            file_id, category, filename, uploaded_at, uploaded_by = item

            with st.container(border=True):

                st.write(f"**{filename}**")

                st.caption(
                    f"{category} | {uploaded_at} | {uploaded_by}"
                )

                if st.button(
                    "Delete Database",
                    key=f"delete_{file_id}"
                ):
                    st.session_state[f"confirm_delete_{file_id}"] = True

                if st.session_state.get(
                    f"confirm_delete_{file_id}", False
                ):

                    st.warning("Are you sure you want to delete this file?")

                    yes, no = st.columns(2)

                    if yes.button(
                        "Confirm Delete",
                        key=f"yes_{file_id}"
                    ):
                        delete_database(file_id)
                        st.session_state.pop(
                            f"confirm_delete_{file_id}", None
                        )
                        st.rerun()

                    if no.button(
                        "Cancel",
                        key=f"no_{file_id}"
                    ):
                        st.session_state.pop(
                            f"confirm_delete_{file_id}", None
                        )
                        st.rerun()

    else:
        st.info("No files uploaded yet.")

# ==========================================
# 15. ADMIN - MANAGE USERS
# ==========================================

elif page == "Manage Users" and role == "Admin":

    st.markdown(
        '<div class="main-heading">Manage Users</div>',
        unsafe_allow_html=True
    )

    st.write("Create counsellor accounts for EduScope.")

    st.subheader("Create New Account")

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

            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")

            elif len(password) < 10:
                st.error("Password must contain at least 10 characters.")

            elif create_user(name, email, password, "Counsellor"):
                st.success("Counsellor account created successfully!")

            else:
                st.error("This email address already exists.")

    st.divider()

    st.subheader("Registered Users")

    with get_connection() as conn:
        users = conn.execute("""
            SELECT name, email, role, created_at
            FROM users
            ORDER BY id
        """).fetchall()

    user_df = pd.DataFrame(
        users,
        columns=["Name", "Email", "Role", "Created At"]
    )

    st.dataframe(
        user_df,
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# 16. FOOTER
# ==========================================

st.divider()

st.markdown(
    '<div class="footer">'
    '© 2026 EduScope | Connecting Students with Opportunities.'
    '</div>',
    unsafe_allow_html=True
)
