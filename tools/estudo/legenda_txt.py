"""Legenda json3 do YouTube -> texto com um parágrafo por minuto ("[07m] ...").

Uso: python3 -I legenda_txt.py <arquivo.json3> [saida.txt]
Sem saída, imprime. Rodar com -I: a legenda é dado baixado, não código.
"""
import json
import sys


def converter(caminho):
    eventos = json.load(open(caminho, encoding="utf-8")).get("events", [])
    por_minuto = {}
    for ev in eventos:
        segs = ev.get("segs")
        if not segs:
            continue
        texto = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
        if not texto:
            continue
        minuto = int(ev.get("tStartMs", 0) // 60000)
        por_minuto.setdefault(minuto, []).append(texto)
    linhas = []
    for minuto in sorted(por_minuto):
        corpo = " ".join(por_minuto[minuto])
        corpo = " ".join(corpo.split())
        linhas.append(f"[{minuto:02d}m] {corpo}")
    return "\n".join(linhas) + "\n"


if __name__ == "__main__":
    saida = converter(sys.argv[1])
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(saida)
    else:
        sys.stdout.write(saida)
