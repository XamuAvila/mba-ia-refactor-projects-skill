import logging
from datetime import datetime

from flask import jsonify, request

from src.controllers.request_data import (
    INVALID_DATA,
    check_length,
    is_scalar,
    read_changes,
    read_object,
    require_scalar,
)
from src.errors import NotFoundError, ValidationError
from src.models.clock import utc_now
from src.models.database import transaction

DATE_FORMAT = "%Y-%m-%d"
UPDATABLE_FIELDS = (
    "title",
    "description",
    "status",
    "priority",
    "user_id",
    "category_id",
    "due_date",
    "tags",
)

logger = logging.getLogger(__name__)


class TaskController:
    def __init__(self, tasks, users, categories):
        self.tasks = tasks
        self.users = users
        self.categories = categories

    def index(self):
        return jsonify([task.to_list_dict() for task in self.tasks.all_with_relations()]), 200

    def show(self, task_id):
        return jsonify(self._find_or_fail(task_id).to_detail_dict()), 200

    def create(self):
        data = read_object()
        title = data.get("title")
        if not title:
            raise ValidationError("Título é obrigatório")

        fields = {
            "title": self._check_title(title),
            "status": self._check_status(data.get("status", self.tasks.DEFAULT_STATUS)),
            "priority": self._check_priority(data.get("priority", self.tasks.DEFAULT_PRIORITY)),
            "user_id": self._check_user(data.get("user_id")),
            "category_id": self._check_category(data.get("category_id")),
        }
        if data.get("due_date"):
            fields["due_date"] = self._parse_date(
                data["due_date"], "Formato de data inválido. Use YYYY-MM-DD"
            )
        if data.get("tags"):
            fields["tags"] = self._check_tags(data["tags"])
        fields["description"] = require_scalar(data.get("description", ""), "Descrição inválida")

        task = self.tasks(**fields)
        with transaction("Erro ao criar task") as session:
            session.add(task)
        logger.info("task criada id=%s", task.id)
        return jsonify(task.to_dict()), 201

    def update(self, task_id):
        task = self._find_or_fail(task_id)
        changes = self._validate_changes(read_changes(UPDATABLE_FIELDS))

        with transaction("Erro ao atualizar"):
            task.apply(changes)
            task.updated_at = utc_now()
        logger.info("task atualizada id=%s", task.id)
        return jsonify(task.to_dict()), 200

    def destroy(self, task_id):
        task = self._find_or_fail(task_id)
        with transaction("Erro ao deletar") as session:
            session.delete(task)
        logger.info("task deletada id=%s", task_id)
        return jsonify({"message": "Task deletada com sucesso"}), 200

    def search(self):
        tasks = self.tasks.search(
            text=request.args.get("q", ""),
            status=request.args.get("status", ""),
            priority=self._int_filter("priority"),
            user_id=self._int_filter("user_id"),
        )
        return jsonify([task.to_dict() for task in tasks]), 200

    def stats(self):
        return jsonify(self.tasks.statistics()), 200

    def _find_or_fail(self, task_id):
        task = self.tasks.find(task_id)
        if not task:
            raise NotFoundError("Task não encontrada")
        return task

    def _validate_changes(self, data):
        validators = {
            "title": self._check_title,
            "status": self._check_status,
            "priority": self._check_priority,
            "user_id": self._check_user,
            "category_id": self._check_category,
            "due_date": lambda value: self._parse_date(value, "Formato de data inválido") if value else None,
            "tags": self._check_tags,
            "description": lambda value: require_scalar(value, "Descrição inválida"),
        }
        return {field: check(data[field]) for field, check in validators.items() if field in data}

    def _check_title(self, title):
        return check_length(
            title,
            self.tasks.MIN_TITLE_LENGTH,
            invalid="Título inválido",
            too_short="Título muito curto",
            maximum=self.tasks.MAX_TITLE_LENGTH,
            too_long="Título muito longo",
        )

    def _check_status(self, status):
        if status not in self.tasks.STATUSES:
            raise ValidationError("Status inválido")
        return status

    def _check_priority(self, priority):
        is_number = isinstance(priority, (int, float))
        if not is_number or priority < self.tasks.MIN_PRIORITY or priority > self.tasks.MAX_PRIORITY:
            raise ValidationError("Prioridade deve ser entre 1 e 5")
        return priority

    def _check_user(self, user_id):
        return self._check_reference(self.users, user_id, "Usuário não encontrado", "Usuário inválido")

    def _check_category(self, category_id):
        return self._check_reference(
            self.categories, category_id, "Categoria não encontrada", "Categoria inválida"
        )

    @staticmethod
    def _check_reference(model, reference_id, missing, invalid):
        require_scalar(reference_id, invalid)
        if reference_id and not model.find(reference_id):
            raise NotFoundError(missing)
        return reference_id

    @staticmethod
    def _parse_date(value, message):
        try:
            return datetime.strptime(value, DATE_FORMAT)
        except (TypeError, ValueError) as error:
            raise ValidationError(message) from error

    @staticmethod
    def _check_tags(tags):
        if isinstance(tags, list):
            if not all(isinstance(tag, str) for tag in tags):
                raise ValidationError("Tags inválidas")
            return ",".join(tags)
        return require_scalar(tags, "Tags inválidas")

    @staticmethod
    def _int_filter(name):
        raw = request.args.get(name, "")
        if not raw:
            return None
        try:
            value = int(raw)
        except ValueError as error:
            raise ValidationError(INVALID_DATA) from error
        if not is_scalar(value):
            raise ValidationError(INVALID_DATA)
        return value
