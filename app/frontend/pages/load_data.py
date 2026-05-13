from pathlib import Path
import sys

import streamlit as st
from requests.exceptions import RequestException

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.frontend.api_client import load_vacancies, export_layers


st.title("Загрузка вакансий")

st.write("Загрузка вакансий из локального RAW JSON-файла через backend API.")

with st.form("load_form"):
    query = st.text_input("Поисковый запрос", value="Python developer")
    area = st.number_input(
        "ID региона hh.ru (0 = не указывать)",
        min_value=0,
        value=1,
        step=1
    )
    pages = st.slider("Количество страниц", min_value=1, max_value=3, value=1)
    submitted = st.form_submit_button("Загрузить вакансии")

if submitted:
    if not query.strip():
        st.error("Введите поисковый запрос.")
    else:
        try:
            result = load_vacancies(
                query=query.strip(),
                area=None if area == 0 else int(area),
                pages=pages
            )
            st.success(f"Загружено записей: {result.get('loaded_count', 0)}")
            st.json(result)
        except RequestException as error:
            st.error(f"Ошибка запроса к backend: {error}")
        except Exception as error:
            st.error(f"Ошибка: {error}")


st.divider()

st.subheader("Экспорт файловых слоёв данных")

st.write(
    """
  
    """
)

if st.button("Сформировать Excel-файлы слоёв"):
    try:
        result = export_layers()
        st.success("Excel-файлы успешно сформированы.")
        st.json(result)
    except RequestException as error:
        st.error(f"Ошибка запроса к backend: {error}")
    except Exception as error:
        st.error(f"Ошибка: {error}")