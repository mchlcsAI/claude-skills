---
name: f2-10-srs-register
kind: reference
type: skill
status: active
parent: "[ingest-proposal](../SKILL.md)"
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor. Script bash não executado."
---

# F2.10 SRS register (reflect: true only, manual)

> **Nenhum script executa este passo.** `pipeline-f2-run.py` não escreve no tracker, e a rotina srs-sources, que o populava (FASE 0), foi arquivada em 2026-11-12. O tracker segue vivo e é lido por `srs-update.py`.

Condição de uso: o humano marcou a página com `reflect: true` e quer revisão espaçada. Quem grava é o Nexus. O bloco é idempotente (append-only, dedup por slug).

```bash
TRACKER="07-QUEUE/kanban/trackers/srs-sources-tracker.md"
mkdir -p 07-QUEUE/kanban/trackers
# header é criado uma vez; se ausente, semear
[ -f "$TRACKER" ] || printf '%s\n' \
  '| Slug | Categoria | Score | Ingested | Ultima Revisão | Próxima Revisão | Intervalo | Nota | Sessões |' \
  '|------|-----------|-------|----------|----------------|-----------------|-----------|------|---------|' > "$TRACKER"

# por source reflect:true: intervalo inicial 7 dias
TODAY=$(date -I)
NEXT=$(date -I -v+7d 2>/dev/null || date -I -d "+7 days")
# evitar duplicata se slug já no tracker
grep -qF "| $SLUG |" "$TRACKER" || \
  echo "| $SLUG | $CATEGORIA | reflect | $TODAY | $TODAY | $NEXT | 7 |  | 0 |" >> "$TRACKER"
```

**Guardrail**: só `reflect: true` (approved sem a flag não entra). Append-only, dedup por slug.
