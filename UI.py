import streamlit as st
import random
from DB import login_user, add_personal_word, delete_personal_word


def generate_options(correct_word, all_words):
    correct = correct_word['english_word']
    all_english = [w['english_word'] for w in all_words if w['english_word'] != correct]
    if len(all_english) >= 3:
        wrong_options = random.sample(all_english, 3)
    else:
        wrong_options = all_english[:]
        while len(wrong_options) < 3:
            wrong_options.append('---')
    options = wrong_options + [correct]
    random.shuffle(options)
    return options


def render_sidebar(session):
    with st.sidebar:
        st.header("Вход")
        if st.session_state.get('user_id') is None:
            name = st.text_input('Введите имя', placeholder='например, Артём')
            if st.button('Войти'):
                if name.strip():
                    user_id = login_user(session, name.strip())
                    st.session_state.user_id = user_id
                    st.session_state.username = name.strip()
                    st.rerun()
                else:
                    st.warning('Введите имя')
        else:
            st.write(f'Привет, {st.session_state.username}!')
            if st.button('Выйти'):
                st.session_state.user_id = None
                st.session_state.username = None
                st.rerun()


def render_study_tab(words):
    if not words:
        st.info('Нет слов для изучения! Добавьте слово на вкладке "Добавить".')
        return
    correct_word = random.choice(words)
    st.subheader('Переведите слово: ')
    st.write(f"**{correct_word['russian_word']}**")
    options = generate_options(correct_word, words)
    for option in options:
        if st.button(option):
            if option == correct_word['english_word']:
                st.success("Правильно!")
            else:
                st.error("Неправильно, попробуйте снова")


def render_add_word_tab(session, user_id):
    russian = st.text_input("Слово на русском")
    english = st.text_input("Перевод на английский")
    if st.button("Добавить"):
        if russian.strip() and english.strip():
            result = add_personal_word(session, user_id, russian.strip(), english.strip())
            if result:
                st.success("Слово добавлено!")
            else:
                st.warning("Такое слово уже есть")
        else:
            st.warning("Заполните оба поля")


def render_delete_word_tab(session, user_id, words):
    personal = [w for w in words if w['word_type'] == 'personal']
    if not personal:
        st.info("У вас нет персональных слов для удаления.")
        return
    options = {f"{w['russian_word']} — {w['english_word']}": w['id'] for w in personal}
    selected = st.selectbox("Выберите слово", list(options.keys()))
    if st.button("Удалить"):
        word_id = options[selected]
        result = delete_personal_word(session, user_id, word_id)
        if result:
            st.success("Слово удалено!")
        else:
            st.warning("Не удалось удалить слово")