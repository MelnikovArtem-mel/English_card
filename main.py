"""
EnglishCard - Приложение для изучения английского языка
"""
import streamlit as st
from DB import get_db_connection, init_database, login_user, get_user_words, add_personal_word, delete_personal_word, update_stats

# ============================================================
# НАСТРОЙКА СТРАНИЦЫ
# ============================================================
st.set_page_config(
    page_title="EnglishCard - Изучение английского",
    page_icon="📚",
    layout="wide"
)


# ============================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ============================================================
def main():
    st.title("📚 EnglishCard - Изучай английский с удовольствием!")

    # Инициализация состояния сессии
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "username" not in st.session_state:
        st.session_state.username = None

    # Инициализация БД (один раз при запуске)
    engine, Session = get_db_connection()
    init_database(engine)

    # Боковая панель с авторизацией (упрощённая версия)
    with st.sidebar:
        st.header("Вход")
        if st.session_state.user_id is None:
            username = st.text_input("Введите имя:")
            if st.button("Войти"):
                if username.strip():
                    session = Session()
                    user_id = login_user(session, username.strip())
                    session.close()
                    st.session_state.user_id = user_id
                    st.session_state.username = username.strip()
                    st.rerun()
                else:
                    st.warning("Введите имя")
        else:
            st.write(f"Привет, {st.session_state.username}!")
            if st.button("Выйти"):
                st.session_state.user_id = None
                st.session_state.username = None
                st.rerun()

    # Основной контент
    if st.session_state.user_id is None:
        st.info("👈 Войдите в приложении, чтобы начать изучение слов.")
    else:
        st.success(f"Вы вошли как **{st.session_state.username}**")
        session = Session()
        words = get_user_words(session, st.session_state.user_id)
        session.close()
        st.write(f"Доступно слов для изучения: **{len(words)}**")
        st.write("Функционал викторины и статистики находится в разработке.")


if __name__ == "__main__":
    main()