#!/usr/bin/env node
// Genera las miniaturas del Estudio: una imagen por pieza del catálogo, sobre fondo gris neutro.
// Uso: node tools/calidad/miniaturas.mjs <puerto> [categoria ...]
// El servidor de un video (videos/<slug>/server.py <puerto>) debe estar corriendo. Nada se guarda en la selección:
// el autoguardado se apaga en la página temporal. Salida: tools/estudio/miniaturas/<categoria>-<id>.jpg
// Las transiciones que no son de pantalla completa (corte-limpio, empuje…) no tienen un cuadro fijo que mostrar: se omiten.
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const AQUI = dirname(fileURLToPath(import.meta.url)), OUT = join(AQUI, "../estudio/miniaturas");
const [port, ...cats0] = process.argv.slice(2);
const MUESTRA = readFileSync(join(AQUI, "muestra-recurso.json"), "utf8");  // datos de ejemplo para las piezas de la Lista de recursos (miniatura sintética marcada como ejemplo)
const CONVIDEO = ["cv", "tarj", "cta", "stk", "color"];  // se ven sobre un cuadro de tu video; el resto sobre gris
const CATS = cats0.length ? cats0 : ["title", "sub", "trans", "cv", "cta", "recurso"];  // face, tarj y stk no: son movimiento o dependen del momento y una imagen fija no los distingue
const cat = JSON.parse(readFileSync(join(AQUI, "../estudio/catalogo.json"), "utf8"));
mkdirSync(OUT, { recursive: true });
const espera = ms => new Promise(r => setTimeout(r, ms));
const chromeBin = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const perfil = mkdtempSync(join(tmpdir(), "mini-"));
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
  let listo = false; for (let intento = 0; intento < 3 && !listo; intento++) {  // la página a veces carga lenta: se reintenta
    await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
    for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0&&typeof DEF!=='undefined'&&typeof RECS!=='undefined'").catch(() => 0)) { listo = true; break } }
  }
  if (!listo) throw new Error("el Estudio no terminó de cargar");
  await ev("document.fonts.ready.then(()=>1)"); await espera(800);
  await ev("autosave=()=>{};1");
  for (const c of CATS) for (const p of cat.piezas[c] || []) {
    // estado limpio y solo esta pieza; el momento se elige según la categoría
    const est = { sub: "tech-bold", title: "paso-serif", trans: "corte-limpio", cv: "fondo-difuminado", face: [], tarj: "ninguna", cta: "sin-cta", stk: "ninguno" };
    if (c === "trans" && !p.pantalla) continue;
    const t = await ev(`(()=>{
      st=structuredClone(DEF);st.tlf={};Object.assign(st,${JSON.stringify(est)});st[${JSON.stringify(c)}]=${JSON.stringify(p.id)};rebuild();
      if(${JSON.stringify(c)}=="recurso"){CWI=0;RECS=${MUESTRA};st.recurso=[${JSON.stringify(p.id)}];lastRecurso="";return 15.2}
      if(${JSON.stringify(c)}=="sub"){CWI=Infinity;const w=WORDS[Math.min(25,WORDS.length-1)];return w?w[0]+.05:1}
      if(${JSON.stringify(c)}=="title"){CWI=0;const T=TITLES.find(x=>!x.hook&&!x.cta)||TITLES[0];return T?T.a+1.1:1}
      if(${JSON.stringify(c)}=="trans"){return ccMom()[0]+TL().dur*.45}
      if(["face","cv","tarj","cta","stk"].includes(${JSON.stringify(c)})){
        if(${JSON.stringify(c)}=="face")st.face=[${JSON.stringify(p.id)}];
        const k=${JSON.stringify(c)};
        if(k=="cv")return (CVW[0]?CVW[0].a:CLIPS[2].start)+1.6;
        if(k=="tarj")return CLIPS[1].start+2.2;
        if(k=="cta")return CLIPS[CLIPS.length-1].start+1.0;
        if(k=="stk"){const T=TITLES.find(x=>!x.hook&&!x.cta)||TITLES[0];return T?T.a+1.1:1}
        return 3}
      return 1})()`);
    await ev(`seek(${t});1`); await espera(700);
    await ev(`lastCap=lastTtl=lastCards='';CARDKEY='';frame(true);${CONVIDEO.includes(c)?"v.style.visibility='';document.querySelector('#st').style.background='';1":"v.style.visibility='hidden';document.querySelector('#st').style.background='#808080';1"}`); await espera(350);
    const r = await ev("(()=>{const b=document.querySelector('#st').getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()");
    const Z = { title: [0.07, 0.34], sub: [0.58, 0.22], trans: [0, 1], recurso: [0.30, 0.50] }[c] || [0, 1];  // franja vertical donde vive la pieza: [inicio, alto] como fracción del cuadro
    const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: r[0], y: r[1] + r[3] * Z[0], width: r[2], height: r[3] * Z[1], scale: 360 / r[2] } });
    const png = join(OUT, `${c}-${p.id}.png`); writeFileSync(png, Buffer.from(shot.result.data, "base64"));
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", png, "-q:v", "5", join(OUT, `${c}-${p.id}.jpg`)]); rmSync(png);
    console.log("ok", c, p.id, "t=" + (+t).toFixed(2));
  }
  await fin(0);
} catch (e) { console.error("miniaturas:", e.message); await fin(1) }
