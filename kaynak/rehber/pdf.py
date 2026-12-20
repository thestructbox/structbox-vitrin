# Ahşap Ev Yapımı Rehberi'nin indirilebilir PDF'lerini üretir (TR, EN, AR).
# Kullanım: python3 pdf.py   → pdf/ klasörüne 3 PDF
# Gerekenler: playwright (chromium) ve önce cizim/ciz.mjs ile üretilmiş cizim/out/*.svg
# PDF yalnızca teknik içerik taşır: site menüsü, alt bilgi ve tarayıcı üst bilgisi yoktur.
# Türkçe PDF, Claude Docs belgesinin kendi dışa aktarımıdır (pdf/ klasörüne elle konur); bu betik EN ve AR'yi aynı düzende üretir.
import os, re, asyncio, html
KOK = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(os.path.dirname(KOK), 'fonts')
CIKTI = os.path.join(KOK, 'pdf')
DOSYA = {'tr': 'Structbox-Ahsap-Ev-Yapimi-Rehberi-TR.pdf', 'en': 'Structbox-Timber-House-Building-Guide-EN.pdf', 'ar': 'Structbox-Timber-House-Guide-AR.pdf'}
BASLIK = {
 'tr': ('Ahşap Ev Yapımı Rehberi', 'Structbox · Tek ve iki katlı ahşap karkas ev', '', ''),
 'en': ('Timber House Building Guide', 'Structbox · One- and two-storey timber-frame house', '', ''),
 'ar': ('دليل بناء البيوت الخشبية', 'Structbox · بيت بهيكل خشبي من طابق واحد أو طابقين', '', ''),
}

def metin(L):
    if L == 'tr':
        h = open(os.path.join(KOK, 'tr.html'), encoding='utf-8').read()
        h = re.sub(r'<li data-checked="(?:true|false)"><p><input type="checkbox" disabled> (.*?)</p>\s*</li>', r'<li class="k">\1</li>', h, flags=re.S)
        h = h.replace('<ul><li class="k">', '<ul class="kontrol"><li class="k">').replace('<li class="k">', '<li>')
    else:
        d = os.path.join(KOK, L)
        h = '\n'.join(open(os.path.join(d, f), encoding='utf-8').read() for f in sorted(os.listdir(d)) if f.endswith('.html'))
    h = re.sub(r'<h1>.*?</h1>\s*<p class="ust">.*?</p>', '', h, count=1, flags=re.S)
    # kaynak listesindeki bağlantılar düz metin olur (PDF teknik belge; tıklanır bağlantı gerekmez)
    toc = []
    def hid(m):
        toc.append(re.sub(r'<[^>]+>', '', m.group(1))); return f'<h2 id="b{len(toc)}">{m.group(1)}</h2>'
    h = re.sub(r'<h2>(.*?)</h2>', hid, h)
    def ciz(m):
        svg = open(os.path.join(KOK, 'cizim', 'out', f'{m.group(1)}-{L}.svg'), encoding='utf-8').read()
        return f'<figure class="cizim">{svg}{m.group(2)}</figure>'
    h = re.sub(r'<figure data-cizim="([^"]+)">(<figcaption>.*?</figcaption>)</figure>', ciz, h, flags=re.S)
    return h, toc

def belge(L):
    h, toc = metin(L); b, alt, ic, sur = BASLIK[L]
    rtl = L == 'ar'
    tocs = ''.join(f'<li><a href="#b{i+1}">{html.escape(x)}</a></li>' for i, x in enumerate(toc))
    return f'''<!DOCTYPE html><html lang="{L}" dir="{'rtl' if rtl else 'ltr'}"><head><meta charset="utf-8"><style>
@font-face{{font-family:Poppins;font-weight:400;src:url(file://{FONT}/poppins-regular.woff2)}}
@font-face{{font-family:Poppins;font-weight:500;src:url(file://{FONT}/poppins-medium.woff2)}}
@font-face{{font-family:Poppins;font-weight:700;src:url(file://{FONT}/poppins-bold.woff2)}}
@font-face{{font-family:Tajawal;font-weight:400;src:url(file://{FONT}/tajawal-400.woff2);unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF}}
@font-face{{font-family:Tajawal;font-weight:500;src:url(file://{FONT}/tajawal-500.woff2);unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF}}
@font-face{{font-family:Tajawal;font-weight:700;src:url(file://{FONT}/tajawal-700.woff2);unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF}}
@page{{size:A4;margin:16mm 16mm 18mm}}
:root{{--cds-text-primary:#1F2937;--cds-text-secondary:#5B6472;--cds-chart-axis:#9CA3AF;--cds-chart-grid:#E5E7EB;--cds-chart-categorical-1:#C26A26;--cds-chart-reference-tint:#F3E6D6}}
body{{font-family:{'Tajawal,"Liberation Sans"' if rtl else '"Liberation Sans",Arial'},sans-serif;font-size:10pt;line-height:{1.75 if rtl else 1.5};color:#1F2937;margin:0}}
h1,h2,h3{{font-family:{'Tajawal' if rtl else '"Liberation Serif","DejaVu Serif",serif'};font-weight:{700 if rtl else 400}}}
.bas h1{{font-size:24pt;margin:0 0 1mm}}
.bas p{{color:#5B6472;margin:0 0 6mm}}
a{{color:#2F5FA8}}
.kapak{{height:250mm;display:flex;flex-direction:column;justify-content:center;break-after:page}}
.kapak .ust{{color:#B95F22;font-weight:700;letter-spacing:.08em;font-size:10pt}}
.kapak h1{{font-size:30pt;margin:8mm 0 4mm;line-height:1.15}}
.kapak p{{font-size:12pt;color:#46566B;max-width:150mm}}
.kapak .sur{{margin-top:10mm;font-size:9.5pt;color:#6B7280}}
.icindekiler{{break-after:page}}
.icindekiler h2{{border:0;margin-top:0}}
.icindekiler ol{{font-size:11pt;line-height:2}}
.icindekiler a{{color:#1F2937;text-decoration:none}}
h2{{font-size:16pt;margin:8mm 0 3mm;break-after:avoid}}
h3{{font-size:12.5pt;margin:5mm 0 2mm;break-after:avoid}}
p{{margin:0 0 2.5mm}}
ul,ol{{margin:0 0 3mm;padding-inline-start:6mm}}
li{{margin:.6mm 0}}
table{{width:100%;border-collapse:collapse;margin:2mm 0 4mm;font-size:8.6pt;break-inside:auto}}
tr{{break-inside:avoid}}
thead{{display:table-header-group}}
th,td{{border:0.6pt solid #D9CFC1;padding:1.6mm 2.2mm;text-align:start;vertical-align:top}}
th{{background:#EFE5D8;font-weight:700}}
blockquote{{margin:3mm 0;padding:2.5mm 4mm;background:#FBF1E4;border-inline-start:2.5pt solid #B95F22;break-inside:avoid}}
blockquote p{{margin:0}}
figure.cizim{{margin:3mm 0 4mm;break-inside:avoid;border:0.6pt solid #E6DCCD;border-radius:3mm;padding:3mm}}
figure.cizim svg{{width:100%;height:auto;font-family:Poppins,Tajawal,sans-serif}}
figcaption{{font-size:8.4pt;color:#6B7280;margin-top:1.5mm}}
ul.kontrol{{list-style:none;padding-inline-start:0;border:0.6pt solid #D9CFC1;border-radius:2mm;padding:2mm 3mm;break-inside:avoid}}
ul.kontrol li{{position:relative;padding-inline-start:7mm}}
ul.kontrol li:before{{content:"";position:absolute;inset-inline-start:0;top:1.2mm;width:3.2mm;height:3.2mm;border:0.9pt solid #46566B;border-radius:.6mm}}
strong{{font-weight:700}}
</style></head><body>
<header class="bas"><h1>{html.escape(b)}</h1><p>{html.escape(alt)}</p></header>
{h}
</body></html>'''

async def uret():
    from playwright.async_api import async_playwright
    os.makedirs(CIKTI, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for L in ('en', 'ar'):
            gecici = os.path.join(CIKTI, f'_{L}.html')
            open(gecici, 'w', encoding='utf-8').write(belge(L))
            pg = await b.new_page()
            await pg.goto('file://' + gecici); await pg.wait_for_timeout(600)
            await pg.pdf(path=os.path.join(CIKTI, DOSYA[L]), format='A4', print_background=True, prefer_css_page_size=True,
                         display_header_footer=True, header_template='<span></span>',
                         footer_template='<div style="width:100%;font-size:7pt;color:#9CA3AF;text-align:right;padding-right:16mm;font-family:sans-serif"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
            os.remove(gecici)
            print(L, DOSYA[L])
        await b.close()

if __name__ == '__main__':
    asyncio.run(uret())
