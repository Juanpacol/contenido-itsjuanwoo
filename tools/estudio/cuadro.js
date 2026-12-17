// ---------- cuadro ----------
let lastTA=null,lastLogo="",lastCap="",lastTtl="",lastCv="";
function frame(force){const t=G;
 // transición en cambios cara/CV
 if(playing&&!force){for(const x of TRANS)if(lastG<x&&t>=x&&Math.abs(x-CLIPS[clipAt(x)].start)>0.01)fireTrans()}if(playing&&!force&&CVW.length&&lastG<CVW[0].a-1.2&&t>=CVW[0].a-1.2)sfx("subida");lastG=t;
 // CV
 const w=CVW.find(w=>t>=w.a&&t<w.b),cvw=$("#cvw"),img=$("#cvi"),dim=$("#dim");
 const intro=st.cv.startsWith("split")&&w&&w===CVW[0],sp=(st.cv=="split-abajo"||st.cv=="split-difuminado")&&!intro,sb=st.cv=="split-difuminado",cmb=st.cv=="zoom-combo",fd=st.cv=="fondo-difuminado"||st.cv=="difuminado-alterna"||cmb||intro,nc=st.cv=="notas-campo";$("#fnw").style.display=w&&nc?"block":"none";img.style.visibility=nc?"hidden":"visible";
 if(w&&nc){const key2="fn"+w.a;if($("#fnw").dataset.k!==key2){$("#fnw").dataset.k=key2;const i=CVW.indexOf(w),[a,b]=w.reg,H=11/8.5*1275,y0=Math.round(a*H),y1=Math.round(b*H);const nom=(w.k||"tu hoja de vida");const TT={encabezado:["Quién eres,","en una línea"],resumen:["Tu resumen,","en 3 líneas"],"técnicas":["Tus","herramientas"],certificaciones:["Lo que","certificas"],experiencia:["Lo que","lograste"],"viñetas":["Verbo + qué +","resultado"],proyectos:["Proyectos","con métricas"],todo:["Así se ve","completa"]}[w.k||"todo"]||[nom,""];
  $("#fnw").innerHTML=`<div class="lab"><span>0${i+1} · ${nom}</span><span>notas de campo</span></div><h2 style="animation:rise .35s both">${TT[0]} <i>${TT[1]}</i></h2><div style="height:${Math.min(260,Math.max(90,(y1-y0)/1275*276*1.15+16))}px;background:url(assets/cv_color_tapado.png) no-repeat;background-size:${276*(w.reg[1]-w.reg[0]>.9?1:1.15)}px auto;background-position:center -${(w.reg[1]-w.reg[0]>.9?0:Math.max(0,y0/1275*276*1.15-14))}px;border:1px solid #1d1d1d22;box-shadow:0 6px 18px #0001;animation:rise .4s .1s both"></div><div class="pie"><span>fig. ${i+1} — ${nom}</span><span>t+${(w.a-CLIPS[2].start).toFixed(2)}s</span></div>`}}cvw.style.display=w?"block":"none";cvw.style.clipPath=sp?"inset(50% 0 0 0)":"none";cvw.style.background=sb?"linear-gradient(rgba(10,10,10,.25),#0a0a0a 85%)":fd?"transparent":"#0a0a0a";cvw.style.backdropFilter=sb?"blur(16px) brightness(.7)":"none";v.style.filter=(OPT.color.find(x=>x[0]==st.color)[3]).replace("none","")+(w&&fd?" blur(14px) brightness(.85)":"")||"none";img.style.width=(fd||sp)?"270px":"324px";img.style.left=(fd||sp)?"27px":"0";img.style.boxShadow=(fd||sp)?"0 14px 40px #0008":"none";img.style.borderRadius=(fd||sp)?"4px":"0";img.style.top=sp?"300px":fd?"113px":"78px";
 if(w){const key=w.a+st.cv;if(key!==lastCv||force){lastCv=key;const ih=(fd||sp?270:324)*11/8.5,[a,b]=w.reg,cy=(a+b)/2,top=sp?300:fd?113:78;
  let sz=Math.max(1,Math.min(cmb?1.32:sp?1.4:(st.cv=="zoom-alterna"||st.cv=="zoom-combo"||st.cv=="difuminado-alterna")?1.4:1.8,.42*576/((b-a)*ih)));if(st.cv=="yt-feather-highlight"||st.cv=="cv-completo"||w.reg[1]==1)sz=1;if(fd&&!cmb)sz=1;if(playing&&!force)sfx("pop");if(playing&&!force&&(w.k=="proyectos"||w.k=="viñetas"))sfx("ding");
  let ty=(sp?432:288)-(top+cy*ih);const imgTop=top+cy*ih*(1-sz)+ty,imgBot=top+cy*ih+(ih-cy*ih)*sz+ty;if(sz>1&&!cmb&&!sp){if(imgTop>0)ty-=imgTop;else if(imgBot<576)ty+=576-imgBot;}if(sz>1&&sp){if(imgTop>312)ty-=imgTop-312;else if(imgBot<564)ty+=564-imgBot;}if(sz>1&&cmb){if(imgTop>60)ty-=imgTop-60;else if(imgBot<516)ty+=516-imgBot;}img.style.transformOrigin=sp&&sz==1?"50% 0":`50% ${cy*ih}px`;img.style.transform=sz>1?`translateY(${ty}px) scale(${sz})`:sp?"scale(.78)":"none";
  dim.style.transition="opacity .4s";dim.style.clipPath=sp?"inset(50% 0 0 0)":"none";dim.style.opacity=(st.cv=="yt-feather-highlight"||cmb||sp)&&w.reg[1]<1?1:0;
  dim.style.background=`radial-gradient(ellipse 80% ${Math.max(5,(b-a)*ih*((cmb||sp)?sz:1)/576*60)}% at 50% ${(top+cy*ih+((cmb||sp)&&sz>1?ty:0))/576*100}%,transparent 55%,rgba(0,0,0,.85) 100%)`;
  $("#cur")?.remove();if(st.cv=="cursor-zoom-follow"&&w.reg[1]<1){const c=document.createElement("div");c.id="cur";c.textContent="➤";c.style.cssText="position:absolute;left:62%;top:52%;font-size:26px;color:#fff;text-shadow:0 2px 6px #000;transform:rotate(-120deg);z-index:5;transition:all .5s";$("#st").appendChild(c)}}}
 else{if(lastCv){lastCv="";dim.style.opacity=0;$("#cur")?.remove()}}
 // cara: efectos
 const ci=clipAt(t),c=CLIPS[ci],p=(t-c.start)/c.dur;
 v.style.transform=sp&&w?(sb?"translateY(-150px)":"translateY(-190px)"):"";$("#inner").style.transform=sp&&w?"":st.face.includes("push-in")&&!w?`scale(${(1+0.045*Math.min(1,(t-c.start)/7)).toFixed(4)})`:"";
 $("#vig").style.opacity=st.face.includes("vignette")&&!w?.38:0;$("#inner").style.animation=st.face.includes("camera-shake")&&!w?"shake .35s infinite":"";
 // títulos
 let T=TITLES.find(x=>t>=x.a&&t<x.b);if(T&&!T.hook&&!T.cta&&st.title=="paso-serif"&&w&&!(sp&&!intro))T=null;if(ccAt(t)!=null)T=null;const tk=T?T.a+st.title+T.m+T.ac+T.k+(st.title=="nota"?Math.floor(t*22):"")+(st.title=="apilado"&&T.hook?WORDS.filter(w=>w[0]>=T.a-0.05&&w[0]<T.b&&w[0]<=t).length:"")+(st.title=="crece"?Math.floor((t-T.a)*TL().crv):"")+(T.cta&&st.cta=="cta-comentario"?ctaFase(T,t):""):"";
 if(tk!==lastTtl||force){if(T&&lastTA!==T.a&&playing){T.hook?sfx("impacto"):sfx("pop")}lastTA=T?T.a:null;if(T&&st.title=="nota"&&typing&&playing)sfx("teclado");if(T&&T.hook&&st.title=="apilado"&&playing)sfx("click-palabra");lastTtl=tk;if(T&&T.cta&&st.cta=="cta-comentario"&&playing){const ph=ctaFase(T,G);if(ph>0&&ph%50>0&&ph<100&&ph!=lastPh)sfx("teclado");lastPh=ph}else lastPh=-1;$("#ttl").style.top=st.titleY*S+"px";$("#ttl").innerHTML=T?titleHTML(T):"";$("#visor").style.display=T&&T.cta&&st.cta=="cta-visor"?"block":"none";
  const sk=OPT.stk.find(x=>x[0]==st.stk)[2].split(" ").filter(Boolean);const FC=["#2C4B99","#F26E01","#BFC31D"];$("#stk").innerHTML=T&&sk.length?sk.map((e,i)=>`<span style="position:absolute;left:${st.stk=="formas"?40+i*8:i?78:10}%;top:${st.stk=="formas"?st.titleY*S/5.76+23:st.titleY*S/5.76-4+i*7}%;font-size:${st.stk=="formas"?20:26}px;color:${st.stk=="formas"?FC[i]:"#ffd1dc"};animation:pop .35s ${.2+i*.15}s both">${e}</span>`).join(""):""}

 // tarjetas de evidencia (clip 02)
 if(CARDKEY!==st.tarj+WORDS.length+JSON.stringify(TARJ).length+JSON.stringify(st.tlf||0)){CARDKEY=st.tarj+WORDS.length+JSON.stringify(TARJ).length+JSON.stringify(st.tlf||0);CARDS=[];if((st.tarj=="evidencia"||st.tarj=="collage")&&CLIPS[1]&&TARJ.tarjetas){const c2=CLIPS[1],W2=WORDS.filter(w=>w[0]>=c2.start&&w[0]<c2.start+c2.dur),nz=w=>w[2].toLowerCase().replace(/[^a-záéíóúñ]/g,""),w0=W2.find(x=>nz(x)===String(TARJ.palabra).toLowerCase());if(w0){const n=TARJ.tarjetas.length,paso=st.tarj=="collage"?TL().paso:(TARJ.paso||0.35),fin=w0[0]+(n-1)*paso+(TARJ.dura||1);TARJ.tarjetas.forEach((c,i)=>CARDS.push({...c,a:w0[0]+i*paso,b:fin,i}))}}}
 {const _m=ccAt(t),CCW=_m!=null?(()=>{const n=st.trans=="corte-papel"?TL().ppal:TL().cpal,cur=WORDS.findLastIndex(w=>t>=w[0]-0.05&&w[0]>=_m-0.05&&t<w[1]+0.25),i=cur>=0?cur:Math.max(0,WORDS.findIndex(w=>w[0]>=_m));return WORDS.slice(Math.max(0,i-n+1),i+1).filter(w=>n==1||w[0]>=_m-0.05).map(w=>clean(w[2])).filter(Boolean)})():null,CC=CCW?CCW.join(" "):null;if(_m!=null&&playing&&!force&&lastG<_m+0.05&&!lastCards.includes("|cc")){((pieza("trans",st.trans)||{}).sonidos||[]).forEach(([d,k])=>d?setTimeout(()=>sfx(k),d*1000):sfx(k))}
  const SL=st.tarj=="collage"?[[22,64],[112,58],[200,74],[30,150],[128,146],[210,160]]:[[12,120],[110,108],[208,122]],vis=CARDS.filter(c=>t>=c.a&&t<c.b),kk=vis.map(c=>c.i).join(",")+(CC!=null?"|cc"+CC:"");
  if(kk!==lastCards||force){if(playing&&!force&&vis.length>(lastCards.split("|")[0].split(",").filter(Boolean).length))sfx("tarjeta");lastCards=kk;$("#tarj").innerHTML=(CC!=null&&PIEZAS.trans[st.trans]?PIEZAS.trans[st.trans]({CC,CCW}):"")+vis.map((c,n)=>{const p=SL[c.i%SL.length];return c.img?`<img src="${c.img}" style="position:absolute;left:${p[0]}px;top:${p[1]}px;width:${st.tarj=="collage"?TL().ancho:104}px;height:auto;max-height:${st.tarj=="collage"?TL().ancho*1.4:136}px;object-fit:contain;box-shadow:0 6px 18px #0008;z-index:${n+1}">`:`<div data-ph="1" style="position:absolute;left:${p[0]}px;top:${p[1]}px;width:104px;height:134px;border:1.5px dashed #ffd24d;background:#1c1c1ccc;color:#ffd24d;font:600 9px Inter,sans-serif;display:flex;align-items:center;justify-content:center;text-align:center;padding:6px;z-index:${n+1}">captura pendiente<br>${c.etq||""}</div>`}).join("")}}
 // subtítulos (no encima de un título)
 const gi=WORDS.findIndex(w=>t>=w[0]&&t<w[1]+0.04);
 if(gi>=0&&gi<CWI&&ccAt(t)==null&&!(T&&T.hook)&&!(T&&T.cta&&st.cta=="cta-comentario")&&!(st.cta=="cta-negro"&&CLIPS[3]&&t>=CLIPS[3].start)){const dyn=["caption-highlight","caption-pill-karaoke","caption-matrix-decode"].includes(st.sub);const k=st.sub+st.base+st.subY+(st.sub=="dinamico"?Math.floor(gi/3)+"g":gi)+(dyn?Math.floor(t*12):"");if(k!==lastCap||force){lastCap=k;$("#cap").innerHTML=capHTML(gi,t)}}else if(lastCap){lastCap="";$("#cap").innerHTML=""}
 const lw=st.logos=="si"?WORDS.find(w=>t>=w[0]&&t<w[0]+1.6&&LOGO[clean(w[2]).toLowerCase()]):null,lk=lw?LOGO[clean(lw[2]).toLowerCase()]+lw[0]:"";
 if(lk!==lastLogo){lastLogo=lk;const L=$("#logo");L.style.top=(st.titleY*S+120)+"px";if(lw){const id=LOGO[clean(lw[2]).toLowerCase()];L.innerHTML=`<img src="assets/logos/${id}.svg" style="width:54px;height:54px;object-fit:contain;filter:${["aws","linkedin"].includes(id)?"none":"invert(1)"} drop-shadow(0 3px 8px #0008);animation:pop .3s both">`;if(playing)sfx("click")}else L.innerHTML=""}
 $("#time").textContent=fmt(t)+" / "+fmt(TOTAL);drawPH(t)}
const fmt=t=>Math.floor(t/60)+":"+(t%60).toFixed(1).padStart(4,"0");
// ---------- línea de tiempo ----------
const cv=$("#tl"),cx=cv.getContext("2d");let tlImg=null;
function drawTL(){const W=cv.width=cv.clientWidth*2,H=cv.height=184;cx.clearRect(0,0,W,H);const X=t=>t/TOTAL*W;
 CLIPS.forEach((c,i)=>{cx.fillStyle=i%2?"#18181c":"#1d1d22";cx.fillRect(X(c.start),0,X(c.dur),H);cx.fillStyle="#666";cx.font="18px system-ui";cx.fillText(c.id,X(c.start)+6,20)});
 WORDS.forEach(w=>{const h=Math.min(46,8+clean(w[2]).length*4);cx.fillStyle="#d8d8d8";cx.fillRect(X(w[0]),92-h/2,Math.max(2,X(w[1]-w[0])-2),h)});
 TITLES.forEach(T=>{cx.fillStyle="#ff4d8d";cx.fillRect(X(T.a),128,X(T.b-T.a),14)});
 CVW.forEach(w=>{cx.fillStyle="#3ccf6e";cx.fillRect(X(w.a),148,X(w.b-w.a)-2,14)});
 TRANS.forEach(x=>{cx.fillStyle="#ffc83d";cx.beginPath();cx.moveTo(X(x),164);cx.lineTo(X(x)+8,174);cx.lineTo(X(x),184);cx.lineTo(X(x)-8,174);cx.fill()});
 tlImg=cx.getImageData(0,0,W,H)}
function drawPH(t){if(!tlImg)return;cx.putImageData(tlImg,0,0);const x=t/TOTAL*cv.width;cx.fillStyle="#E11D2E";cx.fillRect(x-1.5,0,3,cv.height)}
cv.onclick=e=>{const r=cv.getBoundingClientRect();seek((e.clientX-r.left)/r.width*TOTAL)};
window.onresize=drawTL;
// ---------- zona segura ----------
let ZW=[];
function checkZone(){ZW=[];const top=576*.09,bot=576*.74,capY=(st.sub=="arco"?160:st.sub=="cine"?260:st.subY)*S;
 if(capY<top)ZW.push("Los subtítulos quedan arriba, debajo de la barra de Reels.");if(capY+46>bot)ZW.push("Los subtítulos bajan hasta el nombre de usuario y la descripción.");
 if(st.titleY*S<top)ZW.push("Los títulos tocan la barra superior de Reels.");if(st.titleY*S+110>bot)ZW.push("Los títulos bajan demasiado.");
 if(Math.abs(capY-st.titleY*S)<70&&TITLES.length)ZW.push("Títulos y subtítulos quedan muy cerca: se pueden encimar.");
 const b=$("#zoneWarn");b.textContent=ZW.length?`⚠ ${ZW.length} fuera de zona`:"✓ Todo en zona";b.className="btn "+(ZW.length?"warn":"ok");renderNav()}
$("#zoneWarn").onclick=()=>{tab="final";renderNav();renderPanel()};
