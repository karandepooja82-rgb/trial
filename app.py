
import streamlit as st

# =========================================
# 1. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Eduscope | Student Opportunity Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================
# 2. CUSTOM CSS
# =========================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #102A43;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* Main headings */

.main-title {
    color: #17365D;
    font-size: 36px;
    font-weight: 700;
    margin-bottom: 5px;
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

/* Database cards */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: white;
    border-radius: 12px;
}

/* Buttons */

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 42px;
}

/* Footer */

.footer {
    text-align: center;
    color: #718096;
    font-size: 13px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)


# =========================================
# 3. NAVIGATION FUNCTION
# =========================================

def change_page(selected_page):
    st.session_state.page = selected_page


# Set the default page

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# =========================================
# 4. SIDEBAR NAVIGATION
# =========================================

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
        key="page",
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("Student Opportunity Platform")


# =========================================
# 5. DASHBOARD PAGE
# =========================================

if page == "Dashboard":

    st.markdown(
        '<p class="main-title">Welcome to Eduscope</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="tagline">'
        'Connecting Students with Opportunities.'
        '</p>',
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

    st.write("")

    # -------------------------------------
    # DATABASE CARDS
    # -------------------------------------

    col1, col2 = st.columns(2)

    # Summer Programs

    with col1:

        with st.container(border=True):

            st.subheader("☀️ Summer Programs")

            st.write(
                "Explore summer schools, academic programs "
                "and enrichment opportunities."
            )

            st.button(
                "Explore Summer Programs",
                key="summer",
                use_container_width=True,
                on_click=change_page,
                args=("Summer Programs",)
            )

        st.write("")

        # Competitions

        with st.container(border=True):

            st.subheader("🏆 Competitions")

            st.write(
                "Explore academic competitions, challenges "
                "and student contests."
            )

            st.button(
                "Explore Competitions",
                key="competitions",
                use_container_width=True,
                on_click=change_page,
                args=("Competitions",)
            )

    # Extracurricular Activities and Admitted Students

    with col2:

        with st.container(border=True):

            st.subheader("🎨 Extracurricular Activities")

            st.write(
                "Explore activities, leadership programs "
                "and student development opportunities."
            )

            st.button(
                "Explore Activities",
                key="activities",
                use_container_width=True,
                on_click=change_page,
                args=("Extracurricular Activities",)
            )

        st.write("")

        with st.container(border=True):

            st.subheader("🎓 Admitted Students")

            st.write(
                "Explore admitted student information "
                "and admission-related records."
            )

            st.button(
                "Explore Admitted Students",
                key="admitted",
                use_container_width=True,
                on_click=change_page,
                args=("Admitted Students",)
            )

    st.divider()

    st.info(
        "Select a database to explore its records. "
        "Database integration will be added in upcoming stages."
    )


# =========================================
# 6. DATABASE PAGE PLACEHOLDERS
# =========================================

else:

    st.markdown(
        f'<p class="main-title">{page}</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="tagline">'
        'Explore student opportunities and information.'
        '</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.info(
        f"The {page} database will be connected in an "
        "upcoming development stage."
    )

    st.write(
        "The website will automatically detect Excel "
        "worksheets and display their names as categories."
    )

    st.button(
        "← Back to Dashboard",
        on_click=change_page,
        args=("Dashboard",)
    )


# =========================================
# 7. FOOTER
# =========================================

st.divider()

st.markdown(
    '<div class="footer">'
    '© 2026 Eduscope | Connecting Students with Opportunities.'
    '</div>',
    unsafe_allow_html=True
)
