# Template do relatório de auditoria (Fase 2)

Imprima exatamente neste formato. Os rótulos (`Project`, `File`, `Description`, `Impact`, `Recommendation`) ficam em inglês; o texto, em português. Nada de marcações extras antes ou dentro do relatório.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <linguagem> + <framework>
Files:   <n> analyzed | ~<linhas> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <nome do anti-pattern> (AP-NN)
File: <caminho relativo>:<linhas>[, <outro caminho>:<linhas>]
Description: <o que há nessas linhas, citando o trecho decisivo>
Impact: <consequência concreta neste projeto>
Recommendation: <o que fazer> (T-NN)

### [HIGH] ...

## Deprecated APIs
- <arquivo:linha> <API obsoleta> -> <equivalente>
(ou "Nenhuma encontrada.")

================================
Total: <n> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Regras:

- Ordem: todos os CRITICAL, depois HIGH, MEDIUM e LOW.
- Todo finding tem a linha `File:` com pelo menos um número de linha. Intervalos como `12-30`; várias linhas como `12,18,40`.
- Um finding por causa raiz: ocorrências da mesma causa entram no mesmo `File:`.
- Os números do `Summary` e do `Total` batem com a lista.
- Não repita o valor de um segredo encontrado; diga o nome da variável.
- A seção `Deprecated APIs` é obrigatória. Cada item dela também é um finding AP-17.
