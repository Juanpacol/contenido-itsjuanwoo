// Horneado del Estudio: muestrea cada cuadro (30 fps) y envía el estado a /api/bake
// (escribe videos/<slug>/render/bake.json). Lo usa tools/hornear.mjs sin abrir ventana;
// también se puede pegar en la consola del Estudio abierto con ?cortado=1.
// Devuelve {status, n} para que quien lo llame sepa si funcionó.
(async()=>{v.muted=true;pause();const g0=G,rec=[],dt=1/30;
 const read=()=>({cap:[$('#cap').innerHTML,$('#cap').style.cssText],ttl:[$('#ttl').innerHTML,$('#ttl').style.cssText],logo:[$('#logo').innerHTML,$('#logo').style.cssText],tarj:[$('#tarj').innerHTML,$('#tarj').style.cssText],rec:[$('#recorte').innerHTML,$('#recorte').style.cssText],recurso:[$('#recurso').innerHTML,$('#recurso').style.cssText],stk:[$('#stk').innerHTML,$('#stk').style.cssText],cvw:[$('#cvw').style.cssText,$('#cvi').style.cssText,$('#dim').style.cssText,$('#cvw').innerHTML.length],v:v.style.cssText,inner:$('#inner').style.cssText,vig:$('#vig').style.opacity});
 let prev=null;
 for(let i=0;i*dt<TOTAL-0.02;i++){const t=i*dt;G=t;lastCap=lastTtl=lastCv=lastLogo=lastCards=lastRec=lastRecurso="";['#cap','#ttl','#logo','#tarj','#recorte','#recurso','#stk'].forEach(q=>$(q).innerHTML="");frame(true);const r=read(),k=JSON.stringify(r);if(k!==prev){rec.push({t:+t.toFixed(3),r});prev=k}}
 G=g0;seek(g0);
 const out={total:TOTAL,clips:CLIPS.map(c=>({id:c.id,start:c.start,dur:c.dur})),rec,cvw:CVW,titles:TITLES,trans:TRANS,sel:st,sfx:eventosSonido(),...(GRAFS.length?{graficos:GRAFS}:{}),...(GRAFS_ERR.length?{graficos_errores:GRAFS_ERR}:{})};
 const r=await fetch('/api/bake',{method:'POST',body:JSON.stringify(out)});console.log('bake',r.status,rec.length);return {status:r.status,n:rec.length}})()
