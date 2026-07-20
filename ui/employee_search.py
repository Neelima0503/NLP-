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
        # Show selected employee's skill profile
        employees_df = st.session_state["employees_df"]
        emp_row = employees_df[employees_df["Emp ID"] == selected_emp]

        if not emp_row.empty:
            emp = emp_row.iloc[0]
            st.subheader("Employee Skill Profile")
            col1, col2, col3 = st.columns(3)
            col1.metric("Employee", str(emp.get("Emp Name", "")))
            col2.metric("Primary Skill", str(emp.get("Primary Skill", "")))
            col3.metric("Secondary Skill", str(emp.get("Secondary Skill", "")))

        result_df = match_jobs_for_employee(
            selected_emp,
            st.session_state["employees_df"],
            st.session_state["openings_df"],
            st.session_state["dynamic_vocab"]
        )

        st.subheader("Suitable Job Matches")

        # Define preferred column order with Secondary Skill details visible
        display_cols = [
            "Position ID",
            "Emp ID",
            "Matching %",
            "Primary Skill",
            "Level",
            "Business Function",
            "Hiring Manager",
            "Dept Name",
            "Primary Skill Score",
            "Secondary Skill Score",
            "TF-IDF Score",
            "Experience Score",
            "Level Score",
        ]
        ordered_cols = [c for c in display_cols if c in result_df.columns]
        st.dataframe(result_df[ordered_cols], use_container_width=True)
