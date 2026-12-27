import logging

from flask import jsonify

from src.controllers.request_data import check_length, read_changes, read_object, require_scalar
from src.errors import ConflictError, NotFoundError, ValidationError
from src.models.database import transaction

UPDATABLE_FIELDS = ("name", "email", "password", "role", "active")

logger = logging.getLogger(__name__)


class UserController:
    def __init__(self, users, tasks):
        self.users = users
        self.tasks = tasks

    def index(self):
        task_counts = self.tasks.count_grouped_by(self.tasks.user_id)
        return jsonify([user.to_list_dict(task_counts.get(user.id, 0)) for user in self.users.all()]), 200

    def show(self, user_id):
        user = self._find_or_fail(user_id)
        tasks = [task.to_dict() for task in self.tasks.by_user(user_id)]
        return jsonify({**user.to_dict(), "tasks": tasks}), 200

    def create(self):
        data = read_object()
        name, email, password = data.get("name"), data.get("email"), data.get("password")
        role = data.get("role", self.users.DEFAULT_ROLE)

        if not name:
            raise ValidationError("Nome é obrigatório")
        if not email:
            raise ValidationError("Email é obrigatório")
        if not password:
            raise ValidationError("Senha é obrigatória")

        self._check_email_format(email)
        self._check_password(password, "Senha deve ter no mínimo 4 caracteres")
        self._check_email_is_free(email)
        self._check_role(role)
        require_scalar(name, "Nome inválido")

        user = self.users(name=name, email=email, role=role)
        user.set_password(password)
        with transaction("Erro ao criar usuário") as session:
            session.add(user)
        logger.info("usuário criado id=%s", user.id)
        return jsonify(user.to_dict()), 201

    def update(self, user_id):
        user = self._find_or_fail(user_id)
        changes = self._validate_changes(read_changes(UPDATABLE_FIELDS), user_id)

        with transaction("Erro ao atualizar"):
            user.apply(changes)
        return jsonify(user.to_dict()), 200

    def destroy(self, user_id):
        user = self._find_or_fail(user_id)
        with transaction("Erro ao deletar") as session:
            for task in self.tasks.by_user(user_id):
                session.delete(task)
            session.delete(user)
        logger.info("usuário deletado id=%s", user_id)
        return jsonify({"message": "Usuário deletado com sucesso"}), 200

    def list_tasks(self, user_id):
        self._find_or_fail(user_id)
        return jsonify([task.to_user_task_dict() for task in self.tasks.by_user(user_id)]), 200

    def _find_or_fail(self, user_id):
        user = self.users.find(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")
        return user

    def _validate_changes(self, data, user_id):
        changes = {}
        if "name" in data:
            if data["name"] is None:
                raise ValidationError("Nome é obrigatório")
            changes["name"] = require_scalar(data["name"], "Nome inválido")
        if "email" in data:
            self._check_email_format(data["email"])
            self._check_email_is_free(data["email"], owner_id=user_id)
            changes["email"] = data["email"]
        if "password" in data:
            changes["password"] = self._check_password(data["password"], "Senha muito curta")
        if "role" in data:
            changes["role"] = self._check_role(data["role"])
        if "active" in data:
            if data["active"] not in (None, True, False):
                raise ValidationError("Campo active inválido")
            changes["active"] = data["active"]
        return changes

    def _check_email_format(self, email):
        if not self.users.is_valid_email(email):
            raise ValidationError("Email inválido")

    def _check_email_is_free(self, email, owner_id=None):
        existing = self.users.find_by_email(email)
        if existing and existing.id != owner_id:
            raise ConflictError("Email já cadastrado")

    def _check_password(self, password, too_short):
        return check_length(
            password, self.users.MIN_PASSWORD_LENGTH, invalid="Senha inválida", too_short=too_short
        )

    def _check_role(self, role):
        if role not in self.users.ROLES:
            raise ValidationError("Role inválido")
        return role
