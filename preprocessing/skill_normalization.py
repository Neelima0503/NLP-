from rapidfuzz import process, fuzz

from config.skill_dictionary import BASE_SKILL_MAP
from preprocessing.tokenization import skill_tokenize


def build_dynamic_skill_vocabulary(employees_df, openings_df):
    skill_set = set()

    possible_skill_columns = [
        "Primary Skill",
        "Primary Skills",
        "Secondary Skill",
        "Secondary Skills",
        "Skill Category",
        "Skills",
    ]

    for df in [employees_df, openings_df]:
        # Use case-insensitive column matching
        col_map = {c.strip().lower(): c for c in df.columns}
        for col_name in possible_skill_columns:
            actual_col = col_map.get(col_name.strip().lower())
            if actual_col:
                for value in df[actual_col].dropna():
                    skills = skill_tokenize(value)
                    for skill in skills:
                        skill_set.add(skill.lower().strip())

    return list(skill_set)


def normalize_single_skill(skill, dynamic_vocab=None):
    skill = skill.strip().lower()

    if skill in BASE_SKILL_MAP:
        return BASE_SKILL_MAP[skill]

    if dynamic_vocab:
        best_match = process.extractOne(
            skill,
            dynamic_vocab,
            scorer=fuzz.ratio
        )

        if best_match and best_match[1] >= 88:
            return best_match[0]

    return skill


def normalize_skills(skill_text, dynamic_vocab=None):
    skills = skill_tokenize(skill_text)

    normalized_skills = []

    for skill in skills:
        normalized_skills.append(
            normalize_single_skill(skill, dynamic_vocab)
        )

    return list(set(normalized_skills))


def skills_to_text(skills):
    return " ".join(skills)
