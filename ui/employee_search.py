import streamlit as st

from config.columns import (
    EMP_ID,
    EMP_LEVEL,
    EMP_NAME,
    EMP_PRIMARY_SKILL,
    EMP_SECONDARY_SKILL,
)
from matching.employee_matcher import match_jobs_for_employee
from utils.column_utils import find_column, get_column_value
from utils.id_utils import normalize_id_value


def render_employee_search_page():
    st.header("Search Suitable Jobs by Employee ID")

    required_keys = [
        "employees_df",
        "openings_df",
        "norm_map",
    ]

    if not all(key in st.session_state for key in required_keys):
        st.warning(
            "Please upload Employee Master and Openings files first. "
            "Skill intelligence must also be built."
        )
        return

    employees_df = st.session_state["employees_df"]
    emp_col = find_column(employees_df, EMP_ID, required=True)

    emp_ids = (
        employees_df[emp_col]
        .dropna()
        .apply(normalize_id_value)
        .unique()
        .tolist()
    )

    selected_emp = st.selectbox(
        "Select Employee ID",
        emp_ids,
        key="employee_search_selectbox",
    )

    only_active_positions = st.checkbox(
        "Only show active/open positions",
        value=True,
    )

    if st.button("Find Suitable Jobs", key="find_suitable_jobs_button"):
        employee_rows = employees_df[
            employees_df[emp_col].apply(normalize_id_value)
            == normalize_id_value(selected_emp)
        ]

        if not employee_rows.empty:
            emp = employee_rows.iloc[0]

            st.subheader("Employee Profile")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Employee",
                str(get_column_value(emp, *EMP_NAME)),
            )
            col2.metric(
                "Level",
                str(get_column_value(emp, *EMP_LEVEL)),
            )
            col3.metric(
                "Primary Skill",
                str(get_column_value(emp, *EMP_PRIMARY_SKILL)),
            )
            col4.metric(
                "Secondary Skill",
                str(get_column_value(emp, *EMP_SECONDARY_SKILL)),
            )

        result_df = match_jobs_for_employee(
            emp_id=selected_emp,
            employees_df=st.session_state["employees_df"],
            openings_df=st.session_state["openings_df"],
            norm_map=st.session_state.get("norm_map"),
            only_active_positions=only_active_positions,
        )

        st.subheader("Suitable Job Matches")

        if result_df.empty:
            st.info(
                "No suitable jobs found for this employee at their current level. "
                "Jobs are matched using exact level filtering."
            )
            return

        display_cols = [
            "Position ID",
            "Job Title",
            "Emp ID",
            "Employee Name",
            "Matching %",
            "Skill Score",
            "Experience Score",
            "Primary Skill Score",
            "Secondary Skill Score",
            "JD Skill Score",
            "Skill Category Score",
            "Required Level",
            "Required Experience",
            "Primary Skill Required",
            "Secondary Skill Required",
            "Skill Category Required",
            "JD Extracted Skills",
            "Matched Skills",
            "Missing Skills",
            "Business Function",
            "Hiring Manager",
            "Dept Name",
            "Recruitment Status",
            "Requisition ID",
        ]

        ordered_cols = [
            col for col in display_cols
            if col in result_df.columns
        ]

        st.dataframe(
            result_df[ordered_cols],
            use_container_width=True,
        )

        csv = result_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Suitable Jobs CSV",
            data=csv,
            file_name=f"employee_{selected_emp}_job_matches.csv",
            mime="text/csv",
        )