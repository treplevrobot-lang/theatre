from pathlib import Path
import re, shutil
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
        if not re.fullmatch(r'(stage/)?[a-zA-Z0-9_-]+\.(html|pdf|webp|png|jpg|js|woff|css)',str(path)):
            continue
        target=dest/path
        if f.suffix=='.html':
            text=f.read_text(encoding='utf-8')
            if text.startswith('---\n'):
                meta,text=text[4:].split('\n---\n',1)
                route=re.search(r'^permalink: /([a-z/-]+)/$',meta,re.M)[1]
                target=dest/route/'index.html'
            back='../'*len(target.parent.relative_to(out).parts)
            for site, domain in [(slug,host),(peer,other)]:
                text=text.replace('href="https://'+domain+'"','href="'+back+site+'/"')
                text=text.replace('href="https://'+domain+'/','href="'+back+site+'/')
                text=text.replace('https://'+domain+'/','https://treplevrobot-lang.github.io/theatre/'+site+'/')
            text=re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>','',text)
            text=text.replace('</head>','<meta name="robots" content="noindex,follow"></head>',1)
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_text(text,encoding='utf-8')
        else:
            target.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(f,target)
    for name in ['index.html','en/index.html','press/index.html','creators/ivan/index.html','simulator.html','simulator-en.html','press-kit.pdf','character.webp']:
        assert (dest/name).stat().st_size>100, name
(out/'index.html').write_text('''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Робот Костя и Робот Каштанка</title>
<style>@font-face{font-family:Manrope;src:url(kostya/manrope-bold.woff)}*{box-sizing:border-box}body{background:#f8f8f6;margin:0;color:#1d1c1b;font-family:Manrope,sans-serif}main{margin:auto;width:min(94%,1260px);padding:5vh 0}h1{font-size:clamp(24px,4vw,50px);letter-spacing:-.04em}section{display:grid;grid-template-columns:1fr 1fr;gap:22px}img{width:100%;display:block;aspect-ratio:3/2;object-fit:cover}a{color:inherit;text-decoration:none}a:hover{text-decoration:underline}h2{font-size:clamp(22px,3vw,40px);margin:.35em 0}@media(max-width:650px){section{grid-template-columns:1fr}}</style></head>
<body><main><h1>Интерактивный театр</h1><section><a href="kostya/"><img src="kostya/character.webp" alt=""><h2>Робот Костя</h2></a><a href="kashtanka/"><img src="kashtanka/character.webp" alt=""><h2>Робот Каштанка</h2></a></section></main></body></html>''',encoding='utf-8')
