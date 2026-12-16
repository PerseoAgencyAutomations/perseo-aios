# tools/video · vídeo explicativo sem framework

Renderiza cena animada escrita em HTML e CSS, quadro a quadro, num Chromium sem interface. Junta narração, legenda e gravação de tela pelo ffmpeg. Não precisa de `npm install`.

Skill que usa: `video-explicativo`. Biblioteca compartilhada do Chromium: `tools/lib/cdp.mjs`.

## A regra que faz tudo funcionar

**O quadro é função pura do tempo.** Cada cena expõe `window.seek(t)` e `window.DURATION`. Nada de `animation` nem `transition` do CSS: com elas o mesmo instante sai diferente em cada chamada, e o vídeo treme.

```html
<link rel="stylesheet" href="../lib/scene.css">
<script src="../lib/scene.js"></script>
<script>
  window.DURATION = 6;
  window.seek = (t) => {
    appear($('#titulo'), t, 0.2, 0.6);   // aparece em 0,2 s, durando 0,6 s
    fillBar($('#barra'), t, 2.6, 0.82);  // barra enche até 82%
  };
  window.seek(0);
</script>
```

Ajudantes em `lib/scene.js`: `seg`, `lerp`, `easeOut`, `easeInOut`, `appear`, `flash`, `fillBar`, `count`, `type`, `captions`, `watermark`. Visual base em `lib/scene.css`: troque as variáveis do topo pela sua marca. Exemplo completo em `exemplo/cena.html`.

## Fluxo

```bash
# 1. narração: um wav por fala, mais a transcrição do que o modelo falou
/usr/local/lib/segredo/usar openrouter-api-key --var OPENROUTER_API_KEY -- \
  /usr/bin/python3 tools/video/bin/narrate.py falas.json narracao/

# 2. legenda cortada nas pausas reais do áudio
python3 tools/video/bin/captions.py falas.json narracao/ cenas/captions.js --lead 0.3

# 3. escrever a cena vendo, com a narração tocando junto
#    (cena fora de tools/video: --root . serve a raiz do repo, que contém a cena e a lib/)
node tools/video/bin/preview.mjs cenas/s01.html --audio narracao/01.wav --root .

# 4. conferir o layout antes de gastar minutos de render
node tools/video/bin/lint.mjs cenas/*.html

# 5. render e codificação
node tools/video/bin/render.mjs cenas/s01.html /tmp/quadros/s01 30
ffmpeg -framerate 30 -i /tmp/quadros/s01/%05d.png -i narracao/01.wav \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest s01.mp4

# 6. antes de publicar: ouvir de novo com outro modelo
python3 tools/video/bin/check_narration.py falas.json narracao/ --idioma pt
```

`falas.json` é uma lista de pares: `[["01", "Primeira fala."], ["02", "Segunda fala."]]`.

Vídeo vertical: `VIEWPORT=1080x1920` antes do comando de render, lint ou print.

## Ferramentas

| Comando | O que faz |
|---|---|
| `bin/render.mjs cena.html saida/ [fps] [dur]` | PNG por quadro. `TRANSPARENT=1` gera com alfa, pra sobrepor a outro vídeo. Na pasta de saída, apaga só quadros antigos |
| `bin/shot.mjs pagina.html [--at 4.2]` | um PNG do quadro. Serve pra capa e miniatura |
| `bin/preview.mjs cena.html [--audio x.wav]` | servidor só em 127.0.0.1, com barra de tempo. Espaço toca, setas andam um quadro |
| `bin/lint.mjs cena.html [--step 0.25]` | acusa texto fora da tela, texto cortado e sobreposição, ao longo do tempo |
| `bin/narrate.py falas.json saida/ [--idioma pt]` | narração pelo OpenRouter; compara o que foi dito com o roteiro (número escrito em algarismo ou por extenso conta igual) e sai com erro se divergir. `--only 03` regrava uma fala, `--retomar` continua de onde parou |
| `bin/captions.py falas.json audio/ saida.js` | legenda alinhada às pausas da fala |
| `bin/check_narration.py falas.json audio/ [--idioma pt]` | ouve o áudio de novo com faster-whisper e lista as falas que fugiram do roteiro |
| `bin/texto.py` | normalização usada pelos dois acima: sem acento, sem pontuação, número por extenso |

## Duas armadilhas

**O modelo de voz é um modelo de chat.** Sem a instrução certa, ele responde "Understood." antes de ler, parafraseia a frase e pergunta se você quer mais alguma coisa. A legenda continua certa e a voz é que foge, então conferir o quadro não pega. Por isso o `narrate.py` compara a fala com o roteiro, e o `check_narration.py` ouve o arquivo final com outro modelo. Fala que soa como pedido ("Você manda o tema e aprova o roteiro") pode virar resposta: use `--moldura`.

**Editar sem ver custa caro.** Erro de layout (texto por baixo de cartão, legenda cobrindo rodapé) só aparece depois do render. Rode `preview.mjs` enquanto escreve e `lint.mjs` antes de todo render.

## Requisitos

- Node 22 ou mais novo (o `WebSocket` global), ffmpeg, Python 3
- Chromium: o do cache do Playwright (`npx playwright install chromium`), um no PATH, ou `CHROME_BIN=/caminho/do/chrome`
- Narração: chave do OpenRouter em `secrets/openrouter-api-key`, usada pelo `tools/segredo/usar`. O `usar` roda com o PATH do sistema: se o ffmpeg mora fora dele, passe `FFMPEG=/caminho/do/ffmpeg`
- Conferência: `pip install faster-whisper`
