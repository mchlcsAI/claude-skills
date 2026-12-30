---
name: harness-audit-code-concorrencia
kind: reference
type: skill
status: active
origin: native
parent: "[harness-audit-code](../SKILL.md)"
updated: 2026-12-24
---

# Modo `concorrencia` — isolamento de workspace e segurança paralela

Carregado pelo passo 3 do SKILL.md, só quando o modo `concorrencia` foi escolhido.
Foco: chamadas paralelas de ferramentas, subagentes, workflows dinâmicos e times
de agentes.

Reprodução de colisão só em repositório temporário, criado para isso. Nunca no
repo real. Esse limite está no SKILL.md.

## Checagens (4 do modo)

**C1 — Corridas de escrita e Git.** Verifique se dois agentes ou chamadas
paralelas podem:
- editar o mesmo arquivo ao mesmo tempo;
- disputar o lock do `.git` por falta de isolamento.

`git worktree` separa arquivos, `HEAD` e índice. Mas compartilha branches,
stash e config do repositório. Verifique essas sobras: o que um worker cria
numa branch ou no stash aparece para os outros. Worktree também não isola
portas, bancos nem caches.

**C2 — Colisão de recursos locais.** Aponte o risco de:
- conflito de porta, com dois servidores de teste subindo na mesma porta;
- variáveis de ambiente compartilhadas entre workers;
- falta de limite de CPU, RAM ou disco no sandbox.

**C3 — Processos órfãos.** Cheque se, ao cancelar, falhar ou encerrar uma
sessão, o harness:
- mata todos os processos filhos;
- limpa arquivos e worktrees temporários.

A limpeza deve atingir só o que a própria sessão criou. Nunca pode apagar
worktree com mudança não salva.

**C4 — Mapa de colisões.** Liste cada recurso compartilhado encontrado e a
trava de isolamento que falta. Recurso sem trava mas sem colisão reproduzida
fica como "teórico".

## Colunas extras do modo

`Arquivo:linha | Cenário | Evidência | Severidade | Risco | Correção mínima | Recurso | Cenário de colisão | Trava de isolamento recomendada`

Evidência aqui aceita três valores: `reproduzido`, `lido no código` ou `teórico`.
Use `teórico` quando a colisão é plausível pelo código mas não foi reproduzida.

## Denominador

Conte C1 a C4 como checagens do modo. Em C1 e C2, cada recurso compartilhado
encontrado é item; aplique a regra de amostragem do SKILL.md (seção "Amostragem
em repo grande") se houver mais de 15.
