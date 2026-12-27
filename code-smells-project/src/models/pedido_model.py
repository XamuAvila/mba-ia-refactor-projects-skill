STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_APROVADO, "enviado", "entregue", STATUS_CANCELADO)
# (faturamento acima de, taxa), da maior faixa para a menor
FAIXAS_DESCONTO = ((10000, 0.1), (5000, 0.05), (1000, 0.02))
PRODUTO_REMOVIDO = "Desconhecido"

CONSULTA_PEDIDOS = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           i.id AS item_id, i.produto_id, i.quantidade, i.preco_unitario,
           pr.id AS produto_existente, pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
    WHERE :usuario_id IS NULL OR p.usuario_id = :usuario_id
    ORDER BY p.id, i.id
"""


class PedidoRecusado(ValueError):
    pass


class StatusInvalido(ValueError):
    pass


def calcular_desconto(faturamento):
    for minimo, taxa in FAIXAS_DESCONTO:
        if faturamento > minimo:
            return faturamento * taxa
    return 0


def _sem_estoque(produto):
    return PedidoRecusado(f"Estoque insuficiente para {produto['nome']}")


def _agrupar(linhas):
    pedidos = {}
    for linha in linhas:
        pedido = pedidos.setdefault(
            linha["id"],
            {campo: linha[campo] for campo in ("id", "usuario_id", "status", "total", "criado_em")}
            | {"itens": []},
        )
        if linha["item_id"] is None:
            continue
        existe = linha["produto_existente"] is not None
        pedido["itens"].append(
            {
                "produto_id": linha["produto_id"],
                "produto_nome": linha["produto_nome"] if existe else PRODUTO_REMOVIDO,
                "quantidade": linha["quantidade"],
                "preco_unitario": linha["preco_unitario"],
            }
        )
    return list(pedidos.values())


class PedidoModel:
    def __init__(self, database):
        self.database = database

    def criar(self, usuario_id, itens):
        """Grava pedido, itens e baixa de estoque numa só transação."""
        with self.database.sessao() as conexao:
            conferidos = []
            total = 0
            for item in itens:
                produto = self._conferir_item(conexao, item)
                total = total + produto["preco"] * item["quantidade"]
                conferidos.append((item, produto))

            pedido_id = conexao.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, STATUS_PENDENTE, total),
            ).lastrowid

            for item, produto in conferidos:
                conexao.execute(
                    "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                    "VALUES (?, ?, ?, ?)",
                    (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
                )
                # A condição no UPDATE cobre item repetido no pedido e pedidos concorrentes.
                baixados = conexao.execute(
                    "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                    (item["quantidade"], produto["id"], item["quantidade"]),
                ).rowcount
                if not baixados:
                    raise _sem_estoque(produto)

        return {"pedido_id": pedido_id, "total": total}

    def _conferir_item(self, conexao, item):
        produto = conexao.execute(
            "SELECT id, nome, preco, estoque FROM produtos WHERE id = ?", (item["produto_id"],)
        ).fetchone()
        if produto is None:
            raise PedidoRecusado(f"Produto {item['produto_id']} não encontrado")
        if produto["estoque"] < item["quantidade"]:
            raise _sem_estoque(produto)
        return produto

    def listar(self, usuario_id=None):
        with self.database.sessao() as conexao:
            return _agrupar(conexao.execute(CONSULTA_PEDIDOS, {"usuario_id": usuario_id}))

    def atualizar_status(self, pedido_id, status):
        if status not in STATUS_VALIDOS:
            raise StatusInvalido("Status inválido")
        with self.database.sessao() as conexao:
            conexao.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))

    def relatorio_vendas(self):
        with self.database.sessao() as conexao:
            resumo = conexao.execute(
                """
                SELECT COUNT(*) AS pedidos,
                       COALESCE(SUM(total), 0) AS faturamento,
                       COALESCE(SUM(status = ?), 0) AS pendentes,
                       COALESCE(SUM(status = ?), 0) AS aprovados,
                       COALESCE(SUM(status = ?), 0) AS cancelados
                FROM pedidos
                """,
                (STATUS_PENDENTE, STATUS_APROVADO, STATUS_CANCELADO),
            ).fetchone()

        total_pedidos, faturamento = resumo["pedidos"], resumo["faturamento"]
        desconto = calcular_desconto(faturamento)
        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": resumo["pendentes"],
            "pedidos_aprovados": resumo["aprovados"],
            "pedidos_cancelados": resumo["cancelados"],
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
        }
