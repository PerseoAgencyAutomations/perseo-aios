#!/usr/bin/env node
// Confere um site publicado em várias larguras de tela. Sem dependência: usa tools/lib/cdp.mjs.
//
//   node tools/web/checa-site.mjs https://exemplo.com.br [--local] [--links 40] [--espera 1500]
//   node tools/web/checa-site.mjs pagina.html            (arquivo local: sem checagem de link)
//
// FALHA (sai com código 1):
//   transbordo      algo passa da largura da tela e cria rolagem lateral
//   toque           link ou botão menor que 24x24 px no celular, sem os 24 px de folga em volta
//                   que o WCAG 2.2 (2.5.8) aceita como exceção; link dentro de frase não conta
//   erro de JS      exceção na página, até --espera ms depois de carregar
//   recurso         imagem, script, CSS, fonte ou mídia respondendo 400 ou mais, ou que não carregou
//   página          o próprio endereço respondendo 400 ou mais
//   link quebrado   link da mesma origem respondendo 400 ou mais
//   h1              nenhum ou mais de um
//   viewport        sem <meta name="viewport">
// AVISO:
//   console.error, imagem sem alt, botão principal menor que 44x44 px, texto menor que 12 px no celular,
//   sem título ou descrição, sem og:image (a prévia do link no WhatsApp sai sem foto)
//   --local: sem link de telefone (tel:) ou WhatsApp visível no celular
import fs from 'node:fs';
import path from 'node:path';
import { openPage } from '../lib/cdp.mjs';

const args = process.argv.slice(2);
const opt = (nome, padrao) => {
	const i = args.indexOf(nome);
	return i === -1 ? padrao : args[i + 1];
};
const valores = new Set([opt('--links'), opt('--espera')].filter(Boolean));
const bruto = args.find((a) => !a.startsWith('--') && !valores.has(a));
const ehUrl = /^https?:\/\//.test(bruto || '');
if (!bruto || (!ehUrl && !fs.existsSync(bruto))) {
	console.error('uso: checa-site.mjs https://site | pagina.html [--local] [--links 40] [--espera 1500]');
	process.exit(2);
}
const alvo = ehUrl ? bruto : 'file://' + path.resolve(bruto);
const LOCAL = args.includes('--local');
const MAX_LINKS = Number(opt('--links', 40));
const ESPERA = Number(opt('--espera', 1500));
if (!Number.isInteger(MAX_LINKS) || MAX_LINKS < 0 || !Number.isFinite(ESPERA) || ESPERA < 0) {
	console.error('--links pede um inteiro (0 desliga) e --espera, milissegundos');
	process.exit(2);
}
const dorme = (ms) => new Promise((r) => setTimeout(r, ms));
const LARGURAS = [360, 390, 768, 1024, 1280, 1920];

const falhas = [];
const avisos = [];
const falha = (m) => falhas.push(m);
const aviso = (m) => avisos.push(m);

let pagina;
try {
	pagina = await openPage(ehUrl ? bruto : path.resolve(bruto), { viewport: { width: 390, height: 844, mobile: true } });
} catch (e) {
	console.error(`não consegui abrir ${alvo}: ${e.message}`);
	process.exit(2);
}
const errosJs = [];
const consoleErros = [];
const recursos = [];
pagina.on('Runtime.exceptionThrown', (p) => errosJs.push(p.exceptionDetails?.exception?.description?.split('\n')[0] || p.exceptionDetails?.text));
pagina.on('Runtime.consoleAPICalled', (p) => {
	if (p.type === 'error') consoleErros.push(p.args?.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 140));
});
// só o que a página precisa pra aparecer; chamada de API (fetch/XHR) pode responder 401 de propósito
const TIPOS = new Set(['Image', 'Script', 'Stylesheet', 'Font', 'Media']);
const pedidos = new Map();
let statusPrincipal = null;
pagina.on('Network.requestWillBeSent', (p) => pedidos.set(p.requestId, { url: p.request.url, tipo: p.type }));
pagina.on('Network.responseReceived', (p) => {
	if (p.type === 'Document' && p.frameId && p.response?.url?.split('#')[0] === alvo.split('#')[0]) statusPrincipal = p.response.status;
	if (TIPOS.has(p.type) && p.response?.status >= 400) recursos.push(`${p.response.status} ${p.response.url}`);
});
// arquivo local não tem status HTTP: o que não existe chega como falha de carga
pagina.on('Network.loadingFailed', (p) => {
	const r = pedidos.get(p.requestId);
	if (r && TIPOS.has(p.type || r.tipo) && !p.canceled) recursos.push(`não carregou (${p.errorText}) ${r.url}`);
});
await pagina.send('Network.enable');
// recarrega pra pegar erro que acontece no carregamento, já com os ouvintes ligados
await pagina.goto(alvo);
await dorme(ESPERA);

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
		const alvos = [...document.querySelectorAll('a[href], button, input, select, textarea, [role=button]')]
			.filter(vis)
			// link dentro de frase é exceção da própria regra
			.filter((el) => !(el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.parentElement?.closest('p, li')))
			.map((el) => ({ el, r: el.getBoundingClientRect() }));
		const menor = (a) => a.r.width < 24 || a.r.height < 24;
		const centro = (r) => [r.left + r.width / 2, r.top + r.height / 2];
		const distRet = ([x, y], r) => Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom));
		// exceção de espaçamento: um círculo de 24 px no centro do alvo pequeno não encosta em outro alvo
		// nem no círculo de outro alvo pequeno
		const folga = (a) => alvos.every((b) => b === a || (menor(b)
			? Math.hypot(centro(a.r)[0] - centro(b.r)[0], centro(a.r)[1] - centro(b.r)[1]) >= 24
			: distRet(centro(a.r), b.r) >= 12));
		for (const a of alvos) {
			const { el, r } = a;
			const rot = nome(el) + ' "' + (el.textContent || el.value || el.getAttribute('aria-label') || '').trim().slice(0, 30) + '"';
			if (menor(a) && !folga(a)) pequenos.push(rot + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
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
	await dorme(300);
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

await dorme(ESPERA);
if (statusPrincipal >= 400) falha(`a própria página respondeu ${statusPrincipal}`);
for (const e of [...new Set(errosJs)]) falha(`erro de JS: ${e}`);
for (const r of [...new Set(recursos)]) falha(`recurso quebrado: ${r}`);
for (const c of [...new Set(consoleErros)]) aviso(`console.error: ${c}`);
await pagina.close();

let testados = 0;
for (const url of ehUrl ? meta.links.slice(0, MAX_LINKS) : []) {
	testados++;
	try {
		let r = await fetch(url, { method: 'HEAD', redirect: 'follow' });
		if (r.status === 405 || r.status === 403) r = await fetch(url, { redirect: 'follow' });
		if (r.status >= 400) falha(`link quebrado (${r.status}): ${url}`);
	} catch (e) {
		falha(`link não respondeu: ${url} (${e.cause?.code || e.message})`);
	}
}

const linhaLinks = ehUrl ? `links da mesma origem testados: ${testados}/${meta.links.length}` : 'links: não testados (arquivo local)';
console.log(`${alvo}\nlarguras: ${LARGURAS.join(', ')} · ${linhaLinks}\n`);
for (const f of falhas) console.log('FALHA  ' + f);
for (const a of avisos) console.log('aviso  ' + a);
console.log(`\n${falhas.length} falha(s), ${avisos.length} aviso(s)`);
process.exit(falhas.length ? 1 : 0);
