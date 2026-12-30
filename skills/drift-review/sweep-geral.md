---
type: reference
status: active
kind: reference
name: sweep-geral
description: "Spec do MODO ALVO = SWEEP GERAL de drift-review. Não é skill invocável."
version: 1.1
author: Nexus Agent System
tags: [audit, sweep, drift, maintenance, quality]
updated: 2026-11-15
parent: "[drift-review](SKILL.md)"
mode: "ALVO = SWEEP GERAL"
---
> **Não é skill invocável.** MODO ALVO = SWEEP GERAL de [drift-review](SKILL.md) — carregado por ela, não resolvido pelo router.

# Skill: Sweep Geral

## Propósito

Varrer um projeto inteiro (vault ou repo externo) e separar o achado em duas filas: **fix automático**, só quando há certeza mecânica, e **lista para revisão humana**, para todo o resto.

Formaliza o pedido recorrente: "Read this entire project and find everything that's broken, inconsistent, inefficient, or no longer needed. Fix what you're sure about and list the rest for me to review."

Sweep não é DOCS-VS-CÓDIGO: o default cobre docs×config em passe estruturado; o sweep cobre qualquer arquivo do projeto, em quatro categorias.

---

## Quando NÃO usar

- **Mudança ativa em curso** — sessão ainda editando os alvos gera achado falso. Rodar em ponto estável.
- **Auditoria só de segurança** — vai para `fullstack-security-audit`. O sweep só sinaliza segurança que aparecer no caminho.
- **Repo sem gate nem teste** — o sweep roda, mas tudo vira lista. Zero auto-fix. Declarar no relatório: `sem gate: 0 fixes automáticos`. Sem gate, o critério de certeza (§Critério) não pode ser cumprido.
- **Pedido só de docs×código** — é o default de `drift-review` (DOCS-VS-CÓDIGO), não o sweep.

---

## Perfil de modelo

Herda o perfil de [drift-review](SKILL.md). Inventário, contagem e gates saem de bash. Julgamento de categoria (é obsoleto ou só pouco usado?) é do modelo, e por isso fica sempre na lista de revisão.

---

## As 4 categorias

Cada achado recebe **uma** categoria. Os exemplos são o que procurar, não lista fechada.

### QUEBRADO — referência que não resolve

- Wikilink `destino` sem arquivo correspondente.
- Path em code span (`.py`, `.sh`, `.md`, `.json`) que não existe.
- `import` ou chamada a módulo/função que foi removida ou renomeada.
- Script que lê fixture, config ou arquivo de saída que não existe mais.
- Gate que aponta para script apagado.

### INCONSISTENTE — duas fontes divergem

- Versão no frontmatter diferente da versão no changelog do mesmo arquivo.
- Índice ou roster listando item que não existe, ou omitindo item que existe.
- Mesma config declarada duas vezes com valores diferentes.
- Mesmo comando documentado com flags diferentes em dois docs.
- Nome de campo usado de um jeito no código e de outro no contrato.

### INEFICIENTE — custo sem ganho

- Arquivo lido ou processo chamado dentro de loop, quando uma vez bastava.
- Mesma lógica copiada em três lugares sem razão.
- Dependência externa que a stdlib já cobre.
- Passe completo sobre dados que o código filtra logo depois.

Código ineficiente **não é editado pelo sweep**: vai para `code-optimize` (§Delegação).

### OBSOLETO — existe e não tem mais uso

- Arquivo sem nenhum referrer e sem entrada de uso, em projeto onde outros arquivos do mesmo tipo têm referrers.
- Feature ou skill desativada por ADR que ainda tem arquivo ativo.
- Teste que reafirma fonte já removida.
- TODO com mais de 90 dias sem issue linkada.
- Variável de ambiente ou config que nenhum código lê.

Obsoleto é **sempre lista de revisão**. Nunca deletar: "ninguém referencia" não prova "ninguém usa" (uso externo, cron, humano).

---

## Protocolo

### PASSO 0 — Preflight (antes de qualquer leitura ou escrita)

1. **Modo:** `audit` (default, só leitura) ou `safe-fix` (aplica fixes elegíveis). Sem pedido explícito de `safe-fix`, roda `audit`. Política de escrita herdada: [drift-review](SKILL.md) §Política de escrita.
2. **Estado do git:** registrar `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD` e `git status --porcelain`. Vão para o denominador.
3. **Árvore com alterações locais** (`git status --porcelain` não vazio):
   - nunca stash, commit ou revert para limpar a árvore;
   - em `safe-fix`, nenhum arquivo que já tem alteração local é editado;
   - em `safe-fix`, pedir confirmação humana antes de qualquer edição. Sem resposta humana, roda `audit`.
4. **Comandos que usam rede, instalam dependência, fazem deploy, push ou delete não rodam.** Um passo que exija um deles vira item da lista de revisão.

### PASSO 1 — Inventário `[script]`

Antes de qualquer leitura de conteúdo, contar o universo: tracked mais untracked não ignorado.

```bash
# Repo com git: tracked + untracked não ignorado (sem duplicata)
{ git ls-files; git ls-files --others --exclude-standard; } | sort -u > "$TMPDIR/universo.txt"
sed 's/.*\.//' "$TMPDIR/universo.txt" | sort | uniq -c | sort -rn
# Sem git: universo por árvore, excluindo metadados
find . -type f -not -path '*/.git/*' | sed 's/.*\.//' | sort | uniq -c | sort -rn
```

Registrar o total. Esse número é o denominador do relatório. Se o total for zero ou muito menor que o esperado, o glob está errado: parar antes de varrer.

Cobertura é reportada em quatro contagens separadas, nunca somadas. Um arquivo pode contar em mais de uma:
- **inventariados:** total do PASSO 1;
- **verificados por script:** passaram por comando (`check-links.py`, `test -e`, `diff`);
- **lidos pelo modelo:** conteúdo lido e julgado nas 4 categorias;
- **não examinados:** cada um com motivo.

### PASSO 2 — Varredura por lotes

- Dividir por diretório de primeiro nível (ou por ~50 arquivos quando um diretório é grande).
- Ordenar por risco: código e config antes, docs antigos depois. Um sweep que para no meio deve ter deixado o mais perigoso pronto.
- Ler cada lote, aplicar as 4 categorias, anotar achado com evidência (path, linha, trecho).
- **Repo grande: não amostrar em silêncio.** Se não der para cobrir tudo na rodada, dizer quais lotes ficaram de fora e por quê. Amostra declarada é aceitável; amostra escondida não.

Ficam fora do sweep, sempre declarados: binários, arquivos gerados (rebuild, não edição), vendorizados (`UPSTREAM.json`), e o diretório de logs/receipts.

### PASSO 3 — Triagem

Para cada achado, decidir a fila:

- **Fix automático** — se e somente se o §Critério de certeza for cumprido.
- **Lista de revisão** — qualquer outro caso, inclusive dúvida.

### PASSO 4 — Aplicar fixes e medir (gate por identidade)

Gate vermelho é comparado por **nome**, nunca pelo exit code do runner.

1. **Baseline:** antes do primeiro fix, rodar o gate e guardar a saída. Vault:
   ```bash
   04-SYSTEM/scripts/run-gates.py > "$S/gates-before.txt" 2>&1
   ```
2. **Fix:** aplicar um fix por vez.
3. **Depois:** rodar a verificação específica do defeito (falhava antes, passa agora) e o gate, guardando `"$S/gates-after.txt"`.
4. **Comparar por identidade.** Vermelho = linha de gate com `rc≠0` ou `TIMEOUT`. Extração e comparação:
   ```bash
   red() { sed -nE 's/^(test-[^ ]+\.(py|sh)):space:+(rc=[1-9][0-9]*|TIMEOUT).*/\1/p' "$1" | sort -u; }
   comm -13 <(red "$S/gates-before.txt") <(red "$S/gates-after.txt")   # saída = vermelhos NOVOS
   ```
   - Extrai das linhas por gate, não do resumo `vermelhos — remediacao:`. O resumo some quando `run-gates.py` aborta antes de imprimi-lo, como na rodada de 2026-11-15.
   - Gate em quarentena que falha também aparece aqui. A regra é conservadora: só conta como regressão se for novo.
5. **Decisão:**
   - **Fix aceito:** vermelhos depois ⊆ vermelhos antes **e** a verificação específica passa.
   - **Regressão:** `comm` devolve algum nome. Reverter só o fix desta rodada (`git checkout -- <arquivos do fix>`, seguro porque o preflight garantiu que esses arquivos estavam limpos) e parar a rodada.
6. **Baseline vermelho não bloqueia nada.** O diagnóstico continua e os achados seguem para a lista. Só um vermelho novo bloqueia.

---

## Critério de certeza (auto-fix)

Fix automático só se **todos** os itens valem:

1. **Evidência mecânica.** Uma destas, verificada por comando:
   - link ou path não resolve (`check-links.py`, `test -e`) e o destino é único e inequívoco;
   - typo em referência textual com alvo único e inequívoco;
   - config duplicada e byte-idêntica (`diff` vazio).

   **Ausência em grep não entra aqui.** Símbolo ou módulo aparentemente sem uso é candidato para a lista de revisão: ausência em grep = candidato, não autorização.
2. **Fix reversível.** Edição de referência ou texto que o `git` desfaz. Sem deleção, sem mudança de lógica.
3. **Verificação do defeito e gate.**
   - Verificação específica do defeito: reproduz **antes** do fix e **passa depois**. Gate geral verde não prova que o fix funcionou.
   - Gate do projeto: vault `04-SYSTEM/scripts/run-gates.py`; repo externo, a suíte ou lint que o próprio projeto declara. Aceito pela identidade dos vermelhos (§PASSO 4), não pelo exit code.
   - Diff sem mudança não relacionada: o diff contém só o fix.

Sem evidência mecânica → lista de revisão. Dúvida → lista de revisão. Sem gate → nenhum fix.

**WHY dos três itens:** evidência sozinha não basta, porque grep não vê import dinâmico nem referência por string. A verificação específica prova que o defeito sumiu, e o gate pega o que ela não cobre. O fix precisa ser reversível porque o sweep roda sem humano olhando cada linha.

**Limite:** mais de 20 fixes na rodada → parar e alertar antes de aplicar. Muitos fixes podem indicar problema maior, que um humano precisa ver antes de o sweep mexer em tudo.

---

## Delegação por categoria

| Achado | Quem resolve | O sweep faz |
|---|---|---|
| INEFICIENTE em código | `code-optimize` | só lista |
| Teste obsoleto ou redundante | `test-audit` | só lista |
| Link ou path quebrado | modo RESOLVER (`check-resolvable`) | fix só se §Critério valer |
| Segurança no caminho | `fullstack-security-audit` | só sinaliza, nunca corrige |
| OBSOLETO | humano | só lista |

---

## Baseline de descartes

Arquivo `.drift-sweep-baseline.md` na **raiz do projeto alvo** com os achados que o humano já rejeitou.

- **Id estável** = `<categoria>|<path>|<resumo normalizado>`.
- Rodadas seguintes leem o baseline e suprimem achados com o mesmo id. O relatório cita quantos foram suprimidos.
- **Criar o arquivo só quando o humano rejeitar algo.** Sem rejeição, não existe baseline.
- **Validade:** cada linha tem `review_after`, por default data de rejeição + 90 dias. Vencida, a linha deixa de suprimir: o achado volta à lista de revisão e o relatório declara quantos voltaram.

Formato de cada linha:

```markdown
- `<id>` — rejeitado em <data>: <motivo dado pelo humano>; review_after: AAAA-MM-DD
```

WHY do id incluir o path: rejeitar um achado não pode silenciar o mesmo problema em outro arquivo. Se o path mudar, o achado volta à lista. Isso é aceitável e deve ser declarado no relatório.

---

## Saída

### 1. Fixes aplicados

| Path | O que mudou | Evidência | Gate antes / depois |
|---|---|---|---|

### 2. Lista para revisão

Agrupada por categoria, no formato `## [DRIFT]` do SKILL:

```markdown
## [DRIFT] <descrição curta>
**Arquivo**: <path>
**Problema**: <o que diverge>
**Impacto**: ALTO | MÉDIO | BAIXO
**Ação recomendada**: <próximo passo sugerido>
```

### 3. Denominador (obrigatório)

```
Preflight: modo <audit|safe-fix> · HEAD <sha> · branch <nome> · git status: <n> entradas
Inventário: <total> arquivos (<contagem por tipo>)
Cobertura: inventariados <n> · verificados por script <n> · lidos pelo modelo <n> · não examinados <n> (motivo: <lista>)
Fora do sweep: <lista com motivo>
Suprimidos pelo baseline: <n> · voltaram por review_after vencido: <n>
Gate: <nome, vermelhos antes → depois, novos vermelhos> | sem gate: 0 fixes automáticos
```

**Proibido "0 achados" sem denominador.** Zero achados sem o número de arquivos lidos não diz nada: pode ser uma população encolhida por glob errado.

---

## Completion

- [ ] Inventário feito e total registrado antes da varredura
- [ ] Lotes cobertos, ou lotes não cobertos declarados com motivo
- [ ] Cada achado com categoria e evidência
- [ ] Cada fix com evidência mecânica, verificação específica antes/depois e gate comparado por identidade
- [ ] Nenhum arquivo deletado
- [ ] Lista de revisão agrupada por categoria, no formato `[DRIFT]`
- [ ] Denominador declarado; baseline lido e supressões contadas (se existir)

## Failure modes

- **"0 achados" sem denominador:** glob errado vira população vazia e zero limpo. Conferir o total do PASSO 1 antes de aceitar.
- **Grep como prova de não-uso:** import dinâmico e referência por string não aparecem com grep de nome simples. Buscar também em YAML, hooks, workflows e strings.
- **Typo que é lógica:** "corrigir" um nome de função que o código chama dinamicamente quebra comportamento. Typo só vale em referência textual.
- **Baseline inflando supressão:** id genérico demais suprime achado novo. Por isso o path entra no id.
- **Sweep que para no meio:** repo grande sem lote ordenado por risco deixa o mais perigoso por último, e o relatório parece completo.

---

## Restrições

- **NUNCA deletar arquivo.** Obsoleto vai para lista.
- **NUNCA mudar lógica no auto-fix.** Só referência, path, texto e config duplicada idêntica.
- **NUNCA corrigir segurança.** Sinalizar e apontar `fullstack-security-audit`.
- **>20 fixes na rodada → alertar antes de aplicar.**
- **Sem gate → zero auto-fix.** Sem exceção.

---

## Gatilho recomendado

- Antes de release.
- Após refactor com mais de 500 linhas.
- Semanal.

Não rodar "sempre": sweep é caro e gera lista de revisão que alguém precisa ler. Rodar em todo commit transforma o relatório em ruído.
