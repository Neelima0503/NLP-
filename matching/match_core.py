from config.columns import (
    EMP_DEPARTMENT,
    EMP_EXPERIENCE,
    EMP_ID,
    EMP_LEVEL,
    EMP_NAME,
    OPEN_BUSINESS_FUNCTION,
    OPEN_CLOSED_DATE,
    OPEN_DEPARTMENT_NAME,
    OPEN_HIRING_MANAGER,
    OPEN_JOB_TITLE,
    OPEN_LEVEL,
    OPEN_POSITION_ID,
    OPEN_PRIMARY_SKILL,
    OPEN_REQUISITION_ID,
    OPEN_REQUISITION_STATUS,
    OPEN_REQUIRED_EXPERIENCE,
    OPEN_SECONDARY_SKILL,
    OPEN_SKILL_CATEGORY,
)
from nlp.llm_normalizer import ensure_norm_map, extract_skills_from_jd
from nlp.skill_matcher import match_skill_lists_with_details
from preprocessing.skill_parser import (
    get_employee_raw_skill_groups,
    get_job_raw_skill_groups,
)
from preprocessing.tokenization import unique_preserve_order
from scoring.experience_score import calculate_experience_score
from scoring.final_score import calculate_final_score, calculate_skill_score
from utils.column_utils import get_column_value


def build_employee_profile(employee_row, norm_map=None):
    """
    Build employee profile used by matching.
    """
    raw_skill_groups = get_employee_raw_skill_groups(employee_row)

    ensure_norm_map(raw_skill_groups["all"], norm_map)

    return {
        "emp_id": get_column_value(employee_row, *EMP_ID),
        "emp_name": get_column_value(employee_row, *EMP_NAME),
        "level": get_column_value(employee_row, *EMP_LEVEL),
        "department": get_column_value(employee_row, *EMP_DEPARTMENT),
        "experience": get_column_value(employee_row, *EMP_EXPERIENCE),
        "primary_skills": raw_skill_groups["primary"],
        "secondary_skills": raw_skill_groups["secondary"],
        "category_skills": raw_skill_groups["category"],
        "all_skills": raw_skill_groups["all"],
    }


def build_job_profile(job_row, norm_map=None):
    """
    Build job profile used by matching.

    Combines:
        Skill Category
        Primary Skill
        Secondary Skill
        LLM-extracted JD skills
    """
    raw_skill_groups = get_job_raw_skill_groups(job_row)

    jd_skills = extract_skills_from_jd(raw_skill_groups["jd_text"])

    all_job_skills = unique_preserve_order(
        raw_skill_groups["structured_all"] + jd_skills
    )

    ensure_norm_map(all_job_skills, norm_map)

    return {
        "position_id": get_column_value(job_row, *OPEN_POSITION_ID),
        "requisition_id": get_column_value(job_row, *OPEN_REQUISITION_ID),
        "job_title": get_column_value(job_row, *OPEN_JOB_TITLE),
        "level": get_column_value(job_row, *OPEN_LEVEL),
        "business_function": get_column_value(job_row, *OPEN_BUSINESS_FUNCTION),
        "department": get_column_value(job_row, *OPEN_DEPARTMENT_NAME),
        "hiring_manager": get_column_value(job_row, *OPEN_HIRING_MANAGER),
        "status": get_column_value(job_row, *OPEN_REQUISITION_STATUS),
        "closed_date": get_column_value(job_row, *OPEN_CLOSED_DATE),
        "required_experience": get_column_value(job_row, *OPEN_REQUIRED_EXPERIENCE),
        "primary_skills": raw_skill_groups["primary"],
        "secondary_skills": raw_skill_groups["secondary"],
        "category_skills": raw_skill_groups["category"],
        "jd_text": raw_skill_groups["jd_text"],
        "jd_skills": jd_skills,
        "all_required_skills": all_job_skills,
        "primary_skill_text": get_column_value(job_row, *OPEN_PRIMARY_SKILL),
        "secondary_skill_text": get_column_value(job_row, *OPEN_SECONDARY_SKILL),
        "skill_category_text": get_column_value(job_row, *OPEN_SKILL_CATEGORY),
    }


def job_has_any_skill(job_profile):
    """
    Return True if job has at least one usable skill source.
    """
    return bool(
        job_profile["primary_skills"]
        or job_profile["secondary_skills"]
        or job_profile["category_skills"]
        or job_profile["jd_skills"]
    )


def is_open_position(job_row):
    """
    Decide whether a position should be treated as active/open.

    If status is missing, we keep the position.
    If closed date exists, we exclude it.
    """
    status = str(get_column_value(job_row, *OPEN_REQUISITION_STATUS)).lower().strip()
    closed_date = get_column_value(job_row, *OPEN_CLOSED_DATE)

    if closed_date:
        return False

    closed_words = [
        "closed",
        "cancelled",
        "canceled",
        "filled",
        "inactive",
        "dropped",
    ]

    if status and any(word in status for word in closed_words):
        return False

    return True


def _add_component_result(component_scores, details_by_component, key, result):
    """
    Store one skill component result.
    """
    component_scores[key] = result["score"]
    details_by_component[key] = result


def calculate_employee_job_match(employee_profile, job_profile, norm_map=None):
    """
    Calculate all match scores between one employee and one job.

    Components:
        primary_skill   → job primary vs employee all skills
        secondary_skill → job secondary vs employee all skills
        jd_skill        → JD extracted skills vs employee all skills
        skill_category  → job skill category vs employee all skills
    """
    component_scores = {}
    details_by_component = {}

    employee_all_skills = employee_profile["all_skills"]

    if job_profile["primary_skills"]:
        result = match_skill_lists_with_details(
            job_profile["primary_skills"],
            employee_all_skills,
            norm_map=norm_map,
        )
        _add_component_result(
            component_scores,
            details_by_component,
            "primary_skill",
            result,
        )

    if job_profile["secondary_skills"]:
        result = match_skill_lists_with_details(
            job_profile["secondary_skills"],
            employee_all_skills,
            norm_map=norm_map,
        )
        _add_component_result(
            component_scores,
            details_by_component,
            "secondary_skill",
            result,
        )

    if job_profile["jd_skills"]:
        result = match_skill_lists_with_details(
            job_profile["jd_skills"],
            employee_all_skills,
            norm_map=norm_map,
        )
        _add_component_result(
            component_scores,
            details_by_component,
            "jd_skill",
            result,
        )

    if job_profile["category_skills"]:
        result = match_skill_lists_with_details(
            job_profile["category_skills"],
            employee_all_skills,
            norm_map=norm_map,
        )
        _add_component_result(
            component_scores,
            details_by_component,
            "skill_category",
            result,
        )

    experience_score = calculate_experience_score(
        employee_profile["experience"],
        job_profile["required_experience"],
    )

    skill_score = calculate_skill_score(component_scores)

    final_score = calculate_final_score(
        component_scores,
        experience_score,
    )

    matched_skills = []
    missing_skills = []

    for component_result in details_by_component.values():
        matched_skills.extend(component_result.get("matched_skills", []))
        missing_skills.extend(component_result.get("missing_skills", []))

    return {
        "component_scores": component_scores,
        "details_by_component": details_by_component,
        "skill_score": skill_score,
        "experience_score": experience_score,
        "final_score": final_score,
        "matched_skills": unique_preserve_order(matched_skills),
        "missing_skills": unique_preserve_order(missing_skills),
    }


def join_list(values):
    """
    Display list values cleanly in dataframe cells.
    """
    return ", ".join([str(v) for v in values if str(v).strip()])