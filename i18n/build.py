#!/usr/bin/env python3
"""i18n/build.py - v1.3 - builds he.html, ru.html, fr.html, es.html and de.html from index.html.
index.html (English) is the only page to edit. After any change to it run: python3 i18n/build.py
Translations live in i18n/strings-v1.3.tsv (English, or how it starts, then he, ru, fr, es, de).
The build stops if index.html has visible text with no translation, so no page goes out half translated."""
import html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = 'https://www.web3devs.org'
LANGS = ['he', 'ru', 'fr', 'es', 'de']
META = {
 'he': dict(code='HE', locale='he_IL', label='שפה',
   title='קהילת המפתחים והיזמים של הקריפטו וה־Web3 בישראל | Web3 Devs Underground',
   desc="קהילת מפתחי ה־Web3 הגדולה בישראל. מפתחים, יזמים ובילדרים נפגשים בתל אביב ואונליין סביב קריפטו, בלוקצ'יין, קריפטוגרפיה ופינטק. ללא עלות.",
   og='Web3 Devs Underground | ההאב הגדול בישראל למפתחי Web3',
   fonts='family=Rubik:wght@400;500;600&family=Heebo:wght@400;500;600&'),
 'ru': dict(code='RU', locale='ru_RU', label='Язык',
   title='Сообщество разработчиков крипто и Web3 в Израиле | Web3 Devs Underground',
   desc='Крупнейшее в Израиле Web3-сообщество под руководством разработчиков. Митапы о крипто, блокчейне, криптографии и финтехе в Тель-Авиве и онлайн. Бесплатно.',
   og='Web3 Devs Underground | Крупнейший в Израиле хаб Web3-разработчиков',
   fonts='family=Rubik:wght@400;500;600&'),
 'fr': dict(code='FR', locale='fr_FR', label='Langue',
   title="Communauté crypto et Web3 des développeurs d'Israël | Web3 Devs Underground",
   desc="La plus grande communauté Web3 d'Israël animée par des développeurs. Meetups gratuits sur la crypto, la blockchain, la cryptographie et la fintech, à Tel-Aviv et en ligne.",
   og="Web3 Devs Underground | Le plus grand hub d'Israël pour les développeurs Web3", fonts=''),
 'es': dict(code='ES', locale='es_ES', label='Idioma',
   title='Comunidad cripto y Web3 de desarrolladores en Israel | Web3 Devs Underground',
   desc='La mayor comunidad Web3 de Israel liderada por desarrolladores. Meetups gratuitos sobre cripto, blockchain, criptografía y fintech en Tel Aviv y en línea.',
   og='Web3 Devs Underground | El mayor hub de Israel para desarrolladores Web3', fonts=''),
 'de': dict(code='DE', locale='de_DE', label='Sprache',
   title='Krypto- und Web3-Community für Entwickler in Israel | Web3 Devs Underground',
   desc='Israels größte von Entwicklern geführte Web3-Community. Kostenlose Meetups zu Krypto, Blockchain, Kryptografie und Fintech in Tel Aviv und online.',
   og='Web3 Devs Underground | Israels größter Hub für Web3-Entwickler', fonts=''),
}
# names, brands, numbers and links that stay as they are in every language
KEEP = {'Shauli Rejwan','Roy Osherove','Amit Shilo','Eden Luttenberg','Alon Ben Lavy','Alon Kivity','Ariel Wagowsky','David Langellotti',
 'Boaz Bechar','Daria Nik','luma','✦','“','”','web3devsunderground@gmail.com','X','YouTube','LinkedIn','MasterKey','Telegram','Meetup','Instagram','Facebook','GitHub',
 'Web3 Devs Underground','Web3 Devs Underground — Powered by MasterKey','English','עברית','Русский','Français','Español','Deutsch','EN','Language',
 'Q-Day for Bitcoin: What Breaks and How Migration Will Work','Web3 Security: Auditing, Exploits & Defenses — with Hacken','Q&A with Tsahi Zidenberg | WASM in Arbitrum'}
rows = [l.split('\t') for l in (ROOT/'i18n/strings-v1.3.tsv').read_text(encoding='utf-8').splitlines() if l.strip()]
assert all(len(r) == 6 for r in rows)
exact = {r[0]: r[1:] for r in rows}
assert len(exact) == len(rows), 'duplicate English string'
used, missing = set(), set()

def tr(text, i):
    t = html.unescape(text).strip()
    if t in exact: used.add(t); return exact[t][i]
    if t in KEEP or t.replace(' (video)', '') in KEEP or re.fullmatch(r'[\d.,+%\s]+', t): return None
    hits = [k for k in exact if len(k) >= 12 and t.startswith(k)]
    if len(hits) == 1: used.add(hits[0]); return exact[hits[0]][i]
    missing.add(t); return None

def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
def meta(s, pat, val):
    s, n = re.subn(pat, lambda m: m[1] + html.escape(val, quote=True).replace('&#x27;', "'") + m[2], s); assert n == 1, (n, pat); return s

def build(lang):
    i, M = LANGS.index(lang), META[lang]
    src = (ROOT/'index.html').read_text(encoding='utf-8')
    cut = src.index('<body'); head, body = src[:cut], src[cut:]
    held = []
    def hold(m): held.append(m[0]); return f'\x00{len(held)-1}\x00'
    body = re.sub(r'<!--.*?-->|<script.*?</script>|<svg.*?</svg>', hold, body, flags=re.S)
    def text(m):
        raw = m[1]
        if not raw.strip() or re.fullmatch(r'[\s\x00\d]*\x00[\s\x00\d]*', raw): return m[0]
        t = tr(raw, i)
        if t is None: return m[0]
        lead, tail = raw[:len(raw)-len(raw.lstrip())], raw[len(raw.rstrip()):]
        return '>' + lead + html.escape(t, quote=False) + tail + '<'
    body = re.sub(r'>([^<>]+)<', lambda m: text(m), body)
    def attr(m):
        t = tr(m[2], i); return m[0] if t is None else f'{m[1]}="{html.escape(t, quote=True)}"'
    body = re.sub(r'\b(alt|aria-label)="([^"]+)"', attr, body)
    body = one(body, '<span>EN</span>', f'<span>{M["code"]}</span>')
    body = one(body, 'aria-label="Language"', f'aria-label="{M["label"]}"')
    body = one(body, ' aria-current="true"', '')
    body = one(body, f'hreflang="{lang}" lang="{lang}"', f'hreflang="{lang}" lang="{lang}" aria-current="true"')
    body = body.replace('href="careers.html"', 'href="careers.html" hreflang="en"')
    body = body.replace('href="library"', 'href="library-he"' if lang == 'he' else 'href="library" hreflang="en"')
    body = body.replace('href="hall-of-fame"', 'href="hall-of-fame-he"' if lang == 'he' else 'href="hall-of-fame" hreflang="en"')
    body = re.sub('\x00(\\d+)\x00', lambda m: held[int(m[1])], body)
    if lang == 'he':  # WebShalom link and credit to Dean Shaked: Hebrew site only, in the videos section and the footer
        X = 'target="_blank" rel="noopener noreferrer"'
        ws = f'<a href="https://webshalom.com/he/glossary" {X} style="color:var(--ink);text-decoration:underline;text-underline-offset:3px;">הקריפטופדיה של WebShalom</a>'
        dean = f'<a href="https://www.linkedin.com/in/dean-shaked-a511861a3/" {X} style="color:var(--ink);text-decoration:underline;text-underline-offset:3px;">דין שקד</a>'
        at = body.index('</section>', body.index('id="watch"'))
        body = body[:at] + f'  <p class="ws-credit" style="margin:0;padding:0 24px;max-width:560px;text-align:center;font-size:16px;line-height:1.6;color:#a9a7a4;">נתקלתם במושג לא מוכר? {ws} מסבירה את עולם ה־Web3 בעברית. תודה ענקית ל{dean}, שבנה אותה.</p>\n  ' + body[at:]
        body = one(body, '    <div class="foot-bottom">', f'    <p class="ws-credit" style="margin:0;text-align:center;font-size:15px;line-height:1.6;color:var(--muted);">מילון מושגים: {ws}. קרדיט: {dean}</p>\n    <div class="foot-bottom">')
    head = one(head, '<html lang="en">', f'<html lang="{lang}"' + (' dir="rtl"' if lang == 'he' else '') + '>')
    head = re.sub(r'<title>.*?</title>', lambda m: f'<title>{html.escape(M["title"], quote=False)}</title>', head)
    for pat, v in ((r'(<meta name="description" content=")[^"]*(">)', M['desc']), (r'(<meta property="og:title" content=")[^"]*(">)', M['og']),
                   (r'(<meta property="og:description" content=")[^"]*(">)', M['desc']), (r'(<meta name="twitter:title" content=")[^"]*(">)', M['og']),
                   (r'(<meta name="twitter:description" content=")[^"]*(">)', M['desc']), (r'(<link rel="canonical" href=")[^"]*(">)', f'{W}/{lang}'),
                   (r'(<meta property="og:url" content=")[^"]*(">)', f'{W}/{lang}')): head = meta(head, pat, v)
    head = one(head, '<meta property="og:type" content="website">', f'<meta property="og:type" content="website">\n<meta property="og:locale" content="{M["locale"]}">')
    head = one(head, 'css2?family=Inter', f'css2?{M["fonts"]}family=Inter')
    def ld(m):
        d = json.loads(m[1])
        if d['@type'] == 'FAQPage':
            d['inLanguage'] = lang
            for q in d['mainEntity']:
                for o, k in ((q, 'name'), (q['acceptedAnswer'], 'text')):
                    t = tr(o[k], i); assert t, o[k]; o[k] = t
        elif d['@type'] == 'Organization': d['description'] = M['desc']
        elif d['@type'] == 'WebSite': d = {'@context': 'https://schema.org', '@type': 'WebPage', 'url': f'{W}/{lang}', 'name': M['title'], 'inLanguage': lang,
             'isPartOf': {'@type': 'WebSite', 'url': f'{W}/', 'name': 'Web3 Devs Underground'}, 'about': {'@id': f'{W}/#organization'}}
        return '<script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=1) + '\n</script>'
    head = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, head, flags=re.S)
    return head.replace('<!DOCTYPE html>', f'<!DOCTYPE html>\n<!-- built by i18n/build.py from index.html: edit index.html and i18n/strings-v1.3.tsv, not this file -->', 1) + body

out = {l: build(l) for l in LANGS}
if missing: sys.exit('No translation for:\n- ' + '\n- '.join(sorted(missing)))
if set(exact) - used: sys.exit('Not in index.html any more:\n- ' + '\n- '.join(sorted(set(exact) - used)))
for l, s in out.items(): (ROOT/f'{l}.html').write_text(s, encoding='utf-8'); print(f'{l}.html', len(s))
alts = ''.join(f'    <xhtml:link rel="alternate" hreflang="{a}" href="{W}{u}"/>\n' for a, u in [('en', '/')] + [(l, '/'+l) for l in LANGS] + [('x-default', '/')])
import datetime
day = datetime.date.today().isoformat()
urls = ''.join(f'  <url>\n    <loc>{W}{p}</loc>\n{alts if p in ['/'] + ['/'+l for l in LANGS] else ""}    <lastmod>{day}</lastmod>\n  </url>\n' for p in ['/'] + ['/'+l for l in LANGS] + ['/library', '/library-he', '/hall-of-fame', '/hall-of-fame-he', '/careers'])
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + '</urlset>\n', encoding='utf-8')
