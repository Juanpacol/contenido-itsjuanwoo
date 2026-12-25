const PREV={sub:()=>CL(1).start+4,base:()=>CL(1).start+4,title:()=>(TITLES[1]||TITLES[0]||{a:0.3}).a,stk:()=>(TITLES[1]||TITLES[0]||{a:0.3}).a,pal:()=>(TITLES[1]||TITLES[0]||{a:0.3}).a,trans:()=>CL(1).start-1.3,face:()=>CL(1).start+1,color:()=>CL(1).start+1,cv:()=>(CVW[2]||CVW[0]||{a:null}).a,logos:()=>null,sfx:()=>null};
function preview(k,name){const f=PREV[k];const t=f?f():null;lastCap=lastTtl=lastCv="";if(t!=null){seek(t);play()}else frame(true);
 const b=$("#badge");b.textContent="Viendo: "+name;b.style.opacity=1;clearTimeout(b._t);b._t=setTimeout(()=>b.style.opacity=0,2200)}
const FUENTES={sub:{entorno:["Inter","Instrument Serif"],minimal:["Inter"],"tech-bold":["Inter"],"una-palabra":["Inter"]},title:{"kicker-serif":["Inter","Instrument Serif"],"paso-serif":["Inter","Yellowtail","Instrument Serif"],nota:["Instrument Serif"],"hw-title":["Brush Script"]},cv:{"notas-campo":["Instrument Serif","JetBrains Mono"]},cta:{"cta-visor":["JetBrains Mono","Instrument Serif"]}};
const BASEF={pop:"Archivo Black",clean:"Inter",bold:"Arial Black",impacto:"Impact"};
function fuentesUsadas(){const f=new Set();const add=a=>(a||[]).forEach(x=>f.add(x));
 add(FUENTES.sub[st.sub]||[BASEF[st.base]]);add(FUENTES.title[st.title]||["Archivo Black","Instrument Serif"]);add(FUENTES.cv[st.cv]);add(FUENTES.cta[st.cta]||(st.cta=="cta-comentario"?["Inter","JetBrains Mono"]:[]));return [...f]}
const eventosSonido=()=>eventosTodos().filter(([t,k])=>!sonidoQuitado(t,k));
function eventosTodos(){const e=[];const on=k=>st.sfx.includes(k);
 if(on("whoosh")&&!esPantalla())TRANS.forEach(t=>e.push([t,"whoosh"]));
 TITLES.forEach(T=>{if(T.hook){if(on("impacto"))e.push([T.a,"impacto"])}else if(on("pop"))e.push([T.a,"pop"])});
 TITLES.forEach(T=>{if(!T.cta&&on("campanita"))e.push([T.a,"campanita"])});
 CVW.forEach((w,i)=>{if(on("pop"))e.push([w.a,"pop"]);if(on("cristal"))e.push([w.a,"cristal"]);if(on("ding")&&(w.k=="proyectos"||w.k=="viñetas"))e.push([w.a,"ding"]);if(i==0&&on("subida"))e.push([w.a-1.2,"subida"])});
 if(on("teclado")&&st.cta=="cta-comentario"){const T=TITLES.find(x=>x.cta);if(T)for(let i=0;i<String(T.ac||"CV").length;i++)e.push([T.tType+i*0.14,"teclado"])}
 if(st.cta=="cta-negro"){const T=TITLES.find(x=>x.cta);if(T){e.push([T.a,"campanita"]);e.push([T.a+0.35,"cristal"])}}
 if(on("tarjeta")&&(st.tarj=="evidencia"||st.tarj=="collage"))CARDS.forEach(c=>e.push([c.a,"tarjeta"]));
 if(esPantalla())ccMom().forEach(m=>(pieza("trans",st.trans).sonidos||[]).forEach(([d,k])=>{if(on(k))e.push([m+d,k])}));else if(on("gota"))CLIPS.slice(1).forEach(c=>{if(!quitada(c.start))e.push([c.start,"gota"])});
 if(st.title=="apilado"&&on("click-palabra")){const H=TITLES.find(x=>x.hook);if(H)WORDS.filter(w=>w[0]>=H.a-0.05&&w[0]<H.b).forEach(w=>e.push([w[0],"click-palabra"]))}
 if(st.logos=="si"&&on("click"))WORDS.forEach(w=>{if(LOGO[clean(w[2]).toLowerCase()])e.push([w[0],"click"])});
 return e.sort((a,b)=>a[0]-b[0])}
const mmss=t=>Math.floor(t/60)+":"+(t%60).toFixed(1).padStart(4,"0");
function revisarMezcla(){const was=playing,g0=G;if(was)pause();const R={col:[],fonts:[],snd:[]};
 const solapa=(a,b)=>{const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);return w>3&&h>3&&w*h>0.04*Math.min(a.width*a.height,b.width*b.height)};
 let cur=null;
 for(let t=0.25;t<TOTAL;t+=0.25){G=t;lastCap=lastTtl=lastCv="";frame(true);
  const bs=[];const add=(n,el)=>{const b=el.getBoundingClientRect();if(b.width>2&&b.height>2)bs.push([n,b])};
  const c=$("#cap").firstElementChild;if(c)add("subtítulo",c);[...$("#ttl").children].forEach(el=>add("título",el));const l=$("#logo").firstElementChild;if(l)add("logo",l);
  let hit=null;for(let i=0;i<bs.length&&!hit;i++)for(let j=i+1;j<bs.length;j++)if(bs[i][0]!=bs[j][0]&&solapa(bs[i][1],bs[j][1])){hit=bs[i][0]+" y "+bs[j][0];break}
  if(hit){if(cur&&cur.txt==hit&&t-cur.b<=0.3)cur.b=t;else{cur={a:t,b:t,txt:hit};R.col.push(cur)}}}
 const F=fuentesUsadas(),cur2=F.filter(x=>["Yellowtail","Brush Script","Instrument Serif"].includes(x));
 if(F.length>3)R.fonts.push(`Usas ${F.length} familias de letra (${F.join(", ")}). Más de 3 se ve desordenado: cambia el subtítulo, el título o el efecto del CV para repetir familias.`);
 if(cur2.length>1)R.fonts.push(`Mezclas ${cur2.length} letras cursivas (${cur2.join(" + ")}). Deja una sola.`);
 const ev=eventosSonido();
 for(let i=0;i<ev.length;i++){const w10=ev.filter(x=>x[0]>=ev[i][0]&&x[0]<ev[i][0]+10);if(w10.length>6&&!R.snd.some(x=>x.t==ev[i][0]))R.snd.push({t:ev[i][0],m:`${w10.length} sonidos entre ${mmss(ev[i][0])} y ${mmss(ev[i][0]+10)}. Quita alguno en la pestaña Sonido.`});
  const w1=ev.filter(x=>x[0]>=ev[i][0]&&x[0]<ev[i][0]+1),k=new Set(w1.map(x=>x[1]));if(k.size>=3&&!R.snd.some(x=>Math.abs(x.t-ev[i][0])<1))R.snd.push({t:ev[i][0],m:`${[...k].join(", ")} suenan juntos en ${mmss(ev[i][0])}.`})}
 G=g0;lastCap=lastTtl=lastCv=lastLogo="";$("#cap").innerHTML="";$("#ttl").innerHTML="";$("#logo").innerHTML="";seek(g0);if(was)play();return R}
function summary(){const n=(k,id)=>(OPT[k].find(x=>x[0]==id)||[,id])[1];return [`Subtítulos: ${n("sub",st.sub)} · estilo base ${n("base",st.base)} · altura ${st.subY}px`,`Títulos: ${n("title",st.title)} · altura ${st.titleY}px · stickers: ${n("stk",st.stk)}`,`Transición: ${n("trans",st.trans)}`,`Efectos en cara: ${st.face.map(x=>n("face",x)).join(", ")||"ninguno"}`,`Efecto en CV: ${n("cv",st.cv)}`,`Color: ${n("color",st.color)}`,`Receta: ${st.receta||"ninguna"}`,`Cierre: ${n("cta",st.cta)}`,`Paleta: ${n("pal",st.pal)}`,`Logos: ${n("logos",st.logos)}`,`Sonidos: ${st.sfx.map(x=>n("sfx",x)+" ("+sfxFile(x)+")").join(", ")||"ninguno"}`,`Gancho: ${st.texts.hookM} / ${st.texts.hookA}`,`Clip 02: ${st.texts.t2k} · ${st.texts.t2m} ${st.texts.t2a}`,`Clip 03: ${st.texts.t3k} · ${st.texts.t3m} ${st.texts.t3a}`,`Textos de subtítulos editados: ${Object.keys(st.clipText).length?"sí":"no"}`,`Avisos de zona: ${ZW.length}`].join("\n")}
async function save(){try{const r=await fetch("/api/save",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...st,summary:summary(),saved:(SAVEDTS=new Date().toISOString())})});if(!r.ok)throw 0;$("#save").textContent="✓ Guardado";$("#sv")&&($("#sv").textContent="✓ Guardado en estudio-seleccion.json");setTimeout(()=>$("#save").textContent="Guardar para Claude",1800)}catch(e){alert("Abre el estudio desde http://127.0.0.1:4323 para poder guardar.")}}
$("#save").onclick=save;
$("#undo").onclick=()=>{if(hi>0){hi--;st=JSON.parse(hist[hi]);localStorage.setItem("estudio3",hist[hi]);rebuild();renderPanel();lastCap=lastTtl=lastCv="";frame(true)}};
$("#redo").onclick=()=>{if(hi<hist.length-1){hi++;st=JSON.parse(hist[hi]);localStorage.setItem("estudio3",hist[hi]);rebuild();renderPanel();lastCap=lastTtl=lastCv="";frame(true)}};
