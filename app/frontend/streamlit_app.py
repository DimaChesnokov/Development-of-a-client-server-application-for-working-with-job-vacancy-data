from pathlib import Path
import sys

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

st.set_page_config(
    page_title="Vacancy Analytics",
    layout="wide"
)

load_data_page = st.Page(
    "pages/load_data.py",
    title="Загрузка данных"
)

raw_data_page = st.Page(
    "pages/raw_data.py",
    title="Сырые данные"
)

data_quality_page = st.Page(
    "pages/data_quality.py",
    title="Очистка и качество"
)

analytics_page = st.Page(
    "pages/analytics_dashboard.py",
    title="Аналитика"
)

top_vacancies_page = st.Page(
    "pages/top_vacancies.py",
    title="Лучшие вакансии"
)

ml_prediction_page = st.Page(
    "pages/ml_prediction.py",
    title="ML: прогноз зарплаты"
)

navigation = st.navigation(
    {
        "Основное": [
            load_data_page,
            raw_data_page,
            data_quality_page,
            analytics_page,
            top_vacancies_page,
            ml_prediction_page,
        ]
    }
)

navigation.run()