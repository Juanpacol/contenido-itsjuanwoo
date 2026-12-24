// Referencias: galería con las piezas sacadas de cada reel (tools/efectos.py). Se abre sobre el editor y no toca el video ni el horneado.
(function () {
  const rail = document.querySelector("#rail"); if (!rail) return;
  const ETIQUETA = { guardada: "Me gusta", tengo: "Ya la tengo", descartada: "Descartada" };
  const GRUPOS = [["todas", "Todas"], ["pantallas", "Pantallas"], ["titulos", "Títulos"], ["otros", "Otros"]];
  const grupo = c => /pantalla/i.test(c) ? "pantallas" : /t[ií]tulo/i.test(c) ? "titulos" : "otros";
  const esc = s => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  const panel = document.createElement("section"); panel.id = "refs"; panel.hidden = true; document.body.appendChild(panel);
  const detalle = document.createElement("dialog"); detalle.id = "ref-detalle"; document.body.appendChild(detalle);
  let datos = [], ver = "todas";
  const piezas = () => datos.flatMap(r => r.piezas);
  const video = (p, extra) => p.clip ? `<video src="${esc(p.clip)}" loop playsinline preload="metadata" ${extra}></video>` : `<div class="sin-clip">Sin clip en este equipo</div>`;
  const marca = p => `<span class="estado ${p.decision || ""}">${ETIQUETA[p.decision] || "Pendiente"}</span>`;
  const cerrar = () => { detalle.close(); panel.hidden = true; panel.querySelectorAll("video").forEach(v => v.pause()) };
  // Se entra desde Recetas: estilos completos o piezas sueltas de cada reel.
  async function mostrar() { panel.hidden = false; datos = await (await fetch("/api/referencias")).json(); pintar() }
  const _panel = renderPanel;
  renderPanel = function () {
    _panel(); if (tab != "recetas") return;
    const s = document.createElement("div"); s.className = "cambia";
    s.innerHTML = `<button type="button" class="btn on" aria-pressed="true">Estilos completos</button><button type="button" class="btn" id="ir-refs">Piezas de reels</button>`;
    s.lastChild.onclick = e => { e.stopPropagation(); mostrar() };
    document.querySelector("#panel").prepend(s);
  };
  renderPanel();
  addEventListener("keydown", e => { if (e.key === "Escape" && !panel.hidden && !detalle.open) cerrar() });

  function pintar() {
    const cuenta = k => piezas().filter(p => k === "todas" || grupo(p.categoria) === k).length;
    panel.innerHTML = `<header><h2>Piezas de reels</h2><button type="button" class="btn" data-cerrar>Cerrar</button></header>
      <nav>${GRUPOS.map(([k, n]) => `<button type="button" class="btn ${ver === k ? "on" : ""}" aria-pressed="${ver === k}" data-ver="${k}">${n} ${cuenta(k)}</button>`).join("")}</nav>` +
      (datos.length ? datos.map(r => {
        const xs = r.piezas.filter(p => ver === "todas" || grupo(p.categoria) === ver);
        return xs.length ? `<h3>${esc(r.fuente)} <small>${xs.length} piezas</small></h3>
          ${r.estilo?.length ? `<p class="nota">${r.estilo.map(esc).join(" · ")}</p>` : ""}
          <div class="galeria">${xs.map(p => `<button type="button" class="tarjeta ${p.decision || ""}" data-abrir="${esc(p.id)}">
            ${video(p, "muted tabindex=-1")}<b>${esc(p.nombre)}</b><small>${esc(p.categoria)}</small>${marca(p)}</button>`).join("")}</div>` : "";
      }).join("") : `<p>Todavía no hay referencias. Mándame un reel y saco sus piezas.</p>`);
    panel.querySelectorAll(".tarjeta").forEach(t => {
      const v = t.querySelector("video"); if (!v) return;
      t.onpointerenter = t.onfocus = () => v.play().catch(() => {});
      t.onpointerleave = t.onblur = () => v.pause();
    });
  }

  function abrir(id) {
    const p = piezas().find(x => x.id === id);
    detalle.innerHTML = `${video(p, "controls autoplay")}<div><h3>${esc(p.nombre)}</h3><p class="nota">${esc(p.categoria)} · ${esc(p.tiempo)}</p>
      <h4>Qué hace</h4><p>${esc(p.que_hace)}</p>${p.que_pones ? `<h4>Qué pones tú</h4><p>${esc(p.que_pones)}</p>` : ""}
      <div class="pedido" hidden><p></p><textarea readonly rows="3" aria-label="Frase para Claude"></textarea></div>
      <div class="acciones"><button type="button" class="btn principal" data-id="${esc(p.id)}" data-adaptar>Me gusta: adaptarla a mi video</button>
      ${p.decision === "guardada" ? boton(p, null, "Ya no me gusta") : ""}${boton(p, p.decision === "descartada" ? null : "descartada", p.decision === "descartada" ? "Recuperar" : "Descartar")}<button type="button" class="btn" data-volver>Volver</button></div></div>`;
    if (!detalle.open) detalle.showModal();
  }

  const boton = (p, estado, texto) => `<button type="button" class="btn" data-id="${esc(p.id)}" data-decidir="${estado || ""}">${texto}</button>`;
  async function guardar(p, estado) {
    const r = await fetch("/api/referencias", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: p.id, estado }) });
    if (r.ok) p.decision = estado;
    return r.ok;
  }
  // La página no puede hablarle a Claude: deja la pieza marcada y entrega la frase lista para pegar en el chat.
  async function adaptar(p) {
    if (!await guardar(p, "guardada")) return false;
    pintar(); abrir(p.id);
    const video = datos.find(r => r.piezas.includes(p)).video;
    const frase = `Adapta a mi video ${video} el estilo «${p.nombre}» (referencia ${p.id}). Muéstrame cómo queda antes de aplicarlo.`;
    const caja = detalle.querySelector(".pedido"), campo = caja.querySelector("textarea");
    caja.hidden = false; campo.value = frase;
    let copiada = true;
    try { await navigator.clipboard.writeText(frase) } catch { copiada = false; campo.select() }
    caja.querySelector("p").textContent = copiada ? "Frase copiada. Pégala en el chat de Claude." : "Copia esta frase y pégala en el chat de Claude.";
    return true;
  }

  panel.onclick = e => {
    const t = e.target.closest("button"); if (!t) return;
    if ("cerrar" in t.dataset) return cerrar();
    if ("ver" in t.dataset) { ver = t.dataset.ver; return pintar() }
    if (t.dataset.abrir) { panel.querySelectorAll("video").forEach(v => v.pause()); abrir(t.dataset.abrir) }
  };
  detalle.onclose = () => { detalle.innerHTML = "" };
  detalle.onclick = async e => {
    const t = e.target.closest("button"); if (!t) return;
    if ("volver" in t.dataset) return detalle.close();
    const p = piezas().find(x => x.id === t.dataset.id);
    if ("adaptar" in t.dataset) { if (!await adaptar(p)) t.textContent = "No se guardó"; return }
    if (!await guardar(p, t.dataset.decidir || null)) { t.textContent = "No se guardó"; return }
    pintar(); abrir(p.id);
  };
})();
