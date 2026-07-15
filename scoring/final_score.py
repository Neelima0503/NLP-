from config.weights import WEIGHTS


def calculate_final_score(
    primary_skill_score,
    secondary_skill_score,
    tfidf_score,
    experience_score,
    level_score
):
    final_score = (
        primary_skill_score * WEIGHTS["primary_skill"]
        + secondary_skill_score * WEIGHTS["secondary_skill"]
        + tfidf_score * WEIGHTS["tfidf_similarity"]
        + experience_score * WEIGHTS["experience"]
        + level_score * WEIGHTS["level"]
    )

    return round(final_score, 2)