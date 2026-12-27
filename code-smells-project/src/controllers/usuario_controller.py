import logging

from flask import jsonify, request

from src.controllers.entrada import ler_objeto, recusar

logger = logging.getLogger(__name__)


def _exigir_textos(mensagem_ausente, *valores):
    if not all(valores):
        recusar(mensagem_ausente)
    if not all(isinstance(valor, str) for valor in valores):
        recusar()


class UsuarioController:
    def __init__(self, usuarios):
        self.usuarios = usuarios

    def listar(self):
        return jsonify({"dados": self.usuarios.listar(), "sucesso": True}), 200

    def buscar(self, usuario_id):
        usuario = self.usuarios.buscar_por_id(usuario_id)
        if usuario is None:
            return jsonify({"erro": "Usuário não encontrado"}), 404
        return jsonify({"dados": usuario, "sucesso": True}), 200

    def criar(self):
        dados = ler_objeto(aceita_vazio=False)
        nome, email, senha = (dados.get(campo, "") for campo in ("nome", "email", "senha"))
        _exigir_textos("Nome, email e senha são obrigatórios", nome, email, senha)

        usuario_id = self.usuarios.criar(nome, email, senha)
        logger.info("usuário criado usuario_id=%s", usuario_id)
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201

    def login(self):
        dados = ler_objeto()
        email, senha = dados.get("email", ""), dados.get("senha", "")
        _exigir_textos("Email e senha são obrigatórios", email, senha)

        usuario = self.usuarios.autenticar(email, senha)
        if usuario is None:
            logger.info("login recusado ip=%s", request.remote_addr)
            return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
        logger.info("login aceito usuario_id=%s", usuario["id"])
        return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
