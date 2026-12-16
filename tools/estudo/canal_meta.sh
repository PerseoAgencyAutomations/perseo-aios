#!/usr/bin/env bash
# Metadado de todos os vídeos de um canal (título, data, descrição, capítulos, views), sem baixar vídeo.
# Uso: canal_meta.sh <canal.json do yt-dlp --flat-playlist -J> <pasta de saída> [processos=4]
# Retoma sozinho: id que já está em meta-*.jsonl não é buscado de novo.
# Canal grande demora: rode fora da sessão do terminal (ex.: systemd-run --user --unit=canal-meta ...).
set -u
CANAL="$1"; OUT="$2"; N="${3:-4}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
YTDLP="$AQUI/.venv/bin/yt-dlp"
export PATH="$HOME/.deno/bin:$PATH"
mkdir -p "$OUT"
rm -f "$OUT/.done"

# ids pendentes = ids do canal menos os que já têm metadado
python3 -I - "$CANAL" "$OUT" "$N" <<'PY'
import json, sys, glob, os
canal, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
ids = [e["id"] for e in json.load(open(canal))["entries"] if e.get("id")]
feitos = set()
for f in glob.glob(os.path.join(out, "meta-*.jsonl")):
    for linha in open(f, errors="replace"):
        try: feitos.add(json.loads(linha)["id"])
        except Exception: pass
pend = [i for i in ids if i not in feitos]
for k in range(n):
    with open(os.path.join(out, f"lote-{k}.txt"), "w") as fh:
        fh.writelines(f"https://www.youtube.com/watch?v={i}\n" for i in pend[k::n])
print(f"canal {len(ids)} | feitos {len(feitos)} | pendentes {len(pend)}")
PY

for k in $(seq 0 $((N-1))); do
  "$YTDLP" --skip-download --no-warnings --ignore-errors --sleep-requests 0.5 \
    --print '%(.{id,title,upload_date,duration,view_count,like_count,description,chapters,tags})j' \
    -a "$OUT/lote-$k.txt" >> "$OUT/meta-$k.jsonl" 2>> "$OUT/err-$k.log" &
done
wait
cat "$OUT"/meta-*.jsonl | wc -l > "$OUT/.done"
