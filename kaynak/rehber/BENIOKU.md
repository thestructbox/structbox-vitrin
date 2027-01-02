# Ahşap ev yapımı rehberi (İngilizce)

- `en/` rehberin metnidir (01–06 bölüm dosyaları).
- `cizim/*.jsx` rehberdeki 6 çizimin kodudur; `cizim/ceviri.json` çizim yazılarının İngilizce karşılıklarıdır.
- Çizimleri SVG'ye çevirmek: `npm i esbuild` olan bir klasörle `node cizim/ciz.mjs <klasör>` → `cizim/out/`.
- PDF: `python3 rehber/pdf.py`, ardından `python3 build.py`. İndirme sayfası: `/guide`.
- Türkçe rehber 2 Ocak 2027'de siteden kaldırıldı; gerekirse git geçmişindedir.
