import streamlit as st


def render_eligible_resources_page():
    st.header("Eligible Resources After Utilization Filter")

    if "eligible_df" not in st.session_state:
        st.warning("Please upload Utilization file first.")
        return

    eligible_df = st.session_state["eligible_df"]

    if eligible_df.empty:
        st.info("No eligible resources found based on utilization rules.")
        return

    st.dataframe(
        eligible_df,
        use_container_width=True,
    )

    csv = eligible_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Eligible Resources CSV",
        data=csv,
        file_name="eligible_resources.csv",
        mime="text/csv",
    )