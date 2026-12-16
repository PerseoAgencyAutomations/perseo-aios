#!/usr/bin/env node
// Confere um site publicado em várias larguras de tela. Sem dependência: usa tools/lib/cdp.mjs.
//
//   node tools/web/checa-site.mjs https://exemplo.com.br [--local] [--links 40]
//
// FALHA (sai com código 1):
//   transbordo      algo passa da largura da tela e cria rolagem lateral
//   toque           link ou botão menor que 24x24 px no celular (WCAG 2.2, 2.5.8)
//   erro de JS      exceção na página
//   link quebrado   link da mesma origem respondendo 400 ou mais
//   h1              nenhum ou mais de um
//   viewport        sem <meta name="viewport">
// AVISO:
//   imagem sem alt, botão principal menor que 44x44 px, texto menor que 12 px no celular,
//   sem título ou descrição, sem og:image (a prévia do link no WhatsApp sai sem foto)
//   --local: sem link de telefone (tel:) ou WhatsApp visível no celular
import { openPage } from '../lib/cdp.mjs';

const args = process.argv.slice(2);
const opt = (nome, padrao) => {
	const i = args.indexOf(nome);
	return i === -1 ? padrao : args[i + 1];
};
const alvo = args.find((a) => /^https?:\/\//.test(a));
if (!alvo) {
	console.error('uso: checa-site.mjs https://site [--local] [--links 40]');
	process.exit(2);
}
const LOCAL = args.includes('--local');
const MAX_LINKS = Number(opt('--links', 40));
const LARGURAS = [360, 390, 768, 1024, 1280, 1920];

const falhas = [];
const avisos = [];
const falha = (m) => falhas.push(m);
const aviso = (m) => avisos.push(m);

const pagina = await openPage(alvo, { viewport: { width: 390, height: 844, mobile: true } });
const errosJs = [];
pagina.on('Runtime.exceptionThrown', (p) => errosJs.push(p.exceptionDetails?.exception?.description?.split('\n')[0] || p.exceptionDetails?.text));
// recarrega pra pegar erro que acontece no carregamento, já com o ouvinte ligado
await pagina.goto(alvo);

const MEDE = (mobile) => `(() => {
	const W = innerWidth;
	const vis = (el) => {
		const s = getComputedStyle(el);
		if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false;
		// escondido só pra quem vê (sr-only, visually-hidden): leitor de tela usa, o dedo não
		if (s.clip === 'rect(0px, 0px, 0px, 0px)' || s.clipPath === 'inset(50%)') return false;
		const r = el.getBoundingClientRect();
		return r.width > 0 && r.height > 0;
	};
	const nome = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
		(typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\\s+/).slice(0, 2).join('.') : '');
	const largura = document.documentElement.scrollWidth;
	const largos = [];
	if (largura > W + 1) {
		for (const el of document.body.querySelectorAll('*')) {
			if (!vis(el)) continue;
			const r = el.getBoundingClientRect();
			if (r.right > W + 1 && r.width <= largura) largos.push(nome(el) + ' (' + Math.round(r.right) + 'px)');
			if (largos.length >= 5) break;
		}
	}
	const pequenos = [], medios = [];
	const texto = [];
	if (${mobile}) {
		for (const el of document.querySelectorAll('a[href], button, input, select, textarea, [role=button]')) {
			if (!vis(el)) continue;
			const r = el.getBoundingClientRect();
			// link dentro de parágrafo é exceção da própria regra
			const emTexto = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.parentElement?.closest('p, li');
			if (emTexto) continue;
			const rot = nome(el) + ' "' + (el.textContent || el.value || el.getAttribute('aria-label') || '').trim().slice(0, 30) + '"';
			if (r.width < 24 || r.height < 24) pequenos.push(rot + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
			else if ((r.width < 44 || r.height < 44) && el.matches('button, .btn, [class*=button], [class*=btn], a[href^="tel:"], a[href*="wa.me"], a[href*="whatsapp"]'))
				medios.push(rot + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
		}
		const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
		while (walker.nextNode() && texto.length < 5) {
			const n = walker.currentNode;
			if (!n.textContent.trim() || !n.parentElement || !vis(n.parentElement)) continue;
			const fs = parseFloat(getComputedStyle(n.parentElement).fontSize);
			if (fs < 12) texto.push(nome(n.parentElement) + ' ' + fs + 'px "' + n.textContent.trim().slice(0, 25) + '"');
		}
	}
	const contato = [...document.querySelectorAll('a[href^="tel:"], a[href*="wa.me"], a[href*="api.whatsapp.com"], a[href*="whatsapp://"]')].filter(vis).length;
	return { W, largura, largos, pequenos, medios, texto, contato };
})()`;

const vistos = new Set();
let contatoNoCelular = 0;
for (const W of LARGURAS) {
	const mobile = W < 768;
	await pagina.setViewport({ width: W, height: mobile ? 844 : 900, mobile });
	await pagina.goto(alvo);
	const m = await pagina.evalJs(MEDE(mobile));
	// sem meta viewport o celular desenha em 980px: quem acusa isso é a checagem de viewport
	if (m.largura > m.W + 1) falha(`transbordo em ${W}px: a página tem ${m.largura}px. Passam da borda: ${m.largos.join(', ') || 'não achei o elemento'}`);
	for (const p of m.pequenos) if (!vistos.has('p' + p)) { vistos.add('p' + p); falha(`toque pequeno em ${W}px: ${p}`); }
	for (const p of m.medios) if (!vistos.has('m' + p)) { vistos.add('m' + p); aviso(`botão principal abaixo de 44x44 em ${W}px: ${p}`); }
	for (const t of m.texto) if (!vistos.has('t' + t)) { vistos.add('t' + t); aviso(`texto pequeno em ${W}px: ${t}`); }
	if (mobile) contatoNoCelular = Math.max(contatoNoCelular, m.contato);
}

const meta = await pagina.evalJs(`(() => {
	const q = (s) => document.querySelector(s);
	return {
		titulo: document.title.trim(),
		descricao: q('meta[name=description]')?.content?.trim() || '',
		og: q('meta[property="og:image"]')?.content || '',
		viewport: !!q('meta[name=viewport]'),
		h1: document.querySelectorAll('h1').length,
		semAlt: [...document.images].filter((i) => !i.hasAttribute('alt')).map((i) => (i.currentSrc || i.src).split('/').pop().slice(0, 40)),
		links: [...new Set([...document.querySelectorAll('a[href]')].map((a) => a.href))]
			.filter((h) => h.startsWith(location.origin) && !h.includes('#')),
	};
})()`);

if (!meta.viewport) falha('sem <meta name="viewport">: o celular mostra a versão de computador encolhida');
if (meta.h1 !== 1) falha(`a página tem ${meta.h1} h1 (o certo é 1)`);
if (!meta.titulo) aviso('sem <title>');
if (!meta.descricao) aviso('sem meta description: o Google inventa o resumo');
if (!meta.og) aviso('sem og:image: o link no WhatsApp e nas redes sai sem foto');
if (meta.semAlt.length) aviso(`${meta.semAlt.length} imagem(ns) sem alt: ${meta.semAlt.slice(0, 5).join(', ')}`);
if (LOCAL && !contatoNoCelular) aviso('negócio local sem link de telefone ou WhatsApp visível no celular');

for (const e of [...new Set(errosJs)]) falha(`erro de JS: ${e}`);
await pagina.close();

let testados = 0;
for (const url of meta.links.slice(0, MAX_LINKS)) {
	testados++;
	try {
		let r = await fetch(url, { method: 'HEAD', redirect: 'follow' });
		if (r.status === 405 || r.status === 403) r = await fetch(url, { redirect: 'follow' });
		if (r.status >= 400) falha(`link quebrado (${r.status}): ${url}`);
	} catch (e) {
		falha(`link não respondeu: ${url} (${e.cause?.code || e.message})`);
	}
}

console.log(`${alvo}\nlarguras: ${LARGURAS.join(', ')} · links da mesma origem testados: ${testados}/${meta.links.length}\n`);
for (const f of falhas) console.log('FALHA  ' + f);
for (const a of avisos) console.log('aviso  ' + a);
console.log(`\n${falhas.length} falha(s), ${avisos.length} aviso(s)`);
process.exit(falhas.length ? 1 : 0);
