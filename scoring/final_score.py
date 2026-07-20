from config.weights import WEIGHTS


def calculate_skill_score(
    primary_skill_score,
    secondary_skill_score,
    tfidf_score
):
    skill_score = (
        primary_skill_score * WEIGHTS["primary_skill"]
        + secondary_skill_score * WEIGHTS["secondary_skill"]
        + tfidf_score * WEIGHTS["tfidf_similarity"]
    )

    return round(skill_score, 2)


def calculate_final_score(
    primary_skill_score,
    secondary_skill_score,
    tfidf_score,
    experience_score,
    level_score
):
    skill_score = calculate_skill_score(
        primary_skill_score,
        secondary_skill_score,
        tfidf_score
    )

    if skill_score == 0:
        return 0

    final_score = (
        skill_score * WEIGHTS["skill_total"]
        + experience_score * WEIGHTS["experience"]
        + level_score * WEIGHTS["level"]
    )

    return round(final_score, 2)