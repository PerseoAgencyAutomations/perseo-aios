---
name: video-explicativo
description: Faz vídeo explicativo curto (demo de produto, tutorial, Reels de bastidor) com cena em HTML renderizada quadro a quadro, narração por IA conferida, legenda nas pausas e gravação de tela. Roteiro, storyboard, cenas, narração, render e checagem antes de publicar. Trigger "faz um vídeo explicando", "vídeo de demo", "vídeo do produto", "narração do vídeo", "renderiza a cena", "vídeo de apresentação do serviço", "reels explicando".
---

# Vídeo explicativo

Abra a resposta com `[⚡ Skill ativada: Vídeo / video-explicativo]`.

Ferramentas: `tools/video/` (leia o README antes da primeira cena). Vídeo começa pelo roteiro, não pela cena.

## 1 · Roteiro

- **Comece por quem assiste:** a dor dele, o que o produto faz por ele, os passos, a prova, a chamada. A ferramenta que você usou é prova, não gancho. Não sabe quem assiste: pergunte; sem resposta, assuma e escreva a suposição no topo do roteiro.
- **Termina numa chamada:** a última fala diz o que a pessoa faz agora (chamar, testar, agendar).
- **Prova é dado real.** Sem dado, a cena mostra o processo, não um número. Exemplo inventado entra marcado como exemplo na tela.
- **Tamanho:** narração em português corre perto de 2,5 palavras por segundo. 30 s são umas 75 palavras.
- **Uma fala por ideia.** Cada fala vira um par em `falas.json`: `["01", "texto"]`.
- **Narração em português sem inglês solto:** termo comum se traduz ("community nodes" vira "nós da comunidade"). Fica em inglês: marca e nome de produto (n8n, WhatsApp), sigla, e palavra que o público já fala em inglês. Na dúvida, pense em como o cliente falaria numa conversa.
- Roteiro passa por `references/voice.md`.

## 2 · Storyboard

Tabela antes de qualquer HTML:

| Fala | Duração estimada | O que muda na tela |
|---|---|---|

- **Vídeo nunca parado.** Tela sem mudança visível por mais de 3 segundos é problema; 6 segundos é o teto absoluto.
- **Cada fala dispara um evento:** algo aparece, enche, conta, troca ou é destacado quando a voz fala dele.
- Gravação de tela parada (esperando carregar) se corta ou se acelera.

## 3 · Narração

- Rode `bin/narrate.py` pela cópia instalada do segredo (`/usr/local/lib/segredo/usar`, ver `tools/segredo/README.md`). A chave nunca aparece no chat. Narração custa dinheiro: diga o número de falas antes de rodar.
- **O ritmo vem da gravação.** Peça o tom no `--tom` ou o ritmo nos parâmetros da API. Esticar o áudio depois soa robótico (0,8×) ou estranho (1,15×).
- Fala que divergiu do roteiro: regrave só ela com `--only 03`.

## 4 · Cenas

- Uma cena por fala ou por bloco de falas, em `cenas/sNN.html`, usando `lib/scene.js` e `lib/scene.css`.
- O quadro é função de `t`. Nada de animação de CSS.
- Escreva com `bin/preview.mjs cena.html --audio narracao/NN.wav` aberto: é assim que a animação bate com a voz.
- Legenda: `bin/captions.py` gera `captions.js`; a cena chama `captions(CAPS['NN'])`.
- Visual: separe por tom e por linha fina, não por faixa colorida lateral. Sem rótulo pequeno em caixa alta em cima do título.

## 5 · Antes do render

- `bin/lint.mjs` em todas as cenas. Erro de layout se corrige antes, não depois.
- Confira o storyboard contra a regra dos 3 segundos.

## 6 · Render e montagem

- `bin/render.mjs` por cena, ffmpeg pra juntar quadros, áudio e gravação de tela.
- Vertical: `VIEWPORT=1080x1920`.
- Trilha de fundo, se houver: uns 15 dB abaixo da voz.

## 7 · Antes de publicar

- **Transcreva o arquivo final inteiro** com `bin/check_narration.py`. A transcrição que o modelo de voz devolve diz o que ele pretendia falar, não o que saiu no áudio. Nome próprio costuma aparecer como divergência falsa: a lista é pra ouvir, não pra regravar no automático.
- Assista uma vez inteiro, com som.
- Abra o vídeo no player do sistema e confira o começo, o meio e o fim.
- Quem publica é o operador. Título e descrição em nome dele passam pelo rascunho antes.

## Rigor

Vídeo que vai a público nasce Cuidadoso: lint limpo, narração conferida por outro modelo e o arquivo final assistido. Diga na entrega o que foi conferido e o que não foi.
