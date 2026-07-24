from nlp.llm_normalizer import ensure_norm_map, get_normalized
from preprocessing.tokenization import skill_tokenize, unique_preserve_order


def normalize_skill_terms(skills, norm_map=None, auto_expand=True):
    """
    Normalize a list of raw skill strings using the LLM normalization map.

    Parameters:
        skills       : list[str]
        norm_map     : dict from normalize_skill_list()
        auto_expand  : if True, missing skills are normalized on demand

    Returns:
        list[str] canonical normalized skill names
    """
    if not skills:
        return []

    skills = unique_preserve_order(skills)

    if auto_expand:
        norm_map = ensure_norm_map(skills, norm_map)

    normalized = []

    for skill in skills:
        entry = get_normalized(skill, norm_map)
        canonical = str(entry.get("normalized", skill)).strip()

        if canonical:
            normalized.append(canonical)

    return unique_preserve_order(normalized)


def normalize_skills(skill_text, norm_map=None, auto_expand=True):
    """
    Tokenize and normalize a raw skill text cell.

    Example:
        "PowerBI, ADF, Py"
        -> ["Power BI", "Azure Data Factory", "Python"]
        if the LLM normalizer maps them that way.
    """
    raw_skills = skill_tokenize(skill_text)
    return normalize_skill_terms(raw_skills, norm_map=norm_map, auto_expand=auto_expand)