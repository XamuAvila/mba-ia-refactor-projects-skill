"""Traduz exceções em respostas JSON. A sessão do banco é desfeita ao fim da requisição."""

import logging

from flask import jsonify, request
from werkzeug.exceptions import HTTPException

from src.errors import AppError

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handled(error):
        if error.status >= 500:
            logger.error("%s em %s %s", error.message, request.method, request.path, exc_info=error.__cause__)
        return jsonify({"error": error.message}), error.status

    @app.errorhandler(OverflowError)
    def number_out_of_range(_error):
        return jsonify({"error": "Dados inválidos"}), 400

    @app.errorhandler(Exception)
    def unexpected(error):
        if isinstance(error, HTTPException):
            return error
        logger.exception("erro não tratado em %s %s", request.method, request.path)
        return jsonify({"error": "Erro interno"}), 500
