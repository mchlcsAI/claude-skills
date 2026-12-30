---
name: meta-padroes
kind: reference
type: skill
status: active
parent: 04-SYSTEM/automation/skills/pipeline/report-synthesis/SKILL.md
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

## F3.6 Meta-padrões Semanais

**Princípio**: pipeline semanal acumula sources de 7 dias. Padrões que emergem
entre clusters são invisíveis source-a-source. F3.6 é a camada de síntese
que faz knowledge compounding visível.

### Quando ativar

- **Mínimo 3 sources** no run para identificar meta-padrão
- <3 sources → skip F3.6 (não há volume para padrão)
- F3.6 roda após F3.1/F3.2 (consome clusters + cross-connections)

### Fluxo

Modelo pelo perfil declarado em `report-synthesis` §Perfil de modelo; sem pin local.

AI call com F3.1 clusters + F3.2 cross-connections do run atual. Identifica:

1. **Meta-padrões**: temas em 3+ sources com ângulos diferentes (não repetição —
   evolução do conceito)
2. **Convergências**: 2+ sources concordam (citação dupla obrigatória)
3. **Contradições persistentes**: contradições que persistem entre clusters
4. **Gaps acumulados**: tópicos que apareceram mas não foram aprofundados
5. **Top 3 insights da semana**: o que mudou no vault que não era óbvio
   source-a-source

### Output integrado ao relatório do fire

A skill devolve JSON (`schema-report-result-v2.json`, até 3 itens por lista). A seção abaixo é a que o
Nexus escreve em F3.6 do relatório.

```markdown
## F3.6 Meta-padrões semanais

| Padrão | Sources | Evolução |
|--------|---------|----------|
| <tema> | A, B, C | <como evoluiu> |

### Top 3 insights da semana
1. <insight não-óbvio>
2. ...
3. ...
```

### Regra

- **Mín 3 sources** para identificar padrão — 2 sources = convergência, não padrão
- **Convergências com citação dupla** — 2+ sources concordando com referência
- **Sem inventar** — se não há padrão claro, reportar "nenhum meta-padrão significativo"
- **Top 3 insights** — até 3, curtos; menos de 3 quando não houver, nunca completar por completar
