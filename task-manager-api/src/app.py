"""Composition root: cria as dependências e liga as camadas."""

import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import load_settings
from src.controllers.auth_controller import AuthController
from src.controllers.category_controller import CategoryController
from src.controllers.report_controller import ReportController
from src.controllers.system_controller import SystemController
from src.controllers.task_controller import TaskController
from src.controllers.user_controller import UserController
from src.middlewares.error_handler import register_error_handlers
from src.models import Category, ReportModel, Task, User
from src.models.database import db
from src.views.category_routes import create_category_blueprint
from src.views.report_routes import create_report_blueprint
from src.views.system_routes import create_system_blueprint
from src.views.task_routes import create_task_blueprint
from src.views.user_routes import create_user_blueprint

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def create_app(settings=None):
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    settings = settings or load_settings()

    app = Flask(__name__, instance_path=settings.instance_path)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=settings.database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SECRET_KEY=settings.secret_key,
        SETTINGS=settings,
    )
    CORS(app)
    db.init_app(app)
    register_error_handlers(app)

    reports = ReportModel(Task, User, Category)
    app.register_blueprint(create_system_blueprint(SystemController()))
    app.register_blueprint(create_task_blueprint(TaskController(Task, User, Category)))
    app.register_blueprint(create_user_blueprint(UserController(User, Task), AuthController(User)))
    app.register_blueprint(create_category_blueprint(CategoryController(Category, Task)))
    app.register_blueprint(create_report_blueprint(ReportController(reports, User)))

    with app.app_context():
        db.create_all()
    return app
