#!/usr/bin/env python3
"""Structbox vitrin sitesi üreticisi.

Kullanım:  cd kaynak && python3 build.py   -> ../docs/ klasörüne bütün siteyi yazar (GitHub Pages)
Veri:      site.json (mağaza linkleri, kategoriler), urunler.json (PDF motorundan), img/
Türkçe sayfalar kökte (/), İngilizce sayfalar /en/, Arapça sayfalar /ar/ altında (sağdan sola).
Arapça ürün metinleri urunler-ar.json dosyasındadır; Arapça sayfalar İngilizce mm PDF'e (Etsy) yönlendirir.
"""
import json, os, re, shutil, html

KOK = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(KOK), 'docs')   # GitHub Pages bu klasörü yayınlar
S = json.load(open(os.path.join(KOK, 'site.json'), encoding='utf-8'))
U = json.load(open(os.path.join(KOK, 'urunler.json'), encoding='utf-8'))
UA = json.load(open(os.path.join(KOK, 'urunler-ar.json'), encoding='utf-8'))
DILLER = ('tr', 'en', 'ar')
ETIKET = {'tr': 'TR', 'en': 'EN', 'ar': 'عربي'}
e = html.escape

TRMAP = str.maketrans('çğıöşüÇĞİÖŞÜâîûÂÎÛ', 'cgiosuCGIOSUaiuAIU')
def slug(t):
    t = t.translate(TRMAP).lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

SATILAN = [k for c in S['kategoriler'] for k in c['urunler']]
KAT = {k: c for c in S['kategoriler'] for k in c['urunler']}
def P(k, L):
    # sayfada gösterilen ürün metni: Arapça için metrik İngilizce veri + Arapça metinler
    if L == 'ar': return {**U[k]['enM'], **UA[k]}
    return U[k][L]
def ad(k, L): return U[k]['tr' if L == 'tr' else 'en']['title']
def sl(k, L): return slug(ad(k, L))
def link(k, magaza):
    return (S.get('urun_linkleri', {}).get(k, {}) or {}).get(magaza) or S['magaza'][magaza]

# ---------------------------------------------------------------- metinler
T = {
 'tr': dict(
  lang='tr', home='/', cat='/katalog.html', faq='/sss.html', about='/hakkimizda.html', prod=lambda k: f'/urun/{sl(k,"tr")}.html',
  ok='→', nav=['Planlar', 'Nasıl çalışır', 'SSS', 'Hakkımızda'],
  hero_t='Kendi ellerinle yap.', hero_s='Hiç bilmeyen birinin bile adım adım yapabileceği ahşap yapım planları: oyun evleri, bahçe yapıları, hayvan evleri ve ahşap oyunlar.',
  hero_b1='Planları incele', hero_b2="Shopier mağazası",
  stats=[(str(len(SATILAN)), 'yapım planı'), ('3', 'sürüm: TR mm, EN inç, EN mm'), ('PDF', 'ödemeden hemen sonra indir')],
  feat_t='Öne çıkan planlar', feat_all='Bütün planlar', kat_t='Kategoriler',
  in_t="Her PDF'in içinde", in_items=[('Malzeme ve alışveriş listesi', 'Bölgenizde kolayca bulunan kereste, levha, vida ve boya, adet adet.'), ('Kesim listesi ve yerleşimi', 'Hangi tahtadan hangi parçanın kesileceği, çizimiyle.'), ('Ölçülü parça çizimleri', 'Her parçanın ölçüsü, açısı ve evdeki yeri.'), ('Adım adım montaj', 'Her adımda çizim, vida bilgisi, kontrol ve ipucu.')],
  how_t='Nasıl çalışır', how=[('Planı seç', 'Katalogdan yapmak istediğin projeyi bul; ölçülerine ve zorluğuna bak.'), ('Satın al, indir', "Shopier'den öde, PDF hemen e-postana ve hesabına gelsin."), ('Atölyeye geç', 'Listeyle malzemeleri al, adımları sırayla izle.')],
  cat_t='Bütün planlar', cat_s='Kategoriye göre süz ya da hepsine göz at.', all='Hepsi',
  card_more='İncele', skill='Zorluk', time='Süre', parts='Parça', steps='Montaj adımı', specs_t='Ölçüler', feats_t='Öne çıkanlar',
  buy1="Shopier'den satın al", buy2="Etsy'de gör", buy_note='Dijital ürün: PDF plan. Ahşap ya da malzeme gönderilmez.',
  pdf_t="PDF'in içinde", pdf_items=['Kapak ve genel ölçüler', 'Malzeme, alet ve alışveriş listesi', 'Kesim listesi ve kesim yerleşimi', 'Her parçanın ölçülü çizimi', 'Adım adım montaj çizimleri', 'Boya ve bakım rehberi'],
  img_alt='3B çizim', dim_alt='Ölçü görseli', related='Benzer planlar',
  faq_t='Sık sorulan sorular', faqs=[
   ('Fiziksel bir ürün mü gönderiyorsunuz?', 'Hayır. Sattığımız şey dijital bir PDF yapım planı. Ahşap, kit ya da malzeme gönderilmez; planı izleyerek projeyi kendin yaparsın.'),
   ("PDF'i nasıl alırım?", "Shopier'de ödemeyi tamamladıktan sonra indirme bağlantısı hemen e-postana ve hesabına gelir."),
   ('Hangi ölçü birimi kullanılıyor?', 'Türkçe planlar milimetre (mm). İngilizce planların inç ve mm olmak üzere iki ayrı sürümü var.'),
   ('Malzemeleri nereden alırım?', 'Malzeme listesi Türkiye\'deki keresteciler ve yapı marketlerde kolayca bulunan ürünlere göre hazırlanır. Kesim listesini götürürsen çoğu kereste kesimi orada yaptırabilirsin.'),
   ('Daha önce hiç yapmadım, yapabilir miyim?', 'Her planın zorluk seviyesi ve tahmini süresi ürün sayfasında yazıyor. "Başlangıç" planları ilk proje için uygundur. Rehberler kısa cümlelerle, her adımda kontrol ve ipucuyla yazılır.'),
   ('Hangi aletler gerekir?', 'Her planın başında alet listesi var. Çoğu proje için bir testere, bir matkap/vidalama, şerit metre ve su terazisi yeterli.'),
   ('Planı paylaşabilir ya da satabilir miyim?', 'Plan kişisel kullanım içindir. Projeyi kendin için yapabilirsin; PDF\'i kopyalamak, paylaşmak veya satmak yasaktır.'),
   ('Dosyada bir sorun olursa?', 'Bize yaz, hemen yardımcı olalım. İletişim bilgileri Hakkımızda sayfasında.')],
  about_t='Hakkımızda', abouts=['Structbox, ahşapla bir şey yapmak isteyen herkes için yapım planları hazırlar. Amacımız basit: daha önce hiç testere tutmamış birinin bile, elindeki planı izleyerek bir hafta sonunda gerçek bir şey yapabilmesi.',
   'Her planda malzeme listesinden kesim yerleşimine, parçaların ölçülü çizimlerinden adım adım montaja kadar her şey bulunur. Çocuklar için hazırlanan planlarda güvenlik kurallarına ayrıca dikkat edilir: yuvarlatılmış kenarlar, gömülü vidalar, cam yerine pleksi ve kilitsiz kapılar.'],
  contact_t='İletişim', mail='E-posta', ig='Instagram',
  foot='Ahşap yapım planları', rights='Tüm hakları saklıdır.',
  meta_home='Structbox · Ahşap yapım planları', meta_desc='Hiç bilmeyen birinin bile yapabileceği adım adım ahşap yapım planları: oyun evleri, pergola, kümes, kedi kulübesi ve ahşap oyunlar. PDF olarak hemen indir.'),
 'en': dict(
  lang='en', home='/en/', cat='/en/catalog.html', faq='/en/faq.html', about='/en/about.html', prod=lambda k: f'/en/plan/{sl(k,"en")}.html',
  ok='→', nav=['Plans', 'How it works', 'FAQ', 'About'],
  hero_t='Build it with your own hands.', hero_s='Step-by-step woodworking plans that anyone can follow: playhouses, garden builds, pet houses and wooden games.',
  hero_b1='Browse plans', hero_b2='Shop on Etsy',
  stats=[(str(len(SATILAN)), 'woodworking plans'), ('2', 'versions: inch and metric'), ('PDF', 'instant download')],
  feat_t='Featured plans', feat_all='All plans', kat_t='Categories',
  in_t='Inside every PDF', in_items=[('Shopping list', 'Lumber, sheets, screws and paint you can find locally, piece by piece.'), ('Cut list and layout', 'Which part comes from which board, with a drawing.'), ('Dimensioned part drawings', 'Every part with its sizes, angles and where it goes.'), ('Step-by-step assembly', 'A drawing for every step, with fixings, checks and tips.')],
  how_t='How it works', how=[('Pick a plan', 'Find your project in the catalog and check its size and skill level.'), ('Buy and download', 'Check out on Etsy and download the PDF right away.'), ('Head to the workshop', 'Buy the materials from the list and follow the steps in order.')],
  cat_t='All plans', cat_s='Filter by category or browse them all.', all='All',
  card_more='View', skill='Skill', time='Time', parts='Parts', steps='Assembly steps', specs_t='Dimensions', feats_t='Highlights',
  buy1='Buy on Etsy', buy2='', buy_note='Digital product: a PDF plan. No wood or materials are shipped.',
  pdf_t='Inside the PDF', pdf_items=['Cover and overall dimensions', 'Materials, tools and shopping list', 'Cut list and cutting layout', 'Dimensioned drawing of every part', 'Step-by-step assembly drawings', 'Finishing and care guide'],
  img_alt='3D drawing', dim_alt='Dimensions image', related='Similar plans',
  faq_t='Frequently asked questions', faqs=[
   ('Do you ship a physical product?', 'No. You buy a digital PDF woodworking plan. No wood, kit or materials are shipped; you build the project yourself by following the plan.'),
   ('How do I get the PDF?', 'Right after checkout on Etsy, the download is available in your Etsy account and confirmation email.'),
   ('Which units are used?', 'Every plan comes in two English versions: imperial (inches) and metric (mm). Materials are listed with sizes sold in the US and Europe.'),
   ('I have never built anything. Can I do this?', 'Each plan shows its skill level and estimated time. "Beginner" plans are a good first project. Instructions use short sentences with a check and a tip at every step.'),
   ('Which tools do I need?', 'Every plan starts with a tool list. Most projects need a saw, a drill/driver, a tape measure and a level.'),
   ('Can I share or sell the plan?', 'Plans are for personal use. You may build the project for yourself; copying, sharing or reselling the PDF is not allowed.'),
   ('What if something is wrong with my file?', 'Message us and we will help right away. Contact details are on the About page.')],
  about_t='About', abouts=['Structbox makes woodworking plans for anyone who wants to build something with wood. Our goal is simple: even someone who has never held a saw should be able to follow the plan and build something real over a weekend.',
   'Every plan includes everything from the shopping list and cutting layout to dimensioned part drawings and step-by-step assembly. Plans for children follow extra safety rules: rounded edges, sunk screws, acrylic instead of glass and no locks.'],
  contact_t='Contact', mail='Email', ig='Instagram',
  foot='Woodworking plans', rights='All rights reserved.',
  meta_home='Structbox · Woodworking plans', meta_desc='Step-by-step woodworking plans anyone can follow: playhouses, pergola, chicken coop, cat shelter and wooden games. Instant PDF download in inch and metric.'),
 'ar': dict(
  lang='ar', home='/ar/', cat='/ar/catalog.html', faq='/ar/faq.html', about='/ar/about.html', prod=lambda k: f'/ar/plan/{sl(k,"en")}.html',
  ok='←', nav=['الخطط', 'كيف يعمل', 'الأسئلة الشائعة', 'من نحن'],
  hero_t='اصنعه بيديك.', hero_s='مخططات أعمال خشبية خطوة بخطوة يستطيع أي شخص اتباعها: بيوت ألعاب، وإنشاءات للحديقة، وبيوت للحيوانات، وألعاب خشبية.',
  hero_b1='تصفّح الخطط', hero_b2='المتجر على Etsy',
  stats=[(str(len(SATILAN)), 'مخطط بناء'), ('2', 'نسختان: مليمتر وبوصة'), ('PDF', 'تنزيل فوري')],
  feat_t='خطط مختارة', feat_all='كل الخطط', kat_t='الفئات',
  in_t='داخل كل ملف PDF', in_items=[('قائمة المشتريات', 'الخشب والألواح والبراغي والطلاء المتوفرة في منطقتك، قطعة قطعة.'), ('قائمة القطع ومخطط القصّ', 'أي قطعة تُقصّ من أي لوح، مع رسم توضيحي.'), ('رسومات القطع بالمقاسات', 'مقاس كل قطعة وزواياها ومكانها.'), ('تجميع خطوة بخطوة', 'رسم لكل خطوة، مع البراغي والتحقق ونصيحة.')],
  how_t='كيف يعمل', how=[('اختر المخطط', 'ابحث عن مشروعك في الكتالوج، واطّلع على مقاساته ومستوى صعوبته.'), ('اشترِ ونزّل', 'ادفع على Etsy ونزّل ملف PDF فوراً.'), ('إلى الورشة', 'اشترِ المواد من القائمة واتبع الخطوات بالترتيب.')],
  cat_t='كل الخطط', cat_s='صفِّ الخطط حسب الفئة أو تصفّحها كلها.', all='الكل',
  card_more='عرض', skill='المستوى', time='المدة', parts='القطع', steps='خطوات التجميع', specs_t='المقاسات', feats_t='أبرز المزايا',
  buy1='اشترِ على Etsy', buy2='', buy_note='منتج رقمي: مخطط PDF باللغة الإنجليزية، بنسختين بالمليمتر وبالبوصة. لا يُشحن خشب ولا مواد.',
  pdf_t='داخل ملف PDF', pdf_items=['الغلاف والمقاسات العامة', 'قائمة المواد والأدوات والمشتريات', 'قائمة القطع ومخطط القصّ', 'رسم بالمقاسات لكل قطعة', 'رسومات تجميع خطوة بخطوة', 'دليل الطلاء والعناية'],
  img_alt='رسم ثلاثي الأبعاد', dim_alt='صورة المقاسات', related='خطط مشابهة',
  faq_t='الأسئلة الشائعة', faqs=[
   ('هل ترسلون منتجاً مادياً؟', 'لا. ما تشتريه هو مخطط بناء رقمي بصيغة PDF. لا يُشحن خشب ولا عُدّة ولا مواد؛ أنت تبني المشروع بنفسك باتباع المخطط.'),
   ('بأي لغة المخططات؟', 'المخططات باللغة الإنجليزية، ولكل خطوة رسم توضيحي يجعلها سهلة الفهم. لكل مخطط نسختان: بالمليمتر وبالبوصة؛ وننصح بنسخة المليمتر في الدول العربية.'),
   ('كيف أحصل على ملف PDF؟', 'بعد إتمام الدفع على Etsy مباشرة، يصبح التنزيل متاحاً في حسابك على Etsy وفي رسالة التأكيد على بريدك.'),
   ('لم أصنع شيئاً من قبل، هل أستطيع؟', 'كل مخطط يذكر مستوى الصعوبة والمدة التقديرية. مخططات «مبتدئ» مناسبة كأول مشروع. التعليمات بجمل قصيرة، مع تحقق ونصيحة في كل خطوة.'),
   ('ما الأدوات التي أحتاجها؟', 'يبدأ كل مخطط بقائمة الأدوات. معظم المشاريع تحتاج إلى منشار ومثقاب كهربائي وشريط قياس وميزان ماء.'),
   ('هل يمكنني مشاركة المخطط أو بيعه؟', 'المخططات للاستخدام الشخصي. يمكنك بناء المشروع لنفسك؛ أما نسخ ملف PDF أو مشاركته أو بيعه فغير مسموح.'),
   ('ماذا لو كانت هناك مشكلة في الملف؟', 'راسلنا وسنساعدك فوراً. معلومات التواصل في صفحة «من نحن».')],
  about_t='من نحن', abouts=['تُعِدّ Structbox مخططات أعمال خشبية لكل من يريد أن يصنع شيئاً من الخشب. هدفنا بسيط: حتى من لم يمسك منشاراً من قبل يستطيع أن يتبع المخطط ويصنع شيئاً حقيقياً في عطلة نهاية أسبوع.',
   'يتضمن كل مخطط كل ما تحتاجه، من قائمة المشتريات ومخطط القصّ إلى رسومات القطع بالمقاسات والتجميع خطوة بخطوة. وتتبع مخططات الأطفال قواعد سلامة إضافية: حواف مستديرة، وبراغٍ غائرة، وبلكسي بدل الزجاج، ولا أقفال.'],
  contact_t='تواصل معنا', mail='البريد الإلكتروني', ig='إنستغرام',
  foot='مخططات أعمال خشبية', rights='جميع الحقوق محفوظة.',
  meta_home='Structbox · مخططات أعمال خشبية', meta_desc='مخططات أعمال خشبية خطوة بخطوة يستطيع أي شخص اتباعها: بيوت ألعاب، برجولا، قن دجاج، مأوى قطط وألعاب خشبية. تنزيل فوري بصيغة PDF بالمليمتر والبوصة.'),
}

# ---------------------------------------------------------------- yardımcılar
def sayfa(L, yol, baslik, aciklama, govde, alts):
    # alts: {dil: o dildeki aynı sayfanın adresi}
    t = T[L]
    nav = [(t['cat'], t['nav'][0]), (t['home'] + '#nasil', t['nav'][1]), (t['faq'], t['nav'][2]), (t['about'], t['nav'][3])]
    navh = ''.join(f'<a href="{h}">{e(x)}</a>' for h, x in nav)
    return f'''<!DOCTYPE html>
<html lang="{t['lang']}" dir="{'rtl' if L == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)}</title>
<meta name="claude:search" content="Structbox vitrin sitesi: ahşap yapım planlarının kataloğu. Oyun evleri, bahçe yapıları, hayvan evleri ve ahşap oyunlar için ürün sayfaları, Shopier ve Etsy satın alma düğmeleri. Krem zeminli, lacivert ve ahşap turuncusu renklerde mağaza sitesi.">
<meta name="description" content="{e(aciklama)}">
<link rel="icon" href="/img/favicon-32.png" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
{''.join(f'<link rel="alternate" hreflang="{x}" href="{S["alan_adi"]}{alts[x]}">' for x in DILLER)}<link rel="alternate" hreflang="x-default" href="{S['alan_adi']}{alts['tr']}">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<link rel="stylesheet" href="/stil.css">
</head>
<body>
<header class="ust"><div class="kap">
<a class="logo" href="{t['home']}"><img src="/img/logo.svg" alt="Structbox" width="176" height="50"></a>
<nav class="menu" id="menu">{navh}</nav>
<div class="diller">{''.join(f'<a class="dil" href="{alts[x]}" hreflang="{x}" lang="{x}">{ETIKET[x]}</a>' for x in DILLER if x != L)}</div>
<button class="ac" aria-label="Menu" onclick="document.getElementById('menu').classList.toggle('acik')">☰</button>
</div></header>
<main>
{govde}
</main>
<footer class="alt"><div class="kap">
<div><img src="/img/logo-koyu.svg" alt="Structbox" width="150" height="43"><p>{e(t['foot'])}</p></div>
<div class="altlink">{navh}</div>
<div class="altlink"><a href="{S['magaza']['shopier']}" rel="noopener">Shopier</a><a href="{S['magaza']['etsy']}" rel="noopener">Etsy</a><a href="{S['iletisim']['instagram']}" rel="noopener">Instagram</a></div>
</div><div class="kap telif">© 2026 Structbox. {e(t['rights'])}</div></footer>
</body>
</html>
'''

def kart(k, L):
    t, u = T[L], P(k, L)
    return f'''<a class="kart" href="{t['prod'](k)}" data-kat="{KAT[k]['id']}">
<div class="kres"><img src="/img/urun/{k}.webp" alt="{e(u['title'])}" loading="lazy" width="900" height="900"></div>
<div class="kbil"><span class="ketiket">{e(KAT[k][L])}</span><h3>{e(u['title'])}</h3>
<p class="kmeta">{e(u['skill'] or '')}{' · ' + e(u['hours']) if u['hours'] else ''}</p></div></a>'''

def satin(k, L, buyuk=True):
    t = T[L]
    if L == 'tr':
        return f'<a class="btn ana" href="{link(k,"shopier")}" rel="noopener">{t["buy1"]}</a><a class="btn ikinci" href="{link(k,"etsy")}" rel="noopener">{t["buy2"]}</a>'
    return f'<a class="btn ana" href="{link(k,"etsy")}" rel="noopener">{t["buy1"]}</a>'

def goreli(yol, icerik):
    # kök-göreli bağlantıları sayfanın yerine göre göreli yapar; dizin bağlantıları index.html'e gider
    derin = yol.count('/') - 1
    on = '../' * derin
    def cev(m):
        hedef = m.group(2); frag = ''
        if '#' in hedef: hedef, frag = hedef.split('#', 1); frag = '#' + frag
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
def ana(L):
    t = T[L]
    shop = S['magaza']['shopier'] if L == 'tr' else S['magaza']['etsy']
    stats = ''.join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in t['stats'])
    hero_img = ''.join(f'<img src="/img/urun/{k}.webp" alt="" class="h{i}" width="900" height="900">' for i, k in enumerate(['dormer', 'playhouse', 'cottage']))
    one = ''.join(kart(k, L) for k in S['one_cikan'])
    kats = ''.join(f'<a class="katk" href="{t["cat"]}#{c["id"]}"><img src="/img/urun/{c["urunler"][0]}.webp" alt="" loading="lazy" width="900" height="900"><span>{e(c[L])}</span><small>{len(c["urunler"])}</small></a>' for c in S['kategoriler'])
    ins = ''.join(f'<div class="ici"><span class="no">{i+1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(t['in_items']))
    how = ''.join(f'<div class="adim"><span class="no">{i+1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(t['how']))
    g = f'''<section class="hero"><div class="kap hero-ic">
<div class="hero-yazi"><h1>{e(t['hero_t'])}</h1><p>{e(t['hero_s'])}</p>
<div class="btns"><a class="btn ana" href="{t['cat']}">{e(t['hero_b1'])}</a><a class="btn ikinci" href="{shop}" rel="noopener">{e(t['hero_b2'])}</a></div></div>
<div class="hero-gorsel">{hero_img}</div></div>
<div class="kap istat">{stats}</div></section>
<section class="kap blok"><div class="bas"><h2>{e(t['feat_t'])}</h2><a href="{t['cat']}">{e(t['feat_all'])} {t['ok']}</a></div><div class="izgara">{one}</div></section>
<section class="kap blok"><h2>{e(t['kat_t'])}</h2><div class="katlar">{kats}</div></section>
<section class="bant"><div class="kap blok"><h2>{e(t['in_t'])}</h2><div class="dortlu">{ins}</div></div></section>
<section class="kap blok" id="nasil"><h2>{e(t['how_t'])}</h2><div class="uclu">{how}</div></section>'''
    yaz(t['home'], sayfa(L, t['home'], t['meta_home'], t['meta_desc'], g, {x: T[x]['home'] for x in DILLER}))

def katalog(L):
    t = T[L]
    filt = f'<button class="aktif" data-f="*">{e(t["all"])}</button>' + ''.join(f'<button data-f="{c["id"]}">{e(c[L])}</button>' for c in S['kategoriler'])
    kartlar = ''.join(kart(k, L) for k in SATILAN)
    g = f'''<section class="kap blok"><h1>{e(t['cat_t'])}</h1><p class="alt-baslik">{e(t['cat_s'])}</p>
<div class="filtre" id="filtre">{filt}</div><div class="izgara" id="izgara">{kartlar}</div></section>
<script>
(function(){{var f=document.getElementById('filtre'),k=document.querySelectorAll('#izgara .kart');
function sec(id){{f.querySelectorAll('button').forEach(function(b){{b.classList.toggle('aktif',b.dataset.f===id)}});k.forEach(function(c){{c.style.display=(id==='*'||c.dataset.kat===id)?'':'none'}})}}
f.addEventListener('click',function(ev){{if(ev.target.dataset.f){{sec(ev.target.dataset.f);history.replaceState(null,'',ev.target.dataset.f==='*'?location.pathname:'#'+ev.target.dataset.f)}}}});
if(location.hash)sec(location.hash.slice(1));}})();
</script>'''
    yaz(t['cat'], sayfa(L, t['cat'], f"{t['cat_t']} · Structbox", t['meta_desc'], g, {x: T[x]['cat'] for x in DILLER}))

def urun(k, L):
    t = T[L]; u = P(k, L); um = U[k]['enM']
    specs = ''.join(f'<tr><th>{e(a)}</th><td>{e(b)}</td></tr>' for a, b in u['specs'])
    if L == 'en':  # metric values next to the inch ones
        specs = ''.join(f'<tr><th>{e(a)}</th><td>{e(b)}' + (f'<small>{e(bm)}</small>' if bm != b and bm not in b else '') + '</td></tr>' for (a, b), (_, bm) in zip(u['specs'], um['specs']))
    feats = ''.join(f'<li>{e(x)}</li>' for x in (u['features'] or []))
    pdf = ''.join(f'<li>{e(x)}</li>' for x in t['pdf_items'])
    dimimg = f'/img/olcu/{k}-olcu-{"tr" if L=="tr" else "en"}.webp'   # Arapça: inç + mm yazan İngilizce görsel
    has_dim = os.path.exists(os.path.join(KOK, dimimg.lstrip('/')))
    thumbs = f'<button class="aktif" data-src="/img/urun/{k}.webp"><img src="/img/urun/{k}.webp" alt="" width="90" height="90"></button>' + (f'<button data-src="{dimimg}"><img src="{dimimg}" alt="" width="120" height="90"></button>' if has_dim else '')
    fact = lambda a, b: f'<div><span>{e(a)}</span><b>{e(str(b))}</b></div>' if b else ''
    rel = [x for x in KAT[k]['urunler'] if x != k][:3]
    if len(rel) < 3: rel += [x for x in S['one_cikan'] if x != k and x not in rel][:3 - len(rel)]
    g = f'''<section class="kap blok urun">
<nav class="iz"><a href="{t['home']}">Structbox</a> / <a href="{t['cat']}#{KAT[k]['id']}">{e(KAT[k][L])}</a></nav>
<div class="urun-ic">
<div class="galeri"><div class="buyuk"><img id="gbuyuk" src="/img/urun/{k}.webp" alt="{e(u['title'])} · {e(t['img_alt'])}" width="900" height="900"></div>
<div class="kucuk" id="gkucuk">{thumbs}</div></div>
<div class="bilgi"><span class="ketiket">{e(KAT[k][L])}</span><h1>{e(u['title'])}</h1><p class="ozet">{e(u['summary'] or '')}</p>
<div class="olgu">{fact(t['skill'], u['skill'])}{fact(t['time'], u['hours'])}{fact(t['parts'], u['parts'])}{fact(t['steps'], u['steps'])}</div>
<div class="btns">{satin(k, L)}</div><p class="not">{e(t['buy_note'])}</p>
<h2>{e(t['specs_t'])}</h2><table class="olcu">{specs}</table>
{f"<h2>{e(t['feats_t'])}</h2><ul class='tik'>{feats}</ul>" if feats else ''}
<h2>{e(t['pdf_t'])}</h2><ul class="tik">{pdf}</ul></div></div></section>
<section class="kap blok"><h2>{e(t['related'])}</h2><div class="izgara">{''.join(kart(x, L) for x in rel)}</div></section>
<script>
(function(){{var b=document.getElementById('gbuyuk'),k=document.getElementById('gkucuk');k.addEventListener('click',function(ev){{var x=ev.target.closest('button');if(!x)return;b.src=x.dataset.src;k.querySelectorAll('button').forEach(function(y){{y.classList.toggle('aktif',y===x)}})}})}})();
</script>'''
    yaz(t['prod'](k), sayfa(L, t['prod'](k), f"{u['title']} · Structbox", (u['summary'] or '')[:155], g, {x: T[x]['prod'](k) for x in DILLER}))

def sss(L):
    t = T[L]
    q = ''.join(f'<details><summary>{e(a)}</summary><p>{e(b)}</p></details>' for a, b in t['faqs'])
    g = f'<section class="kap blok dar"><h1>{e(t["faq_t"])}</h1><div class="sss">{q}</div></section>'
    yaz(t['faq'], sayfa(L, t['faq'], f"{t['faq_t']} · Structbox", t['meta_desc'], g, {x: T[x]['faq'] for x in DILLER}))

def hakkinda(L):
    t = T[L]; i = S['iletisim']
    p = ''.join(f'<p>{e(x)}</p>' for x in t['abouts'])
    g = f'''<section class="kap blok dar"><h1>{e(t['about_t'])}</h1>{p}
<h2>{e(t['contact_t'])}</h2><div class="iletisim">
{f'<a href="mailto:{i["eposta"]}"><span>{e(t["mail"])}</span><b>{e(i["eposta"])}</b></a>' if i.get('eposta') else ''}
<a href="{i['instagram']}" rel="noopener"><span>{e(t['ig'])}</span><b>{e(i['instagram_ad'])}</b></a>
<a href="{S['magaza']['shopier']}" rel="noopener"><span>Shopier</span><b>{e(S['magaza']['shopier'].replace('https://www.',''))}</b></a>
<a href="{S['magaza']['etsy']}" rel="noopener"><span>Etsy</span><b>{e(S['magaza']['etsy'].replace('https://www.',''))}</b></a></div></section>'''
    yaz(t['about'], sayfa(L, t['about'], f"{t['about_t']} · Structbox", t['meta_desc'], g, {x: T[x]['about'] for x in DILLER}))

# ---------------------------------------------------------------- çalıştır
if os.path.exists(DIST): shutil.rmtree(DIST)
os.makedirs(DIST)
shutil.copytree(os.path.join(KOK, 'img'), os.path.join(DIST, 'img'))
for f in os.listdir(os.path.join(DIST, 'img', 'urun')):
    if f[:-5] not in SATILAN: os.remove(os.path.join(DIST, 'img', 'urun', f))   # satılmayan ürün görselleri siteye konmaz
shutil.copytree(os.path.join(KOK, 'fonts'), os.path.join(DIST, 'fonts'))
shutil.copy(os.path.join(KOK, 'stil.css'), os.path.join(DIST, 'stil.css'))
for L in DILLER:
    ana(L); katalog(L); sss(L); hakkinda(L)
    for k in SATILAN: urun(k, L)
# site haritası
adresler = [T[L][p] for L in DILLER for p in ('home', 'cat', 'faq', 'about')] + [T[L]['prod'](k) for L in DILLER for k in SATILAN]
open(os.path.join(DIST, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{S["alan_adi"]}{a}</loc></url>' for a in adresler) + '</urlset>\n')
open(os.path.join(DIST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {S["alan_adi"]}/sitemap.xml\n')
open(os.path.join(DIST, '.nojekyll'), 'w').write('')
if S.get('alan_adi_bagli'): open(os.path.join(DIST, 'CNAME'), 'w').write(S['alan_adi'].replace('https://', '') + '\n')
print(sum(len(f) for _, _, f in os.walk(DIST)), 'dosya ->', DIST)
