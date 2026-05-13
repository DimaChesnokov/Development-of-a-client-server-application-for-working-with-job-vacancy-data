from fastapi import FastAPI

from app.db import init_db
from app.backend.api import router


app = FastAPI(title="Vacancy Analytics API")


@app.on_event("startup")
def startup_event() -> None:
    init_db()


app.include_router(router)