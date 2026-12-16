#!/usr/bin/env node
// Verifica o layout de uma cena ao longo do tempo, antes de gastar minutos renderizando.
//
//   node bin/lint.mjs cena.html [outra.html] [--step 0.25]
//
// Percorre a cena de 0 até DURATION e acusa três coisas:
//   fora da tela        elemento visível passando da borda do quadro (VIEWPORT, padrão 1280x720)
//   texto cortado       caixa com overflow escondido menor que o texto dentro dela
//   sobreposição        dois elementos com texto/imagem por cima um do outro
//
// Falso positivo acontece quando a sobreposição é de propósito. Marque o elemento
// com data-lint-ignore e ele sai da conta.
import path from 'node:path';
import { openScene, VIEWPORT } from '../../lib/cdp.mjs';

const args = process.argv.slice(2);
const stepIndex = args.indexOf('--step');
const step = stepIndex === -1 ? 0.25 : Number(args[stepIndex + 1]);
const files = args.filter((a, i) => i !== stepIndex && i !== (stepIndex === -1 ? -1 : stepIndex + 1));
if (!files.length) {
	console.error('uso: lint.mjs cena.html [--step 0.25]');
	process.exit(1);
}

const CHECK = `(() => {
	const W = ${VIEWPORT.width}, H = ${VIEWPORT.height};
	const opacityOf = (el) => {
		let o = 1, n = el;
		while (n && n.nodeType === 1) {
			const s = getComputedStyle(n);
			if (s.display === 'none' || s.visibility === 'hidden') return 0;
			o *= parseFloat(s.opacity || '1');
			n = n.parentElement;
		}
		return o;
	};
	const label = (el) => {
		const cls = typeof el.className === 'string' && el.className.trim()
			? '.' + el.className.trim().split(/\\s+/).join('.') : '';
		const txt = (el.textContent || '').trim().replace(/\\s+/g, ' ');
		return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + cls + (txt ? ' "' + txt.slice(0, 30) + '"' : '');
	};
	const candidates = [...document.body.querySelectorAll('*')].filter((el) => {
		if (el.closest('[data-lint-ignore]')) return false;
		if (['SCRIPT', 'STYLE', 'LINK', 'BR'].includes(el.tagName)) return false;
		const media = el.tagName === 'IMG' || el.tagName === 'svg';
		const ownText = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
		return media || ownText;
	});
	const items = candidates
		.map((el) => ({ el, r: el.getBoundingClientRect(), o: opacityOf(el), inline: getComputedStyle(el).display === 'inline' }))
		.filter((x) => x.r.width > 0 && x.r.height > 0);
	const out = [];
	for (const { el, r, o } of items) {
		if (o <= 0.15) continue;
		if (r.left < -2 || r.top < -2 || r.right > W + 2 || r.bottom > H + 2) {
			out.push({ kind: 'fora da tela', a: label(el) });
		}
		const ov = getComputedStyle(el).overflow;
		if ((ov === 'hidden' || ov === 'clip') && (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2)) {
			out.push({ kind: 'texto cortado', a: label(el) });
		}
	}
	for (let i = 0; i < items.length; i++) {
		for (let j = i + 1; j < items.length; j++) {
			const A = items[i], B = items[j];
			if (A.o <= 0.6 || B.o <= 0.6) continue;
			if (A.el.contains(B.el) || B.el.contains(A.el)) continue;
			// caixa de elemento inline é a união das linhas dele: vizinho no mesmo
			// parágrafo cai dentro dela sem que exista sobreposição visual
			if ((A.inline || B.inline) && A.el.parentElement === B.el.parentElement) continue;
			// camada de fundo (svg de tela cheia, painel atrás de tudo) sobrepõe todo
			// mundo por definição, e isso não é defeito
			const full = W * H * 0.6;
			if (A.r.width * A.r.height >= full || B.r.width * B.r.height >= full) continue;
			const x = Math.min(A.r.right, B.r.right) - Math.max(A.r.left, B.r.left);
			const y = Math.min(A.r.bottom, B.r.bottom) - Math.max(A.r.top, B.r.top);
			if (x <= 1 || y <= 1) continue;
			const area = x * y;
			const smaller = Math.min(A.r.width * A.r.height, B.r.width * B.r.height);
			if (area / smaller > 0.12) {
				out.push({ kind: 'sobreposição', a: label(A.el), b: label(B.el), pct: Math.round((area / smaller) * 100) });
			}
		}
	}
	return JSON.stringify(out);
})()`;

let failed = 0;
for (const file of files) {
	const scene = await openScene(file);
	const found = new Map();
	for (let t = 0; t <= scene.duration + 1e-6; t += step) {
		await scene.seek(Math.min(t, scene.duration));
		for (const p of JSON.parse(await scene.evalJs(CHECK))) {
			const key = [p.kind, p.a, p.b ?? ''].join(' | ');
			const hit = found.get(key) ?? { ...p, from: t, to: t, n: 0 };
			hit.to = t;
			hit.n++;
			hit.pct = Math.max(hit.pct ?? 0, p.pct ?? 0);
			found.set(key, hit);
		}
	}
	await scene.close();

	const name = path.basename(file);
	const amostras = Math.round(scene.duration / step) + 1;
	if (!found.size) {
		console.log(`✓ ${name}: layout limpo em ${amostras} instantes`);
		continue;
	}
	// achado em uma amostra só costuma ser elemento em movimento cruzando outro;
	// ele é reportado, mas não reprova a cena
	const firmes = [...found.values()].filter((p) => p.n > 1);
	const passageiros = [...found.values()].filter((p) => p.n === 1);
	if (firmes.length) failed++;
	console.log(`${firmes.length ? '✗' : '~'} ${name}: ${firmes.length} problema(s), ${passageiros.length} cruzamento(s) de um quadro`);
	for (const p of [...firmes, ...passageiros]) {
		const quando = p.n === 1 ? `só em ${p.from.toFixed(2)}s, cruzamento` : `de ${p.from.toFixed(2)}s a ${p.to.toFixed(2)}s`;
		const quanto = p.kind === 'sobreposição' ? ` (${p.pct}% do menor)` : '';
		console.log(`   ${p.kind}${quanto}, ${quando}`);
		console.log(`     ${p.a}`);
		if (p.b) console.log(`     ${p.b}`);
	}
}
process.exit(failed ? 1 : 0);
