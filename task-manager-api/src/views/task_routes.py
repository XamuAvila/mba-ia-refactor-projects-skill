from flask import Blueprint


def create_task_blueprint(controller):
    blueprint = Blueprint("tasks", __name__)
    blueprint.add_url_rule("/tasks", "get_tasks", controller.index, methods=["GET"])
    blueprint.add_url_rule("/tasks", "create_task", controller.create, methods=["POST"])
    blueprint.add_url_rule("/tasks/<int:task_id>", "get_task", controller.show, methods=["GET"])
    blueprint.add_url_rule("/tasks/<int:task_id>", "update_task", controller.update, methods=["PUT"])
    blueprint.add_url_rule("/tasks/<int:task_id>", "delete_task", controller.destroy, methods=["DELETE"])
    blueprint.add_url_rule("/tasks/search", "search_tasks", controller.search, methods=["GET"])
    blueprint.add_url_rule("/tasks/stats", "task_stats", controller.stats, methods=["GET"])
    return blueprint
