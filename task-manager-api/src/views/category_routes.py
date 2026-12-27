from flask import Blueprint


def create_category_blueprint(controller):
    blueprint = Blueprint("categories", __name__)
    blueprint.add_url_rule("/categories", "get_categories", controller.index, methods=["GET"])
    blueprint.add_url_rule("/categories", "create_category", controller.create, methods=["POST"])
    blueprint.add_url_rule("/categories/<int:cat_id>", "update_category", controller.update, methods=["PUT"])
    blueprint.add_url_rule(
        "/categories/<int:cat_id>", "delete_category", controller.destroy, methods=["DELETE"]
    )
    return blueprint
