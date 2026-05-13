import json
import time
from typing import Any

from kafka import KafkaProducer

from app.data_collection.rabota_scraper import fetch_pages


TOPIC_NAME = "rabota_vacancies_raw"
BATCH_SIZE = 50


def split_batches(data: list[dict[str, Any]], batch_size: int):
    for index in range(0, len(data), batch_size):
        yield data[index:index + batch_size]


def create_producer() -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda value: json.dumps(
            value,
            ensure_ascii=False
        ).encode("utf-8")
    )


def main() -> None:
    query = "python"
    pages = 2

    print(f"Получение вакансий с Работа.ру: query={query}, pages={pages}")

    vacancies = fetch_pages(query=query, pages=pages)

    print(f"Получено вакансий: {len(vacancies)}")

    if not vacancies:
        print("Вакансии не найдены. Возможно, нужно поправить HTML-селекторы.")
        return

    producer = create_producer()

    total_batches = 0
    total_records = 0

    for batch_number, batch in enumerate(split_batches(vacancies, BATCH_SIZE), start=1):
        message = {
            "source": "rabota.ru",
            "batch_number": batch_number,
            "batch_size": len(batch),
            "records": batch,
        }

        producer.send(TOPIC_NAME, value=message)
        producer.flush()

        total_batches += 1
        total_records += len(batch)

        print(
            f"Отправлен batch #{batch_number}: "
            f"{len(batch)} вакансий в topic {TOPIC_NAME}"
        )

        time.sleep(0.2)

    producer.close()

    print("Producer завершил работу.")
    print(f"Всего batch: {total_batches}")
    print(f"Всего записей: {total_records}")


if __name__ == "__main__":
    main()