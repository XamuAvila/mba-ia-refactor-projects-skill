# ADR-002: Verificações determinísticas

- Status: aceito
- Data: 2026-12-26

## Contexto

Os critérios do desafio precisam ser conferidos da mesma forma antes e depois de cada execução da skill. O que uma máquina consegue verificar não fica a cargo de leitura humana.

## Decisão

Um comando único, `scripts/check.sh`, roda tudo. Modos: `estrutura`, `api`, `lint` ou `tudo` (padrão).

| Regra do enunciado | Verificação | Ferramenta |
| --- | --- | --- |
| Aplicação sobe sem erros | boot em banco limpo | `scripts/check.sh api` |
| Endpoints originais respondem (antes e depois) | coleção em `<projeto>/bruno/` | Bruno CLI |
| Views/routes não importam models; models não importam controllers (Python) | contratos `layers` e `forbidden` | import-linter |
| Views/routes não importam models; models não importam controllers (Node) | plugins em `lint/grit/` | Biome + ultracite + GritQL |
| SQL montado por string, segredo no código, `utcnow` | regras `S`, `DTZ003` | Ruff |
| Skill presente e idêntica nos 3 projetos | `diff -r` | shell |
| Catálogo com 8+ anti-patterns, 4 severidades e APIs deprecated | contagem de cabeçalhos `## AP-` | shell |
| Playbook com 8+ transformações com antes e depois | contagem de cabeçalhos `## T-` | awk |
| Skill agnóstica | nenhum nome de domínio dos projetos nos arquivos da skill | grep |
| Relatórios: 5+ findings, 1+ CRITICAL/HIGH, ordenados, com arquivo e linha | leitura de `reports/audit-project-N.md` | awk |
| README com as 4 seções, `llms.txt`, ADRs, sem `.md` solto | existência e lista permitida | shell + git |
| Autoria dos commits e ausência de atribuição | `git log` | git |

Ficaram de fora:

- tsc e knip: os projetos são JavaScript sem tipos e Python; o desafio não pede checagem de tipos nem de código morto.
- ESLint: nenhum projeto o usava.
- Testes unitários: o critério de aceite é o comportamento HTTP, coberto pela coleção Bruno.

A pausa da Fase 2 depende de um humano e não é automatizada.

## Consequências

- `estrutura` e `lint` falham até a skill existir e os projetos serem refatorados. Isso é esperado.
- A coleção Bruno envia o cabeçalho `X-Admin-Token` nas rotas administrativas perigosas. O código original o ignora; o refatorado exige o token. A mesma coleção vale antes e depois.
- As asserções não dependem de campos sensíveis (senha, chave secreta), que a refatoração remove das respostas.
