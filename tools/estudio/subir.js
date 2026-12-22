// Estudio: arrastrar y soltar (o pegar) archivos. Tres destinos explícitos, para que nada caiga donde no debe:
//   Toma de este video → assets/clips + transcripción (tools/ingestar_toma.py) · Recurso (imagen) → assets/recursos · Referencia → referencias/ (solo catálogo).
const SUBIR=[["toma","🎬 Toma de este video","Se copia, se transcribe y se agrega a la línea de tiempo","video"],["recurso","🖼 Recurso (imagen)","Captura o logo para las tarjetas de recurso","image"],["referencia","📌 Referencia para el catálogo","Solo se guarda en referencias/. No se aplica a tu video","video"]];
const SUBIR_EXT={toma:".mov,.mp4,.m4v",referencia:".mov,.mp4,.m4v",recurso:".png,.jpg,.jpeg,.webp"};
(function(){
 const css=document.createElement("style");css.textContent="#subir{position:fixed;inset:0;z-index:99999;background:var(--ui-glass);display:none;align-items:center;justify-content:center;gap:18px;font:600 14px system-ui;color:var(--ui-text)}#subir.on{display:flex}#subir .z{width:240px;min-height:170px;border:2px dashed var(--ui-ring-2);border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:8px;align-items:center;justify-content:center;text-align:center;cursor:pointer;background:var(--ui-surface)}#subir .z.hot{border-color:var(--r);background:var(--ui-danger-bg)}#subir .z small{font-weight:400;color:var(--ui-text-3);font-size:12px}#subirX{position:absolute;top:16px;right:20px;cursor:pointer;font-size:22px}#subirEstado{position:fixed;left:12px;bottom:12px;z-index:99998;background:var(--ui-input);border:1px solid var(--ui-ring-2);border-radius:10px;padding:8px 12px;font:12px system-ui;color:var(--ui-text);max-width:340px;display:none}#subirEstado.on{display:block}";document.head.appendChild(css);
 const ov=document.createElement("div");ov.id="subir";ov.innerHTML="<div id='subirX' title='cerrar'>✕</div>"+SUBIR.map(([k,t,d])=>`<div class="z" data-d="${k}"><div>${t}</div><small>${d}</small><small>Suelta aquí o haz clic para elegir</small><input type="file" hidden multiple accept="${SUBIR_EXT[k]}"></div>`).join("");document.body.appendChild(ov);
 const es=document.createElement("div");es.id="subirEstado";document.body.appendChild(es);
 const msg=(t,fijo)=>{es.textContent=t;es.classList.add("on");clearTimeout(msg.t);if(!fijo)msg.t=setTimeout(()=>es.classList.remove("on"),6000)};
 const abrir=()=>ov.classList.add("on"),cerrar=()=>{ov.classList.remove("on");ov.querySelectorAll(".z").forEach(z=>z.classList.remove("hot"))};
 const botones=document.querySelector("header");if(botones){const b=document.createElement("button");b.className="btn";b.id="subirBtn";b.textContent="＋ Subir";b.onclick=abrir;botones.appendChild(b)}
 $("#subirX").onclick=cerrar;
 const conArchivos=e=>[...(e.dataTransfer?.types||[])].includes("Files");
 window.addEventListener("dragenter",e=>{if(conArchivos(e))abrir()});
 window.addEventListener("dragover",e=>{if(conArchivos(e))e.preventDefault()});
 window.addEventListener("drop",e=>{if(conArchivos(e)&&!e.target.closest?.("#subir"))e.preventDefault()});/* soltar fuera de una zona no abre el archivo en la pestaña */
 function subir(destino,file){return new Promise(ok=>{const x=new XMLHttpRequest();x.open("POST",`/api/subir?destino=${destino}&nombre=${encodeURIComponent(file.name)}`);
  x.upload.onprogress=e=>e.lengthComputable&&msg(`Subiendo ${file.name}… ${Math.round(100*e.loaded/e.total)}%`,true);
  x.onload=()=>{let j={};try{j=JSON.parse(x.responseText)}catch{}
   if(x.status==200&&j.ingesta){msg(`${file.name}: transcribiendo…`,true);sondear(file.name)}
   else if(x.status==200)msg(`✓ ${file.name} guardado en ${j.carpeta}/${j.archivo}`);
   else msg(`✗ ${file.name}: `+({403:"no permitido desde esta página",409:"ya hay una toma procesándose, espera a que termine",413:"es demasiado grande",415:"no es un archivo de ese tipo válido",411:"sin tamaño"}[x.status]||"error "+x.status));ok()};
  x.onerror=()=>{msg(`✗ ${file.name}: se cortó la subida`);ok()};x.send(file)})}
 function sondear(n){const t=setInterval(async()=>{try{const e=await(await fetch("/api/subida")).json();if(e.corriendo)return;clearInterval(t);
   if(e.codigo===0){es.innerHTML="";const b=document.createElement("button");b.className="btn p";b.textContent="Recargar para ver la toma";b.onclick=()=>location.reload();es.append((e.cola.slice(-1)[0]||"Toma agregada")+" ",b);es.classList.add("on")}
   else msg("✗ "+n+": "+(e.cola.slice(-1)[0]||"falló la transcripción"))}catch{}},1500)}
 async function lote(destino,files){cerrar();for(const f of files)await subir(destino,f)}
 ov.querySelectorAll(".z").forEach(z=>{const d=z.dataset.d,inp=z.querySelector("input");
  z.addEventListener("dragover",e=>{e.preventDefault();z.classList.add("hot")});z.addEventListener("dragleave",()=>z.classList.remove("hot"));
  z.addEventListener("drop",e=>{e.preventDefault();lote(d,[...e.dataTransfer.files])});
  z.onclick=ev=>{if(ev.target!==inp)inp.click()};inp.onchange=()=>{lote(d,[...inp.files]);inp.value=""}});
 document.addEventListener("paste",e=>{if(["INPUT","TEXTAREA"].includes(document.activeElement?.tagName))return;const f=[...(e.clipboardData?.files||[])].find(x=>x.type.startsWith("image/"));
  if(!f)return;e.preventDefault();const ext=f.type=="image/jpeg"?".jpg":f.type=="image/webp"?".webp":".png";lote("recurso",[new File([f],"captura-"+new Date().toISOString().slice(0,19).replace(/[:T]/g,"-")+ext,{type:f.type})])});
})();
