"""Renders the kingfisher hero (desktop + mobile, animated WebP + still) from hero.html."""
import http.server,threading,functools,io,sys,time
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;out=here.parent/'assets'
FPS=15;END=6.2;HOLD=9000
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(here)))
threading.Thread(target=sv.serve_forever,daemon=True).start()
mode=sys.argv[1]
name,w,h=('hero-mobile',720,900) if mode=='m' else ('hero',1280,640)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport={'width':w,'height':h})
    g.goto(f'http://127.0.0.1:{sv.server_port}/hero.html#{mode}')
    g.wait_for_function('v.readyState>=4',timeout=60000);g.evaluate('document.fonts.ready')
    # Find the clip's cut to the close-up, so the reframing happens exactly on it.
    g.evaluate('setCut(99)');prev=None;best=(0,4)
    for i in range(int(3.4*24),int(4.4*24)):
        t=i/24;g.evaluate('t=>show(t)',t);im=Image.open(io.BytesIO(g.screenshot())).convert('L').resize((160,90))
        if prev:best=max(best,(ImageStat.Stat(ImageChops.difference(im,prev)).mean[0],t))
        prev=im
    print('cut',best);g.evaluate('c=>setCut(c)',best[1]-.005)
    fr=[]
    for i in range(int(END*FPS)+1):
        g.evaluate('t=>show(t)',i/FPS);fr.append(Image.open(io.BytesIO(g.screenshot(omit_background=True))).convert('RGBA'))
    b.close()
durs=[round(1000/FPS)]*len(fr);durs[-1]=HOLD
fr[-1].save(out/f'{name}-still.webp',quality=90,method=6)
last,first=fr[-1],fr[0]
for k in range(1,8):fr.append(Image.blend(last,first,k/8));durs.append(67)
fr[0].save(out/f'{name}.webp',save_all=True,append_images=fr[1:],duration=durs,loop=0,quality=74,method=4,minimize_size=False)
print(name,len(fr),(out/f'{name}.webp').stat().st_size//1024,'KB')
sh=Image.new('RGB',(w*3//2,h*3//2),'white')
for j,i in enumerate([8,20,36,48,58,66,72,80,93]):
    t=fr[i].resize((w//2,h//2));sh.paste(t,(j%3*w//2,j//3*h//2),t)
sh.save(sys.argv[2])
