import re


def extract_years(value, mode="employee"):
    """
    Extract years of experience from different formats.

    Examples:
        5               -> 5.0
        "5 years"       -> 5.0
        "5+ years"      -> 5.0
        "3-5 years"     -> 5.0 for employee, 3.0 for required
        "3 to 5 years"  -> 5.0 for employee, 3.0 for required
    """
    if value is None:
        return 0.0

    text = str(value).strip().lower()

    if not text or text in {"nan", "none", "null"}:
        return 0.0

    numbers = re.findall(r"\d+(?:\.\d+)?", text)

    if not numbers:
        return 0.0

    values = [float(num) for num in numbers]

    if len(values) == 1:
        return values[0]

    if mode == "required":
        return min(values)

    return max(values)


def calculate_experience_score(employee_exp, required_exp):
    """
    Calculate experience score from 0 to 100.

    Rule:
        If required experience is empty/zero, score = 100.
        If employee experience >= required, score = 100.
        Otherwise score is proportional.
    """
    employee_years = extract_years(employee_exp, mode="employee")
    required_years = extract_years(required_exp, mode="required")

    if required_years <= 0:
        return 100.0

    if employee_years <= 0:
        return 0.0

    score = min(1.0, employee_years / required_years) * 100

    return round(score, 2)