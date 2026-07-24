from config.weights import FINAL_SCORE_WEIGHTS, SKILL_COMPONENT_WEIGHTS


def calculate_skill_score(component_scores):
    """
    Calculate weighted skill score.

    component_scores example:
        {
            "primary_skill": 90,
            "secondary_skill": 70,
            "jd_skill": 80,
            "skill_category": 100,
        }

    Important:
        If a component is missing, weights are redistributed.
    """
    active_scores = {
        key: float(value)
        for key, value in component_scores.items()
        if value is not None and key in SKILL_COMPONENT_WEIGHTS
    }

    if not active_scores:
        return 0.0

    active_weight_total = sum(
        SKILL_COMPONENT_WEIGHTS[key]
        for key in active_scores
    )

    if active_weight_total <= 0:
        return 0.0

    weighted_score = 0.0

    for key, score in active_scores.items():
        normalized_weight = SKILL_COMPONENT_WEIGHTS[key] / active_weight_total
        weighted_score += score * normalized_weight

    return round(weighted_score, 2)


def calculate_final_score(component_scores, experience_score):
    """
    Final matching score.

    Formula:
        skill_score = weighted skill components
        final_score = skill_score * 0.85 + experience_score * 0.15

    If skill_score is 0, final score is 0.
    Experience cannot rescue a completely unrelated skill match.
    """
    skill_score = calculate_skill_score(component_scores)

    if skill_score <= 0:
        return 0.0

    final_score = (
        skill_score * FINAL_SCORE_WEIGHTS["skill_total"]
        + float(experience_score) * FINAL_SCORE_WEIGHTS["experience"]
    )

    return round(final_score, 2)