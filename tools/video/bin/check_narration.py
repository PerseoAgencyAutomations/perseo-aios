#!/usr/bin/env python3
"""Confere a narração com uma transcrição independente (faster-whisper), fala por fala.

    python3 tools/video/bin/check_narration.py falas.json audio/ [--idioma pt] [--model small]

Precisa do faster-whisper (pip install faster-whisper, de preferência num .venv).

A transcrição que o `narrate.py` guarda é a do próprio modelo de voz: ela diz o que o
modelo *pretendia* falar, não o que saiu no áudio. Aqui o áudio é ouvido de novo por outro
modelo. Sai a taxa de palavras erradas por fala e o trecho que divergiu; nome próprio
costuma aparecer como divergência (o Whisper escreve "Tessifon" pra Ctesiphon), então a
lista é pra ouvir, não pra regravar no automático. Grava `conferencia.json` em `audio/`.
"""
import argparse
import difflib
import json
import pathlib
import re
import unicodedata

from faster_whisper import WhisperModel


UNI = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
DEZ = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()


def num(n):
    """Número por extenso, pra "25" do Whisper bater com "twenty-five" do roteiro."""
    if n < 20:
        return UNI[n]
    if n < 100:
        return DEZ[n // 10] + ('' if n % 10 == 0 else ' ' + UNI[n % 10])
    for grande, nome in ((1_000_000, 'million'), (1000, 'thousand'), (100, 'hundred')):
        if n >= grande:
            resto = n % grande
            return num(n // grande) + ' ' + nome + ('' if resto == 0 else ' ' + num(resto))


PT_UNI = ('zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze '
          'dezesseis dezessete dezoito dezenove').split()
PT_DEZ = 'zero dez vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split()
PT_CEM = 'zero cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos'.split()


def num_pt(n):
    """Número por extenso em português, pra "25" do Whisper bater com "vinte e cinco" do roteiro."""
    if n < 20:
        return PT_UNI[n]
    if n < 100:
        return PT_DEZ[n // 10] + ('' if n % 10 == 0 else ' e ' + PT_UNI[n % 10])
    if n < 1000:
        if n == 100:
            return 'cem'
        return PT_CEM[n // 100] + ('' if n % 100 == 0 else ' e ' + num_pt(n % 100))
    if n < 1_000_000:
        mil = 'mil' if n // 1000 == 1 else num_pt(n // 1000) + ' mil'
        resto = n % 1000
        if resto == 0:
            return mil
        return mil + (' e ' if resto < 100 or resto % 100 == 0 else ' ') + num_pt(resto)
    return str(n)


def words(s, idioma='pt'):
    """Palavras em minúscula, sem pontuação e sem acento; algarismo vira palavra no idioma da fala."""
    s = s.lower().replace('’', "'").replace('-', ' ')
    s = re.sub(r'(?<=\d)[.,](?=\d{3}\b)', '', s)  # 1.500 e 1,500 viram 1500
    falar = num_pt if idioma == 'pt' else num
    s = re.sub(r'\d+', lambda m: ' ' + falar(int(m.group())) + ' ', s)
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    toks = re.findall(r"[a-z0-9']+", s)
    if idioma != 'en':
        return toks
    out = []
    for t in toks:  # inglês: "u s" do Whisper vira "us"
        if len(t) == 1 and t not in ('a', 'i') and out and len(out[-1]) == 1 and out[-1] not in ('a', 'i'):
            out[-1] += t
        else:
            out.append(t)
    return out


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
