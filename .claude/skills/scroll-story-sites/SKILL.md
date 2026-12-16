---
name: scroll-story-sites
description: Página que conta uma história enquanto a pessoa rola. O topo tem vídeo ou sequência de imagens que avança com o scroll (não toca sozinho). Briefing, escolha do material, técnica de canvas com GSAP ScrollTrigger, regras de celular e de movimento reduzido. Trigger "site com scroll", "site que conta história", "hero com vídeo no scroll", "scroll scrub", "site cinematográfico".
---

# Site com história no scroll

Abra a resposta com `[⚡ Skill ativada: Web / scroll-story-sites]`.

O padrão: no lugar de um topo parado, um vídeo ou uma sequência de imagens avança **conforme a pessoa rola**. O scroll é o controle remoto. Um topo assim bem feito segura a atenção; mal feito, trava o celular e afasta.

## 1 · Briefing

- O que a marca vende, pra quem
- Sensação: calma, dramática, divertida, limpa
- Referência (um ou dois sites) ou "surpreenda"
- Material real disponível: logo, fotos, vídeos
- **O que acontece enquanto rola:** o produto se monta, o copo enche, a câmera atravessa a loja. Sem essa frase, não há história, só efeito.

## 2 · Material do topo (em ordem de preferência)

1. **Vídeo real da marca:** o mais forte e o mais barato. Extrai quadros e faz scroll quadro a quadro.
2. **Fotos reais em sequência:** 6 a 12 fotos que contam o antes, o durante e o depois (o grão, o moedor, a xícara). A transição entre vizinhas faz o resto.
3. **Imagem gerada:** só pra conceito ou produto que ainda não existe. Negócio real se mostra com foto real: imagem gerada do lugar ou do produto engana quem visita.
4. **Cena abstrata ou 3D:** Three.js com o progresso do scroll dirigindo a câmera.
5. **Nada disso cabe, ou as fotos não formam sequência:** topo parado muito bem feito, com entrada simples. Topo parado bem executado ganha de scroll mal feito.

## 3 · Técnica: quadros num canvas

Fixe a seção, avance um índice de quadro com o progresso do scroll e desenhe o quadro atual num `<canvas>`, com transição entre o quadro atual e o próximo. Com 60 quadros de vídeo a transição some; com 8 fotos, ela é o que deixa o scroll suave. Precisa do GSAP com o plugin ScrollTrigger (gratuitos, inclusive pra uso comercial, desde a versão 3.13).

```html
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/ScrollTrigger.min.js"></script>

<section class="topo-scroll" style="position:relative;height:100vh">
  <canvas id="topo" style="position:sticky;top:0;width:100%;height:100vh"></canvas>
</section>
<script>
gsap.registerPlugin(ScrollTrigger);
const canvas = document.getElementById('topo');
const ctx = canvas.getContext('2d');
const QUADROS = 60; // o número de arquivos em /quadros: com 8 fotos, 8
const imgs = [];

function ajusta() {
  canvas.width = canvas.clientWidth * devicePixelRatio;
  canvas.height = canvas.clientHeight * devicePixelRatio;
  desenha(estado.q);
}
// cobre o canvas sem distorcer (equivalente a object-fit: cover)
function pinta(img, alfa) {
  if (!img?.complete || !img.naturalWidth) return;
  const s = Math.max(canvas.width / img.width, canvas.height / img.height);
  const w = img.width * s, h = img.height * s;
  ctx.globalAlpha = alfa;
  ctx.drawImage(img, (canvas.width - w) / 2, (canvas.height - h) / 2, w, h);
  ctx.globalAlpha = 1;
}
// quadro atual cheio e o próximo por cima, na proporção do caminho entre os dois
function desenha(i) {
  const a = Math.floor(i), b = Math.min(a + 1, QUADROS - 1);
  pinta(imgs[a], 1);
  if (b !== a) pinta(imgs[b], i - a);
}

// quem pediu menos movimento vê o último quadro, parado
const reduzido = matchMedia('(prefers-reduced-motion: reduce)').matches;
const estado = { q: reduzido ? QUADROS - 1 : 0 };
for (let i = 0; i < QUADROS; i++) {
  const img = new Image();
  img.src = `/quadros/q-${String(i + 1).padStart(4, '0')}.webp`;
  imgs.push(img);
}
imgs[estado.q].onload = ajusta;
window.addEventListener('resize', ajusta);

if (!reduzido) {
  gsap.to(estado, {
    q: QUADROS - 1,
    ease: 'none',
    scrollTrigger: { trigger: '.topo-scroll', start: 'top top', end: '+=3000', pin: true, scrub: 0.5 },
    onUpdate: () => desenha(estado.q),
  });
}
</script>
```

Quadros de um vídeo:

```bash
mkdir -p public/quadros
ffmpeg -i video.mp4 -vf "fps=12,scale=1600:-1" -frames:v 60 -c:v libwebp -q:v 70 public/quadros/q-%04d.webp
```

Ajuste o `fps` pra caber o trecho escolhido em 60 quadros. O `end: '+=3000'` é quantos pixels de scroll a cena dura; com 8 fotos, uns 1.600.

Fotos do celular: mesma proporção pra todas (corte antes, não deixe o canvas cortar cada uma de um jeito) e WebP leve. Canvas em paisagem corta foto em retrato: no celular, troque o canvas pra retrato junto.

```bash
mkdir -p public/quadros && i=1
for f in fotos/*.jpg; do
  ffmpeg -v error -i "$f" -vf "scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900" \
    -c:v libwebp -q:v 72 "public/quadros/q-$(printf %04d $i).webp"; i=$((i+1))
done
```

## 4 · Regras

- `start: 'top top'`. Com `top center`, a seção fixa no meio do caminho.
- **Movimento reduzido sempre tratado:** quem pediu menos movimento vê o último quadro parado.
- **Peso:** cada quadro abaixo de ~150 KB. Precarregue os 10 primeiros (`<link rel="preload" as="image">`); o resto carrega enquanto a pessoa lê.
- **Celular:** corte os quadros pela metade ou troque por 4 a 6 imagens com transição. Canvas grande com 60 quadros trava telefone barato.
- **GSAP pela CDN no protótipo; no projeto de verdade, pelo `npm i gsap`** na pilha que o projeto usa.
- **Um por página.** Dois topos de scroll na mesma página cansam.
- O texto do topo continua legível e a ação principal continua visível na primeira tela.

## 5 · Antes de entregar

- `node tools/web/checa-site.mjs <url>`: transbordo, área de toque, imagem sem `alt`, erro de JavaScript.
- Role a página no celular de verdade, ou no modo de dispositivo do navegador com a CPU limitada a 4×.
- Auditoria do resto da página com a `web-designer`.
- Publicar é com o operador: entregue o projeto pronto pra build e diga onde subir.
