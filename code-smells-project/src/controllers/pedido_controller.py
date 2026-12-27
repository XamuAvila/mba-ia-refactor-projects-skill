from flask import jsonify

from src.controllers.entrada import ler_objeto, recusar
from src.models.pedido_model import PedidoRecusado, StatusInvalido
from src.models.tipos import eh_numero, eh_referencia


def _item_valido(item):
    return (
        isinstance(item, dict)
        and eh_referencia(item.get("produto_id"))
        and eh_numero(item.get("quantidade"))
    )


class PedidoController:
    def __init__(self, pedidos, notificacoes):
        self.pedidos = pedidos
        self.notificacoes = notificacoes

    def criar(self):
        dados = ler_objeto(aceita_vazio=False)
        usuario_id, itens = dados.get("usuario_id"), dados.get("itens", [])
        if not usuario_id:
            recusar("Usuario ID é obrigatório")
        if not itens:
            recusar("Pedido deve ter pelo menos 1 item")
        if not (eh_referencia(usuario_id) and isinstance(itens, list) and all(map(_item_valido, itens))):
            recusar()

        try:
            resultado = self.pedidos.criar(usuario_id, itens)
        except PedidoRecusado as erro:
            return jsonify({"erro": str(erro), "sucesso": False}), 400

        self.notificacoes.pedido_criado(resultado["pedido_id"], usuario_id)
        return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201

    def listar(self):
        return jsonify({"dados": self.pedidos.listar(), "sucesso": True}), 200

    def listar_do_usuario(self, usuario_id):
        return jsonify({"dados": self.pedidos.listar(usuario_id), "sucesso": True}), 200

    def atualizar_status(self, pedido_id):
        status = ler_objeto().get("status", "")
        try:
            self.pedidos.atualizar_status(pedido_id, status)
        except StatusInvalido as erro:
            recusar(str(erro))
        self.notificacoes.status_alterado(pedido_id, status)
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
