---
origin: native
type: skill
status: active
kind: skill-proc
resolver-status: exposed
name: verify
description: "Use when: antes de commitar ou concluir mudança em 04-SYSTEM/scripts, hooks, skills ou pipeline — roteiro único de verificação (compila, frontmatter, testes mapeados, gates, resultado.json com denominador). Não substitui tdd (escrita) nem test-audit (poda)."
skill: verify
version: 1.0
author: Nexus Agent System
source: native
trigger: ['/verify', '@verify']
effort: low
tags: [testing, verification, gates, done-criteria]
updated: 2026-12-22
reads:
  - 06-GENERATED/audits/
writes: []
triggers:
  positive:
    - "/verify"
    - "@verify"
    - "antes de commitar mudança em scripts"
    - "concluir alteração em hook ou settings"
    - "rodar os gates antes do commit"
    - "rodar os testes da skill que mudei"
  negative:
    - "escrever teste novo antes do código (tdd)"
    - "podar suíte existente (test-audit)"
    - "bug sem causa conhecida (diagnose)"
    - "revisar diff sem rodar nada (code-review)"
consumes: []
tools: []
references: []
verifier: ["Exigir saída colada de cada passo, contagem com denominador e skip_ambiente reportado como não-verde."]
human_gate: false
---

# verify — roteiro único de verificação

Roteiro para provar que a mudança funciona antes de commit ou de dizer "pronto".
Rode os passos na ordem. Cada um cola a saída real no relatório. Falhou = dizer
que falhou, com o erro exato.

Regras de execução:
- Não interativo: nenhum passo pede input. Não empurre nada (sem `git push`).
- Dados de teste só. Sem tela, sem browser, sem rede.
- Fresh clone não é exigido aqui; o estado de partida é a árvore de trabalho. Se
  o pedido exigir prova de clone limpo, diga isso como premissa [hyp].

## Passos

**Passo 1 — compilar os `.py` alterados (segundos).**
Por quê: erro de sintaxe derruba os testes com mensagem enganosa; compilar antes
separa "não compila" de "compila e falha".

```
python3 -m py_compile <arquivo1.py> <arquivo2.py>
```

Liste os arquivos com `git diff --name-only -- '*.py'`. Sem `.py` alterado, pule
e diga "sem .py alterado".

**Passo 2 — frontmatter de skill (segundos). Só se tocou `04-SYSTEM/automation/`.**
Por quê: skill sem frontmatter válido some do registro sem erro visível.

```
python3 04-SYSTEM/scripts/check-skill-frontmatter.py --strict --skip-untracked
```

`--skip-untracked` ignora rascunho de outra sessão. Exit 1 = violação; corrija
antes de seguir.

**Passo 3 — testes mapeados aos scripts mudados (minutos).**
Por quê: roda só o `test-<nome>.py` ligado ao que mudou, em vez da suíte inteira.
`pre-push-fast.py` lê linhas do formato do git pre-push no stdin e não empurra
nada. A base é o `origin/main`. Este comando não faz push. Usa `.venv/bin/python`
porque o python do Homebrew é PEP 668 (sem pip global) e as deps de dev ficam
isoladas no `.venv` do vault:

```
echo "refs/heads/main $(git rev-parse HEAD) refs/heads/main $(git rev-parse origin/main)" | .venv/bin/python 04-SYSTEM/scripts/pre-push-fast.py
```

A linha de resumo sai sempre. Leia as três contagens: rodado, sem teste, pulado
por marcação. Se "sem teste" for maior que zero, diga qual script não tem teste.

**Passo 4 — gates (rápido, depois lento).**
Por quê: o `pre-push-fast` cobre só o que mudou; o gate prova o sistema inteiro.

Usa `.venv/bin/python` pelo mesmo motivo do passo 3 (PEP 668; deps de dev isoladas).

```
.venv/bin/python 04-SYSTEM/scripts/run-gates.py
```

Para integração (tier lento), rode também:

```
.venv/bin/python 04-SYSTEM/scripts/run-gates.py --slow
```

O `--slow` pode passar do timeout da ferramenta. Nesse caso rode com
`run_in_background` e espere a notificação. Não faça polling do arquivo de saída.

**Passo 5 — ler o resultado (sempre).**
Por quê: o exit code diz se o runner terminou, não quantos gates provaram algo.
Abra o `resultado.json` mais recente:

```
ls -t 06-GENERATED/audits/*--audit--harness--run-gates/resultado.json | head -1
```

Leia o campo `resumo`: `total`, `verdes`, `vermelhos`, `skip_ambiente`,
`quarentena`, `sem_fix`, `abortado`, `nao_medidos`, `slow_nao_rodados`. Confira que o
arquivo é do seu run, porque outra sessão pode ter gravado depois: `hora_utc` cai entre o início e o
fim dele, `commit` é o começo do hash do HEAD, e verdes e vermelhos batem com a linha `gates:` que o seu
run imprimiu. Se não bater, o seu foi renomeado para `resultado-<hora>.json` na mesma pasta.
Reporte no formato:

`verdes X/total · vermelhos Y · skip_ambiente Z · quarentena W · nao_medidos N · slow_nao_rodados S`

## Regra de veredito

- `skip_ambiente` NÃO é verde. Um gate que não rodou por falta de dependência
  (ex.: daemon Docker) não prova nada. Reporte o número e o motivo.
- Vermelho em gate tocado = não concluir.
- `abortado` preenchido ou `nao_medidos` maior que zero = run incompleto; não concluir.
- Denominador sempre junto. "Tudo verde" sem total é falso-verde.
- Gate novo só conta se detectou um negativo plantado (contrato 4 de `CLAUDE.md`).

## Quando NÃO usar

- Escrever o teste antes do código: use `tdd`.
- Podar suíte: use `test-audit`.
- Causa desconhecida: use `diagnose`.
- Só revisar diff sem executar nada: use `code-review`.

## Completion

- [ ] Passos 1 a 5 executados, ou o motivo de cada pulo escrito.
- [ ] Saída real colada, não resumida de memória.
- [ ] Denominador e `skip_ambiente` reportados.
- [ ] Nenhum `git add`, commit ou push feito por esta skill.
