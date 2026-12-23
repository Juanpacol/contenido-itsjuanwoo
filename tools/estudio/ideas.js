// Pestaña Ideas: fichas sacadas de reels de referencia (tools/fichas.py). Se abre sobre el editor y no toca el video ni el horneado.
(function () {
  const rail = document.querySelector("#rail"); if (!rail) return;
  const ESTADOS = [["guardada", "La quiero"], ["tengo", "Ya la tengo"], ["descartada", "Descartar"]];
  const PARECIDO = { igual: "Parece que ya la tienes", aproximada: "Tienes una parecida", no_existe: "No la tienes" };
  const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  const panel = document.createElement("section"); panel.id = "ideas"; panel.hidden = true; document.body.appendChild(panel);
  const b = document.createElement("button"); b.type = "button"; b.id = "ir-ideas";
  b.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9V15h7v-1.1A6 6 0 0 0 12 3z"/></svg><span>Ideas</span>`;
  rail.appendChild(b);
  let datos = null, ver = "todas";
  const cerrar = () => { panel.hidden = true; panel.querySelectorAll("video").forEach(v => v.pause()) };
  b.onclick = async e => { e.stopPropagation(); panel.hidden = false; datos = await (await fetch("/api/ideas")).json(); pintar() };
  addEventListener("keydown", e => { if (e.key === "Escape" && !panel.hidden) cerrar() });
  function pintar() {
    const todas = datos.flatMap(r => r.ideas), n = k => todas.filter(i => i.estado === k).length;
    const filtros = [["todas", `Todas ${todas.length}`], ["", `Sin decidir ${todas.filter(i => !i.estado).length}`], ["guardada", `Guardadas ${n("guardada")}`], ["tengo", `Ya las tengo ${n("tengo")}`], ["descartada", `Descartadas ${n("descartada")}`]];
    panel.innerHTML = `<header><h2>Ideas de tus referentes</h2><button type="button" class="btn" data-cerrar>Cerrar</button></header>
      <p class="nota">Las detectó el sistema y pueden estar mal: mira el clip antes de decidir.</p>
      <nav>${filtros.map(([k, t]) => `<button type="button" class="btn ${ver === k ? "on" : ""}" data-ver="${k}">${t}</button>`).join("")}</nav>` +
      (todas.length ? datos.map(r => {
        const xs = r.ideas.filter(i => ver === "todas" || (i.estado || "") === ver);
        return xs.length ? `<h3>${esc(r.reel)}</h3><div class="fichas">${xs.map(i => `<article class="${i.estado || ""}">
          <video src="/ideas-clip/${encodeURIComponent(r.reel)}/${encodeURIComponent(i.clip)}" controls loop playsinline preload="metadata"></video>
          <h4>${esc(i.categoria)} <small>seg. ${i.segundo}</small></h4><p>${esc(i.describe)}</p>
          <p class="nota">${PARECIDO[i.parecido] || "Sin comparar"}${i.pieza && i.parecido !== "no_existe" ? `: ${esc(i.pieza)}` : ""}</p>
          <div>${ESTADOS.map(([k, t]) => `<button type="button" class="btn ${i.estado === k ? "on" : ""}" aria-pressed="${i.estado === k}" data-id="${esc(i.id)}" data-estado="${k}">${t}</button>`).join("")}</div></article>`).join("")}</div>` : "";
      }).join("") : `<p>Todavía no hay fichas. Se crean con <b>python3 tools/fichas.py &lt;borrador.json&gt;</b>.</p>`);
  }
  panel.onclick = async e => {
    const t = e.target.closest("button"); if (!t) return;
    if ("cerrar" in t.dataset) return cerrar();
    if ("ver" in t.dataset) { ver = t.dataset.ver; return pintar() }
    const i = datos.flatMap(r => r.ideas).find(x => x.id === t.dataset.id), estado = i.estado === t.dataset.estado ? null : t.dataset.estado;
    const r = await fetch("/api/ideas", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: i.id, estado }) });
    if (!r.ok) return alert("No se pudo guardar la decisión.");
    i.estado = estado; pintar();
  };
})();
