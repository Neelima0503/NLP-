import streamlit as st

from config.columns import (
    OPEN_JOB_TITLE,
    OPEN_LEVEL,
    OPEN_POSITION_ID,
    OPEN_PRIMARY_SKILL,
    OPEN_REQUIRED_EXPERIENCE,
    OPEN_SECONDARY_SKILL,
    OPEN_SKILL_CATEGORY,
)
from matching.gsf_matcher import match_employees_for_position
from utils.column_utils import find_column, get_column_value
from utils.id_utils import normalize_id_value


def render_gsf_search_page():
    st.header("Search Employees by Position ID / GSF ID")

    required_keys = [
        "employees_df",
        "openings_df",
        "eligible_df",
        "norm_map",
    ]

    if not all(key in st.session_state for key in required_keys):
        st.warning(
            "Please upload Employee Master, Utilization, and Openings files first. "
            "Skill intelligence must also be built."
        )
        return

    openings_df = st.session_state["openings_df"]
    position_col = find_column(openings_df, OPEN_POSITION_ID, required=True)

    position_ids = (
        openings_df[position_col]
        .dropna()
        .apply(normalize_id_value)
        .unique()
        .tolist()
    )

    selected_position = st.selectbox(
        "Select Position ID",
        position_ids,
        key="position_search_selectbox",
    )

    if st.button("Find Matching Employees", key="find_matching_employees_button"):
        job_rows = openings_df[
            openings_df[position_col].apply(normalize_id_value)
            == normalize_id_value(selected_position)
        ]

        if not job_rows.empty:
            job = job_rows.iloc[0]

            st.subheader("Job Opening Details")

            col1, col2, col3, col4, col5 = st.columns(5)

            col1.metric(
                "Position ID",
                str(get_column_value(job, *OPEN_POSITION_ID)),
            )
            col2.metric(
                "Job Title",
                str(get_column_value(job, *OPEN_JOB_TITLE)),
            )
            col3.metric(
                "Level",
                str(get_column_value(job, *OPEN_LEVEL)),
            )
            col4.metric(
                "Required Experience",
                str(get_column_value(job, *OPEN_REQUIRED_EXPERIENCE)),
            )
            col5.metric(
                "Primary Skill",
                str(get_column_value(job, *OPEN_PRIMARY_SKILL)),
            )

            with st.expander("More Job Skill Details"):
                st.write("Skill Category:", get_column_value(job, *OPEN_SKILL_CATEGORY))
                st.write("Secondary Skill:", get_column_value(job, *OPEN_SECONDARY_SKILL))

        result_df = match_employees_for_position(
            position_id=selected_position,
            employees_df=st.session_state["employees_df"],
            openings_df=st.session_state["openings_df"],
            eligible_util_df=st.session_state["eligible_df"],
            feedback_df=st.session_state.get("feedback_df"),
            norm_map=st.session_state.get("norm_map"),
        )

        st.subheader("Ranked Employee Matches")

        if result_df.attrs.get("no_skills", False):
            st.warning(
                "This position has no usable skill requirements. "
                "Please update Skill Category, Primary Skill, Secondary Skill, or JD."
            )
            return

        if result_df.attrs.get("no_level_match", False):
            job_level = result_df.attrs.get("job_level", "")
            st.warning(
                f"No eligible employees found at level {job_level}. "
                "This app uses exact level matching."
            )
            return

        if result_df.empty:
            st.info("No eligible employees found for this position.")
            return

        display_cols = [
            "Position ID",
            "Emp ID",
            "Employee Name",
            "Level",
            "Dept Name",
            "Primary Skill",
            "Secondary Skill",
            "Skill Category",
            "Experience (Yrs)",
            "Matching %",
            "Skill Score",
            "Experience Score",
            "Primary Skill Score",
            "Secondary Skill Score",
            "JD Skill Score",
            "Skill Category Score",
            "Utilization %",
            "Last 3 Month Avg Utilization",
            "Availability",
            "Eligibility Reason",
            "Matched Skills",
            "Missing Skills",
            "Feedback",
            "Proficiency",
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
            "Download Ranked Matches CSV",
            data=csv,
            file_name=f"position_{selected_position}_matches.csv",
            mime="text/csv",
        )