"""Project cards (WebP) and the growing-stem SVG, using the flower artwork from the portfolio site."""
import re,sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;out=here.parent/'assets'
html=(here.parent.parent/'portfolio-website/index.html').read_text()
sprite=re.search(r'<svg class="svg-sprite".*?</svg>',html,re.S).group(0)
defs=re.sub(r'<symbol.*?</symbol>|<!--.*?-->','',re.sub(r'^<svg[^>]*>|</svg>$','',sprite),flags=re.S)
cards=[
 ('voting','School Voting System','Student elections with two-factor login, live tallies and an audit trail anchored to a local blockchain.','TypeScript, React, Express, SQLite','bloomAnemone',1.75,0),
 ('joining','Online Joining Instructions','New students read their school’s joining instructions and fill in their details online.','HTML, CSS, JavaScript','bloomCosmos',2.1,0),
 ('living-wall','The Living Wall','A digital heritage archive for a girls’ school: its people, stories and generations.','TanStack Start, React 19, Tailwind','bloomJasmine',3,1),
 ('results','Student Results System','Enter marks once; totals, grades, tied positions and printable report cards follow.','PHP, MySQL, Bootstrap 5','bloomBud',3.4,1)]
css='''*{margin:0;box-sizing:border-box}body{background:transparent}
.c{position:relative;width:800px;height:560px;border-radius:28px;overflow:hidden;background:#F4EDE4;color:#2A1C17;padding:52px;display:flex;flex-direction:column;justify-content:flex-end;font-family:'Plus Jakarta Sans'}
.c.k{background:#2A1C17;color:#FBF8F3}
.c svg{position:absolute;right:0;top:0}
h2{font:400 66px/.98 'Cormorant Garamond';letter-spacing:-.015em;width:600px}
p{font-size:27px;line-height:1.42;margin:18px 0 22px;color:#4A3027}.k p{color:#E6D6C7}
small{font:400 21px 'Space Mono';color:#765342}.k small{color:#D5B9A5}'''
fonts='<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400&family=Plus+Jakarta+Sans:wght@400&family=Space+Mono&display=swap" rel="stylesheet">'
body=''.join(f'''<div class="c {'k' if k else ''}" id="{i}"><svg width="420" height="320" viewBox="0 0 420 320" fill="none"><path d="M420 300C390 230 340 190 282 142M352 197C368 160 392 146 420 138" stroke="{'#A9826D' if k else '#765342'}" stroke-width="2.4" stroke-linecap="round"/><g transform="translate(366,212) rotate(150) scale(.9)"><use href="#sprigLeaf"/></g><g transform="translate(282,128) rotate(-14) scale({s})"><use href="#{f}"/></g></svg><h2>{t}</h2><p>{d}</p><small>{x}</small></div>''' for i,t,d,x,f,s,k in cards)
stem='''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 150" role="img" aria-label="A stem growing and blooming">
<style>.s{stroke-dasharray:100;animation:g 3.6s cubic-bezier(.3,.1,.2,1) both}.b{transform-box:fill-box;transform-origin:center;animation:o 1.1s cubic-bezier(.16,1,.3,1) both}.w{transform-box:fill-box;transform-origin:center;animation:w 6s ease-in-out infinite alternate}
@keyframes g{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}@keyframes o{from{opacity:0;transform:scale(.15) rotate(-45deg)}to{opacity:1;transform:none}}@keyframes w{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}
@media (prefers-reduced-motion:reduce){.s,.b,.w{animation:none}}</style><defs>'''+re.sub(r'</?defs>','',defs)+'''</defs>
<g fill="none" stroke="#A9826D" stroke-width="2" stroke-linecap="round"><path class="s" pathLength="100" d="M20 96C180 40 300 134 470 88S760 38 900 84S1130 118 1262 62"/></g>'''
for x,y,f,s,d in [(210,76,'sprigLeaf',.7,.5),(400,102,'bloomCosmos',.95,1),(560,72,'sprigLeaf',.7,1.4),(700,60,'bloomAnemone',.95,1.7),(850,70,'sprigLeaf',.7,2),(985,98,'bloomJasmine',1.4,2.3),(1262,58,'bloomBud',.9,3)]:
    x_=min(x,1240)
    stem+=f'<g transform="translate({x_},{y}) scale({s})"><g class="b" style="animation-delay:{d}s"><g class="w"><use href="#{f}"/></g></g></g>'
(out/'stem.svg').write_text(stem+'</svg>')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport={'width':800,'height':2300})
    g.set_content(f'<meta charset=utf-8>{fonts}<style>{css}</style>{sprite}{body}',wait_until='networkidle');g.evaluate('document.fonts.ready')
    for c in cards:
        g.locator('#'+c[0]).screenshot(path=str(out/(c[0]+'.png')),omit_background=True)
        f=out/(c[0]+'.png');Image.open(f).save(out/('card-'+c[0]+'.webp'),quality=90,method=6);f.unlink()
    b.close()
