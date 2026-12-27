"""Agregações usadas pelos relatórios."""

from collections import Counter
from datetime import timedelta

from sqlalchemy import case, func

from src.models.clock import utc_now
from src.models.database import db
from src.models.task_model import completion_rate

RECENT_ACTIVITY_DAYS = 7
PRIORITY_LABELS = {1: "critical", 2: "high", 3: "medium", 4: "low", 5: "minimal"}


class ReportModel:
    def __init__(self, tasks, users, categories):
        self.tasks = tasks
        self.users = users
        self.categories = categories

    def summary(self):
        now = utc_now()
        by_status = self.tasks.count_grouped_by(self.tasks.status)
        by_priority = self.tasks.count_grouped_by(self.tasks.priority)
        overdue = self.tasks.overdue(now)
        return {
            "generated_at": str(now),
            "overview": {
                "total_tasks": self.tasks.count(),
                "total_users": self.users.count(),
                "total_categories": self.categories.count(),
            },
            "tasks_by_status": {status: by_status.get(status, 0) for status in self.tasks.STATUSES},
            "tasks_by_priority": {
                label: by_priority.get(priority, 0) for priority, label in PRIORITY_LABELS.items()
            },
            "overdue": {
                "count": len(overdue),
                "tasks": [
                    {
                        "id": task.id,
                        "title": task.title,
                        "due_date": str(task.due_date),
                        "days_overdue": (now - task.due_date).days,
                    }
                    for task in overdue
                ],
            },
            "recent_activity": self._recent_activity(now),
            "user_productivity": self._user_productivity(),
        }

    def _recent_activity(self, now):
        since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
        return {
            "tasks_created_last_7_days": self.tasks.query.filter(self.tasks.created_at >= since).count(),
            "tasks_completed_last_7_days": self.tasks.query.filter(
                self.tasks.status == self.tasks.DONE_STATUS, self.tasks.updated_at >= since
            ).count(),
        }

    def _user_productivity(self):
        done = func.sum(case((self.tasks.status == self.tasks.DONE_STATUS, 1), else_=0))
        rows = (
            db.session.query(self.tasks.user_id, func.count(self.tasks.id), done)
            .group_by(self.tasks.user_id)
            .all()
        )
        totals = {user_id: (total, completed) for user_id, total, completed in rows}

        productivity = []
        for user in self.users.all():
            total, completed = totals.get(user.id, (0, 0))
            productivity.append(
                {
                    "user_id": user.id,
                    "user_name": user.name,
                    "total_tasks": total,
                    "completed_tasks": completed,
                    "completion_rate": completion_rate(completed, total),
                }
            )
        return productivity

    def for_user(self, user):
        now = utc_now()
        tasks = self.tasks.by_user(user.id)
        by_status = Counter(task.status for task in tasks)
        counts = {status: by_status[status] for status in self.tasks.STATUSES}
        return {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "statistics": {
                "total_tasks": len(tasks),
                **counts,
                "overdue": sum(task.is_overdue(now) for task in tasks),
                "high_priority": sum(task.priority <= self.tasks.HIGH_PRIORITY_CEILING for task in tasks),
                "completion_rate": completion_rate(counts[self.tasks.DONE_STATUS], len(tasks)),
            },
        }
