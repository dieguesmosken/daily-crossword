#!/usr/bin/env python3
"""Valida um puzzle de palavras cruzadas 15x15 com as mesmas regras do Space.

Regras:
  1. Cada palavra cabe na grade 15x15 e seus cruzamentos concordam.
  2. Toda sequencia de 2+ letras (horizontal ou vertical) e exatamente
     uma resposta da lista (mesmas celulas, mesmas letras, mesma direcao).
  3. Toda celula com letra pertence a pelo menos uma resposta.
  4. Todas as celulas com letra formam um unico componente conexo.
  5. A numeracao segue a ordem de leitura (linha a linha, esquerda p/ direita).

Uso:
  python3 validate_puzzle.py entrada.json [-o saida.json]
Com -o, grava o puzzle normalizado (com `num` calculado) no arquivo de saida.
Sem -o, apenas valida e imprime o resumo.
"""
import json
import sys
from collections import deque

SIZE = 15


def build_grid(words):
    grid = [[None] * SIZE for _ in range(SIZE)]
    for word in words:
        w, r, c, d = word["w"], word["r"], word["c"], word["d"]
        if d == "A":
            dr, dc = 0, 1
        elif d == "D":
            dr, dc = 1, 0
        else:
            raise ValueError(f"direcao invalida {d!r} em {w!r}")
        if not (0 <= r < SIZE and 0 <= c < SIZE):
            raise ValueError(f"palavra {w!r} comeca fora da grade")
        end_r = r + dr * (len(w) - 1)
        end_c = c + dc * (len(w) - 1)
        if not (0 <= end_r < SIZE and 0 <= end_c < SIZE):
            raise ValueError(f"palavra {w!r} sai da grade")
        for i, ch in enumerate(w):
            rr, cc = r + dr * i, c + dc * i
            if grid[rr][cc] is not None and grid[rr][cc] != ch:
                raise ValueError(
                    f"cruzamento em conflito em ({rr},{cc}): "
                    f"{grid[rr][cc]!r} x {ch!r} (palavra {w!r})"
                )
            grid[rr][cc] = ch
    return grid


def find_runs(grid):
    """Retorna todas as sequencias maximais de 2+ letras: (dir, r, c, texto)."""
    runs = []
    for r in range(SIZE):
        c = 0
        while c < SIZE:
            if grid[r][c] is not None:
                start = c
                while c < SIZE and grid[r][c] is not None:
                    c += 1
                if c - start >= 2:
                    runs.append(("A", r, start, "".join(grid[r][start:c])))
            else:
                c += 1
    for c in range(SIZE):
        r = 0
        while r < SIZE:
            if grid[r][c] is not None:
                start = r
                while r < SIZE and grid[r][c] is not None:
                    r += 1
                if r - start >= 2:
                    runs.append(
                        ("D", start, c, "".join(grid[rr][c] for rr in range(start, r)))
                    )
            else:
                r += 1
    return runs


def compute_numbering(grid):
    """Numera as celulas que iniciam uma resposta, em ordem de leitura."""
    numbers = {}
    n = 0
    for r in range(SIZE):
        for c in range(SIZE):
            if grid[r][c] is None:
                continue
            starts_across = (c == 0 or grid[r][c - 1] is None) and (
                c + 1 < SIZE and grid[r][c + 1] is not None
            )
            starts_down = (r == 0 or grid[r - 1][c] is None) and (
                r + 1 < SIZE and grid[r + 1][c] is not None
            )
            if starts_across or starts_down:
                n += 1
                numbers[(r, c)] = n
    return numbers


def validate(puzzle):
    words = puzzle["words"]
    errors = []
    grid = build_grid(words)

    # Cada celula com letra pertence a pelo menos uma resposta.
    covered = [[False] * SIZE for _ in range(SIZE)]
    for word in words:
        dr, dc = (0, 1) if word["d"] == "A" else (1, 0)
        for i in range(len(word["w"])):
            covered[word["r"] + dr * i][word["c"] + dc * i] = True
    for r in range(SIZE):
        for c in range(SIZE):
            if grid[r][c] is not None and not covered[r][c]:
                errors.append(f"celula ({r},{c}) com letra sem resposta")

    # Toda sequencia de 2+ letras e exatamente uma resposta.
    word_keys = {(w["d"], w["r"], w["c"], w["w"]) for w in words}
    runs = find_runs(grid)
    if len(runs) != len(words):
        errors.append(
            f"sequencias na grade ({len(runs)}) != respostas ({len(words)})"
        )
    for d, r, c, text in runs:
        if (d, r, c, text) not in word_keys:
            errors.append(f"sequencia {d} ({r},{c}) {text!r} nao e uma resposta")

    # Conectividade.
    letters = [(r, c) for r in range(SIZE) for c in range(SIZE) if grid[r][c]]
    if letters:
        seen = {letters[0]}
        queue = deque([letters[0]])
        while queue:
            r, c = queue.popleft()
            for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if (
                    0 <= rr < SIZE
                    and 0 <= cc < SIZE
                    and grid[rr][cc] is not None
                    and (rr, cc) not in seen
                ):
                    seen.add((rr, cc))
                    queue.append((rr, cc))
        if len(seen) != len(letters):
            errors.append(
                f"grade desconectada: {len(seen)} de {len(letters)} celulas alcancaveis"
            )

    # Numeracao em ordem de leitura.
    numbers = compute_numbering(grid)
    normalized_words = []
    for word in words:
        num = numbers.get((word["r"], word["c"]))
        if num is None:
            errors.append(f"palavra {word['w']!r} nao comeca numa celula numerada")
            continue
        if "num" in word and word["num"] != num:
            errors.append(
                f"palavra {word['w']!r}: num {word['num']} != calculado {num}"
            )
        normalized_words.append({**word, "num": num})

    letter_count = sum(1 for row in grid for cell in row if cell is not None)
    summary = {
        "words": len(words),
        "letters": letter_count,
        "runs": len(runs),
        "themed_7plus": sum(1 for w in words if len(w["w"]) >= 7),
    }
    return errors, normalized_words, summary


def main():
    if len(sys.argv) < 2:
        print("uso: validate_puzzle.py entrada.json [-o saida.json]", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as fh:
        puzzle = json.load(fh)
    try:
        errors, normalized, summary = validate(puzzle)
    except ValueError as exc:
        print(f"INVALIDO: {exc}")
        sys.exit(1)
    if errors:
        print("INVALIDO:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    print(
        f"VALIDO: {summary['words']} respostas, {summary['letters']} letras, "
        f"{summary['runs']} sequencias, {summary['themed_7plus']} com 7+ letras"
    )
    if "-o" in sys.argv:
        out_path = sys.argv[sys.argv.index("-o") + 1]
        out = {k: v for k, v in puzzle.items() if k != "words"}
        out["words"] = normalized
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print(f"normalizado em {out_path}")


if __name__ == "__main__":
    main()
