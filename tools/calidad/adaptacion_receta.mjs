#!/usr/bin/env node
// Prueba de adaptación de las recetas (formato v2): cada receta de tools/estudio/recetas/index.json se aplica en 3 escenarios
// (1 clip de cara de 20 s; 4 clips de 8 s; 1 clip de 10 s marcado «pantalla») y se mide que títulos y subtítulos queden dentro de la zona segura,
// que no se encimen y que un clip de pantalla no reciba efectos de cara. Además comprueba los casos de null, colores por rol y tiempos relativos.
// Uso: node tools/calidad/adaptacion_receta.mjs
// Crea un proyecto sintético en una carpeta temporal FUERA de videos/ (datos inventados y un clip negro); no lee ni escribe videos/, no hornea ni renderiza.
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync, symlinkSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const AQUI = dirname(fileURLToPath(import.meta.url)), EST = join(AQUI, "../estudio");
const espera = ms => new Promise(r => setTimeout(r, ms));
const TOP = 0.09, BOT = 0.74;  // zona segura (reglas-edicion.json, zona-segura)
// ---- proyecto sintético ----
const base = mkdtempSync(join(tmpdir(), "adap-")), proy = join(base, "proyecto"), perfil = mkdtempSync(join(tmpdir(), "adap-chrome-"));
mkdirSync(join(proy, "assets/proxy"), { recursive: true });
for (const [n, d] of [["estudio.html", "estudio.html"], ["server.py", "server.py"]]) symlinkSync(join(EST, d), join(proy, n));
symlinkSync(join(EST, "recetas/index.json"), join(proy, "recetas.json"));
try { execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=90x160:r=5:d=2", "-pix_fmt", "yuv420p", join(proy, "assets/proxy/negro.mp4")]) } catch {}
const PAL = "hola esto es una prueba de como se adapta cada receta a un video con palabras inventadas para medir el espacio de los titulos y los subtitulos".split(" ");
const palabras = (ini, dur, extra = []) => { const L = []; let t = ini + 0.1, i = 0; while (t < ini + dur - 0.3) { L.push([+t.toFixed(3), +(t + 0.28).toFixed(3), (extra[i] || PAL[i % PAL.length])]); t += 0.33; i++ } return L };
const clip = (id, start, dur, extra = {}) => ({ id, start, dur, src: "assets/proxy/negro.mp4", ...extra });
const ESC = {
  "1 clip de cara de 20 s": { clips: [clip("a", 0, 20)], words: palabras(0, 20), total: 20, tipo: {} },
  "4 clips de 8 s": { clips: [clip("a", 0, 8), clip("b", 8, 8), clip("cv", 16, 8, { tipo: "cv" }), clip("d", 24, 8)], total: 32, tipo: {},
    words: [...palabras(0, 8), ...palabras(8, 8), ...palabras(16, 8), ...palabras(24, 8, ["comenta", "cv", "y", "te", "lo", "envio"])] },
  "1 clip de 3 s (más corto que el gancho)": { clips: [clip("a", 0, 3)], words: palabras(0, 3), total: 3, tipo: {} },
  "8 clips de 4 s sin CV": { clips: Array.from({ length: 8 }, (_, i) => clip("c" + i, i * 4, 4)), words: palabras(0, 32), total: 32, tipo: {} },
  "4 clips con textos largos": { clips: [clip("a", 0, 8), clip("b", 8, 8), clip("cv", 16, 8, { tipo: "cv" }), clip("d", 24, 8)], total: 32, tipo: {},
    texts: { hookM: "CÓMO CONSEGUÍ TRES ENTREVISTAS EN UNA SEMANA SIN EXPERIENCIA", hookA: "usando solamente una hoja de vida bien hecha y ordenada", t2k: "CONSEJO NÚMERO UNO PARA EMPEZAR", t2m: "ELIMINA TODO EL FORMATO INNECESARIO", t2a: "usando una plantilla sencilla", t3k: "ASÍ SE VE POR DENTRO", t3m: "UNA HOJA DE VIDA OPTIMIZADA", t3a: "para los sistemas de filtrado", ctaM: "¿QUIERES RECIBIR LA PLANTILLA COMPLETA GRATIS?", ctaA: "PLANTILLA" },
    words: [...palabras(0, 8), ...palabras(8, 8), ...palabras(16, 8), ...palabras(24, 8, ["comenta", "plantilla", "y", "te", "lo", "envio"])] },
  "4 clips con textos de una palabra": { clips: [clip("a", 0, 8), clip("b", 8, 8), clip("cv", 16, 8, { tipo: "cv" }), clip("d", 24, 8)], total: 32, tipo: {},
    texts: { hookM: "HOLA", hookA: "ya", t2k: "UNO", t2m: "X", t2a: "y", t3k: "DOS", t3m: "Z", t3a: "w", ctaM: "SÍ", ctaA: "CV" },
    words: [...palabras(0, 8), ...palabras(8, 8), ...palabras(16, 8), ...palabras(24, 8, ["comenta", "cv", "y", "te", "lo", "envio"])] },
  "1 clip de 10 s de pantalla": { clips: [clip("p", 0, 10)], words: palabras(0, 10), total: 10, tipo: { p: "pantalla" } },
};
// Fallos conocidos sin arreglar («receta / escenario»); vacío desde que cuadro.js ajusta el tamaño de los títulos largos (auditoría §17). Si uno se arregla, la prueba lo avisa.
const CONOCIDOS = new Set([]);
const todoNull = { id: "prueba-todo-null", esquema: 2, origen: "referente", nombre: "todo null", piezas: { sub: null, title: null, trans: null, face: null, cv: null, cta: null, tarj: null, stk: null, sfx: null, base: "pop", color: "natural", pal: "hibrida", logos: "si", recurso: [], subY: 1150, titleY: 300 } };
writeFileSync(join(proy, "estudio-data-cortado.json"), JSON.stringify({ clips: ESC["1 clip de cara de 20 s"].clips, words: ESC["1 clip de cara de 20 s"].words, total: 20 }));
// ---- servidor y navegador ----
const puerto = 43000 + Math.floor(Math.random() * 1000);
const srv = spawn("python3", ["server.py", String(puerto)], { cwd: proy, stdio: "ignore" });
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--window-size=1280,900", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); srv.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); for (const d of [perfil, base]) try { rmSync(d, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
const fallas = [], ok = (cond, msg) => { if (!cond) fallas.push(msg) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  if (!dport) throw new Error("no hay navegador (Chrome); define CHROME con su ruta");
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(), consola = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) }
    else if (d.method === "Runtime.exceptionThrown") consola.push("excepción: " + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 200));
    else if (d.method === "Runtime.consoleAPICalled" && d.params.type === "error") consola.push("console.error: " + d.params.args.map(a => a.value ?? a.description).join(" ").slice(0, 200)) };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async e => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result.result.value };
  await cdp("Runtime.enable"); await cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  for (let i = 0; i < 100; i++) { try { if ((await fetch(`http://127.0.0.1:${puerto}/estudio.html`)).ok) break } catch {} await espera(100) }
  await cdp("Page.navigate", { url: `http://127.0.0.1:${puerto}/estudio.html?cortado=1` });
  let listo = false; for (let i = 0; i < 100 && !listo; i++) { await espera(200); listo = await ev("typeof TOTAL!=='undefined'&&TOTAL>0&&CLIPS&&CLIPS.length>0&&typeof RECETAS!=='undefined'&&RECETAS.length>0").catch(() => false) }
  if (!listo) throw new Error("el Estudio no cargó el proyecto sintético");
  await ev("document.fonts.ready.then(()=>1)"); await espera(500);
  await ev("autosave=()=>{};window.requestAnimationFrame=()=>0;1"); await espera(200);  // sin autoguardado ni bucle de dibujo: cada cuadro se mide a mano
  const res = JSON.parse(await ev(`(async()=>{
    const ESC=${JSON.stringify(ESC)},TODO_NULL=${JSON.stringify(todoNull)},TOP=${TOP},BOT=${BOT},out=[];
    const set=(sc)=>{D={clips:sc.clips,words:sc.words,total:sc.total};CLIPS=D.clips;TOTAL=D.total;st=structuredClone(DEF);st.tipoClip=structuredClone(sc.tipo);if(sc.texts)Object.assign(st.texts,sc.texts)};
    const ancho=e=>{const s=$("#st").getBoundingClientRect();let mn=1e9,mx=-1e9;e.querySelectorAll("*").forEach(x=>{if(!x.textContent.trim()||x.children.length||x.textContent.trim()=="✦")return;/* los destellos ✦ son decoración animada: no cuentan */const b=x.getBoundingClientRect();if(!b.width)return;mn=Math.min(mn,(b.left-s.left)/s.width);mx=Math.max(mx,(b.right-s.left)/s.width)});return mn>mx?null:{izq:mn,der:mx}};
    const rect=e=>{const b=e.getBoundingClientRect(),s=$("#st").getBoundingClientRect();return {top:(b.top-s.top)/s.height,bottom:(b.bottom-s.top)/s.height,h:b.height}};
    const medir=(sc,nombre)=>{const m={nombre,malos:[],pantalla:[]};
      for(const x of TITLES)if(x.b>TOTAL+1e-6||x.a>=x.b)m.malos.push("título "+(x.hook?"del gancho":x.k||"")+" fuera del video o vacío ("+x.a+"–"+x.b+" de "+TOTAL+" s)");
      for(let t=0.5;t<TOTAL-0.1;t+=0.5){G=t;lastG=t;lastCap="x";lastTtl=lastCv="";frame(true);  // lastCap no vacío: si ya no hay subtítulos, frame limpia el contenedor
        const ttl=$("#ttl"),cap=$("#cap"),vT=ttl.innerHTML.trim()!=="",vC=cap.innerHTML.trim()!=="";
        const rt=vT?rect(ttl):null,rc=vC?rect(cap):null;
        if(rt&&(rt.top<TOP-1e-6||rt.bottom>BOT+1e-6))m.malos.push("t="+t+" título fuera de la zona segura ("+rt.top.toFixed(2)+"–"+rt.bottom.toFixed(2)+")");
        const enCV=CVW.some(w=>t>=w.a&&t<w.b);  // sobre el CV el Estudio baja los subtítulos a propósito (Y+140, cuadro.js/subtitulos.js): ahí no se mide el borde inferior
        if(rc&&(rc.top<TOP-1e-6||(!enCV&&rc.bottom>BOT+1e-6)))m.malos.push("t="+t+" subtítulos fuera de la zona segura ("+rc.top.toFixed(2)+"–"+rc.bottom.toFixed(2)+")");
        if(vT){const a=ancho(ttl);if(a&&(a.izq<-0.005||a.der>1.005))m.malos.push("t="+t+" título se sale del ancho ("+a.izq.toFixed(2)+"–"+a.der.toFixed(2)+")")}
        if(vC){const a=ancho(cap);if(a&&(a.izq<-0.005||a.der>1.005))m.malos.push("t="+t+" subtítulos se salen del ancho ("+a.izq.toFixed(2)+"–"+a.der.toFixed(2)+")")}
        if(rt&&rc&&rt.top<rc.bottom&&rc.top<rt.bottom)m.malos.push("t="+t+" título y subtítulos se cruzan");
        if(sc.tipo[CLIPS[clipAt(t)].id]=="pantalla"){const tr=getComputedStyle($("#inner")).transform,op=getComputedStyle($("#vig")).opacity;if(!(tr=="none"||tr==""))m.pantalla.push("t="+t+" #inner tiene transform "+tr);if(+op!==0)m.pantalla.push("t="+t+" #vig tiene opacidad "+op)}}
      return m};
    for(const r of RECETAS)for(const [n,sc] of Object.entries(ESC)){set(sc);aplicarReceta(r);pause();out.push({receta:r.id,...medir(sc,n)})}
    // receta sintética con todo en null
    set(ESC["4 clips de 8 s"]);aplicarReceta(TODO_NULL);pause();
    let vacio=true,det=[];for(let t=0.5;t<TOTAL-0.1;t+=0.5){G=t;lastG=t;lastCap="x";lastTtl=lastCv="";frame(true);if($("#cap").innerHTML.trim()!==""){vacio=false;det.push("subtítulos en t="+t)}if($("#ttl").innerHTML.trim()!==""){vacio=false;det.push("título en t="+t)}if($("#stk").innerHTML.trim()!==""){vacio=false;det.push("stickers en t="+t)}}
    const nulo={vacio,det:det.slice(0,3),face:JSON.stringify(st.face),cv:st.cv,cta:st.cta,sub:st.sub,title:st.title,stk:st.stk,cvw:CVW.length,titles:TITLES.length};
    // criterios sueltos: apagar con null, aplicar todo reemplaza el estilo, colores por rol y tiempos
    const ext={};
    set(ESC["4 clips de 8 s"]);st.tlf={escini:9};st.subY=500;st.pal="marca";aplicarReceta(RECETAS[0]);pause();ext.reemplaza={tlf:JSON.stringify(st.tlf),subY:st.subY,pal:st.pal,subYReceta:RECETAS[0].piezas.subY,palReceta:RECETAS[0].piezas.pal};
    set(ESC["4 clips de 8 s"]);const R0=structuredClone(RECETAS[0]);R0.piezas.cv=null;R0.piezas.stk=null;R0.piezas.face=null;aplicarReceta(R0);pause();G=20;lastG=20;frame(true);ext.nulos={cv:st.cv,cvw:CVW.length,stk:st.stk,face:JSON.stringify(st.face)};
    set(ESC["4 clips de 8 s"]);const RC=structuredClone(RECETAS[0]);RC.colores={color:"acento"};RC.piezas.pal="hibrida";aplicarReceta(RC);pause();const kw=getComputedStyle($("#st")).getPropertyValue("--kw").trim();ext.rol={color:TL().color,kw,sinRol:(()=>{const q=structuredClone(RECETAS[0]);aplicarReceta(q);pause();return TL().color})()};
    set(ESC["4 clips de 8 s"]);const RT=structuredClone(RECETAS[0]);RT.tiempos={escini:{ancla:"gancho_fin",desfase_s:0}};aplicarReceta(RT);pause();ext.escini={con:TL().escini,gancho:TITLES[0].b};{const q=structuredClone(RECETAS[0]);aplicarReceta(q);pause();ext.escini.sin=TL().escini}
    set({clips:["a","b","c","d","e"].map((x,i)=>({id:x,start:i*4,dur:4,src:"assets/proxy/negro.mp4"})),words:palabras0(),total:20,tipo:{}});const RM=structuredClone(RECETAS[0]);RM.tiempos={momentos:{cada_n_planos:2}};aplicarReceta(RM);pause();ext.momentos={mom:JSON.stringify(ccMom()),esperado:JSON.stringify([CLIPS[2].start,CLIPS[4].start])};
    {const q=structuredClone(RECETAS[0]);q.id="sin-reglas";q.piezas.cv=null;q.piezas.face=[];delete q.reglas;delete q.no_medido;delete q.ficha;delete q.link;const antes=RECETAS;RECETAS=[...antes,q];tab="recetas";renderPanel();const h=$("#panel").innerHTML;RECETAS=antes;
     ext.panel={soloCV:h.includes('data-rec="sin-reglas" data-solo="cv"'),soloFace:h.includes('data-rec="sin-reglas" data-solo="face"'),soloSub:h.includes('data-rec="sin-reglas" data-solo="sub"'),selector:(()=>{tab="efectos";renderPanel();return !!$("#panel select[data-tipoclip]")})()}}
    function palabras0(){const L=[];for(let t=0.1;t<19.7;t+=0.33)L.push([t,t+0.28,"hola"]);return L}
    return JSON.stringify({out,nulo,ext})})()`));
  for (const r of res.out) {
    if (r.malos.length && CONOCIDOS.has(`${r.receta} / ${r.nombre}`)) { console.log(`CONOCIDO ${r.receta} / ${r.nombre}: ${r.malos[0]}`); continue }   // hallazgos sin arreglar (auditoría §16): se avisan, no rompen la suite
    ok(!r.malos.length, `${r.receta} / ${r.nombre}: ${r.malos.slice(0, 3).join("; ")}`);
    ok(!r.pantalla.length, `${r.receta} / ${r.nombre}: ${r.pantalla.slice(0, 3).join("; ")}`);
    console.log(`${r.malos.length || r.pantalla.length ? "FALLA" : "ok   "} ${r.receta} / ${r.nombre}`);
    if (!r.malos.length && CONOCIDOS.has(`${r.receta} / ${r.nombre}`)) ok(false, `${r.receta} / ${r.nombre} ya pasa: quítalo de CONOCIDOS`);
  }
  const n = res.nulo;
  ok(n.vacio, "receta todo null: " + n.det.join(", ")); ok(n.face === "[]" && n.cv === "ninguno" && n.cta === "ninguno" && n.sub === "ninguno" && n.title === "ninguno" && n.stk === "ninguno" && n.cvw === 0, "receta todo null: " + JSON.stringify(n));
  console.log(`${n.vacio ? "ok   " : "FALLA"} receta con todo en null: sin subtítulos, títulos, CV, CTA ni stickers`);
  const e = res.ext;
  ok(e.reemplaza.tlf === "{}" && e.reemplaza.subY === e.reemplaza.subYReceta && e.reemplaza.pal === e.reemplaza.palReceta, "aplicar todo no reemplazó tlf, subY y pal: " + JSON.stringify(e.reemplaza));
  ok(e.nulos.cv === "ninguno" && e.nulos.cvw === 0 && e.nulos.stk === "ninguno" && e.nulos.face === "[]", "null en cv, stk y face: " + JSON.stringify(e.nulos));
  ok(e.rol.color === e.rol.kw && e.rol.sinRol.toLowerCase() === "#e11d2e", "color por rol: " + JSON.stringify(e.rol));
  ok(e.escini.con === e.escini.gancho && e.escini.gancho === 4.6 && e.escini.sin === 3.4, "tiempos.escini: " + JSON.stringify(e.escini));
  ok(e.momentos.mom === e.momentos.esperado, "tiempos.momentos: " + JSON.stringify(e.momentos));
  console.log(fallas.length ? "" : "ok    criterios de aplicar todo, null, colores por rol y tiempos");
  ok(!e.panel.soloCV && !e.panel.soloFace && e.panel.soloSub && e.panel.selector, "panel de recetas: " + JSON.stringify(e.panel));
  ok(!consola.length, "errores de consola: " + consola.slice(0, 3).join(" | "));
  if (fallas.length) { console.error("\nadaptación de recetas: " + fallas.length + " falla(s)\n  - " + fallas.join("\n  - ")); await fin(1) }
  console.log("adaptación de recetas: todo en orden"); await fin(0);
} catch (e) { console.error("adaptacion_receta:", e.message); await fin(1) }
