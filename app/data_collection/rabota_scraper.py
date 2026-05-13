import re
from typing import Any

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.rabota.ru/vacancy"


def clean_text(value: str | None) -> str | None:
    if not value:
        return None

    value = re.sub(r"\s+", " ", value).strip()
    return value if value else None


def parse_salary(text: str | None) -> tuple[int | None, int | None, str | None]:
    if not text:
        return None, None, None

    text = clean_text(text) or ""
    numbers = re.findall(r"\d[\d\s]*", text)
    numbers = [int(number.replace(" ", "")) for number in numbers]

    currency = None
    if "руб" in text.lower() or "₽" in text:
        currency = "RUR"

    if "от" in text.lower() and numbers:
        return numbers[0], None, currency

    if "до" in text.lower() and numbers:
        return None, numbers[0], currency

    if len(numbers) >= 2:
        return numbers[0], numbers[1], currency

    if len(numbers) == 1:
        return numbers[0], None, currency

    return None, None, currency


def extract_vacancy_url(card: Any) -> str | None:
    link = card.find("a", href=True)
    if not link:
        return None

    href = link.get("href")
    if not href:
        return None

    if href.startswith("http"):
        return href

    return f"https://www.rabota.ru{href}"


def fetch_rabota_vacancies(
    query: str = "python",
    page: int = 1
) -> list[dict[str, Any]]:
    params = {
        "query": query,
        "page": page,
    }

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    response = requests.get(
        BASE_URL,
        params=params,
        headers=headers,
        timeout=30
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    cards = soup.find_all("article")

    if not cards:
        cards = soup.find_all("div", attrs={"data-qa": re.compile("vacancy", re.I)})

    vacancies = []

    for index, card in enumerate(cards, start=1):
        text = clean_text(card.get_text(" ", strip=True))

        if not text:
            continue

        title_tag = card.find(["h1", "h2", "h3"])
        title = clean_text(title_tag.get_text(" ", strip=True)) if title_tag else None

        if not title:
            link = card.find("a")
            title = clean_text(link.get_text(" ", strip=True)) if link else None

        url = extract_vacancy_url(card)

        salary_from, salary_to, currency = parse_salary(text)

        vacancy = {
            "external_id": f"rabota_{page}_{index}",
            "title": title or "Вакансия с Работа.ру",
            "company_name": None,
            "area": None,
            "salary_from": salary_from,
            "salary_to": salary_to,
            "currency": currency,
            "experience": None,
            "employment": None,
            "schedule": None,
            "url": url,
            "description": text,
            "skills": [],
            "source": "rabota.ru",
            "raw_data": {
                "source": "rabota.ru",
                "page": page,
                "text": text,
                "url": url,
            },
        }

        vacancies.append(vacancy)

    return vacancies


def fetch_pages(
    query: str = "python",
    pages: int = 1
) -> list[dict[str, Any]]:
    result = []

    for page in range(1, pages + 1):
        page_vacancies = fetch_rabota_vacancies(query=query, page=page)
        result.extend(page_vacancies)

    return result