---
origin: native
type: reference
status: active
version: "1.0.0"
kind: reference
parent: "[writing-for-agents](SKILL.md)"
resolver-status: not-exposed
name: prompt-review
description: "Branch de writing-for-agents para revisar um prompt existente (turno de chat ou prompt persistido) e devolver versão melhor. Cobre o que a skill-pai não cobre: ênfase, motivação, ação vs sugestão, exemplos, estrutura e autonomia."
updated: 2026-11-12
merged-from: "skill prompt-review (vault-michel), fundida em 2026-11-12"
---

# Revisão de prompt

Branch de [writing-for-agents](SKILL.md):
revisar um prompt que já existe e propor a versão melhor. A redação em si segue a
skill-pai (pointer, poda, no-op, instrução positiva, critério de conclusão). Esta
referência guarda só o que a pai não cobre.

Fonte das regras: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
(Anthropic, lida em 2026-09-28). A página tem um guia por modelo. Se o prompt mira
um modelo específico, cheque o guia desse modelo antes de recomendar ajuste de
verbosidade, effort ou progress updates: o default muda entre modelos.

## Classificar o alvo primeiro

- **Turno de chat** (pedido avulso): revisão leve. Cubra só Task, Output e Ação vs
  sugestão. O modelo infere o resto, e revisão pesada custa mais que o ganho.
- **Prompt persistido** (system prompt, agente, skill, CLAUDE.md, template de API):
  checklist completa. Aqui o custo de um prompt ruim se repete a cada execução, e
  esse custo justifica a revisão inteira.

## Checklist

Itens já cobertos pela skill-pai (não repita aqui): instrução positiva (§Negação),
critério de conclusão (§Steps), poda e no-op (§Poda), leading word (§Leading words),
critério de sucesso (§Completion).

1. **Task.** Teste do colega: alguém sem contexto seguiria o prompt? Verbo
   imperativo ("Escreva...", "Liste...") rende mais que pergunta ("Você pode...?"),
   porque pergunta deixa o modelo decidir se obedece.
2. **Input.** Tom, audiência e formato necessários estão presentes? Sem eles o
   modelo chuta, e o chute varia entre runs.
3. **Output.** Formato explícito (markdown, JSON, prosa, tamanho). Passos numerados
   quando a ordem importa.
4. **Motivação.** Cada regra traz o porquê. "NEVER use ellipses" rende menos que
   "o texto vai para TTS, que não pronuncia reticências". O modelo generaliza a
   partir da explicação; a regra nua ele só aplica onde reconhece o gatilho.
5. **Ênfase calibrada.** `CRITICAL`, `MUST`, `IMPORTANT` e caixa alta causam
   overtrigger em modelos recentes. Troque por linguagem normal ("Use esta tool
   quando..."). Remova "se em dúvida, use X", que empurra o modelo para o default
   errado em casos que o autor nem previu.
6. **Ação vs sugestão.** Se o autor quer a mudança feita, o verbo é imperativo
   ("Mude esta função"). "Pode sugerir mudanças?" gera só sugestão.
7. **Estrutura.** Instruções, contexto, exemplos e input variável separados por tags
   XML consistentes (`<instructions>`, `<context>`, `<example>`). Em contexto longo,
   os documentos vão no topo e a pergunta no fim: o modelo responde melhor quando a
   pergunta é o último token que ele lê.
8. **Exemplos.** Few-shot só se resolve problema observado no prompt. Quando houver,
   são 3–5, relevantes, diversos e dentro de `<example>`. Exemplos parecidos demais
   viram padrão copiado, com as mesmas palavras e a mesma estrutura em todo output.
9. **Estilo espelhado.** O estilo do prompt puxa o da saída: prompt cheio de bullets
   gera saída cheia de bullets. Combine o estilo do prompt com o desejado.
10. **Escopo e autonomia** (prompts agênticos). Limita overengineering (arquivos
    extras, abstrações não pedidas)? Nomeia as ações que exigem confirmação
    (destrutivas, irreversíveis, visíveis a terceiros)? Diz quando usar subagente e
    quando trabalhar direto?
11. **Grounding** (prompts agênticos). Manda ler o arquivo antes de afirmar algo
    sobre ele? Manda resolver o problema em geral, não só passar no teste?
12. **Contexto e memória.** Inclui estado atual e decisões anteriores? Precisa
    carregar algo de sessões anteriores, e se precisa, de onde?

## Regras de avaliação

- Termo vago ("bom", "detalhado", "profissional") vira critério concreto. Sem isso
  o modelo define o termo sozinho, e a definição muda de run para run.
- Prompt que tenta fazer muita coisa: sugira dividir em etapas encadeadas (rascunho,
  revisão contra critérios, refinamento). Uma etapa com três objetivos conflita.
- Não adicione bloco de exemplo do doc só porque ele existe. Adicione só o que
  resolve problema observado no prompt revisado.

## Formato de saída

```
## Análise

Alvo: [turno de chat | prompt persistido]

### O que funciona
[Pontos fortes, específicos]

### Problemas
[Cada issue com o item da checklist e o porquê de prejudicar]

### Versão melhorada
[Prompt reescrito, pronto para usar]
```

Cada reescrita explica o que mudou e por quê. Sem a explicação, quem recebe a versão
nova não sabe se a mudança era necessária, e a próxima revisão repete o trabalho.

## Restrições

- Aponte problemas reais. Elogio genérico não ajuda quem vai reescrever o prompt.
- Não adicione complexidade que o prompt original não precisa.
- Prompt já sólido: diga isso e foque em 1–2 refinamentos.
- Responda no idioma do usuário.

## Completion

- [ ] Alvo classificado (chat ou persistido) e checklist aplicada na profundidade certa.
- [ ] Cada problema cita o item da checklist e o porquê de prejudicar.
- [ ] Versão melhorada entregue, com o que mudou e por quê.
