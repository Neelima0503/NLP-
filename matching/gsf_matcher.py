import pandas as pd

from config.columns import (
    EMP_DEPARTMENT,
    EMP_EXPERIENCE,
    EMP_ID,
    EMP_LEVEL,
    EMP_NAME,
    FEEDBACK_EMP_ID,
    FEEDBACK_PROFICIENCY,
    FEEDBACK_TEXT,
    OPEN_POSITION_ID,
    UTIL_EMP_ID,
)
from matching.match_core import (
    build_employee_profile,
    build_job_profile,
    calculate_employee_job_match,
    job_has_any_skill,
    join_list,
)
from scoring.level_score import is_exact_level_match
from utils.column_utils import find_column, get_column_value
from utils.id_utils import normalize_id_value


def get_feedback_scores(emp_id, feedback_df):
    """
    Return feedback and proficiency for an employee.
    """
    if feedback_df is None or feedback_df.empty:
        return "", ""

    emp_col = find_column(feedback_df, FEEDBACK_EMP_ID, required=False)

    if not emp_col:
        return "", ""

    target_emp_id = normalize_id_value(emp_id)

    matched = feedback_df[
        feedback_df[emp_col].apply(normalize_id_value) == target_emp_id
    ]

    if matched.empty:
        return "", ""

    row = matched.iloc[0]

    feedback = get_column_value(row, *FEEDBACK_TEXT)
    proficiency = get_column_value(row, *FEEDBACK_PROFICIENCY)

    return feedback, proficiency


def get_utilization_row(emp_id, eligible_util_df):
    """
    Find employee utilization row from eligible utilization dataframe.
    """
    emp_col = find_column(eligible_util_df, UTIL_EMP_ID, required=False)

    if not emp_col:
        return None

    target_emp_id = normalize_id_value(emp_id)

    matched = eligible_util_df[
        eligible_util_df[emp_col].apply(normalize_id_value) == target_emp_id
    ]

    if matched.empty:
        return None

    return matched.iloc[0]


def match_employees_for_position(
    position_id,
    employees_df,
    openings_df,
    eligible_util_df,
    feedback_df=None,
    norm_map=None,
):
    """
    Match eligible employees to a selected position.

    Flow:
        1. Find selected job by Position ID
        2. Build job profile
        3. Get eligible employees from utilization filter
        4. Hard-filter by exact level
        5. Score each employee
        6. Return ranked dataframe
    """
    if employees_df is None or openings_df is None or eligible_util_df is None:
        return pd.DataFrame()

    position_col = find_column(openings_df, OPEN_POSITION_ID, required=True)

    selected_position_id = normalize_id_value(position_id)

    job_rows = openings_df[
        openings_df[position_col].apply(normalize_id_value) == selected_position_id
    ]

    if job_rows.empty:
        return pd.DataFrame()

    job_row = job_rows.iloc[0]
    job_profile = build_job_profile(job_row, norm_map=norm_map)

    if not job_has_any_skill(job_profile):
        empty_df = pd.DataFrame()
        empty_df.attrs["no_skills"] = True
        return empty_df

    util_emp_col = find_column(eligible_util_df, UTIL_EMP_ID, required=True)
    emp_col = find_column(employees_df, EMP_ID, required=True)

    eligible_emp_ids = set(
        eligible_util_df[util_emp_col].apply(normalize_id_value).tolist()
    )

    eligible_employees = employees_df[
        employees_df[emp_col].apply(normalize_id_value).isin(eligible_emp_ids)
    ].copy()

    eligible_employees = eligible_employees[
        eligible_employees.apply(
            lambda row: is_exact_level_match(
                get_column_value(row, *EMP_LEVEL),
                job_profile["level"],
            ),
            axis=1,
        )
    ]

    if eligible_employees.empty:
        empty_df = pd.DataFrame()
        empty_df.attrs["no_level_match"] = True
        empty_df.attrs["job_level"] = job_profile["level"]
        return empty_df

    results = []

    for _, employee_row in eligible_employees.iterrows():
        employee_profile = build_employee_profile(
            employee_row,
            norm_map=norm_map,
        )

        score_result = calculate_employee_job_match(
            employee_profile,
            job_profile,
            norm_map=norm_map,
        )

        emp_id = employee_profile["emp_id"]

        util_row = get_utilization_row(emp_id, eligible_util_df)

        if util_row is not None:
            latest_utilization = util_row.get("Latest_Month_Utilization", "")
            avg_utilization = util_row.get("Last_3_Month_Avg_Utilization", "")
            eligibility_reason = util_row.get("Eligibility Reason", "")
        else:
            latest_utilization = ""
            avg_utilization = ""
            eligibility_reason = ""

        feedback, proficiency = get_feedback_scores(emp_id, feedback_df)

        component_scores = score_result["component_scores"]

        results.append({
            "Position ID": job_profile["position_id"],
            "Emp ID": emp_id,
            "Employee Name": employee_profile["emp_name"],
            "Level": employee_profile["level"],
            "Dept Name": employee_profile["department"],
            "Primary Skill": join_list(employee_profile["primary_skills"]),
            "Secondary Skill": join_list(employee_profile["secondary_skills"]),
            "Skill Category": join_list(employee_profile["category_skills"]),
            "Experience (Yrs)": employee_profile["experience"],
            "Matching %": score_result["final_score"],
            "Skill Score": score_result["skill_score"],
            "Experience Score": score_result["experience_score"],
            "Primary Skill Score": component_scores.get("primary_skill", ""),
            "Secondary Skill Score": component_scores.get("secondary_skill", ""),
            "JD Skill Score": component_scores.get("jd_skill", ""),
            "Skill Category Score": component_scores.get("skill_category", ""),
            "Utilization %": latest_utilization,
            "Last 3 Month Avg Utilization": avg_utilization,
            "Availability": "Available",
            "Eligibility Reason": eligibility_reason,
            "Matched Skills": join_list(score_result["matched_skills"]),
            "Missing Skills": join_list(score_result["missing_skills"]),
            "Feedback": feedback,
            "Proficiency": proficiency,
            "Job Title": job_profile["job_title"],
            "Required Level": job_profile["level"],
            "Required Experience": job_profile["required_experience"],
            "Job Primary Skill": job_profile["primary_skill_text"],
            "Job Secondary Skill": job_profile["secondary_skill_text"],
            "Job Skill Category": job_profile["skill_category_text"],
            "JD Extracted Skills": join_list(job_profile["jd_skills"]),
        })

    result_df = pd.DataFrame(results)

    if not result_df.empty:
        result_df = result_df.sort_values(
            by="Matching %",
            ascending=False,
        ).reset_index(drop=True)

    return result_df
