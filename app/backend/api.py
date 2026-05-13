from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.processing.export_layers import export_all_layers

from app.ml.train import train_salary_model
from app.ml.predict import predict_salary

from app.data_collection.loader import load_vacancies_to_db
from app.db import (
    get_vacancies,
    get_vacancy_stats,
    get_top_regions,
    get_top_companies,
)

router = APIRouter()


class LoadVacanciesRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Поисковый запрос")
    area: int | None = Field(default=None, description="ID региона hh.ru")
    pages: int = Field(default=1, ge=1, le=5, description="Количество страниц")


class PredictSalaryRequest(BaseModel):
    title: str = Field(..., min_length=1)
    area: str = Field(..., min_length=1)
    experience: str = Field(..., min_length=1)
    employment: str = Field(default="Полная занятость")
    schedule: str = Field(default="Полный день")

@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/vacancies/load")
def load_vacancies(request: LoadVacanciesRequest) -> dict[str, int | str]:
    try:
        count = load_vacancies_to_db(
            query=request.query,
            area=request.area,
            pages=request.pages
        )
        return {
            "status": "success",
            "loaded_count": count
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.get("/vacancies")
def list_vacancies(limit: int = 20, source: str | None = None) -> list[dict]:
    try:
        return get_vacancies(limit=limit, source=source)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error

@router.get("/vacancies/stats")
def vacancy_stats() -> dict:
    try:
        return get_vacancy_stats()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.get("/vacancies/top-regions")
def vacancy_top_regions(limit: int = 10) -> list[dict]:
    try:
        return get_top_regions(limit=limit)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.get("/vacancies/top-companies")
def vacancy_top_companies(limit: int = 10) -> list[dict]:
    try:
        return get_top_companies(limit=limit)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
    

@router.post("/exports/layers")
def export_layers() -> dict:
    try:
        return export_all_layers()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
    
    

@router.post("/ml/train")
def train_model() -> dict:
    try:
        return train_salary_model()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.post("/ml/predict")
def predict_salary_endpoint(request: PredictSalaryRequest) -> dict:
    try:
        salary = predict_salary(
            title=request.title,
            area=request.area,
            experience=request.experience,
            employment=request.employment,
            schedule=request.schedule
        )

        return {
            "predicted_salary": salary
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error