import streamlit as st

from config.settings import APP_TITLE
from ui.upload_page import render_upload_page
from ui.gsf_search import render_gsf_search_page
from ui.employee_search import render_employee_search_page
from ui.eligible_resources import render_eligible_resources_page


def main():
    st.set_page_config(
        page_title=APP_TITLE,
        layout="wide" 
    )

    st.title(APP_TITLE)

    tabs = st.tabs([
        "1. Upload Data",
        "2. Search by Position ID",
        "3. Search by Employee ID",
        "4. Eligible Resources"
    ])

    with tabs[0]:
        render_upload_page()

    with tabs[1]:
        render_gsf_search_page()

    with tabs[2]:
        render_employee_search_page()

    with tabs[3]:
        render_eligible_resources_page()


if __name__ == "__main__":
    main()