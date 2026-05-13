from pathlib import Path
import sys

import streamlit as st
from requests.exceptions import RequestException

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.frontend.api_client import train_model, predict_salary


st.title("ML: обучение и прогноз зарплаты")

st.write(
    """
   ооо
    """
)

st.divider()

st.subheader("Обучение модели")

st.write(
    """
    Модель берёт текст вакансии, регион, опыт, занятость и график работы,
    после чего обучается предсказывать среднюю зарплату.
    """
)

if st.button("Обучить модель"):
    try:
        with st.spinner("Модель обучается. Это может занять некоторое время..."):
            result = train_model()

        st.success("Модель успешно обучена.")
        st.json(result)

        st.write("После обучения сохраняются файлы:")
        st.code(
            """
data/models/salary_model.pkl
data/models/train_metrics.json
data/models/predictions.xlsx
data/models/model_comparison.xlsx
logs/app.log
    """.strip()
        )

    except RequestException as error:
        st.error(f"Ошибка запроса к backend: {error}")
    except Exception as error:
        st.error(f"Ошибка обучения модели: {error}")


st.divider()

st.subheader("Прогноз зарплаты")

title = st.text_input(
    "Название вакансии / текст вакансии",
    value="Python developer FastAPI PostgreSQL Docker"
)

area = st.selectbox(
    "Регион",
    [
        "Москва",
        "Санкт-Петербург",
        "Казань",
        "Новосибирск",
        "Екатеринбург",
        "Нижний Новгород",
        "Удаленно"
    ]
)

experience = st.selectbox(
    "Опыт работы",
    [
        "Нет опыта",
        "От 1 года до 3 лет",
        "От 3 до 6 лет",
        "Более 6 лет"
    ]
)

employment = st.selectbox(
    "Тип занятости",
    [
        "Полная занятость",
        "Частичная занятость",
        "Проектная работа",
        "Стажировка"
    ]
)

schedule = st.selectbox(
    "График работы",
    [
        "Полный день",
        "Удаленная работа",
        "Гибкий график",
        "Сменный график"
    ]
)

if st.button("Рассчитать зарплату"):
    try:
        result = predict_salary(
            title=title,
            area=area,
            experience=experience,
            employment=employment,
            schedule=schedule
        )

        salary = result.get("predicted_salary")

        st.success(f"Прогнозируемая зарплата: {salary:,.0f} руб.".replace(",", " "))

        st.write("Переданные параметры:")
        st.json(
            {
                "title": title,
                "area": area,
                "experience": experience,
                "employment": employment,
                "schedule": schedule,
                "predicted_salary": salary
            }
        )

    except RequestException as error:
        st.error(f"Ошибка запроса к backend: {error}")
    except Exception as error:
        st.error(f"Ошибка прогноза: {error}")