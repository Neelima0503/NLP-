from config.columns import (
    EMP_PRIMARY_SKILL,
    EMP_SECONDARY_SKILL,
    EMP_SKILL_CATEGORY,
    OPEN_PRIMARY_SKILL,
    OPEN_SECONDARY_SKILL,
    OPEN_SKILL_CATEGORY,
    OPEN_JD,
)
from preprocessing.tokenization import skill_tokenize, unique_preserve_order
from utils.column_utils import get_column_value


def get_employee_raw_skill_groups(employee_row):
    """
    Extract raw skill groups from one employee row.
    """
    primary_text = get_column_value(employee_row, *EMP_PRIMARY_SKILL)
    secondary_text = get_column_value(employee_row, *EMP_SECONDARY_SKILL)
    category_text = get_column_value(employee_row, *EMP_SKILL_CATEGORY)

    primary = skill_tokenize(primary_text)
    secondary = skill_tokenize(secondary_text)
    category = skill_tokenize(category_text)

    all_skills = unique_preserve_order(primary + secondary + category)

    return {
        "primary": primary,
        "secondary": secondary,
        "category": category,
        "all": all_skills,
    }


def get_job_raw_skill_groups(job_row):
    """
    Extract structured raw skill groups from one job opening row.

    JD extraction is not done here.
    JD extraction happens in matching/match_core.py.
    """
    primary_text = get_column_value(job_row, *OPEN_PRIMARY_SKILL)
    secondary_text = get_column_value(job_row, *OPEN_SECONDARY_SKILL)
    category_text = get_column_value(job_row, *OPEN_SKILL_CATEGORY)
    jd_text = get_column_value(job_row, *OPEN_JD)

    primary = skill_tokenize(primary_text)
    secondary = skill_tokenize(secondary_text)
    category = skill_tokenize(category_text)

    structured_all = unique_preserve_order(primary + secondary + category)

    return {
        "primary": primary,
        "secondary": secondary,
        "category": category,
        "structured_all": structured_all,
        "jd_text": str(jd_text).strip() if jd_text else "",
    }