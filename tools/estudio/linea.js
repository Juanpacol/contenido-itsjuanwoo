// Estudio: barra de edición (línea de tiempo) más precisa. Se carga desde cortes.js y no entra en la huella del horneado.
//  · Arrastrar para recorrer (antes solo había clic) · el cursor se pega al inicio de la palabra más cercana (Alt = sin imán)
//  · Etiqueta con el tiempo, el clip y la palabra bajo el cursor · Zoom (botones o Ctrl+rueda) con recorrido horizontal y seguimiento al reproducir
//  · Un fotograma atrás/adelante: botones y teclas «,» y «.» (se asume 30 fps)
//  · Cortes sobre la barra: Shift + arrastrar marca un tramo (ajustado a bordes de palabra) y lo quita o lo devuelve; deshacer/rehacer y guardar en la propia barra
(function () {
  const FPS = 30, ZMAX = 16, SNAP_PX = 8;
  const tlw = $("#tlw"); if (!tlw || !cv) return;
  let Z = 1;
  const fmt1 = t => Math.floor(t / 60) + ":" + (t % 60).toFixed(1).padStart(4, "0");
  const css = document.createElement("style"); css.textContent = "#tls{position:relative;overflow-x:auto;overflow-y:hidden;border-radius:8px;scrollbar-width:thin;scrollbar-color:var(--ui-ring-2) var(--ui-input)}#tls::-webkit-scrollbar{height:8px}#tls::-webkit-scrollbar-track{background:var(--ui-input)}#tls::-webkit-scrollbar-thumb{background:var(--ui-ring-2);border-radius:4px}#tl{touch-action:none;cursor:crosshair}#tlz{display:flex;gap:6px;align-items:center;margin:0 0 6px;font-size:11px;color:var(--ui-text-3)}#tlz .btn{padding:2px 9px}#tlsel{position:absolute;top:0;bottom:0;background:var(--ui-warn-bg);border:1px solid var(--ui-warn);pointer-events:none;display:none}#tltip{position:fixed;z-index:9999;background:var(--ui-glass);color:var(--ui-text);font:11px system-ui;padding:3px 8px;border-radius:6px;pointer-events:none;display:none;white-space:nowrap}"; document.head.appendChild(css);
  const sc = document.createElement("div"); sc.id = "tls"; cv.parentNode.insertBefore(sc, cv); sc.appendChild(cv);
  const zb = document.createElement("div"); zb.id = "tlz"; zb.innerHTML = '<button class="btn" id="zMenos" title="Alejar">－</button><button class="btn" id="zMas" title="Acercar">＋</button><button class="btn" id="zTodo" title="Ver todo el video">Ver todo</button><span id="zInfo"></span><button class="btn" id="cDes" title="Deshacer corte" disabled>↶ Cortes</button><button class="btn" id="cRe" title="Rehacer corte" disabled>↷ Cortes</button><button class="btn p" id="cGua" style="display:none">Guardar cortes</button><span class="atajos" style="margin-left:auto;text-align:right">Arrastra: recorrer · <b>Shift + arrastra: cortar</b> · Alt: sin imán · Ctrl+rueda: zoom · «,» «.»: fotograma</span>';
  tlw.insertBefore(zb, sc);
  const sel = document.createElement("div"); sel.id = "tlsel"; sc.appendChild(sel);
  const tip = document.createElement("div"); tip.id = "tltip"; document.body.appendChild(tip);

  const tAt = e => { const r = cv.getBoundingClientRect(); return Math.max(0, Math.min(TOTAL, (e.clientX - r.left) / r.width * TOTAL)) };
  function imantar(t, e) {   // inicio de palabra más cercano si queda a menos de SNAP_PX píxeles
    if (e.altKey || !WORDS || !WORDS.length) return { t, w: null };
    const pps = cv.getBoundingClientRect().width / TOTAL; let mejor = null, d = SNAP_PX / pps;
    for (const w of WORDS) { const dd = Math.abs(w[0] - t); if (dd < d) { d = dd; mejor = w } }
    return mejor ? { t: mejor[0], w: mejor } : { t, w: null };
  }
  function palabraEn(t) { return (WORDS || []).find(w => t >= w[0] && t <= w[1]) || null }
  function etiqueta(e, t, w) {
    const c = CLIPS.find(c => t >= c.start && t < c.start + c.dur) || CLIPS[CLIPS.length - 1], pw = w || palabraEn(t);
    tip.textContent = fmt1(t) + " · " + (c ? c.id : "") + (pw ? " · «" + pw[2] + "»" : "") + (w ? " ⌖" : "");
    tip.style.display = "block"; tip.style.left = Math.min(innerWidth - tip.offsetWidth - 8, e.clientX + 12) + "px"; tip.style.top = (cv.getBoundingClientRect().top + 3) + "px";   // sobre la fila de nombres de clip, sin tapar palabras ni el texto de ayuda
  }
  let arrastrando = false, ultimo = 0, corte = null;
  const ir = (e, forzar) => { const s = imantar(tAt(e), e); etiqueta(e, s.t, s.w); const ahora = performance.now(); if (arrastrando && (forzar || ahora - ultimo > 40)) { ultimo = ahora; seek(s.t) } };
  const pintarSel = (t0, t1) => { const w = cv.clientWidth, a = Math.min(t0, t1) / TOTAL * w, b = Math.max(t0, t1) / TOTAL * w; sel.style.left = a + "px"; sel.style.width = Math.max(2, b - a) + "px"; sel.style.display = "block" };
  // Tramo a cortar en un solo clip: desde el borde de la palabra donde empieza hasta el borde de la palabra donde termina (dentro de una pausa se respeta la posición).
  function rangoCorte(t0, t1) {
    const lo0 = Math.min(t0, t1), hi0 = Math.max(t0, t1), c = CLIPS[clipAt(lo0)]; if (!c || NEGRO[c.id]) return null;
    const lo = lo0 - c.start, hi = Math.min(hi0, c.start + c.dur) - c.start, ps = piezas(c); let a = lo, b = hi;
    const pa = ps.find(p => lo >= p.a && lo <= p.b), pb = ps.find(p => hi >= p.a && hi <= p.b);
    if (pa) a = pa.pausa ? Math.max(lo, pa.a) : pa.a; if (pb) b = pb.pausa ? Math.min(hi, pb.b) : pb.b;
    return b - a >= 0.1 ? { id: c.id, a: +a.toFixed(3), b: +b.toFixed(3) } : null;
  }
  cv.onclick = null;
  cv.addEventListener("pointerdown", e => {
    cv.setPointerCapture(e.pointerId);
    if (e.shiftKey) { if (CORTADO) { tip.textContent = "Abre el Estudio sin cortar para editar cortes"; tip.style.display = "block"; return } corte = { t0: tAt(e), t1: tAt(e) }; pintarSel(corte.t0, corte.t1); return }
    arrastrando = true; ir(e, true)
  });
  cv.addEventListener("pointermove", e => { if (corte) { corte.t1 = tAt(e); pintarSel(corte.t0, corte.t1); const r = rangoCorte(corte.t0, corte.t1); tip.textContent = r ? "✂ " + seg(r.b - r.a) + " · " + fmt1(r.a) + "–" + fmt1(r.b) + " del clip" : "Tramo muy corto"; tip.style.display = "block"; tip.style.left = Math.min(innerWidth - tip.offsetWidth - 8, e.clientX + 12) + "px"; tip.style.top = (cv.getBoundingClientRect().top + 3) + "px"; return } ir(e, false) });
  cv.addEventListener("pointerup", e => {
    cv.releasePointerCapture?.(e.pointerId);
    if (corte) { const r = rangoCorte(corte.t0, corte.t1); corte = null; sel.style.display = "none"; tip.style.display = "none"; if (r) alternar(r.id, r.a, r.b); return }
    ir(e, true); arrastrando = false
  });
  cv.addEventListener("pointerleave", () => { if (!arrastrando) tip.style.display = "none" });

  function zoom(nz, ancla) {   // ancla = fracción 0..1 del video que debe quedarse bajo el mismo punto de la pantalla
    nz = Math.max(1, Math.min(ZMAX, Math.floor(15000 / (sc.clientWidth * 2) * 10) / 10, nz)); if (nz === Z) return;   // Safari limita el canvas a ~16 000 px de ancho
    const vistaAntes = sc.clientWidth, offAntes = ancla * cv.clientWidth - sc.scrollLeft;
    Z = nz; cv.style.width = (Z * 100) + "%"; drawTL();
    sc.scrollLeft = ancla * cv.clientWidth - offAntes; $("#zInfo").textContent = Z > 1 ? "zoom ×" + (Math.round(Z * 10) / 10) : "";
    drawPH(G);
  }
  const centro = () => (G / TOTAL);
  $("#zMas").onclick = () => zoom(Z * 1.6, centro()); $("#zMenos").onclick = () => zoom(Z / 1.6, centro()); $("#zTodo").onclick = () => zoom(1, 0);
  sc.addEventListener("wheel", e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); const r = cv.getBoundingClientRect(); zoom(Z * (e.deltaY < 0 ? 1.25 : 0.8), (e.clientX - r.left) / r.width) }, { passive: false });

  const _ph = drawPH;   // al reproducir con zoom, la vista sigue al cursor
  drawPH = function (t) { _ph(t); if (Z > 1 && !arrastrando) { const x = t / TOTAL * cv.clientWidth, w = sc.clientWidth; if (x < sc.scrollLeft + 20 || x > sc.scrollLeft + w - 20) sc.scrollLeft = x - w * 0.3 } };

  // una pista por color (mismos colores de la leyenda), con los tramos quitados encima de todas
  const PISTAS = { palabras: [34, 92], titulos: [134, 24], cv: [164, 24], trans: [194, 24] };
  drawTL = function () {
    const W = cv.width = cv.clientWidth * 2, H = cv.height = 224, X = t => t / TOTAL * W; if (!CLIPS || !W) return;
    CLIPS.forEach((c, i) => { cx.fillStyle = i % 2 ? "#17171c" : "#1b1b21"; cx.fillRect(X(c.start), 0, X(c.dur), H); cx.fillStyle = "#8f8f9a"; cx.font = "18px system-ui"; cx.fillText(c.id, X(c.start) + 6, 22) });
    cx.fillStyle = "rgba(255,255,255,.04)"; for (const [y, h] of Object.values(PISTAS)) cx.fillRect(0, y, W, h);
    const barra = (color, a, b, y, h) => { cx.fillStyle = color; cx.beginPath(); cx.roundRect ? cx.roundRect(X(a), y, Math.max(2, X(b - a) - 2), h, 6) : cx.rect(X(a), y, Math.max(2, X(b - a) - 2), h); cx.fill() };
    const [py, ph] = PISTAS.palabras; WORDS.forEach(w => { const h = Math.min(ph - 8, 12 + clean(w[2]).length * 8); barra("#dddddd", w[0], w[1], py + (ph - h) / 2, h) });
    TITLES.forEach(T => barra("#ff4d8d", T.a, T.b, PISTAS.titulos[0] + 4, 16));
    CVW.forEach(w => barra("#3ccf6e", w.a, w.b, PISTAS.cv[0] + 4, 16));
    const [ty] = PISTAS.trans; cx.fillStyle = "#ffc83d"; TRANS.forEach(x => { cx.beginPath(); cx.moveTo(X(x), ty + 2); cx.lineTo(X(x) + 10, ty + 12); cx.lineTo(X(x), ty + 22); cx.lineTo(X(x) - 10, ty + 12); cx.fill() });
    if (!CORTADO) { cx.fillStyle = "rgba(225,29,46,.45)"; for (const c of CLIPS) for (const r of CUT[c.id] || []) cx.fillRect(X(c.start + r[0]), 0, Math.max(2, X(r[1] - r[0])), H) }
    tlImg = cx.getImageData(0, 0, W, H);
  };
  window.onresize = () => { drawTL(); drawPH(G) };
  if (CLIPS) { drawTL(); drawPH(G) }

  // un fotograma
  const paso = d => seek(G + d / FPS);
  const b1 = $("#b1"), pp = $("#pp");
  if (b1 && pp) { const a = document.createElement("button"), b = document.createElement("button"); a.className = b.className = "btn"; a.id = "fm"; b.id = "fp"; a.textContent = "‹ 1f"; b.textContent = "1f ›"; a.title = "Un fotograma atrás (,)"; b.title = "Un fotograma adelante (.)"; pp.before(a); pp.after(b); a.onclick = () => paso(-1); b.onclick = () => paso(1) }
  document.addEventListener("keydown", e => { if (["INPUT", "TEXTAREA"].includes(e.target.tagName)) return; if (e.key == ",") paso(-1); if (e.key == ".") paso(1) });
  // historial de cortes (deshacer/rehacer) y botón de guardar en la barra
  let H = null, Hi = 0;
  const hoy = () => JSON.stringify(CUT), sucio = () => !CORTADO && hoy() != CUT_OK;
  function refrescar() { const d = $("#cDes"), r = $("#cRe"), g = $("#cGua"); if (!d) return; d.disabled = !(H && Hi > 0); r.disabled = !(H && Hi < H.length - 1); g.style.display = sucio() ? "" : "none"; d.style.display = r.style.display = CORTADO ? "none" : "" }
  const _cc = cortesCambio; cortesCambio = function () { if (!H) { H = [CUT_OK || "{}"]; Hi = 0 } _cc(); if (hoy() != H[Hi]) { H = H.slice(0, Hi + 1); H.push(hoy()); Hi = H.length - 1 } refrescar() };
  const ir_a = n => { if (!H || n < 0 || n >= H.length) return; Hi = n; CUT = JSON.parse(H[Hi]); _cc(); refrescar() };
  $("#cDes").onclick = () => ir_a(Hi - 1); $("#cRe").onclick = () => ir_a(Hi + 1);
  $("#cGua").onclick = async () => { const ok = await guardarCortes(); if (!ok) { $("#cGua").textContent = "No se pudo guardar"; return } $("#cGua").textContent = "Guardar cortes"; refrescar() };
  const _rp = renderPanel; renderPanel = function () { _rp(); refrescar() };
  refrescar();
  window.addEventListener("resize", () => { drawTL() });
})();
