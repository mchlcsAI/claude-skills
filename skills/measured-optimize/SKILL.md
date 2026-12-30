---
origin: native
type: skill
status: active
version: "1.0.0"
kind: skill-proc
resolver-status: exposed
name: measured-optimize
description: "Use when: otimizar sistema que já funciona com métrica medível e vencedor desconhecido — spec e baseline com piso de ruído, aprovação humana, variantes keep/revert em worktree. Falha é `diagnose`; mudança conhecida é skill de camada; limpeza por rubrica é `code-optimize`."
triggers:
  positive:
    - "/measured-optimize"
    - "otimiza essa métrica medindo cada mudança"
    - "onde está o custo desse workload antes de mudar código"
    - "testa variantes e mantém só as que melhoram"
    - "quanto ganho é real acima do ruído"
  negative:
    - "diagnosticar falha ou bug (diagnose)"
    - "mudança já decidida, só implementar (skill de camada)"
    - "limpeza estática de código por rubrica (code-optimize)"
    - "endurecer agente contra fixture (hill-climb)"
updated: 2026-12-22
effort: high
reads:
  - 04-SYSTEM/automation/skills/SKILL-BASE.md
writes:
  - 06-GENERATED/reports/optimize/
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "shield opus 2 rodadas (REPROVA→APROVA-COM-FIXES); fixes aplicados por forge"
---

> Adaptado de `EveryInc/compound-engineering-plugin` → `skills/ce-optimize` (commit ee46dde, 2026-11-15, MIT).

## Propósito

Mover uma métrica medível sem saber de antemão qual mudança a move. O ciclo
é: escrever a spec, medir o baseline, gravar tudo em disco, testar uma
variante por vez e manter só o que sobe acima do ruído. Sem spec e sem
piso de ruído, qualquer "ganho" pode ser sorte da medição.

## Condições de Ativação

Ative quando **todas** estas forem verdadeiras:

- O sistema já funciona. Não há falha a diagnosticar.
- Existe um comando que mede a métrica e devolve número.
- A mudança vencedora não é conhecida. Se já é, implemente direto.

## Quando NÃO usar

- Falha, bug ou comportamento errado: use `diagnose`.
- Mudança já escolhida: implemente com a skill de camada (`backend-implementation`,
  `frontend-implementation`, `data-ai-implementation`, `infra-implementation`).
- Limpeza estática de código por rubrica 5E: use `code-optimize`.
- Endurecer agente contra casos de avaliação: use `hill-climb`.
- Reajustar conjunto de skills a modelo novo → [corpus-retune](../corpus-retune/SKILL.md); comparar
  abordagens sem medir → [bakeoff](../bakeoff/SKILL.md).

## Perfil de modelo

Perfil **bounded**. A tarefa é aberta: a spec, a escolha da próxima variante e
a decisão de keep/revert pedem julgamento. Execução mecânica de cada variante
pode ir a executor de escopo fechado, mas a decisão fica com o perfil bounded.
Modelo vem da policy model-routing; `effort:` do frontmatter é só sugestão.

## Protocolo de Execução

**Passo 1 — Escrever a spec.** Crie `06-GENERATED/reports/optimize/<spec-name>/spec.yaml`
(a pasta nasce aqui, no uso). Campos obrigatórios:
- `target`: arquivos `mutable` e `immutable`. A medição nunca muda.
- `metric`: nome, unidade, direção (`min` ou `max`).
- `measure`: comando exato, timeout e diretório de execução (relativo à raiz da worktree).
- `correctness`: comando que prova que o sistema ainda funciona. Sem ele, o keep não vale.
- `stop`: valor-alvo, teto de variantes, teto de horas, teto de gasto, nº de variantes seguidas sem keep (platô).
- `noise_floor_runs`: default 3.

Crie também `experiment-log.yaml` vazio na mesma pasta.
Concluído quando: o `spec.yaml` existe, tem todos os campos e foi relido do disco; o `experiment-log.yaml` vazio também foi relido.
Campo faltando → pare e pergunte ao Nexus.

**Passo 2 — Checar árvore, criar worktree e medir o baseline.** Rode `git status` sobre os
arquivos `mutable` e `immutable`. Se houver alteração não commitada, pare e
devolva ao Nexus. Logo após o `git status` limpo, crie a worktree uma vez por spec:
`git worktree add .claude/worktrees/optimize-<spec-name> -b optimize/<spec-name>`; se já existe, reuse. Nunca troque o HEAD do checkout do vault. Não toque `main`.
Depois rode o comando de medição `noise_floor_runs` vezes no estado atual, **dentro da worktree**. Motivo: a worktree não tem arquivos ignorados nem não rastreados, então medir o baseline no checkout principal compararia ambientes, não variantes.
Concluído quando: o log tem o baseline com mediana, mínimo, máximo e o
**piso de ruído** (diferença entre o maior e o menor valor).

**Passo 3 — Gate de aprovação humana.** Apresente a spec, o baseline, o piso,
os tetos e o custo estimado. Diga o que é teto e o que é previsão. Pare e
devolva ao Nexus com o pedido de aprovação.
Concluído quando: a aprovação é mensagem humana atual, citada literalmente no log junto com o SHA-256 do `spec.yaml` e os tetos vigentes. Agente ou Nexus não aprova. Só a sessão que recebeu a mensagem humana diretamente grava a citação; citação repassada por subagente não conta. Sem registro, ou com hash diferente, não passe do passo 3.

**Passo 4 — Escolher a próxima ação.** Pergunte: qual é o passo mais barato
que mudaria o que eu vou implementar?
- Se o custo total não diz qual parte atacar, meça atribuição antes:
  tempo por etapa, contagem de chamadas, custo por consulta. A atribuição
  decide *o que tentar*; o baseline total continua sendo a régua de ganho.
- Se o alvo é um espaço de variantes com nota (rubrica), não exija profile.
  Tente variantes pontuadas e mantenha as vencedoras.
Concluído quando: cada hipótese do backlog tem descrição, custo estimado
(ou "desconhecido" + medição mais barata que resolveria) e dependências.
Dependência nova entra numa lista única para aprovação humana.

**Passo 5 — Uma variante por vez.** Por padrão, serial: uma variante, uma
medição, uma decisão. Antes de cada variante, recalcule o SHA-256 do `spec.yaml`; diferente do aprovado no passo 3 → pare e devolva ao Nexus. Para cada variante, dentro da worktree:
1. Implemente só a variante, dentro de `mutable`.
2. Rode `correctness`. Falhou → revert.
3. Rode `measure` `noise_floor_runs` vezes.
4. Grave a entrada no log **antes** de decidir.
Concluído quando: a entrada tem valores brutos, mediana, delta contra o
baseline e o resultado do `correctness`.

**Passo 6 — Decidir por variante.**
- **Keep:** a mediana melhora **acima do piso de ruído** e `correctness` passa.
  Dentro da worktree: rode `git diff --cached --quiet`; se falhar (já há algo staged), pare e devolva ao Nexus. Sequência: `git add -- <mutáveis>`; confira que `git diff --cached --name-only` lista só arquivos de `mutable`; `git commit -- <mutáveis>`. A mensagem cita a métrica antes e depois.
- **Revert:** qualquer outro caso. Se já commitou, use `git revert`, para o
  histórico mostrar a rejeição. Se não commitou, descarte a alteração.
Concluído quando: a decisão está no log e a branch reflete a decisão.

**Passo 7 — Checar parada.** Pare ao primeiro critério que bater:
alvo atingido; teto de variantes; teto de horas; teto de gasto; platô
(variantes seguidas sem keep); nenhuma hipótese executável; interrupção.
Se a próxima ação gasta sem teto, pergunte antes.
Concluído quando: o motivo da parada está no log. Se parou por gate (árvore suja,
aprovação ausente, correctness), diga qual.

**Passo 8 — Fechar.** Meça o estado final, dentro da worktree, contra o baseline **original**
com o mesmo comando e o mesmo número de repetições. Escreva
`06-GENERATED/reports/optimize/<spec-name>/report.md` com: baseline →
final, unidade, variação absoluta e percentual, piso de ruído, número de
variantes (keep, revert, erro), motivo da parada, caminho do log, caminho da
worktree e a branch `optimize/<spec-name>`. Worktree e branch só saem com pedido humano.
Concluído quando: o report foi relido do disco e cita o log.

## Artefatos de Saída

- `06-GENERATED/reports/optimize/<spec-name>/spec.yaml`: spec aprovada.
- `06-GENERATED/reports/optimize/<spec-name>/experiment-log.yaml`: uma
  entrada por medição, com baseline, variantes e decisões.
- `06-GENERATED/reports/optimize/<spec-name>/report.md`: fechamento.
- Branch `optimize/<spec-name>` com commits de keep. Revert aparece como commit de revert.

## Completion

- [ ] Spec gravada e relida do disco, com todos os campos.
- [ ] Piso de ruído medido com `noise_floor_runs` repetições.
- [ ] Aprovação humana gravada com SHA-256 do spec antes de qualquer variante.
- [ ] Toda variante tem entrada no log escrita antes da decisão.
- [ ] Todo keep passou `correctness` e superou o piso.
- [ ] Estado final medido contra o baseline original.
- [ ] Motivo da parada registrado; bloqueio dito, se houver.
- [ ] Nenhum push, nenhum PR, nenhum merge feito.

## Failure modes

- **Ganho menor que o piso tratado como ganho.** Defesa: keep exige mediana
  acima do piso; abaixo disso é revert, mesmo com número bonito.
- **Mesmo commit, valores diferentes a cada rodada.** O piso é alto demais para
  otimizar. Defesa: pare, conserte o harness (fixar seed, isolar carga) e
  refaça o baseline antes de qualquer variante.
- **Métrica melhora e correção quebra.** Defesa: `correctness` roda antes de
  qualquer keep; falhou, revert.
- **Resumo escrito antes da entrada no log.** Defesa: releia o log do disco
  antes de reportar; se a entrada não está lá, a medição não aconteceu.
- **Alteração fora de `mutable`.** Defesa: revert e reporte o arquivo tocado.

## Restrições

- Comando de medição, métrica e baseline ficam fixos do início ao fim do run.
  Mudar o alvo depois de ver os números é trocar a régua.
- Dependência nova só entra com aprovação humana registrada no log para aquela dependência.
- Push, PR e merge só com pedido explícito, porque saem da worktree.
- Para conhecer um script do vault, leia o cabeçalho. Não use `--help`: alguns executam em vez de imprimir ajuda.
- O alvo é a métrica da spec. Número de cobertura não serve de meta.
- Scripts de medição do vault servem de exemplo de forma: `04-SYSTEM/scripts/effort_sweep.py`
  (plano seco sem `--execute`) e `04-SYSTEM/scripts/skill-ablation.py`
  (`--dry-run` antes de `--run`, que gasta). Leia o cabeçalho antes de rodar.
