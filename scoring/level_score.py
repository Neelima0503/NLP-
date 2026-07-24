import re


def level_to_number(level):
    """
    Convert level text into number.

    Examples:
        L1      -> 1
        L2      -> 2
        Level 3 -> 3
        4       -> 4
    """
    if level is None:
        return 0

    text = str(level).strip().upper()

    if not text:
        return 0

    match = re.search(r"\d+", text)

    if not match:
        return 0

    return int(match.group(0))


def is_exact_level_match(employee_level, job_level):
    """
    Level is a hard filter.

    Returns True only when employee level equals job level.
    If either level is missing/unreadable, returns True to avoid accidental exclusion.
    """
    emp_num = level_to_number(employee_level)
    job_num = level_to_number(job_level)

    if emp_num == 0 or job_num == 0:
        return True

    return emp_num == job_num
