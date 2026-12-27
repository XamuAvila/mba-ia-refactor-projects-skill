from sqlalchemy import func
from sqlalchemy.orm import selectinload

from src.models.clock import utc_now
from src.models.database import db


def completion_rate(completed, total):
    return round((completed / total) * 100, 2) if total > 0 else 0


class Task(db.Model):
    __tablename__ = "tasks"

    STATUSES = ("pending", "in_progress", "done", "cancelled")
    FINISHED_STATUSES = ("done", "cancelled")
    DEFAULT_STATUS = "pending"
    DONE_STATUS = "done"
    MIN_PRIORITY = 1
    MAX_PRIORITY = 5
    DEFAULT_PRIORITY = 3
    HIGH_PRIORITY_CEILING = 2
    MIN_TITLE_LENGTH = 3
    MAX_TITLE_LENGTH = 200

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=DEFAULT_STATUS)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship("User", backref="tasks")
    category = db.relationship("Category", backref="tasks")

    def is_overdue(self, now=None):
        if not self.due_date or self.status in self.FINISHED_STATUSES:
            return False
        return self.due_date < (now or utc_now())

    def apply(self, changes):
        for field, value in changes.items():
            setattr(self, field, value)

    def _summary_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "created_at": str(self.created_at),
            "due_date": str(self.due_date) if self.due_date else None,
        }

    def to_dict(self):
        return {
            **self._summary_dict(),
            "user_id": self.user_id,
            "category_id": self.category_id,
            "updated_at": str(self.updated_at),
            "tags": self.tags.split(",") if self.tags else [],
        }

    def to_detail_dict(self):
        return {**self.to_dict(), "overdue": self.is_overdue()}

    def to_list_dict(self):
        return {
            **self.to_detail_dict(),
            "user_name": self.user.name if self.user else None,
            "category_name": self.category.name if self.category else None,
        }

    def to_user_task_dict(self):
        return {**self._summary_dict(), "overdue": self.is_overdue()}

    @classmethod
    def find(cls, task_id):
        return db.session.get(cls, task_id)

    @classmethod
    def all_with_relations(cls):
        query = cls.query.options(selectinload(cls.user), selectinload(cls.category))
        return query.order_by(cls.id).all()

    @classmethod
    def by_user(cls, user_id):
        return cls.query.filter_by(user_id=user_id).all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None):
        query = cls.query
        if text:
            query = query.filter(db.or_(cls.title.like(f"%{text}%"), cls.description.like(f"%{text}%")))
        if status:
            query = query.filter(cls.status == status)
        if priority is not None:
            query = query.filter(cls.priority == priority)
        if user_id is not None:
            query = query.filter(cls.user_id == user_id)
        return query.all()

    @classmethod
    def count(cls):
        return cls.query.count()

    @classmethod
    def count_grouped_by(cls, column):
        rows = db.session.query(column, func.count(cls.id)).group_by(column).all()
        return dict(rows)

    @classmethod
    def overdue(cls, now):
        candidates = cls.query.filter(cls.due_date.isnot(None)).order_by(cls.id).all()
        return [task for task in candidates if task.is_overdue(now)]

    @classmethod
    def statistics(cls):
        total = cls.count()
        by_status = cls.count_grouped_by(cls.status)
        counts = {status: by_status.get(status, 0) for status in cls.STATUSES}
        return {
            "total": total,
            **counts,
            "overdue": len(cls.overdue(utc_now())),
            "completion_rate": completion_rate(counts[cls.DONE_STATUS], total),
        }
