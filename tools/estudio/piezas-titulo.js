// Piezas de título con dibujo propio. Cada una recibe {T,m,a} (pieza de la línea de tiempo, texto principal y acento) y devuelve el HTML.
PIEZAS.title["crece"]=({T,m,a})=>{const e=G-T.a,D=TL().destello>0,E=TL().estira|0,dly=.1,full=(m+" "+a).replace(/<[^>]*>/g,"").replace(/\s+/g," ").trim().toUpperCase(),
 // paso = cuántas letras (o estirones) lleva el título; con destello, la 1.ª letra sale sola 0,1 s y el destello fija el texto en 2 y 3 letras
 stp=Math.max(1,D?(e<dly?1:e<dly+.067?2:e<dly+.1?3:Math.floor((e-dly-.1)*TL().crv)+4):Math.floor(e*TL().crv));
 let ls;const group=L=>{const o=[];L.forEach(w=>{const u=o[o.length-1];if(u&&(u+" "+w).length<=TL().lmax)o[o.length-1]=u+" "+w;else o.push(w)});return o};
 if(E>0){
  // estirado de @sam.john.creates: la distribución y el tamaño son los del texto final (OKKK / AYYY) y las letras van apareciendo dentro de ella;
  // ya escrito el texto, la última letra de cada palabra se repite (OK AY → OKK AYY → OKKK AYYY)
  const W=full.split(" "),L=W.join("").length,n=Math.min(L,stp),s=Math.min(E,Math.max(0,stp-L)),fin=W.map(w=>w+w.slice(-1).repeat(E));let pre=0;
  const vis=W.map((w,k)=>{const t=Math.max(0,Math.min(w.length,n-pre));pre+=w.length;return t?w.slice(0,t)+(t==w.length?w.slice(-1).repeat(s):""):""});
  const lines=[];let acc="",cur=[];fin.forEach((w,k)=>{if(acc&&(acc+" "+w).length>TL().lmax){lines.push(cur);acc=w;cur=[k]}else{acc=acc?acc+" "+w:w;cur.push(k)}});lines.push(cur);
  ls={txt:lines.map(l=>l.map(k=>vis[k]).filter(Boolean).join(" ")).filter(Boolean),fit:lines.map(l=>l.map(k=>fin[k]).join(" "))};
 }else{
  const n=Math.min(full.length,stp);ls={txt:group(full.slice(0,n).split(" ").filter(Boolean))};ls.fit=ls.txt;
 }
 const fs=Math.min(TL().gancho*1.3,ajusteAncho(ls.fit,TL().pesoT||800,TL().canc,-.04,`'${TL().famT}'`));
 // destello de @sam.john.creates: tras 0,1 s con la 1.ª letra sola, la pantalla se vuelve verde ácido con letras naranja (2 cuadros) y luego las letras pasan a azul (1 cuadro); medido cuadro a cuadro en el reel
 const fl=D&&e>=dly&&e<dly+.067,az=D&&e>=dly+.067&&e<dly+.1,col=fl?TL().dtexto:az?TL().dazul:TL().color,cover=fl?`<div style="position:absolute;left:-14px;right:-14px;top:${(-st.titleY*S).toFixed(1)}px;height:576px;background:${TL().dfondo};z-index:-1"></div>`:"";
 return cover+`<div style="font:${TL().pesoT||800} ${fs.toFixed(1)}px '${TL().famT}',sans-serif;letter-spacing:-.04em;line-height:.86;color:${col};text-align:center;text-transform:none">${ls.txt.map(w=>`<div>${w}</div>`).join("")}</div>`};
PIEZAS.title["apilado"]=({T,m,a})=>{const ws=T.hook?WORDS.filter(w=>w[0]>=T.a-0.05&&w[0]<T.b&&w[0]<=G).map(w=>clean(w[2]).toLowerCase()):(m.toLowerCase()+" "+String(a).toLowerCase()).split(/\s+/);const L=[];for(const w of ws){const u=L[L.length-1];if(u&&(u+" "+w).length<=11)L[L.length-1]=u+" "+w;else L.push(w)}const mx=Math.max(...L.map(l=>l.length),1),fs=Math.min(TL().gancho,Math.floor(TL().gancho*11/mx));return `<div style="font:${TL().estT||"normal"} ${TL().pesoT||800} ${(fs*TL().escT).toFixed(1)}px '${TL().famT}',sans-serif;letter-spacing:${TL().esp}em;line-height:${TL().inter};color:${TL().color};text-transform:none">${L.map(l=>`<div>${l}</div>`).join("")}</div>`};
// Texto detrás de ti (@sam.john.creates): palabra grande en cursiva gruesa gris claro con sombra, una letra nueva cada 0,1 s, la última letra se repite (THIS → THISSSSS)
// y la palabra se desliza a la izquierda. Con un recorte de la persona (tools/recorte.py) el texto pasa DETRÁS de ella; sin recorte se ve por delante.
PIEZAS.title["texto-detras"]=({T,m,a})=>{const e=Math.max(0,G-T.a),Q=TL(),full=(m+" "+a).replace(/<[^>]*>/g,"").replace(/\s+/g," ").trim().toUpperCase(),N=Q.estira|0,fin=full+(full?full.slice(-1).repeat(N):""),
 // destello térmico de @sam.john.creates: al empezar, 2 cuadros: pantalla ámbar plana y luego amarilla (con la persona en morado si hay recorte) y el texto en naranja
 D=Q.tdest>0,F1=D&&e<.033,F2=D&&e>=.033&&e<.067,fl=F1||F2,
 stp=D?full.length+Math.floor(Math.max(0,e-.067)*Q.dvel):Math.floor(e*Q.dvel)+1,txt=stp<=full.length?full.slice(0,stp):full+full.slice(-1).repeat(Math.min(N,stp-full.length)),fs=Math.min(Q.gancho*2.2,ajusteAncho([fin],Q.pesoT||900,Q.canc,-.04,`'${Q.famT}'`)),dx=-(Q.desl||0)*S*Math.min(1,e/.9),
 cover=fl?`<div style="position:absolute;left:-14px;right:-14px;top:${(-st.titleY*S).toFixed(1)}px;height:576px;background:${F1?Q.tf1:Q.tf2};z-index:-1"></div>`:"";
 return cover+`<div style="position:relative;transform:translateX(${dx.toFixed(1)}px)">${Q.linea>0?`<div style="position:absolute;left:-24px;right:-24px;top:74%;border-top:3px dotted #fffd"></div>`:""}<div style="position:relative;font:${Q.estT||"italic"} ${Q.pesoT||900} ${fs.toFixed(1)}px '${Q.famT}',sans-serif;letter-spacing:-.045em;line-height:1;color:${fl?Q.ttx:Q.dcol};text-shadow:${fl?"none":"0 3px 0 #0003,0 6px 14px #0006"};white-space:nowrap;text-transform:none;transform:scaleY(1.13)">${txt}</div></div>`};
