import re

from werkzeug.security import check_password_hash, generate_password_hash

from src.models.clock import utc_now
from src.models.database import db

REDACTED = "***"


class User(db.Model):
    __tablename__ = "users"

    ROLES = ("user", "admin", "manager")
    DEFAULT_ROLE = "user"
    MIN_PASSWORD_LENGTH = 4
    EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=DEFAULT_ROLE)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    @classmethod
    def is_valid_email(cls, email):
        return isinstance(email, str) and cls.EMAIL_PATTERN.match(email) is not None

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    def apply(self, changes):
        for field, value in changes.items():
            if field == "password":
                self.set_password(value)
            else:
                setattr(self, field, value)

    def _profile_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "active": self.active,
            "created_at": str(self.created_at),
        }

    def to_dict(self):
        return {**self._profile_dict(), "password": REDACTED}

    def to_list_dict(self, task_count):
        return {**self._profile_dict(), "task_count": task_count}

    @classmethod
    def find(cls, user_id):
        return db.session.get(cls, user_id)

    @classmethod
    def find_by_email(cls, email):
        return cls.query.filter_by(email=email).first()

    @classmethod
    def all(cls):
        return cls.query.order_by(cls.id).all()

    @classmethod
    def count(cls):
        return cls.query.count()
