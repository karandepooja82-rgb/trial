
import streamlit as st

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Eduscope | Student Opportunity Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# CUSTOM CSS
# -----------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

[data-testid="stSidebar"] {
    background-color: #102A43;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    color: #17365D;
    font-size: 38px;
    font-weight: 700;
}

.tagline {
    color: #526579;
    font-size: 17px;
}

.section-title {
    color: #17365D;
    font-size: 24px;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------------
# SIDEBAR
# -----------------------------------------

with st.sidebar:

    st.markdown("# 🎓 Eduscope")

    st.caption("Connecting Students with Opportunities.")

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Select a section",
        [
            "Dashboard",
            "Summer Programs",
            "Competitions",
            "Extracurricular Activities",
            "Admitted Students"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("Eduscope | Student Opportunity Platform")


# -----------------------------------------
# DASHBOARD
# -----------------------------------------

if page == "Dashboard":

    st.markdown(
        '<p class="main-title">Welcome to Eduscope</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="tagline">Connecting Students with Opportunities.</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<p class="section-title">Opportunity Databases</p>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore different student opportunity databases "
        "from one centralised platform."
    )

    # DATABASE CARDS

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("☀️ Summer Programs")
            st.write(
                "Explore summer schools, academic programs "
                "and enrichment opportunities."
            )
            if st.button("Explore Summer Programs", key="summer"):
                st.session_state.selected_page = "Summer Programs"
                st.rerun()

        with st.container(border=True):
            st.subheader("🏆 Competitions")
            st.write(
                "Explore academic competitions, challenges "
                "and student contests."
            )
            if st.button("Explore Competitions", key="competitions"):
                st.session_state.selected_page = "Competitions"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.subheader("🎨 Extracurricular Activities")
            st.write(
                "Explore activities, leadership programs "
                "and student development opportunities."
            )
            if st.button("Explore Activities", key="activities"):
                st.session_state.selected_page = "Extracurricular Activities"
                st.rerun()

        with st.container(border=True):
            st.subheader("🎓 Admitted Students")
            st.write(
                "Explore admitted student information "
                "and admission-related records."
            )
            if st.button("Explore Admitted Students", key="admitted"):
                st.session_state.selected_page = "Admitted Students"
                st.rerun()

    st.divider()

    st.info(
        "Select a database from the sidebar to explore its records."
    )


# -----------------------------------------
# DATABASE SECTION PLACEHOLDERS
# -----------------------------------------

else:

    st.markdown(
        '<p class="main-title">' + page + '</p>',
        unsafe_allow_html=True
    )

    st.write(
        "This database section will display its Excel "
        "worksheets, categories and opportunity records."
    )

    st.info(
        "Database integration will be added in the next development stages."
    )


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "© 2026 Eduscope | Connecting Students with Opportunities."
)
