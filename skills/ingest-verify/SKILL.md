---
origin: native
status: active
kind: skill-proc
resolver-status: exposed
name: ingest-verify
skill: ingest-verify
version: 2.10
type: skill
updated: 2026-12-24
trigger: "@ingest-verify [path] or post-pipeline gate or verify agent"
tags: [verification, ingest, quality-gate, completeness, post-ingest]
model-profile: economy
description: "Use when: @ingest-verify [path] ou gate pós-pipeline — valida COMPLETENESS de source page já ingerida (frontmatter, wikilinks, tese central, manifest, seções). Pontuação de candidato antes do ingest é `triage-classification`."
reads:
  - 03-RESOURCES/sources/
  - 02-AREAS/concurso/sources/
  - 02-AREAS/fiap/sources/
  - 03-RESOURCES/concepts/
writes: []
triggers:
  positive:
    - "@ingest-verify [path]"
    - "pós-ingest de source page"
    - "gate pós-pipeline"
    - "verificar ingest"
  negative:
    - "pré-ingest"
    - "triagem de candidatos (triage-classification)"
    - "dedup de clippings (pre-ingest-dedup)"
consumes: ["source-page", "manifest"]
tools: []
references:
verifier: ["Require todos os checks de completeness rodados (frontmatter, wikilinks, tese, manifest) e findings reportados com evidência."]
human_gate: false
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---



# Skill: Ingest Verify

## Propósito

Valida completeness de source pages recém-ingestadas. Detecta: frontmatter incompleto, wikilinks quebrados, stubs sem tese central, ausência no manifest, seções obrigatórias faltando, concept absorption pendente, reflection missing.

Tipo: **Verification skill** — garante que ingest não termina com pages quebradas ou vazias.

## Condições de Ativação

- Após qualquer ingest de source page (individual ou em batch)
- Antes de marcar pipeline como CONCLUÍDO
- `@ingest-verify [caminho_ou_glob]` ou "verifica ingest"

## Passo 0 — Judge determinístico (obrigatório, antes de qualquer verificação por modelo)

```bash
python3 04-SYSTEM/scripts/judge-ingest.py --scan 03-RESOURCES/sources --quiet
python3 04-SYSTEM/scripts/judge-ingest.py --scan 02-AREAS/fiap/sources --quiet
```

A segunda linha cobre as páginas FIAP (`02-AREAS/fiap/sources/`), que o ingest de apostila grava lá. Ela sai com exit ≠ 0 enquanto o passivo legado existir (5 FAIL hard `campos-minimos`, sem `type`, em 2026-10-28): para fase nova, rode o judge só sobre o glob da fase (`fiap-fase-NN-*.md`), como em `ingest-fiap-batch` passo 5.

Regras em ingest-rulebook — **fonte única**. Exit 0 = nenhum FAIL hard.

Por que primeiro: custa zero token e pega a classe que mais reincidiu (título duplicado do
`generate_resumo()`, 14 ocorrências antes do gate). Sem parada determinística, o agente encerra
por "sensação" e a classe volta.

**Se reprovar:** devolver o arquivo a quem o produziu **e** verificar se a regra já existe no rulebook. Classe
nova → proponha no relatório a regra e o check; eles entram no rulebook antes do reparo, que é de quem produziu. Reparar sem gatear foi
exatamente o que produziu as 14 reincidências.

**Revisor ≠ produtor:** quem revisa lê o rulebook e o output, nunca o raciocínio de quem
produziu — verifier que herda o contexto do worker é loop disfarçado de gate. Ver
graph-engineering.

## Checks

**C1 — Frontmatter completo.** Campos obrigatórios: `title`, `type`, `created`, `updated`, `tags`.

**C1.5 — Sem frontmatter embutido (F6 W1 2026-08-03).** Nenhum bloco `^---\s*\n(?:title|type|created|updated|tags):` no corpo após o 1º frontmatter (YAML do clipping colado pelo ingest). FAIL se houver — família second-frontmatter, 458 ocorrências históricas (errors.md).

**C2 — Wikilinks resolvem.** Extrair todos `link` e verificar existência. Sempre fazer fallback por basename (stem lookup) antes de reportar broken — Obsidian resolve por basename, não path completo. >5% quebrados → FAIL; nenhum link medido → null.
```bash
# Um link por linha com `read`: no `for`, alias com espaço vira vários links falsos.
# `alvo`, não `path`: em zsh, `path` é o próprio PATH.
BROKEN=0; TOTAL=0
while IFS= read -r alvo; do
  TOTAL=$((TOTAL+1))
  [[ -f "$VAULT/$alvo.md" || -f "$VAULT/$alvo" ]] && continue
  # Fallback por basename, como o Obsidian resolve.
  [[ -n "$(find "$VAULT/03-RESOURCES" -type f -name "$(basename "$alvo").md" 2>/dev/null | head -1)" ]] || BROKEN=$((BROKEN+1))
done < <(find "$SOURCES_DIR" -maxdepth 1 -name '*.md' -exec grep -hoE '\[\[03-RESOURCES/(concepts|entities)/[^]]+\]\]' {} + \
  | sed -E 's/^\[\[//; s/\]\]$//; s/\\?[|#].*$//; s/\.md$//')
# Sem link não há porcentagem: 0/0 é "não medido", nunca OK.
if [[ $TOTAL -eq 0 ]]; then echo "C2 null: nenhum link medido"
elif [[ $((BROKEN*100)) -gt $((TOTAL*5)) ]]; then echo "C2 FAIL: $BROKEN/$TOTAL"
else echo "C2 OK: $BROKEN/$TOTAL"; fi
```

**C3 — Tese central presente.** Ao menos 1 parágrafo explicando o que a fonte afirma. Deve NÃO começar com metadata do Clipping (`author:`, `source:`, `published:`, `---`) — se começar → FAIL.
```bash
TESE_CONTENT=$(grep -i -A2 "^## Tese Central" "$arquivo" | tail -1)
echo "$TESE_CONTENT" | grep -qE "^(author:|source:|published:|original_title:|---|title:|type:|created:|updated:|tags:)" \
  && echo "C3 FAIL: Tese Central contains Clipping metadata, not content"
```

**C4 — Manifest entry existe.** Source page registrada em `.raw/.manifest.json`.

**C5 — Seções obrigatórias.** Pelo menos 1 heading `##` + pelo menos 1 wikilink `...`. Sem `##` → FAIL. Sem wikilink → WARN.

**C6 — Concept Absorption (F2.5)** `[bash]`. Source pages não devem só linkar concepts — devem ter atualizado os concepts com nova evidência. Só válido para ingests pós-2026-06-18.
```bash
C6=OK
while IFS= read -r concept; do
  CF="$VAULT/03-RESOURCES/concepts/${concept}.md"
  [[ -f "$CF" ]] && ! grep -qF "$(basename "$arquivo" .md)" "$CF" && { echo "C6 WARN: concept $concept não absorveu source"; C6=WARN; }
done < <(grep -oE '\[\[03-RESOURCES/concepts/[^]|#]+' "$arquivo" | sed -E 's/^\[\[03-RESOURCES\/concepts\///; s/\\$//; s/\.md$//' | sort -u)
echo "C6 $C6"
```

**C7 — Personal Reflection (F2.9)** `[bash]`. Sources com `reflect: true` devem ter `## Minha Síntese` cobrindo: o que muda no mental model, conexão com trabalho, próximo passo. Aceita DOIS formatos: estruturado (bold labels) OU prosa (≥2 linhas ou ≥25 palavras). Gate binário v2.1 = `reflect: true` (não tier "Score A"). SKIP para FIAP.
```bash
REFLECT=$(grep -m1 '^reflect:' "$arquivo" | awk '{print $2}')
if [[ "$REFLECT" == "true" ]]; then
  if grep -q "^## Minha Síntese" "$arquivo"; then
    if grep -q "^\*\*O que muda" "$arquivo" && grep -q "^\*\*Conexão pessoal" "$arquivo" && grep -q "^\*\*Próximo passo" "$arquivo"; then
      echo "C7 OK (structured)"
    else
      # Seção inteira, até o próximo `## `. Um parágrafo markdown é 1 linha física: contar palavras também.
      SINTESE=$(awk '/^## Minha Síntese/{s=1;next} /^## /{s=0} s&&NF' "$arquivo")
      LC=$(printf '%s\n' "$SINTESE" | grep -c .); WC=$(printf '%s' "$SINTESE" | wc -w)
      [[ $LC -ge 2 || $WC -ge 25 ]] && echo "C7 OK (prose)" || echo "C7 WARN: Minha Síntese incompleta"
    fi
  else echo "C7 FAIL: reflect:true sem seção Minha Síntese"; fi
else echo "C7 SKIP: reflect != true"; fi
```

**C8 — Batch Link Integrity (pós-batch)** `[bash]`. C2 verifica por arquivo; C8 verifica o batch inteiro. Se >5% dos links do batch não resolvem → FAIL. Abortar pipeline e reparar antes do commit. (Mesma lógica bash do C2 rodada sobre `$BATCH_SOURCES`.)

**C8b — Wikilink points to directory, not file** `[bash]`. `_index.md` é resolvível no Obsidian — só WARN se nem arquivo nem `_index.md` existem.
```bash
C8B=OK
while IFS= read -r link; do
  [[ -f "$VAULT/${link}.md" || -f "$VAULT/${link}" || -f "$VAULT/${link}/_index.md" ]] && continue
  found=$(find "$VAULT" -iname "$(basename "$link").md" -type f 2>/dev/null | head -1)
  [[ -z "$found" ]] && { echo "C8b WARN: '$link' resolves to neither file nor _index.md"; C8B=WARN; }
done < <(grep -oE '\[\[[^]|#]+' "$arquivo" | sed -E 's/^\[\[//; s/\\$//; s/\.md$//' | sort -u)
echo "C8b $C8B"
```

**C9 — Placeholder Detection** `[bash]`. C7 verifica presença; C9 detecta placeholder ("A ser analisado", "TODO", "TBD") e campos curtos demais (<3 palavras). Calibração: batch AI → placeholder é FAIL válido; batch programático → placeholder é WARN esperado (dívida técnica, ver [calibração de batch](reference/02-batch-calibration.md)).
```bash
# Palavras de um campo: o texto pode vir na mesma linha do rótulo ou nas seguintes.
campo() { awk -v k="**$1" '/^\*\*/{on=(index($0,k)==1); if(on) sub(/^\*\*[^*]+\*\*:?/,"")} /^## /{on=0} on' "$arquivo" | wc -w | tr -d ' '; }
if [[ "$REFLECT" == "true" ]] && grep -q "^## Minha Síntese" "$arquivo"; then
  C9=OK
  awk '/^## Minha Síntese/{s=1;next} /^## /{s=0} s' "$arquivo" | grep -qE "(A ser analisado|A ser conectado|placeholder|TODO|TBD)" && { echo "C9 FAIL: placeholder (WARN se o batch for programático)"; C9=FAIL; }
  # Só o formato estruturado tem campos; em prosa a conta daria 0 e WARN falso.
  if grep -q "^\*\*O que muda" "$arquivo"; then
    OQM=$(campo "O que muda"); CP=$(campo "Conexão pessoal"); PP=$(campo "Próximo passo")
    [[ $OQM -lt 3 || $CP -lt 3 || $PP -lt 3 ]] && { echo "C9 WARN: campos curtos (OQM=$OQM CP=$CP PP=$PP)"; [[ $C9 == OK ]] && C9=WARN; }
  fi
  echo "C9 $C9"
fi
```

**C9b — Source page depth vs original clipping** `[bash]`. Se page < 5% do original → WARN (possível stub thin). Não FAIL — boilerplate varia.
```bash
OS=$(wc -c < "$original_clipping" 2>/dev/null || echo 0); PS=$(wc -c < "$arquivo")
[[ "$OS" -gt 0 ]] && python3 -c "print('C9b WARN: thin' if $PS/$OS<0.05 else 'C9b OK')"
```

**C10 — Categoria correta** `[bash]`. Source pages devem estar no diretório correto. Papers de "fiscal policy"/"tributação de algoritmos" não são "concurso".
```bash
KW="CESPE|CEBRASPE|FGV|FCC|SEFAZ|servidor público|carreira pública|concurso"
if echo "$arquivo" | grep -qE '02-AREAS/concurso/sources/'; then
  grep -qiE "$KW" "$arquivo" && echo "C10 OK" || echo "C10 WARN: em concurso/ sem keywords — possível miscategorização"
else echo "C10 SKIP"; fi
```

**C11 — Evidence Boundary / Anti-drift** `[bash+Haiku]`. Gate ativo: toda claim de alta consequência (número, lei, preço, data, autoria, causal forte) numa source page exige lastro na fonte bruta OU rebaixa para `[hyp]`/`[não-verificado]`. Forward-only — nunca FAIL, nunca retroage. Liga a [cite-or-flag](../cite-or-flag/SKILL.md).
```bash
RAW=$(find .raw -maxdepth 2 -name "*$SOURCE_SLUG*" 2>/dev/null | head -1)
C11=OK
# Sem fonte bruta não há com que comparar: é "não medido", não OK.
[[ -z "$RAW" ]] && { echo "C11 null: fonte bruta não achada, lastro não medido"; C11=null; }
# Sem `grep -n`: o número da linha entraria na conta como se fosse claim.
[[ -n "$RAW" ]] && while IFS= read -r claim; do
  grep -qF -- "$claim" "$RAW" || { echo "C11 WARN: [obs] '$claim' sem lastro → rebaixar tag"; C11=WARN; }
done < <(grep -E '\[obs\]' "$arquivo" | grep -oE 'art\.[ ]?[0-9]+|R\$[ ]?[0-9]+([.,][0-9]+)*|[0-9]+([.,][0-9]+)*' | sort -u)
grep -niE '\b(causa|garante|prova que|sempre resulta em|comprova)\b' "$arquivo" | grep -vE '\[(obs|interp|hyp)\]|não-verificado' && { echo "C11 WARN: claim causal sem tag epistêmica"; C11=WARN; }
echo "C11 $C11"
```

## Protocolo de Execução

1. Passo 1 (bash, 0 tokens): checks C1, C1.5, C2, C4 a C10 e o grep de C11; em lote, C8 roda uma vez sobre o batch.
2. Passo 2 (Haiku): C3, tese central, só se C4 não falhou, e o julgamento de C11 sobre o que o grep apontou.
3. Passo 3 (Haiku): compilar o relatório com veredicto APROVADO, AVISO ou REJEITAR. O bash do C9 não conhece o tipo de batch: em batch programático, registre o placeholder como WARN.

Se precisar decidir qual modelo roda cada etapa, leia [modelo por etapa](reference/06-modelo-por-etapa.md).

Formato do relatório e regra de veredicto: §Relatório.

## Restrições

- Só reporte. O arquivo verificado fica como está: revisor que conserta deixa de ser revisor
- C3 stub: WARN, nunca FAIL — stub pode ser intencional

**Critério de sucesso:** checks executados com evidência (OK, WARN ou FAIL) e relatório de verificação com veredicto entregue.

## Completion

- [ ] Checks C1–C11 executados com evidência (PASS / WARN / FAIL)
- [ ] Source pages com ratio < 5% (stub): flag WARN
- [ ] Wikilinks apontando para diretórios sem `_index.md`: flag WARN
- [ ] Categoria correta verificada (C10): keywords match contexto
- [ ] Relatório de verificação entregue

## Relatório

```
=== INGEST-VERIFY | <timestamp> ===
Arquivo: <path>

CHECKS:
  C1  Frontmatter:   OK | FAIL
  C1.5 Fm embutido:  OK | FAIL
  C2  Wikilinks:     OK | FAIL: dead links | null: nenhum link medido
  C3  Tese central:  OK | WARN: STUB | FAIL: EMPTY
  C4  Manifest:      OK | FAIL
  C5  Seções:        OK | WARN: sem wikilink | FAIL: sem ##
  C6  Absorption:    OK | WARN: N concepts sem evidência
  C7  Reflection:    OK | WARN | FAIL | SKIP
  C8  Batch links:   OK | FAIL: >5% quebrados
  C8b Directory link: OK | WARN
  C9  Placeholder:   OK | WARN | FAIL: placeholder em batch AI
  C9b Depth ratio:   OK | WARN: < 5% do original
  C10 Categoria:     OK | WARN | SKIP
  C11 Evidence:      OK | WARN (forward-only) | null: sem fonte bruta

VEREDICTO: APROVADO | AVISO (X avisos) | REJEITAR (Y erros)
```

- `APROVADO`: nenhum FAIL e nenhum caso de `AVISO`. WARN de C7, C9 (campos curtos), C9b, C10 e C11 é permitido e fica listado
- `AVISO`: C3=STUB, C5 sem wikilinks, C6 absorption pendente, WARN em C8b, ou placeholder do C9 em batch programático
- null não é OK nem FAIL: liste em "não medido" ao lado do veredicto
- `REJEITAR`: qualquer FAIL em C1, C1.5, C2, C4, C5, C7, C8, C9, ou C3=EMPTY

## Failure modes

- **Stub acceptance**: aceitar page < 5% do original como completa → WARN, possível stub
- **Directory link**: wikilink aponta para diretório sem `_index.md` → WARN
- **Miscategorization**: paper de computational finance categorizado como "concurso" por keyword "fiscal" → C10 verifica contexto, não só keyword

## Ver Também

- `drift-review`, modo RESOLVER ([check-resolvable](../drift-review/check-resolvable.md)) — agentes e skills no disco vs registro
- **content-design** ([content-design](../content-design/SKILL.md)) — este skill valida *presença* (completeness); content-design valida *estrutura* (front-load, 1 ideia/frase). Aplicar antes de salvar: veredito/tese na linha 1.
- Histórico → `git log` deste arquivo

## Referências

`kind: reference` — carregue o arquivo antes de executar o que depende dele.

- [loose-file-categorization](loose-file-categorization.md) — cascata de categorizacao de arquivo solto
- [batch-enrichment-pipeline](batch-enrichment-pipeline.md) — pipeline de enriquecimento em lote

## Quando NÃO usar

- Auditar wikilinks globais do vault inteiro → `python3 04-SYSTEM/scripts/check-links.py`
- Auditar agentes/skills registrados → `drift-review`, modo RESOLVER
- Detectar evaporação conceitual temporal (concept stale >30d) → workflow `vault-reconcile-semanal`; arquivo ausente do disco → modo EVAPORATION de `vault-reconciliation`
- Dúvida de DEDUPLICAÇÃO — decidir se um clipping é duplicado/quasi-duplicado antes do ingest → usar [pre-ingest-dedup](../pre-ingest-dedup/SKILL.md).
- Clipping já processado pelo pipeline (pós-ingest) — verificação do clipping em si é outra rota; este skill audita source pages recém-ingestadas, não o clipping bruto.

Diferente de `triage-classification` (pontuação de candidato a ingest antes de entrar), ingest-verify valida página já ingerida. Pré-ingest e dedup de clippings (pre-ingest-dedup) também ficam fora.

