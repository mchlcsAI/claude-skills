---
status: active
parent: "[triage-classification](../SKILL.md)"
kind: reference
name: triage-classification-09-relatorio
type: skill-reference
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

> Formato do relatório do MODO LOTE MANUAL de [triage-classification](../SKILL.md). Na F1 do pipeline não se usa: lá o relatório por shard é gravado por `f1-merge.py`.

```markdown

## Decisão Individual (todos analisados)

| Arquivo | Decisão | Motivo | Interest |
|---------|---------|--------|----------|
| `<path>` | approved | <motivo> | core |
| `<path>` | disapproved | dup | — |
| `<path>` | disapproved | junk (<sinal>) | — |
| `<path>` | disapproved | off-topic | — |

## Aprovados para Ingest

| Arquivo | Interest | Domínio | Destaque |
|---------|----------|---------|----------|
| `<path>` | core | ai-agents | <1 linha> |
| `<path>` | off | articles ou ambiguous | <1 linha — captura leve/parada segura> |

## Descartados (08-ARCHIVE/disapproved/)

| Arquivo | Motivo |
|---------|--------|
| `<path>` | dup |
| `<path>` | junk (<sinal>) |
| `<path>` | off-topic |

## Sugestões de Complementos no Vault (rascunho — caveman ultra)
- complementa: [arquivo] → Y

## Melhorias Identificadas no Vault (rascunho — caveman ultra)
- concept-candidate: `<nome>` (N arquivos)
- entity-candidate: `<nome>` (X, Y)
- skill-candidate: `<nome>` (N arquivos)
- hook-candidate: `<nome>`
- agent-candidate: `<nome>`

> Flags 1-linha, sem prosa/justificativa — versão refinada/priorizada com
> wikilinks é trabalho da F3 (`report-synthesis`, F3.2/F3.3).

## Estatísticas
- Total analisado: N
- Approved: X (core: a, adjacent: b, off: c)
- Disapproved: Y (dup: d, junk: e, off-topic: f)
- Taxa de aprovação: Z%
- Domínio dominante: <domínio>
```
