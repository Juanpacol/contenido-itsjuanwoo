#!/usr/bin/env node
// Dibuja una pieza del Estudio en un momento exacto y guarda el cuadro (1080x1920) sin tocar ninguna selección.
// Uso: node tools/calidad/capturar.mjs <puerto> <caso.json> <salida.png> [json con cambios de tlf]
// Parte siempre del estado por defecto del Estudio (DEF), no de la selección guardada del video: la prueba no depende de lo que tengas elegido.
// El servidor de videos/<slug> ya debe estar corriendo. Todo cambio vive solo en la página (el autoguardado se apaga).
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os"; import { join } from "node:path";
const [port, casoF, out, extra] = process.argv.slice(2);
const caso = JSON.parse(readFileSync(casoF, "utf8")); if (extra) caso.tlf = { ...(caso.tlf || {}), ...JSON.parse(extra) };
const espera = ms => new Promise(r => setTimeout(r, ms));
const chromeBin = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const perfil = mkdtempSync(join(tmpdir(), "cal-"));
const chrome = spawn(chromeBin, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1280,900", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value };
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
  for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0").catch(() => 0)) break }
  await ev("document.fonts.ready.then(()=>1)"); await espera(800);
  await ev(`autosave=()=>{};st=Object.assign(structuredClone(DEF),${JSON.stringify(caso.estado || {})});st.tlf=${JSON.stringify(caso.tlf || {})};${caso.texts ? `st.texts={...st.texts,...${JSON.stringify(caso.texts)}};` : ""}rebuild();${caso.palabras ? `WORDS=${JSON.stringify(caso.palabras)};CWI=Infinity;` : ""}1`);
  await ev(`seek(${caso.t});1`); await espera(900);
  await ev("lastCap=lastTtl=lastCards='';CARDKEY='';frame(true);1"); await espera(400);
  if (caso.fondoNeutro) await ev("v.style.visibility='hidden';document.querySelector('#st').style.background='#808080';1");  // mide solo la pieza, sin tu cara ni tu fondo
  const r = await ev("(()=>{const b=document.querySelector('#st').getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()");
  const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: r[0], y: r[1], width: r[2], height: r[3], scale: 1080 / r[2] } });
  writeFileSync(out, Buffer.from(shot.result.data, "base64"));
  await fin(0);
} catch (e) { console.error("capturar:", e.message); await fin(1) }
