---
name: harness-audit-code-cache
kind: reference
type: skill
status: active
origin: native
parent: "[harness-audit-code](../SKILL.md)"
updated: 2026-12-24
---

# Modo `cache` — eficiência real do prompt caching

Carregado pelo passo 3 do SKILL.md, só quando o modo `cache` foi escolhido.
Foco: código de montagem de requisições, mais logs de uso de tokens, se houver.

Preço e limite de cache mudam. Antes de qualquer número, confirme na
documentação oficial, conforme a regra de fatos de API do SKILL.md.

## Checagens (4 do modo)

**K1 — Diagnóstico de taxa de acerto.** Com logs, cruze por turno
`cache_read_input_tokens` com `cache_creation_input_tokens`. Identifique onde o
cache é regravado sem necessidade.

Taxa = leitura ÷ (leitura + gravação + `input_tokens`).

Sem logs, marque `taxa não medida`. Não estime. Estimativa sem dado é a
falha que este modo existe para evitar.

**K2 — Quebradores ocultos de prefixo.** Inspecione o código e procure:
- variáveis dinâmicas no `system prompt`: timestamps, data e hora, contadores;
- ordem não determinística de chaves JSON nas definições de `tools`;
- inserção ou remoção de ferramentas no meio da conversa;
- troca de modelo, de `effort` ou de parâmetros de *thinking* no meio da conversa;
- chamadas paralelas disparadas antes de a primeira resposta começar. Elas não
  aproveitam o cache.

**K3 — Calibração de TTL e breakpoints.** Verifique:
- se o cache de 5 minutos expira durante comandos longos (builds, testes,
  aprovações humanas), onde o TTL de 1 hora sairia mais barato;
- a conta com os preços atuais da documentação: a gravação de 1 hora custa mais
  que a de 5 minutos, e cada leitura renova o prazo;
- se os breakpoints (máximo 4) estão nos blocos estáveis corretos;
- se o trecho cacheado atinge o tamanho mínimo do modelo;
- se turnos longos passam da janela de busca de 20 blocos.

**K4 — Vilões por economia.** Liste os pontos de invalidação (arquivo/linha)
ordenados pela economia de custo que cada um custa. A economia só entra com
dado medido em K1. Sem dado, ordene por tamanho do prefixo invalidado e diga
que a economia não foi medida.

## Regra de objetivo

O objetivo é custo total menor, não taxa alta. Não infle o prefixo para
melhorar o número. Uma taxa de 95% que custa mais que 60% sem o bloco extra é
pior. Se a correção sugerida aumenta o prefixo, a economia líquida (gravação extra
contra leituras ganhas) é a conta que vale, não a taxa resultante.

## Colunas extras do modo

`Arquivo:linha | Cenário | Evidência | Severidade | Risco | Correção mínima | Diff exato | Economia estimada`

`Diff exato` é a mudança no código, pronta para aplicar pela skill de camada.
`Economia estimada` só aparece com dado medido; senão, escreva `não medida`.

## Denominador

Conte K1 a K4 como checagens do modo. Em K2, conte cada quebrador procurado como
checagem extra. Diga se K1 foi feita com dado ou marcada `taxa não medida`.
