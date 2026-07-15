import streamlit as st


def render_eligible_resources_page():
    st.header("Eligible Resources After Utilization Filter")

    if "eligible_df" not in st.session_state:
        st.warning("Please upload Utilization file first.")
        return

    st.dataframe(
        st.session_state["eligible_df"],
        use_container_width=True
    )