# ADR-001: Estrutura de pastas do MVC

- Status: aceito
- Data: 2026-12-26

## Contexto

Os três projetos partem de lugares diferentes: quatro arquivos soltos (Python), uma classe única (Node) e camadas parciais sem controllers (Python). A Fase 3 precisa gerar a mesma estrutura nos três, nas duas linguagens, dentro dos caminhos que o enunciado mostra (`src/config/settings`, `src/models`, `src/views/routes`, `src/controllers`, `src/middlewares/error_handler`, `src/app`).

## Decisão

```
<projeto>/
├── src/
│   ├── config/settings          único lugar que lê o ambiente
│   ├── models/                  dados, entidades e regras de negócio
│   │   ├── database             conexão ou ORM, schema e seed
│   │   └── <entidade>_model
│   ├── controllers/
│   │   └── <entidade>_controller  lê a requisição, chama models, monta a resposta
│   ├── views/routes             só liga método e caminho a um controller
│   ├── middlewares/             tratamento central de erros e guardas
│   ├── services/                opcional: só I/O externo (e-mail, gateway)
│   └── app                      composition root: cria, injeta e registra
└── app.py                       só em Python, se era o comando de entrada
```

Nomes de arquivo: `snake_case` em Python (`item_model.py`), `kebab-case` em JavaScript (`item-model.js`).

Dependências apontam para dentro: `views → controllers → models → config`.

- `views` não importa `models`.
- `models` não importa `controllers` nem `views` e não conhece a requisição HTTP.
- `middlewares` depende só de `config`.
- Só `src/app` conhece todas as camadas.

## Alternativas descartadas

- Pastas por domínio (`src/<dominio>/{model,controller,routes}`): escala melhor, mas foge dos caminhos do enunciado.
- Camada de repositório separada dos models: nenhum dos três projetos tem tamanho para isso.
- Manter `models/`, `routes/` e `utils/` na raiz no terceiro projeto: a estrutura deixaria de ser igual nos três.

## Consequências

- O comando original de cada projeto continua valendo (`python app.py`, `npm start`).
- As regras de dependência são verificadas pelo lint (import-linter no Python, plugins GritQL do Biome no Node).
