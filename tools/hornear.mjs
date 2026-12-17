#!/usr/bin/env node
// Hornea el Estudio de un video sin abrir ventana: arranca Chrome sin interfaz, abre
// estudio.html?cortado=1 servido por server.py y ejecuta tools/estudio/hornear.js.
// Al final guarda en render/bake.json la "huella" de lo que se horneó, para que
// tools/validar.py sepa si el horneado quedó viejo.
// Uso: node tools/hornear.mjs <slug> <puerto>   (el servidor ya debe estar corriendo)
// Sin dependencias: habla con Chrome por el protocolo DevTools usando WebSocket de Node.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, readdirSync } from "node:fs";
import { tmpdir, homedir } from "node:os";
import { join } from "node:path";
import { huella } from "./huella.mjs";

const [slug, port] = process.argv.slice(2);
if (!slug || !port) { console.error("Uso: node tools/hornear.mjs <slug> <puerto>"); process.exit(2); }
const ROOT = new URL("..", import.meta.url).pathname;

function buscarChrome() {
  if (process.env.CHROME && existsSync(process.env.CHROME)) return process.env.CHROME;
  const mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
  if (existsSync(mac)) return mac;
  const cache = join(homedir(), ".cache/puppeteer/chrome-headless-shell");
  if (existsSync(cache)) for (const v of readdirSync(cache)) {
    for (const p of [join(cache, v, "chrome-headless-shell-mac-arm64/chrome-headless-shell"), join(cache, v, "chrome-headless-shell-mac-x64/chrome-headless-shell")])
      if (existsSync(p)) return p;
  }
  throw new Error("No encontré Chrome. Define la variable CHROME con la ruta del ejecutable.");
}

const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const perfil = mkdtempSync(join(tmpdir(), "hornear-"));
const chrome = spawn(buscarChrome(), ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${perfil}`,
  "--no-first-run", "--no-default-browser-check", "--mute-audio", "--autoplay-policy=no-user-gesture-required", "about:blank"], { stdio: "ignore" });

let ws;
const fin = async (code) => {
  try { ws?.close(); } catch {}
  const cerrado = new Promise((r) => chrome.once("exit", r));
  chrome.kill();
  await Promise.race([cerrado, espera(5000)]);
  try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {}  // perfil temporal: si queda, el sistema lo limpia
  process.exit(code);
};
const limite = setTimeout(() => { console.error("Horneado: se pasó de 10 minutos."); fin(1); }, 600000);

try {
  let dport;
  for (let i = 0; i < 100 && !dport; i++) {
    const f = join(perfil, "DevToolsActivePort");
    if (existsSync(f)) dport = readFileSync(f, "utf8").split("\n")[0];
    else await espera(100);
  }
  if (!dport) throw new Error("Chrome no abrió el puerto de depuración.");
  const pages = await (await fetch(`http://127.0.0.1:${dport}/json/list`)).json();
  const page = pages.find((p) => p.type === "page");
  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0; const pend = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
  const cdp = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const evalJS = async (expression) => {
    const r = await cdp("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error("Error en el Estudio: " + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text));
    return r.result?.result?.value;
  };

  await cdp("Page.enable");
  let listo = false;
  for (let intento = 0; intento < 3 && !listo; intento++) {  // si la página carga a medias se vuelve a abrir (hasta 3 veces)
    await cdp("Page.navigate", { url: `http://127.0.0.1:${port}/estudio.html?cortado=1` });
    for (let i = 0; i < 100 && !listo; i++) {
      await espera(200);
      listo = await evalJS("typeof TOTAL!=='undefined'&&TOTAL>0&&typeof CLIPS!=='undefined'&&CLIPS.length>0&&typeof frame==='function'").catch(() => false);
    }
  }
  if (!listo) throw new Error("El Estudio no terminó de cargar los datos del video (3 intentos de 20 s).");
  await evalJS("document.fonts.ready.then(()=>true)");
  await espera(500);

  const r = await evalJS(readFileSync(join(ROOT, "tools/estudio/hornear.js"), "utf8"));
  if (!r || r.status !== 200) throw new Error(`El servidor no aceptó el horneado (estado ${r?.status}).`);

  const bakeF = join(ROOT, "videos", slug, "render/bake.json");
  const bake = JSON.parse(readFileSync(bakeF, "utf8"));
  bake.huella = huella(ROOT, slug);
  writeFileSync(bakeF, JSON.stringify(bake));
  console.log(`Horneado listo: ${r.n} cambios de estado, ${bake.total.toFixed(2)} s.`);
  clearTimeout(limite); await fin(0);
} catch (e) {
  console.error("Horneado falló:", e.message); clearTimeout(limite); await fin(1);
}
