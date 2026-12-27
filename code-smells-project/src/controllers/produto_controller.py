import logging
import math

from flask import jsonify, request

from src.controllers.entrada import ler_json, recusar
from src.models.produto_model import ProdutoInvalido, validar_produto

NAO_ENCONTRADO = "Produto não encontrado"

logger = logging.getLogger(__name__)


def _validar(dados, *, novo):
    if not dados:
        recusar()
    try:
        return validar_produto(dados, novo=novo)
    except ProdutoInvalido as erro:
        recusar(str(erro))


def _ler_preco(parametro):
    texto = request.args.get(parametro)
    if not texto:
        return None
    try:
        valor = float(texto)
    except ValueError:
        recusar()
    if not math.isfinite(valor):
        recusar()
    return valor or None  # zero sempre significou "sem filtro"


class ProdutoController:
    def __init__(self, produtos):
        self.produtos = produtos

    def listar(self):
        produtos = self.produtos.listar()
        logger.info("produtos listados total=%s", len(produtos))
        return jsonify({"dados": produtos, "sucesso": True}), 200

    def buscar(self, produto_id):
        produto = self.produtos.buscar_por_id(produto_id)
        if produto is None:
            return jsonify({"erro": NAO_ENCONTRADO, "sucesso": False}), 404
        return jsonify({"dados": produto, "sucesso": True}), 200

    def pesquisar(self):
        resultados = self.produtos.pesquisar(
            request.args.get("q", ""),
            request.args.get("categoria", ""),
            _ler_preco("preco_min"),
            _ler_preco("preco_max"),
        )
        return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200

    def criar(self):
        produto_id = self.produtos.criar(_validar(ler_json(), novo=True))
        logger.info("produto criado produto_id=%s", produto_id)
        return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    def atualizar(self, produto_id):
        dados = ler_json()
        self._exigir_existente(produto_id)
        self.produtos.atualizar(produto_id, _validar(dados, novo=False))
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    def deletar(self, produto_id):
        self._exigir_existente(produto_id)
        self.produtos.excluir(produto_id)
        logger.info("produto excluído produto_id=%s", produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

    def _exigir_existente(self, produto_id):
        if self.produtos.buscar_por_id(produto_id) is None:
            recusar(NAO_ENCONTRADO, 404)
