def calculate_exact_skill_match(job_skills, employee_skills):
    if not job_skills:
        return 100  # No requirement means fully satisfied

    matched_skills = set(job_skills).intersection(set(employee_skills))

    score = len(matched_skills) / len(set(job_skills))

    return round(score * 100, 2)
