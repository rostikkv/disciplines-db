import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="База даних дисциплін", layout="wide")

today_str = datetime.date.today().strftime("%d.%m.%Y")
st.title(f"Студент КБ-102 Михайлишин Ростислав {today_str}")


@st.dialog("Помилка")
def show_err(text="Некоректні дані"):
    st.write(text)


@st.dialog("ОК")
def show_ok(text="Операцію успішно виконано"):
    st.write(text)


def update_index():
    temp = st.session_state.disciplines_df.reset_index(drop=True)
    temp.index = range(1, len(temp) + 1)
    st.session_state.disciplines_df = temp


if "disciplines_df" not in st.session_state:
    rows = [
        ("Технології програмування", "Совин Я. Р.", 1, 40, 60),
        ("Вища математика", "Кучма М. І.", 3, 50, 50),
        ("Основи кібербезпеки", "Дудикевич В.Б.", 2, 40, 60),
        ("Фізика", "Рудка М.М.", 2, 35, 65),
        ("Англійська мова", "Ковальова О.А", 2, 42, 58),
    ]
    headers = [
        "Назва",
        "Викладач",
        "Семестр",
        "Балів за поточний контроль",
        "Балів за екзамен",
    ]
    st.session_state.disciplines_df = pd.DataFrame(rows, columns=headers)
    update_index()

st.sidebar.header("Меню")
menu_items = [
    "Додати дисципліну до БД",
    "Відсортувати БД за атрибутом",
    "Видалити дисципліну за номером",
    "Видалити дисципліну за атрибутом",
    "Вивести дисципліни за атрибутом",
]
choice = st.sidebar.radio("Виберіть команду", menu_items)

df = st.session_state.disciplines_df
cols = df.columns.tolist()

if choice == "Додати дисципліну до БД":
    with st.sidebar.form("add_form", enter_to_submit=False):
        subj = st.text_input("Введіть назву дисципліни")
        prof = st.text_input("Введіть викладача")
        sem = st.number_input("Введіть семестр", 1, 12, 1, step=1)
        cur_b = st.number_input("Балів за поточний контроль", 0, 100, 60, step=1)
        ex_b = st.number_input("Балів за екзамен", 0, 100, 40, step=1)

        if st.form_submit_button("Внести"):
            if not subj.strip() or not prof.strip():
                show_err("Заповніть текстові поля (Назва та Викладач)")
            else:
                df.loc[len(df) + 1] = [subj.strip(), prof.strip(), sem, cur_b, ex_b]
                show_ok("Дані успішно внесені в БД")

elif choice == "Відсортувати БД за атрибутом":
    attr = st.sidebar.selectbox("За чим сортувати", cols, index=None)
    if attr and st.sidebar.button("Відсортувати"):
        st.session_state.disciplines_df = df.sort_values(by=attr)
        update_index()
        show_ok(f"БД відсортовано за атрибутом «{attr}»!")

elif choice == "Видалити дисципліну за номером":
    if df.empty:
        st.sidebar.warning("База даних порожня.")
    else:
        row_num = st.sidebar.number_input("Введіть номер запису", 1, len(df), step=1)
        if st.sidebar.button("Видалити"):
            st.session_state.disciplines_df = df.drop(index=row_num)
            update_index()
            show_ok(f"Запис №{row_num} видалено")

elif choice == "Видалити дисципліну за атрибутом":
    attr = st.sidebar.selectbox("За яким атрибутом видаляти", cols, index=None)
    if attr:
        val = st.sidebar.text_input(f"Введіть значення «{attr}»").strip()
        if st.sidebar.button("Видалити"):
            if not val:
                show_err("Введіть значення для видалення")
            else:
                cond = df[attr].astype(str) == val
                if not cond.any():
                    show_err("Записів із таким значенням не знайдено")
                else:
                    st.session_state.disciplines_df = df[~cond]
                    update_index()
                    show_ok("Відповідні записи видалено")

elif choice == "Вивести дисципліни за атрибутом":
    attr = st.sidebar.selectbox("За чим виводити", cols, index=None)
    if attr:
        query = st.sidebar.text_input(f"Введіть значення «{attr}»").strip()
        if query:
            res = df[df[attr].astype(str).str.contains(query, case=False, na=False)]
            st.subheader("Результати пошуку")
            st.dataframe(res, use_container_width=True)

df = st.session_state.disciplines_df

c1, c2, c3 = st.columns(3)
c1.metric("Дисциплін у БД", len(df))
c2.metric("Унікальних назв:", df["Назва"].nunique() if not df.empty else 0)
c3.metric("Унікальних викладачів:", df["Викладач"].nunique() if not df.empty else 0)

c4, c5, c6 = st.columns(3)
if df.empty:
    c4.metric("Семестри", "0-0")
    c5.metric("Поточний контроль, балів", "0-0")
    c6.metric("Екзамен, балів", "0-0")
else:
    c4.metric("Семестри", f"{df['Семестр'].max()}-{df['Семестр'].min()}")
    c5.metric(
        "Поточний контроль, балів",
        f"{df['Балів за поточний контроль'].max()}-{df['Балів за поточний контроль'].min()}",
    )
    c6.metric(
        "Екзамен, балів",
        f"{df['Балів за екзамен'].max()}-{df['Балів за екзамен'].min()}",
    )

st.subheader("База даних дисциплін")
st.dataframe(df, use_container_width=True)
