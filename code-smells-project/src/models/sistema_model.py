"""Operações sobre o banco inteiro: diagnóstico e rotas administrativas."""

TABELAS_EM_ORDEM_DE_EXCLUSAO = ("itens_pedido", "pedidos", "produtos", "usuarios")


class SistemaModel:
    def __init__(self, database):
        self.database = database

    def contagens(self):
        with self.database.sessao() as conexao:
            linha = conexao.execute(
                "SELECT (SELECT COUNT(*) FROM produtos) AS produtos, "
                "(SELECT COUNT(*) FROM usuarios) AS usuarios, "
                "(SELECT COUNT(*) FROM pedidos) AS pedidos"
            ).fetchone()
            return dict(linha)

    def apagar_tudo(self):
        with self.database.sessao() as conexao:
            for tabela in TABELAS_EM_ORDEM_DE_EXCLUSAO:
                conexao.execute(f"DELETE FROM {tabela}")  # noqa: S608 - nomes fixos acima

    def executar(self, sql):
        """Roda o SQL recebido. Devolve as linhas de um SELECT ou None para os demais comandos."""
        with self.database.sessao() as conexao:
            cursor = conexao.execute(sql)
            if sql.strip().upper().startswith("SELECT"):
                return [dict(linha) for linha in cursor.fetchall()]
            return None
