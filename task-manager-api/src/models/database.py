from contextlib import contextmanager

from flask_sqlalchemy import SQLAlchemy

from src.errors import PersistenceError

db = SQLAlchemy()


@contextmanager
def transaction(failure_message):
    """Confirma tudo ou nada e traduz a falha na mensagem da operação."""
    try:
        yield db.session
        db.session.commit()
    except Exception as error:
        db.session.rollback()
        raise PersistenceError(failure_message) from error
