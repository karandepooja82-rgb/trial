
import streamlit as st
import pandas as pd

# --------------------------------
# Page Configuration
# --------------------------------

st.set_page_config(
    page_title="EduScope",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------
# Website Heading
# --------------------------------

st.title("🎓 EduScope")
st.subheader("Student Opportunity Search Platform")

st.write(
    "Explore and manage student opportunities "
    "from different Excel databases in one place."
)

st.divider()

# --------------------------------
# Upload Excel Databases
# --------------------------------

st.header("Explore Databases")

uploaded_files = st.file_uploader(
    "Upload your Excel workbooks",
    type=["xlsx", "xls"],
    accept_multiple_files=True
)

if uploaded_files:

    # Select Database
    workbook_names = [file.name for file in uploaded_files]

    selected_workbook = st.selectbox(
        "Select a Database",
        workbook_names
    )

    selected_file = next(
        file for file in uploaded_files
        if file.name == selected_workbook
    )

    # Read Worksheet Names
    excel_file = pd.ExcelFile(selected_file)

    sheet_names = excel_file.sheet_names

    st.divider()

    # Select Category
    st.header("Select Category")

    selected_sheet = st.selectbox(
        "Available Categories",
        sheet_names
    )

    # Read Selected Worksheet
    df = pd.read_excel(
        selected_file,
        sheet_name=selected_sheet
    )

    st.divider()

    # --------------------------------
    # Database Information
    # --------------------------------

    st.header("Database Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Records",
            len(df)
        )

    with col2:
        st.metric(
            "Available Columns",
            len(df.columns)
        )

    st.divider()

    # --------------------------------
    # Column Selection
    # --------------------------------

    st.header("Choose Columns")

    selected_columns = st.multiselect(
        "Select the columns you want to display",
        options=df.columns.tolist(),
        default=df.columns.tolist()
    )

    # --------------------------------
    # Display Records
    # --------------------------------

    st.header("Opportunity Records")

    if selected_columns:

        st.dataframe(
            df[selected_columns],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "Please select at least one column."
        )

else:

    st.info(
        "Upload an Excel workbook to explore its categories and records."
    )

    st.write("### Available Sections")

    col1, col2 = st.columns(2)

    with col1:
        st.write("📚 Summer Programs")
        st.write("🏆 Competitions")

    with col2:
        st.write("🎯 Extracurricular Activities")
        st.write("🎓 Admitted Students")
