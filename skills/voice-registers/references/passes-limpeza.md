---
name: voice-registers-passes-limpeza
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/content/voice-registers/SKILL.md
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

## Passes de limpeza (só com autorização explícita)

Ordem fixa — nunca pule, cada passe re-lê o texto inteiro:

1. Cortar throat-clearing e hedges vazios (itens 2, 5) — remoção pura, zero risco de mudar sentido.
2. Reescrever colon reveals e falsos grupos de três (6, 7) — colapse mantendo o dado.
3. Substituir palavras-banidas pela palavra concreta (3) — cada troca conferida com a frase inteira.
4. Cortar importance puffery e repetição de tese (4, 8) — manter só a primeira tese + dados novos.
5. Reestruturar seção genérica (9) — realocar peso para o ponto com mais evidência; nunca inventar conteúdo para equilibrar.
6. Corrigir o item 1 e os itens 10–19 na ordem do catálogo — 14 e 15 têm teto medido pelo `voice-lint` (H14, H15).
7. **Re-verificar** (regression check): rode o Procedimento inteiro no texto limpo. Zero ocorrências dos itens 1–19, zero fatos sem fonte, `voice-lint` sem `error` = done.
