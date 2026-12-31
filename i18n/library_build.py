#!/usr/bin/env python3
"""i18n/library_build.py - v1.3 - builds library.html (English) and library-he.html (Hebrew).
Edit the talks in i18n/library-v1.3.json, never the two pages. Nav, footer and base styles come from index.html.
Run after any change: python3 i18n/library_build.py"""
import html, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = 'https://www.web3devs.org'
D = json.loads((ROOT/'i18n/library-v1.3.json').read_text(encoding='utf-8'))
E = lambda s: html.escape(s, quote=True)
LOGOS = dict(coinbase=('coinbase.svg','#0052ff'), kaspa=('kaspa.png','#0e0e0e'), starkware=('starkware.svg','#2b2d6e'), rapyd=('rapyd.svg','#0e0e0e'),
 kritt=('kritt-v1.0.png','#0e0e0e'), hacken=('hacken.svg','#0e0e0e'), fireblocks=('fireblocks.svg','#0e0e0e'), zama=('zama.svg','#f4f2ef'),
 mina=('mina.svg','#f4f2ef'), polygon=('polygon.svg','#0e0e0e'), metamask=('metamask.svg','#f4f2ef'), arbitrum=('arbitrum.svg','#0e0e0e'),
 utila=('utila.png','#0e0e0e'), aztec=('aztec.svg','#0e0e0e'), ginger=('ginger-security.png','#f4f2ef'), oneinch=('1inch.png','#ffffff'))
CSS = '''
  /* ---- content library ---- */
  .lib{width:100%;max-width:1224px;margin:0 auto;padding:72px 24px 40px;position:relative;z-index:1;}
  .nav-links a[aria-current]{color:var(--yellow);}
  .lib-head{text-align:center;max-width:760px;margin:0 auto;}
  .lib-head h1{font-family:var(--disp);font-weight:500;font-size:clamp(36px,6vw,62px);letter-spacing:-0.06em;line-height:1.04;margin:0;}
  html[lang=he] .lib-head h1{letter-spacing:-0.015em;}
  .lib-head p{font-family:var(--disp);font-size:clamp(17px,1.9vw,22px);line-height:1.45;color:#a9a7a4;margin:16px 0 0;}
  .lib-search{display:block;width:100%;max-width:560px;margin:30px auto 0;height:54px;padding:0 20px;border-radius:14px;border:1px solid rgba(255,255,255,.22);
    background:#161616;color:var(--ink);font:400 17px var(--body);}
  .lib-search::placeholder{color:#9a9896;}
  .lib-search:focus{outline:2px solid var(--yellow);outline-offset:2px;}
  .lib-chips{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:22px auto 0;max-width:980px;}
  .lib-chips a{padding:11px 16px;border-radius:999px;border:1px solid rgba(255,255,255,.18);font:500 15px/1.2 var(--disp);color:var(--ink);transition:border-color .16s ease,color .16s ease;}
  .lib-chips a:hover,.lib-chips a:focus-visible{border-color:var(--yellow);color:var(--yellow);}
  .lib-sec{padding-top:78px;scroll-margin-top:40px;}
  .lib-sec h2{font-family:var(--disp);font-weight:500;font-size:clamp(25px,3.2vw,36px);letter-spacing:-0.04em;line-height:1.15;margin:0;}
  html[lang=he] .lib-sec h2{letter-spacing:0;}
  .lib-sec > p{color:#a9a7a4;font-size:16px;line-height:1.6;max-width:720px;margin:10px 0 26px;}
  .lib-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(256px,1fr));gap:28px 22px;}
  .lc{display:flex;flex-direction:column;color:var(--ink);}
  .lc-top{position:relative;aspect-ratio:16/9;border-radius:12px;overflow:hidden;border:1px solid rgba(255,255,255,.12);display:flex;
    background:radial-gradient(120% 130% at 100% 0%,rgba(255,21,22,.42),rgba(255,21,22,0) 62%),#161616;transition:border-color .2s ease;}
  .lc:hover .lc-top,.lc:focus-visible .lc-top{border-color:rgba(248,219,76,.7);}
  .lc-l{flex:1;display:flex;align-items:center;justify-content:center;padding:0 9%;min-width:0;}
  .lc-l img{display:block;max-width:100%;max-height:44px;width:auto;height:auto;}
  .lc-n{align-self:center;padding:0 20px 18px;font:500 22px/1.2 var(--disp);letter-spacing:-0.03em;overflow-wrap:anywhere;}
  html[lang=he] .lc-n{letter-spacing:0;}
  .lc-t{position:absolute;bottom:9px;inset-inline-end:9px;padding:4px 8px;border-radius:6px;background:rgba(0,0,0,.78);color:#f4f2ef;font:500 12px/1.2 var(--mono);direction:ltr;}
  .lc-play{position:absolute;bottom:9px;inset-inline-start:9px;width:30px;height:30px;border-radius:50%;background:var(--red);display:flex;align-items:center;justify-content:center;}
  .lc-play::before{content:"";border-style:solid;border-width:5px 0 5px 9px;border-color:transparent transparent transparent #fff;margin-left:2px;}
  .lc b{font:500 17px/1.35 var(--disp);letter-spacing:-0.02em;margin-top:13px;unicode-bidi:plaintext;text-align:start;}
  .lc span.who{font-size:15px;line-height:1.45;color:#a9a7a4;margin-top:5px;}
  [dir=rtl] .lc b,[dir=rtl] .lc span.who{text-align:right;}
  .lib-more{margin:26px auto 0;display:flex;background:transparent;height:44px;}
  .lib-sec.short .lc:nth-child(n+7){display:none;}
  .lib-none{display:none;text-align:center;color:#a9a7a4;font-size:17px;padding:60px 0 20px;}
  .lib-credit{margin-top:86px;border-radius:24px;padding:clamp(28px,4.4vw,52px);display:flex;align-items:center;justify-content:space-between;gap:30px;flex-wrap:wrap;
    background:linear-gradient(100deg,rgba(255,21,22,.5),rgba(255,21,22,.06) 84%);}
  [dir=rtl] .lib-credit{background:linear-gradient(-100deg,rgba(255,21,22,.5),rgba(255,21,22,.06) 84%);}
  .lib-credit h2{font:500 clamp(24px,3vw,34px)/1.15 var(--disp);letter-spacing:-0.03em;margin:0;}
  .lib-credit p{max-width:600px;margin:12px 0 0;font-size:16px;line-height:1.6;color:#dedbd8;}
  .lib-credit p a{color:var(--ink);text-decoration:underline;text-underline-offset:3px;}
  @media (max-width:600px){.lib{padding-top:44px;}.lib-sec{padding-top:58px;}.lib-grid{grid-template-columns:minmax(0,1fr);}}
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
/* language menu: close on an outside click or Escape */
(function(){var d=document.querySelector('.lang');if(!d)return;
  document.addEventListener('click',function(e){if(!d.contains(e.target))d.open=false;});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')d.open=false;});
})();
</script>'''

def cover(t, i):
    if t.get('logo'):
        c = ''.join(f'<span class="lc-l" style="background:{LOGOS[k][1]}"><img src="speakers/{LOGOS[k][0]}" alt="" loading="lazy"></span>' for k in t['logo'])
    else: c = f'<span class="lc-n">{E(t["cover"][i] if isinstance(t["cover"], list) else t["cover"])}</span>'
    return f'<span class="lc-top">{c}<span class="lc-play"></span><span class="lc-t">{t["len"]}</span></span>'

def page(lang):
    i = ['en', 'he'].index(lang); U = D['ui']; u = lambda k: U[k][i]
    other = (ROOT/('index.html' if lang == 'en' else 'he.html')).read_text(encoding='utf-8')
    style = other[other.index('<style>')+7:other.index('</style>')]
    nav = other[other.index('<nav class="nav">'):other.index('</nav>')+6].replace(' reveal"', '"').replace('class="reveal" ', '')
    foot = other[other.index('<footer class="site-footer"'):other.index('</footer>')+9].replace('band-head reveal', 'band-head')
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
                      f'{cover(t, i)}<b>{E(title)}</b><span class="who">{E(who)}</span></a>\n')
        more = f'<button type="button" class="btn btn-outline pad-sm lib-more">{E(u("more"))}</button>' if len(s['videos']) > 6 else ''
        secs += f'<section class="lib-sec" id="{s["id"]}">\n<h2>{E(s["name"][i])}</h2>\n<p>{E(s["text"][i])}</p>\n<div class="lib-grid">\n{cards}</div>{more}\n</section>\n'
    chips = ''.join(f'<a href="#{s["id"]}">{E(s["chip"][i])}</a>' for s in D['series'])
    # WebShalom link and credit: Hebrew page only
    credit = '' if lang != 'he' else f'''    <section class="lib-credit">
      <div><h2>{E(u('cr_h'))}</h2><p>{u('cr_p')}</p></div>
      <a class="btn btn-red pad-lg" href="{u('cr_url')}" target="_blank" rel="noopener noreferrer">{E(u('cr_btn'))}</a>
    </section>
'''
    path = '/library' if lang == 'en' else '/library-he'
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'url': W+path, 'name': u('title'), 'description': u('desc'), 'inLanguage': lang,
                     'about': {'@id': W+'/#organization'}, 'hasPart': [{'@type': 'ItemList', 'name': s['name'][i], 'numberOfItems': len(s['videos'])} for s in D['series']]}, ensure_ascii=False)
    m = lambda k, v: f'<meta {k} content="{E(v)}">\n'
    return f'''<!DOCTYPE html>
<!-- built by i18n/library_build.py from i18n/library-v1.3.json: edit that file, not this one -->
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
  <main class="lib">
    <div class="lib-head">
      <h1>{E(u('h1'))}</h1>
      <p>{E(u('sub'))}</p>
      <input class="lib-search" id="libq" type="search" autocomplete="off" placeholder="{E(u('ph'))}" aria-label="{E(u('ph'))}">
      <nav class="lib-chips" aria-label="{E(u('topics'))}">{chips}</nav>
    </div>
    <p class="lib-none" id="libnone" role="status">{E(u('none'))}</p>
{secs}
{credit}  </main>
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
