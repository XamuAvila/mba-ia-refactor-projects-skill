"""Leitura do corpo da requisição e recusa de entrada inválida."""

from flask import abort, jsonify, make_response, request
from werkzeug.exceptions import BadRequest, UnsupportedMediaType

from src.models.produto_model import DADOS_INVALIDOS


def recusar(mensagem=DADOS_INVALIDOS, status=400):
    abort(make_response(jsonify({"erro": mensagem}), status))


def ler_json():
    try:
        return request.get_json()
    except (BadRequest, UnsupportedMediaType):
        recusar()


def ler_objeto(*, aceita_vazio=True):
    """Corpo que precisa ser um objeto JSON."""
    dados = ler_json()
    if not isinstance(dados, dict) or not (dados or aceita_vazio):
        recusar()
    return dados
