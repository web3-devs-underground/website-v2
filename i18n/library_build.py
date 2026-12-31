#!/usr/bin/env python3
"""i18n/library_build.py - v2.0 - builds library.html (English) and library-he.html (Hebrew).
Edit the talks in i18n/library-v2.0.json, never the two pages. Banners: talks/VIDEOID-v1.0.webp (720x405), one per talk. Nav, footer and base styles come from index.html.
Run after any change: python3 i18n/library_build.py"""
import html, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = 'https://www.web3devs.org'
D = json.loads((ROOT/'i18n/library-v2.0.json').read_text(encoding='utf-8'))
E = lambda s: html.escape(s, quote=True)
CSS = '''
  /* ---- content library ---- */
  .lib{width:100%;max-width:1224px;margin:0 auto;padding:0 24px 40px;position:relative;z-index:1;}
  .nav-links a[aria-current]{color:var(--yellow);}
  .lib-hero{position:relative;z-index:1;overflow:hidden;isolation:isolate;padding:clamp(60px,9vw,116px) 24px clamp(48px,6vw,76px);}
  .lib-hero > img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;opacity:.62;}
  .lib-hero::before{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(62% 78% at 50% 46%,rgba(14,14,14,.95) 34%,rgba(14,14,14,.62) 100%),linear-gradient(180deg,rgba(14,14,14,.55) 0,rgba(14,14,14,0) 26%,rgba(14,14,14,0) 56%,#0e0e0e 100%);}
  .lib-head{text-align:center;max-width:760px;margin:0 auto;}
  .lib-head h1{font-family:var(--disp);font-weight:500;font-size:clamp(40px,7vw,76px);letter-spacing:-0.06em;line-height:1.02;margin:0;}
  html[lang=he] .lib-head h1{letter-spacing:-0.015em;}
  .lib-head p{font-family:var(--disp);font-size:clamp(17px,1.9vw,22px);line-height:1.45;color:#d6d3d0;margin:18px 0 0;}
  .lib-search{display:block;width:100%;max-width:560px;margin:30px auto 0;height:56px;padding:0 20px;border-radius:14px;border:1px solid rgba(255,255,255,.3);
    background:#121212;color:var(--ink);font:400 17px var(--body);}
  .lib-search::placeholder{color:#a3a19f;}
  .lib-search:focus{outline:2px solid var(--yellow);outline-offset:2px;}
  .lib-bar{position:sticky;top:var(--navh,72px);z-index:20;background:rgba(14,14,14,.94);border-block:1px solid rgba(255,255,255,.08);}
  .lib-chips{display:flex;gap:8px;max-width:1224px;margin:0 auto;padding:12px 24px;overflow-x:auto;scrollbar-width:none;}
  .lib-chips::-webkit-scrollbar{display:none;}
  .lib-chips a{flex:none;padding:10px 15px;border-radius:999px;border:1px solid rgba(255,255,255,.18);font:500 15px/1.2 var(--disp);color:var(--ink);white-space:nowrap;transition:border-color .16s ease,color .16s ease;}
  .lib-chips a:first-child{margin-inline-start:auto;}
  .lib-chips a:last-child{margin-inline-end:auto;}
  .lib-chips a:hover,.lib-chips a:focus-visible{border-color:var(--yellow);color:var(--yellow);}
  .lib-chips a.on{background:var(--yellow);border-color:var(--yellow);color:#0e0e0e;}
  .lib-sec{padding-top:56px;scroll-margin-top:calc(var(--navh,72px) + 24px);}
  .tb{position:relative;isolation:isolate;overflow:hidden;border-radius:22px;border:1px solid rgba(255,255,255,.1);min-height:250px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;
    padding:clamp(26px,3.6vw,44px);background:radial-gradient(70% 130% at 0% 100%,rgba(255,21,22,.34),rgba(255,21,22,0) 70%),#131313;}
  [dir=rtl] .tb{background:radial-gradient(70% 130% at 100% 100%,rgba(255,21,22,.34),rgba(255,21,22,0) 70%),#131313;}
  .tb > img{position:absolute;inset-block:0;inset-inline-end:0;width:58%;height:100%;object-fit:cover;z-index:-1;opacity:.8;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 62%);mask-image:linear-gradient(90deg,transparent 0,#000 62%);}
  [dir=rtl] .tb > img{-webkit-mask-image:linear-gradient(270deg,transparent 0,#000 62%);mask-image:linear-gradient(270deg,transparent 0,#000 62%);}
  .tb .n{font:500 14px/1.2 var(--mono);color:var(--yellow);margin:0 0 12px;}
  .tb h2{font-family:var(--disp);font-weight:500;font-size:clamp(27px,3.7vw,44px);letter-spacing:-0.045em;line-height:1.1;margin:0;max-width:640px;}
  html[lang=he] .tb h2{letter-spacing:0;}
  .tb p{color:#d0cdca;font-size:16px;line-height:1.6;max-width:540px;margin:12px 0 0;}
  .tb a{margin-top:18px;font:500 16px/1.3 var(--disp);color:var(--ink);text-decoration:underline;text-decoration-color:var(--red);text-decoration-thickness:2px;text-underline-offset:6px;padding:6px 0;}
  .tb a:hover,.tb a:focus-visible{color:var(--yellow);}
  .lib-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:34px 24px;margin-top:30px;}
  .lc{display:flex;flex-direction:column;color:var(--ink);min-width:0;}
  .lc-top{position:relative;aspect-ratio:16/9;border-radius:14px;overflow:hidden;background:#161616;}
  .lc-top::after{content:"";position:absolute;inset:0;border-radius:14px;border:1px solid rgba(255,255,255,.14);transition:border-color .2s ease;}
  .lc:hover .lc-top::after,.lc:focus-visible .lc-top::after{border-color:var(--yellow);}
  .lc-top img{display:block;width:100%;height:100%;object-fit:cover;transition:transform .35s ease;}
  .lc:hover .lc-top img{transform:scale(1.03);}
  .lc-t{position:absolute;bottom:9px;right:9px;padding:4px 8px;border-radius:6px;background:rgba(0,0,0,.86);color:#f4f2ef;font:500 12px/1.2 var(--mono);direction:ltr;}
  .lc-play{position:absolute;top:50%;left:50%;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:var(--red);display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .2s ease;}
  .lc:hover .lc-play,.lc:focus-visible .lc-play{opacity:1;}
  .lc-play::before{content:"";border-style:solid;border-width:9px 0 9px 15px;border-color:transparent transparent transparent #fff;margin-left:4px;}
  .lc b{font:500 18px/1.35 var(--disp);letter-spacing:-0.02em;margin-top:14px;unicode-bidi:plaintext;text-align:start;}
  .lc span.who{font-size:15px;line-height:1.45;color:#a9a7a4;margin-top:5px;}
  [dir=rtl] .lc b,[dir=rtl] .lc span.who{text-align:right;}
  @media (prefers-reduced-motion:reduce){.lc-top img,.lc:hover .lc-top img{transition:none;transform:none;}}
  .lib-more{margin:26px auto 0;display:flex;background:transparent;height:44px;}
  .lib-sec.short .lc:nth-child(n+7){display:none;}
  .lib-none{display:none;text-align:center;color:#a9a7a4;font-size:17px;padding:60px 0 20px;}
  .lib-credit{margin-top:86px;border-radius:24px;padding:clamp(28px,4.4vw,52px);display:flex;align-items:center;justify-content:space-between;gap:30px;flex-wrap:wrap;
    background:linear-gradient(100deg,rgba(255,21,22,.5),rgba(255,21,22,.06) 84%);}
  [dir=rtl] .lib-credit{background:linear-gradient(-100deg,rgba(255,21,22,.5),rgba(255,21,22,.06) 84%);}
  .lib-credit h2{font:500 clamp(24px,3vw,34px)/1.15 var(--disp);letter-spacing:-0.03em;margin:0;}
  .lib-credit p{max-width:600px;margin:12px 0 0;font-size:16px;line-height:1.6;color:#dedbd8;}
  .lib-credit p a{color:var(--ink);text-decoration:underline;text-underline-offset:3px;}
  .lib-credit + .lib-credit{margin-top:24px;}
  @media (max-width:700px){.lib-sec{padding-top:44px;}.tb{min-height:0;padding:168px 22px 26px;}.tb > img{width:100%;height:210px;inset-block:0 auto;-webkit-mask-image:linear-gradient(180deg,#000 40%,transparent);mask-image:linear-gradient(180deg,#000 40%,transparent);}
    [dir=rtl] .tb > img{-webkit-mask-image:linear-gradient(180deg,#000 40%,transparent);mask-image:linear-gradient(180deg,#000 40%,transparent);}.lib-grid{gap:28px 20px;}}
'''
JS = '''<script>
/* library: search as you type, and Show all on long topics */
(function(){
  var q=document.getElementById('libq'),none=document.getElementById('libnone'),secs=[].slice.call(document.querySelectorAll('.lib-sec'));
  var open={};
  function run(){
    var words=q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean),seen={},hits=0;
    secs.forEach(function(s){
      var n=0,b=s.querySelector('.lib-more');
      [].forEach.call(s.querySelectorAll('.lc'),function(c){
        var t=c.getAttribute('data-q'),ok=words.every(function(w){return t.indexOf(w)>-1;});
        if(words.length&&ok){ if(seen[c.href]) ok=false; else seen[c.href]=1; }
        c.style.display=ok?'':'none'; if(ok) n++;
      });
      s.style.display=n?'':'none'; hits+=n;
      s.classList.toggle('short',!words.length&&!!b&&!open[s.id]);
      if(b) b.style.display=(words.length||open[s.id])?'none':'';
    });
    none.style.display=hits?'none':'block';
  }
  secs.forEach(function(s){var b=s.querySelector('.lib-more'); if(b) b.addEventListener('click',function(){
    open[s.id]=1;run();var c=s.querySelectorAll('.lc')[6];if(c)c.focus();});});
  q.addEventListener('input',run); run();
})();
/* topic bar: stick under the nav and mark the topic on screen */
(function(){
  var bar=document.querySelector('.lib-chips'),nav=document.querySelector('.nav'),as=[].slice.call(bar.querySelectorAll('a')),cur;
  function size(){document.documentElement.style.setProperty('--navh',nav.offsetHeight+'px');}
  size(); addEventListener('resize',size);
  function mark(){
    var line=nav.offsetHeight+140,on=null;
    as.forEach(function(a){var s=document.getElementById(a.getAttribute('href').slice(1)),r=s.getBoundingClientRect();if(r.height&&r.top<=line&&r.bottom>line)on=a;});
    if(on===cur)return; if(cur){cur.classList.remove('on');cur.removeAttribute('aria-current');} cur=on;
    if(on){on.classList.add('on');on.setAttribute('aria-current','true');var b=bar.getBoundingClientRect(),r=on.getBoundingClientRect();bar.scrollBy({left:r.left+r.width/2-b.left-b.width/2,behavior:'smooth'});}
  }
  var t;addEventListener('scroll',function(){if(!t)t=requestAnimationFrame(function(){t=0;mark();});},{passive:true}); mark();
})();
/* language menu: close on an outside click or Escape */
(function(){var d=document.querySelector('.lang');if(!d)return;
  document.addEventListener('click',function(e){if(!d.contains(e.target))d.open=false;});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')d.open=false;});
})();
</script>'''

def cover(vid, t):
    f = f'talks/{vid}-v1.0.webp'
    assert (ROOT/f).exists(), f
    return f'<span class="lc-top"><img src="{f}" width="720" height="405" alt="" loading="lazy" decoding="async"><span class="lc-play"></span><span class="lc-t">{t["len"]}</span></span>'

def page(lang):
    i = ['en', 'he'].index(lang); U = D['ui']; u = lambda k: U[k][i]
    other = (ROOT/('index.html' if lang == 'en' else 'he.html')).read_text(encoding='utf-8')
    style = other[other.index('<style>')+7:other.index('</style>')]
    nav = other[other.index('<nav class="nav">'):other.index('</nav>')+6].replace(' reveal"', '"').replace('class="reveal" ', '')
    foot = other[other.index('<footer class="site-footer"'):other.index('</footer>')+9].replace('band-head reveal', 'band-head')
    nav, foot = (x.replace('linkedin.com/company/israel-web3-developer-underground', 'linkedin.com/company/web3devsunderground') for x in (nav, foot))
    home = '/' if lang == 'en' else '/he'
    for k in ('about', 'contact'): nav = nav.replace(f'href="#{k}"', f'href="{home}#{k}"')
    nav = nav.replace('href="#"', f'href="{home}"'); foot = foot.replace('href="#"', f'href="{home}"')
    nav = nav.replace('href="/" hreflang="en"', 'href="/library" hreflang="en"').replace('href="/he" hreflang="he"', 'href="/library-he" hreflang="he"')
    here = 'library' if lang == 'en' else 'library-he'
    nav = nav.replace(f'href="{here}"', f'href="{here}" aria-current="page"')
    fonts = re.search(r'<link href="https://fonts[^>]+>', other)[0]
    secs = ''
    for s in D['series']:
        cards = ''
        for vid in s['videos']:
            t = D['talks'][vid]; title, who = (t[k][i] if isinstance(t[k], list) else t[k] for k in ('title', 'who'))
            find = ' '.join(x if isinstance(x, str) else ' '.join(x) for x in (t['title'], t['who'], t.get('find', ''), s['name'])).lower()
            cards += (f'<a class="lc" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" data-q="{E(find)}">'
                      f'{cover(vid, t)}<b>{E(title)}</b><span class="who">{E(who)}</span></a>\n')
        more = f'<button type="button" class="btn btn-outline pad-sm lib-more">{E(u("more"))}</button>' if len(s['videos']) > 6 else ''
        secs += (f'<section class="lib-sec" id="{s["id"]}">\n'
                 f'<header class="tb"><img src="{s["photo"]}" alt="" loading="lazy" decoding="async"><p class="n">{E(u("count").format(n=len(s["videos"])))}</p><h2>{E(s["name"][i])}</h2><p>{E(s["text"][i])}</p>'
                 f'<a href="https://www.youtube.com/playlist?list={s["playlist"]}" target="_blank" rel="noopener noreferrer">{E(u("series"))}</a></header>\n<div class="lib-grid">\n{cards}</div>{more}\n</section>\n')
    chips = ''.join(f'<a href="#{s["id"]}">{E(s["chip"][i])}</a>' for s in D['series'])
    # WebShalom link and credit: Hebrew page only
    credit = '' if lang != 'he' else f'''    <section class="lib-credit">
      <div><h2>{E(u('cr_h'))}</h2><p>{u('cr_p')}</p></div>
      <a class="btn btn-red pad-lg" href="{u('cr_url')}" target="_blank" rel="noopener noreferrer">{E(u('cr_btn'))}</a>
    </section>
'''
    sub = f'''    <section class="lib-credit lib-yt">
      <div><h2>{E(u('yt_h'))}</h2><p>{E(u('yt_p'))}</p></div>
      <a class="btn btn-red pad-lg" href="https://www.youtube.com/@web3devsunderground?sub_confirmation=1" target="_blank" rel="noopener noreferrer">{E(u('sub_btn'))}</a>
    </section>
'''
    path = '/library' if lang == 'en' else '/library-he'
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'url': W+path, 'name': u('title'), 'description': u('desc'), 'inLanguage': lang,
                     'about': {'@id': W+'/#organization'}, 'hasPart': [{'@type': 'ItemList', 'name': s['name'][i], 'numberOfItems': len(s['videos'])} for s in D['series']]}, ensure_ascii=False)
    m = lambda k, v: f'<meta {k} content="{E(v)}">\n'
    return f'''<!DOCTYPE html>
<!-- built by i18n/library_build.py from i18n/library-v2.0.json: edit that file, not this one -->
<html lang="{lang}"{' dir="rtl"' if lang == 'he' else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(u('title'))}</title>
{m('name="description"', u('desc'))}<meta name="theme-color" content="#0e0e0e">
<link rel="canonical" href="{W}{path}">
<link rel="alternate" hreflang="en" href="{W}/library">
<link rel="alternate" hreflang="he" href="{W}/library-he">
<link rel="alternate" hreflang="x-default" href="{W}/library">
{m('property="og:type"','website')}{m('property="og:title"',u('title'))}{m('property="og:description"',u('desc'))}{m('property="og:url"',W+path)}{m('property="og:image"',W+'/talks/og-library-v1.0.jpg')}{m('name="twitter:card"','summary_large_image')}<script type="application/ld+json">{ld}</script>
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
  <header class="lib-hero"><img src="talks/wall-v1.0.webp" width="1800" height="760" alt="" fetchpriority="high">
    <div class="lib-head">
      <h1>{E(u('h1'))}</h1>
      <p>{E(u('sub'))}</p>
      <input class="lib-search" id="libq" type="search" autocomplete="off" placeholder="{E(u('ph'))}" aria-label="{E(u('ph'))}">
    </div>
  </header>
  <div class="lib-bar"><nav class="lib-chips" aria-label="{E(u('topics'))}">{chips}</nav></div>
  <main class="lib">
    <p class="lib-none" id="libnone" role="status">{E(u('none'))}</p>
{secs}
{sub}{credit}  </main>
  {foot}
  <div class="page-end" style="height:40px"></div>
</div>
{JS}
</body>
</html>
'''
if __name__ == '__main__':
    for l, f in (('en', 'library.html'), ('he', 'library-he.html')):
        s = page(l); (ROOT/f).write_text(s, encoding='utf-8'); print(f, len(s))
