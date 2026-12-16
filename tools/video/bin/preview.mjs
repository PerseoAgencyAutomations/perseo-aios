#!/usr/bin/env node
// Abre a cena no seu navegador com barra de tempo, para editar vendo.
//
//   node bin/preview.mjs exemplo/cena.html
//   node bin/preview.mjs exemplo/cena.html --audio narracao/01.wav
//
// Sobe um servidor local (o file:// do navegador barra parte disto) e injeta uma
// barra com slider, play e passo de quadro. Com --audio, o tempo da cena passa a
// ser o tempo do áudio: é assim que se confere se a animação bate com a narração.
//   espaço = toca/pausa · setas = um quadro · shift+setas = um segundo
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { spawn } from 'node:child_process';

const args = process.argv.slice(2);
const opt = (name, fallback) => {
	const i = args.indexOf(name);
	return i === -1 ? fallback : args[i + 1];
};
const sceneArg = args.find((a) => !a.startsWith('--') && a !== opt('--audio') && a !== opt('--port') && a !== opt('--root'));
if (!sceneArg) {
	console.error('uso: preview.mjs cena.html [--audio arquivo.wav] [--port 4321] [--root dir]');
	process.exit(1);
}

const scene = path.resolve(sceneArg);
const toolDir = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
// a raiz precisa conter a cena e a lib/ que ela referencia
const root = path.resolve(opt('--root', scene.startsWith(toolDir + path.sep) ? toolDir : path.dirname(scene)));
const port = Number(opt('--port', 4321));
const audio = opt('--audio', '');

const TYPES = {
	'.html': 'text/html; charset=utf-8',
	'.css': 'text/css; charset=utf-8',
	'.js': 'text/javascript; charset=utf-8',
	'.mjs': 'text/javascript; charset=utf-8',
	'.json': 'application/json',
	'.svg': 'image/svg+xml',
	'.png': 'image/png',
	'.jpg': 'image/jpeg',
	'.webp': 'image/webp',
	'.woff2': 'font/woff2',
	'.wav': 'audio/wav',
	'.mp3': 'audio/mpeg',
	'.mp4': 'video/mp4',
};

const BAR = (audioSrc) => `
<style>
	#hud { position: fixed; left: 0; right: 0; bottom: 0; z-index: 2147483647;
		display: flex; align-items: center; gap: 14px; padding: 10px 16px;
		background: #05060890; backdrop-filter: blur(6px); border-top: 1px solid #2a303c;
		font: 500 14px ui-monospace, monospace; color: #edeff3; }
	#hud button { background: #161a22; color: #edeff3; border: 1px solid #3a4150;
		border-radius: 8px; padding: 6px 14px; font: inherit; cursor: pointer; }
	#hud input[type=range] { flex: 1; accent-color: #00ff41; }
	#hud b { color: #00ff41; font-weight: 500; }
</style>
<div id="hud" data-lint-ignore>
	<button id="hud-play">▶</button>
	<input id="hud-range" type="range" min="0" step="0.0005" />
	<span><b id="hud-t">0.00</b>s / <span id="hud-d">0</span>s · q<span id="hud-f">0</span></span>
</div>
<script>
(() => {
	const D = window.DURATION || 1;
	const fps = 30;
	const audio = ${audioSrc ? `new Audio(${JSON.stringify(audioSrc)})` : 'null'};
	const range = document.getElementById('hud-range');
	const play = document.getElementById('hud-play');
	range.max = D;
	document.getElementById('hud-d').textContent = D.toFixed(2);
	let t = 0, playing = false, startedAt = 0, startedFrom = 0;

	function draw(v) {
		t = Math.max(0, Math.min(D, v));
		window.seek(t);
		range.value = t;
		document.getElementById('hud-t').textContent = t.toFixed(2);
		document.getElementById('hud-f').textContent = Math.round(t * fps);
	}
	function tick() {
		if (!playing) return;
		const now = audio ? audio.currentTime : startedFrom + (performance.now() - startedAt) / 1000;
		if (now >= D) { stop(); draw(D); return; }
		draw(now);
		requestAnimationFrame(tick);
	}
	function start() {
		playing = true; play.textContent = '❚❚';
		startedAt = performance.now(); startedFrom = t;
		if (audio) { audio.currentTime = t; audio.play(); }
		requestAnimationFrame(tick);
	}
	function stop() { playing = false; play.textContent = '▶'; if (audio) audio.pause(); }

	play.onclick = () => (playing ? stop() : start());
	range.oninput = () => { stop(); draw(Number(range.value)); };
	addEventListener('keydown', (e) => {
		const d = e.shiftKey ? 1 : 1 / fps;
		if (e.code === 'Space') { e.preventDefault(); playing ? stop() : start(); }
		if (e.code === 'ArrowRight') { e.preventDefault(); stop(); draw(t + d); }
		if (e.code === 'ArrowLeft') { e.preventDefault(); stop(); draw(t - d); }
	});
	draw(0);
})();
</script>`;

const server = http.createServer((req, res) => {
	const url = new URL(req.url, 'http://localhost');
	const file = path.join(root, decodeURIComponent(url.pathname));
	if (!(file === root || file.startsWith(root + path.sep)) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
		res.writeHead(404).end('não encontrei ' + url.pathname);
		return;
	}
	const ext = path.extname(file);
	const type = TYPES[ext] ?? 'application/octet-stream';
	if (ext === '.html') {
		const html = fs.readFileSync(file, 'utf8') + BAR(audio);
		res.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' }).end(html);
		return;
	}
	res.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' }).end(fs.readFileSync(file));
});

server.listen(port, '127.0.0.1', () => {
	const rel = path.relative(root, scene).split(path.sep).map(encodeURIComponent).join('/');
	const url = `http://127.0.0.1:${port}/${rel}`;
	console.log(`preview em ${url}`);
	console.log(`raiz: ${root}`);
	console.log('recarregue a página depois de editar a cena. ctrl+c encerra.');
	if (!args.includes('--no-open')) spawn('xdg-open', [url], { stdio: 'ignore', detached: true }).unref();
});
