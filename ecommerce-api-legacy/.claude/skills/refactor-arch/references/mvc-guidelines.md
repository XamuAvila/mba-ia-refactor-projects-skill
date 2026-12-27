# Arquitetura MVC alvo (Fase 3)

## Estrutura

```
<projeto>/
├── src/
│   ├── config/settings          único lugar que lê o ambiente
│   ├── models/                  dados, entidades e regras de negócio
│   │   ├── database             conexão ou ORM, schema e seed
│   │   └── <entidade>_model
│   ├── controllers/
│   │   └── <entidade>_controller
│   ├── views/routes             só liga método e caminho a um controller
│   ├── middlewares/             tratamento central de erros
│   ├── services/                opcional: só I/O externo (e-mail, gateway)
│   └── app                      composition root
└── app.py                       só em Python, se era o comando de entrada
```

`snake_case` em Python (`item_model.py`), `kebab-case` em JavaScript (`item-model.js`). Em outra linguagem, use a convenção dela mantendo as camadas. Em Python, cada pasta tem `__init__.py` e os imports são absolutos (`from src.models...`).

## Responsabilidades

| Camada | Faz | Não faz |
| --- | --- | --- |
| `config` | lê variáveis de ambiente e expõe um objeto de configuração | importar outra camada |
| `models` | consultas, transações, entidades, invariantes e cálculos de negócio | ler a requisição, montar resposta HTTP |
| `controllers` | validar a entrada, chamar models, escolher status e corpo | SQL, regra de negócio |
| `views/routes` | método + caminho -> controller | lógica; importar models |
| `middlewares` | traduzir erros em resposta | depender de models ou controllers |
| `app` | criar banco, models e controllers, injetar, registrar rotas e middlewares | regra de negócio |

Dependências apontam para dentro: `views -> controllers -> models -> config`. Só `app` conhece tudo.

Injeção de dependência: o model recebe a conexão, o controller recebe o model, as rotas recebem o controller. Com um ORM que já expõe um objeto de sessão global gerenciado por requisição (Flask-SQLAlchemy, por exemplo), use-o direto no model: não embrulhe.

## Configuração

Toda credencial e todo valor que muda entre ambientes vem do ambiente, com um padrão que deixa a aplicação subir em desenvolvimento:

- Porta e banco: o padrão é o mesmo valor do código original.
- `DEBUG`: falso.
- `HOST`: `127.0.0.1`.
- Chave de assinatura ausente: gere uma aleatória no boot e avise no log.
- Credencial de serviço externo ausente: a integração fica desligada e registra no log.

Documente as variáveis num `.env.example` sem valores reais.

## Contrato da API

Mesmo método, caminho, status, chaves do corpo e mensagens de sucesso e de erro tratado. Nenhuma rota passa a exigir autenticação que não exigia: falta de autenticação é finding (CRITICAL ou HIGH) com recomendação, não mudança da Fase 3. As únicas mudanças permitidas, todas listadas no resumo final:

1. Valor sensível (senha, hash, segredo) é mascarado; a chave continua no corpo.
2. Erro inesperado devolve mensagem genérica em vez do texto da exceção.
3. Entrada inválida que causava 500 ou derrubava o processo passa a devolver 400.
4. Corrigir uma falha de segurança ou de integridade muda a resposta de quem a explorava: injeção que autenticava passa a 401, escrita que deixava saldo negativo passa a ser recusada.

Na dúvida, o contrato vence: uma entrada válida para o código original que só parece errada (valor negativo, formato frouxo, registro inexistente que devolvia sucesso) continua aceita. O finding fica como parcial no resumo, com o motivo e a mudança recomendada.

`HOST` e `DEBUG` com padrão seguro não mudam o contrato, mas mudam a operação: avise no resumo e no README do projeto.

## Projetos que já têm camadas

Não reescreva o que funciona. Mova para `src/`, crie o que falta (quase sempre `controllers`, `config`, `middlewares`), tire a regra de negócio das rotas e use os métodos que os models já oferecem. Scripts auxiliares (seed, migração) continuam na raiz e passam a importar de `src/`.

## Dados existentes

Se o formato de um dado persistido mudar (hash de senha, por exemplo), o registro antigo precisa continuar funcionando ou o seed precisa ser refeito. Diga qual dos dois no resumo.
