---
type: reference
kind: reference
name: reference-medicao
version: "1.0.0"
created: 2026-11-15
updated: 2026-11-15
description: "Referência da skill corpus-retune: mapa de infra do vault, mineração de baseline, piso de ruído e registro da meta. Lida só nos passos 2 a 4 e na Fase 0."
parent: "[corpus-retune](SKILL.md)"
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "rascunho forge haiku; aguarda shield; fixes shield aplicados por forge"
---

# Medição: infra, mineração, piso e meta

Lido pela SKILL.md em: Fase 0 (§Infra), passo 2 (§Mineração), passo 3 (§Piso),
passo 4 (§Meta). Técnica adaptada do upstream `ce-retune`; mapa de infra verificado
com `ls` e leitura de cabeçalho em 2026-11-15.

## Infra

| Ferramenta | Mede | Serve à Fase 0? |
|---|---|---|
| `04-SYSTEM/scripts/run-skill-llm-evals.py` | skill × eval × modelo; `claude -p` com o SKILL.md; juiz haiku@low; grava `results.json` e `summary.md` | Parcial. `SKILLS_ROOT` fixo no vault (linha 26); `--cwd` é o diretório do `claude`, não o corpus. Seletor implícito: `VAULT` vem de `__file__` (run-skill-llm-evals.py l.25); rode a cópia do script dentro de um `git worktree` de cada build. Provado em 2026-11-15: marcador plantado em `dev/tdd` só na worktree apareceu em 2/3 respostas da run da worktree e em 0/3 da run do checkout principal (haiku@low, US$ 0.012). Sem vazamento de references: o runner chama `claude -p --tools ""` em cwd temporário, então o modelo só vê o corpo do SKILL.md |
| `04-SYSTEM/scripts/skill-ablation.py` | skill com vs sem o corpo; `fixtures/skill-ablation-tasks.json`; checks regex | Parcial. Mede efeito da presença da skill, não duas builds |
| `04-SYSTEM/scripts/skill-trigger-eval.py` | a `description` dispara a skill certa | Não. Mede roteamento |
| `04-SYSTEM/scripts/run-skill-evals.py` | contrato estático das skills expostas | Não. Estático |
| `04-SYSTEM/scripts/run-agent-evals.py` | fixtures determinísticas dos agentes | Não. Estático |
| `04-SYSTEM/scripts/effort_sweep.py` | qualidade × custo por célula modelo × effort | Não para build. Serve à escolha de modelo ou effort |
| `06-GENERATED/observability/` | `tool-events.jsonl`, `session-economy.jsonl`, `routing-telemetry.jsonl`, `agent-events/` | Candidato a archive. Schema de trace por run não verificado |

**Lacunas que reprovam a Fase 0:**
1. Seletor de build: provado por worktree em 2026-11-15 (linha da tabela acima).
   Rode a cópia do script de cada worktree. Limite: o runner só cobre as skills
   com `evals/evals.json`; skill sem evals fica fora da medição.
2. Trace por run com marcador terminal: não confirmado. Leia uma run de ponta a
   ponta antes de escrever extrator.
3. Tarefa repetível de ponta a ponta: `skill-ablation-tasks.json` cobre checks de
   uma etapa. Falta sonda que percorra o corpus inteiro.

## Mineração (passo 2, custo de modelo zero)

- **Mapa de marcadores primeiro**, derivado do espinho do corpus, não dos logs. Cada
  fase precisa de marcador observável (tool call ou arquivo que existe). Frase no
  texto não conta. Fase sem marcador: liste como não medida.
- **Uma linha por run:** `run_id`, `model`, `settings`, `session_id`, `phase_trace`,
  `marker_present`, `output_tokens`, `wall_clock_min`, `helper_dispatches`,
  `final_message` (verbatim).
- **Dois booleanos separados.** `task_done` = entregável existe em disco.
  `process_followed` = todas as fases do mapa, na ordem. Nenhum implica o outro.
- **Taxonomia, primeira que casar:** `broken` (transcript vazio, erro, tokens
  implausíveis) → `complete` → `done-but-thin` → `done-no-workflow` (fez inline,
  pulou o corpus) → `bail-with-handoff` → `ran-but-no-marker` → `bail-early`.
- **`broken` é número próprio.** Excluí-lo sem reportar pode criar efeito inexistente.
- **Tokens por minuto** (`output_tokens / wall_clock_min`): procure bimodalidade
  antes de qualquer outra métrica. Ache os clusters do seu corpus; não importe limiar.
- **Estratifique** outcome × modelo × settings × fase terminal. Célula pequena
  recebe rótulo, não ranking.
- **Confundidores a descartar:** timeout (falhas mais longas que sucessos apontam
  para ele; mais curtas, para comportamento); `helper_dispatches` (colisor: mede até
  onde a run chegou); dose-resposta que some sem `broken`; braços com tarefas diferentes.

## Piso de ruído (passo 3)

- **Duas cópias idênticas**, mesmo commit, rótulos por path (`build-a`, `build-b`).
  Afirme o hash da árvore (`find <dir> -type f | sort` mais checksum) igual antes
  da primeira run.
- **Prove o seletor antes de contar.** Run apontada para `build-a` deve nomear
  `build-a` no artefato. Harness que cai em silêncio na cópia instalada inutiliza tudo.
- **12 runs ou mais**, intercaladas A, B, A, B, invertendo quem começa a cada par.
  Abaixo de cerca de 10, o próprio piso é ruído. Lote por braço mistura carga de API
  com efeito de build, e isso não se corrige depois.
- **Estatística com n pequeno:** Wilson por braço; diferença de risco com intervalo
  (intervalo que cruza zero é o achado); Fisher exato; razão de spread de tokens
  (máx / mín). Sem biblioteca exata, não troque por aproximação normal: declare
  descritivo.
- **Não significativo?** Imprima na mesma linha o n por braço para 80% de poder:
  `n = 7,849 × (p1(1−p1) + p2(1−p2)) / (p2−p1)²`; infle em um terço e use o maior.
- **Empate com os dois builds passando** = sem regressão detectada. Não é melhoria.

## Meta (passo 4)

Grave `06-GENERATED/reports/corpus-retune/<data>/meta.md` antes do primeiro diff.
Sete campos, todos obrigatórios:

1. **Métrica**, na forma exata que o sumarizador calcula.
2. **Efeito mínimo** a detectar, e por que esse tamanho.
3. **Desenho:** dois braços com n por braço, ou sequência de N runs limpas. Diga se
   o resultado é confirmação descritiva ou claim estatístico.
4. **Para claim estatístico:** baseline com incerteza, independência, controle de
   erro (seleção de candidato, tentativas repetidas).
5. **Regra de parada:** o que conta como run quebrada, e que não consome a sequência.
6. **Fases que a sonda percorre** e **fases que não percorre**.
7. **Orçamento (passes, US$)**: teto de passes e de custo. Estourou → encerra como claim não sustentado.

Se o n acessível não detecta o efeito, troque o desenho ou a métrica (spread de
tokens costuma mover antes da taxa de conclusão). Não troque a interpretação.
Sequência de N limpas sob nula de `p` fixo (`p` = baseline medido, não copiado) dá
`p^N`; com várias tentativas, registre a contagem no `meta.md`.
