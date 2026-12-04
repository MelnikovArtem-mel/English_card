from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy import create_engine, func, Column, Integer, String, ForeignKey, TIMESTAMP, UniqueConstraint, Boolean


def get_db_connection():
    DSN = "postgresql+psycopg2://postgres@localhost:5432/english_card"
    engine = create_engine(DSN)
    Session = sessionmaker(bind=engine)
    return engine, Session


Base = declarative_base()


class Users(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    words_owned = relationship('Words', back_populates='owner', foreign_keys='Words.user_id')
    words_learning = relationship('UserWords', back_populates='user')
    stats = relationship('LearningStats', back_populates='user')


class Words(Base):
    __tablename__ = 'words'
    id = Column(Integer, primary_key=True)
    english_word = Column(String, nullable=False)
    russian_word = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    owner = relationship('Users', back_populates='words_owned', foreign_keys='Words.user_id')
    user_words = relationship('UserWords', back_populates='word')
    stats = relationship('LearningStats', back_populates='word')


class UserWords(Base):
    __tablename__ = 'user_words'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    word_id = Column(Integer, ForeignKey('words.id'), nullable=False)
    __table_args__ = (UniqueConstraint('user_id', 'word_id', name='uq_user_word'),)
    user = relationship('Users', back_populates='words_learning')
    word = relationship('Words', back_populates='user_words')


class LearningStats(Base):
    __tablename__ = 'learning_stats'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    word_id = Column(Integer, ForeignKey('words.id'), nullable=False)
    is_correct = Column(Boolean, nullable=False)
    answered_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    user = relationship('Users', back_populates='stats')
    word = relationship('Words', back_populates='stats')


def init_database(engine):
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        if session.query(Words).first() is None:
            words = [
                Words(russian_word='кот', english_word='cat', user_id=None),
                Words(russian_word='собака', english_word='dog', user_id=None),
                Words(russian_word='рыба', english_word='fish', user_id=None),
                Words(russian_word='корова', english_word='cow', user_id=None),
                Words(russian_word='дом', english_word='house', user_id=None),
                Words(russian_word='стол', english_word='table', user_id=None),
                Words(russian_word='страна', english_word='country', user_id=None),
                Words(russian_word='вода', english_word='water', user_id=None),
                Words(russian_word='огонь', english_word='fire', user_id=None),
                Words(russian_word='ручка', english_word='pen', user_id=None),
            ]
            session.add_all(words)
            session.commit()
    finally:
        session.close()


def login_user(session, username):
    user = session.query(Users).filter(Users.username == username).first()
    if user is not None:
        return user.id
    new_user = Users(username=username)
    session.add(new_user)
    session.flush()
    common_words = session.query(Words).filter(Words.user_id.is_(None)).all()
    for word in common_words:
        session.add(UserWords(user_id=new_user.id, word_id=word.id))
    session.commit()
    return new_user.id


def get_user_words(session, user_id):
    user_words_list = session.query(UserWords).filter(UserWords.user_id == user_id).all()
    result = []
    for uw in user_words_list:
        word = uw.word
        word_dict = {
            'id': word.id,
            'russian_word': word.russian_word,
            'english_word': word.english_word,
            'word_type': 'common' if word.user_id is None else 'personal'
        }
        result.append(word_dict)
    return result


def add_personal_word(session, user_id, russian_word, english_word):
    existing = session.query(Words).filter(
        Words.english_word == english_word,
        Words.user_id == user_id
    ).first()
    if existing is not None:
        link = session.query(UserWords).filter(
            UserWords.user_id == user_id,
            UserWords.word_id == existing.id
        ).first()
        if link is not None:
            return False
    new_word = Words(
        russian_word=russian_word,
        english_word=english_word,
        user_id=user_id
    )
    session.add(new_word)
    session.flush()
    session.add(UserWords(user_id=user_id, word_id=new_word.id))
    session.commit()
    return True


def delete_personal_word(session, user_id, word_id):
    deleted_word = session.query(UserWords).filter(
        UserWords.user_id == user_id,
        UserWords.word_id == word_id
    ).first()
    if deleted_word is not None:
        session.delete(deleted_word)
        session.commit()
        return True
    return False


def update_stats(session, user_id, word_id, is_correct):
    stat = LearningStats(user_id=user_id, word_id=word_id, is_correct=is_correct)
    session.add(stat)
    session.commit()


def get_statistics(session, user_id):
    total_attempts = session.query(func.count(LearningStats.id)).filter(
        LearningStats.user_id == user_id
    ).scalar()
    correct_answers = session.query(func.count(LearningStats.id)).filter(
        LearningStats.user_id == user_id,
        LearningStats.is_correct == True
    ).scalar()
    unique_words = session.query(func.count(func.distinct(LearningStats.word_id))).filter(
        LearningStats.user_id == user_id
    ).scalar()
    accuracy = round((correct_answers / total_attempts * 100), 2) if total_attempts > 0 else 0
    last_attempts = session.query(LearningStats).filter(
        LearningStats.user_id == user_id
    ).order_by(LearningStats.answered_at.desc()).limit(5).all()
    return {
        'total_attempts': total_attempts,
        'correct_answers': correct_answers,
        'unique_words': unique_words,
        'accuracy': accuracy,
        'last_attempts': last_attempts
    }