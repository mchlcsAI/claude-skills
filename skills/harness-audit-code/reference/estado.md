---
name: harness-audit-code-estado
kind: reference
type: skill
status: active
origin: native
parent: "[harness-audit-code](../SKILL.md)"
updated: 2026-12-24
---

# Modo `estado` — checkpoint, retomada e idempotência

Carregado pelo passo 3 do SKILL.md, só quando o modo `estado` foi escolhido.
Foco: persistência de sessão, retomada após falha e segurança de retries.

Reprodução só em sessão descartável, com ferramentas de efeito externo trocadas
por versões falsas. Esse limite está no SKILL.md; aqui ele aparece porque
define como a checagem E1 é feita.

## Checagens (4 do modo)

**E1 — Integridade do histórico na retomada.** Simule uma queda de rede ou
`Ctrl+C` no meio de uma chamada de ferramenta. Ao retomar, verifique se o
harness preserva:
- o pareamento `tool_use` ↔ `tool_result`;
- os blocos e assinaturas de *preserved thinking*, para não causar erro 400 na
  próxima chamada.

Chamada sem resultado deve voltar como `resultado desconhecido`. Nunca como
sucesso e nunca reexecutada automaticamente.

**E2 — Idempotência de efeitos colaterais.** Identifique ferramentas com efeito
externo irreversível: enviar e-mail, criar PR, escrever em banco, fazer
cobrança. Verifique se elas podem rodar duas vezes num retry automático após
timeout. Timeout não prova que a ação falhou. Sem chave de idempotência, o
harness precisa consultar o estado real antes de repetir.

**E3 — Serialização fiel.** Verifique se algum parser, filtro ou serializer:
- altera a ordem dos blocos;
- remove campos vazios que são obrigatórios;
- muta mensagens antigas ao salvar ou carregar a sessão.

**E4 — Limpeza e atomicidade.** Verifique se a gravação do checkpoint é atômica
(escreve temporário e troca em seguida) e se existe limpeza de estado órfão de
sessões que morreram no meio.

## Colunas extras do modo

`Arquivo:linha | Cenário | Evidência | Severidade | Risco | Correção mínima | Impacto`

Na saída, as correções concretas que costumam aparecer: chave de idempotência
por chamada, checkpoint atômico, consulta de estado real antes de retry,
limpeza de estado órfão.

## Denominador

Conte E1 a E4 como checagens do modo. Em E2, cada ferramenta com efeito externo
é item; aplique a regra de amostragem do SKILL.md (seção "Amostragem em repo
grande") se houver mais de 15. Cada uma com evidência "reproduzido" ou "lido no
código".
