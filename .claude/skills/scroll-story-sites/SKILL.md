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
2. **Sem vídeo, com gerador de imagem:** 6 a 10 imagens-chave do antes, durante e depois, com transição suave entre vizinhas. Menos fluido que vídeo, honesto com o orçamento.
3. **Cena abstrata ou 3D:** Three.js com o progresso do scroll dirigindo a câmera.
4. **Nada disso cabe no prazo:** topo parado muito bem feito, com entrada simples. Topo parado bem executado ganha de scroll mal feito.

## 3 · Técnica: quadros num canvas

Fixe a seção, avance um índice de quadro com o progresso do scroll e desenhe o quadro atual num `<canvas>`. Precisa do GSAP com o plugin ScrollTrigger.

```html
<section class="topo-scroll" style="position:relative;height:100vh">
  <canvas id="topo" style="position:sticky;top:0;width:100%;height:100vh"></canvas>
</section>
<script>
gsap.registerPlugin(ScrollTrigger);
const canvas = document.getElementById('topo');
const ctx = canvas.getContext('2d');
const QUADROS = 60;
const imgs = [];

function ajusta() {
  canvas.width = canvas.clientWidth * devicePixelRatio;
  canvas.height = canvas.clientHeight * devicePixelRatio;
  desenha(estado.q);
}
function desenha(i) {
  const img = imgs[Math.round(i)];
  if (!img?.complete) return;
  // cobre o canvas sem distorcer (equivalente a object-fit: cover)
  const s = Math.max(canvas.width / img.width, canvas.height / img.height);
  const w = img.width * s, h = img.height * s;
  ctx.drawImage(img, (canvas.width - w) / 2, (canvas.height - h) / 2, w, h);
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

Ajuste o `fps` pra caber o trecho escolhido em 60 quadros. O `end: '+=3000'` é quantos pixels de scroll a cena dura.

## 4 · Regras

- `start: 'top top'`. Com `top center`, a seção fixa no meio do caminho.
- **Movimento reduzido sempre tratado:** quem pediu menos movimento vê o último quadro parado.
- **Peso:** cada quadro abaixo de ~150 KB. Precarregue os 10 primeiros (`<link rel="preload" as="image">`); o resto carrega enquanto a pessoa lê.
- **Celular:** corte os quadros pela metade ou troque por 4 a 6 imagens com transição. Canvas grande com 60 quadros trava telefone barato.
- **Um por página.** Dois topos de scroll na mesma página cansam.
- O texto do topo continua legível e a ação principal continua visível na primeira tela.

## 5 · Antes de entregar

- `node tools/web/checa-site.mjs <url>`: transbordo, área de toque, imagem sem `alt`, erro de JavaScript.
- Role a página no celular de verdade, ou no modo de dispositivo do navegador com a CPU limitada a 4×.
- Auditoria do resto da página com a `web-designer`.
- Publicar é com o operador: entregue o projeto pronto pra build e diga onde subir.
