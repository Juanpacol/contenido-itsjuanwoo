const S=0.3; // escala 1080 -> 324
let D,CLIPS,WORDS,TOTAL;
// CL(i): el clip i, o un clip vacío fuera del video si no existe (videos de toma única o con menos de 4 clips)
// Subtítulos conectados al laboratorio: tipografía y color vienen de los valores del catálogo (famS, pesoS, estS, colS); 0 o vacío = lo que cada estilo ya hacía
const fS=(peso,px)=>`${TL().estS?TL().estS+" ":""}${TL().pesoS||peso} ${(Number(px)*(TL().escS||1)).toFixed(1)}px '${TL().famS}',system-ui,sans-serif`,cS=()=>TL().colS?`color:${TL().colS};`:"";
const CL=i=>CLIPS[i]||{id:"(sin clip)",start:TOTAL+1,dur:0,src:""};
const DEF={sub:"tech-bold",base:"pop",subY:1150,subN:null,subEsc:1,subCentro:null,titEsc:1,titCentro:null,title:"kicker-serif",titleY:300,trans:"corte-limpio",face:["push-in"],cv:"resaltado-colores",color:"natural",stk:"ninguno",pal:"hibrida",cta:"cta-visor",tarj:"ninguna",sfx:["whoosh"],sfxMap:{},logos:"si",
 recurso:["tarjeta-recurso","contador-seccion","etiquetas-recurso"],texts:{hookM:"TU HOJA DE VIDA",hookA:"para conseguir entrevistas",t2k:"TIP #1",t2m:"SIN FORMATO",t2a:"Canva",t3k:"ASÍ SE VE",t3m:"UN CV",t3a:"optimizado"},clipText:{},graficos:[],tipoClip:{},tlfRol:{}};
// Catálogo y valores por defecto de las piezas: viven en catalogo.json (se lee una vez, de forma síncrona, antes de todo lo demás)
const CAT=(()=>{const x=new XMLHttpRequest();x.open("GET","/_estudio/catalogo.json",false);x.send();return JSON.parse(x.responseText)})();
// Mis estilos: variantes que Juan Pablo eligió en el laboratorio (tools/laboratorio). Opcional; si no hay archivo, no pasa nada.
// Mis recetas: estilos completos de videos terminados (tools/receta_propia.py). Opcional; si no hay archivo, no pasa nada.
const RP=(()=>{try{const x=new XMLHttpRequest();x.open("GET","/_estudio/recetas-propias.json",false);x.send();return x.status==200?JSON.parse(x.responseText):[]}catch(e){return[]}})();
const EP=(()=>{try{const x=new XMLHttpRequest();x.open("GET","/_estudio/estilos-propios.json",false);x.send();return x.status==200?JSON.parse(x.responseText):[]}catch(e){return[]}})();
const TLF0=CAT.valores;
const pieza=(c,id)=>(CAT.piezas[c]||[]).find(p=>p.id==id);
const esPantalla=()=>!!(pieza("trans",st.trans)||{}).pantalla;
// Piezas que dibujan algo propio: cada archivo piezas-*.js registra aquí su función por id
const PIEZAS={sub:{},title:{},trans:{}};
// Qué guarda st cuando una categoría de una receta vale null (apagada). Igual que NULO en tools/receta_esquema.py.
const NULO={sub:"ninguno",title:"ninguno",trans:"corte-limpio",face:[],cv:"ninguno",cta:"ninguno",tarj:"ninguna",stk:"ninguno",sfx:[]};
const normalizarPiezas=P=>{const o=structuredClone(P);for(const k in NULO)if(o[k]===null)o[k]=structuredClone(NULO[k]);return o};
// Tipo de cada clip: lo marca el selector del Estudio (st.tipoClip); sin marca, el tipo del clip en estudio-data.json. Los de pantalla no reciben efectos de cara.
const tipoClip=c=>(st.tipoClip&&st.tipoClip[c.id])||(c.tipo=="pantalla"?"pantalla":"cara");
// Colores por rol de la paleta del video (variables CSS que applyPal fija en #st) y tiempos relativos ya resueltos a segundos (los llena rebuild)
const ROL_VAR={acento:"--kw",fondo:"--card",texto:"--cardT",tinta:"--deep"};
let TREL={};
const colRol=()=>{const r=st.tlfRol||{},el=document.getElementById("st"),o={};if(!el||!Object.keys(r).length)return o;const cs=getComputedStyle(el);for(const k in r){const x=cs.getPropertyValue(ROL_VAR[r[k]]||"").trim();if(x)o[k]=x}return o};
// Prioridad: valores del catálogo < color por rol < tiempos de la receta < lo ajustado a mano (st.tlf)
const TL=()=>Object.assign({},TLF0,colRol(),TREL,st.tlf||{});
const _cv=document.createElement("canvas").getContext("2d");
// tamaño de letra para que el texto más largo mida "frac" del ancho de la pantalla (324 px), medido con la fuente real
function ajusteAncho(lineas,peso,frac,esp,fam){_cv.font=`${peso} 100px ${fam||"Inter"}`;const w=Math.max(...lineas.map(l=>_cv.measureText(l).width+esp*100*l.length),1);return 324*frac/(w/100)}
// Transiciones quitadas una por una (st.sinTrans): se anclan al clip y a lo que va corrido dentro de él, no al segundo del video.
const claveTrans=t=>{const c=CLIPS[clipAt(t)];return c.id+"@"+(t-c.start).toFixed(1)},quitada=t=>(st.sinTrans||[]).includes(claveTrans(t));
// Efectos de sonido quitados uno por uno (st.sinSonidos): mismo anclaje que las transiciones, más el nombre del sonido.
const claveSonido=(t,k)=>claveTrans(t)+"|"+k,sonidoQuitado=(t,k)=>(st.sinSonidos||[]).includes(claveSonido(t,k));
// al reproducir, el sonido se pide cerca de su segundo, no exactamente en él
const sonidoQuitadoAhora=k=>(st.sinSonidos||[]).some(x=>{const [ancla,n]=x.split("|"),[id,d]=ancla.split("@"),c=CLIPS.find(c=>c.id==id);return n==k&&c&&Math.abs(c.start+ +d-G)<.4});
function ccTodas(){const m=TL().momentos;return m&&m.length?m:CLIPS.slice(1).filter((c,i)=>!(st.cta=="cta-negro"&&i==CLIPS.length-2)).map(c=>c.start)}
function ccMom(){return ccTodas().filter(t=>!quitada(t))}
// Justo después de una pantalla (0.35 s): progreso 0→1 del "asentamiento" del video, para que la salida no sea un salto seco.
function ccPost(t){if(!esPantalla()||!TL().csal)return null;const d=TL().dur;const m=ccMom().find(m=>t>=m+d&&t<m+d+0.35);return m==null?null:(t-m-d)/0.35}
function ccAt(t){if(!esPantalla())return null;const d=TL().dur;return ccMom().find(m=>t>=m&&t<m+d)??null}
let st=JSON.parse(localStorage.getItem("estudio3")||"null")||structuredClone(DEF);for(const k in DEF)if(st[k]===undefined)st[k]=structuredClone(DEF[k]);
let hist=[JSON.stringify(st)],hi=0;
let MZRES=null;
function commit(){MZRES=null;hist=hist.slice(0,hi+1);hist.push(JSON.stringify(st));hi=hist.length-1;localStorage.setItem("estudio3",JSON.stringify(st));autosave();rebuild();renderPanel();}
let _as=0,SAVEDTS=null;fetch("/estudio-seleccion.json").then(r=>r.ok?r.json():null).then(j=>{SAVEDTS=j&&j.saved||null}).catch(()=>{});
function avisoViejo(){if(document.getElementById("viejo"))return;const d=document.createElement("div");d.id="viejo";d.style.cssText="position:fixed;top:0;left:0;right:0;z-index:99;background:#7a1f1f;color:#fff;padding:10px;text-align:center;font:600 14px Inter,sans-serif";d.textContent="Otra pestaña guardó cambios más nuevos. Esta pestaña NO está guardando. Recarga con Cmd+Shift+R.";document.body.appendChild(d)}
function autosave(){clearTimeout(_as);_as=setTimeout(async()=>{try{const j=await fetch("/estudio-seleccion.json").then(r=>r.ok?r.json():null).catch(()=>null);if(j&&j.saved&&SAVEDTS&&j.saved!==SAVEDTS){avisoViejo();return}const ts=new Date().toISOString();const r=await fetch("/api/save",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...st,saved:ts,auto:true})});if(r.ok)SAVEDTS=ts}catch(e){}},700)}
const $=s=>document.querySelector(s),v=$("#v");
