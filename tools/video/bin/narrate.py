#!/usr/bin/env python3
"""Gera a narração de um vídeo com o modelo de voz do OpenRouter.

    python3 bin/narrate.py falas.json saida/ [--voice alloy] [--model openai/gpt-audio-mini]

`falas.json` é uma lista de pares [id, texto]:

    [["01", "First line."], ["02", "Second line."]]

Sai um .wav por fala em `saida/`, mais um `transcricao.json` com o que o modelo
disse de verdade. **Confira esse arquivo antes de montar o vídeo.** O modelo de voz
é um modelo de chat: sem a instrução certa ele responde "Understood.", parafraseia
a frase e ainda pergunta se você quer mais alguma coisa. Já aconteceu aqui, e o
erro só aparece ouvindo.
"""
import argparse
import base64
import json
import os
import shutil
import pathlib
import re
import subprocess
import sys
import unicodedata
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[3]
KEY_FILE = ROOT / 'secrets' / 'openrouter-api-key'
# O Claude não lê secrets/: rode pelo tools/segredo/usar, que entrega a chave nesta variável.
KEY_ENV = 'OPENROUTER_API_KEY'
# O segredo/usar roda com o PATH do sistema: se o ffmpeg mora fora dele, aponte FFMPEG.
FFMPEG = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or str(pathlib.Path.home() / 'bin' / 'ffmpeg')

TOM = 'a calm, confident, documentary tone at a steady pace'
SYSTEM = (
    "You are a text-to-speech engine, not an assistant. The user message is a script. "
    "Speak it aloud word for word, exactly as written, in {tom}. Never acknowledge the request. "
    "Never say 'Understood', 'Sure' or 'Certainly'. Never add, remove, reorder or rephrase a single "
    "word. Never ask a question or offer help at the end. Stop speaking when the script ends."
)


# --moldura: o roteiro vai entre aspas triplas, marcado como texto pra ler. Fala que soa como pedido ou briefing
# ("You send a topic and approve the script...") fazia a voz responder "Understood..." (vídeo de gig, 17/10/2026).
MOLDURA = 'Read the script between the triple quotes aloud, word for word. Do not read the quotes.\n"""\n{}\n"""'
MOLDURA_ON = False


def speak(text, key, model, voice):
    """Devolve (pcm16 24kHz mono, transcrição do próprio modelo, custo)."""
    body = {
        'model': model,
        'stream': True,
        'modalities': ['text', 'audio'],
        'audio': {'voice': voice, 'format': 'pcm16'},
        'usage': {'include': True},
        'messages': [
            {'role': 'system', 'content': SYSTEM.format(tom=TOM)},
            {'role': 'user', 'content': MOLDURA.format(text) if MOLDURA_ON else text},
        ],
    }
    req = urllib.request.Request(
        'https://openrouter.ai/api/v1/chat/completions',
        data=json.dumps(body).encode(),
        headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json',
                 'Accept': 'text/event-stream'},
    )
    chunks, said, cost = [], [], 0.0
    with urllib.request.urlopen(req, timeout=300) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith('data: '):
                continue
            payload = line[6:]
            if payload == '[DONE]':
                break
            d = json.loads(payload)
            if d.get('usage'):
                cost = d['usage'].get('cost') or cost
            for ch in d.get('choices', []):
                a = (ch.get('delta') or {}).get('audio') or {}
                if a.get('data'):
                    chunks.append(a['data'])
                if a.get('transcript'):
                    said.append(a['transcript'])
    return base64.b64decode(''.join(chunks)), ''.join(said), cost


def words(s):
    """Palavras em minúscula, sem pontuação: o modelo troca ponto por dois-pontos e isso não é erro de leitura.
    Sem acento também: com acento a regex partia "recém" em "rec" e "m" (narração em PT, 28/10/2026)."""
    s = unicodedata.normalize('NFD', s.lower().replace('’', "'"))
    return re.findall(r"[a-z0-9']+", ''.join(c for c in s if unicodedata.category(c) != 'Mn'))


def main():
    global MOLDURA_ON, TOM
    ap = argparse.ArgumentParser()
    ap.add_argument('lines')
    ap.add_argument('out')
    ap.add_argument('--voice', default='alloy')
    ap.add_argument('--model', default='openai/gpt-audio-mini')
    ap.add_argument('--only', default='', help='ids separados por vírgula, para regravar só uma fala')
    ap.add_argument('--retomar', action='store_true', help='pula as falas que já têm .wav e transcrição')
    ap.add_argument('--moldura', action='store_true', help='manda o roteiro entre aspas triplas (fala que soa como pedido)')
    ap.add_argument('--tom', default=TOM, help='tom da leitura, em inglês (diálogo pede conversa, não documentário)')
    args = ap.parse_args()
    MOLDURA_ON = args.moldura
    TOM = args.tom

    key = os.environ.get(KEY_ENV) or (KEY_FILE.read_text().strip() if KEY_FILE.exists() else '')
    if not key:
        sys.exit(f'sem chave: defina {KEY_ENV} ou crie {KEY_FILE.relative_to(ROOT)}')
    if not pathlib.Path(FFMPEG).exists():
        sys.exit('ffmpeg não encontrado: instale ou aponte FFMPEG')
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    lines = json.loads(pathlib.Path(args.lines).read_text())
    only = {s for s in args.only.split(',') if s}

    path = out / 'transcricao.json'
    # --only e --retomar mantêm a transcrição das falas que não vão ser gravadas agora
    transcript = json.loads(path.read_text()) if (only or args.retomar) and path.exists() else {}
    total, diverged = 0.0, []
    for name, text in lines:
        if only and name not in only:
            continue
        if args.retomar and name in transcript and (out / f'{name}.wav').exists():
            continue
        for tentativa in range(3):  # a conexão de streaming às vezes trava no meio
            try:
                pcm, said, cost = speak(text, key, args.model, args.voice)
                break
            except (TimeoutError, OSError) as e:
                print(f'{name}: falhou ({e}), tentando de novo', flush=True)
        else:
            sys.exit(f'{name}: 3 falhas seguidas, parei. Rode de novo com --retomar.')
        (out / f'{name}.pcm').write_bytes(pcm)
        subprocess.run([FFMPEG, '-v', 'error', '-f', 's16le', '-ar', '24000', '-ac', '1',
                        '-i', str(out / f'{name}.pcm'), '-ar', '44100', '-ac', '2',
                        str(out / f'{name}.wav'), '-y'], check=True)
        total += cost
        transcript[name] = said
        secs = len(pcm) / 2 / 24000
        ok = words(said) == words(text)
        if not ok:
            diverged.append(name)
        print(f'{name}: {secs:5.2f}s  ${cost:.5f}  {"ok" if ok else "DIVERGIU do roteiro"}', flush=True)
        path.write_text(json.dumps(transcript, indent=1, ensure_ascii=False))

    print(f'\ncusto total ${total:.5f} · transcrição em {path}')
    if diverged:
        print('REGRAVE estas falas, o modelo não leu o roteiro: ' + ', '.join(diverged))
        sys.exit(1)


if __name__ == '__main__':
    main()
