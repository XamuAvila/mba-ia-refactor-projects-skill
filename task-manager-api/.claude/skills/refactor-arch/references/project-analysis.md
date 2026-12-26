# Análise de projeto (Fase 1)

Tudo aqui é leitura. Não instale dependências, não rode a aplicação e não crie arquivos.

## Quais arquivos contam

Conte os arquivos de código-fonte da aplicação. Fica de fora: dependências (`node_modules`, `.venv`, `vendor`), lockfiles, caches, banco local, coleções de teste de API, configuração de ferramentas e a pasta da própria skill.

## Linguagem, framework e versão

| Manifesto | Linguagem | Onde está a versão exata |
| --- | --- | --- |
| `package.json` | JavaScript ou TypeScript (há `tsconfig.json`) | lockfile (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`) |
| `requirements.txt`, `pyproject.toml`, `Pipfile` | Python | o próprio arquivo ou o lock |
| `pom.xml`, `build.gradle` | Java ou Kotlin | o próprio arquivo |
| `go.mod` | Go | `go.mod` |
| `Gemfile` | Ruby | `Gemfile.lock` |
| `composer.json` | PHP | `composer.lock` |

Framework: a dependência web do manifesto, confirmada por um import no código. Sem manifesto, deduza pelos imports e diga que foi dedução.

Liste as dependências diretas relevantes (web, banco, segurança, validação).

## Banco de dados

- Driver ou ORM nas dependências e nos imports.
- String de conexão, caminho de arquivo, `:memory:`.
- Tabelas: `CREATE TABLE`, classes de model do ORM, migrations.
- Seed: inserções feitas no boot ou em script separado. Anote como popular o banco.

## Domínio

Uma frase, tirada dos nomes de tabelas, rotas e mensagens. Cite as entidades principais.

## Arquitetura atual

Classifique e justifique com um dado concreto:

- **Monolítica:** rotas, regra de negócio e acesso a dados nos mesmos arquivos.
- **Camadas parciais:** há pastas por camada, mas há regra de negócio ou acesso a dados fora do lugar.
- **Camadas completas:** dependências apontam num só sentido. Confirme pelos imports, não pelos nomes de pasta.

## Entrada e inventário de endpoints

Ache o comando de boot (README, scripts do manifesto, bloco principal), a porta e o passo de seed.

Monte a tabela de **todos** os endpoints, procurando por decorators de rota, registros programáticos (`add_url_rule`, `router.get`, `app.post`), blueprints e routers montados com prefixo. Para cada um: método, caminho completo, handler, formato de sucesso (status e chaves do corpo). A Fase 3 é validada contra essa tabela; um endpoint que ficar de fora aqui não será testado.

## Saída

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework e versão>
Dependencies:  <dependências relevantes>
Domain:        <domínio e entidades>
Architecture:  <classificação e evidência>
Source files:  <n> files analyzed
DB tables:     <tabelas>
Entry point:   <comando de boot e porta>
Endpoints:     <n> routes
================================
```
