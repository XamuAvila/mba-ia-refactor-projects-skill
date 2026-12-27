================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   15 analyzed | ~1158 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 9 | LOW: 4

## Findings

### [CRITICAL] Segredo no código (AP-02)
File: app.py:13, services/notification_service.py:9-10
Description: `app.config['SECRET_KEY']` recebe um literal; `NotificationService.__init__` fixa `self.email_user` e `self.email_password` de uma conta SMTP.
Impact: quem lê o repositório obtém a chave da aplicação e a credencial de e-mail; trocá-las exige alterar o código.
Recommendation: ler de variáveis de ambiente em um módulo de configuração e rotacionar os valores já expostos (T-02).

### [CRITICAL] God Module (AP-04)
File: routes/report_routes.py:12-101,103-155,157-223
Description: o mesmo blueprint junta relatórios e o CRUD completo de categorias, com roteamento, validação, consultas a `Task`, `User` e `Category`, agregação e persistência no mesmo arquivo.
Impact: dois domínios acoplados; mudar categorias mexe no módulo de relatórios e nenhuma regra pode ser testada sem HTTP.
Recommendation: separar categorias de relatórios em rotas e controllers próprios e levar consultas e agregações para os models (T-03).

### [CRITICAL] Senha mal armazenada (AP-05)
File: models/user.py:27-32
Description: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()`, sem salt, e `check_password` compara o mesmo MD5.
Impact: com o banco ou o hash em mãos (ver AP-06), as senhas são recuperadas rapidamente; senhas iguais geram hashes iguais.
Recommendation: usar `werkzeug.security.generate_password_hash` e `check_password_hash`, e tratar os hashes MD5 já gravados (novo seed ou re-hash no login) (T-04).

### [CRITICAL] Dado sensível em resposta (AP-06)
File: models/user.py:21, routes/user_routes.py:33,85,129,209
Description: `User.to_dict()` inclui `'password': self.password`, e o resultado é devolvido em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.
Impact: o hash MD5 de qualquer usuário é obtido sem autenticação, bastando percorrer os ids.
Recommendation: mascarar o valor no serializador, mantendo a chave `password` para não quebrar o contrato (T-11).

### [HIGH] Regra de negócio na rota (AP-07)
File: routes/task_routes.py:12-63,86-154,157-223,274-299, routes/report_routes.py:13-101,104-155, routes/user_routes.py:135-151,154-183,186-211
Description: os handlers calculam atraso, taxa de conclusão e produtividade, validam domínio, encadeiam várias consultas e fazem a exclusão em cascata (`for t in tasks: db.session.delete(t)`).
Impact: a regra só é testável via HTTP e não é reaproveitada, o que produz as cópias apontadas em AP-14.
Recommendation: rotas apenas traduzem HTTP; fluxo em controllers e regra em models (T-06).

### [HIGH] Autenticação ausente ou falsa (AP-10)
File: routes/user_routes.py:52,78,119-122,134,210, routes/task_routes.py:225, routes/report_routes.py:211, models/user.py:34-38, app.py:15
Description: o login devolve `'fake-jwt-token-' + str(user.id)`; nenhuma rota confere identidade; o cliente escolhe `role` no cadastro e na atualização; `is_admin` nunca é chamado; `CORS(app)` libera qualquer origem.
Impact: qualquer pessoa cria um admin, altera a senha ou o papel de outro usuário e apaga usuários com suas tasks, além de tasks e categorias.
Recommendation: implementar token assinado e autorização por papel. Exigir autenticação muda o contrato da API: fica registrado e recomendado, sem implementar nesta refatoração (T-05).

### [HIGH] Configuração de desenvolvimento ligada (AP-11)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`.
Impact: o depurador interativo do Werkzeug fica exposto na rede e permite executar código no servidor; erros mostram stack trace.
Recommendation: controlar debug e host por variável de ambiente, desligados por padrão (T-02).

### [MEDIUM] Escrita em vários passos sem transação única (AP-09)
File: seed.py:11-14,37,63,92
Description: o seed apaga as três tabelas e faz `commit`, depois grava usuários, categorias e tasks em três `commit` separados.
Impact: uma falha no meio deixa o banco vazio ou parcial. Severidade reduzida de HIGH para MEDIUM porque é um script de desenvolvimento, fora do caminho das requisições.
Recommendation: usar `flush` para obter os ids e um único `commit` ao final, com `rollback` em erro (T-08).

### [MEDIUM] Queries N+1 (AP-13)
File: routes/task_routes.py:16,42,51, routes/user_routes.py:14,22, routes/report_routes.py:55-56,161-163
Description: `User.query.get` e `Category.query.get` por task; `len(u.tasks)` (lazy) por usuário; `Task.query.filter_by` por usuário e por categoria dentro de laços.
Impact: `GET /tasks`, `GET /users`, `GET /reports/summary` e `GET /categories` fazem consultas em número proporcional à quantidade de registros.
Recommendation: carregar relacionamentos com `joinedload`/`selectinload` e agregar com `GROUP BY` (T-09).

### [MEDIUM] Regra de atraso duplicada (AP-14)
File: models/task.py:50-60, routes/task_routes.py:30-39,71-80,283-287, routes/report_routes.py:34-36,132-134, routes/user_routes.py:171-180
Description: a condição de task atrasada está copiada em seis handlers, enquanto `Task.is_overdue()` já existe e nunca é chamado.
Impact: mudar a regra (ex.: um novo status final) exige seis edições, com risco de respostas divergentes.
Recommendation: usar um único método do model em todos os pontos (T-06).

### [MEDIUM] Serialização duplicada (AP-14)
File: models/task.py:23-36, models/user.py:16-25, routes/task_routes.py:17-28, routes/user_routes.py:15-21,162-169
Description: as rotas remontam campo a campo os dicionários de task e de usuário que os `to_dict()` dos models já produzem em parte.
Impact: um campo novo ou um formato alterado aparece em um endpoint e falta em outro.
Recommendation: centralizar os serializadores no model, com variações explícitas que preservem as chaves de cada endpoint (T-06).

### [MEDIUM] Validações e cálculos duplicados (AP-14)
File: routes/task_routes.py:96-100,110,113,166-170,177,182,296, routes/user_routes.py:61,71,106,120, routes/report_routes.py:67,151, models/task.py:38-48, utils/helpers.py:14-17,19-23,57-108
Description: título, status, prioridade, e-mail, role e taxa percentual são repetidos entre criação, atualização e relatórios; os equivalentes em `utils/helpers.py` e no model são ignorados.
Impact: as cópias já divergem (`process_task_data` faz `strip` e aceita `DD/MM/AAAA`; as rotas não) e cada correção precisa ser repetida.
Recommendation: validadores e constantes únicos, mantendo as mensagens de erro atuais de cada endpoint (T-13).

### [MEDIUM] Validação ausente na borda (AP-15)
File: routes/task_routes.py:96,113,142,167,182,211,261,264, routes/user_routes.py:61,64,102-103,115,124-125, routes/report_routes.py:178-180,196-202
Description: `len()`, comparações, `join` e `int()` usam dados sem conferir o tipo; `name` e `active` na atualização de usuário e `name`/`color` de categoria não são validados.
Impact: `{"title": 123}`, `"priority": "1"`, `?priority=abc` ou corpo `null` em `PUT /categories/<id>` geram erro 500; cores inválidas são gravadas.
Recommendation: validar presença, tipo e faixa na borda e responder 400 (T-13).

### [MEDIUM] Sem tratamento central de erros (AP-16)
File: app.py:9, routes/task_routes.py:62-63,137,151,204,221,236, routes/report_routes.py:186,207,221, routes/user_routes.py:87,130,149, utils/helpers.py:46,49,88
Description: não há `errorhandler`; cada handler repete `try/except`, vários com `except:` sem tipo, e `get_tasks` descarta a exceção sem registrar.
Impact: falhas ficam sem diagnóstico, e rotas sem `try` devolvem o 500 em HTML em vez de JSON.
Recommendation: handler central de erros com log e `rollback`, capturando apenas exceções específicas onde houver tratamento próprio (T-10).

### [MEDIUM] API deprecated: datetime.utcnow (AP-17)
File: models/user.py:14, models/task.py:15-16,52, models/category.py:11, routes/task_routes.py:31,72,215,285, routes/report_routes.py:35,42,45,71,133, routes/user_routes.py:172, utils/helpers.py:38, services/notification_service.py:35, seed.py:66-67,69-70,74
Description: uso de `datetime.utcnow`, deprecated desde o Python 3.12.
Impact: gera `DeprecationWarning` e será removido em versão futura.
Recommendation: criar um helper com `datetime.now(timezone.utc).replace(tzinfo=None)`; o valor sem fuso evita erro ao comparar com `due_date` e mantém o formato das respostas (T-12).

### [MEDIUM] API legada: Model.query.get (AP-17)
File: routes/task_routes.py:42,51,67,117,122,158,188,195,227, routes/report_routes.py:105,192,213, routes/user_routes.py:29,94,136,155
Description: `Task.query.get`, `User.query.get` e `Category.query.get`, forma legada no SQLAlchemy 2.0.
Impact: emite `LegacyAPIWarning` e prende o código à API antiga de consulta.
Recommendation: usar `db.session.get(Model, id)` (T-12).

### [LOW] Números e strings mágicos (AP-18)
File: app.py:11,34, models/category.py:10, routes/task_routes.py:96,99,104,113, routes/report_routes.py:45,129,180, routes/user_routes.py:64,115, services/notification_service.py:7-8, utils/helpers.py:110-116
Description: limites de título e senha, prioridade padrão, janela de 7 dias, corte de alta prioridade, cor padrão, porta e URI do banco estão escritos no meio do código; as constantes de `helpers.py` não são usadas.
Impact: o significado não fica claro e a alteração precisa ser feita em vários pontos.
Recommendation: constantes nomeadas no domínio e configuração em módulo próprio (T-13).

### [LOW] Nomes ruins (AP-19)
File: routes/report_routes.py:24-28,55,161, routes/task_routes.py:16,283, routes/user_routes.py:14, models/category.py:14, models/task.py:45
Description: `p1` a `p5` para contagens por prioridade e variáveis de uma letra (`t`, `u`, `c`, `d`, `p`) para dados de domínio.
Impact: a leitura exige voltar ao contexto para saber o que cada nome representa.
Recommendation: renomear ao mover o código (T-03).

### [LOW] Código morto e imports sem uso (AP-20)
File: services/notification_service.py:4-48, utils/helpers.py:3-7,9-108, models/task.py:3,38-60, models/user.py:34-38, app.py:7, routes/task_routes.py:7, routes/report_routes.py:7-8, routes/user_routes.py:6, requirements.txt:4-6
Description: `NotificationService` nunca é importado (e acumula `self.notifications` sem limite); as funções de `helpers.py` e os métodos de validação dos models não são chamados; há imports e três dependências sem uso.
Impact: ruído que sugere funcionalidades inexistentes (notificação por e-mail) e dependências instaladas à toa.
Recommendation: remover, preservando o que passar a ser usado pelas correções de AP-14 e AP-18.

### [LOW] print como log (AP-21)
File: routes/task_routes.py:149,153,219,234, routes/user_routes.py:83,89,147, services/notification_service.py:21,24, utils/helpers.py:39,41
Description: eventos e erros são escritos com `print`.
Impact: sem nível, sem stack trace e sem controle de destino.
Recommendation: usar o módulo `logging` (T-14).

## Deprecated APIs
- models/user.py:14, models/task.py:15-16,52, models/category.py:11, routes/task_routes.py:31,72,215,285, routes/report_routes.py:35,42,45,71,133, routes/user_routes.py:172, utils/helpers.py:38, services/notification_service.py:35, seed.py:66-67,69-70,74 `datetime.utcnow()` -> `datetime.now(timezone.utc)`
- routes/task_routes.py:42,51,67,117,122,158,188,195,227, routes/report_routes.py:105,192,213, routes/user_routes.py:29,94,136,155 `Model.query.get(id)` -> `db.session.get(Model, id)`

================================
Total: 20 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
