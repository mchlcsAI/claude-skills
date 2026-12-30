---
origin: native
type: skill
status: active
version: "1.0.0"
kind: skill-proc
resolver-status: exposed
name: corpus-retune
description: "Use when: reajustar skills ou agentes do vault para modelo novo ou corpus degradado. Mede antes de cortar: baseline, piso de ruído, meta registrada, auditoria adversarial. Sem harness A/B, para e diz o que falta. Endurecer um agente é `hill-climb`; métrica de código, `measured-optimize`."
disable-model-invocation: true
triggers:
  positive:
    - "/corpus-retune"
    - "retune do corpus para o modelo novo"
    - "reajustar as skills para a nova versão do modelo"
  negative:
    - "endurecer um agente contra fixture de eval (hill-climb)"
    - "otimizar métrica de código ou sistema (measured-optimize)"
    - "enxugar texto de skill sem medir (writing-for-agents)"
updated: 2026-12-22
effort: high
reads:
  - 04-SYSTEM/automation/skills/SKILL-BASE.md
  - 04-SYSTEM/automation/skills/
  - 06-GENERATED/observability/
  - 04-SYSTEM/scripts/run-skill-llm-evals.py
  - 04-SYSTEM/scripts/skill-ablation.py
  - 04-SYSTEM/scripts/skill-trigger-eval.py
  - 04-SYSTEM/scripts/run-skill-evals.py
  - 04-SYSTEM/scripts/run-agent-evals.py
  - 04-SYSTEM/scripts/effort_sweep.py
  - 04-SYSTEM/scripts/fixtures/skill-ablation-tasks.json
writes:
  - 06-GENERATED/reports/corpus-retune/
  - 04-SYSTEM/automation/skills/
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "rascunho forge haiku; aguarda shield; fixes shield aplicados por forge"
---

> Adaptado de `EveryInc/compound-engineering-plugin` → `skills/ce-retune` (commit ee46dde, 2026-11-15, MIT).

# Skill: corpus-retune

## Propósito

Reajustar um corpus para modelo novo é problema de medição antes de escrita.
Reescrever o que parece errado gera lista plausível de correções sem saber se
alguma importou. Esta skill mede o efeito antes de cortar e corta em passes que
a medição aprova ou reprova.

**Meta:** comportamento medido no modelo-alvo que passa a barra registrada antes
de qualquer mudança, com as classes de regressão removidas e cada remoção
atribuível.
**Não-meta:** reduzir palavras. Enxugar e melhorar desempenho são programas
separados que dividem o corpus. Aqui só o segundo conta. Reporte conclusão, nunca
contagem de palavras.

## Condições de Ativação

Ative quando as três valem:
- existe um corpo de skills ou agentes a reajustar (path informado, ou
  `04-SYSTEM/automation/skills/` por padrão);
- o gatilho é modelo novo ou sintoma de degradação em modelo já usado;
- o pedido quer medição do efeito, não só lista de achados.

## Quando NÃO usar

- Endurecer **um** agente contra fixture de eval → `hill-climb`.
- Otimizar métrica de sistema ou código → [measured-optimize](../measured-optimize/SKILL.md) (o ciclo medido vive lá; não improvise aqui).
- Enxugar texto sem medir → `writing-for-agents`.
- Só auditoria estática, sem harness → esta skill não roda. A Fase 0 diz o que
  falta. Auditoria isolada é outro pedido.

## Perfil de modelo

Orquestração e síntese: perfil orquestrador. Defensores da auditoria: perfil
capaz, nunca executor. Defensor fraco devolve "sem proveniência" para tudo e a
auditoria vira demolição. Modelo vem da policy model-routing; `effort:` do frontmatter é só sugestão.

## Protocolo de Execução

Referências, carregadas só nos passos que as citam: [reference-medicao](reference-medicao.md) (passos 1 a 4) e [reference-cortes](reference-cortes.md) (passos 5 a 8).

1. **Fase 0, gate de medição.** Verifique três capacidades: (a) arquivo de run com
   tool calls, marcador terminal, tokens e mensagem final; (b) seletor de build que
   aponta uma run para um checkout específico do corpus; (c) tarefa repetível que
   percorre o corpus de ponta a ponta. Leia `reference-medicao.md` §Infra.
   **Critério:** as três verificadas, com caminho e comando de cada uma no
   relatório. Se alguma falta, pare aqui: nomeie a lacuna e o que construir.
2. **Minerar o baseline.** Sem gastar run. Leia `reference-medicao.md` §Mineração.
   **Critério:** `baseline.md` com outcome por run, `broken` contado à parte e
   taxa `complete` calculada sem `broken`.
3. **Medir o piso de ruído.** Rode o harness contra duas cópias idênticas (mesmo
   commit, hash da árvore afirmado igual antes da primeira run). Leia
   `reference-medicao.md` §Piso. **Critério:** a diferença entre cópias idênticas
   está no `baseline.md`. Se elas diferem de forma significativa, pare e cace o
   instrumento antes de seguir.
4. **Registrar a meta antes de qualquer mudança.** Grave `meta.md` com os sete
   campos de `reference-medicao.md` §Meta. **Critério:** `meta.md` existe e tem
   timestamp anterior ao primeiro diff em skill alvo (confira com `git log`).
5. **Auditar adversarialmente.** Leia `reference-cortes.md` §Auditoria. Dois papéis
   em contextos independentes por unidade: proposta de cortes e defesa do texto.
   **Critério:** cada achado tem veredito do defensor (`cut`, `reduce` ou `keep`)
   e as fontes pesquisadas. Sem contextos independentes, pare e reporte bloqueio.
6. **Cortar em passes.** Um problema por passe. Leia `reference-cortes.md` §Passes
   antes de despachar. **Critério:** manifesto com cada path em exatamente uma
   linha; asserção de match exatamente-uma-vez passou antes de qualquer escrita. Antes de escrever: se o passe toca >50 arquivos ou arquivo listado em `04-SYSTEM/system/harness/authority-manifest.json`, pare e peça aprovação humana. Refresh de hash do manifest é proposto ao humano, nunca aplicado.
7. **Medir e deixar a falha escolher o próximo passe.** Rode o harness contra a meta
   registrada. Leia `reference-cortes.md` §Medir para interpretar a falha.
   **Critério:** cada passe tem resultado medido e commit próprio. Teto: máx N passes e US$ X, registrados em `meta.md` antes do primeiro corte; estourou → encerre como claim não sustentado. Loop 6-7 até o
   passo 8.
8. **Parar e reportar.** **Critério:** a meta registrada passou (N runs limpas
   pela regra do `meta.md`), ou um claim que não se sustenta foi descrito com a
   evidência. Liste o que ficou sem medição.

## Artefatos de Saída

Todos em `06-GENERATED/reports/corpus-retune/<data>/`:
- `meta.md`: meta registrada antes da primeira mudança.
- `baseline.md`: mineração, piso de ruído, `broken` à parte.
- `findings.json`: achados ruled, lista plana com `id`, `class`, `target`.
- `REPORT.md`: resultado, passes com medição, hipóteses mortas, não medido.
- Commits: um por passe, mensagem com classe e medição.

## Completion

- [ ] Fase 0 com três capacidades verificadas, ou parada com lacunas nomeadas.
- [ ] `broken` reportado como número próprio em todo rate.
- [ ] Piso de ruído medido com duas cópias de hash igual.
- [ ] `meta.md` gravado antes do primeiro corte.
- [ ] Cada achado com veredito de defensor e fontes pesquisadas.
- [ ] Cada passe: um problema, medido, commit próprio.
- [ ] Meta cumprida, ou claim que não se sustenta descrito.
- [ ] `REPORT.md` lista o que ficou sem medição.

## Failure modes

- **Auditoria estática chamada de retune** → a Fase 0 não foi cumprida. Volte à
  Fase 0 e pare com as lacunas nomeadas.
- **Meta escrita depois de ver resultado** → `meta.md` posterior ao primeiro diff.
  Reprove a meta e registre outra, com amostra nova.
- **Defensor sem busca** (`sources_searched` vazio ou só uma fonte) → `cut` não
  vale. Reenvie uma vez. Segunda vez vazia = unidade não auditada; declare.
- **Teste pinado quebra** → vira achado. Nunca afrouxe a asserção.
- **Piso de ruído maior que o efeito** → não interprete ganho. Relate sem efeito
  e com o n que faltaria.
- **Passe com dois problemas** → não atribuível. Separe em dois passes.

## Restrições

- Depois de afirmar o hash, as duas cópias do piso ficam congeladas. Mudança em uma
  delas entra na medição como ruído falso.
- Run de diagnóstico fica fora da sequência de confirmação.
- Parada de workflow cujo produto é perguntar é comportamento correto, não bug.
  Exclua da amostra e reporte a exclusão.
