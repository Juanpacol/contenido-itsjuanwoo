// Marco del editor (como el de la referencia): barra lateral, guion con tiempos y línea de tiempo con pistas rotuladas.
// Se carga desde cortes.js después de linea.js. No toca el cuadro de 324×576 y no entra en la huella del horneado.
(function () {
  const main = document.querySelector("main"), tlw = $("#tlw"), sc = $("#tls");
  if (!main || !tlw || !sc) return;

  // ---------- barra lateral: una entrada por pestaña (las 9 pestañas de #nav quedan ocultas pero siguen ahí) ----------
  const ico = d => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const ICONOS = {
    cortes: '<circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8 8l12 10M8 16L20 6"/>',
    recetas: '<path d="M12 3l2.4 5.6L20 11l-5.6 2.4L12 19l-2.4-5.6L4 11l5.6-2.4z"/>',
    estilo: '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 15h4M14 15h3M7 11h10"/>',
    titulos: '<path d="M5 6h14M12 6v13"/>',
    trans: '<rect x="3" y="5" width="7" height="14" rx="2"/><rect x="14" y="5" width="7" height="14" rx="2"/><path d="M10 12h4"/>',
    efectos: '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2"/>',
    color: '<path d="M12 3s7 7.2 7 11.5a7 7 0 0 1-14 0C5 10.2 12 3 12 3z"/>',
    sonido: '<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>',
    final: '<path d="M12 15V4M8 8l4-4 4 4M5 15v4a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-4"/>',
  };
  const rail = document.createElement("aside"); rail.id = "rail";
  rail.innerHTML = TABS.map(([k, n]) => `<button type="button" data-ir="${k}">${ico(ICONOS[k] || "")}<span>${k == "final" ? "Exportar" : n}</span></button>`).join("");
  rail.onclick = e => { const b = e.target.closest("[data-ir]"); if (b) { tab = b.dataset.ir; renderNav(); renderPanel() } };
  main.prepend(rail);
  const marcarRail = () => rail.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.ir == tab));
  const _rn = renderNav; renderNav = function () { _rn(); marcarRail() }; marcarRail();

  // ---------- guion: las frases con su segundo; clic salta, la que suena queda resaltada ----------
  const guion = document.createElement("aside"); guion.id = "guion";
  guion.innerHTML = `<h3>Guion</h3><ol></ol>`; main.appendChild(guion);
  const lista = guion.querySelector("ol");
  const reloj = t => Math.floor(t / 60) + ":" + String(Math.floor(t % 60)).padStart(2, "0");
  const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  let FRASES = [], hechoCon = null, activa = -1;
  function frases() {
    const out = []; let f = null;
    for (const w of WORDS) {
      if (!f || w[0] - f.b > .45 || f.n >= 9 || /[.?!]$/.test(f.t)) out.push(f = { a: w[0], b: w[1], t: w[2], n: 1 });
      else { f.b = w[1]; f.t += " " + w[2]; f.n++ }
    }
    return out;
  }
  function pintarGuion() {
    if (hechoCon === WORDS) return; hechoCon = WORDS; FRASES = frases(); activa = -1;
    lista.innerHTML = FRASES.map(f => `<li><button type="button"><time>${reloj(f.a)}</time><span>${esc(f.t)}</span></button></li>`).join("");
    lista.querySelectorAll("button").forEach((b, i) => b.onclick = () => seek(FRASES[i].a + .01));
  }
  function seguir(t) {
    pintarGuion(); let i = -1; while (i + 1 < FRASES.length && FRASES[i + 1].a <= t + .02) i++;
    if (i === activa) return; lista.children[activa]?.classList.remove("on"); activa = i; const li = lista.children[i];
    if (li) { li.classList.add("on"); lista.scrollTo({ top: li.offsetTop - lista.clientHeight / 3, behavior: "smooth" }) }
  }

  // ---------- línea de tiempo: nombres de pista a la izquierda y bloques con texto ----------
  // [nombre, alto en px, color]
  const PISTAS = [["", 16], ["Subtítulos", 24, "#3d59a1"], ["Títulos", 20, "#ff9e64"], ["Pantallas", 20, "#7dcfff"], ["Cambios", 14, "#e0af68"], ["Tú", 34], ["Sonido", 24, "#a9b1d6"]];
  const HUECO = 3, ALTO = PISTAS.reduce((s, p) => s + p[1] + HUECO, 0), Y = {};
  PISTAS.reduce((y, [n, h]) => (Y[n] = [y, h], y + h + HUECO), 0);
  const nombres = document.createElement("div"); nombres.id = "tln";
  nombres.innerHTML = PISTAS.map(([n, h]) => `<div style="height:${h}px;margin-bottom:${HUECO}px">${n}</div>`).join("");
  const fila = document.createElement("div"); fila.id = "tlg"; sc.before(fila); fila.append(nombres, sc);
  cv.style.height = ALTO + "px";

  // fotogramas y forma de onda: se sacan de los proxies una sola vez, sin estorbar la reproducción
  const FOTOS = [], ONDA = [];
  async function fotogramas() {
    const n = Math.min(60, Math.max(12, Math.round(TOTAL / 2))), m = document.createElement("video"), c = document.createElement("canvas");
    m.muted = true; m.preload = "auto"; c.width = 45; c.height = 80;
    const espera = ev => new Promise(ok => { const fin = () => { clearTimeout(t); m.removeEventListener(ev, fin); ok() }, t = setTimeout(fin, 3000); m.addEventListener(ev, fin) });
    let src = "";
    for (let i = 0; i < n; i++) {
      const t = (i + .5) * TOTAL / n, clip = CLIPS[clipAt(t)];
      if (src !== clip.src) { src = clip.src; const p = espera("loadeddata"); m.src = src; await p }
      const p = espera("seeked"); m.currentTime = Math.max(.05, t - clip.start); await p;
      try { c.getContext("2d").drawImage(m, 0, 0, c.width, c.height); const img = new Image(); img.src = c.toDataURL("image/jpeg", .6); await img.decode(); FOTOS[i] = { t: i * TOTAL / n, d: TOTAL / n, img } } catch { }
      if (i % 6 == 5 || i == n - 1) redibujar();
    }
  }
  async function onda() {
    const ac = new OfflineAudioContext(1, 1, 22050);
    for (const c of CLIPS) {
      try {
        const audio = await ac.decodeAudioData(await (await fetch(c.src)).arrayBuffer()), d = audio.getChannelData(0), paso = Math.floor(audio.sampleRate / 12);
        for (let i = 0; i * paso < d.length && i / 12 < c.dur; i++) { let p = 0; for (let j = i * paso; j < Math.min(d.length, (i + 1) * paso); j += 8) p = Math.max(p, Math.abs(d[j])); ONDA.push([c.start + i / 12, p]) }
        redibujar();
      } catch { }   // clip sin audio: su tramo de la pista queda vacío
    }
  }

  drawTL = function () {
    const W = cv.width = cv.clientWidth * 2; cv.height = ALTO * 2; if (!CLIPS || !W) return;
    cx.save(); cx.scale(2, 2); const w = W / 2, X = t => t / TOTAL * w;
    const caja = (x, y, an, al, r, color) => { cx.fillStyle = color; cx.beginPath(); an = Math.max(2, an); cx.roundRect(x, y, an, al, Math.min(r, an / 2)); cx.fill() };
    for (const [n, h] of PISTAS) if (n) caja(0, Y[n][0], w, h, 8, "rgba(255,255,255,.035)");
    const bloque = (pista, a, b, texto) => {
      const [y, h] = Y[pista], color = PISTAS.find(p => p[0] == pista)[2], x = X(a) + 1, an = X(b - a) - 2;
      caja(x, y + 2, an, h - 4, 7, color); if (!texto || an < 26) return;
      cx.save(); cx.beginPath(); cx.rect(x, y, an - 5, h); cx.clip(); cx.fillStyle = color == "#3d59a1" ? "#fff" : "#16161e"; cx.font = "600 11px Inter,system-ui"; cx.textBaseline = "middle"; cx.fillText(texto, x + 7, y + h / 2); cx.restore();
    };
    // regla de tiempo
    const paso = [1, 2, 5, 10, 15, 30, 60].find(s => X(s) >= 56) || 60;
    cx.fillStyle = "#868db3"; cx.font = "10px Inter,system-ui"; cx.textBaseline = "top";
    for (let t = 0; t < TOTAL; t += paso) { cx.fillRect(X(t), 4, 1, 9); cx.fillText(reloj(t), X(t) + 4, 4) }
    frases().forEach(f => bloque("Subtítulos", f.a, f.b, f.t));
    TITLES.forEach(T => bloque("Títulos", T.a, T.b, [T.m, T.ac].filter(Boolean).join(" ")));
    CVW.forEach(c => bloque("Pantallas", c.a, c.b, c.k || "CV"));
    TRANS.forEach(t => { const [y, h] = Y.Cambios; caja(X(t) - 4, y + 3, 8, h - 6, 3, "#e0af68") });
    const [fy, fh] = Y["Tú"]; cx.save(); cx.beginPath(); cx.roundRect(0, fy, w, fh, 8); cx.clip();
    for (const f of FOTOS) { if (!f) continue; const an = X(f.d), al = fh, uno = al * 45 / 80; for (let x = X(f.t); x < X(f.t) + an; x += uno) cx.drawImage(f.img, x, fy, uno, al) }
    CLIPS.slice(1).forEach(c => { cx.fillStyle = "#16161e"; cx.fillRect(X(c.start) - 1, fy, 2, fh) }); cx.restore();
    const [sy, sh] = Y.Sonido; cx.fillStyle = "#a9b1d6";
    let ult = -9; for (const [t, p] of ONDA) { const x = X(t); if (x - ult < 3) continue; ult = x; const a = Math.max(2, Math.min(1, p * 1.6) * (sh - 4)); cx.fillRect(x, sy + (sh - a) / 2, 2, a) }
    if (!CORTADO) { cx.fillStyle = "rgba(225,29,46,.45)"; for (const c of CLIPS) for (const r of CUT[c.id] || []) cx.fillRect(X(c.start + r[0]), 18, Math.max(1, X(r[1] - r[0])), ALTO - 18) }
    cx.restore(); tlImg = cx.getImageData(0, 0, W, ALTO * 2);
  };
  // cabezal blanco con tirador; el guion sigue al mismo tiempo (se conserva el seguimiento del zoom que pone linea.js)
  const _ph = drawPH;
  drawPH = function (t) {
    _ph(t); if (!tlImg) return; cx.putImageData(tlImg, 0, 0); const x = t / TOTAL * cv.width;
    cx.fillStyle = "#fff"; cx.fillRect(x - 1.5, 10, 3, cv.height - 10); cx.beginPath(); cx.roundRect(x - 8, 2, 16, 18, 6); cx.fill(); seguir(t);
  };
  function redibujar() { drawTL(); drawPH(G) }

  // reproducir y reloj viven en la barra de la línea de tiempo, como en la referencia
  const barra = $("#tlz"), pp = $("#pp"), time = $("#time");
  if (barra && pp && time) barra.prepend(pp, time);

  // en pantallas bajas el video se reduce a la vista (nunca al hornear: el navegador sin ventana se deja igual)
  function ajustar() {
    if (/Headless/.test(navigator.userAgent)) return;
    const e = Math.min(1, Math.max(.5, ($("#left").clientHeight - 104) / 576));
    $("#st").style.zoom = e < 1 ? e.toFixed(3) : "";
  }
  window.onresize = () => { ajustar(); redibujar() };
  const listo = setInterval(() => { if (!CLIPS || !WORDS) return; clearInterval(listo); ajustar(); redibujar(); fotogramas().then(onda).finally(() => { window.MARCO_LISTO = true }) }, 100);
  const refs = document.createElement("script"); refs.src = "_estudio/referencias.js"; document.body.appendChild(refs);
})();
