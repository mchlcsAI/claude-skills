---
origin: native
status: active
version: "1.1.1"
kind: skill-proc
resolver-status: exposed
name: cite-or-flag
description: "Use when: afirmação de alta consequência precisa de fonte · suspeita de citação inventada. Verificação de fato/citação — cita fonte real ou marca [não-verificado]. Anti-fabricação cross-system."
type: skill
created: 2026-06-27
updated: 2026-12-24
reads: []
writes: []
triggers:
  positive:
    - "afirmação de alta consequência precisa de fonte"
    - "suspeita de citação inventada"
    - "verificação de fato/citação"
    - "usar API de biblioteca em versão específica"
  negative:
    - "afirmação trivial sem risco"
    - "fonte já verificada"

reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---
# cite-or-flag — citar ou sinalizar

Aplica quando: agente afirma fato verificável (número, lei, norma, citação, data, preço).
Vale para qualquer fato verificável, não só papers.

## Quando NÃO usar

- **Claim de baixa consequência** — verificação de fonte custa; reservar para alta consequência.
- **Conteúdo sem fonte declarada e irrelevante** — flag só o que pode virar norma; o resto é ingest normal.
- **Busca de fato geral** — cite-or-flag é para citação específica, não pesquisa.

Disambiguation: `cite-or-flag` verifica citação/fato de alta consequência; `connection-finder` conecta fontes; `grounded-citations` não existe — use `cite-or-flag` (com `connection-finder`) para fundamentação factual.


## Regra
1. Fato verificável → tem fonte? Sim: citar (autor/lei-art./URL/data).
2. Não tem fonte → marcar `[não-verificado]`, não afirmar como certo.
3. Texto normativo/citação literal → **verbatim**, nunca parafrasear.

## MODO API

Aplica quando: código vai usar API de lib/framework.
1. Detectar a versão instalada no manifesto/lockfile (`package.json`, `pyproject`, `go.mod`, `Cargo.lock`).
2. Buscar a doc oficial DESSA versão, não a mais recente.
3. Citar deep link com versão e âncora (URL da doc + `#ancora`) no comentário ou na PR.
4. Doc não encontrada → `[não-verificado]`; não inventar assinatura.

## Systems de alto risco de fabricação (registrar disponível)
- **concurso-coach:** lei seca, súmula, jurisprudência.
- **finance:** preço, Selic, DARF, múltiplo, data de balanço.
- **sistema institucional:** artigo/inciso/norma.
- Validação de fonte vault-wide vive **aqui** (`cite-or-flag`) — desde 2026-07-02, quando `source-validator` (knowledge) foi arquivado c/ a dissolução do Knowledge System.

## Liga a
`adversarial-gate` (hallucination-gate).

## Completion

- [ ] Fato de alta consequência SEM fonte foi flagado (nunca silenciado).
- [ ] Fonte citada (wikilink, autor, lei-art. ou URL com data) para afirmação verificável. Forma: `<fato> (<fonte>, <data>)`; sem fonte, `<fato> [não-verificado]`.
- [ ] Quando não há fonte: `[não-verificado]` presente e visível.

## Failure modes

- **Fato sem fonte afirmado como certo**: claim verificável sai sem citação → marque `[não-verificado]`.
- **Paráfrase de texto normativo**: lei, súmula ou citação reescrita → cite verbatim.
- **Verificar tudo**: gastar verificação em claim de baixa consequência → reserve para o que pode virar norma.
- **Flag silenciado**: remover `[não-verificado]` sem fonte nova → a marca fica visível até haver fonte.
