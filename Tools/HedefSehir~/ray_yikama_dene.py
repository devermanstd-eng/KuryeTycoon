#!/usr/bin/env python3
"""hedef_ray.bytes ('RAY1') ve hedef_yikama.bytes ('YIK1') düzenini ve sefer mantığını Unity'siz dener.

  python3 -I ray_yikama_dene.py                 örnek veri yazar, okur, trenleri 1 saat yürütür (geçici klasör; Resources'a yazmaz)
  python3 -I ray_yikama_dene.py ray.bytes [yikama.bytes]    gerçek dosyayı denetler: aralık, durak / geçit s'leri, döngü kapanışı, sefer

Okuma Scripts/World/HedefRay.cs > Oku ve AracKiri.cs > YikamaOku ile, yürütme HedefRay.Adim / Gecitler ile aynı kurallardır.
"""
import bisect, gzip, math, os, struct, sys, tempfile

# ------------------------------------------------------------------ yazma / okuma
def ray_yaz(yol, hatlar):
    b = bytearray(b"RAY1" + struct.pack("<i", len(hatlar)))
    for h in hatlar:
        b += struct.pack("<iii", h["tur"], h["kapali"], len(h["p"]))
        for x, z, y in h["p"]: b += struct.pack("<fff", x, z, y)
        b += struct.pack("<i", len(h["durak"]))
        for s, bk, t in h["durak"]: b += struct.pack("<ffi", s, bk, t)
        b += struct.pack("<i", len(h["gecit"]))
        for s, d in h["gecit"]: b += struct.pack("<fi", s, d)
    open(yol, "wb").write(b)

def yikama_yaz(yol, l):
    open(yol, "wb").write(b"YIK1" + struct.pack("<i", len(l)) + b"".join(struct.pack("<fffii", *y) for y in l))

def ac(yol, imza):
    b = open(yol, "rb").read()
    if b[:2] == b"\x1f\x8b": b = gzip.decompress(b)
    if len(b) < 8 or b[:4] not in (imza, imza[::-1]): raise ValueError("imza / boy")
    return b

def ray_oku(yol):
    b = ac(yol, b"RAY1"); q = 4
    def al(f):
        nonlocal q
        v = struct.unpack_from("<" + f, b, q); q += struct.calcsize("<" + f)
        if any(isinstance(z, float) and not math.isfinite(z) for z in v): raise ValueError("sayı")
        return v
    def say(boy):
        n, = al("i")
        if n < 0 or n * boy > len(b) - q: raise ValueError("adet")
        return n
    l = []
    for _ in range(say(20)):
        tur, kapali = al("ii")
        h = dict(tur=tur, kapali=kapali)
        h["p"] = [al("fff") for _ in range(say(12))]
        h["durak"] = [al("ffi") for _ in range(say(12))]
        h["gecit"] = [al("fi") for _ in range(say(8))]
        if len(h["p"]) >= 2: l.append(h)
    if q != len(b): raise ValueError("boy: %d bayt fazla" % (len(b) - q))
    return l

def yikama_oku(yol):
    b = ac(yol, b"YIK1"); n, = struct.unpack_from("<i", b, 4)
    if n < 0 or len(b) != 8 + n * 20: raise ValueError("boy")
    return [struct.unpack_from("<fffii", b, 8 + i * 20) for i in range(n)]

# ------------------------------------------------------------------ sefer (HedefRay.cs)
HIZLI, BANLIYO, YUK, TRAMVAY = range(4)
HIZ, IVME, FREN = (38, 23, 16, 11.5), (.55, .85, .25, 1.05), (.70, .95, .40, 1.25)
BOY = (200., 66., 165., 33.)          # örnek dizi boyları (oyunda şablondan)
PAY = 7.

class Hat:
    def __init__(h, v):
        h.tram, h.kapali = v["tur"] == 1, v["kapali"] != 0
        p = [(x, z) for x, z, _ in v["p"]]
        if h.kapali and math.dist(p[0], p[-1]) > .05: p.append(p[0])
        h.p, h.a = p, [0.]
        for i in range(1, len(p)): h.a.append(h.a[-1] + math.dist(p[i], p[i - 1]))
        h.L = h.a[-1]; h.vk = []
        for i in range(len(p)):
            a, b, c = h.nokta(h.a[i] - 12), p[i], h.nokta(h.a[i] + 12)
            al = abs((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])) * 2
            r = 1e6 if al < 1e-5 else math.dist(a, b) * math.dist(b, c) * math.dist(a, c) / al
            h.vk.append(min(99, max(3.5 if h.tram else 8, math.sqrt((.95 if h.tram else 1.15) * r))))
        h.durak = sorted(((s % h.L if h.kapali else min(max(s, 0), h.L)), b, t) for s, b, t in v["durak"])
        h.gecit = [((s % h.L if h.kapali else s), d) for s, d in v["gecit"]]
        h.ozel = any(t == 1 for _, _, t in h.durak)
        y = min(60 if h.tram else 190, h.L * .4)
        h.bas = not h.kapali and bool(h.durak) and h.durak[0][0] < y
        h.son = not h.kapali and bool(h.durak) and h.L - h.durak[-1][0] < y
        h.trenler, h.bekle, h.sefer, h.durus = [], 0., 0, 0
    def nokta(h, s):
        if h.kapali: s %= h.L
        i = min(max(bisect.bisect_left(h.a, s), 1), len(h.a) - 1)
        l = h.a[i] - h.a[i-1]; t = (s - h.a[i-1]) / l if l > 1e-5 else 0
        return tuple(h.p[i-1][k] + (h.p[i][k] - h.p[i-1][k]) * t for k in (0, 1))
    def kurp(h, s):
        if h.kapali: s %= h.L
        return h.vk[min(max(bisect.bisect_left(h.a, s), 0), len(h.vk) - 1)]

class Tren:
    def __init__(t, tur, c, yon=1.):
        t.tur, t.c, t.yon, t.yari = tur, c, yon, BOY[tur] / 2
        t.v = t.bekle = t.gb = t.yol = t.duran = 0.; t.son = -1; t.uzak = {}

def ileri(h, t, s):
    d = (s - (t.c + t.yon * t.yari)) * t.yon; return d % h.L if h.kapali else d
def orta(h, t, s):
    d = (s - t.c) * t.yon; return d % h.L if h.kapali else d
def durur(h, t, k): return t.tur != YUK and (t.tur != HIZLI or not h.ozel or h.durak[k][2] == 1)
def yer(h, t, k):
    s = h.durak[k][0]
    if (k == 0 and h.bas) or (k == len(h.durak) - 1 and h.son): s = min(max(s, min(t.yari, h.L/2)), max(h.L - t.yari, h.L/2))
    return s

def kur(h):
    if h.kapali:
        n = min(max(round(h.L / (750 if h.tram else 1900)), 1), 6 if h.tram else 3)
        for i in range(n):
            h.trenler.append(Tren(TRAMVAY if h.tram else i % 3, h.L * i / n))
            if sum(o.yari * 2 + 60 for o in h.trenler) > h.L: h.trenler.pop(); break
    elif h.bas and h.son:
        t = Tren(TRAMVAY if h.tram else BANLIYO, 0); t.c = min(max(h.durak[0][0], t.yari), h.L - t.yari)
        t.bekle, t.son = h.durak[0][1], 0
        if t.yari * 2 <= h.L: h.trenler.append(t)

def adim(h, dt, dolu=lambda d: False):
    if not h.kapali and not h.trenler:
        h.bekle -= dt
        if h.bekle <= 0 and not (h.bas and h.son):
            yon = -1. if h.bas else 1. if h.son else (1. if h.sefer % 2 else -1.)
            t = Tren(TRAMVAY if h.tram else (h.sefer % 2 if h.bas or h.son else h.sefer % 3), 0, yon)
            t.c = -t.yari if yon > 0 else h.L + t.yari
            t.v = min(HIZ[t.tur], h.kurp(0 if yon > 0 else h.L)) * .9
            h.trenler.append(t); h.sefer += 1
    for t in list(h.trenler):
        if t.bekle > 0:
            t.v = 0; t.bekle -= dt
            if t.bekle > 0: continue
            if (t.son == 0 and h.bas and t.yon < 0) or (t.son == len(h.durak) - 1 and h.son and t.yon > 0): t.yon = -t.yon
        vm, fr = HIZ[t.tur], FREN[t.tur]; fy = t.v ** 2 / (2 * fr) + 6
        d = -t.yari * 2
        while d < fy + 8:
            vk = h.kurp(t.c + t.yon * (t.yari + d))
            if vk < vm: vm = min(vm, vk if d <= 0 else math.sqrt(vk * vk + 2 * fr * d))
            d += 8
        hedef, durak = 1e9, -1
        for k in range(len(h.durak)):
            if not durur(h, t, k): continue
            d = orta(h, t, yer(h, t, k))
            if k == t.son and (d < 5 or d > h.L - 5): continue
            if -.5 <= d < hedef: hedef, durak = max(0, d), k
        dur = hedef
        for o in h.trenler:
            if o is not t: dur = min(dur, max(0, ileri(h, t, o.c - t.yon * o.yari) - (12 if h.tram else 35)))
        bek = False
        if h.tram:
            for s, dg in h.gecit:
                d = ileri(h, t, s) - PAY
                if d < 0 or d > fy + 4 or t.v ** 2 / (2 * fr) > d + 1.5 or not dolu(dg) or t.gb > 15: continue
                dur = min(dur, d); bek = True
        if bek:
            if t.v < .3: t.gb += dt
        elif t.v > 3: t.gb = 0
        vm = min(vm, math.sqrt(2 * fr * dur))
        t.v = min(vm, t.v + IVME[t.tur] * dt) if t.v < vm else max(vm, t.v - fr * 1.6 * dt)
        ds = min(t.v * dt, dur); t.c += t.yon * ds; t.yol += ds
        t.duran = 0 if ds > 1e-4 else t.duran + dt
        assert t.duran < 60, "tren kilitlendi: tur %d s %.1f hedef %.2f" % (t.tur, t.c, hedef)
        if h.kapali: t.c %= h.L
        if durak >= 0 and hedef - ds < .12: t.v, t.son, t.bekle = 0, durak, max(.1, h.durak[durak][1]); h.durus += 1
        elif t.son >= 0 and durak >= 0 and durak != t.son and hedef < 40: t.son = -1
        if not h.kapali and (t.c - t.yari > h.L if t.yon > 0 else t.c + t.yari < 0): h.trenler.remove(t); h.bekle = 20 if h.tram else 40

def gecitler(h):
    k = set()
    for s, dg in h.gecit:
        for t in h.trenler:
            d, boy = ileri(h, t, s) - PAY, t.yari * 2 + PAY * 2
            if (d < 0 or d > h.L - boy) if h.kapali else (-boy < d < 0): k.add(dg); break
            if d < 0: continue
            if d > (max(14, t.v * 4.5) if h.tram else max(45, t.v * 13)) or t.bekle > (4.5 if h.tram else 13): continue
            if t.bekle <= 0 and any(i != t.son and durur(h, t, i) and 0 <= orta(h, t, yer(h, t, i)) < d for i in range(len(h.durak))): continue
            k.add(dg); break
    return k

def yurut(v, ad, sure=3600, dt=.1):
    h = Hat(v); kur(h)
    acik, onceki, enKisa, gecme = 0., {}, 1e9, 0      # geçit burun gelmeden kaç sn önce kapandı
    t = 0.
    while t < sure:
        adim(h, dt, lambda d: int(t) % 40 < 6)        # tramvaya arada bir dolu kavşak
        k = gecitler(h)
        for s, dg in h.gecit:
            if dg in k: onceki.setdefault(dg, t); acik += dt / max(1, len(h.gecit))
            else: onceki.pop(dg, None)
            for tr in h.trenler:
                x = ileri(h, tr, s); x = x - h.L if h.kapali and x > h.L / 2 else x
                y = tr.uzak.get((dg, s)); tr.uzak[dg, s] = x
                if y is not None and y > 0 >= x and y - x < 20:
                    assert dg in k, "tren açık geçitten geçti"
                    gecme += 1; enKisa = min(enKisa, t - onceki[dg])
        if h.kapali:                                   # çakışma: her çiftin orta uzaklığı yarı boyların toplamından çok
            for i, a in enumerate(h.trenler):
                for b in h.trenler[:i]:
                    d = abs(a.c - b.c); d = min(d, h.L - d); assert d > a.yari + b.yari, "trenler çakıştı"
        t += dt
    print("  %-26s L %6.0f m  %d tren  %3d duruş  %2d sefer  geçit: %d geçiş, kapalı %%%.0f, en geç %.1f sn önce kapandı" %
          (ad, h.L, len(h.trenler), h.durus, h.sefer, gecme, 100 * acik / sure, enKisa if gecme else 0))
    assert h.durus or h.sefer or not h.durak
    return h

def denetle(hatlar):
    for i, v in enumerate(hatlar):
        h = Hat(v); ara = [b - a for a, b in zip(h.a, h.a[1:])]
        print("hat %d: tur %d %s, %d nokta (ara %.1f-%.1f m), %d durak, %d geçit, en dar kurp hızı %.1f m/sn" %
              (i, v["tur"], "döngü" if h.kapali else "açık", len(v["p"]), min(ara), max(ara), len(h.durak), len(h.gecit), min(h.vk)))
        for ad, l in (("durak", v["durak"]), ("geçit", v["gecit"])):
            for x in l:
                if not -1 <= x[0] <= h.L + 1: print("  UYARI: %s s %.1f hattın dışında (0..%.1f)" % (ad, x[0], h.L))
        if max(ara) > 15: print("  UYARI: nokta aralığı büyük (%.1f m)" % max(ara))

def ornek():
    def cember(r, cx, cz): n = int(2 * math.pi * r / 4); return [(cx + r * math.cos(2*math.pi*i/n), cz + r * math.sin(2*math.pi*i/n), 0.) for i in range(n)]
    duz = [(4. * i, 500 + 60 * math.sin(i / 90), 1.5) for i in range(500)]
    return [
        dict(tur=0, kapali=0, p=duz, durak=[(80., 25., 1), (1000., 15., 0)], gecit=[(600., 7), (1500., 8)]),   # terminal + açık uç
        dict(tur=0, kapali=0, p=duz, durak=[(1000., 15., 0)], gecit=[(400., 9)]),                                # iki ucu açık
        dict(tur=0, kapali=1, p=cember(900, 1000, 1000), durak=[(100., 20., 0), (3000., 20., 1)], gecit=[(200., 3), (4000., 4)]),
        dict(tur=1, kapali=1, p=cember(260, 900, 900), durak=[(i * 270., 12., 0) for i in range(6)], gecit=[(60. + i * 200, 20 + i) for i in range(8)]),
        dict(tur=1, kapali=0, p=duz[:200], durak=[(10., 15., 0), (400., 10., 0), (790., 15., 0)], gecit=[(200., 40), (415., 41)]),
    ]

if __name__ == "__main__":
    if len(sys.argv) > 1:
        v = ray_oku(sys.argv[1]); denetle(v)
        for i, h in enumerate(v): yurut(h, "hat %d" % i)
        if len(sys.argv) > 2:
            for x, z, yaw, tx, ty in yikama_oku(sys.argv[2]):
                kay = math.dist((x / 14, z / 14), (tx, ty))
                print("yıkama %.0f,%.0f m yaw %.2f kare %d,%d%s" % (x, z, yaw, tx, ty, "  UYARI: kare konumdan %.1f kare uzak (x, z metre mi?)" % kay if kay > 4 else ""))
        sys.exit()
    with tempfile.TemporaryDirectory() as d:
        r, y = os.path.join(d, "r"), os.path.join(d, "y")
        o = ornek(); ray_yaz(r, o); g = ray_oku(r)
        f32 = lambda v: struct.unpack("<f", struct.pack("<f", v))[0]
        for a, b in zip(o, g):
            assert (a["tur"], a["kapali"]) == (b["tur"], b["kapali"])
            assert [tuple(map(f32, p)) for p in a["p"]] == b["p"] and [(f32(s), f32(k), t) for s, k, t in a["durak"]] == b["durak"] and [(f32(s), n) for s, n in a["gecit"]] == b["gecit"]
        ham = open(r, "rb").read()
        for kotu in (ham[:-3], ham + b"\0", b"XXXX" + ham[4:], ham[:4] + struct.pack("<i", 1 << 30) + ham[8:]):
            open(r, "wb").write(kotu)
            try: ray_oku(r)
            except (ValueError, struct.error): continue
            raise SystemExit("bozuk dosya kabul edildi")
        l = [(835., 700., 1.5, 59, 50), (100., 20., 0., 7, 1)]; yikama_yaz(y, l); assert yikama_oku(y) == [(f32(a), f32(b), f32(c), e, k) for a, b, c, e, k in l]
        print("ikili düzen: gidiş-dönüş aynı, bozuk dosyalar reddedildi")
        for h, ad in zip(g, ("terminal + açık uç", "iki ucu açık", "ana hat döngüsü", "tramvay döngüsü", "tramvay mekiği")): yurut(h, ad)
