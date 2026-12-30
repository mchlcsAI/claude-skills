---
name: voice-registers-cobertura-linter
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/content/voice-registers/SKILL.md
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor. Contagens do corpus (921, 1843, 2173) são medições datadas, não refeitas."
---

## Cobertura do linter

`voice-lint.py` cobre só o mecânico. `error` = A5, B1, B5 e C1 (léxico de hype,
abertura proibida, tweet 1 gordo, não-imperativo em C). `warn` = as demais regras
do script (A2, A3, A5b, A6, A7, B0, B3, B4, C3, C4, C7, H14, H15) — algumas têm
lastro grande no corpus (A3: 921/921 concepts sem o bloco em 2026-08-09), então
reprovar por elas produziria número que ninguém lê. A1, A4, B2, B6, C2 e C5
exigem leitura e ficam fora do script de propósito — são desta skill.

Casos plantados: `04-SYSTEM/scripts/test-voice-lint-planted.py` (26/26 em
2026-12-24). Um deles prova que A3 **desaparece** quando o bloco entra — regra
com backlog total passaria por "detectada" mesmo travada em FAIL.

**Modo externo** (arquivo fora do vault ou `type: external`): liga `EN-hype`
(error), `EN-vague`, `EN-slop` e `GEN` (warn) e desliga A6. Fica fora dos
arquivos do vault de propósito. Ligado neles, somaria warn em 1843 arquivos
(`EN-vague`) e 2173 (`GEN`), medido em 2026-09-24. Tradução entre aspas
(não-invenção 4) e fato de memória (não-invenção 6) não têm detector: são do
passe de fatos.
