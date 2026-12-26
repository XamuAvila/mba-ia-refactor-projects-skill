#!/usr/bin/env bash
# Comando único de verificação do desafio. Decisões em docs/adrs/ADR-002-verificacoes-deterministicas.md.
# Uso: scripts/check.sh [tudo|estrutura|api|lint] [projeto...]
set -uo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROJECTS=(code-smells-project ecommerce-api-legacy task-manager-api)
SKILL=.claude/skills/refactor-arch
BASE_COMMIT=6d1ce6248c3e956801010a89d8bdaab48029bf30
AUTHOR="Samuel Ávila <56359366+XamuAvila@users.noreply.github.com>"
export PATH="$HOME/.local/bin:$PATH"
failures=0

check() { # check <descrição> <comando...>
  local name=$1 out
  shift
  if out=$("$@" 2>&1); then
    echo "OK    $name"
    printf '%s\n' "$out" | grep -E '│ (Requests|Assertions)' | sed 's/^/      /'
  else
    echo "FALHA $name"
    printf '%s\n' "$out" | tail -40 | sed 's/^/      /'
    failures=$((failures + 1))
  fi
}

is_node() { [ -f "$ROOT/$1/package.json" ]; }
port_of() { if is_node "$1"; then echo 3000; else echo 5000; fi; }

install() {
  cd "$ROOT/$1" || return 1
  if is_node "$1"; then
    npm ci --silent --no-audit --no-fund || npm install --no-audit --no-fund
  else
    [ -d .venv ] || uv venv -q .venv
    uv pip install -q -p .venv -r requirements.txt
    if [ -f requirements-dev.txt ]; then uv pip install -q -p .venv -r requirements-dev.txt; fi
  fi
}

# Sobe a aplicação num banco limpo, roda a coleção Bruno e derruba o processo.
api() {
  local p=$1 port log pid status=1 cmd
  port=$(port_of "$p")
  cd "$ROOT/$p" || return 1
  if ss -ltn "sport = :$port" | grep -q LISTEN; then
    echo "porta $port ocupada"
    return 1
  fi
  if is_node "$p"; then
    cmd=(node src/app.js)
  else
    rm -f loja.db instance/loja.db tasks.db instance/tasks.db
    if [ -f seed.py ]; then .venv/bin/python seed.py || return 1; fi
    cmd=(.venv/bin/python app.py)
  fi
  log=$(mktemp)
  ADMIN_TOKEN=token-local-de-teste setsid "${cmd[@]}" >"$log" 2>&1 &
  pid=$!
  for _ in $(seq 60); do
    curl -s -o /dev/null "http://localhost:$port/" && break
    kill -0 "$pid" 2>/dev/null || break
    sleep 0.5
  done
  if kill -0 "$pid" 2>/dev/null; then
    (cd bruno && bru run --env local)
    status=$?
  fi
  kill -- "-$pid" 2>/dev/null
  wait "$pid" 2>/dev/null
  echo "--- log da aplicação"
  tail -20 "$log"
  rm -f "$log"
  return "$status"
}

lint() {
  cd "$ROOT/$1" || return 1
  if is_node "$1"; then
    test -f biome.json || { echo "sem biome.json"; return 1; }
    ls lint/grit/*.grit >/dev/null && npx --no-install biome check .
  else
    grep -q "tool.importlinter" pyproject.toml 2>/dev/null || { echo "sem contrato do import-linter"; return 1; }
    .venv/bin/ruff check . && .venv/bin/lint-imports
  fi
}

skill_identical() {
  local first="$ROOT/${PROJECTS[0]}/$SKILL" p
  test -f "$first/SKILL.md" || return 1
  for p in "${PROJECTS[@]:1}"; do diff -r "$first" "$ROOT/$p/$SKILL" || return 1; done
}

catalog_ok() {
  local f="$ROOT/${PROJECTS[0]}/$SKILL/references/anti-patterns.md" n s
  test -f "$f" || return 1
  n=$(grep -cE '^## AP-[0-9]+ \[(CRITICAL|HIGH|MEDIUM|LOW)\]' "$f")
  [ "$n" -ge 8 ] || { echo "só $n anti-patterns"; return 1; }
  for s in CRITICAL HIGH MEDIUM LOW; do grep -qE "^## AP-[0-9]+ \[$s\]" "$f" || { echo "sem $s"; return 1; }; done
  grep -qi deprecated "$f"
}

playbook_ok() {
  local f="$ROOT/${PROJECTS[0]}/$SKILL/references/playbook.md"
  test -f "$f" || return 1
  awk '/^## T-[0-9]+/ { n++ } /^Antes/ { a[n] = 1 } /^Depois/ { d[n] = 1 }
       END { if (n < 8) exit 1; for (i = 1; i <= n; i++) if (!a[i] || !d[i]) { print "T-" i " sem antes/depois"; exit 1 } }' "$f"
}

skill_agnostic() {
  test -d "$ROOT/${PROJECTS[0]}/$SKILL" || return 1
  ! grep -rniE 'produto|pedido|usuario|checkout|course|enrollment|task|AppManager|loja\.db' "$ROOT/${PROJECTS[0]}/$SKILL"
}

report_ok() { # ao menos 5 findings, 1 CRITICAL/HIGH, ordenados e com arquivo:linha
  local f="$ROOT/reports/audit-project-$1.md"
  test -f "$f" || return 1
  awk '/^### \[(CRITICAL|HIGH|MEDIUM|LOW)\]/ {
         n++; split("CRITICAL HIGH MEDIUM LOW", s, " ")
         for (i = 1; i <= 4; i++) if (index($0, "[" s[i] "]")) r = i
         if (r < last) { print "fora de ordem: " $0; bad = 1 }
         last = r; if (r <= 2) high++ }
       /^File: .*:[0-9]+/ { files++ }
       END { if (n < 5 || high < 1 || files < n || bad) { print n " findings, " high " altos, " files " com linha"; exit 1 } }' "$f"
}

readme_ok() {
  local s
  for s in "Análise Manual" "Construção da Skill" "Resultados" "Como Executar"; do
    grep -qE "^## .*$s" "$ROOT/README.md" || { echo "falta a seção $s"; return 1; }
  done
}

markdown_ok() {
  ! git -C "$ROOT" ls-files --cached --others --exclude-standard '*.md' |
    grep -vE '^(README\.md|[^/]+/README\.md|reports/audit-project-[123]\.md|docs/(adrs|rfcs)/.*\.md|agent_docs/.*\.md|[^/]+/\.claude/skills/refactor-arch/.*\.md)$'
}

history_ok() {
  ! git -C "$ROOT" log "$BASE_COMMIT..HEAD" --format='%an <%ae>|%cn <%ce>' | grep -vxF "$AUTHOR|$AUTHOR" &&
    ! git -C "$ROOT" log "$BASE_COMMIT..HEAD" --format='%B' | grep -iE 'claude|anthropic|co-authored|generated with'
}

structure() {
  check "skill nos 3 projetos e idêntica" skill_identical
  check "catálogo com 8+ anti-patterns, 4 severidades e deprecated" catalog_ok
  check "playbook com 8+ transformações com antes e depois" playbook_ok
  check "skill sem nomes de domínio dos projetos" skill_agnostic
  for n in 1 2 3; do check "reports/audit-project-$n.md" report_ok "$n"; done
  check "README com as 4 seções" readme_ok
  check "llms.txt" test -f "$ROOT/llms.txt"
  check "ADRs de estrutura e de verificações" test -f "$ROOT/docs/adrs/ADR-001-estrutura-de-pastas.md" -a -f "$ROOT/docs/adrs/ADR-002-verificacoes-deterministicas.md"
  check "nenhum .md fora do permitido" markdown_ok
  check "histórico com a autoria certa e sem atribuição" history_ok
}

mode=${1:-tudo}
shift || true
[ $# -gt 0 ] && PROJECTS_RUN=("$@") || PROJECTS_RUN=("${PROJECTS[@]}")

case $mode in tudo | estrutura) structure ;; esac
for p in "${PROJECTS_RUN[@]}"; do
  case $mode in tudo | api | lint) check "$p: dependências" install "$p" ;; esac
  case $mode in tudo | api) check "$p: aplicação sobe e passa na coleção Bruno" api "$p" ;; esac
  case $mode in tudo | lint) check "$p: lint de arquitetura" lint "$p" ;; esac
done

echo "falhas: $failures"
[ "$failures" -eq 0 ]
