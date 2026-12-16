# Estudo (course-ingest)

Link de aula vira transcrição com tempo, prints do quadro e uma ficha de origem, numa pasta em `wiki/raw/`. Depois o vídeo baixado é apagado (a não ser com `--keep-video`). Roda tudo local, sem IA e sem custo. A síntese, que transforma a fonte em página do wiki, é o `/wiki ingest`.

## Como escolhe os prints

```
link → yt-dlp baixa → ffmpeg tira o áudio → faster-whisper transcreve
     → escolhe os momentos: CENA (o quadro mudou) + GRADE (a cada 30 s) + ÁUDIO (pausa ou palavra-gatilho)
     → ffmpeg tira um quadro por momento → descarta os repetidos (hash perceptual) → pasta em wiki/raw/ → apaga o vídeo
```

- **Cena** pega a hora em que o quadro muda.
- **Grade** cobre o quadro que se constrói devagar, traço a traço, abaixo do limiar de cena.
- **Áudio** marca o que o professor enfatiza: a pausa depois de escrever e palavras como "olha", "repara", "fórmula".

Áudio sozinho falha com quem fala sem parar. Por isso os três juntos.

## Instalar

```bash
cd tools/estudo
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Pro YouTube, instale também o Deno (instruções em deno.com). O yt-dlp usa o Deno e o pacote `yt-dlp-ejs`, que vem no `requirements.txt`, pra resolver o desafio de JavaScript do site.

Precisa do `ffmpeg` no PATH. O modelo do Whisper (`small`, uns 460 MB) baixa sozinho no primeiro uso. Se o Python do sistema vier sem `ensurepip`, crie o venv com `--without-pip` e instale o pip pelo `get-pip.py` oficial.

## Usar

```bash
.venv/bin/python ingest.py "<URL>"                                  # vídeo público
.venv/bin/python ingest.py "<URL>" --cookies-from-browser firefox   # curso em que você está logado
.venv/bin/python ingest.py "<URL>" --model medium --keep-audio      # mais preciso, guarda o áudio
.venv/bin/python ingest.py "<URL>" --keep-video                      # guarda o vídeo, pra recalibrar os prints sem baixar de novo
.venv/bin/python ingest.py "<URL>" --lang en                        # força o idioma
.venv/bin/python ingest.py --media-file aula.mp4                    # arquivo que já está no disco (nunca é apagado)
```

Se o YouTube recusar com aviso de robô, passe `--cookies-from-browser` com o navegador em que você está logado. Link com `&list=` baixa só o vídeo, não a playlist.

**Idioma:** `--lang`, senão o idioma declarado no vídeo, senão o Whisper detecta pelo áudio (em 4 janelas de 30 s, pra vinheta de abertura não enganar). Idioma errado não dá erro, ele traduz: vídeo em inglês transcrito como `pt` sai num português quebrado. Na dúvida, force com `--lang`.

**Palestra ou vídeo de horas:** pule os prints e vá por capítulo. `--no-frames` baixa só o áudio, `--section` corta uma janela e `--label` dá nome à pasta, pra capítulos do mesmo vídeo não colidirem.

```bash
.venv/bin/python ingest.py "<URL>" --no-frames --section "3:40:00-5:30:00" --label "capitulo-3"
```

O tempo na transcrição conta a partir do início do capítulo. `--section` só vale com URL: arquivo local, corte antes com o ffmpeg. Em CPU, o modelo `base` leva de 1,5 a 2 horas por hora de áudio; o `small`, que é o padrão, leva mais.

## O que sai (`wiki/raw/AAAA-MM-DD-<titulo>/`)

| Arquivo | O quê |
|---|---|
| `transcript.md` | a fala, com `[MM:SS]` em cada trecho |
| `frames/HH-MM-SS.jpg` | um print por estado do quadro |
| `manifest.json` | liga cada print ao tempo e ao trecho de fala, com o motivo (cena, grade, pausa, gatilho) |
| `source.md` | origem (URL, canal, data, idioma). Continua lá depois que o vídeo some |

## Canal inteiro, sem baixar vídeo

- `canal_meta.sh <canal.json> <pasta> [processos]`: título, data, descrição, capítulos e visualizações de cada vídeo. O `canal.json` sai de `yt-dlp --flat-playlist -J <url do canal>/videos` (com `/videos` no fim: a página inicial do canal devolve as abas, não os vídeos). Retoma de onde parou.
- `canal_legendas.sh <pasta> <id> [<id> ...]`: baixa a legenda original em inglês de cada vídeo e converte em `transcricao-<id>.txt`, um parágrafo por minuto (`legenda_txt.py`).

## Ajustes (topo do `ingest.py`)

| Nome | Padrão | O que muda |
|---|---|---|
| `SCENE_THRESHOLD` | 0,08 | sensibilidade à mudança de cena; quadro branco pede valor baixo |
| `TIME_GRID_S` | 30 | intervalo da grade, em segundos |
| `DEDUP_HAMMING` | 8 | quão parecidos dois prints podem ser antes de virar um só |
| `CUE_WORDS` | lista em português | palavras que pedem print |
| `PAUSE_MIN_S` | 1,5 | silêncio que conta como "escreveu e parou" |

Calibrado numa aula de 9 minutos com quadro: 18 prints, sem perder nenhuma mudança.

## Limites

- **Só o que você tem direito de baixar:** conteúdo seu, liberado pelo autor, ou curso que você comprou e cujos termos permitem. Respeite os termos da plataforma.
- **Curso com DRM não baixa**, e a ferramenta não tenta contornar.
- **A transcrição de um curso é do autor dele.** Se o seu repositório for público, não versione o que sair em `wiki/raw/` a partir de curso pago.
