================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 6 | MEDIUM: 4 | LOW: 4

## Findings

### [CRITICAL] Segredo no código (AP-02)
File: src/utils.js:2-5
Description: O objeto `config` traz literais em `dbUser`, `dbPass`, `paymentGatewayKey` (com prefixo de chave de produção) e `smtpUser`.
Impact: Quem lê o repositório obtém a senha de banco e a chave do gateway de pagamento. Trocar a credencial exige alterar o código.
Recommendation: Ler de variáveis de ambiente num módulo de configuração, rotacionar os valores expostos e remover o que não é usado (T-02)

### [CRITICAL] God Class (AP-04)
File: src/AppManager.js:4-139
Description: `class AppManager` cria o banco (`new sqlite3.Database`), o schema e o seed (`initDb`), registra as rotas (`setupRoutes`), decide o pagamento, monta o relatório e executa o SQL das cinco tabelas.
Impact: Não dá para testar regra de negócio nem acesso a dados isoladamente. Qualquer mudança num domínio mexe no mesmo arquivo dos outros.
Recommendation: Separar em configuração, models, controllers, rotas e composition root (T-03)

### [CRITICAL] Senha mal armazenada (AP-05)
File: src/utils.js:17-23, src/AppManager.js:18,68
Description: `badCrypto` concatena 10000 vezes os 2 primeiros caracteres do base64 da senha e corta em 10, sem salt. O seed grava a senha em texto puro (linha 18) e o checkout usa uma senha padrão literal quando o cliente não envia `pwd` (linha 68).
Impact: O resultado é o mesmo par de caracteres repetido 5 vezes: há no máximo 4096 valores possíveis, então senhas diferentes colidem e o início da senha é recuperável. Contas criadas sem `pwd` ficam com uma senha conhecida por quem lê o código.
Recommendation: Usar hash com salt (`crypto.scrypt` ou bcrypt), aplicar também no seed e trocar a senha padrão por um valor aleatório, sem mudar o contrato (T-04)

### [CRITICAL] Dado sensível em log (AP-06)
File: src/AppManager.js:45
Description: `console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`)` grava o número completo do cartão e a chave do gateway.
Impact: Cartões e a chave de produção ficam em texto puro nos logs de cada checkout, o que viola o PCI DSS.
Recommendation: Mascarar o cartão (só os 4 últimos dígitos) e nunca registrar a chave (T-11)

### [HIGH] Regra de negócio na rota (AP-07)
File: src/AppManager.js:28-78,80-129
Description: O handler do checkout encadeia consultas, decide `PAID`/`DENIED` e faz matrícula, pagamento e auditoria. O handler do relatório agrega receita e alunos dentro de callbacks aninhados.
Impact: As regras só são exercitáveis por HTTP com banco real e não podem ser reaproveitadas.
Recommendation: Mover as regras para controllers e services, o SQL para models, e deixar a rota apenas com HTTP (T-06)

### [HIGH] Estado global mutável e dependência sem injeção (AP-08)
File: src/utils.js:9-10,14,25, src/AppManager.js:7
Description: `let globalCache = {}` no topo do módulo recebe uma entrada por usuário em `logAndCache`, sem limite e sem leitura. `totalRevenue` é um `let` global exportado. A conexão `new sqlite3.Database(':memory:')` é criada dentro do construtor, com o caminho fixo.
Impact: A memória cresce com o número de compradores, o estado vaza entre requisições e testes, e não há como injetar outro banco.
Recommendation: Remover o cache e o global, criar a conexão no composition root com caminho vindo da configuração e injetá-la nos models (T-07)

### [HIGH] Escrita em vários passos sem transação e com órfãos (AP-09)
File: src/AppManager.js:12-16,50,54,57,69,133
Description: O checkout insere usuário, matrícula, pagamento e log sem `BEGIN`/`COMMIT`. O usuário é criado (linha 69) antes de o pagamento poder ser recusado (linha 48). `DELETE FROM users` não trata matrículas nem pagamentos, e o schema não tem chaves estrangeiras nem `UNIQUE` em `email`.
Impact: Um cartão recusado deixa a conta criada, uma falha no meio deixa matrícula sem pagamento, a exclusão deixa registros órfãos (o relatório mostra `Unknown`) e checkouts simultâneos podem duplicar o e-mail.
Recommendation: Decidir o pagamento antes de gravar, envolver as escritas numa transação e tratar os filhos na exclusão (T-08)

### [HIGH] Autenticação ausente (AP-10)
File: src/AppManager.js:40,73-74,80,131
Description: `/api/admin/financial-report` e `DELETE /api/users/:id` não verificam identidade. No checkout, quando o e-mail já existe (`SELECT id FROM users WHERE email = ?`), a compra é feita na conta sem conferir `pwd`.
Impact: Qualquer um lê o faturamento com os nomes dos alunos, apaga qualquer usuário pelo id e matricula em nome de terceiros sabendo só o e-mail.
Recommendation: Exigir autenticação e papel de administrador. Como isso muda o contrato da API, fica registrado e recomendado, sem implementar na refatoração (T-05)

### [HIGH] Configuração de desenvolvimento ligada (AP-11)
File: src/app.js:6,12, package.json:7
Description: Nada define `NODE_ENV` (`"start": "node src/app.js"`), não há middleware de erro depois de `express.json()` e `app.listen` não restringe o host.
Impact: Pelo comportamento padrão do Express 4 (não executado nesta fase), um JSON malformado devolve ao cliente o stack trace com caminhos internos do servidor.
Recommendation: Ler o ambiente na configuração e responder erros por um middleware que não expõe stack (T-02)

### [HIGH] Entrada que derruba o processo (AP-12)
File: src/AppManager.js:46,68,93
Description: `cc.startsWith("4")` e `badCrypto(p || ...)` (que chama `Buffer.from(pwd)`) rodam dentro de callbacks do sqlite3 sem conferir o tipo. `enrollments.length` é lido sem checar `err`.
Impact: Um `card` numérico, ou um `pwd` numérico em usuário novo, lança exceção fora do alcance do Express e encerra o processo. Com o banco em memória, todos os dados se perdem.
Recommendation: Validar os tipos na borda e encaminhar erros assíncronos a um tratamento central (T-10, T-13)

### [MEDIUM] Queries N+1 (AP-13)
File: src/AppManager.js:89,92,102,104,106
Description: Para cada curso há uma consulta de matrículas e, para cada matrícula, uma de usuário e uma de pagamento, juntadas pelos contadores `coursesPending` e `enrPending`.
Impact: O relatório faz 1 + C + 2M consultas, e a ordem de cursos e alunos na resposta depende de qual callback termina primeiro.
Recommendation: Uma consulta com `LEFT JOIN` e agrupamento em memória, com `ORDER BY` (T-09)

### [MEDIUM] Código duplicado (AP-14)
File: src/AppManager.js:96-98,119-121
Description: O bloco `report.push(courseData); coursesPending--; if (coursesPending === 0) res.json(report);` aparece duas vezes.
Impact: Uma correção na finalização do relatório pode ser feita num ramo e esquecida no outro, deixando a requisição sem resposta.
Recommendation: Eliminar os contadores e ter um único ponto de resposta (T-06, T-13)

### [MEDIUM] Validação ausente na borda (AP-15)
File: src/AppManager.js:29-35,132-135
Description: O checkout só confere se `usr`, `eml`, `c_id` e `card` são truthy, sem tipo nem formato. O `:id` do `DELETE` não é validado e a rota responde sucesso mesmo sem usuário correspondente.
Impact: E-mails e cartões inválidos são aceitos (qualquer string começando com 4 é aprovada), e o cliente recebe sucesso ao apagar um usuário inexistente.
Recommendation: Validar presença, tipo e formato antes do controller, preservando status e corpos atuais (T-13)

### [MEDIUM] Sem tratamento central de erros (AP-16)
File: src/AppManager.js:38,41,51,55,57,70,84,92,104,106,133-135, src/app.js:6
Description: `if (err)` é repetido em cada passo. A linha 38 trata erro de banco como 404, e os erros das linhas 57, 92, 104, 106 e 133 são ignorados. Não há middleware de erro.
Impact: Falhas de banco somem ou viram sucesso: o `DELETE` responde "Usuário deletado" mesmo quando a operação falha, e um checkout sem log de auditoria passa despercebido.
Recommendation: Models com promises, erros propagados e um único middleware de erro (T-10)

### [LOW] Números e strings mágicos (AP-18)
File: src/AppManager.js:46,48,68,108, src/utils.js:19,20,22
Description: O prefixo `"4"`, os estados `"PAID"`/`"DENIED"` repetidos, a senha padrão literal e os valores 10000, 2 e 10 do hash estão no meio da lógica.
Impact: A regra de aprovação e os estados ficam implícitos, e um erro de digitação num estado altera a receita sem aviso.
Recommendation: Extrair constantes nomeadas (T-13)

### [LOW] Nomes ruins (AP-19)
File: src/AppManager.js:29-33,43,52,89
Description: `u`, `e`, `p`, `cid`, `cc`, `enrId` e `c` nomeiam dados de domínio.
Impact: A leitura do checkout exige voltar às atribuições para saber o que é cada variável.
Recommendation: Renomear internamente ao mover o código, mantendo os campos `usr`, `eml`, `pwd`, `c_id` e `card` do contrato (T-03)

### [LOW] Código morto e imports sem uso (AP-20)
File: src/AppManager.js:2, src/utils.js:2-3,5,10,14,25
Description: `totalRevenue` é importado e nunca usado, `globalCache` é exportado e ninguém importa nem lê, e `dbUser`, `dbPass` e `smtpUser` não são referenciados (confirmado por busca em `src/`).
Impact: Sugere integrações e cálculos que não existem e mantém segredos no código sem necessidade.
Recommendation: Remover

### [LOW] console.log como log (AP-21)
File: src/app.js:13, src/utils.js:13, src/AppManager.js:45
Description: Boot, cache e checkout são registrados com `console.log`.
Impact: Sem níveis nem formato, não dá para filtrar ou silenciar a saída, e ela facilita vazamentos como o da linha 45.
Recommendation: Usar um logger com níveis (T-14)

## Deprecated APIs
Nenhuma encontrada.

================================
Total: 18 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
