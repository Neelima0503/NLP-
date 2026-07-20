import streamlit as st

from matching.gsf_matcher import match_employees_for_position


def render_gsf_search_page():
    st.header("Search Employees by Position ID / GSF ID")

    required_keys = [
        "employees_df",
        "openings_df",
        "eligible_df",
        "dynamic_vocab"
    ]

    if not all(key in st.session_state for key in required_keys):
        st.warning("Please upload Employee Master, Utilization, and Openings files first.")
        return

    feedback_df = st.session_state.get("feedback_df", None)

    position_ids = st.session_state["openings_df"]["Position ID"].unique()

    selected_position = st.selectbox(
        "Select Position ID",
        position_ids
    )

    if st.button("Find Matching Employees"):
        # Show job opening details
        openings_df = st.session_state["openings_df"]
        job_row = openings_df[openings_df["Position ID"] == selected_position]

        if not job_row.empty:
            job = job_row.iloc[0]
            st.subheader("Job Opening Details")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Position ID", str(job.get("Position ID", "")))
            col2.metric("Primary Skill Required", str(job.get("Primary Skill", "")))
            col3.metric("Secondary Skills Required", str(job.get("Secondary Skill", "")))
            col4.metric("Level Required", str(job.get("Level", "")))

        result_df = match_employees_for_position(
            selected_position,
            st.session_state["employees_df"],
            st.session_state["openings_df"],
            st.session_state["eligible_df"],
            feedback_df,
            st.session_state["dynamic_vocab"]
        )

        st.subheader("Ranked Employee Matches")

        # Check if matching was blocked due to missing skill requirements
        if result_df.attrs.get("no_skills", False):
            st.warning(
                "⚠️ This position has **no skill requirements** defined in the "
                "Open Position Tracker. Skill-based matching cannot be performed. "
                "Please update the job opening with Primary Skill and/or Secondary Skill data first."
            )
        elif result_df.empty:
            st.info("No eligible employees found for this position.")
        else:
            # Define preferred column order with Secondary Skill beside Primary Skill
            display_cols = [
                "Position ID",
                "Emp ID",
                "Employee Name",
                "Level",
                "Dept Name",
                "Primary Skill",
                "Secondary Skill",
                "Matching %",
                "Utilization %",
                "Availability",
                "Feedback",
                "Proficiency",
                "Primary Skill Score",
                "Secondary Skill Score",
                "TF-IDF Score",
                "Experience Score",
                "Level Score",
            ]
            ordered_cols = [c for c in display_cols if c in result_df.columns]
            st.dataframe(result_df[ordered_cols], use_container_width=True)
