#!/usr/bin/env python3
"""
Kurye Tycoon — C4-1 yerleşim çekirdeği (C4_PLAN.md). Çevrimdışı; yalnız numpy + Pillow (shapely kullanılmaz).

Okur:  Resources/Sehir/plan.json   (değişmez: SehirPlani.Kimlik ve oyun mantığı aynı kalır)
Yazar: Resources/YeniSehir/yerlesim.json  (C# yalnız okur ve mesh kurar)
       Resources/YeniSehir/arsalar.json   (C4-2 arsalar ve bina yönü: c4_arsalar.py; --arsa-yok ile atlanır)
       Resources/YeniSehir/oyun.json      (C4-3 C#'ın okuduğu düz diziler: c4_oyun.py; arsalarla birlikte, --arsa-yok ile atlanır)
       YeniSehirTest/c4/*.png + denetim.txt (depoya girmez: önizleme ve denetim raporu; arsa_*.png arsa önizlemeleri)

Kullanım (repo kökünden, yani Assets/KuryeTycoon):
    python3 Tools/YeniSehir/c4_yerlesim.py            # yerlesim.json + önizlemeler
    python3 Tools/YeniSehir/c4_yerlesim.py --dogrulama 4000 --onizleme-yok
    python3 Tools/YeniSehir/c4_yerlesim.py --genis-kaldirim     # eski deneme: kaldırımlar kare ağına kadar genişler

Koordinatlar: kare birimi (1 kare = 10 m oyun birimi = 14 m görünür boy), x doğuya, y kuzeye; kare (x, y)'nin merkezi (x, y),
kare [x − 0,5, x + 0,5] aralığını kaplar (CityMap / SehirPlani ile aynı). Atölye hücresi: 1 kare = 5 hücre, kare (x, y)'nin merkez
hücresi (5x, 5y); hücre (i, j) karesi (round(i / 5), round(j / 5)) (C# Mathf.RoundToInt gibi yarımda çifte yuvarlar).

yerlesim.json şeması (surum 1; bütün uzunluklar kare biriminde, sayılar 3 ondalığa yuvarlı):
  surum, plan (SehirPlani.Kimlik: "surum:tohum:WxH"), W, H
  esleme      {"hucre_kare": 5, "kare_m": 14.0, "hucre_m": 2.8}
  siniflar    {"1".."4": {"ad", "tasit": taşıt yolu tam eni, "kaldirim": bir yanın kaldırım eni, "bordur_r": kavşak bordür yarıçapı,
               "ortak": 1 ise bordürsüz ortak yüzey (ara sokak / mews),
               "ileri": a → b yönünde sürüş şeritlerinin orta çizgiden sol ofsetleri (soldan akış; ilki en sol = kurye şeridi;
                        b → a yönü aynı değerlerin eksisi; mews [0]: tek ortak şerit), "park": park şeridi ofsetleri}}
  adlar       sokak adları listesi (kenar.ad bunun sırası; -1 adsız)
  dugumler    [[x, y, tur, derece, halka], ...]  tur: 0 çıkmaz (uç), 1 geçiş (iki kol), 2 T (üç kol), 3 dörtyol, 4 diğer (5+ kol)
              halka: 1 ise küçük halkanın (göbek benzeri) parçası; özel göbek geometrisi yok, sıradan kavşak gibi kurulur
  kenarlar    [{"a", "b": düğüm sırası, "s": sınıf 1–4, "ad", "c": plan.yollar sırası (-1: bağlantı yolu), "bag": 1 bağlantı yolu,
               "x": [...], "y": [...] (orta çizgi, a'dan b'ye; uçlar tam düğümde), "L": uzunluk,
               "t": [ta, tb] (a ve b ucunda kavşak çokgenine bırakılan boy; şerit [ta, L − tb] arasında),
               "kopru": [[s0, s1], ...] (orta çizgi boyunca su üstündeki aralıklar, köprü), "disarida": kare ızgarası dışındaki oran}]
  seritler    {"tasit": [[k, [x0, y0, x1, y1, ...]], ...]       kenar k'nin taşıt yolu çokgeni (kırpılmış, saat yönünün tersi)
               "kaldirim": [[k, yan, [...]], ...]            yan: +1 sol, −1 sağ (a'dan b'ye bakınca), 0 çıkmaz ucu kapağı
               "kavsak": [[d, [...]], ...]                   düğüm d'nin taşıt yolu çokgeni (yuvarlatılmış bordür köşeleriyle)
               "kavsak_kaldirim": [[d, [...]], ...]          kavşak köşesi kaldırımları (bordür kavsinden bina çizgisine)
               "dolgu": [[tur, [...]], ...]}                  kaplama dolgusu (döşeme): tur 0 kare merkezi / komşu kare arası,
                                                              1 FindPath + Yumusat yolculuğu. Varsayılan üretimde BOŞ (C4-2):
                                                              yalnız --dolgu-kare / --genis-kaldirim denemelerinde dolar
  isaretler   [{"tur", ...}, ...] yalnız konum (C4-5 çizer). k: kenar, s: kenar boyunca yay (kare), yan: +1 sol / −1 sağ,
              aci: yolun yönü (derece, +x'ten saat yönünün tersine), en / boy: kare.
              zebra {k, s, x, y, aci, en, boy, durma: [s, s] kesikli durma çizgileri, zikzak: [[s0, s1], [s2, s3]] iki bordür
                     boyunca zikzak bölgeleri, dokunsal: [[x, y], [x, y]] bordürdeki kabartmalı döşeme, neden: kavsak / cadde}
              yolver {k, s, x, y, aci, en, uc}  T kavşağında tali kolda çift kesikli "yol ver"
              sari_kutu {d, x, y}  büyük yolların dörtyolunda sarı taralı kutu (kavşak çokgeni d)
              cift_sari {k, yan, s: [s0, s1], d: orta çizgiye uzaklık}  eski şehir / çarşıda bordür boyunca çift sarı
              tek_sari {k, yan, s, d}  ara sokak (mews): ev cepheleri boyunca tek sarı;  oluk {k, s}  mews ortasında su oluğu
              ada {k, s, x, y, aci, boy, en, dokunsal}  uzun düz cadde / ana yol ortasında yaya sığınağı adası
  kopruler    [{k, ad, s: [s0, s1], tur, aciklik, aciklik_m, tabla, tabla_m, sinif, x, y, kareler: [[x, y], ...],
               ayaklar: [s, ...] (ara ayaklar), kuleler: [s, s] (asma köprüler)}]; kopru_turleri: tür → açıklama
  yetim       [[x, y], ...]  merkezi her çizgiden 0,75 kareden uzak yol kareleri (meydan halkası dahil çizgilere göre)
  baglanti_kare  bağlantı yolu kurulan kareler (yetim çekirdeği ve zinciri)
  oturt       {"menzil": YolOturt menzili (kare), "dizin": {"yaricap": 1,5, "bas": [W·H + 1], "k": [...]}}  kare (x, y) için
              yakın kenarlar k[bas[y·W + x] : bas[y·W + x + 1]] (kare merkezine 1,5 kareden yakın geçenler: karedeki her noktanın
              0,79 kare içindeki kenarları kesin listede). YolOturt: konumun karesinden aday kenarlar → orta çizgiye izdüşüm →
              hareket yönü kenarın yönüyle aynıysa +ileri, değilse −ileri ofset → şerit noktası.
  kapsama     denetim sayıları (kare merkezi, komşu arası, Yumusat kısa yolları, yolculuk örnekleri; yüzde)
Varsayılan dar kaldırım (Erman, 20.12): kaldırımlar sınıf tablosu eninde. Kaldırım dışında kalan yol kare merkezlerine (CityMap'in
açılı yol boyunca merdiven biçimli kareleri, 1 052 kare) eskiden birer kısa döşeme bağı gidiyordu; gerçek sokakta olmayan bu
çıkıntılar C4-2'de kalktı (--dolgu-kare eski davranışı geri getirir). Kare merkezlerinin hepsi bir sürüş şeridinin oturtma menzilinde
(kapsama.merkez_oturt), çoğu arsaların ön bahçesinde / avlusunda kalır. Komşu kare arası ve Yumusat kısa yolları da kaplanmaz:
kurye ve araç görüntüsü YolOturt ile şeride oturur (mantık aynı). --genis-kaldirim denemesinde kaldırım dış kenarı en çok 1 kare açılır ve
kavşak köşesi kaldırımı dışbükey zarfla büyür (bordür kavsi kirişinin altına biraz girebilir; taşıt yolu üstte).
Çokgenler düz [x0, y0, x1, y1, ...] listesidir; kapanış noktası tekrarlanmaz. Katman sırası: kaldırım < kavşak kaldırımı < dolgu <
taşıt yolu < kavşak (kaldırım çokgenleri taşıt yolunun altına girmez, yalnız kavşak köşelerinde bordür kavsi ile biter).
"""
import argparse, json, math, os, random, sys, time
from collections import defaultdict, deque

import numpy as np
from PIL import Image, ImageDraw

BURA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.normpath(os.path.join(BURA, "..", ".."))
PLAN = os.path.join(KOK, "Resources", "Sehir", "plan.json")
CIKTI = os.path.join(KOK, "Resources", "YeniSehir", "yerlesim.json")
ARSA_CIKTI = os.path.join(KOK, "Resources", "YeniSehir", "arsalar.json")
ONIZLEME = os.path.join(KOK, "YeniSehirTest", "c4")

KARE_M = 14.0                       # görünür kare boyu (m)
HUCRE = 5                           # kare başına Atölye hücresi
M = 1.0 / KARE_M                    # 1 m kaç kare

# Sınıf tablosu (C4_PLAN.md > Eşleme). tasit: taşıt yolu tam eni; kaldirim: bir yan; bordur_r: kavşak bordür yarıçapı
SINIF = {
    1: dict(ad="Ana", tasit=4 * 2.8 * M, kaldirim=1.4 * M, bordur_r=4.2 * M, ortak=0),
    2: dict(ad="Cadde", tasit=(2 * 2.8 + 2 * 1.4) * M, kaldirim=2.8 * M, bordur_r=4.2 * M, ortak=0),
    3: dict(ad="Sokak", tasit=2 * 2.8 * M, kaldirim=2.8 * M, bordur_r=2.8 * M, ortak=0),
    4: dict(ad="Ara", tasit=2.8 * M, kaldirim=0.7 * M, bordur_r=1.4 * M, ortak=1),
}
BAG_ESIK = 0.8                      # bundan uzak yetimler bağlantı yolu ister (yakınları kaldırım genişlemesi kaplar)
YETIM_ESIK = 0.75                   # yetim yol karesi: merkezi her çizgiden bu kadar uzak
UC_UZAK = 1.2                       # kare ağı aradaki boşluğu yol karesiyle bağlıyorsa bu kadar uzağa da bağlanır
UC_YAPISTIR = 0.6                   # çizgi ucu başka çizgiye bu kadar yakınsa ona bağlanır
DUGUM_BIRLESTIR = 0.45              # bu kadar yakın kavşak noktaları tek düğüm
KISA_KENAR = 0.6                    # iki kavşak arasındaki bundan kısa kenar büzülür (tek kavşak)
HALKA_CEVRE = 5.0                   # çevresi bundan kısa döngü "halka" (göbek benzeri) sayılır
RASTER = 20                         # kaplama denetimi: kare başına piksel
PAY = 3                             # raster kenar payı (kare)
YON = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # CityMap.Dirs: sol, sağ, aşağı, yukarı (BFS komşu sırası)


# ============================================================ yardımcı geometri
def uzunluklar(P):
    d = np.sqrt(((P[1:] - P[:-1]) ** 2).sum(1))
    return np.concatenate([[0.0], np.cumsum(d)])


def parca(P, s, s0, s1):
    """Çizginin [s0, s1] yay aralığı (uç noktalar ara değerli)."""
    s0, s1 = max(0.0, s0), min(s[-1], s1)
    if s1 <= s0 + 1e-9:
        p = nokta_s(P, s, s0)
        return np.array([p, p])
    i0 = np.searchsorted(s, s0, "right")
    i1 = np.searchsorted(s, s1, "left")
    ic = [nokta_s(P, s, s0)] + [P[k] for k in range(i0, i1)] + [nokta_s(P, s, s1)]
    Q = np.array(ic)
    keep = [0] + [k for k in range(1, len(Q)) if np.hypot(*(Q[k] - Q[k - 1])) > 1e-6]
    Q = Q[keep]
    if len(Q) < 2:
        Q = np.array([Q[0], Q[0]])
    return Q


def nokta_s(P, s, t):
    t = min(max(t, 0.0), s[-1])
    k = int(np.clip(np.searchsorted(s, t, "right") - 1, 0, len(P) - 2))
    L = s[k + 1] - s[k]
    a = 0.0 if L < 1e-12 else (t - s[k]) / L
    return P[k] + (P[k + 1] - P[k]) * a


def nokta_parca_uzak(p, A, B):
    """p'nin AB parçalarına uzaklığı, t ve izdüşüm (vektörlü)."""
    ab = B - A
    L2 = np.maximum((ab * ab).sum(1), 1e-12)
    t = np.clip(((p - A) * ab).sum(1) / L2, 0, 1)
    q = A + ab * t[:, None]
    return np.sqrt(((q - p) ** 2).sum(1)), t, q


def dik(u):
    return np.array([-u[1], u[0]])


def birim(v):
    n = math.hypot(v[0], v[1])
    return v / n if n > 1e-12 else np.array([1.0, 0.0])


def ofset(P, d):
    """Çizginin d kadar soluna (d < 0: sağına) paralel çizgi; köşelerde gönye (sınırlı), keskin köşede pah."""
    n = len(P)
    out = []
    for k in range(n):
        if k == 0:
            nn = dik(birim(P[1] - P[0]))
            out.append(P[0] + nn * d)
        elif k == n - 1:
            nn = dik(birim(P[-1] - P[-2]))
            out.append(P[-1] + nn * d)
        else:
            u0, u1 = birim(P[k] - P[k - 1]), birim(P[k + 1] - P[k])
            n0, n1 = dik(u0), dik(u1)
            m = n0 + n1
            mn = math.hypot(*m)
            cosy = mn / 2.0
            if mn < 1e-6 or cosy < 0.5:        # 120°'den keskin dönüş: pah
                out.append(P[k] + n0 * d)
                out.append(P[k] + n1 * d)
            else:
                out.append(P[k] + m / mn * (d / cosy))
    return np.array(out)


def serit_cokgen(P, d0, d1):
    """Çizginin solunda d0 … d1 arasındaki şerit (d0 < d1; negatif sağ). Saat yönünün tersi çokgen."""
    A = ofset(P, d0)
    B = ofset(P, d1)
    Q = np.concatenate([A, B[::-1]])
    if alan(Q) < 0:
        Q = Q[::-1]
    return Q


def alan(Q):
    x, y = Q[:, 0], Q[:, 1]
    return 0.5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())


def kesis_cizgi(p, u, q, v):
    """p + s u = q + r v çözümü (s, r); paralelse None."""
    M2 = np.array([[u[0], -v[0]], [u[1], -v[1]]])
    det = np.linalg.det(M2)
    if abs(det) < 1e-9:
        return None
    s, r = np.linalg.solve(M2, q - p)
    return s, r


def dis_bukey(P):
    """Dışbükey zarf (saat yönünün tersi)."""
    P = sorted(set(map(tuple, np.round(np.asarray(P), 6))))
    if len(P) < 3:
        return np.array(P)
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return np.array(lo[:-1] + hi[:-1])


def rdp(P, eps, gecerli):
    """Douglas–Peucker; gecerli(a, b) parçayı onaylamazsa bölmeye devam eder."""
    if len(P) <= 2:
        return P
    a, b = P[0], P[-1]
    ab = b - a
    L = math.hypot(*ab)
    if L < 1e-9:
        d = np.sqrt(((P - a) ** 2).sum(1))
    else:
        d = np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / L
    k = int(np.argmax(d))
    if d[k] <= eps and gecerli(a, b):
        return np.array([a, b])
    if k == 0 or k == len(P) - 1:
        k = len(P) // 2
    sol = rdp(P[: k + 1], eps, gecerli)
    sag = rdp(P[k:], eps, gecerli)
    return np.concatenate([sol[:-1], sag])


# ============================================================ plan
class Plan:
    def __init__(self, yol):
        p = json.load(open(yol, encoding="utf-8"))
        self.p = p
        self.W, self.H = p["W"], p["H"]
        self.kimlik = f'{p.get("surum", 0)}:{p.get("tohum", 0)}:{self.W}x{self.H}'
        kare = p["kare"]
        H, W = self.H, self.W
        self.harf = np.array([[kare[y][x] if x < len(kare[y]) else "." for x in range(W)] for y in range(H)])
        self.yol = np.isin(self.harf, ["Y", "K"])
        self.kopru = self.harf == "K"
        self.su = self.harf == "S"
        self.zone = np.array([[p["zone"][y][x] if x < len(p["zone"][y]) else "M" for x in range(W)] for y in range(H)])
        self.bolge = np.array([[int(p["bolge"][y][x]) if x < len(p["bolge"][y]) else 1 for x in range(W)] for y in range(H)])

    def yolmu(self, x, y):
        return 0 <= x < self.W and 0 <= y < self.H and bool(self.yol[y, x])


# ============================================================ yol çizgileri
class Cizgi:
    __slots__ = ("P", "s", "sinif", "ad", "kaynak", "bag")

    def __init__(self, P, sinif, ad, kaynak, bag=0):
        P = np.asarray(P, float)
        keep = [0] + [k for k in range(1, len(P)) if np.hypot(*(P[k] - P[k - 1])) > 1e-6]
        self.P = P[keep]
        self.s = uzunluklar(self.P) if len(self.P) >= 2 else np.array([0.0])
        self.sinif, self.ad, self.kaynak, self.bag = sinif, ad, kaynak, bag

    @property
    def L(self):
        return float(self.s[-1])


def plan_cizgileri(plan):
    out, atilan = [], 0
    for i, c in enumerate(plan.p["yollar"]):
        sinif = c.get("sinif", 0)
        if sinif not in SINIF:
            sinif = 1 if c.get("genis") else 3
        z = Cizgi(np.c_[c["x"], c["y"]], sinif, c.get("ad") or "", i)
        if len(z.P) < 2 or z.L < 0.05:
            atilan += 1           # tek noktalı işaret çizgileri (ör. meydan adı): yol değil
            continue
        out.append(z)
    return out, atilan


def parcalar_dizisi(cizgiler):
    A, B, C, K = [], [], [], []
    for ci, c in enumerate(cizgiler):
        for k in range(len(c.P) - 1):
            A.append(c.P[k]); B.append(c.P[k + 1]); C.append(ci); K.append(k)
    return np.array(A), np.array(B), np.array(C), np.array(K)


def cizgi_uzakligi(noktalar, cizgiler):
    A, B, _, _ = parcalar_dizisi(cizgiler)
    out = np.empty(len(noktalar))
    for i, p in enumerate(noktalar):
        out[i] = nokta_parca_uzak(p, A, B)[0].min()
    return out


def meydan_halkasi(plan):
    """Meydanın (plan.meydan) çevresinde kare halkası yol kareleriyse halka yolu (Clock Tower Square): plan çizgileri meydanın
    kenarında bitiyor, halkanın kendisi çizgi değil. Köşeleri pahlı kapalı çizgi (sokak sınıfı, bağlantı yolu) döner."""
    m = plan.p.get("meydan")
    if not m:
        return None
    cx, cy = m
    for r in (2, 3):
        halka = [(x, y) for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1) if max(abs(x - cx), abs(y - cy)) == r]
        if sum(1 for t in halka if plan.yolmu(*t)) >= 0.75 * len(halka):
            p = 0.6
            P = [(cx - r + p, cy - r), (cx + r - p, cy - r), (cx + r, cy - r + p), (cx + r, cy + r - p),
                 (cx + r - p, cy + r), (cx - r + p, cy + r), (cx - r, cy + r - p), (cx - r, cy - r + p), (cx - r + p, cy - r)]
            return Cizgi(P, 3, "", -1, bag=1)
    return None


# ============================================================ yetim kareler → bağlantı yolları
def baglanti_yollari(plan, cizgiler):
    ys, xs = np.nonzero(plan.yol)
    merk = np.c_[xs, ys].astype(float)
    uz = cizgi_uzakligi(merk, cizgiler)
    yetim = {(int(x), int(y)) for (x, y), d in zip(merk, uz) if d > YETIM_ESIK}
    uzak = {(int(x), int(y)): float(d) for (x, y), d in zip(merk, uz)}
    # Çizginin merdiven kenarındaki yetimler (≤ BAG_ESIK) kaldırım genişlemesiyle kaplanır; daha uzak olanlar (çekirdek) bağlantı
    # yolu ister. Çekirdekten 0,5'ten uzak komşu kareler boyunca büyütülür: bağlantı yolu kesintisiz bir zincir olur.
    cekirdek = [t for t in yetim if uzak[t] > BAG_ESIK]
    kume = set(cekirdek)
    q = deque(cekirdek)
    while q:
        x, y = q.popleft()
        for dx, dy in YON:
            n = (x + dx, y + dy)
            if n in uzak and n not in kume and uzak[n] > 0.5:
                kume.add(n); q.append(n)
    def yolda(a, b):
        """a–b doğru parçası baştan sona yol karelerinin üstünde mi (DuzGecer gibi, 0,1 adımla)?"""
        L = math.hypot(*(b - a))
        n = max(1, int(math.ceil(L / 0.1)))
        for i in range(n + 1):
            q = a + (b - a) * (i / n)
            if not plan.yolmu(int(np.rint(q[0])), int(np.rint(q[1]))):
                return False
        return True

    # Yetim karelerin ve onlara komşu (yetim olmayan) yol karelerinin grafı: yalnız en az bir ucu yetim olan komşuluklar
    # Her küme bileşeninde bir ağaç: kökten bütün çekirdek karelere ve çapalara (dışarıdaki yola değen kare öbeklerinin çizgiye en
    # yakın karesi) en kısa yollar. Kare öbeklerinde küçük halkalar oluşmasın; büyük halkalar (meydan çevresi) korunur.
    kom = defaultdict(set)
    temsil = set()
    gor_b = set()
    for t0 in sorted(kume):
        if t0 in gor_b:
            continue
        bil = []
        q = deque([t0]); gor_b.add(t0)
        while q:
            t = q.popleft(); bil.append(t)
            for dx, dy in YON:
                n = (t[0] + dx, t[1] + dy)
                if n in kume and n not in gor_b:
                    gor_b.add(n); q.append(n)
        bset = set(bil)
        capa = [t for t in bil if any(plan.yolmu(t[0] + dx, t[1] + dy) and (t[0] + dx, t[1] + dy) not in kume for dx, dy in YON)]
        # bitişik çapalar tek öbek: çizgiye en yakın karesi temsilci
        cset, gor_c, rep = set(capa), set(), []
        for c0 in capa:
            if c0 in gor_c:
                continue
            ob = []; q = deque([c0]); gor_c.add(c0)
            while q:
                t = q.popleft(); ob.append(t)
                for dx, dy in YON:
                    n = (t[0] + dx, t[1] + dy)
                    if n in cset and n not in gor_c:
                        gor_c.add(n); q.append(n)
            rep.append(min(ob, key=lambda t: (uzak[t], t)))
        hedef = rep + [t for t in bil if uzak[t] > BAG_ESIK]
        kok = rep[0] if rep else bil[0]
        onc = {kok: None}; der = {kok: 0}; q = deque([kok])
        while q:
            t = q.popleft()
            for dx, dy in YON:
                n = (t[0] + dx, t[1] + dy)
                if n in bset and n not in onc:
                    onc[n] = t; der[n] = der[t] + 1; q.append(n)
        agac = set()
        for h in hedef:
            v = h
            while v in onc and onc[v] is not None:
                agac.add((min(v, onc[v]), max(v, onc[v]))); v = onc[v]
        dug_k = {u for e in agac for u in e} | {kok}
        def agac_uzak(u, v):
            yu, yv = [u], [v]
            while yu[-1] is not None: yu.append(onc[yu[-1]])
            while yv[-1] is not None: yv.append(onc[yv[-1]])
            su_ = {t: i for i, t in enumerate(yu)}
            for j, t in enumerate(yv):
                if t in su_:
                    return su_[t] + j
            return 1 << 30
        for u in dug_k:
            for dx, dy in YON:
                v = (u[0] + dx, u[1] + dy)
                if v in dug_k and u < v and (u, v) not in agac and agac_uzak(u, v) > 8:
                    agac.add((u, v))
        for u, v in agac:
            kom[u].add(v); kom[v].add(u)
        temsil |= set(rep)
        if len(bil) == 1 and not agac:
            kom[bil[0]]                      # tek kare: bağlantısız kalır (kaldırım / dolgu kaplar)
    # Zincirler: derecesi 2 olmayan karelerde ya da çapa temsilcilerinde kırılır
    def dugum(t):
        return t in temsil or len(kom[t]) != 2
    gorulen = set()
    zincirler = []
    for t in list(kom):
        if not dugum(t):
            continue
        for n in kom[t]:
            e = (min(t, n), max(t, n))
            if e in gorulen:
                continue
            z = [t, n]; gorulen.add(e)
            onc, cur = t, n
            while not dugum(cur):
                nx = [m for m in kom[cur] if m != onc][0]
                e = (min(cur, nx), max(cur, nx))
                if e in gorulen:
                    break
                gorulen.add(e); z.append(nx); onc, cur = cur, nx
            zincirler.append(z)
    # Halka biçimli yetim kümeleri (hiç düğüm yok)
    for t in kume:
        for n in kom[t]:
            e = (min(t, n), max(t, n))
            if e in gorulen:
                continue
            z = [t, n]; gorulen.add(e); onc, cur = t, n
            while cur != t:
                nx = [m for m in kom[cur] if m != onc]
                if not nx:
                    break
                nx = nx[0]
                e = (min(cur, nx), max(cur, nx))
                if e in gorulen:
                    break
                gorulen.add(e); z.append(nx); onc, cur = cur, nx
            zincirler.append(z)

    A, B, C, _ = parcalar_dizisi(cizgiler)
    yeni = []
    for z in zincirler:
        P = np.array(z, float)
        # Yetim olmayan uç kare: zinciri en yakın plan çizgisine kadar uzat (orada T kavşağı olur)
        uclar = []
        for uc in (0, -1):
            t = z[uc]
            if t not in temsil:
                uclar.append(None); continue
            d, _, q = nokta_parca_uzak(P[uc], A, B)
            sec = None
            for k in np.argsort(d)[:8]:
                if d[k] <= 1.0 or (d[k] <= 1.8 and yolda(P[uc], q[k])):
                    sec = q[k]; break
            uclar.append(sec)
        Z = np.array(z, float)

        def yakin(a, b, Z=Z):
            """a–b parçası zincirin karelerinden ayrılmasın (her örnek bir zincir karesinin merkezine 0,72'den yakın)."""
            L = math.hypot(*(b - a))
            n = max(1, int(math.ceil(L / 0.1)))
            q = a + (b - a) * (np.arange(n + 1)[:, None] / n)
            d = np.sqrt(((q[:, None, :] - Z[None]) ** 2).sum(2)).min(1)
            return bool((d <= 0.72).all())
        P = rdp(P, 0.75, yakin)
        if uclar[0] is not None:
            P = np.concatenate([[uclar[0]], P[1:]]) if np.hypot(*(P[0] - uclar[0])) < 0.05 else np.concatenate([[uclar[0]], P])
        if uclar[1] is not None:
            P = np.concatenate([P[:-1], [uclar[1]]]) if np.hypot(*(P[-1] - uclar[1])) < 0.05 else np.concatenate([P, [uclar[1]]])
        yeni.append(Cizgi(P, 3, "", -1, bag=1))
    return yeni, sorted(yetim), uzak, sorted(kume)


# ============================================================ yol grafiği
class BirlesimKumesi:
    def __init__(self):
        self.p = {}

    def bul(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def birlestir(self, a, b):
        a, b = self.bul(a), self.bul(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)


def graf_kur(cizgiler, yolda=None):
    """Düğümler: çizgi uçları, kesişimler, başka çizgiye değen uçlar (T). Kenarlar: düğümler arası çizgi parçaları."""
    A, B, C, K = parcalar_dizisi(cizgiler)
    S = np.array([cizgiler[c].s[k] for c, k in zip(C, K)])
    noktalar = []                   # (çizgi, yay s, konum, tür)  tür: 0 uç, 1 kesişim, 2 yapışan uç, 3 yapışılan iç nokta
    # 1) uçlar ve yapıştırma: uç başka bir çizgiye yakınsa o çizgide iç nokta oluştur, ucu oraya taşı
    for ci, c in enumerate(cizgiler):
        for uc in (0, 1):
            p = c.P[0] if uc == 0 else c.P[-1]
            d, t, q = nokta_parca_uzak(p, A, B)
            d = d.copy()
            d[C == ci] = 1e9
            # aynı çizginin uzak parçalarına da yapışabilir (kendi üstüne kıvrılan çizgi)
            own = np.nonzero(C == ci)[0]
            for j in own:
                sj = S[j] + t[j] * math.hypot(*(B[j] - A[j]))
                if abs(sj - (0.0 if uc == 0 else c.L)) > 2.0:
                    d[j] = nokta_parca_uzak(p, A[j:j + 1], B[j:j + 1])[0][0]
            j = int(np.argmin(d))
            s_uc = 0.0 if uc == 0 else c.L
            if d[j] > UC_YAPISTIR and yolda is not None:
                # biraz daha uzaktaki çizgi: aradaki doğru yol karelerinin üstündeyse (kare ağında bağlıysa) yine bağlan
                for j2 in np.argsort(d)[:6]:
                    if d[j2] > UC_UZAK:
                        break
                    if yolda(p, q[j2]):
                        j = int(j2)
                        break
            if d[j] <= UC_YAPISTIR or (yolda is not None and d[j] <= UC_UZAK and yolda(p, q[j])):
                q_ = q[j]
                hedef = C[j]
                s_h = S[j] + t[j] * math.hypot(*(B[j] - A[j]))
                noktalar.append((ci, s_uc, q_, 2))
                noktalar.append((hedef, s_h, q_, 3))
            else:
                noktalar.append((ci, s_uc, p, 0))
    # 2) gerçek kesişimler (farklı çizgiler ya da aynı çizginin komşu olmayan parçaları)
    n = len(A)
    for i in range(n):
        a, b = A[i], B[i]
        r = b - a
        s_ = B[i + 1:] - A[i + 1:]
        qa = A[i + 1:] - a
        den = r[0] * s_[:, 1] - r[1] * s_[:, 0]
        ok = np.abs(den) > 1e-12
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (qa[:, 0] * s_[:, 1] - qa[:, 1] * s_[:, 0]) / den
            u = (qa[:, 0] * r[1] - qa[:, 1] * r[0]) / den
        m = ok & (t > 1e-6) & (t < 1 - 1e-6) & (u > 1e-6) & (u < 1 - 1e-6)
        for jj in np.nonzero(m)[0]:
            j = i + 1 + jj
            if C[j] == C[i] and abs(K[j] - K[i]) <= 1:
                continue
            p = a + r * t[jj]
            Li = math.hypot(*r); Lj = math.hypot(*s_[jj])
            noktalar.append((C[i], S[i] + t[jj] * Li, p, 1))
            noktalar.append((C[j], S[j] + u[jj] * Lj, p, 1))
    # 3) yakın noktaları tek düğümde topla
    P = np.array([q for (_, _, q, _) in noktalar])
    bk = BirlesimKumesi()
    hucre = defaultdict(list)
    for i, p in enumerate(P):
        hucre[(int(p[0] // DUGUM_BIRLESTIR), int(p[1] // DUGUM_BIRLESTIR))].append(i)
    for (hx, hy), l in hucre.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in hucre.get((hx + dx, hy + dy), []):
                    for i in l:
                        if i < j and np.hypot(*(P[i] - P[j])) <= DUGUM_BIRLESTIR:
                            bk.birlestir(i, j)
    kok = {}
    dugum_P = []
    nokta_dugum = []
    gruplar = defaultdict(list)
    for i in range(len(P)):
        gruplar[bk.bul(i)].append(i)
    for r, l in gruplar.items():
        # konum: kesişim / yapışma noktaları uçlardan önce gelir (yol ucu kavşağa oturur)
        oncelik = [i for i in l if noktalar[i][3] != 0] or l
        kok[r] = len(dugum_P)
        dugum_P.append(P[oncelik].mean(0))
    for i in range(len(P)):
        nokta_dugum.append(kok[bk.bul(i)])
    # 4) her çizgiyi düğümlerinde böl
    kenarlar = []
    cizgi_nokta = defaultdict(list)
    for i, (ci, s, q, tur) in enumerate(noktalar):
        cizgi_nokta[ci].append((s, nokta_dugum[i]))
    for ci, l in cizgi_nokta.items():
        c = cizgiler[ci]
        l.sort()
        # aynı düğüme düşen ardışık noktaları tekle
        tek = []
        for s, d in l:
            if tek and tek[-1][1] == d:
                tek[-1] = ((tek[-1][0] + s) / 2, d) if abs(s - tek[-1][0]) < 1.0 else (s, d)
                continue
            tek.append((s, d))
        for (s0, d0), (s1, d1) in zip(tek, tek[1:]):
            if s1 - s0 < 1e-6:
                if d0 == d1:
                    continue
                Q = np.array([dugum_P[d0], dugum_P[d1]])     # uç başka çizginin ucuna yapıştı: kısa bağ
            else:
                Q = parca(c.P, c.s, s0, s1)
            Q[0] = dugum_P[d0]
            Q[-1] = dugum_P[d1]
            if d0 == d1 and uzunluklar(Q)[-1] < 1.0:
                continue
            kenarlar.append(dict(a=d0, b=d1, P=Q, sinif=c.sinif, ad=c.ad, kaynak=c.kaynak, bag=c.bag))
    return [np.array(p) for p in dugum_P], kenarlar


def graf_temizle(dugum, kenar):
    """Kısa kenarları büz (yakın kavşaklar tek kavşak), aynı sınıftan iki kollu düğümlerde kenarları birleştir."""
    degisti = True
    while degisti:
        degisti = False
        der = defaultdict(int)
        for e in kenar:
            der[e["a"]] += 1; der[e["b"]] += 1
        for k, e in enumerate(kenar):
            L = uzunluklar(e["P"])[-1]
            if e["a"] != e["b"] and L < KISA_KENAR and der[e["a"]] >= 2 and der[e["b"]] >= 2:
                a, b = e["a"], e["b"]
                yeni = (dugum[a] * der[a] + dugum[b] * der[b]) / (der[a] + der[b])
                dugum[a] = yeni
                del kenar[k]
                for f in kenar:
                    if f["a"] == b: f["a"] = a
                    if f["b"] == b: f["b"] = a
                for f in kenar:
                    if f["a"] == a: f["P"][0] = dugum[a]
                    if f["b"] == a: f["P"][-1] = dugum[a]
                degisti = True
                break
    # aynı iki düğüm arasındaki eş kenarlar (iki çizgi üst üste): kısa olanı at
    gor = {}
    tut = []
    for e in kenar:
        L = uzunluklar(e["P"])[-1]
        anahtar = (min(e["a"], e["b"]), max(e["a"], e["b"]))
        if anahtar in gor and e["a"] != e["b"]:
            f = gor[anahtar]
            Lf = uzunluklar(f["P"])[-1]
            if abs(L - Lf) < 0.25 * max(L, Lf) + 0.3:
                if e["sinif"] < f["sinif"]:
                    f["sinif"] = e["sinif"]
                continue
        gor[anahtar] = e
        tut.append(e)
    kenar[:] = tut
    # iki kollu düğümlerde aynı sınıf ve aynı ad: tek kenar
    degisti = True
    while degisti:
        degisti = False
        bag = defaultdict(list)
        for k, e in enumerate(kenar):
            bag[e["a"]].append(k); bag[e["b"]].append(k)
        for d, l in bag.items():
            if len(l) != 2 or l[0] == l[1]:
                continue
            e, f = kenar[l[0]], kenar[l[1]]
            if e["sinif"] != f["sinif"] or e["bag"] != f["bag"]:
                continue
            Pe = e["P"] if e["b"] == d else e["P"][::-1]
            Pf = f["P"] if f["a"] == d else f["P"][::-1]
            ue, uf = birim(Pe[-1] - Pe[-2]), birim(Pf[1] - Pf[0])
            if float(ue @ uf) < math.cos(math.radians(50)):
                continue           # keskin dirsek: düğüm kalsın (kavşak çokgeni köşeyi temiz kurar)
            ea = e["a"] if e["b"] == d else e["b"]
            fb = f["b"] if f["a"] == d else f["a"]
            if ea == d or fb == d:
                continue
            P = np.concatenate([Pe, Pf[1:]])
            ad = e["ad"] if e["ad"] == f["ad"] else (e["ad"] or f["ad"])
            kaynak = e["kaynak"] if uzunluklar(e["P"])[-1] >= uzunluklar(f["P"])[-1] else f["kaynak"]
            yeni = dict(a=ea, b=fb, P=P, sinif=e["sinif"], ad=ad, kaynak=kaynak, bag=e["bag"])
            for k in sorted(l, reverse=True):
                del kenar[k]
            kenar.append(yeni)
            degisti = True
            break
    # kullanılmayan düğümleri at, yeniden numarala
    kul = sorted({e["a"] for e in kenar} | {e["b"] for e in kenar})
    yeni_no = {d: i for i, d in enumerate(kul)}
    dugum2 = [dugum[d] for d in kul]
    for e in kenar:
        e["a"], e["b"] = yeni_no[e["a"]], yeni_no[e["b"]]
    return dugum2, kenar


def cikmaz_bagla(dugum, kenar, yolda, menzil=1.7):
    """Çıkmaz uç, kare ağında yol kareleriyle bağlı olduğu yakın bir düğüme ya da kenara kısa bir bağla bağlanır (ör. büyük
    parkın çevresindeki halka: plan çizgisi ile bağlantı yolu arasında kalan boşluk). Bağlanan uç sayısı döner."""
    say = 0
    for _ in range(3):
        der = defaultdict(list)
        for k, e in enumerate(kenar):
            der[e["a"]].append(k); der[e["b"]].append(k)
        cik = [d for d, l in der.items() if len(l) == 1]
        degisti = False
        for d in cik:
            if len(der[d]) != 1:
                continue
            k0 = der[d][0]
            e0 = kenar[k0]
            komsu = e0["b"] if e0["a"] == d else e0["a"]
            O = dugum[d]
            ic = e0["P"][1] if e0["a"] == d else e0["P"][-2]
            u = birim(O - ic)
            en, hedef = menzil, None
            # 1) düğümler
            for j in der:
                if j == d or j == komsu:
                    continue
                v = dugum[j] - O
                L = math.hypot(*v)
                if L < en and float(v @ u) > -0.2 * L and yolda(O, dugum[j]):
                    en, hedef = L, ("d", j)
            # 2) kenarların iç noktaları (uçlardan 0,3'ten uzak)
            for k, e in enumerate(kenar):
                if k == k0:
                    continue
                P = e["P"]; ss = uzunluklar(P)
                dd, t, q = nokta_parca_uzak(O, P[:-1], P[1:])
                i = int(np.argmin(dd))
                sg = ss[i] + t[i] * (ss[i + 1] - ss[i])
                if dd[i] + 0.05 < en and 0.3 < sg < ss[-1] - 0.3 and float((q[i] - O) @ u) > -0.2 * dd[i] and yolda(O, q[i]):
                    en, hedef = dd[i] + 0.05, ("k", k, sg, q[i])
            if hedef is None:
                continue
            if hedef[0] == "k":
                _, k, sg, q = hedef
                e = kenar[k]; ss = uzunluklar(e["P"])
                yeni = len(dugum); dugum.append(np.array(q))
                P1 = parca(e["P"], ss, 0, sg); P1[-1] = q
                P2 = parca(e["P"], ss, sg, ss[-1]); P2[0] = q
                kenar[k] = dict(e, b=yeni, P=P1)
                kenar.append(dict(e, a=yeni, b=e["b"], P=P2))
                j = yeni
            else:
                j = hedef[1]
            kenar.append(dict(a=d, b=j, P=np.array([O, dugum[j]]), sinif=e0["sinif"], ad=e0["ad"], kaynak=-1, bag=1))
            say += 1
            degisti = True
            break
        if not degisti:
            break
    return say


def cikmaz_uzat(plan, dugum, kenar):
    """Çıkmaz uçta yol kareleri çizginin ucundan öteye uzanıyorsa (merdivenin son karesi) ucu o karelerin merkezine kadar uzatır
    (en çok 1 kare). Uzatılan uç sayısı döner."""
    der = defaultdict(list)
    for k, e in enumerate(kenar):
        der[e["a"]].append((k, 0)); der[e["b"]].append((k, 1))
    say = 0
    for d, l in der.items():
        if len(l) != 1:
            continue
        k, uc = l[0]
        e = kenar[k]
        P = e["P"]
        O = dugum[d]
        ic = P[1] if uc == 0 else P[-2]
        u = birim(O - ic)                      # uçtan dışarı
        en = 0.0
        x0, y0 = int(np.rint(O[0])), int(np.rint(O[1]))
        for x in range(x0 - 2, x0 + 3):
            for y in range(y0 - 2, y0 + 3):
                if not plan.yolmu(x, y):
                    continue
                v = np.array([x, y], float) - O
                ileri = float(v @ u)
                yan = abs(float(v @ dik(u)))
                if ileri > en and yan <= 0.6:
                    en = ileri
        en = min(en, 1.0)
        if en > 0.05:
            yeni = O + u * en
            dugum[d] = yeni
            if uc == 0:
                e["P"] = np.concatenate([[yeni], P[1:]]) if np.hypot(*(P[1] - P[0])) > 1e-6 else P
                e["P"][0] = yeni
            else:
                e["P"] = P.copy(); e["P"][-1] = yeni
            say += 1
    return say


def halkalar(dugum, kenar):
    """Çevresi HALKA_CEVRE'den kısa döngülerdeki düğümler (göbek benzeri halkalar)."""
    kom = defaultdict(list)
    for k, e in enumerate(kenar):
        L = uzunluklar(e["P"])[-1]
        kom[e["a"]].append((e["b"], L, k)); kom[e["b"]].append((e["a"], L, k))
    halka = set()
    for k, e in enumerate(kenar):
        L0 = uzunluklar(e["P"])[-1]
        if L0 > HALKA_CEVRE / 2:
            continue
        if e["a"] == e["b"]:
            halka.add(e["a"]); continue
        # e'siz en kısa a → b yolu (Dijkstra, sınırlı)
        import heapq
        en = {e["a"]: 0.0}; onc = {}
        h = [(0.0, e["a"])]
        while h:
            d, u = heapq.heappop(h)
            if u == e["b"] or d > HALKA_CEVRE - L0:
                break
            if d > en.get(u, 1e9):
                continue
            for v, L, kk in kom[u]:
                if kk == k:
                    continue
                nd = d + L
                if nd < en.get(v, 1e9):
                    en[v] = nd; onc[v] = u; heapq.heappush(h, (nd, v))
        if e["b"] in en and en[e["b"]] + L0 <= HALKA_CEVRE:
            v = e["b"]
            halka.add(v)
            while v != e["a"]:
                v = onc[v]; halka.add(v)
    return halka


# ============================================================ şeritler ve kavşaklar
def yari(s):
    c = SINIF[s]
    return c["tasit"] / 2.0, c["kaldirim"]


def seritleri_kur(dugum, kenar):
    kollar = defaultdict(list)       # düğüm → [(açı, kenar, uç(0 a / 1 b), u, c, f, sinif)]
    for k, e in enumerate(kenar):
        P = e["P"]; s = uzunluklar(P); L = s[-1]
        e["L"] = L
        e["t"] = [0.0, 0.0]
        for uc in (0, 1):
            d = e["a"] if uc == 0 else e["b"]
            olc = min(0.6, L / 2)
            q = nokta_s(P, s, olc if uc == 0 else L - olc)
            u = birim(q - dugum[d])
            c, f = yari(e["sinif"])
            kollar[d].append([math.atan2(u[1], u[0]), k, uc, u, c, f, e["sinif"]])
    kavsak, kavsak_kal, kapak = [], [], []
    tur = {}
    for d, l in kollar.items():
        l.sort(key=lambda a: a[0])
        n = len(l)
        tur[d] = 0 if n == 1 else 1 if n == 2 else 2 if n == 3 else 3 if n == 4 else 4
        O = dugum[d]
        if n == 1:
            continue
        # köşeler: her ardışık kol çifti (i, j = i + 1, saat yönünün tersine)
        kose = []
        t = [0.02] * n
        for i in range(n):
            j = (i + 1) % n
            ai, ki, ui_, ui, ci, fi, si = l[i][0], l[i][1], l[i][2], l[i][3], l[i][4], l[i][5], l[i][6]
            aj, uj, cj, fj, sj = l[j][0], l[j][3], l[j][4], l[j][5], l[j][6]
            th = (aj - ai) % (2 * math.pi)
            if n == 2 and th < 1e-9:
                th = 2 * math.pi
            R = SINIF[min(si, sj)]["bordur_r"]
            if th < math.radians(160):
                r = kesis_cizgi(ci * dik(ui), ui, -cj * dik(uj), uj)
                if r is None:
                    kose.append(None); continue
                sX, rX = r
                X = ci * dik(ui) + sX * ui
                tau = R / math.tan(th / 2)
                tau = min(tau, 1.2)
                Ti, Tj = X + tau * ui, X + tau * uj
                # yay: merkez açıortayda
                bis = birim(ui + uj)
                Cm = X + bis * (R / math.sin(th / 2))
                a0 = math.atan2(*(Ti - Cm)[::-1]); a1 = math.atan2(*(Tj - Cm)[::-1])
                # kısa yön (merkezden bakınca yay, iç köşeden geçer)
                da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
                m = max(2, int(abs(da) / math.radians(15)))
                yay = [Cm + R * np.array([math.cos(a0 + da * q / m), math.sin(a0 + da * q / m)]) for q in range(m + 1)]
                # dış (bina çizgisi) köşesi
                r2 = kesis_cizgi((ci + fi) * dik(ui), ui, -(cj + fj) * dik(uj), uj)
                Xo = None
                if r2 is not None:
                    Xo = (ci + fi) * dik(ui) + r2[0] * ui
                    if math.hypot(*Xo) > 2.5:
                        Xo = None
                t[i] = max(t[i], sX + tau)
                t[j] = max(t[j], rX + tau)
                kose.append(dict(yay=yay, Xo=Xo, si=sX + tau, sj=rX + tau))
            else:
                kose.append(None)
        # kırpma: kenarın iki ucu toplamı boyunu aşmasın
        for i in range(n):
            k, uc = l[i][1], l[i][2]
            kenar[k]["t"][uc] = max(kenar[k]["t"][uc], min(t[i], 2.5))
        kavsak.append((d, O, l, kose))
    # kenar boyunu aşan kırpmaları ölçekle
    for e in kenar:
        ta, tb = e["t"]
        lim = e["L"] * 0.98
        if ta + tb > lim:
            k_ = lim / (ta + tb)
            e["t"] = [ta * k_, tb * k_]
    # kavşak çokgenleri (kırpmalar kesinleşince)
    kv, kk = [], []
    koseler = {}
    for d, O, l, kose in kavsak:
        n = len(l)
        tt = [kenar[a[1]]["t"][a[2]] for a in l]
        poly = []
        koseler[d] = []
        for i in range(n):
            j = (i + 1) % n
            ui, ci, fi = l[i][3], l[i][4], l[i][5]
            uj, cj, fj = l[j][3], l[j][4], l[j][5]
            Ri = O + tt[i] * ui - ci * dik(ui)
            Li = O + tt[i] * ui + ci * dik(ui)
            poly += [Ri, Li]
            Lo = O + tt[i] * ui + (ci + fi) * dik(ui)
            Rj = O + tt[j] * uj - cj * dik(uj)
            Roj = O + tt[j] * uj - (cj + fj) * dik(uj)
            kz = kose[i]
            if kz is not None and kz["si"] <= tt[i] + 1e-6 and kz["sj"] <= tt[j] + 1e-6:
                yay = [O + p for p in kz["yay"]]
                poly += yay
                # köşe kaldırımı: Li → Lo → (Xo) → Roj → Rj → yay (ters)
                kp = [Li, Lo] + ([O + kz["Xo"]] if kz["Xo"] is not None else []) + [Roj, Rj] + yay[::-1]
            else:
                kp = [Li, Lo, Roj, Rj]
            xo_ok = kz is not None and kz["Xo"] is not None and kz["si"] <= tt[i] + 1e-6 and kz["sj"] <= tt[j] + 1e-6
            # C4-2 (arsalar): köşenin iki kolu (kenar, uç 0 a / 1 b) ve bina çizgisi köşesi (Xo, mutlak; yoksa None)
            koseler[d].append(dict(a0=l[i][0], a1=l[j][0], dis=[Lo] + ([O + kz["Xo"]] if xo_ok else []) + [Roj],
                                   ki=l[i][1], uci=l[i][2], kj=l[j][1], ucj=l[j][2], xo=(O + kz["Xo"]) if xo_ok else None))
            Q = np.array(kp)
            if abs(alan(Q)) > 1e-5:
                kk.append((d, Q if alan(Q) > 0 else Q[::-1]))
        Q = np.array(poly)
        if abs(alan(Q)) > 1e-5:
            kv.append((d, Q if alan(Q) > 0 else Q[::-1]))
    tasit, kaldirim = kenar_seritleri(kenar, {})
    kapak = []
    # çıkmaz uçları: kaldırım kapağı (yarım halka gibi düz kapak)
    for d, l in kollar.items():
        if len(l) != 1:
            continue
        _, k, uc, u, c, f, sn = l[0]
        if f < 1e-4:
            continue
        O = dugum[d]
        nn = dik(u)
        Q = np.array([O - nn * (c + f), O + nn * (c + f), O + nn * (c + f) - u * f, O - nn * (c + f) - u * f])
        kapak.append((k, 0, Q if alan(Q) > 0 else Q[::-1]))
    return tur, tasit, kaldirim, kv, kk, kapak, koseler


GENIS_MAX = 1.0                     # kaldırım en çok bu kadar genişler (kare); daha uzağı dolgu
EGIM = 0.5                          # genişlemenin boyuna eğimi (1 kare boyunca 0,5 kare): yumuşak cep, basamak yok


def ornekli(P, s, s0, s1, adim=0.2):
    """[s0, s1] aralığında eşit aralıklı noktalar ve birim normaller (köşeler 0,1 karelik yayla yumuşar)."""
    n = max(2, int(math.ceil((s1 - s0) / adim)) + 1)
    ts = np.linspace(s0, s1, n)
    Q = np.array([nokta_s(P, s, t) for t in ts])
    N = []
    for t in ts:
        u = birim(nokta_s(P, s, t + 0.1) - nokta_s(P, s, t - 0.1))
        N.append(dik(u))
    return ts, Q, np.array(N)


def kenar_seritleri(kenar, ihtiyac):
    """Taşıt yolu ve iki yan kaldırım. ihtiyac[(k, yan)] = [(s, gereken dış en), ...]: kaldırım orada genişler."""
    tasit, kaldirim = [], []
    for k, e in enumerate(kenar):
        P = e["P"]; s = uzunluklar(P)
        ta, tb = e["t"]
        s0, s1 = ta, e["L"] - tb
        if s1 - s0 < 1e-4:
            continue
        c, f = yari(e["sinif"])
        duz = len(P) == 2
        genis = {yan: ihtiyac.get((k, yan)) for yan in (1, -1)}
        if duz and not genis[1] and not genis[-1]:
            Q = parca(P, s, s0, s1)
            tasit.append((k, serit_cokgen(Q, -c, c)))
            if f > 1e-4:
                kaldirim.append((k, 1, serit_cokgen(Q, c, c + f)))
                kaldirim.append((k, -1, serit_cokgen(Q, -c - f, -c)))
            continue
        ts, Q, N = ornekli(P, s, s0, s1)
        if duz:
            tasit.append((k, serit_cokgen(parca(P, s, s0, s1), -c, c)))
        else:
            Tq = np.concatenate([Q - N * c, (Q + N * c)[::-1]])
            tasit.append((k, Tq if alan(Tq) > 0 else Tq[::-1]))
        for yan in (1, -1):
            w = np.full(len(ts), c + f)
            if genis[yan]:
                for sg, ng in genis[yan]:
                    w = np.maximum(w, ng - EGIM * np.maximum(0.0, np.abs(ts - sg) - 0.1))
                w = np.minimum(w, c + f + GENIS_MAX)
            if w.max() < 1e-4 + c:
                continue
            ic = Q + N * (yan * c)
            dis = Q + N * (yan * w[:, None])
            Kq = np.concatenate([ic, dis[::-1]])
            kaldirim.append((k, yan, Kq if alan(Kq) > 0 else Kq[::-1]))
    return tasit, kaldirim


def kopruler(plan, kenar):
    for e in kenar:
        P = e["P"]; s = uzunluklar(P); L = s[-1]
        n = max(2, int(L / 0.1) + 1)
        ts = np.linspace(0, L, n)
        su, dis = [], 0
        for t in ts:
            q = nokta_s(P, s, t)
            x, y = int(np.rint(q[0])), int(np.rint(q[1]))
            ic = 0 <= x < plan.W and 0 <= y < plan.H
            su.append(ic and (plan.kopru[y, x] or plan.su[y, x]))
            dis += 0 if ic and plan.yol[y, x] else 1
        e["disarida"] = dis / n
        araliklar = []
        bas = None
        for t, v in zip(ts, su):
            if v and bas is None:
                bas = t
            if not v and bas is not None:
                araliklar.append([bas, t]); bas = None
        if bas is not None:
            araliklar.append([bas, L])
        e["kopru"] = [a for a in araliklar if a[1] - a[0] >= 0.15]


# ============================================================ işaretler ve köprüler (yalnız konum; C4-4 / C4-5 çizer)
ZEBRA_DERIN = 3.0 * M               # zebra geçidinin boyu (yol boyunca)
ZIKZAK_BOY = 12.6 * M               # zikzak bölgesi (her yaklaşımda, iki bordür boyunca)
ADA_BOY, ADA_EN = 8.4 * M, 1.8 * M  # orta sığınak adası


def _ofsetli(e, s_, d):
    P = e["P"]; ss = uzunluklar(P)
    q = nokta_s(P, ss, s_)
    u = birim(nokta_s(P, ss, s_ + 0.1) - nokta_s(P, ss, s_ - 0.1))
    return q + dik(u) * d, u


def _yon(u):
    return round(math.degrees(math.atan2(u[1], u[0])) % 360, 1)


def isaretler(plan, dugum, kenar, tur):
    """Londra işaretleri ve sokak özellikleri (konumlar). Kurallar OKU.md'de."""
    out = []
    kol = defaultdict(list)
    for k, e in enumerate(kenar):
        kol[e["a"]].append((k, 0)); kol[e["b"]].append((k, 1))
    zebra_kenar = defaultdict(list)

    def zebra(k, s_, neden):
        e = kenar[k]
        c, f = yari(e["sinif"])
        if s_ - ZEBRA_DERIN / 2 < 0.05 or s_ + ZEBRA_DERIN / 2 > e["L"] - 0.05:
            return
        if any(abs(s_ - z) < 1.5 for z in zebra_kenar[k]):
            return
        if any(s0 - 0.3 <= s_ <= s1 + 0.3 for s0, s1 in e["kopru"]):
            return
        zebra_kenar[k].append(s_)
        q, u = _ofsetli(e, s_, 0.0)
        h = ZEBRA_DERIN / 2
        durma = [round(s_ - h - 1.0 * M, 3), round(s_ + h + 1.0 * M, 3)]           # kesikli durma çizgisi, geçitten 1 m geride
        zz = [[round(max(e["t"][0], s_ - h - 1.0 * M - ZIKZAK_BOY), 3), round(s_ - h - 1.0 * M, 3)],
              [round(s_ + h + 1.0 * M, 3), round(min(e["L"] - e["t"][1], s_ + h + 1.0 * M + ZIKZAK_BOY), 3)]]
        dok = [yuvarla(_ofsetli(e, s_, yan * (c + 0.6 * M))[0]) for yan in (1, -1)]
        out.append(dict(tur="zebra", k=k, s=round(s_, 3), x=round(float(q[0]), 3), y=round(float(q[1]), 3), aci=_yon(u),
                        en=round(2 * c, 3), boy=round(ZEBRA_DERIN, 3), durma=durma, zikzak=zz, dokunsal=dok, neden=neden))

    # 1) kavşak kollarında zebra: ana yol / caddenin kavşak ağzında (kavşakta en az üç kol)
    #    Her kavşakta en çok bir zebra (en uzun büyük kol), yalnız kalabalık semtlerde (eski şehir, çarşı, kule, meydan, AVM, kampüs)
    for d, l in sorted(kol.items()):
        if len(l) < 3:
            continue
        x, y = int(np.rint(dugum[d][0])), int(np.rint(dugum[d][1]))
        z = plan.zone[y, x] if 0 <= x < plan.W and 0 <= y < plan.H else "."
        if z not in "OMHZAC":
            continue
        aday = sorted([(kenar[k]["L"], k, uc) for k, uc in l if kenar[k]["sinif"] <= 2 and kenar[k]["L"] >= 2.5], reverse=True)
        for _, k, uc in aday[:1]:
            e = kenar[k]
            t = e["t"][uc]
            s_ = t + 1.4 * M + ZEBRA_DERIN / 2 if uc == 0 else e["L"] - t - 1.4 * M - ZEBRA_DERIN / 2
            zebra(k, s_, "kavsak")
    # 2) yol ver: T kavşağında tali kol (sınıfı diğer kolların en büyüğünden küçük olan)
    for d, l in kol.items():
        if len(l) < 3:
            continue
        en_iyi = min(kenar[k]["sinif"] for k, _ in l)
        for k, uc in l:
            e = kenar[k]
            if e["sinif"] <= en_iyi:
                continue
            t = e["t"][uc]
            s_ = t if uc == 0 else e["L"] - t
            q, u = _ofsetli(e, s_, 0.0)
            c, _ = yari(e["sinif"])
            out.append(dict(tur="yolver", k=k, s=round(s_, 3), x=round(float(q[0]), 3), y=round(float(q[1]), 3),
                            aci=_yon(u), en=round(2 * c, 3), uc=uc))
    # 3) sarı kutu: büyük yolların dörtyol / çok kollu kavşağı (Piccadilly)
    for d, l in kol.items():
        if len(l) >= 4 and sum(1 for k, _ in l if kenar[k]["sinif"] <= 2) >= 3 \
                and any(kenar[k]["sinif"] == 1 for k, _ in l):
            out.append(dict(tur="sari_kutu", d=d, x=round(float(dugum[d][0]), 3), y=round(float(dugum[d][1]), 3)))
    # 4) kenar boyu özellikler
    for k, e in enumerate(kenar):
        s0, s1 = e["t"][0], e["L"] - e["t"][1]
        if s1 - s0 < 0.2:
            continue
        c, f = yari(e["sinif"])
        if e["sinif"] == 4:
            # mews: ev cepheleri boyunca tek sarı çizgi, ortada düz küp taş su oluğu
            for yan in (1, -1):
                out.append(dict(tur="tek_sari", k=k, yan=yan, s=[round(s0, 3), round(s1, 3)], d=round(c + f - 0.3 * M, 3)))
            out.append(dict(tur="oluk", k=k, s=[round(s0, 3), round(s1, 3)]))
            continue
        if e["sinif"] <= 2:
            # çift sarı: eski şehir ve çarşı (O / M) boyunca, bordürde
            ts = np.arange(s0, s1 + 1e-9, 0.25)
            for yan in (1, -1):
                ar, bas = [], None
                for t in ts:
                    p, _ = _ofsetli(e, t, yan * (c + f + 0.35))
                    x, y = int(np.rint(p[0])), int(np.rint(p[1]))
                    z = plan.zone[y, x] if 0 <= x < plan.W and 0 <= y < plan.H else "."
                    kopru = any(a0 <= t <= a1 for a0, a1 in e["kopru"])
                    v = z in "OM" and not kopru
                    if v and bas is None: bas = t
                    if not v and bas is not None:
                        if t - bas >= 0.5: ar.append([round(bas, 3), round(t, 3)])
                        bas = None
                if bas is not None and s1 - bas >= 0.5:
                    ar.append([round(bas, 3), round(s1, 3)])
                for a_ in ar:
                    out.append(dict(tur="cift_sari", k=k, yan=yan, s=a_, d=round(c - 0.25 * M, 3)))
            # orta sığınak adası: uzun ve düz bölümün ortasında (Regent Street); yanında dokunsal döşemeli yaya geçidi
            P = e["P"]; ss = uzunluklar(P)
            ts = np.arange(s0 + 1.0, s1 - 1.0 + 1e-9, 0.25)
            duz = []
            for t in ts:
                u0 = birim(nokta_s(P, ss, t - 1.5) - nokta_s(P, ss, t - 1.0))
                u1 = birim(nokta_s(P, ss, t + 1.0) - nokta_s(P, ss, t + 1.5))
                duz.append(float(u0 @ u1) > math.cos(math.radians(6)))
            bas = None
            runs = []
            for t, v in zip(list(ts) + [None], duz + [False]):
                if v and bas is None: bas = t
                if not v and bas is not None:
                    runs.append((bas, t if t is not None else ts[-1])); bas = None
            for r0, r1 in runs:
                if r1 - r0 < 3.0 or any(a0 - 0.5 <= (r0 + r1) / 2 <= a1 + 0.5 for a0, a1 in e["kopru"]):
                    continue
                sm = (r0 + r1) / 2
                if any(abs(sm - z) < 1.2 for z in zebra_kenar[k]):
                    continue
                q, u = _ofsetli(e, sm, 0.0)
                en = ADA_EN * (1.2 if e["sinif"] == 1 else 1.0)
                dok = [yuvarla(_ofsetli(e, sm, yan * (c + 0.6 * M))[0]) for yan in (1, -1)]
                out.append(dict(tur="ada", k=k, s=round(sm, 3), x=round(float(q[0]), 3), y=round(float(q[1]), 3), aci=_yon(u),
                                boy=round(ADA_BOY, 3), en=round(en, 3), dokunsal=dok))
                # uzun düz caddede ikinci geçit: adanın bir yanında zebra
                if r1 - r0 >= 6.0:
                    zebra(k, sm - 1.6, "cadde")
    return out


KOPRU_TUR = {
    "tas_kemer": "taş kemerli köprü, korkuluklu (Charles Köprüsü, Prag)",
    "celik_kemer": "taş ayaklar üstünde sarı çelik kemer açıklıkları (Margit Köprüsü)",
    "zincir": "taş kemerli kuleler, zincirli asma, çelik kafes korkuluk (Széchenyi Zincirli Köprüsü)",
    "beyaz_asma": "beyaz kuleli asma köprü, geniş tabla (Erzsébet Köprüsü)",
    "celik_kafes": "yeşil çelik kafes köprü, taş ayak (Szabadság Köprüsü)",
}


def kopru_listesi(plan, kenar):
    out = []
    buyukler = []
    for k, e in enumerate(kenar):
        P = e["P"]; ss = uzunluklar(P)
        c, f = yari(e["sinif"])
        for s0, s1 in e["kopru"]:
            # su kıyısında 0,2 kare köprü başı
            a0, a1 = max(0.0, s0 - 0.2), min(e["L"], s1 + 0.2)
            acik = a1 - a0
            kareler = set()
            for t in np.arange(a0, a1 + 1e-9, 0.1):
                q = nokta_s(P, ss, t)
                x, y = int(np.rint(q[0])), int(np.rint(q[1]))
                if 0 <= x < plan.W and 0 <= y < plan.H and plan.kopru[y, x]:
                    kareler.add((x, y))
            if acik < 1.5 or e["sinif"] >= 3:
                tur_, ara = "tas_kemer", 1.5
            elif acik < 5.0:
                tur_, ara = "celik_kemer", 3.0
            else:
                tur_, ara = None, 0.0
            m = nokta_s(P, ss, (a0 + a1) / 2)
            # köprünün adı: ortasına en yakın, adında "Bridge" geçen plan çizgisi (birleşen kenarın adı başka olabilir)
            ad = e["ad"]
            en_y = 1.5
            for c_ in plan.p["yollar"]:
                if "Bridge" not in (c_.get("ad") or "") or len(c_["x"]) < 2:
                    continue
                Pc = np.c_[c_["x"], c_["y"]].astype(float)
                dd_ = nokta_parca_uzak(m, Pc[:-1], Pc[1:])[0].min()
                if dd_ < en_y:
                    en_y, ad = dd_, c_["ad"]
            b = dict(k=k, ad=ad, s=[round(a0, 3), round(a1, 3)], aciklik=round(acik, 3), aciklik_m=round(acik * KARE_M, 1),
                     tabla=round(2 * (c + f), 3), tabla_m=round(2 * (c + f) * KARE_M, 1), sinif=e["sinif"],
                     x=round(float(m[0]), 3), y=round(float(m[1]), 3), kareler=sorted([list(t) for t in kareler]))
            if tur_ is None:
                buyukler.append(b)
            else:
                n = max(1, int(round(acik / ara)))
                b["tur"] = tur_
                b["ayaklar"] = [round(a0 + acik * i / n, 3) for i in range(1, n)]
            out.append(b)
    # ana nehir geçişleri (ana yol / cadde, açıklık ≥ 5 kare = 70 m): batıdan doğuya sırayla zincirli, beyaz asma, yeşil kafes
    sira = ["zincir", "beyaz_asma", "celik_kafes"]
    for i, b in enumerate(sorted(buyukler, key=lambda b: b["x"])):
        b["tur"] = sira[i % len(sira)]
        a0, a1 = b["s"]; acik = a1 - a0
        if b["tur"] == "celik_kafes":
            n = max(2, int(round(acik / 3.5)))
            b["ayaklar"] = [round(a0 + acik * j / n, 3) for j in range(1, n)]
        else:
            b["ayaklar"] = []
            b["kuleler"] = [round(a0 + acik * 0.22, 3), round(a1 - acik * 0.22, 3)]
    # şeride değmeyen köprü kareleri (köprü başlarının merdiven köşeleri): en yakın köprüye
    tum = {tuple(t) for b in out for t in b["kareler"]}
    ys, xs = np.nonzero(plan.kopru)
    eksik = []
    for x, y in zip(xs, ys):
        t = (int(x), int(y))
        if t in tum or not out:
            continue
        b = min(out, key=lambda b: min((tx - x) ** 2 + (ty - y) ** 2 for tx, ty in b["kareler"]) if b["kareler"] else 1e9)
        if b["kareler"] and min((tx - x) ** 2 + (ty - y) ** 2 for tx, ty in b["kareler"]) <= 2:
            b["kareler"].append(list(t)); b["kareler"].sort()
        else:
            eksik.append(t)
    return out, eksik


# ============================================================ YolOturt: kurye / araç görüntüsünü şeride oturtma verisi
YOL_OTURT = 1.6                     # oturtma menzili (kare): bütün yolculuk örnekleri içinde; daha uzaktaki konum oturtulmaz
DIZIN_R = 1.5                       # dizin: kare merkezine bu kadar yakın geçen kenarlar o karenin listesinde


def serit_ofsetleri(sinif):
    """a → b yönünde sürülen şeritlerin orta çizgiye uzaklığı (kare, + sol). Soldan akış (İngiltere): araç solda kalır; b → a
    yönü aynı değerlerin eksisi. İlk değer en soldaki şerit (kurye, yavaş şerit)."""
    c = SINIF[sinif]
    w = 2.8 * M
    if sinif == 1:
        return dict(ileri=[round(1.5 * w, 4), round(0.5 * w, 4)], park=[])
    if sinif == 2:
        return dict(ileri=[round(0.5 * w, 4)], park=[round(w + 0.7 * M, 4)])
    if sinif == 3:
        return dict(ileri=[round(0.5 * w, 4)], park=[])
    return dict(ileri=[0.0], park=[])           # mews: tek şerit, iki yön ortak


def mekan_dizini(plan, kenar):
    """Kare başına yakın kenarlar (CSR): bas[y * W + x] … bas[y * W + x + 1] aralığı k listesinde."""
    W, H = plan.W, plan.H
    liste = [[] for _ in range(W * H)]
    for k, e in enumerate(kenar):
        P = e["P"]
        A, B = P[:-1], P[1:]
        x0 = max(0, int(math.floor(P[:, 0].min() - DIZIN_R))); x1 = min(W - 1, int(math.ceil(P[:, 0].max() + DIZIN_R)))
        y0 = max(0, int(math.floor(P[:, 1].min() - DIZIN_R))); y1 = min(H - 1, int(math.ceil(P[:, 1].max() + DIZIN_R)))
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        T = np.c_[X.ravel(), Y.ravel()].astype(float)
        ab = B - A
        L2 = np.maximum((ab * ab).sum(1), 1e-12)
        t = np.clip((((T[:, None, :] - A[None]) * ab[None]).sum(2)) / L2[None], 0, 1)
        q = A[None] + ab[None] * t[..., None]
        d = np.sqrt(((q - T[:, None, :]) ** 2).sum(2)).min(1)
        for (x, y) in T[d <= DIZIN_R].astype(int):
            liste[y * W + x].append(k)
    bas, ks = [0], []
    for l in liste:
        ks += l; bas.append(len(ks))
    return dict(yaricap=DIZIN_R, bas=bas, k=ks)


def oturt_olc(plan, kenar, dizin, noktalar):
    """Noktaların en yakın sürüş şeridine uzaklığı (kare); dizinde aday yoksa inf."""
    W, H = plan.W, plan.H
    seg = []
    for e in kenar:
        o = serit_ofsetleri(e["sinif"])["ileri"]
        o1, o2 = abs(o[0]), abs(o[-1])
        seg.append((e["P"][:-1], e["P"][1:], o1, o2))
    r = np.rint(noktalar).astype(int)
    r[:, 0] = np.clip(r[:, 0], 0, W - 1); r[:, 1] = np.clip(r[:, 1], 0, H - 1)
    anahtar = r[:, 1] * W + r[:, 0]
    out = np.full(len(noktalar), np.inf)
    sira = np.argsort(anahtar, kind="stable")
    ak = anahtar[sira]
    sinir = np.nonzero(np.diff(ak))[0] + 1
    for grup in np.split(sira, sinir):
        if not len(grup):
            continue
        i = int(anahtar[grup[0]])
        ks = dizin["k"][dizin["bas"][i]:dizin["bas"][i + 1]]
        if not ks:
            continue
        A = np.concatenate([seg[k][0] for k in ks]); B = np.concatenate([seg[k][1] for k in ks])
        O1 = np.concatenate([np.full(len(seg[k][0]), seg[k][2]) for k in ks])
        O2 = np.concatenate([np.full(len(seg[k][0]), seg[k][3]) for k in ks])
        p = noktalar[grup]
        ab = B - A
        L2 = np.maximum((ab * ab).sum(1), 1e-12)
        t = np.clip((((p[:, None, :] - A[None]) * ab[None]).sum(2)) / L2[None], 0, 1)
        q = A[None] + ab[None] * t[..., None]
        d = np.sqrt(((q - p[:, None, :]) ** 2).sum(2))
        ld = np.minimum(np.abs(d - O1[None]), np.abs(d - O2[None]))
        out[grup] = ld.min(1)
    return out


# ============================================================ kaplama denetimi
class Raster:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.gw, self.gh = (W + 2 * PAY) * RASTER, (H + 2 * PAY) * RASTER
        self.img = Image.new("1", (self.gw, self.gh), 0)
        self.dr = ImageDraw.Draw(self.img)
        self.dizi = None

    def px(self, Q):
        return [((x + 0.5 + PAY) * RASTER, (y + 0.5 + PAY) * RASTER) for x, y in Q]

    def ciz(self, Q):
        self.dr.polygon(self.px(Q), fill=1)
        self.dizi = None

    def var(self, p):
        if self.dizi is None:
            self.dizi = np.array(self.img, bool)
        i = int((p[0] + 0.5 + PAY) * RASTER)
        j = int((p[1] + 0.5 + PAY) * RASTER)
        if not (0 <= i < self.gw and 0 <= j < self.gh):
            return False
        return bool(self.dizi[j, i])

    def var_cok(self, P):
        if self.dizi is None:
            self.dizi = np.array(self.img, bool)
        i = ((P[:, 0] + 0.5 + PAY) * RASTER).astype(int)
        j = ((P[:, 1] + 0.5 + PAY) * RASTER).astype(int)
        ok = (i >= 0) & (i < self.gw) & (j >= 0) & (j < self.gh)
        out = np.zeros(len(P), bool)
        out[ok] = self.dizi[j[ok], i[ok]]
        return out


def kapsul(a, b, r):
    """a–b parçası çevresinde yarıçapı r, yuvarlak uçlu kapsül (çokgen, saat yönünün tersi)."""
    u = birim(b - a) if np.hypot(*(b - a)) > 1e-9 else np.array([1.0, 0.0])
    nn = dik(u)
    base = math.atan2(nn[1], nn[0])
    Q = []
    for k in range(7):
        ang = base - math.pi * k / 6
        Q.append(b + r * np.array([math.cos(ang), math.sin(ang)]))
    for k in range(7):
        ang = base + math.pi - math.pi * k / 6
        Q.append(a + r * np.array([math.cos(ang), math.sin(ang)]))
    Q = np.array(Q)
    return Q if alan(Q) > 0 else Q[::-1]


def ornek_kare(plan):
    """Yol kare merkezleri ve 4 komşu yol kareleri arası doğru parçaları (0,05 adım)."""
    ys, xs = np.nonzero(plan.yol)
    merk = np.c_[xs, ys].astype(float)
    parc = []
    for x, y in zip(xs, ys):
        for dx, dy in ((1, 0), (0, 1)):
            if plan.yolmu(x + dx, y + dy):
                parc.append(((x, y), (x + dx, y + dy)))
    return merk, parc


def bfs_yol(plan, bas, hedef):
    """CityMap.FindPath (yollar üstünde BFS, komşu sırası sol, sağ, aşağı, yukarı; bütün bölgeler açık)."""
    W, H = plan.W, plan.H
    if bas == hedef:
        return [hedef]
    onc = {bas: bas}
    q = deque([bas])
    while q:
        cur = q.popleft()
        if cur == hedef:
            break
        cx, cy = cur
        for dx, dy in YON:
            nx, ny = cx + dx, cy + dy
            if nx < 0 or ny < 0 or nx >= W or ny >= H:
                continue
            n = (nx, ny)
            if n in onc:
                continue
            if n != hedef and not plan.yol[ny, nx]:
                continue
            onc[n] = cur
            q.append(n)
    if hedef not in onc:
        return [bas, hedef]
    out = [hedef]
    while out[-1] != bas:
        out.append(onc[out[-1]])
    return out[::-1]


def duz_gecer(plan, a, b, son):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = int(math.ceil(L / 0.2))
    for i in range(1, n):
        qx = a[0] + (b[0] - a[0]) * i / n
        qy = a[1] + (b[1] - a[1]) * i / n
        x, y = int(np.rint(qx)), int(np.rint(qy))     # Mathf.RoundToInt gibi yarımda çifte
        if son and x == b[0] and y == b[1]:
            continue
        if not plan.yolmu(x, y):
            return False
    return True


def yumusat(plan, p):
    """CityMap.Yumusat (organik şehir)."""
    if len(p) < 3:
        return p
    r = [p[0]]
    a = 0
    while a < len(p) - 1:
        j = a + 1
        for k in range(min(len(p) - 1, a + 12), a + 1, -1):
            if duz_gecer(plan, p[a], p[k], k == len(p) - 1):
                j = k
                break
        r.append(p[j])
        a = j
    return r


def kapilar(plan):
    """Müşteri ve dükkân karelerinin kapıları (CityMap.GetDoor: ilk yol komşusu, sırayla sol, sağ, aşağı, yukarı)."""
    out = []
    for y in range(plan.H):
        for x in range(plan.W):
            if plan.yol[y, x] or plan.su[y, x]:
                continue
            if plan.zone[y, x] in "PZRGD.":
                continue
            for dx, dy in YON:
                if plan.yolmu(x + dx, y + dy):
                    out.append(((x, y), (x + dx, y + dy)))
                    break
    return out


def yolculuk_ornekleri(plan, n, tohum):
    """Rastgele kapı → bina yolculukları (FindPath + Yumusat). Her öğe (yol noktaları, hedef bina karesi)."""
    rnd = random.Random(tohum)
    kp = kapilar(plan)
    yollar = []
    for _ in range(n):
        (_, a), (b_bina, _) = rnd.choice(kp), rnd.choice(kp)
        p = bfs_yol(plan, a, b_bina)        # kuryenin hedefi bina karesi (FindPath: hedef yol olmayabilir)
        if len(p) < 2:
            continue
        yollar.append((yumusat(plan, p), b_bina))
    return yollar


def yolculuk_noktalari(y, bina, adim=0.05):
    """Yolculuğun örnekleri; son parçada bina karesine düşen örnekler (kapıdan sonrası, bina içi) atılır."""
    P = ornekle_cizgi(y, adim)
    if not len(P):
        return P
    r = np.rint(P).astype(int)
    son = np.zeros(len(P), bool)
    if len(y) >= 2:
        L = math.hypot(y[-1][0] - y[-2][0], y[-1][1] - y[-2][1])
        m = max(1, int(math.ceil(L / adim))) + 1
        son[-m:] = True
    at = son & (r[:, 0] == bina[0]) & (r[:, 1] == bina[1])
    return P[~at]


def kisayollar(plan, adim=0.05, binalar=None):
    """Yumusat'ın kurabileceği bütün düz parçalar (üst küme): iki yol karesi arası Manhattan ≤ 12 ve DuzGecer doğru.
    Her yolculuk parçası bunların biridir (son, bina karesine giden parça hariç). (a, b) çiftleri ve 0,05 adımlı örnekleri üretir."""
    ys, xs = np.nonzero(plan.yol)
    yol = plan.yol
    W, H = plan.W, plan.H
    ofs = [(dx, dy) for dx in range(-12, 13) for dy in range(-12, 13)
           if 0 < abs(dx) + abs(dy) <= 12 and (dx > 0 or (dx == 0 and dy > 0))]
    ofs = np.array(ofs)
    for x, y in zip(xs, ys):
        bx, by = x + ofs[:, 0], y + ofs[:, 1]
        ok = (bx >= 0) & (by >= 0) & (bx < W) & (by < H)
        bx, by = bx[ok], by[ok]
        ok = yol[by, bx]
        bx, by = bx[ok], by[ok]
        if not len(bx):
            continue
        dx, dy = bx - x, by - y
        L = np.sqrt(dx * dx + dy * dy)
        n = np.ceil(L / 0.2).astype(int)
        nm = int(n.max())
        i = np.arange(1, nm)[None, :]
        f = i / n[:, None]
        qx = x + dx[:, None] * f
        qy = y + dy[:, None] * f
        rx, ry = np.rint(qx).astype(int), np.rint(qy).astype(int)
        gec = (i < n[:, None])
        icde = (rx >= 0) & (ry >= 0) & (rx < W) & (ry < H)
        rx, ry = np.clip(rx, 0, W - 1), np.clip(ry, 0, H - 1)
        iyi = ~gec | (icde & yol[ry, rx])
        tamam = iyi.all(1)
        for j in np.nonzero(tamam)[0]:
            # 1 adımlık komşular zaten komşu parçası olarak denetleniyor
            if abs(dx[j]) + abs(dy[j]) <= 1:
                continue
            m = max(1, int(math.ceil(L[j] / adim)))
            t = np.arange(m + 1)[:, None] / m
            yield (x, y), (int(bx[j]), int(by[j])), np.c_[x + dx[j] * t[:, 0], y + dy[j] * t[:, 0]]
    # Son parça: yol karesinden hedef binaya (DuzGecer sonNokta: bina karesindeki örnekler sayılmaz)
    if binalar is None:
        return
    ofs2 = np.array([(dx, dy) for dx in range(-12, 13) for dy in range(-12, 13) if 0 < abs(dx) + abs(dy) <= 12])
    for (cx, cy) in binalar:
        ax, ay = cx + ofs2[:, 0], cy + ofs2[:, 1]
        ok = (ax >= 0) & (ay >= 0) & (ax < W) & (ay < H)
        ax, ay = ax[ok], ay[ok]
        ok = yol[ay, ax]
        ax, ay = ax[ok], ay[ok]
        if not len(ax):
            continue
        dx, dy = cx - ax, cy - ay
        L = np.sqrt(dx * dx + dy * dy)
        n = np.ceil(L / 0.2).astype(int)
        nm = int(n.max())
        i = np.arange(1, nm)[None, :]
        f = i / n[:, None]
        rx = np.rint(ax[:, None] + dx[:, None] * f).astype(int)
        ry = np.rint(ay[:, None] + dy[:, None] * f).astype(int)
        gec = i < n[:, None]
        icde = (rx >= 0) & (ry >= 0) & (rx < W) & (ry < H)
        rxc, ryc = np.clip(rx, 0, W - 1), np.clip(ry, 0, H - 1)
        hedefte = (rx == cx) & (ry == cy)
        iyi = ~gec | hedefte | (icde & yol[ryc, rxc])
        for j in np.nonzero(iyi.all(1))[0]:
            m = max(1, int(math.ceil(L[j] / adim)))
            t = np.arange(m + 1) / m
            P = np.c_[ax[j] + dx[j] * t, ay[j] + dy[j] * t]
            r = np.rint(P).astype(int)
            P = P[~((r[:, 0] == cx) & (r[:, 1] == cy))]
            if len(P):
                yield (int(ax[j]), int(ay[j])), (int(cx), int(cy)), P


def ornekle_cizgi(y, adim=0.05):
    out = []
    for a, b in zip(y, y[1:]):
        a = np.array(a, float); b = np.array(b, float)
        L = math.hypot(*(b - a))
        n = max(1, int(math.ceil(L / adim)))
        for i in range(n + 1):
            out.append(a + (b - a) * (i / n))
    return np.array(out) if out else np.zeros((0, 2))


# ============================================================ önizleme
RENK = dict(
    zemin=(205, 214, 186), yolkare=(226, 208, 200), kir=(186, 201, 160), su=(120, 160, 170), park=(160, 190, 130),
    kare=(160, 150, 150), tasit=(66, 66, 70), kaldirim=(196, 192, 182), kkal=(214, 206, 190),
    kavsak=(84, 80, 92), dolgu=(222, 150, 80), dolgu1=(230, 90, 160), kopru=(130, 110, 100),
    yetim=(220, 40, 40), cizgi=(250, 250, 250), bag=(80, 200, 255),
)
DUGUM_RENK = {0: (240, 60, 60), 1: (160, 160, 160), 2: (60, 120, 240), 3: (40, 180, 60), 4: (230, 160, 0)}


def onizleme(plan, sonuc, yol, olcek, pencere=None, kare_ciz=False, eksik=None):
    if pencere is None:
        x0, y0, x1, y1 = -1.5, -1.5, plan.W + 0.5, plan.H + 0.5
    else:
        x0, y0, x1, y1 = pencere
    gw, gh = int((x1 - x0) * olcek), int((y1 - y0) * olcek)
    img = Image.new("RGB", (gw, gh), RENK["kir"])
    dr = ImageDraw.Draw(img)

    def px(Q):
        return [((x - x0) * olcek, (y1 - y) * olcek) for x, y in Q]

    def kare_poly(x, y):
        return px([(x - 0.5, y - 0.5), (x + 0.5, y - 0.5), (x + 0.5, y + 0.5), (x - 0.5, y + 0.5)])

    for y in range(plan.H):
        for x in range(plan.W):
            if not (x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1):
                continue
            z = plan.zone[y, x]
            c = RENK["su"] if plan.su[y, x] else RENK["yolkare"] if (kare_ciz and plan.yol[y, x]) else RENK["park"] if plan.harf[y, x] == "P" or z in "PG" else \
                RENK["kir"] if z == "." else RENK["zemin"]
            dr.polygon(kare_poly(x, y), fill=c)
    for d, Q in sonuc["kaldirim"]:
        dr.polygon(px(Q), fill=RENK["kaldirim"])
    for d, Q in sonuc["kavsak_kaldirim"]:
        dr.polygon(px(Q), fill=RENK["kkal"])
    for tur, Q in sonuc["dolgu"]:
        dr.polygon(px(Q), fill=RENK["dolgu"] if tur == 0 else RENK["dolgu1"])
    kenar = sonuc["kenar"]
    for k, Q in sonuc["tasit"]:
        e = kenar[k]
        dr.polygon(px(Q), fill=RENK["tasit"])
    for d, Q in sonuc["kavsak"]:
        dr.polygon(px(Q), fill=RENK["kavsak"])
    # köprüler
    for e in kenar:
        s = uzunluklar(e["P"])
        c, f = yari(e["sinif"])
        for s0, s1 in e["kopru"]:
            Q = parca(e["P"], s, s0, s1)
            if uzunluklar(Q)[-1] > 1e-3:
                for side in (1, -1):
                    dr.line(px(ofset(Q, side * (c + f + 0.02))), fill=RENK["kopru"], width=max(1, int(olcek * 0.05)))
    for i_ in sonuc.get("isaret", []):
        if i_["tur"] in ("zebra", "ada", "yolver"):
            a_ = math.radians(i_["aci"]); u = np.array([math.cos(a_), math.sin(a_)]); nn = dik(u)
            p = np.array([i_["x"], i_["y"]])
            h = (i_["boy"] / 2) if "boy" in i_ else 0.03
            w = i_["en"] / 2
            Q = [p - u * h - nn * w, p + u * h - nn * w, p + u * h + nn * w, p - u * h + nn * w]
            renk = {"zebra": (245, 245, 240), "ada": (176, 172, 164), "yolver": (250, 250, 250)}[i_["tur"]]
            dr.polygon(px(Q), fill=renk)
        elif i_["tur"] == "sari_kutu":
            (qx, qy), = px([(i_["x"], i_["y"])])
            rr = olcek * 0.35
            dr.ellipse([qx - rr, qy - rr, qx + rr, qy + rr], outline=(240, 200, 40), width=max(1, int(olcek * 0.04)))
    if kare_ciz:
        for y in range(plan.H):
            for x in range(plan.W):
                if plan.yol[y, x] and x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
                    dr.polygon(kare_poly(x, y), outline=RENK["kare"])
        for e in kenar:
            dr.line(px(e["P"]), fill=RENK["bag"] if e["bag"] else RENK["cizgi"], width=1)
    for (x, y) in sonuc["yetim"]:
        if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
            dr.polygon(kare_poly(x, y), outline=RENK["yetim"], width=max(1, int(olcek * 0.06)))
    r = max(1.5, olcek * 0.08)
    for i, p in enumerate(sonuc["dugum"]):
        t = sonuc["tur"].get(i, 0)
        if t == 1 and not kare_ciz:
            continue
        (qx, qy), = px([p])
        dr.ellipse([qx - r, qy - r, qx + r, qy + r], fill=DUGUM_RENK[t],
                   outline=(255, 255, 255) if i in sonuc["halka"] else None)
    if eksik is not None and len(eksik):
        for p in eksik:
            (qx, qy), = px([p])
            dr.rectangle([qx - 2, qy - 2, qx + 2, qy + 2], fill=(255, 0, 0))
    img.save(yol)
    return img.size


# ============================================================ ana akış
def yuvarla(Q):
    return [round(float(v), 3) for v in np.asarray(Q).reshape(-1)]


def main():
    ap = argparse.ArgumentParser(description="C4-1 yerleşim çekirdeği: plan.json → yerlesim.json")
    ap.add_argument("--plan", default=PLAN)
    ap.add_argument("--cikti", default=CIKTI)
    ap.add_argument("--onizleme", default=ONIZLEME)
    ap.add_argument("--yolculuk", type=int, default=500, help="dolgu için FindPath + Yumusat yolculuğu sayısı (kısa yol üst kümesine ek)")
    ap.add_argument("--dogrulama", type=int, default=2000, help="bağımsız doğrulama yolculuğu sayısı")
    ap.add_argument("--onizleme-yok", action="store_true")
    ap.add_argument("--genis-kaldirim", action="store_true",
                    help="eski deneme: komşu kare arası ve Yumusat kısa yolları da kaldırımla kaplansın (kaldırım 1 kareye kadar "
                         "genişler). Varsayılan dar kaldırım: sınıf tablosu enleri; kuryeler görselde şeride oturtulur (YolOturt)")
    ap.add_argument("--pencere", type=float, nargs=3, metavar=("X", "Y", "YARICAP"), help="ek yakın önizleme (pencere.png)")
    ap.add_argument("--dolgu-kare", action="store_true",
                    help="eski davranış: kaldırım dışında kalan her yol kare merkezine en yakın kaldırımdan döşeme bağı (1 052 kısa "
                         "çıkıntı). Varsayılan kapalı: kurye görüntüsü YolOturt ile şeride oturur, kare merkezleri arsaların ön "
                         "bahçesinde / avlusunda kalır (C4-2)")
    ap.add_argument("--arsa-yok", action="store_true", help="C4-2 arsalarını (arsalar.json) üretme")
    ap.add_argument("--arsa-cikti", default=ARSA_CIKTI)
    a = ap.parse_args()
    t0 = time.time()
    plan = Plan(a.plan)

    cizgiler, atilan = plan_cizgileri(plan)
    ys_, xs_ = np.nonzero(plan.yol)
    yetim_plan = int((cizgi_uzakligi(np.c_[xs_, ys_].astype(float), cizgiler) > YETIM_ESIK).sum())
    halka_m = meydan_halkasi(plan)
    ek = [halka_m] if halka_m is not None else []
    bag, yetim, uzak, bag_kare = baglanti_yollari(plan, cizgiler + ek)
    bag = ek + bag
    tum = cizgiler + bag
    def yolda(a_, b_):
        L = math.hypot(*(np.asarray(b_) - np.asarray(a_)))
        n = max(1, int(math.ceil(L / 0.1)))
        for i in range(n + 1):
            q = np.asarray(a_) + (np.asarray(b_) - np.asarray(a_)) * (i / n)
            if not plan.yolmu(int(np.rint(q[0])), int(np.rint(q[1]))):
                return False
        return True
    dugum, kenar = graf_kur(tum, yolda)
    dugum, kenar = graf_temizle(dugum, kenar)
    baglanan = 0
    while True:
        n_ = cikmaz_bagla(dugum, kenar, yolda)
        if not n_:
            break
        baglanan += n_
    dugum, kenar = graf_temizle(dugum, kenar)
    uzatilan = cikmaz_uzat(plan, dugum, kenar)
    halka = halkalar(dugum, kenar)
    tur, tasit, kaldirim, kv, kk, kapak, koseler = seritleri_kur(dugum, kenar)
    kopruler(plan, kenar)
    isaret = isaretler(plan, dugum, kenar, tur)
    kopru, kopru_eksik = kopru_listesi(plan, kenar)
    t_graf = time.time() - t0

    # ---- kaplama: gereken noktalar (kare merkezleri, komşu kareler arası, FindPath + Yumusat yolculukları)
    merk, parc = ornek_kare(plan)
    parc_P = [ornekle_cizgi([p, q]) for (p, q) in parc]
    yollar = yolculuk_ornekleri(plan, a.yolculuk, 20261220)
    yol_P = [yolculuk_noktalari(y, b) for y, b in yollar]
    yol_P = [P for P in yol_P if len(P)]
    # Yumusat'ın kurabileceği bütün kısa yollar (üst küme): bunlar kaplanınca her yolculuk kaplanır
    kisa_P = [] if not a.genis_kaldirim else [P for _, _, P in kisayollar(plan, binalar=sorted({b for b, _ in kapilar(plan)}))]
    yol_P_dolgu = [] if not a.genis_kaldirim else yol_P + kisa_P

    def raster_kur(tasit, kaldirim, dolgu):
        r = Raster(plan.W, plan.H)
        for _, Q in tasit: r.ciz(Q)
        for _, _, Q in kaldirim: r.ciz(Q)
        for _, _, Q in kapak: r.ciz(Q)
        for _, Q in kv: r.ciz(Q)
        for _, Q in kk: r.ciz(Q)
        for _, Q in dolgu: r.ciz(Q)
        return r

    def olc(r):
        m = r.var_cok(merk)
        p = sum(1 for P in parc_P if r.var_cok(P).all())
        ys = sum(len(P) for P in yol_P) + sum(len(P) for P in kisa_P)
        ye = sum(int((~r.var_cok(P)).sum()) for P in yol_P) + sum(int((~r.var_cok(P)).sum()) for P in kisa_P)
        return m, p, ys, ye

    ras = raster_kur(tasit, kaldirim, [])
    m0, p0, ys0, ye0 = olc(ras)
    neden, genisleyen, genisleyen_kose = {}, 0, 0
    A_, B_, K_ = [], [], []
    for k, e in enumerate(kenar):
        for p, q in zip(e["P"], e["P"][1:]):
            A_.append(p); B_.append(q); K_.append(k)
    A_, B_, K_ = np.array(A_), np.array(B_), np.array(K_)
    if a.genis_kaldirim:
        # 1) kaldırım genişletme: eksik nokta en yakın kenarın yanındaysa o yanın kaldırımı orada (yumuşak bir cep olarak) genişler
        A_, B_, K_ = [], [], []
        for k, e in enumerate(kenar):
            for p, q in zip(e["P"], e["P"][1:]):
                A_.append(p); B_.append(q); K_.append(k)
        A_, B_, K_ = np.array(A_), np.array(B_), np.array(K_)
        S_ = np.concatenate([uzunluklar(e["P"])[:-1] for e in kenar])
        eksikler = [merk[~m0]]
        eksikler += [P[~ras.var_cok(P)] for P in parc_P]
        eksikler += [P[~ras.var_cok(P)] for P in yol_P_dolgu]
        eksik = np.concatenate([x for x in eksikler if len(x)]) if any(len(x) for x in eksikler) else np.zeros((0, 2))
        # yakın tekrarları azalt (0,05 karelik ızgara)
        if len(eksik):
            _, ix = np.unique(np.round(eksik / 0.05).astype(int), axis=0, return_index=True)
            eksik = eksik[np.sort(ix)]
        ihtiyac = defaultdict(list)
        neden = defaultdict(int)
        kose_ek = defaultdict(list)
        for p in eksik:
            d, t, q = nokta_parca_uzak(p, A_, B_)
            j = int(np.argmin(d))
            k = int(K_[j]); e = kenar[k]
            c, f = yari(e["sinif"])
            ab = B_[j] - A_[j]
            yan = 1 if ab[0] * (p[1] - A_[j][1]) - ab[1] * (p[0] - A_[j][0]) > 0 else -1
            sg = S_[j] + t[j] * math.hypot(*ab)
            ta, tb = e["t"]
            if ta - 0.05 <= sg <= e["L"] - tb + 0.05 and d[j] + 0.06 <= c + f + GENIS_MAX:
                ihtiyac[(k, yan)].append((sg, d[j] + 0.06))
                neden["genis"] += 1
            elif d[j] + 0.06 > c + f + GENIS_MAX:
                neden["uzak"] += 1
            else:
                neden["kavsak"] += 1
                dd = e["a"] if sg < ta else e["b"]
                O = dugum[dd]
                phi = math.atan2(p[1] - O[1], p[0] - O[0])
                for wi, w in enumerate(koseler.get(dd, [])):
                    genis_ = (w["a1"] - w["a0"]) % (2 * math.pi) or 2 * math.pi
                    if (phi - w["a0"]) % (2 * math.pi) < genis_:
                        kose_ek[(dd, wi)].append(p); break
        tasit, kaldirim = kenar_seritleri(kenar, ihtiyac)
        genisleyen = len(ihtiyac)
        # kavşak köşesinde kalan eksikler: köşe kaldırımı dışa doğru büyür (bina çizgisi köşesi + eksik noktalar, dışbükey)
        pay = 0.06
        halka8 = np.array([[math.cos(a_), math.sin(a_)] for a_ in np.linspace(0, 2 * math.pi, 8, endpoint=False)]) * pay
        for (dd, wi), pl in kose_ek.items():
            w = koseler[dd][wi]
            pts = list(w["dis"]) + [p + o for p in pl for o in halka8]
            Q = dis_bukey(pts)
            if len(Q) >= 3 and abs(alan(Q)) > 1e-5:
                kk.append((dd, Q))
        genisleyen_kose = len(kose_ek)
    # 2) kalan eksikler: dolgu (döşeme kapsülü). tur 0: kare merkezi / komşu arası, 1: yolculuk
    dolgu = []
    disarida_merkez = int((~ras.var_cok(merk)).sum())
    if not a.genis_kaldirim and a.dolgu_kare:
        # --dolgu-kare (eski): kaldırım dışında kalan kare merkezleri, en yakın kaldırıma kısa bir döşeme bağıyla. Varsayılan kapalı:
        # bu merkezler CityMap'in merdiven biçimli yol karelerinden (açılı yolun yanındaki kareler) gelir; gerçek bir sokakta böyle
        # çıkıntı olmaz. Kurye görüntüsü YolOturt ile şeride oturur, kareler arsaların ön bahçesi / avlusu olur (C4-2).
        for p, ok in zip(merk, ras.var_cok(merk)):
            if ok:
                continue
            d, t, q = nokta_parca_uzak(p, A_, B_)
            j = int(np.argmin(d))
            c, f_ = yari(kenar[int(K_[j])]["sinif"])
            v = p - q[j]
            hedef = q[j] + birim(v) * max(0.0, c + f_ - 0.03) if np.hypot(*v) > 1e-6 else q[j]
            Q = kapsul(p, hedef, 0.1)
            dolgu.append((0, Q)); ras.ciz(Q)
    for tekrar in range(4 if a.genis_kaldirim else 0):
        ras = raster_kur(tasit, kaldirim, dolgu)
        eklenen = 0
        for tur_, liste in ((0, [np.array([p]) for p in merk] + parc_P), (1, yol_P_dolgu)):
            for P in liste:
                ok = ras.var_cok(P)
                if ok.all():
                    continue
                idx = np.nonzero(~ok)[0]
                bas = onc = idx[0]
                for i in list(idx[1:]) + [None]:
                    if i is not None and i == onc + 1:
                        onc = i; continue
                    i0, i1 = max(0, bas - 2), min(len(P) - 1, onc + 2)
                    Q = kapsul(P[i0], P[i1] if i1 != i0 else P[i0] + 1e-3, 0.12 if tur_ else 0.15)
                    dolgu.append((tur_, Q)); ras.ciz(Q); eklenen += 1
                    if i is not None:
                        bas = onc = i
        if eklenen == 0:
            break
    kaldirim = kaldirim + kapak
    # ---- son denetim ve bağımsız doğrulama (başka tohumla yolculuklar)
    ras = Raster(plan.W, plan.H)
    for _, Q in tasit: ras.ciz(Q)
    for _, _, Q in kaldirim: ras.ciz(Q)
    for _, Q in kv: ras.ciz(Q)
    for _, Q in kk: ras.ciz(Q)
    for _, Q in dolgu: ras.ciz(Q)
    m2, p_ok2, y_say, y_eksik = olc(ras)
    dog = yolculuk_ornekleri(plan, a.dogrulama, 7)
    d_say, d_eksik, d_noktalar = 0, 0, []
    for y, b in dog:
        P = yolculuk_noktalari(y, b)
        if len(P):
            ok = ras.var_cok(P); d_say += len(P); d_eksik += int((~ok).sum())
            d_noktalar += list(P[~ok])
    eksik_merkez = merk[~m2]
    # ---- YolOturt verisi ve ölçüsü: doğrulama yolculuklarının örnekleri en yakın sürüş şeridine ne kadar uzak?
    dizin = mekan_dizini(plan, kenar)
    ornek = [yolculuk_noktalari(y, b, 0.25) for y, b in dog]
    ornek = np.concatenate([o for o in ornek if len(o)]) if dog else np.zeros((0, 2))
    lane = oturt_olc(plan, kenar, dizin, ornek)
    merk_serit = oturt_olc(plan, kenar, dizin, merk)       # yol kare merkezlerinin en yakın sürüş şeridine uzaklığı
    if not (a.genis_kaldirim or a.dolgu_kare):
        eksik_merkez = merk[merk_serit > YOL_OTURT]          # dar kaldırım: yalnız oturtma menzili dışındaki kare merkezleri eksik
    oturt = {f"{r:g}": round(100 * float((lane <= r).mean()), 3) for r in (0.25, 0.5, 0.75, 1.0, 1.5, YOL_OTURT)}
    oturt["ornek"] = int(len(lane)); oturt["en_uzak"] = round(float(lane[np.isfinite(lane)].max()), 3) if len(lane) else 0
    oturt["menzil"] = YOL_OTURT
    oturt["menzil_disi"] = int((lane > YOL_OTURT).sum())
    m_ok2 = m2
    ilk_merkez = float(m0.mean())
    ilk_parca_ok, parca_say = p0, len(parc)
    y_eksik_once, y_say_once = ye0, ys0

    # ---- istatistik
    derece = defaultdict(int)
    for e in kenar:
        derece[e["a"]] += 1; derece[e["b"]] += 1
    tur_say = defaultdict(int)
    for d in range(len(dugum)):
        tur_say[tur.get(d, 0)] += 1
    sinif_boy = defaultdict(float)
    for e in kenar:
        sinif_boy[e["sinif"]] += e["L"]
    kapsama = dict(
        yol_kare=int(len(merk)),
        merkez_ilk=round(100 * ilk_merkez, 2),
        merkez=round(100 * float(m_ok2.mean()), 2),
        komsu_parca=parca_say,
        komsu_ilk=round(100 * ilk_parca_ok / max(1, parca_say), 2),
        komsu=round(100 * p_ok2 / max(1, parca_say), 2),
        yolculuk=len(yollar), kisayol=len(kisa_P), yolculuk_ornek=y_say,
        yolculuk_ilk=round(100 * (1 - y_eksik_once / max(1, y_say_once)), 3),
        yolculuk_son=round(100 * (1 - y_eksik / max(1, y_say)), 3),
        dogrulama=len(dog), dogrulama_ornek=d_say,
        dogrulama_son=round(100 * (1 - d_eksik / max(1, d_say)), 3),
        genisleyen_kaldirim=genisleyen, genisleyen_kose=genisleyen_kose, eksik_nokta_ilk=dict(neden),
        yumusat_kapsami=0 if not a.genis_kaldirim else 1,
        dolgu_kare=sum(1 for t, _ in dolgu if t == 0), dolgu_yolculuk=sum(1 for t, _ in dolgu if t == 1),
        kaplama_disi_merkez=disarida_merkez,
        merkez_oturt=round(100 * float((merk_serit <= YOL_OTURT).mean()), 3),
        merkez_serit_en_uzak=round(float(merk_serit[np.isfinite(merk_serit)].max()), 3),
        raster_kare_px=RASTER,
    )
    adlar = []
    ad_no = {}
    for e in kenar:
        if e["ad"] and e["ad"] not in ad_no:
            ad_no[e["ad"]] = len(adlar); adlar.append(e["ad"])
    veri = dict(
        surum=1, plan=plan.kimlik, W=plan.W, H=plan.H,
        esleme=dict(hucre_kare=HUCRE, kare_m=KARE_M, hucre_m=KARE_M / HUCRE),
        siniflar={str(k): dict(ad=v["ad"], tasit=round(v["tasit"], 4), kaldirim=round(v["kaldirim"], 4),
                               bordur_r=round(v["bordur_r"], 4), ortak=v["ortak"], **serit_ofsetleri(k)) for k, v in SINIF.items()},
        adlar=adlar,
        dugumler=[[round(float(p[0]), 3), round(float(p[1]), 3), tur.get(i, 0), derece[i], 1 if i in halka else 0]
                  for i, p in enumerate(dugum)],
        kenarlar=[dict(a=e["a"], b=e["b"], s=e["sinif"], ad=ad_no.get(e["ad"], -1), c=e["kaynak"], bag=e["bag"],
                       x=[round(float(v), 3) for v in e["P"][:, 0]], y=[round(float(v), 3) for v in e["P"][:, 1]],
                       L=round(e["L"], 3), t=[round(e["t"][0], 3), round(e["t"][1], 3)],
                       kopru=[[round(s0, 2), round(s1, 2)] for s0, s1 in e["kopru"]], disarida=round(e["disarida"], 3))
                  for e in kenar],
        seritler=dict(
            tasit=[[k, yuvarla(Q)] for k, Q in tasit],
            kaldirim=[[k, yan, yuvarla(Q)] for k, yan, Q in kaldirim],
            kavsak=[[d, yuvarla(Q)] for d, Q in kv],
            kavsak_kaldirim=[[d, yuvarla(Q)] for d, Q in kk],
            dolgu=[[t, yuvarla(Q)] for t, Q in dolgu],
        ),
        isaretler=isaret,
        kopruler=kopru,
        kopru_turleri=KOPRU_TUR,
        yetim=[list(t) for t in yetim],
        baglanti_kare=[list(t) for t in bag_kare],
        kapsama=dict(kapsama, yetim_plan=yetim_plan, oturt=oturt),
        oturt=dict(menzil=YOL_OTURT, dizin=dizin,
                   aciklama="kare (x, y) → dizin.k[bas[y*W+x] : bas[y*W+x+1]] yakın kenarlar; şerit = orta çizgi + sol normal × "
                            "ofset (a→b yönü siniflar.ileri, b→a eksisi)"),
    )
    os.makedirs(os.path.dirname(a.cikti), exist_ok=True)
    with open(a.cikti, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    boyut = os.path.getsize(a.cikti)

    # ---- C4-2 arsalar ve bina yönü (c4_arsalar.py → arsalar.json)
    arsa = arsa_denetim = None
    if not a.arsa_yok:
        import c4_arsalar
        t_a = time.time()
        kap_poli = [Q for _, Q in tasit] + [Q for _, _, Q in kaldirim] + [Q for _, Q in kv] + [Q for _, Q in kk] + [Q for _, Q in dolgu]
        arsa = c4_arsalar.arsalar_kur(plan, kenar, dugum, koseler, kap_poli, kapilar(plan), dizin)
        arsa_denetim = c4_arsalar.denetle(plan, kenar, dizin, arsa)
        arsa_boyut, arka_say = c4_arsalar.yaz(plan, kenar, arsa, arsa_denetim, a.arsa_cikti)
        t_arsa = time.time() - t_a
        # ---- C4-3 oyun verisi: C#'ın JsonUtility ile okuduğu düz diziler + sınama (c4_oyun.py → Resources/YeniSehir/oyun.json)
        import c4_oyun
        c4_oyun.yaz(a.cikti, a.arsa_cikti, plan_yol=a.plan)

    rapor = []
    rapor.append(f"C4-1 yerleşim ({plan.kimlik}) — {time.strftime('%Y-%m-%d %H:%M')}")
    rapor.append(f"plan çizgisi {len(cizgiler)} (+{atilan} tek noktalı atıldı), bağlantı yolu {len(bag)} (meydan halkası dahil), "
                 f"yetim kare: plan çizgilerine göre {yetim_plan}, meydan halkası eklenince {len(yetim)}; bağlantı zinciri karesi {len(bag_kare)}")
    rapor.append(f"düğüm {len(dugum)}: çıkmaz {tur_say[0]}, geçiş {tur_say[1]}, T {tur_say[2]}, dörtyol {tur_say[3]}, diğer {tur_say[4]}; "
                 f"halka düğümü {len(halka)}")
    rapor.append(f"çıkmaz ucu yakın yola bağlanan {baglanan}, kare ağına uzatılan {uzatilan}")
    rapor.append(f"kenar {len(kenar)}; sınıf boyu (kare): " + ", ".join(f"{k} {sinif_boy[k]:.0f}" for k in sorted(sinif_boy)))
    rapor.append(f"köprülü kenar {sum(1 for e in kenar if e['kopru'])}, kare ızgarası dışında kalan kenar boyu "
                 f"{sum(e['L'] * e['disarida'] for e in kenar):.1f} kare")
    say_i = defaultdict(int)
    for i_ in isaret: say_i[i_["tur"]] += 1
    rapor.append("işaretler: " + ", ".join(f"{k} {v}" for k, v in sorted(say_i.items())))
    say_k = defaultdict(int)
    for b_ in kopru: say_k[b_["tur"]] += 1
    rapor.append(f"köprü {len(kopru)}: " + ", ".join(f"{k} {v}" for k, v in sorted(say_k.items())) +
                 f"; köprüsüz kalan köprü karesi {len(kopru_eksik)} {kopru_eksik[:10]}")
    rapor.append(f"çokgen: taşıt {len(tasit)}, kaldırım {len(kaldirim)}, kavşak {len(kv)}, kavşak kaldırımı {len(kk)}, dolgu {len(dolgu)}")
    rapor.append("kapsama: " + json.dumps(kapsama, ensure_ascii=False))
    rapor.append(f"eksik kare merkezi {len(eksik_merkez)}, doğrulamada kaldırım dışı örnek {d_eksik}")
    rapor.append("YolOturt (doğrulama yolculuklarının 0,25 adımlı örnekleri, en yakın sürüş şeridine uzaklık ≤ r, %): " +
                 json.dumps(oturt, ensure_ascii=False))
    rapor.append(f"dolgu (döşeme bağı) {len(dolgu)}; kaldırım dışında kalan yol kare merkezi {disarida_merkez} (önceden her birine "
                 f"bir bağ: --dolgu-kare); yol kare merkezlerinin oturtma menzilinde olanı %{kapsama['merkez_oturt']}, en uzak "
                 f"{kapsama['merkez_serit_en_uzak']} kare")
    if arsa is not None:
        say_t = defaultdict(int); say_tip = defaultdict(int)
        for r_ in arsa["arsalar"]:
            say_t[r_["tur"]] += 1; say_tip[r_["tip"]] += 1
        rapor.append(f"arsa {len(arsa['arsalar'])} (adresli {sum(r_['adres'] for r_ in arsa['arsalar'])}, adressiz dolgu "
                     f"{sum(1 for r_ in arsa['arsalar'] if not r_['adres'] and not r_['sahip'])}); köşe {arsa['kose']}, "
                     f"daralan {arsa['daralan']}, düşen {arsa['dusen']} (kareleri komşu arsaya {arsa['aktarilan']}); arka bahçe / avlu "
                     f"karesi {arka_say}")
        rapor.append("arsa tipi: " + ", ".join(f"{k} {v}" for k, v in sorted(say_tip.items())) + " | tür: " +
                     ", ".join(f"{k} {v}" for k, v in sorted(say_t.items())))
        rapor.append("arsa denetimi: " + json.dumps(arsa_denetim, ensure_ascii=False))
        rapor.append(f"arsalar.json {arsa_boyut / 1e6:.2f} MB, {t_arsa:.1f} s")
    rapor.append(f"yerlesim.json {boyut / 1e6:.2f} MB, graf {t_graf:.1f} s, toplam {time.time() - t0:.1f} s")
    print("\n".join(rapor))

    if not a.onizleme_yok:
        os.makedirs(a.onizleme, exist_ok=True)
        sonuc = dict(kenar=kenar, dugum=dugum, tur=tur, halka=halka, tasit=tasit, kaldirim=[(k, Q) for k, _, Q in kaldirim],
                     kavsak=kv, kavsak_kaldirim=kk, dolgu=dolgu, yetim=yetim, isaret=isaret)
        # kırmızı: kaldırımda olmayan kare merkezi; geniş kaldırım denemesinde kaldırım dışı, dar kaldırımda oturtma menzili dışı örnek
        uzak_n = list(d_noktalar) if a.genis_kaldirim else list(ornek[lane > YOL_OTURT])
        eks = np.array(uzak_n + list(eksik_merkez)) if (uzak_n or len(eksik_merkez)) else None
        onizleme(plan, sonuc, os.path.join(a.onizleme, "sehir.png"), 8, eksik=eks)
        mx, my = plan.p.get("merkez", [plan.W // 2, plan.H // 2])
        onizleme(plan, sonuc, os.path.join(a.onizleme, "merkez.png"), 40, (mx - 14, my - 12, mx + 14, my + 12), True, eks)
        cx, cy = capraz_semt(kenar)
        onizleme(plan, sonuc, os.path.join(a.onizleme, "capraz.png"), 40, (cx - 14, cy - 12, cx + 14, cy + 12), True, eks)
        if a.pencere:
            px_, py_, r_ = a.pencere
            onizleme(plan, sonuc, os.path.join(a.onizleme, "pencere.png"), 40 if r_ <= 15 else 20,
                     (px_ - r_, py_ - r_, px_ + r_, py_ + r_), True, eks)
        if arsa is not None:
            import c4_arsalar
            yl = dict(kaldirim=[Q for _, _, Q in kaldirim], kk=kk, tasit=[Q for _, Q in tasit], kv=[Q for _, Q in kv])
            yl["kk"] = [Q for _, Q in kk]
            c4_arsalar.onizleme(plan, kenar, yl, arsa, os.path.join(a.onizleme, "arsa_sehir.png"), 8)
            c4_arsalar.onizleme(plan, kenar, yl, arsa, os.path.join(a.onizleme, "arsa_merkez.png"), 40,
                                (mx - 14, my - 12, mx + 14, my + 12))
            c4_arsalar.onizleme(plan, kenar, yl, arsa, os.path.join(a.onizleme, "arsa_capraz.png"), 40,
                                (cx - 14, cy - 12, cx + 14, cy + 12))
            for ad_, harf_ in (("sanayi", "W"), ("banliyo", "E"), ("park", "P")):
                qx, qy = semt_penceresi(plan, harf_)
                c4_arsalar.onizleme(plan, kenar, yl, arsa, os.path.join(a.onizleme, f"arsa_{ad_}.png"), 40,
                                    (qx - 12, qy - 10, qx + 12, qy + 10))
            if a.pencere:
                c4_arsalar.onizleme(plan, kenar, yl, arsa, os.path.join(a.onizleme, "arsa_pencere.png"), 40 if r_ <= 15 else 20,
                                    (px_ - r_, py_ - r_, px_ + r_, py_ + r_))
        with open(os.path.join(a.onizleme, "denetim.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(rapor) + f"\nçapraz semt penceresi merkezi: {cx:.0f}, {cy:.0f}\n")
            if len(eksik_merkez):
                f.write("eksik kare merkezleri: " + ", ".join(f"({int(x)},{int(y)})" for x, y in eksik_merkez) + "\n")
    return 0


def semt_penceresi(plan, harf):
    """Önizleme penceresi: o semt harfinin (park için park karesinin) yola bakan karelerinin en yoğun olduğu 24 × 20'lik bölge."""
    yog = defaultdict(int)
    for y in range(plan.H):
        for x in range(plan.W):
            z = plan.zone[y, x]
            hedef = (z == "P" or plan.harf[y, x] == "P") if harf == "P" else z == harf
            if hedef and not plan.yol[y, x] and any(plan.yolmu(x + dx, y + dy) for dx, dy in YON):
                yog[(x // 6, y // 6)] += 1
    best, bv = (plan.W // 2, plan.H // 2), -1
    for (hx, hy) in sorted(yog):
        v = sum(yog.get((hx + dx, hy + dy), 0) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        if v > bv:
            bv, best = v, (hx * 6 + 3, hy * 6 + 3)
    return best


def capraz_semt(kenar):
    """Eksenlere en açılı (≈45°) yol boyunun en yoğun olduğu 24 × 24'lük pencere (sokak / cadde)."""
    yog = defaultdict(float)
    for e in kenar:
        P = e["P"]
        for a, b in zip(P, P[1:]):
            v = b - a
            L = math.hypot(*v)
            if L < 1e-6:
                continue
            ang = math.degrees(math.atan2(abs(v[1]), abs(v[0])))
            agirlik = 1.0 - abs(ang - 45) / 45
            m = (a + b) / 2
            yog[(int(m[0] // 8), int(m[1] // 8))] += L * max(0.0, agirlik) ** 2
    best, bv = (72, 67), -1
    for (hx, hy), _ in yog.items():
        v = sum(yog.get((hx + dx, hy + dy), 0) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        if v > bv:
            bv, best = v, (hx * 8 + 4, hy * 8 + 4)
    return best


if __name__ == "__main__":
    sys.exit(main())
