---
origin: native
kind: skill-proc
resolver-status: exposed
name: router-select
skill: router-select
version: 1.2
author: Nexus Agent System
source: Model Routing v3 (Fase 4)

id: "router-select"
title: "Skill: Router Select — pergunta de modo interativa"
type: "skill"
created: "2026-07-16"
status: active
updated: 2026-12-24
tags: ["routing", "model-selection", "interactive", "grilling-pattern"]
owner: "nexus"
description: "Use when: @router-select · escolher modo de execução antes de tarefa roteada · resolver effort de deep work ambíguo. Interactive routing preflight; declare execution mode (claude) and, when needed, ask effort before starting a routed task."
invocation: "user"
triggers:
  positive:
    - "@router-select"
    - "choose execution mode before routed work"
    - "resolve effort for ambiguous deep work"
  negative:
    - "mode fixed by caller"
    - "noninteractive deterministic run"
    - "task with no routing choice"
route:
  profile: "standard"
  risk: "low"
consumes: []
reads: ["task", "mode-options", "effort-signal"]
writes: []
tools: []
references: []
verifier: ["Declare mode claude without asking, ask effort only when ambiguity is material, and return a recorded selection or documented default."]
human_gate: false
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---


# Skill: Router Select — preflight de modo

## Propósito
Confirmar **modo** (Codex/OpenAI saiu em 2026-09-26; Claude é o único runtime desde 2026-10-11) — e, se a tarefa for deep/ambígua, **effort** — antes de rodar uma tarefa roteada em sessão interativa. Padrão `grill-me` refinado: convergir nível a nível, opções concretas com dado, nunca abstração solta.

## Trigger nítido
- Início de tarefa roteada em sessão interativa: rotina manual, batch ingest, pipeline.

**NÃO dispara:** cron/background/subagente; tarefa <5 min; modo já escolhido nesta sessão.

## Pergunta hierárquica

1. Confirmar que o trigger dispara (não em cron, subagente, tarefa de menos de 5 min ou modo já escolhido).
2. Declarar o modo `claude` sem perguntar: é o único runtime desde 2026-10-11, então não há escolha a fazer.
3. Perguntar o effort só se a tarefa for deep, ambígua ou com confidence abaixo de 0,60. Nesse caso pergunte de fato e espere a resposta: o modo é declarado, o effort é do usuário.
4. Sem resposta ou em cron, usar `claude` como default e registrar a assumption no log.
5. Devolver a seleção antes de agir.

**1. Modo** (sempre, se ainda não escolhido na sessão):
> "Claude (Opus 5.6·medium default e deep; effort high só advisor/security-gate)." Não há alternativa Codex/OpenAI; não perguntar, só declarar.

**2. Effort** (só se a tarefa for deep/ambígua — perfil `deep`/`critical`/`advisor` ou confidence <0.60):
> "Effort low/medium/high? Cada degrau ≈ +10% qualidade por custo multiplicativo de tokens (1 linha de custo relativo antes de perguntar)."
> Ofereça `high` só em security-gate declarado. No perfil `advisor`, `high` é a consulta pontual, não o effort de execução.

Não perguntar effort em tarefa `economy`/`standard`/`deterministic` sem sinal de ambiguidade — resolve pelo default do perfil (job-routing-map).

## Persistência
- Resposta de modo vale a sessão inteira (não reperguntar).
- Se o usuário expressar padrão ("sempre Claude p/ ingest") → gravar em auto-memory (`user`/`feedback`).
- Recall de memória é probabilístico → sem preferência recuperada, **perguntar ou usar default — nunca assumir silenciosamente**.

## Default sem resposta / cron
- `claude`.
- Pedido explícito para "perguntar ao usuário" num job de cron não muda isso: ninguém responde de madrugada. Declare o default e registre a assumption.
- Registrar assumption + runtime escolhido no log da run (telemetria: `06-GENERATED/observability/routing-telemetry.jsonl`, campo `runtime`).

## Wiring
- Referenciado por model-routing §Ordem de decisão (passo 0: modo).

## Relations
- Padrão de pergunta: `grill-me`
- Política: model-routing
- IDs/perfis: model-catalog
- Mapa rotina→effort: job-routing-map

**Critério de sucesso:** modo confirmado (ou default declarado no log) e seleção devolvida antes de executar a tarefa.

## Completion

- [ ] Trigger conferido e modo declarado, sem perguntar.
- [ ] Effort perguntado só em tarefa deep ou ambígua, com a resposta registrada, ou default e assumption no log.
- [ ] Seleção devolvida antes de agir.

## Failure modes

- **Perguntar fora de sessão interativa**: cron, background ou subagente → ninguém responde; use o modo do contrato do job. Vale também para "confirma?" ou lista de opções no fim da resposta: em cron, entregue a seleção declarada e pare.
- **Reperguntar o modo**: pergunta repetida na mesma sessão → reuse a escolha registrada.
- **Default silencioso**: sem preferência recuperada, assumir sem declarar → pergunte ou use o default e registre a assumption.
- **Recomendar effort em vez de perguntar**: tarefa deep/ambígua respondida com "recomendo medium" → a escolha é do usuário; mostre as opções com custo relativo e pergunte.
- **Effort em tarefa simples**: perguntar effort em perfil economy/standard sem ambiguidade → resolva pelo default do perfil.

## Quando NÃO usar

- **Cron/background/subagente** — sem sessão interativa, não há quem responder a pergunta; modo vem do contrato do job.
- **Tarefa <5 min** — overhead da pergunta > tarefa; executar com default.
- **Modo já escolhido nesta sessão** — repetir a pergunta é ruído; reusar a escolha registrada.
- **Tarefa sem escolha de roteamento** — se só existe um modo válido, não perguntar.

Disambiguation: o preflight pergunta o modo ANTES de tarefa roteada — é curto, não é planejamento. Escolher qual skill usar (não qual modelo) é `ask-matt`; mapear bloco grande de trabalho é `wayfinder`. As duas são skills externas em `~/.agents/skills/`, não modos desta. Fatiar o bloco em ondas para outro modelo executar é `plan-handoff`.
