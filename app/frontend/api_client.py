import requests


BASE_URL = "http://127.0.0.1:8010"

session = requests.Session()
session.trust_env = False   # не брать proxy из окружения


def healthcheck() -> dict:
    response = session.get(f"{BASE_URL}/health", timeout=10)
    response.raise_for_status()
    return response.json()


def load_vacancies(query: str, area: int | None, pages: int) -> dict:
    payload = {
        "query": query,
        "area": area,
        "pages": pages
    }
    response = session.post(
        f"{BASE_URL}/vacancies/load",
        json=payload,
        timeout=120
    )
    response.raise_for_status()
    return response.json()


def get_vacancies(limit: int = 50, source: str | None = None) -> list[dict]:
    params = {"limit": limit}

    if source and source != "Все":
        params["source"] = source

    response = session.get(
        f"{BASE_URL}/vacancies",
        params=params,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def get_vacancy_stats() -> dict:
    response = session.get(f"{BASE_URL}/vacancies/stats", timeout=20)
    response.raise_for_status()
    return response.json()


def get_top_regions(limit: int = 10) -> list[dict]:
    response = session.get(
        f"{BASE_URL}/vacancies/top-regions",
        params={"limit": limit},
        timeout=20
    )
    response.raise_for_status()
    return response.json()


def get_top_companies(limit: int = 10) -> list[dict]:
    response = session.get(
        f"{BASE_URL}/vacancies/top-companies",
        params={"limit": limit},
        timeout=20
    )
    response.raise_for_status()
    return response.json()

def export_layers() -> dict:
    response = session.post(
        f"{BASE_URL}/exports/layers",
        timeout=120
    )
    response.raise_for_status()
    return response.json()



def train_model() -> dict:
    response = session.post(
        f"{BASE_URL}/ml/train",
        timeout=300
    )
    response.raise_for_status()
    return response.json()


def predict_salary(
    title: str,
    area: str,
    experience: str,
    employment: str,
    schedule: str
) -> dict:
    payload = {
        "title": title,
        "area": area,
        "experience": experience,
        "employment": employment,
        "schedule": schedule,
    }

    response = session.post(
        f"{BASE_URL}/ml/predict",
        json=payload,
        timeout=60
    )
    response.raise_for_status()
    return response.json()


#список стоп слов
