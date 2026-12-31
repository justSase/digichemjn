/* guided tour, version 5 (n2, 27.12.2026): also runs inside the reader of a notebook, where the lit part can be used.
   ONE SOURCE for website, team centre and reader: digi-app/web/shared/intro.js; digichemjn/toolkit/reader/js/reader/19-intro.js is the
   same file (digichemjn/tests/regress/reader_tour.py compares them). A bubble at the element (colours of the theme, with an arrow), a light
   around the element, a fixed bar with back, dots and next. It starts without a window in the middle: welcome = bubble above the bar.
   digiEinfuehrung.starten(steps, options) · .beenden() · .zeige(i) · .offen · .schritt · .messung()
   step = {titel, text, ziel: CSS selector | () => element | () => {left, top, right, bottom}, vorbereiten?: async () => void}
   options = {name, T: s => s, beendet?: done => void, start?: 0, platz?: true, wichtig?: CSS selector, willkommen?: {titel, text}, variante?: 'a'|'b'}
   variante: 'a' (calm border, default) | 'b' (gold border), else localStorage digi.einf.variante.
   Options for the reader, all off by default (website and centre look as before):
   mitmachen: true    the lit part stays usable; keys typed into fields belong to the field; phone: bubble docked above the bar
   wo: element        parent of the layer (the reader's box, so that its colours apply); default document.body
   kasten: true       the box "wo" scrolls itself (cell output in Jupyter, VS Code): bubble and bar stand in the box, not in the window
   zaehler: {ab, von} the count goes on from another part of the tour (for example 11 of 12)
   step: tu (what to try), getan: () => bool (done? stays done), fokus: () => element (gets the focus instead of the arrow)
   target object with "immer": true = its own scrollIntoView runs on every step
   Place of the bubble: lowest cost of covered element ×100000, covered bar ×100000, covered content ×1, distance to the element ×1000 and
   offset from the middle of the element ×300. The bar always stands at the bottom in the middle; keys → ← Esc. */
(function(){
let E=null;const warte=ms=>new Promise(r=>setTimeout(r,ms));
const neu=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const WICHTIG='button,input,select,textarea,img,canvas,video,[role=tab],[role=button],.dk-spr,kbd';   /* controls and pictures: the whole area; text: only the lines in which it really stands */
function rechteck(z){try{if(!z)return null;let r=null;if(typeof z==='string'){const e=document.querySelector(z);r=e&&e.getBoundingClientRect()}
  else{const v=z();r=v&&v.getBoundingClientRect?v.getBoundingClientRect():v}r=lokal(r);return r&&r.right-r.left>0&&r.bottom-r.top>0?{left:r.left,top:r.top,right:r.right,bottom:r.bottom}:null}catch(e){return null}}
function element(z){try{if(typeof z==='string')return document.querySelector(z);const v=z();return v&&v.getBoundingClientRect?v:null}catch(e){return null}}
/* the picture area: the window, or the box the tour stands in (kasten); box coordinates count from its top left corner */
const bild=()=>{if(!E||!E.kasten)return {x:0,y:0,w:innerWidth,h:innerHeight};const r=E.o.getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}};
const lokal=r=>{if(!r||!E||!E.kasten)return r;const b=bild();return {left:r.left-b.x,top:r.top-b.y,right:r.right-b.x,bottom:r.bottom-b.y,width:r.right-r.left,height:r.bottom-r.top}};
const eng=()=>bild().w<=760;
const flaeche=(a,b)=>{if(!a||!b)return 0;const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);return w>0&&h>0?w*h:0};
const kopfH=()=>{const k=(E&&E.kasten?E.wo:document).querySelector('header.top,#zkopf,header');const r=k&&lokal(k.getBoundingClientRect());return r&&r.top<=0&&r.height<140?r.bottom:0};
/* content in view (also in frames of the same origin like the catalogue), without the element itself and without boxes around it */
function inhalt(R){const {x:X0,y:Y0,w:W,h:H}=bild(),out=[];const sel=E.wichtig;
  const nimm=(q)=>{if(q.right-q.left<1||q.bottom-q.top<1)return;if(q.right<0||q.bottom<0||q.left>W||q.top>H)return;
    if(R&&q.left>=R.left-1&&q.right<=R.right+1&&q.top>=R.top-1&&q.bottom<=R.bottom+1)return;out.push(q)};
  const sammle=(doc,ox,oy)=>{let l=[];try{l=doc.querySelectorAll(sel)}catch(e){}let n=0;
    for(const e of l){if(n>600)break;if(E.o.contains(e))continue;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;if(r.width*r.height>W*H*.25)continue;
      const s=getComputedStyle(e);if(s.visibility==='hidden'||+s.opacity===0)continue;nimm({left:r.left+ox,top:r.top+oy,right:r.right+ox,bottom:r.bottom+oy});n++}
    /* text: the lines of every visible text node */
    const tw=doc.createTreeWalker(doc.body,NodeFilter.SHOW_TEXT,{acceptNode:t=>/\S/.test(t.nodeValue)&&!E.o.contains(t.parentNode)?1:2});const rg=doc.createRange();let t,m=0;
    while((t=tw.nextNode())&&m<4000){const pe=t.parentElement;if(!pe||pe.closest('script,style,noscript,[hidden],[aria-hidden=true] svg'))continue;rg.selectNodeContents(t);
      for(const r of rg.getClientRects()){if(r.width<1)continue;nimm({left:r.left+ox,top:r.top+oy,right:r.right+ox,bottom:r.bottom+oy});m++}}};
  sammle(document,-X0,-Y0);document.querySelectorAll('iframe').forEach(f=>{try{const d=f.contentDocument;if(!d||!d.body)return;const r=f.getBoundingClientRect();if(r.width<50)return;sammle(d,r.left-X0,r.top-Y0)}catch(e){}});
  return out}
function lage(R,kw,kh){const {w:W,h:H}=bild(),m=12,g=14,N=lokal(E.nav.getBoundingClientRect());
  if(E.mit&&eng()){const y=Math.round(N.top-kh-10);E.wo.style.setProperty('--dei-h',(H-y+14)+'px');return {x:12,y,s:'frei',B:{left:12,top:y,right:12+kw,bottom:y+kh},inh:0}}
  const K0=kopfH(),I=inhalt(R);
  /* candidates: a grid over the whole picture (16 px) and the places directly at the element. Cost: element ×100000, bar ×100000, content ×1,
     distance to the element ×1000 (V11: directly at the element; among those the one that covers the least content wins). */
  const c=[];if(R){[R.top,(R.top+R.bottom-kh)/2,R.bottom-kh].forEach(y=>{c.push([R.right+g,y],[R.left-g-kw,y])});[R.left,(R.left+R.right-kw)/2,R.right-kw].forEach(x=>{c.push([x,R.bottom+g],[x,R.top-g-kh])})}
  if(R){const kx=v=>Math.max(m,Math.min(W-m-kw,v)),ky=v=>Math.max(K0+m,Math.min(H-m-kh,v));c.push([kx((R.left+R.right-kw)/2),R.bottom+g],[kx((R.left+R.right-kw)/2),R.top-g-kh],[R.right+g,ky((R.top+R.bottom-kh)/2)],[R.left-g-kw,ky((R.top+R.bottom-kh)/2)])}
  for(let y=K0+m;y+kh<=H-m;y+=16)for(let x=m;x+kw<=W-m;x+=16)c.push([x,y]);
  let best=null;for(const [x0,y0] of c){const x=Math.round(x0),y=Math.round(y0);if(x<m-0.5||y<K0+m-0.5||x+kw>W-m+0.5||y+kh>H-m+0.5)continue;const B={left:x,top:y,right:x+kw,bottom:y+kh};
    const fe=flaeche(B,R),fn=flaeche(B,N);if(best&&(fe+fn)*100000>best.k)continue;let inh=0;for(const q of I){inh+=flaeche(B,q);if(best&&inh+(fe+fn)*100000>best.k)break}
    const dx=R?Math.max(0,R.left-B.right,B.left-R.right):0,dy=R?Math.max(0,R.top-B.bottom,B.top-R.bottom):0,ab=Math.hypot(dx,dy);
    const mis=!R?0:(dy>0&&dx===0)?Math.abs((B.left+B.right-R.left-R.right)/2):(dx>0&&dy===0)?Math.abs((B.top+B.bottom-R.top-R.bottom)/2):Math.hypot((B.left+B.right-R.left-R.right)/2,(B.top+B.bottom-R.top-R.bottom)/2);
    const k=fe*100000+fn*100000+inh+ab*1000+mis*300;if(!best||k<best.k)best={x,y,k,B,inh,dx,dy}}
  if(!best)best={x:m,y:K0+m,B:{left:m,top:K0+m,right:m+kw,bottom:K0+m+kh},inh:0,dx:99,dy:99};
  /* side for the arrow: only when the bubble is close to the element */
  const B=best.B;let s='frei';if(R&&best.dx<=40&&best.dy===0){s=B.left>=R.right-1?'rechts':'links'}else if(R&&best.dy<=40&&best.dx===0){s=B.top>=R.bottom-1?'unten':'oben'}
  best.s=s;return best}
/* the text of a step; "done" is asked again on every drawing and stays */
function schrift(st){const T=E.T;E.h.textContent=T(st.titel);E.p.textContent=T(st.text);if(!E.tu)return;const war=E.fertig.has(E.i);
  if(st.getan&&!war){let g=false;try{g=!!st.getan()}catch(e){}if(g){E.fertig.add(E.i);const i=E.i;setTimeout(()=>{if(E&&E.i===i)inSicht(st)},450)}}
  const g=E.fertig.has(E.i),t=st.tu?T(g?'Geschafft':st.tu):'';E.o.classList.toggle('dei-getan',g);if(E.tu.textContent!==t)E.tu.textContent=t;E.tu.hidden=!st.tu}
function malen(){if(!E)return;const st=E.s[E.i],T=E.T,{w:W,h:H}=bild();let R0=rechteck(st.ziel);E.svg.setAttribute('viewBox',`0 0 ${W} ${H}`);let loch='',R=null;
  if(R0){const x=Math.max(2,R0.left-6),y=Math.max(2,R0.top-6),w=Math.min(W-2,R0.right+6)-x,h=Math.min(H-2,R0.bottom+6)-y,r=10;R={left:x,top:y,right:x+w,bottom:y+h};
    loch=`M${x+r} ${y}h${w-2*r}a${r} ${r} 0 0 1 ${r} ${r}v${h-2*r}a${r} ${r} 0 0 1-${r} ${r}h-${w-2*r}a${r} ${r} 0 0 1-${r}-${r}v-${h-2*r}a${r} ${r} 0 0 1 ${r}-${r}z`;
    Object.assign(E.ring.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px'});E.ring.hidden=false}else E.ring.hidden=true;
  E.pfad.setAttribute('d',`M0 0H${W}V${H}H0z`+loch);
  schrift(st);const n0=E.s.filter(x=>!x.start).length,i0=E.s.slice(0,E.i+1).filter(x=>!x.start).length;const ab=E.ab,von=E.von||n0;E.nr.textContent=st.start?T('Einführung'):((ab+i0)+' '+T('von')+' '+von);
  E.pk.textContent='';for(let j=0;j<ab;j++)E.pk.append(neu('i','fertig'));E.s.forEach((x,j)=>{if(!x.start)E.pk.append(neu('i',j<E.i?'fertig':j===E.i?'hier':''))});for(let j=ab+n0;j<von;j++)E.pk.append(neu('i'));E.pk.setAttribute('aria-label',(ab+E.i+1)+' '+T('von')+' '+(E.von||E.s.length));
  E.zur.disabled=E.i===0;{const t=T(E.i===E.s.length-1&&(!E.von||ab+n0>=E.von)?'Fertig':'Weiter');E.wei.setAttribute('aria-label',t);E.wei.title=t}{const t=T('Zurück');E.zur.setAttribute('aria-label',t);E.zur.title=t}
  /* the place is chosen once per step (not on every drawing), so that the bubble does not jump */
  const N0=lokal(E.nav.getBoundingClientRect());E.o.classList.toggle('dei-start',!!st.start);E.zur.disabled=E.i===0;if(st.start){const t=T('Los geht’s');E.wei.setAttribute('aria-label',t);E.wei.title=t}
  if(st.start){const kw0=E.k.offsetWidth,kh0=E.k.offsetHeight,x=Math.round((N0.left+N0.right-kw0)/2),y=Math.round(N0.top-kh0-16);E.k.style.left=x+'px';E.k.style.top=y+'px';E.k.dataset.seite='oben';Object.assign(E.pf.style,{left:(kw0/2-6)+'px',top:'',bottom:'-7px',right:''});
    E.mess[E.i]={schritt:E.i+1,titel:st.titel,seite:'leiste',element:0,verdeckt:0,inhalt_verdeckt:0,leiste_verdeckt:0,leiste_ueber_element:0};E.linie.setAttribute('d','');return}
  const kw=E.k.offsetWidth,kh=E.k.offsetHeight;let L=E.L;if(!L||L.i!==E.i||L.w!==W||L.h!==H||Math.abs((L.R?L.R.top:0)-(R?R.top:0))>2||(E.mit&&(L.kh!==kh||Math.abs((L.R?L.R.bottom:0)-(R?R.bottom:0))>2))){L=lage(R,kw,kh);L.i=E.i;L.kh=kh;L.w=W;L.h=H;L.R=R;E.L=L}
  E.k.style.left=Math.round(L.x)+'px';E.k.style.top=Math.round(L.y)+'px';E.k.dataset.seite=L.s;
  if(R&&L.s!=='frei'){const kl=(v,a,b)=>Math.max(a,Math.min(b,v));if(L.s==='rechts'||L.s==='links')Object.assign(E.pf.style,{top:kl((R.top+R.bottom)/2-L.y-6,14,kh-26)+'px',left:L.s==='rechts'?'-7px':'',right:L.s==='links'?'-7px':'',bottom:''});
    else Object.assign(E.pf.style,{left:kl((R.left+R.right)/2-L.x-6,14,kw-26)+'px',top:L.s==='unten'?'-7px':'',bottom:L.s==='oben'?'-7px':'',right:''})}
  E.linie.setAttribute('d','');
  const N=lokal(E.nav.getBoundingClientRect());E.mess[E.i]={schritt:E.i+1,titel:st.titel,seite:L.s,element:R?Math.round((R.right-R.left)*(R.bottom-R.top)):0,verdeckt:Math.round(flaeche(L.B,R)),inhalt_verdeckt:Math.round(L.inh||0),leiste_verdeckt:Math.round(flaeche(L.B,N)),leiste_ueber_element:Math.round(flaeche(N,R))}}
async function inSicht(st){const e=element(st.ziel);if(!e||!e.scrollIntoView)return;if(e.immer){e.scrollIntoView();await warte(60);return}const R=e.getBoundingClientRect(),N=E.nav.getBoundingClientRect(),K0=kopfH();
  if(R.top<K0+8||R.bottom>N.top-12){e.scrollIntoView({block:R.height>N.top-K0-40?'start':'center',behavior:'auto'});await warte(60)}}
async function zeige(i){if(!E)return;if(i<0)i=0;if(i>=E.s.length){beenden(true);return}E.i=i;E.L=null;const st=E.s[i];E.ring.hidden=true;E.k.style.visibility='hidden';
  if(st.vorbereiten){try{await st.vorbereiten()}catch(e){}}
  for(let n=0;n<50&&E&&!st.start&&!rechteck(st.ziel);n++)await warte(100);if(!E)return;if(E.tu){schrift(st);E.L=null;malen()}await inSicht(st);
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));await warte(120);if(!E)return;E.L=null;malen();E.k.style.visibility='';let fo=null;try{fo=st.fokus&&st.fokus()}catch(e){}(fo||E.wei).focus({preventScroll:true})}
function beenden(fertig){if(!E)return;if(E.mit){try{const a=document.activeElement;if(a&&E.o.contains(a))a.blur()}catch(e){}}const b=E.beendet;E.o.remove();E.wo.style.removeProperty('--dei-h');document.documentElement.classList.remove('dei-auf');if(E.platz!=null){if(E.platz)document.documentElement.style.setProperty('--unten-h',E.platz);else document.documentElement.style.removeProperty('--unten-h');dispatchEvent(new Event('resize'))}
  document.removeEventListener('keydown',E.taste,true);removeEventListener('resize',E.mal);removeEventListener('scroll',E.mal,true);clearInterval(E.iv);E=null;if(b)b(!!fertig)}
function starten(schritte,opt){beenden();opt=opt||{};const T=opt.T||(s=>s);
  let v=opt.variante;if(!v){try{v=localStorage.getItem('digi.einf.variante')}catch(e){}}v=v==='b'?'b':'a';const o=neu('div','dei v'+v);o.setAttribute('role','dialog');if(opt.mitmachen)o.classList.add('dei-mit');o.setAttribute('aria-modal',String(!opt.mitmachen));o.setAttribute('aria-label',T('Einführung')+(opt.name?' · '+opt.name:''));
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('class','dei-dunkel');svg.setAttribute('aria-hidden','true');const pfad=document.createElementNS('http://www.w3.org/2000/svg','path');pfad.setAttribute('fill-rule','evenodd');svg.append(pfad);const linie=document.createElementNS('http://www.w3.org/2000/svg','path');linie.setAttribute('class','dei-linie');svg.append(linie);
  const ring=neu('div','dei-ring');const k=neu('div','dei-kasten');const pf=neu('span','dei-pfeil');pf.setAttribute('aria-hidden','true');const nr=neu('span','dei-nr');const h=neu('h3');const p=neu('p');p.setAttribute('aria-live','polite');k.append(pf,nr,h,p);const tu=opt.mitmachen?neu('p','dei-tu'):null;if(tu){tu.setAttribute('aria-live','polite');k.append(tu)}
  const nav=neu('div','dei-nav');nav.setAttribute('role','group');nav.setAttribute('aria-label',T('Einführung blättern'));
  const zur=neu('button','dei-zur');zur.innerHTML='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12.5 4.5 7 10l5.5 5.5"/></svg>';const pk=neu('span','dei-punkte');pk.setAttribute('role','img');const wei=neu('button','dei-wei');wei.innerHTML='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7.5 4.5 13 10l-5.5 5.5"/></svg>';const zu=neu('button','dei-zu');zu.innerHTML='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 5l5 5-5 5M10.5 5l5 5-5 5"/></svg>';[zur,wei,zu].forEach(b=>b.type='button');
  zu.setAttribute('aria-label',T('Einführung überspringen'));zu.title=T('Einführung überspringen');
  nav.append(zur,pk,wei);k.append(zu);   /* Stufe 7b: close button at the top right of the bubble */o.append(svg,ring,k,nav);const wo=opt.wo||document.body;
  if(opt.kasten){o.classList.add('dei-kiste');const h=Math.min(wo.clientHeight,innerHeight);o.style.height=h+'px';o.style.marginBottom=-h+'px';wo.prepend(o)}else wo.append(o);
  const taste=e=>{if(!E)return;const feld=opt.mitmachen&&e.target&&e.target.closest&&e.target.closest('input,textarea,select,[contenteditable]');if(feld)return;if(opt.mitmachen&&/^Arrow(Left|Right)$/.test(e.key))e.stopPropagation();if(e.key==='Escape'){e.preventDefault();e.stopPropagation();beenden(false)}else if(e.key==='ArrowRight'){e.preventDefault();zeige(E.i+1)}else if(e.key==='ArrowLeft'){e.preventDefault();zeige(E.i-1)}};
  if(opt.willkommen)schritte=[Object.assign({start:true,ziel:null},opt.willkommen)].concat(schritte);
  E={o,wo,kasten:!!opt.kasten,mit:!!opt.mitmachen,tu,fertig:new Set(),ab:(opt.zaehler&&opt.zaehler.ab)||0,von:(opt.zaehler&&opt.zaehler.von)||0,svg,pfad,ring,k,pf,h,p,nr,pk,nav,zur,wei,i:0,s:schritte,v,linie,T,taste,beendet:opt.beendet,mess:[],mal:()=>malen(),wichtig:opt.wichtig||WICHTIG,L:null};zur.onclick=()=>{if(E.s[E.i]&&E.s[E.i].start)beenden(false);else zeige(E.i-1)};wei.onclick=()=>zeige(E.i+1);zu.onclick=()=>beenden(false);
  /* room for the bar: on the PC the page's content moves above the bar (--unten-h), so that it covers nothing; on the phone it stands above the lower tab bar */
  if(opt.platz!==false&&!opt.mitmachen&&innerWidth>760){E.platz=document.documentElement.style.getPropertyValue('--unten-h')||'';document.documentElement.style.setProperty('--unten-h',(nav.offsetHeight+32)+'px');dispatchEvent(new Event('resize'))}
  if(!opt.mitmachen)document.documentElement.classList.add('dei-auf');   /* phone: room at the bottom, so that the last element can scroll above the bar as well */
  document.addEventListener('keydown',taste,true);addEventListener('resize',E.mal);addEventListener('scroll',E.mal,true);E.iv=setInterval(malen,500);zeige(opt.start||0)}
window.digiEinfuehrung={fassung:5,starten,beenden:()=>beenden(false),zeige:i=>zeige(i),get offen(){return !!E},get schritt(){return E?E.i:-1},messung:()=>E?E.mess.slice():[]};
})();
