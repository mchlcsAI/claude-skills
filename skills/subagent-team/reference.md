---
type: reference
status: active
kind: reference
name: subagent-team-pitfalls
parent: 04-SYSTEM/automation/skills/orchestration/subagent-team/SKILL.md
updated: 2026-12-24
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W9); sem segundo revisor."
reviewed-by: claude-opus-5-6
reviewed: 2026-12-24
---
## Contents

- [Contrato de retorno: subagente propõe, orquestrador grava](#contrato-de-retorno-subagente-propõe-orquestrador-grava)
- [Lote, timeout e re-contagem](#lote-timeout-e-re-contagem)
- [Auto-relato vs filesystem](#auto-relato-vs-filesystem)
- [Links e análise profunda](#links-e-análise-profunda)
- [Ondas de exec-spec](#ondas-de-exec-spec)
- [Git: subagente não commita](#git-subagente-não-commita)
- [Paralelo em worktree](#paralelo-em-worktree)
- [Checklist pós-subagente (orquestrador)](#checklist-pós-subagente-orquestrador)

# Subagent Team — Pitfalls (referência)

Consultar quando um batch de subagentes falhar, der timeout ou produzir saída suspeita. Mantido em arquivo separado para não soterrar o protocolo de execução (R3: inline o que todo branch precisa; referência o que só alguns alcançam).

Os casos abaixo vêm de batches rodados no runtime anterior, aposentado em 2026-09-26. Os padrões valem; os números de lote e timeout são calibração daquele runtime e devem ser remedidos com a ferramenta `Agent`.

## Contrato de retorno: subagente propõe, orquestrador grava

Regra que atravessa todos os casos abaixo:

- Só o `nexus` dispara os writers: `pipeline-f1-run.py`, `f1-merge.py`, `f2-materialize.py` e `pipeline-receipts.py seal`.
- Subagente retorna JSON ou texto com a proposta (conteúdo de página, entrada de manifest, decisão, resumo). Não grava source page, `.raw/.manifest.json`, `.pipeline-state.json`, receipt nem arquivo de archive.
- Por que: escrita concorrente corrompe manifest e state (dois subagentes escrevendo o mesmo JSON perdem uma das escritas), e um subagente em timeout deixa página criada sem o move de archive nem o manifest correspondente. Um único escritor, depois de validar o retorno, elimina as duas classes de falha.
- Exceção: `forge` escreve código, mas só nos arquivos do escopo briefado, um escritor por arquivo.

Fluxo que o orquestrador segue:
1. Dispara N chamadas `Agent` na mesma mensagem, cada uma pedindo proposta em formato fixo.
2. Valida cada retorno contra o formato antes de qualquer efeito (o validador do pipeline faz isso para ResultPackets).
3. Efetiva uma vez, pelo caminho único: página e estado do pipeline pelo writer; arquivo de sistema pelo `forge`; fila, log e `hot.md` pelo próprio Nexus.
4. Confere no filesystem que o efeito existe. Retorno não é prova.

Quando um subagente falha em formato, o caminho é re-briefar pedindo proposta de novo. Ele não é autorizado a corrigir escrevendo sozinho.

## Lote, timeout e re-contagem

Calibração medida no runtime anterior (2026-06-28 e 2026-07-12), para trabalho de processamento de arquivos:

- Cap duro: 50 arquivos por dispatch. Acima de ~30 por subagente o tempo cresce rápido e o timeout de 600s aparece.
- Chunk interno de 8–10 arquivos por chamada; chunks de 15–20 desaceleram cada chamada.
- Acima de 150 arquivos: dividir em ondas. Dispara a onda 1, re-conta o que sobrou, dispara a onda 2.
- Sempre re-contar depois do retorno. Silêncio não é falha, e retorno "completo" não é evidência. Contagem por `grep -rL` ou `find` sobre o alvo.
- Recuperação de timeout: varrer as lacunas programaticamente e re-disparar em lotes ≤10 (retry rápido, sem risco de timeout).
- Retry usa o **caminho real atual** do arquivo, não o do lote original: arquivos podem ter sido movidos por uma fase anterior.

Para o pipeline de ingest, o tamanho de lote de F1 é o do `pipeline-f1-run.py` (shards de 20), não este.

## Auto-relato vs filesystem

**Sintoma (2026-07-06):** subagente reportou "25/25 arquivos patchados", mas a auditoria no filesystem achou 0/25 com a seção esperada. O subagente verificou a intenção, não o efeito; rate limit (HTTP 429) também causa perda silenciosa com status "completed".

**Regra:** depois de cada batch, o orquestrador audita o efeito, nunca o relato:

```bash
# Para cada arquivo do batch, confirma que o efeito aconteceu
while IFS= read -r f; do
  grep -q "## Minha Síntese" "$f" 2>/dev/null && echo "OK" || echo "MISSING: $f"
done < batch_file_list.txt
```

Redobre a auditoria quando houve 429, timeout parcial ou lote com mais de 25 itens.

## Links e análise profunda

Caso de 2026-06-23 (análise profunda de >100 source pages em 3 subagentes):

- **Sintoma:** wikilinks apontavam para caminhos inexistentes porque o gerador de links não casava com a estrutura do vault. Cada subagente inventou sua própria estratégia de resolução; a qualidade variou muito entre lotes (0, 2 e 24 absorções).
- **Causa:** instrução aberta ("resolva os links") em vez de regra fixa.
- **Padrão que funciona:**
  1. Reparar links **antes** da delegação, pelo orquestrador. Subagente não gasta contexto em resolução de caminho.
  2. Dar a regra fixa no brief: "para cada wikilink, confira o caminho exato; se não existir, procure pelo basename em `concepts/` e `entities/`; se achar, proponha a absorção ali."
  3. Pós-delegação: o orquestrador roda checagem de links e propõe stubs faltantes. Stubs são criados pelo caminho de escrita, nunca por subagente.
- **Lição:** subagente de análise devolve propostas de absorção e reflexão. Reparo de link é preocupação do orquestrador, antes ou depois, nunca durante.

Para cada proposta de absorção, o orquestrador confere a página-alvo antes de gravar, porque proposta de subagente pode apontar para o arquivo errado.

## Ondas de exec-spec

Quando um exec-spec define N unidades independentes (um `resumo.md` por pasta, por exemplo), cada unidade é uma tarefa de retorno. O subagente devolve o conteúdo do resumo; o orquestrador grava depois de validar.

1. **Valide o inventário contra o filesystem antes de disparar.** O inventário do spec pode divergir do disco. Confirme contagem de pastas, arquivos por pasta e estimativa de tokens.
2. **Busque metadados de exibição antes.** Extraia `disciplina:`, `concurso:`, `provider:` de um arquivo de amostra por pasta, com grep, e passe o valor exato no brief. Subagente não deve adivinhar.
3. **Dispare em lotes de 3 chamadas `Agent` por mensagem.** Ordene por tamanho: pastas leves primeiro (feedback rápido), pesadas por último.
4. **Sobreponha as ondas.** Enquanto a onda 1 roda, pré-busque o inventário das ondas seguintes.
5. **Passe os nomes EXATOS.** Sufixos como `-prof-fabio-dutra` ou `-somente-em-pdf` precisam ser preservados. O brief diz: "o wikilink deve usar o basename EXATO do arquivo, sem `.md`."
6. **Divida dentro do brief, não na ferramenta.** Pasta grande (tier P, >900K tokens) vira 3–5 lotes no texto do pedido; tier M, 2 lotes; tier L, 1 lote. O subagente gerencia os lotes internamente e devolve um retorno único.
7. **Verifique depois de cada onda no filesystem:**
   ```bash
   for d in */; do [ -f "$d/resumo.md" ] && echo "OK $d" || echo "FALTA $d"; done
   grep -rl "^grade:\|^tese:" */resumo.md   # deve sair vazio
   ```

**Pitfall (awk):** um subagente checou o campo proibido com `awk '/tese/'`, que casou "Estratégia" pelo substring. Use `grep -E "^tese:"` (âncora e dois-pontos), não substring.

## Git: subagente não commita

**Caso de 2026-06-28:** dois subagentes de tradução rodaram `git add` e `git commit` sozinhos (`4465615`, `45ac893`). O orquestrador só percebeu porque `git status` veio limpo: os arquivos "novos" já estavam em HEAD. Resultado: histórico fragmentado com mensagens enganosas e um commit que não passou por revisão.

Instrução que todo brief de escrita carrega:

```
Não execute git add, git commit ou git push. Retorne a proposta; o orquestrador
revisa, commita e envia.
```

Protocolo do orquestrador após o batch: `git log --oneline -5` para ver commits inesperados e revisar o conteúdo antes de qualquer push.

## Paralelo em worktree

Fonte: aihero.dev/skills-implement-spec (2026-11-15).

- **Review no meio do paralelo**: trabalho ainda não integrado parece falha e dispara rebuild. Review e fix rodam uma vez, depois que tudo integrou.
- **Teste verde falso em worktree**: fixture no gitignore, banco local ou credencial ausente faz o teste ser pulado e reportar verde. Nessas tarefas, verifique no checkout principal e confira o denominador (`skipped`).
- **Arquivo compartilhado entre tarefas paralelas** (catálogo, registry, tipos compartilhados): declare dependência entre elas ou fixe os nomes no brief; o worktree só adia a colisão para o merge.
- **Loop de fix sem parada**: depois do fix, rode checks focados nos achados corrigidos e pare. Um segundo review amplo não converge.

## Checklist pós-subagente (orquestrador)

Depois que todos os subagentes retornaram (ou estouraram o timeout), o orquestrador faz, nesta ordem:

1. **Valide os retornos** contra o formato pedido. Descarte o que não validar e re-briefe.
2. **Grave pelo caminho único** (writer do pipeline para página e estado, `forge` para arquivo de sistema), em um passo só por arquivo.
3. **Dedup:** procure páginas com o mesmo basename em raiz e em subpasta de categoria. Mantenha a categorizada. O `f2-materialize.py` já recusa páginas divergentes; confira antes de gravar por fora.
4. **Realoque raiz:** página de source solta na raiz vai para a subpasta de categoria.
5. **Archive:** o que ainda estiver em `00-INBOX/clippings/` após o materialize vai para o archive datado. Move só pelo caminho de escrita.
6. **Manifest:** uma única atualização atômica para todas as entradas novas (chave com e sem extensão, `alias_of` na chave secundária). Feita pelo writer, nunca por subagente.
7. **Páginas finas:** `find` com `-newer` no marcador e `wc -l`. Página abaixo de 30 linhas para fonte acima de 10 KB é candidata a expansão; a expansão é proposta de subagente, gravada pelo orquestrador.
8. **Spot-check F2:** leia 3 páginas aleatórias e confira tese central, resolução de links e preservação de informação.
9. **Placeholder:** `grep -r "A ser analisado" 03-RESOURCES/sources/ | wc -l` deve ficar perto de zero depois das reflexões.
10. **Auditoria de timeout:** para cada subagente que estourou, confira no filesystem o que existe e o que falta. Re-dispare o retry com os caminhos atuais, pedindo proposta; grave o que foi validado.
