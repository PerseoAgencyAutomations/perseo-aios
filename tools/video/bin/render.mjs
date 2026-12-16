#!/usr/bin/env node
// Renderiza uma cena em PNGs, quadro a quadro.
//
//   node bin/render.mjs cena.html saida/ [fps] [duração]
//   TRANSPARENT=1 node bin/render.mjs overlay.html saida/   (PNG com alfa, para sobrepor)
//
// A cena precisa expor window.seek(t) e window.DURATION. Nada de animação de CSS:
// o quadro tem que ser função pura de t, senão o render sai não determinístico.
import fs from 'node:fs';
import path from 'node:path';
import { openScene } from '../../lib/cdp.mjs';

const [, , sceneArg, outArg, fpsArg, durArg] = process.argv;
if (!sceneArg || !outArg) {
	console.error('uso: render.mjs cena.html saida/ [fps] [duração]');
	process.exit(1);
}

const outDir = path.resolve(outArg);
fs.mkdirSync(outDir, { recursive: true });
// apaga só quadros de um render anterior (00000.png...), nunca a pasta inteira
for (const f of fs.readdirSync(outDir)) if (/^\d{5}\.png$/.test(f)) fs.rmSync(path.join(outDir, f));

const fps = Number(fpsArg ?? 30);
const scene = await openScene(sceneArg, { transparent: process.env.TRANSPARENT === '1' });
const duration = Number(durArg ?? scene.duration);
if (!Number.isFinite(duration) || duration <= 0) {
	await scene.close();
	throw new Error('duração inválida: ' + duration);
}

const frames = Math.round(duration * fps);
const name = path.basename(scene.file);
for (let f = 0; f < frames; f++) {
	await scene.seek(f / fps);
	fs.writeFileSync(path.join(outDir, String(f).padStart(5, '0') + '.png'), await scene.screenshot());
	if (f % 60 === 0) process.stdout.write(`\r${name} ${f}/${frames}`);
}
process.stdout.write(`\r${name} ${frames}/${frames} quadros (${duration.toFixed(2)}s)\n`);

await scene.close();
process.exit(0);
