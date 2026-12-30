---
origin: native
type: skill
status: active
kind: skill-proc
resolver-status: exposed
name: connection-finder
description: "Use when: varrer fontes dos últimos 7 dias contra o vault · procurar conexões cross-domain e contradições · wikilinks de alta confiança nos dois sentidos, após 5+ fontes ou na fase F2 da revisao-semanal. MODO SWEEP: varrer contradições / reconciliar claims contraditórias. Agregar receipts é `report-synthesis`."
skill: connection-finder
version: 2.4
schedule: "sábado 5h (fase F2 de revisao-semanal)"
scheduler_task: revisao-semanal
tags: [routine, connections, cross-link, compounding]
sources:
  - CyrilXBT Connection Finder
  - DamiDefi JARVIS
updated: 2026-12-22
reads:
  - 06-GENERATED/reports/connections/
  - 03-RESOURCES/sources/
  - 03-RESOURCES/concepts/
  - 03-RESOURCES/entities/
writes:
  - 06-GENERATED/reports/connections/
  - 04-SYSTEM/system/state/context/hot.md
triggers:
  positive:
    - "@connection-finder"
    - "find connections"
    - "pós-ingest de 5+ fontes"
    - "revisao-semanal F2 (sábado 5h)"
    - "varrer contradições / reconciliar claims contraditórias (MODO SWEEP)"
  negative:
    - "varredura já feita no ciclo"
    - "fonte sem ## Tese"
    - "busca dirigida por tema conhecido"
consumes: ["sources-recentes", "concepts", "entities"]
tools: ["bash"]
references: []
verifier: ["Require wikilinks de alta confiança aplicados bidirecionalmente e contradições reportadas."]
human_gate: false
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. Nenhuma mudança de texto. Um revisor só."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---

# Connection Finder

Scan sources from last 7 days vs entire vault. Surface connections humans wouldn't see.

---

## Trigger

- Scheduled: sábado 5h, fase F2 de revisao-semanal
- Manual e pós-ingest (5+ fontes): ver `triggers.positive` no frontmatter

---

## Execution

1. Coletar fontes recentes com `## Tese` e uma amostra aleatória do vault antigo.
2. Extrair temas das fontes recentes e casar com o vault antigo por overlap de tags.
3. Classificar as conexões e gerar o relatório, com no máximo 10.
4. Reparar links quebrados e criar stubs quando necessário.
5. Atualizar o hot cache e aplicar wikilinks só em alta confiança.

### 1. Collect recent sources

Usar `recent-sources.py` (`04-SYSTEM/scripts/recent-sources.py`), não grep por `^ingested:`: schema 2 não grava `ingested:` (usa `created:`), e o grep zera a janela. Mtime também não serve (reseta em checkout/sync).

```bash
cd $VAULT_DIR
python3 04-SYSTEM/scripts/recent-sources.py --list > /tmp/recent_sources_all.txt

# Tese-filter: source sem `## Tese` = stub/thin → polui pool com falsa convergência.
# Só entram no pool os que têm síntese central.
while read f; do grep -q "^## Tese" "$f" && echo "$f"; done < /tmp/recent_sources_all.txt > /tmp/recent_sources.txt
RECENT_COUNT=$(wc -l < /tmp/recent_sources.txt | tr -d ' ')
DROPPED=$(( $(wc -l < /tmp/recent_sources_all.txt) - RECENT_COUNT ))
[ "$DROPPED" -gt 0 ] && echo "Tese-filter: $DROPPED sources sem ## Tese excluídos do pool"
```

Janela e data de entrada vêm do script (`--days` default 7, `--today` default `CYCLE_SLOT_DATE`).

0 sources -> stop. Report "No new sources this week."

### 2. Collect older vault content

Pool = top-30 por overlap de tags com os recentes (determinístico) + 20 aleatórios (serendipidade cross-domain) + 30 concepts. Sorteio puro gastava token classificando pares sem relação; o pré-filtro por tag é bash e barato.

```bash
# Portable random sample (gshuf > shuf > sort -R — shuf absent on macOS, L05)
rnd() { if command -v gshuf >/dev/null 2>&1; then gshuf; elif command -v shuf >/dev/null 2>&1; then shuf; else sort -R; fi; }

# Tags dos recentes → set de interesse
TAGS_RECENT=$(for f in $(cat /tmp/recent_sources.txt); do grep "^tags:" "$f"; done \
  | grep -oE '[a-z0-9-]+' | sort -u)

# Candidatos antigos, ranqueados por Nº de tags em comum com o set recente (determinístico)
: > /tmp/old_sources_ranked.txt
for f in $(find 03-RESOURCES/sources/ -name "*.md" | grep -vF -f /tmp/recent_sources.txt); do
  t=$(grep "^tags:" "$f" | grep -oE '[a-z0-9-]+' | sort -u)
  overlap=$(comm -12 <(echo "$TAGS_RECENT") <(echo "$t") | wc -l | tr -d ' ')
  [ "$overlap" -gt 0 ] && echo "$overlap $f"
done | sort -rn | head -30 | awk '{print $2}' > /tmp/old_sources_ranked.txt

# Top-30 por overlap + 20 aleatórios + 30 concepts
cat /tmp/old_sources_ranked.txt > /tmp/old_sources.txt
find 03-RESOURCES/sources/ -name "*.md" | grep -vF -f /tmp/recent_sources.txt \
  | grep -vF -f /tmp/old_sources_ranked.txt | rnd | head -20 >> /tmp/old_sources.txt
find 03-RESOURCES/concepts/ -name "*.md" | rnd | head -30 >> /tmp/old_sources.txt
```

0 overlap em todos os candidatos (tags recentes sem histórico) → o pool cai 100%
para o aleatório (fail-open, não fail-empty).

### 3. Extract themes from each recent source

Ler frontmatter (tags) + primeiras 20 linhas. Extrair: tese central (1 frase), domínio (agent-systems, pkm, ml-research, etc.), entidades-chave.

### 4. Match against older vault

For each recent source, find 2-3 older items with:
- Overlapping tags but **different** domain
- Complementary or contradictory thesis
- Same entity referenced in different context
- Same numerical claim with different magnitude

**Theme clustering shortcut:** com >50 fontes recentes, conte as tags e foque no top 3-5 clusters. Cluster com 3+ fontes convergindo no mesmo insight = Pattern 3+ candidate.

```bash
grep -h "^tags:" $(cat /tmp/recent_sources.txt) 2>/dev/null | \
  sed 's/tags: *\[//;s/\]//' | tr ',' '\n' | \
  sed 's/^ *//;s/ *$//' | sort | uniq -c | sort -rn | head -20
```

**Tese extraction for top clusters:** para cada cluster, leia `## Tese central` de 10-15 fontes:

```bash
grep -l "TAG_NAME" $(cat /tmp/recent_sources.txt) | while read f; do
  echo "=== $(basename $f) ==="
  grep -A2 "^## Tese" "$f" | head -3
done
```

### 5. Classify connections

| Type | Criteria | Value |
|------|----------|-------|
| **Cross-domain** | Different areas, shared insight | HIGH |
| **Contradiction** | Same claim, opposite conclusions | HIGH |
| **Pattern 3+** | 3+ sources converge on same point | HIGH |
| **Q&A** | Older source asks question, recent answers | MEDIUM |
| **Evolution** | Same idea, updated version | MEDIUM |

Only **non-obvious** connections qualify. Same tags + similar thesis = obvious = skip.

### 6. Generate output

Output: `06-GENERATED/reports/connections/YYYY-MM-DD-connections.md`

```markdown
# Non-Obvious Connections of the Week

## Cross-domain
source-A <-> source-B
**Connection:** reason (2-3 sentences max)
**Action:** wikilink to create / concept to consolidate

## Contradictions
...

## Patterns 3+
...

## Suggestions
- Create concept-X — N sources converge
- Consolidate source-A + source-B
- Investigate contradiction X vs Y
```

### 7. Link Repair

Repare antes de sugerir conexões. Script: `04-SYSTEM/scripts/repair_links.py` (scan, basename match, criação de stubs, verificação). Rodar após batches de ingest. Dry-run por default: ler a lista antes de aplicar.

```bash
python3 04-SYSTEM/scripts/repair_links.py           # lista o que faria
python3 04-SYSTEM/scripts/repair_links.py --write   # aplica
# Output: stdout com links reparados, stubs criados, % resolução
```

Lote pequeno usa o mesmo script. Não reescreva source com `sed`: casar só pelo basename troca o link errado sem prévia.

### 8. Update hot cache

Append to `04-SYSTEM/system/state/context/hot.md`:
```
## Connections YYYY-MM-DD | N connections found
**Top:** [most valuable connection in 1 line]
-> `YYYY-MM-DD-connections`
```

### 9. Apply wikilinks

**High confidence** (pattern 3+ or Q&A):
- Add bidirectional wikilink in `## Relations` of involved sources
- Confirm link resolves before adding

**Medium confidence**: only suggest in report. Do NOT edit sources.

---

## MODO SWEEP — reconciliar contradições

Absorvido de `contradiction-sweep` (aprovado 2026-12-06). O scan normal só sinaliza contradição; este modo a reconcilia ou a entrega para decisão humana. Não gera conexões novas.

**Ativação:** fase F2.7 da revisao-semanal quando o relatório de conexões trouxe **mais de 2 contradições**; também bi-weekly sábado 8h (após o scan), `@connection-finder sweep` ou "sweep contradictions". Corpus pequeno e estável, ou semana sem ingest: não rodar.

**Procedimento** (lê `06-GENERATED/reports/connections/`; escreve `06-GENERATED/reports/contradiction-sweep-YYYY-MM-DD.md`):

1. Coletar pares candidatos: relatórios de conexão com seção `## Contradi` (`grep -l "## Contradi" 06-GENERATED/reports/connections/*.md | tail -5`), concepts com >3 sources e sources do mesmo domínio publicadas com >30 dias de distância.
2. Classificar: factual, metodológica, temporal, perspectiva ou superseded.

| Tipo | Resolução |
|------|-----------|
| Factual | achar fonte primária, atualizar a defasada |
| Metodológica | documentar ambas com o contexto de cada uma |
| Temporal | marcador temporal, atualizar o concept |
| Perspectiva | síntese citando os dois pontos de vista |
| Superseded | marcar a antiga como superseded e linkar a nova |

3. Auto-resolver só **factual ou temporal** com confiança >=80% (ex.: claim de 2024 contrariado com evidência em 2026 → `[superseded YYYY-MM-DD]`). Hierarquia: paper > doc oficial > blog de especialista > rede social. Metodológica, perspectiva ou confiança <80% nunca se auto-resolvem.
4. Relatório: seções `Auto-Resolved` (fonte A, fonte B, resolução, confiança) e `Pending Human Decision` (fontes, opções A/B/C concretas, recomendação).
5. Se houver pendentes, acrescentar ao `hot.md`: `## Contradictions YYYY-MM-DD | N pending human decision` + link do relatório.

**Limites:** máx. 20 pares por sweep (>20 sugere problema sistêmico: sinalizar ao Nexus no relatório); nunca apagar nem sobrescrever conteúdo de source, só marcar/anotar; todo wikilink do relatório resolve.

**Failure modes:** auto-resolver metodológica; deletar source ao reconciliar; deixar pendente sem opções A/B/C.

---

## Constraints

- Max 10 connections per report (quality > quantity)
- If <3 real connections found, report <3. Never invent forced connections
- Do NOT modify sources without high confidence
- Cross-domain connections > same-domain (higher value)

---

Ver também: daily-brief

**Critério de sucesso:** wikilinks resolvem, sem conexão duplicada, cada conexão com ação concreta e no máximo 10 por relatório.

## Completion

Before finalizing report:
- [ ] Every `wikilink` resolves to existing file
- [ ] No duplicate connections (check previous report)
- [ ] Each connection has concrete action item
- [ ] Hot cache entry added
- [ ] Max 10 connections por relatório (qualidade sobre quantidade)
- [ ] Wikilinks bidirecionais aplicados apenas em alta confiança

## Failure modes

- **Fabricated connections**: inventar convergência com <2 sources concordando → mínimo 2 sources para convergência
- **Janela errada de "recentes"**: usar mtime (reseta em checkout/sync) ou grep de `ingested:` (ausente no schema 2) → use `recent-sources.py`
- **Over-linking**: adicionar wikilinks em média confiança → só alta confiança edita source page, média vai no relatório

---

## Passo de síntese (extend)

Após os steps 1-9, gere uma frase-síntese por cluster de conexões que cruza ≥2 domínios (consumida pela F3.8 de `report-synthesis`), cada uma apoiada em pelo menos 2 sources citadas. Não duplique o scanner: só adicione o exploit de síntese.

## Quando NÃO usar

- **Varredura recente já feita no ciclo** (semanal) — rodar de novo é duplicar. Pedido manual vale quando o scan do ciclo ainda não saiu.
- **Fonte sem síntese central (`## Tese`)** — stubs poluem o pool com falsa convergência; não incluir.
- **Exploit de síntese específico** — o scanner varre cross-domain; não duplicar a varredura para um único alvo.
- **Busca dirigida por tema conhecido** — para achar conexão específica, busca dirigida ganha da amostragem aleatória.

Disambiguation: `connection-finder` varre fontes recentes vs vault (síntese ampla); MODO SWEEP reconcilia contradições entre claims (o scan normal procura convergências e só sinaliza contradição); `daily-brief` resume o que mudou — finder conecta o que mudou ao que já existe.

---

report-synthesis só agrega receipts F1+F2 em relatório. Conexões não óbvias e padrões convergentes são o escopo desta skill. Varredura já feita no ciclo e busca dirigida por tema conhecido ficam fora.

## Changelog

- v2.4 (2026-12-13): coleta por `recent-sources.py --list` (data = `created:` em `ingest_schema: 2`, `ingested:` no legado). Pitfall: grep por `^ingested:` zera a janela desde outubro (schema 2 não tem o campo).
- v2.3 (2026-06-23): +Step 7 Link Repair (`scripts/repair_links.py`). Pitfall: criar stubs no path EXATO do wikilink, não no path "correto" do CATEGORY_MAP.
- v2.2 (2026-06-22): tese extraction para top clusters (grep `## Tese central`).
- v2.1 (2026-06-22): `ingested:` no lugar de `mtime -7`; fallback `gshuf||shuf||sort -R`.
- v2.0 (2026-05-25): formalizado; quality gate, trigger pós-ingest, regra de wikilink por confiança.
- v1.0 (2026-05-09): criado (CyrilXBT + DamiDefi).
