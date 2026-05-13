from pathlib import Path
import sys

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.frontend.api_client import get_vacancy_stats

st.title("Очистка и качество данных")

try:
    stats = get_vacancy_stats()

    col1, col2, col3 = st.columns(3)
    col1.metric("Всего вакансий", stats.get("total_count", 0))
    col2.metric("Без зарплаты", stats.get("without_salary", 0))
    col3.metric("Без региона", stats.get("without_area", 0))

    col4, col5 = st.columns(2)
    col4.metric("Без опыта", stats.get("without_experience", 0))
    col5.metric("Без навыков", stats.get("without_skills", 0))

    st.subheader("Интерпретация")
    st.write(
        """
        ^_^ базовые показатели качества данных:
        полнота заполнения зарплаты, региона, опыта и навыков.
        Эти показатели нужны, чтобы показать, какие данные можно использовать
        для анализа и дальнейшего  машинного обучения. ^_^
        """
    )

except Exception as error:
    st.error(f"Ошибка загрузки метрик качества: {error}")