---
name: tdd-propriedades
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/dev/tdd/SKILL.md
created: 2026-12-27
updated: 2026-12-27
---
# MODO PROPRIEDADE — teste de invariante

## Quando usar

Função com espaço de entrada grande e uma regra que vale sempre: parser, merge,
cálculo, permissão, data, serialização, operação que pode repetir. Se cabem
todos os casos numa tabela curta, escreva a tabela.

## Por que

Exemplo escrito à mão cobre o que você já imaginou. Quando o agente escreve o
código e os exemplos, os dois erram na mesma direção. A propriedade declara a
regra; a ferramenta procura a entrada que a quebra e a reduz ao menor caso.

## Quatro padrões

| Padrão | Regra | Exemplo |
|---|---|---|
| Ida e volta | desfazer devolve o original | `parse(render(x)) == x` |
| Limite | o resultado nunca sai da faixa | total nunca negativo |
| Idempotência | repetir não muda o estado | selar o receipt 2 vezes dá o mesmo arquivo |
| Consistência | versão rápida igual à versão lenta de referência | índice novo contra varredura completa |

## Passos

1. Escreva a regra em uma frase. Regra inventada pelo agente é proposta: confirme
   com o usuário ou com a spec antes de testar.
2. Use **duas propriedades que se completam**. Uma só costuma passar com código
   errado: "total nunca negativo" aceita uma função que devolve sempre zero. O par
   dela é "sem cupom, total é a soma de preço vezes quantidade".
3. Plante um mutante e veja a propriedade falhar. Propriedade que nenhum mutante
   derruba não protege nada.
4. O contraexemplo reduzido vira teste de regressão com valor literal, antes do fix.

## Ferramenta

- Python: `hypothesis`. No vault ele vem de `requirements-dev.txt` e roda em
  `.venv/bin/python`. Modelo pronto: `04-SYSTEM/scripts/test-properties-pipeline.py`
  (propriedades e mutantes no mesmo gate).
- Go: `func FuzzXxx` da biblioteca padrão. JS e TS: `fast-check`.
- Dependência ausente no projeto pede confirmação humana.

## Limite

Propriedade testa uma execução por vez. Erro que depende da ordem entre processos
(lock, fila, retry) pede modelo TLA+:
dev §Shift left.

Fonte: agentic-coding-consolidado-2026-12-24.
