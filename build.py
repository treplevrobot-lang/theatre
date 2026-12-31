from pathlib import Path
import re, shutil
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote

# Both sites live below the project path, not the owner root.
base = '/theatre/'
def rewrite(text, slug, host, peer, other):
    root = base + slug + '/'
    # Static controls, poster images, CSS, and the paths in #stage-data.
    text = re.sub(r"""(\b(?:href|src|poster)=["']|url\(["']?)/(?!/)""",
                  lambda match: match[1] + root, text, flags=re.I)
    text = re.sub(r"""(["'])/(?=(?:en/)?(?:creators/|simulator(?:-en)?\.html|app/chekhov-|privacy/))""",
                  lambda match: match[1] + root, text)
    for site, domain in [(slug,host),(peer,other)]:
        text = re.sub(r"""(\b(?:href|src|poster)=["'])https://""" + re.escape(domain) + r"""(?:/|(?=["'?#]))""",
                      lambda match: match[1] + base + site + '/', text, flags=re.I)
    return text

class CheckLinks(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in ('href','src','poster') or not value or value.startswith(('#','//')):
                continue
            url = urlsplit(urljoin(self.url, value))
            if url.scheme or url.netloc:
                continue
            path = unquote(url.path)
            if not path.startswith(base) or ".." in Path(path).parts or path.startswith(base + "/"):
                raise ValueError(f'{self.url} escapes the project: {value}')
            target = out / path[len(base):]
            if target.is_dir():
                target /= 'index.html'
            if not target.is_file():
                raise ValueError(f'{self.url} missing target: {value}')

out=Path('_site')
out.mkdir(exist_ok=True)
for slug, host, peer, other in [
    ('kostya','robot-kostya.ru','kashtanka','kashtanka-artist.ru'),
    ('kashtanka','kashtanka-artist.ru','kostya','robot-kostya.ru')]:
    src, dest=Path(slug), out/slug
    dest.mkdir(exist_ok=True)
    for f in src.rglob('*'):
        if not f.is_file() or f.is_symlink() or any(p.startswith('.') for p in f.parts):
            continue
        path=f.relative_to(src)
        if path.as_posix() in ('telegram.html','iphone.html','iphone-en.html','mobile-offer.js','mobile-offer.css'):
            continue  # Each production has its own mini app outside this mirror.
        if not re.fullmatch(r'(?:stage/)?[a-zA-Z0-9_-]+\.(?:html|pdf|webp|png|jpg|js|woff|css|mp4)'
                            r'|app/(?:share\.(?:css|js)|qrcode\.js|kostya\.(?:css|js)|[\w-]+\.(?:webp|jpg)|chekhov-\d+\.json)',str(path)):
            continue
        target=dest/path
        if f.suffix=='.html':
            text=f.read_text(encoding='utf-8')
            if text.startswith('---\n'):
                meta,text=text[4:].split('\n---\n',1)
                match=re.search(r'^permalink: /([a-z0-9_-]+(?:/[a-z0-9_-]+)*)/$',meta,re.M)
                if not match:
                    raise ValueError(f'{f}: invalid or missing permalink')
                route=match[1]
                target=dest/route/'index.html'
            text=re.sub(r'<link\b(?=[^>]*\brel="(?:canonical|alternate)")[^>]*>','',text,flags=re.I)
            text=re.sub(r'<!-- mobile-offer:(?:start|files) -->.*?<!-- mobile-offer:(?:end|loaded) -->','',text,flags=re.S)
            text=rewrite(text, slug, host, peer, other)
            text=text.replace('</head>','<meta name="robots" content="noindex,follow"></head>',1)
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_text(text,encoding='utf-8')
        else:
            target.parent.mkdir(exist_ok=True,parents=True)
            if f.suffix == '.css':
                target.write_text(rewrite(f.read_text(encoding='utf-8'), slug, host, peer, other), encoding='utf-8')
            elif path.as_posix() in ('site.js','people.js'):
                # Keep "share" on the production host. Scope generated archive and team links only.
                text=f.read_text(encoding='utf-8')
                prefix = repr(base + slug)
                if path.name == 'site.js':
                    text=text.replace("link.href = locale +", f"link.href = {prefix} + locale +")
                else:
                    text=text.replace(": site + 'creators/'", f": {prefix} + site + 'creators/'")
                target.write_text(text, encoding='utf-8')
            else:
                shutil.copyfile(f,target)
    for name in ['index.html','en/index.html','press/index.html','creators/ivan/index.html','simulator.html','simulator-en.html','press-kit.pdf','character.webp']:
        assert (dest/name).stat().st_size>100, name
landing='''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Робот Костя и Робот Каштанка</title>
<style>@font-face{font-family:Manrope;src:url(kostya/manrope-bold.woff)}*{box-sizing:border-box}body{background:#f8f8f6;margin:0;color:#1d1c1b;font-family:Manrope,sans-serif}main{margin:auto;width:min(94%,1260px);padding:5vh 0}h1{font-size:clamp(24px,4vw,50px);letter-spacing:-.04em}section{display:grid;grid-template-columns:1fr 1fr;gap:22px}img{width:100%;display:block;aspect-ratio:3/2;object-fit:cover}a{color:inherit;text-decoration:none}a:hover{text-decoration:underline}h2{font-size:clamp(22px,3vw,40px);margin:.35em 0}@media(max-width:650px){section{grid-template-columns:1fr}}</style></head>
<body><main><nav style="text-align:right;padding:16px 0"><a lang="en" hreflang="en" href="en/">EN</a></nav><h1>Интерактивный театр</h1><section><a href="kostya/"><img src="kostya/character.webp" alt=""><h2>Робот Костя</h2></a><a href="kashtanka/"><img src="kashtanka/character.webp" alt=""><h2>Робот Каштанка</h2></a></section></main><footer style="width:min(94%,1260px);margin:0 auto 2rem;font-size:.875rem;line-height:1.55;overflow-wrap:anywhere">Разработка — <a href="https://orgculture.ru/" target="_blank" rel="noopener noreferrer" style="text-decoration:underline;text-underline-offset:.18em">Организованная Культурность</a></footer></body></html>'''
(out/'index.html').write_text(landing,encoding='utf-8')
(out/'en').mkdir(exist_ok=True)
translated=landing.replace('lang="ru"','lang="en"').replace('<a lang="en" hreflang="en" href="en/">EN','<a lang="ru" hreflang="ru" href="../">RU').replace('Робот Костя и Робот Каштанка','Robot Kostya and Robot Kashtanka').replace('Робот Костя','Robot Kostya').replace('Робот Каштанка','Robot Kashtanka').replace('Интерактивный театр','Interactive theatre').replace('url(kostya/','url(../kostya/').replace('Разработка — ','Developed by ').replace('Организованная Культурность','Organized Culturality').replace('https://orgculture.ru/','https://orgculture.ru/en/')
for key in ('kostya','kashtanka'):
    translated=translated.replace(f'href="{key}/"',f'href="../{key}/en/"').replace(f'src="{key}/',f'src="../{key}/')
(out/'en/index.html').write_text(translated,encoding='utf-8')

# Only the shared landing pages get the theatre app scope.
for filename in ('legal.html','legal-en.html','mobile-offer.css','mobile-offer.js','iphone.html','iphone-en.html','Theatre-TWA-1.0.apk','pwa-192.png','pwa-512.png','telegram.html','app.webmanifest','mobile-register.js','mobile-sw.js'):
    shutil.copyfile(filename,out/filename)
offer='<!-- mobile-offer:start -->\n<div id="mobile-offer" role="region" data-product="Theatre" data-ru="Интерактивный театр" data-en="Interactive theatre"  hidden>\n <div class="mo-row">\n  <img class="mo-icon" src="/theatre/pwa-192.png" width="42" height="42" alt="">\n  <div class="mo-text"><strong class="mo-name">Интерактивный театр</strong><span class="mo-sub"></span></div>\n  <div class="mo-actions">\n   <a class="mo-get" href="https://github.com/treplevrobot-lang/theatre/releases/download/android-1.1.2/Interactive-Theatre-1.1.2.apk" download="Interactive-Theatre-1.1.2.apk" type="application/vnd.android.package-archive"><svg viewBox="0 0 24 24" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg><span class="mo-label">Скачать APK</span></a>\n   <a class="mo-ios" href="/theatre/iphone.html" data-ru="/theatre/iphone.html" data-en="/theatre/iphone-en.html">Для iPhone</a>\n  </div>\n  <button class="mo-close" type="button" aria-label="Закрыть"><svg viewBox="0 0 24 24" stroke-width="1.65" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M6 18 18 6"/></svg></button>\n </div>\n</div>\n<!-- mobile-offer:end -->'
tags='<link rel="stylesheet" href="/theatre/mobile-offer.css"><script defer src="/theatre/mobile-offer.js"></script><link rel="manifest" href="/theatre/app.webmanifest"><link rel="apple-touch-icon" href="/theatre/pwa-192.png"><meta name="theme-color" content="#f7f6ef"><script defer src="/theatre/mobile-register.js"></script>'
for page in (out/'index.html',out/'en/index.html'):
    page.write_text(page.read_text(encoding='utf-8').replace('</main>',offer+'<div data-legal-links="2026.12.30" style="display:flex;flex-wrap:wrap;gap:.45rem 1rem;align-items:center;justify-content:center;padding:.85rem 1rem;font:500 14px/1.5 system-ui,sans-serif"><a lang="ru" style="color:inherit;text-decoration:underline" href="/theatre/legal.html">Документы · RU</a><a lang="en" style="color:inherit;text-decoration:underline" href="/theatre/legal-en.html">Legal · EN</a></div>'+'</main>').replace('</head>',tags+'</head>',1),encoding='utf-8')

for page in out.rglob('*.html'):
    check = CheckLinks()
    check.url = base + page.relative_to(out).as_posix()
    check.feed(page.read_text(encoding='utf-8'))
    check.close()



# Use the same bilingual, on-demand reader as the two productions.
reader = base + 'kostya/theatre-reader.js'
assert (out / 'kostya/theatre-reader.js').is_file()
for route in ('index.html', 'en/index.html', 'iphone.html', 'iphone-en.html', 'legal.html', 'legal-en.html', 'telegram.html'):
    page = out / route
    html = page.read_text(encoding='utf-8')
    if '<theatre-reader' not in html:
        html, count = re.subn(r'<body\b[^>]*>', lambda m: m[0] + '<theatre-reader></theatre-reader>', html, count=1, flags=re.I)
        if count:
            html = html.replace('</head>', f'<script defer src="{reader}"></script></head>', 1)
            assert reader in html, route
            page.write_text(html, encoding='utf-8')
    if route in ('index.html', 'en/index.html'):
        assert html.count('<theatre-reader>') == 1 and reader in html

# Include the reader in the landing page's static cache.
worker = out / 'mobile-sw.js'
source = worker.read_text(encoding='utf-8')
if reader not in source:
    assert 'const fixed=[' in source
    source = source.replace('const fixed=[', 'const fixed=[' + repr(reader) + ',', 1)
    worker.write_text(source.replace('pwa-theatre-4', 'pwa-theatre-6'), encoding='utf-8')
