from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.frontend.api_client import get_vacancy_stats, get_top_regions, get_top_companies

st.title("Analytics Dashboard")

try:
    stats = get_vacancy_stats()
    regions = get_top_regions()
    companies = get_top_companies()

    st.subheader("Краткая статистика")

    col1, col2, col3 = st.columns(3)
    col1.metric("Всего вакансий", stats.get("total_count", 0))
    col2.metric("Без зарплаты", stats.get("without_salary", 0))
    col3.metric("Без навыков", stats.get("without_skills", 0))

    st.subheader("Топ регионов")
    if regions:
        df_regions = pd.DataFrame(regions)
        st.bar_chart(df_regions.set_index("area"))
    else:
        st.info("Нет данных по регионам.")

    st.subheader("Топ компаний")
    if companies:
        df_companies = pd.DataFrame(companies)
        st.bar_chart(df_companies.set_index("company_name"))
    else:
        st.info("Нет данных по компаниям.")

except Exception as error:
    st.error(f"Ошибка загрузки аналитики: {error}")