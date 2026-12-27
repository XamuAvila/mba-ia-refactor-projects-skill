# Validação e lint de arquitetura (Fase 3)

A Fase 3 só termina com três verdes: aplicação sobe, coleção de API passa e lint passa. Se um deles não passar, diga qual e mostre a saída; não declare sucesso.

## 1. Linha de base, antes de mudar código

1. Instale as dependências num ambiente isolado (`npm ci`; em Python, `.venv` com `uv venv` ou `python3 -m venv`). Nunca no Python do sistema.
2. Se existir `bruno/`, use-a. Se não, crie uma coleção Bruno (`bruno/bruno.json`, `bruno/environments/local.bru`, um `.bru` por requisição com `meta`, método, `body:json` e `assert`) cobrindo **todos** os endpoints do inventário, com casos de sucesso e os erros tratados principais.
3. Apague o banco local de desenvolvimento, rode o seed se houver, suba a aplicação com o comando original, em segundo plano, guardando o PID.
4. Rode: `cd bruno && npx -y @usebruno/cli@4 run --env local`.
5. Guarde o resultado. Se algo falhar aqui, o erro é da coleção (ou um bug já existente, que deve ser anotado): ajuste antes de refatorar.
6. Encerre o processo que você iniciou, pelo PID. Não encerre processos que não são seus; se a porta estiver ocupada, use outra pela variável de ambiente ou avise.

Inclua asserções de presença das chaves que carregam valor sensível: elas precisam continuar no corpo depois da refatoração.

## 2. Depois de refatorar

Banco limpo, mesmo comando de boot, mesma coleção. Nenhuma asserção é afrouxada para passar; só se ajusta a que comparava um valor sensível agora mascarado, e isso vai para o resumo. Nenhuma requisição ganha cabeçalho de autenticação novo, e os corpos mantêm as mesmas chaves. Confira também a lista de endpoints registrados contra o inventário.

## 3. Lint de arquitetura

### Python

`requirements-dev.txt` com `ruff` e `import-linter` nas versões instaladas, e em `pyproject.toml`:

```toml
[tool.ruff]
line-length = 110
target-version = "py310"  # a menor versão que o projeto suporta
extend-exclude = ["bruno"]

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S", "DTZ003"]

[tool.importlinter]
root_package = "src"

[[tool.importlinter.contracts]]
name = "camadas: views > controllers > models > config"
type = "layers"
layers = ["src.views", "src.controllers", "src.models", "src.config"]

[[tool.importlinter.contracts]]
name = "views não importam models"
type = "forbidden"
source_modules = ["src.views"]
forbidden_modules = ["src.models"]
allow_indirect_imports = true

[[tool.importlinter.contracts]]
name = "middlewares não conhecem as camadas de negócio"
type = "forbidden"
source_modules = ["src.middlewares"]
forbidden_modules = ["src.models", "src.controllers", "src.views"]
```

Rodar: `ruff check .` e `lint-imports`. Cada contrato precisa aparecer como `KEPT`.

### JavaScript e TypeScript

```bash
npm install --save-dev --save-exact @biomejs/biome ultracite
```

`biome.json`:

```json
{
  "$schema": "./node_modules/@biomejs/biome/configuration_schema.json",
  "extends": ["ultracite/biome/core"],
  "files": {
    "includes": ["!**/.*", "!**/bruno", "!**/lint", "!**/*.md", "!**/*.json"]
  },
  "plugins": [
    "./lint/grit/views-without-models.grit",
    "./lint/grit/models-without-controllers.grit",
    "./lint/grit/middlewares-without-layers.grit"
  ]
}
```

`lint/grit/views-without-models.grit`:

```grit
language js

or {
  `require($source)`,
  JsImport() as $source
} where {
  $filename <: r".*/views/.*",
  $source <: r".*models.*",
  register_diagnostic(span = $source, message = "views/routes não importam models", severity = "error")
}
```

`lint/grit/models-without-controllers.grit`:

```grit
language js

or {
  `require($source)`,
  JsImport() as $source
} where {
  $filename <: r".*/models/.*",
  $source <: r".*(?:controllers|views).*",
  register_diagnostic(span = $source, message = "models não importam controllers nem views", severity = "error")
}
```

`lint/grit/middlewares-without-layers.grit`:

```grit
language js

or {
  `require($source)`,
  JsImport() as $source
} where {
  $filename <: r".*/middlewares/.*",
  $source <: r".*(?:models|controllers|views).*",
  register_diagnostic(span = $source, message = "middlewares não importam models, controllers nem views", severity = "error")
}
```

O preset já inclui `**` e as listas de `includes` se somam: `src/**` não restringe nada. Use as exclusões acima; sem `!**/.*`, o `--write` reescreve arquivos de pastas ocultas, inclusive os desta skill. O ultracite precisa de um `.gitignore` dentro do projeto (o da raiz do repositório não basta); se faltar, crie um com `node_modules/`. Rode `npx biome check --write .` e corrija à mão o que sobrar, até `npx biome check .` sair sem erro. Não desligue os plugins; só desligue uma regra do preset se ela contrariar o framework, com o motivo no resumo.

Para provar que o lint de camadas está ativo, acrescente por um instante um import proibido, veja o erro e desfaça.

Outra linguagem: use o linter de dependências dela com as mesmas regras.

## 4. Resumo final

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore>

## Contract changes
<lista, ou "none">

## Validation
  <✓ ou ✗> Application boots without errors
  <✓ ou ✗> API collection: <passaram>/<total> requests (before: <n>/<total>)
  <✓ ou ✗> Architecture lint: <comandos>
  <✓ ou ✗> Findings fixed: <n>/<total>; not fixed: <quais e por quê>
================================
```
