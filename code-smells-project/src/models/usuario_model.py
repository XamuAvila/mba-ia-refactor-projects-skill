from src.config.settings import MASCARA
from src.models.senha import confere, gerar_hash

TIPO_PADRAO = "cliente"


def _perfil(linha):
    return {campo: linha[campo] for campo in ("id", "nome", "email", "tipo")}


def _serializar(linha):
    return {**_perfil(linha), "senha": MASCARA, "criado_em": linha["criado_em"]}


class UsuarioModel:
    def __init__(self, database):
        self.database = database

    def listar(self):
        with self.database.sessao() as conexao:
            return [_serializar(linha) for linha in conexao.execute("SELECT * FROM usuarios")]

    def buscar_por_id(self, usuario_id):
        with self.database.sessao() as conexao:
            linha = conexao.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
            return _serializar(linha) if linha else None

    def criar(self, nome, email, senha):
        with self.database.sessao() as conexao:
            return conexao.execute(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                (nome, email, gerar_hash(senha), TIPO_PADRAO),
            ).lastrowid

    def autenticar(self, email, senha):
        """O e-mail pode se repetir: vale o primeiro cadastro cuja senha confere."""
        with self.database.sessao() as conexao:
            consulta = "SELECT * FROM usuarios WHERE email = ? ORDER BY id"
            linhas = conexao.execute(consulta, (email,)).fetchall()
        return next((_perfil(linha) for linha in linhas if confere(senha, linha["senha"])), None)
