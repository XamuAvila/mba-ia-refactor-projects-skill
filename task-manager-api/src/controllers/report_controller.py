from flask import jsonify

from src.errors import NotFoundError


class ReportController:
    def __init__(self, reports, users):
        self.reports = reports
        self.users = users

    def summary(self):
        return jsonify(self.reports.summary()), 200

    def user(self, user_id):
        user = self.users.find(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")
        return jsonify(self.reports.for_user(user)), 200
