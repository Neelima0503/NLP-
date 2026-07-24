import numpy as np

from config.settings import (
    AMBIGUOUS_SCORE_HIGH,
    AMBIGUOUS_SCORE_LOW,
    MAX_ONTOLOGY_CANDIDATES,
    PARTIAL_MATCH_THRESHOLD,
    STRONG_MATCH_THRESHOLD,
    TOP_K_FOR_RERANK,
)
from nlp.embedding_service import build_similarity_matrix, rerank_pairs
from nlp.llm_normalizer import (
    ensure_norm_map,
    get_normalized,
    get_ontology_relationship,
)
from preprocessing.tokenization import unique_preserve_order


def _build_skill_entries(raw_skills, norm_map):
    """
    Convert raw skills into normalized metadata entries.
    """
    entries = []

    for raw_skill in raw_skills:
        raw_skill = str(raw_skill).strip()

        if not raw_skill:
            continue

        normalized_info = get_normalized(raw_skill, norm_map)

        entries.append({
            "raw": raw_skill,
            "normalized": str(normalized_info.get("normalized", raw_skill)).strip(),
            "domain": str(normalized_info.get("domain", "Other")).strip(),
        })

    return entries


def _lower(text):
    return str(text).strip().lower()


def _detail(required_entry, employee_entry, score, method, reason=""):
    """
    Standard detail row for one required skill.
    """
    return {
        "required_skill": required_entry.get("raw", ""),
        "required_normalized": required_entry.get("normalized", ""),
        "employee_skill": employee_entry.get("raw", "") if employee_entry else "",
        "employee_normalized": employee_entry.get("normalized", "") if employee_entry else "",
        "score": round(float(score) * 100, 2),
        "method": method,
        "reason": reason,
    }


def match_skill_lists_with_details(job_skills, emp_skills, norm_map=None):
    """
    4-stage skill matching pipeline.

    Stages:
        0. Exact match after LLM normalization
        1. LLM ontology relationship check
        2. Sentence-transformer bi-encoder recall + cross-encoder rerank
        3. LLM arbitration for ambiguous scores

    Returns:
        {
          "score": 0-100,
          "details": [...],
          "matched_skills": [...],
          "missing_skills": [...]
        }
    """
    job_skills = unique_preserve_order(job_skills or [])
    emp_skills = unique_preserve_order(emp_skills or [])

    if not job_skills:
        return {
            "score": 100.0,
            "details": [],
            "matched_skills": [],
            "missing_skills": [],
        }

    if not emp_skills:
        details = []

        for skill in job_skills:
            required_entry = {
                "raw": skill,
                "normalized": skill,
                "domain": "Other",
            }
            details.append(
                _detail(
                    required_entry,
                    None,
                    0.0,
                    "no_employee_skill",
                    "Employee has no skills listed for comparison.",
                )
            )

        return {
            "score": 0.0,
            "details": details,
            "matched_skills": [],
            "missing_skills": job_skills,
        }

    norm_map = ensure_norm_map(job_skills + emp_skills, norm_map)

    job_entries = _build_skill_entries(job_skills, norm_map)
    emp_entries = _build_skill_entries(emp_skills, norm_map)

    job_norm_texts = [entry["normalized"] for entry in job_entries]
    emp_norm_texts = [entry["normalized"] for entry in emp_entries]

    similarity_matrix = build_similarity_matrix(job_norm_texts, emp_norm_texts)

    details = []
    requirement_scores = []

    for job_index, job_entry in enumerate(job_entries):
        required_norm = job_entry["normalized"]

        # ---------------------------------------------------------
        # Stage 0: Exact match after normalization
        # ---------------------------------------------------------
        exact_employee = None

        for emp_entry in emp_entries:
            if _lower(emp_entry["normalized"]) == _lower(required_norm):
                exact_employee = emp_entry
                break

        if exact_employee:
            score = 1.0
            requirement_scores.append(score)
            details.append(
                _detail(
                    job_entry,
                    exact_employee,
                    score,
                    "stage_0_exact_normalized_match",
                    "Normalized skill names are identical.",
                )
            )
            continue

        row = similarity_matrix[job_index]

        # Candidate pool: same domain first if available
        same_domain_indices = [
            idx
            for idx, emp_entry in enumerate(emp_entries)
            if emp_entry["domain"] == job_entry["domain"]
            and emp_entry["domain"] != "Other"
        ]

        if same_domain_indices:
            candidate_indices = same_domain_indices
        else:
            candidate_indices = list(range(len(emp_entries)))

        candidate_indices = sorted(
            candidate_indices,
            key=lambda idx: float(row[idx]),
            reverse=True
        )

        # ---------------------------------------------------------
        # Stage 1: LLM ontology check on strongest candidates
        # ---------------------------------------------------------
        best_ontology = None

        for emp_idx in candidate_indices[:MAX_ONTOLOGY_CANDIDATES]:
            emp_entry = emp_entries[emp_idx]

            relationship = get_ontology_relationship(
                required_norm,
                emp_entry["normalized"]
            )

            if relationship.get("related"):
                strength = float(relationship.get("strength", 0.0))

                if best_ontology is None or strength > best_ontology["score"]:
                    best_ontology = {
                        "employee_index": emp_idx,
                        "score": strength,
                        "reason": relationship.get("reason", ""),
                        "relationship": relationship.get("relationship", ""),
                    }

        if best_ontology and best_ontology["score"] >= PARTIAL_MATCH_THRESHOLD:
            emp_entry = emp_entries[best_ontology["employee_index"]]
            score = best_ontology["score"]
            requirement_scores.append(score)
            details.append(
                _detail(
                    job_entry,
                    emp_entry,
                    score,
                    "stage_1_llm_ontology",
                    best_ontology["reason"],
                )
            )
            continue

        # ---------------------------------------------------------
        # Stage 2: Bi-encoder recall + cross-encoder rerank
        # ---------------------------------------------------------
        top_candidates = candidate_indices[:TOP_K_FOR_RERANK]

        pairs = [
            (required_norm, emp_entries[idx]["normalized"])
            for idx in top_candidates
        ]

        rerank_scores = rerank_pairs(pairs)

        if rerank_scores:
            best_local_index = int(np.argmax(rerank_scores))
            best_emp_index = top_candidates[best_local_index]
            score = float(rerank_scores[best_local_index])
            method = "stage_2_cross_encoder_rerank"
            reason = "Best semantic match after cross-encoder reranking."
        else:
            if not top_candidates:
                score = 0.0
                best_emp_index = None
                method = "stage_2_no_candidate"
                reason = "No employee skill candidate found."
            else:
                best_emp_index = top_candidates[0]
                score = float(row[best_emp_index])
                method = "stage_2_bi_encoder_fallback"
                reason = "Best semantic match from embedding similarity."

        # ---------------------------------------------------------
        # Stage 3: LLM arbitration for ambiguous score
        # ---------------------------------------------------------
        if best_emp_index is not None and AMBIGUOUS_SCORE_LOW <= score <= AMBIGUOUS_SCORE_HIGH:
            emp_entry = emp_entries[best_emp_index]

            relationship = get_ontology_relationship(
                required_norm,
                emp_entry["normalized"]
            )

            if relationship.get("related"):
                llm_strength = float(relationship.get("strength", 0.0))

                if llm_strength > score:
                    score = llm_strength
                    method = "stage_3_llm_arbitration"
                    reason = relationship.get("reason", reason)

        if best_emp_index is None:
            best_emp_entry = None
        else:
            best_emp_entry = emp_entries[best_emp_index]

        requirement_scores.append(score)

        details.append(
            _detail(
                job_entry,
                best_emp_entry,
                score,
                method,
                reason,
            )
        )

    if not requirement_scores:
        final_score = 0.0
    else:
        final_score = round(float(np.mean(requirement_scores)) * 100, 2)

    matched_skills = []
    missing_skills = []

    for item in details:
        if item["score"] >= PARTIAL_MATCH_THRESHOLD * 100:
            matched_skills.append(item["required_skill"])
        else:
            missing_skills.append(item["required_skill"])

    return {
        "score": final_score,
        "details": details,
        "matched_skills": unique_preserve_order(matched_skills),
        "missing_skills": unique_preserve_order(missing_skills),
    }


def match_skill_lists(job_skills, emp_skills, norm_map=None):
    """
    Simple wrapper that returns only the numeric score.
    """
    result = match_skill_lists_with_details(
        job_skills=job_skills,
        emp_skills=emp_skills,
        norm_map=norm_map,
    )
    return result["score"]