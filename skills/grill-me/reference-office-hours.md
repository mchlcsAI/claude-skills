---
name: reference-office-hours
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/foundational/grill-me/SKILL.md
mode: "OFFICE-HOURS"
origin: native
source: gstack /office-hours (Garry Tan, YC)
created: 2026-12-06
updated: 2026-12-06
version: "1.0.0"
description: "Ponteiro do MODO OFFICE-HOURS de grill-me: interrogar uma IDEIA antes de investir (vale a pena fazer?) com 6 forcing-questions e fecho go/pivot/drop. Não é skill invocável."
reviewed: 2026-12-06
reviewed-by: "forge (absorção da skill office-hours, aprovada pelo humano 2026-12-06)"
reviewed-scope: "corpo migrado de skills/reasoning/office-hours/SKILL.md v1.1.0 sem mudança de regra; aguarda shield"
---

# Grill-me — MODO OFFICE-HOURS

Aplica quando: nova ideia de produto/projeto/empreendimento, antes de planejar. Trigger: `/office-hours`, "vale a pena fazer?", interrogar ideia antes de investir.
Inspiração: gstack /office-hours (Garry Tan, YC).

## Quando NÃO usar

- **Pergunta de fato** — é para debate/julgamento; fato vai para busca dirigida.
- **Decisão com deadline imediato** — assume disponibilidade para conversar; se urgente, decidir com o que há.
- **Questão já resolvida na sessão** — reabrir decisão fechada é ruído; respeitar o veredito anterior.
- **Ideia sem autor disposto a iterar** — sem interlocutor, as 6 perguntas não têm resposta; adiar.
- Produto já validado no mercado e decisão de implementação já tomada ficam fora.

Disambiguation: este modo interroga a ideia antes de construir (assume interlocutor, sai com go/pivot/drop); a entrevista normal de `grill-me` afia um plano; `council` delibera com 5 perspectivas; `pre-mortem` assume o compromisso e busca como vai falhar (prospective hindsight).

## 6 forcing-questions

1. Qual o problema real, e de quem? (1 frase, sem jargão)
2. Por que agora? O que mudou?
3. Qual a menor coisa que prova/refuta isto em 1 semana?
4. Quem já tenta resolver, e por que falham/bastam?
5. Se desse 10×, como seria? Se falhasse, por quê (pré-mortem)?
6. Próximo passo concreto, mensurável, esta semana?

Saída: respostas curtas + 1 decisão (go / pivot / drop). Liga a empreendedorismo.
Saída também traz **Não vamos fazer** (Not Doing): o que ficou explicitamente de fora e por quê. Escopo cortado não volta calado.
Sem sycophancy — desafiar a premissa (cf council/debate/grill-me).

## Completion

- [ ] As 6 forcing-questions respondidas de forma curta; sem dado, a resposta diz "sem dado" e o que falta.
- [ ] Ao menos uma premissa foi desafiada (sem sycophancy).
- [ ] Saída fecha com 1 decisão: go / pivot / drop.
- [ ] Lista "Não vamos fazer" presente: cada item cortado com o motivo.

## Failure modes

- **Sycophancy**: aceitar a premissa da ideia sem desafiar → questione cada forcing-question.
- **Sair sem decisão**: respostas sem go / pivot / drop no fim → feche com uma decisão.
- **Reabrir decisão fechada**: reinterrogar ideia já resolvida na sessão → respeite o veredito anterior.
- **Confundir com a entrevista de plano**: entrevistar um plano em vez de uma ideia → plano segue o protocolo normal de `grill-me`.
