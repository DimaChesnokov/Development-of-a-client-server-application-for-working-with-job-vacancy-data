from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.frontend.api_client import get_vacancies

st.title("Сырые данные")

source = st.selectbox(
    "Источник данных",
    [
        "hh.ru",
        "rabota.ru",
        "Все"
    ]
)

limit = st.slider("Количество записей", 10, 200, 50, 10)

try:
    vacancies = get_vacancies(
        limit=limit,
        source=None if source == "Все" else source
    )

    if not vacancies:
        st.warning("В базе пока нет данных по выбранному источнику.")
    else:
        df = pd.DataFrame(vacancies)

        st.write(f"Первые загруженные записи из базы данных. Источник: {source}")
        st.dataframe(df, use_container_width=True)

except Exception as error:
    st.error(f"Ошибка загрузки данных: {error}")