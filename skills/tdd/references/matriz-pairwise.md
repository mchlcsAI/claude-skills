---
name: tdd-matriz-pairwise
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/dev/tdd/SKILL.md
created: 2026-11-15
updated: 2026-11-15
---
# MODO MATRIZ — pairwise

## Quando usar

Função ou feature com **≥3 parâmetros cujos valores interagem** (flags, config,
formulário, matriz de plataforma). Menos que isso: enumere os casos à mão.

## Por que

Testar todas as combinações explode: 4 parâmetros × 3 valores = 81 casos.
Pairwise cobre **todo par de valores** entre quaisquer dois parâmetros com bem
menos casos (~9-12 no exemplo). A maioria dos defeitos de interação envolve
1 ou 2 parâmetros, então o par é o custo-benefício certo para o caso comum.

## Passos

1. Listar os parâmetros.
2. Para cada um, valores por partição de equivalência + bordas (mín, máx, vazio, inválido).
3. Escrever constraints entre parâmetros no formato
   `IF [A] = "x" THEN [B] <> "y"` para tirar combinações impossíveis.
4. Gerar a matriz.
5. Cada linha vira um caso de teste com **resultado esperado escrito ANTES de rodar**.
6. Entrar no ciclo RED-GREEN normal: um caso por vez, ou como teste parametrizado.

## Geração

- Preferir um gerador **greedy em Python stdlib**, escrito no próprio teste ou
  script (sem dependência). Algoritmo: a cada passo, escolher a linha que cobre
  mais pares ainda descobertos; repetir até cobrir todos.
- Ferramenta PICT (Microsoft) só se o humano aprovar a instalação.
- Tamanho aceito: até ~2× o produto dos dois maiores domínios. Acima disso, a
  matriz virou o problema; reduza domínios antes de gerar.

## Valores inválidos

Um valor inválido **por caso**. Não combine dois inválidos no mesmo caso: um
erro mascara o outro e o teste não diz qual regra falhou.

## Saída

Tabela markdown:

| caso | param1 | param2 | ... | esperado |
|---|---|---|---|---|
| 1 | a | x | ... | ok |

## Failure modes

- **Matriz sem resultado esperado**: vira só exercício de combinação, não teste.
- **Constraint esquecida**: gera caso impossível que "falha" por motivo nenhum.
  Revisar a matriz contra as constraints antes de rodar.
- **Pairwise tratado como prova de ausência de bug em interação de 3+ parâmetros**:
  não é. Se o risco é de 3 vias, use **3-wise** nos parâmetros críticos.
