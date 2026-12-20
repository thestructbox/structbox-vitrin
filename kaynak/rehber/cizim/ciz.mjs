// Rehber çizimlerini (Claude Docs çizim kodu, JSX) statik SVG'ye çevirir.
// Kullanım: node ciz.mjs <esbuild-klasoru>   → out/<ad>-<dil>.svg
// Yazılar data-claude-text-id ile ceviri.json'dan değiştirilir (tr = koddaki metin).
import fs from 'fs'; import path from 'path';
const KOK = path.dirname(new URL(import.meta.url).pathname);
const esb = (await import(path.join(process.argv[2] || '/tmp/rnd', 'node_modules/esbuild/lib/main.js'))).default;
const CEV = JSON.parse(fs.readFileSync(path.join(KOK, 'ceviri.json'), 'utf8'));
const KEBAB = { strokeWidth: 1, fontSize: 1, fontWeight: 1, textAnchor: 1, strokeDasharray: 1, fillOpacity: 1, strokeLinecap: 1, markerEnd: 1 };
const kac = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
let SOZ = {}, SAG = 0, AD = '';  // SAG: Arapçada başlık ve açıklama satırlarının hizalandığı sağ kenar
const h = (tag, props, ...ch) => {
  props = props || {}; const id = props['data-claude-text-id'];
  if (SAG && tag === 'text' && id && /^(title|subtitle|l\d+)$/.test(id)) {
    const sol = /^l\d+$/.test(id) ? (CEV._legend_kayma || {})[AD] || 0 : 0;
    props = { ...props, x: SAG - sol, direction: 'rtl', textAnchor: 'start' };
  }
  let at = '';
  for (const [k, v] of Object.entries(props)) {
    if (k === 'key' || v === undefined || v === null || v === false) continue;
    const ad = KEBAB[k] ? k.replace(/[A-Z]/g, m => '-' + m.toLowerCase()) : k;
    at += ` ${ad}="${kac(v)}"`;
  }
  let ic = ch.flat(Infinity).filter(x => x !== null && x !== undefined && x !== false).map(x => typeof x === 'string' && !x.startsWith('<') ? kac(x) : String(x)).join('');
  if (id && SOZ[id] !== undefined) ic = kac(SOZ[id]);
  return `<${tag}${at}>${ic}</${tag}>`;
};
globalThis.h = h;
fs.mkdirSync(path.join(KOK, 'out'), { recursive: true });
for (const f of fs.readdirSync(KOK).filter(f => f.endsWith('.jsx'))) {
  const ad = f.replace('.jsx', '');
  const js = esb.transformSync(fs.readFileSync(path.join(KOK, f), 'utf8'), { loader: 'jsx', jsxFactory: 'h', format: 'esm' }).code;
  const tmp = path.join('/tmp', `ciz-${ad}.mjs`); fs.writeFileSync(tmp, js);
  const fn = (await import(tmp + '?' + Date.now())).default;
  for (const dil of ['tr', 'en', 'ar']) {
    SOZ = dil === 'tr' ? {} : ((CEV[ad] || {})[dil] || {}); SAG = dil === 'ar' ? 736 : 0; AD = ad;
    let svg = fn().replace('<svg ', `<svg xmlns="http://www.w3.org/2000/svg" class="cizim" direction="ltr" `);
    if (dil !== 'tr' && CEV[ad] && CEV[ad][dil + '_aria']) svg = svg.replace(/aria-label="[^"]*"/, `aria-label="${kac(CEV[ad][dil + '_aria'])}"`);
    fs.writeFileSync(path.join(KOK, 'out', `${ad}-${dil}.svg`), svg);
  }
}
console.log('çizimler hazır');
