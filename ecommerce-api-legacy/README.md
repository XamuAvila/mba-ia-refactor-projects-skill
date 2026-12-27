# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`; a coleção Bruno está em `bruno/`.

## Configuração

Tudo vem do ambiente e tem padrão para desenvolvimento. O modelo está em `.env.example`; para usá-lo, `node --env-file=.env src/app.js`.

| Variável | Padrão | Uso |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | Interface de escuta. Para acesso de fora da máquina, `0.0.0.0` |
| `PORT` | `3000` | Porta HTTP |
| `DATABASE_FILE` | `:memory:` | Arquivo do SQLite |
| `PAYMENT_GATEWAY_KEY` | vazio | Chave do gateway. A aprovação ainda é simulada |
| `SEED_PASSWORD` | aleatória | Senha do usuário do seed |

## Estrutura

```
src/
  config/        ambiente e logger
  models/        conexão, schema, consultas, transações e cálculos
  controllers/   validação da entrada e resposta HTTP
  views/         rotas
  middlewares/   tratamento de erros
  services/      gateway de pagamento
  app.js         composition root
```

## Lint

```bash
npx biome check .
```

`/api/admin/financial-report` e `DELETE /api/users/:id` não exigem autenticação. Não exponha a aplicação sem protegê-las.
