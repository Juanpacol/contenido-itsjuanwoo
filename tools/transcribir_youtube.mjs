#!/usr/bin/env node
// Lee la transcripción pública de un video de YouTube (la misma que ves en «Mostrar transcripción») sin descargar el video ni iniciar sesión.
// Uso: node tools/transcribir_youtube.mjs <url o id> <nombre>      → referencias/<nombre>-transcripcion.txt  (local, fuera de git)
// Cómo: abre la página en Chrome sin ventana, abre el panel de transcripción y lee el texto en pantalla. Son subtítulos automáticos: traen errores de palabras.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const RAIZ = join(dirname(fileURLToPath(import.meta.url)), "..");
let [entrada, nombre] = process.argv.slice(2);
if (!entrada || !nombre) { console.error("Uso: node tools/transcribir_youtube.mjs <url o id> <nombre>"); process.exit(1) }
const url = /^https?:/.test(entrada) ? entrada : `https://www.youtube.com/watch?v=${entrada}`;
const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "yt-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1400,1000", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (m, p = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params: p })) });
  const ev = async e => (await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true })).result?.result?.value;
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1400, height: 1000, deviceScaleFactor: 1, mobile: false });
  let n = 0;
  for (let intento = 0; intento < 3 && n < 10; intento++) {
    await cdp("Page.navigate", { url }); await espera(6000);
    await ev(`(()=>{const v=document.querySelector('video');v&&v.pause();const b=[...document.querySelectorAll('button')].find(x=>/reject all|rechazar todo/i.test(x.textContent));b&&b.click()})()`); await espera(1500);
    await ev(`(()=>{const m=document.querySelector('#description-inline-expander #expand, tp-yt-paper-button#expand');m&&m.click()})()`); await espera(1500);
    const abre = await ev(`(()=>{const b=[...document.querySelectorAll('button, yt-button-shape button')].find(x=>/show transcript|mostrar transcripci/i.test(x.textContent||x.getAttribute('aria-label')||''));if(b){b.click();return true}return false})()`);
    if (!abre) { console.error("No encontré el botón «Mostrar transcripción» (¿el video no tiene subtítulos?). Título: " + await ev("document.title")); continue }
    for (let i = 0; i < 25; i++) { await espera(1000); n = await ev("document.querySelectorAll('transcript-segment-view-model, ytd-transcript-segment-renderer').length"); if (n > 10) break }
  }
  if (n < 10) { console.error("No se pudo leer la transcripción."); await fin(2) }
  const filas = JSON.parse(await ev(`JSON.stringify([...document.querySelectorAll('transcript-segment-view-model, ytd-transcript-segment-renderer')].map(e=>{const t=e.querySelector('[class*=imestamp]');const tx=[...e.querySelectorAll('span, div')].filter(n=>n.children.length===0&&n.textContent.trim()&&!/^\\\\d+:\\\\d\\\\d(:\\\\d\\\\d)?$/.test(n.textContent.trim())).map(n=>n.textContent.trim());return [t&&t.textContent.trim(),[...new Set(tx)].join(' ')]}))`));
  const limpio = filas.map(([t, x]) => `[${t}] ${String(x || "").replace(/^(\d+:\d\d(:\d\d)? )?\d+ (hours?|minutes?|seconds?)(, \d+ (hours?|minutes?|seconds?))* /, "")}`);
  mkdirSync(join(RAIZ, "referencias"), { recursive: true });
  const out = join(RAIZ, "referencias", `${nombre}-transcripcion.txt`); writeFileSync(out, limpio.join("\n"));
  console.log(`${filas.length} fragmentos, ${limpio.join(" ").length} letras → ${out}`);
  await fin(0);
} catch (e) { console.error("transcribir_youtube:", e.message); await fin(1) }
