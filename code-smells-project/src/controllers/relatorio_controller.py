from flask import jsonify


class RelatorioController:
    def __init__(self, pedidos):
        self.pedidos = pedidos

    def vendas(self):
        return jsonify({"dados": self.pedidos.relatorio_vendas(), "sucesso": True}), 200
