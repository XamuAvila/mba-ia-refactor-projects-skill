# task-manager-api

API de Task Manager em Python/Flask: tasks, usuários, categorias, login e relatórios.

## Como rodar

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python seed.py
.venv/bin/python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O `seed.py` recria o conteúdo do banco SQLite
(`instance/tasks.db`) com usuários, categorias e tasks de exemplo; rode-o antes do primeiro boot.

Bancos criados por versões anteriores guardam a senha em outro formato e o login com eles falha:
rode o `seed.py` de novo.

## Configuração

A aplicação lê variáveis de ambiente. O `.env.example` lista todas; o arquivo `.env` não é carregado
sozinho, então exporte antes de subir (`set -a; . ./.env; set +a`).

| Variável | Padrão |
| --- | --- |
| `SECRET_KEY` | chave aleatória gerada a cada boot |
| `DATABASE_URL` | `sqlite:///tasks.db` |
| `HOST` | `127.0.0.1` (use `0.0.0.0` para aceitar conexões de fora) |
| `PORT` | `5000` |
| `DEBUG` | `false` |

## Estrutura

```
src/
├── app.py           composition root
├── config/          leitura do ambiente
├── models/          entidades, consultas e regras de negócio
├── controllers/     validação da entrada e resposta HTTP
├── views/           método e caminho de cada rota
├── middlewares/     tratamento central de erros
└── errors.py        falhas previstas e seus status
```

## Verificação

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check . && .venv/bin/lint-imports
cd bruno && npx -y @usebruno/cli@4 run --env local   # com a aplicação no ar e o banco recém-populado
```

## Limitação conhecida

Nenhuma rota exige autenticação e o token devolvido pelo `/login` é um marcador sem valor de segurança.
Não exponha esta API fora de um ambiente de estudo sem antes implementar autenticação e autorização.
