SKILL_COMPONENT_WEIGHTS = {
    # Job Primary Skill compared against employee skills
    "primary_skill": 0.40,

    # Job Secondary Skill compared against employee skills
    "secondary_skill": 0.25,

    # LLM-extracted JD skills compared against employee skills
    "jd_skill": 0.25,

    # Skill Category compared against employee skills
    "skill_category": 0.10,
}


FINAL_SCORE_WEIGHTS = {
    # Skill should dominate the score
    "skill_total": 0.85,

    # Experience should support the score, not override skill mismatch
    "experience": 0.15,
} 