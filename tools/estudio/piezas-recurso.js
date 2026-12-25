// Lista de recursos (reel de 3 cursos): tarjeta de recurso, contador de sección y etiquetas. Se dibujan SOLO si el video tiene recursos.json
// (lo genera tools/plantillas/marcas.py --recursos a partir de las marcas del guion). Sin ese archivo no se ve nada.
// Todo depende solo del tiempo t (opacidad y posición calculadas, sin animaciones CSS): así el horneado guarda cada cuadro igual que la vista previa.
// Formato de recursos.json: {"secciones":[{"n":1,"m":3,"a":5.1,"b":18.5,"tarjeta":{"titulo","canal","vistas","duracion","imagen"},"etiquetas":[{"t":11.2,"texto":"Claude Code"}]}]}
PIEZAS.rec={};
const _esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
PIEZAS.rec["contador-seccion"]=({s,o})=>`<div style="text-align:center;font:800 ${TL().rcs}px Inter,sans-serif;letter-spacing:-.02em;line-height:1.1;color:#fff;text-shadow:0 2px 8px #000a;margin-bottom:5px;opacity:${o.toFixed(3)}">${s.n}/${s.m}</div>`;
PIEZAS.rec["tarjeta-recurso"]=({s,o})=>{const c=s.tarjeta||{},W=TL().rcw*324,fs=Math.max(7,W/20.6),img=c.imagen?`<img src="${_esc(c.imagen)}" style="display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:${(W*.02).toFixed(1)}px">`
 :`<div data-ph="1" style="width:100%;aspect-ratio:16/9;border-radius:${(W*.02).toFixed(1)}px;background:#c9c9cc;color:#555;font:600 ${(fs*.9).toFixed(1)}px Inter,sans-serif;display:flex;align-items:center;justify-content:center">captura pendiente</div>`;  // contenido real: sin captura no entra al render
 return `<div style="width:${W.toFixed(1)}px;box-sizing:border-box;padding:${(W*.02).toFixed(1)}px;background:#fff;border-radius:${(W*.03).toFixed(1)}px;box-shadow:0 3px 14px #0006;opacity:${o.toFixed(3)};font-family:Inter,sans-serif"><div style="position:relative">${img}${c.duracion?`<span style="position:absolute;right:${(W*.015).toFixed(1)}px;bottom:${(W*.015).toFixed(1)}px;background:#000c;color:#fff;font:600 ${(fs*.75).toFixed(1)}px Inter,sans-serif;padding:1px 3px;border-radius:2px">${_esc(c.duracion)}</span>`:""}</div>
 <div style="font:500 ${fs.toFixed(1)}px/1.3 Inter,sans-serif;color:#0f0f0f;margin-top:${(W*.025).toFixed(1)}px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${_esc(c.titulo||"Título del recurso")}</div>
 <div style="font:400 ${(fs*.85).toFixed(1)}px/1.35 Inter,sans-serif;color:#606060">${_esc(c.canal||"")}</div>${c.vistas?`<div style="font:400 ${(fs*.85).toFixed(1)}px/1.35 Inter,sans-serif;color:#606060">${_esc(c.vistas)}</div>`:""}</div>`};
PIEZAS.rec["etiquetas-recurso"]=({s,t,o})=>{const L=(s.etiquetas||[]).filter(e=>t>=e.t);if(!L.length)return"";return `<div style="display:flex;gap:4px;justify-content:center;flex-wrap:wrap;margin-top:6px;opacity:${o.toFixed(3)}">${L.map(e=>{const k=Math.min(1,(t-e.t)/.15);return `<span style="background:#fff;color:#111;font:800 ${TL().rts}px Inter,sans-serif;padding:1px 5px;border-radius:2px;transform:scale(${(.85+.15*k).toFixed(3)});opacity:${k.toFixed(3)}">${_esc(e.texto)}</span>`}).join("")}</div>`};
// Capa completa para el instante t: busca la sección activa, calcula el fundido (0,25 s al entrar y al salir) y junta las piezas activadas en st.recurso
function recursoHTML(t){if(!RECS||!RECS.secciones)return"";const s=RECS.secciones.find(x=>t>=x.a&&t<x.b);if(!s)return"";const o=Math.max(0,Math.min(1,(t-s.a)/.25,(s.b-t)/.25));if(o<=0)return"";
 const on=id=>st.recurso.includes(id),ctx={s,t,o};
 const dentro=(on("contador-seccion")?PIEZAS.rec["contador-seccion"](ctx):"")+(on("tarjeta-recurso")?PIEZAS.rec["tarjeta-recurso"](ctx):"")+(on("etiquetas-recurso")?PIEZAS.rec["etiquetas-recurso"](ctx):"");if(!dentro)return"";
 return `<div style="position:absolute;left:50%;top:${(TL().rcy*576).toFixed(1)}px;transform:translate(-50%,${((1-o)*6).toFixed(1)}px)">${dentro}</div>`}
// Imágenes sobre ti (st.imagenes): hasta 3 en fila encima de la cabeza. Ancho, alto y posición medidos en el reel de referencia
// (@authenticallynana): cada una 20 % del ancho, 3:4, borde superior al 12 %. Cada una se ancla a su clip, no al segundo del video.
const imagenesPuestas=()=>(st.imagenes||[]).map(x=>{const c=CLIPS.find(c=>c.id==x.clip);return c&&{...x,a:c.start+x.desde,b:c.start+x.desde+x.dur}}).filter(Boolean);
function imagenesHTML(t){const L=imagenesPuestas().filter(x=>t>=x.a&&t<x.b).slice(0,3);if(!L.length)return"";
 return `<div style="position:absolute;left:0;right:0;top:69px;display:flex;gap:5px;justify-content:center">${L.map(x=>`<img src="assets/recursos/${encodeURIComponent(x.archivo)}" style="width:65px;height:87px;object-fit:cover;border-radius:2px;box-shadow:0 2px 8px #0006">`).join("")}</div>`}
// Los subtítulos se apartan: mientras hay una sección de recursos con tarjeta o contador, suben para quedar encima del contador (como en el reel). Y en px del video (1080x1920).
function recursoSubY(t,Y){const s=RECS&&RECS.secciones&&RECS.secciones.find(x=>t>=x.a&&t<x.b);if(!s||!(st.recurso.includes("tarjeta-recurso")||st.recurso.includes("contador-seccion")))return Y;return Math.min(Y,TL().rcy*1920-230)}

