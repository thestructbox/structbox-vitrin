# Structbox vitrin sitesi

Structbox ahşap yapım planlarının herkese açık vitrin sitesi: **https://structbox.com.tr**

Site yalnız İngilizcedir ve kökte durur; eski Türkçe, `/en/` ve `/ar/` adresleri yeni sayfalara yönlenir. Fiyat ve satın alma yalnız Etsy üzerinden.

## Klasörler

```
structbox-vitrin/
├── kaynak/             Sitenin kaynağı (düzenlenen yer)
│   ├── build.py        Bütün sayfaları üretir → ../docs
│   ├── site.json       Mağaza linkleri, iletişim, kategoriler, öne çıkan ürünler, ürün ilan linkleri
│   ├── urunler.json    Ürün bilgileri (PDF motorundan üretilir)
│   ├── stil.css        Görünüm
│   ├── site.js         Ev kurucu (aşama kaydırıcısı), katalog süzgeci, ürün galerisi, mobil menü
│   ├── 3b/             3B montaj modelleri: ortak görüntüleyici + her evin verisi
│   ├── arac/           kare_cek.py: 3B modelden aşama karelerini ve ev görsellerini alır
│   ├── img/            Logo, ürün görselleri (urun/), ölçü görselleri (olcu/), evlerin 3B kareleri (ev/)
│   └── fonts/          Poppins yazı tipi
└── docs/               Üretilmiş site (GitHub Pages bunu yayınlar; elle düzenlenmez)
```

## Güncelleme

1. Mağaza linki, iletişim, kategori ya da ürün ilan linki: `kaynak/site.json`
2. Metinler: `kaynak/build.py` içindeki `T` sözlüğü (`en`)
3. Siteyi yeniden üret: `cd kaynak && python3 build.py`
4. Değişiklikleri GitHub'a gönder; site birkaç dakika içinde güncellenir.

## Başlıklar ve ev sayfaları

- Yedi başlık `kaynak/site.json` içindeki `kategoriler` listesindedir; her başlığın kendi sayfası var (`yol_en`; `eski_yol` yalnız eski Türkçe adresin yönlendirmesidir). İlk başlık (Ahşap evler) 3B kurucuyla açılır.
- Ana sayfadaki ev kurucu, `img/ev/<ev>/` içindeki karelerden oluşur. Ev modeli değişince `arac/kare_cek.py` ile yenilenir.
- 3B model her zaman bitmiş evle açılır; ana sayfadaki aşama kaydırıcısıyla bağı yoktur. İlk bakış yönü `3b/<ev>/ev.json` içindeki `bakis`.
- Model verisi İngilizceye çevrilmemiş parça metni taşırsa `build.py` durur; karşılığı `kaynak/ceviri3b.json` içine yazılır.

## Tanıtım videosu

- Ana sayfadaki video `kaynak/site.json` içindeki `video` bölümündedir; `youtube` boş bırakılırsa bölüm kalkar. Kapak: `kaynak/img/video/tanitim.webp`.
- YouTube yalnız oynat düğmesine basılınca yüklenir.

## Yapım videoları ve gerçekçi görseller

- Ürün sayfasındaki yapım videoları `site.json` içindeki `yapim_videolari` bölümündedir (inç + metrik). Kapaklar: `img/video/<ürün>-metrik.webp` ve `<ürün>-inc.webp`.
- Gerçekçi görseli hazır olan ürünler `site.json` içindeki `gercekci` listesine yazılır. Galeri görselleri `img/galeri/<ürün>-detay|parca|adim-en.webp`, paylaşım görseli `<ürün>-paylas.jpg`.

## Ziyaretçi sayacı

- Çerezsiz sayaç: GoatCounter, hesap `structbox` (structbox.goatcounter.com). `kaynak/site.json` içindeki `sayac` hesap adıdır; boş bırakılırsa sayaç siteden kalkar.
- Olay adları: `etsy-tikla/<sayfa>`, `3b-ac/<ev>/<sayfa>`, `3b-plan-tikla/<ev>`, `video-oynat/tanitim`, `video-oynat/<ürün>-<inc|metrik>`.

## Yeni ürün eklemek

PDF motoru deposunda (`structbox-plan-motoru`):

```
node araclar/gelistirme/vitrin-veri.mjs <klasör>          # ürün görselleri (SVG) + urunler.json
node araclar/gelistirme/olcu-gorsel.mjs <proje> <klasör>  # ölçü görselleri
```

Görselleri 900 px WebP olarak `kaynak/img/urun/`, ölçü görsellerini 1350 px WebP olarak `kaynak/img/olcu/` içine koy, `urunler.json`'u değiştir, ürünü `site.json`'daki kategorisine ekle ve `build.py`'yi çalıştır.
