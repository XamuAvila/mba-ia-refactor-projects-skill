from flask import jsonify

from src.controllers.request_data import INVALID_DATA, read_object, require_scalar
from src.errors import AuthenticationError, ForbiddenError, ValidationError


class AuthController:
    def __init__(self, users):
        self.users = users

    def login(self):
        data = read_object()
        email, password = data.get("email"), data.get("password")
        if not email or not password:
            raise ValidationError("Email e senha são obrigatórios")

        user = self.users.find_by_email(require_scalar(email, INVALID_DATA))
        if not user:
            raise AuthenticationError("Credenciais inválidas")
        if not isinstance(password, str):
            raise ValidationError(INVALID_DATA)
        if not user.check_password(password):
            raise AuthenticationError("Credenciais inválidas")
        if not user.active:
            raise ForbiddenError("Usuário inativo")

        return jsonify(
            {
                "message": "Login realizado com sucesso",
                "user": user.to_dict(),
                # marcador sem valor de segurança: nenhuma rota confere identidade
                "token": f"fake-jwt-token-{user.id}",
            }
        ), 200
