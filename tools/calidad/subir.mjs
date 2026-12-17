#!/usr/bin/env node
// Prueba de la zona de soltar del Estudio con arrastres simulados en Chrome sin ventana.
// Uso: node tools/calidad/subir.mjs <puerto>   (con el server.py de un proyecto temporal corriendo). Sale con código 1 si algo falla.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os"; import { join } from "node:path";
const port = process.argv[2]; const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "sub-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1280,900", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value };
  await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html` });
  for (let i = 0; i < 100; i++) { await espera(200); if (await ev("!!document.querySelector('#subir')").catch(() => 0)) break }
  const R = {};
  R.boton = await ev("!!document.querySelector('#subirBtn')");
  R.zonas = await ev("document.querySelectorAll('#subir .z').length");
  R.oculto = await ev("!document.querySelector('#subir').classList.contains('on')");
  await ev(`(()=>{const dt=new DataTransfer();dt.items.add(new File(['x'],'a.png',{type:'image/png'}));window.dispatchEvent(new DragEvent('dragenter',{dataTransfer:dt,bubbles:true}))})()`);
  R.apareceAlArrastrar = await ev("document.querySelector('#subir').classList.contains('on')");
  const soltar = (zona, nombre, b64, tipo) => ev(`(async()=>{const b=Uint8Array.from(atob('${b64}'),c=>c.charCodeAt(0));const dt=new DataTransfer();dt.items.add(new File([b],'${nombre}',{type:'${tipo}'}));
    document.querySelector('#subir .z[data-d="${zona}"]').dispatchEvent(new DragEvent('drop',{dataTransfer:dt,bubbles:true,cancelable:true}));
    for(let i=0;i<60;i++){await new Promise(r=>setTimeout(r,150));const t=document.querySelector('#subirEstado').textContent;if(t.startsWith('✓')||t.startsWith('✗'))return t}return 'sin respuesta: '+document.querySelector('#subirEstado').textContent})()`);
  const png = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==", "base64").toString("base64");
  R.buena = await soltar("recurso", "Captura de prueba.png", png, "image/png");
  R.falsa = await soltar("recurso", "mala.png", Buffer.from("esto no es una imagen").toString("base64"), "image/png");
  R.ocultaAlSoltar = await ev("!document.querySelector('#subir').classList.contains('on')");
  console.log(JSON.stringify(R));
  const ok = R.boton && R.zonas === 3 && R.oculto && R.apareceAlArrastrar && R.buena.startsWith("✓") && R.falsa.startsWith("✗") && R.ocultaAlSoltar;
  await fin(ok ? 0 : 1);
} catch (e) { console.error(String(e).slice(0, 300)); await fin(1) }
