from flask import Blueprint


def create_report_blueprint(controller):
    blueprint = Blueprint("reports", __name__)
    blueprint.add_url_rule("/reports/summary", "summary_report", controller.summary, methods=["GET"])
    blueprint.add_url_rule("/reports/user/<int:user_id>", "user_report", controller.user, methods=["GET"])
    return blueprint
