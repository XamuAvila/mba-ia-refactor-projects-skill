from werkzeug.routing import IntegerConverter

from src.config.settings import INTEIRO_MAXIMO


class IdConverter(IntegerConverter):
    """Inteiro de rota limitado ao que o banco guarda: um id maior nunca existe."""

    def to_python(self, value):
        return min(super().to_python(value), INTEIRO_MAXIMO)


def register_routes(app, *, produtos, usuarios, pedidos, relatorios, sistema, admin):
    app.url_map.converters["id"] = IdConverter
    rotas = (
        ("GET", "/", "index", sistema.raiz),
        ("GET", "/health", "health_check", sistema.saude),
        ("GET", "/produtos", "listar_produtos", produtos.listar),
        ("GET", "/produtos/busca", "buscar_produtos", produtos.pesquisar),
        ("GET", "/produtos/<id:produto_id>", "buscar_produto", produtos.buscar),
        ("POST", "/produtos", "criar_produto", produtos.criar),
        ("PUT", "/produtos/<id:produto_id>", "atualizar_produto", produtos.atualizar),
        ("DELETE", "/produtos/<id:produto_id>", "deletar_produto", produtos.deletar),
        ("GET", "/usuarios", "listar_usuarios", usuarios.listar),
        ("GET", "/usuarios/<id:usuario_id>", "buscar_usuario", usuarios.buscar),
        ("POST", "/usuarios", "criar_usuario", usuarios.criar),
        ("POST", "/login", "login", usuarios.login),
        ("POST", "/pedidos", "criar_pedido", pedidos.criar),
        ("GET", "/pedidos", "listar_todos_pedidos", pedidos.listar),
        ("GET", "/pedidos/usuario/<id:usuario_id>", "listar_pedidos_usuario", pedidos.listar_do_usuario),
        ("PUT", "/pedidos/<id:pedido_id>/status", "atualizar_status_pedido", pedidos.atualizar_status),
        ("GET", "/relatorios/vendas", "relatorio_vendas", relatorios.vendas),
        ("POST", "/admin/reset-db", "reset_database", admin.resetar_banco),
        ("POST", "/admin/query", "executar_query", admin.executar_query),
    )
    for metodo, caminho, nome, handler in rotas:
        app.add_url_rule(caminho, nome, handler, methods=[metodo])
