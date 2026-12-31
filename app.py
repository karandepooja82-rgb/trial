
import streamlit as st
import sqlite3
import hashlib
import secrets
import hmac
import os

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="EduScope | Login",
    page_icon="🎓",
    layout="centered"
)

DB_FILE = "eduscope.db"


# ---------------- DATABASE ----------------

def connect_db():
    return sqlite3.connect(DB_FILE)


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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def user_count():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_user(email):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, password_hash,
               salt, role, is_active
        FROM users
        WHERE email = ?
    """, (email.strip().lower(),))

    user = cursor.fetchone()
    conn.close()
    return user


# ---------------- PASSWORD SECURITY ----------------

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()


def verify_password(password, stored_hash, salt):
    entered_hash = hash_password(password, salt)
    return hmac.compare_digest(entered_hash, stored_hash)


# ---------------- CREATE ADMIN ----------------

def create_admin(name, email, password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users
        (name, email, password_hash, salt, role, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        name.strip(),
        email.strip().lower(),
        password_hash,
        salt,
        "Admin",
        1
    ))

    conn.commit()
    conn.close()


# ---------------- LIGHT THEME CSS ----------------

st.markdown("""
<style>

.stApp {
    background: #F5F8FD;
}

.block-container {
    max-width: 650px;
    padding-top: 3rem;
}

.login-card {
    background: white;
    border: 1px solid #DFE8F2;
    border-radius: 18px;
    padding: 30px;
    margin-top: 15px;
    box-shadow: 0 5px 22px rgba(100,130,160,0.08);
}

h1, h2, h3 {
    color: #496F98;
}

.stTextInput input {
    background: white !important;
    color: #40566E !important;
    border: 1px solid #CCDCEB !important;
    border-radius: 9px !important;
    min-height: 44px;
}

.stTextInput label {
    color: #526B83 !important;
}

.stButton button,
.stFormSubmitButton button {
    background: #DCEBFA !important;
    color: #365F89 !important;
    border: 1px solid #C6DCEC !important;
    border-radius: 9px !important;
    font-weight: 600;
    min-height: 44px;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #CFE2F5 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "user_role" not in st.session_state:
    st.session_state.user_role = ""


# ---------------- FIRST ADMIN SETUP ----------------

def first_admin_setup():

    st.markdown(
        "<h1 style='text-align:center;'>🎓 EduScope</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>Create your first Admin account</p>",
        unsafe_allow_html=True
    )

    st.markdown('<div class="login-card">', unsafe_allow_html=True)

    with st.form("admin_setup_form"):

        name = st.text_input("Admin Name")
        email = st.text_input("Email Address")
        password = st.text_input("Create Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button(
            "Create Admin Account",
            use_container_width=True
        )

        if submitted:

            if not name.strip() or not email.strip() or not password:
                st.warning("Please complete all fields.")

            elif password != confirm:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.warning("Password must contain at least 8 characters.")

            else:
                try:
                    create_admin(name, email, password)
                    st.success("Admin account created. Please log in.")
                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error("This email is already registered.")

                except sqlite3.Error as error:
                    st.error("Database error. Please check the app logs.")
                    print("Admin setup error:", error)

    st.markdown('</div>', unsafe_allow_html=True)


# ---------------- LOGIN PAGE ----------------

def login_page():

    st.markdown("""
    <div style="text-align:center; padding:15px 0 20px 0;">
        <div style="font-size:55px;">🎓</div>
        <h1>EduScope</h1>
        <p style="color:#71869C;">
            STUDENT OPPORTUNITY PLATFORM
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="login-card">', unsafe_allow_html=True)

    st.markdown("## Welcome Back!")
    st.caption("Log in to explore student opportunities.")

    with st.form("login_form"):

        email = st.text_input(
            "Email Address",
            placeholder="Enter your email address"
        )

        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submitted:

            if not email.strip() or not password:
                st.warning("Please enter your email and password.")

            else:
                try:
                    user = get_user(email)

                    if user is None:
                        st.error("Account not found.")

                    elif user[6] != 1:
                        st.error(
                            "Your account is disabled. Contact Admin."
                        )

                    elif verify_password(password, user[3], user[4]):

                        st.session_state.logged_in = True
                        st.session_state.user_name = user[1]
                        st.session_state.user_role = user[5]

                        st.rerun()

                    else:
                        st.error("Incorrect email or password.")

                except sqlite3.Error as error:
                    st.error("Unable to access the login database.")
                    print("Login database error:", error)

    st.divider()
    st.caption("Need an account? Contact your Admin.")

    st.markdown('</div>', unsafe_allow_html=True)


# ---------------- DASHBOARD PLACEHOLDER ----------------

def dashboard():

    st.title("🎓 EduScope")
    st.success(
        f"Welcome, {st.session_state.user_name}!"
    )

    st.write(
        f"Account Role: **{st.session_state.user_role}**"
    )

    st.info("Your dashboard will be added in the next session.")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.session_state.user_role = ""
        st.rerun()


# ---------------- MAIN APPLICATION ----------------

try:

    initialize_database()

    if user_count() == 0:
        first_admin_setup()

    elif not st.session_state.logged_in:
        login_page()

    else:
        dashboard()

except sqlite3.Error as error:
    st.error("EduScope could not access its database.")
    print("Database error:", error)
