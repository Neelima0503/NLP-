import hashlib
import json

from config.columns import (
    EMP_PRIMARY_SKILL,
    EMP_SECONDARY_SKILL,
    EMP_SKILL_CATEGORY,
    OPEN_PRIMARY_SKILL,
    OPEN_SECONDARY_SKILL,
    OPEN_SKILL_CATEGORY,
)
from preprocessing.tokenization import skill_tokenize, unique_preserve_order
from utils.column_utils import get_existing_columns


def collect_skills_from_dataframe(df, alias_groups):
    """
    Collect unique skills from selected dataframe columns.
    """
    if df is None or df.empty:
        return []

    columns = get_existing_columns(df, alias_groups)

    collected = []

    for col in columns:
        for value in df[col].dropna():
            collected.extend(skill_tokenize(value))

    return unique_preserve_order(collected)


def collect_all_skill_terms(employees_df=None, openings_df=None):
    """
    Collect all structured skill terms from Employee Master and Open Position Tracker.

    This intentionally collects only structured skill columns:
        Employee Primary Skill
        Employee Secondary Skill
        Employee Skill Category
        Opening Primary Skill
        Opening Secondary Skill
        Opening Skill Category

    JD skills are extracted on demand during matching.
    """
    all_terms = []

    if employees_df is not None:
        all_terms.extend(
            collect_skills_from_dataframe(
                employees_df,
                [
                    EMP_PRIMARY_SKILL,
                    EMP_SECONDARY_SKILL,
                    EMP_SKILL_CATEGORY,
                ]
            )
        )

    if openings_df is not None:
        all_terms.extend(
            collect_skills_from_dataframe(
                openings_df,
                [
                    OPEN_PRIMARY_SKILL,
                    OPEN_SECONDARY_SKILL,
                    OPEN_SKILL_CATEGORY,
                ]
            )
        )

    return unique_preserve_order(all_terms)


def skill_inventory_fingerprint(skill_terms):
    """
    Create a stable fingerprint of the skill inventory.

    Used to avoid rebuilding LLM normalization on every Streamlit rerun.
    """
    normalized = sorted({str(s).strip().lower() for s in skill_terms if str(s).strip()})
    payload = json.dumps(normalized, ensure_ascii=False)
    return hashlib.md5(payload.encode("utf-8")).hexdigest()