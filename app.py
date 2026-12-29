
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="EduScope",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 EduScope")
st.subheader("Student Opportunity Search Platform")

st.write(
    "Explore student opportunities from different Excel databases."
)

st.divider()

st.header("Upload Your Database")

uploaded_files = st.file_uploader(
    "Upload Excel workbooks",
    type=["xlsx", "xls"],
    accept_multiple_files=True
)

if uploaded_files:

    workbook_names = [file.name for file in uploaded_files]

    selected_workbook = st.selectbox(
        "Select a database",
        workbook_names
    )

    selected_file = next(
        file for file in uploaded_files
        if file.name == selected_workbook
    )

    excel_file = pd.ExcelFile(selected_file)

    sheet_names = excel_file.sheet_names

    st.subheader("Select a Category")

    selected_sheet = st.selectbox(
        "Available categories",
        sheet_names
    )

    df = pd.read_excel(
        selected_file,
        sheet_name=selected_sheet
    )

    st.subheader(selected_sheet)

    st.write("Total Records:", len(df))

    st.dataframe(
        df,
        use_container_width=True
    )

else:
    st.info("Upload an Excel workbook to get started.")
