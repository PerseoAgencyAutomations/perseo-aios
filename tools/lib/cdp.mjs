// Controle mínimo do Chromium pelo protocolo de depuração (CDP).
// Sem dependência: o WebSocket é nativo no Node 22+. Usado pelos módulos Vídeo
// (tools/video) e Web (tools/web).
//
// Chromium: CHROME_BIN no ambiente, ou o que o Playwright deixou em cache,
// ou chromium / google-chrome no PATH.
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

// VIEWPORT=1080x1920 no ambiente troca o tamanho (vídeo vertical); o padrão é 1280x720
const vp = /^(\d+)x(\d+)$/.exec(process.env.VIEWPORT || '');
export const VIEWPORT = vp ? { width: +vp[1], height: +vp[2] } : { width: 1280, height: 720 };

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function fromPlaywrightCache() {
	const base = path.join(os.homedir(), '.cache', 'ms-playwright');
	if (!fs.existsSync(base)) return null;
	const dirs = fs
		.readdirSync(base)
		.filter((d) => /^chromium-\d+$/.test(d))
		.sort((a, b) => Number(b.split('-')[1]) - Number(a.split('-')[1]));
	for (const d of dirs) {
		for (const sub of ['chrome-linux64/chrome', 'chrome-linux/chrome']) {
			const bin = path.join(base, d, sub);
			if (fs.existsSync(bin)) return bin;
		}
	}
	return null;
}

function fromPath() {
	for (const name of ['chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable']) {
		try {
			return execFileSync('which', [name], { encoding: 'utf8' }).trim() || null;
		} catch {}
	}
	return null;
}

export function chromeBinary() {
	const bin = process.env.CHROME_BIN || fromPlaywrightCache() || fromPath();
	if (!bin || !fs.existsSync(bin)) {
		throw new Error(
			'Chromium não encontrado. Aponte CHROME_BIN pra um binário, ou rode: npx playwright install chromium',
		);
	}
	return bin;
}

const tmpBase = () => (fs.existsSync('/dev/shm') ? '/dev/shm' : os.tmpdir());

/**
 * Abre `alvo` (arquivo local ou URL http/https) e devolve o controle.
 * Pronto = DOM completo, fontes carregadas e, se `needsSeek`, `window.seek` definida.
 */
export async function openPage(alvo, { transparent = false, needsSeek = false, viewport = VIEWPORT } = {}) {
	const isUrl = /^https?:\/\//.test(alvo);
	const target = isUrl ? alvo : 'file://' + path.resolve(alvo);
	const udd = fs.mkdtempSync(path.join(tmpBase(), 'cdp-'));
	const chrome = spawn(
		chromeBinary(),
		[
			'--headless=new',
			'--disable-gpu',
			'--no-sandbox',
			'--hide-scrollbars',
			'--force-device-scale-factor=1',
			`--window-size=${viewport.width},${viewport.height}`,
			'--remote-debugging-port=0',
			'--user-data-dir=' + udd,
			...(isUrl ? [] : ['--allow-file-access-from-files']),
			'about:blank',
		],
		{ stdio: ['ignore', 'ignore', 'ignore'] },
	);
	// erro no meio ou saída do processo: o Chromium e o perfil temporário não ficam pra trás
	let fechado = false;
	const limpa = () => {
		if (fechado) return;
		fechado = true;
		try {
			chrome.kill();
		} catch {}
		try {
			fs.rmSync(udd, { recursive: true, force: true });
		} catch {}
	};
	process.once('exit', limpa);
	// Ctrl+C e kill não disparam 'exit' sozinhos: limpa e sai com o código do sinal
	const porSinal = (sinal, codigo) => () => {
		limpa();
		process.exit(codigo);
	};
	const onInt = porSinal('SIGINT', 130);
	const onTerm = porSinal('SIGTERM', 143);
	process.once('SIGINT', onInt);
	process.once('SIGTERM', onTerm);
	try {
		return await conecta();
	} catch (e) {
		limpa();
		throw e;
	}

	async function conecta() {
	const portFile = path.join(udd, 'DevToolsActivePort');
	let port;
	for (let i = 0; i < 150 && !port; i++) {
		if (fs.existsSync(portFile)) port = fs.readFileSync(portFile, 'utf8').split('\n')[0].trim();
		if (!port) await sleep(100);
	}
	if (!port) throw new Error('o Chromium não abriu a porta de depuração');

	let tab;
	for (let i = 0; i < 60 && !tab; i++) {
		const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
		tab = list.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
		if (!tab) await sleep(100);
	}
	if (!tab) throw new Error('nenhuma aba encontrada');

	const ws = new WebSocket(tab.webSocketDebuggerUrl);
	await new Promise((res, rej) => {
		ws.onopen = res;
		ws.onerror = () => rej(new Error('não consegui falar com o Chromium'));
	});

	let id = 0;
	const pending = new Map();
	const listeners = new Map();
	ws.onmessage = (ev) => {
		const msg = JSON.parse(ev.data);
		if (msg.id && pending.has(msg.id)) {
			const { res, rej } = pending.get(msg.id);
			pending.delete(msg.id);
			msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result);
		} else if (msg.method && listeners.has(msg.method)) {
			for (const fn of listeners.get(msg.method)) fn(msg.params);
		}
	};
	const send = (method, params = {}) =>
		new Promise((res, rej) => {
			const n = ++id;
			pending.set(n, { res, rej });
			ws.send(JSON.stringify({ id: n, method, params }));
		});
	const on = (method, fn) => {
		if (!listeners.has(method)) listeners.set(method, []);
		listeners.get(method).push(fn);
		return () => listeners.set(method, listeners.get(method).filter((f) => f !== fn));
	};
	// navega e espera o evento de load da página nova (não o da anterior)
	const navigate = async (url, timeoutMs = 30000) => {
		let off;
		const loaded = new Promise((res) => (off = on('Page.loadEventFired', res)));
		const r = await send('Page.navigate', { url });
		if (r.errorText) throw new Error(`não abriu ${url}: ${r.errorText}`);
		await Promise.race([loaded, sleep(timeoutMs)]);
		off();
	};

	const evalJs = async (expression) => {
		const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
		if (r.exceptionDetails) {
			throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description ?? ''));
		}
		return r.result.value;
	};

	const setViewport = async ({ width, height, mobile = false }) => {
		await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
		await send('Emulation.setTouchEmulationEnabled', { enabled: mobile });
	};

	const waitReady = async (seek) => {
		for (let i = 0; i < 300; i++) {
			try {
				const ok = await evalJs(
					`(async () => {
						if (document.readyState !== 'complete') return false;
						await document.fonts.ready;
						return ${seek} ? typeof window.seek === 'function' : true;
					})()`,
				);
				if (ok) return;
			} catch {}
			await sleep(100);
		}
		throw new Error(seek ? `${alvo} não expôs window.seek` : `${alvo} não terminou de carregar`);
	};

	const goto = async (url) => {
		await navigate(url);
		await waitReady(false);
	};

	await send('Page.enable');
	await send('Runtime.enable');
	await setViewport(viewport);
	if (transparent) {
		await send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
	}
	await navigate(target);
	await waitReady(needsSeek);

	const duration = needsSeek ? Number(await evalJs('window.DURATION')) : 0;
	const seek = async (t) => {
		await evalJs(`window.seek(${t}); 1`);
	};
	const screenshot = async () => {
		const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
		return Buffer.from(shot.data, 'base64');
	};
	const close = async () => {
		ws.close();
		chrome.kill();
		await sleep(200);
		limpa();
		process.removeListener('exit', limpa);
		process.removeListener('SIGINT', onInt);
		process.removeListener('SIGTERM', onTerm);
	};

	return { send, on, evalJs, seek, screenshot, close, goto, setViewport, duration, file: isUrl ? alvo : path.resolve(alvo) };
	}
}

/** Atalho das cenas de vídeo: arquivo local que expõe window.seek e window.DURATION. */
export function openScene(file, { transparent = false, needsSeek = true } = {}) {
	return openPage(file, { transparent, needsSeek });
}
