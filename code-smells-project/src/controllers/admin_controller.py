"""Rotas administrativas. Não exigem identidade: proteja-as na rede antes de expor o serviço."""

import logging

from flask import jsonify, request

from src.controllers.entrada import recusar

logger = logging.getLogger(__name__)


class AdminController:
    def __init__(self, sistema):
        self.sistema = sistema

    def resetar_banco(self):
        self.sistema.apagar_tudo()
        logger.warning("banco apagado por rota sem autenticação ip=%s", request.remote_addr)
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    def executar_query(self):
        dados = request.get_json()
        if not isinstance(dados, dict):
            recusar()
        sql = dados.get("sql", "")
        if not sql:
            recusar("Query não informada")
        if not isinstance(sql, str):
            recusar()

        logger.warning("SQL recebido por rota sem autenticação ip=%s", request.remote_addr)
        linhas = self.sistema.executar(sql)
        if linhas is None:
            return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
        return jsonify({"dados": linhas, "sucesso": True}), 200
