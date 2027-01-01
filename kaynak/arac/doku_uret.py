#!/usr/bin/env python3
"""Gerçekçi görünümün dokularını üretir (3b/ortak/doku/): dikişsiz döşenen renk çarpanı + yüzey eğimi/pürüz katmanları, yaprak.
Katman sırası gercek.js içindeki KATMAN listesiyle aynıdır. Gerekenler: numpy, Pillow."""
import os, numpy as np
from PIL import Image, ImageDraw
N = 1024; rs = np.random.RandomState(7)
CIK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3b', 'ortak', 'doku')
fy = np.fft.fftfreq(N)[:, None] * N; fx = np.fft.fftfreq(N)[None, :] * N
def gur(su, sv, us=2.0):           # dikişsiz gürültü; su, sv: u (sütun) ve v (satır) yönünde frekans genişliği
    f = np.fft.fft2(rs.randn(N, N)) * np.exp(-((fx / su) ** 2 + (fy / sv) ** 2) / us)
    a = np.fft.ifft2(f).real; return (a - a.mean()) / a.std()
def fbm(f0, n=5, k=.55):
    t = 0; g = 1
    for i in range(n): t = t + g * gur(f0 * 2 ** i, f0 * 2 ** i); g *= k
    return t / np.std(t)
def egim(h, g):                     # yükseklikten yüzey eğimi (nx, ny)
    return (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * g, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * g
V, U = np.mgrid[0:N, 0:N] / N
def mesafe(u0, v0, a, b):
    du = (U - u0 + .5) % 1 - .5; dv = (V - v0 + .5) % 1 - .5; return np.sqrt((du / a) ** 2 + (dv / b) ** 2), du, dv
def ahsap(budak, sert, koyu):
    # damar u boyunca; yıl halkaları v yönünde, budak çevresinde kıvrılır. Döşeme: 2400 × 400 mm
    faz = V * 26 + .62 * gur(1.8, 3) + .16 * gur(6, 9); kn = np.zeros((N, N)); hal = np.zeros((N, N))
    for _ in range(budak):
        u0, v0 = rs.rand(2); r = rs.uniform(.022, .038)
        m, du, dv = mesafe(u0, v0, r / 6 * 1.5, r)
        faz += np.sign(dv) * 1.9 * np.exp(-(m / 2.4) ** 2) * (1 - np.exp(-(np.abs(dv) / r * 1.6)))
        kn = np.maximum(kn, 1 / (1 + np.exp(np.clip((m + .12 * gur(20, 20) - 1) * 9, -50, 50)))); hal = np.maximum(hal, np.exp(-((m - 1.05) / .22) ** 2))
    s = faz % 1; halka = np.where(s < .78, (s / .78) ** 2.6, 1 - ((s - .78) / .22)) # erken odundan geç oduna koyulaşma
    lif = gur(5, 300) * .5 + gur(14, 420) * .5; por = np.clip(gur(26, 460) - 1.5, 0, 3); gen = gur(1.6, 3.5)
    a = 1 - koyu * halka + .045 * lif + .05 * gen - .10 * por
    a = a * (1 - .50 * kn) * (1 - .26 * hal)
    r = a; g = a * (1 - .05 * halka - .12 * kn); b = a * (1 - .12 * halka - .25 * kn)
    h = sert * (halka * .8 + lif * .30 - por * .6) + .5 * kn
    return np.stack([r, g, b], -1), h, np.clip(.60 + .08 * halka + .05 * lif + .1 * por, 0, 1)
def cim():
    im = Image.new('RGB', (N, N), (58, 62, 30)); hh = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hh)
    P = 52000
    for i in range(P):
        x, y = rs.rand(2) * N; a = rs.rand() * 6.283; L = rs.uniform(9, 27); t = i / P
        f = .45 + .75 * t; kuru = rs.rand() < .07; c = np.array([150, 142, 84] if kuru else [92 + rs.randint(-16, 22), 124 + rs.randint(-18, 22), 52 + rs.randint(-14, 12)]) * f
        x2, y2 = x + np.cos(a) * L, y + np.sin(a) * L; w = 2 if rs.rand() < .55 else 1
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -30 < x + ox < N + 30 and -30 < y + oy < N + 30:
                    q = (x + ox, y + oy, x2 + ox, y2 + oy); d.line(q, tuple(int(min(255, k)) for k in c), w); dh.line(q, int(40 + 215 * t), w)
    a = (np.asarray(im) / 255.) ** 2.2; a *= (1 + .10 * fbm(3, 4))[..., None]; a = a / a.mean((0, 1))
    return a, np.asarray(hh) / 255. * 2.2, np.full((N, N), .93)
def cakil(say, r0, r1):
    h = np.full((N, N), -1.); c = np.ones((N, N)) * .35; yy, xx = np.mgrid[-40:41, -40:41]
    for _ in range(say):
        x, y = rs.randint(0, N, 2); r = rs.uniform(r0, r1); e = rs.uniform(.65, 1); t = rs.rand() * 3.14; f = rs.uniform(.65, 1.35)
        p = xx * np.cos(t) + yy * np.sin(t); q = (-xx * np.sin(t) + yy * np.cos(t)) / e; z = 1 - (p * p + q * q) / (r * r)
        z = np.where(z > 0, np.sqrt(np.maximum(z, 0)) * r / r1 + rs.rand() * .4, -2)
        iy, ix = (yy + y) % N, (xx + x) % N; m = z > h[iy, ix]; h[iy, ix] = np.where(m, z, h[iy, ix]); c[iy, ix] = np.where(m, f, c[iy, ix])
    return c, h
def gri(a): return np.stack([a] * 3, -1)
K = []
K.append((gri(1 + .012 * fbm(60, 3)), .10 * fbm(90, 3), np.full((N, N), .55) + .02 * fbm(8, 3)))                     # 0 düz
K.append(ahsap(5, 1.1, .30))                                                                                            # 1 cephe ahşabı
K.append(ahsap(7, .7, .20))                                                                                             # 2 karkas kerestesi
b = fbm(5, 7, .62); go = np.clip(-gur(150, 150) - 2.1, 0, 2)
K.append((gri(1 + .055 * b - .20 * go), .28 * fbm(50, 4) - 1.3 * go, .84 + .03 * b))                                     # 3 beton
K.append(cim())                                                                                                         # 4 çim
c, h = cakil(5200, 3, 13); t = fbm(6, 7, .7); K.append((gri(.72 + .16 * t + .28 * c), .9 * t + 1.1 * h, np.full((N, N), .96)))  # 5 toprak
c, h = cakil(5200, 11, 26); K.append((gri(.35 + .65 * c), 3.2 * h, np.full((N, N), .85)))                               # 6 çakıl
K.append((gri(1 + .006 * fbm(4, 4)), .16 * fbm(70, 3), np.full((N, N), .90)))                                           # 7 alçı, boya
K.append((gri(1 + .018 * fbm(3, 4) + .012 * gur(3, 160)), .10 * gur(190, 190) + .10 * fbm(6, 3), .43 + .05 * fbm(4, 5)))  # 8 boyalı sac
def osb():
    im = Image.new('RGB', (N, N), (190, 150, 92)); hh = Image.new('L', (N, N), 60); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hh)
    for i in range(5200):
        x, y = rs.rand(2) * N; a = rs.normal(0, .75); L, w = rs.uniform(25, 75), rs.uniform(5, 13); f = rs.uniform(.72, 1.18); ca, sa = np.cos(a), np.sin(a)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -80 < x + ox < N + 80 and -80 < y + oy < N + 80:
                    q = [(x + ox + p * ca - s * sa, y + oy + p * sa + s * ca) for p, s in ((-L, -w), (L, -w * .7), (L * .9, w), (-L, w * .8))]
                    d.polygon(q, tuple(int(min(255, k * f)) for k in (204, 163, 104)), (150, 112, 66)); dh.polygon(q, int(rs.uniform(60, 200)), 30)
    a = (np.asarray(im) / 255.) ** 2.2; return a / a.mean((0, 1)), np.asarray(hh) / 255. * 1.6, np.full((N, N), .78)
K.append(osb())                                                                                                         # 9 OSB
iz = np.sin(2 * np.pi * U * 128) * np.sin(2 * np.pi * V * 128); K.append((gri(1 + .05 * iz + .03 * fbm(20, 4)), .8 * iz, np.full((N, N), .95)))  # 10 kumaş
kb = np.abs(gur(6, 26)) ** .6; K.append((gri(.55 + .55 * kb), 3.0 * kb + .4 * fbm(40, 4), np.full((N, N), .95)))         # 11 ağaç kabuğu
K.append(ahsap(0, .35, .13))                                                                                            # 12 mobilya ve parke (budaksız)
os.makedirs(CIK, exist_ok=True); R = []; E = []
for a, h, p in K:
    a = a / a.mean((0, 1)); nx, ny = egim(h, .5)
    R.append(np.clip(a * .5, 0, 1)); E.append(np.stack([np.clip(nx * .5 + .5, 0, 1), np.clip(ny * .5 + .5, 0, 1), np.clip(p, 0, 1)], -1))
for ad, L, q, B in (('renk', R, 74, 1024), ('yuzey', E, 78, 512)):
    im = [Image.fromarray((x * 255 + .5).astype(np.uint8)).resize((B, B), Image.LANCZOS) for x in L]      # 4 × 4 pafta
    P = Image.new('RGB', (4 * B, 4 * B)); [P.paste(m, (i % 4 * B, i // 4 * B)) for i, m in enumerate(im)]
    P.save(f'{CIK}/{ad}.webp', quality=q, method=6)
# yaprak kümesi (saydam zeminli): dalcık ve yapraklar
S = 1024; im = Image.new('RGBA', (S, S), (70, 92, 40, 0)); d = ImageDraw.Draw(im)
def yaprak(x, y, a, L, c):
    u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); t = np.linspace(0, 1, 9); w = np.sin(np.pi * t ** .8) * L * .27
    p = [tuple(np.array([x, y]) + u * L * k + v * q) for k, q in zip(t, w)]; q_ = [tuple(np.array([x, y]) + u * L * k - v * q) for k, q in zip(t, w)][::-1]
    d.polygon(p + q_, c + (255,)); d.polygon(p + [tuple(np.array([x, y]) + u * L), (x, y)], tuple(int(k * .86) for k in c) + (255,)); d.line([(x, y), tuple(np.array([x, y]) + u * L * .95)], tuple(min(255, int(k * 1.18)) for k in c) + (255,), 2)
for kat in range(3):
    for i in range(13):
        a = rs.rand() * 6.283; R_ = S * rs.uniform(.25, .36); x0 = y0 = S / 2; x1, y1 = x0 + np.cos(a) * R_, y0 + np.sin(a) * R_; d.line([(x0, y0), (x1, y1)], (74, 60, 40, 255), 5)
        for j in range(15):
            t = rs.uniform(.15, 1.05); f = .62 + .19 * kat + rs.uniform(-.1, .1); c = tuple(int(k * f) for k in (118 + rs.randint(-14, 20), 150 + rs.randint(-12, 14), 66 + rs.randint(-14, 12)))
            yaprak(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, a + rs.uniform(-1.3, 1.3), rs.uniform(62, 112), c)
im.resize((512, 512), Image.LANCZOS).save(f'{CIK}/yaprak.webp', quality=86, method=6)

# telefonlar için küçük kopyalar (bellek ve indirme üçte birine iner)
for _a, _n in (('renk', 2048), ('yuzey', 1024)):
    _y = os.path.join(CIK, _a + '.webp')
    Image.open(_y).resize((_n, _n), Image.BOX).save(os.path.join(CIK, _a + '-kucuk.webp'), quality=82, method=6)
