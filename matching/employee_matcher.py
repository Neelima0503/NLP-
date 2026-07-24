import pandas as pd

from config.columns import (
    EMP_ID,
    OPEN_BUSINESS_FUNCTION,
    OPEN_DEPARTMENT_NAME,
    OPEN_HIRING_MANAGER,
    OPEN_POSITION_ID,
    OPEN_REQUISITION_STATUS,
)
from matching.match_core import (
    build_employee_profile,
    build_job_profile,
    calculate_employee_job_match,
    is_open_position,
    job_has_any_skill,
    join_list,
)
from scoring.level_score import is_exact_level_match
from utils.column_utils import find_column, get_column_value
from utils.id_utils import normalize_id_value


def match_jobs_for_employee(
    emp_id,
    employees_df,
    openings_df,
    norm_map=None,
    only_active_positions=True,
):
    """
    Match suitable jobs for a selected employee.

    Flow:
        1. Find employee by Emp ID
        2. Build employee profile
        3. Loop through jobs
        4. Optionally skip closed jobs
        5. Hard-filter by exact level
        6. Score job fit
        7. Return ranked dataframe
    """
    if employees_df is None or openings_df is None:
        return pd.DataFrame()

    emp_col = find_column(employees_df, EMP_ID, required=True)

    selected_emp_id = normalize_id_value(emp_id)

    employee_rows = employees_df[
        employees_df[emp_col].apply(normalize_id_value) == selected_emp_id
    ]

    if employee_rows.empty:
        return pd.DataFrame()

    employee_row = employee_rows.iloc[0]

    employee_profile = build_employee_profile(
        employee_row,
        norm_map=norm_map,
    )

    results = []

    for _, job_row in openings_df.iterrows():
        if only_active_positions and not is_open_position(job_row):
            continue

        job_profile = build_job_profile(
            job_row,
            norm_map=norm_map,
        )

        if not job_has_any_skill(job_profile):
            continue

        if not is_exact_level_match(
            employee_profile["level"],
            job_profile["level"],
        ):
            continue

        score_result = calculate_employee_job_match(
            employee_profile,
            job_profile,
            norm_map=norm_map,
        )

        component_scores = score_result["component_scores"]

        results.append({
            "Position ID": job_profile["position_id"],
            "Job Title": job_profile["job_title"],
            "Emp ID": employee_profile["emp_id"],
            "Employee Name": employee_profile["emp_name"],
            "Matching %": score_result["final_score"],
            "Skill Score": score_result["skill_score"],
            "Experience Score": score_result["experience_score"],
            "Primary Skill Score": component_scores.get("primary_skill", ""),
            "Secondary Skill Score": component_scores.get("secondary_skill", ""),
            "JD Skill Score": component_scores.get("jd_skill", ""),
            "Skill Category Score": component_scores.get("skill_category", ""),
            "Required Level": job_profile["level"],
            "Required Experience": job_profile["required_experience"],
            "Primary Skill Required": job_profile["primary_skill_text"],
            "Secondary Skill Required": job_profile["secondary_skill_text"],
            "Skill Category Required": job_profile["skill_category_text"],
            "JD Extracted Skills": join_list(job_profile["jd_skills"]),
            "Matched Skills": join_list(score_result["matched_skills"]),
            "Missing Skills": join_list(score_result["missing_skills"]),
            "Business Function": job_profile["business_function"],
            "Hiring Manager": job_profile["hiring_manager"],
            "Dept Name": job_profile["department"],
            "Recruitment Status": job_profile["status"],
            "Requisition ID": job_profile["requisition_id"],
        })

    result_df = pd.DataFrame(results)

    if not result_df.empty:
        result_df = result_df.sort_values(
            by="Matching %",
            ascending=False,
        ).reset_index(drop=True)

    return result_df