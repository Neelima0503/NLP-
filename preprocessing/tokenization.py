from preprocessing.text_cleaning import clean_text


def skill_tokenize(skill_text):
    if skill_text is None:
        return []

    skill_text = clean_text(skill_text)

    skills = skill_text.split(",")

    cleaned_skills = []

    for skill in skills:
        skill = skill.strip()
        if skill:
            cleaned_skills.append(skill)

    return cleaned_skills