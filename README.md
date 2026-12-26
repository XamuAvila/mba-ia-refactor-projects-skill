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
| MEDIUM | Cálculo de atraso repetido, ignorando `Task.is_overdue` | `routes/task_routes.py:30-39,71-80`, `routes/user_routes.py:171-180`, `routes/report_routes.py:33-37,132-135` | Cinco cópias de uma regra que já existe no model. |
| MEDIUM | `except:` sem tipo e validação que quebra | `routes/task_routes.py:62,113,182,261`, `routes/report_routes.py:186,196-197` | Prioridade enviada como texto vira erro 500. |
| LOW | Imports sem uso | `app.py:7`, `routes/task_routes.py:7`, `routes/user_routes.py:6`, `utils/helpers.py:3-7` | Ruído que esconde dependências reais. |
| LOW | Números mágicos com constantes já definidas e ignoradas | `routes/task_routes.py:96-113`, `utils/helpers.py:110-116` | Os limites existem em dois lugares. |
| LOW | `print` como log | `routes/task_routes.py:149,153,219`, `services/notification_service.py:21` | Sem nível, sem filtro. |
| LOW | Booleanos escritos com `if/else` | `models/task.py:38-60`, `models/user.py:34-38` | Vinte linhas para o que cabe em quatro. |
