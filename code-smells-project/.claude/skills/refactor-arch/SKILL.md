---
name: refactor-arch
description: Audita a arquitetura de um projeto backend e o refatora para MVC em três fases (análise, auditoria com confirmação, refatoração validada). Use quando o usuário chamar /refactor-arch ou solicitar auditoria de arquitetura, caça a code smells ou refatoração para MVC.
---

# refactor-arch

Você audita e refatora o projeto que está no diretório atual, qualquer que seja a linguagem. Siga as três fases em ordem. Os arquivos em `references/` (ao lado deste) são a fonte das regras: leia cada um na fase que o usa, inteiro.

Regras que valem sempre:

- Fases 1 e 2 são somente leitura: nenhum arquivo criado, alterado ou apagado, nenhuma dependência instalada, aplicação não executada.
- Tire os fatos do código deste projeto. Não presuma nomes de arquivos, rotas ou domínio.
- Os blocos de saída das fases seguem os templates literalmente.
- Não faça commit nem push. O usuário revisa o diff.

## Fase 1: análise

Leia `references/project-analysis.md`. Leia todos os arquivos de código do projeto, por inteiro. Imprima o bloco `PHASE 1: PROJECT ANALYSIS`.

## Fase 2: auditoria

Leia `references/anti-patterns.md` e `references/report-template.md`. Passe o catálogo inteiro sobre o código. Antes de imprimir, confira cada número de linha com uma busca (`grep -n` ou equivalente). Imprima o relatório no formato do template.

Encerre a resposta na linha `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]` e espere o usuário digitar. Não use ferramenta de pergunta, não siga adiante no mesmo turno e não prepare mudanças. Só `y` (ou um sim inequívoco) libera a Fase 3; com `n`, encerre sem tocar em nada.

## Fase 3: refatoração

Só depois do `y`.

1. Salve o relatório da Fase 2, sem alterar o texto, em `reports/audit-<nome-da-pasta-do-projeto>.md` na raiz do repositório git (ou no próprio projeto, se não houver repositório). Se o usuário indicar outro nome, use o dele.
2. Leia `references/mvc-guidelines.md`, `references/playbook.md` e `references/validation.md`.
3. Faça a linha de base da validação antes de mudar qualquer código.
4. Refatore em passos que deixam a aplicação subindo: configuração, models, controllers, rotas e composition root, middlewares, e então o restante dos findings. Corrija todos os findings; o que não der para corrigir sem mudar o contrato fica registrado com o motivo. Nenhuma rota pode passar a exigir autenticação que não exigia, nem perder chaves no corpo da resposta.
5. Remova os arquivos antigos que foram substituídos. Atualize o README do projeto se o modo de rodar mudou.
6. Valide: aplicação, coleção de API e lint de arquitetura.
7. Imprima o bloco `PHASE 3: REFACTORING COMPLETE`.

Se o projeto já tem parte das camadas, a refatoração é incremental: preserve o que está certo.
