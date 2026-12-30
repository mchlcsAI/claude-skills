---
origin: native
type: skill
status: active
version: "1.0.0"
kind: skill-proc
resolver-status: exposed
name: lesson-capture
description: "Use when: /lesson-capture — problema resolvido e verificado corrigiu crença errada; guarda a lição na forma mais barata que impede a repetição (teste, lint, pitfall, regra ou memória). Modo refresh audita lições antigas. Extrair skill da sessão ou formalizar workflow repetido é `evolve`."
triggers:
  positive:
    - "/lesson-capture"
    - "registra a lição disso"
    - "isso quase virou erro recorrente, guarda o aprendizado"
    - "audita as lições antigas contra o estado atual"
  negative:
    - "extrair skill nova da sessão (evolve)"
    - "workflow manual repetido 3 vezes (evolve MODO SKILLIFY)"
    - "melhorar o ambiente do agente (retro)"
    - "registrar evento ou progresso (audit-logging)"
updated: 2026-12-27
effort: medium
trigger: "/lesson-capture"
reads:
  - 06-GENERATED/tasks/lessons.md
  - 04-SYSTEM/scripts/run-gates.py
  - 04-SYSTEM/scripts/skill-lint.py
  - 04-SYSTEM/automation/skills/
writes:
  - 06-GENERATED/tasks/lessons.md
  - ~/.claude/projects/-Users-michelcsasznik-Obsidian-vault-michel/memory/
  - 04-SYSTEM/scripts/test-*.py
  - 04-SYSTEM/scripts/*.py
  - 04-SYSTEM/system/governance/schemas/*.json
  - 04-SYSTEM/automation/skills/<categoria>/<skill-dona>/SKILL.md
reviewed: 2026-11-15
reviewed-by: shield claude-opus-5-5 (2026-11-15)
reviewed-scope: "rascunho forge haiku; aguarda shield; fixes shield aplicados por forge"
---

> Adaptado de `EveryInc/compound-engineering-plugin` → `skills/ce-compound` (commit ee46dde, 2026-11-15, MIT).

Você guarda a lição de UM problema resolvido na forma mais barata que impede a
repetição. Lição não gravada some; lição gravada na forma errada custa leitura a
cada sessão. O critério é o efeito no agente futuro, não o tamanho do trabalho.

## Propósito

Transformar uma crença corrigida em artefato durável. Uma lição por execução.
Lição existente que ficou errada é atualizada, nunca duplicada.
O primeiro erro já basta: um erro pego por humano ou review ativa a skill. Não
espere a segunda ocorrência para pôr o check.

## Condições de Ativação

Ative quando a sessão tiver todos os itens:

1. Um problema foi resolvido E verificado (há evidência do efeito, não só suíte verde).
2. A resolução corrigiu uma crença errada: abordagem que falhou por motivo não óbvio,
   defeito que um review pegou, premissa falsa sobre comportamento, ou doc errado.
3. O aprendizado não está no código, nos testes ou nos gates atuais.

Ou ative em modo **refresh** quando o pedido for auditar lições antigas (obsoleta,
duplicada, contraditória). Se as palavras couberem nos dois modos, pergunte uma vez; sem resposta → capture.

## Quando NÃO usar

- Trabalho saiu como planejado: nenhuma crença foi corrigida. Não grave nada.
- Extrair um padrão da sessão para virar skill nova → `evolve`.
- Workflow manual repetido 3 ou mais vezes → `evolve` (MODO SKILLIFY).
- Melhorar terreno, gate ou ponteiro do agente em geral → `retro`.
- Append mecânico de evento ou receipt → `audit-logging`.
- Corrigir a saída pontual da sessão → corrija o artefato direto.

## Perfil de modelo

Perfil `bounded`: julgamento de contrafactual e escolha de forma. Não é tarefa de
escala: o executor de escopo fechado não decide se a lição merece registro.

## Protocolo de Execução

1. **Aplicar o contrafactual.** Pergunte: sem este registro, um agente futuro
   trabalhando no estado ATUAL do vault repetiria o erro, ou refaria investigação
   substancial? Se não, pare. Critério: resposta escrita com "sim" ou "não" e a
   razão em uma frase. Em "não", grave nada e reporte o motivo (seção Completion).
2. **Verificar se a lição já existe.** Leia `06-GENERATED/tasks/lessons.md` e o
   índice de memória (`MEMORY.md`). Busque a mesma crença. Critério: achou ou não
   achou, com o caminho do candidato. Achou e está errada → passo 5 (atualizar).
3. **Escolher a forma pela escada.** Tente de cima para baixo; fique com a primeira
   que segura a lição. Critério: forma escolhida e o motivo de as anteriores não
   servirem.
   - **a. Tipo, estrutura ou regra de lint** que torna o erro impossível ou o pega
     na análise estática (`04-SYSTEM/scripts/`, schema em
     `04-SYSTEM/system/governance/schemas/`). Entra no mesmo fix, executado via forge.
     Só conta se o caso plantado reprova sem a correção.
   - **b. Teste com negativo plantado** em `04-SYSTEM/scripts/test-*.py`, rodado por
     `04-SYSTEM/scripts/run-gates.py`. Só conta se o teste falha sem a correção.
   - **c. Hook** (`04-SYSTEM/system/hooks/`). Só proposta reportada: hook muda permissão.
   - **d. Pitfall na skill dona.** Seção `## Failure modes` ou pitfall da SKILL.md
     que trata o comportamento. Edite só a seção afetada. Registre que o hash da
     skill dona mudou; refresh do authority-manifest é proposto ao humano, não aplicado.
   - **e. Regra em policy ou CLAUDE.md.** Exige aprovação humana. Não edite. Reporte
     a proposta com o texto sugerido.
   - **f. Memória ou `lessons.md`.** Forma mais fraca. Use quando a lição não for
     enunciável como regra checável. Ver regra de subida abaixo.
4. **Gravar a forma escolhida.** Uma escrita por execução. Critério: arquivo
   gravado e lido de volta; para (b), o gate passa; para (a), o lint ou tipo passa
   no estado corrigido; para (d), rodar `skill-lint.py` (varredura padrão; não aceita arquivo como argumento) sem achado novo na skill dona.
   - (a) e (b) Antes de gravar o teste, lint ou tipo, confirme que ele reprova no
     caso plantado e passa no estado corrigido. Check que nunca reprovou não conta.
   - (f) Linha nova em `lessons.md` no formato `- AAAA-MM-DD: [skill-ou-area] lição curta`.
     Memória: arquivo novo na pasta de memória, seguindo o formato de um arquivo
     existente (frontmatter + 1 linha de índice em `MEMORY.md`).
5. **Atualizar a lição errada, não duplicar.** Se o passo 2 achou a versão antiga,
   separe por tipo. Em `06-GENERATED/tasks/lessons.md` (log só-append) grave linha
   nova `- AAAA-MM-DD: [skill-ou-area] corrige <data/linha da antiga>: lição curta`
   e nunca edite a antiga. Em arquivo de memória, edite no lugar, sem mudar path
   nem nome. Critério: zero duplicata da mesma crença no fim da execução.
6. **Reaplicar o contrafactual.** Depois de gravar um teste ou seção, reavalie: o
   que ainda se perderia? Só a parte não coberta pela forma nova entra como lição.
   Critério: a lição restante cita o artefato que a cobre.
   Se o check novo cobre regra que estava em prosa, remova a prosa coberta (na
   skill dona) ou, em CLAUDE.md ou policy, proponha a remoção com o texto exato.
   Critério: nenhuma regra fica duplicada entre prosa e check.

**Regra de subida na escada.** Se a lição for enunciável como regra checável
("nunca X quando Y", "X sem Z quebra W"), suba para (a) ou (b). Regra em prosa que
um script pode checar é dívida. Regra como dado vira script, não prosa.

**Modo refresh** (argumento `refresh` ou pedido de auditoria):

1. Liste as lições existentes: linhas de `lessons.md` e arquivos da pasta de memória.
   Critério: lista completa, sem amostragem.
2. Para cada uma, classifique: `atual`, `obsoleta` (o código ou a skill mudou),
   `duplicada` (outra cobre), `contraditória` (outra diz o oposto). Critério: uma
   classe por item, com a evidência (caminho e trecho).
3. Proponha corte ou atualização. Não aplique corte sem confirmação humana.
   Critério: lista de propostas com a ação e o motivo.

## Artefatos de Saída

- Forma gravada: teste, pitfall, linha em `lessons.md` ou arquivo de memória.
- Relatório final no formato do Completion.

## Completion

- [ ] Contrafactual respondido com sim/não e razão em uma frase.
- [ ] Se não: nada gravado, motivo reportado.
- [ ] Se sim: uma lição, uma forma, gravada e relida de volta.
- [ ] Forma escolhida é a mais barata da escada, e o motivo das anteriores está escrito.
- [ ] Teste, lint ou tipo novo: falha no caso plantado e passa no estado corrigido.
- [ ] Prosa coberta por check novo: removida da skill dona, ou remoção proposta com texto exato (CLAUDE.md, policy).
- [ ] Lição existente errada foi atualizada, não duplicada.
- [ ] Nenhuma escrita fora dos caminhos de `writes:`.

## Failure modes

- **Gravar por esforço**: a sessão foi longa, então a lição parece valer. Sintoma:
  lição sem crença corrigida. Defesa: o passo 1 exige a crença; esforço não conta.
- **Duplicar**: a lição já existe com outra redação. Sintoma: duas linhas ou dois
  arquivos com a mesma crença. Defesa: passo 2 antes de gravar; passo 5 atualiza.
- **Gate de verde grátis**: teste escrito que nunca reprovou. Sintoma: passa com e
  sem a correção. Defesa: passo 4(a) e 4(b) exigem a falha no caso plantado.
- **Esperar a repetição**: a lição fica sem check até o erro voltar. Sintoma: o
  mesmo erro pego por humano duas ou mais vezes sem check. Defesa: o primeiro erro já basta.
- **Prosa onde cabia script**: regra checável ficou em `lessons.md`. Sintoma: a
  mesma regra aparece de novo em outra sessão. Defesa: regra de subida na escada.
- **Editar regra de policy ou CLAUDE.md**: viola o contrato de emenda humana.
  Defesa: forma (e) só reporta.

## Restrições
- Na skill dona, edite só a seção de pitfall, salvo remoção de prosa coberta por
  check novo (passo 6). CLAUDE.md, policy e o resto da skill mudam por proposta,
  porque têm revisão própria.
- Hook sai como proposta reportada. Lint e tipo entram no mesmo fix, via forge. A
  escrita de teste é a forma (b), com negativo plantado.
- Em registro antigo, preserve caminho e wikilink: o log conta o que valia na data.
- Deixe o commit para o usuário ou o orquestrador, que revisam o conjunto.
