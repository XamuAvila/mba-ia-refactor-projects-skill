import logging

from flask import jsonify

from src.config.settings import AMBIENTE, MASCARA, VERSAO

ENDPOINTS = {
    "produtos": "/produtos",
    "usuarios": "/usuarios",
    "pedidos": "/pedidos",
    "login": "/login",
    "relatorios": "/relatorios/vendas",
    "health": "/health",
}

logger = logging.getLogger(__name__)


class SistemaController:
    def __init__(self, sistema, debug):
        self.sistema = sistema
        self.debug = debug

    def raiz(self):
        return jsonify({"mensagem": "Bem-vindo à API da Loja", "versao": VERSAO, "endpoints": ENDPOINTS})

    def saude(self):
        # Trata a falha aqui para manter as chaves próprias da rota de saúde.
        try:
            contagens = self.sistema.contagens()
        except Exception:
            logger.exception("verificação de saúde falhou")
            return jsonify({"status": "erro", "detalhes": "Erro interno"}), 500

        return jsonify(
            {
                "status": "ok",
                "database": "connected",
                "counts": contagens,
                "versao": VERSAO,
                "ambiente": AMBIENTE,
                "db_path": MASCARA,
                "debug": self.debug,
                "secret_key": MASCARA,
            }
        ), 200
