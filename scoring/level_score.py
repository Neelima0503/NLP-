def level_to_number(level):
    level_map = {
        "L1": 1,
        "L2": 2,
        "L3": 3,
        "L4": 4,
        "L5": 5,
        "L6": 6,
        "L7": 7
    }

    return level_map.get(str(level).upper().strip(), 0)


def calculate_level_score(employee_level, required_level):
    emp_level_num = level_to_number(employee_level)
    req_level_num = level_to_number(required_level)

    if emp_level_num == 0 or req_level_num == 0:
        return 0

    difference = abs(emp_level_num - req_level_num)

    score = max(0, 1 - (difference / 6)) * 100

    return round(score, 2) 