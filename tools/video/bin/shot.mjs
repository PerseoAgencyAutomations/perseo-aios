#!/usr/bin/env node
// Tira um PNG do tamanho do quadro (VIEWPORT, padrão 1280x720) de cada página passada. Serve para capa, card e print de cena.
//
//   node bin/shot.mjs capa.html outra.html
//   node bin/shot.mjs cena.html --at 4.2      (uma cena animada, no instante t)
//
// O arquivo sai com o mesmo nome, extensão .png, ao lado do HTML.
import fs from 'node:fs';
import path from 'node:path';
import { openScene } from '../../lib/cdp.mjs';

const args = process.argv.slice(2);
const atIndex = args.indexOf('--at');
const at = atIndex === -1 ? null : Number(args[atIndex + 1]);
const files = args.filter((a, i) => i !== atIndex && i !== (atIndex === -1 ? -1 : atIndex + 1));
if (!files.length) {
	console.error('uso: shot.mjs pagina.html [outra.html] [--at segundos]');
	process.exit(1);
}

for (const file of files) {
	const scene = await openScene(file, { needsSeek: at !== null });
	if (at !== null) await scene.seek(at);
	const out = path.resolve(file).replace(/\.[^./]+$/, '') + '.png';
	if (out === path.resolve(file)) throw new Error('a saída seria o próprio arquivo: ' + file);
	fs.writeFileSync(out, await scene.screenshot());
	console.log('ok', out);
	await scene.close();
}
process.exit(0);
