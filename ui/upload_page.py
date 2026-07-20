import streamlit as st

from utils.file_loader import load_excel
from filtering.utilization_filter import filter_available_resources
from preprocessing.skill_normalization import build_dynamic_skill_vocabulary


def render_upload_page():
    st.header("Upload Demo Files")

    employee_file = st.file_uploader(
        "Upload Employee Master Excel",
        type=["xlsx"]
    )

    utilization_file = st.file_uploader(
        "Upload Utilization Excel",
        type=["xlsx"]
    )

    openings_file = st.file_uploader(
        "Upload Open Position Tracker Excel",
        type=["xlsx"]
    )

    feedback_file = st.file_uploader(
        "Upload Feedback Excel",
        type=["xlsx"]
    )

    resume_files = st.file_uploader(
        "Upload Resumes Optional",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )

    if employee_file:
        employees_df = load_excel(employee_file)
        st.session_state["employees_df"] = employees_df
        st.subheader("Employee Master Preview")
        st.dataframe(employees_df, use_container_width=True)
        with st.expander("Detected Column Names in Employee Master"):
            st.write(list(employees_df.columns))

    if utilization_file:
        utilization_df = load_excel(utilization_file)
        st.session_state["utilization_df"] = utilization_df

        eligible_df = filter_available_resources(utilization_df)
        st.session_state["eligible_df"] = eligible_df

        st.subheader("Eligible Resources Preview")
        st.dataframe(eligible_df, use_container_width=True)

    if openings_file:
        openings_df = load_excel(openings_file)
        st.session_state["openings_df"] = openings_df
        st.subheader("Open Position Tracker Preview")
        st.dataframe(openings_df, use_container_width=True)

    if feedback_file:
        feedback_df = load_excel(feedback_file)
        st.session_state["feedback_df"] = feedback_df
        st.subheader("Feedback Preview")
        st.dataframe(feedback_df, use_container_width=True)

    if resume_files:
        st.session_state["resume_files"] = resume_files
        st.info(f"{len(resume_files)} resume files uploaded for reference.")

    if "employees_df" in st.session_state and "openings_df" in st.session_state:
        dynamic_vocab = build_dynamic_skill_vocabulary(
            st.session_state["employees_df"],
            st.session_state["openings_df"]
        )

        st.session_state["dynamic_vocab"] = dynamic_vocab

        st.success("Dynamic skill vocabulary created successfully.")
