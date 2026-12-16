#!/usr/bin/env python3
"""Gera as legendas a partir das pausas reais da narração.

    python3 bin/captions.py falas.json audio/ captions.js [--lead 0.35] [--sem-lead 08,09]

Para cada fala, acha os trechos de voz com `silencedetect` do ffmpeg e distribui o
texto entre eles, cortando sempre em vírgula ou ponto. A legenda troca junto com a
respiração de quem narra, sem precisar de alinhamento por reconhecimento de fala.

`--lead` é o silêncio que a cena dá antes da voz entrar (cenas animadas costumam
querer um respiro; trecho de gravação de tela, não). Saída: um arquivo JS que
define `window.CAPS[id] = [[início, fim, texto], ...]`.
"""
import argparse
import json
import pathlib
import re
import subprocess

MIN_CHUNK = 1.7  # segundos: trecho menor que isto é fundido com o vizinho


def speech_segments(wav):
    out = subprocess.run(
        ['ffmpeg', '-v', 'info', '-i', str(wav), '-af', 'silencedetect=n=-32dB:d=0.22', '-f', 'null', '-'],
        capture_output=True, text=True).stderr
    dur = float(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(wav)],
        capture_output=True, text=True).stdout)
    starts = [float(m) for m in re.findall(r'silence_start: ([\d.]+)', out)]
    ends = [float(m) for m in re.findall(r'silence_end: ([\d.]+)', out)]
    segs, cur = [], 0.0
    for s, e in zip(starts, ends + [dur] * (len(starts) - len(ends))):
        if s > cur + 0.05:
            segs.append([cur, s])
        cur = e
    if dur > cur + 0.05:
        segs.append([cur, dur])

    merged = []
    for s in segs:
        if merged and (s[1] - merged[-1][0]) < MIN_CHUNK * 2 and (s[1] - s[0]) < MIN_CHUNK:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    while len(merged) > 1:
        i = min(range(len(merged)), key=lambda k: merged[k][1] - merged[k][0])
        if merged[i][1] - merged[i][0] >= MIN_CHUNK:
            break
        j = i - 1 if i == len(merged) - 1 or (
            i > 0 and (merged[i - 1][1] - merged[i - 1][0]) < (merged[i + 1][1] - merged[i + 1][0])) else i + 1
        a, b = sorted((i, j))
        merged[a] = [merged[a][0], merged[b][1]]
        merged.pop(b)
    return merged, dur


def split_text(text, segs, dur, lead):
    """Reparte o texto entre os trechos de voz, cortando só em pontuação."""
    # reticências (... ou …) não cortam: o [^,.]+ sozinho comia dois dos três pontos e a legenda saía "drug . and" (Sumérios, 16/10/2026)
    # vírgula ou ponto entre dígitos também não cortam: "120,000" saía em duas legendas ("120," / "000 and...", Esparta 16/10/2026)
    units = [u.strip() for u in re.findall(r'(?:[^,.]|\.\.\.|(?<=\d)[,.](?=\d))+[,.]?', text) if u.strip()]
    counts = [len(u.split()) for u in units]
    total_words, total_time = sum(counts), sum(e - s for s, e in segs)
    out, ui, cum = [], 0, 0.0
    for k, (s, e) in enumerate(segs):
        cum += e - s
        target = total_words if k == len(segs) - 1 else round(cum / total_time * total_words)
        # a legenda entra um pouco antes da fala, e não depois: por isso a conta
        # abaixo pega menos orações por trecho do que a divisão proporcional pura.
        # Mexer aqui muda o corte de todas as legendas, confira contra o áudio.
        taken, got = [], 0
        while ui < len(units) and (got < target - sum(counts[:ui]) or not taken):
            taken.append(units[ui])
            got += counts[ui]
            ui += 1
            if sum(counts[:ui]) >= target:
                break
        end = (segs[k + 1][0] if k + 1 < len(segs) else dur + 0.4) + lead
        if taken:
            out.append([round(s + lead, 2), round(end, 2), ' '.join(taken)])
    if ui < len(units) and out:
        out[-1][2] += ' ' + ' '.join(units[ui:])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('lines')
    ap.add_argument('audio')
    ap.add_argument('out')
    ap.add_argument('--lead', type=float, default=0.0)
    ap.add_argument('--sem-lead', default='', help='ids que entram sem respiro, separados por vírgula')
    args = ap.parse_args()

    sem_lead = {s for s in getattr(args, 'sem_lead').split(',') if s}
    audio = pathlib.Path(args.audio)
    caps = {}
    for name, text in json.loads(pathlib.Path(args.lines).read_text()):
        wav = audio / f'{name}.wav'
        if not wav.exists():
            print(f'{name}: sem áudio em {wav}, pulei')
            continue
        segs, dur = speech_segments(wav)
        lead = 0.0 if name in sem_lead else args.lead
        caps[name] = split_text(text, segs, dur, lead)
        print(f'{name} ({dur:.2f}s, {len(caps[name])} legendas): ' + ' | '.join(c[2] for c in caps[name]))

    pathlib.Path(args.out).write_text('window.CAPS = ' + json.dumps(caps, indent=1, ensure_ascii=False) + ';\n')
    print(f'\nescrito em {args.out}')


if __name__ == '__main__':
    main()
