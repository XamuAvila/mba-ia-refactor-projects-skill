# Catálogo de anti-patterns (Fase 2)

Percorra o catálogo inteiro, item por item, em todos os arquivos. Para cada ocorrência, registre arquivo e linhas exatas, conferidas com o número de linha na tela, não de memória.

Severidades:

- **CRITICAL:** falha de arquitetura ou segurança que impede o funcionamento correto, expõe dado sensível ou destrói a separação de responsabilidades.
- **HIGH:** violação forte de MVC ou SOLID que dificulta manutenção e teste.
- **MEDIUM:** padronização, duplicação, desempenho moderado, validação ausente.
- **LOW:** legibilidade, nomes, números mágicos.

A severidade é a do item abaixo. Só a ajuste quando o impacto real for claramente outro, e explique em `Impact`.

## AP-01 [CRITICAL] Injeção de SQL ou de comando

Sinais: consulta ou comando montado com `+`, f-string, `%`, `.format` ou template literal que recebe dado da requisição; `execute(` com um único argumento concatenado; `LIKE '%" + valor`; `exec`, `eval`, `shell=True` com entrada externa.

Correção: T-01.

## AP-02 [CRITICAL] Segredo no código

Sinais: atribuição literal a nomes como `SECRET`, `KEY`, `TOKEN`, `PASSWORD`, `PASS`, `API_KEY`; prefixos `pk_live`, `sk_`, `AKIA`, `ghp_`; URL com usuário e senha; credencial de SMTP ou banco no fonte.

Correção: T-02.

## AP-03 [CRITICAL] Execução arbitrária ou destruição de dados sem autenticação

Sinais: rota que recebe SQL, código ou comando no corpo; rota que apaga, reseta ou trunca várias tabelas; ambas sem verificação de identidade.

Correção: T-05.

## AP-04 [CRITICAL] God Class ou God Module

Sinais: um arquivo ou classe que junta roteamento, acesso a dados e regra de negócio; SQL de vários domínios no mesmo lugar; classe que cria o banco, registra rotas e processa o fluxo. Se junta só duas responsabilidades e um domínio, use HIGH.

Correção: T-03.

## AP-05 [CRITICAL] Senha mal armazenada

Sinais: senha gravada como veio; `md5` ou `sha1` sem salt; "hash" próprio com base64, repetição ou corte; senha padrão quando o cliente não envia uma; comparação de senha em SQL.

Correção: T-04.

## AP-06 [CRITICAL] Dado sensível em resposta ou log

Sinais: serializador que inclui senha ou hash; rota de saúde ou diagnóstico que devolve segredo, caminho de banco ou configuração; número de cartão, token ou chave em `print`/`console.log`.

Correção: T-11.

## AP-07 [HIGH] Regra de negócio na rota ou no controller

Sinais: handler com cálculo, desconto, transição de estado, agregação de relatório ou várias consultas encadeadas; mais de ~30 linhas com lógica que não é HTTP; decisão de negócio em condicional literal dentro do handler.

Correção: T-06.

## AP-08 [HIGH] Estado global mutável e dependência sem injeção

Sinais: `global` em Python; `let` ou objeto no topo do módulo que as requisições alteram; conexão única criada sob demanda num módulo e importada por todos; cache sem limite em memória.

Correção: T-07.

## AP-09 [HIGH] Escrita em vários passos sem transação ou com órfãos

Sinais: duas ou mais escritas relacionadas sem `BEGIN`/`COMMIT` ou transação do ORM; registro criado antes de uma validação que pode recusar a operação; `DELETE` do pai sem tratar os filhos.

Correção: T-08.

## AP-10 [HIGH] Autenticação ausente ou falsa

Sinais: token previsível montado com o id; rota administrativa sem verificação; o cliente escolhe o próprio papel ou nível de acesso no cadastro.

Correção: T-05. Criar um sistema de autenticação muda o contrato da API: registre o finding e recomende, sem implementar, salvo nos casos do T-05.

## AP-11 [HIGH] Configuração de desenvolvimento ligada

Sinais: `debug=True` fixo; modo debug junto de `host="0.0.0.0"` (o depurador permite executar código); stack trace devolvido ao cliente.

Correção: T-02.

## AP-12 [HIGH] Entrada que derruba o processo

Sinais: método de string chamado em campo do corpo sem conferir o tipo dentro de callback assíncrono; `throw` ou acesso a `undefined` em callback sem `try`; handler `async` sem captura num framework que não trata promises rejeitadas.

Correção: T-10 e T-13.

## AP-13 [MEDIUM] Queries N+1

Sinais: consulta dentro de `for`, `forEach`, `map` ou compreensão; acesso a relação lazy do ORM dentro de laço; contadores manuais para juntar callbacks.

Correção: T-09.

## AP-14 [MEDIUM] Código duplicado

Sinais: o mesmo mapeamento de linha para objeto, a mesma validação ou a mesma regra copiados; método de model que já faz o cálculo e é ignorado pelas rotas.

Correção: T-06 e T-13.

## AP-15 [MEDIUM] Validação ausente na borda

Sinais: corpo ou query usados sem conferir presença, tipo e faixa; `int()`/`float()` direto em parâmetro; quantidade ou valor negativo aceito; atualização de registro inexistente devolvendo sucesso; corpo vazio gerando erro 500.

Correção: T-13.

## AP-16 [MEDIUM] Sem tratamento central de erros

Sinais: `try/except` ou `if (err)` repetido em cada handler; `except:` sem tipo; erro ignorado no callback; mensagem da exceção devolvida ao cliente.

Correção: T-10.

## AP-17 [MEDIUM] API deprecated ou legada

Procure cada linha da tabela. Confirme também em execução quando a Fase 3 subir a aplicação: `python -W default` e `node --trace-deprecation` mostram os avisos.

| Obsoleto | Equivalente atual |
| --- | --- |
| `datetime.utcnow()`, `utcfromtimestamp()` | `datetime.now(timezone.utc)`, `fromtimestamp(ts, timezone.utc)` |
| SQLAlchemy `Model.query.get(id)`, `get_or_404` legado | `db.session.get(Model, id)` |
| Flask `before_first_request`, `flask.ext.*` | inicialização na factory; `flask_<extensão>` |
| `imp`, `distutils` | `importlib`, `sysconfig`/`shutil` |
| `typing.List`, `typing.Dict` | `list`, `dict` |
| `new Buffer(x)` | `Buffer.from(x)`, `Buffer.alloc(n)` |
| `url.parse()` | `new URL()` |
| `crypto.createCipher` | `crypto.createCipheriv` |
| pacote `body-parser` no Express 4.16+ | `express.json()`, `express.urlencoded()` |
| `req.param()`, `res.send(<número>)` | `req.params`/`body`/`query`, `res.sendStatus()` |
| `fs.exists`, `util.isArray`, `String.prototype.substr` | `fs.existsSync`/`fs.stat`, `Array.isArray`, `slice` |

Correção: T-12.

## AP-18 [LOW] Números e strings mágicos

Sinais: limites, percentuais, faixas, listas de estados e portas escritos no meio da lógica; a mesma lista repetida; constantes declaradas e não usadas.

Correção: T-13.

## AP-19 [LOW] Nomes ruins

Sinais: variáveis de uma ou duas letras para dados de domínio; sombra de builtin (`id`, `type`, `list`); sufixos numéricos (`cursor2`); idiomas misturados no mesmo contrato interno.

Correção: T-03, ao mover o código.

## AP-20 [LOW] Código morto e imports sem uso

Sinais: import não referenciado; variável, função, dependência ou constante que ninguém chama. Confirme com uma busca no projeto inteiro antes de apontar.

Correção: remover.

## AP-21 [LOW] `print` ou `console.log` como log

Sinais: saída de depuração em handler; "envio" de notificação simulado por `print`.

Correção: T-14.
