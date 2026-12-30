---
name: sintese-cruzada
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/pipeline/report-synthesis/SKILL.md
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor. Em aberto: F3-relatorio.md não lista a F3.8 e nenhuma nota sintese-* existe no destino."
---

## F3.8 Síntese Cruzada entre Domínios

**Princípio**: vault armazena por domínio mas raramente cruza domínios. Síntese
cruzada gera insight novo confrontando obras/conceitos de áreas distintas.

### Quando ativar
- Rodar 1×/semana (fechamento semanal), não diário.
- Mínimo 2 domínios com ≥1 concept novo na semana.

### Fluxo
1. Selecionar 2-3 concepts/entities de domínios diferentes (preferir os com mais
   backlinks novos na semana).
2. AI call: identificar tensão, convergência e analogia entre eles.
3. Adicionar seção **"Meu entendimento"** (síntese própria, 3-5 linhas,
   não resumo das fontes — interpretação).
4. Devolver a nota ao Nexus, com wikilinks para os concepts cruzados. Ele grava em
   `03-RESOURCES/concepts/dev-foundations/sintese-$(date -I).md`; esta skill não escreve.

### Output
```markdown
---
title: "Síntese Cruzada <DATA>"
type: cross-domain
created: YYYY-MM-DD
links: ["A", "B", "C"]
---

## Tensão
[onde discordam]

## Convergência
[onde apontam pro mesmo lugar]

## Meu entendimento
[interpretação própria — não resumo]
```

### Regra
- **Domínios distintos obrigatório** — cruzar 2 do mesmo domínio não conta.
- **"Meu entendimento" é mandatório** — sem ele, é só resumo (vira ruído).
- **Skip se <2 domínios** com material novo.
