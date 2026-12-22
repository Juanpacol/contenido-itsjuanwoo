#!/usr/bin/env node
// Calibra los estilos de subtítulo del Estudio con el MISMO medidor que se usa en los reels (reconocimiento de texto de macOS, textos_vision.swift):
// dibuja cada estilo en un proyecto sintético, lo captura y mide el alto de la caja de texto a 1080 de ancho (`calibracion.alto_px` en catalogo.json).
// Con ese número, una receta con parametros.sub.alto_px calcula la escala exacta del estilo que elija.
// Uso: node tools/calidad/calibrar_subtitulos.mjs [--escribir] [--verificar]
//   sin banderas: imprime la calibración; --escribir: la guarda en tools/estudio/catalogo.json; --verificar: aplica escala 1.5 y centro 0.65 y comprueba lo medido.
// El fondo del proyecto sintético es negro: con un gris medio el alto medido varió 10-20 % entre corridas. Solo macOS con swift y Chrome. Proyecto sintético en carpeta temporal, fuera de videos/; no hornea ni renderiza.
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync, symlinkSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const AQUI = dirname(fileURLToPath(import.meta.url)), EST = join(AQUI, "../estudio"), CATALOGO = join(EST, "catalogo.json");
const espera = ms => new Promise(r => setTimeout(r, ms)), ESCRIBIR = process.argv.includes("--escribir"), VERIFICAR = process.argv.includes("--verificar");
if (process.platform !== "darwin") { console.log("omitido: requiere macOS con swift"); process.exit(0) }
const base = mkdtempSync(join(tmpdir(), "calsub-")), proy = join(base, "proyecto"), perfil = mkdtempSync(join(tmpdir(), "calsub-chrome-"));
mkdirSync(join(proy, "assets/proxy"), { recursive: true });
for (const n of ["estudio.html", "server.py"]) symlinkSync(join(EST, n), join(proy, n));
symlinkSync(join(EST, "recetas/index.json"), join(proy, "recetas.json"));
try { execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=90x160:r=5:d=2", "-pix_fmt", "yuv420p", join(proy, "assets/proxy/negro.mp4")]) } catch {}
const TXT = ["esto", "puede", "hacer", "video", "sistema", "cada", "tiene", "para", "muy"];
const TITULOS = process.argv.includes("--titulos");
const words = TITULOS ? "esto es un video sobre como crear mejores gancho para tus reels hoy".split(" ").map((t, i) => [+(0.4 + i * 0.32).toFixed(3), +(0.68 + i * 0.32).toFixed(3), t])
  : TXT.map((t, i) => [+(5.5 + i * 0.4).toFixed(3), +(5.85 + i * 0.4).toFixed(3), t]);
writeFileSync(join(proy, "estudio-data-cortado.json"), JSON.stringify({ clips: [{ id: "a", start: 0, dur: 10, src: "assets/proxy/negro.mp4" }], words, total: 10 }));
const puerto = 44000 + Math.floor(Math.random() * 1000);
const srv = spawn("python3", ["server.py", String(puerto)], { cwd: proy, stdio: "ignore" });
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1280,900", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); srv.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); for (const d of [perfil, base]) try { rmSync(d, { recursive: true, force: true }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  if (!dport) throw new Error("no hay navegador (Chrome); define CHROME con su ruta");
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map();
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result.result.value };
  await cdp("Runtime.enable"); await cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  for (let i = 0; i < 100; i++) { try { if ((await fetch(`http://127.0.0.1:${puerto}/estudio.html`)).ok) break } catch {} await espera(100) }
  await cdp("Page.navigate", { url: `http://127.0.0.1:${puerto}/estudio.html?cortado=1` });
  let listo = false; for (let i = 0; i < 100 && !listo; i++) { await espera(200); listo = await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0&&typeof CAT!=='undefined'").catch(() => false) }
  if (!listo) throw new Error("el Estudio no cargó el proyecto sintético");
  await ev("document.fonts.ready.then(()=>1)"); await espera(500); await ev("autosave=()=>{};window.requestAnimationFrame=()=>0;1");
  const estilos = JSON.parse(await ev("JSON.stringify(CAT.piezas.sub.map(p=>p.id).filter(i=>i!=='ninguno'))"));
  // dibuja el estilo en t=6.75, pasado el título del gancho, captura #st y mide con Vision
  const medir1 = async (estilo, extra = "", t = 6.75) => {
    await ev(`(()=>{st=structuredClone(DEF);st.sub=${JSON.stringify(estilo)};${extra};rebuild();CWI=Infinity;pause();G=${t};lastG=${t};lastCap="x";lastTtl=lastCv="";frame(true);return 1})()`); await espera(700);
    const r = JSON.parse(await ev(`JSON.stringify((()=>{const b=$("#st").getBoundingClientRect(),c=$("#cap").getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,ct:(c.top-b.y)/b.height,cb:(c.bottom-b.y)/b.height}})())`));
    const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 4 } });
    const png = join(base, "cap.png"); writeFileSync(png, Buffer.from(shot.result.data, "base64"));
    if (process.env.DEBUG) { console.log("DEBUG", estilo, JSON.stringify(r), (await ev("$('#cap').innerHTML.slice(0,120)+' | '+$('#cap').style.cssText.slice(0,120)")), png) }
    const out = JSON.parse(execFileSync("swift", [join(AQUI, "textos_vision.swift"), png], { encoding: "utf8", maxBuffer: 1 << 26 }))[0].bloques;
    const dentro = out.filter(b => { const cy = b.caja[1] + b.caja[3] / 2; return cy >= r.ct - 0.02 && cy <= r.cb + 0.02 });
    if (!dentro.length) return null;
    const alto = dentro.map(b => b.caja[3]).sort((a, b) => a - b)[Math.floor(dentro.length / 2)], cy = dentro.map(b => b.caja[1] + b.caja[3] / 2).sort((a, b) => a - b)[Math.floor(dentro.length / 2)];
    const x0 = Math.min(...dentro.map(b => b.caja[0])), y0 = Math.min(...dentro.map(b => b.caja[1])), x1 = Math.max(...dentro.map(b => b.caja[0] + b.caja[2])), y1 = Math.max(...dentro.map(b => b.caja[1] + b.caja[3]));
    let ras = {}; try { ras = JSON.parse(execFileSync("python3", [join(AQUI, "rasgos_texto.py"), png, x0, y0, x1 - x0, y1 - y0], { encoding: "utf8" })) } catch {}
    const info = JSON.parse(await ev("JSON.stringify((()=>{const t=$('#cap').innerText.trim();return {palabras:t.split(/\\s+/).length,mayusculas:t===t.toUpperCase()&&/[A-Z]/.test(t),dom:(()=>{const e=$('#cap .g')||$('#cap'),c=getComputedStyle(e).color.match(/\\d+/g);return c&&c.length>=3?'#'+c.slice(0,3).map(v=>(+v).toString(16).padStart(2,'0')).join('').toUpperCase():null})()}})())"));
    return { alto_px: Math.round(alto * 1920), centro: +cy.toFixed(3), bloques: dentro.length, ...info, ...ras };
  };
  // el alto de la caja depende de las letras (con ascendentes o sin ellas): se mide en 6 palabras distintas y se toma la mediana, como en los reels
  const med = a => { const o = [...a].sort((x, y) => x - y); return o[Math.floor(o.length / 2)] };
  const medir = async (estilo, extra = "", _t) => {
    const rs = []; for (const i of [1, 2, 3, 4, 5, 6]) { const m = await medir1(estilo, extra, +(5.5 + 0.4 * i + 0.15).toFixed(2)); if (m) rs.push(m) }
    if (rs.length < 3) return null;
    return { alto_px: med(rs.map(r => r.alto_px)), centro: +med(rs.map(r => r.centro)).toFixed(3), bloques: rs.length, palabras: med(rs.map(r => r.palabras)), mayusculas: rs.filter(r => r.mayusculas).length > rs.length / 2, color_texto: rs.map(r => r.color_texto).find(c => c) ?? rs.map(r => r.dom).find(c => c) ?? null };   // si el lector no ve el color (texto oscuro sobre negro), se lee el color calculado del propio Estudio
  };
  if (TITULOS) {   // calibra los estilos de título: dibuja el gancho en 8 instantes y mide cada línea con el lector de texto
    const ests = JSON.parse(await ev("JSON.stringify(CAT.piezas.title.map(p=>p.id).filter(i=>i!=='ninguno'))")), TS = [0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 3.2, 3.9], resT = {};
    const capturar = async (estilo, t, extra = "") => {
      await ev(`(()=>{st=structuredClone(DEF);st.title=${JSON.stringify(estilo)};st.sub="ninguno";${extra};rebuild();CWI=Infinity;pause();G=${t};lastG=${t};lastCap="x";lastTtl="";lastCv="";frame(true);return 1})()`); await espera(450);
      const r = JSON.parse(await ev(`JSON.stringify((()=>{const b=$("#st").getBoundingClientRect(),c=$("#ttl").getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,ct:(c.top-b.y)/b.height,cb:(c.bottom-b.y)/b.height,hay:$("#ttl").innerHTML.trim()!==""}})())`));
      if (!r.hay) return { bloques: [] };
      const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 4 } }); const png = join(base, "tit.png"); writeFileSync(png, Buffer.from(shot.result.data, "base64"));
      const out = JSON.parse(execFileSync("swift", [join(AQUI, "textos_vision.swift"), png], { encoding: "utf8", maxBuffer: 1 << 26 }))[0].bloques;
      return { bloques: out.filter(b => { const cy = b.caja[1] + b.caja[3] / 2; return cy >= r.ct - 0.03 && cy <= r.cb + 0.03 }) };
    };
    const clasif = serie => { const nb = serie.map(x => x.bloques.length), nc = serie.map(x => x.bloques.reduce((a, b) => a + b.texto.replace(/\\s/g, "").length, 0)); const up = a => a.slice(1).filter((v, i) => v > a[i]).length;
      return up(nb) >= 2 ? "por_lineas" : up(nc) >= 2 ? "progresiva" : "de_golpe" };
    const resumir = serie => { const fin = serie[serie.length - 1].bloques.length ? serie[serie.length - 1] : serie.filter(x => x.bloques.length).pop(); if (!fin) return null;
      const hs = fin.bloques.map(b => b.caja[3]).sort((a, b) => a - b), y0 = Math.min(...fin.bloques.map(b => b.caja[1])), y1 = Math.max(...fin.bloques.map(b => b.caja[1] + b.caja[3]));
      return { alto_linea_px: Math.round(hs[Math.floor(hs.length / 2)] * 1920), lineas: fin.bloques.length, centro: +((y0 + y1) / 2).toFixed(3), entrada: clasif(serie) } };
    const iRT = process.argv.indexOf("--receta");   // modo receta de título: aplica la receta (parametros.title) y mide el gancho dibujado
    if (iRT > 0) {
      const r = JSON.parse(readFileSync(process.argv[iRT + 1], "utf8")), extra = `{const r=${JSON.stringify(r)};aplicarReceta(r);st.sub='ninguno'}`, serie = [];
      for (const t of TS) serie.push(await capturar(r.piezas.title || "kicker-serif", t, extra));
      console.log("RESULTADO " + JSON.stringify(resumir(serie) || {})); await fin(0);
    }
    for (const e of estilos_t()) {
      const serie = []; for (const t of TS) serie.push(await capturar(e, t)); const rs = resumir(serie);
      if (!rs) { console.log(e.padEnd(22), "sin texto reconocido"); continue }
      resT[e] = rs; console.log(e.padEnd(22), JSON.stringify(rs));
    }
    function estilos_t() { return ests }
    if (ESCRIBIR) {
      let T = readFileSync(CATALOGO, "utf8"); const i0 = T.indexOf('\n  "title": ['); const m = /\n  "[a-z]+": \[/g; m.lastIndex = i0 + 12; const i1 = m.exec(T).index;
      let sec = T.slice(i0, i1).replace(/\n    "calibracion": \{[^}]*\},/g, "");
      for (const e of ests) if (resT[e]) { const marca = `\n    "id": "${e}",`; if (sec.split(marca).length !== 2) throw new Error("id no único en title: " + e); sec = sec.replace(marca, `${marca}\n    "calibracion": ${JSON.stringify(resT[e])},`) }
      writeFileSync(CATALOGO, T.slice(0, i0) + sec + T.slice(i1)); JSON.parse(readFileSync(CATALOGO, "utf8")); console.log("calibración de títulos escrita en", CATALOGO);
    }
    await fin(0);
  }
  const iR = process.argv.indexOf("--receta");   // modo receta: aplica una receta v2 (con parametros.sub) y mide lo dibujado; imprime una línea RESULTADO {json}
  if (iR > 0) {
    const r = JSON.parse(readFileSync(process.argv[iR + 1], "utf8")); let m = null;
    m = await medir(r.piezas.sub || "tech-bold", `{const r=${JSON.stringify(r)};aplicarReceta(r)}`);
    console.log("RESULTADO " + JSON.stringify({ ...m })); await fin(0);
  }
  const cal = {}; let malos = 0;
  for (const e of estilos) { cal[e] = await medir(e); console.log(e.padEnd(28), cal[e] ? `alto ${cal[e].alto_px} px · centro ${cal[e].centro} · ${cal[e].palabras} pal · ${cal[e].mayusculas ? "MAYÚS" : "minús"} · texto ${cal[e].color_texto}` : "sin texto reconocido (animación o fuente que Vision no lee)") }
  if (ESCRIBIR) {   // parche de texto: una línea «calibracion» tras el id de cada estilo, sin reformatear el resto del catálogo
    let T = readFileSync(CATALOGO, "utf8"); const i0 = T.indexOf('\n  "sub": ['), i1 = T.indexOf('\n  "base": [', i0);
    if (i0 < 0 || i1 < 0) throw new Error("no encuentro la sección sub del catálogo");
    let sec = T.slice(i0, i1).replace(/\n    "calibracion": \{[^}]*\},/g, "");
    for (const e of estilos) if (cal[e]) { const marca = `\n    "id": "${e}",`; if (sec.split(marca).length !== 2) throw new Error("id no único en la sección sub: " + e); sec = sec.replace(marca, `${marca}\n    "calibracion": ${JSON.stringify({ alto_px: cal[e].alto_px, palabras: cal[e].palabras, mayusculas: cal[e].mayusculas, color_texto: cal[e].color_texto ?? null })},`) }
    writeFileSync(CATALOGO, T.slice(0, i0) + sec + T.slice(i1)); JSON.parse(readFileSync(CATALOGO, "utf8")); console.log("calibración escrita en", CATALOGO);
  }
  await ev(`(()=>{const c=${JSON.stringify(cal)};CAT.piezas.sub.forEach(p=>{if(c[p.id])p.calibracion={alto_px:c[p.id].alto_px}});return 1})()`);   // la página se cargó antes de escribir el catálogo
  if (VERIFICAR) {
    for (const e of ["tech-bold", "una-palabra", "cine"].filter(x => cal[x])) {
      const m = await medir(e, "st.subEsc=1.5;st.subCentro=0.65"), r = m ? m.alto_px / cal[e].alto_px : 0, ok = m && Math.abs(r - 1.5) <= 0.15 && Math.abs(m.centro - 0.65) <= 0.04;
      console.log(`verificar ${e}: escala medida ${r.toFixed(2)} (pedida 1.5), centro ${m?.centro} (pedido 0.65) -> ${ok ? "ok" : "FALLA"}`); if (!ok) malos++;
    }
  }
  if (VERIFICAR && cal["tech-bold"]) {   // una receta completa con parametros.sub: una palabra, 80 px, centro 0.65
    const m = await medir("tech-bold", "{const r=structuredClone(RECETAS[0]);r.piezas.sub='tech-bold';r.parametros={sub:{palabras:1,alto_px:80,centro:0.65}};aplicarReceta(r)}");
    const pal = (await ev("$('#cap').innerText.trim().split(/\\s+/).length")), ok = m && Math.abs(m.alto_px / 80 - 1) <= 0.30 && Math.abs(m.centro - 0.65) <= 0.04 && pal === 1;
    console.log(`verificar receta con parametros.sub: alto ${m?.alto_px} px (pedido 80), centro ${m?.centro} (pedido 0.65), palabras ${pal} (pedida 1) -> ${ok ? "ok" : "FALLA"}`); if (!ok) malos++;
  }
  await fin(malos ? 1 : 0);
} catch (e) { console.error("FALLA", e.message); await fin(1) }
