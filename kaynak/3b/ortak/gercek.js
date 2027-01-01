// Structbox 3B · gerçekçi görünüm. İlk açılışta yüklenir (izleyici.html içinden); ölçü ve parçalara dokunmaz, yalnız malzeme, ışık ve çevre değişir.
// Kamera dururken görüntü kendini inceltir: her karede güneş ve gökyüzünün başka bir noktasından ışık alınır, kareler ortalanır (yumuşak gölge, saçak altı koyuluğu, pürüzsüz kenar).
import * as THREE from 'three';

// doku katmanları (arac/doku_uret.py ile aynı sıra) ve döşeme boyu (mm)
const KATMAN = {duz: 0, cephe: 1, kereste: 2, beton: 3, cim: 4, toprak: 5, cakil: 6, alci: 7, sac: 8, osb: 9, kumas: 10, kabuk: 11, mobilya: 12};
const BOY = [[800, 800], [2600, 420], [2600, 420], [2600, 2600], [1900, 1900], [2400, 2400], [1500, 1500], [1600, 1600], [1400, 1400], [1900, 1900], [420, 420], [900, 500], [1900, 340]];
const IC = new Set(['alci', 'seramik', 'parke', 'ic_kapi', 'mutfak', 'vitrifiye', 'tefris', 'sap']);

// Küme için malzeme: l doku, r pürüz, m metal, b yüzey eğimi gücü, j tahtadan tahtaya ton farkı, renk (yoksa modelin rengi), f: 1 iç mekân, 2 lamba, 4 gizli (yerine gerçek bitki konur)
function malzeme(k, renk, d, ad) {
  const c = renk.toUpperCase(), M = (l, r, m, b, j, x) => ({l: KATMAN[l], r, m, b, j, renk: c, f: IC.has(k) ? 1 : 0, ...x});
  if (/^(Ağaç|Çalı|Tree|Shrub)/.test(ad)) return M('duz', 1, 0, 0, 0, {f: 4});
  if (/Aydınlatma|Bahçe lambası|Veranda tavanı|Light fitting|Garden light|Porch ceiling/.test(ad) && ['#F4E7B8', '#FBFAF4', '#F7F4E8'].includes(c)) return M('duz', .4, 0, 0, 0, {f: 2, renk: '#F6F0DE'});
  if (k === 'cephe' && d === 2) {
    if (c === '#3A3F46') return M('sac', .42, 0, .5, 0);
    if (c === '#6E4E30') return M('cephe', .62, 0, .8, .14, {renk: '#574133'});
    if (c === '#7D5E40') return M('cephe', .8, 0, .5, .05, {renk: '#4A3728'});
    return M('cephe', .60, 0, 1, .34, {renk: {'#B78354': '#987457', '#C08A58': '#A17D5F', '#C28F5F': '#A88769'}[c] || c});
  }
  if (k === 'veranda') {
    if (c === '#B98C5A') return M('cephe', .66, 0, 1, .30, {renk: '#9A7C5C'});
    if (c === '#C9A877') return M('cephe', .62, 0, .8, .22, {renk: '#AE8F6B'});
  }
  if (k === 'sacak' && c === '#9C7046') return M('cephe', .62, 0, .8, .2, {renk: '#86654A'});
  if (k === 'trapez' || (k === 'sacak' && /Sac|Trapez|Metal/.test(ad))) return M('sac', .50, 0, .7, 0, {renk: c === '#6D7278' ? '#4B4D50' : c === '#3D434B' ? '#3D3E40' : c});
  if (k === 'sacak' && d === 2) return M('sac', .5, 0, .5, 0);
  if (k === 'oluk' && d === 3) return M('beton', .88, 0, 1, 0);
  if (k === 'oluk') return c === '#A8A39A' ? M('cakil', .9, 0, 1, 0, {renk: '#B4AEA2'}) : c === '#B9B6AE' ? M('beton', .9, 0, 1, 0, {renk: '#A9A69E'}) : M('sac', .38, 0, .5, 0, {renk: '#3D434B'});
  if (k === 'peyzaj') {
    if (d === 4) return M('cim', .95, 0, 1, 0, {renk: '#77824E'});
    if (/Bahçe yolu|Garden path/.test(ad)) return M('beton', .88, 0, 1.2, .16, {renk: '#A9A398'});
    return M('sac', .45, 0, .4, 0);
  }
  if (k === 'pencere') {
    if (c === '#B9BEC3' || c === '#C9CED3') return M('duz', .28, .9, 0, 0);
    if (/giriş kapısı|Entry door/.test(ad) && (c === '#6E4E33' || c === '#4F3825')) return M('cephe', .5, 0, .6, 0);
    if (c === '#ECE7DE') return M('alci', .6, 0, .3, 0, {f: 1});
    if (c === '#E9ECEF' || c === '#3A3F46') return M('duz', .42, 0, .3, 0);
    return M('sac', .45, 0, .3, 0);
  }
  if (k === 'elektrik_son' && /Klima|Heat pump/.test(ad)) return M('duz', .45, 0, .3, 0);
  if (k === 'alci') return M('alci', .92, 0, .5, 0, {renk: '#E6E3DB'});
  if (k === 'ic_kapi') return /^#(C9A77C|BF9D72|C4A174|CDAC82)$/.test(c) ? M('mobilya', .45, 0, .5, .08, {renk: '#B58D63'}) : /^#(B9BEC3|C9CED3)$/.test(c) ? M('duz', .30, .9, 0, 0) : /^#(3A3F46|4A4F57|5A6069)$/.test(c) ? M('duz', .45, .3, 0, 0) : M('duz', .42, 0, .15, 0);
  if (k === 'mutfak') { if (c === '#4F4B47') return M('beton', .30, 0, .15, 0, {renk: '#56514C'}); if (c === '#DCDFE2') return M('sac', .38, .55, .1, 0); if (/^#(1E2125|1F2327|3B4148)$/.test(c)) return M('duz', .16, 0, 0, 0, {renk: '#17181A'}); }
  if (k === 'donati') return M('beton', .8, .25, .6, .1);
  if (k === 'tefris') return /Halı|Perde|yatak|[Kk]anepe|Berjer|minder|Rug|Curtain|Bed|Sofa|Armchair|mat/.test(ad) && c !== '#7A5A3C' && c !== '#B38B5D' && c !== '#26292D' ? M('kumas', .96, 0, 1.3, 0) : /^#(7A5A3C|B38B5D|B58A5A)$/.test(c) ? M('mobilya', .44, 0, .6, .12) : M('duz', .5, 0, .2, 0);
  if (k === 'seramik') return M('duz', .22, 0, .1, .04);
  if (k === 'vitrifiye' || k === 'mutfak') return /^#(AEB3B8|9AA0A8|8E949B|B9BDC2|D6DCDF)$/.test(c) ? M('duz', .3, .85, 0, 0) : M('duz', .25, 0, .1, 0);
  if (k === 'cati_membran' || k === 'duvar_membran') return M('kumas', .85, 0, .5, 0);
  if (k === 'tasyunu') return M('kumas', 1, 0, 1, .1);
  const l = {1: 'osb', 2: 'kereste', 3: 'beton', 4: 'cim', 5: 'toprak', 6: 'cakil', 7: 'alci', 8: 'sac'}[d];
  if (l === 'toprak' && (k === 'arazi' || k === 'dolgu')) return M('toprak', .97, 0, 1.2, 0, {renk: '#7A5C40'});
  if (l === 'kereste' && ['alin', 'kapandirma', 'cati'].includes(k)) return M('kereste', .72, 0, .9, .16, {f: 5});   // saçakta görünen uçlar: cephe takılınca boyalı
  if (l === 'kereste' && k === 'parke') return /^#(E8E2D6|F3F2EE)$/.test(c) ? M('alci', .45, 0, .1, 0, {renk: '#EFEDE7'}) : M('mobilya', .38, 0, .5, .16);
  if (l === 'kereste') return M('kereste', .72, 0, .9, .16);
  if (l === 'sac') return M('sac', .58, .55, .10, 0);
  if (k === 'tavan_osb') return M('osb', .78, 0, 1, .08, {f: 1});
  if (l) return M(l, l === 'osb' ? .78 : .9, 0, 1, l === 'osb' ? .08 : 0);
  return M('duz', .5, 0, .3, 0);
}

const GURULTU = `
float gh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float gn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(gh(i), gh(i+vec2(1,0)), f.x), mix(gh(i+vec2(0,1)), gh(i+vec2(1,1)), f.x), f.y); }
float gf(vec2 p){ float t = 0., g = .5; for (int i = 0; i < 5; i++) { t += g * gn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; g *= .5; } return t; }
`;
// Gökyüzü: gündüz açık mavi ve ince bulut, akşam alacakaranlık. Aynı işlev zemin yansımalarında da kullanılır.
const GOK = GURULTU + `
uniform vec3 uGunes; uniform float uAksam; uniform float uYansima;
vec3 gok(vec3 d){
  float h = max(d.z, 0.), s = max(dot(d, uGunes), 0.);
  vec3 g = mix(vec3(1.00, 1.28, 1.62), vec3(.10, .32, .98), pow(h, .34));
  g += vec3(1., .86, .62) * (.10 * pow(s, 6.) + .30 * pow(s, 60.) * (1. - uYansima));
  vec3 a = mix(vec3(.30, .34, .48), vec3(.045, .090, .250), pow(h, .40));
  a += vec3(1.5, .72, .30) * .75 * pow(max(dot(normalize(d.xy + 1e-5), normalize(uGunes.xy)), 0.), 3.) * exp(-h * 7.);
  vec3 r = mix(g, a, uAksam);
  if (d.z > .015) {
    vec2 q = d.xy / (d.z + .10) * 1.05; float b = gf(q + vec2(3.1, 1.7)); b = smoothstep(.56, .88, b + .14 * gf(q * 3.1)) * smoothstep(.015, .16, d.z);
    vec3 bc = mix(mix(vec3(1.05, 1.12, 1.22), vec3(2.0, 1.95, 1.85), gf(q * 1.7 + uGunes.xy * .3)), vec3(.34, .29, .36), uAksam);
    r = mix(r, bc, b * .72);
  }
  float az = atan(d.y, d.x), te = .020 + .018 * gf(vec2(az * 5., 2.)) + .010 * gn(vec2(az * 60., 5.));   // uzak tepeler
  vec3 tp = mix(vec3(.36, .50, .56) * mix(1.75, 1.05, smoothstep(.0, .034, d.z)), vec3(.085, .095, .150), uAksam), ze = mix(vec3(.30, .40, .33), vec3(.06, .066, .080), uAksam);
  r = mix(r, tp, smoothstep(te + .003, te - .003, d.z));
  return mix(r, ze, smoothstep(.002, -.02, d.z));
}`;

// dokular modelle aynı anda inmeye başlar (onYukle); gercekKur aynı indirmeyi kullanır
const telMi = () => Math.min(innerWidth, innerHeight) < 600 || /Android|iPhone|iPad/i.test(navigator.userAgent), inen = {};
const dokuAl = (ad) => inen[ad] || (inen[ad] = fetch(new URL(ad + new URL(import.meta.url).search, new URL('doku/', import.meta.url))).then((r) => { if (!r.ok) throw new Error('doku ' + ad); return r.blob(); }).catch((h) => { delete inen[ad]; throw h; }));
export function onYukle() { const t = telMi(); [t ? 'renk-kucuk.webp' : 'renk.webp', t ? 'yuzey-kucuk.webp' : 'yuzey.webp', 'yaprak.webp'].forEach((ad) => dokuAl(ad).catch(() => {})); }
export function gercekKur(ortam) {
  const {cizici, sahne, kamera, kutu} = ortam;         // ortam.gruplar(), ortam.V(): görüntüleyicinin güncel modeli
  const gl = cizici.getContext(), tel = telMi();
  const KARE = tel ? 48 : 96, GOLGE = tel ? 2048 : 4096, GOLGE2 = tel ? 1024 : 2048;
  let acik = false, aksam = 0, hazir = false, imza = '', n = 0, hizli = 1, bitkiler = null, zemin = null, orman = null, isiklar = [];
  const U = {tRenk: {value: null}, tYuzey: {value: null}, uGunes: {value: new THREE.Vector3()}, uAksam: {value: 0}, uYansima: {value: 0}, uGok: {value: 1}, uYer: {value: new THREE.Color()},
    uIc: {value: new THREE.Color()}, uLamba: {value: 0}, uBoyali: {value: 0}, uAmp: {value: Array.from({length: 16}, () => new THREE.Vector4(0, 0, 0, 0))}, uPen: {value: Array.from({length: 16}, () => new THREE.Vector4(0, 0, 0, 0))}, uPenN: {value: Array.from({length: 16}, () => new THREE.Vector4(0, 0, 0, 0))}, uIcG: {value: 0}, uGunIc: {value: new THREE.Color()}, uKapali: {value: new THREE.Vector2()}, uYon: {value: [new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 0, 1)]}, uDolgu: {value: new THREE.Color()}, uSis: {value: new THREE.Color()}};
  // ---- ışıklar
  const gunes = new THREE.DirectionalLight(0xffffff, 1), goklu = new THREE.DirectionalLight(0xffffff, 1);
  for (const [L, b] of [[gunes, GOLGE], [goklu, GOLGE2]]) { L.castShadow = true; L.shadow.mapSize.set(b, b); L.shadow.camera.up.set(0, 1, 0); }
  const merkez = new THREE.Vector3(), YC = 15500;
  function isikYon(L, v) { L.target.position.copy(merkez); L.position.copy(merkez).addScaledVector(v, 40000); L.target.updateMatrixWorld(); L.updateMatrixWorld(); }
  function golgeAyar() {
    kutu.getCenter(merkez); merkez.z = 1500;
    for (const L of [gunes, goklu]) { const c = L.shadow.camera; c.left = c.bottom = -YC; c.right = c.top = YC; c.near = 15000; c.far = 65000; c.updateProjectionMatrix(); L.shadow.bias = -.00012; L.shadow.normalBias = L === gunes ? 9 : 16; }
  }
  // gök parıltısı (JS karşılığı; bulutsuz): göklü ışığın rengi
  function gokRenk(d, c) {
    const h = Math.max(d.z, 0), t = Math.pow(h, aksam ? .40 : .44), a = aksam ? [[.30, .34, .48], [.045, .090, .250]] : [[1.05, 1.28, 1.55], [.28, .50, 1.02]];
    return c.setRGB(...[0, 1, 2].map((i) => a[0][i] + (a[1][i] - a[0][i]) * t), THREE.LinearSRGBColorSpace);
  }
  // ---- gök kubbesi ve yansıma haritası
  const gokMal = new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: {uGunes: U.uGunes, uAksam: U.uAksam, uYansima: U.uYansima},
    vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    fragmentShader: GOK + 'varying vec3 vD; void main(){ gl_FragColor = vec4(gok(normalize(vD)), 1.); }'});
  const kubbe = new THREE.Mesh(new THREE.SphereGeometry(1000, 48, 32), gokMal); kubbe.frustumCulled = false; kubbe.renderOrder = -1000;
  const kubbeSahne = new THREE.Scene(); let pmrem = null, cevre = null;
  function cevreYenile() {
    if (!pmrem) pmrem = new THREE.PMREMGenerator(cizici);
    const ana = kubbe.parent; U.uYansima.value = 1; kubbeSahne.add(kubbe);
    const y = pmrem.fromScene(kubbeSahne, 0, 1, 5000); U.uYansima.value = 0; kubbeSahne.remove(kubbe); if (ana) ana.add(kubbe);
    if (cevre) cevre.dispose(); cevre = y; sahne.environment = y.texture;
  }
  // ---- malzeme gölgelendiricisi
  const KOSE = `attribute vec4 aM; attribute vec4 aN; attribute vec4 aR; flat varying vec4 vM; flat varying vec4 vN_; flat varying vec3 vR; varying vec3 vWp; varying vec3 vWn;\n`;
  const PARCA = GURULTU + `
precision highp sampler2DArray;
uniform sampler2DArray tRenk; uniform sampler2DArray tYuzey; uniform float uGok; uniform vec3 uYer; uniform vec3 uIc; uniform float uLamba; uniform vec3 uSis; uniform float uAksam; uniform float uBoyali; uniform vec3 uDolgu; uniform vec3 uGunIc; uniform vec2 uKapali; uniform vec4 uAmp[16]; uniform vec4 uPen[16]; uniform vec4 uPenN[16]; uniform float uIcG;
flat varying vec4 vM; flat varying vec4 vN_; flat varying vec3 vR; varying vec3 vWp; varying vec3 vWn;
const vec2 BOY[13] = vec2[13](${BOY.map((b) => `vec2(${b[0]}.,${b[1]}.)`).join(',')});
vec3 gRenk, gNw; float gPuruz, gMetal;
const vec3 SICAK = vec3(1., .60, .29);
// aynı kattaki tavan lambalarından gelen ışık (uzaklık karesi ve açı); en yakın lamba ağır basar
vec3 odaIsigi(vec3 p, vec3 n){ float e = 0.; for (int i = 0; i < 16; i++) { if (uAmp[i].w <= 0.) continue; vec3 d = uAmp[i].xyz - p; if (d.z < -250. || d.z > 3300.) continue; d.z = max(d.z, 60.); float r2 = dot(d, d); e += uAmp[i].w * (.22 + .78 * max(dot(n, d) / sqrt(r2), 0.)) * exp(-r2 / 1.6e7) / max(r2, 1.6e5); } return vec3(1., .71, .43) * e * uIcG; }
// aydınlık pencereden dışarı taşan ışık: küçük düz yayıcı yaklaşımı
vec3 pencereIsigi(vec3 p, vec3 n){ float e = 0.; for (int i = 0; i < 16; i++) { float A = uPen[i].w; if (A <= 0.) continue; vec3 d = p - uPen[i].xyz; float r2 = dot(d, d), r = sqrt(r2); e += A * max(dot(uPenN[i].xyz, d) / r, 0.) * max(dot(n, -d) / r, 0.) / (r2 + A * .32); } return SICAK * e * uIcG; }
// gün ışığı: pencere, odaya bakan düz bir yayıcıdır; aynı kattaki pencereler sayılır
float gunIsigi(vec3 p, vec3 n){ float e = 0.; for (int i = 0; i < 16; i++) { float A = uPen[i].w; if (A <= 0. || (uPen[i].z > 3200.) != (p.z > 3200.)) continue; vec3 d = p - (uPen[i].xyz - uPenN[i].xyz * 260.); float r2 = dot(d, d), r = sqrt(r2); e += A * (max(dot(-uPenN[i].xyz, d) / r, 0.) * max(dot(n, -d) / r, 0.) + .035) * exp(-r / 5200.) / (r2 + A * .32); } return e; }
vec3 eksen(int i){ return i == 0 ? vec3(1, 0, 0) : i == 1 ? vec3(0, 1, 0) : vec3(0, 0, 1); }
void gercekMal(){
  int l = int(vM.x + .5), e = int(vM.y + .5); vec3 n = normalize(vWn), an = abs(n);
  int D = an.z >= max(an.x, an.y) ? 2 : (an.x > an.y ? 0 : 1), a = e; bool uc = e == D;
  if (uc) a = D == 2 ? 0 : (D == 0 ? 1 : 0);
  int b = 3 - a - D; vec3 A = eksen(a), B = eksen(b);
  bool agac = l == 1 || l == 2 || l >= 11; float t = vM.z / 255.;
  vec2 uv = vec2(dot(vWp, A), dot(vWp, B)) / BOY[l]; if (agac) { uv += vec2(t * 7.31, t * 3.17); if (uc) uv.x *= 5.; }
  vec3 c = texture(tRenk, vec3(uv, float(l))).rgb * 2.; vec3 s = texture(tYuzey, vec3(uv, float(l))).rgb; float guc = vN_.y / 100.;
  gRenk = pow(vR, vec3(2.2)) * c;
  gRenk *= 1. + vN_.w / 255. * (fract(t * 13.7) - .5) * 1.3;
  if (agac) gRenk *= mix(vec3(1.), vec3(1.05, 1., .93), fract(t * 5.3) * vN_.w / 90.);
  if (l == 4) { float m = gf(vWp.xy * .00045), m2 = gn(vWp.xy * .0021); gRenk *= mix(vec3(.84, .90, .78), vec3(1.22, 1.13, 1.0), m) * (.92 + .16 * m2); vec3 uzk = vec3(.20, .235, .088); gRenk = mix(gRenk, uzk * (.75 + .5 * gf(vWp.xy * .00009)), smoothstep(40000., 130000., distance(vWp, cameraPosition))); }
  if (abs(vN_.z - 5.) < .5) gRenk *= mix(vec3(1.), vec3(.36, .29, .23), uBoyali);
  if (l == 3 || l == 5) gRenk *= .84 + .32 * gf(vWp.xy * .0007 + vWp.z * .0011);
  if (l == 1 || l == 3) gRenk *= mix(.80, 1., smoothstep(0., 420., vWp.z + 120. * gn(vWp.xy * .004)));          // yere yakın yerde hafif kir
  gPuruz = clamp(vM.w / 255. + (s.z - .6) * (l == 8 ? .35 : .5) * step(.5, float(l)), .05, 1.); gMetal = vN_.x / 255.;
  vec2 eg = (s.xy - .502) * 2. * guc; gNw = normalize(n + A * eg.x + B * eg.y);
}
`;
  const GOLGE_KOSE = THREE.ShaderChunk.shadowmap_vertex.replace('vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 )', 'vec4( shadowWorldNormal * ( dot( shadowWorldNormal, uYon[ i ] ) < 0. ? -1. : 1. ) * directionalLightShadows[ i ].shadowNormalBias, 0 )');
  if (!GOLGE_KOSE.includes('uYon')) console.warn('gölge yaması uygulanamadı');
  function giydir(mat, cam) {
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = 'uniform vec3 uYon[2];\n' + KOSE + sh.vertexShader.replace('#include <shadowmap_vertex>', GOLGE_KOSE).replace('#include <begin_vertex>', `#include <begin_vertex>
 vM = aM; vN_ = aN; vR = aR.rgb; vWp = (modelMatrix * vec4(position, 1.)).xyz; vWn = normalize(mat3(modelMatrix) * normal);`)
        .replace('#include <project_vertex>', '#include <project_vertex>\n if (abs(aN.z - 4.) < .5) gl_Position = vec4(2., 2., 2., 1.);');
      let f = sh.fragmentShader.replace('#include <color_fragment>', 'gercekMal(); diffuseColor.rgb = gRenk;')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gPuruz;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gMetal;')
        .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(gNw, 0.)).xyz) * faceDirection;')
        // gökten gelen dağınık ışık: bir kısmı gölgeli "göklü ışık"tan, kalanı yansıma haritasından; yerden seken ışık ayrıca
        .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
 vec3 yuzN = inverseTransformDirection(normal, viewMatrix); iblIrradiance *= uGok; iblIrradiance += (1. - uGok) * uYer * (.5 - .5 * yuzN.z) + uDolgu;
 if (vN_.z > .5 && vN_.z < 1.5) { float kp = vWp.z > 3200. ? uKapali.y : uKapali.x; iblIrradiance = mix(iblIrradiance, iblIrradiance * .12, kp) + uIc * (.8 + .2 * yuzN.z) * mix(.5, 1., kp); radiance = mix(radiance, vec3(dot(radiance, vec3(.2126, .7152, .0722))) * vec3(1.06, 1., .92), .75) * mix(.55, .30, kp);
  iblIrradiance += uGunIc * gunIsigi(vWp, yuzN) * kp; if (uIcG > 0.) iblIrradiance += odaIsigi(vWp, yuzN) * 3.0e6; }
 else if (uIcG > 0.) iblIrradiance += pencereIsigi(vWp, yuzN) * 9.;`)
        .replace('#include <emissivemap_fragment>', 'if (vN_.z > 1.5 && vN_.z < 3.5) totalEmissiveRadiance += vec3(1., .78, .52) * uLamba;');
      f = f.replace('#include <opaque_fragment>', cam ? `
 float kF = pow(1. - clamp(abs(dot(normal, normalize(vViewPosition))), 0., 1.), 5.); vec3 yans = totalSpecular * mix(.80, .18, uAksam); bool buz = vN_.z > 6.5;
 float al = buz ? .86 : clamp(.045 + .55 * kF + dot(yans, vec3(.3)) * .35, 0., .95)   /* bir pencerede dört cam yüzeyi üst üste */;
 gl_FragColor = vec4((buz ? totalDiffuse * .9 + yans : (yans + vec3(.0008, .0013, .0014))) / al, al); if (buz) gl_FragColor.rgb += uIc * .16 + SICAK * uIcG * .9;` : `
 float uz = distance(vWp, cameraPosition); gl_FragColor = vec4(mix(outgoingLight, uSis, 1. - exp(-max(uz - 35000., 0.) * 1.5e-6)), 1.);`);
      sh.fragmentShader = PARCA + f;
    };
    mat.customProgramCacheKey = () => 'gercek' + (cam ? 'C' : '');
    return mat;
  }
  const mal = [1, 0].map((o) => giydir(new THREE.MeshStandardMaterial({side: THREE.DoubleSide, polygonOffset: !!o, polygonOffsetFactor: 1, polygonOffsetUnits: 1}), false));
  const camMal = giydir(new THREE.MeshStandardMaterial({side: THREE.DoubleSide, transparent: true, depthWrite: false}), true);
  const derin = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide});
  derin.onBeforeCompile = (sh) => { sh.vertexShader = 'attribute vec4 aN;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n if (abs(aN.z - 4.) < .5) gl_Position = vec4(2., 2., 2., 1.);'); };

  // ---- modelin köşelerine malzeme bilgisi yaz (bir kez)
  const rk = new THREE.Color();
  function nitelikYaz(mesh, V) {
    const ps = mesh.userData.ps, g = mesh.geometry, N = g.attributes.position.count, poz = g.attributes.position.array, k = V.etiketler[ps[0].e].k;
    const aM = new Uint8Array(N * 4), aN = new Uint8Array(N * 4), aR = new Uint8Array(N * 4);
    for (const p of ps) {
      const say = p.n / 9;
      for (let i = 0; i < p.ts.length; i++) {
        const t0 = p.off + p.ts[i], t1 = p.off + (i + 1 < p.ts.length ? p.ts[i + 1] : say), ad = V.sablon[V.bilgi[p.bi[i]][0]].tr.b, m = malzeme(k, p.r, p.d, ad);
        const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
        for (let q = t0 * 9; q < t1 * 9; q++) { const e = q % 3, v = poz[q]; if (v < mn[e]) mn[e] = v; if (v > mx[e]) mx[e] = v; }
        const b = mx.map((v, e) => v - mn[e]), ek = b.indexOf(Math.max(...b)), tohum = Math.abs(Math.imul(((mn[0] + mn[1] * 31 + mn[2] * 17) | 0) + 7919, 2654435761 | 0) >>> 13) % 256;
        rk.set(m.renk); const s = rk.getHex(), f = p.c && /buzlu|obscure/.test(ad) ? 7 : m.f;
        for (let v = t0 * 3; v < t1 * 3; v++) {
          const q = v * 4; aM[q] = m.l; aM[q + 1] = ek; aM[q + 2] = tohum; aM[q + 3] = m.r * 255; aN[q] = m.m * 255; aN[q + 1] = m.b * 100; aN[q + 2] = p.c && f !== 7 ? 0 : f; aN[q + 3] = m.j * 255;
          aR[q] = s >> 16; aR[q + 1] = s >> 8 & 255; aR[q + 2] = s & 255;
        }
      }
    }
    // cam: pürüzsüz; buzlu cam gizleme eşiğine takılmasın diye bayrağı ayrı okunur
    if (ps[0].c) for (let q = 0; q < N; q++) { aM[q * 4 + 3] = aN[q * 4 + 2] === 7 ? 110 : 6; aN[q * 4 + 1] = 0; }
    nitelik(g, aM, aN, aR);
  }
  function nitelik(g, aM, aN, aR) { g.setAttribute('aM', new THREE.BufferAttribute(aM, 4)); g.setAttribute('aN', new THREE.BufferAttribute(aN, 4)); g.setAttribute('aR', new THREE.BufferAttribute(aR, 4, true)); }
  function duzNitelik(g, m, ek) {
    const N = g.attributes.position.count, a = [0, 1, 2].map(() => new Uint8Array(N * 4)), s = rk.set(m.renk).getHex();
    for (let q = 0; q < N * 4; q += 4) { a[0].set([m.l, ek, 40, m.r * 255], q); a[1].set([0, m.b * 100, 0, 0], q); a[2].set([s >> 16, s >> 8 & 255, s & 255, 255], q); }
    nitelik(g, ...a);
  }

  // ---- bitkiler
  let tohum = 11; const rast = () => { tohum = (tohum * 16807) % 2147483647; return tohum / 2147483647; }, ara = (a, b) => a + (b - a) * rast();
  function agacKur(boy, tac, yaprakSay, kart) {       // gövde + dallar (kabuk) ve yaprak kümeleri; boy ve taç yarıçapı mm
    const P = [], I = [], uclar = [], L = {p: [], n: [], u: [], i: [], t: []};
    const boru = (a, b, r0, r1, k) => { const y = b.clone().sub(a).normalize(), x = new THREE.Vector3(y.z + .3, y.x, y.y).cross(y).normalize(), z = y.clone().cross(x), o = P.length / 3;
      for (let j = 0; j < 2; j++) for (let i = 0; i < k; i++) { const t = i / k * 6.2832, r = j ? r1 : r0, q = (j ? b : a).clone().addScaledVector(x, Math.cos(t) * r).addScaledVector(z, Math.sin(t) * r); P.push(q.x, q.y, q.z); }
      for (let i = 0; i < k; i++) { const s = (i + 1) % k; I.push(o + i, o + s, o + k + s, o + i, o + k + s, o + k + i); } };
    const merk = new THREE.Vector3(0, 0, boy - tac * .95);
    let p = new THREE.Vector3(), r = boy * .024; const govde = [p.clone()];
    for (let i = 1; i <= 6; i++) { const q = new THREE.Vector3(ara(-1, 1) * boy * .014 * i, ara(-1, 1) * boy * .014 * i, boy * .82 * i / 6), r1 = r * .80; boru(p, q, i === 1 ? r * 1.35 : r, r1, 9); p = q; r = r1; govde.push(q.clone()); }
    for (let i = 0; i < 26; i++) {
      const t = ara(.36, 1), j = Math.min(5, Math.floor(t * 6)), a = govde[j].clone().lerp(govde[j + 1], t * 6 - j), az = i * 2.399, eg = ara(.25, 1.0), u = new THREE.Vector3(Math.cos(az) * Math.cos(eg), Math.sin(az) * Math.cos(eg), Math.sin(eg)).multiplyScalar(tac * ara(.55, .95)), b = a.clone().add(u);
      const d = b.clone().sub(merk); d.z /= 1.05; if (d.length() > tac) b.copy(merk).addScaledVector(d.normalize(), tac * ara(.8, .98));
      const o = a.clone().lerp(b, .5); o.z -= tac * .05; const ra = boy * .0075; boru(a, o, ra, ra * .6, 5); boru(o, b, ra * .6, ra * .2, 4); uclar.push(o, b, a.clone().lerp(b, .75));
    }
    const X = new THREE.Vector3(), Y = new THREE.Vector3(), nn = new THREE.Vector3();
    for (let i = 0; i < yaprakSay; i++) {
      const c = new THREE.Vector3(ara(-1, 1), ara(-1, 1), ara(-.85, 1)); if (c.lengthSq() > 1) { i--; continue; }
      const yz = Math.pow(c.length(), -.45); c.multiplyScalar(Math.min(yz, 1.8)); const u_ = c.clone().normalize(), ob = .86 + .20 * Math.sin(u_.x * 4.1 + boy) * Math.sin(u_.y * 4.7 + 1) + .15 * Math.sin(u_.z * 5.3 + u_.x * 3.1);
      c.multiplyScalar(tac * .93 * ob); c.z *= 1.06; c.add(merk); if (i < uclar.length) c.copy(uclar[i]);
      X.set(ara(-1, 1), ara(-1, 1), ara(-.5, .5)).normalize(); Y.set(ara(-1, 1), ara(-1, 1), ara(-1, 1)).cross(X).normalize(); const s = kart * ara(.7, 1.25), o = L.p.length / 3, ton = ara(.72, 1.2);
      for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = c.clone().addScaledVector(X, x * s).addScaledVector(Y, y * s); L.p.push(q.x, q.y, q.z); nn.copy(q).sub(merk).normalize(); nn.z += .25; nn.normalize(); L.n.push(nn.x, nn.y, nn.z); L.u.push((x + 1) / 2, (y + 1) / 2); const ic = Math.min(1, c.distanceTo(merk) / tac); L.t.push(ton * (.62 + .38 * ic)); }
      L.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    const y = new THREE.BufferGeometry(); y.setAttribute('position', new THREE.Float32BufferAttribute(L.p, 3)); y.setAttribute('normal', new THREE.Float32BufferAttribute(L.n, 3)); y.setAttribute('uv', new THREE.Float32BufferAttribute(L.u, 2)); y.setAttribute('aTon', new THREE.Float32BufferAttribute(L.t, 1)); y.setIndex(L.i);
    return [g, y];
  }
  const kabukMal = new THREE.MeshStandardMaterial({color: 0x5d4a39, roughness: .95});
  const yaprakMal = new THREE.MeshStandardMaterial({color: 0xffffff, roughness: .62, side: THREE.DoubleSide, alphaTest: .42});
  const cimMal = new THREE.MeshStandardMaterial({color: 0xffffff, roughness: .8, side: THREE.DoubleSide});
  const gokKis = (f) => f.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
 vec3 yuzN = inverseTransformDirection(normal, viewMatrix); iblIrradiance *= uGok; iblIrradiance += (1. - uGok) * uYer * (.5 - .5 * yuzN.z) + uDolgu;`);
  for (const [m, tur] of [[kabukMal, 0], [yaprakMal, 1], [cimMal, 2]]) {
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      if (tur) sh.vertexShader = 'attribute float aTon; varying float vTon; varying vec3 vCr; varying vec3 vKon;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n vTon = aTon; vCr = fract(instanceMatrix[3].xyz * vec3(.00137, .00219, .0031)); vKon = (instanceMatrix * vec4(position, 1.)).xyz;`);
      sh.fragmentShader = 'uniform float uGok; uniform vec3 uYer; uniform vec3 uDolgu; uniform vec3 uSis;\n' + (tur ? 'varying float vTon; varying vec3 vCr; varying vec3 vKon;\n' : '') + gokKis(sh.fragmentShader);
      if (tur) sh.fragmentShader = sh.fragmentShader
        .replace('#include <color_fragment>', tur === 1 ? 'diffuseColor.rgb *= mix(1., .62, step(30000., distance(vKon, cameraPosition)) * step(5200., vKon.z + 5200. * step(20000., abs(vKon.x - 9250.) + abs(vKon.y - 8000.)))) * vTon * mix(vec3(1.25, 1.42, .95), vec3(1.75, 1.62, 1.05), vCr.x * .55 + .2 * vCr.y);' : 'diffuseColor.rgb = mix(vec3(.170, .195, .060), vec3(.330, .355, .125), vTon) * (.78 + .44 * vCr.x) * mix(vec3(1.), vec3(1.25, 1.05, .9), step(.90, vCr.y));')
        .replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', 'float faceDirection = 1.0;')
        // yapraktan süzülen ışık: arkadan gelen güneşin bir kısmı öne geçer
        .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\n reflectedLight.directDiffuse *= 1.12;')
        .replace('#include <opaque_fragment>', '#include <opaque_fragment>\n gl_FragColor.rgb = mix(gl_FragColor.rgb, uSis, 1. - exp(-max(distance(vKon, cameraPosition) - 35000., 0.) * 1.5e-6));');
    };
    m.customProgramCacheKey = () => 'bitki' + tur;
  }
  const ornek = (g, m, yer, golge) => { const o = new THREE.InstancedMesh(g, m, yer.length); const M = new THREE.Matrix4(), q = new THREE.Quaternion(), Z = new THREE.Vector3(0, 0, 1);
    yer.forEach((y, i) => o.setMatrixAt(i, M.compose(new THREE.Vector3(y[0], y[1], y[2]), q.setFromAxisAngle(Z, y[4]), new THREE.Vector3(y[3], y[3], y[3] * (y[5] || 1))))); o.castShadow = golge; o.receiveShadow = golge; o.frustumCulled = false; o.raycast = () => {}; return o; };
  function cevreKur() {                                // arsanın dışı: çayır ve uzak ağaçlar; arsadaki ağaç, çalı ve çim modelden alınan yerlere konur
    for (const g of [zemin, orman, bitkiler]) if (g) { sahne.remove(g); g.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); }
    const V = ortam.V(), gr = ortam.gruplar(); tohum = 11;
    let A = null; const agac = [], cali = [], engel = [];
    V.parcalar.forEach((p) => {
      const k = V.etiketler[p.e].k; if (!['peyzaj', 'oluk', 'beton', 'veranda', 'elektrik_son', 'arazi'].includes(k) || p.u) { if (!(k === 'peyzaj')) return; }
      const poz = p.mesh.userData.orj || p.mesh.geometry.attributes.position.array;
      for (let i = 0; i < p.ts.length; i++) {
        const t0 = p.off + p.ts[i], t1 = p.off + (i + 1 < p.ts.length ? p.ts[i + 1] : p.n / 9), b = new THREE.Box3(); for (let q = t0 * 9; q < t1 * 9; q += 3) b.expandByPoint(new THREE.Vector3(poz[q], poz[q + 1], poz[q + 2]));
        const ad = V.sablon[V.bilgi[p.bi[i]][0]].tr.b, c = b.getCenter(new THREE.Vector3());
        if (k === 'arazi') { if (b.max.x - b.min.x > 9000) A = A ? A.union(b) : b.clone(); continue; }
        if (/^(Ağaç|Tree)/.test(ad)) { if (p.r.toUpperCase() === '#6B4F36') agac.push([c.x, c.y, 0]); else { let e = null, u = 1e9; agac.forEach((a) => { const m = Math.hypot(a[0] - c.x, a[1] - c.y); if (m < u) { u = m; e = a; } }); if (e && u < 2500) e[2] = Math.max(e[2], b.max.z); else cali.ust = Math.max(cali.ust || 0, b.max.z); } continue; }
        if (/^(Çalı|Shrub)/.test(ad)) { const e = cali.find((q) => Math.hypot(q.x - c.x, q.y - c.y) < 450); if (e) { e.z = Math.max(e.z, b.max.z); e.r = Math.max(e.r, b.max.x - c.x + Math.abs(c.x - e.x)); } else cali.push({x: c.x, y: c.y, z: b.max.z, r: (b.max.x - b.min.x) / 2}); continue; }
        if (/^(Çim|Lawn)/.test(ad)) { A = A ? A.union(b) : b.clone(); continue; }
        if (b.min.z < 200 && b.max.z > 9) engel.push(b.expandByScalar(25));
      }
    });
    if (!A) A = new THREE.Box3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(18500, 16000, 0));
    const s = new THREE.Shape(), R = 900000, mx = (A.min.x + A.max.x) / 2, my = (A.min.y + A.max.y) / 2;
    // çayır: yakında sık, uzakta seyrek bölünmüş çerçeve (tek büyük üçgen derinlik hatası verir)
    const P = [], hal = [0, 6000, 20000, 60000, 200000, R]; const kare = (h) => [[A.min.x - h, A.min.y - h], [A.max.x + h, A.min.y - h], [A.max.x + h, A.max.y + h], [A.min.x - h, A.max.y + h]];
    for (let i = 0; i < hal.length - 1; i++) { const a = kare(hal[i]), b = kare(hal[i + 1]); for (let j = 0; j < 4; j++) { const t = (j + 1) % 4; for (const v of [a[j], b[j], b[t], a[j], b[t], a[t]]) P.push(v[0], v[1], 4); } }
    const zg = new THREE.BufferGeometry(); zg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); zg.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 2 ? 1 : 0), 3)); duzNitelik(zg, {l: KATMAN.cim, r: .95, b: 1, renk: '#77824E'}, 0);
    zemin = new THREE.Mesh(zg, mal[0]); zemin.receiveShadow = true; zemin.raycast = () => {}; zemin.frustumCulled = false; sahne.add(zemin);
    const yakin = [agacKur(4300, 1450, tel ? 900 : 2200, 235), agacKur(4300, 1500, tel ? 900 : 2200, 230)], uzak = [agacKur(9000, 3700, 380, 980), agacKur(7800, 3100, 340, 880)], cg = agacKur(1000, 560, tel ? 200 : 420, 130);
    bitkiler = new THREE.Group(); orman = new THREE.Group(); sahne.add(bitkiler, orman);
    agac.forEach((a, i) => { const y = [[a[0], a[1], 0, (a[2] || 4200) / 4300, i * 2.1]]; yakin[i % 2].forEach((g, j) => bitkiler.add(ornek(g, j ? yaprakMal : kabukMal, y, true))); });
    if (cali.length) { const y = cali.map((c, i) => [c.x, c.y, -c.z * .10, c.z / 1000 * 1.08, i * 1.7]); bitkiler.add(ornek(cg[1], yaprakMal, y, true)); }
    // uzak ağaçlar: kameranın dolaştığı alanın dışında, küme küme
    const yer = [[], []]; let dene = 0; while (yer[0].length + yer[1].length < (tel ? 130 : 420) && dene++ < 9000) { const a = rast() * 6.283, r = 52000 + 150000 * Math.pow(rast(), 1.5), x = mx + Math.cos(a) * r, y = my + Math.sin(a) * r; if (Math.sin(a * 3 + 1.3) + Math.sin(a * 5 + r * .00003) + .9 * rast() < .15) continue; yer[rast() < .5 ? 0 : 1].push([x, y, -60, ara(.75, 1.5), rast() * 6.28, ara(.9, 1.15)]); }
    uzak.forEach((g, i) => { if (yer[i].length) { orman.add(ornek(g[0], kabukMal, yer[i], false)); orman.add(ornek(g[1], yaprakMal, yer[i], false)); } });
    // çim sapları: yalnız arsadaki çimde; yol, bina, sahanlık ve klima altı boş
    const cp = [], cn = [], ct = [], ci = []; for (let i = 0; i < 7; i++) { const a = i * .9 + .3, r = ara(0, 26), x = Math.cos(a * 2.3) * r, y = Math.sin(a * 2.3) * r, h = ara(34, 62), e = ara(8, 30), w = 2.6, dx = Math.cos(a), dy = Math.sin(a), o = cp.length / 3;
      cp.push(x - dy * w, y + dx * w, 0, x + dy * w, y - dx * w, 0, x + dx * e * .4 + dy * w * .7, y + dy * e * .4 - dx * w * .7, h * .6, x + dx * e * .4 - dy * w * .7, y + dy * e * .4 + dx * w * .7, h * .6, x + dx * e, y + dy * e, h); for (let j = 0; j < 5; j++) cn.push(dx * .25, dy * .25, .95); ct.push(.1, .1, .6, .6, 1); ci.push(o, o + 1, o + 2, o, o + 2, o + 3, o + 3, o + 2, o + 4); }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(cp, 3)); sg.setAttribute('normal', new THREE.Float32BufferAttribute(cn, 3)); sg.setAttribute('aTon', new THREE.Float32BufferAttribute(ct, 1)); sg.setIndex(ci);
    const sy = [], SN = tel ? 20000 : 120000, TS = tel ? 5000 : 14000; for (let i = 0; i < SN; i++) { const x = ara(A.min.x - TS, A.max.x + TS), y = ara(A.min.y - TS, A.max.y + TS), dis = Math.max(A.min.x - x, x - A.max.x, A.min.y - y, y - A.max.y, 0) / TS; if (rast() < dis * 1.05) continue; if (engel.some((b) => x > b.min.x && x < b.max.x && y > b.min.y && y < b.max.y)) continue; sy.push([x, y, 6, ara(.7, 1.35), rast() * 6.28]); }
    const so = ornek(sg, cimMal, sy, false); so.receiveShadow = true; bitkiler.add(so);
    // akşam ışıkları: lambaların kendi yerleri
    const amp = [], pen = [], evK = new THREE.Box3();
    V.parcalar.forEach((p) => { const k = V.etiketler[p.e].k; if (k !== 'elektrik_son' && k !== 'pencere' && k !== 'beton') return; const poz = p.mesh.userData.orj || p.mesh.geometry.attributes.position.array;
      for (let i = 0; i < p.ts.length; i++) { const ad = V.sablon[V.bilgi[p.bi[i]][0]].tr.b, t0 = p.off + p.ts[i], t1 = p.off + (i + 1 < p.ts.length ? p.ts[i + 1] : p.n / 9), b = new THREE.Box3(); for (let q = t0 * 9; q < t1 * 9; q += 3) b.expandByPoint(new THREE.Vector3(poz[q], poz[q + 1], poz[q + 2]));
        const c = b.getCenter(new THREE.Vector3()), u = b.getSize(new THREE.Vector3());
        if (k === 'beton') { evK.union(b); continue; }
        if (k === 'elektrik_son') { if (['#FBFAF4', '#F7F4E8'].includes(p.r.toUpperCase())) amp.push(new THREE.Vector4(c.x, c.y, b.min.z - 20, 1)); continue; }
        if (!p.c || u.z < 250 || Math.max(u.x, u.y) < 250) continue;
        const e = u.x < u.y ? 0 : 1, es = pen.find((w) => w.e === e && Math.abs(w.c.getComponent(e) - c.getComponent(e)) < 120 && Math.abs(w.c.getComponent(1 - e) - c.getComponent(1 - e)) < 1300 && Math.abs(w.c.z - c.z) < 500), A = u.z * Math.max(u.x, u.y);
        if (es) { if (!es.yan.some((q) => Math.abs(q - c.getComponent(1 - e)) < 80)) { es.A += A; es.yan.push(c.getComponent(1 - e)); es.c.setComponent(1 - e, es.yan.reduce((a, q) => a + q, 0) / es.yan.length); } } else pen.push({e, c, A, yan: [c.getComponent(1 - e)]}); } });
    evKutu.copy(evK); evKutu.min.z = 300; evKutu.max.z = 6500;
    const evM = evK.getCenter(new THREE.Vector3());
    U.uAmp.value.forEach((v, i) => { if (amp[i]) v.copy(amp[i]); else v.set(0, 0, 0, 0); });
    U.uPen.value.forEach((v, i) => { const w = pen[i]; if (!w) { v.set(0, 0, 0, 0); return; } const n = new THREE.Vector3().setComponent(w.e, Math.sign(w.c.getComponent(w.e) - evM.getComponent(w.e)) || 1); U.uPenN.value[i].set(n.x, n.y, n.z, 0); v.set(w.c.x + n.x * 60, w.c.y + n.y * 60, w.c.z, w.A); });
    if (window.__gercekBilgi) console.log('SAY lamba ' + amp.length + ' pencere ' + pen.length);
    isiklar.forEach((l) => sahne.remove(l)); isiklar = []; const yerL = [];
    V.parcalar.forEach((p) => { const k = V.etiketler[p.e].k; if (k !== 'peyzaj' && k !== 'elektrik_son') return; const poz = p.mesh.userData.orj || p.mesh.geometry.attributes.position.array;
      for (let i = 0; i < p.ts.length; i++) { const ad = V.sablon[V.bilgi[p.bi[i]][0]].tr.b; if (malzeme(k, p.r, p.d, ad).f !== 2) continue; const t0 = p.off + p.ts[i], t1 = p.off + (i + 1 < p.ts.length ? p.ts[i + 1] : p.n / 9), b = new THREE.Box3(); for (let q = t0 * 9; q < t1 * 9; q += 3) b.expandByPoint(new THREE.Vector3(poz[q], poz[q + 1], poz[q + 2])); const c = b.getCenter(new THREE.Vector3());
        const tur = k === 'peyzaj' ? 0 : p.r.toUpperCase() === '#F4E7B8' ? (/Veranda|Porch/.test(ad) ? 1 : 2) : 9; if (tur < 9) yerL.push([c, tur, p.e]); } });
    yerL.slice(0, 8).forEach(([c, t, e]) => { const l = new THREE.PointLight(new THREE.Color().setRGB(1, .70, .42, THREE.LinearSRGBColorSpace), [.75, 5.5, 2.2][t] * 1e6, [6000, 12000, 7000][t], 2); l.position.copy(c); if (t === 1) l.position.z -= 120; if (t === 2) l.position.y -= 130; l.userData.e = e; l.visible = false; isiklar.push(l); sahne.add(l); });
  }

  // ---- görüntü hattı: hareketli kare (kenar yumuşatmalı) + duruşta biriken kare → ton eşleme
  let hedef = null, ornekK = null, birikim = null;
  const tam = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), tamS = new THREE.Scene(), tamK = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); tam.frustumCulled = false; tamS.add(tam);
  const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
  const ekle = new THREE.ShaderMaterial({uniforms: {t: {value: null}, a: {value: 1}, d: {value: null}, P: {value: new THREE.Matrix4()}, iP: {value: new THREE.Matrix4()}, tn: {value: 0}}, vertexShader: VS, transparent: true, depthTest: false, depthWrite: false, blending: THREE.NormalBlending, fragmentShader: `
uniform sampler2D t; uniform highp sampler2D d; uniform float a, tn; uniform mat4 P, iP; varying vec2 vUv;
float gh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 yer(vec2 u){ vec4 q = iP * vec4(vec3(u, texture2D(d, u).r) * 2. - 1., 1.); return q.xyz / q.w; }
void main(){ vec3 c = min(texture2D(t, vUv).rgb, 12.); float z = texture2D(d, vUv).r;
 vec3 p = yer(vUv), n = normalize(cross(dFdx(p), dFdy(p))); if (dot(n, p) > 0.) n = -n;
 if (z < 1. && p.z > -60000.) { float R = clamp(-p.z * .07, 180., 700.), o = 0.;
  for (int i = 0; i < 5; i++) { vec2 s = gl_FragCoord.xy * .731 + vec2(tn * 7.13 + float(i) * 3.7, tn * 3.91); float u = gh(s) * 2. - 1., f = gh(s + 11.7) * 6.2832, k = gh(s + 5.3); vec3 v = vec3(sqrt(1. - u * u) * vec2(cos(f), sin(f)), u); if (dot(v, n) < 0.) v = -v;
   vec3 q = p + n * (4. - p.z * .0012) + v * R * k * k; vec4 w = P * vec4(q, 1.); vec2 e = w.xy / w.w * .5 + .5; if (e.x < 0. || e.y < 0. || e.x > 1. || e.y > 1.) continue; float y = yer(e).z; o += step(3. - p.z * .0008, y - q.z) * (1. - smoothstep(R, R * 2.2, y - p.z)); }
  c *= 1. - o / 5. * .85; }
 gl_FragColor = vec4(c, a); }`});
  const son = new THREE.ShaderMaterial({uniforms: {h: {value: null}, b: {value: null}, k: {value: 0}, poz: {value: 1}, px: {value: new THREE.Vector2()}, isil: {value: 0}, pb: {value: null}}, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `
uniform sampler2D h, b, pb; uniform float k, poz, isil; uniform vec2 px; varying vec2 vUv;
vec3 al(vec2 u){ return k <= 0. ? texture2D(h, u).rgb : (k >= 1. ? texture2D(b, u).rgb : mix(texture2D(h, u).rgb, texture2D(b, u).rgb, k)); }
vec3 ton(vec3 x){ const mat3 A = mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), B = mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
 x = A * x; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return clamp(B * x, 0., 1.); }
void main(){ vec3 c = al(vUv);
 if (isil > 0.) c += texture2D(pb, vUv).rgb * isil;
 c = ton(c * poz); vec2 q = vUv - .5; c *= 1. - dot(q, q) * .22; c = mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, 1.06);
 gl_FragColor = vec4(mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)), 1.); }`});
  const bula = new THREE.ShaderMaterial({uniforms: {t: {value: null}, y: {value: new THREE.Vector2()}, es: {value: 0}}, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `uniform sampler2D t; uniform vec2 y; uniform float es; varying vec2 vUv;
void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -9; i <= 9; i++) { float g = exp(-float(i * i) * .035); vec3 c = texture2D(t, vUv + y * float(i)).rgb; s += (es > 0. ? c * clamp((max(c.r, max(c.g, c.b)) - es) / max(max(c.r, max(c.g, c.b)), .01), 0., 1.) * min(1., 5. / max(max(c.r, max(c.g, c.b)), .01)) : c) * g; w += g; } gl_FragColor = vec4(s / w, 1.); }`});
  let isA = null, isB = null;
  function isilti(kaynak) {
    const gec = (k, h, x, y, e) => { bula.uniforms.t.value = k; bula.uniforms.y.value.set(x, y); bula.uniforms.es.value = e; tam.material = bula; cizici.setRenderTarget(h); cizici.render(tamS, tamK); };
    gec(kaynak, isA, .8 / isA.width, 0, 1.1); gec(isA.texture, isB, 0, .8 / isA.height, 0); gec(isB.texture, isA, 1.9 / isA.width, 0, 0); gec(isA.texture, isB, 0, 1.9 / isA.height, 0); son.uniforms.pb.value = isB.texture;
  }
  const boyut = new THREE.Vector2();
  function hedefKur() {
    cizici.getDrawingBufferSize(boyut); const w = Math.max(2, Math.round(boyut.x * hizli)), y = Math.max(2, Math.round(boyut.y * hizli));
    if (ornekK && ornekK.width === w && ornekK.height === y) return;
    [hedef, ornekK, birikim, isA, isB].forEach((t) => t && t.dispose());
    const o = {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter};
    const kq = tel ? .7 : .8; hedef = new THREE.WebGLRenderTarget(Math.round(w * kq), Math.round(y * kq), {...o, samples: 4}); ornekK = new THREE.WebGLRenderTarget(w, y, {...o, depthTexture: new THREE.DepthTexture(w, y, THREE.UnsignedIntType)}); birikim = new THREE.WebGLRenderTarget(w, y, {...o, depthBuffer: false}); isA = new THREE.WebGLRenderTarget(w >> 2, y >> 2, {...o, depthBuffer: false}); isB = new THREE.WebGLRenderTarget(w >> 2, y >> 2, {...o, depthBuffer: false}); son.uniforms.px.value.set(1 / w, 1 / y); imza = '';
  }
  const gy = new THREE.Vector3(), gd = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), rc = new THREE.Color();
  let GS = 7, GK = new THREE.Color(1, .93, .82);
  function isikOrnek(i) {                              // i < 0: hareketli kare; yoksa biriktirme örneği
    const a = ((i + 1) * .7548776662) % 1, b = ((i + 1) * .5698402910) % 1;
    gd.copy(gy);
    if (i >= 0) { X.set(-gy.y, gy.x, 0).normalize(); Y.copy(gy).cross(X); const r = Math.sqrt(a) * .016, t = b * 6.2832; gd.addScaledVector(X, Math.cos(t) * r).addScaledVector(Y, Math.sin(t) * r).normalize(); }
    U.uYon.value[0].copy(gd); isikYon(gunes, gd); gunes.color.copy(GK); gunes.intensity = GS;
    if (i >= 0) { const z = ((i * .618033989) + .5 / KARE) % 1, t = ((i * .7548776662 * 1.7 + .13) % 1) * 6.2832, r = Math.sqrt(1 - z * z); gd.set(Math.cos(t) * r, Math.sin(t) * r, Math.max(z, .03)).normalize(); gokRenk(gd, rc); goklu.color.copy(rc); goklu.intensity = 6.2832; U.uGok.value = 0; }
    else { gd.set(-.18, -.22, 1).normalize(); gokRenk(gd.set(0, 0, .35), rc); gd.set(-.18, -.22, 1).normalize(); goklu.color.copy(rc); goklu.intensity = 3.1416 * .62; U.uGok.value = .42; }
    U.uYon.value[1].copy(gd); isikYon(goklu, gd); cizici.shadowMap.needsUpdate = i >= 0 || golgeEski; golgeEski = i >= 0;
  }
  function aksamUygula() {
    U.uAksam.value = aksam; gy.set(...(aksam ? [-.86, -.42, .13] : [-.40, -.74, .62])).normalize(); U.uGunes.value.copy(gy);
    GS = aksam ? .22 : 8.6; GK.setRGB(...(aksam ? [1, .52, .28] : [1, .93, .82])); U.uYer.value.setRGB(...(aksam ? [.05, .06, .065] : [1.40, 1.42, .95])); U.uDolgu.value.setRGB(...(aksam ? [.070, .078, .105] : [1.05, 1.0, .90])); U.uGunIc.value.setRGB(...(aksam ? [.10, .12, .20] : [6.2, 6.2, 6.0])); U.uIc.value.setRGB(...(aksam ? [.34, .21, .11] : [.46, .43, .38])); U.uLamba.value = aksam ? 11 : .25;
    U.uSis.value.setRGB(...(aksam ? [.17, .19, .27] : [.62, .76, .82])); pozT = aksam ? 1.7 : .74; U.uIcG.value = aksam ? 1 : 0; son.uniforms.isil.value = aksam ? .55 : 0;
    cevreYenile(); imza = ''; golgeEski = true;
  }
  // ---- aç / kapat
  async function dokuYukle() {
    if (U.tRenk.value) return;
    const al = (ad) => dokuAl(ad).then((b) => createImageBitmap(b, {colorSpaceConversion: 'none'}).catch(() => createImageBitmap(b)));
    const [r, y, yp] = await Promise.all([al(tel ? 'renk-kucuk.webp' : 'renk.webp'), al(tel ? 'yuzey-kucuk.webp' : 'yuzey.webp'), al('yaprak.webp')]);
    const dizi = (im, B) => { const c = document.createElement('canvas'); c.width = c.height = B; const x = c.getContext('2d', {willReadFrequently: true}), d = new Uint8Array(B * B * 4 * 13), k = im.width / 4;
      for (let i = 0; i < 13; i++) { x.drawImage(im, i % 4 * k, Math.floor(i / 4) * k, k, k, 0, 0, B, B); d.set(x.getImageData(0, 0, B, B).data, i * B * B * 4); }
      const t = new THREE.DataArrayTexture(d, B, B, 13); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(tel ? 4 : 12, cizici.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t; };
    U.tRenk.value = dizi(r, tel ? 512 : 1024); U.tYuzey.value = dizi(y, tel ? 256 : 512); r.close(); y.close();
    const t = new THREE.Texture(yp); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 4; t.needsUpdate = true; yaprakMal.map = t;
  }
  const evKutu = new THREE.Box3(); let pozT = 1;
  let onceki = null, altta = [], golgeEski = true, sonSahne = '';
  function modeliGiydir() {
    const V = ortam.V();
    ortam.gruplar().forEach((g) => g.children.forEach((o) => {
      if (o.userData.kenar === 1) { o.userData.kapali = true; return; }
      if (!o.isMesh || !o.userData.ps) return;
      if (!o.geometry.attributes.aM) nitelikYaz(o, V);
      if (!o.userData.teknik) o.userData.teknik = o.material;
      const p = o.userData.ps[0]; o.material = p.c ? camMal : mal[(p.d || 0) === 7 || ((p.d || 0) === 8 && !['trapez', 'oluk'].includes(V.etiketler[p.e].k)) ? 1 : 0]; o.castShadow = !p.c; o.receiveShadow = !p.c; o.customDepthMaterial = derin;
    }));
  }
  const altGizle = (v) => altta.forEach((o) => { o.visible = v; });
  const api = {
    get acik() { return acik; }, get aksam() { return !!aksam; }, get kare() { return hazir ? n / KARE : 0; },
    async ac() {
      await dokuYukle(); acik = true; golgeAyar(); modeliGiydir(); cevreKur();
      onceki = {bg: sahne.background, isik: sahne.children.filter((o) => o.isLight && o !== gunes && o !== goklu && !isiklar.includes(o))}; onceki.isik.forEach((l) => sahne.remove(l));
      sahne.background = null; sahne.add(gunes, gunes.target, goklu, goklu.target, kubbe); kamera.far = 2500000; kamera.updateProjectionMatrix();
      cizici.shadowMap.enabled = true; cizici.shadowMap.type = THREE.PCFShadowMap; cizici.shadowMap.autoUpdate = false; aksamUygula(); hazir = true;
    },
    kapat() {
      if (!acik) return; acik = false; ortam.gruplar().forEach((g) => g.children.forEach((o) => { if (o.userData.teknik) o.material = o.userData.teknik; if (o.userData.kapali) delete o.userData.kapali; }));
      sahne.remove(gunes, gunes.target, goklu, goklu.target, kubbe, zemin, orman, bitkiler, ...isiklar); sahne.environment = null; sahne.background = onceki.bg; onceki.isik.forEach((l) => sahne.add(l)); cizici.shadowMap.enabled = false; kamera.far = 400000; kamera.fov = 35; kamera.updateProjectionMatrix();
    },
    aksamSec(a) { aksam = a ? 1 : 0; if (acik) aksamUygula(); },
    modelDegisti() { if (acik) { golgeAyar(); modeliGiydir(); cevreKur(); imza = ''; golgeEski = true; } },
    yavas() { if (hizli > .99) { hizli = .7; return true; } return false; },
    // kare çiz; true dönerse görüntü hâlâ inceliyor (bir kare daha iste)
    ciz(sahneImza) {
      if (!hazir) return false;
      hedefKur(); const V = ortam.V(), gr = ortam.gruplar(), pj = V.etiketler.findIndex((e) => e.k === 'peyzaj');
      const gor = (u) => gr.some((g) => g.visible && g.children.some((o) => o.visible && o.userData.cati === u)), k1 = gor(1), k2 = gor(2);   // üstü kapalı mı (zemin kat, çatı katı)
      U.uKapali.value.set(k1 ? 1 : 0, k2 ? 1 : 0);
      const kp = kamera.position, ic = (kp.z > 3200 ? k2 : k1) && evKutu.containsPoint(kp) ? THREE.MathUtils.smoothstep(Math.min(kp.x - evKutu.min.x, evKutu.max.x - kp.x, kp.y - evKutu.min.y, evKutu.max.y - kp.y), 100, 900) : 0, fov = 35 + 27 * ic;
      son.uniforms.poz.value = pozT * (1 + (aksam ? .15 : .95) * ic); if (Math.abs(kamera.fov - fov) > .05) { kamera.fov = fov; kamera.updateProjectionMatrix(); }
      const yeni = sahneImza + '|' + kamera.position.toArray().map((v) => v.toFixed(1)).join() + kamera.quaternion.toArray().map((v) => v.toFixed(5)).join() + kamera.projectionMatrix.elements.map((v) => v.toFixed(5)).join() + aksam;
      const eskiG = cizici.toneMapping; cizici.toneMapping = THREE.NoToneMapping;
      if (yeni !== imza) {
        if (sahneImza !== sonSahne) { sonSahne = sahneImza; golgeEski = true; }
        imza = yeni; n = 0; bitkiler.visible = pj < 0 || gr[pj].visible; { const cj = V.etiketler.findIndex((e) => e.k === 'cephe'); U.uBoyali.value = cj >= 0 && gr[cj].visible ? 1 : 0; } isiklar.forEach((l) => { l.visible = !!aksam && gr[l.userData.e].visible; });
        gr.forEach((g) => g.children.forEach((o) => { if (o.userData.kapali) o.visible = false; }));
        const sa = V.etiketler.findIndex((e) => e.k === 'trapez'); altta = []; const ust = sa >= 0 && gr[sa].visible && gr[sa].children.find((o) => o.visible && o.isMesh); if (ust) gr.forEach((g, q) => { const k = V.etiketler[q].k; if (k === 'cita' || k === 'tasyunu') g.children.forEach((o) => { if (o.visible && o.userData.cati === ust.userData.cati) altta.push(o); }); }); altGizle(false);
        isikOrnek(-1); cizici.setRenderTarget(hedef); cizici.clear(); cizici.render(sahne, kamera); son.uniforms.k.value = 0; altGizle(true);
      } else if (n < KARE) {
        isikOrnek(n); const w = ornekK.width, y = ornekK.height, v = kamera.view, a = ((n + 1) * .7548776662) % 1 - .5, b = ((n + 1) * .5698402910) % 1 - .5, e = v && v.enabled ? {...v} : null, fw = e ? e.fullWidth : w, fh = e ? e.fullHeight : y;
        kamera.setViewOffset(fw, fh, (e ? e.offsetX : 0) + a * fw / w, (e ? e.offsetY : 0) + b * fh / y, e ? e.width : fw, e ? e.height : fh);
        altGizle(false); cizici.setRenderTarget(ornekK); cizici.clear(); cizici.render(sahne, kamera); altGizle(true);
        ekle.uniforms.P.value.copy(kamera.projectionMatrix); ekle.uniforms.iP.value.copy(kamera.projectionMatrixInverse); ekle.uniforms.d.value = ornekK.depthTexture; ekle.uniforms.tn.value = n;
        if (e) kamera.setViewOffset(e.fullWidth, e.fullHeight, e.offsetX, e.offsetY, e.width, e.height); else kamera.clearViewOffset();
        ekle.uniforms.t.value = ornekK.texture; ekle.uniforms.a.value = 1 / (n + 1); tam.material = ekle; cizici.setRenderTarget(birikim); const oto = cizici.autoClear; cizici.autoClear = false; cizici.render(tamS, tamK); cizici.autoClear = oto; n++;
        son.uniforms.k.value = THREE.MathUtils.smoothstep(n, 5, 26);
      }
      if (aksam) isilti(son.uniforms.k.value > .5 ? birikim.texture : hedef.texture);
      son.uniforms.h.value = hedef.texture; son.uniforms.b.value = birikim.texture; tam.material = son; cizici.setRenderTarget(null); cizici.render(tamS, tamK); cizici.toneMapping = eskiG;
      return n < KARE;
    }
  };
  return api;
}
