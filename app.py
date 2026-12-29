
import streamlit as st
import pandas as pd
from io import BytesIO
import hmac

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EduScope",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

[data-testid="stSidebar"] {
    background-color: #142B4A;
}

[data-testid="stSidebar"] * {
    color: white;
}

h1, h2, h3 {
    color: #142B4A;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #E2E8F0;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# DATABASE SECTIONS
# ==========================================

DATABASES = [
    "Summer Programs",
    "Competitions",
    "Extracurricular Activities",
    "Admitted Students"
]

# ==========================================
# SESSION STORAGE
# ==========================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "databases" not in st.session_state:
    st.session_state.databases = {
        name: {} for name in DATABASES
    }

# ==========================================
# LOGIN SYSTEM
# ==========================================

def login_page():

    st.title("🎓 EduScope")

    st.subheader("Student Opportunity Search Platform")

    st.write("Please log in to access the platform.")

    st.divider()

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submitted:

            correct_username = st.secrets["APP_USERNAME"]
            correct_password = st.secrets["APP_PASSWORD"]

            username_match = hmac.compare_digest(
                username,
                correct_username
            )

            password_match = hmac.compare_digest(
                password,
                correct_password
            )

            if username_match and password_match:

                st.session_state.authenticated = True

                st.rerun()

            else:

                st.error("Incorrect username or password.")

# ==========================================
# SHOW LOGIN IF NOT AUTHENTICATED
# ==========================================

if not st.session_state.authenticated:

    login_page()

    st.stop()

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🎓 EduScope")

st.sidebar.caption(
    "Student Opportunity Search Platform"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Summer Programs",
        "Competitions",
        "Extracurricular Activities",
        "Admitted Students",
        "Upload Database"
    ]
)

st.sidebar.divider()

if st.sidebar.button("Logout", use_container_width=True):

    st.session_state.authenticated = False

    st.rerun()

st.sidebar.caption("EduScope | Version 1.0")

# ==========================================
# HOME DASHBOARD
# ==========================================

if page == "Home":

    st.title("Welcome to EduScope")

    st.write(
        "Explore and manage student opportunities "
        "from different databases in one place."
    )

    st.divider()

    st.subheader("Explore Databases")

    col1, col2 = st.columns(2)

    with col1:

        st.info("📚 Summer Programs")

        st.info("🏆 Competitions")

    with col2:

        st.info("🎯 Extracurricular Activities")

        st.info("🎓 Admitted Students")

    st.divider()

    st.subheader("Database Overview")

    columns = st.columns(4)

    for i, database in enumerate(DATABASES):

        total_files = len(
            st.session_state.databases[database]
        )

        with columns[i]:

            st.metric(
                database,
                total_files,
                help="Number of uploaded workbooks"
            )

    st.divider()

    st.info(
        "Choose a database from the sidebar "
        "to explore its worksheets and records."
    )

# ==========================================
# UPLOAD DATABASE PAGE
# ==========================================

elif page == "Upload Database":

    st.title("Upload Database")

    st.write(
        "Upload Excel workbooks and assign them "
        "to their respective database sections."
    )

    st.divider()

    selected_database = st.selectbox(
        "Choose Database Section",
        DATABASES
    )

    uploaded_files = st.file_uploader(
        "Select Excel workbooks",
        type=["xlsx"],
        accept_multiple_files=True
    )

    if st.button("Save Uploaded Workbooks"):

        if uploaded_files:

            for file in uploaded_files:

                st.session_state.databases[
                    selected_database
                ][file.name] = file.getvalue()

            st.success(
                f"{len(uploaded_files)} workbook(s) "
                "added successfully."
            )

        else:

            st.warning("Please upload an Excel workbook.")

    st.divider()

    st.subheader("Uploaded Workbooks")

    for database in DATABASES:

        with st.expander(database):

            files = st.session_state.databases[database]

            if files:

                for filename in files:

                    st.write("📄", filename)

            else:

                st.write("No workbooks uploaded yet.")

# ==========================================
# DATABASE EXPLORATION
# ==========================================

elif page in DATABASES:

    st.title(page)

    st.write(
        f"Explore opportunities in {page}."
    )

    available_files = st.session_state.databases[page]

    if not available_files:

        st.info(
            "No workbooks available. "
            "Go to Upload Database to add an Excel workbook."
        )

        st.stop()

    st.divider()

    # --------------------------------------
    # SELECT WORKBOOK
    # --------------------------------------

    selected_workbook = st.selectbox(
        "Select Database",
        list(available_files.keys())
    )

    workbook_data = available_files[selected_workbook]

    excel_file = pd.ExcelFile(
        BytesIO(workbook_data)
    )

    # --------------------------------------
    # AUTOMATIC CATEGORY DETECTION
    # --------------------------------------

    sheet_names = excel_file.sheet_names

    selected_sheet = st.selectbox(
        "Select Category / Worksheet",
        sheet_names
    )

    df = pd.read_excel(
        BytesIO(workbook_data),
        sheet_name=selected_sheet
    )

    st.divider()

    # --------------------------------------
    # DATABASE OVERVIEW
    # --------------------------------------

    st.subheader("Database Overview")

    col1, col2 = st.columns(2)

    col1.metric("Total Records", len(df))

    col2.metric("Available Columns", len(df.columns))

    st.divider()

    # --------------------------------------
    # SEARCH
    # --------------------------------------

    st.subheader("Search Opportunities")

    search_text = st.text_input(
        "Search by name, organisation or keyword",
        placeholder="Enter your search...",
        key=f"search_{page}_{selected_workbook}_{selected_sheet}"
    )

    filtered_df = df.copy()

    if search_text:

        search_results = filtered_df.astype(str).apply(
            lambda column: column.str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[search_results]

    st.divider()

    # --------------------------------------
    # DYNAMIC FILTERS
    # --------------------------------------

    st.subheader("Filter Opportunities")

    filter_columns = st.multiselect(
        "Choose columns to filter",
        options=df.columns.tolist(),
        key=f"filter_columns_{page}_{selected_sheet}"
    )

    for column in filter_columns:

        unique_values = (
            filtered_df[column]
            .dropna()
            .unique()
            .tolist()
        )

        if 0 < len(unique_values) <= 100:

            selected_values = st.multiselect(
                f"Select {column}",
                options=unique_values,
                key=f"filter_values_{page}_{selected_sheet}_{column}"
            )

            if selected_values:

                filtered_df = filtered_df[
                    filtered_df[column].isin(selected_values)
                ]

    st.write(
        f"Matching Records: {len(filtered_df)}"
    )

    st.divider()

    # --------------------------------------
    # COLUMN SELECTION
    # --------------------------------------

    st.subheader("Choose Display Columns")

    selected_columns = st.multiselect(
        "Select the columns you want to display",
        options=df.columns.tolist(),
        default=df.columns.tolist(),
        key=f"display_{page}_{selected_workbook}_{selected_sheet}"
    )

    # --------------------------------------
    # OPPORTUNITY TABLE
    # --------------------------------------

    st.divider()

    st.subheader("Opportunity Records")

    if not selected_columns:

        st.warning("Please select at least one column.")

        st.stop()

    display_df = filtered_df[selected_columns]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # COMPLETE OPPORTUNITY DETAILS
    # --------------------------------------

    st.divider()

    st.subheader("Opportunity Details")

    if not filtered_df.empty:

        selected_index = st.selectbox(
            "Select an opportunity to view details",

            options=filtered_df.index.tolist(),

            format_func=lambda index: str(
                filtered_df.loc[index].iloc[0]
            ),

            key=f"details_{page}_{selected_sheet}"
        )

        selected_record = filtered_df.loc[selected_index]

        with st.container(border=True):

            for column, value in selected_record.items():

                st.write(f"**{column}**")

                if pd.isna(value):

                    st.write("Not available")

                else:

                    value_text = str(value)

                    if value_text.startswith(
                        ("https://", "http://")
                    ):

                        st.markdown(
                            f"[Open Official Link]({value_text})"
                        )

                    else:

                        st.write(value_text)

    else:

        st.info("No matching opportunities found.")

    # --------------------------------------
    # DOWNLOAD RESULTS
    # --------------------------------------

    st.divider()

    st.subheader("Download Results")

    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        display_df.to_excel(
            writer,
            index=False,
            sheet_name="Filtered Results"
        )

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="eduscope_results.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "Download Excel",
            data=excel_buffer.getvalue(),
            file_name="eduscope_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
