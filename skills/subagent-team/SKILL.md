---
origin: native
kind: skill-proc
resolver-status: exposed
skill: subagent-team
version: 1.6
author: Nexus Agent System

id: "subagent-team"
name: "subagent-team"
title: "Skill: Subagent Team"
type: "skill"
created: "2026-06-19"
status: active
updated: 2026-12-25
tags: ["orchestration", "parallel", "team", "researcher", "editor", "pm", "analyst"]
owner: "nexus"
description: "Use when: @team <task> · trabalho paralelo em mais de dois domínios independentes. Parallel orchestration card; decompose multi-domain work, brief specialists, consolidate outputs, and audit completion. MODO BRIEF: destilar a sessão em campos de TaskPacket antes de delegar."
invocation: "both"
triggers:
  positive:
    - "@team <task>"
    - "parallel work across more than two independent domains"
    - "destilar contexto da sessão antes de delegar a subagente"
  negative:
    - "strictly sequential dependency"
    - "under-ten-minute task"
    - "single-specialty work"
route:
  profile: "deep"
  risk: "high"
consumes: []
reads: ["task", "domain-briefs", "subagent-results", "filesystem-state"]
writes: []
tools: []
references: []
verifier: ["Require bounded parallel delegation, one writer per file, completion auditing, and resolution of blocking critic findings."]
human_gate: true
consolidated-by: R3 (absorveu sdd como modos)
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---

# Skill: Subagent Team

## Propósito
Orquestrar um time de sub-agentes especializados para tarefas que requerem múltiplas perspectivas simultâneas — substituindo workflows seriais por execução paralela coordenada.

**Mecanismo:** a ferramenta nativa `Agent` do Claude Code. Cada chamada lança um sub-agente
com `subagent_type` (um dos 6 agentes reais do vault), `description` curta, `prompt` completo
e, opcionalmente, `model` e `run_in_background`. Sub-agentes independentes saem como várias
chamadas `Agent` **numa mesma mensagem**, para rodarem em paralelo.

---

## Condições de Ativação
Ative esta skill quando:
- A tarefa envolver >2 domínios distintos que podem ser trabalhados em paralelo
- O usuário solicitar `@team [tarefa]`
- Uma análise profunda exigir simultaneamente: pesquisa + estrutura + revisão crítica

NÃO ative para: tarefas sequenciais estritas; operações que precisam de output de um agente para iniciar outro; tarefas <10 min.

---

## Catálogo de Sub-Agentes Disponíveis

O vault tem exatamente **6 agentes reais** (expostos em `~/.claude/agents/`). Eles são os
únicos valores válidos de `subagent_type`:

| `subagent_type` | Papel | Escrita | Quando convocar |
|-----------------|-------|---------|-----------------|
| `nexus` | Orquestrador. Único que dispara os writers do pipeline | Sim (writers) | Quem coordena esta skill; nunca é sub-agente de outro sub-agente |
| `scout` | Pesquisa: coleta e síntese de fontes, fact-check | Não (retorna texto) | Questões factuais abertas |
| `forge` | Implementação: código e scripts em escopo fechado | Só código no escopo briefado | Execução mecânica de procedimento; refatoração pontual |
| `shield` | Revisão crítica e segurança (opus, read-only) | Não | Antes de decisão crítica irreversível; red-team |
| `hill` | Endurecimento de agente existente via hill-climb (read-only) | Não | Agente que falha casos de avaliação |
| `finder` | Localização mecânica de arquivo, símbolo ou padrão (read-only) | Não | Contagem, grep, "onde está X" |

### Papéis genéricos sem agente real

Papéis que aparecem como título de tarefa mas **não existem como agente** no vault. Não invente
agente novo: briefe a tarefa como `forge` (se o trabalho for mecânico e de escopo fechado) ou
`scout` (se for pesquisa ou análise). A decisão continua com o Nexus ou com o humano.

| Papel genérico | Mapeamento |
|----------------|------------|
| Researcher | `scout` |
| Editor | sem agente real → brief como tarefa de `forge` (ajuste textual mecânico em arquivo listado) |
| PM (Product Manager) | sem agente real → brief como tarefa de `scout` (levantar critérios e opções); priorizar é decisão do Nexus/humano |
| Analyst | sem agente real → brief como tarefa de `scout` (análise quantitativa); contagem mecânica vai para `finder` |
| Critic | `shield` |
| Ops | `forge` (execução de script); localização vai para `finder` |

## Perfil de modelo

Perfil `deep` — já declarado em `route.profile` do frontmatter: erro de
decomposição cascateia para todos os sub-agentes convocados
(model-routing §Padrão
custo-efetivo; model-catalog
§Perfis).

> **Modelo por papel não vive aqui.** A tabela acima mapeia papel → `subagent_type`
> → gatilho, que é conteúdo próprio desta skill. Modelo e effort de cada
> sub-agente vêm do frontmatter do próprio agente (ex.: `forge` é executor com effort
> low; `shield` é opus com effort high) e da policy (§Régua rápida), não de uma coluna local.
> Passe `model` na chamada só para sobrepor conscientemente.
>
> **Padrão commander-and-hands** (formalizado em fable-5-subagent-setup-parallel-agents): modelo caro planeja e revisa, baratos executam. → model-routing · subagent-spawning

---

## Contrato de escrita (quem grava o quê)

**Sub-agente retorna; o orquestrador materializa.** Esta é a regra que organiza todo o protocolo:

- Só o `nexus` dispara os writers do pipeline: `pipeline-f1-run.py`, `f1-merge.py`,
  `f2-materialize.py` e `pipeline-receipts.py seal`. Nenhum outro agente os dispara.
- Sub-agente **nunca** escreve estado do pipeline, `.raw/.manifest.json`, receipts ou source
  pages. Ele devolve proposta em JSON ou texto no retorno da chamada `Agent`.
- `forge` pode escrever código, mas só nos arquivos do escopo que o Nexus briefou. Cada arquivo
  tem um único escritor (single-threaded writes).
- Sub-agente não roda `git commit` nem `git push`. Quem commita é o orquestrador, depois de revisar.

O orquestrador valida cada retorno antes de gravar, grava pelo caminho único (writer do
pipeline; `forge` para arquivo de sistema), e só então confirma no filesystem que o efeito aconteceu. Retorno de sub-agente é claim, não prova.

---

## Protocolo de Execução

### PASSO 1 — Decomposição *(Nexus)*
Quebre a tarefa em sub-tarefas independentes:
- Identifique: quais sub-tarefas NÃO dependem umas das outras (paralelizáveis)
- Identifique: dependências sequenciais obrigatórias
- Atribua: cada sub-tarefa ao `subagent_type` mais adequado (tabela acima)
- Tarefa já fatiada em tickets ou tasks com bloqueios: trate como grafo, não como lista. A **fronteira** é o conjunto sem bloqueador aberto; lance a fronteira inteira em paralelo (PASSO 3) e recalcule a cada retorno. Cada sub-agente começa com contexto novo e recebe ponteiros para spec, ticket e commit em vez do conteúdo colado; as skills seguem injetadas (PASSO 2). Fonte: `implement-spec` de mattpocock/skills (MIT).

Exemplo de decomposição para "análise competitiva de produto X":
```
PARALELO (uma mensagem, três chamadas Agent):
  scout  → coleta dados de mercado, reviews, pricing
  scout  → levanta métricas de crescimento e benchmarks (brief de análise, sem agente Analyst)
  scout  → levanta critérios de avaliação e framework de análise (brief de PM)
SEQUENCIAL (após os paralelos):
  Nexus  → consolida em documento coeso (retorno dos três, sem nova chamada)
  shield → revisão adversarial do documento final
```

### PASSO 2 — Briefing dos Sub-Agentes *(Nexus)*

**Antes de montar o prompt:** se a sessão tiver >10 mensagens de contexto, rodar o §MODO BRIEF abaixo para cada sub-agente antes de continuar.

Para cada sub-agente, monte o `prompt` nesta ordem:
```
[1] Brief da sessão (campos de TaskPacket do MODO BRIEF: evidence, negatives, scope)
[2] Skills injetadas (conteúdo completo das skills relevantes para este agente)
    → consultar tabela de roteamento do Nexus: nexus
[3] Prompt do sub-agente:
    Tarefa: <sub-tarefa específica>
    Input disponível: <o que você tem acesso>
    Output esperado: <formato e conteúdo exato>
    Prazo de contexto: <tokens budget — mantenha conciso>
    Entrega: retorne a proposta no texto da resposta (JSON ou markdown). Não escreva
    arquivos de estado, manifest, receipts ou source pages; o orquestrador grava.
```

**Regra:** nunca entregar apenas o prompt sem brief + skills. Sub-agente sem contexto re-deriva premissas resolvidas e pode contradizer decisões da sessão.

### PASSO 3 — Execução Paralela *(múltiplos sub-agentes)*
- Lance os sub-agentes paralelizáveis **na mesma mensagem**, com uma chamada `Agent` por sub-agente:
  ```
  Agent(subagent_type="scout",  description="coleta pricing",  prompt="<brief + tarefa + formato de retorno>")
  Agent(subagent_type="finder", description="localiza refs",   prompt="<brief + tarefa + formato de retorno>")
  ```
  Chamadas em mensagens separadas viram serial. Só a mesma mensagem paraleliza.
- Trabalho longo: `run_in_background: true` (notificação ao fim; sem polling). Inicie sequenciais assim que suas dependências voltarem.
- Retornos ficam no contexto do Nexus; só são gravados em `team/` se o Nexus decidir persistir.

**Lote** (processamento de arquivos): lote limitado e **re-contar o que sobrou após cada retorno**; retorno "completo" não é prova. Calibração e timeout em [reference](reference.md).

### PASSO 4 — Consolidação *(Nexus)*
- Leia todos os retornos
- Elimine redundâncias, resolva contradições (marque divergências com `[CONFLITO]`)
- Produza o consolidado mantendo atribuição de cada contribuição. Se for persistido, o Nexus
  grava `team/consolidated.md` <!-- drift:ok: saída criada em runtime -->
- Refinamento textual mecânico pode ir para `forge` com escopo fechado; a consolidação em si é do Nexus

### PASSO 5 — Revisão Adversarial (se crítico) *(shield)*
Brief para o `shield` (chamada `Agent(subagent_type="shield", ...)`):
```
Leia o consolidado com olhar de red-team.
Questione:
- Pressupostos não declarados
- Conclusões que não seguem dos dados
- Riscos não endereçados
- Vieses de confirmação
Seja cético: procure o que está errado, sem sugerir melhorias.
Output: lista de findings com severidade (BLOQUEANTE | IMPORTANTE | MENOR), cada um com o trecho e o motivo
```

Confira cada finding BLOQUEANTE na fonte antes de agir. Confirmado: retorne ao agente
responsável para revisão. Refutado: registre a evidência que o derruba e mostre finding e
refutação ao usuário na entrega, porque quem escreveu o consolidado não encerra sozinho
crítica contra ele.

---

## Artefatos de Saída
Retornos (texto da `Agent`); `team/consolidated.md` e `team/critic-review.md` gravados pelo Nexus <!-- drift:ok: saída criada em runtime -->

## Pitfalls

Falhas e correções de batches de subagentes (timeout, self-report vs filesystem, links, batch sizing, git autonomy, paralelo em worktree): consultar `[reference](reference.md)` quando um batch falhar — não fazem parte do protocolo normal.

---

## Completion

- [ ] Sub-agentes convocados conforme necessidade (não todos para tarefa simples)
- [ ] `subagent_type` é um dos 6 agentes reais; papéis genéricos foram briefados como `forge` ou `scout`
- [ ] Independentes lançados na mesma mensagem; dependentes esperaram o retorno
- [ ] Brief injetado em cada sub-agente (decisões + skills + tarefa)
- [ ] Nenhum sub-agente escreveu estado, manifest, receipts ou source pages; retornos foram materializados pelo Nexus
- [ ] Findings BLOQUEANTES do `shield` corrigidos, ou refutados com evidência e mostrados ao usuário
- [ ] Single-threaded writes: 1 agente escreve por arquivo
- [ ] Max spawn depth: 2 (parent → subagent → 1 nível)
- [ ] Se sub-agente exceder 2× tempo: cancelado e atribuído ao próximo

## Failure modes

- **Over-spawn**: convocar todos sub-agentes para tarefa que 1 resolve → desperdício
- **Ignore blocking findings**: Critic flaga BLOQUEANTE e parent ignora → findings existem para isso
- **Concurrent writes**: 2+ agentes escrevem mesmo arquivo → single-threaded writes obrigatório
- **Writer por sub-agente**: sub-agente grava manifest, receipt ou source page → viola o contrato de escrita; o Nexus recusa o efeito e re-briefa como proposta
- **Chamadas em mensagens separadas**: tarefas independentes lançadas uma por vez → perde o paralelismo; juntar na mesma mensagem
- **Deep spawn**: subagent spawna subagent que spawna subagent → max depth 2, retorna ao parent

---

## Restrições
- Reserve `shield` para revisão. Pesquisa, execução e localização são de `scout`, `forge` e `finder`; pôr o revisor nelas gasta opus sem ganho.
- Se um sub-agente exceder 2× o tempo estimado: cancele e atribua ao próximo mais capaz.
- **Max spawn depth: 2** (parent → subagent → 1 nível mais). Subagent que precisa de modelo mais capaz retorna ao parent com contexto, porque a decisão de custo é do parent.


## MODO BRIEF — destilar a sessão em TaskPacket
Absorvido de [context-handoff](context-handoff.md)
(adr-nx-019). O brief deixa de ser formato próprio: emite campos do TaskPacket,
que é o contrato canônico de briefing
(prompt-contracts).
Serve ao PASSO 2 e a qualquer delegação única após sessão longa.

**Quando:** sessão com >10 mensagens, ou subagente que decide sobre algo que a
sessão já decidiu. **Não:** subagente autônomo com input próprio (ex.: wiki-ingest
sobre `.raw`); delegação de 1 passo sem histórico; handoff entre sessões (use o
handoff-file).

1. **Filtrar pelo destino.** O agente que recebe define o que é relevante:
   scout → questão e fontes já vistas; forge → escopo e restrições; shield → decisão e riscos
   já aceitos; hill → comportamento observado e versão do agente; finder → o padrão e o
   escopo de busca.
2. **Varrer a sessão e mapear para o TaskPacket:**

| Da sessão | Campo do TaskPacket |
|-----------|---------------------|
| Decisões tomadas (com porquê, se não óbvio) | `evidence` |
| Estado atual (arquivos mudados, versões) | `evidence` |
| Restrições ativas (CLAUDE.md, pedidos do usuário) | `negatives`, com `when/auth/else/effect` |
| Tarefa delegada, 1-3 frases | `objective` |
| Fora do escopo desta delegação | `scope.deny` ou `negatives` |
| Tópicos irrelevantes ao destino | não entram (filtro, não campo) |

3. **Ordem no prompt:** brief (campos acima) → skills injetadas → prompt do
   sub-agente (PASSO 2).

Limites: máximo 30 linhas; brief maior é problema de escopo, não de brief. Sem
decisão relevante, 3 linhas bastam. Nunca colar o histórico da conversa. Nunca
omitir decisão que o subagente poderia contradizer. Restrição escrita como prosa
("não criar arquivos") em vez de `negatives` estruturado perde força vinculante
na compactação (prompt-contracts §Por que `negatives` é estruturado).

## Modos absorvidos (R3)

`kind: reference` — carregue o spec do modo pedido e execute-o com esta skill como base.

- **MODO REVIEW POR TASK (sdd)** — [sdd](sdd.md)

## Quando NÃO usar

- **Dependência estritamente sequencial** entre as partes — paralelizar não ganha; executar serial.
- **Tarefa <10 min ou domínio único** — overhead de briefing/consolidação > ganho; fazer direto.
- **Trabalho single-specialty** — um especialista basta; time para uma skill só é cerimônia.
- **Escrita no mesmo arquivo por 2+ agentes** — viola writer único; consolidar antes ou serializar.

Disambiguation: `orchestration/subagent-team` paraleliza domínios independentes; `orchestration/router-select` escolhe modo antes — team assume modo já definido. Escrever o plano em ondas para outro modelo executar depois (sem despachar agora) é `plan-handoff`.
