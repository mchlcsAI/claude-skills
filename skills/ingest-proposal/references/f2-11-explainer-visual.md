---
name: f2-11-explainer-visual
kind: reference
type: skill
status: active
parent: "[ingest-proposal](../SKILL.md)"
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

# F2.11 Explainer visual (fontes densas)

> **Passo manual, depois de materializar.** O prompt de `pipeline-f2-run.py` pede só os headings de `DOC_HEADINGS`, então o drain não gera `## Explainer`. Quem grava é o Nexus.

Condição de uso: a fonte é densa (paper acadêmico, apostila FIAP `type: study-material`, ou >6000 palavras com densidade técnica alta). Fontes curtas ou simples não disparam.

**Princípio**: papers e apostilas são densos. Um diagrama da estrutura conceitual acelera revisão e fixa a relação entre conceitos (insight McAteer: explainer visual antes do entendimento próprio).

## Fluxo

1. Com a source page já criada, gerar um bloco Mermaid (`flowchart TD` ou `mindmap`) resumindo a estrutura conceitual da fonte (conceitos-chave + relações).
2. Embutir o bloco na source page sob nova seção `## Explainer`.

## Template (seção na source page)

````markdown
## Explainer

```mermaid
flowchart TD
  A[Conceito central] --> B[Sub-conceito 1]
  A --> C[Sub-conceito 2]
```
````

## Regras

- **Mermaid inline**, não canvas: mais barato, versionável em markdown.
- **Append**: adiciona seção, não reescreve a source page.
