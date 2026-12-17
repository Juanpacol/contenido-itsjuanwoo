// Estudio: barra de edición (línea de tiempo) más precisa. Se carga desde cortes.js y no entra en la huella del horneado.
//  · Arrastrar para recorrer (antes solo había clic) · el cursor se pega al inicio de la palabra más cercana (Alt = sin imán)
//  · Etiqueta con el tiempo, el clip y la palabra bajo el cursor · Zoom (botones o Ctrl+rueda) con recorrido horizontal y seguimiento al reproducir
//  · Un fotograma atrás/adelante: botones y teclas «,» y «.» (se asume 30 fps)
(function () {
  const FPS = 30, ZMAX = 16, SNAP_PX = 8;
  const tlw = $("#tlw"); if (!tlw || !cv) return;
  let Z = 1;
  const fmt1 = t => Math.floor(t / 60) + ":" + (t % 60).toFixed(1).padStart(4, "0");
  const css = document.createElement("style"); css.textContent = "#tls{overflow-x:auto;overflow-y:hidden;border-radius:8px;scrollbar-width:thin;scrollbar-color:#3a3a42 #111114}#tls::-webkit-scrollbar{height:8px}#tls::-webkit-scrollbar-track{background:#111114}#tls::-webkit-scrollbar-thumb{background:#3a3a42;border-radius:4px}#tl{touch-action:none;cursor:crosshair}#tlz{display:flex;gap:6px;align-items:center;margin:0 0 6px;font-size:11px;color:#999}#tlz .btn{padding:2px 9px}#tltip{position:fixed;z-index:9999;background:#000d;color:#fff;font:11px system-ui;padding:3px 8px;border-radius:6px;pointer-events:none;display:none;white-space:nowrap}"; document.head.appendChild(css);
  const sc = document.createElement("div"); sc.id = "tls"; cv.parentNode.insertBefore(sc, cv); sc.appendChild(cv);
  const zb = document.createElement("div"); zb.id = "tlz"; zb.innerHTML = '<button class="btn" id="zMenos" title="Alejar">－</button><button class="btn" id="zMas" title="Acercar">＋</button><button class="btn" id="zTodo" title="Ver todo el video">Ver todo</button><span id="zInfo"></span><span style="margin-left:auto">Arrastra para recorrer · Alt: sin imán · Ctrl+rueda: zoom · «,» «.»: un fotograma</span>';
  tlw.insertBefore(zb, sc);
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
  let arrastrando = false, ultimo = 0;
  const ir = (e, forzar) => { const s = imantar(tAt(e), e); etiqueta(e, s.t, s.w); const ahora = performance.now(); if (arrastrando && (forzar || ahora - ultimo > 40)) { ultimo = ahora; seek(s.t) } };
  cv.onclick = null;
  cv.addEventListener("pointerdown", e => { arrastrando = true; cv.setPointerCapture(e.pointerId); ir(e, true) });
  cv.addEventListener("pointermove", e => ir(e, false));
  cv.addEventListener("pointerup", e => { ir(e, true); arrastrando = false; cv.releasePointerCapture?.(e.pointerId) });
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

  // un fotograma
  const paso = d => seek(G + d / FPS);
  const b1 = $("#b1"), pp = $("#pp");
  if (b1 && pp) { const a = document.createElement("button"), b = document.createElement("button"); a.className = b.className = "btn"; a.id = "fm"; b.id = "fp"; a.textContent = "‹ 1f"; b.textContent = "1f ›"; a.title = "Un fotograma atrás (,)"; b.title = "Un fotograma adelante (.)"; pp.before(a); pp.after(b); a.onclick = () => paso(-1); b.onclick = () => paso(1) }
  document.addEventListener("keydown", e => { if (["INPUT", "TEXTAREA"].includes(e.target.tagName)) return; if (e.key == ",") paso(-1); if (e.key == ".") paso(1) });
  window.addEventListener("resize", () => { drawTL() });
})();
