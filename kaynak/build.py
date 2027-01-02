#!/usr/bin/env python3
"""Structbox vitrin sitesi üreticisi.

Kullanım:  cd kaynak && python3 build.py   -> ../docs/ klasörüne bütün siteyi yazar (GitHub Pages)
Veri:      site.json (mağaza linkleri, kategoriler), urunler.json (PDF motorundan), img/
Türkçe sayfalar kökte (/), İngilizce sayfalar /en/ altında. Eski /ar/ adresleri İngilizce karşılığına yönlenir.
"""
import json, os, re, shutil, html

KOK = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(KOK), 'docs')   # GitHub Pages bu klasörü yayınlar
S = json.load(open(os.path.join(KOK, 'site.json'), encoding='utf-8'))
U = json.load(open(os.path.join(KOK, 'urunler.json'), encoding='utf-8'))
_ek = os.path.join(KOK, 'urunler-ek.json')   # motor dışı ürünler (ör. Tek Katlı Ahşap Ev)
if os.path.exists(_ek):
    U.update({k: v for k, v in json.load(open(_ek, encoding='utf-8')).items() if not k.startswith('_')})
DILLER = ('tr', 'en')
ETIKET = {'tr': 'TR', 'en': 'EN'}
e = html.escape

TRMAP = str.maketrans('çğıöşüÇĞİÖŞÜâîûÂÎÛ', 'cgiosuCGIOSUaiuAIU')
def slug(t):
    t = t.translate(TRMAP).lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

SATILAN = [k for c in S['kategoriler'] for k in c['urunler']]
KAT = {k: c for c in S['kategoriler'] for k in c['urunler']}
def sayac():       # çerezsiz ziyaretçi sayacı (GoatCounter); site.json "sayac" hesap adıdır, boşsa hiç eklenmez
    return f'<script data-goatcounter="https://{S["sayac"]}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n' if S.get('sayac') else ''
def kyol(c, L):   # başlığın kendi sayfası
    return ('/' if L == 'tr' else '/en/') + c['yol_' + L] + '.html'
def surum(f):     # stil ve betik değişince adresleri de değişsin (önbellek)
    import hashlib
    return hashlib.sha1(open(os.path.join(KOK, f), 'rb').read()).hexdigest()[:8]
def P(k, L):
    return U[k][L]
def ad(k, L): return U[k]['tr' if L == 'tr' else 'en']['title']
def sl(k, L): return slug(ad(k, L))
def link(k, magaza):
    return (S.get('urun_linkleri', {}).get(k, {}) or {}).get(magaza) or S['magaza'][magaza]

# ---------------------------------------------------------------- metinler
T = {
 'tr': dict(
  lang='tr', home='/', cat='/katalog.html', faq='/sss.html', about='/hakkimizda.html', prod=lambda k: f'/urun/{sl(k,"tr")}.html',
  ok='→', nav=['Bütün planlar', 'Nasıl çalışır', 'Ücretsiz rehber', 'SSS', 'Hakkımızda'],
  guide='/rehber.html', g_t='Ahşap Ev Yapımı Rehberi', g_s='Tek ve iki katlı ahşap karkas evi temelden çatıya adım adım anlatan, ücretsiz PDF rehber. Deprem yönetmeliği, detay çizimleri ve her parçanın neden orada olduğunu anlatan tablolarla.',
  g_note='Ücretsiz. Rehber bir yapım kılavuzudur; statik proje ve yapı ruhsatı yerine geçmez.', g_in='Rehberde neler var',
  g_list=['Deprem yönetmeliği (TBDY 2018 Bölüm 12) ve dünya standartlarıyla karşılaştırma', 'Örnek tek katlı ev (Ev-1) ve iki katlı ev (Ev-2): plan, kesit ve ölçüler', 'Temel, taban kirişi ve ankraj, duvarlar, tavan ve çatı, dış kabuk', '3 bağlantı detayı çizimi ve her parçanın nedenini anlatan tablolar', 'Aşama aşama kontrol listeleri, bağlantı özeti ve malzeme listesi'],
  g_band_t='Ücretsiz: Ahşap Ev Yapımı Rehberi', g_band_s='Platform tipi ahşap karkas ev; temel, duvar, çatı, kabuk ve iki katlı sürüm. TBDY 2018 ve dünya standartlarına göre, detay çizimleriyle.', g_band_b='PDF olarak indir',
  hero_t='Evini önce ekranda kur, sonra arsanda.', hero_s='İki ahşap evin bütün yapımı 3B modelde: kazıdan bahçeye her aşamayı aç, çatıyı kaldırıp içine bak, istediğin yeri ölç. Ücretsiz, program kurmadan.',
  hero_b1='Ev planlarını gör', ac3b="Bu evi 3B'de gez", ac3b_k="3B'de gez", oynat='Yapımı oynat', durdur='Durdur', asama='Yapım aşaması',
  kisa=dict(house2='3+1 verandalı, 125 m²', house='2+1 tek katlı, 84 m²'), ne_t='Ne yapmak istiyorsun?', ne_n=lambda n: f'{n} plan',
  ev_t='Yaşanacak iki ev, bütün aşamalarıyla', ev_s='Önce modelde gez, beğenirsen planını al.', ev_plan='Planı incele', ev_as=lambda n: f'{n} aşama 3B',
  oz_t='3B modelde neler yapabilirsin', oz_s='Tarayıcıda açılır, telefonda da çalışır. Kod ya da üyelik istemez.',
  oz=[('Evi aşama aşama kur', 'Kaydırıcıyı çek: temel, iskelet, çatı, cephe, iç mekân. Sıra, montaj paftalarındaki sırayla aynı.'), ('Çatıyı kaldır, içine bak', 'Odaların yerini, mobilyaların sığıp sığmadığını yukarıdan gör.'), ('Parçaya tıkla, öğren', 'Her parçanın ölçüsü, malzemesi, kesimi ve nasıl bağlandığı bilgi kartında yazar.'), ('İstediğin yeri ölç', 'İki noktaya tıkla, aradaki uzunluğu oku. Metrik evde mm, inç evinde inç.')],
  cocuk_t='Çocuklar için oyun evleri', ilk_t='İlk projen için kolay planlar', ilk_s='Başlangıç seviyesinde, 3–5 saatte biten işler.', hepsi='Hepsini gör',
  zor_t='Zorluk', kat_diger='Öteki başlıklar', kat_git='Bu başlığı aç',
  evs_t='Ahşap ev planları ve ücretsiz 3B montaj modelleri', evs_kars='İki evi karşılaştır', evs_al='Plan paketinde neler var',
  ruhsat_t='Yapıya başlamadan önce', ruhsat='Paftalar evin nasıl yapıldığını anlatır; statik proje ve yapı ruhsatı yerine geçmez. Arsanın imar durumu, zemin etüdü, statik proje ve ruhsat için belediyene ve yetkili mimar ile mühendise danış.',
  kutu3b_t='Almadan önce evi 3B gez', ic1='Çatısız görünüm', ic2='Zemin kat', ic1b='Çatı katı', oda_g='Salon', aksam_g='Akşam, ışıklar açıkken', plan_g='Kat planı ve ölçüler',
  magaza=dict(etsy=("Etsy'den satın al", 'İngilizce PDF · mm ve inç')),
  dim_m='Metrik (mm)', dim_i='İnç', g3b='3B', g_foto='Görünüm', g_detay='Yakından', g_parca='Parçalar', g_adim='Montaj', yv_t='Nasıl yapılır? Baştan sona izle', yv_s='Kesimden duvara sabitlemeye kadar bütün yapım, adım adım.', yv_n='Anlatım İngilizce, ölçüler ekranda yazıyor.', yv_o='Yapım videosunu oynat', yv_m='Metrik (mm)', yv_i='İnç',
  feat_t='Öne çıkan planlar', feat_all='Bütün planlar', kat_t='Kategoriler',
  vid_t='Yapmak istiyorsun ama nasıl yapacağını bilmiyor musun?', vid_s="Structbox'ı bir buçuk dakikada tanı: bir ev yükseliyor, logomuz devriliyor, kedi de yardım ediyor. Kendince.", vid_n='Video İngilizcedir.', vid_o='Tanıtım videosunu oynat', vid_k="YouTube kanalımız",
  in_t="Her PDF'in içinde", in_items=[('Malzeme ve alışveriş listesi', 'Bölgenizde kolayca bulunan kereste, levha, vida ve boya, adet adet.'), ('Kesim listesi ve yerleşimi', 'Hangi tahtadan hangi parçanın kesileceği, çizimiyle.'), ('Ölçülü parça çizimleri', 'Her parçanın ölçüsü, açısı ve evdeki yeri.'), ('Adım adım montaj', 'Her adımda çizim, vida bilgisi, kontrol ve ipucu.')],
  how_t='Nasıl çalışır', how=[('Planı seç', 'Katalogdan yapmak istediğin projeyi bul; ölçülerine ve zorluğuna bak.'), ('Satın al, indir', "Etsy'de öde, PDF'i hemen indir."), ('Atölyeye geç', 'Listeyle malzemeleri al, adımları sırayla izle.')],
  cat_t='Bütün planlar', cat_s='Yedi başlık altında, evden bulmacaya.', all='Hepsi',
  card_more='İncele', skill='Zorluk', time='Süre', parts='Parça', steps='Montaj adımı', specs_t='Ölçüler', feats_t='Öne çıkanlar',
  buy_note='Dijital ürün: PDF plan. Ahşap ya da malzeme gönderilmez.',
  pdf_t="PDF'in içinde", pdf_items=['Kapak ve genel ölçüler', 'Malzeme, alet ve alışveriş listesi', 'Kesim listesi ve kesim yerleşimi', 'Her parçanın ölçülü çizimi', 'Adım adım montaj çizimleri', 'Boya ve bakım rehberi'],
  img_alt='3B çizim', dim_alt='Ölçü görseli', related='Benzer planlar',
  faq_t='Sık sorulan sorular', faqs=[
   ('3B modeller ücretli mi?', 'Hayır. İki ahşap evin 3B montaj modeli herkese açık; bütün aşamaları ücretsiz gezebilirsin. Ücretli olan, kesim listeleri ve adım adım anlatımın olduğu PDF paftalar.'),
   ('Ev planıyla ruhsat alabilir miyim?', 'Plan tek başına yetmez. Paftalar evin nasıl yapıldığını anlatır; ruhsat için arsana göre hazırlanmış mimari ve statik proje gerekir. Belediyene ve yetkili mimar ile mühendise danış.'),
   ('Fiziksel bir ürün mü gönderiyorsunuz?', 'Hayır. Sattığımız şey dijital bir PDF yapım planı. Ahşap, kit ya da malzeme gönderilmez; planı izleyerek projeyi kendin yaparsın.'),
   ("PDF'i nasıl alırım?", "Etsy'de ödemeyi tamamladıktan sonra indirme bağlantısı hemen e-postana ve Etsy hesabına gelir."),
   ('PDF hangi dilde?', "Etsy'de satılan planlar İngilizcedir. Çizimler ve ölçüler ağırlıkta olduğu için adımları görselden de izleyebilirsin."),
   ('Hangi ölçü birimi kullanılıyor?', 'Her planın iki sürümü var: metrik (mm) ve inç. Türkiye için metrik sürümü kullan.'),
   ('Malzemeleri nereden alırım?', 'Metrik sürümün malzeme listesi Avrupa ölçülerine göredir; kereste, levha ve vidaları kerestecilerde ve yapı marketlerde bulabilirsin. Kesim listesini götürürsen çoğu kereste kesimi orada yaptırabilirsin.'),
   ('Daha önce hiç yapmadım, yapabilir miyim?', 'Her planın zorluk seviyesi ve tahmini süresi ürün sayfasında yazıyor. "Başlangıç" planları ilk proje için uygundur. Rehberler kısa cümlelerle, her adımda kontrol ve ipucuyla yazılır.'),
   ('Hangi aletler gerekir?', 'Her planın başında alet listesi var. Çoğu proje için bir testere, bir matkap/vidalama, şerit metre ve su terazisi yeterli.'),
   ('Planı paylaşabilir ya da satabilir miyim?', 'Plan kişisel kullanım içindir. Projeyi kendin için yapabilirsin; PDF\'i kopyalamak, paylaşmak veya satmak yasaktır.'),
   ('Dosyada bir sorun olursa?', 'Bize yaz, hemen yardımcı olalım. İletişim bilgileri Hakkımızda sayfasında.')],
  about_t='Hakkımızda', abouts=['Structbox, ahşapla bir şey yapmak isteyen herkes için yapım planları hazırlar. Amacımız basit: daha önce hiç testere tutmamış birinin bile, elindeki planı izleyerek gerçek bir şey yapabilmesi. Kimi planlar bir öğleden sonrada biter, ahşap evler ise bir ekiple aylar sürer.',
   'Her planda malzeme listesinden kesim yerleşimine, parçaların ölçülü çizimlerinden adım adım montaja kadar her şey bulunur. Çocuklar için hazırlanan planlarda güvenlik kurallarına ayrıca dikkat edilir: yuvarlatılmış kenarlar, gömülü vidalar, cam yerine pleksi ve kilitsiz kapılar.'],
  contact_t='İletişim', mail='E-posta', ig='Instagram',
  foot='Ahşap yapım planları', rights='Tüm hakları saklıdır.',
  meta_home='Structbox · Ahşap ev ve ahşap yapım planları, ücretsiz 3B modelle', meta_desc='Ahşap ev planlarını ücretsiz 3B modelde temelden çatıya gez. Çocuk oyun evi, pergola, kümes, mobilya ve ahşap oyunlar için adım adım PDF yapım planları.'),
 'en': dict(
  lang='en', home='/en/', cat='/en/catalog.html', faq='/en/faq.html', about='/en/about.html', prod=lambda k: f'/en/plan/{sl(k,"en")}.html',
  ok='→', nav=['All plans', 'How it works', 'Free guide', 'FAQ', 'About'],
  guide='/en/guide.html', g_t='Timber House Building Guide', g_s='A free PDF guide to building a one- or two-storey timber-frame house, step by step from foundation to roof. With the earthquake code, detail drawings and tables explaining why every part is where it is.',
  g_note='Free. The guide is a construction manual; it does not replace a structural design or a building permit.', g_in="What's inside",
  g_list=['Earthquake code (TBDY 2018 Chapter 12) and comparison with world standards', 'Example one-storey house (House-1) and two-storey house (House-2): plan, sections and sizes', 'Foundation, sill plate and anchors, walls, ceiling and roof, envelope', '3 connection detail drawings and tables explaining why each part is there', 'Stage-by-stage checklists, connection summary and material list'],
  g_band_t='Free: Timber House Building Guide', g_band_s='A platform-framed timber house: foundation, walls, roof, envelope and a two-storey version. To the Turkish earthquake code and world standards, with detail drawings.', g_band_b='Download the PDF',
  hero_t='Build your house on screen first, then on your land.', hero_s='The complete build of two timber houses in 3D: open every stage from excavation to garden, lift off the roof to look inside and measure anything. Free, nothing to install.',
  hero_b1='See the house plans', ac3b='Explore this house in 3D', ac3b_k='Explore in 3D', oynat='Play the build', durdur='Pause', asama='Build stage',
  kisa=dict(house2='3-bed with porch', house='2-bed, one storey'), ne_t='What do you want to build?', ne_n=lambda n: f'{n} plans',
  ev_t='Two houses to live in, every stage included', ev_s='Explore the model first. If you like it, get the plan.', ev_plan='See the plan', ev_as=lambda n: f'{n} stages in 3D',
  oz_t='What you can do in the 3D model', oz_s='It opens in your browser and works on a phone. No code, no sign-up.',
  oz=[('Build the house stage by stage', 'Move the slider: foundation, framing, roof, cladding, interior. The order matches the assembly sheets.'), ('Lift off the roof', 'See the rooms from above and check that the furniture fits.'), ('Click a part to learn about it', 'A card shows the size, material, cuts and fixings of each part.'), ('Measure anything', 'Click two points and read the distance: inches in the imperial house, mm in the metric one.')],
  cocuk_t='Playhouses for children', ilk_t='Easy plans for a first project', ilk_s='Beginner level, finished in 3 to 5 hours.', hepsi='See all',
  zor_t='Skill level', kat_diger='Other categories', kat_git='Open this category',
  evs_t='Timber house plans with free 3D assembly models', evs_kars='Compare the two houses', evs_al='What the plan package includes',
  ruhsat_t='Before you start building', ruhsat='The sheets explain how the house is built; they do not replace a structural design or a building permit. Check zoning, soil, structural design and permits with your local building department and a licensed architect or engineer.',
  kutu3b_t='Explore the house in 3D before you buy', ic1='With the roof off', ic2='Ground floor', ic1b='Attic', oda_g='Living room', aksam_g='In the evening with the lights on', plan_g='Floor plan and dimensions',
  magaza=dict(etsy=('Buy on Etsy', 'English PDF · inch and metric')),
  dim_m='Metric (mm)', dim_i='Inch', g3b='3D', g_foto='View', g_detay='Close-up', g_parca='Parts', g_adim='Assembly', yv_t='Watch the whole build', yv_s='Every step from the first cut to fixing it to the wall. Pick the version that matches your plywood.', yv_n='', yv_o='Play the build video', yv_m='Metric version (mm)', yv_i='Inch version',
  feat_t='Featured plans', feat_all='All plans', kat_t='Categories',
  vid_t='Want to build it, but don’t know how?', vid_s='Meet Structbox in a minute and a half: a house goes up, our logo falls down, and the cat helps. Sort of.', vid_n='', vid_o='Play the intro video', vid_k='Our YouTube channel',
  in_t='Inside every PDF', in_items=[('Shopping list', 'Lumber, sheets, screws and paint you can find locally, piece by piece.'), ('Cut list and layout', 'Which part comes from which board, with a drawing.'), ('Dimensioned part drawings', 'Every part with its sizes, angles and where it goes.'), ('Step-by-step assembly', 'A drawing for every step, with fixings, checks and tips.')],
  how_t='How it works', how=[('Pick a plan', 'Find your project in the catalog and check its size and skill level.'), ('Buy and download', 'Check out on Etsy and download the PDF right away.'), ('Head to the workshop', 'Buy the materials from the list and follow the steps in order.')],
  cat_t='All plans', cat_s='Seven categories, from houses to puzzles.', all='All',
  card_more='View', skill='Skill', time='Time', parts='Parts', steps='Assembly steps', specs_t='Dimensions', feats_t='Highlights',
  buy_note='Digital product: a PDF plan. No wood or materials are shipped.',
  pdf_t='Inside the PDF', pdf_items=['Cover and overall dimensions', 'Materials, tools and shopping list', 'Cut list and cutting layout', 'Dimensioned drawing of every part', 'Step-by-step assembly drawings', 'Finishing and care guide'],
  img_alt='3D drawing', dim_alt='Dimensions image', related='Similar plans',
  faq_t='Frequently asked questions', faqs=[
   ('Do the 3D models cost anything?', 'No. The 3D assembly models of both timber houses are open to everyone, with every stage. What you pay for is the PDF sheets with the cut lists and step-by-step instructions.'),
   ('Can I get a building permit with the house plan?', 'Not with the plan alone. The sheets explain how the house is built; a permit needs drawings and a structural design made for your site. Ask your local building department and a licensed architect or engineer.'),
   ('Do you ship a physical product?', 'No. You buy a digital PDF woodworking plan. No wood, kit or materials are shipped; you build the project yourself by following the plan.'),
   ('How do I get the PDF?', 'Right after checkout on Etsy, the download is available in your account and in your confirmation email.'),
   ('Which units are used?', 'Every plan comes in two English versions: imperial (inches) and metric (mm). Materials are listed with sizes sold in the US and Europe.'),
   ('I have never built anything. Can I do this?', 'Each plan shows its skill level and estimated time. "Beginner" plans are a good first project. Instructions use short sentences with a check and a tip at every step.'),
   ('Which tools do I need?', 'Every plan starts with a tool list. Most projects need a saw, a drill/driver, a tape measure and a level.'),
   ('Can I share or sell the plan?', 'Plans are for personal use. You may build the project for yourself; copying, sharing or reselling the PDF is not allowed.'),
   ('What if something is wrong with my file?', 'Message us and we will help right away. Contact details are on the About page.')],
  about_t='About', abouts=['Structbox makes woodworking plans for anyone who wants to build something with wood. Our goal is simple: even someone who has never held a saw should be able to follow the plan and build something real. Some plans take an afternoon; the timber houses take months with a crew.',
   'Every plan includes everything from the shopping list and cutting layout to dimensioned part drawings and step-by-step assembly. Plans for children follow extra safety rules: rounded edges, sunk screws, acrylic instead of glass and no locks.'],
  contact_t='Contact', mail='Email', ig='Instagram',
  foot='Woodworking plans', rights='All rights reserved.',
  meta_home='Structbox · Timber house and woodworking plans with free 3D models', meta_desc='Explore timber house plans in a free 3D model, foundation to roof. Step-by-step PDF plans for playhouses, pergolas, coops, furniture and wooden games.'),
}

# ---------------------------------------------------------------- yardımcılar
def sayfa(L, yol, baslik, aciklama, govde, alts, gorsel='genel', veri=None, eski=''):
    # alts: {dil: o dildeki aynı sayfanın adresi}
    t = T[L]
    evler = S['kategoriler'][0]
    nav = [(kyol(evler, L), evler[L] + ' 3B' if L == 'tr' else '3D ' + evler[L].lower()), (t['cat'], t['nav'][0]), (t['guide'], t['nav'][2]), (t['faq'], t['nav'][3]), (t['about'], t['nav'][4])]
    navh = ''.join(f'<a href="{h}"{" aria-current=page" if h == yol else ""}>{e(x)}</a>' for h, x in nav)
    kath = ''.join(f'<a href="{kyol(c, L)}">{e(c[L])}</a>' for c in S['kategoriler'])
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(v, ensure_ascii=False)}</script>' for v in (veri or []))
    return f'''<!DOCTYPE html>
<html lang="{t['lang']}" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)}</title>
<meta name="description" content="{e(aciklama)}">
<link rel="icon" href="/img/favicon-32.png" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="canonical" href="{S['alan_adi']}{temiz(yol)}">
{''.join(f'<link rel="alternate" hreflang="{x}" href="{S["alan_adi"]}{temiz(alts[x])}">' for x in DILLER)}<link rel="alternate" hreflang="x-default" href="{S['alan_adi']}{temiz(alts['tr'])}">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Structbox">
<meta property="og:url" content="{S['alan_adi']}{temiz(yol)}"><meta property="og:image" content="{S['alan_adi']}/img/paylas/{gorsel}.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/stil.css?v={surum('stil.css')}">
<script src="/site.js?v={surum('site.js')}" defer></script>
{sayac()}{ld}
</head>
<body id="top"{eski}>
<header class="ust"><div class="kap">
<a class="logo" href="{t['home']}"><img src="/img/logo.svg" alt="Structbox" width="176" height="50"></a>
<nav class="menu" id="menu">{navh}</nav>
<div class="diller">{''.join(f'<a class="dil" href="{alts[x]}" hreflang="{x}" lang="{x}">{ETIKET[x]}</a>' for x in DILLER if x != L)}</div>
<button class="ac" aria-label="Menu" aria-expanded="false" aria-controls="menu">☰</button>
</div></header>
<main>
{govde}
</main>
<footer class="alt"><div class="kap">
<div><img src="/img/logo-koyu.svg" alt="Structbox" width="150" height="43"><p>{e(t['foot'])}</p></div>
<div class="altlink">{kath}</div>
<div class="altlink">{navh}</div>
<div class="altlink"><a href="{S['magaza']['etsy']}" rel="noopener">Etsy</a><a href="{S['iletisim']['instagram']}" rel="noopener">Instagram</a><a href="{S['iletisim']['youtube']}" rel="noopener">YouTube</a></div>
</div><div class="kap telif">© 2026 Structbox. {e(t['rights'])}</div></footer>
</body>
</html>
'''

def kart(k, L, etiket=True):
    t, u = T[L], P(k, L)
    et = f'<span class="ketiket">{e(KAT[k][L])}</span>' if etiket else ''
    return f'''<a class="kart" href="{t['prod'](k)}" data-zor="{e(u['skill'] or '')}">
<div class="kres{" foto" if k in FOTO else ""}"><img src="/img/urun/{k}.webp" alt="{e(u['title'])}" loading="lazy" width="900" height="900"></div>
<div class="kbil">{et}<h3>{e(u['title'])}</h3>
<p class="kmeta">{e(u['skill'] or '')}{' · ' + e(u['hours']) if u['hours'] else ''}</p></div></a>'''

# ---------------------------------------------------------------- 3B evler
MODEL3B = {'house': '/3b/ev1/', 'house2': '/3b/ev2/'}   # tarayıcıda açılan 3B montaj modeli (kaynak/3b/)
EVLER = [k for k in S['kategoriler'][0]['urunler'] if k in MODEL3B]
FOTO = EVLER + S.get('gercekci', [])   # kartı kenardan kenara dolduran gerçekçi görseller
def asama_say(k):   # modeldeki aşama sayısı, doğrudan model verisinden
    b = open(os.path.join(KOK, MODEL3B[k].strip('/'), 'model-tam.bin'), 'rb').read()
    n = int.from_bytes(b[:4], 'little')
    return len(json.loads(b[4:4 + n])['etiketler'])
ASAMA_SAY = {k: asama_say(k) for k in EVLER}
ASAMA = {k: json.load(open(os.path.join(KOK, 'img', 'ev', k, 'asama.json'), encoding='utf-8')) for k in EVLER}
def adres3b(k, L, birim=None):
    return f'{MODEL3B[k]}?lang={L}&amp;birim={birim or ("mm" if L == "tr" else "inc")}'
def kurucu(k, L, oto=False, gizli=False, dugme=True):
    # evi aşama aşama kuran kaydırıcı: gerçek 3B modelden alınmış kareler (img/ev/<ev>/); son kare betiksiz de görünür
    t = T[L]; a = ASAMA[k]; son = a[-1]
    v = e(json.dumps([dict(no=x['no'], ad=x[L]) for x in a], ensure_ascii=False, separators=(',', ':')))
    return f'''<div class="kurucu" data-ev="{k}" data-asama="{v}"{' data-oto="1"' if oto else ''}{' hidden' if gizli else ''}>
<div class="ekran"><img class="gorunur" src="/img/ev/{k}/{son['no']:02d}.webp" alt="{e(P(k, L)['title'])} · {e(t['img_alt'])}" width="1080" height="720"{' loading="lazy"' if gizli or not oto else ' fetchpriority="high"'}></div>
<div class="kumanda"><button class="oynat" type="button" aria-label="{e(t['oynat'])}" data-oynat="{e(t['oynat'])}" data-dur="{e(t['durdur'])}"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path class="o" d="M8 5v14l11-7z"/><path class="d" d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg></button>
<div class="kay"><input type="range" min="0" max="{len(a) - 1}" value="{len(a) - 1}" aria-label="{e(t['asama'])}"><span class="asama-ad">{e(son[L])}</span></div>
<a class="btn {'ana' if dugme else 'ikinci'} ac3b" href="{adres3b(k, L)}">{e(t['ac3b'])}</a></div></div>'''
def ev_kart(k, L):
    t, u = T[L], P(k, L); sp = u['specs']
    return f'''<article class="evk"><a class="evk-g" href="{t['prod'](k)}" tabindex="-1" aria-hidden="true"><img src="/img/ev/{k}/dis.webp" alt="" loading="lazy" width="1500" height="1000"></a>
<div class="evk-b"><h3><a href="{t['prod'](k)}">{e(u['title'])}</a></h3><p>{e(sp[1][1])}</p><p>{e(sp[2][1])}</p>
<p class="kmeta">{e(t['ev_as'](ASAMA_SAY[k]))} · {e(sp[-1][1])}</p>
<div class="btns"><a class="btn ana" href="{adres3b(k, L)}">{e(t['ac3b_k'])}</a><a class="btn ikinci" href="{t['prod'](k)}">{e(t['ev_plan'])}</a></div></div></article>'''
def ozellikler(L):
    t = T[L]; g = ['asama', 'cati', 'kart', 'olc']
    return ''.join(f'<div class="oz"><img src="/img/ev/oz-{x}-{L}.webp" alt="" loading="lazy" width="900" height="600"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for x, (a, b) in zip(g, t['oz']))
def iz_ld(L, adimlar):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': a, 'item': S['alan_adi'] + temiz(y)} for i, (a, y) in enumerate(adimlar)]}

def satin(k, L, buyuk=True):
    # satış yalnız Etsy'den (1 Ocak 2027)
    t = T[L]; sira = ('etsy',)
    alt = P(k, L).get('magaza_alt') or {}   # ürüne özel alt yazı (ör. DXF + PDF paftalar)
    return ''.join(f'<a class="btn magaza {"ana" if i == 0 else "ikinci"}" href="{link(k, m)}" rel="noopener"><b>{e(t["magaza"][m][0])}</b><small>{e(alt.get(m) or t["magaza"][m][1])}</small></a>' for i, m in enumerate(sira))

def temiz(yol):
    # sayfa adresini uzantısız yazar: /rehber.html -> /rehber, /en/index.html -> /en/
    if yol.endswith('index.html'): return yol[:-len('index.html')]
    return yol[:-5] if yol.endswith('.html') else yol

def goreli(yol, icerik):
    # alan adı bağlıyken sayfa bağlantıları kökten ve uzantısız yazılır (structbox.com.tr/rehber);
    # bağlı değilken (github.io alt klasörü) her şey sayfanın yerine göre göreli olur ve index.html'e gider
    derin = yol.count('/') - 1
    on = '/' if yol == '/404.html' else '../' * derin  # 404 her adreste açılır: kökten yazılır
    def cev(m):
        hedef = m.group(2); frag = ''
        if '#' in hedef: hedef, frag = hedef.split('#', 1); frag = '#' + frag
        sayfa = hedef == '' or hedef.endswith('/') or hedef.endswith('.html')
        if S.get('alan_adi_bagli') and m.group(1) == 'href' and sayfa:
            return f'href="{temiz("/" + hedef)}{frag}"'
        if hedef == '' or hedef.endswith('/'): hedef += 'index.html'
        return f'{m.group(1)}="{on}{hedef}{frag}"'
    return re.sub(r'(href|src)="/(?!/)([^"]*)"', cev, icerik)

def yaz(yol, icerik):
    icerik = goreli(yol, icerik)
    p = os.path.join(DIST, yol.lstrip('/'))
    if p.endswith('/'): p += 'index.html'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(icerik)

# ---------------------------------------------------------------- sayfalar
def video_kutu(yt, baslik, kapak, sure, etiket, olay):
    return f'''<div class="video"><a class="video-ac" href="https://www.youtube.com/watch?v={yt}" data-yt="{yt}" data-baslik="{e(baslik)}" data-olay="{olay}" rel="noopener" aria-label="{e(etiket)}"><img src="/img/video/{kapak}" alt="" width="1280" height="720" loading="lazy"><span class="video-d" aria-hidden="true"><svg viewBox="0 0 24 24" width="34" height="34"><path d="M8 5v14l11-7z" fill="currentColor"/></svg></span><span class="video-s">{sure}</span></a></div>'''
def yapim_video(k, L):   # ürünün yapım videoları (site.json > yapim_videolari): Türkçede metrik, İngilizcede inç + metrik
    t = T[L]; v = (S.get('yapim_videolari') or {}).get(k)
    if not v: return ''
    sira = ['metrik'] if L == 'tr' else ['inc', 'metrik']
    ad = {'metrik': t['yv_m'], 'inc': t['yv_i']}
    kutu = ''.join(f'<figure>{video_kutu(v[b]["youtube"], v[b]["baslik"], f"{k}-{b}.webp", v[b]["sure_yazi"], t["yv_o"] + ": " + ad[b], f"{k}-{b}")}' + (f'<figcaption>{e(ad[b])}</figcaption>' if len(sira) > 1 else '') + '</figure>' for b in sira)
    return f'''<section class="kap blok yapim" id="video"><h2>{e(t['yv_t'])}</h2><p class="alt-baslik">{e(t['yv_s'])}{f" {e(t['yv_n'])}" if t['yv_n'] else ''}</p><div class="yapim-v{' tek' if len(sira) == 1 else ''}">{kutu}</div></section>'''
def yapim_ld(k, L):
    v = (S.get('yapim_videolari') or {}).get(k) or {}
    return [{'@context': 'https://schema.org', '@type': 'VideoObject', 'name': x['baslik'], 'description': T['en']['yv_s'], 'thumbnailUrl': [f"{S['alan_adi']}/img/video/{k}-{b}.webp"], 'uploadDate': x['tarih'], 'duration': x['sure'], 'inLanguage': 'en', 'embedUrl': 'https://www.youtube-nocookie.com/embed/' + x['youtube']} for b, x in v.items() if L == 'en' or b == 'metrik']
def video(L):      # tanıtım videosu: YouTube ancak oynat düğmesine basılınca yüklenir (site.js), o zamana kadar çerez yok
    t = T[L]; v = S.get('video') or {}
    if not v.get('youtube'): return ''
    kanal = f'<a class="hero-link" href="{S["iletisim"]["youtube"]}" rel="noopener">{e(t["vid_k"])} {t["ok"]}</a>'
    return f'''<section class="kap blok video-b">{video_kutu(v['youtube'], v['baslik'], 'tanitim.webp', v['sure_yazi'], t['vid_o'], 'tanitim')}
<div><h2>{e(t['vid_t'])}</h2><p>{e(t['vid_s'])}{f' <small>{e(t["vid_n"])}</small>' if t['vid_n'] else ''}</p>{kanal}</div></section>
'''
def video_ld():
    v = S.get('video') or {}
    if not v.get('youtube'): return []
    return [{'@context': 'https://schema.org', '@type': 'VideoObject', 'name': v['baslik'], 'description': T['en']['vid_s'], 'thumbnailUrl': [S['alan_adi'] + '/img/video/tanitim.webp'], 'uploadDate': v['tarih'], 'duration': v['sure'], 'inLanguage': 'en', 'embedUrl': 'https://www.youtube-nocookie.com/embed/' + v['youtube']}]

def ana(L):
    t = T[L]; ev = S['kategoriler'][0]; oy = S['kategoriler'][1]
    sec = ''.join(f'<button type="button" data-ev="{k}" aria-pressed="{"true" if i == 0 else "false"}">{e(t["kisa"].get(k) or P(k, L)["title"])}</button>' for i, k in enumerate(EVLER))
    kats = ''.join(f'<a class="katk" href="{kyol(c, L)}"><img{' class="foto"' if c["kapak"] in FOTO else ''} src="/img/urun/{c["kapak"]}.webp" alt="" loading="lazy" width="900" height="900"><b>{e(c[L])}</b><small>{e(t["ne_n"](len(c["urunler"])))}</small></a>' for c in S['kategoriler'])
    ins = ''.join(f'<div class="ici"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in t['in_items'])
    how = ''.join(f'<div class="adim"><span class="no">{i+1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(t['how']))
    g = f'''<section class="hero"><div class="kap hero-ic">
<div class="hero-yazi"><h1>{e(t['hero_t'])}</h1><p>{e(t['hero_s'])}</p><a class="hero-link" href="{kyol(ev, L)}">{e(t['hero_b1'])} {t['ok']}</a></div>
<div class="hero-ev"><div class="ev-sec" role="group" aria-label="{e(ev[L])}">{sec}</div>{''.join(kurucu(k, L, oto=i == 0, gizli=i > 0) for i, k in enumerate(EVLER))}</div></div></section>
{video(L)}<section class="kap blok"><h2>{e(t['ne_t'])}</h2><div class="katlar">{kats}</div></section>
<section class="kap blok"><h2>{e(t['ev_t'])}</h2><p class="alt-baslik">{e(t['ev_s'])}</p><div class="evler">{''.join(ev_kart(k, L) for k in EVLER)}</div></section>
<section class="bant"><div class="kap blok"><h2>{e(t['oz_t'])}</h2><p class="alt-baslik">{e(t['oz_s'])}</p><div class="ozler">{ozellikler(L)}</div></div></section>
<section class="kap blok"><div class="bas"><h2>{e(t['cocuk_t'])}</h2><a href="{kyol(oy, L)}">{e(t['hepsi'])} {t['ok']}</a></div><div class="izgara">{''.join(kart(k, L, False) for k in oy['urunler'])}</div></section>
<section class="kap blok"><div class="bas"><h2>{e(t['ilk_t'])}</h2><a href="{t['cat']}">{e(t['feat_all'])} {t['ok']}</a></div><p class="alt-baslik">{e(t['ilk_s'])}</p><div class="izgara dort">{''.join(kart(k, L) for k in S['ilk_proje'])}</div></section>
<section class="kap blok"><h2>{e(t['in_t'])}</h2><div class="dortlu">{ins}</div></section>
<section class="kap blok" id="nasil"><h2>{e(t['how_t'])}</h2><div class="uclu">{how}</div></section>
<section class="kap blok"><a class="rehber-bant" href="{t['guide']}"><div><h2>{e(t['g_band_t'])}</h2><p>{e(t['g_band_s'])}</p><span class="btn ana">{e(t['g_band_b'])}</span></div><img src="/img/rehber-kesit.svg" alt="" width="380" height="290" loading="lazy"></a></section>'''
    ld = [{'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Structbox', 'url': S['alan_adi'], 'logo': S['alan_adi'] + '/img/apple-touch-icon.png', 'email': S['iletisim']['eposta'], 'sameAs': [S['iletisim']['instagram'], S['iletisim']['youtube'], S['magaza']['etsy']]}] + video_ld()
    yaz(t['home'], sayfa(L, t['home'], t['meta_home'], t['meta_desc'], g, {x: T[x]['home'] for x in DILLER}, veri=ld))

def katalog(L):
    t = T[L]
    git = ''.join(f'<a href="#{c["id"]}">{e(c[L])}</a>' for c in S['kategoriler'])
    zor = list(dict.fromkeys(P(k, L)['skill'] for z in ('Beginner', 'Intermediate', 'Advanced') for k in SATILAN if U[k]['en']['skill'] == z))
    filt = f'<span>{e(t["zor_t"])}</span><button type="button" aria-pressed="true" data-f="*">{e(t["all"])}</button>' + ''.join(f'<button type="button" aria-pressed="false" data-f="{e(z)}">{e(z)}</button>' for z in zor)
    bol = ''.join(f'''<section class="kat-bolum" id="{c['id']}"><div class="bas"><h2><a href="{kyol(c, L)}">{e(c[L])}</a></h2><a href="{kyol(c, L)}" aria-label="{e(c[L])}: {e(t['kat_git'])}">{e(t['kat_git'])} {t['ok']}</a></div><p class="alt-baslik">{e(c['acik_' + L])}</p>
<div class="izgara dort">{''.join(kart(k, L, False) for k in c['urunler'])}</div></section>''' for c in S['kategoriler'])
    g = f'''<section class="kap blok"><h1>{e(t['cat_t'])}</h1><p class="alt-baslik">{e(t['cat_s'])}</p>
<nav class="cipler" aria-label="{e(t['kat_t'])}">{git}</nav><div class="filtre" id="filtre" role="group" aria-label="{e(t['zor_t'])}">{filt}</div>{bol}</section>'''
    yaz(t['cat'], sayfa(L, t['cat'], f"{t['cat_t']} · Structbox", t['meta_desc'], g, {x: T[x]['cat'] for x in DILLER}, eski=f" data-eski='{json.dumps(S['eski_kategori'])}'"))

def baslik_sayfasi(c, L):
    # her başlığın kendi sayfası; ahşap evler sayfasında ayrıca 3B kurucular, karşılaştırma ve paket bilgisi var
    t = T[L]; yol = kyol(c, L); ev = c is S['kategoriler'][0]
    iz = f'<nav class="iz"><a href="{t["home"]}">Structbox</a> / <a href="{t["cat"]}">{e(t["cat_t"])}</a> / {e(c[L])}</nav>'
    diger = ''.join(f'<a href="{kyol(d, L)}">{e(d[L])}</a>' for d in S['kategoriler'] if d is not c)
    if ev:
        us = [P(k, L) for k in EVLER]
        sat = [(a, [dict(map(tuple, u['specs'])).get(a, '') for u in us]) for a, _ in us[0]['specs']]
        sat += [(t['time'], [u['hours'] for u in us]), (t['asama'], [t['ev_as'](ASAMA_SAY[k]) for k in EVLER])]
        tab = '<tr><td></td>' + ''.join(f'<th scope="col"><a href="{t["prod"](k)}">{e(P(k, L)["title"])}</a></th>' for k in EVLER) + '</tr>' + ''.join(f'<tr><th scope="row">{e(a)}</th>' + ''.join(f'<td>{e(x)}</td>' for x in v) + '</tr>' for a, v in sat)
        bol = ''.join(f'''<section class="ev-bolum"><div class="bas"><h2><a href="{t['prod'](k)}">{e(P(k, L)['title'])}</a></h2><a href="{t['prod'](k)}">{e(t['ev_plan'])} {t['ok']}</a></div><p class="alt-baslik">{e(P(k, L)['specs'][1][1])}. {e(P(k, L)['specs'][2][1])}.</p>{kurucu(k, L)}</section>''' for k in EVLER)
        paket = ''.join(f'<li>{e(x)}</li>' for x in us[-1]['icerik'][1:])
        g = f'''<section class="kap blok">{iz}<h1>{e(t['evs_t'])}</h1><p class="alt-baslik">{e(c['acik_' + L])}</p>{bol}</section>
<section class="bant"><div class="kap blok"><h2>{e(t['oz_t'])}</h2><p class="alt-baslik">{e(t['oz_s'])}</p><div class="ozler">{ozellikler(L)}</div></div></section>
<section class="kap blok"><h2>{e(t['evs_kars'])}</h2><div class="tablo"><table class="kars">{tab}</table></div></section>
<section class="kap blok iki"><div><h2>{e(t['evs_al'])}</h2><ul class="tik">{paket}</ul></div><div class="uyari"><h2>{e(t['ruhsat_t'])}</h2><p>{e(t['ruhsat'])}</p><p><a href="{t['guide']}">{e(t['g_band_t'])} {t['ok']}</a></p></div></section>'''
    else:
        g = f'''<section class="kap blok">{iz}<h1>{e(c[L])}</h1><p class="alt-baslik">{e(c['acik_' + L])}</p><div class="izgara">{''.join(kart(k, L, False) for k in c['urunler'])}</div></section>'''
    g += f'<section class="kap blok"><h2>{e(t["kat_diger"])}</h2><nav class="cipler">{diger}</nav></section>'
    ld = [iz_ld(L, [('Structbox', t['home']), (t['cat_t'], t['cat']), (c[L], yol)])]
    yaz(yol, sayfa(L, yol, f"{t['evs_t'] if ev else c[L] + (' için yapım planları' if L == 'tr' else ' plans')} · Structbox", c['acik_' + L], g, {x: kyol(c, x) for x in DILLER}, gorsel='genel' if ev else c['kapak'], veri=ld))

def model3b(k, L):
    # satın alma düğmelerinin altında 3B kutusu; İngilizcede inç ve metrik ev ayrı ayrı
    if k not in MODEL3B: return ''
    t = T[L]
    d = f'<a class="btn ikinci" href="{adres3b(k, L)}">{e(t["ac3b_k"])}</a>' if L == 'tr' else f'<a class="btn ikinci" href="{adres3b(k, L, "inc")}">Imperial house (in)</a><a class="btn ikinci" href="{adres3b(k, L, "mm")}">Metric house (mm)</a>'
    return f'<div class="kutu3b"><h2>{e(t["kutu3b_t"])}</h2><p>{e(t["ev_as"](ASAMA_SAY[k]))}. {e(t["oz_s"])}</p><div class="btns">{d}</div></div>'

def urun(k, L):
    t = T[L]; u = P(k, L); um = U[k]['enM']
    specs = ''.join(f'<tr><th>{e(a)}</th><td>{e(b)}</td></tr>' for a, b in u['specs'])
    if L == 'en':  # metric values next to the inch ones
        specs = ''.join(f'<tr><th>{e(a)}</th><td>{e(b)}' + (f'<small>{e(bm)}</small>' if bm != b and bm not in b else '') + '</td></tr>' for (a, b), (_, bm) in zip(u['specs'], um['specs']))
    feats = ''.join(f'<li>{e(x)}</li>' for x in (u['features'] or []))
    pdf = ''.join(f'<li>{e(x)}</li>' for x in (u.get('icerik') or t['pdf_items']))
    # ölçü görselleri: metrik (Türkçe sayfada Türkçe mm, diğerlerinde İngilizce mm) ve inç (İngilizce, inç + mm)
    olcu = [(f'/img/olcu/{k}-olcu-{"tr" if L == "tr" else "enM"}.webp', t['dim_m']), (f'/img/olcu/{k}-olcu-en.webp', t['dim_i'])]
    olcu = [(s_, a) for s_, a in olcu if os.path.exists(os.path.join(KOK, s_.lstrip('/')))]
    thumbs = f'<button class="aktif" data-src="/img/urun/{k}.webp" aria-label="{e(t["g3b"])}"><img src="/img/urun/{k}.webp" alt="" width="90" height="90"><span>{e(t["g3b"])}</span></button>' + ''.join(f'<button data-src="{s_}" aria-label="{e(t["dim_alt"])}: {e(a)}"><img src="{s_}" alt="" width="120" height="90" loading="lazy"><span>{e(a)}</span></button>' for s_, a in olcu)
    if k in S.get('gercekci', []):   # gerçekçi görseller: img/galeri/<ürün>-<ad>.webp
        ek = [(f'/img/galeri/{k}-{a}.webp', t[x]) for a, x in (('detay', 'g_detay'), ('parca', 'g_parca'), (f'adim-{L}', 'g_adim')) if os.path.exists(os.path.join(KOK, 'img', 'galeri', f'{k}-{a}.webp'))]
        thumbs = ''.join(f'<button{" class=aktif" if i == 0 else ""} data-src="{s_}" aria-label="{e(a)}"><img src="{s_}" alt="" width="{w}" height="90" loading="lazy"><span>{e(a)}</span></button>' for i, (s_, a, w) in enumerate([(f'/img/urun/{k}.webp', t['g_foto'], 90)] + [(x, a, 90) for x, a in ek[:1]] + [(x, a, 120) for x, a in olcu] + [(x, a, 90) for x, a in ek[1:]]))
    fact = lambda a, b: f'<div><span>{e(a)}</span><b>{e(str(b))}</b></div>' if b else ''
    rel = [x for x in KAT[k]['urunler'] if x != k][:3]
    if len(rel) < 3: rel += [x for x in S['one_cikan'] if x != k and x not in rel][:3 - len(rel)]
    c = KAT[k]
    if k in MODEL3B:   # evler: durağan görsel yerine evi kuran kaydırıcı ve modelden iç görünüşler
        ic = [('ic1', t['ic1b']), ('ic2', t['ic2'])] if os.path.exists(os.path.join(KOK, 'img', 'ev', k, 'ic2.webp')) else [('ic1', t['ic1'])]
        ic = ic + [('oda', t['oda_g']), ('aksam', t['aksam_g'])]
        fig = ''.join(f'<figure><img src="/img/ev/{k}/{d}.webp" alt="" loading="lazy" width="1500" height="1000"><figcaption>{e(a)}</figcaption></figure>' for d, a in reversed(ic))
        if olcu: fig += f'<figure><img src="{olcu[-1 if L == "en" else 0][0]}" alt="{e(t["dim_alt"])}" loading="lazy" width="1350" height="1050"><figcaption>{e(t["plan_g"])}</figcaption></figure>'
        galeri = f'<div class="galeri ev-galeri">{kurucu(k, L, dugme=False)}{fig}</div>'
        ruhsat = f'<div class="uyari"><h2>{e(t["ruhsat_t"])}</h2><p>{e(t["ruhsat"])}</p></div>'
    else:
        galeri = f'''<div class="galeri{' gercekci' if k in FOTO else ''}"><div class="buyuk"><img id="gbuyuk" src="/img/urun/{k}.webp" alt="{e(u['title'])} · {e(t['img_alt'])}" width="900" height="900"></div>
<div class="kucuk" id="gkucuk">{thumbs}</div></div>'''
        ruhsat = ''
    g = f'''<section class="kap blok urun">
<nav class="iz"><a href="{t['home']}">Structbox</a> / <a href="{kyol(c, L)}">{e(c[L])}</a></nav>
<div class="urun-ic">{galeri}
<div class="bilgi"><h1>{e(u['title'])}</h1><p class="ozet">{e(u['summary'] or '')}</p>
<div class="olgu">{fact(t['skill'], u['skill'])}{fact(t['time'], u['hours'])}{fact(t['parts'], u['parts'])}{fact(t['steps'], u['steps'])}</div>
<div class="btns">{satin(k, L)}</div><p class="not">{e(u.get('buy_note') or t['buy_note'])}</p>{model3b(k, L)}
<h2>{e(t['specs_t'])}</h2><table class="olcu">{specs}</table>
{f"<h2>{e(t['feats_t'])}</h2><ul class='tik'>{feats}</ul>" if feats else ''}
<h2>{e(u.get('icerik_t') or t['pdf_t'])}</h2><ul class="tik">{pdf}</ul>{ruhsat}</div></div></section>
{yapim_video(k, L)}
<section class="kap blok"><h2>{e(t['related'])}</h2><div class="izgara">{''.join(kart(x, L) for x in rel)}</div></section>'''
    ld = [iz_ld(L, [('Structbox', t['home']), (c[L], kyol(c, L)), (u['title'], t['prod'](k))])] + yapim_ld(k, L)
    yaz(t['prod'](k), sayfa(L, t['prod'](k), f"{u['title']} · Structbox", (u['summary'] or '')[:155], g, {x: T[x]['prod'](k) for x in DILLER}, k, veri=ld))

def sss(L):
    t = T[L]
    q = ''.join(f'<details><summary>{e(a)}</summary><p>{e(b)}</p></details>' for a, b in t['faqs'])
    g = f'<section class="kap blok dar"><h1>{e(t["faq_t"])}</h1><div class="sss">{q}</div></section>'
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in t['faqs']]}]
    yaz(t['faq'], sayfa(L, t['faq'], f"{t['faq_t']} · Structbox", t['meta_desc'], g, {x: T[x]['faq'] for x in DILLER}, veri=ld))

def hakkinda(L):
    t = T[L]; i = S['iletisim']
    p = ''.join(f'<p>{e(x)}</p>' for x in t['abouts'])
    g = f'''<section class="kap blok dar"><h1>{e(t['about_t'])}</h1>{p}
<h2>{e(t['contact_t'])}</h2><div class="iletisim">
{f'<a href="mailto:{i["eposta"]}"><span>{e(t["mail"])}</span><b>{e(i["eposta"])}</b></a>' if i.get('eposta') else ''}
<a href="{i['instagram']}" rel="noopener"><span>{e(t['ig'])}</span><b>{e(i['instagram_ad'])}</b></a>
<a href="{i['youtube']}" rel="noopener"><span>YouTube</span><b>{e(i['youtube_ad'])}</b></a>
<a href="{S['magaza']['etsy']}" rel="noopener"><span>Etsy</span><b>{e(S['magaza']['etsy'].replace('https://www.',''))}</b></a></div></section>'''
    yaz(t['about'], sayfa(L, t['about'], f"{t['about_t']} · Structbox", t['meta_desc'], g, {x: T[x]['about'] for x in DILLER}))

def bulunamadi():
    # GitHub Pages bulunamayan her adreste bu sayfayı gösterir (Türkçe + İngilizce)
    t = T['tr']; te = T['en']
    g = f'''<section class="kap blok dar"><h1>Sayfa bulunamadı</h1>
<p class="alt-baslik">Aradığın sayfa taşınmış ya da hiç olmamış olabilir. <span lang="en">Page not found.</span></p>
<div class="btns"><a class="btn ana" href="/">Ana sayfa</a><a class="btn ikinci" href="{t['cat']}">Bütün planlar</a><a class="btn ikinci" href="{te['home']}" lang="en">English</a></div></section>'''
    yaz('/404.html', sayfa('tr', '/404.html', 'Sayfa bulunamadı · Structbox', t['meta_desc'], g, {x: T[x]['home'] for x in DILLER}))

# ---------------------------------------------------------------- ahşap ev rehberi
REH = os.path.join(KOK, 'rehber')
REH_TARIH = {'tr': '20 Aralık 2026', 'en': '20 December 2026'}
def rehber_metni(L):
    if L == 'tr':
        h = open(os.path.join(REH, 'tr.html'), encoding='utf-8').read()
        h = re.sub(r'<li data-checked="(?:true|false)"><p><input type="checkbox" disabled> (.*?)</p>\s*</li>', r'<li class="k">\1</li>', h, flags=re.S)
        h = h.replace('<ul><li class="k">', '<ul class="kontrol"><li class="k">').replace('<li class="k">', '<li>')
    else:
        d = os.path.join(REH, L)
        h = '\n'.join(open(os.path.join(d, f), encoding='utf-8').read() for f in sorted(os.listdir(d)) if f.endswith('.html'))
    h = re.sub(r'<h1>.*?</h1>\s*<p class="ust">.*?</p>', '', h, count=1, flags=re.S)
    return h

PDF_AD = {'tr': 'Structbox-Ahsap-Ev-Yapimi-Rehberi-TR.pdf', 'en': 'Structbox-Timber-House-Building-Guide-EN.pdf'}
PDF_ETIKET = {'tr': ('Türkçe', 'Türkçe PDF'), 'en': ('English', 'English PDF')}
def rehber(L):
    # rehber sitede gösterilmez; yalnızca dile göre indirilebilir PDF'ler sunulur (rehber/pdf.py üretir)
    t = T[L]; sira = [L] + [x for x in DILLER if x != L]
    def boyut(x):
        return f"{os.path.getsize(os.path.join(REH, 'pdf', PDF_AD[x])) / 1e6:.1f} MB"
    btn = ''.join(f'<a class="btn magaza {"ana" if i == 0 else "ikinci"}" href="/indir/{PDF_AD[x]}" download lang="{x}"><b>{e(PDF_ETIKET[x][1])}</b><small>PDF · {boyut(x)}</small></a>' for i, x in enumerate(sira))
    maddeler = ''.join(f'<li>{e(m)}</li>' for m in t['g_list'])
    g = f'''<section class="kap blok dar"><h1>{e(t['g_t'])}</h1>
<p class="alt-baslik">{e(t['g_s'])}</p>
<div class="btns">{btn}</div><p class="not">{e(t['g_note'])}</p>
<h2>{e(t['g_in'])}</h2><ul class="tik">{maddeler}</ul></section>'''
    yaz(t['guide'], sayfa(L, t['guide'], f"{t['g_t']} · Structbox", t['g_s'][:155], g, {x: T[x]['guide'] for x in DILLER}))

# ---------------------------------------------------------------- çalıştır
if os.path.exists(DIST): shutil.rmtree(DIST)
os.makedirs(DIST)
shutil.copytree(os.path.join(KOK, 'img'), os.path.join(DIST, 'img'))
for f in os.listdir(os.path.join(DIST, 'img', 'urun')):
    if f[:-5] not in SATILAN: os.remove(os.path.join(DIST, 'img', 'urun', f))   # satılmayan ürün görselleri siteye konmaz
shutil.copytree(os.path.join(KOK, 'fonts'), os.path.join(DIST, 'fonts'))
shutil.copytree(os.path.join(KOK, '3b'), os.path.join(DIST, '3b'))   # 3B montaj modelleri (tek başına sayfa + veri)
# Bütün evler tek görüntüleyiciyi kullanır (3b/ortak/izleyici.html); her evin klasöründe yalnız ev.json (başlık, ölçü notları, çatı adımları) ve model verisi durur.
import json as _json
_sablon = open(os.path.join(KOK, '3b', 'ortak', 'izleyici.html'), encoding='utf-8').read()
if S.get('sayac'): _sablon = _sablon.replace('</head>', '<script>window.goatcounter = {path: location.pathname}</script>\n' + sayac() + '</head>', 1)
os.remove(os.path.join(DIST, '3b', 'ortak', 'izleyici.html'))   # gercek.js ve doku/ yayında kalır (gerçekçi görünüm)
for _d in os.listdir(os.path.join(DIST, '3b')):
    if _d == 'ortak': continue
    _ej = os.path.join(DIST, '3b', _d, 'ev.json')
    _ev = _json.load(open(_ej, encoding='utf-8'))
    _k = next(k for k, v in MODEL3B.items() if v == f'/3b/{_d}/')   # panelden ürün sayfasına giden düğme
    _ev.update({'urun_' + L: temiz(T[L]['prod'](_k)) for L in DILLER})
    _m = _sablon.replace('{{ev_json}}', _json.dumps(_ev, ensure_ascii=False))
    for _k in ('baslik_tr', 'aciklama_meta'):
        _m = _m.replace('{{%s}}' % _k, e(_ev[_k]))
    assert '{{' not in _m, _d
    open(os.path.join(DIST, '3b', _d, 'index.html'), 'w', encoding='utf-8').write(_m)
    os.remove(_ej)
# önbellek: veri değişince adres de değişsin (GitHub Pages dosyaları 10 dk önbellekte tutar)
import hashlib
_or = os.path.join(KOK, '3b', 'ortak')
_gh = hashlib.sha1(b''.join(open(os.path.join(_or, *f), 'rb').read() for f in [('gercek.js',)] + [('doku', x) for x in sorted(os.listdir(os.path.join(_or, 'doku')))])).hexdigest()[:10]
for _d in os.listdir(os.path.join(DIST, '3b')):
    if _d == 'ortak': continue
    _k = os.path.join(DIST, '3b', _d)
    _h = hashlib.sha1(b''.join(open(os.path.join(_k, f), 'rb').read() for f in sorted(os.listdir(_k)) if f != 'index.html')).hexdigest()[:10]
    _i = os.path.join(_k, 'index.html')
    _m = open(_i, encoding='utf-8').read().replace('__SURUM__', _h).replace('__GERCEK__', _gh)
    open(_i, 'w', encoding='utf-8').write(_m)
for _f in ('stil.css', 'site.js'): shutil.copy(os.path.join(KOK, _f), os.path.join(DIST, _f))
for _k in EVLER: os.remove(os.path.join(DIST, 'img', 'ev', _k, 'asama.json'))
os.makedirs(os.path.join(DIST, 'indir'))
for _f in (PDF_AD[x] for x in DILLER): shutil.copy(os.path.join(KOK, 'rehber', 'pdf', _f), os.path.join(DIST, 'indir', _f))
# ana sayfa rehber bandı için yazısız kesit görseli (renkler sabit)
RENK = {'--cds-text-primary': '#1F2937', '--cds-text-secondary': '#6B7280', '--cds-chart-axis': '#9CA3AF', '--cds-chart-grid': '#E5E7EB', '--cds-chart-categorical-1': '#D9843F', '--cds-chart-reference-tint': '#F3E6D6'}
_svg = open(os.path.join(KOK, 'rehber', 'cizim', 'out', 'ev2-kesit-tr.svg'), encoding='utf-8').read()
_svg = re.sub(r'<text[^>]*>.*?</text>', '', _svg).replace('viewBox="0 0 760 630"', 'viewBox="130 60 500 520"')
_svg = re.sub(r'var\((--[a-z0-9-]+)\)', lambda m: RENK[m.group(1)], _svg)
open(os.path.join(DIST, 'img', 'rehber-kesit.svg'), 'w', encoding='utf-8').write(_svg)
for L in DILLER:
    for c in S['kategoriler']: baslik_sayfasi(c, L)
    ana(L); katalog(L); sss(L); hakkinda(L); rehber(L)
bulunamadi()
for L in DILLER:
    for k in SATILAN: urun(k, L)
# kapalı dillerin eski adresleri: aynı sayfanın İngilizcesine yönlendiren küçük sayfalar
def yonlendir(eski, yeni):
    hedef = S['alan_adi'] + temiz(yeni)
    yaz(eski, f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Structbox</title><link rel="canonical" href="{hedef}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={hedef}"></head><body><a href="{hedef}">{hedef}</a></body></html>')
# eski Arapça adresler (/ar/...) aynı yolun İngilizcesine gider
for p in ('home', 'cat', 'guide', 'faq', 'about'): yonlendir('/ar/' + T['en'][p][len('/en/'):], T['en'][p])
for k in SATILAN: yonlendir('/ar/' + T['en']['prod'](k)[len('/en/'):], T['en']['prod'](k))
# paylaşım görselleri (WhatsApp, Instagram, Facebook bağlantı önizlemesi): 1200 × 630 jpg
from PIL import Image
def paylas_gorseli(ad, urunler):
    hazir = os.path.join(KOK, 'img', 'galeri', f'{ad}-paylas.jpg')
    if os.path.exists(hazir):
        os.makedirs(os.path.join(DIST, 'img', 'paylas'), exist_ok=True); shutil.copy(hazir, os.path.join(DIST, 'img', 'paylas', f'{ad}.jpg')); return
    zemin = Image.new('RGB', (1200, 630), (247, 240, 232))
    n = len(urunler); boy = 600 if n == 1 else 470
    for i, k in enumerate(urunler):
        im = Image.open(os.path.join(KOK, 'img', 'urun', f'{k}.webp')).convert('RGBA').resize((boy, boy), Image.LANCZOS)
        x = (1200 - boy) // 2 if n == 1 else 20 + i * 375; y = (630 - boy) // 2 + (0 if n == 1 else (40 if i == 1 else -10))
        zemin.paste(im, (x, y), im)
    os.makedirs(os.path.join(DIST, 'img', 'paylas'), exist_ok=True)
    zemin.save(os.path.join(DIST, 'img', 'paylas', f'{ad}.jpg'), quality=85)
def paylas_ev(ad, k):
    im = Image.open(os.path.join(KOK, 'img', 'ev', k, 'dis.webp')).convert('RGB'); y = round(im.width * 630 / 1200); u = (im.height - y) // 2
    os.makedirs(os.path.join(DIST, 'img', 'paylas'), exist_ok=True)
    im.crop((0, u, im.width, u + y)).resize((1200, 630), Image.LANCZOS).save(os.path.join(DIST, 'img', 'paylas', f'{ad}.jpg'), quality=86)
paylas_ev('genel', 'house2')
for k in SATILAN: paylas_ev(k, k) if k in EVLER else paylas_gorseli(k, [k])
# site haritası
adresler = [T[L][p] for L in DILLER for p in ('home', 'cat', 'guide', 'faq', 'about')] + [kyol(c, L) for L in DILLER for c in S['kategoriler']] + [T[L]['prod'](k) for L in DILLER for k in SATILAN]
open(os.path.join(DIST, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{S["alan_adi"]}{temiz(a)}</loc></url>' for a in adresler) + '</urlset>\n')
open(os.path.join(DIST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {S["alan_adi"]}/sitemap.xml\n')
open(os.path.join(DIST, '.nojekyll'), 'w').write('')
if S.get('alan_adi_bagli'): open(os.path.join(DIST, 'CNAME'), 'w').write(S['alan_adi'].replace('https://', '') + '\n')
print(sum(len(f) for _, _, f in os.walk(DIST)), 'dosya ->', DIST)
