from pathlib import Path
from decimal import Decimal, InvalidOperation

import pandas as pd

from app.db import (
    get_vacancies,
    get_vacancy_stats,
    get_top_regions,
    get_top_companies,
)


DATA_DIR = Path("data")
CLEANED_DIR = DATA_DIR / "cleaned"
ENRICHED_DIR = DATA_DIR / "enriched"
AGGREGATED_DIR = DATA_DIR / "aggregated"


def to_number(value) -> float:
    if value is None or value == "":
        return 0.0

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, Decimal):
        return float(value)

    try:
        return float(str(value).replace(" ", "").replace(",", "."))
    except (ValueError, InvalidOperation):
        return 0.0


def get_salary_avg(row: pd.Series) -> float:
    salary_from = to_number(row.get("salary_from"))
    salary_to = to_number(row.get("salary_to"))

    if salary_from > 0 and salary_to > 0:
        return round((salary_from + salary_to) / 2, 2)

    if salary_from > 0:
        return salary_from

    if salary_to > 0:
        return salary_to

    return 0.0


def get_salary_category(avg_salary: float) -> str:
    if avg_salary == 0:
        return "Не указана"
    if avg_salary < 100000:
        return "Низкая"
    if avg_salary < 200000:
        return "Средняя"
    return "Высокая"


def get_experience_level(experience: str | None) -> str:
    text = str(experience or "").lower()

    if "нет опыта" in text:
        return "Junior / без опыта"
    if "1" in text or "3" in text:
        return "Middle"
    if "6" in text:
        return "Senior"
    return "Не определено"


def calculate_job_score(row: pd.Series) -> float:
    score = 0.0

    avg_salary = to_number(row.get("salary_avg"))
    if avg_salary > 0:
        score += min(avg_salary / 200000, 1) * 50

    experience_level = str(row.get("experience_level") or "").lower()
    if "junior" in experience_level:
        score += 30
    elif "middle" in experience_level:
        score += 20
    else:
        score += 10

    skills_count = to_number(row.get("skills_count"))
    score += min(skills_count * 4, 20)

    return round(score, 2)


def prepare_dirs() -> None:
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    ENRICHED_DIR.mkdir(parents=True, exist_ok=True)
    AGGREGATED_DIR.mkdir(parents=True, exist_ok=True)


def build_cleaned_dataframe(vacancies: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(vacancies)

    if df.empty:
        return df

    needed_columns = [
        "id",
        "vacancy_id",
        "title",
        "company_name",
        "area",
        "salary_from",
        "salary_to",
        "currency",
        "experience",
        "employment",
        "schedule",
        "url",
        "skills",
    ]

    existing_columns = [col for col in needed_columns if col in df.columns]
    df = df[existing_columns].copy()

    text_columns = [
        "title",
        "company_name",
        "area",
        "currency",
        "experience",
        "employment",
        "schedule",
        "url",
    ]

    for column in text_columns:
        if column in df.columns:
            df[column] = df[column].fillna("").astype(str).str.strip()

    if "salary_from" in df.columns:
        df["salary_from"] = df["salary_from"].apply(to_number)

    if "salary_to" in df.columns:
        df["salary_to"] = df["salary_to"].apply(to_number)

    return df


def build_enriched_dataframe(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    if cleaned_df.empty:
        return cleaned_df

    df = cleaned_df.copy()

    df["salary_avg"] = df.apply(get_salary_avg, axis=1)
    df["salary_category"] = df["salary_avg"].apply(get_salary_category)
    df["experience_level"] = df["experience"].apply(get_experience_level)

    df["has_salary"] = df["salary_avg"] > 0
    df["has_area"] = df["area"].astype(str).str.len() > 0

    def count_skills(value) -> int:
        if isinstance(value, list):
            return len(value)
        if value is None or value == "":
            return 0
        return 1

    df["skills_count"] = df["skills"].apply(count_skills)
    df["job_score"] = df.apply(calculate_job_score, axis=1)

    return df


def export_all_layers() -> dict:
    prepare_dirs()

    vacancies = get_vacancies(limit=100000)
    cleaned_df = build_cleaned_dataframe(vacancies)
    enriched_df = build_enriched_dataframe(cleaned_df)

    cleaned_path = CLEANED_DIR / "vacancies_cleaned.xlsx"
    enriched_path = ENRICHED_DIR / "vacancies_enriched.xlsx"
    aggregated_path = AGGREGATED_DIR / "vacancy_analytics.xlsx"

    cleaned_df.to_excel(cleaned_path, index=False)
    enriched_df.to_excel(enriched_path, index=False)

    stats = get_vacancy_stats()
    top_regions = get_top_regions(limit=20)
    top_companies = get_top_companies(limit=20)

    stats_df = pd.DataFrame([stats])
    regions_df = pd.DataFrame(top_regions)
    companies_df = pd.DataFrame(top_companies)

    if not enriched_df.empty:
        top_vacancies_df = enriched_df.sort_values(
            "job_score",
            ascending=False
        ).head(50)
    else:
        top_vacancies_df = pd.DataFrame()

    with pd.ExcelWriter(aggregated_path, engine="openpyxl") as writer:
        stats_df.to_excel(writer, sheet_name="quality_stats", index=False)
        regions_df.to_excel(writer, sheet_name="top_regions", index=False)
        companies_df.to_excel(writer, sheet_name="top_companies", index=False)
        top_vacancies_df.to_excel(writer, sheet_name="top_vacancies", index=False)

    return {
        "status": "success",
        "cleaned_file": str(cleaned_path),
        "enriched_file": str(enriched_path),
        "aggregated_file": str(aggregated_path),
        "rows": len(cleaned_df),
    }