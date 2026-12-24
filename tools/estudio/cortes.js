// Estudio: pestaña Cortes, botón de render y barra de estado del video.
// Se carga después del script principal de estudio.html y usa sus variables (D, CLIPS, TOTAL, G, v, curClip, playing...).
// Los cortes se editan sobre los clips SIN cortar (estudio.html sin ?cortado): los tiempos de cortes.json son relativos a cada clip original.
const CORTADO = new URLSearchParams(location.search).has("cortado");
let CUT = {}, NEGRO = {}, CUT_OK = "", ANCLA = null, EST = null, RPOLL = null;
const MULETILLAS = ["pues", "eh", "em", "este", "osea", "digamos", "simplemente", "realmente", "normalmente", "entonces", "bueno"];
const normW = t => t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]/g, "");
const seg = t => t.toFixed(1).replace(".", ",") + " s";

fetch("cortes.json").then(r => r.ok ? r.json() : { clips: {} }).catch(() => ({ clips: {} })).then(E => {
  for (const [id, c] of Object.entries(E.clips || {})) { CUT[id] = (c.quitar || []).map(x => [...x]); if (c.solo_negro) NEGRO[id] = c.solo_negro; }
  CUT_OK = JSON.stringify(CUT); if (typeof tab != "undefined" && tab == "cortes") renderPanel();
});

function unir(rs) { rs = rs.filter(r => r[1] - r[0] > 0.02).sort((a, b) => a[0] - b[0]); const o = []; for (const r of rs) { const u = o[o.length - 1]; if (u && r[0] <= u[1] + 0.01) u[1] = Math.max(u[1], r[1]); else o.push([+r[0].toFixed(3), +r[1].toFixed(3)]) } return o }
function enCorte(id, a, b) { return (CUT[id] || []).some(r => a >= r[0] - 0.01 && b <= r[1] + 0.01) }
function alternar(id, a, b) { const rs = CUT[id] || []; const i = rs.findIndex(r => a >= r[0] - 0.01 && b <= r[1] + 0.01); if (i >= 0) rs.splice(i, 1); else rs.push([a, b]); CUT[id] = unir(rs); cortesCambio() }
function cortesCambio() { renderPanel(); typeof drawTL == "function" && drawTL() }
function durTras(c) { return NEGRO[c.id] || c.dur - (CUT[c.id] || []).reduce((s, r) => s + Math.min(r[1], c.dur) - Math.max(0, r[0]), 0) }

// palabras y pausas de un clip, con tiempos relativos al clip
function piezas(c) {
  const ws = D.words.filter(w => w[0] >= c.start && w[0] < c.start + c.dur).map(w => ({ a: w[0] - c.start, b: Math.min(w[1], c.start + c.dur) - c.start, t: w[2] }));
  const out = [], P = (a, b, borde) => { if (b - a > 0.5) out.push({ pausa: 1, a: +(a + (borde == "ini" ? 0 : 0.12)).toFixed(3), b: +(b - (borde == "fin" ? 0 : 0.12)).toFixed(3), d: b - a }) };
  if (ws.length) P(0, ws[0].a, "ini");
  ws.forEach((w, i) => { out.push(w); if (i < ws.length - 1) P(w.b, ws[i + 1].a); else P(w.b, c.dur, "fin") });
  return out;
}

function cortesHTML() {
  if (CORTADO) return `<h3>Cortes</h3><div class="av">Estás viendo el video ya cortado. Los cortes se editan sobre las tomas completas.</div><a class="btn p" href="estudio.html" style="text-decoration:none">Abrir sin cortar para editar cortes</a>`;
  const sucio = JSON.stringify(CUT) != CUT_OK;
  const total0 = CLIPS.reduce((s, c) => s + c.dur, 0), total1 = CLIPS.reduce((s, c) => s + durTras(c), 0);
  let h = `<h3>Cortes</h3><div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0"><b>${seg(total0)} → ${seg(total1)}</b><span style="color:var(--ui-text-3)">(${seg(total0 - total1)} menos)</span>
   <button class="btn" id="cPausas">Quitar pausas largas</button><button class="btn p" id="cGuardar" ${sucio ? "" : "disabled"}>${sucio ? "Guardar cortes" : "✓ Cortes guardados"}</button></div>
   <p style="color:var(--ui-text-3);margin:4px 0">Clic en una palabra: el video salta ahí. Clic en una palabra y luego <b>Shift + clic</b> en otra: quita ese tramo (o lo devuelve si ya estaba quitado). Clic en ⏸ quita o devuelve una pausa. Las palabras en amarillo son posibles muletillas: escúchalas antes de quitarlas. Al reproducir, los tramos quitados se saltan.</p>`;
  for (const c of CLIPS) {
    h += `<h3>${c.id} · ${seg(c.dur)} → ${seg(durTras(c))}</h3>`;
    if (NEGRO[c.id]) { h += `<div class="av">Este clip se reemplaza por ${seg(NEGRO[c.id])} de negro (cierre).</div>`; continue }
    h += `<div style="line-height:2;font-size:14px">` + piezas(c).map(p => {
      const q = enCorte(c.id, p.a, p.b);
      if (p.pausa) return `<span data-cp="${c.id}|${p.a}|${p.b}" title="Pausa de ${seg(p.d)}" style="cursor:pointer;padding:1px 6px;margin:0 2px;border-radius:5px;font-size:11px;${q ? "background:var(--ui-danger-bg);color:var(--ui-danger);text-decoration:line-through" : p.d > 0.8 ? "background:var(--ui-warn-bg);color:var(--ui-warn)" : "background:var(--ui-surface);color:var(--ui-text-3)"}">⏸ ${seg(p.d)}</span>`;
      const mul = MULETILLAS.includes(normW(p.t)), an = ANCLA && ANCLA.id == c.id && ANCLA.a == p.a;
      return `<span data-cw="${c.id}|${p.a}|${p.b}" style="cursor:pointer;padding:1px 2px;border-radius:4px;${q ? "color:var(--ui-danger);text-decoration:line-through;opacity:.7" : mul ? "color:var(--y)" : ""}${an ? ";outline:1px solid var(--r)" : ""}">${p.t}</span>`
    }).join(" ") + `</div>`;
    const rs = CUT[c.id] || [];
    if (rs.length) h += `<div style="display:flex;gap:6px;flex-wrap:wrap;margin:6px 0">` + rs.map((r, i) => `<span class="btn" style="cursor:default">${seg(r[0])}–${seg(r[1])} <a data-cv="${c.id}|${i}" title="Escuchar" style="cursor:pointer">▶</a> <a data-cx="${c.id}|${i}" title="Devolver" style="cursor:pointer;color:var(--ui-danger)">✕</a></span>`).join("") + `</div>`;
  }
  return h;
}

// Guarda los cortes en cortes.json (lo usan el botón de la pestaña Cortes y el de la barra). Devuelve true si se guardó.
async function guardarCortes() {
  const body = {}; for (const c of CLIPS) if (!NEGRO[c.id]) body[c.id] = CUT[c.id] || [];
  const r = await fetch("/api/cortes", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).catch(() => null);
  if (!r || !r.ok) return false;
  CUT_OK = JSON.stringify(CUT); renderPanel(); cargarEstado(); return true;
}

function bindCortes(P) {
  P.querySelectorAll("[data-cw]").forEach(e => e.onclick = ev => {
    const [id, a, b] = e.dataset.cw.split("|"), c = CLIPS.find(x => x.id == id);
    if (ev.shiftKey && ANCLA && ANCLA.id == id) { alternar(id, Math.min(ANCLA.a, +a), Math.max(ANCLA.b, +b)); ANCLA = null; return }
    ANCLA = { id, a: +a, b: +b }; seek(c.start + +a); renderPanel();
  });
  P.querySelectorAll("[data-cp]").forEach(e => e.onclick = () => { const [id, a, b] = e.dataset.cp.split("|"); alternar(id, +a, +b) });
  P.querySelectorAll("[data-cx]").forEach(e => e.onclick = () => { const [id, i] = e.dataset.cx.split("|"); CUT[id].splice(+i, 1); cortesCambio() });
  P.querySelectorAll("[data-cv]").forEach(e => e.onclick = () => { const [id, i] = e.dataset.cv.split("|"), c = CLIPS.find(x => x.id == id); seek(Math.max(c.start, c.start + CUT[id][+i][0] - 1.5)); play() });
  const pz = P.querySelector("#cPausas"); if (pz) pz.onclick = () => { for (const c of CLIPS) if (!NEGRO[c.id]) for (const p of piezas(c)) if (p.pausa && p.d > 0.8 && !enCorte(c.id, p.a, p.b)) CUT[c.id] = unir([...(CUT[c.id] || []), [p.a, p.b]]); cortesCambio() };
  const gd = P.querySelector("#cGuardar"); if (gd) gd.onclick = async () => { if (!await guardarCortes()) gd.textContent = "No se pudo guardar" };
}

// vista previa: salta los tramos quitados mientras se reproduce (solo sin ?cortado)
function cortesTick() {
  if (CORTADO || !playing || curClip < 0 || !CLIPS) return;
  const c = CLIPS[curClip], t = v.currentTime;
  for (const r of CUT[c.id] || []) if (t >= r[0] && t < r[1] - 0.03) { v.currentTime = Math.min(r[1], c.dur - 0.01); break }
}

// tramos quitados en la línea de tiempo: franja completa solo en Cortes; en el resto, una marca bajo la regla
function marcarCortes(c2, X, alto) {
  const entera = tab == "cortes", e = c2.canvas.height == alto ? 2 : 1;   // cortes.js pinta en píxeles; marco.js, a media escala
  c2.fillStyle = entera ? "rgba(225,29,46,.45)" : "#e11d2e";
  for (const c of CLIPS) for (const r of CUT[c.id] || []) c2.fillRect(X(c.start + r[0]), 14 * e, Math.max(2, X(r[1] - r[0])), entera ? alto - 14 * e : 3 * e);
}
if (typeof drawTL == "function") { const _dt = drawTL; drawTL = function () { _dt(); if (CORTADO || !CLIPS) return; const W = cv.width, H = cv.height, X = t => t / TOTAL * W; marcarCortes(cx, X, H); tlImg = cx.getImageData(0, 0, W, H) } }

// ---------- render desde el Estudio ----------
function renderHTML() {
  return `<h3>Sacar el video</h3><div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn p" id="rGo">Guardar y renderizar</button><button class="btn" id="rRev">Solo revisar (sin render, ~20 s)</button></div>
  <p style="color:var(--ui-text-3)">Corre <code>tools/video.sh</code>: aplica los cortes guardados, hornea tu selección, valida y renderiza (unos 3 minutos). Puedes seguir usando el Estudio mientras tanto.</p><div id="rOut"></div>`;
}
function bindRender(P) {
  const go = async sin => { await save(); const r = await fetch("/api/render", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ sinRender: sin }) }).then(r => r.json()).catch(() => ({ ok: false, error: "Abre el Estudio desde su servidor (python3 server.py)." })); if (!r.ok) { $("#rOut").innerHTML = `<div class="av">${r.error}</div>`; return } vigilarRender() };
  const a = P.querySelector("#rGo"), b = P.querySelector("#rRev"); if (a) a.onclick = () => go(false); if (b) b.onclick = () => go(true);
  vigilarRender(true);
}
// las etapas salen de las líneas «== n/5» de tools/video.sh
const ETAPAS = ["Cortes", "Sincronizar", "Hornear", "Validar", "Render"];
function etapasHTML(s) {
  const n = parseInt(s.paso) || 0, bien = !s.corriendo && s.codigo === 0;
  return n ? `<ol class="etapas">${ETAPAS.map((t, i) => `<li class="${bien || i + 1 < n ? "hecha" : i + 1 == n ? (s.corriendo ? "actual" : "fallo") : ""}">${t}</li>`).join("")}</ol>` : "";
}
async function vigilarRender(unaVez) {
  clearTimeout(RPOLL); const s = await fetch("/api/render").then(r => r.json()).catch(() => null); const o = $("#rOut"); if (!s) return;
  if (o && (s.corriendo || s.cola.length)) {
    const fin = !s.corriendo, bien = fin && s.codigo === 0;
    const abierto = o.querySelector("details")?.open; o.innerHTML = etapasHTML(s) + `<div class="av ${bien ? "okk" : ""}" style="${fin && !bien && s.codigo != null ? "background:var(--ui-danger-bg);border-color:var(--ui-danger-ring);color:var(--ui-danger)" : ""}">${s.corriendo ? "⏳ Trabajando: " + (s.paso || "arrancando") : bien ? "✓ Terminado" : s.codigo != null ? "✕ Se detuvo: revisa el detalle" : "Último proceso"}${s.mp4 ? ` · <a href="${s.mp4}" target="_blank" style="color:inherit">abrir ${s.mp4.split("/").pop()}</a>` : ""}</div>
     <details ${abierto || (fin && !bien) ? "open" : ""}><summary style="cursor:pointer;color:var(--ui-text-3)">Detalle</summary><pre style="white-space:pre-wrap;background:var(--ui-input);border:1px solid var(--ui-ring-2);border-radius:8px;padding:8px;font-size:11px;color:var(--ui-text-2)">${s.cola.join("\n").replace(/</g, "&lt;")}</pre></details>`;
  }
  if (s.corriendo) RPOLL = setTimeout(() => vigilarRender(), 1500); else if (!unaVez) cargarEstado();
}

// ---------- barra de estado ----------
async function cargarEstado() {
  if (!$("#estado")) $("#nav").insertAdjacentHTML("beforebegin", `<div id="estado" style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 2px;font-size:12px"></div>`);
  EST = await fetch("/api/estado").then(r => r.json()).catch(() => null); if (!EST) return;
  const chip = (txt, ok, tip) => `<span title="${tip}" style="padding:3px 8px;border-radius:999px;border:1px solid ${ok ? "var(--ui-lima-ring)" : "var(--ui-warn-ring)"};background:${ok ? "var(--ui-lima-bg)" : "var(--ui-warn-bg)"};color:${ok ? "var(--ui-lima)" : "var(--ui-warn)"}">${ok ? "✓" : "•"} ${txt}</span>`;
  $("#estado").innerHTML = [
    chip("Cortes", EST.cortes != "pendiente", EST.cortes == "pendiente" ? "Hay cortes guardados que aún no se aplican: se aplican al renderizar." : "Los cortes guardados ya están aplicados."),
    chip("Estilo", !!EST.estilo, EST.estilo ? "Guardado " + new Date(EST.estilo).toLocaleString() : "Aún no guardas tu selección."),
    chip("Horneado", EST.horneado == "ok", EST.horneado == "ok" ? "El horneado corresponde a lo último guardado." : "Lo guardado cambió desde el último horneado."),
    chip(EST.renderizando ? "Renderizando…" : "Render", EST.render == "ok" && !EST.renderizando, EST.ultimo ? "Último: " + EST.ultimo : "Aún no hay render."),
  ].join("");
}
cargarEstado();
// Subir archivos (arrastrar/pegar): se carga desde aquí para no tocar estudio.html, que entra en la huella del horneado.
for (const f of ["subir", "linea", "marco"]) { const s = document.createElement("script"); s.async = false; s.src = "/_estudio/" + f + ".js"; document.body.appendChild(s); }
