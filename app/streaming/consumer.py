import json
from typing import Any

from kafka import KafkaConsumer

from app.data_collection.loader import prepare_vacancy_record
from app.db import insert_vacancy


TOPIC_NAME = "vacancies_raw"


def create_consumer() -> KafkaConsumer:
    return KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers="localhost:9092",
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        group_id="vacancy_loader_group",
        value_deserializer=lambda message: json.loads(message.decode("utf-8"))
    )


def save_batch_to_db(records: list[dict[str, Any]]) -> int:
    saved_count = 0

    for vacancy_item in records:
        record = prepare_vacancy_record(vacancy_item)

        if not record.get("vacancy_id"):
            continue

        insert_vacancy(record)
        saved_count += 1

    return saved_count


def main() -> None:
    consumer = create_consumer()

    print(f"Consumer запущен. Ожидание сообщений из topic: {TOPIC_NAME}")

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