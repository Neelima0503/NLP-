import json

from config.settings import NORMALIZATION_BATCH_SIZE
from nlp.llm_client import call_llm_json


DOMAIN_TAGS = [
    "AI/ML",
    "Data Engineering",
    "Cloud/DevOps",
    "Software Engineering",
    "Business Intelligence",
    "Finance",
    "HR",
    "Sales/Marketing",
    "Security",
    "Networking",
    "ERP/SAP",
    "Operations",
    "Other",
]


_normalization_cache = {}
_jd_cache = {}
_ontology_cache = {}


def _skill_key(skill) -> str:
    return str(skill).strip().lower()


def _chunk_list(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


NORMALIZATION_PROMPT = """
You are an IT and business skill normalization engine.

For each input skill, return one JSON object:
{{
  "original": "<input skill exactly as provided>",
  "normalized": "<canonical industry-standard skill name>",
  "domain": "<one of: {domains}>"
}}

Rules:
- Expand common abbreviations only when confident.
- Examples:
  ADF -> Azure Data Factory
  AKS -> Azure Kubernetes Service
  ML -> Machine Learning
  NLP -> Natural Language Processing
  K8s -> Kubernetes
  PowerBI -> Power BI
  ReactJS -> React
  NodeJS -> Node.js
  MS SQL -> Microsoft SQL Server
- Correct obvious spelling mistakes.
- Do not merge two skills.
- Do not split one skill into many skills.
- Do not remove any skill.
- If unsure, keep the original skill as normalized.
- Return the same number of items as input.
- Return ONLY valid JSON array. No markdown. No explanation.

Input skills:
{skills}
"""


def normalize_skill_list(skills):
    """
    Normalize a list of raw skill strings with LLM.

    Returns:
        {
          "powerbi": {"normalized": "Power BI", "domain": "Business Intelligence"},
          "adf": {"normalized": "Azure Data Factory", "domain": "Data Engineering"}
        }

    If LLM is unavailable, returns identity normalization.
    """
    if not skills:
        return {}

    clean_skills = []
    seen = set()

    for skill in skills:
        text = str(skill).strip()
        key = _skill_key(text)

        if text and key not in seen:
            seen.add(key)
            clean_skills.append(text)

    result_map = {}
    missing = []

    for skill in clean_skills:
        key = _skill_key(skill)

        if key in _normalization_cache:
            result_map[key] = _normalization_cache[key]
        else:
            missing.append(skill)

    for batch in _chunk_list(missing, NORMALIZATION_BATCH_SIZE):
        prompt = NORMALIZATION_PROMPT.format(
            domains=", ".join(DOMAIN_TAGS),
            skills=json.dumps(batch, ensure_ascii=False)
        )

        llm_result = call_llm_json(
            prompt,
            expected_type=list,
            expected_len=len(batch)
        )

        if llm_result is None:
            llm_result = [
                {
                    "original": skill,
                    "normalized": skill,
                    "domain": "Other"
                }
                for skill in batch
            ]

        for original_skill, entry in zip(batch, llm_result):
            key = _skill_key(original_skill)

            if not isinstance(entry, dict):
                entry = {}

            normalized = str(entry.get("normalized", original_skill)).strip()
            domain = str(entry.get("domain", "Other")).strip()

            if domain not in DOMAIN_TAGS:
                domain = "Other"

            normalized_entry = {
                "normalized": normalized or original_skill,
                "domain": domain
            }

            _normalization_cache[key] = normalized_entry
            result_map[key] = normalized_entry

    return result_map


def ensure_norm_map(skills, norm_map=None):
    """
    Make sure every skill exists in norm_map.

    This mutates and returns norm_map.
    """
    if norm_map is None:
        norm_map = {}

    missing = []

    for skill in skills or []:
        key = _skill_key(skill)
        if key and key not in norm_map:
            missing.append(skill)

    if missing:
        norm_map.update(normalize_skill_list(missing))

    return norm_map


def get_normalized(skill, norm_map=None):
    """
    Get normalized skill metadata.

    Falls back to original skill if no normalization exists.
    """
    text = str(skill).strip()
    key = _skill_key(text)

    if norm_map and key in norm_map:
        return norm_map[key]

    if key in _normalization_cache:
        return _normalization_cache[key]

    return {
        "normalized": text,
        "domain": "Other"
    }


JD_EXTRACTION_PROMPT = """
You are an expert technical recruiter.

Extract all technical skills, tools, platforms, frameworks, methodologies,
business domain skills, and relevant functional skills from this job description.

Rules:
- Return ONLY a JSON array of strings.
- Do not include soft skills like communication, leadership, ownership.
- Be specific:
  "Azure Data Factory" is better than "Azure"
  "Power BI" is better than "Reporting"
- Include explicit skills and clearly implied technical/domain skills.
- No markdown. No explanation.

Job Description:
{jd_text}
"""


def extract_skills_from_jd(jd_text):
    """
    Extract skills from JD text using LLM.

    Returns:
        list[str]

    If JD is empty or LLM unavailable, returns [].
    """
    if not jd_text or not str(jd_text).strip():
        return []

    jd_clean = str(jd_text).strip()
    cache_key = jd_clean[:300]

    if cache_key in _jd_cache:
        return _jd_cache[cache_key]

    prompt = JD_EXTRACTION_PROMPT.format(jd_text=jd_clean[:3000])

    result = call_llm_json(prompt, expected_type=list)

    if result is None:
        result = []

    skills = []

    for item in result:
        text = str(item).strip()
        if text:
            skills.append(text)

    # Deduplicate while preserving order
    seen = set()
    deduped = []

    for skill in skills:
        key = _skill_key(skill)
        if key not in seen:
            seen.add(key)
            deduped.append(skill)

    _jd_cache[cache_key] = deduped
    return deduped


ONTOLOGY_PROMPT = """
You are a technical and business domain expert.

Judge whether these two skills are related for employee-job matching.

Skill A: "{skill_a}"
Skill B: "{skill_b}"

Consider:
- Same skill with different wording
- Tool implies broader capability
- Broader capability includes tool
- Closely related implementation skill
- Same business/technical domain

Examples:
- Azure Data Factory and ETL are related.
- Power BI and Data Visualization are related.
- Python and Pandas are related.
- React and Angular are related but not the same.
- Java and Payroll Processing are unrelated.

Return ONLY this JSON object:
{{
  "related": true/false,
  "relationship": "same | implements | implied_by | related_tool | related_domain | unrelated",
  "strength": <float from 0.0 to 1.0>,
  "reason": "<one short sentence>"
}}

No markdown. No explanation.
"""


def _ontology_key(skill_a, skill_b):
    a = _skill_key(skill_a)
    b = _skill_key(skill_b)
    return "::".join(sorted([a, b]))


def get_ontology_relationship(skill_a, skill_b):
    """
    Ask LLM whether two skills are conceptually related.

    Returns:
        {
          "related": bool,
          "relationship": str,
          "strength": float,
          "reason": str
        }
    """
    if not skill_a or not skill_b:
        return {
            "related": False,
            "relationship": "unrelated",
            "strength": 0.0,
            "reason": "One skill is empty"
        }

    key = _ontology_key(skill_a, skill_b)

    if key in _ontology_cache:
        return _ontology_cache[key]

    prompt = ONTOLOGY_PROMPT.format(
        skill_a=str(skill_a).strip(),
        skill_b=str(skill_b).strip()
    )

    result = call_llm_json(prompt, expected_type=dict)

    if result is None:
        result = {
            "related": False,
            "relationship": "unrelated",
            "strength": 0.0,
            "reason": "LLM unavailable"
        }

    try:
        strength = float(result.get("strength", 0.0))
    except Exception:
        strength = 0.0

    strength = max(0.0, min(1.0, strength))

    clean_result = {
        "related": bool(result.get("related", False)),
        "relationship": str(result.get("relationship", "unrelated")),
        "strength": strength,
        "reason": str(result.get("reason", "")).strip()
    }

    _ontology_cache[key] = clean_result
    return clean_result


def clear_llm_caches():
    """
    Clear in-memory LLM caches.
    Useful during development.
    """
    global _normalization_cache, _jd_cache, _ontology_cache

    _normalization_cache = {}
    _jd_cache = {}
    _ontology_cache = {}