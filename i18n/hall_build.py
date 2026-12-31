#!/usr/bin/env python3
"""i18n/hall_build.py - v1.1 - builds hall-of-fame.html (English) and hall-of-fame-he.html (Hebrew).
Edit the speakers, the thank-you list and the companies in i18n/hall-v1.1.json, never the two pages. Photos: hall/<id>-v1.1.webp, 320x320 (set "photo" in the JSON).
Nav, footer and base styles come from index.html / he.html. Run after any change: python3 i18n/hall_build.py"""
import html, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = 'https://www.web3devs.org'
D = json.loads((ROOT/'i18n/hall-v1.1.json').read_text(encoding='utf-8'))
E = lambda s: html.escape(s, quote=True)
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLScJ-FVv_E3Ffe3_UzSAYJzcgoYRMPmvjRdtrNWMqSBuuprqqA/viewform'
LOGOS = dict(coinbase=('coinbase.svg','#0052ff'), kaspa=('kaspa.png','#0e0e0e'), starkware=('starkware.svg','#2b2d6e'), rapyd=('rapyd.svg','#0e0e0e'),
 kritt=('kritt-v1.0.png','#0e0e0e'), hacken=('hacken.svg','#0e0e0e'), zama=('zama.svg','#f4f2ef'), mina=('mina.svg','#f4f2ef'), polygon=('polygon.svg','#0e0e0e'),
 metamask=('metamask.svg','#f4f2ef'), arbitrum=('arbitrum.svg','#0e0e0e'), utila=('utila.png','#0e0e0e'), ginger=('ginger-security.png','#f4f2ef'),
 oneinch=('1inch.png','#ffffff'), soda=('soda-labs-v1.0.svg','#0e0e0e'), ethereum=('ethereum.svg','#0e0e0e'), altshuler=('altshuler-shaham-white-v1.0.svg','#0e0e0e'),
 checkpoint=('checkpoint.svg','#0e0e0e'), lava=('lava.png','#0e0e0e'), certora=('certora.png','#0e0e0e'), tres=('tres.svg','#f4f2ef'), aztec=('aztec.svg','#0e0e0e'), fireblocks=('fireblocks.svg','#0e0e0e'), o1labs=('o1labs.svg','#0e0e0e'),
 hypernative=('hypernative.svg','#0e0e0e'), hyperliquid=('hyperliquid.svg','#0e0e0e'), dynamic=('dynamic.svg','#0e0e0e'), datail=('datail.png','#0e0e0e'),
 gny=('gny-v1.0.png','#0e0e0e'), snc=('snc-v1.0.png','#0e0e0e'), masterkey=('masterkey-v1.0.png','#0e0e0e'))
MONTHS = dict(en='January February March April May June July August September October November December'.split(),
              he='ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר'.split())
CSS = '''
  /* ---- hall of fame ---- */
  .nav-links a[aria-current]{color:var(--yellow);}
  .hof{position:relative;z-index:1;}
  .hof-hero{position:relative;overflow:hidden;padding:56px 24px 0;text-align:center;}
  .hof-beam{position:absolute;top:-60px;left:50%;width:min(620px,86vw);height:760px;margin-left:calc(min(620px,86vw) / -2);pointer-events:none;
    background:linear-gradient(to bottom,rgba(248,219,76,.30),rgba(248,219,76,0) 82%);clip-path:polygon(47% 0,53% 0,100% 100%,0 100%);transform-origin:50% 0;}
  .hof-beam.l{transform:translateX(-30vw) rotate(-20deg);animation:hof-l 9s ease-in-out infinite alternate;}
  .hof-beam.r{transform:translateX(30vw) rotate(20deg);animation:hof-r 11s ease-in-out infinite alternate;}
  @keyframes hof-l{to{transform:translateX(-30vw) rotate(-34deg);}}
  @keyframes hof-r{to{transform:translateX(30vw) rotate(34deg);}}
  .hof-hero h1{position:relative;font-family:var(--disp);font-weight:500;font-size:clamp(46px,9vw,112px);letter-spacing:-0.065em;line-height:.98;margin:0;}
  html[lang=he] .hof-hero h1{letter-spacing:-0.02em;}
  .hof-hero p{position:relative;font-family:var(--disp);font-size:clamp(17px,1.9vw,22px);line-height:1.45;color:#c9c6c2;max-width:560px;margin:18px auto 0;}
  .hof-jump{position:relative;display:flex;justify-content:center;flex-wrap:wrap;gap:4px 8px;margin-top:20px;}
  .hof-jump a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;font:500 16px var(--disp);color:var(--yellow);text-decoration:underline;text-decoration-color:rgba(248,219,76,.4);text-underline-offset:6px;}
  .hof-jump a:hover{text-decoration-color:var(--yellow);}
  /* the turning ring of medals: turns by itself, and by mouse, finger, arrow keys or the two buttons */
  .ring-box{--r:min(39vw,440px);--m:min(20vw,128px);position:relative;height:calc(var(--m) * 1.6 + var(--r) * .25);margin-top:18px;perspective:1100px;perspective-origin:50% -10%;
    cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none;outline:0;}
  .ring-box.held,.ring-box.held button{cursor:grabbing;}
  .ring-box:focus-visible{outline:2px solid var(--yellow);outline-offset:-2px;border-radius:24px;}
  .ring-box::after{content:"";position:absolute;left:50%;bottom:4px;width:min(1000px,96vw);height:84px;margin-left:calc(min(1000px,96vw) / -2);border-radius:50%;pointer-events:none;
    background:radial-gradient(closest-side,rgba(255,21,22,.55),rgba(255,21,22,0));}
  .ring{position:absolute;left:50%;top:44px;width:0;height:0;transform-style:preserve-3d;will-change:transform;}
  .ring img{pointer-events:none;-webkit-user-drag:none;}
  .ring-go{position:relative;z-index:2;display:flex;align-items:center;justify-content:center;gap:14px;margin-top:6px;color:#c9c6c2;font:500 15px var(--disp);direction:ltr;}
  .ring-go button{width:44px;height:44px;border-radius:50%;border:1px solid rgba(248,219,76,.5);background:transparent;color:var(--yellow);font:400 22px/1 var(--disp);cursor:pointer;}
  .ring-go button:hover{background:var(--yellow);color:#0e0e0e;}
  .ring button{position:absolute;width:var(--m);height:var(--m);left:calc(var(--m) / -2);top:0;padding:0;border:0;background:none;cursor:pointer;transform-style:preserve-3d;
    transform:rotateY(calc(var(--i) * 30deg)) translateZ(var(--r));}
  .ring .medal{position:absolute;inset:0;width:100%;backface-visibility:hidden;}
  .ring .back{position:absolute;inset:0;border-radius:50%;backface-visibility:hidden;transform:rotateY(180deg);background:radial-gradient(circle at 50% 38%,#7d6716,#3a2f08 70%);border:5px solid #6d5a14;}
  /* a medal: gold rim, then a portrait, a company logo or initials */
  .medal{display:block;position:relative;aspect-ratio:1;border-radius:50%;
    background:conic-gradient(from 210deg,#fff3b0,#f8db4c 12%,#a8820f 27%,#f8db4c 40%,#fff6c8 50%,#d6ac1f 62%,#8f6d0a 76%,#f8db4c 90%,#fff3b0);
    box-shadow:0 10px 30px rgba(0,0,0,.5);transition:transform .35s cubic-bezier(.2,.8,.3,1.3),box-shadow .25s ease;}
  .face{position:absolute;inset:5.5%;display:flex;align-items:center;justify-content:center;border-radius:50%;overflow:hidden;border:2px solid #0e0e0e;background:#161616;}
  .face img{display:block;width:100%;height:100%;object-fit:cover;}
  .face.logo img{width:66%;height:44%;object-fit:contain;}
  .face.ini{background:radial-gradient(circle at 50% 30%,#3b0b0c,#141010 75%);color:var(--yellow);font:500 34px/1 var(--disp);letter-spacing:-0.04em;}
  /* finding someone */
  .hof-tools{position:relative;max-width:1224px;margin:0 auto;padding:44px 24px 0;text-align:center;}
  .hof-row{display:flex;gap:12px;max-width:640px;margin:0 auto;}
  .hof-search{flex:1;min-width:0;height:54px;padding:0 20px;border-radius:14px;border:1px solid rgba(255,255,255,.22);background:#161616;color:var(--ink);font:400 17px var(--body);}
  .hof-search::placeholder{color:#9a9896;}
  .hof-search:focus,.hof button:focus-visible,.hof a:focus-visible,.hof-d button:focus-visible,.hof-d a:focus-visible{outline:2px solid var(--yellow);outline-offset:3px;}
  .hof-any{flex:none;height:54px;padding:0 22px;border:0;border-radius:14px;background:var(--yellow);color:#0e0e0e;font:500 16px var(--disp);cursor:pointer;}
  .hof-any:hover{background:#ffe978;}
  .hof-chips{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:20px auto 0;}
  .hof-chips button{min-height:44px;padding:0 16px;border-radius:999px;border:1px solid rgba(255,255,255,.18);background:transparent;font:500 15px/1.2 var(--disp);color:var(--ink);cursor:pointer;}
  .hof-chips button:hover{border-color:var(--yellow);}
  .hof-chips button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#0e0e0e;}
  /* the wall */
  .wall{list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:40px 22px;max-width:1224px;margin:0 auto;padding:52px 24px 30px;}
  .wall li{min-width:0;}
  .wall li[hidden]{display:none;}
  .sp{display:block;width:100%;white-space:normal;padding:0;border:0;background:none;color:var(--ink);text-align:center;cursor:pointer;font-family:var(--body);text-decoration:none;}
  .sp .medal{width:min(126px,100%);margin:0 auto 14px;}
  .sp:hover .medal,.sp:focus-visible .medal{transform:translateY(-6px) rotate(-7deg) scale(1.05);box-shadow:0 0 0 6px rgba(248,219,76,.16),0 18px 46px rgba(248,219,76,.30);}
  .sp b{display:block;font:500 17px/1.25 var(--disp);letter-spacing:-0.02em;overflow-wrap:break-word;}
  .sp .org{display:block;margin-top:4px;font-size:14px;line-height:1.4;color:#a9a7a4;overflow-wrap:break-word;}
  .sp .medal.open{background:none;border:2px dashed rgba(248,219,76,.7);box-shadow:none;}
  .sp .medal.open .face{background:none;border:0;color:var(--yellow);font:400 46px/1 var(--disp);}
  .hof-d li em{flex:none;font-style:normal;font-size:14px;color:#a9a7a4;}
  /* thank you, and the companies */
  .hof-sec{position:relative;max-width:1224px;margin:0 auto;padding:110px 24px 0;scroll-margin-top:20px;}
  .hof-sec h2{font-family:var(--disp);font-weight:500;font-size:clamp(38px,6.6vw,80px);letter-spacing:-0.06em;line-height:1.02;margin:0;text-align:center;}
  html[lang=he] .hof-sec h2{letter-spacing:-0.02em;}
  .hof-sec .lead{font-family:var(--disp);font-size:clamp(17px,1.9vw,21px);line-height:1.5;color:#c9c6c2;max-width:640px;margin:18px auto 0;text-align:center;}
  .thx h2{color:var(--yellow);}
  .thx ul{list-style:none;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px 36px;margin:56px 0 0;padding:0;}
  .thx li{display:flex;align-items:flex-start;gap:18px;min-width:0;}
  .thx .medal{flex:none;width:92px;box-shadow:0 0 0 5px rgba(255,21,22,.18),0 10px 30px rgba(255,21,22,.28);}
  .thx .t{min-width:0;}
  .thx b{display:block;font:500 20px/1.2 var(--disp);letter-spacing:-0.02em;}
  .thx small{display:block;margin-top:3px;font-size:14px;line-height:1.4;color:var(--yellow);}
  .thx p{margin:8px 0 0;font-size:15px;line-height:1.55;color:#c9c6c2;}
  .thx p a{display:inline-block;color:var(--ink);text-decoration:underline;text-underline-offset:4px;}
  .cos h3{font:500 clamp(20px,2.4vw,26px)/1.25 var(--disp);letter-spacing:-0.03em;text-align:center;margin:64px 0 22px;}
  html[lang=he] .cos h3{letter-spacing:0;}
  .cos ul{list-style:none;display:flex;flex-wrap:wrap;justify-content:center;gap:20px 16px;margin:0;padding:0;}
  .cos li{width:178px;min-width:0;text-align:center;}
  .plate{display:flex;align-items:center;justify-content:center;width:100%;height:92px;padding:0 16px;border-radius:16px;border:1px solid rgba(255,255,255,.16);background:#141212;color:var(--ink);font:500 17px/1.25 var(--disp);letter-spacing:-0.02em;}
  button.plate,button.pill{cursor:pointer;transition:border-color .2s ease,transform .2s ease;}
  button.plate:hover,button.pill:hover{border-color:var(--yellow);transform:translateY(-3px);}
  .plate img{display:block;max-width:100%;width:128px;height:46px;object-fit:contain;}
  .cos li > span{display:block;margin-top:9px;font-size:14px;line-height:1.4;color:#a9a7a4;}
  .cos .pills{gap:10px;margin-top:26px;} .cos .pills li{width:auto;}
  .pill{min-height:44px;padding:0 18px;border-radius:999px;border:1px solid rgba(255,255,255,.2);background:transparent;color:var(--ink);font:500 15px/1.2 var(--disp);}
  .hof-none{text-align:center;color:#a9a7a4;font-size:17px;padding:30px 24px 60px;margin:0;}
  .hof-src{display:none;}
  /* one speaker in the spotlight */
  .hof-d{width:min(600px,calc(100vw - 32px));max-height:calc(100dvh - 32px);padding:0;border:1px solid rgba(248,219,76,.4);border-radius:26px;background:#121010;color:var(--ink);overflow:hidden auto;text-align:center;}
  .hof-d::backdrop{background:rgba(6,5,5,.84);}
  .hof-d .light{position:absolute;top:0;left:50%;width:420px;height:330px;margin-left:-210px;pointer-events:none;
    background:linear-gradient(to bottom,rgba(248,219,76,.42),rgba(248,219,76,0));clip-path:polygon(42% 0,58% 0,100% 100%,0 100%);}
  .hof-d .in{position:relative;padding:44px 28px 28px;}
  .hof-d .medal{width:176px;margin:0 auto 20px;}
  .hof-d .face.ini{font-size:58px;}
  .hof-d.flip .medal{animation:hof-flip .9s cubic-bezier(.2,.7,.2,1);}
  @keyframes hof-flip{from{transform:rotateY(540deg) scale(.55);}to{transform:none;}}
  .hof-d h2{font:500 clamp(26px,5vw,36px)/1.1 var(--disp);letter-spacing:-0.04em;margin:0;}
  .hof-d .role{font-size:16px;line-height:1.5;color:#c9c6c2;margin:8px 0 0;}
  .hof-d ul{list-style:none;margin:24px 0 0;padding:0;text-align:start;border-top:1px solid rgba(255,255,255,.14);}
  .hof-d li{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 0;border-bottom:1px solid rgba(255,255,255,.14);}
  .hof-d li > span{min-width:0;}
  .hof-d li i{display:block;font:500 16px/1.35 var(--disp);unicode-bidi:plaintext;text-align:start;}
  [dir=rtl] .hof-d li i{text-align:right;}
  .hof-d li small{display:block;font-size:14px;line-height:1.4;color:#a9a7a4;margin-top:3px;}
  .hof-d li a{flex:none;display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:var(--yellow);color:#0e0e0e;font:500 15px var(--disp);}
  .hof-d li a:hover{background:#ffe978;}
  .hof-d .go{display:flex;justify-content:space-between;gap:12px;margin-top:22px;}
  .hof-d .go button{min-height:44px;padding:0 18px;border-radius:12px;border:1px solid rgba(255,255,255,.25);background:transparent;color:var(--ink);font:500 15px var(--disp);cursor:pointer;}
  .hof-d .go button:hover{border-color:var(--yellow);}
  @media (max-width:600px){
    .hof-hero{padding-top:40px;}
    .hof-row{flex-wrap:wrap;} .hof-search{flex-basis:100%;} .hof-any{width:100%;}
    .hof-chips{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;margin-inline:-24px;padding:2px 24px 6px;scrollbar-width:none;} .hof-chips::-webkit-scrollbar{display:none;} .hof-chips button{flex:none;}
    .wall{grid-template-columns:repeat(3,minmax(0,1fr));gap:30px 12px;padding:36px 16px 20px;}
    .sp b{font-size:15px;} .sp .org{font-size:13px;} .sp .medal{margin-bottom:10px;}
    .hof-sec{padding:84px 20px 0;} .thx ul{grid-template-columns:minmax(0,1fr);gap:30px;margin-top:40px;} .thx .medal{width:80px;}
    .cos ul{gap:18px 12px;} .cos li{width:calc((100% - 12px) / 2);} .plate{height:84px;padding:0 12px;font-size:16px;} .plate img{width:112px;height:40px;}
    .hof-d .in{padding:36px 18px 20px;} .hof-d .medal{width:148px;}
  }
  @media (min-width:601px) and (max-width:980px){.thx ul{grid-template-columns:repeat(2,minmax(0,1fr));}}
  @media (prefers-reduced-motion: reduce){.plate,.pill{transition:none;} .hof-beam.l,.hof-beam.r,.hof-d.flip .medal{animation:none;} .medal{transition:none;}}
'''
JS = '''<script>
/* hall of fame: ring of medals, search, topics and the spotlight */
(function(){
  var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,$=function(i){return document.getElementById(i);},wall=$('wall'),items=[].slice.call(wall.querySelectorAll('li[data-q]')),
    q=$('hofq'),none=$('hofnone'),chips=[].slice.call(document.querySelectorAll('.hof-chips button')),d=$('hofd'),body=$('hofbody'),tag='',only='',at=0;
  function shown(){return items.filter(function(l){return !l.hidden;});}
  function run(){
    var words=q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean),n=0;
    items.forEach(function(l){
      var t=l.getAttribute('data-q'),ok=only?(' '+only+' ').indexOf(' '+l.getAttribute('data-id')+' ')>-1:(!tag||(' '+l.getAttribute('data-t')+' ').indexOf(' '+tag+' ')>-1)&&words.every(function(w){return t.indexOf(w)>-1;});
      l.hidden=!ok; if(ok) n++;
    });
    none.hidden=n>0;
  }
  function show(l){
    at=items.indexOf(l); body.textContent='';
    body.appendChild(l.querySelector('.medal').cloneNode(true));
    body.appendChild(l.querySelector('.hof-src').content.cloneNode(true));
    d.classList.remove('flip'); void d.offsetWidth; d.classList.add('flip');
    if(!d.open) d.showModal(); d.scrollTop=0;
  }
  function step(k){var s=shown(); if(!s.length) s=items; var i=s.indexOf(items[at]); show(s[(i+k+s.length)%s.length]);}
  function any(){var s=shown(); if(!s.length) s=items; var i; do{i=Math.floor(Math.random()*s.length);}while(s.length>1&&s[i]===items[at]); show(s[i]);}
  wall.addEventListener('click',function(e){var b=e.target.closest('button.sp'); if(b) show(b.parentNode);});
  $('hofany').addEventListener('click',any); $('hofnext').addEventListener('click',function(){step(1);}); $('hofprev').addEventListener('click',function(){step(-1);});
  $('hofclose').addEventListener('click',function(){d.close();}); d.addEventListener('click',function(e){if(e.target===d) d.close();});
  d.addEventListener('close',function(){var b=items[at].querySelector('button.sp'); if(b&&!items[at].hidden) b.focus({preventScroll:true});});
  d.addEventListener('keydown',function(e){var r=document.documentElement.dir==='rtl'?-1:1; if(e.key==='ArrowRight') step(r); if(e.key==='ArrowLeft') step(-r);});
  chips.forEach(function(c){c.addEventListener('click',function(){if(only||!c.getAttribute('data-t')){only='';q.value='';} tag=c.getAttribute('data-t');chips.forEach(function(x){x.setAttribute('aria-pressed',String(x===c));});run();});});
  q.addEventListener('input',function(){only='';run();}); run();
  /* a company shows the people who spoke from there */
  [].forEach.call(document.querySelectorAll('.cos [data-who]'),function(b){b.addEventListener('click',function(){
    only=b.getAttribute('data-who'); q.value=b.getAttribute('data-n'); tag=''; chips.forEach(function(x,i){x.setAttribute('aria-pressed',String(i===0));}); run();
    if(wall.scrollIntoView) $('hoftools').scrollIntoView({behavior:still?'auto':'smooth',block:'start'}); var f=shown()[0]; if(f) f.querySelector('button.sp').focus({preventScroll:true});
  });});
  /* the ring: twelve portraits in a new order on every visit. A medal that passes behind comes back as somebody else, so everyone gets a turn in front */
  var ring=$('ring'),box=$('ringbox'),pool=items.filter(function(l){return l.querySelector('.face.pic');}),slots=[],N=12;
  for(var i=pool.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=pool[i];pool[i]=pool[j];pool[j]=t;}
  function put(s){
    if(s.l) pool.push(s.l); s.l=pool.shift(); if(s.m) s.b.removeChild(s.m);
    s.m=s.b.insertBefore(s.l.querySelector('.medal').cloneNode(true),s.b.firstChild);
    [].forEach.call(s.m.querySelectorAll('img'),function(m){m.loading='eager';m.draggable=false;});
  }
  for(i=0;i<N;i++){(function(i){
    var b=document.createElement('button'),k=document.createElement('span'),s={b:b,turn:0}; b.type='button'; b.tabIndex=-1; b.setAttribute('aria-hidden','true'); b.style.setProperty('--i',i); k.className='back';
    b.appendChild(k); put(s); s.turn=turn(i,0); b.addEventListener('click',function(){show(s.l);}); ring.appendChild(b); slots.push(s);
  })(i);}
  function turn(i,a){return Math.floor((i*360/N+a+180)/360);}
  var a=0,v=0,idle=still?0:-4,last=0,held=false,moved=false,x0=0,px=0,pt=0,goal=null,over=false,seen=true;
  function draw(){ring.style.transform='rotateY('+a.toFixed(3)+'deg)'; slots.forEach(function(s,i){var n=turn(i,a); if(n!==s.turn){s.turn=n; put(s);}});}
  function perPx(){return 57.3/Math.max(120,Math.min(window.innerWidth*.39,440));}
  function frame(now){
    var dt=Math.min(.05,(now-last)/1000||0); last=now;
    if(!held){
      if(goal!==null){var g=(goal-a)*Math.min(1,dt*7); a+=g; if(Math.abs(goal-a)<.05){a=goal;goal=null;v=0;}}
      else{var to=d.open?0:over?idle*.25:idle; v+=(to-v)*Math.min(1,dt*(Math.abs(v)>12?1.6:3)); a+=v*dt;}
      draw();
    }
    if(seen) requestAnimationFrame(frame); else last=0;
  }
  function nudge(k){goal=(goal===null?a:goal)+k*360/N; if(still){a=goal;goal=null;draw();}}
  box.addEventListener('pointerdown',function(e){if(e.button) return; held=true;moved=false;goal=null;v=0;x0=px=e.clientX;pt=e.timeStamp;});
  window.addEventListener('pointermove',function(e){
    if(!held) return; if(!moved){if(Math.abs(e.clientX-x0)<6) return; moved=true; px=e.clientX; box.classList.add('held'); try{box.setPointerCapture(e.pointerId);}catch(_){}}
    var da=(e.clientX-px)*perPx(),dt=Math.max(1,e.timeStamp-pt)/1000; a+=da; v=v*.6+.4*Math.max(-420,Math.min(420,da/dt)); px=e.clientX; pt=e.timeStamp; draw();
  });
  function drop(e){if(!held) return; held=false; box.classList.remove('held'); if(still||e.timeStamp-pt>90) v=0; if(!moved) v=0; else setTimeout(function(){moved=false;},0);}
  window.addEventListener('pointerup',drop); window.addEventListener('pointercancel',drop);
  box.addEventListener('click',function(e){if(moved){e.stopPropagation();e.preventDefault();}},true);
  box.addEventListener('dragstart',function(e){e.preventDefault();});
  box.addEventListener('pointerenter',function(e){over=e.pointerType!=='touch';}); box.addEventListener('pointerleave',function(){over=false;});
  box.addEventListener('wheel',function(e){if(Math.abs(e.deltaX)>Math.abs(e.deltaY)){e.preventDefault();goal=null;v=0;a-=e.deltaX*perPx();draw();}},{passive:false});
  box.addEventListener('keydown',function(e){if(e.key==='ArrowRight'){nudge(1);e.preventDefault();} if(e.key==='ArrowLeft'){nudge(-1);e.preventDefault();}});
  $('ringl').addEventListener('click',function(){nudge(-1);}); $('ringr').addEventListener('click',function(){nudge(1);});
  draw(); requestAnimationFrame(frame);
  if('IntersectionObserver' in window) new IntersectionObserver(function(es){var on=es[es.length-1].isIntersecting; if(on&&!seen){seen=true;requestAnimationFrame(frame);} else seen=on;}).observe(box);
})();
/* language menu: close on an outside click or Escape */
(function(){var d=document.querySelector('.lang');if(!d)return;
  document.addEventListener('click',function(e){if(!d.contains(e.target))d.open=false;});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')d.open=false;});
})();
</script>'''

def initials(n):
    w = [x for x in re.sub(r'(Prof\.|Dr\.|, Ph\.D\.)', '', n).split() if x[0].isupper()] or [n]
    return (w[0][0] + (w[-1][0] if len(w) > 1 else '')).upper()

def face(p):
    if p.get('photo'): c = f'<span class="face pic"><img src="hall/{p["id"]}-v1.1.webp" alt="" width="320" height="320" loading="lazy"></span>'
    elif p.get('logo'): c = f'<span class="face logo" style="background:{LOGOS[p["logo"]][1]}"><img src="speakers/{LOGOS[p["logo"]][0]}" alt="" loading="lazy"></span>'
    else: c = f'<span class="face ini">{E(initials(p["name"]))}</span>'
    return f'<span class="medal" aria-hidden="true">{c}</span>'

def page(lang):
    i = ['en', 'he'].index(lang); U = D['ui']; u = lambda k: U[k][i]
    pick = lambda v: v[i] if isinstance(v, list) else v
    flat = lambda v: v if isinstance(v, str) else ' '.join(v)
    when = lambda s: f'{MONTHS[lang][int(s[5:7])-1]} {s[:4]}'
    other = (ROOT/('index.html' if lang == 'en' else 'he.html')).read_text(encoding='utf-8')
    style = other[other.index('<style>')+7:other.index('</style>')]
    nav = other[other.index('<nav class="nav">'):other.index('</nav>')+6].replace(' reveal"', '"').replace('class="reveal" ', '')
    foot = other[other.index('<footer class="site-footer"'):other.index('</footer>')+9].replace('band-head reveal', 'band-head')
    home = '/' if lang == 'en' else '/he'
    for k in ('about', 'contact'): nav = nav.replace(f'href="#{k}"', f'href="{home}#{k}"')
    nav = nav.replace('href="#"', f'href="{home}"'); foot = foot.replace('href="#"', f'href="{home}"')
    nav = nav.replace('href="/" hreflang="en"', 'href="/hall-of-fame" hreflang="en"').replace('href="/he" hreflang="he"', 'href="/hall-of-fame-he" hreflang="he"')
    here = 'hall-of-fame' if lang == 'en' else 'hall-of-fame-he'
    nav = nav.replace(f'href="{here}"', f'href="{here}" aria-current="page"')
    fonts = re.search(r'<link href="https://fonts[^>]+>', other)[0]
    cards = ''
    for p in D['speakers']:
        talks = ''
        for t in sorted(p['talks'], key=lambda t: t['date'], reverse=True):
            sub = when(t['date']) + (f' · {pick(t["then"])}' if t.get('then') else '')
            link = f'<a href="https://www.youtube.com/watch?v={t["video"]}" target="_blank" rel="noopener noreferrer">{E(u("watch"))}</a>' if t.get('video') else f'<em>{E(u("norec"))}</em>'
            talks += f'<li><span><i>{E(pick(t["title"]))}</i><small>{E(sub)}</small></span>{link}</li>'
        find = ' '.join([p['name'], ' '.join(p.get('find', [])), p['role'], p['org'], *(flat(t['title']) + ' ' + t['date'][:4] + ' ' + flat(t.get('then', '')) for t in p['talks']),
                         *(flat(D['topics'][k]) for k in p['tags'])]).lower()
        cards += (f'<li data-id="{p["id"]}" data-t="{" ".join(p["tags"])}" data-q="{E(find)}"><button type="button" class="sp" aria-haspopup="dialog">{face(p)}<b dir="ltr">{E(p["name"])}</b><span class="org" dir="ltr">{E(p["org"])}</span></button>'
                  f'<template class="hof-src"><h2 dir="ltr">{E(p["name"])}</h2><p class="role" dir="ltr">{E(", ".join(x for x in (p["role"], p["org"]) if x))}</p><ul>{talks}</ul></template></li>\n')
    thanks = ''
    for v in D['thanks']:
        more = f' <a href="{v["link_he"][0]}" target="_blank" rel="noopener noreferrer">{E(v["link_he"][1])}</a>' if lang == 'he' and v.get('link_he') else ''
        thanks += f'<li>{face(v)}<div class="t"><b>{E(v["name"])}</b><small>{E(pick(v["role"]))}</small><p>{E(pick(v["did"]))}{more}</p></div></li>\n'
    names = {p['id']: p['name'] for p in D['speakers']}
    cos = ''
    for g in D['companies']:
        big = small = ''
        for x in g['items']:
            who = x.get('who', []); pill = who and not x.get('logo')
            act = f'<button type="button" class="{"pill" if pill else "plate"}" data-who="{" ".join(who)}" data-n="{E(x["name"])}"' if who else '<div class="plate"'
            if x.get('logo'): fn, bg = LOGOS[x['logo']]; act += f' style="background:{bg}"'; inner = f'<img src="speakers/{fn}" alt="{E(x["name"])}" loading="lazy">'
            else: inner = f'<bdi>{E(x["name"])}</bdi>'
            tag = f'{act}>{inner}</{"button" if who else "div"}>'
            note = pick(x['note']) if x.get('note') else ', '.join(names[w] for w in who)
            if pill: small += f'<li>{tag}</li>'
            else: big += f'<li>{tag}' + (f'<span>{E(note)}</span>' if note else '') + '</li>\n'
        cos += f'<h3>{E(pick(g["title"]))}</h3>\n' + (f'<ul>{big}</ul>\n' if big else '') + (f'<ul class="pills">{small}</ul>\n' if small else '')
    chips = f'<button type="button" data-t="" aria-pressed="true">{E(u("all"))}</button>' + ''.join(f'<button type="button" data-t="{k}" aria-pressed="false">{E(v[i])}</button>' for k, v in D['topics'].items())
    path = '/' + here
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'url': W+path, 'name': u('title'), 'description': u('desc'), 'inLanguage': lang, 'about': {'@id': W+'/#organization'},
                     'mentions': [{'@type': 'Person', 'name': p['name']} for p in D['speakers']]}, ensure_ascii=False)
    m = lambda k, v: f'<meta {k} content="{E(v)}">\n'
    return f'''<!DOCTYPE html>
<!-- built by i18n/hall_build.py from i18n/hall-v1.1.json: edit that file, not this one -->
<html lang="{lang}"{' dir="rtl"' if lang == 'he' else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(u('title'))}</title>
{m('name="description"', u('desc'))}<meta name="theme-color" content="#0e0e0e">
<link rel="canonical" href="{W}{path}">
<link rel="alternate" hreflang="en" href="{W}/hall-of-fame">
<link rel="alternate" hreflang="he" href="{W}/hall-of-fame-he">
<link rel="alternate" hreflang="x-default" href="{W}/hall-of-fame">
{m('property="og:type"','website')}{m('property="og:title"',u('title'))}{m('property="og:description"',u('desc'))}{m('property="og:url"',W+path)}{m('property="og:image"',W+'/og-image-v1.0.jpg')}{m('name="twitter:card"','summary_large_image')}<script type="application/ld+json">{ld}</script>
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32-v1.0.png">
<link rel="apple-touch-icon" href="apple-touch-icon-180-v1.0.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<style>{style}{CSS}</style>
</head>
<body>
<div class="page">
  <div class="blobs"><div class="blob blob-1"></div><div class="blob blob-2"></div></div>
  {nav}
  <main class="hof">
    <header class="hof-hero">
      <span class="hof-beam l"></span><span class="hof-beam r"></span>
      <h1>{E(u('h1'))}</h1>
      <p>{E(u('sub'))}</p>
      <div class="hof-jump"><a href="#hoftools">{E(u('j1'))}</a><a href="#thanks">{E(u('j2'))}</a><a href="#companies">{E(u('j3'))}</a></div>
      <div class="ring-box" id="ringbox" role="group" tabindex="0" aria-label="{E(u('ring'))}"><div class="ring" id="ring"></div></div>
      <div class="ring-go"><button type="button" id="ringl" aria-label="{E(u('left'))}">&#8249;</button><span>{E(u('spin'))}</span><button type="button" id="ringr" aria-label="{E(u('right'))}">&#8250;</button></div>
    </header>
    <div class="hof-tools" id="hoftools">
      <div class="hof-row"><input class="hof-search" id="hofq" type="search" autocomplete="off" placeholder="{E(u('ph'))}" aria-label="{E(u('ph'))}"><button type="button" class="hof-any" id="hofany">{E(u('any'))}</button></div>
      <div class="hof-chips" role="group" aria-label="{E(u('topics'))}">{chips}</div>
    </div>
    <ul class="wall" id="wall">
{cards}<li><a class="sp" href="{FORM}" target="_blank" rel="noopener noreferrer"><span class="medal open" aria-hidden="true"><span class="face">+</span></span><b>{E(u('you'))}</b><span class="org">{E(u('you2'))}</span></a></li>
    </ul>
    <p class="hof-none" id="hofnone" role="status" hidden>{E(u('none'))}</p>
    <section class="hof-sec thx" id="thanks"><h2>{E(u('th'))}</h2><p class="lead">{E(u('ths'))}</p><ul>
{thanks}</ul></section>
    <section class="hof-sec cos" id="companies"><h2>{E(u('ch'))}</h2><p class="lead">{E(u('chs'))}</p>
{cos}</section>
  </main>
  <dialog class="hof-d" id="hofd" aria-label="{E(u('dlg'))}"><span class="light"></span><div class="in"><div id="hofbody"></div>
    <div class="go"><button type="button" id="hofprev">{E(u('prev'))}</button><button type="button" id="hofclose">{E(u('close'))}</button><button type="button" id="hofnext">{E(u('next'))}</button></div></div></dialog>
  {foot}
  <div class="page-end" style="height:40px"></div>
</div>
{JS}
</body>
</html>
'''
if __name__ == '__main__':
    for l in ('en', 'he'):
        f = 'hall-of-fame.html' if l == 'en' else 'hall-of-fame-he.html'
        s = page(l); (ROOT/f).write_text(s, encoding='utf-8'); print(f, len(s))
