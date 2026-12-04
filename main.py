import streamlit as st

st.set_page_config(page_title="EnglishCard - Изучение английского", page_icon="📚", layout="wide")

from DB import get_db_connection, init_database, get_user_words
from UI import render_sidebar, render_study_tab, render_add_word_tab, render_delete_word_tab


def main():
    st.title("📚 EnglishCard - Изучай английский с удовольствием!")

    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "username" not in st.session_state:
        st.session_state.username = None

    engine, Session = get_db_connection()
    init_database(engine)
    session = Session()

    render_sidebar(session)

    if st.session_state.user_id:
        words = get_user_words(session, st.session_state.user_id)
        tab1, tab2, tab3 = st.tabs([
            "📖 Изучение",
            "➕ Добавить слово",
            "🗑️ Удалить слово"
        ])
        with tab1:
            render_study_tab(words)
        with tab2:
            render_add_word_tab(session, st.session_state.user_id)
        with tab3:
            render_delete_word_tab(session, st.session_state.user_id, words)
    else:
        st.info("👈 Войдите в приложении, чтобы начать изучение слов.")

    session.close()


if __name__ == "__main__":
    main()