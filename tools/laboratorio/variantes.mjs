#!/usr/bin/env node
// Laboratorio de variantes: dibuja una pieza con muchas combinaciones (tipografías × paletas) sobre gris neutro, para ELEGIR (generar es barato, elegir es lo que importa).
// Uso: node tools/laboratorio/variantes.mjs <puerto> <pieza>  (títulos y subtítulos) [--n 12] [--paso 11]
//   <pieza>   una de las que están en tools/laboratorio/ejes.json (hoy: dos-lineas)
//   --n       cuántas variantes dibujar (la primera siempre es el original, sin cambios)
//   --paso    salto para repartir las combinaciones de forma pareja y siempre igual (sin azar); debe ser coprimo con el total de combinaciones (hoy 56: sirve 11, 13, 17…)
// Salida (local, fuera de git): referencias/laboratorio/<categoría>-<pieza>/NN.png y variantes.json. Después: python3 tools/laboratorio/hoja.py <pieza>
// Parte del estado por defecto del Estudio, no de tu selección. No toca ninguna selección ni video: todo vive en una página temporal.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const AQUI = dirname(fileURLToPath(import.meta.url)), RAIZ = join(AQUI, "../..");
const args = process.argv.slice(2), [port, pieza] = args;
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? +args[i + 1] : d };
const N = opt("--n", 12), PASO = opt("--paso", 11);
const E = JSON.parse(readFileSync(join(AQUI, "ejes.json"), "utf8"))[pieza];
if (!port || !E) { console.error("Uso: node tools/laboratorio/variantes.mjs <puerto> <pieza> [--n 12] [--paso 11]. Piezas: " + Object.keys(JSON.parse(readFileSync(join(AQUI, "ejes.json"), "utf8"))).filter(k => !k.startsWith("_")).join(", ")); process.exit(1) }
// combinaciones: todas las parejas par × paleta, repartidas con un salto fijo
const todas = []; for (const pa of E.ejes.paletas) for (const par of E.ejes.pares) todas.push({ par, pa });
const gcd = (a, b) => b ? gcd(b, a % b) : a; if (gcd(PASO, todas.length) !== 1) { console.error(`--paso ${PASO} no es coprimo con ${todas.length} combinaciones: repetiría variantes. Prueba otro (ej. 11, 13, 17).`); process.exit(1) }
const BASE = E.base || {};  // valores que se fijan en todas las casillas para que la comparación sea justa (ej. texto ya escrito)
const elegidas = [{ id: 0, nombre: "Original (sin cambios)", tlf: {...BASE} }];
for (let i = 0; elegidas.length < N && i < todas.length; i++) {
  const { par, pa } = todas[(i * PASO) % todas.length];
  const { nombre: np, ...vp } = par, { nombre: nc, ...vc } = pa;
  elegidas.push({ id: elegidas.length, nombre: `${np} · ${nc}`, tlf: { ...BASE, ...vp, ...vc } });
}
const OUT = join(RAIZ, "referencias/laboratorio", `${E.cat}-${pieza}`); rmSync(OUT, { recursive: true, force: true }); mkdirSync(OUT, { recursive: true });
const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "lab-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1280,900", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value };
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  let listo = false; for (let intento = 0; intento < 3 && !listo; intento++) {  // la página a veces carga lenta: se reintenta
    await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
    for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0&&typeof DEF!=='undefined'").catch(() => 0)) { listo = true; break } }
  }
  if (!listo) throw new Error("el Estudio no terminó de cargar");
  await ev("document.fonts.ready.then(()=>1)"); await espera(800); await ev("autosave=()=>{};1");
  for (const v of elegidas) {
    await ev(`st=structuredClone(DEF);Object.assign(st,{${E.cat}:${JSON.stringify(pieza)},stk:"ninguno"});st.texts={...st.texts,...${JSON.stringify(E.textos || {})}};st.tlf=${JSON.stringify(v.tlf)};rebuild();${E.cat === "sub" ? `CWI=Infinity;seek(WORDS[${E.momento.palabra}][0]+.05);` : `CWI=0;seek(${E.momento.segundo});`}1`);
    await ev(`Promise.all([${["Inter", "Instrument Serif", "Montserrat", "Archivo Black", "Yellowtail", "Caveat", "JetBrains Mono"].map(f => `document.fonts.load('40px "${f}"')`).join(",")}]).then(()=>document.fonts.ready).then(()=>1)`); await espera(900);
    await ev("lastCap=lastTtl=lastCards='';CARDKEY='';frame(true);v.style.visibility='hidden';document.querySelector('#st').style.background='#808080';1"); await espera(300);
    const r = await ev("(()=>{const b=document.querySelector('#st').getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()");
    const z = E.recorte || [0, 1];
    const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: r[0], y: r[1] + r[3] * z[0], width: r[2], height: r[3] * z[1], scale: 540 / r[2] } });
    writeFileSync(join(OUT, String(v.id).padStart(2, "0") + ".png"), Buffer.from(shot.result.data, "base64"));
    console.log(String(v.id).padStart(2, "0"), v.nombre);
  }
  writeFileSync(join(OUT, "variantes.json"), JSON.stringify({ cat: E.cat, pieza, variantes: elegidas }, null, 1));
  console.log(`\n${elegidas.length} variantes en ${OUT}\nSiguiente: python3 tools/laboratorio/hoja.py ${pieza}`);
  await fin(0);
} catch (e) { console.error("variantes:", e.message); await fin(1) }
