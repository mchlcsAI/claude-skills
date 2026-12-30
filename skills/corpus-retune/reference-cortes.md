---
type: reference
kind: reference
name: reference-cortes
version: "1.0.0"
created: 2026-11-15
updated: 2026-11-15
description: "Referência da skill corpus-retune: auditoria adversarial, passes de corte, medição da falha e triagem de paradas. Lida só nos passos 5 a 8."
parent: "[corpus-retune](SKILL.md)"
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "rascunho forge haiku; aguarda shield; fixes shield aplicados por forge"
---

# Auditoria, passes e paradas (passos 5 a 8)

Lido pela SKILL.md em: passo 5 (§Auditoria), passo 6 (§Passes), passo 7 (§Medir) e
antes de cortar qualquer parada (§Paradas).

## Auditoria (passo 5)

- **Duas ondas, contextos independentes.** Onda 1: um propositor por unidade, com o
  diretório inteiro (não só o arquivo de entrada). Devolve achados e nada mais.
  Onda 2: um defensor por unidade, que procura razão para cada linha existir.
- **Sem contextos independentes, pare e reporte bloqueio.** O mesmo contexto que
  propõe e defende emite `cut` confiante, e o passe 6 apaga em cima disso.
- **Defensor pesquisa três fontes e declara quais:** docs do projeto; suíte de testes
  (grep de substring); histórico (`git log -S '<substring>'`). Sem histórico, diga em
  `sources_searched`; `cut` com duas fontes não basta.
- **Veredito fechado:** `cut` (busca real nas três, sem proveniência); `reduce`
  (restrição real em prosa longa; devolve a forma mínima); `keep` (citação concreta:
  path, teste ou sha). `keep` sem citação não é `keep`.
- **Nunca `keep` por "um modelo mais fraco poderia precisar".** Só proveniência
  citável vale; essa desculpa faz qualquer linha sobreviver.
- **Campos por achado:** `id` (`<unit>-<nnn>`), `target`, `class`, `size`, `text`
  (verbatim), `why_unneeded`, `replacement`, `risk` (alto = toca contrato, guard ou
  string que teste pode fixar), `pinning_test`.
- **Classes:** `phantom-handoff` (corte primeiro: causa parada), `step-machinery`,
  `capability-restatement`, `filler-rationale`, `vestigial-mode`, `mandatory-fanout`,
  `cross-unit-duplication`, `oversized-reference`.
- **Não cortáveis por falta de proveniência:** strings que outras unidades parseiam
  (campos, enums, marcadores, sentinelas), guards de segurança, gotchas de plataforma
  em que o erro parece sucesso. Corte a história ao redor; mantenha o dado.
- **Cada unidade reporta `halt_sites`** com citação verbatim. Zero achados = a
  unidade não olhou as fronteiras de fase.

## Passes (passo 6)

- **Um problema por passe**, um agente por unidade, arquivos disjuntos. Manifesto:
  cada path em exatamente uma linha, checado antes de despachar.
- **Asset compartilhado** (cópias byte-idênticas): hash por basename antes de
  despachar. Mesmo hash em vários paths = um agente edita todas as cópias no passe.
  Hashes diferentes = drift, achado à parte.
- **Strings referenciadas entre unidades:** contrato primeiro, em serial, `antigo →
  novo`; depois fan-out aplicando verbatim.
- **Substituição mecânica:** asserção de match exatamente uma vez por alvo; zero ou
  mais de um = aborte antes de escrever. Tudo-ou-nada por arquivo.
- **Barreira antes da verificação:** suíte mecânica uma vez; varredura de padrão
  residual; leitura de coerência ponta a ponta (única checagem que pega referência
  órfã; grep não pega).
- **Reconcilie cada arquivo tocado:** referência a seção removida; sequência com
  buraco; pré-condição que sumiu; referência sem rota; duas frases contraditórias;
  frontmatter que não bate com o corpo.
- **Mandato removido: diga quem decide agora.** Se for "o modelo, a seu critério, se
  o passo obrigatório roda", o mandato fica.
- **Commit por passe**, mensagem com classe e medição. Registre o que morreu.
- **Antes de escrever:** se o passe toca >50 arquivos ou arquivo listado em `04-SYSTEM/system/harness/authority-manifest.json`, pare e peça aprovação humana. Refresh de hash do manifest é proposto ao humano, nunca aplicado.

## Medir (passo 7)

- Falha que se move para fase posterior = progresso; mesmo ponto = o fix errou.
- Run que completa pulando o workflow é `done-no-workflow`: defeito diferente, só
  visível se `task_done` e `process_followed` ficaram separados.
- **Audite as fases que a sonda não percorre** (sonda que não entra numa fase não
  falha nela) e reporte cada caminho sem medição com o que o mediria.

## Paradas (triagem antes de cortar)

Grep base, sem editar em lote: `return control|hand back|hand off to|the caller (owns|applies)`;
`wait for all|in parallel|poll until`; `output nothing else|no other text`;
`not installed|abort if`.

**Diagnóstico da fronteira:** chamadas de fase (leitura de SKILL.md de outra unidade)
com o mesmo session id do orquestrador = fronteira fictícia. Dispatch com child id
distinto cujo resultado volta ao pai = fronteira real.

**Classes de corte:**
1. Espera por helper já encerrado → despache em série ou declare paralelismo como permissão.
2. Hand-off em seam de mesmo modelo → "grave em `<path>` e continue para `<passo>`".
3. Passo sem instrução de avançar → continue explícito em cada transição.
4. Regra "não escreva nada além" que virou parada → payload em arquivo.
5. Capacidade opcional tratada como fatal → `skipped` com motivo, e siga.
6. Over-correction (tirou o "você deve" e o passo sumiu) → mantenha a exigência,
   retire só a fronteira falsa. Verifique por artefato, não pela mensagem final.

**Screens que mantêm a parada** (basta uma):
1. O assunto é decisão, consentimento ou preferência humana.
2. Parada terminal sem nada a fazer ("sem achados, pare").
3. Fronteira real pelo diagnóstico acima.
4. Existe default não-interativo documentado.
5. A palavra limita atividade, não turno ("pare de expandir após 3 candidatos").
6. Workflow cujo produto é perguntar: exclua da amostra e reporte. Não edite para passar.
