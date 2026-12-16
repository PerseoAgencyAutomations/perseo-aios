"""Normalização de texto pra comparar roteiro e fala: minúscula, sem pontuação, sem acento,
e algarismo por extenso no idioma da fala. Usado por narrate.py e check_narration.py."""
import re
import unicodedata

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
    if n < 1_000_000_000:
        mi = 'um milhão' if n // 1_000_000 == 1 else num_pt(n // 1_000_000) + ' milhões'
        resto = n % 1_000_000
        if resto == 0:
            return mi
        redondo = resto < 100 or (resto < 1000 and resto % 100 == 0) or (
            resto % 1000 == 0 and (resto // 1000 < 100 or (resto // 1000) % 100 == 0))
        return mi + (' e ' if redondo else ' ') + num_pt(resto)
    return str(n)


def words(s, idioma='pt'):
    """Palavras em minúscula, sem pontuação e sem acento; algarismo vira palavra no idioma da fala."""
    s = s.lower().replace('’', "'").replace('-', ' ')
    # separador de milhar: ponto em português (1.500), vírgula em inglês (1,500); decimal fica separado
    s = re.sub(r'(?<=\d)\.(?=\d{3}\b)' if idioma == 'pt' else r'(?<=\d),(?=\d{3}\b)', '', s)
    # decimal se fala: "3,5" é "três vírgula cinco"; "3.5" é "three point five"
    s = re.sub(r'(?<=\d),(?=\d)', ' virgula ', s) if idioma == 'pt' else re.sub(r'(?<=\d)\.(?=\d)', ' point ', s)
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
