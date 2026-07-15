import pandas as pd

from preprocessing.skill_normalization import normalize_skills, skills_to_text
from nlp.exact_match import calculate_exact_skill_match
from nlp.tfidf_similarity import calculate_tfidf_similarity
from scoring.experience_score import calculate_experience_score
from scoring.level_score import calculate_level_score
from scoring.final_score import calculate_final_score


def match_jobs_for_employee(
    emp_id,
    employees_df,
    openings_df,
    dynamic_vocab
):
    employee = employees_df[employees_df["Emp ID"] == emp_id]

    if employee.empty:
        return pd.DataFrame()

    employee = employee.iloc[0]

    emp_primary_skills = normalize_skills(employee.get("Primary Skill", ""), dynamic_vocab)
    emp_secondary_skills = normalize_skills(employee.get("Secondary Skill", ""), dynamic_vocab)

    emp_all_skills = emp_primary_skills + emp_secondary_skills
    emp_skill_text = skills_to_text(emp_all_skills)

    results = []

    for _, job in openings_df.iterrows():
        job_primary_skills = normalize_skills(job.get("Primary Skill", ""), dynamic_vocab)
        job_secondary_skills = normalize_skills(job.get("Secondary Skill", ""), dynamic_vocab)

        job_all_skills = job_primary_skills + job_secondary_skills
        job_skill_text = skills_to_text(job_all_skills)

        primary_score = calculate_exact_skill_match(
            job_primary_skills,
            emp_primary_skills
        )

        secondary_score = calculate_exact_skill_match(
            job_secondary_skills,
            emp_secondary_skills
        )

        tfidf_score = calculate_tfidf_similarity(
            job_skill_text,
            emp_skill_text
        )

        experience_score = calculate_experience_score(
            employee.get("Experience", 0),
            job.get("Required Experience", 0)
        )

        level_score = calculate_level_score(
            employee.get("Level", ""),
            job.get("Level", "")
        )

        final_score = calculate_final_score(
            primary_score,
            secondary_score,
            tfidf_score,
            experience_score,
            level_score
        )

        results.append({
            "Position ID": job.get("Position ID", ""),
            "Emp ID": emp_id,
            "Matching %": final_score,
            "Primary Skill": job.get("Primary Skill", ""),
            "Level": job.get("Level", ""),
            "Business Function": job.get("Business Function Name", ""),
            "Hiring Manager": job.get("Hiring Manager", ""),
            "Dept Name": job.get("Department Name", "")
        })

    result_df = pd.DataFrame(results)

    if not result_df.empty:
        result_df = result_df.sort_values(
            by="Matching %",
            ascending=False
        )

    return result_df