// Helpers das cenas. Tudo é função pura de t: nada de CSS animation ou transition,
// senão o render frame a frame sai não determinístico.

const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const seg = (t, t0, t1) => clamp01((t - t0) / (t1 - t0));
const lerp = (a, b, u) => a + (b - a) * u;
const easeOut = (u) => 1 - Math.pow(1 - u, 3);
const easeInOut = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

/** Entrada padrão: sobe e aparece. */
function appear(el, t, t0, dur = 0.55, dy = 20) {
	const u = easeOut(seg(t, t0, t0 + dur));
	el.style.opacity = u;
	el.style.transform = `translateY(${((1 - u) * dy).toFixed(2)}px)`;
	return u;
}

/** Aparece e some. */
function flash(el, t, t0, t1, dur = 0.4) {
	const inU = easeOut(seg(t, t0, t0 + dur));
	const outU = easeOut(seg(t, t1, t1 + dur));
	el.style.opacity = inU * (1 - outU);
	return inU * (1 - outU);
}

/** Preenche uma barra .bar > i até `p` (0..1). */
function fillBar(el, t, t0, p, dur = 0.8) {
	const u = easeOut(seg(t, t0, t0 + dur));
	el.querySelector('i').style.width = (p * u * 100).toFixed(2) + '%';
	return u;
}

/** Conta um número. */
function count(el, t, t0, to, dur = 0.9, fmt = (v) => v.toFixed(2)) {
	const u = easeOut(seg(t, t0, t0 + dur));
	el.textContent = fmt(to * u);
}

/** Digita um texto. */
function type(el, t, t0, text, cps = 26) {
	const n = Math.floor(clamp01((t - t0) * cps / text.length) * text.length);
	el.textContent = text.slice(0, n);
}

/** Legendas: [[t0, t1, texto], ...] no elemento .cap */
function captions(list) {
	const el = document.createElement('div');
	el.className = 'cap';
	document.body.appendChild(el);
	return (t) => {
		const hit = list.find(([a, b]) => t >= a && t < b);
		if (!hit) {
			el.style.opacity = 0;
			return;
		}
		el.textContent = hit[2];
		const u = easeOut(seg(t, hit[0], hit[0] + 0.22));
		const out = easeOut(seg(t, hit[1] - 0.22, hit[1]));
		el.style.opacity = u * (1 - out);
	};
}

/** Marca d'água no canto: watermark('logo.svg'). Sem arquivo, não faz nada. */
function watermark(src) {
	if (!src) return null;
	const img = document.createElement('img');
	img.className = 'wm';
	img.src = src;
	document.body.appendChild(img);
	return img;
}
