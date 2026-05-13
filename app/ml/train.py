import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.db import get_vacancies


MODELS_DIR = Path("data/models")
MODELS_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODELS_DIR / "salary_model.pkl"
METRICS_PATH = MODELS_DIR / "train_metrics.json"
PREDICTIONS_PATH = MODELS_DIR / "predictions.xlsx"
MODEL_COMPARISON_PATH = MODELS_DIR / "model_comparison.xlsx"


RATES = {
    "RUR": 1.0,
    "RUB": 1.0,
    "USD": 90.0,
    "EUR": 100.0,
    "KZT": 0.2,
    "UZS": 0.007,
}


def to_number(value: Any) -> float:
    if value is None or value == "":
        return 0.0

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, Decimal):
        return float(value)

    try:
        value_str = str(value).replace(" ", "").replace(",", ".")
        return float(value_str)
    except (ValueError, InvalidOperation):
        return 0.0


def skills_to_text(value: Any) -> str:
    if value is None:
        return ""

    if isinstance(value, list):
        return " ".join(str(item) for item in value if item)

    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return " ".join(str(item) for item in parsed if item)
        except json.JSONDecodeError:
            return value

    return str(value)


def get_salary_avg(row: pd.Series) -> float:
    salary_from = to_number(row.get("salary_from"))
    salary_to = to_number(row.get("salary_to"))
    currency = str(row.get("currency") or "").upper()

    if currency not in RATES:
        return 0.0

    values = []

    if salary_from > 0:
        values.append(salary_from)

    if salary_to > 0:
        values.append(salary_to)

    if not values:
        return 0.0

    avg_salary = sum(values) / len(values)

    return avg_salary * RATES[currency]


def prepare_dataframe() -> pd.DataFrame:
    vacancies = get_vacancies(limit=100000)

    if not vacancies:
        raise ValueError("В базе нет вакансий для обучения.")

    df = pd.DataFrame(vacancies)

    required_columns = [
        "title",
        "skills",
        "area",
        "experience",
        "employment",
        "schedule",
        "salary_from",
        "salary_to",
        "currency",
    ]

    for column in required_columns:
        if column not in df.columns:
            df[column] = None

    df["salary_avg"] = df.apply(get_salary_avg, axis=1)

    # Убираем вакансии без зарплаты
    df = df[df["salary_avg"] > 0].copy()

    # Убираем выбросы
    df = df[(df["salary_avg"] >= 30000) & (df["salary_avg"] <= 500000)].copy()

    if df.empty:
        raise ValueError("После очистки не осталось данных для обучения.")

    df["title"] = df["title"].fillna("")
    df["skills_text"] = df["skills"].apply(skills_to_text)

    df["area"] = df["area"].fillna("Не указано")
    df["experience"] = df["experience"].fillna("Не указано")
    df["employment"] = df["employment"].fillna("Не указано")
    df["schedule"] = df["schedule"].fillna("Не указано")

    # Текстовый признак: только название вакансии + навыки
    # Описание вакансии специально не добавляется, чтобы убрать рекламу и лишний текст
    df["text_features"] = (
        df["title"].fillna("") + " " +
        df["skills_text"].fillna("")
    )

    return df


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            (
                "text",
                TfidfVectorizer(
                    max_features=1000,
                    lowercase=True
                ),
                "text_features"
            ),
            (
                "cat",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
                [
                    "area",
                    "experience",
                    "employment",
                    "schedule"
                ]
            )
        ]
    )


def build_model_pipeline(model) -> Pipeline:
    return Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            ("regressor", model)
        ]
    )


def evaluate_model(
    model_name: str,
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series
) -> dict[str, Any]:
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    return {
        "model_name": model_name,
        "pipeline": pipeline,
        "mae": round(float(mae), 2),
        "r2": round(float(r2), 4),
        "predictions": predictions
    }


def train_salary_model() -> dict[str, Any]:
    df = prepare_dataframe()

    feature_columns = [
        "text_features",
        "area",
        "experience",
        "employment",
        "schedule"
    ]

    X = df[feature_columns]
    y = df["salary_avg"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    models = [
        (
            "RandomForestRegressor",
            RandomForestRegressor(
                n_estimators=150,
                random_state=42,
                n_jobs=-1
            )
        ),
        (
            "Ridge",
            Ridge(
                alpha=1.0,
                random_state=42
            )
        )
    ]

    results = []

    for model_name, model in models:
        pipeline = build_model_pipeline(model)

        result = evaluate_model(
            model_name=model_name,
            pipeline=pipeline,
            X_train=X_train,
            X_test=X_test,
            y_train=y_train,
            y_test=y_test
        )

        results.append(result)

    # Основной критерий выбора — минимальный MAE
    best_result = sorted(
        results,
        key=lambda item: (item["mae"], -item["r2"])
    )[0]

    best_model_name = best_result["model_name"]
    best_pipeline = best_result["pipeline"]

    joblib.dump(best_pipeline, MODEL_PATH)

    comparison_rows = []

    for result in results:
        comparison_rows.append(
            {
                "model_name": result["model_name"],
                "mae": result["mae"],
                "r2": result["r2"]
            }
        )

    comparison_df = pd.DataFrame(comparison_rows)

    predictions_df = X_test.copy()
    predictions_df["salary_real"] = y_test.values

    for result in results:
        predictions_df[f"salary_predicted_{result['model_name']}"] = result["predictions"]

    predictions_df["best_model"] = best_model_name
    predictions_df["salary_predicted"] = best_result["predictions"]

    with pd.ExcelWriter(PREDICTIONS_PATH) as writer:
        predictions_df.to_excel(writer, index=False, sheet_name="predictions")
        comparison_df.to_excel(writer, index=False, sheet_name="model_comparison")

    comparison_df.to_excel(MODEL_COMPARISON_PATH, index=False)

    metrics = {
        "rows_total": int(len(df)),
        "rows_train": int(len(X_train)),
        "rows_test": int(len(X_test)),
        "best_model": best_model_name,
        "best_mae": best_result["mae"],
        "best_r2": best_result["r2"],
        "models": comparison_rows,
        "saved_files": {
            "best_model": str(MODEL_PATH),
            "metrics": str(METRICS_PATH),
            "predictions": str(PREDICTIONS_PATH),
            "model_comparison": str(MODEL_COMPARISON_PATH),
        }
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, ensure_ascii=False, indent=4)

    return metrics