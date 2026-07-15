import streamlit as st

from matching.employee_matcher import match_jobs_for_employee


def render_employee_search_page():
    st.header("Search Suitable Jobs by Employee ID")

    required_keys = [
        "employees_df",
        "openings_df",
        "dynamic_vocab"
    ]

    if not all(key in st.session_state for key in required_keys):
        st.warning("Please upload Employee Master and Openings files first.")
        return

    emp_ids = st.session_state["employees_df"]["Emp ID"].unique()

    selected_emp = st.selectbox(
        "Select Employee ID",
        emp_ids
    )

    if st.button("Find Suitable Jobs"):
        result_df = match_jobs_for_employee(
            selected_emp,
            st.session_state["employees_df"],
            st.session_state["openings_df"],
            st.session_state["dynamic_vocab"]
        )

        st.subheader("Suitable Job Matches")
        st.dataframe(result_df, use_container_width=True) 