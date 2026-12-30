---
status: active
parent: "[ingest-verify](../SKILL.md)"
kind: reference
name: ingest-verify-02-batch-calibration
type: skill-reference
updated: 2026-12-24
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---

> Seção fatiada de [ingest-verify](../SKILL.md). Carregar sob demanda: calibração batch programático vs AI ingest, large batch patterns.

## Batch programático vs AI ingest — F2.9 calibration (2026-06-28)

**Padrão**: batch ingest por script (zero AI calls) produz F2.9 Minha
Síntese como placeholder ("A ser analisado em revisão manual") em ~70% das
`reflect: true` pages. Isto é **dívida técnica esperada**, não defeito.

**Calibração do C9**:
- Batch AI (subagentes): C9 FAIL em placeholder é válido — AI deveria gerar reflection
- Batch programático: C9 WARN em placeholder é o correto — placeholder é esperado,
  precisa de pass posterior com AI ou revisão manual seletiva

**Check**: se >60% das `reflect: true` pages têm placeholder E o batch foi processado
por script (zero AI), reportar como "dívida técnica esperada" não como
"batch com defeito sistêmico".

When a batch ingest produces source pages with many unresolved wikilinks pointing
to non-existent concepts/entities, the fix is NOT to remove the links — it's to
CREATE the missing concepts/entities. This is the primary mechanism by which the
vault knowledge graph grows.

**Pattern**:
1. After ingest, run wikilink resolution check (C2) across all new source pages
2. Collect all unresolved links, grouped by target path
3. Sort by frequency (concepts linked by 3+ sources = high priority)
4. Create each missing concept/entity with:
   - Frontmatter (title, type, created, updated, tags)
   - Definition (1-2 sentences)
   - Key points or patterns
   - `## Evidências` section linking back to source pages
   - `## Links` section with cross-references
5. Re-run resolution check — should be near 100%

**Session result**: 18 source pages → 80 wikilinks → 40 unresolved (50%) →
created 24 concepts/entities → 134/134 resolved (100%).

**Pitfall**: don't create stub concepts with only a definition and no evidence.
Each concept should link back to at least 1 source page that provides evidence.
A concept with zero backlinks is an orphan — it exists but has no foundation.

## Old patterns (runtime aposentado, só histórico)

Não execute. Os dois padrões abaixo gravavam source page, manifest e archive por
script próprio ou por subagente. Hoje só os writers do pipeline fazem isso
(pipeline-drain, `f2-materialize.py`);
subagente devolve proposta.

- **Lote >100 por script (2026-06-28):** 722 arquivos em 1,2 s, 0 erros. A lição que
  segue valendo: conferir se cada arquivo ainda existe antes de processar e gerar
  wikilink só de mapa verificado contra o vault.
- **Archive aprovado, 5 a 20 arquivos por subagente (2026-07-06):** síntese mais rica
  que a do script. A lição que segue valendo: verificar antes se já foi ingerido,
  deduplicar depois e terminar com zero órfãos.
