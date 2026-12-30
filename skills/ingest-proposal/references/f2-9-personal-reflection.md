---
name: f2-9-personal-reflection
kind: reference
type: skill
status: active
parent: "[ingest-proposal](../SKILL.md)"
created: 2026-10-10
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

# F2.9 Personal Reflection (superada pela F4)

> **A F2 não escreve reflexão.** Hoje `## Minha Síntese` é da F4-aprendizado: `pipeline-f4-run.py` propõe até 3 páginas por fire com `reflect: proposed`, e o humano troca para `true` ou `false`. Use esta página só para escrever a seção à mão.

**Princípio**: informação → conhecimento exige um passo de síntese pessoal. `reflect: true` é a resposta "sim" do humano à pergunta *"isso muda como eu trabalho?"*; nenhum agente se concede essa flag. Ver migration-triagem-binary.

## Quando ativar

- **Só `reflect: true`**: approved sem a flag não recebe Minha Síntese (a maioria).
- **Fora do escopo**: FIAP é material de estudo (preservar, não refletir).

## Template: seção adicionada ao final da source page

```markdown
## Minha Síntese

**O que muda:** <1-2 frases: como isto altera o que eu penso ou faço>

**Conexão pessoal:** <1 frase: como isto conecta com projeto/estudo/trabalho atual>

**Próximo passo:** <1 flag: ação concreta — ler X, testar Y, criar Z>
```

## Execução

**Sem bash**: é síntese, não extração. Quem escreve na página é o Nexus; esta skill não grava em `03-RESOURCES/`.

## Guardrails

- Não inventar ação se não há uma clara → "Nenhum próximo passo imediato".
- Conexão pessoal pode ser "sem conexão direta no momento".
- **Não condensar**: 3 campos obrigatórios, mesmo se curtos.
