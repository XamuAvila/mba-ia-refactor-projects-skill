# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo. Um banco antigo, com senhas em texto, tem as senhas convertidas para hash no boot.

## Configuração

Variáveis de ambiente (modelo em `.env.example`):

| Variável | Padrão | Uso |
| --- | --- | --- |
| `SECRET_KEY` | aleatória a cada boot | chave de assinatura do Flask |
| `DEBUG` | `false` | liga o modo de depuração |
| `HOST` | `127.0.0.1` | use `0.0.0.0` para aceitar conexões externas |
| `PORT` | `5000` | porta HTTP |
| `DATABASE_PATH` | `loja.db` | arquivo do banco |

A API não tem autenticação: `/admin/query` e `/admin/reset-db` leem, alteram e apagam o banco para quem alcançar a porta. Não a exponha sem proteção na rede.

## Estrutura

```
app.py              ponto de entrada
src/app.py          composition root
src/config/         leitura do ambiente
src/models/         dados, regras de negócio e transações
src/controllers/    validação da entrada e respostas HTTP
src/views/          rotas
src/middlewares/    tratamento central de erros
src/services/       avisos ao cliente (sem canal configurado, só log)
```

## Verificação

```bash
pip install -r requirements-dev.txt
ruff check .
lint-imports
cd bruno && bru run --env local   # com a aplicação no ar
```
