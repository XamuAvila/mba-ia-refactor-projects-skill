from src.models.tipos import eh_numero

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"
NOME_MINIMO = 2
NOME_MAXIMO = 200
CAMPOS_OBRIGATORIOS = (
    ("nome", "Nome é obrigatório"),
    ("preco", "Preço é obrigatório"),
    ("estoque", "Estoque é obrigatório"),
)
CAMPOS_NAO_NEGATIVOS = (
    ("preco", "Preço não pode ser negativo"),
    ("estoque", "Estoque não pode ser negativo"),
)
COLUNAS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")
DADOS_INVALIDOS = "Dados inválidos"


class ProdutoInvalido(ValueError):
    pass


def validar_produto(dados, *, novo):
    """Devolve os campos prontos para gravar.

    Só a criação confere tamanho do nome e categoria: a edição sempre aceitou esses valores.
    """
    if not isinstance(dados, (dict, list, str)):
        raise ProdutoInvalido(DADOS_INVALIDOS)
    for campo, mensagem in CAMPOS_OBRIGATORIOS:
        if campo not in dados:
            raise ProdutoInvalido(mensagem)
    if not isinstance(dados, dict):
        raise ProdutoInvalido(DADOS_INVALIDOS)

    produto = {
        "nome": dados["nome"],
        "descricao": dados.get("descricao", ""),
        "preco": dados["preco"],
        "estoque": dados["estoque"],
        "categoria": dados.get("categoria", CATEGORIA_PADRAO),
    }
    for campo, mensagem in CAMPOS_NAO_NEGATIVOS:
        if not eh_numero(produto[campo]):
            raise ProdutoInvalido(DADOS_INVALIDOS)
        if produto[campo] < 0:
            raise ProdutoInvalido(mensagem)

    if not isinstance(produto["nome"], str):
        raise ProdutoInvalido(DADOS_INVALIDOS)
    if novo:
        _validar_cadastro(produto)
    if not isinstance(produto["descricao"], str) or not isinstance(produto["categoria"], str):
        raise ProdutoInvalido(DADOS_INVALIDOS)
    return produto


def _validar_cadastro(produto):
    if len(produto["nome"]) < NOME_MINIMO:
        raise ProdutoInvalido("Nome muito curto")
    if len(produto["nome"]) > NOME_MAXIMO:
        raise ProdutoInvalido("Nome muito longo")
    if produto["categoria"] not in CATEGORIAS_VALIDAS:
        raise ProdutoInvalido(f"Categoria inválida. Válidas: {list(CATEGORIAS_VALIDAS)}")


def _serializar(linha):
    return {coluna: linha[coluna] for coluna in COLUNAS}


class ProdutoModel:
    def __init__(self, database):
        self.database = database

    def listar(self):
        with self.database.sessao() as conexao:
            return [_serializar(linha) for linha in conexao.execute("SELECT * FROM produtos")]

    def buscar_por_id(self, produto_id):
        with self.database.sessao() as conexao:
            linha = conexao.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
            return _serializar(linha) if linha else None

    def pesquisar(self, termo, categoria, preco_min, preco_max):
        filtros = {"termo": termo, "categoria": categoria, "preco_min": preco_min, "preco_max": preco_max}
        with self.database.sessao() as conexao:
            linhas = conexao.execute(
                """
                SELECT * FROM produtos
                WHERE (:termo = '' OR nome LIKE '%' || :termo || '%' OR descricao LIKE '%' || :termo || '%')
                  AND (:categoria = '' OR categoria = :categoria)
                  AND (:preco_min IS NULL OR preco >= :preco_min)
                  AND (:preco_max IS NULL OR preco <= :preco_max)
                """,
                filtros,
            )
            return [_serializar(linha) for linha in linhas]

    def criar(self, produto):
        with self.database.sessao() as conexao:
            return conexao.execute(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
                "VALUES (:nome, :descricao, :preco, :estoque, :categoria)",
                produto,
            ).lastrowid

    def atualizar(self, produto_id, produto):
        with self.database.sessao() as conexao:
            conexao.execute(
                "UPDATE produtos SET nome = :nome, descricao = :descricao, preco = :preco, "
                "estoque = :estoque, categoria = :categoria WHERE id = :id",
                {**produto, "id": produto_id},
            )

    def excluir(self, produto_id):
        with self.database.sessao() as conexao:
            conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
