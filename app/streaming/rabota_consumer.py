import json
from datetime import datetime
from typing import Any

from kafka import KafkaConsumer

from app.db import get_connection


TOPIC_NAME = "rabota_vacancies_raw"


def create_consumer() -> KafkaConsumer:
    return KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers="localhost:9092",
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        group_id="rabota_loader_group",
        value_deserializer=lambda message: json.loads(message.decode("utf-8"))
    )


def save_vacancy_to_db(vacancy: dict[str, Any]) -> None:
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            external_id = vacancy.get("external_id")
            vacancy_id = external_id or f"rabota_{datetime.now().timestamp()}"

            cursor.execute(
                """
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
                    job_score,
                    source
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
                    %(job_score)s,
                    %(source)s
                )
                ON CONFLICT (vacancy_id) DO NOTHING
                """,
                {
                    "vacancy_id": vacancy_id,
                    "title": vacancy.get("title") or "Без названия",
                    "company_name": vacancy.get("company_name"),
                    "area": vacancy.get("area"),
                    "salary_from": vacancy.get("salary_from"),
                    "salary_to": vacancy.get("salary_to"),
                    "currency": vacancy.get("currency"),
                    "experience": vacancy.get("experience"),
                    "employment": vacancy.get("employment"),
                    "schedule": vacancy.get("schedule"),
                    "url": vacancy.get("url"),
                    "published_at": None,
                    "description": vacancy.get("description"),
                    "skills": json.dumps(vacancy.get("skills") or [], ensure_ascii=False),
                    "raw_data": json.dumps(vacancy.get("raw_data") or vacancy, ensure_ascii=False),
                    "job_score": None,
                    "source": vacancy.get("source") or "rabota.ru",
                }
            )

        connection.commit()

    finally:
        connection.close()


def save_batch_to_db(records: list[dict[str, Any]]) -> int:
    saved_count = 0

    for vacancy in records:
        save_vacancy_to_db(vacancy)
        saved_count += 1

    return saved_count


def main() -> None:
    consumer = create_consumer()

    print(f"Rabota consumer запущен. Topic: {TOPIC_NAME}")

    for message in consumer:
        value = message.value

        batch_number = value.get("batch_number")
        records = value.get("records", [])

        if not isinstance(records, list):
            print(f"Некорректный batch #{batch_number}")
            continue

        saved_count = save_batch_to_db(records)

        print(
            f"Прочитан batch #{batch_number}. "
            f"Получено: {len(records)}, сохранено в БД: {saved_count}"
        )


if __name__ == "__main__":
    main()