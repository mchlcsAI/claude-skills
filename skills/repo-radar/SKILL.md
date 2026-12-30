---
origin: native
type: skill
status: active
kind: skill-proc
resolver-status: exposed
name: repo-radar
description: "Use when: usuário manda lista de URLs de repo GitHub para analisar ou comparar — fetch de metadata/README e tabela Adotar/Adaptar/Investigar/Ignorar com prioridade P0–P4 vs inventório do vault. Conexões internas são `connection-finder`."
skill: repo-radar
version: 1.2
trigger: "@repo-radar [urls] · 'analise esses repos' · 'comparativo de repos'"
effort: low
tags: [discovery, scout, repos, comparativo, dedupe]
attach: scout
updated: 2026-12-24
reads:
  - 04-SYSTEM/automation/agents/_index/moc-skills.md
  - 04-SYSTEM/automation/registry/agent-registry.md
  - 04-SYSTEM/automation/templates/repo-audit-template.md
writes:
  - 07-QUEUE/kanban/sources-pendentes.md
triggers:
  positive:
    - "lista de URLs de repo GitHub para triagem"
    - "tabela comparativa Adotar/Adaptar/Investigar/Ignorar"
    - "fetch metadata/README de repos"
  negative:
    - "repo único sem comparação"
    - "repo já adotado no vault"

reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---
# Skill: repo-radar

## Propósito
Transformar análise manual de repos em 1 passo determinístico. Separa
**observação** (fato lido, `[obs]`) de **interpretação** (`[interp]`) e
**ação** (destino + prioridade). Evita re-fazer à mão o que foi feito nos
Lotes 2-4 (50 repos).

## Quando NÃO usar

- **Repo único** — radar é comparativo (2 ou mais repos); um repo vai para triagem direta.
- **Repo já avaliado e arquivado** — re-radar é duplicação; consultar a avaliação anterior.
- **Análise de código (não avaliação)** — radar avalia metadata/README; código vai para code review.

Disambiguation: `repo-radar` emite tabela comparativa Adotar/Adaptar/Ignorar; `tooling-eval` avalia tool/skill externa — radar é o primeiro filtro.

Diferente de `connection-finder` (conexões internas do vault), repo-radar é triagem de repo externo. Repo único sem comparação e repo já adotado no vault ficam fora.


## Protocolo
1. **Fetch (batch):** p/ cada URL:
   `gh api repos/<owner>/<repo> --jq '{desc:.description,lang:.language,stars:.stargazers_count,topics}'`
   README se preciso: `gh api repos/<owner>/<repo>/readme --jq '.content' | base64 -d`
2. **Inventário:** ler `04-SYSTEM/automation/agents/_index/moc-skills.md` (skills) e `04-SYSTEM/automation/registry/agent-registry.md` (agentes); conte só as entradas ativas.
3. **Classificar** cada repo:
   - **Adotar** — aplicável imediatamente (citar alvo: agente/skill/rotina)
   - **Adaptar** — exige mudanças p/ se adequar ao ecossistema (citar o quê)
   - **Investigar** — interessante, sem evidência suficiente (qual evidência falta)
   - **Ignorar** — fora de escopo ou custo/risco desproporcional (citar por quê)
   Priorizar cada achado: **P0** crítico (segurança/perda de dados) · **P1**
   alto valor · **P2** experimento · **P3** referência · **P4** descartar.
4. **Emitir** tabela: Repo | Decisão | Prioridade | Alvo. + síntese acionável
   (alto valor primeiro). Para auditoria a fundo, usar o template
   `04-SYSTEM/automation/templates/repo-audit-template.md` (17 seções com
   `observação:`/`interpretação:`/`ação:` + matriz de destino).
5. **Dedupe:** marcar repos que duplicam veredito de outro (evitar bloat).

## Saída
Tabela markdown + bloco "Síntese acionável" + sugestão de tarefas (formato
FIND/REPLACE/VERIFY se for editar o vault). Refusals de ingest vão para
`07-QUEUE/kanban/sources-pendentes.md`.

Esta skill só emite a tabela. Quando o Nexus materializa, a análise vai para
`03-RESOURCES/sources/github` e a triagem para `06-GENERATED/audits/github-repos-triagem`.

## Completion

- [ ] Lista de repositórios novos emitida com decisão (Adotar/Adaptar/Investigar/Ignorar) + prioridade P0–P4.
- [ ] Cada repo tem razão de inclusão (por que agora).
- [ ] Auditoria a fundo usa o template de 17 seções com observação/interpretação/ação.

## Failure modes

- **Importação em massa**: adotar vários repos de uma vez → seja seletivo (`04-SYSTEM/AGENTS.md`, "Dedupe antes de adicionar").
- **Classificar sem inventário**: "Adotar" algo que o vault já tem → leia o inventário do passo 2 antes de classificar.
- **Fato misturado com julgamento**: observação e recomendação no mesmo campo → separe `[obs]` de `[interp]`.
- **"Nenhum problema" sem caso plantado**: veredito limpo sem negativo → plante um caso antes de reportar limpo.
