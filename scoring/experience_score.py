def calculate_experience_score(employee_exp, required_exp):
    try:
        employee_exp = float(employee_exp)
        required_exp = float(required_exp)

        if required_exp == 0:
            return 100

        score = min(1, employee_exp / required_exp) * 100
        return round(score, 2)

    except Exception:
        return 0