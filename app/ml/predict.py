import joblib
import pandas as pd
from pathlib import Path

MODEL_PATH = Path("data/models/salary_model.pkl")


def predict_salary(
    title: str,
    area: str,
    experience: str,
    employment: str,
    schedule: str
) -> float:

    model = joblib.load(MODEL_PATH)

    df = pd.DataFrame([{
        "text_features": title,
        "area": area,
        "experience": experience,
        "employment": employment,
        "schedule": schedule
    }])

    prediction = model.predict(df)[0]

    return round(float(prediction), 2)