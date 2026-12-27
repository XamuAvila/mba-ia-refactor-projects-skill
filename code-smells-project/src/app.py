"""Composition root: cria o banco, os models e os controllers e registra rotas e middlewares."""

import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import load_settings
from src.controllers.admin_controller import AdminController
from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.relatorio_controller import RelatorioController
from src.controllers.sistema_controller import SistemaController
from src.controllers.usuario_controller import UsuarioController
from src.middlewares.error_handler import register_error_handlers
from src.models.database import Database
from src.models.pedido_model import PedidoModel
from src.models.produto_model import ProdutoModel
from src.models.sistema_model import SistemaModel
from src.models.usuario_model import UsuarioModel
from src.services.notificacao_service import NotificacaoService
from src.views.routes import register_routes

FORMATO_DE_LOG = "%(asctime)s %(levelname)s %(name)s %(message)s"

logger = logging.getLogger(__name__)


def create_app(settings=None):
    logging.basicConfig(level=logging.INFO, format=FORMATO_DE_LOG)
    settings = settings or load_settings()

    app = Flask(__name__)
    app.config.update(SECRET_KEY=settings.secret_key, DEBUG=settings.debug, SETTINGS=settings)
    CORS(app)

    database = Database(settings.database_path)
    database.inicializar()
    logger.info("banco pronto em %s", settings.database_path)

    pedidos = PedidoModel(database)
    sistema = SistemaModel(database)
    register_routes(
        app,
        produtos=ProdutoController(ProdutoModel(database)),
        usuarios=UsuarioController(UsuarioModel(database)),
        pedidos=PedidoController(pedidos, NotificacaoService()),
        relatorios=RelatorioController(pedidos),
        sistema=SistemaController(sistema, settings.debug),
        admin=AdminController(sistema),
    )
    register_error_handlers(app)
    return app
