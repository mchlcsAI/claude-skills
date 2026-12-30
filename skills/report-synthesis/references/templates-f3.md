---
status: active
parent: "[report-synthesis](../SKILL.md)"
kind: reference
name: report-synthesis-templates-f3
type: skill-reference
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

> Template de [report-synthesis](../SKILL.md). O Nexus materializa; esta skill não escreve. Carregar no passo F3.3.

## F3.3 Vault Impact — tabela

Tabela de impacto:

| Melhoria | Prioridade | Esforço | Status | Fonte |
|----------|-----------|---------|--------|-------|
| Skill: `<nome>` | alta/média/baixa | horas/dias | pendente | `source` |
| Agent: `<nome>` | alta/média/baixa | horas/dias | pendente | `source` |
| Hook: `<nome>` | alta/média/baixa | horas/dias | pendente | `source` |
| Concept: `<nome>` | alta/média/baixa | horas/dias | pendente | `source` |
| Entity: `<nome>` | alta/média/baixa | horas/dias | pendente | `source` |

**Prioridade:** alta = bloqueia vault saudável · média = nice-to-have · baixa = backlog
**Status:** pendente · em-progresso · done

## O que saiu daqui

Os blocos F3.9 (append em `hot-<domínio>.md`), F3.5 (veredito em `hot.md`), notas de execução, frontmatter
`ingest-diario` e exemplo saíram em 2026-12-24. Eles escreviam `hot.md`, que está em `forbidden_effects` da skill, e
citavam `ingest-diario-<data>.md`, que deu lugar a `pipeline-drain-<data>.md`. O template vivo do relatório é
F3-relatorio. Texto antigo:
`git show 4eb59cf2d:04-SYSTEM/automation/skills/pipeline/report-synthesis/references/templates-f3.md`.
