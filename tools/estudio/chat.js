// Panel de chat: manda el pedido y el estilo actual a /api/chat y aplica lo que vuelva, con un solo paso de Deshacer.
(() => {
  const css = document.createElement("style");
  css.textContent = "#chat{position:fixed;right:16px;bottom:16px;width:340px;max-height:70vh;z-index:9999;display:none;flex-direction:column;gap:8px;padding:12px;background:var(--ui-input);border:1px solid var(--ui-ring-2);border-radius:14px;box-shadow:0 12px 40px #000a;color:var(--ui-text);font:13px/1.4 Inter,system-ui,sans-serif}#chat.on{display:flex}#chat .cab{display:flex;gap:8px;align-items:center}#chat .cab b{flex:1}#chat select,#chat textarea{background:var(--ui-surface);color:inherit;border:1px solid var(--ui-ring-2);border-radius:8px;padding:6px 8px;font:inherit}#chat .log{overflow:auto;display:flex;flex-direction:column;gap:8px;min-height:80px}#chat .m{white-space:pre-wrap;padding:8px 10px;border-radius:10px;background:var(--ui-surface)}#chat .m.yo{align-self:flex-end;background:var(--ui-ring-2)}";
  document.head.appendChild(css);
  const caja = document.createElement("div"); caja.id = "chat";
  caja.innerHTML = `<div class="cab"><b>Chat</b><select aria-label="Modelo"><option value="sonnet">Sonnet</option><option value="opus">Opus</option></select><button type="button" class="btn">✕</button></div><div class="log"></div><textarea rows="2" placeholder="Ej.: quita los whoosh y pon subtítulos más limpios"></textarea><button type="button" class="btn p">Enviar</button>`;
  document.body.appendChild(caja);
  const [modelo, cerrar, log, texto, enviar] = ["select", ".cab button", ".log", "textarea", ".btn.p"].map(s => caja.querySelector(s));
  modelo.value = localStorage.getItem("chatModelo") === "opus" ? "opus" : "sonnet";
  modelo.onchange = () => localStorage.setItem("chatModelo", modelo.value);
  const decir = (t, yo) => { const d = document.createElement("div"); d.className = "m" + (yo ? " yo" : ""); d.textContent = t; log.appendChild(d); log.scrollTop = log.scrollHeight; return d };

  const boton = document.createElement("button"); boton.type = "button"; boton.className = "btn"; boton.id = "chatBtn"; boton.textContent = "💬 Chat";
  boton.onclick = () => { caja.classList.toggle("on"); texto.focus() }; cerrar.onclick = () => caja.classList.remove("on");
  document.querySelector("#save").before(boton);

  const receta = () => [...RP].sort((a, b) => String(a.creado).localeCompare(b.creado)).pop();
  const estado = () => ({ subtitulos: st.sub, titulos: st.title, transicion: st.trans, color: st.color, efectos: st.face, sonidos: st.sfx, transiciones_quitadas: (st.sinTrans || []).length });
  const CAMPO = { subtitulos: "sub", titulos: "title", transicion: "trans", color: "color" };
  // aplica un cambio sobre st; devuelve el texto de lo hecho o null si el valor no existe
  function uno({ accion, valor }) {
    const hay = k => (CAT.piezas[k] || []).find(p => p.id === valor);
    if (CAMPO[accion]) { const p = hay(CAMPO[accion]); if (!p) return null; st[CAMPO[accion]] = valor; return `${accion}: ${p.nombre}` }
    if (accion === "poner_efecto" || accion === "quitar_efecto") { const p = hay("face"); if (!p) return null; st.face = st.face.filter(x => x !== valor); if (accion === "poner_efecto") st.face.push(valor); return `${accion === "poner_efecto" ? "puse" : "quité"} el efecto ${p.nombre}` }
    if (accion === "poner_sonido" || accion === "quitar_sonido") { if (!(valor in CAT.sonidos)) return null; st.sfx = st.sfx.filter(x => x !== valor); if (accion === "poner_sonido") { st.sfx.push(valor); st.sinSonidos = (st.sinSonidos || []).filter(x => !x.endsWith("|" + valor)) } return `${accion === "poner_sonido" ? "puse" : "quité"} el sonido ${valor}` }
    if (accion === "quitar_transiciones") { st.sinTrans = ccTodas().concat(TRANS_TODAS).map(claveTrans); return "quité las transiciones" }
    if (accion === "devolver_transiciones") { st.sinTrans = []; return "devolví las transiciones" }
    return null;
  }
  function aplicar(cambios) {
    const hechos = [], no = [];
    // la receta va primero: reinicia el estilo y hace su propio paso de Deshacer
    if (cambios.some(c => c.accion === "aplicar_mi_receta")) { const r = receta(); if (r) { aplicarRecetaPropia(r.id); hechos.push("apliqué tu receta " + r.nombre) } else no.push("no tienes receta guardada") }
    const antes = JSON.stringify(st);
    cambios.filter(c => c.accion !== "aplicar_mi_receta").forEach(c => { const h = uno(c); h ? hechos.push(h) : no.push(`no existe «${c.valor}»`) });
    if (JSON.stringify(st) !== antes) { commit(); lastCap = lastTtl = lastCv = ""; frame(true) }
    return [hechos.map(h => "✓ " + h).join("\n"), no.map(h => "✗ " + h).join("\n")].filter(Boolean).join("\n");
  }
  async function mandar() {
    const t = texto.value.trim(); if (!t || enviar.disabled) return;
    decir(t, true); texto.value = ""; enviar.disabled = true; const espera = decir("Pensando…");
    try {
      const r = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ texto: t, modelo: modelo.value, estado: estado() }) });
      if (!r.ok) throw 0;
      const j = await r.json();
      espera.textContent = j.error || [j.respuesta, aplicar(j.cambios || [])].filter(Boolean).join("\n\n");
    } catch { espera.textContent = "No pude hablar con el servidor del Estudio. Vuelve a abrir el video desde la lista." }
    enviar.disabled = false; log.scrollTop = log.scrollHeight;
  }
  enviar.onclick = mandar;
  caja.addEventListener("keydown", e => { e.stopPropagation(); if (e.key === "Enter" && !e.shiftKey && e.target === texto) { e.preventDefault(); mandar() } if (e.key === "Escape") caja.classList.remove("on") });
})();
