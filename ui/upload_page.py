import re
import streamlit as st

from filtering.utilization_filter import filter_available_resources
from nlp.llm_client import is_llm_available
from nlp.llm_normalizer import normalize_skill_list
from preprocessing.skill_inventory import (
    collect_all_skill_terms,
    skill_inventory_fingerprint,
)
from utils.file_loader import load_excel
from utils.id_utils import normalize_id_column
from config.columns import EMP_ID, OPEN_POSITION_ID, UTIL_EMP_ID


def _normalize_col_name(col):
    return str(col).strip().lower().replace("_", " ")


def _has_column(df, possible_names):
    existing_cols = {
        _normalize_col_name(col)
        for col in df.columns
    }

    for name in possible_names:
        if _normalize_col_name(name) in existing_cols:
            return True

    return False


def _detect_month_columns(df):
    month_cols = []

    for col in df.columns:
        if re.match(r"^[A-Za-z]{3}'\d{2}$", str(col).strip()):
            month_cols.append(col)

    return month_cols


def _show_errors(file_name, errors):
    st.error(f"{file_name} has issues. Please fix the file and upload again.")

    for error in errors:
        st.write(f"- {error}")


def _validate_employee_master(df):
    errors = []

    if not _has_column(df, ["Emp ID", "Employee ID", "Resource ID"]):
        errors.append("Missing employee ID column. Expected Emp ID, Employee ID, or Resource ID.")

    if not _has_column(df, ["Level", "Grade", "Band"]):
        errors.append("Missing Level column.")

    has_skill_col = (
        _has_column(df, ["Primary Skill", "Primary Skills"])
        or _has_column(df, ["Secondary Skill", "Secondary Skills"])
        or _has_column(df, ["Skill Category"])
    )

    if not has_skill_col:
        errors.append("Employee Master must have Primary Skill, Secondary Skill, or Skill Category.")

    return errors


def _validate_openings(df):
    errors = []

    if not _has_column(df, ["Position ID", "Position Id", "PositionID"]):
        errors.append("Missing Position ID column.")

    if not _has_column(df, ["Level", "Required Level", "Grade", "Band"]):
        errors.append("Missing job Level column.")

    has_skill_source = (
        _has_column(df, ["Primary Skill", "Primary Skills"])
        or _has_column(df, ["Secondary Skill", "Secondary Skills"])
        or _has_column(df, ["Skill Category"])
        or _has_column(df, ["JD", "Job Description"])
    )

    if not has_skill_source:
        errors.append(
            "Open Position Tracker must have at least one skill source: "
            "Primary Skill, Secondary Skill, Skill Category, or JD."
        )

    return errors


def _validate_utilization(df):
    errors = []

    if not _has_column(df, ["Emp ID", "Employee ID", "Resource ID"]):
        errors.append("Missing employee ID column in Utilization file.")

    if not _has_column(df, ["Resource Type", "ResourceType"]):
        errors.append("Missing Resource Type column in Utilization file.")

    month_cols = _detect_month_columns(df)

    if len(month_cols) < 3:
        errors.append(
            "Utilization file must contain at least 3 month columns "
            "like Apr'26, May'26, Jun'26."
        )

    return errors


def _show_dataframe_preview(title, df):
    st.subheader(title)
    st.dataframe(df.head(50), use_container_width=True)

    with st.expander(f"Detected Columns - {title}"):
        st.write(list(df.columns))


def _build_skill_intelligence_if_ready():
    if "employees_df" not in st.session_state:
        return

    if "openings_df" not in st.session_state:
        return

    employees_df = st.session_state["employees_df"]
    openings_df = st.session_state["openings_df"]

    skill_terms = collect_all_skill_terms(
        employees_df=employees_df,
        openings_df=openings_df,
    )

    if not skill_terms:
        st.error(
            "No skills found in Employee Master or Open Position Tracker. "
            "Please check Primary Skill, Secondary Skill, or Skill Category columns."
        )
        return

    fingerprint = skill_inventory_fingerprint(skill_terms)
    old_fingerprint = st.session_state.get("skill_inventory_fingerprint")

    if old_fingerprint == fingerprint and "norm_map" in st.session_state:
        st.success(
            f"Skill intelligence already ready. "
            f"{len(st.session_state['norm_map'])} skills available."
        )
        return

    if is_llm_available():
        spinner_text = "Building LLM-based skill normalization..."
    else:
        spinner_text = "Groq unavailable. Building fallback skill normalization..."

    with st.spinner(spinner_text):
        norm_map = normalize_skill_list(skill_terms)

    st.session_state["skill_terms"] = skill_terms
    st.session_state["norm_map"] = norm_map
    st.session_state["skill_inventory_fingerprint"] = fingerprint

    if is_llm_available():
        st.success(
            f"Skill intelligence ready. {len(norm_map)} skills normalized with LLM."
        )
    else:
        st.warning(
            "Groq LLM is unavailable. The app will use raw skill names "
            "and sentence-transformer matching."
        )


def render_upload_page():
    st.header("Upload Data Files")

    employee_file = st.file_uploader(
        "Upload Employee Master Excel",
        type=["xlsx"],
        key="employee_master_upload",
    )

    utilization_file = st.file_uploader(
        "Upload Utilization Excel",
        type=["xlsx"],
        key="utilization_upload",
    )

    openings_file = st.file_uploader(
        "Upload Open Position Tracker Excel",
        type=["xlsx"],
        key="openings_upload",
    )

    feedback_file = st.file_uploader(
        "Upload Feedback Excel Optional",
        type=["xlsx"],
        key="feedback_upload",
    )

    if employee_file:
        try:
            employees_df = load_excel(employee_file)
            employees_df = normalize_id_column(employees_df, EMP_ID)

            errors = _validate_employee_master(employees_df)

            if errors:
                _show_errors("Employee Master", errors)
                st.session_state.pop("employees_df", None)
            else:
                st.session_state["employees_df"] = employees_df
                _show_dataframe_preview("Employee Master Preview", employees_df)

        except Exception as exc:
            st.error(f"Unable to read Employee Master file: {exc}")
            st.session_state.pop("employees_df", None)

    if utilization_file:
        try:
            utilization_df = load_excel(utilization_file)
            utilization_df = normalize_id_column(utilization_df, UTIL_EMP_ID)

            errors = _validate_utilization(utilization_df)

            if errors:
                _show_errors("Utilization file", errors)
                st.session_state.pop("utilization_df", None)
                st.session_state.pop("eligible_df", None)
            else:
                st.session_state["utilization_df"] = utilization_df

                try:
                    eligible_df = filter_available_resources(utilization_df)
                    st.session_state["eligible_df"] = eligible_df
                    _show_dataframe_preview("Eligible Resources Preview", eligible_df)

                except Exception as exc:
                    st.error(f"Unable to calculate eligible resources: {exc}")
                    st.session_state.pop("eligible_df", None)

        except Exception as exc:
            st.error(f"Unable to read Utilization file: {exc}")
            st.session_state.pop("utilization_df", None)
            st.session_state.pop("eligible_df", None)

    if openings_file:
        try:
            openings_df = load_excel(openings_file)
            openings_df = normalize_id_column(openings_df, OPEN_POSITION_ID)

            errors = _validate_openings(openings_df)

            if errors:
                _show_errors("Open Position Tracker", errors)
                st.session_state.pop("openings_df", None)
            else:
                st.session_state["openings_df"] = openings_df
                _show_dataframe_preview("Open Position Tracker Preview", openings_df)

        except Exception as exc:
            st.error(f"Unable to read Open Position Tracker file: {exc}")
            st.session_state.pop("openings_df", None)

    if feedback_file:
        try:
            feedback_df = load_excel(feedback_file)
            feedback_df = normalize_id_column(feedback_df, EMP_ID)

            st.session_state["feedback_df"] = feedback_df
            _show_dataframe_preview("Feedback Preview", feedback_df)

        except Exception as exc:
            st.warning(
                f"Feedback file could not be loaded. "
                f"Matching will continue without feedback. Error: {exc}"
            )
            st.session_state.pop("feedback_df", None)

    st.divider()

    _build_skill_intelligence_if_ready() 