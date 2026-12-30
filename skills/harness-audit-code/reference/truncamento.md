---
name: harness-audit-code-truncamento
kind: reference
type: skill
status: active
origin: native
parent: "[harness-audit-code](../SKILL.md)"
updated: 2026-12-24
---

# Modo `truncamento` — higiene da saída de ferramentas

Carregado pelo passo 3 do SKILL.md, só quando o modo `truncamento` foi escolhido.
Foco: como o harness captura, sanitiza e devolve a saída de ferramentas (shell,
busca, APIs, MCP) para a janela de contexto do modelo.

## Checagens (4 do modo)

**T1 — Explosão de contexto.** Verifique o que acontece quando uma ferramenta
devolve:
- 50.000 linhas de log;
- um JSON gigante;
- um arquivo minificado;
- saída binária.

Existe limite rígido de bytes ou tokens por chamada? Se não existe, o achado é
o próprio vazio.

**T2 — Truncamento inteligente.** Confirme se o corte:
- preserva início e fim, onde costumam estar o cabeçalho e o erro real;
- salva a saída completa em arquivo temporário;
- devolve ao modelo só os trechos, com aviso explícito do corte (quanto foi
  omitido) e o caminho do arquivo para consulta pontual.

Erro no meio do log também se perde. Verifique se linhas de erro são extraídas
e se o código de saída é sempre preservado.

**T3 — Higiene de payload.** Cheque se há remoção de lixo que queima tokens sem
valor (códigos ANSI de cor, barras de progresso repetidas, dumps binários), sem
alterar o conteúdo útil. Verifique também se o arquivo temporário:
- tem permissão restrita;
- tem prazo de limpeza;
- não expõe segredos.

**T4 — Ferramentas sem proteção.** Liste as ferramentas que não passam pela
camada de truncamento. Para cada uma, o limite atual, o tamanho testado e o que
se perde.

## Como testar sem risco

Tamanho testado vem de reprodução ou de leitura. Reprodução só com entrada
gerada localmente (`seq`, `yes | head`, arquivo sintético) dentro de sessão
descartável. Se o número veio só da leitura do código, escreva "lido no código".

## Colunas extras do modo

`Arquivo:linha | Cenário | Evidência | Severidade | Risco | Correção mínima | Ferramenta | Limite atual | Tamanho testado | O que se perde`

Na saída, feche com a implementação mínima recomendada para a camada de
truncamento, por exemplo cabeçalho mais cauda, arquivo temporário com permissão
restrita e limpeza por idade.

## Denominador

Conte T1 a T4 como checagens do modo. Em T4, cada ferramenta é item; aplique a
regra de amostragem do SKILL.md (seção "Amostragem em repo grande") se houver
mais de 15.
