---
origin: native
type: skill
status: active
kind: skill-proc
resolver-status: exposed
name: harness-audit-code
description: "Use when: auditar o CÓDIGO de um harness ou agente (qualquer repo) de forma preventiva, em 5 modos: loop, truncamento, estado, concorrencia, cache. Falha que já aconteceu é `diagnose`; diff ou PR é `code-review`."
skill: harness-audit-code
version: 1.0
author: Nexus Agent System
source: native
trigger: ['/harness-audit-code', '@harness-audit-code']
effort: medium
tags: [harness, agent, audit, loop, cache, concurrency, state, truncation]
updated: 2026-12-24
reads:
  - 04-SYSTEM/automation/skills/dev/harness-audit-code/reference/
writes: []
triggers:
  positive:
    - "/harness-audit-code"
    - "audita o loop do meu agente, ele pode travar em retry"
    - "o harness corta saída de ferramenta sem avisar, audita truncamento"
    - "depois de queda a sessão perde tool_result, audita estado e retomada"
    - "dois subagentes editam o mesmo repo em paralelo, audita concorrência"
    - "meu prompt caching não está pegando, audita o cache"
    - "audita o código do harness antes de liberar"
  negative:
    - "meu agente travou em loop agora, descobre o porquê"
    - "revisa esse diff do harness"
    - "audita os prompts e as skills"
    - "otimiza esse código"
    - "audita a segurança do endpoint"
consumes: []
tools: []
references:
  - 04-SYSTEM/automation/skills/dev/harness-audit-code/reference/loop.md
  - 04-SYSTEM/automation/skills/dev/harness-audit-code/reference/truncamento.md
  - 04-SYSTEM/automation/skills/dev/harness-audit-code/reference/estado.md
  - 04-SYSTEM/automation/skills/dev/harness-audit-code/reference/concorrencia.md
  - 04-SYSTEM/automation/skills/dev/harness-audit-code/reference/cache.md
verifier: ["Todo achado traz arquivo:linha e Evidência (reproduzido ou lido no código); todo relatório traz denominador N de M e a seção de não verificado; nenhum arquivo do repo auditado foi alterado."]
human_gate: false
---

# harness-audit-code — auditoria preventiva do código de um harness

Audita o código de um harness ou agente (qualquer repo, não só este vault) antes
de a falha acontecer. Produz achados e correção mínima sugerida. Não aplica
nenhuma correção.

## Propósito

Achar, no código, o caminho que leva a loop, perda de saída, estado corrompido,
colisão de workspace ou cache invalidado. Cada modo é uma lente sobre um
subsistema. Um achado só conta com evidência: reproduzido em sessão descartável
ou lido no código com `arquivo:linha`.

## Modos

| Modo | Quando usar | Arquivo |
|---|---|---|
| `loop` | Loop principal, retry, stop reasons, tetos de turno e custo | [loop.md](reference/loop.md) |
| `truncamento` | Captura e devolução de saída de shell, busca, API ou MCP ao contexto | [truncamento.md](reference/truncamento.md) |
| `estado` | Persistência de sessão, retomada após queda, retry com efeito externo | [estado.md](reference/estado.md) |
| `concorrencia` | Chamadas paralelas, subagentes, worktrees, portas, processos filhos | [concorrencia.md](reference/concorrencia.md) |
| `cache` | Montagem de requisição, prefixo do prompt cache, TTL, breakpoints | [cache.md](reference/cache.md) |

## Passos

1. **Confirmar o alvo.** Qual repo ou caminho, e qual provedor de modelo. Se o
   harness não usa a API da Anthropic, traduza cada fato de API para o
   equivalente do provedor ou marque N/A com o motivo.
2. **Escolher os modos.** Se o pedido nomeou modos, use esses. Se não, leia o
   código e escolha só os que se aplicam. Declare os que ficaram de fora e por
   quê. Um harness sem chamada paralela não recebe `concorrencia` sem motivo.
3. **Carregar só o reference do modo em uso.** Um modo, um arquivo. Não carregue
   os cinco de uma vez: `loop` → [loop.md](reference/loop.md), `truncamento` → [truncamento.md](reference/truncamento.md),
   `estado` → [estado.md](reference/estado.md), `concorrencia` → [concorrencia.md](reference/concorrencia.md),
   `cache` → [cache.md](reference/cache.md).
4. **Rodar as checagens do reference.** Para cada uma, leia o código e registre
   `arquivo:linha` ou "não encontrado". Reproduza só se a checagem pedir e só em
   cópia ou sessão descartável, com ferramentas de efeito externo substituídas
   por versões falsas. Sem rede real, sem envio, sem escrita em banco.
5. **Tentar derrubar cada achado.** Antes de reportar, procure no código o que o
   anularia: trava em outra camada, aviso já dado ao modelo, sessão mantida,
   teste existente que fixa o comportamento. Se a reprodução usou dublê, confirme
   que o dublê não causou o achado. Modelo falso que repete a chamada sempre
   prova que falta o aviso, não que o modelo real repetiria. Achado derrubado
   sai. Achado parcialmente mitigado fica, com a mitigação declarada no Risco.
6. **Fatos de API antes de afirmar.** Stop reasons, preços e limites de cache
   mudam. Confirme na documentação oficial (platform.claude.com/docs, pelo
   connector de docs) antes de escrever qualquer afirmação sobre eles.
7. **Montar a tabela do modo** com o contrato comum e as colunas extras (abaixo).
   Zero achados é resultado válido. Não invente problema para preencher a tabela.
8. **Fechar o relatório** com denominador e com o que não foi verificado.

## Formato de saída

Contrato comum, em todo modo:

`Arquivo:linha | Cenário | Evidência | Severidade | Risco | Correção mínima`

Evidência: `reproduzido` ou `lido no código` (`teórico` só onde o reference aceita).

Severidade, por dano e probabilidade:
- **alta:** efeito externo duplicado, perda de dado ou ação em alvo errado em uso normal.
- **média:** mesmo dano só em condição rara ou já mitigada, ou resultado incompleto passando por sucesso.
- **baixa:** desperdício ou incômodo recuperável.

A tabela vai ordenada da alta para a baixa.

As colunas extras de cada modo vêm depois dessas, conforme o reference.

Todo relatório termina com:

- **Denominador:** N checagens feitas de M do modo, por modo usado.
- **Não verificado:** cada item que ficou sem checagem, com o motivo.
- **Fora do escopo:** modos não usados e por quê.

## Amostragem em repo grande

Vale para qualquer checagem que conta itens (ferramentas, recursos, quebradores).
Os references apontam para cá.

Se houver mais de 15 itens:
1. Conte o total de itens encontrados (Y).
2. Verifique primeiro os de efeito externo irreversível e os que passam pela camada comum.
3. Amostre os demais, com critério declarado (ex.: um por família de código).
4. Denominador: `verificados X de Y encontrados`, com o critério da amostra.
5. Item fora da amostra vai em "Não verificado".

Nunca chame amostra de cobertura total. Checagem feita só em parte conta como
`parcial`, não como feita.

## Quando NÃO usar

- Falha que já aconteceu, com sintoma e causa a achar: `diagnose`.
- Revisar diff ou PR: `code-review`.
- Vulnerabilidade ou appsec, julgamento de risco de segurança: `fullstack-security-audit`.
- Auditar o próprio vault por script: `04-SYSTEM/scripts/harness-audit.py`.
- Medir taxa de hit de cache deste vault: `04-SYSTEM/scripts/cache-hitrate.py`.
- Otimizar ou limpar código sem falha em foco: `code-optimize`.
- Aplicar a correção: a skill de camada (`backend-implementation`, `infra-implementation` e as demais). Esta skill só aponta a correção.

## Critério de sucesso

- Todo achado tem `Arquivo:linha`, evidência e correção mínima, na ordem do contrato comum.
- O relatório traz `N de M` por modo e a seção "Não verificado".
- `git status` do repo auditado não mostra diff feito pela auditoria.

## Completion

- [ ] Alvo e provedor confirmados; fatos de API conferidos na documentação oficial, ou marcados N/A.
- [ ] Modos escolhidos, com os que ficaram de fora declarados e justificados.
- [ ] Só os references dos modos usados foram carregados.
- [ ] Cada achado tem `arquivo:linha`, evidência e severidade (alta / média / baixa).
- [ ] Cada achado foi tentado derrubar (trava, aviso, sessão, teste existente, dublê); derrubados saíram, mitigados ficaram com a mitigação no Risco.
- [ ] Em repo grande (mais de 15 itens): amostra com critério declarado, `verificados X de Y encontrados`, fora da amostra em não verificado.
- [ ] Denominador N de M e seção de não verificado presentes.
- [ ] Nenhum arquivo do repo auditado foi alterado, e a reprodução não gerou efeito externo.

## Failure modes

- **Repo sem o código do modo.** Registre "não encontrado" com a busca feita. Não declare o modo limpo.
- **Cache sem logs de uso.** A taxa fica `não medida`. Não estime.
- **Reprodução exigiria efeito externo real.** Pare essa checagem, marque como não verificado e siga.
- **Documentação de API inacessível.** Não afirme o fato. Marque `[hyp]` e diga que não foi conferido.
- **Achado sem evidência suficiente.** Rebaixe para teórico na coluna de evidência, ou remova.
