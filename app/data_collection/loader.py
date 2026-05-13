import json
from datetime import datetime
from pathlib import Path
from typing import Any

from app.db import insert_vacancy


RAW_FILE_PATH = Path("data/raw/vacancies_20260414_163404.json")


def parse_published_at(value: str | None) -> datetime | None:
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        return None


def extract_skills(vacancy_item: dict[str, Any]) -> list[str]:
    skills = []

    key_skills = vacancy_item.get("key_skills")
    if isinstance(key_skills, list) and key_skills:
        for item in key_skills:
            name = item.get("name")
            if name:
                skills.append(name)

    snippet = vacancy_item.get("snippet") or {}
    requirement = snippet.get("requirement")
    responsibility = snippet.get("responsibility")

    if requirement:
        skills.append(requirement)

    if responsibility:
        skills.append(responsibility)

    return skills


def clean_text(value: Any) -> str | None:
    if value is None:
        return None

    if not isinstance(value, str):
        value = str(value)

    value = value.strip()
    return value if value else None


def prepare_vacancy_record(vacancy_item: dict[str, Any]) -> dict[str, Any]:
    salary = vacancy_item.get("salary") or {}
    employer = vacancy_item.get("employer") or {}
    area = vacancy_item.get("area") or {}
    experience = vacancy_item.get("experience") or {}
    employment = vacancy_item.get("employment") or {}
    schedule = vacancy_item.get("schedule") or {}

    return {
        "vacancy_id": str(vacancy_item.get("id")),
        "title": clean_text(vacancy_item.get("name")) or "Без названия",
        "company_name": clean_text(employer.get("name")),
        "area": clean_text(area.get("name")),
        "salary_from": salary.get("from"),
        "salary_to": salary.get("to"),
        "currency": clean_text(salary.get("currency")),
        "experience": clean_text(experience.get("name")),
        "employment": clean_text(employment.get("name")),
        "schedule": clean_text(schedule.get("name")),
        "url": clean_text(vacancy_item.get("alternate_url")),
        "published_at": parse_published_at(vacancy_item.get("published_at")),
        "description": None,
        "skills": extract_skills(vacancy_item),
        "raw_data": vacancy_item,
        "job_score": None,
    }


def load_vacancies_to_db(
    query: str,
    area: int | None = None,
    pages: int = 1
) -> int:
    if not RAW_FILE_PATH.exists():
        raise FileNotFoundError(f"Файл не найден: {RAW_FILE_PATH.resolve()}")

    with open(RAW_FILE_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Ожидался JSON-массив вакансий.")

    saved_count = 0

    for vacancy_item in data:
        record = prepare_vacancy_record(vacancy_item)

        if not record["vacancy_id"]:
            continue

        insert_vacancy(record)
        saved_count += 1

    return saved_count