#!/usr/bin/env node
// Prueba de la barra de edición (línea de tiempo) del Estudio con eventos simulados en Chrome sin ventana.
// Uso: node tools/calidad/linea.mjs <puerto>   (con el server.py de un proyecto temporal que tenga DOS tomas de 10 s (la segunda empieza en 10 s) y palabras en 2.0-2.4, 2.5-2.9 y 6.0-6.5 s)
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os"; import { join } from "node:path";
const port = process.argv[2]; const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "lin-"));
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
  await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html` });
  for (let i = 0; i < 100; i++) { await espera(200); if (await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&!!document.querySelector('#tlz')&&typeof WORDS!=='undefined'&&WORDS.length>0").catch(() => 0)) break }
  const R = JSON.parse(await ev(`(async()=>{
    autosave=()=>{}; const out={}, w=ms=>new Promise(r=>setTimeout(r,ms));
    const X=t=>{const r=cv.getBoundingClientRect();return r.left+t/TOTAL*r.width}, ptr=(tipo,t,extra={})=>cv.dispatchEvent(new PointerEvent(tipo,{clientX:X(t),clientY:cv.getBoundingClientRect().top+20,pointerId:1,bubbles:true,...extra}));
    out.estructura=!!(document.querySelector('#tls')&&document.querySelector('#fm')&&document.querySelector('#fp')&&document.querySelector('#zMas'));
    const w1=WORDS.find(x=>x[0]>=1.9&&x[0]<=2.1), pps=cv.getBoundingClientRect().width/TOTAL, cerca=3/pps;
    ptr('pointerdown',w1[0]+cerca); await w(120); ptr('pointerup',w1[0]+cerca); out.imanSnapA=+G.toFixed(3); out.palabraInicio=w1[0];
    ptr('pointerdown',w1[0]+cerca,{altKey:true}); await w(120); ptr('pointerup',w1[0]+cerca,{altKey:true}); out.sinIman=+G.toFixed(3); out.sinImanEsperado=+(w1[0]+cerca).toFixed(3);
    ptr('pointerdown',0.9,{altKey:true}); await w(80); ptr('pointermove',4.2,{altKey:true}); await w(150); ptr('pointermove',7.7,{altKey:true}); await w(200); ptr('pointerup',7.7,{altKey:true}); out.arrastreFinal=+G.toFixed(2);
    ptr('pointermove',w1[0]+cerca); out.etiqueta=document.querySelector('#tltip').textContent; out.etiquetaVisible=document.querySelector('#tltip').style.display=='block';
    const a0=cv.clientWidth; document.querySelector('#zMas').click(); await w(150); out.zoom1=cv.clientWidth/a0; const info=document.querySelector('#zInfo').textContent;
    document.querySelector('#zMas').click(); await w(150); out.zoom2=+(cv.clientWidth/a0).toFixed(2); out.zoomInfo=document.querySelector('#zInfo').textContent;
    out.canvasNoRoto=cv.width>=cv.clientWidth&&cv.width<=32000; document.querySelector('#zTodo').click(); await w(150); out.zoomTodo=cv.clientWidth/a0;
    seek(3.0); await w(300); const g0=G; document.dispatchEvent(new KeyboardEvent('keydown',{key:'.',bubbles:true})); await w(200); out.fotoAdelante=+(G-g0).toFixed(4);
    document.dispatchEvent(new KeyboardEvent('keydown',{key:',',bubbles:true})); await w(200); out.fotoAtras=+(G-g0).toFixed(4);
    // ---- cortes sobre la barra
    const sh={shiftKey:true}, id1=CLIPS[0].id, cuts=()=>JSON.stringify(CUT[id1]||[]), arrastrar=async(a,b)=>{ptr('pointerdown',a,sh);await w(40);ptr('pointermove',(a+b)/2,sh);await w(60);ptr('pointermove',b,sh);await w(60);out._sel=document.querySelector('#tlsel').style.display;ptr('pointerup',b,sh);await w(80)};
    await arrastrar(2.1,2.6); out.corteAjustado=cuts(); out.seleccionVisible=out._sel=='block';
    out.botonesTrasCorte=[document.querySelector('#cDes').disabled,document.querySelector('#cRe').disabled,document.querySelector('#cGua').style.display!='none'];
    document.querySelector('#cDes').click(); await w(80); out.tasDeshacer=cuts(); out.rehacerHabilitado=!document.querySelector('#cRe').disabled;
    document.querySelector('#cRe').click(); await w(80); out.trasRehacer=cuts();
    await arrastrar(2.2,2.3); out.devolver=cuts();
    await arrastrar(9.0,11.0); out.entreClips=cuts(); out.clip2SinCorte=!(CUT[CLIPS[1]?.id]||[]).length;
    await arrastrar(5.0,5.03); out.demasiadoCorto=cuts();
    document.querySelector('#cGua').click(); await w(500); out.guardado=await fetch('/cortes.json?'+Date.now()).then(r=>r.json()).then(j=>JSON.stringify(j.clips[id1].quitar)).catch(e=>'ERR'); out.botonGuardarOculto=document.querySelector('#cGua').style.display=='none';
    return JSON.stringify(out)})().catch(e=>JSON.stringify({error:e.message}))`));
  console.log(JSON.stringify(R));
  const f = 1 / 30, ok = !R.error && R.estructura && Math.abs(R.imanSnapA - R.palabraInicio) < 0.005 && Math.abs(R.sinIman - R.sinImanEsperado) < 0.05 && Math.abs(R.arrastreFinal - 7.7) < 0.15
    && R.etiquetaVisible && R.etiqueta.includes("⌖") && R.zoom1 > 1.4 && R.zoom2 > 2 && R.zoomInfo.startsWith("zoom") && R.canvasNoRoto && Math.abs(R.zoomTodo - 1) < 0.01
    && Math.abs(R.fotoAdelante - f) < 0.012 && Math.abs(R.fotoAtras) < 0.012
    && R.corteAjustado == '[[2,2.9]]' && R.seleccionVisible && R.botonesTrasCorte.join() == 'false,true,true' && R.tasDeshacer == '[]' && R.rehacerHabilitado && R.trasRehacer == '[[2,2.9]]'
    && R.devolver == '[]' && R.entreClips == '[[9,10]]' && R.clip2SinCorte && R.demasiadoCorto == '[[9,10]]' && R.guardado == '[[9,10]]' && R.botonGuardarOculto;
  await fin(ok ? 0 : 1);
} catch (e) { console.error(String(e).slice(0, 300)); await fin(1) }
