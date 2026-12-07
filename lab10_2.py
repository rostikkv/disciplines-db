import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="База даних дисциплін", layout="wide")

current_date = datetime.date.today().strftime("%d.%m.%Y")
st.title(f"Студент КБ-102 Михайлишин Ростислав {current_date}")


@st.dialog("Помилка")
def error_modal_dialog(msg="Не введені або некоректні дані!"):
    st.write(msg)


@st.dialog("ОК")
def ok_modal_dialog(msg="Операцію успішно виконано!"):
    st.write(msg)


if "disciplines_df" not in st.session_state:
    initial_data = [
        {
            "Назва": "Технології програмування",
            "Викладач": "Совин Я. Р.",
            "Семестр": 1,
            "Балів за поточний контроль": 40,
            "Балів за екзамен": 60,
        },
        {
            "Назва": "Вища математика",
            "Викладач": "Кучма М. І.",
            "Семестр": 3,
            "Балів за поточний контроль": 50,
            "Балів за екзамен": 50,
        },
        {
            "Назва": "Основи кібербезпеки",
            "Викладач": "Дудикевич В.Б.",
            "Семестр": 2,
            "Балів за поточний контроль": 40,
            "Балів за екзамен": 60,
        },
        {
            "Назва": "Фізика",
            "Викладач": "Рудка М.М.",
            "Семестр": 2,
            "Балів за поточний контроль": 35,
            "Балів за екзамен": 65,
        },
        {
            "Назва": "Англійська мова",
            "Викладач": "Ковальова О.А",
            "Семестр": 2,
            "Балів за поточний контроль": 42,
            "Балів за екзамен": 58,
        },
    ]
    df = pd.DataFrame(initial_data)
    df.index = range(1, len(df) + 1)
    st.session_state.disciplines_df = df


def reindex_db():
    df = st.session_state.disciplines_df.reset_index(drop=True)
    df.index = range(1, len(df) + 1)
    st.session_state.disciplines_df = df


st.sidebar.header("Меню")
cmd_lst = [
    "Додати дисципліну до БД...",
    "Відсортувати БД за атрибутом...",
    "Видалити дисципліну за номером...",
    "Видалити дисципліну за атрибутом...",
    "Вивести дисципліни за атрибутом...",
]
cmd = st.sidebar.radio("Виберіть команду", cmd_lst)

df = st.session_state.disciplines_df
columns_list = list(df.columns)

if cmd == "Додати дисципліну до БД...":
    with st.sidebar.form(key="add_form", enter_to_submit=False):
        name = st.text_input("Введіть назву дисципліни")
        teacher = st.text_input("Введіть викладача")
        semester = st.number_input("Введіть семестр", min_value=1, max_value=12, step=1, value=1)
        current_pts = st.number_input(
            "Балів за поточний контроль", min_value=0, max_value=100, step=1, value=60
        )
        exam_pts = st.number_input(
            "Балів за екзамен", min_value=0, max_value=100, step=1, value=40
        )
        submitted = st.form_submit_button("Внести")

        if submitted:
            if not name.strip() or not teacher.strip():
                error_modal_dialog("Заповніть текстові поля (Назва та Викладач)!")
            else:
                new_row = {
                    "Назва": name.strip(),
                    "Викладач": teacher.strip(),
                    "Семестр": int(semester),
                    "Балів за поточний контроль": int(current_pts),
                    "Балів за екзамен": int(exam_pts),
                }
                st.session_state.disciplines_df.loc[len(df) + 1] = new_row
                ok_modal_dialog("Дані успішно внесені в БД!")

elif cmd == "Відсортувати БД за атрибутом...":
    sort_attr = st.sidebar.selectbox(
        "За чим сортувати", columns_list, index=None
    )
    if sort_attr:
        if st.sidebar.button("Відсортувати"):
            st.session_state.disciplines_df = df.sort_values(by=sort_attr)
            reindex_db()
            ok_modal_dialog(f"БД відсортовано за атрибутом «{sort_attr}»!")

elif cmd == "Видалити дисципліну за номером...":
    if len(df) == 0:
        st.sidebar.warning("База даних порожня.")
    else:
        del_idx = st.sidebar.number_input(
            "Введіть номер запису", min_value=1, max_value=len(df), step=1
        )
        if st.sidebar.button("Видалити"):
            st.session_state.disciplines_df = df.drop(index=del_idx)
            reindex_db()
            ok_modal_dialog(f"Запис №{del_idx} видалено!")

elif cmd == "Видалити дисципліну за атрибутом...":
    del_attr = st.sidebar.selectbox(
        "За яким атрибутом видаляти", columns_list, index=None
    )
    if del_attr:
        del_val = st.sidebar.text_input(f"Введіть значення «{del_attr}»")
        if st.sidebar.button("Видалити"):
            if not del_val.strip():
                error_modal_dialog("Введіть значення для видалення!")
            else:
                mask = df[del_attr].astype(str) == del_val.strip()
                if not mask.any():
                    error_modal_dialog("Записів із таким значенням не знайдено!")
                else:
                    st.session_state.disciplines_df = df[~mask]
                    reindex_db()
                    ok_modal_dialog("Відповідні записи видалено!")

elif cmd == "Вивести дисципліни за атрибутом...":
    search_attr = st.sidebar.selectbox(
        "За чим виводити", columns_list, index=None
    )
    if search_attr:
        search_val = st.sidebar.text_input(f"Введіть значення «{search_attr}»")
        if search_val.strip():
            filtered_df = df[
                df[search_attr]
                .astype(str)
                .str.contains(search_val.strip(), case=False, na=False)
            ]
            st.subheader("Результати пошуку")
            st.dataframe(filtered_df, use_container_width=True)

df = st.session_state.disciplines_df

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Дисциплін у БД", len(df))
with col2:
    st.metric("Унікальних назв:", df["Назва"].nunique() if len(df) else 0)
with col3:
    st.metric("Унікальних викладачів:", df["Викладач"].nunique() if len(df) else 0)

col4, col5, col6 = st.columns(3)
with col4:
    sem_range = f"{df['Семестр'].max()}-{df['Семестр'].min()}" if len(df) else "0-0"
    st.metric("Семестри", sem_range)
with col5:
    curr_range = (
        f"{df['Балів за поточний контроль'].max()}-{df['Балів за поточний контроль'].min()}"
        if len(df)
        else "0-0"
    )
    st.metric("Поточний контроль, балів", curr_range)
with col6:
    exam_range = (
        f"{df['Балів за екзамен'].max()}-{df['Балів за екзамен'].min()}"
        if len(df)
        else "0-0"
    )
    st.metric("Екзамен, балів", exam_range)

st.subheader("База даних дисциплін")
st.dataframe(df, use_container_width=True)