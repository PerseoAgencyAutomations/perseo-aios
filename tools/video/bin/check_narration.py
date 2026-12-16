#!/usr/bin/env python3
"""Confere a narração com uma transcrição independente (faster-whisper), fala por fala.

    python3 tools/video/bin/check_narration.py falas.json audio/ [--idioma pt] [--model small]

Precisa do faster-whisper (pip install faster-whisper, de preferência num .venv).

A transcrição que o `narrate.py` guarda é a do próprio modelo de voz: ela diz o que o
modelo *pretendia* falar, não o que saiu no áudio. Aqui o áudio é ouvido de novo por outro
modelo. Sai a taxa de palavras erradas por fala e o trecho que divergiu; nome próprio
costuma aparecer como divergência (o Whisper escreve o nome como ouviu), então a
lista é pra ouvir, não pra regravar no automático. Grava `conferencia.json` em `audio/`.
"""
import argparse
import difflib
import json
import pathlib

from faster_whisper import WhisperModel

from texto import words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('lines')
    ap.add_argument('audio')
    ap.add_argument('--model', default='small', help="modelo do faster-whisper; em inglês, small.en é mais preciso")
    ap.add_argument('--idioma', default='pt', help='idioma da fala: pt ou en (algarismo vira palavra nesse idioma)')
    ap.add_argument('--limite', type=float, default=0.08, help='taxa de erro acima da qual a fala é listada')
    args = ap.parse_args()

    audio = pathlib.Path(args.audio)
    model = WhisperModel(args.model, device='cpu', compute_type='int8', cpu_threads=4)
    rel, flagged = {}, []
    for name, text in json.loads(pathlib.Path(args.lines).read_text()):
        segs, _ = model.transcribe(str(audio / f'{name}.wav'), language=args.idioma, beam_size=5, vad_filter=False)
        heard = ' '.join(s.text.strip() for s in segs)
        a, b = words(text, args.idioma), words(heard, args.idioma)
        sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        erros = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal')
        taxa = erros / max(1, len(a))
        difs = [f"roteiro «{' '.join(a[i1:i2])}» → áudio «{' '.join(b[j1:j2])}»"
                for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
        rel[name] = {'taxa': round(taxa, 3), 'ouvido': heard, 'diferencas': difs}
        marca = 'OUVIR' if taxa > args.limite else 'ok'
        if taxa > args.limite:
            flagged.append(name)
        print(f'{name}: {taxa:5.1%} {marca}  ' + ' | '.join(difs[:3]), flush=True)
    (audio / 'conferencia.json').write_text(json.dumps(rel, indent=1, ensure_ascii=False))
    print(f'\n{len(flagged)} falas acima de {args.limite:.0%}: ' + (', '.join(flagged) or 'nenhuma'))


if __name__ == '__main__':
    main()
