def calculate_job_score(vacancy: dict) -> float:
    score = 0

    # 1. Зарплата
    salary_from = vacancy.get("salary_from") or 0
    if salary_from:
        score += min(salary_from / 200000, 1) * 50  # максимум 50 баллов

    # 2. Опыт (чем меньше — тем лучше)
    experience = vacancy.get("experience", "")
    if "нет опыта" in experience.lower():
        score += 30
    elif "1" in experience:
        score += 20
    else:
        score += 10

    # 3. Навыки
    skills = vacancy.get("skills", [])
    score += min(len(skills) * 5, 20)

    return round(score, 2)