#!/usr/bin/env node
// Graba un reel de referencia con su audio, en Chrome sin ventana y SIN iniciar sesión.
// Uso: node tools/grabar_referencia.mjs <url> <nombre>      → referencias/<nombre>.mp4 (local, fuera de git)
// Cómo: abre la página, toma el <video>, lo reproduce desde 0 con volumen bajo y lo graba con captureStream + MediaRecorder
// (el audio queda real; el volumen del elemento solo afecta lo que suena en el equipo, no lo grabado). Dura lo mismo que el video.
// No pasa contraseñas ni hace clic en nada de la página, salvo cerrar avisos que tapan el video. Solo para referencias propias de estudio.
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const RAIZ = join(dirname(fileURLToPath(import.meta.url)), "..");
const [url, nombre] = process.argv.slice(2);
if (!url || !nombre) { console.error("Uso: node tools/grabar_referencia.mjs <url> <nombre>"); process.exit(1) }
const espera = ms => new Promise(r => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "ref-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "--no-first-run", "--mute-audio", "--autoplay-policy=no-user-gesture-required", "--window-size=1000,1100", "about:blank"], { stdio: "ignore" });
const fin = async c => { chrome.kill(); await Promise.race([new Promise(r => chrome.once("exit", r)), espera(4000)]); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }) } catch {} process.exit(c) };
try {
  let dport; for (let i = 0; i < 100 && !dport; i++) { const f = join(perfil, "DevToolsActivePort"); if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0]; else await espera(100) }
  const page = (await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json()).find(p => p.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id) } };
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
  const ev = async (e, aw = true) => { const r = await cdp("Runtime.evaluate", { expression: e, awaitPromise: aw, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value };
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1000, height: 1100, deviceScaleFactor: 1, mobile: false });
  await cdp("Page.navigate", { url });
  let dur = 0; for (let i = 0; i < 120 && !dur; i++) { await espera(500); dur = await ev("(()=>{const v=document.querySelector('video');return v&&v.readyState>=1&&isFinite(v.duration)?v.duration:0})()").catch(() => 0) }
  if (!dur) { console.error("No encontré un <video> con duración (¿pide iniciar sesión?). Título de la página: " + await ev("document.title")); await fin(2) }
  console.log("video encontrado, dura " + dur.toFixed(1) + " s; grabando en tiempo real…");
  await ev(`window.__chunks=[];window.__fin=false;(()=>{const v=document.querySelector('video');v.pause();v.currentTime=0;v.muted=false;v.volume=0.02;v.loop=false;
    const s=v.captureStream?v.captureStream():v.mozCaptureStream();const mr=new MediaRecorder(s,{mimeType:'video/webm;codecs=vp9,opus',videoBitsPerSecond:8e6});
    mr.ondataavailable=e=>{if(e.data.size)window.__chunks.push(e.data)};mr.onstop=()=>{window.__fin=true};window.__mr=mr;mr.start(1000);
    v.addEventListener('ended',()=>mr.stop(),{once:true});v.play()})();1`, false);
  const t0 = Date.now(); while (!(await ev("window.__fin"))) { await espera(1000); if (Date.now() - t0 > (dur + 25) * 1000) { await ev("window.__mr.stop()", false); await espera(1500); break } }
  const n = await ev(`(async()=>{window.__blob=new Blob(window.__chunks,{type:'video/webm'});return window.__blob.size})()`);
  console.log("grabado: " + (n / 1e6).toFixed(1) + " MB (webm)");
  const tmp = join(perfil, "salida.webm"); const trozos = []; const T = 2_000_000;
  for (let o = 0; o < n; o += T) { const b64 = await ev(`(async()=>{const b=await window.__blob.slice(${o},${o + T}).arrayBuffer();let s='';const u=new Uint8Array(b);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)})()`); trozos.push(Buffer.from(b64, "base64")) }
  writeFileSync(tmp, Buffer.concat(trozos));
  mkdirSync(join(RAIZ, "referencias"), { recursive: true });
  const out = join(RAIZ, "referencias", nombre + ".mp4");
  execFileSync("ffmpeg", ["-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-crf", "16", "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]);
  console.log("listo: " + out);
  await fin(0);
} catch (e) { console.error("grabar_referencia:", e.message); await fin(1) }
