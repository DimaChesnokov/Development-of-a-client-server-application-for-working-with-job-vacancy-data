import json
import time
from pathlib import Path
from typing import Any

from kafka import KafkaProducer


RAW_FILE_PATH = Path("data/raw/vacancies_20260414_163404.json")
TOPIC_NAME = "vacancies_raw"
BATCH_SIZE = 100


def read_raw_vacancies() -> list[dict[str, Any]]:
    if not RAW_FILE_PATH.exists():
        raise FileNotFoundError(f"RAW файл не найден: {RAW_FILE_PATH.resolve()}")

    with open(RAW_FILE_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Ожидался JSON-массив вакансий.")

    return data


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
    vacancies = read_raw_vacancies()
    producer = create_producer()

    total_batches = 0
    total_records = 0

    for batch_number, batch in enumerate(split_batches(vacancies, BATCH_SIZE), start=1):
        message = {
            "batch_number": batch_number,
            "batch_size": len(batch),
            "records": batch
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

    print("Готово.")
    print(f"Всего batch: {total_batches}")
    print(f"Всего записей: {total_records}")


if __name__ == "__main__":
    main()