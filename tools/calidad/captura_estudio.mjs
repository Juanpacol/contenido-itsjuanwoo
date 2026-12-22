#!/usr/bin/env node
// Captura la pantalla completa del Estudio, una imagen por pestaña, para comparar antes y después de un cambio de interfaz.
// Uso: node tools/calidad/captura_estudio.mjs [carpeta_salida]     (por defecto referencias/ui-capturas, fuera de git)
//      node tools/calidad/captura_estudio.mjs --verificar          (captura dos veces, exige que salgan iguales y que no falte ningún control; no deja archivos)
//      node tools/calidad/captura_estudio.mjs --inventario         (reescribe controles_estudio.json: solo cuando se quita un control a propósito)
// Usa un proyecto sintético en una carpeta temporal (datos inventados, clip negro): no lee ni escribe videos/ y no muestra nada privado.
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync, symlinkSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const AQUI = dirname(fileURLToPath(import.meta.url)), EST = join(AQUI, "../estudio");
const espera = ms => new Promise(r => setTimeout(r, ms));
const verificar = process.argv[2] === "--verificar";
const salida = verificar || process.argv[2] === "--inventario" ? null : (process.argv[2] || join(AQUI, "../../referencias/ui-capturas"));
const base = mkdtempSync(join(tmpdir(), "ui-")), proy = join(base, "proyecto"), perfil = join(base, "chrome");
mkdirSync(join(proy, "assets/proxy"), { recursive: true });
for (const n of ["estudio.html", "server.py"]) symlinkSync(join(EST, n), join(proy, n));
symlinkSync(join(EST, "recetas/index.json"), join(proy, "recetas.json"));
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=90x160:r=5:d=2", "-pix_fmt", "yuv420p", join(proy, "assets/proxy/negro.mp4")]);
const PAL = "esto es un video de prueba con palabras inventadas para ver como queda la pantalla".split(" ");
const clips = [0, 1, 2, 3].map(i => ({ id: ["a", "b", "cv", "d"][i], start: i * 8, dur: 8, src: "assets/proxy/negro.mp4", ...(i == 2 ? { tipo: "cv" } : {}) }));
const words = []; for (let t = 0.1, i = 0; t < 31.7; t += 0.33, i++) words.push([+t.toFixed(3), +(t + 0.28).toFixed(3), PAL[i % PAL.length]]);
writeFileSync(join(proy, "estudio-data-cortado.json"), JSON.stringify({ clips, words, total: 32 }));
const puerto = 44000 + Math.floor(Math.random() * 1000);
const srv = spawn("python3", ["server.py", String(puerto)], { cwd: proy, stdio: "ignore" });
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); srv.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(base, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  if (!dport) throw new Error("no hay navegador (Chrome); define CHROME con su ruta");
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(), errores = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } else if (d.method === "Runtime.exceptionThrown") errores.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text) };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text); return r.result.result.value };
  await cdp("Runtime.enable"); await cdp("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  for (let i = 0; i < 100; i++) { try { if ((await fetch(`http://127.0.0.1:${puerto}/estudio.html`)).ok) break } catch {} await espera(100) }
  let controles = {};
  const tomar = async () => {
    await cdp("Page.navigate", { url: `http://127.0.0.1:${puerto}/estudio.html?cortado=1` });
    let listo = false; for (let i = 0; i < 100 && !listo; i++) { await espera(200); listo = await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&typeof RECETAS!=='undefined'&&RECETAS.length>0&&document.querySelectorAll('#nav a').length>0&&window.MARCO_LISTO===true").catch(() => false) }
    if (!listo) throw new Error("el Estudio no cargó el proyecto sintético");
    // sin autoguardado, sin bucle de dibujo y sin animaciones: la captura no depende del instante
    await ev("autosave=()=>{};window.requestAnimationFrame=()=>0;document.head.insertAdjacentHTML('beforeend','<style>*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}</style>');document.fonts.ready.then(()=>1)");
    await espera(1500);
    const claves = JSON.parse(await ev("JSON.stringify([...document.querySelectorAll('#nav a')].map(a=>a.dataset.k))")), fotos = {};
    const FIRMA = "JSON.stringify([...new Set([...document.querySelectorAll('header button,header [data-fase],#tr button,#tlz button,#panel button,#panel input,#panel select,#panel textarea,#panel [data-key]')].flatMap(e=>e.id?['#'+e.id]:Object.keys(e.dataset).map(k=>'data-'+k)))].sort())";
    controles = {};
    for (const k of claves) {
      await ev(`document.querySelector('#nav a[data-k="${k}"]').click();document.querySelector('#panel').scrollTop=0;1`);
      controles[k] = JSON.parse(await ev(FIRMA));
      // las miniaturas tienen que estar cargadas y dibujadas antes de la foto
      await ev("Promise.all([...document.images].map(i=>(i.loading='eager',i.decode().catch(()=>0)))).then(()=>1)");
      await espera(700);
      await cdp("Page.captureScreenshot", { format: "png" }); await espera(400);  // la primera toma obliga a pintar las miniaturas; se descarta
      fotos[k] = (await cdp("Page.captureScreenshot", { format: "png" })).result.data;
    }
    return fotos;
  };
  const a = await tomar();
  if (errores.length) throw new Error("errores de consola: " + errores.slice(0, 3).join(" | "));
  // inventario de controles: los de referencia tienen que seguir existiendo (se permiten nuevos); --inventario lo reescribe
  const REF = join(AQUI, "controles_estudio.json");
  if (process.argv[2] === "--inventario") { writeFileSync(REF, JSON.stringify(controles, null, 1) + "\n"); console.log("inventario de controles escrito"); await fin(0) }
  if (verificar) {
    const ref = JSON.parse(readFileSync(REF, "utf8")), faltan = Object.entries(ref).flatMap(([k, xs]) => xs.filter(x => !(controles[k] || []).includes(x)).map(x => `${k}: ${x}`));
    if (faltan.length) throw new Error("controles que ya no existen: " + faltan.join(", "));
    const b = await tomar();
    // el suavizado de las miniaturas cambia algún píxel entre tomas: se tolera hasta 0,1 % de píxeles distintos (un cambio real de interfaz mueve mucho más)
    const PY = "import sys\nfrom PIL import Image,ImageChops\na,b=(Image.open(x).convert('RGB') for x in sys.argv[1:3])\nh=ImageChops.difference(a,b).convert('L').point(lambda v:255 if v>24 else 0).histogram()\nprint(h[255]/(a.width*a.height))";
    const distintas = [];
    for (const k of Object.keys(a)) {
      const fa = join(base, "a.png"), fb = join(base, "b.png"); writeFileSync(fa, Buffer.from(a[k], "base64")); writeFileSync(fb, Buffer.from(b[k], "base64"));
      const f = +execFileSync("python3", ["-c", PY, fa, fb]).toString(); if (f > 0.001) distintas.push(`${k} (${(f * 100).toFixed(2)} %)`);
    }
    if (distintas.length) throw new Error("capturas que cambian entre dos tomas: " + distintas.join(", "));
    console.log(`capturas del Estudio: ${Object.keys(a).length} pestañas, estables en dos tomas`);
  } else {
    mkdirSync(salida, { recursive: true });
    for (const [k, v] of Object.entries(a)) writeFileSync(join(salida, k + ".png"), Buffer.from(v, "base64"));
    console.log(`${Object.keys(a).length} capturas en ${salida}`);
  }
  await fin(0);
} catch (e) { console.error("captura_estudio:", e.message); await fin(1) }
