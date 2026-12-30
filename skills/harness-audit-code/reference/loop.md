---
name: harness-audit-code-loop
kind: reference
type: skill
status: active
origin: native
parent: "[harness-audit-code](../SKILL.md)"
updated: 2026-12-24
---

# Modo `loop` — controle de loop, stop reasons e recuperação

Carregado pelo passo 3 do SKILL.md, só quando o modo `loop` foi escolhido.
Foco: resiliência, travamento e tratamento de paradas no loop principal.

## Checagens (4 do modo)

**L1 — Detecção de thrashing.** Verifique se o loop detecta e interrompe, ou muda
de estratégia, quando:
- o modelo repete a mesma chamada de ferramenta com o mesmo erro 3 ou mais vezes seguidas;
- alterna entre as mesmas chamadas (A→B→A→B);
- avança turnos sem mudar nada no estado.

Espera legítima (polling com intervalo e teto) não conta como travamento.

**L2 — Tratamento de `stop_reason`.** Cheque se o código trata explicitamente:
- `max_tokens` (resposta cortada);
- `refusal` (recusa; chega como HTTP 200, não como erro);
- `pause_turn`;
- `model_context_window_exceeded`;
- valor desconhecido.

Confirme a lista atual na documentação oficial, conforme a regra de fatos de API
do SKILL.md. Regra dura: chamada de ferramenta cortada por `max_tokens` nunca é
executada.

**L3 — Retry para 429 e 529.** Verifique se:
- respeita `retry-after`;
- usa backoff exponencial com jitter;
- tem teto de tentativas;
- se há fallback de modelo, ele fica registrado e visível para o usuário.

**L4 — Timeouts e tetos rígidos.** Verifique se:
- toda execução externa (shell, MCP, HTTP) tem timeout próprio;
- existe teto rígido de turnos, tokens ou custo que impede loop infinito;
- ao bater no teto, o harness encerra como `incompleto`, nunca como sucesso.

## Colunas extras do modo

`Arquivo:linha | Cenário | Evidência | Severidade | Risco | Correção mínima | Comportamento atual`

`Comportamento atual` diz o que o código faz hoje naquele ponto. A correção mínima
é a mudança exata no código, por exemplo o teto que falta ou o ramo de
`stop_reason` a acrescentar.

## Denominador

Conte L1 a L4 como checagens do modo. Ex.: "L1 a L4 feitas de 4; L2 com 2
ramos ausentes".
