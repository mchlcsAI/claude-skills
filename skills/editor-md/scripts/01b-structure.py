#!/usr/bin/env python3
"""editor-md etapa 1b: passos estruturais que eram regex puro e rodavam no Haiku.

Três transformações mecânicas num .md convertido de PDF:
  1. linha em MAIÚSCULAS seguida de conteúdo vira `## Título` (só se passar
     todas as regras de eh_candidata; sigla isolada e linha de tabela não viram)
  2. header vazio é removido: nenhuma linha não vazia antes do próximo header de
     nível igual ou maior, nem antes do fim do arquivo
  3. marcador de lista `* `, `• ` ou `+ ` no início de linha vira `- `

Por que script e não LLM: são regex sem julgamento. Rodar no Haiku gastava
tokens em chunks de 30KB e ainda podia mudar o texto sem aviso. Juntar parágrafo
quebrado e restaurar acento continuam no LLM porque exigem semântica.

Por que frontmatter e bloco de código ficam protegidos: falso positivo aqui apaga
estrutura de estudo. Uma linha `TAGS` dentro do YAML não é título, e um `# comentário`
dentro de cerca de código não é header. Cerca sem fechamento protege o resto do
arquivo, porque na dúvida o script não mexe.

Idempotente: a remoção de header roda até o ponto fixo, porque remover um header
filho pode deixar o pai vazio. Assim a segunda rodada não tem nada a fazer.

Uso:
    01b-structure.py [arquivo_ou_dir] [--dry-run]

--dry-run imprime o resumo e não grava. Sem ele, grava nos .md alvo.
Fontes lidas: os .md do alvo. Escreve neles, salvo --dry-run.
Exit codes: 0 processou (com ou sem mudança) | 2 caminho não existe.
"""

import os
import re
import sys

HEADER_RE = re.compile(r"^(#{1,6})(?:[ \t]|$)")
# Linha que começa com marcador de lista numerada, bullet ou citação. Essas não
# são candidatas a header mesmo se estiverem em maiúsculas (`1. ITEM UM` é item).
LISTA_OU_CITACAO_RE = re.compile(r"^(?:\d+[.)]|[-*+•>])[ \t]")
# Marcador a normalizar. `-` já está certo, por isso não entra no padrão.
MARCADOR_RE = re.compile(r"^([ \t]*)[*•+][ \t]+")


def nivel_header(linha: str) -> int:
    # Header só vale com `#` na coluna 0. Recuo antes de `#` não é header no Markdown.
    m = HEADER_RE.match(linha)
    return len(m.group(1)) if m else 0


def eh_candidata(linha: str) -> bool:
    """Decide se a linha é título em caixa-alta. Cada regra existe por um negativo real.

    - ≥2 palavras com letra: sigla isolada (`STF`, `CPC`) não é título.
    - ≤80 caracteres: parágrafo em maiúsculas por ênfase é longo demais para título.
    - sem `.`, `,` ou `;` no fim: frase terminada não é título.
    - sem `|`: linha de tabela não vira header.
    - sem marcador de lista ou header: já tem estrutura própria.
    - todas as letras em maiúsculas: basta uma minúscula para reprovar.
    """
    s = linha.strip()
    if not s or "|" in s or LISTA_OU_CITACAO_RE.match(s) or nivel_header(s):
        return False
    if len(s) > 80 or s[-1] in ".,;":
        return False
    palavras = [w for w in s.split() if any(c.isalpha() for c in w)]
    if len(palavras) < 2:
        return False
    letras = [c for c in s if c.isalpha()]
    return bool(letras) and not any(c.islower() for c in letras)


def marca_protegidas(linhas: list[str]) -> list[bool]:
    """Marca linhas que o script não pode tocar: frontmatter e blocos de código."""
    prot = [False] * len(linhas)
    if linhas and linhas[0].strip() == "---":
        # Sem `---` de fechamento, o fim vira a última linha: o arquivo inteiro fica
        # protegido. Preferimos não mexer a arriscar estrutura de um YAML mal fechado.
        fim = next((j for j in range(1, len(linhas)) if linhas[j].strip() == "---"), len(linhas) - 1)
        for j in range(fim + 1):
            prot[j] = True
    dentro = False
    for j, linha in enumerate(linhas):
        if linha.lstrip().startswith(("```", "~~~")):
            prot[j] = True
            dentro = not dentro
        elif dentro:
            prot[j] = True
    return prot


def converte_headers(linhas: list[str], prot: list[bool], stats: dict) -> list[str]:
    # Candidatas são calculadas sobre o texto ORIGINAL, antes de converter qualquer
    # linha. Sem isso, duas linhas em caixa-alta seguidas viram dois headers e o
    # passo de remoção apaga o primeiro, que era texto.
    candidata = [not prot[i] and eh_candidata(linhas[i]) for i in range(len(linhas))]
    saida = list(linhas)
    for i, linha in enumerate(linhas):
        if not candidata[i] or i + 1 >= len(linhas):
            continue
        prox = linhas[i + 1]
        # Regra: a linha seguinte precisa ser conteúdo, não vazia e não header nem candidata.
        if not prox.strip() or nivel_header(prox) or candidata[i + 1]:
            continue
        saida[i] = "## " + linha.strip()
        stats["headers_criados"].append((i + 1, saida[i]))
    return saida


def remove_headers_vazios(linhas: list[str], origem: list[int], stats: dict) -> list[str]:
    # Remove um por vez e refaz a checagem: remover um header filho vazio pode deixar
    # o pai sem conteúdo. O laço para só quando nada mais é removido (ponto fixo).
    while True:
        prot = marca_protegidas(linhas)
        alvo = None
        for i, linha in enumerate(linhas):
            nivel = nivel_header(linha)
            if not nivel or prot[i]:
                continue
            tem_conteudo = False
            for j in range(i + 1, len(linhas)):
                nivel_j = nivel_header(linhas[j])
                # Fim da seção: header de nível igual ou maior (número menor ou igual).
                if not prot[j] and nivel_j and nivel_j <= nivel:
                    break
                # Sub-header e linha protegida contam como conteúdo. Conservador: na
                # dúvida o header fica, porque apagar estrutura é o erro caro.
                if linhas[j].strip():
                    tem_conteudo = True
                    break
            if not tem_conteudo:
                alvo = i
                break
        if alvo is None:
            return linhas
        stats["headers_removidos"].append((origem[alvo], linhas[alvo]))
        del linhas[alvo]
        del origem[alvo]


def normaliza_listas(linhas: list[str], origem: list[int], stats: dict) -> list[str]:
    prot = marca_protegidas(linhas)
    saida = []
    for i, linha in enumerate(linhas):
        m = None if prot[i] else MARCADOR_RE.match(linha)
        if m:
            nova = f"{m.group(1)}- " + linha[m.end():]
            stats["listas"].append((origem[i], linha.strip()[:60]))
            saida.append(nova)
        else:
            saida.append(linha)
    return saida


def processa_texto(texto: str) -> tuple[str, dict]:
    linhas = texto.split("\n")
    origem = list(range(1, len(linhas) + 1))
    stats = {"headers_criados": [], "headers_removidos": [], "listas": []}

    prot = marca_protegidas(linhas)
    linhas = converte_headers(linhas, prot, stats)
    linhas = remove_headers_vazios(linhas, origem, stats)
    linhas = normaliza_listas(linhas, origem, stats)
    return "\n".join(linhas), stats


def processa_arquivo(path: str, dry_run: bool) -> bool:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        original = f.read()
    novo, stats = processa_texto(original)
    if novo == original:
        return False

    print(
        f"{path}: headers criados {len(stats['headers_criados'])}, "
        f"vazios removidos {len(stats['headers_removidos'])}, "
        f"listas normalizadas {len(stats['listas'])}"
    )
    for n, texto in stats["headers_criados"]:
        print(f"  +L{n} criado: {texto[:80]}")
    for n, texto in stats["headers_removidos"]:
        print(f"  -L{n} removido vazio: {texto[:80]}")
    for n, texto in stats["listas"]:
        print(f"  ~L{n} lista: {texto}")

    if not dry_run:
        with open(path, "w", encoding="utf-8") as f:
            f.write(novo)
    return True


def coleta(alvo: str) -> list[str]:
    if os.path.isfile(alvo):
        return [alvo]
    if os.path.isdir(alvo):
        return sorted(
            os.path.join(raiz, nome)
            for raiz, _, nomes in os.walk(alvo)
            for nome in nomes
            if nome.endswith(".md")
        )
    return []


def main(argv: list[str]) -> int:
    dry_run = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    alvo = args[0] if args else "."
    if not os.path.exists(alvo):
        print(f"caminho não existe: {alvo}", file=sys.stderr)
        return 2
    paths = coleta(alvo)
    mudados = sum(1 for p in paths if processa_arquivo(p, dry_run))
    print(f"Step 1b done: {mudados}/{len(paths)} files modified" + (" (dry-run)" if dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
