#!/usr/bin/env node
// Abre el Estudio en Chrome sin ventana (estado por defecto, autoguardado apagado) y evalúa un archivo JavaScript dentro de la página.
// Uso: node tools/calidad/evaluar.mjs <puerto> <archivo.js> [--captura salida.png]
//   El archivo debe ser una expresión que devuelva algo (por ejemplo una función autoejecutable async); se imprime el resultado.
//   Sirve para probar el Estudio sin tocar ninguna selección: todo vive en la página temporal.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os"; import { join } from "node:path";
const [port, archivo, ...resto] = process.argv.slice(2);
if (!port || !archivo) { console.error("Uso: node tools/calidad/evaluar.mjs <puerto> <archivo.js> [--captura salida.png]"); process.exit(1) }
const cap = resto.includes("--captura") ? resto[resto.indexOf("--captura") + 1] : null;
const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "eva-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1500,950", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value };
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1500, height: 950, deviceScaleFactor: 1, mobile: false });
  let listo = false; for (let intento = 0; intento < 3 && !listo; intento++) {
    await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
    for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0&&typeof DEF!=='undefined'").catch(() => 0)) { listo = true; break } }
  }
  if (!listo) throw new Error("el Estudio no terminó de cargar");
  await ev("document.fonts.ready.then(()=>1)"); await espera(800); await ev("autosave=()=>{};1");
  const r = await ev(readFileSync(archivo, "utf8"));
  console.log(typeof r === "string" ? r : JSON.stringify(r, null, 1));
  if (cap) { await espera(600); const sh = await cdp("Page.captureScreenshot", { format: "png" }); writeFileSync(cap, Buffer.from(sh.result.data, "base64")); console.log("captura:", cap) }
  await fin(0);
} catch (e) { console.error("evaluar:", e.message); await fin(1) }
