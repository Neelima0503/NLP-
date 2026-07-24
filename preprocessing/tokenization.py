from preprocessing.text_cleaning import clean_text, is_empty_text


def unique_preserve_order(items):
    """
    Remove duplicates while preserving original order.
    """
    seen = set()
    output = []

    for item in items:
        key = str(item).strip().lower()
        if key and key not in seen:
            seen.add(key)
            output.append(str(item).strip())

    return output


def skill_tokenize(skill_text):
    """
    Split skill text into individual skills.

    Handles:
        "Python, SQL, Power BI"
        "Python; SQL; Power BI"
        "Python | SQL | Power BI"
        multiline skill cells

    Does NOT split on "/" because CI/CD and client/server are valid skill terms.
    """
    if is_empty_text(skill_text):
        return []

    if isinstance(skill_text, (list, tuple, set)):
        raw_parts = []
        for item in skill_text:
            raw_parts.extend(skill_tokenize(item))
        return unique_preserve_order(raw_parts)

    text = str(skill_text)
    text = text.replace("\n", ",")
    text = text.replace(";", ",")
    text = text.replace("|", ",")

    parts = text.split(",")

    cleaned = []

    for part in parts:
        skill = clean_text(part)
        if skill:
            cleaned.append(skill)

    return unique_preserve_order(cleaned)