---
origin: native
type: skill
status: active
version: "1.0.0"
kind: skill-proc
resolver-status: exposed
name: bakeoff
skill: bakeoff
description: "Use when: bake-off — objetivo definido com alternativas ainda não desenvolvidas: 2 a 3 candidatos independentes em contexto isolado, juiz independente, síntese da base mais forte. Gerar leque sem desenvolver é brainstorm; julgar opções prontas é council."
triggers:
  positive:
    - "/bakeoff"
    - "bake-off dessa abordagem"
    - "desenvolve 2 ou 3 alternativas independentes e escolhe a melhor"
    - "desenvolve soluções concorrentes antes de decidir"
  negative:
    - "gerar leque de opções sem desenvolver (brainstorm)"
    - "julgar opções já prontas ou deliberar perspectivas (council)"
    - "validar se a ideia vale investir (grill-me MODO OFFICE-HOURS)"
updated: 2026-12-22
effort: high
trigger: "/bakeoff"
reads: []
writes:
  - 06-GENERATED/reports/
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "rascunho forge haiku; aguarda shield; fixes shield aplicados por forge"
---
> Adaptado de `EveryInc/compound-engineering-plugin` → `skills/ce-bakeoff` (commit ee46dde, 2026-11-15, MIT).

## Propósito

Bake-off escolhe entre abordagens que ainda não existem. Desenvolver 2 a 3
candidatos independentes evita ancorar na primeira ideia. Um juízo separado e
uma verificação contra o brief impedem que a escolha vire voto ou opinião.

## Condições de Ativação

Ative quando **todas** valem:

- Há um objetivo definido e restrições claras.
- As alternativas existem em forma de ideia, mas não foram desenvolvidas.
- A escolha tem custo real (arquitetura, desenho de mecanismo, abordagem de
  pesquisa) e vale o custo de 3 candidatos mais um juiz.

Se a decisão já foi tomada, não reabra: devolva a restrição, sem criar
alternativas falsas.

## Quando NÃO usar

- Gerar um leque de opções divergentes sem desenvolver nenhuma → `brainstorm`.
- Julgar opções já desenvolvidas, ou deliberar perspectivas → `council`.
- Decidir se a ideia merece investimento → `grill-me` MODO OFFICE-HOURS.
- Protótipo descartável de UI ou estado para responder pergunta de desenho →
  `prototype`.
- Afirmação de runtime (latência, custo, throughput) → [measured-optimize](../measured-optimize/SKILL.md).
  Bake-off não prova performance; só aponta o experimento necessário.
- Escolha rotineira, reversível, de baixo custo → decida direto.

## Perfil de modelo

- **Coordenador:** perfil orquestrador. Faz enquadramento, síntese, verificação
  e a comparação própria. Não delega o julgamento final.
- **Candidatos:** perfil executor barato, em contexto fresco. Produzem
  esboço, não código de produção.
- **Juiz:** perfil de leitura crítica em modo juízo (`shield`, sem checklist PASS/FAIL).

Modelo vem da policy model-routing; `effort:` do frontmatter é só sugestão.

## Protocolo de Execução

1. **Enquadrar o brief.** Escreva objetivo, restrições, decisões já tomadas,
   fontes apontadas, fidelidade do artefato (brief, esboço ou pseudocódigo) e
   critérios de comparação, orçamento (lançamentos, tempo) e corte. Critério pronto: os critérios estão escritos antes
   de qualquer candidato existir. Critério privado ou trocado depois não conta.
2. **Checar se cabe bake-off.** Se a tarefa cai numa das exclusões acima,
   pare e indique a skill certa. Critério pronto: a exclusão foi checada e
   registrada em uma linha.
3. **Lançar 3 candidatos em paralelo.** Use a tool Agent: `scout` para
   pesquisa, `forge` para esboço. Todos recebem o mesmo brief. Nenhum vê os
   outros nem a preferência do coordenador. Peça um esboço com mecanismo
   distintivo, evidência, premissas, trade-offs e alternativas rejeitadas.
   Critério pronto: 3 lançamentos registrados, cada um com o mesmo brief registrado.
4. **Recuperar no máximo uma vez.** Se uma dimensão decisiva ficou sem
   exploração, lance um candidato extra dirigido a ela, sem ver os irmãos.
   Critério pronto: no máximo 4 lançamentos no total, contados como lançamentos
   reais.
5. **Contar candidatos utilizáveis.** Leia cada retorno completo. Trate o
   retorno como claim até confirmar que o artefato existe e está no formato
   pedido. Critério pronto: número de utilizáveis anotado. Menos de 2 →
   resultado `incompleto`; pare aqui.
6. **Obter juízo independente.** Lance `shield` em modo juízo (premissas e fato vs suposição, sem checklist PASS/FAIL). Dê o
   brief, os critérios, os candidatos com rótulos neutros (A, B, C) e as
   fontes. Não dê o ranking nem sua opinião. Peça: premissas cuja falha mudaria
   a viabilidade ou a escolha, e separação entre fato com fonte e suposição.
   Critério pronto: retorno do juiz recebido com premissas listadas. Juiz não
   disponível em contexto fresco → `incompleto`, nunca autoavaliação.
7. **Comparar por evidência.** Faça sua própria comparação contra os critérios.
   Divergência material com o juiz se resolve lendo a fonte, não contando
   votos. Violação de restrição dura elimina o candidato; nota subjetiva não compensa. Critério pronto: cada divergência material tem razão registrada.
8. **Sintetizar a base mais forte.** Escolha uma base viável. Incorpore
   contribuições de outros candidatos só se o resultado continuar coerente.
   Registre a origem de cada contribuição. Critério pronto: a síntese cabe no
   brief e cada rejeição tem motivo.
9. **Verificar o artefato final.** Procure um contraexemplo concreto que quebre
   uma garantia exigida: percorra um caso real, mostre o passo decisivo e o
   resultado. Para cada premissa decisiva, aponte evidência realmente inspecionada
   nesta execução. Critério pronto: contraexemplo testado e premissas decisivas
   com evidência. Premissa decisiva sem evidência → `não-resolvido`, com a
   dependência nomeada.
10. **Retornar.** Entregue o resultado no chat. Grave em
    `06-GENERATED/reports/` só se o pedido exigir registro. Critério pronto:
    resultado, comparação, razão decisiva, rejeições e limites entregues ao
    consumidor.

## Artefatos de Saída

- Resultado: `selecionado`, `não-resolvido` ou `incompleto`.
- Comparação real entre os candidatos utilizáveis, não só rótulos ou placar.
- Razão decisiva e contribuições incorporadas, com origem.
- Rejeições com motivo.
- Verificação feita: contraexemplo testado e fontes inspecionadas.
- Premissas sem evidência e experimentos que faltam.
- Lançamentos reais, dropouts e limites de orçamento.

Registro retido em `06-GENERATED/reports/` só com pedido explícito.

## Completion

- [ ] Critérios escritos antes da geração.
- [ ] Pelo menos 2 candidatos utilizáveis; senão o resultado é `incompleto`.
- [ ] Juízo independente recebido, de contexto fresco.
- [ ] Comparação própria feita e divergências resolvidas por evidência.
- [ ] Verificação com contraexemplo concreto e premissas decisivas com fonte.
- [ ] Resultado, comparação e rejeições entregues ao consumidor.

## Failure modes

- **Candidatos convergem no mesmo mecanismo.** Sintoma: esboços parecidos
  com outro rótulo. Defesa: inspecione o mecanismo, não o título. Se a dimensão
  decisiva não foi explorada, use a única recuperação. Não reinicie o campo.
- **Juiz no mesmo contexto do coordenador.** Sintoma: "juízo" sem lançamento
  real. Defesa: sem contexto fresco, resultado `incompleto`. Nunca faça
  autoavaliação como se fosse juízo.
- **Critério trocado depois de ver candidatos.** Sintoma: os critérios mudam
  para favorecer uma entrada. Defesa: critérios ficam fixos no passo 1.
  Mudança legítima exige reabrir o brief e refazer os passos 3 a 6.
- **Vencedor sem contraexemplo.** Sintoma: "verificado" sem caso concreto.
  Defesa: no passo 9, mostre o caso e o resultado. Ausência de contraexemplo
  não é prova.

## Restrições

- Um contexto produz um candidato. Vários no mesmo contexto ancoram um no outro,
  por mais que o texto diga o contrário.
- `selecionado` exige juízo independente (passo 6) e verificação (passo 9).
- O artefato é esboço. Código de produção, publicação e envio a destinatário novo
  ficam com o chamador, que decide se adota.
