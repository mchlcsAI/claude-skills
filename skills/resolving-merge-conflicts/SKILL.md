---
origin: native
type: skill
status: active
kind: skill-proc
resolver-status: exposed
name: resolving-merge-conflicts
description: "Use when resolving an in-progress git merge/rebase conflict. See state, find primary sources, preserve both intents, run checks, finish."
skill: resolving-merge-conflicts
version: 1.0
author: Nexus Agent System
source: mattpocock/skills (resolving-merge-conflicts)
trigger: ['/resolving-merge-conflicts', 'resolve conflict', 'git merge/rebase conflict']
effort: low
tags: [git, merge, rebase, conflict, resolution]
updated: 2026-12-22
reads: []
writes:
  - 06-GENERATED/tasks/lessons.md
triggers:
  positive:
    - "resolver conflito git em andamento"
    - "merge/rebase conflict"
    - "preservar ambas as intenções"
  negative:
    - "conflito já resolvido"
    - "branch sem conflito"

reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. Nenhuma mudança de texto. Um revisor só."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---
# Skill: Resolving Merge Conflicts

## Propósito

Resolver conflitos de merge/rebase em andamento, preservando a intenção de ambos os lados.

---

## Quando NÃO usar

- **Sem conflito em andamento** — a skill opera dentro de merge; não é revisão preventiva.
- **Conflito trivial de whitespace** — resolver direto; skill é para conflitos semânticos.
- **Rebase interativo sem conflito** (reordenar, squash, editar mensagem) — não há conflito a resolver. Conflito que surge no meio de um rebase é escopo desta skill.

Disambiguation: `resolving-merge-conflicts` resolve conflito em andamento; `code-review` previne conflitos por qualidade; `merge-reconciler` não existe — use `resolving-merge-conflicts` ou `code-review`.


## Condições de Ativação

Ative quando:
- Git merge/rebase em andamento com conflitos
- `/resolving-merge-conflicts` chamado
- User reporta "conflict" em merge/rebase

NÃO ative para: conflitos já resolvidos; cherry-pick sem conflito.

---

## Protocolo

### 1. See the current state
- `git status` — identificar arquivos conflitantes
- `git log --oneline -5` — entender onde está no merge/rebase
- Ler cada arquivo conflitante (markers << ==== >>>)

### 2. Find the primary sources
Para cada conflito:
- Ler commit messages dos dois lados
- Checar PRs e issues referenciadas
- Entender a intenção original de cada lado
- **Por que cada mudança foi feita** — não só o quê mudou

### 3. Resolve each hunk
- Preservar ambas as intenções onde possível
- Onde incompatível: escolher a que matcha o goal do merge
- Anotar trade-off da escolha
- Escreva só comportamento que um dos lados já tinha: o que nasce dentro do merge passa sem review próprio
- Leia os dois lados antes de escolher um; `git checkout --theirs/ours` às cegas apaga a intenção do outro
- Leve o merge até o fim: `--abort` joga fora as resoluções feitas e o conflito volta igual

### 4. Run automated checks
- Typecheck
- Test suite
- Format/lint
- Fix qualquer coisa que o merge quebrou

### 5. Finish the merge/rebase
- `git add` todos arquivos resolvidos
- `git commit` (merge) ou `git rebase --continue` (rebase)
- Se rebase: continuar até todos commits rebased

---

## Completion

- [ ] Todos arquivos conflitantes identificados e lidos
- [ ] Intenção de ambos os lados entendida (commit messages, PRs, issues)
- [ ] Cada hunk resolvido preservando intenções onde possível
- [ ] Trade-offs anotados para escolhas incompatíveis
- [ ] Typecheck + test suite + format passam
- [ ] Merge/rebase finalizado (commit ou --continue)

## Failure modes

- **Blind pick**: `git checkout --theirs/ours` sem ler o conflito → sempre resolver manualmente
- **Invent behavior**: criar novo código que nenhum lado tinha → só preservar intents, não inventar
- **Abort**: `git merge --abort` em vez de resolver → sempre resolve
- **Skip checks**: não rodar typecheck/test suite → merge pode quebrar código

---

## Self-Improvement

Após cada execução:
1. Se mesmo tipo de conflito recorre (≥2×) → registrar padrão em `06-GENERATED/tasks/lessons.md`
2. Lições append: `- YYYY-MM-DD: [merge-conflict] N arquivos, M hunks, abortado=N`

> Ver: [hill-climb](../hill-climb/SKILL.md) · autoresearch-loop

---

## Relacionado

- [spec-lifecycle](../spec-lifecycle/SKILL.md) — FASE 5 (implement) após merge
- [tdd](../tdd/SKILL.md) — TDD pode validar merge
- matt-pocock-skills-14-analysis — fonte original
