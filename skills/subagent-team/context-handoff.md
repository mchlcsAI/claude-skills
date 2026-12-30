---
name: context-handoff
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/orchestration/subagent-team/SKILL.md
mode: "BRIEF"
consolidated-by: adr-nx-019
created: 2026-06-19
updated: 2026-09-25
version: 2.0
tags: [orchestration, context, delegation]
description: "Ponteiro do MODO BRIEF de subagent-team: destilar a sessão em campos de TaskPacket antes de delegar. Não é skill invocável."
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. Nenhuma mudança de texto. Um revisor só."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---
> **Não é skill invocável.** Absorvida como `## MODO BRIEF — destilar a sessão em
> TaskPacket` de [subagent-team](SKILL.md)
> em 2026-09-25 (adr-nx-019).

O único chamador era o PASSO 2 de subagent-team. O formato de brief próprio
(Decisões / Restrições / Estado / Tarefa / Fora do escopo / Ignorar) competia com
o TaskPacket, que é canônico para todo briefing de agente. O modo mantém o filtro
por destino e o limite de 30 linhas, e emite `evidence`, `negatives`, `objective`
e `scope.deny`.

Conteúdo anterior: `git show a255af6ca:04-SYSTEM/automation/skills/orchestration/subagent-team/context-handoff.md`.
