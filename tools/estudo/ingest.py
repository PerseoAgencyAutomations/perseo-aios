#!/usr/bin/env python3
"""
course-ingest: link de aula -> transcript + prints (ditados pelo audio) -> wiki/raw/ -> deleta o video.

Pipeline 100% local, sem IA no loop:
  link -> yt-dlp baixa -> ffmpeg extrai audio -> faster-whisper transcreve
       -> o AUDIO dita onde printar (pausa + palavra-gatilho) -> ffmpeg extrai frames
       -> dedup por hash perceptual -> escreve pasta em wiki/raw/ -> deleta o video

Uso:
  python ingest.py "<URL>" [--model small] [--lang en]
                          [--cookies-from-browser chrome] [--keep-audio]

O video baixado e sempre deletado no fim (a nao ser que a etapa falhe antes).
O audio e deletado tambem, salvo --keep-audio (util pra re-transcrever com modelo melhor).
Idioma: --lang > metadado do video (yt-dlp) > deteccao do Whisper pelo audio.
"""

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- config

# Onde a pasta pronta e depositada (fonte imutavel do LLM Wiki).
WIKI_RAW = Path(__file__).resolve().parents[2] / "wiki" / "raw"

# Deno (runtime do solver JS do YouTube) precisa estar no PATH pro yt-dlp achar.
DENO_BIN = Path.home() / ".deno" / "bin"
if DENO_BIN.is_dir():
    os.environ["PATH"] = f"{DENO_BIN}:{os.environ.get('PATH', '')}"

# Regime de captura: CENA (backbone) + AUDIO (reforco).
# A deteccao de cena pega "a lousa mudou" independente do estilo de fala do professor
# (o teste mostrou que palestrante que fala sem parar quase nao dispara pausa).
SCENE_THRESHOLD = 0.08   # mudanca de cena >= isso = candidato (fundo branco -> limiar baixo)
TIME_GRID_S = 30         # rede de seguranca: amostra a cada X s (pega lousa de construcao lenta)
PAUSE_MIN_S = 1.5        # silencio >= isso entre falas = escreveu e parou -> reforco
MIN_SPACING_S = 1.0      # so evita candidatos colados; o dedup perceptual e o filtro real
DEDUP_HAMMING = 8        # frames com distancia de hash <= isso sao considerados iguais (descarta)

# Ponteiros visuais FORTES (nao filler). "isso/esse/aqui" sozinhos disparam em toda
# frase falada -> tirados de proposito. So o que sinaliza "olha pra tela".
CUE_WORDS = [
    "olha", "olhe", "olha so", "olha aqui", "veja", "vejam", "repara", "reparem",
    "observa", "observe", "note", "presta atencao", "aqui embaixo", "aqui em cima",
    "montada", "montagem", "estrutura", "formula", "grafico", "tabela", "desenho",
    "essa conta", "essa linha", "esse numero", "escrevi", "escrevendo",
]

# ---------------------------------------------------------------- helpers


def run(cmd, **kw):
    """Roda um comando e estoura com mensagem clara se falhar."""
    res = subprocess.run(cmd, **kw)
    if res.returncode != 0:
        sys.exit(f"[erro] comando falhou ({res.returncode}): {' '.join(map(str, cmd))}")
    return res


def slugify(text, maxlen=60):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    text = re.sub(r"[\s_-]+", "-", text)
    return text[:maxlen].strip("-") or "aula"


def hms(seconds):
    """12:43 -> string humana."""
    s = int(seconds)
    return f"{s // 3600:d}:{(s % 3600) // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:d}:{s % 60:02d}"


def hms_file(seconds):
    """00-12-43 -> nome de arquivo."""
    s = int(seconds)
    return f"{s // 3600:02d}-{(s % 3600) // 60:02d}-{s % 60:02d}"


def has_cue(text):
    """Palavra-gatilho inteira, sem acento e sem pontuacao: "Olha, a fórmula." casa "olha" e "formula";
    "Estruturado" nao casa "estrutura"."""
    norm = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    norm = " " + " ".join(re.sub(r"[^\w]+", " ", norm).split()) + " "
    return any(f" {w} " in norm for w in CUE_WORDS)


# ---------------------------------------------------------------- passos


def download(url, outdir, cookies_browser, audio_only=False, section=None):
    """Baixa a midia (<=720p) + metadados. audio_only pula o video (mais leve).
    section = 'HH:MM:SS-HH:MM:SS' baixa so aquela janela (um capitulo de video longo)."""
    print("[1/6] baixando " + ("audio" if audio_only else "video") + "...")
    cmd = [
        sys.executable, "-m", "yt_dlp",  # o yt-dlp do venv (novo), nao o do sistema
        "--write-info-json",
        # link com &list= baixaria a playlist inteira pro mesmo arquivo
        "--no-playlist",
        # o desafio de JavaScript do YouTube se resolve com o yt-dlp-ejs (requirements.txt) e o Deno
        "-o", str(outdir / "media.%(ext)s"),
    ]
    if audio_only:
        cmd += ["-f", "bestaudio/best"]
    else:
        cmd += ["-f", "bestvideo[height<=720]+bestaudio/best[height<=720]/best",
                "--merge-output-format", "mp4"]
    if section:
        cmd += ["--download-sections", f"*{section}"]
    if cookies_browser:
        cmd += ["--cookies-from-browser", cookies_browser]
    cmd += ["--", url]  # URL que comeca com "-" nao vira opcao
    run(cmd)
    info_path = next(outdir.glob("*.info.json"), None)
    meta = json.loads(info_path.read_text()) if info_path else {}
    if info_path:
        info_path.unlink()
    # acha o arquivo de midia baixado (o que sobrou, fora o info.json)
    media = next((p for p in outdir.iterdir() if p.suffix != ".json"), None)
    if media is None:
        sys.exit("[erro] download nao produziu arquivo de midia.")
    return media, meta


def extract_audio(video, outdir):
    print("[2/6] extraindo audio...")
    audio = outdir / "audio.wav"
    run(["ffmpeg", "-y", "-i", str(video), "-ac", "1", "-ar", "16000",
         "-vn", str(audio)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return audio


def resolve_lang(cli_lang, meta):
    """Idioma da fala. Lingua errada nao falha: o Whisper TRADUZ (video em ingles
    com 'pt' saiu num portugues quebrado). Ordem: --lang > metadado > deteccao."""
    if cli_lang:
        return cli_lang, "--lang"
    declared = (meta.get("language") or "").split("-")[0].lower()  # 'en-US' -> 'en'
    if declared:
        return declared, "metadado do video"
    return None, "deteccao do Whisper"


def transcribe(audio, model_size, lang, lang_source):
    print(f"[3/6] transcrevendo (faster-whisper {model_size})...")
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    # vad_filter=False de proposito: o VAD removeria os silencios, e o silencio
    # (professor escrevendo calado) e justamente o sinal que pega o quadro pronto.
    # Sem idioma, detecta em 4 janelas de 30s (1 janela so erra em vinheta de abertura).
    segments, info = model.transcribe(str(audio), language=lang, vad_filter=False,
                                      language_detection_segments=4)
    label = f"{info.language} ({lang_source}"
    label += f", p={info.language_probability:.2f})" if lang is None else ")"
    print(f"      idioma: {label}")
    # materializa o generator (start, end, text)
    return [(s.start, s.end, s.text.strip()) for s in segments], label


def scene_timestamps(video):
    """Backbone da cobertura: detecta quando a CENA muda (a lousa evoluiu).
    Independe do estilo de fala. Fundo branco -> diferenca pequena -> limiar baixo."""
    out = subprocess.run(
        ["ffmpeg", "-i", str(video), "-filter:v",
         f"select='gt(scene,{SCENE_THRESHOLD})',showinfo", "-f", "null", "-"],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True).stderr
    return [float(m.group(1)) for m in re.finditer(r"pts_time:([0-9.]+)", out)]


def nearest_context(segments, t):
    """Texto do trecho de fala vigente no tempo t (pro manifest / sync)."""
    best = ""
    for start, _end, text in segments:
        if start <= t:
            best = text
        else:
            break
    return best


def pick_timestamps(segments, video):
    """Une o backbone visual (mudanca de cena) com o audio (pausa + gatilho).
    Cena garante cobertura; audio adiciona os momentos que o professor enfatiza."""
    print("[4/6] escolhendo os prints (cena + audio)...")
    cands = []  # (tempo, motivo, contexto)
    # backbone: cada mudanca de cena = a lousa mudou
    for t in scene_timestamps(video):
        cands.append((t, "cena", nearest_context(segments, t)))
    # rede de seguranca: grade de tempo pega lousa de construcao lenta (delta < limiar)
    if segments:
        dur = segments[-1][1]
        t = TIME_GRID_S
        while t < dur - 2:  # -2: nao gera candidato no fim exato (seek falha la)
            cands.append((t, "grade", nearest_context(segments, t)))
            t += TIME_GRID_S
    # reforco de audio: pausa (quadro pronto) + gatilho visual forte
    for i, (start, end, text) in enumerate(segments):
        if i + 1 < len(segments):
            gap = segments[i + 1][0] - end
            if gap >= PAUSE_MIN_S:
                cands.append((end + min(1.0, gap / 2), "pausa", text))
        if has_cue(text):
            cands.append((end, "gatilho", text))
    cands.sort(key=lambda c: c[0])
    # espaca: descarta candidatos colados (o dedup perceptual faz o resto)
    spaced = []
    for c in cands:
        if not spaced or c[0] - spaced[-1][0] >= MIN_SPACING_S:
            spaced.append(c)
    return spaced


def ahash(path):
    """Hash perceptual 8x8 (average hash), stdlib + Pillow."""
    from PIL import Image
    # tobytes() num "L" 8x8 devolve 64 valores de pixel direto (sem getdata deprecado)
    px = Image.open(path).convert("L").resize((8, 8)).tobytes()
    avg = sum(px) / len(px)
    bits = 0
    for i, p in enumerate(px):
        if p >= avg:
            bits |= (1 << i)
    return bits


def extract_frames(video, candidates, outdir):
    """Extrai 1 frame por candidato e faz dedup por hash perceptual."""
    print(f"[5/6] extraindo {len(candidates)} frames + dedup...")
    frames_dir = outdir / "frames"
    frames_dir.mkdir(exist_ok=True)
    kept, hashes = [], []
    for t, motivo, contexto in candidates:
        fname = f"{hms_file(t)}.jpg"
        fpath = frames_dir / fname
        # tolerante: um frame que falha (ex.: seek no fim do video) so e pulado,
        # nao aborta o pipeline (por isso NAO usa o run() estrito).
        subprocess.run(["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-q:v", "3", str(fpath)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not fpath.exists():
            continue
        h = ahash(fpath)
        # compara contra TODOS os guardados: colapsa quando ele volta pra mesma lousa
        if any(bin(h ^ k).count("1") <= DEDUP_HAMMING for k in hashes):
            fpath.unlink()  # quadro repetido
            continue
        hashes.append(h)
        kept.append({"tempo": hms(t), "segundos": round(t, 2),
                     "frame": f"frames/{fname}", "motivo": motivo, "contexto": contexto})
    return kept


def write_outputs(outdir, url, meta, segments, frames, lang_label, midia_apagada=True):
    print("[6/6] escrevendo transcript, manifest e source...")
    title = meta.get("title", "aula sem titulo")
    uploader = meta.get("uploader") or meta.get("channel") or "desconhecido"
    duration = meta.get("duration")
    today = dt.date.today().isoformat()

    # transcript.md com [MM:SS] por trecho
    lines = [f"# Transcript: {title}", "", f"> {uploader} · ingerido {today}", ""]
    for start, _end, text in segments:
        if text:
            lines.append(f"**[{hms(start)}]** {text}")
    (outdir / "transcript.md").write_text("\n".join(lines) + "\n")

    # manifest.json: cola tempo do texto ao frame
    (outdir / "manifest.json").write_text(json.dumps(
        {"titulo": title, "canal": uploader, "url": url, "frames": frames},
        ensure_ascii=False, indent=2))

    # source.md: proveniencia que sobrevive a delecao do video
    src = [
        f"# Fonte: {title}", "",
        f"- **Canal/autor:** {uploader}",
        f"- **URL:** {url}",
        f"- **Duracao:** {hms(duration) if duration else 'n/d'}",
        f"- **Idioma transcrito:** {lang_label}",
        f"- **Ingerido em:** {today}",
        f"- **Frames capturados:** {len(frames)}" + (" (modo so-transcript)" if not frames else ""),
        "", ("> Midia deletada apos ingestao. Transcript (+ frames) sao o artefato duravel." if midia_apagada
             else "> Midia mantida onde estava (arquivo local ou --keep-video)."),
        "> Fonte imutavel do LLM Wiki: nao editar. Sintese vai pra pagina mantida via /wiki ingest.",
    ]
    (outdir / "source.md").write_text("\n".join(src) + "\n")


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description="Ingere aula (link -> transcript + prints -> wiki/raw)")
    ap.add_argument("url", nargs="?", default=None, help="URL do video (ou use --media-file)")
    ap.add_argument("--media-file", default=None,
                    help="ingere um arquivo local (audio/video) em vez de baixar; nunca e deletado")
    ap.add_argument("--model", default="small", help="tiny|base|small|medium|large-v3 (default small)")
    ap.add_argument("--lang", default=None,
                    help="pt|en|... forca o idioma (default: metadado do video, senao detecta)")
    ap.add_argument("--cookies-from-browser", default=None,
                    help="chrome|firefox|edge... pra cursos logados (nao-DRM)")
    ap.add_argument("--keep-audio", action="store_true", help="nao deleta o audio.wav no fim")
    ap.add_argument("--keep-video", action="store_true",
                    help="nao deleta a midia (util pra recalibrar os prints sem re-baixar)")
    ap.add_argument("--no-frames", action="store_true",
                    help="so transcript, sem frames (baixa so audio; ideal p/ aula-palestra)")
    ap.add_argument("--section", default=None,
                    help="baixa so a janela HH:MM:SS-HH:MM:SS (um capitulo de video longo)")
    ap.add_argument("--label", default=None,
                    help="nome legivel pra pasta (ex.: capitulo-3); evita colisao entre capitulos")
    args = ap.parse_args()
    if not args.url and not args.media_file:
        sys.exit("[erro] passe uma URL ou --media-file.")
    if args.media_file and args.section:
        sys.exit("[erro] --section so vale com URL; corte o arquivo antes (ffmpeg -ss ... -to ...).")

    WIKI_RAW.mkdir(parents=True, exist_ok=True)
    # nome da pasta so sai depois de pegar o titulo; usa um tmp e renomeia
    # pid no nome: duas filas que comecam no mesmo segundo dividiam o tmp e cruzavam o
    # info.json (um video saia com o titulo do outro)
    tmp = WIKI_RAW / f"_tmp-{dt.datetime.now():%Y%m%d-%H%M%S}-{os.getpid()}"
    tmp.mkdir(parents=True, exist_ok=False)

    # erro ou Ctrl+C no meio: apaga o _tmp (audio e midia baixada). O arquivo do usuario nao mora nele.
    try:
        if args.media_file:
            media = Path(args.media_file)
            if not media.exists():
                sys.exit(f"[erro] arquivo nao encontrado: {media}")
            meta = {"title": args.label or media.stem, "uploader": "arquivo local"}
            print(f"[1/6] usando arquivo local: {media.name}")
        else:
            media, meta = download(args.url, tmp, args.cookies_from_browser,
                                   audio_only=args.no_frames, section=args.section)
        audio = extract_audio(media, tmp)
        lang, lang_source = resolve_lang(args.lang, meta)
        segments, lang_label = transcribe(audio, args.model, lang, lang_source)
        if not segments:
            sys.exit("[erro] transcript vazio: audio ilegivel ou lingua errada (--lang).")
        if args.no_frames:
            frames = []
        else:
            candidates = pick_timestamps(segments, media)
            frames = extract_frames(media, candidates, tmp)
        write_outputs(tmp, args.url or "arquivo local", meta, segments, frames, lang_label,
                      midia_apagada=not (args.media_file or args.keep_video))

        # limpeza: deleta a midia baixada e o audio (salvo flags). Arquivo do usuario nunca some.
        if not args.media_file and not args.keep_video:
            media.unlink(missing_ok=True)
        if not args.keep_audio:
            audio.unlink(missing_ok=True)

        # nome da pasta: --label (se dado) evita colisao entre capitulos do mesmo video
        base = slugify(args.label) if args.label else slugify(meta.get("title", "aula"))
        final = WIKI_RAW / f"{dt.date.today().isoformat()}-{base}"
        if final.exists():
            final = WIKI_RAW / f"{final.name}-{dt.datetime.now():%H%M%S}"
        tmp.rename(final)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise

    print(f"\n[ok] pronto: {final}")
    print(f"     {len(segments)} trechos de fala · {len(frames)} prints unicos")
    print(f"     proximo passo: /wiki ingest {final}")


if __name__ == "__main__":
    main()
