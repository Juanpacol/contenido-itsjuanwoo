// ---------- reproducción ----------
let G=0,curClip=-1,playing=false,loopOn=false,lastG=0;
let pend=null,transPend=false;
function load(i,off){curClip=i;pend=off;v.src=CLIPS[i].src;v.load();}
function applyPend(){if(pend==null)return;if(Math.abs(v.currentTime-pend)>0.2){v.currentTime=pend;return}pend=null;if(playing)v.play();if(transPend){transPend=false;if(!quitada(CLIPS[curClip].start))requestAnimationFrame(fireTrans)}}
v.addEventListener("loadedmetadata",applyPend);v.addEventListener("canplay",applyPend);v.addEventListener("seeked",applyPend);
function seek(t){t=Math.max(0,Math.min(TOTAL-0.05,t));const i=clipAt(t);G=t;if(i!==curClip)load(i,t-CLIPS[i].start);else v.currentTime=t-CLIPS[i].start;lastG=t;frame(true)}
v.onended=()=>{if(loopOn){v.currentTime=0;v.play();return}if(curClip<CLIPS.length-1){transPend=true;load(curClip+1,0)}else{playing=false;$("#pp").textContent="▶"}};
function tick(){typeof cortesTick=="function"&&cortesTick();if(curClip>=0){const g2=CLIPS[curClip].start+(pend!=null?pend:v.currentTime);if(!(playing&&g2<G&&G-g2<.25))G=g2}/* guarda: Safari a veces reporta el tiempo del video un poco hacia atrás y los subtítulos se redibujaban de ida y vuelta en cada palabra */frame(false);requestAnimationFrame(tick)}
// ---------- transiciones ----------
function fireTrans(){if(esPantalla())return;sfx("whoosh");if(st.trans=="empuje-abajo"){$("#inner").animate([{transform:"translateY(-100%)"},{transform:"none"}],{duration:230,easing:"cubic-bezier(.3,.7,.2,1)"});return}const el=$("#inner"),f=$("#fl"),n=st.trans,o={duration:450,easing:"cubic-bezier(.2,.7,.2,1)"};
 if(n=="fade-through"){f.style.background="#000";f.animate([{opacity:1},{opacity:0}],o)}
 if(n=="flash-through-white"){f.style.background="#fff";f.animate([{opacity:1},{opacity:0}],{duration:380})}
 if(n=="whip-pan-cut")el.animate([{transform:"translateX(70%)",filter:"blur(12px)"},{transform:"none",filter:"blur(0)"}],o);
 if(n=="cinematic-zoom")el.animate([{transform:"scale(1.5)",filter:"blur(10px)"},{transform:"none",filter:"blur(0)"}],o);
 if(n=="glitch")el.animate([{transform:"translateX(-6px) skewX(5deg)",filter:"hue-rotate(90deg) saturate(3)"},{transform:"translateX(5px)"},{transform:"none",filter:"none"}],{duration:300});
 if(n=="luz-calida"){f.style.background="radial-gradient(circle,#ffd696,#e08a3c)";f.animate([{opacity:0},{opacity:.85,offset:.35},{opacity:0}],{duration:500,easing:"ease-in-out"})}
 if(n=="brochazo"){const P=k=>"polygon(0 0,"+[0,1,2,3,4,5,6,7,8].map(i=>`${(k+(i%2?-14:6)).toFixed(0)}% ${i*12.5}%`).join(",")+",0 100%)";el.animate([{clipPath:P(-8)},{clipPath:P(45)},{clipPath:P(118)}],{duration:550,easing:"ease-in-out"})}
 if(n=="iris-reveal")el.animate([{clipPath:"circle(0% at 50% 45%)"},{clipPath:"circle(80% at 50% 45%)"}],{duration:550,easing:"ease-out"});
 if(n=="transitions-push")el.animate([{transform:"translateY(100%)"},{transform:"none"}],o);
 if(n=="swirl-vortex")el.animate([{transform:"rotate(-35deg) scale(.3)",opacity:0},{transform:"none",opacity:1}],{duration:550,easing:"ease-out"});}
