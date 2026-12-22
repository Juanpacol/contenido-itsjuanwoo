#!/usr/bin/env node
// Prueba anti-parpadeo de subtítulos: simula 15 s de reproducción (60 fps) con cada estilo del catálogo y cuenta
// cuántas veces el Estudio reescribe #cap con un HTML IDÉNTICO al anterior. Reescribir lo mismo reinicia las animaciones
// de entrada (pop, barrido…) y el subtítulo parpadea en cada palabra. Resultado esperado: 0 en todos. Sale con código 1 si no.
// Uso: node tools/calidad/parpadeo.mjs <puerto> [estilo ...]   (con videos/<slug>/server.py <puerto> corriendo)
// No toca ninguna selección: el autoguardado se apaga en la página temporal.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const AQUI = dirname(fileURLToPath(import.meta.url));
const [port, ...pedidos] = process.argv.slice(2);
const cat = JSON.parse(readFileSync(join(AQUI, "../estudio/catalogo.json"), "utf8"));
const estilos = pedidos.length ? pedidos : cat.piezas.sub.filter(p => p.id !== "ninguno").map(p => p.id);
const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "pad-"));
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
  await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
  for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0").catch(() => 0)) break }
  await ev("document.fonts.ready.then(()=>1)"); await espera(800);
  const res = JSON.parse(await ev(`(async()=>{
    autosave=()=>{}; window.requestAnimationFrame=()=>0; await new Promise(r=>setTimeout(r,200));
    const out={}, cap=document.querySelector('#cap'), get=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');
    for (const sub of ${JSON.stringify(estilos)}) {
      st=structuredClone(DEF); st.sub=sub; rebuild(); CWI=Infinity; lastCap="";
      const t0=20; seek(t0); await new Promise(r=>setTimeout(r,500)); playing=true;
      let n=0, iguales=0, prev=null;
      Object.defineProperty(cap,'innerHTML',{configurable:true,set(h){n++; if(h===prev) iguales++; prev=h; get.set.call(this,h)},get(){return get.get.call(this)}});
      for(let i=0;i<60*15;i++){ G=t0+i/60; frame(false) }
      delete cap.innerHTML; playing=false; out[sub]={escrituras:n,identicas:iguales};
    }
    return JSON.stringify(out)})().catch(e=>JSON.stringify({error:e.message}))`));
  if (res.error) { console.error("parpadeo:", res.error); await fin(1) }
  let mal = 0;
  for (const [s, r] of Object.entries(res)) { const ok = r.identicas === 0; if (!ok) mal++; console.log(`${ok ? "ok  " : "MAL "} ${s.padEnd(28)} escrituras ${String(r.escrituras).padStart(3)}  idénticas a la anterior ${r.identicas}`) }
  console.log(mal ? `\n${mal} estilo(s) con parpadeo: cada escritura idéntica reinicia la animación.` : "\nSin parpadeo en ningún estilo.");
  await fin(mal ? 1 : 0);
} catch (e) { console.error("parpadeo:", e.message); await fin(1) }
