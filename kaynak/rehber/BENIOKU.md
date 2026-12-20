# Ahşap Ev Yapımı Rehberi (sitedeki dijital sürüm)

Kaynak: Claude Docs belgesi "Ahşap Ev Yapımı Rehberi" (https://claude.ai/artifact/1ErtCJrDAgRk5XRLDHLXBS).

- `tr.html` belgenin HTML dışa aktarımıdır (temizlenmiş). Belge değişince yeniden dışa aktarılır.
- `en/` ve `ar/` İngilizce ve Arapça çevirilerdir (01–06 bölüm dosyaları). Türkçe metin değişince ilgili bölüm de güncellenir.
- `cizim/*.jsx` belgedeki 6 çizimin kodudur. `cizim/ceviri.json` çizim yazılarının İngilizce ve Arapça karşılıklarıdır.
- Çizimleri SVG'ye çevirmek: `npm i esbuild` olan bir klasörle `node cizim/ciz.mjs <klasör>` → `cizim/out/`.
- Sonra `cd kaynak && python3 build.py`. Sayfalar: `/rehber.html`, `/en/guide.html`, `/ar/guide.html`.
