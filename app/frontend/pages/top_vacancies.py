from pathlib import Path
import sys
from decimal import Decimal, InvalidOperation

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.frontend.api_client import get_vacancies


def to_number(value) -> float:
    if value is None or value == "":
        return 0.0

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, Decimal):
        return float(value)

    try:
        value_str = str(value).replace(" ", "").replace(",", ".")
        return float(value_str)
    except (ValueError, InvalidOperation):
        return 0.0


def calculate_job_score(row: pd.Series) -> float:
    score = 0.0

    salary_from = to_number(row.get("salary_from"))
    salary_to = to_number(row.get("salary_to"))

    avg_salary = 0.0
    if salary_from > 0 and salary_to > 0:
        avg_salary = (salary_from + salary_to) / 2
    elif salary_from > 0:
        avg_salary = salary_from
    elif salary_to > 0:
        avg_salary = salary_to

    # Зарплата даёт максимум 50 баллов
    if avg_salary > 0:
        score += min(avg_salary / 200000, 1) * 50

    # Опыт: легче попасть без опыта или с небольшим опытом
    experience = str(row.get("experience") or "").lower()
    if "нет опыта" in experience:
        score += 30
    elif "1" in experience or "3" in experience:
        score += 20
    else:
        score += 10

    # Навыки дают максимум 20 баллов
    skills = row.get("skills") or []
    if isinstance(skills, list):
        score += min(len(skills) * 4, 20)

    return round(score, 2)


st.title("Лучшие вакансии")

source = st.selectbox(
    "Источник данных",
    [
        "hh.ru",
        "rabota.ru",
        "Все"
    ]
)

limit = st.slider(
    "Сколько вакансий загрузить",
    min_value=10,
    max_value=200,
    value=50,
    step=10
)

try:
    vacancies = get_vacancies(
        limit=limit,
        source=None if source == "Все" else source
    )

    if not vacancies:
        st.warning("Нет вакансий по выбранному источнику.")
    else:
        df = pd.DataFrame(vacancies)

        df["job_score_calc"] = df.apply(calculate_job_score, axis=1)
        df = df.sort_values("job_score_calc", ascending=False)

        st.subheader(f"Топ вакансий по расчетному Job Score. Источник: {source}")

        show_columns = [
            "title",
            "company_name",
            "area",
            "salary_from",
            "salary_to",
            "currency",
            "experience",
            "job_score_calc",
            "url"
        ]

        show_columns = [column for column in show_columns if column in df.columns]

        st.dataframe(df[show_columns], use_container_width=True)

except Exception as error:
    st.error(f"Ошибка: {error}")