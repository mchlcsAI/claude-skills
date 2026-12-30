---
status: active
type: standards
kind: doc
name: marketing-system-standards
title: "Marketing System — Standards"
version: 1.0.0
updated: 2026-12-24
reviewed: 2026-12-24
reviewed-by: claude-opus-5-6
reviewed-scope: "Lido inteiro em 2026-12-24, com paths, comandos e modos citados conferidos no disco. As correções desta data foram propostas pelo próprio revisor e aplicadas pelo forge (W11); sem segundo revisor."
---

# Padrões do Marketing System

## Voz da marca (toda entrega)

- **Tom:** direto, técnico-acessível, profundidade real
- **Nunca:** guru motivacional, frases de calendário, linguagem corporativa
- **Sempre:** dados concretos, exemplos reais, frameworks acionáveis
- **Idioma:** português brasileiro (prompts DALL-E: inglês)

## Paleta visual padrão

| Uso | Cor |
|---|---|
| Fundo principal | `#0d0d0d` ou `#111827` |
| Acento primário | `#3b82f6` (azul elétrico) ou `#14b8a6` (teal) |
| Texto principal | `#f9fafb` |
| Texto secundário | `#9ca3af` |
| Acento alternativo | `#f97316` (laranja tech — uso pontual) |

Tipografia: system fonts com fallback (`-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif`)

## Critérios de qualidade por entrega

### Texto e roteiro (`content-creation`)
- Hook para scroll em <10 palavras
- Thread: progressão lógica clara (cada tweet leva ao próximo)
- Post único: funciona standalone sem contexto
- Reply: humano, 1-3 linhas, não agressivo
- Vídeo (YouTube): roteiro com gancho nos primeiros 15s, CTA único

### Site (spec `canvas`) e documento HTML (`visual-design`)
- HTML completo e funcional — zero placeholders sem exemplo
- Responsivo: 375px / 768px / 1280px
- Leitura do documento <90s (one-pager) ou <5s/slide (deck)
- Newsletter: inline CSS, largura máx. 600px

### Prompt de imagem (`marketing-content-design` MODO 3)
- Prompts DALL-E em inglês
- Prompt sempre inclui: subject + estilo + composição + paleta + mood + ratio + qualidade
- Série: DNA visual documentado e reutilizável
- Nunca depende de texto legível na imagem

## Anti-padrões

- ❌ Peça visual definindo estratégia de marca — isso é de `content-creation` MODOS 1–4
- ❌ Conteúdo genérico sem contexto da marca
- ❌ HTML com dependências não declaradas
- ❌ Prompts DALL-E em português
- ❌ Posts sem hook
