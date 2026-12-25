const OPT=Object.fromEntries(Object.entries(CAT.piezas).map(([k,l])=>[k,l.map(p=>[p.id,p.nombre,p.desc,...("extra" in p?[p.extra]:[])])]));
const REG={encabezado:[.02,.095],resumen:[.095,.19],"técnicas":[.185,.32],certificaciones:[.32,.385],experiencia:[.40,.53],"viñetas":[.43,.53],proyectos:[.62,.86]};
let CVW=[],TITLES=[],MARKS=[],TRANS=[],TRANS_TODAS=[],CWI=Infinity,GRAFS=[],GRAFS_ERR=[];
let C2=null,C4=null;
function rolCV(){const i=CLIPS.findIndex(c=>c.tipo=="cv");if(i>=0)return i;return CLIPS.findIndex(c=>new Set(D.words.filter(w=>w[0]>=c.start&&w[0]<c.start+c.dur).map(w=>w[2].toLowerCase().replace(/[^a-záéíóúñ]/g,"")).filter(k=>REG[k])).size>=3)}
function clipAt(t){for(let i=CLIPS.length-1;i>=0;i--)if(t>=CLIPS[i].start)return i;return 0}
const LOGO={claude:"claude",anthropic:"anthropic",aws:"aws",amazon:"aws",google:"googlecloud",cloud:"googlecloud",linkedin:"linkedin",github:"github",docker:"docker",python:"python",fastapi:"fastapi",rust:"rust",react:"react",vercel:"vercel",postgresql:"postgresql",langchain:"langchain",ollama:"ollama",typescript:"typescript",figma:"figma",instagram:"instagram",tiktok:"tiktok"};
fetch("tarjetas.json").then(r=>r.json()).then(x=>{TARJ=x;CARDKEY=""}).catch(()=>{});
let RECETAS=[];fetch("recetas.json").then(r=>r.json()).then(x=>{RECETAS=x;renderPanel()}).catch(()=>{});
// Al aplicar una receta completa, lo que ella no declara vuelve al valor base (DEF) y se limpian los ajustes finos (tlf): así no se hereda lo de la receta anterior.
const ESTILO_KS=["sub","base","title","trans","face","cv","color","stk","cta","tarj","sfx","recurso","pal","logos","subY","titleY","subN","subEsc","subCentro","titEsc","titCentro"];
function reiniciarEstilo(P_,r){ESTILO_KS.forEach(k=>{if(P_[k]===undefined)st[k]=structuredClone(DEF[k])});if(P_.tlf===undefined)st.tlf={};st.sfxMap={};st.tlfRol=structuredClone((r&&r.colores)||{});st.tiempos=structuredClone((r&&r.tiempos)||null)}
// parámetros medidos del subtítulo (receta.parametros.sub): palabras por subtítulo, alto de la caja a 1080 de ancho y centro vertical (0-1). La escala sale de dividir el alto pedido por el alto calibrado de la pieza elegida.
function aplicarParametros(r){const pt=(r.parametros||{}).title;if(pt){st.titCentro=pt.centro==null?null:pt.centro;const rf=(((CAT.piezas||{}).title||[]).find(p=>p.id==st.title)||{}).calibracion;st.titEsc=pt.alto_px&&rf&&rf.alto_linea_px?+(pt.alto_px/rf.alto_linea_px).toFixed(3):1}
 const ps=(r.parametros||{}).sub;if(!ps)return;st.subN=ps.palabras==null?null:ps.palabras;st.subCentro=ps.centro==null?null:ps.centro;const ref=(((CAT.piezas||{}).sub||[]).find(p=>p.id==st.sub)||{}).calibracion;st.subEsc=ps.alto_px&&ref&&ref.alto_px?+(ps.alto_px/ref.alto_px).toFixed(3):1}
function aplicarReceta(r,solo){const P_=normalizarPiezas(r.piezas);if(!solo)reiniciarEstilo(P_,r);if(!solo)aplicarParametros(r);const ks=solo?[solo]:Object.keys(P_);ks.forEach(k=>{if(P_[k]!==undefined)st[k]=structuredClone(P_[k])});if(ks.includes("sfx")&&r.sfxMap)st.sfxMap=structuredClone(r.sfxMap);st.receta=solo?st.receta:r.id;commit();lastCap=lastTtl=lastCv="";seek(solo=="cv"?(CVW[2]||CVW[0]).a:solo=="trans"?CL(1).start-1.3:0.3);play()}
let PREF={ocultos:[],favoritos:[]},verOcultos=false;
fetch("/api/prefs").then(r=>r.json()).then(p=>{PREF={ocultos:[],favoritos:[],...p};renderPanel()}).catch(()=>{});
function savePrefs(){fetch("/api/prefs",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(PREF)}).catch(()=>{})}
function togglePref(list,id){PREF[list]=PREF[list].includes(id)?PREF[list].filter(x=>x!=id):[...PREF[list],id];if(list=="ocultos")PREF.favoritos=PREF.favoritos.filter(x=>x!=id);if(list=="favoritos")PREF.ocultos=PREF.ocultos.filter(x=>x!=id);savePrefs();renderPanel()}
let TARJ=[],CARDS=[],CARDKEY="",lastCards="",lastPh=-1,PAL=null,typing=false,AC=null,lastS={};
const SFXF=CAT.sonidos,SB={};let SFXLIB=[];fetch("assets/sfx/index.json").then(r=>r.json()).then(x=>SFXLIB=x).catch(()=>{});
const sfxFile=k=>(st.sfxMap&&st.sfxMap[k])||SFXF[k];
function playFile(f){AC=AC||new AudioContext();fetch("assets/sfx/"+f).then(r=>r.arrayBuffer()).then(a=>AC.decodeAudioData(a)).then(b=>{const n=AC.createBufferSource();n.buffer=b;n.connect(AC.destination);n.start()})}
function sfx(k){if(!st.sfx.includes(k)||v.muted||sonidoQuitadoAhora(k))return;const now=performance.now();if(now-(lastS[k]||0)<(k=="teclado"?60:250))return;lastS[k]=now;
 AC=AC||new AudioContext();const go=b=>{const n=AC.createBufferSource(),g=AC.createGain();g.gain.value=k=="teclado"?.5:.8;n.buffer=b;n.connect(g);g.connect(AC.destination);n.start()};
 const f=sfxFile(k);if(SB[f])return go(SB[f]);fetch(`assets/sfx/${f}`).then(r=>r.arrayBuffer()).then(a=>AC.decodeAudioData(a)).then(b=>{SB[f]=b;go(b)}).catch(()=>{})}
function applyPal(){const r=PAL&&PAL.roles,x=$("#st").style,set=(k,v)=>x.setProperty(k,v);
 if(!r||st.pal=="marca"){set("--kw","#FFE14D");set("--acc","#E11D2E");set("--pill","#E11D2E");set("--card","#1c1c1c");set("--cardT","#fff");set("--deep","#111");return}
 set("--kw",r.palabra_clave);set("--acc",st.pal=="entorno"?r.acento_calido:r.firma);set("--pill",st.pal=="entorno"?r.acento_profundo:r.firma);
 set("--card",r.tarjeta);set("--cardT",r.texto_oscuro);set("--deep",r.acento_profundo)}
function rebuild(){applyPal();
 // palabras (texto editado por clip)
 WORDS=[];CLIPS.forEach(c=>{const ws=D.words.filter(w=>w[0]>=c.start&&w[0]<c.start+c.dur);const ed=st.clipText[c.id];
  if(ed&&ed.trim()){const nw=ed.trim().split(/\s+/);const a=ws[0][0],b=ws[ws.length-1][1],L=nw.map(x=>x.length+1),T=L.reduce((x,y)=>x+y,0);let t=a;nw.forEach((x,k)=>{const d=(b-a)*L[k]/T;WORDS.push([t,t+d,x]);t+=d})}else WORDS.push(...ws.map(w=>[...w]))});
 // Roles de clip: el clip de CV es el marcado con tipo:"cv" en estudio-data.json o el que dice ≥3 secciones de un CV; el de antes es "tarjetas" y el de después es el cierre. Sin clip de CV no hay piezas de CV, ni títulos 2 y 3, ni cierre de CV.
 const VACIO={start:TOTAL+1,dur:0},ICV=rolCV(),c2=ICV>0?CLIPS[ICV-1]:VACIO,c3=ICV>=0?CLIPS[ICV]:VACIO;C2=c2;C4=ICV>=0&&CLIPS[ICV+1]||VACIO;/* videos con menos de 4 clips (toma única, listas…): los clips que faltan quedan fuera del video y no rompen el armado */CVW=[];const ks=[];WORDS.forEach(w=>{if(w[0]<c3.start||w[0]>=c3.start+c3.dur)return;const k=w[2].toLowerCase().replace(/[^a-záéíóúñ]/g,"");if(REG[k]&&!ks.find(x=>x.k==k))ks.push({k,t:w[0]})});
 if(ICV>=0){CVW.push({a:c3.start+3.2,b:ks.length?ks[0].t:c3.start+8,reg:[0,1]});ks.forEach((x,i)=>CVW.push({a:x.t,b:i+1<ks.length?ks[i+1].t:c3.start+c3.dur-0.3,reg:REG[x.k],k:x.k}))}
 if(st.cv=="ninguno")CVW=[];  // receta con el CV apagado: no hay piezas de CV
 if((st.cv=="zoom-alterna"||st.cv=="zoom-combo"||st.cv=="difuminado-alterna")){const all=CVW.slice(),out=[];all.forEach((w,i)=>{const d=i==0?2.6:3.0,b=Math.min(w.b,w.a+d);if(b-w.a>0.8)out.push({...w,b})});CVW=out}
 // Sin clip de CV y con el gancho sin editar (aún el texto de ejemplo del video del CV), el gancho sale de las primeras palabras de este video.
 const HB=Math.max(0.8,Math.min(4.6,TOTAL-0.3)),/* el gancho dura 4,6 s como máximo y nunca pasa del final del video */hw=WORDS.filter(w=>w[0]<HB).slice(0,7).map(w=>w[2].replace(/[¿?¡!,.;:]/g,"")).filter(Boolean),sinEditar=st.texts.hookM===DEF.texts.hookM&&st.texts.hookA===DEF.texts.hookA,GM=ICV<0&&sinEditar&&hw.length>=3?hw.slice(0,3).join(" ").toUpperCase():st.texts.hookM,GA=ICV<0&&sinEditar&&hw.length>=3?hw.slice(3).join(" "):st.texts.hookA;
 TITLES=[{a:0.3,b:HB,k:"",m:GM,ac:GA,hook:1}].concat(ICV<0?[]:[{a:c2.start+0.3,b:c2.start+3.6,k:st.texts.t2k,m:st.texts.t2m,ac:st.texts.t2a},{a:c3.start+0.2,b:c3.start+3.1,k:st.texts.t3k,m:st.texts.t3m,ac:st.texts.t3a}]);
  if(ICV>=0&&st.title=="paso-serif"){TITLES[1].b=c3.start;TITLES[2].b=(CVW[0]||{a:c3.start+3}).a}
 CWI=Infinity;if(ICV>=0&&st.cta!="ninguno"){const c4=C4,W4=WORDS.filter(w=>w[0]>=c4.start),nz=w=>w[2].toLowerCase().replace(/[^a-záéíóúñ]/g,""),ac0=(st.texts.ctaA||"CV").toLowerCase(),cw=W4.find(w=>/^coment/.test(nz(w))),kw=W4.find(w=>w[0]>=(cw?cw[0]:0)&&(nz(w)===ac0||nz(w)==="cb"||nz(w)==="cv")),sw=W4.find(w=>w[0]>=(kw?kw[0]:0)&&/^env/.test(nz(w))),sync=st.cta=="cta-comentario"&&cw,ta=st.cta=="cta-firma"?c4.start+c4.dur-1.7:st.cta=="cta-negro"?c4.start+c4.dur-2.5:sync?Math.max(c4.start,cw[0]-0.15):c4.start+0.5,tt=kw?kw[0]:ta+0.5;
 CWI=sync?WORDS.indexOf(cw):Infinity;TITLES.push({a:ta,b:c4.start+c4.dur,k:"cta",m:st.texts.ctaM||"¿QUIERES EL TEMPLATE?",ac:st.texts.ctaA||"CV",cta:1,tType:tt,tSend:sw?sw[0]:tt+1.0});if(st.title=="paso-serif")TITLES[2].b=ta}
 TITLES=TITLES.filter(x=>x.a<TOTAL);  // quita los títulos de clips que no existen
 const GH=TITLES.find(x=>x.hook)||{a:0.3,b:4.6};  // el gancho es el ancla de los tiempos de la receta
 if(st.title=="ninguno")TITLES=TITLES.filter(x=>x.cta);  // receta con títulos apagados: solo queda el cierre
 TRANS_TODAS=CLIPS.slice(1).map(c=>c.start).concat(CVW.length?((st.cv=="zoom-alterna"||st.cv=="zoom-combo"||st.cv=="difuminado-alterna")?CVW.flatMap(w=>[w.a,w.b]):[CVW[0].a,c3.start+c3.dur-0.3]):[]);
 TRANS=TRANS_TODAS.filter(t=>!quitada(t));
 // Gráficos colocados (st.graficos): cada uno se ancla a un clip y a una palabra (no a segundos) y aquí se resuelve a [a, b) del video final.
 GRAFS=[];GRAFS_ERR=[];(st.graficos||[]).forEach(g=>{const an=g.ancla||{},c=CLIPS.find(x=>x.id===an.clip||x.id.startsWith(an.clip+"-")),nz=t=>String(t).toLowerCase().replace(/[^a-záéíóúñ0-9]/g,"");
  const ws=c?WORDS.filter(w=>w[0]>=c.start&&w[0]<c.start+c.dur&&nz(w[2])===nz(an.palabra)):[],w=ws[an.ocurrencia|0];
  if(!w){GRAFS_ERR.push({id:g.id,error:c?"la palabra ancla no está en ese clip":"el clip ancla no existe"});return}
  const a=Math.max(0,w[0]+(an.desfase||0)),b=Math.min(TOTAL,a+(g.dur||2));GRAFS.push({id:g.id,grafico:g.grafico,modo:g.modo||"pantalla",...(g.desplazar?{desplazar:g.desplazar}:{}),clip:c.id,a:+a.toFixed(3),b:+b.toFixed(3)})});
 // Tiempos de la receta (st.tiempos): anclas relativas al contenido, resueltas a segundos en TREL (TL() las mezcla como escini y momentos)
 Object.keys(TREL).forEach(k=>delete TREL[k]);
 {const T_=st.tiempos||{},nz=t=>String(t).toLowerCase().replace(/[^a-záéíóúñ0-9]/g,""),aviso=(id,error)=>GRAFS_ERR.push({id:"tiempos."+id,error}),
  frase=(clip,pal)=>{const c=CLIPS.find(x=>x.id===clip||x.id.startsWith(clip+"-"));if(!c)return[null,"el clip ancla no existe"];const w=WORDS.find(w=>w[0]>=c.start&&w[0]<c.start+c.dur&&nz(w[2])===nz(pal));return w?[w[0]]:[null,"la palabra ancla no está en ese clip"]};
  if(T_.escini){const e=T_.escini;let t0=null;if(e.ancla=="gancho_inicio")t0=GH.a;else if(e.ancla=="gancho_fin")t0=GH.b;else{const [x,er]=frase(e.clip,e.palabra);if(x==null)aviso("escini",er);else t0=x}if(t0!=null)TREL.escini=+(t0+(e.desfase_s||0)).toFixed(3)}
  const mo=T_.momentos;if(mo){if(mo.cada_n_planos>=1){const N=mo.cada_n_planos;TREL.momentos=CLIPS.slice(1).filter((c,i)=>i%N==N-1).map(c=>c.start)}
   else if(Array.isArray(mo.frases)){const L=[];mo.frases.forEach(f=>{const [x,er]=frase(f.clip,f.palabra);if(x==null)aviso("momentos",er);else L.push(+x.toFixed(3))});if(L.length)TREL.momentos=L}}}
 MARKS=[...new Set([0,...CLIPS.map(c=>c.start),...TITLES.map(t=>t.a),...CVW.map(w=>w.a)])].sort((a,b)=>a-b);
 $("#v").style.filter=OPT.color.find(x=>x[0]==st.color)[3];drawTL();checkZone()}
// recortes de persona (tools/recorte.py): ventanas con PNG transparentes para que el texto pase detrás; si no hay carpeta, no pasa nada
let REC=[],lastRec="";fetch("recortes/index.json").then(r=>r.ok?r.json():[]).then(x=>{REC=x;REC.forEach(w=>{w.img=[];for(let k=1;k<=w.n;k++){const im=new Image();im.src=`${w.dir}/${String(k).padStart(4,"0")}.png`;w.img.push(im)}})}).catch(()=>{});
// Lista de recursos: datos opcionales del video (recursos.json, de tools/plantillas/marcas.py --recursos). Sin archivo, no se dibuja nada.
let RECS=null,lastRecurso="";fetch("recursos.json").then(r=>r.ok?r.json():null).then(x=>{RECS=x;lastRecurso=""}).catch(()=>{});
