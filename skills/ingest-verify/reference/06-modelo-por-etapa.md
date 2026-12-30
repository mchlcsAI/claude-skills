---
name: ingest-verify-modelo-por-etapa
kind: reference
type: skill
status: active
parent: "[ingest-verify](../SKILL.md)"
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor. Em aberto: Haiku lê source page, conteúdo derivado de clipping, e a HR1 só abre exceção por ADR."
---

## Modelo por etapa — ingest-verify

| Etapa | Modelo | Justificativa |
|-------|--------|---------------|
| Passo 0: `judge-ingest.py` | — | Determinístico, zero tokens |
| C1, C1.5, C2, C4 a C10 (bash) | — | Zero tokens; em lote, C8 roda uma vez sobre o batch |
| C11, grep de números e claims (bash) | — | Zero tokens; só aponta candidato |
| C3 Tese central | Haiku | Julgamento simples — 1 pergunta Y/N |
| C11, julgamento do que o grep apontou | Haiku | Compara claim e fonte bruta |
| Relatório final | Haiku | Estruturação de findings |
