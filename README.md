# Structbox vitrin sitesi

Structbox ahşap yapım planlarının herkese açık vitrin sitesi: **https://structbox.com.tr**

Türkçe sayfalar kökte, İngilizce sayfalar `/en/` altında. Fiyat ve satın alma Shopier (TR) ve Etsy (EN) üzerinden.

## Klasörler

```
structbox-vitrin/
├── kaynak/             Sitenin kaynağı (düzenlenen yer)
│   ├── build.py        Bütün sayfaları üretir → ../docs
│   ├── site.json       Mağaza linkleri, iletişim, kategoriler, öne çıkan ürünler, ürün ilan linkleri
│   ├── urunler.json    Ürün bilgileri (PDF motorundan üretilir)
│   ├── stil.css        Görünüm
│   ├── img/            Logo, ürün görselleri (urun/), ölçü görselleri (olcu/)
│   └── fonts/          Poppins yazı tipi
└── docs/               Üretilmiş site (GitHub Pages bunu yayınlar; elle düzenlenmez)
```

## Güncelleme

1. Mağaza linki, iletişim, kategori ya da ürün ilan linki: `kaynak/site.json`
2. Metinler: `kaynak/build.py` içindeki `T` sözlüğü (tr ve en)
3. Siteyi yeniden üret: `cd kaynak && python3 build.py`
4. Değişiklikleri GitHub'a gönder; site birkaç dakika içinde güncellenir.

## Yeni ürün eklemek

PDF motoru deposunda (`structbox-plan-motoru`):

```
node araclar/gelistirme/vitrin-veri.mjs <klasör>          # ürün görselleri (SVG) + urunler.json
node araclar/gelistirme/olcu-gorsel.mjs <proje> <klasör>  # ölçü görselleri
```

Görselleri 900 px WebP olarak `kaynak/img/urun/`, ölçü görsellerini 1350 px WebP olarak `kaynak/img/olcu/` içine koy, `urunler.json`'u değiştir, ürünü `site.json`'daki kategorisine ekle ve `build.py`'yi çalıştır.
