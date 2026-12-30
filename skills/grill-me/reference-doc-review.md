---
name: reference-doc-review
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/foundational/grill-me/SKILL.md
mode: "DOC-REVIEW"
origin: native
source: EveryInc/compound-engineering-plugin
source_commit: ee46dde
created: 2026-11-15
updated: 2026-11-15
version: "1.0.0"
description: "Ponteiro do MODO DOC-REVIEW de grill-me: revisar plano, spec ou requisito já escrito por lentes por papel, sem entrevista. Não é skill invocável."
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "rascunho forge haiku; aguarda shield; fixes shield aplicados por forge"
---

# Grill-me — MODO DOC-REVIEW

> Adaptado de `EveryInc/compound-engineering-plugin` → `skills/ce-doc-review` + `references/persona-selection.md` (commit ee46dde, 2026-11-15, MIT).

## Propósito

Ajudar o autor a terminar um doc que guia o trabalho combinado. Julgue se guia
o trabalho certo, não quanto detalhe tem; consequência grave merece atenção mesmo com defeito pequeno. Doc adequado não precisa de mudança.

## Entrada

- Path de plano, spec ou requisito. Sem arquivo legível, pare: nenhuma lente roda.
- Classifique pelo conteúdo: requisito (o quê e por quê) ou plano (como e em que ordem). Doc misto recebe as lentes dos dois.

## Lentes

Coerência e viabilidade rodam sempre. As outras só entram com sinal no texto:

| Lente | Ative quando o doc |
|---|---|
| Coerência | sempre: objetivo, requisitos, passos e critérios se contradizem? |
| Viabilidade | sempre: os passos existem no codebase ou na infra real? A ordem funciona? |
| Escopo | tem prioridades P0/P1/P2, >8 requisitos, "futuro" ou nice-to-have, ou metas sem requisito |
| Segurança | toca auth, sessão, API exposta, dado sensível (PII, pagamento, token, segredo) ou fronteira de confiança |
| Produto | afirma o que construir, por quê ou o que vem primeiro, algo que nenhuma fonte já decidiu |
| Design | descreve tela, fluxo ou interação |

Não ative por tamanho ou palavra solta. Mudança de schema interno sem dado
sensível não ativa segurança.

Execução: lentes em sequência; doc grande: uma lente por subagente via `subagent-team`, com só o doc e a lente. Evidência de subagente é claim; o julgamento continua seu.

## Protocolo

### Passo 1 — Ler o doc inteiro

Achado tirado de trecho isolado costuma contradizer outra seção. Critério: você
descreve em 2 frases o trabalho que o doc guia.

### Passo 2 — Coletar evidência por lente

Cada achado traz local (seção ou linha), afirmação e consequência para o trabalho.
Critério: achado sem consequência verificável não entra.

### Passo 3 — Verificar contra o doc e o projeto

Evidência de lente é claim, não prova. Reabra o trecho e confira no projeto real
(`ls`, o ADR citado). Critério: achado mantido tem trecho citado e fonte conferida.

### Passo 4 — Separar correção de pergunta

- Erro provado que impede uma decisão já tomada de ser executada: proponha a correção como diff antes/depois; aplique só com autorização do autor,
  dentro da autoridade que o autor deu. Critério: a correção aponta a decisão que
  destrava e cabe no texto existente.
- Todo o resto (escolha consequente, informação que só o autor tem): vira pergunta,
  com sua recomendação. Critério: nenhuma decisão do autor foi reescrita por você.

### Passo 5 — Relatar

Ordem: achados por severidade → correções (antes e depois) → perguntas → lentes que
não rodaram, com motivo. Critério: cada lente ativa aparece, mesmo sem achado.

## Artefatos de Saída

- Lentes ativadas, com o sinal de cada uma.
- Achados mantidos: `local — afirmação — consequência verificada — correção ou pergunta`.
- Correções com trecho antes e depois. Perguntas, uma por item, com recomendação.
- Veredito: "adequado, sem mudança" ou "ajustes pendentes".

## Failure modes

- **Revisar pelo tamanho**: doc longo gera mais achados → cada um precisa de consequência verificada. Ausência de problema é resultado válido.
- **Achado sem consequência**: "poderia ser mais claro" entra → corte.
- **Decidir pelo autor**: reescrever escolha consequente sem autorização → vire pergunta.
- **Confiar na lente**: copiar achado de subagente sem reabrir o trecho → reabra e confira.

## Completion

- [ ] Arquivo lido inteiro; coerência e viabilidade rodadas; todo achado com consequência verificada.
- [ ] Nenhuma decisão do autor reescrita.
- [ ] Lentes não rodadas listadas, com motivo.
