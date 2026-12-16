#!/usr/bin/env bash
# Baixa a legenda original (en-orig, cai pra en) de uma lista de ids e converte em transcricao-<id>.txt.
# Uso: canal_legendas.sh <pasta de saída> <id> [<id> ...]
# Pula id que já tem transcrição. Não baixa vídeo.
set -u
OUT="$1"; shift
AQUI="$(cd "$(dirname "$0")" && pwd)"
YTDLP="$AQUI/.venv/bin/yt-dlp"
export PATH="$HOME/.deno/bin:$PATH"
mkdir -p "$OUT/legendas"
for id in "$@"; do
  [ -s "$OUT/legendas/transcricao-$id.txt" ] && continue
  "$YTDLP" --skip-download --no-warnings --write-auto-subs --write-subs \
    --sub-langs "en-orig,en" --sub-format json3 --sleep-requests 0.5 \
    -o "$OUT/legendas/sub-%(id)s.%(ext)s" "https://www.youtube.com/watch?v=$id" >/dev/null 2>>"$OUT/legendas/err.log"
  # ordem fixa (o ls ordena pelo idioma do sistema e trocava en-orig por en)
  f=
  for c in "$OUT/legendas/sub-$id.en-orig.json3" "$OUT/legendas/sub-$id.en.json3"; do
    [ -s "$c" ] && { f="$c"; break; }
  done
  if [ -n "$f" ]; then
    if python3 -I "$AQUI/legenda_txt.py" "$f" "$OUT/legendas/transcricao-$id.txt"; then
      echo "ok $id $(wc -w < "$OUT/legendas/transcricao-$id.txt") palavras"
    else
      echo "FALHA NA CONVERSÃO $id"
    fi
  else
    echo "SEM LEGENDA $id"
  fi
done
