from typing import Any

import psycopg2
from psycopg2.extras import Json, RealDictCursor

from app.config import settings


def get_connection():
    return psycopg2.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
        cursor_factory=RealDictCursor
    )


def init_db() -> None:
    create_table_query = """
    CREATE TABLE IF NOT EXISTS vacancies (
        id SERIAL PRIMARY KEY,
        vacancy_id VARCHAR(50) UNIQUE NOT NULL,
        title TEXT NOT NULL,
        company_name TEXT,
        area TEXT,
        salary_from NUMERIC,
        salary_to NUMERIC,
        currency VARCHAR(10),
        experience TEXT,
        employment TEXT,
        schedule TEXT,
        url TEXT,
        published_at TIMESTAMP,
        description TEXT,
        skills JSONB,
        raw_data JSONB,
        job_score NUMERIC,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(create_table_query)
    finally:
        connection.close()


def insert_vacancy(vacancy: dict[str, Any]) -> None:
    insert_query = """
    INSERT INTO vacancies (
        vacancy_id,
        title,
        company_name,
        area,
        salary_from,
        salary_to,
        currency,
        experience,
        employment,
        schedule,
        url,
        published_at,
        description,
        skills,
        raw_data,
        job_score
    )
    VALUES (
        %(vacancy_id)s,
        %(title)s,
        %(company_name)s,
        %(area)s,
        %(salary_from)s,
        %(salary_to)s,
        %(currency)s,
        %(experience)s,
        %(employment)s,
        %(schedule)s,
        %(url)s,
        %(published_at)s,
        %(description)s,
        %(skills)s,
        %(raw_data)s,
        %(job_score)s
    )
    ON CONFLICT (vacancy_id) DO NOTHING;
    """

    prepared_vacancy = vacancy.copy()
    prepared_vacancy["skills"] = Json(prepared_vacancy.get("skills", []))
    prepared_vacancy["raw_data"] = Json(prepared_vacancy.get("raw_data", {}))

    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(insert_query, prepared_vacancy)
    finally:
        connection.close()


def get_vacancies(limit: int = 50, source: str | None = None) -> list[dict]:
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            if source:
                cursor.execute(
                    """
                    SELECT
                        id,
                        vacancy_id,
                        title,
                        company_name,
                        area,
                        salary_from,
                        salary_to,
                        currency,
                        experience,
                        employment,
                        schedule,
                        url,
                        source,
                        created_at
                    FROM vacancies
                    WHERE source = %s
                    ORDER BY id DESC
                    LIMIT %s
                    """,
                    (source, limit)
                )
            else:
                cursor.execute(
                    """
                    SELECT
                        id,
                        vacancy_id,
                        title,
                        company_name,
                        area,
                        salary_from,
                        salary_to,
                        currency,
                        experience,
                        employment,
                        schedule,
                        url,
                        source,
                        created_at
                    FROM vacancies
                    ORDER BY id DESC
                    LIMIT %s
                    """,
                    (limit,)
                )

            return cursor.fetchall()

    finally:
        connection.close()

def get_vacancy_stats() -> dict[str, Any]:
    query = """
    SELECT
        COUNT(*) AS total_count,
        COUNT(*) FILTER (WHERE salary_from IS NULL AND salary_to IS NULL) AS without_salary,
        COUNT(*) FILTER (WHERE area IS NULL OR area = '') AS without_area,
        COUNT(*) FILTER (WHERE experience IS NULL OR experience = '') AS without_experience,
        COUNT(*) FILTER (WHERE skills IS NULL OR skills = '[]'::jsonb) AS without_skills
    FROM vacancies;
    """

    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(query)
                row = cursor.fetchone()
                return dict(row) if row else {}
    finally:
        connection.close()


def get_top_regions(limit: int = 10) -> list[dict[str, Any]]:
    query = """
    SELECT area, COUNT(*) AS vacancy_count
    FROM vacancies
    WHERE area IS NOT NULL AND area <> ''
    GROUP BY area
    ORDER BY vacancy_count DESC
    LIMIT %s;
    """

    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(query, (limit,))
                return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_top_companies(limit: int = 10) -> list[dict[str, Any]]:
    query = """
    SELECT company_name, COUNT(*) AS vacancy_count
    FROM vacancies
    WHERE company_name IS NOT NULL AND company_name <> ''
    GROUP BY company_name
    ORDER BY vacancy_count DESC
    LIMIT %s;
    """

    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(query, (limit,))
                return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()