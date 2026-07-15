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
        result_df = match_employees_for_position(
            selected_position,
            st.session_state["employees_df"],
            st.session_state["openings_df"],
            st.session_state["eligible_df"],
            feedback_df,
            st.session_state["dynamic_vocab"]
        )

        st.subheader("Ranked Employee Matches")
        st.dataframe(result_df, use_container_width=True)