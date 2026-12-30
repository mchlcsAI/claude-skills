---
status: active
parent: "[ingest-proposal](SKILL.md)"
kind: reference
name: reference-ingest-proposal
type: skill-reference
reviewed-scope: "2026-12-24: conferido contra pipeline-f2-run.py, f2-materialize.py e a skill-mae. Todo o procedimento e' historico: os headings dos templates divergem de DOC_HEADINGS, e os blocos que gravavam manifest via jq e moviam para archive contradiziam forbidden_effects; os dois blocos sairam. Os templates ficam so' como referencia de leitura"
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
updated: 2026-12-24
---

> **Histórico. Não execute.** O F2 vivo é `04-SYSTEM/scripts/pipeline-f2-run.py` (headings em
> `DOC_HEADINGS`) e quem grava página, manifest e archive é `04-SYSTEM/scripts/f2-materialize.py`,
> disparado pelo Nexus. Onde esta página divergir dos scripts, os scripts valem.

## Contents

- Templates (F2.3a / F2.3b)
- Comandos de Execução (históricos)

## Templates

### F2.3a — Artigos / ai-agents / concurso

`concurso`: source page em `02-AREAS/concurso/sources/<slug>.md`, link entity em
`02-AREAS/concurso/entities/<entity>.md` (concepts seguem em `03-RESOURCES/concepts/`).

Referência: `08-ARCHIVE/system/rotinas/pipeline-semanal.md` § F2.3a (rotina arquivada; a viva é o workflow `pipeline-drain`).

```markdown
---
title: <Title from H1 or filename>
type: source
source: <path>
created: YYYY-MM-DD
ingested: <today>
tags: [<category>]
---

## Tese central
<1-3 frases: argumento principal + contexto necessário para entender sem ler o original>

## Argumentos principais
<Lista completa — preservar nuances, não truncar>

## Key insights
<Todos os insights relevantes — sem cap de número>

## Exemplos e evidências
<Dados concretos, casos, benchmarks, citações>

## Implicações para o vault
<O que muda, contradiz ou confirma em conhecimento existente>

## Links
- <kw>
- <entity> (ou `02-AREAS/concurso/entities/<entity>` se categoria=concurso)
```

### F2.3b — FIAP (material de estudo)

Referência: `08-ARCHIVE/system/rotinas/pipeline-semanal.md` § F2.3b (arquivada — ver nota em F2.3a).

Source page em `02-AREAS/fiap/sources/<slug>.md`, entity de fase em
`02-AREAS/fiap/entities/fiap-<fase-slug>.md`.

**Princípio**: preservar completamente — é material de estudo, condensar = perda.
Ler snippet completo (8000 chars). Incluir todos os conceitos. Não limitar a 5.

```markdown
---
title: <Título do material>
type: study-material
source: .raw/fiap/<fase>/<filename>
created: YYYY-MM-DD
ingested: <today>
tags: [fiap, study-material, <fase-slug>]
fiap_fase: <Fase N — Nome>
---

## Tese central
<O que este material ensina e por que importa para a formação>

## Conceitos-chave
<Todos os conceitos presentes — sem limite fixo — com definição técnica>
1. **<Conceito>**: <definição técnica completa + exemplo concreto>
2. ...

## Exemplos práticos
<Código, diagramas, fluxos — preservar completo e funcional>

## Notas Especialistas Dev/TI
- **Implementação prática**: <como usado em projetos reais>
- **Padrões de mercado**: <ferramentas/frameworks que aplicam este conceito>
- **Armadilhas comuns**: <o que estudantes erram>
- **Por que importa**: <relevância no mercado>

## Exercícios / Autoavaliação
<Se contiver exercícios: preservar enunciados e gabaritos>

## Links
- <kw>
- fiap-<fase-slug>
```

## Comandos de Execução (históricos)

### Bash — Classificação + snippet

```bash
> /tmp/classify.txt

while IFS='|' read -r f interest domain; do
  [[ -z "$f" ]] && continue
  interest="${interest:-core}"  # fallback se linha sem tag
  bn=$(basename "$f" .md); bn=$(basename "$bn" .pdf)
  slug=$(echo "$bn" | tr '[:upper:] ' '[:lower:]-' | tr -cd 'a-z0-9-')

  if echo "$f" | grep -qi "fiap\|fase-"; then
    READ_LIMIT=12000; CATEGORY="fiap"
  else
    READ_LIMIT=8000; CATEGORY="articles"
  fi

  if echo "$bn" | grep -qiE "claude|cowork|skill|mcp|agent|llm|rag|prompt"; then CATEGORY="ai-agents"
  elif echo "$bn" | grep -qiE "concurso|portugue|logica|redacao"; then CATEGORY="concurso"
  fi

  if [[ "$f" == *.pdf ]] && command -v liteparse &>/dev/null; then
    liteparse "$f" --max-chars $([ "$CATEGORY" = "fiap" ] && echo 8000 || echo 5000) > /tmp/snippet_$slug 2>/dev/null
  else
    head -c $READ_LIMIT "$f" | CLEAN | head -c $([ "$CATEGORY" = "fiap" ] && echo 8000 || echo 5000) > /tmp/snippet_$slug
  fi

  echo "$f|$slug|$CATEGORY|$interest" >> /tmp/classify.txt
done < /tmp/candidates_aprovados.txt
```

> `interest` propaga para classify.txt → gates F2.9/F2.10 (só `core`) e archive.

### Bash — Concept lookup (bash-first)

```bash
ls 03-RESOURCES/concepts/ 03-RESOURCES/entities/ > /tmp/existing.txt
for kw in $KEYWORDS; do
  grep -qi "^${kw}.md$\|^${kw}-" /tmp/existing.txt && echo "$kw=exists" || echo "$kw=new"
done
```

AI call só se ambíguo. **Cost: ~0–100 tokens.**

### AI Call — Source page generation

Por categoria (perfil `untrusted-ingest`, HR1):
- `articles/ai-agents/concurso` → template F2.3a
- `fiap` → template F2.3b

### Manifest e archive

Os blocos que gravavam `.raw/.manifest.json` via `jq` e moviam approved com `mv` saíram em 2026-12-24:
escrever fora do `f2-materialize.py` pula o preflight, o journal e o rollback dele.

Histórico de versões: `git log` deste arquivo.
