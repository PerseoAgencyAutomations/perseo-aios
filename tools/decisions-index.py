#!/usr/bin/env python3
"""Regenera decisions/index.md a partir dos cabeçalhos de decisions/log.md.
Preserva a coluna Estado das linhas já existentes (casada por linha do log)."""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
log = root / "decisions" / "log.md"
idx = root / "decisions" / "index.md"
estado = {}
if idx.exists():
    for l in idx.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|.*\[log\.md:(\d+)\].*\|\s*([^|]*)\|\s*$", l)
        if m: estado[m.group(1)] = m.group(2).strip()
rows = []
bloco = False  # cabeçalho dentro de bloco de código é exemplo, não decisão
for i, l in enumerate(log.read_text(encoding="utf-8").splitlines(), 1):
    if l.startswith("```"):
        bloco = not bloco
        continue
    if bloco:
        continue
    m = re.match(r"^##\s+(\d{4}-\d{2}-\d{2})\s*[—·\-–|]*\s*(.*)$", l)
    if m: rows.append((m.group(1), m.group(2).strip(), i))
    elif l.startswith("## ") and "YYYY-MM-DD" not in l: rows.append(("?", l[3:].strip(), i))
rows.sort(key=lambda r: (r[0], r[2]), reverse=True)
out = ["# Índice de decisões", "",
       "> Uma linha por entrada de `log.md`, mais recente primeiro. O log continua append-only e é o texto completo.",
       "> Coluna Estado é manual: em branco = vigente até alguém marcar. Regenerar com `python3 tools/decisions-index.py`.", "",
       "| Data | Decisão | Linha | Estado |", "|---|---|---|---|"]
for d, t, i in rows:
    out.append(f"| {d} | {t.replace('|','/')} | [log.md:{i}](log.md#L{i}) | {estado.get(str(i),'')} |")
idx.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"{len(rows)} decisões indexadas em {idx}")
