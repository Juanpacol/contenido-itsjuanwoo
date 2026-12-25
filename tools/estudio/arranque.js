// ---------- transporte ----------
function play(){playing=true;v.play();$("#pp").textContent="⏸"}function pause(){playing=false;v.pause();$("#pp").textContent="▶"}
$("#pp").onclick=()=>playing?pause():play();$("#b1").onclick=()=>seek(G-1);$("#f1").onclick=()=>seek(G+1);
$("#pm").onclick=()=>{const m=[...MARKS].reverse().find(x=>x<G-0.3);seek(m??0)};$("#nm").onclick=()=>{const m=MARKS.find(x=>x>G+0.05);if(m!=null)seek(m)};
$("#loop").onclick=e=>{loopOn=!loopOn;e.target.classList.toggle("on",loopOn)};$("#snd").onclick=e=>{v.muted=!v.muted;e.target.classList.toggle("on",!v.muted)};
$("#zn").onclick=e=>{$("#zone").classList.toggle("on");e.target.classList.toggle("on")};
document.addEventListener("keydown",e=>{if(e.target.tagName=="INPUT"||e.target.tagName=="TEXTAREA")return;if(e.code=="Space"){e.preventDefault();playing?pause():play()}if(e.code=="ArrowLeft")seek(G-1);if(e.code=="ArrowRight")seek(G+1)});
fetch("assets/paleta.json").then(r=>r.json()).then(p=>{PAL=p}).catch(()=>{}).finally(()=>fetch(new URLSearchParams(location.search).has("cortado")?"estudio-data-cortado.json":"estudio-data.json").then(r=>r.json()).then(d=>{D=d;CLIPS=d.clips;TOTAL=d.total;rebuild();renderNav();renderPanel();load(0,0);tick()}));
fetch("/estudio-seleccion.json").then(r=>r.ok?r.json():null).then(j=>{if(!j)return;delete j.summary;delete j.saved;delete j.auto;st=Object.assign(structuredClone(DEF),j);localStorage.setItem("estudio3",JSON.stringify(st));hist=[JSON.stringify(st)];hi=0;/* Deshacer parte de lo guardado, no de los valores de fábrica */rebuild();renderNav();renderPanel();lastCap=lastTtl=lastCv="";frame(true)}).catch(()=>{});
