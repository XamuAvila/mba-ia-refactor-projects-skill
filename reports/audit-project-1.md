================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 4 | LOW: 4

## Findings

### [CRITICAL] Injeção de SQL (AP-01)
File: models.py:28,47-50,57-61,68,92,109-111,126-129,140,148-151,155,157-161,163-166,174,188,192,220,224,279-281,291,293,295,297,299
Description: Quase todas as consultas são montadas por concatenação, como `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"`. Recebem texto da requisição o login, o cadastro de usuário, o cadastro e a edição de produto, a busca (`q`, `categoria`) e o `produto_id` dos itens do pedido.
Impact: Login sem senha com `email = ' OR 1=1 --` (entra como o primeiro usuário, o admin do seed); vazamento de outras tabelas por `UNION` em `q`; criação de usuário admin injetando em `senha`. Um nome com apóstrofo já quebra o cadastro com erro 500.
Recommendation: Usar parâmetros `?` em todas as consultas, inclusive nos `LIKE` (T-01)

### [CRITICAL] Execução arbitrária e destruição de dados sem autenticação (AP-03)
File: app.py:47-57,59-78
Description: `POST /admin/query` executa o campo `sql` do corpo (`cursor.execute(query)`) e faz commit; `POST /admin/reset-db` apaga as 4 tabelas. Nenhuma das duas verifica identidade.
Impact: Qualquer pessoa que alcance a porta 5000 lê, altera ou apaga o banco inteiro, inclusive senhas, com uma única requisição.
Recommendation: Isolar as rotas num módulo administrativo, atrás de configuração, e exigir identidade de admin. Exigir autenticação muda o contrato e fica só como recomendação (T-05)

### [CRITICAL] God Module (AP-04)
File: models.py:4-314, app.py:47-78
Description: models.py junta o SQL de produtos, usuarios, pedidos e relatórios com regra de estoque (137-146) e de desconto (256-262). app.py junta registro de rotas, composição da aplicação e SQL.
Impact: Nenhuma regra pode ser testada sem banco real, e qualquer mudança num domínio mexe no arquivo de todos.
Recommendation: Separar models por domínio, controllers, rotas e composition root (T-03)

### [CRITICAL] Senha em texto puro (AP-05)
File: models.py:105-111,122-129, database.py:31,76-78
Description: `senha` é gravada como veio e comparada dentro do SQL (`AND senha = '...'`). O seed insere três senhas literais, inclusive a do admin.
Impact: Quem ler o banco (há três caminhos abertos neste projeto) tem todas as senhas; a credencial do admin está no repositório.
Recommendation: Gravar hash com salt, verificar em código e converter o seed (T-04)

### [CRITICAL] Dado sensível em resposta (AP-06)
File: models.py:83,99, controllers.py:287-289
Description: `GET /usuarios` e `GET /usuarios/<id>` devolvem `"senha": row["senha"]`. `GET /health` devolve `db_path`, `debug` e `secret_key`.
Impact: Sem autenticação, qualquer cliente obtém a senha de todos os usuários e a chave da aplicação.
Recommendation: Mascarar os valores e manter as chaves no corpo, que a coleção Bruno verifica (T-11)

### [CRITICAL] Segredo no código (AP-02)
File: app.py:7, controllers.py:289
Description: `SECRET_KEY` é um literal no fonte e o mesmo valor está repetido como `secret_key` na resposta de `/health`.
Impact: A chave está no repositório e é publicada pela API; qualquer sessão assinada com ela pode ser forjada, e trocá-la exige alterar código em dois lugares.
Recommendation: Ler de variável de ambiente num módulo de configuração (T-02)

### [HIGH] Regra de negócio na rota e no controller (AP-07)
File: controllers.py:43-54,188-216,237-252,264-290, app.py:47-78, models.py:137-146,256-262
Description: Handlers validam regras de produto, disparam "notificações" (208-210), decidem efeitos da mudança de status (247-250) e consultam o banco direto (`health_check`). Faixas de desconto e checagem de estoque ficam na camada de dados. O cancelamento imprime "Devolver estoque", mas nada devolve o estoque.
Impact: As regras não são testáveis sem HTTP e banco, e o estoque de pedidos cancelados se perde.
Recommendation: Mover as regras para controllers/serviços, deixando rotas só com HTTP e models só com dados (T-06)

### [HIGH] Estado global mutável (AP-08)
File: database.py:4,8,10,86
Description: `global db_connection` cria uma única conexão sob demanda, com `check_same_thread=False`, usada por todas as requisições.
Impact: Requisições concorrentes dividem a mesma transação: o `commit` de uma grava escritas pela metade de outra. Os testes não conseguem trocar o banco sem alterar o módulo.
Recommendation: Conexão por requisição, com caminho vindo da configuração e injetada pelo composition root (T-07)

### [HIGH] Escrita em vários passos sem transação segura e com órfãos (AP-09)
File: models.py:65-70,133-169
Description: `criar_pedido` confere o estoque num laço (139-146) e só depois insere pedido, itens e baixa estoque, com um `commit` no fim e nenhum `rollback`. `deletar_produto` apaga o produto e mantém os `itens_pedido` que apontam para ele.
Impact: Uma falha no meio deixa escritas pendentes que o próximo `commit` grava. Dois pedidos concorrentes, ou o mesmo produto repetido num pedido, passam na checagem e deixam o estoque negativo. Pedidos antigos passam a mostrar "Desconhecido".
Recommendation: Transação com rollback, baixa de estoque condicional e tratamento dos itens na exclusão (T-08)

### [HIGH] Autenticação ausente (AP-10)
File: app.py:11-30,47,59, controllers.py:167-183, models.py:113-119
Description: `/login` confere a senha e devolve só os dados do usuário, sem token ou sessão. Nenhuma rota verifica identidade, e `CORS(app)` (app.py:9) libera qualquer origem.
Impact: Qualquer cliente lista usuários e pedidos, altera e apaga produtos e muda o status de qualquer pedido.
Recommendation: Adotar token ou sessão e controle por papel. Muda o contrato da API: registrar e recomendar, sem implementar (T-05)

### [HIGH] Configuração de desenvolvimento ligada (AP-11)
File: app.py:8,88, controllers.py:288
Description: `DEBUG = True` fixo e `app.run(host="0.0.0.0", port=5000, debug=True)`.
Impact: O depurador do Werkzeug fica exposto na rede e mostra stack trace em erros não tratados; com o PIN, permite executar código no servidor.
Recommendation: Debug desligado por padrão, controlado por variável de ambiente (T-02)

### [MEDIUM] Queries N+1 (AP-13)
File: models.py:139-140,154-155,187-193,219-225
Description: Para cada pedido há uma consulta de itens e, para cada item, outra do nome do produto. `criar_pedido` consulta cada produto duas vezes.
Impact: `GET /pedidos` faz 1 + pedidos + itens consultas e fica mais lento a cada venda.
Recommendation: Uma consulta com `JOIN` e agrupamento em memória (T-09)

### [MEDIUM] Código duplicado (AP-14)
File: models.py:12-21,31-40,79-86,95-102,176-200,209-232,304-313, controllers.py:28-46,72-90
Description: O mapeamento de produto aparece três vezes, o de usuário duas, a montagem de pedido com itens duas e a validação de produto duas, já divergentes (a edição não confere tamanho do nome nem categoria).
Impact: Uma correção feita numa cópia falta nas outras; a edição aceita dados que o cadastro recusa.
Recommendation: Um serializador por entidade e um validador de produto compartilhado (T-06, T-13)

### [MEDIUM] Validação ausente na borda (AP-15)
File: controllers.py:37-50,87-92,118-121,157-160,169-171,195-203,239-245, models.py:144-146,279-283,294-297, app.py:61-62,70, database.py:30
Description: Não há checagem de tipo (`preco` em texto, `float()` de `preco_min`, login com corpo `null`), de chaves dos itens nem de quantidade positiva. O status de um pedido inexistente retorna sucesso, `usuario_id` não é conferido, o e-mail pode se repetir e `preco_max=0` é ignorado (`if preco_max:`).
Impact: Entradas inválidas viram erro 500; `quantidade` negativa aumenta o estoque e gera total negativo; pedidos ficam ligados a usuários que não existem.
Recommendation: Validar presença, tipo e faixa na borda e responder 400 ou 404 (T-13)

### [MEDIUM] Sem tratamento central de erros (AP-16)
File: controllers.py:10-12,21-22,60-62,95-96,108-109,125-126,133-134,143-144,164-165,185-186,218-220,226-227,234-235,254-255,261-262,291-292, app.py:77-78
Description: Os 16 handlers repetem `except Exception as e` e devolvem `str(e)` ao cliente; o formato do erro varia, com e sem a chave `sucesso`.
Impact: Mensagens do SQLite revelam a estrutura do banco, e o `except` genérico transforma erros do cliente (JSON malformado, Content-Type errado) em 500.
Recommendation: Error handler central no Flask, com mensagem genérica para 500 e o detalhe só no log (T-10)

### [LOW] Números e strings mágicos (AP-18)
File: controllers.py:47,49,52,242,285, models.py:150,247,250,253,257-262, app.py:36,88, database.py:5
Description: Limites de nome, lista de categorias, lista de status, faixas de desconto, versão, porta e caminho do banco estão escritos no meio do código.
Impact: Mudar uma regra exige caçar literais; a versão e o caminho do banco já estão repetidos.
Recommendation: Constantes nomeadas e configuração (T-13)

### [LOW] Nomes ruins (AP-19)
File: controllers.py:14,56,64,98,136,160, models.py:24,54,65,89,187,191,219,223
Description: `id` sombreia o builtin e há `cursor2`/`cursor3`.
Impact: Leitura mais difícil nos laços de pedidos.
Recommendation: Nomes como `produto_id` e `usuario_id` ao mover o código, sem mudar os caminhos das rotas (T-03)

### [LOW] Código morto e imports sem uso (AP-20)
File: models.py:2,63,70,283, database.py:2
Description: `import sqlite3` em models.py e `import os` em database.py não são usados; três funções retornam `True`, que nenhum chamador lê.
Impact: Ruído que sugere dependências e contratos que não existem.
Recommendation: Remover

### [LOW] print como log (AP-21)
File: controllers.py:8,11,57,61,106,161,179,182,208-210,219,248,250, app.py:56,83-86
Description: Saídas de depuração com `print`, incluindo e-mail de usuários (161, 179, 182) e "envio" simulado de e-mail, SMS e push.
Impact: Sem nível nem filtro de log, dado pessoal vai para o console e a notificação parece existir quando não existe.
Recommendation: Usar `logging` e isolar a notificação num serviço (T-14)

## Deprecated APIs
Nenhuma encontrada.

================================
Total: 19 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
