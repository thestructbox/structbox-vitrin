#!/usr/bin/env python3
"""Evlerin 3B modelinden vitrin görsellerini alır (gerçekçi görünüm): aşama kareleri, dış, akşam ve iç görünüşler, kart görseli, 3B özellik görselleri.

Ev modeli ya da gerçekçi görünüm değişince: python3 build.py && python3 arac/kare_cek.py [house,house2,oz] && python3 build.py
Ekran kartı olmayan makinede ev başına yaklaşık yarım saat sürer; var olan kareyi atlamaz, baştan alır.
Gerekenler: playwright, Pillow, Chrome; bir kez: npm i --prefix /tmp/kare three@0.170.0 three-mesh-bvh@0.8.3
"""
import os, re, sys, io, json, mimetypes
from urllib.parse import urlparse
from PIL import Image
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(os.path.dirname(KOK), 'docs'); MODUL = '/tmp/kare/node_modules/'; CIK = os.path.join(KOK, 'img', 'ev')
def ek(b):
    s = b.decode(); i = s.rindex('</script>')
    return (s[:i] + "\nwindow.K = {V: () => V, kamera, kontrol, kutu, asamaya, ciz_iste}; window.__yavasKapali = 1;\n" + s[i:]).encode()
def rota(r):
    u = urlparse(r.request.url)
    if 'jsdelivr' in u.netloc: p = MODUL + u.path.split('/npm/')[1].replace('three@0.170.0', 'three').replace('three-mesh-bvh@0.8.3', 'three-mesh-bvh')
    elif u.netloc == 'site.test': p = DOCS + u.path + ('index.html' if u.path.endswith('/') else '')
    else: return r.abort()
    if not os.path.isfile(p): return r.fulfill(status=404, body='yok')
    b = open(p, 'rb').read()
    r.fulfill(status=200, body=ek(b) if p.endswith('index.html') else b, content_type=mimetypes.guess_type(p)[0] or 'application/octet-stream')
# aşamalar ve kameralar: dis (kaydırıcı ve kartlar), ic (çatı düğmesi adımı, hedef, kamera), oda (oda içi)
EV = {'house': dict(ev='ev1', asama=[0, 1, 2, 4, 5, 8, 10, 11, 12, 13, 15, 17, 19, 21, 22, 23, 24, 26, 40], dis=((8700, 6500, 1900), (-1586, -11778, 4638)),
                    ic=[(1, (8625, 6700, 700), (6900, -6200, 17200))], oda=('13000,5400,1100', '6600,3900,1900')),
      'house2': dict(ev='ev2', asama=[0, 1, 2, 4, 5, 8, 10, 11, 13, 14, 18, 21, 23, 25, 26, 28, 29, 30, 32, 46], dis=((9500, 7200, 2600), (-2932, -12780, 5116)),
                     ic=[(1, (9250, 7900, 3600), (6400, -6800, 18500)), (2, (9250, 7800, 700), (7600, -7400, 18600))], oda=('13600,8200,1300', '9500,6100,1950'))}
def kisa(s): return re.sub(r'\s*\([^)]*\)', '', re.sub(r'^\d\d · (M-\d\d · [\d.\-]+ )?', '', s))
def webp(im, yol, w, q): os.makedirs(os.path.dirname(yol), exist_ok=True); im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(yol, quality=q, method=6)
def ac(c, ev, ek_='', L='tr'):
    pg = c.new_page(); pg.goto(f'http://site.test/3b/{ev}/?lang={L}&birim=mm&gorunum=gercek{ek_}'); pg.wait_for_function('window.__gercek', timeout=300000)
    pg.add_style_tag(content='.panel,.ipucu{display:none!important}'); return pg
def kam(pg, t, k):
    t, k = (x if isinstance(x, str) else ','.join(map(str, x)) for x in (t, k))
    pg.evaluate(f'()=>{{K.kamera.clearViewOffset();K.kontrol.target.set({t});K.kamera.position.set({k});K.kontrol.update();K.ciz_iste()}}')
def al(pg, n=.34):
    pg.wait_for_timeout(600); pg.wait_for_function(f'window.__gercekKare()>={n}', timeout=900000); return Image.open(io.BytesIO(pg.screenshot(timeout=120000))).convert('RGB')
def ev_al(c, k):
    E = EV[k]; d = f'{CIK}/{k}'; pg = ac(c, E['ev']); kam(pg, *E['dis'])
    et = pg.evaluate('K.V().etiketler.map(x=>[x.tr,x.en])'); son = E['asama'][-1]
    im = al(pg, .6); webp(im, f'{d}/{son:02d}.webp', 1080, 76); webp(im, f'{d}/dis.webp', 1500, 82)
    h = im.height; x = (im.width - h) // 2; webp(im.crop((x, 0, x + h, h)), f'{KOK}/img/urun/{k}.webp', 900, 80); print(k, 'dis', flush=True)
    for s in E['asama'][:-1]: pg.evaluate(f'K.asamaya({s})'); webp(al(pg), f'{d}/{s:02d}.webp', 1080, 72); print(k, s, flush=True)
    pg.evaluate(f'K.asamaya({son})'); kam(pg, *E['oda']); webp(al(pg, .4), f'{d}/oda.webp', 1300, 82); print(k, 'oda', flush=True)
    for i, (n, t, kk) in enumerate(E['ic'], 1): pg.evaluate("document.getElementById('cati').click()"); kam(pg, t, kk); webp(al(pg, .4), f'{d}/ic{i}.webp', 1300, 80); print(k, 'ic', i, flush=True)
    pg.close(); pg = ac(c, E['ev'], '&isik=aksam'); kam(pg, *E['dis']); webp(al(pg, .5), f'{d}/aksam.webp', 1500, 82); pg.close(); print(k, 'aksam', flush=True)
    ad = [{'no': s, 'tr': re.sub(' P1–P3 ve H', '', kisa(et[s][0])), 'en': re.sub(' P1–P3 and H', '', kisa(et[s][1]))} for s in E['asama']]; ad[-1].update(tr='Bahçe: ev bitti', en='Garden: the house is finished')
    json.dump(ad, open(f'{d}/asama.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def oz_al(c):       # "3B modelde neler yapabilirsin" görselleri (iki dilde)
    for L in ('tr', 'en'):
        pg = ac(c, 'ev2', L=L); pg.add_style_tag(content='#kart{font-size:.95rem!important;width:400px!important}#olcu-etiket{font-size:1.5rem!important;padding:8px 16px!important}#olcu-etiket small{font-size:1.1rem!important}')
        def kay(ad): webp(al(pg, .3), f'{CIK}/oz-{ad}-{L}.webp', 900, 82); print('oz', ad, L, flush=True)
        pg.evaluate('K.asamaya(18)'); kam(pg, (9200, 8000, 2300), (-6700, -20800, 11500)); kay('asama')
        kam(pg, (6500, 6000, 4600), (-3200, -7600, 12400)); pg.wait_for_timeout(1500); pg.mouse.click(330, 300); pg.wait_for_timeout(1500); kay('kart'); pg.keyboard.press('Escape')
        pg.evaluate("K.asamaya(46);document.getElementById('cati').click();document.getElementById('cati').click()"); kam(pg, (9250, 7800, 700), (7600, -9800, 21500)); kay('cati')
        pg.evaluate("document.getElementById('cati').click();document.getElementById('olc').click()"); kam(pg, (4760, 2954, 1900), (4450, 50, 2200)); pg.wait_for_timeout(1500)
        q = pg.evaluate("""()=>{let e=null;const V=K.V(),k=V.etiketler.findIndex(x=>x.k==='pencere');V.parcalar.forEach(p=>{if(p.e!==k||p.c||p.r!=='#3A3F46'||p.u)return;const a=p.mesh.geometry.attributes.position.array;
          for(let i=0;i<p.ts.length;i++){const s=p.off+p.ts[i],f=p.off+(i+1<p.ts.length?p.ts[i+1]:p.n/9);for(let j=s*9;j<f*9;j+=3){const [x,y,z]=[a[j],a[j+1],a[j+2]];if(y>2990||x>6900)continue;e=e||{a:x,b:x,z,y};e.a=Math.min(e.a,x);e.b=Math.max(e.b,x);e.z=Math.max(e.z,z);e.y=Math.min(e.y,y)}}});
          const o=x=>{const v=K.kamera.position.clone().set(x,e.y,e.z-4).project(K.kamera);return[(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]};return[o(e.a+4),o(e.b-4)]}""")
        for x, y in q:
            pg.mouse.move(x - 4, y + 3); pg.wait_for_timeout(700); pg.mouse.move(x, y); pg.wait_for_timeout(1200); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(1200)
        pg.mouse.move(20, 20); pg.wait_for_timeout(600); print(pg.inner_text('#olcu-etiket').replace('\n', ' ')); kay('olc'); pg.close()
if __name__ == '__main__':
    ist = sys.argv[1].split(',') if len(sys.argv) > 1 else ['house', 'house2', 'oz']
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for k in ist:
            c = b.new_context(viewport={'width': 900, 'height': 600} if k == 'oz' else {'width': 1500, 'height': 1000}); c.route('**/*', rota); oz_al(c) if k == 'oz' else ev_al(c, k); c.close()
