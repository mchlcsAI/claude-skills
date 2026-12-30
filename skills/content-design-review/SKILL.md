---
origin: native
kind: skill-proc
resolver-status: exposed
name: content-design-review
type: skill
version: "2.0.0"
created: "2026-08-09"
updated: 2026-12-22
reviewed: 2026-10-25
reviewed-by: claude-sonnet-5-5 (achados: shield claude-opus-5-5)
reviewed-scope: "2026-10-25: conferido contra disco com revisao shield (opus, somente leitura). Corrigido: R1 usava head -3 no arquivo inteiro, entao com frontmatter nunca reprovava (falso-verde provado com negativo plantado: frontmatter + 'Neste documento...' ficava silencioso); agora pula o frontmatter e reprova o mesmo plantado, passa o positivo. Completion alinhado ao verifier (numero de linha, OK/FAIL/WARN/SKIP); Haiku sem versao trocado por tier economy. Conferido ok: R1-R5 vs content-design, voice-registers passo 1, ingest-verify C1-C11, writes [] . NAO alterado: status draft enquanto escrita.md, projeto-novo e upstream-pr tratam como passo obrigatorio. NAO testado: R4, perguntas de R2/R5 (julgamento de modelo)."
status: active
owner: nexus
tags: ["writing", "review", "gate"]
description: "Use when: auditar artefato JÁ REDIGIDO contra as 5 regras de content-design (front-load, 1 ideia/frase, concreto, corte) antes de salvar ou commitar — devolve veredito com localização e fix por linha. Só valida e reprova, não reescreve. Escrever é `content-design`; voz é `voice-registers`."
invocation: "/content-design-review <arquivo>"
triggers:
  positive:
    - revisa a página
    - valida content design
    - audita o resumo
    - antes de commitar a wiki
    - esse texto está bem escrito?
    - review de estrutura do texto
  negative:
    - redigir/escrever do zero (use content-design)
    - tom, AI-slop, palavras-banidas (use voice-registers)
    - transcript cru em .raw/ ou captura de inbox
    - completeness de página de ingest (use ingest-verify)
    - revisão de código (use code-review)
route: null
consumes: []
reads: ["**"]
writes: []
tools: ["read", "bash", "grep"]
references:
  - "04-SYSTEM/automation/skills/content/content-design/SKILL.md"
  - "04-SYSTEM/automation/skills/pipeline/ingest-verify/SKILL.md"
verifier:
  - "Veredito emitido com uma linha por regra R1–R5 (OK/FAIL/WARN/SKIP)."
  - "Cada violação cita regra + número de linha + fix sugerido."
  - "Arquivo alvo não foi modificado — `git diff --stat` do alvo sai vazio."
  - "R1 ou R2 em FAIL produz veredito REVISAR, nunca APROVADO."
human_gate: false
promoted-from: reference
promoted: 2026-09-02
promoted-reason: "D27 cláusula individual — trigger positivo próprio, contrato, writes vazio e verifier declarados. Era gate opcional: só rodava se o agente seguisse wikilink por conta própria."
---

<what-to-do>

Padrão emilkowalski/skills: um domínio = skill que **gera** (`content-design`) + skill que **reprova** (esta). Agente não tem taste — regra explícita cataloga o erro típico e barra. Content-design molda; content-design-review audita e devolve veredito acionável.

Rodar após redigir/editar qualquer artefato persistido, antes de salvar ou commitar.

</what-to-do>

<supporting-info>

## Quando NÃO usar

- **Texto ainda não redigido** — esta skill audita artefato existente; escrever é `content-design`.
- **Camada de voz** (tom, AI-slop, palavras-banidas) — `voice-registers` + `voice-lint.py`. Esta olha só estrutura.
- **Completeness de página de ingest** (frontmatter, wikilinks, tese) — `ingest-verify`. Ordem: esta (estrutura) → ingest-verify (completeness) → save.
- **Transcript cru** (`.raw/`) e **captura de inbox** — ficam crus até ingest.
- **Auditoria em massa de páginas antigas** — forward-only, só o artefato em edição.

## Erros típicos do agente (o que barrar)

| # | Erro | Sintoma detectável |
|---|------|--------------------|
| R1 | Aquecimento antes do ponto | Linha 1 = "Neste documento...", "Este artigo explora...", "Vamos ver..." |
| R2 | Veredito enterrado | Conclusão aparece no §3+, não na linha 1 |
| R3 | Frase multi-ideia | "e também", "além disso" carregando 2ª ideia na mesma frase |
| R4 | Abstração vaga | "uma gama de", "indo adiante", "de certa forma", "em termos de", "diversos aspectos" |
| R5 | Duplicata / filler | mesma ideia repetida em 2 parágrafos; frase sem conteúdo novo |

## Protocolo (bash-first, tier economy só p/ julgamento)

1. R1, R3 e R4 por grep no topo e no corpo (zero tokens): aquecimento, frase multi-ideia, abstração vaga.
2. R2 pelo tier economy: a linha 1 entrega a conclusão ou é background; se background, FAIL apontando o parágrafo que deve subir.
3. R5 pelo tier economy, opcional e só em doc com mais de 40 linhas: parágrafo que repete ideia de outro.
4. Emitir o veredito por regra no formato fixo, sem reescrever o arquivo.

```bash
# R1 — abertura de aquecimento (zero tokens)
# pula o frontmatter: com ele, as 3 primeiras linhas são `---`/chaves e o grep nunca reprova
awk 'NR==1&&/^---$/{f=1;next} f&&/^---$/{f=0;next} !f&&NF' "$arquivo" | head -3 | grep -niE "^(neste|nesta|este (artigo|documento|texto)|vamos (ver|explorar)|ao longo (deste|desta))" \
  && echo "R1 FAIL: abertura de aquecimento — cortar, começar do ponto"

# R4 — abstração vaga (zero tokens)
grep -niE "uma gama de|indo adiante|de certa forma|em termos de|diversos aspectos|de alguma maneira|no que diz respeito" "$arquivo" \
  && echo "R4 WARN: vago — trocar por número/nome/data"

# R3 — frase multi-ideia (heurística)
grep -niE "\b(e também|além disso|ademais|bem como)\b" "$arquivo" \
  && echo "R3 WARN: possível 2ª ideia na frase — quebrar em duas"
```

**R2 (tier economy, 1 pergunta):** "A linha 1 entrega a conclusão/veredito, ou é background?" — se background → FAIL, apontar qual parágrafo tem o ponto real p/ subir.

**R5 (tier economy, opcional):** só se doc >40 linhas — "há parágrafo que repete ideia de outro?" → apontar par.

## Veredito

```
=== CONTENT-DESIGN-REVIEW | <arquivo> ===
R1 Abertura:     OK | FAIL: linha N aquecimento
R2 Front-load:   OK | FAIL: ponto real no §K, subir p/ linha 1
R3 1-ideia/frase: OK | WARN: linha N
R4 Concreto:     OK | WARN: linha N vago
R5 Sem duplicata: OK | WARN: §A ≈ §B | SKIP (<40 linhas)

VEREDITO: APROVADO | REVISAR (N ajustes) — [localização + fix por item]
```

- `APROVADO`: R1+R2 OK (WARN em R3/R4/R5 permitido).
- `REVISAR`: R1 ou R2 FAIL — veredito enterrado/aquecimento bloqueiam save.

## Restrições

- Reporte localização + fix sugerido e deixe o arquivo como está (padrão review-skill: valida, não muta). O autor aplica. `writes: []` no contrato é literal.
- R1/R2 são FAIL (estruturais); R3/R4/R5 são WARN (estilo — julgamento pode divergir).
- Forward-only: não auditar páginas antigas em massa; só o artefato em edição.

## Liga a

- **content-design** ([content-design](../content-design/SKILL.md)) — a skill que gera; esta reprova. Par principle+review.
- **ingest-verify** C1–C11 — valida *presença/completeness*; esta valida *estrutura de leitura*. Ordem: content-design-review → ingest-verify → save.
- **voice-registers** — camada de voz, ortogonal a esta. Roda **depois** desta: estrutura primeiro, voz depois (voice-registers Procedimento passo 1). Abertura de aquecimento é R1 aqui e catálogo item 5 lá; reporte uma vez, como R1.
- **caveman** — comprime conversa; esta molda artefato salvo. Ortogonais.

</supporting-info>

**Critério de sucesso:** artefato revisado contra as 5 regras, com veredito por regra e arquivo alvo intocado.

## Completion

- [ ] Artefato alvo revisado contra todas as 5 regras de content-design.
- [ ] Cada violação citada com regra + trecho + número de linha + correção sugerida.
- [ ] Veredito por regra (OK/FAIL/WARN/SKIP) no relatório final.
- [ ] Arquivo alvo intocado — nenhuma escrita feita por esta skill.

## Failure modes

- **Reescrever o alvo**: aplicar o fix em vez de reportar → proibido; `writes: []` é literal, o autor aplica.
- **Severidade inflada**: tratar R3/R4/R5 como FAIL → só R1/R2 reprovam; os outros são WARN de estilo.
- **Auditoria em massa**: varrer páginas antigas → forward-only, só o artefato em edição.
- **Achado duplicado com voz**: abertura de aquecimento reportada aqui e no voice-registers → reporte uma vez, como R1.
