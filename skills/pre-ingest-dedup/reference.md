---
status: active
parent: "[pre-ingest-dedup](SKILL.md)"
kind: reference
name: pre-ingest-dedup-reference
type: skill-reference
updated: 2026-12-24
tags: [hook, dedup, pre-ingest, edge-cases, pitfalls, reference]
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---
## Contents

- [Estratégia de Similaridade (detalhe)](#estratégia-de-similaridade-detalhe)
- [Dedup-Gap Pattern (2026-06-16 achado) — detalhe completo](#dedup-gap-pattern-2026-06-16-achado-detalhe-completo)
- [File Evaporation Pattern (2026-06-16) — detalhe completo](#file-evaporation-pattern-2026-06-16-detalhe-completo)
- [Approved-but-not-ingested Gap (2026-07-06 achado)](#approved-but-not-ingested-gap-2026-07-06-achado)
- [Manifest Key Dual-Registration (2026-06-18 fix)](#manifest-key-dual-registration-2026-06-18-fix)
- [Slug Prefix Length Tuning (2026-06-22 achado)](#slug-prefix-length-tuning-2026-06-22-achado)
- [F1.0 Pre-dedup False Positives — Hidden/System Files (2026-06-23 achado)](#f10-pre-dedup-false-positives-hiddensystem-files-2026-06-23-achado)
- [Shell Variable Persistence Across terminal() Calls (2026-06-23 achado)](#shell-variable-persistence-across-terminal-calls-2026-06-23-achado)



Core: [pre-ingest-dedup](SKILL.md)

# Pre-Ingest Dedup — Reference (edge cases, pitfalls, histórico)

> Progressive disclosure (skill-audit-pocock P0+P4). Carregar só ao debugar
> falso positivo/negativo de dedup, file evaporation, ou ao afinar prefix/slug.
> Consolidado 2026-07-16: funde o antigo `_pre-ingest-dedup-edge-cases.md`
> (extraído 2026-06-28) + narrativas datadas do core.

---

## Estratégia de Similaridade (detalhe)

**Problema real:** `colbymchenrycodegraph Pre-indexed code knowledge graph for Claude Code, Codex, Cursor, and OpenCode` vs. `colbymchenrycodegraph Pre-indexed code knowledge graph for Claude Code, Codex, Cursor, OpenCode, and Hermes Agent`

Os primeiros 40 chars são idênticos: `colbymchenrycodegraph Pre-indexed code k`

**Solução:** prefix-match nos primeiros 40 chars (captura esse caso).

**Limitação:** não detecta duplicatas com títulos completamente diferentes que
cobrem mesmo conteúdo — para isso, precisaria de embedding similarity (custo de
tokens; fora do escopo deste hook).

### Falsos Positivos Esperados

- Séries do mesmo autor: "29 LLM Evaluation Concepts" vs "21 Reinforcement Learning Concepts" — prefixos diferentes, sem FP
- Versões de mesmo repo (v1 vs v2): detecta corretamente, requer atenção manual
- Tradução do mesmo artigo (EN + CN): não detecta (basenames diferentes) — aceitável, traduções têm valor complementar

---

## Dedup-Gap Pattern (2026-06-16 achado) — detalhe completo

**Problema recorrente:** F1.0b manifest check declara arquivo como "novo" quando na
verdade já foi ingerido em sessão anterior. Causa raiz:

1. Arquivo original em `00-INBOX/clippings/` foi processado → source page criada em
   `03-RESOURCES/sources/<category>/` → original movido para `08-ARCHIVE/approved/`
2. Mas manifest entry NÃO foi criada (ou usa chave com formato divergente)
3. Próximo pipeline run: `find` pega o arquivo (se ainda em 00-INBOX/clippings/ ou se Readwise
   re-sincronizou), F1.0b checa manifest → não encontrado → marca como "novo"
4. Resultado: re-triagem de arquivo já ingerido, desperdício de tokens

**Frequência:** 2026-06-10 (42 files ghost-ingest), 2026-06-16 (209 curso files +
21 articles — 100% já tinham source pages). Padrão, não exceção.

### Concurso-Specific Dedup

Concurso aulas seguem padrão `curso-NNNNNN-aula-NN-HASH-completo.md`. O curso-ID +
aula-NN é a chave semântica — o HASH varia entre conversões. Para evitar re-ingest:

1. Extrair `curso-{CID}-aula-{NN}` do filename
2. Checar se `materias/<disciplina>/(pe-)aula-{NN}.md` já existe
3. Se existe → registro retroativo no manifest, não copiar

### macOS Filename Quirks

Arquivos com `$`, `&`, `…`, curly quotes (`'"`), parênteses e vírgulas no nome
quebram `cp` mesmo quando o path vem de `find`. Workarounds:

- Usar `find ... -exec cp {} dest/ \;` em vez de `cp "$path" dest/`
- Ou usar `while IFS= read -r f; do cp "$f" dest/; done < <(find ...)`
- NUNCA usar `for f in $(find ...)` — quebra em espaços e chars especiais

### Índice parse-first e slug conservador (2026-08-01)

`manifest-index.py` lê e parseia o manifest uma vez e cria índices exatos,
normalizados e fuzzy. Contrato pinado por `test-manifest-index.py`.

```bash
python3 04-SYSTEM/scripts/manifest-index.py build --manifest .raw/.manifest.json > "$MANIFEST_INDEX_FILE"
python3 04-SYSTEM/scripts/manifest-index.py filter --index "$MANIFEST_INDEX_FILE" --candidates "$CANDIDATES_ALL_FILE" > "$CANDIDATES_NEW_FILE"
```

---

## File Evaporation Pattern (2026-06-16) — detalhe completo

**Problema recorrente:** `find` escaneia 00-INBOX/clippings/ no início do pipeline e
gera `candidates_all.txt`. Mas entre o scan e o processamento (segundos a
minutos depois), arquivos somem do disco. Causas:

1. **Readwise sync** limpa/substitui arquivos durante o cycle
2. **Pipeline anterior** moveu arquivos para 08-ARCHIVE/ mas não atualizou manifest
3. **Obsidian sync** (iCloud/Dropbox) remove arquivos temporariamente

**Sintoma:** `[ -f "$f" ]` retorna false para caminhos em candidates_new.txt.
`cp` falha silenciosamente. Pipeline reporta "0 files ingested" mesmo com
N candidatos aprovados.

**Diagnóstico rápido:**

```bash
EXISTING=0; MISSING=0
while IFS= read -r f; do
  [ -f "$f" ] && EXISTING=$((EXISTING+1)) || MISSING=$((MISSING+1))
done < "$CANDIDATES_NEW_FILE"
echo "Existing: $EXISTING, Missing: $MISSING"
```

Se MISSING > 0, arquivos evaporaram. Verificar 08-ARCHIVE/ para confirmar
que já foram processados:

```bash
# Para cada arquivo "missing", checar se está no archive
while IFS= read -r f; do
  [ -f "$f" ] && continue
  bn=$(basename "$f")
  find 08-ARCHIVE/ -name "$bn" 2>/dev/null | head -1
done < "$CANDIDATES_NEW_FILE"
```

**Mitigação:** Não tratar file evaporation como erro — tratar como sinal de
que processamento retroativo é necessário (manifest entry + source page check).
O pipeline-drain deve ter um passo de "retroactive manifest reconciliation"
após detectar file evaporation.

---

## Approved-but-not-ingested Gap (2026-07-06 achado)

**Problema:** Arquivos movidos para `08-ARCHIVE/approved/` (triagem aprovada)
mas nunca ingeridos para `03-RESOURCES/sources/`. O usuário assume que
"approved" = "ingested" mas o pipeline tem duas etapas distintas: triagem
(aprova) → ingest (cria source page). Files podem estagnar entre as duas.

**Sintoma:** Usuário pergunta sobre conteúdo de 7 artigos em
`08-ARCHIVE/approved/2026-07-06/` (pasta da época, já não existe). Ao verificar `03-RESOURCES/sources/`,
apenas 3 de 7 têm source pages. Os outros 4 foram aprovados na triagem
mas o ingest nunca ocorreu (ou ocorreu parcialmente — ex: só moved to archive
sem criar source page).

**Diagnóstico e reconciliation pass:** `04-SYSTEM/scripts/vault-reconcile-join.py` (join raws `08-ARCHIVE/approved/` x source pages, com cobertura).

**Fix:** O pipeline precisa de um gate pós-approval que verifica se o ingest
realmente ocorreu. Não basta mover para `08-ARCHIVE/approved/` — é preciso
confirmar que a source page foi criada em `03-RESOURCES/sources/`.

**Lição:** `08-ARCHIVE/approved/` é um estado intermediário, não final.
Files approved podem estagnar se o F2 do pipeline-drain não processá-los. O
reconciliation pass deve rodar após cada pipeline-drain para detectar
gaps antes que o usuário os encontre.

---

## Manifest Key Dual-Registration (2026-06-18 fix)

**Problema:** F1.0b grep testa múltiplos formatos de key (`"basename.md"`,
`/basename"`, `"stem"`, `slug_stem`) mas o manifest-write registrava só
uma key (basename com extensão). Se o grep procurava sem extensão, não batia.
Triagem 2026-06-17: 19/19 falsos positivos por mismatch.

**Fix:** registrar AMBAS as variantes de key (com e sem extensão) no
manifest-write:

> **Hoje (2026-11-15):** `f2-materialize.py` registra as duas keys (`alias_of`). O snippet abaixo é registro histórico do fix; não escreva manifest à mão.

```bash
bn=$(basename "$f")          # "The Log Is the Agent.md"
bn_noext="${bn%.*}"           # "The Log Is the Agent"
jq --arg k "$bn" --arg k2 "$bn_noext" --arg h "$_hash" --arg d "$(date -I)" \
   --arg c "$category" --arg p "$_page" \
   '.sources[$k] = {hash: $h, ingested_at: $d, category: $c, pages_created: [$p]}
  | .sources[$k2] = {hash: $h, ingested_at: $d, category: $c, pages_created: [$p], alias_of: $k}' \
   .raw/.manifest.json > /tmp/manifest.tmp && mv /tmp/manifest.tmp .raw/.manifest.json
```

O `alias_of` field marca a secondary key como espelho, não duplicata real.
Isso alinha com F1.0b que testa ambos formatos via grep -F.

**Quando aplicar:** já embutido no writer `f2-materialize.py` (F2 do pipeline-drain).
**Quando NÃO aplicar:** retroactive entries onde só uma variante é conhecida.

---

## Slug Prefix Length Tuning (2026-06-22 achado)

O second-pass busca source page por prefixo do slug (`slug[:50]` no core).

**Como o tamanho pesa:** todo prefixo de um slug casa com o slug completo, então prefixo
curto nunca perde uma página existente. O que ele faz é casar com páginas de outros títulos.

- Prefixo mais longo: menos falsos positivos, mais falsos negativos (página cujo nome foi
  truncado ou editado deixa de casar).
- Prefixo mais curto: o inverso. Séries do mesmo autor colidem.

50 é o valor em uso. Se 0 matches parecer errado, repita com 30 e confira à mão, porque
o resultado curto é candidato, não prova:

```bash
found=$(find 03-RESOURCES/sources/ -iname "*${slug:0:50}*" -type f 2>/dev/null | head -1)
[ -z "$found" ] && find 03-RESOURCES/sources/ -iname "*${slug:0:30}*" -type f 2>/dev/null
```

**Sintoma que não é de prefixo:** `TRULY_NEW=0, RETRO=0` com candidatos na fila (157 em
2026-06-22). Cada candidato cai em um dos dois lados, logo a soma 0 diz que o loop não leu
a lista: confira o arquivo de entrada antes de mexer no prefixo.

**Escalação (batches >50):** comparar slugs com `difflib.SequenceMatcher`, corte 0,6, e
tratar o resultado também como candidato.

---

## F1.0 Pre-dedup False Positives — Hidden/System Files (2026-06-23 achado)

**Problema:** O F1.0 stem-dedup (`find ... | sed 's/\.[^.]*$//' | sort | uniq -d`)
detecta falso positivo em arquivos de sistema como `.manifest.json.bak` — o stem
`.manifest.json` existe tanto em `.raw/` quanto em `00-INBOX/clippings/`, mas são arquivos
de infraestrutura (backup, metadata), não duplicatas de conteúdo.

**Sintoma:** `uniq -d` reporta `.raw/.manifest.json.bak` como duplicata, mas não
há par real — é o backup do manifest aparecendo ao lado do original.

**Fix:** Filtrar hidden files e arquivos de metadata antes do stem comparison:

```bash
# ANTES (gera falsos positivos):
find .raw/ 00-INBOX/clippings/ -type f | sed 's/\.[^.]*$//' | sort | uniq -d

# DEPOIS (exclui hidden files e metadata):
find .raw/ 00-INBOX/clippings/ -type f \
  ! -name ".*" ! -name "*.json" ! -name "*.jsonl" ! -name "*.txt" \
  | sed 's/\.[^.]*$//' | sort | uniq -d
```

**Quando aplicar:** sempre que F1.0 rodar em diretórios que contêm arquivos de
metadata/manifest/backup alongside conteúdo real.

**Updated 2026-06-28:** Em batch de 810 candidatos (pipeline-semanal 2026-06-28), F1.0
rodou limpo — 0 duplicatas encontradas. O filtro acima resolveu os falsos positivos
de system files. Padrão confirmado como estável.

---

## Shell Variable Persistence Across terminal() Calls (2026-06-23 achado)

Cada chamada Bash abre um shell novo: variável calculada em uma chamada chega vazia na
seguinte, e a comparação com threshold avalia errado sem erro visível. Recalcule do arquivo
de saída no início da chamada que usa o valor, ou rode tudo em um bloco só:

```bash
NEW_COUNT=$(wc -l < "$CANDIDATES_NEW_FILE" | tr -d ' ')
echo "NEW_COUNT=$NEW_COUNT"   # string vazia aqui = arquivo ou variável não chegou
```

Histórico de versões: `git log` deste arquivo.
