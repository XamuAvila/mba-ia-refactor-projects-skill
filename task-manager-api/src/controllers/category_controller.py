from flask import jsonify, request

from src.controllers.request_data import as_changes, read_object, require_scalar
from src.errors import NotFoundError, ValidationError
from src.models.database import transaction

UPDATABLE_FIELDS = ("name", "description", "color")
INVALID_MESSAGES = {"name": "Nome inválido", "description": "Descrição inválida", "color": "Cor inválida"}


class CategoryController:
    def __init__(self, categories, tasks):
        self.categories = categories
        self.tasks = tasks

    def index(self):
        task_counts = self.tasks.count_grouped_by(self.tasks.category_id)
        return jsonify(
            [
                {**category.to_dict(), "task_count": task_counts.get(category.id, 0)}
                for category in self.categories.all()
            ]
        ), 200

    def create(self):
        data = read_object()
        if not data.get("name"):
            raise ValidationError("Nome é obrigatório")

        fields = {
            "name": data["name"],
            "description": data.get("description", ""),
            "color": data.get("color", self.categories.DEFAULT_COLOR),
        }
        category = self.categories(**self._check_types(fields))
        with transaction("Erro ao criar categoria") as session:
            session.add(category)
        return jsonify(category.to_dict()), 201

    def update(self, cat_id):
        category = self._find_or_fail(cat_id)
        data = as_changes(request.get_json(), UPDATABLE_FIELDS)
        if "name" in data and data["name"] is None:
            raise ValidationError("Nome é obrigatório")
        changes = self._check_types({field: data[field] for field in UPDATABLE_FIELDS if field in data})

        with transaction("Erro ao atualizar"):
            category.apply(changes)
        return jsonify(category.to_dict()), 200

    def destroy(self, cat_id):
        category = self._find_or_fail(cat_id)
        with transaction("Erro ao deletar") as session:
            # o relacionamento zera category_id das tasks na mesma transação
            session.delete(category)
        return jsonify({"message": "Categoria deletada"}), 200

    def _find_or_fail(self, category_id):
        category = self.categories.find(category_id)
        if not category:
            raise NotFoundError("Categoria não encontrada")
        return category

    @staticmethod
    def _check_types(fields):
        for field, value in fields.items():
            require_scalar(value, INVALID_MESSAGES[field])
        return fields
