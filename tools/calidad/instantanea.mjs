#!/usr/bin/env node
// Guarda el HTML de cada pestaña del Estudio y un cuadro de varias piezas, para comparar antes y después de tocar el código.
// Uso: node tools/calidad/instantanea.mjs <puerto> <carpeta_salida>   (el servidor de videos/<slug> ya corriendo; no guarda nada en tus selecciones)
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os"; import { join } from "node:path";
const [port, out] = process.argv.slice(2); mkdirSync(out, { recursive: true });
const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "ins-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1280,900", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value };
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  const errores = []; 
  await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
  for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0").catch(() => 0)) break }
  await ev("document.fonts.ready.then(()=>1)"); await espera(1000);
  await ev("autosave=()=>{};1");
  // 1) HTML del panel por pestaña, con cada pieza del catálogo seleccionada
  const tabs = JSON.parse(await ev("JSON.stringify(TABS.map(t=>t[0]))"));
  for (const t of tabs) { await ev(`tab='${t}';renderNav();renderPanel();1`); writeFileSync(join(out, `panel-${t}.html`), await ev("document.querySelector('#panel').innerHTML")) }
  // 1b) panel con cada pieza que trae controles de ajuste
  for (const [t, k, idp] of [["estilo","sub","palabra-pastilla"],["estilo","sub","palabra-gigante"],["estilo","sub","palabra-color"],["titulos","title","crece"],["titulos","title","apilado"],["trans","trans","corte-papel"],["trans","trans","corte-color"],["efectos","tarj","collage"]]) {
    await ev(`st=structuredClone(DEF);st['${k}']='${idp}';rebuild();tab='${t}';renderNav();renderPanel();1`); writeFileSync(join(out, `panel-${t}--${idp}.html`), await ev("document.querySelector('#panel').innerHTML")) }
  await ev("st=structuredClone(DEF);rebuild();1");
  // 2) un cuadro por cada pieza de cada categoría visual
  const casos = JSON.parse(await ev("JSON.stringify(Object.fromEntries(['sub','title','trans','stk','face','cv','tarj','cta'].map(k=>[k,OPT[k].map(o=>o[0])])))"));
  for (const [k, ids] of Object.entries(casos)) for (const idp of ids) {
    const t = k === "trans" ? "CLIPS[1].start+0.5" : k === "cta" ? "TOTAL-1.5" : k === "title" || k === "stk" ? "TITLES[1].a+1.2" : k === "tarj" ? "CLIPS[2].start+3" : k === "cv" ? "CVW.length?CVW[0].a+2:CLIPS[1].start+2" : "CLIPS[1].start+4";
    try {
      await ev(`st=structuredClone(DEF);${k === "trans" ? "st.tlf={momentos:[CLIPS[1].start]};" : ""}st['${k}']='${idp}';rebuild();seek(${t});1`); await espera(450);
      await ev("lastCap=lastTtl=lastCards=lastCv='';CARDKEY='';frame(true);1"); await espera(150);
      const r = JSON.parse(await ev("JSON.stringify((()=>{const b=document.querySelector('#st').getBoundingClientRect();return [b.x,b.y,b.width,b.height]})())"));
      const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: r[0], y: r[1], width: r[2], height: r[3], scale: 1 } });
      writeFileSync(join(out, `cuadro-${k}-${idp}.png`), Buffer.from(shot.result.data, "base64"));
    } catch (e) { errores.push(`${k}:${idp}: ${e.message.slice(0, 120)}`) }
  }
  writeFileSync(join(out, "errores.txt"), errores.join("\n"));
  console.log("listo", Object.values(casos).flat().length, "cuadros,", tabs.length, "pestañas,", errores.length, "errores");
  await fin(0);
} catch (e) { console.error("instantanea:", e.message); await fin(1) }
