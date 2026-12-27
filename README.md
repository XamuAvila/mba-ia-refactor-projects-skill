# Skill `refactor-arch`: auditoria e refatoração para MVC

Fork de [devfullcycle/mba-ia-refactor-projects-skill](https://github.com/devfullcycle/mba-ia-refactor-projects-skill). O enunciado completo está no repositório base.

## Análise Manual

Feita lendo o código original, antes de escrever a skill. Os números de linha se referem ao commit inicial do repositório base.

### Projeto 1: `code-smells-project` (Python/Flask, e-commerce)

| Severidade | Problema | Onde | Por que importa |
| --- | --- | --- | --- |
| CRITICAL | SQL montado por concatenação | `models.py:28,47-50,57-61,109-111,291-297` | O login aceita `' OR '1'='1' --` como e-mail e entra como administrador, sem senha (reproduzido). |
| CRITICAL | Rotas `/admin/query` e `/admin/reset-db` sem autenticação | `app.py:47-57,59-78` | Qualquer pessoa executa SQL arbitrário ou apaga o banco inteiro. |
| CRITICAL | `SECRET_KEY` no código e devolvida pelo `/health` | `app.py:7`, `controllers.py:285-289` | O segredo vaza para quem chamar uma rota pública (reproduzido). |
| CRITICAL | Senhas em texto puro e devolvidas pela API | `database.py:76-78`, `models.py:83,99,127-128` | `GET /usuarios` entrega a senha de todos os usuários. |
| HIGH | Modo debug ligado com `host="0.0.0.0"` | `app.py:8,88` | O depurador do Werkzeug exposto na rede permite executar código no servidor. |
| HIGH | Conexão global mutável compartilhada entre threads | `database.py:4-11` | Sem injeção de dependência; uma requisição pode confirmar a transação de outra e não há como testar isolado. |
| HIGH | `models.py` concentra quatro domínios: SQL, regra de negócio e formatação | `models.py:1-314` | Qualquer mudança toca o mesmo arquivo. |
| MEDIUM | Queries N+1 na listagem de pedidos | `models.py:187-199,219-231` | Uma consulta por pedido e outra por item. |
| MEDIUM | Duplicação de mapeamento, listagem de pedidos e validação | `models.py:12-21,31-40,171-233,304-313`, `controllers.py:31-50,74-90` | A correção precisa ser repetida e as cópias já divergem. |
| MEDIUM | Validação ausente | `controllers.py:169-171,195-201,239-245`, `models.py:139-166` | Quantidade negativa gera total negativo e aumenta o estoque; login sem corpo vira erro 500. |
| MEDIUM | Sem tratamento central de erros; `str(e)` vai para o cliente | `controllers.py:12,22,62,126,220` | Detalhes internos vazam e cada rota repete o mesmo `try/except`. |
| LOW | Números e listas mágicas | `models.py:257-262`, `controllers.py:47-52,242` | A regra de desconto não tem nome nem um lugar próprio. |
| LOW | `print` como log, com notificações fingidas | `controllers.py:8,57,208-210,248-250` | Sem nível nem filtro; parece que e-mail e SMS são enviados. |
| LOW | Imports sem uso e nomes ruins | `database.py:2`, `models.py:2,187,191`, `controllers.py:14` | `id` sombreia o builtin; `cursor2` e `cursor3` não dizem o que são. |

### Projeto 2: `ecommerce-api-legacy` (Node/Express, LMS com checkout)

| Severidade | Problema | Onde | Por que importa |
| --- | --- | --- | --- |
| CRITICAL | Credenciais de produção no código | `src/utils.js:1-7` | Senha de banco e chave `pk_live` ficam no histórico do git. |
| CRITICAL | Número do cartão e chave do gateway no log | `src/AppManager.js:45` | Vazamento de dado de pagamento. |
| CRITICAL | Hash de senha caseiro e senha padrão `123456` | `src/utils.js:17-23`, `src/AppManager.js:18,68` | O "hash" é um par de caracteres base64 repetido cinco vezes: sobram 12 bits da senha. Conta criada sem senha recebe uma conhecida. |
| CRITICAL | God Class: schema, seed, rotas, pagamento e relatório | `src/AppManager.js:4-139` | Nenhuma regra pode ser testada sem subir servidor e banco. |
| HIGH | Cartão enviado como número derruba o processo | `src/AppManager.js:46` | Uma única requisição tira a API do ar (reproduzido: `TypeError: cc.startsWith is not a function`). |
| HIGH | Checkout sem transação; usuário criado antes de o pagamento ser aprovado | `src/AppManager.js:50-63,66-72` | Falha no meio deixa matrícula sem pagamento; cartão recusado deixa usuário cadastrado. |
| HIGH | Exclusão de usuário deixa matrículas e pagamentos órfãos | `src/AppManager.js:131-137` | Corrompe o relatório financeiro. A própria resposta admite o problema. |
| HIGH | Relatório financeiro e exclusão de usuário sem autenticação | `src/AppManager.js:80,131` | Expõe nomes e receita e permite apagar contas. |
| HIGH | Estado global mutável | `src/utils.js:9-15`, `src/AppManager.js:59` | Cache sem limite, compartilhado entre requisições. |
| MEDIUM | N+1 no relatório financeiro, com contadores manuais | `src/AppManager.js:83-126` | Consultas crescem com o número de matrículas e a ordem do resultado varia. |
| MEDIUM | Erros de banco ignorados e sem tratamento central | `src/AppManager.js:57,92,104-106,133-135` | Um erro vira exceção não tratada ou sucesso falso. |
| MEDIUM | Validação de entrada insuficiente | `src/AppManager.js:29-35` | E-mail sem formato, tipos não conferidos. |
| LOW | Nomes de uma letra | `src/AppManager.js:29-33` | `u`, `e`, `p`, `cid`, `cc` obrigam a ler o corpo da requisição. |
| LOW | Números mágicos | `src/AppManager.js:46,68`, `src/utils.js:19-22` | A regra de aprovação do cartão é um `"4"` solto. |
| LOW | Código morto | `src/utils.js:2-5,10`, `src/AppManager.js:2` | `totalRevenue` e as credenciais de SMTP e banco não são usados. |

### Projeto 3: `task-manager-api` (Python/Flask, já com camadas)

| Severidade | Problema | Onde | Por que importa |
| --- | --- | --- | --- |
| CRITICAL | Senha com MD5 sem salt | `models/user.py:27-32` | Quebrável em segundos. |
| CRITICAL | Hash da senha devolvido pela API | `models/user.py:21` (usado em `routes/user_routes.py:33,85,129,209`) | Qualquer cliente recebe os hashes. |
| CRITICAL | Segredos no código | `app.py:13`, `services/notification_service.py:7-10` | `SECRET_KEY` e senha de SMTP versionadas. |
| CRITICAL | Token falso e nenhuma rota protegida; o cliente escolhe o próprio `role` | `routes/user_routes.py:52,71-78,210` | Qualquer um cria um administrador. |
| HIGH | Regra de negócio e agregação dentro das rotas | `routes/task_routes.py:85-154`, `routes/report_routes.py:12-101` | A camada de controller não existe; nada é testável sem HTTP. |
| HIGH | Modo debug ligado com `host='0.0.0.0'` | `app.py:34` | Execução de código pelo depurador. |
| MEDIUM | Queries N+1 | `routes/task_routes.py:41-57`, `routes/report_routes.py:53-68,159-165`, `routes/user_routes.py:22` | Uma consulta por linha listada. |
| MEDIUM | APIs obsoletas: `datetime.utcnow()` e `Query.get()` | `models/task.py:15-16,52`, `routes/task_routes.py:31,42,51,67`, `routes/report_routes.py:35,105` | `utcnow` está deprecated desde o Python 3.12 e `Query.get` é legado no SQLAlchemy 2. |
| MEDIUM | Cálculo de atraso repetido, ignorando `Task.is_overdue` | `routes/task_routes.py:30-39,71-80,283-287`, `routes/user_routes.py:171-180`, `routes/report_routes.py:33-37,132-135` | Seis cópias de uma regra que já existe no model. |
| MEDIUM | `except:` sem tipo e validação que quebra | `routes/task_routes.py:62,113,182,261`, `routes/report_routes.py:186,196-197` | Prioridade enviada como texto vira erro 500. |
| LOW | Imports sem uso | `app.py:7`, `routes/task_routes.py:7`, `routes/user_routes.py:6`, `utils/helpers.py:3-7` | Ruído que esconde dependências reais. |
| LOW | Números mágicos com constantes já definidas e ignoradas | `routes/task_routes.py:96-113`, `utils/helpers.py:110-116` | Os limites existem em dois lugares. |
| LOW | `print` como log | `routes/task_routes.py:149,153,219`, `services/notification_service.py:21` | Sem nível, sem filtro. |
| LOW | Booleanos escritos com `if/else` | `models/task.py:38-60`, `models/user.py:34-38` | Vinte linhas para o que cabe em quatro. |

## Construção da Skill

### Estrutura

O `SKILL.md` só diz o que fazer em cada fase e quando parar. O conhecimento fica em `references/`, e cada arquivo é lido na fase que o usa:

| Arquivo | Fase | Conteúdo |
| --- | --- | --- |
| `project-analysis.md` | 1 | como detectar linguagem, framework, banco, domínio, arquitetura e endpoints |
| `anti-patterns.md` | 2 | 21 anti-patterns com sinais de detecção e severidade |
| `report-template.md` | 2 | formato fixo do relatório e a pergunta final |
| `mvc-guidelines.md` | 3 | camadas, dependências permitidas e contrato da API |
| `playbook.md` | 3 | 14 transformações com código antes e depois |
| `validation.md` | 3 | linha de base, coleção de API e lint de arquitetura |

As decisões estão em [ADR-001](docs/adrs/ADR-001-estrutura-de-pastas.md) (pastas) e [ADR-002](docs/adrs/ADR-002-verificacoes-deterministicas.md) (verificações).

### Anti-patterns do catálogo

Entraram os problemas achados na análise manual, escritos como sinais genéricos: 6 CRITICAL (injeção, segredo no código, execução arbitrária, God Class, senha mal armazenada, dado sensível exposto), 6 HIGH (regra na rota, estado global, escrita sem transação, autenticação ausente, debug ligado, entrada que derruba o processo), 5 MEDIUM (N+1, duplicação, validação, erros sem tratamento central, API deprecated) e 4 LOW (números mágicos, nomes, código morto, `print` como log). Cada um aponta para a transformação do playbook que o corrige, menos código morto, que só precisa ser removido.

### Como ela continua agnóstica

- Nenhum arquivo da skill cita nome de arquivo, rota ou domínio dos projetos. `scripts/check.sh estrutura` procura os principais termos de cada domínio e falha se achar algum.
- Os sinais descrevem o comportamento ("SQL montado com texto da requisição"), e os exemplos cobrem Python e JavaScript.
- A estrutura alvo é a mesma nas duas linguagens. Só mudam a convenção de nomes e a ferramenta de lint.
- A cópia nos três projetos é idêntica, conferida com `diff -r`.

### Desafios encontrados

- **Autenticação contra contrato.** O primeiro desenho punha um token nas rotas administrativas. Isso quebraria "os endpoints originais continuam respondendo". A falta de autenticação virou finding com recomendação, e a Fase 3 não a implementa.
- **Regras da skill que se contradiziam.** O playbook mandava recusar entradas inválidas e a guideline mandava preservar as respostas. Nas execuções, isso deixou findings corrigidos só em parte. A guideline agora diz quem vence (o contrato) e como registrar o que ficou de fora.
- **Lint que reescreveria a própria skill.** O `biome.json` da referência usava `"includes": ["src/**"]`, mas o preset já inclui tudo e as listas se somam. O problema apareceu no projeto 2, num check sem escrita. A referência passou a usar exclusões.
- **Camada sem fiscal no Node.** O contrato do Python impedia middlewares de importar models; o do Node, não. Entrou um terceiro plugin GritQL, aplicado também ao projeto 2.
- **GritQL e grupos de captura.** Um grupo de captura no regex derruba o plugin; foi preciso usar `(?:...)`.

As correções dos itens 2 a 4 vieram depois das execuções. A skill não foi executada de novo por inteiro com elas; o que mudou no lint foi testado no projeto 2.

## Resultados

### Auditoria

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Relatório |
| --- | --- | --- | --- | --- | --- | --- |
| `code-smells-project` | 6 | 5 | 4 | 4 | 19 | [audit-project-1.md](reports/audit-project-1.md) |
| `ecommerce-api-legacy` | 4 | 6 | 4 | 4 | 18 | [audit-project-2.md](reports/audit-project-2.md) |
| `task-manager-api` | 4 | 3 | 9 | 4 | 20 | [audit-project-3.md](reports/audit-project-3.md) |

Cada execução rodou num agente separado, com contexto limpo e instruído a não ler a análise manual acima. Cada uma parou na pergunta da Fase 2 e seguiu com o `y` depois de uma conferência por amostragem das linhas citadas. As auditorias acharam os 14 problemas dela no projeto 1, os 15 no projeto 2 e 13 dos 14 no projeto 3. O que faltou foi um LOW: booleanos escritos com `if/else`.

### Antes e depois

| Projeto | Antes | Depois |
| --- | --- | --- |
| `code-smells-project` | `app.py`, `controllers.py`, `models.py` e `database.py` na raiz, com SQL nos quatro arquivos | `app.py` de entrada e `src/` com `config`, `models`, `controllers`, `views`, `middlewares`, `services` |
| `ecommerce-api-legacy` | uma classe, `AppManager.js`, com banco, rotas, pagamento e relatório | `src/` com as mesmas camadas; o pagamento foi para `services/payment-gateway.js` |
| `task-manager-api` | `models/`, `routes/`, `services/` e `utils/`, com a regra de negócio nas rotas e sem controllers | `src/` com as mesmas camadas; o código morto de `services/` e `utils/` saiu |

| Projeto | Coleção Bruno antes | Coleção Bruno depois | Findings corrigidos |
| --- | --- | --- | --- |
| `code-smells-project` | 27/27 requests, 57/57 asserções | 27/27, 57/57 | 12 de 19; 5 em parte |
| `ecommerce-api-legacy` | 7/7 requests, 12/12 asserções | 7/7, 12/12 | 16 de 18; 1 em parte |
| `task-manager-api` | 26/26 requests, 64/64 asserções | 26/26, 64/64 | 18 de 20; 1 em parte |

Nenhuma asserção mudou entre o antes e o depois.

### O que não foi corrigido

| Finding | Projetos | Motivo |
| --- | --- | --- |
| AP-10, autenticação ausente | 1, 2 e 3 | exigir login muda o contrato |
| AP-03, rotas `/admin/*` abertas | 1 | mesmo motivo; agora cada uso fica registrado no log |
| AP-15, validação (em parte) | 1, 2 e 3 | a regra foi recusar só o que causava erro 500 ou derrubava o processo; as exceções estão na lista abaixo. No projeto 1, um pedido com quantidade negativa ainda é aceito |
| AP-13, consultas repetidas (em parte) | 1 | as listagens usam uma consulta só, mas criar um pedido ainda consulta cada produto |
| AP-05, senhas do seed no fonte (em parte) | 1 | são gravadas com hash, mas os valores de exemplo seguem no código para o login de teste. O `seed.py` do projeto 3 também tem senhas de exemplo, que a auditoria não apontou |
| AP-07, estoque de pedido cancelado (em parte) | 1 | a regra saiu do controller, mas devolver o estoque seria funcionalidade nova |
| AP-09, itens de produto excluído (em parte) | 1 | apagar os itens perderia o histórico do pedido |

Os segredos saíram do código, mas continuam no histórico do repositório base.

### O que mudou nas respostas

As rotas, os métodos e as chaves dos corpos são os mesmos, com uma exceção no projeto 1, e nenhuma rota passou a exigir autenticação. Mudou isto:

**Nos três projetos**

- Entrada inválida que dava erro 500 ou derrubava o processo agora dá 400. SQL inválido em `/admin/query`, no projeto 1, continua 500.
- Erro inesperado devolve uma mensagem genérica, sem o texto da exceção nem stack trace.
- O endereço padrão é `127.0.0.1` e o debug fica desligado. Para aceitar conexões de fora, use `HOST=0.0.0.0`.

**Projeto 1**

- `senha` sai como `***` em `/usuarios`. Em `/health`, `secret_key` e `db_path` também, e `debug` mostra o valor real.
- Login por injeção de SQL dá 401 (antes 200). Busca e cadastro com apóstrofo funcionam.
- Pedido com SQL no `produto_id` dá 400 (antes 201).
- Pedido que repete um produto além do estoque dá 400 (antes 201, com estoque negativo).
- Em `POST /pedidos`, o 400 de dados inválidos traz só `erro`. Com produto inexistente, a resposta original trazia também `sucesso`, que se perde se a quantidade vier como texto ou acima de 64 bits.
- Número inteiro acima de 64 bits dá 400 (em `preco` e `estoque`, antes 201).

**Projeto 2**

- Cartão recusado não cria mais o usuário.
- Para um e-mail novo, `pwd` enviado como objeto dá 400, inclusive no formato `{"type":"Buffer",...}`, que antes era aceito.
- O relatório sai em ordem fixa, e a matrícula de um usuário apagado aparece sempre como `Unknown`. Antes, um usuário novo podia herdar o id.

**Projeto 3**

- `password` sai como `***`.
- Senhas gravadas em MD5 deixam de valer: rode o `seed.py` de novo.

### Checklist de validação

| Item | Projeto 1 | Projeto 2 | Projeto 3 |
| --- | --- | --- | --- |
| **Fase 1** Linguagem detectada | ✓ Python | ✓ JavaScript | ✓ Python |
| Framework detectado | ✓ Flask 3.1.1 | ✓ Express 4.22.1 | ✓ Flask 3.0.0 |
| Domínio descrito | ✓ e-commerce | ✓ LMS com checkout | ✓ gerenciador de tarefas |
| Número de arquivos condiz | ✓ 4 | ✓ 3 | ✓ 15 |
| **Fase 2** Relatório segue o template | ✓ | ✓ | ✓ |
| Finding com arquivo e linhas | ✓ | ✓ | ✓ |
| Ordem CRITICAL → LOW | ✓ | ✓ | ✓ |
| Mínimo de 5 findings | ✓ 19 | ✓ 18 | ✓ 20 |
| APIs deprecated | ✓ nenhuma encontrada | ✓ nenhuma encontrada | ✓ `datetime.utcnow`, `Query.get` |
| Pausa antes da Fase 3 | ✓ | ✓ | ✓ |
| **Fase 3** Estrutura MVC | ✓ | ✓ | ✓ |
| Configuração em módulo próprio | ✓ | ✓ | ✓ |
| Models abstraem os dados | ✓ | ✓ | ✓ |
| Views/Routes separadas | ✓ | ✓ | ✓ |
| Controllers concentram o fluxo | ✓ | ✓ | ✓ |
| Error handling centralizado | ✓ | ✓ | ✓ |
| Entry point claro | ✓ `app.py` | ✓ `src/app.js` | ✓ `app.py` |
| Aplicação inicia sem erros | ✓ | ✓ | ✓ |
| Endpoints originais respondem | ✓ 19 rotas | ✓ 3 rotas | ✓ 22 rotas |

### Aplicações rodando depois da refatoração

Projeto 1:

```
2026-12-27 16:05:12,609 WARNING src.config.settings SECRET_KEY ausente: usando chave aleatória válida só para este processo
2026-12-27 16:05:13,137 INFO src.app banco pronto em loja.db
2026-12-27 16:05:13,141 INFO __main__ servidor iniciado em http://127.0.0.1:5000
2026-12-27 16:05:13,229 INFO werkzeug 127.0.0.1 - - [27/Dec/2026 16:05:13] "GET / HTTP/1.1" 200 -
```

Projeto 2:

```
2026-12-27T16:05:31.996Z WARN PAYMENT_GATEWAY_KEY ausente: aprovação simulada
2026-12-27T16:05:32.006Z INFO Frankenstein LMS rodando na porta 3000... (host 127.0.0.1)
2026-12-27T16:05:35.743Z INFO pagamento aprovado cartao=****4444
2026-12-27T16:05:35.939Z INFO pagamento recusado cartao=****4444
```

Projeto 3:

```
2026-12-27 16:06:03,594 WARNING src.config.settings: SECRET_KEY ausente: usando uma chave aleatória, válida só para este processo
 * Running on http://127.0.0.1:5000
2026-12-27 16:06:05,866 INFO werkzeug: 127.0.0.1 - - [27/Dec/2026 16:06:05] "GET /health HTTP/1.1" 200 -
2026-12-27 16:06:06,035 INFO src.controllers.task_controller: task criada id=11
```

### Como a skill se comportou em cada stack

- **Flask monolítico:** a injeção de SQL foi o ponto que mais mudou respostas. Três logins por injeção que entravam como administrador agora recebem 401.
- **Express:** o risco era outro. Um cartão enviado como número derrubava o processo, e agora recebe 400. O checkout com callbacks aninhados virou uma transação, e cartão recusado não cria mais usuário.
- **Flask com camadas:** a refatoração foi incremental. Os models foram aproveitados, e o ganho veio de criar controllers e trocar laços de consultas: `GET /tasks` passou de 17 consultas SQL para 3.

## Como Executar

### Pré-requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado
- Python 3.11 ou mais novo e [uv](https://docs.astral.sh/uv/)
- Node.js 22.18 ou mais novo e o Bruno CLI (`npm install -g @usebruno/cli`)
- Linux ou WSL para o `scripts/check.sh`, que usa `ss` e `setsid`

### Executar a skill

Os três projetos deste repositório já estão refatorados. Para ver a skill agir sobre o código original, volte ao commit anterior à refatoração e traga a versão atual da skill:

```bash
git switch --detach 507c061
git checkout main -- code-smells-project/.claude ecommerce-api-legacy/.claude task-manager-api/.claude

cd code-smells-project
claude "/refactor-arch"

cd ../ecommerce-api-legacy
claude "/refactor-arch"

cd ../task-manager-api
claude "/refactor-arch"
```

A skill imprime a análise e o relatório e para em `Proceed with refactoring (Phase 3)? [y/n]`. Leia o relatório e responda `y` para refatorar ou `n` para encerrar sem mudanças. O relatório é salvo em `reports/audit-<pasta>.md`; para usar os nomes deste repositório, responda `y, salve em reports/audit-project-1.md` (2 e 3 nos outros). Para voltar ao resultado final: `git stash -u && git switch main`.

A ordem sugerida é a dos comandos acima: do monólito mais simples, passando pela outra stack, até o projeto que já tem camadas.

### Validar a refatoração

```bash
scripts/check.sh                          # tudo: estrutura, aplicação + coleção Bruno e lint
scripts/check.sh api code-smells-project  # só um projeto
scripts/check.sh lint                     # só o lint de arquitetura
```

O script instala as dependências de cada projeto, sobe a aplicação num banco limpo, roda a coleção e encerra o processo. As portas 5000 e 3000 precisam estar livres.
