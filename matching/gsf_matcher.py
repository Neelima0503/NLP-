import pandas as pd

from preprocessing.skill_normalization import normalize_skills, skills_to_text
from nlp.exact_match import calculate_exact_skill_match
from nlp.tfidf_similarity import calculate_tfidf_similarity
from scoring.experience_score import calculate_experience_score
from scoring.level_score import calculate_level_score
from scoring.final_score import calculate_final_score
from utils.file_loader import get_column_value


def get_feedback_scores(emp_id, feedback_df):
    if feedback_df is None or feedback_df.empty:
        return "", ""

    if "Emp ID" not in feedback_df.columns:
        return "", ""

    row = feedback_df[feedback_df["Emp ID"] == emp_id]

    if row.empty:
        return "", ""

    feedback = row.iloc[0].get("Feedback", "")
    proficiency = row.iloc[0].get("Proficiency", "")

    return feedback, proficiency


def match_employees_for_position(
    position_id,
    employees_df,
    openings_df,
    eligible_util_df,
    feedback_df,
    dynamic_vocab
):
    job = openings_df[openings_df["Position ID"] == position_id]

    if job.empty:
        return pd.DataFrame()

    job = job.iloc[0]

    job_primary_skills = normalize_skills(
        job.get("Primary Skill", ""),
        dynamic_vocab
    )

    job_secondary_skills = normalize_skills(
        job.get("Secondary Skill", ""),
        dynamic_vocab
    )

    job_all_skills = job_primary_skills + job_secondary_skills

    # Guard: if the job has no skill requirements at all, matching is meaningless
    if not job_all_skills:
        empty_df = pd.DataFrame()
        empty_df.attrs["no_skills"] = True
        return empty_df

    eligible_emp_ids = eligible_util_df["Emp ID"].unique()

    eligible_employees = employees_df[
        employees_df["Emp ID"].isin(eligible_emp_ids)
    ]

    results = []

    for _, emp in eligible_employees.iterrows():
        emp_primary_skills = normalize_skills(
            get_column_value(emp, "Primary Skill", "Primary Skills"),
            dynamic_vocab
        )

        emp_secondary_skills = normalize_skills(
            get_column_value(emp, "Secondary Skill", "Secondary Skills", "Skill Category"),
            dynamic_vocab
        )

        emp_all_skills = emp_primary_skills + emp_secondary_skills

        primary_score = calculate_exact_skill_match(
            job_primary_skills,
            emp_all_skills
        )

        secondary_score = calculate_exact_skill_match(
            job_secondary_skills,
            emp_all_skills
        )

        tfidf_score = calculate_tfidf_similarity(
            skills_to_text(job_all_skills),
            skills_to_text(emp_all_skills)
        )

        experience_score = calculate_experience_score(
            emp.get("Experience", 0),
            job.get("Required Experience", 0)
        )

        level_score = calculate_level_score(
            emp.get("Level", ""),
            job.get("Level", "")
        )

        final_score = calculate_final_score(
            primary_score,
            secondary_score,
            tfidf_score,
            experience_score,
            level_score
        )

        util_row = eligible_util_df[
            eligible_util_df["Emp ID"] == emp["Emp ID"]
        ].iloc[0]

        feedback, proficiency = get_feedback_scores(
            emp["Emp ID"],
            feedback_df
        )

        results.append({
            "Position ID": position_id,
            "Emp ID": emp.get("Emp ID", ""),
            "Employee Name": emp.get("Emp Name", ""),
            "Level": emp.get("Level", ""),
            "Dept Name": emp.get("Department", ""),
            "Primary Skill": get_column_value(emp, "Primary Skill", "Primary Skills"),
            "Secondary Skill": get_column_value(emp, "Secondary Skill", "Secondary Skills", "Skill Category"),
            "Utilization %": util_row.get("Latest_Month_Utilization", ""),
            "Availability": "Available",
            "Matching %": final_score,
            "Feedback": feedback,
            "Proficiency": proficiency,
            "Primary Skill Score": primary_score,
            "Secondary Skill Score": secondary_score,
            "TF-IDF Score": tfidf_score,
            "Experience Score": experience_score,
            "Level Score": level_score
        })

    result_df = pd.DataFrame(results)

    if not result_df.empty:
        result_df = result_df.sort_values(
            by="Matching %",
            ascending=False
        )

    return result_df
