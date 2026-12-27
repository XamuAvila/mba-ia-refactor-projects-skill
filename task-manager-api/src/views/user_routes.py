from flask import Blueprint


def create_user_blueprint(users, auth):
    blueprint = Blueprint("users", __name__)
    blueprint.add_url_rule("/users", "get_users", users.index, methods=["GET"])
    blueprint.add_url_rule("/users", "create_user", users.create, methods=["POST"])
    blueprint.add_url_rule("/users/<int:user_id>", "get_user", users.show, methods=["GET"])
    blueprint.add_url_rule("/users/<int:user_id>", "update_user", users.update, methods=["PUT"])
    blueprint.add_url_rule("/users/<int:user_id>", "delete_user", users.destroy, methods=["DELETE"])
    blueprint.add_url_rule("/users/<int:user_id>/tasks", "get_user_tasks", users.list_tasks, methods=["GET"])
    blueprint.add_url_rule("/login", "login", auth.login, methods=["POST"])
    return blueprint
