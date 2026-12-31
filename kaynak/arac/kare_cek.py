#!/usr/bin/env python3
"""Evlerin 3B modelinden vitrin görsellerini alır: aşama kareleri, dış ve çatısız görünüşler, kart görseli.

Ev modeli (kaynak/3b/<ev>/model-tam.bin) değişince: python3 build.py && python3 arac/kare_cek.py && python3 build.py
Gerekenler: playwright, Pillow, Chrome; bir kez: npm i --prefix /tmp/kare three@0.170.0 three-mesh-bvh@0.8.3
"""
import os, re, json, base64, mimetypes
from urllib.parse import urlparse
from PIL import Image
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(os.path.dirname(KOK), 'docs'); MODUL = '/tmp/kare/node_modules/'
def ek(b):
    s=b.decode()
    s=s.replace("new THREE.WebGLRenderer({antialias: true})","new THREE.WebGLRenderer({antialias: true, alpha:true, preserveDrawingBuffer:true})")
    s=s.replace("sahne.background = new THREE.Color(0xE9EEF2);","")
    i=s.rindex('</script>')
    return (s[:i]+"\nwindow.R={THREE,V:()=>V,g:()=>gruplar,kutu,kamera,cizici,sahne,asamaya,kontrol,kesit:(c,t,el)=>{cati_kalkik=c;tef_kalkik=t;el_kalkik=el;kesit_uygula();}};\n"+s[i:]).encode()

def rota(r):
    u=urlparse(r.request.url)
    if 'jsdelivr' in u.netloc:
        p=MODUL+u.path.split('/npm/')[1].replace('three@0.170.0','three').replace('three-mesh-bvh@0.8.3','three-mesh-bvh')
    elif u.netloc=='site.test':
        p=DOCS+u.path
        if p.endswith('/'): p+='index.html'
        elif not os.path.isfile(p) and os.path.isfile(p+'.html'): p+='.html'
    else: return r.abort()
    if not os.path.isfile(p): return r.fulfill(status=404,body='yok')
    b=open(p,'rb').read()
    if p.endswith('index.html') and '/3b/' in p: b=ek(b)
    r.fulfill(status=200,body=b,content_type=mimetypes.guess_type(p)[0] or 'application/octet-stream')
def tar(p,**k):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(**k); c.route('**/*',rota); return b,c
CEK='''([yon,fov,uz,W,H,dz,dx])=>{const T=R.THREE,k=R.kamera;R.cizici.setPixelRatio(1);R.cizici.setSize(W,H);k.clearViewOffset();k.aspect=W/H;k.fov=fov;
const m=new T.Vector3();R.kutu.getCenter(m);m.z+=dz||0;m.x+=dx||0;const r=R.kutu.getBoundingSphere(new T.Sphere()).radius;R.kontrol.enableDamping=false;R.kontrol.target.copy(m);
k.position.copy(m).addScaledVector(new T.Vector3(...yon).normalize(),r*uz/Math.sin(fov*Math.PI/360));k.updateProjectionMatrix();k.lookAt(m);R.cizici.setClearColor(0,0);R.cizici.render(R.sahne,k);return R.cizici.domElement.toDataURL('image/png')}'''
def cek(pg,yol,yon,fov=24,uz=.75,W=2400,H=1600,dz=0,dx=0):
    d=pg.evaluate(CEK,[yon,fov,uz,W,H,dz,dx]); open(yol,'wb').write(base64.b64decode(d.split(',')[1]))
def ac(c,ev):
    pg=c.new_page(); pg.goto(f'http://site.test/3b/{ev}/?lang=tr&birim=mm'); pg.wait_for_function('window.R&&window.__hazir',timeout=240000); return pg
SEC={'house':('ev1',[0,1,2,4,5,8,10,11,12,13,15,17,19,21,22,23,24,26,40]),
     'house2':('ev2',[0,1,2,4,5,8,10,11,13,14,18,21,23,25,26,28,29,30,32,46])}
def kisa(s): return re.sub(r'\s*\([^)]*\)','',re.sub(r'^\d\d · (M-\d\d · [\d.\-]+ )?','',s))
def webp(im,yol,w,q=80):
    h=round(im.height*w/im.width); im.resize((w,h),Image.LANCZOS).save(yol,quality=q,method=6)
with sync_playwright() as p:
    b,c=tar(p,viewport={'width':1600,'height':1000})
    for k,(ev,ss) in SEC.items():
        pg=ac(c,ev); d=f'{KOK}/img/ev/{k}'; os.makedirs(d,exist_ok=True); et=pg.evaluate('R.V().etiketler.map(x=>[x.tr,x.en])'); fr=[]
        Y=[-.55,-1,.36]
        for s in ss:
            pg.evaluate(f'R.asamaya({s})'); cek(pg,'/tmp/kare/f.png',Y,uz=.8); fr.append(Image.open('/tmp/kare/f.png').copy())
        bb=[m.getbbox() for m in fr]; x0=min(q[0] for q in bb)-10;y0=min(q[1] for q in bb)-10;x1=max(q[2] for q in bb)+10;y1=max(q[3] for q in bb)+10
        # 3:2 oran
        w,h=x1-x0,y1-y0
        if w/h<1.5: n=h*1.5; x0-=(n-w)/2; x1=x0+n
        else: n=w/1.5; y0-=(n-h)/2; y1=y0+n
        box=tuple(int(v) for v in(x0,y0,x1,y1)); print(k,box)
        for s,m in zip(ss,fr): webp(m.crop(box),f'{d}/{s:02d}.webp',1080,74)
        ad=[{'no':s,'tr':re.sub(' P1–P3 ve H','',kisa(et[s][0])),'en':re.sub(' P1–P3 and H','',kisa(et[s][1]))} for s in ss]; ad[-1].update(tr='Bahçe: ev bitti',en='Garden: the house is finished')
        json.dump(ad,open(f'{d}/asama.json','w'),ensure_ascii=False,indent=1)
        print([kisa(et[s][0]) for s in ss])
        son=fr[-1].crop(box); webp(son,f'{d}/dis.webp',1500,82)
        # kart görseli: kare
        q=son.crop(son.getbbox()); a=max(q.size); kk=Image.new('RGBA',(a,a)); kk.paste(q,((a-q.width)//2,(a-q.height)//2)); webp(kk,f'{KOK}/img/urun/{k}.webp',900,82)
        for i in ((1,2) if ev=='ev2' else (1,)):
            pg.evaluate(f'R.kesit({i},false,true)'); cek(pg,'/tmp/kare/f.png',[.25,-.9,1.05],uz=.85); m=Image.open('/tmp/kare/f.png'); bx=m.getbbox(); webp(m.crop((bx[0]-6,bx[1]-6,bx[2]+6,bx[3]+6)),f'{d}/ic{i}.webp',1300,82)
