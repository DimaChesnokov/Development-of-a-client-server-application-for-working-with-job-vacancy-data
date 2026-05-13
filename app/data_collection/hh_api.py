from typing import Any

import requests

from app.config import settings


class HHAPIClient:
    def __init__(self) -> None:
        self.base_url = settings.hh_base_url
        self.per_page = settings.hh_per_page
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "VacancyAnalyticsApp/1.0 (educational project)",
                "Accept": "application/json",
                "HH-User-Agent": "VacancyAnalyticsApp/1.0 (educational project)"
            }
        )

    def search_vacancies(
        self,
        query: str,
        area: int | None = None,
        page: int = 0,
        per_page: int | None = None
    ) -> dict[str, Any]:
        url = f"{self.base_url}/vacancies"

        params = {
            "text": query,
            "page": page,
            "per_page": per_page or self.per_page,
        }

        if area is not None and area > 0:
            params["area"] = area

        response = self.session.get(url, params=params, timeout=20)
        response.raise_for_status()
        return response.json()

    def get_vacancy_details(self, vacancy_id: str) -> dict[str, Any]:
        url = f"{self.base_url}/vacancies/{vacancy_id}"
        response = self.session.get(url, timeout=20)
        response.raise_for_status()
        return response.json()