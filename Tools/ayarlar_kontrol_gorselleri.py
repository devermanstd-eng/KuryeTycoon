# -*- coding: utf-8 -*-
"""
Ayarlar ekranının (atölye sahnesi, ayar defterinin kâğıt sayfası) kontrol görselleri. Render yok: numpy + PIL ile çizilir.
Çıktı: Resources/UI/AyarlarKontrol/ (AyarlarSahne.uss ve AyarlarToon.uss kullanır). Her görselin klasik (yumuşak gölgeli) ve
toon (düz renk, sert kademe, lacivert kontur) hali var; "_toon" ekli olan toon'unki.

  tabela(.png / _toon)   "← Ana menü": duvara dört vidayla tutturulmuş, işlemeli eski pirinç isim plakası (kenar pahı, kabartma
                         çift çerçeve, uçlarda kıvrım süslemesi, yazı alanında gravür taraması, yarıklı vidalar, fırça izi,
                         çukurlarda patina). 2x çizilir; 9 dilim: sol / sağ 96, üst / alt 50 (USS'te ölçek 0.5); ortası yatayda
                         değişmez (uzayınca bozulmaz). Malzeme: TABELA_MALZEME ("pirinc" / "nikel").
  tabela_golge(.png) / tabela_toon_golge   plakanın duvara düşen gölgesi (ayrı öğe: fare üstünde uzar, koyulaşır). 9 dilim: 40'ar.
  tabela_parlama(.png) / tabela_toon_parlama   fare üstünde plakanın üzerinden soldan sağa geçen ışık süzmesi (eğik bant;
                         UiAyarlarTabela.cs kaydırır, plakanın yüzüne kırpılır).
  bant(.png / _toon)     bölüm başlığı: deftere yapıştırılmış kâğıt bant (yırtık uçlu). 9 dilim: sol / sağ 30.
  fosfor.png             seçili öğenin fosforlu kalem sürüşü: BEYAZ maske (rengi USS'te tint ile). 9 dilim: sol / sağ 30.
  tik.png                onay kutusundaki tükenmez kalem tiki: BEYAZ maske (rengi USS'te).
  ray(.png / _toon)      kaydırıcının metal rayı (oluklu çelik çubuk, uçlarında vida). 9 dilim: sol / sağ 40.
  topuz(.png / _toon)    kaydırıcının tutamağı: mikser fader başlığı (sarı-turuncu, tırtıklı, beyaz çizgi).
  tus(.png / _toon)      klavye tuşu (keycap): açık gri, rengi USS'te tint ile (normal krem, dinlenirken sarı). 9 dilim: sol / sağ
                         26, üst 20, alt 40.

Kullanım (repo kökünden): python3 Tools/ayarlar_kontrol_gorselleri.py [--onizleme /tmp/onizleme.png]
    [--tabela-onizleme /tmp/plaka.png [klasik_ekran.jpg [toon_ekran.jpg]]]   plaka yakından (normal / fare üstünde / basılı,
    nikel seçeneği, uzun diller) + (verilirse) ekran görüntüsünde yerinde
"""
import math
import os
import sys

import numpy as np
from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "Resources", "UI", "AyarlarKontrol")
SS = 4   # süper örnekleme (kenarlar yumuşak)
RNG = np.random.default_rng(20261221)

LACIVERT = (36, 26, 58)


# ---------------------------------------------------------------------------------------------------------------- yardımcılar

def izgara(w, h):
    """Süper örneklenmiş piksel merkezleri (son çıktının pikseli cinsinden)."""
    ys, xs = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32)
    return (xs + 0.5) / SS, (ys + 0.5) / SS


def kuculte(a, w, h):
    """(h*SS, w*SS, k) → (h, w, k): kutu ortalaması (alfa ön-çarpımlı)."""
    k = a.shape[2]
    return a.reshape(h, SS, w, SS, k).mean(axis=(1, 3))


def yuvarlak_kutu(x, y, x0, y0, x1, y1, r):
    """İşaretli mesafe: içeride negatif."""
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    hx, hy = (x1 - x0) * 0.5 - r, (y1 - y0) * 0.5 - r
    qx, qy = np.abs(x - cx) - hx, np.abs(y - cy) - hy
    dis = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2)
    return dis + np.minimum(np.maximum(qx, qy), 0) - r


def daire(x, y, cx, cy, r):
    return np.sqrt((x - cx) ** 2 + (y - cy) ** 2) - r


def kapsa(d, yumusak=0.6):
    """Mesafeden kaplama (0–1)."""
    return np.clip(0.5 - d / yumusak, 0, 1)


class Tuval:
    """Ön-çarpımlı RGBA katman yığını (süper örnekli)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.x, self.y = izgara(w, h)
        self.a = np.zeros((h * SS, w * SS, 4), np.float32)

    def boya(self, kap, renk, opak=1.0):
        """kap: 0–1 kaplama; renk: (r, g, b) 0–255 ya da (H, W, 3) dizi."""
        kap = np.clip(kap, 0, 1) * opak
        r = np.asarray(renk, np.float32) / 255.0
        if r.ndim == 1:
            r = r[None, None, :]
        a = kap[..., None]
        self.a[..., :3] = self.a[..., :3] * (1 - a) + r * a
        self.a[..., 3:] = self.a[..., 3:] * (1 - a) + a

    def kaydet(self, ad):
        o = kuculte(self.a, self.w, self.h)
        al = o[..., 3:]
        rgb = np.where(al > 1e-5, o[..., :3] / np.maximum(al, 1e-5), 0)
        img = np.concatenate([rgb, al], axis=2)
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(CIKTI, ad + ".png"))
        return ad


def bulanik(a, r):
    """Kutu bulanıklığı (2 geçiş), süper örnekli dizide; r çıktı pikseli."""
    r = int(r * SS)
    if r < 1:
        return a
    out = a.astype(np.float32)
    for _ in range(2):
        for ax in (0, 1):
            pad = [(0, 0)] * out.ndim
            pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(out, pad, mode="edge"), axis=ax)
            n = out.shape[ax]
            out = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, np.arange(0, n), axis=ax)) / (2 * r + 1)
    return out


def kaydir(a, dx, dy):
    dx, dy = int(round(dx * SS)), int(round(dy * SS))
    return np.roll(np.roll(a, dy, axis=0), dx, axis=1)


def gurultu(h, w, olcek, rng=None):
    """Düzgün değer gürültüsü (0–1), olcek: çıktı pikseli başına hücre; rng verilmezse ortak RNG."""
    gh, gw = int(h / olcek) + 3, int(w / olcek) + 3
    g = (RNG if rng is None else rng).random((gh, gw)).astype(np.float32)
    img = Image.fromarray((g * 255).astype(np.uint8)).resize((int(w * SS + olcek * SS * 3), int(h * SS + olcek * SS * 3)), Image.BICUBIC)
    return np.asarray(img, np.float32)[: h * SS, : w * SS] / 255.0


def karis(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def tam(renk, t):
    """Sabit rengi tuval boyunda diziye çevirir."""
    return np.broadcast_to(np.asarray(renk, np.float32), t.x.shape + (3,)).copy()


# ---------------------------------------------------------------------------------------------------------------- işlemeli metal plaka
# "← Ana menü": duvara dört vidayla tutturulmuş, işlemeli eski pirinç isim plakası (tezgâh makinelerinin / kasaların üstündeki
# dökme-pres plakalar gibi; yazı USS'te, kazınmış koyu dolgu). Önce bir YÜKSEKLİK HARİTASI kurulur (kenar pahı, kabartma dış
# çerçeve, oluk, vidaların çevresinden dolanan ince iç çerçeve, çukur yazı alanı ve gravür taraması, uçlarda kabartma kıvrım
# süslemesi, yarıklı vidalar); klasik hali bu haritanın eğiminden ışıklandırılır (üstten atölye ışığı: metalik geçiş, pahlarda
# parlama, çukurlarda patina, çıkıntılarda aşınma parlaklığı, yatay fırça izi), toon hali aynı haritadan üç düz kademe + koyu
# lacivert kontur olarak boyanır. Parçalar ayrı görseller (UiAyarlarTabela.cs yerleştirir): plaka (9 dilim), duvara düşen
# gölgesi (9 dilim; fare üstünde uzar ve koyulaşır), fare üstünde soldan sağa kayan ışık süzmesi.
# ORTA ŞERİT YATAYDA DEĞİŞMEZ (orta_sabit): 9 dilimin ortası uzayınca desen bozulmaz; süslemeler ve vidalar uç dilimlerinde.

TABELA_W, TABELA_H = 360, 112          # USS'te ölçek 0.5 (2x): 180 × 56 (yazıya göre ortası uzar)
TB_PAY = 2.0                           # görselin kenarındaki saydam pay (kenar yumuşatması)
TB_R = 7.0                             # köşe yuvarlağı
TB_DILIM_X, TB_DILIM_Y = 96, 50        # 9 dilim: sol / sağ, üst / alt (USS'te 48 / 25 px)
TB_VIDA, TB_VIDA_R = 21.0, 6.4         # vida merkezinin görselin kenarından uzaklığı, baş yarıçapı
TB_VIDA_ACI = (28.0, -52.0, -16.0, 64.0)   # yarıkların açısı (sol üst, sağ üst, sol alt, sağ alt): elle sıkılmış, hepsi ayrı
TABELA_MALZEME = "pirinc"              # "pirinc" (varsayılan) ya da "nikel"; değiştirip betiği yeniden çalıştır

# malzeme: aydınlığa göre renk rampası (0 gölge … 1+ parlama), çukurların patinası, toon'un üç kademesi + iç çizgi rengi
METAL = {
    "pirinc": dict(rampa=((0.00, (46, 28, 12)), (0.28, (118, 80, 30)), (0.52, (190, 144, 60)), (0.76, (232, 196, 106)),
                          (1.00, (255, 238, 184)), (1.30, (255, 252, 236))),
                   patina=(50, 42, 24), pas=(96, 112, 84),
                   toon=((252, 224, 140), (242, 188, 78), (196, 134, 46)), toon_cizgi=(140, 84, 26), toon_zemin=(232, 172, 62)),
    "nikel": dict(rampa=((0.00, (26, 26, 30)), (0.28, (84, 86, 92)), (0.52, (150, 154, 160)), (0.76, (206, 210, 214)),
                         (1.00, (244, 246, 248)), (1.30, (255, 255, 255))),
                  patina=(36, 32, 30), pas=(92, 88, 78),
                  toon=((236, 240, 248), (190, 196, 214), (138, 144, 170)), toon_cizgi=(92, 96, 128), toon_zemin=(176, 182, 202)),
}


def gurultu2(h, w, ox, oy, rng):
    """Yönlü değer gürültüsü (0–1): hücre ox × oy çıktı pikseli (fırça izi için yatayda uzun)."""
    gh, gw = int(h / oy) + 3, int(w / ox) + 3
    g = rng.random((gh, gw)).astype(np.float32)
    img = Image.fromarray((g * 255).astype(np.uint8)).resize((int((w + ox * 3) * SS), int((h + oy * 3) * SS)), Image.BICUBIC)
    return np.asarray(img, np.float32)[: h * SS, : w * SS] / 255.0


def yum(t):
    """Yumuşak basamak (0–1)."""
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def orta_maske(n, w=TABELA_W, dilim=TB_DILIM_X, gecis=26.0):
    """(1, n): uç dilimlerinde 0, orta şeritte 1; dilim sınırından 6 px önce 1'e varır (süper örnekli sütunlar)."""
    xs = (np.arange(n, dtype=np.float32) + 0.5) / SS
    kenar = np.minimum(xs, w - xs)
    return yum((kenar - (dilim - gecis)) / (gecis - 6.0))[None, :]


def orta_sabit(a):
    """Orta şerit yatayda değişmesin: a'yı (H, W) dilim sınırına yaklaşırken orta sütunun profiline çevirir."""
    m = orta_maske(a.shape[1])
    return a * (1 - m) + a[:, a.shape[1] // 2: a.shape[1] // 2 + 1] * m


def yol_mesafe(x, y, nok, yar):
    """Kalınlığı değişen yol (nok: (N, 2) noktalar, yar: (N,) yarıçaplar) → işaretli mesafe (içeride eksi)."""
    d = np.full(x.shape, 1e6, np.float32)
    for i in range(len(nok) - 1):
        (ax, ay), (bx, by) = nok[i], nok[i + 1]
        if abs(ax - bx) + abs(ay - by) < 1e-6:
            continue
        sd, h = segment_mesafe(x, y, ax, ay, bx, by)
        d = np.minimum(d, sd - (yar[i] * (1 - h) + yar[i + 1] * h))
    return d


def bezier(p0, p1, p2, p3, n=20):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, np.float32)[None, :] for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def kivrim_mesafe(x, y):
    """Sol uçtaki kıvrım süslemesinin (scrollwork) işaretli mesafesi; x, y görselin pikseli. Yatay eksene (plakanın ortası)
    göre simetrik: üst yarısı çizilir, alt yarısı aynalanır. Parçalar: uçtaki gülce, ondan çıkıp vidaya doğru sarılan ana
    sarmal (ucu topuz), eksende yazıya doğru sivrilen yaprak, yapraktan ayrılan ince filiz (ucu topuz) ve iki boncuk."""
    orta = TABELA_H / 2.0
    ya = orta - np.abs(y - orta)          # alt yarı üste katlanır
    d = np.full(x.shape, 1e6, np.float32)
    # ana sarmal: sap gülceden çıkar, yukarı döner, saat yönünde içe sarılır
    cx, cy, r0, r1, tur = 51.0, 37.0, 11.2, 3.0, 1.25
    t = np.linspace(0, 1, 56)
    aci = np.pi + tur * 2 * np.pi * t
    r = r0 + (r1 - r0) * t ** 0.8
    sarmal = np.stack([cx + r * np.cos(aci), cy + r * np.sin(aci)], 1)
    sap = bezier((24.5, orta - 1.0), (33.0, orta - 1.5), (cx - r0, orta - 7.0), (cx - r0, cy), 18)
    nok = np.concatenate([sap, sarmal[1:]], 0)
    yar = np.concatenate([np.linspace(1.6, 3.2, len(sap)), 3.2 - 1.7 * t[1:] ** 0.9], 0)
    d = np.minimum(d, yol_mesafe(x, ya, nok, yar))
    d = np.minimum(d, daire(x, ya, sarmal[-1, 0], sarmal[-1, 1], 2.9))                 # sarmalın ucundaki topuz
    # sarmalın sırtından dışarı (sola yukarı) kıvrılan küçük yaprak
    yap = bezier((41.0, 31.0), (37.0, 27.0), (36.0, 24.0), (38.5, 21.5), 12)
    d = np.minimum(d, yol_mesafe(x, ya, yap, 2.4 * np.sin(np.linspace(0.25, 1.0, len(yap)) * np.pi) ** 0.8 + 0.3))
    # eksendeki yaprak: gülceden yazıya doğru sivrilir (damla)
    tt = np.linspace(0, 1, 28)
    yaprak = np.stack([31.0 + 37.0 * tt, np.full_like(tt, orta)], 1)
    d = np.minimum(d, yol_mesafe(x, ya, yaprak, 4.2 * np.sin(np.pi * tt ** 0.55) ** 0.9 * (1 - 0.25 * tt) + 0.2))
    # filiz: yaprağın sırtından ayrılır, sarmalın altından sağa yukarı kıvrılır
    filiz = bezier((44.0, orta - 2.5), (54.0, orta - 4.5), (65.0, orta - 6.5), (67.5, orta - 13.5), 18)
    d = np.minimum(d, yol_mesafe(x, ya, filiz, np.linspace(2.0, 1.2, len(filiz))))
    d = np.minimum(d, daire(x, ya, 67.2, orta - 15.4, 2.6))
    # boncuklar (sarmalın sağında) ve uçtaki gülce
    d = np.minimum(d, daire(x, ya, 66.5, 26.5, 1.9))
    d = np.minimum(d, daire(x, ya, 71.5, 30.5, 1.3))
    d = np.minimum(d, daire(x, y, 25.0, orta, 4.3))
    return d


def plaka_kur(t):
    """Plakanın geometrisi: işaretli mesafeler ve yükseklik haritası (piksel). Döner: sözlük (govde, h, zemin, kabartma,
    susleme mesafesi, vida maskesi ve yarık maskesi, vidaların yeri)."""
    x, y = t.x, t.y
    W, H = float(TABELA_W), float(TABELA_H)
    govde = yuvarlak_kutu(x, y, TB_PAY, TB_PAY, W - TB_PAY, H - TB_PAY, TB_R)
    ic = -govde
    vidalar = ((TB_VIDA, TB_VIDA), (W - TB_VIDA, TB_VIDA), (TB_VIDA, H - TB_VIDA), (W - TB_VIDA, H - TB_VIDA))
    # kenar pahı + kabartma dış çerçeve (yarım yuvarlak) + oluk
    h = 2.2 * yum(ic / 3.0)
    h = h + 1.5 * np.sqrt(np.clip(1 - ((ic - 6.4) / 3.0) ** 2, 0, 1))
    oluk = np.exp(-((ic - 10.5) / 1.15) ** 2)
    h = h - 0.75 * oluk
    # ince iç çerçeve: köşelerde vidaların çevresinden dolanır (çeyrek daire oyuk)
    cer = yuvarlak_kutu(x, y, 14.5, 14.5, W - 14.5, H - 14.5, 3.0)
    for (vx, vy) in vidalar:
        cer = np.maximum(cer, 11.8 - np.sqrt((x - vx) ** 2 + (y - vy) ** 2))
    ic_cerceve = np.sqrt(np.clip(1 - ((cer + 1.7) / 1.7) ** 2, 0, 1))
    h = h + 1.15 * ic_cerceve
    zemin = yum((-cer - 3.3) / 1.5)                      # 1: çukur yazı alanı
    h = h - 0.9 * zemin
    # kıvrım süslemesi: solda hesaplanır, sağa aynalanır (ızgara ortaya göre simetrik)
    n = int(TB_DILIM_X * SS)
    sus = np.full(x.shape, 1e6, np.float32)
    sol = kivrim_mesafe(x[:, :n], y[:, :n])
    sus[:, :n] = sol
    sus[:, -n:] = sol[:, ::-1]
    kabartma = yum(-sus / 1.5 + 0.15) * zemin
    h = h + 1.6 * kabartma
    # yaprağın orta damarı (kazınmış ince çizgi)
    orta = H / 2.0
    damar = np.minimum(segment_mesafe(x, y, 36.0, orta, 59.0, orta)[0], segment_mesafe(x, y, W - 36.0, orta, W - 59.0, orta)[0])
    damar = np.exp(-(damar / 0.55) ** 2)
    h = h - 0.55 * damar
    # yazı alanının gravür taraması: ince yatay çizgiler (orta şerit uzayınca bozulmaz)
    tarama = np.sin(y * 2 * np.pi / 6.0) * zemin * (1 - yum(-sus / 2.5 + 0.8))
    h = h + 0.075 * tarama
    # vidalar: havşa oluğu, bombeli baş, yarık
    vida_m = np.zeros_like(x)
    yarik_m = np.zeros_like(x)
    for (vx, vy), aci in zip(vidalar, TB_VIDA_ACI):
        r = np.sqrt((x - vx) ** 2 + (y - vy) ** 2)
        h = h - 0.9 * np.exp(-((r - TB_VIDA_R - 0.9) / 0.9) ** 2)
        m = kapsa(r - TB_VIDA_R, 1.0)
        a = math.radians(aci)
        u = (x - vx) * math.cos(a) + (y - vy) * math.sin(a)
        v = -(x - vx) * math.sin(a) + (y - vy) * math.cos(a)
        yarik = yum((1.25 - np.abs(v)) / 0.8) * (np.abs(u) < TB_VIDA_R + 1)
        bas = 1.7 + 1.5 * np.sqrt(np.clip(1 - (r / (TB_VIDA_R + 0.4)) ** 2, 0, 1)) - 1.7 * yarik
        h = h * (1 - m) + bas * m
        vida_m = np.maximum(vida_m, m)
        yarik_m = np.maximum(yarik_m, yarik * m)
    return dict(govde=govde, ic=ic, h=h, zemin=zemin, kabartma=kabartma, sus=sus, cer=cer, oluk=oluk, damar=damar,
                ic_cerceve=ic_cerceve, vida=vida_m, yarik=yarik_m, vidalar=vidalar)


def rampa_renk(e, rampa):
    """Aydınlık (H, W) → renk (H, W, 3): parça parça doğrusal rampa."""
    xs = [p[0] for p in rampa]
    return np.stack([np.interp(e, xs, [p[1][k] for p in rampa]) for k in range(3)], axis=2).astype(np.float32)


def tabela(toon, malzeme=None, kaydet=True):
    """Plaka. 9 dilim: sol / sağ 96, üst / alt 50 (vidalar, kıvrım süslemeleri, çizik ve lekeler uç dilimlerinde; ortada yalnız
    yatay çerçeve çizgileri, gravür taraması ve fırça izi: uzayınca bozulmaz). kaydet=False: dosyaya yazmaz, resmi döner
    (önizlemede nikel seçeneği)."""
    mal = METAL[malzeme or TABELA_MALZEME]
    # doku kendi üretecinden; eski emaye tabela ortak RNG'den bir tane çekiyordu: sonraki görseller (bant, ray…) değişmesin
    rng = np.random.default_rng(1224)
    if not toon and kaydet:
        RNG.random((int(140 / 1.5) + 3, int(420 / 1.5) + 3))
    t = Tuval(TABELA_W, TABELA_H)
    x, y = t.x, t.y
    W, H = float(TABELA_W), float(TABELA_H)
    g = plaka_kur(t)
    govde, h = g["govde"], g["h"]
    egy, egx = np.gradient(h)
    egx, egy = egx * SS, egy * SS                       # eğim (piksel başına)
    # ışık üstten, çok az sağdan: yukarı (ve sağa) bakan yüzler aydınlık
    yon = 0.85 * egy - 0.26 * egx
    ad = "tabela_toon" if toon else "tabela"

    if toon:
        acik, orta_r, koyu = (np.asarray(c, np.float32) for c in mal["toon"])
        cizgi = mal["toon_cizgi"]
        t.boya(kapsa(govde), LACIVERT)
        ic = kapsa(govde + 3.0)
        renk = np.broadcast_to(orta_r, x.shape + (3,)).copy()
        renk = karis(renk, np.asarray(mal["toon_zemin"], np.float32), kapsa(0.5 - g["zemin"], 0.2))
        renk = karis(renk, acik, kapsa(g["sus"], 1.0) * g["zemin"])                       # kabartma süsün yüzü açık
        renk = np.where((yon > 0.20)[..., None], acik, renk)
        renk = np.where((yon < -0.20)[..., None], koyu, renk)
        t.boya(ic, renk)
        t.boya(kapsa(np.abs(g["ic"] - 10.5) - 0.9) * ic, cizgi)                            # çerçeve oluğu
        t.boya(kapsa(np.abs(g["sus"] - 0.9) - 0.7) * g["zemin"], cizgi)                   # süslemenin çevre çizgisi
        t.boya(kapsa(0.5 - g["damar"], 0.3) * ic, cizgi)
        # üst pahta parlak çizgi, yazı alanının üstünde ince ışık şeridi (yatay: orta uzayınca bozulmaz)
        t.boya(kapsa(np.abs(g["ic"] - 4.6) - 0.8) * (y < H * 0.3) * (x > 14) * (x < W - 14), (255, 248, 214))
        for (vx, vy), aci in zip(g["vidalar"], TB_VIDA_ACI):
            r = np.sqrt((x - vx) ** 2 + (y - vy) ** 2)
            t.boya(kapsa(r - TB_VIDA_R - 1.6), LACIVERT)
            t.boya(kapsa(r - TB_VIDA_R + 0.4), orta_r)
            t.boya(kapsa(r - TB_VIDA_R + 0.4) * (y < vy - 0.5 + (x - vx) * 0.3), acik)
            a = math.radians(aci)
            v = -(x - vx) * math.sin(a) + (y - vy) * math.cos(a)
            t.boya(kapsa(np.abs(v) - 1.1) * kapsa(r - TB_VIDA_R + 0.4), LACIVERT)
        return t.kaydet(ad) if kaydet else t

    # ---- klasik: eskimiş metal
    v = np.clip((y - TB_PAY) / (H - 2 * TB_PAY), 0, 1)
    firca = orta_sabit(gurultu2(TABELA_H, TABELA_W, 110.0, 0.5, rng))         # ince, uzun yatay fırça izi
    firca2 = orta_sabit(gurultu2(TABELA_H, TABELA_W, 46.0, 1.5, rng))
    bulut = orta_sabit(gurultu2(TABELA_H, TABELA_W, 80.0, 26.0, rng))
    kir_g = gurultu2(TABELA_H, TABELA_W, 26.0, 12.0, rng)
    tane = gurultu(TABELA_H, TABELA_W, 1.1, rng)
    uc = 1 - orta_maske(x.shape[1])                                           # uç dilimleri (yatayda değişen ayrıntı yalnız burada)
    duz = 1 - np.clip(np.abs(egy) * 2.2 + np.abs(egx) * 2.2, 0, 1)            # düz yüzeyler (fırça izi burada belirgin)
    # düz yüzeyin yansıttığı oda: üstte lambanın geniş parlak bandı, aşağı doğru koyulaşır, en altta tezgâhtan zayıf geri ışık
    e = 0.50 + 0.26 * np.exp(-((v - 0.26) / 0.19) ** 2) - 0.17 * v + 0.07 * np.exp(-((v - 0.88) / 0.09) ** 2)
    e = e + yon
    # pahlarda keskin parlama: eğimi lambaya denk gelen yüzler
    e = e + 0.42 * np.exp(-((egy - 0.55) / 0.22) ** 2 - (egx / 0.6) ** 2)
    e = e * (1 + (0.20 * (firca - 0.5) + 0.12 * (firca2 - 0.5)) * (0.45 + 0.55 * duz)) + 0.10 * (bulut - 0.5)
    zem = g["zemin"] * (1 - g["kabartma"])
    e = e * (1 - zem) + (0.60 + 0.62 * (e - 0.56)) * zem                      # yazı alanının zemini saten: açık ve az kontrast (yazı okunsun)
    # çukurlar (oluk, süslemenin dibi, vida havşası) koyu; çıkıntılar (çerçeve sırtı, kabartma) elle silinmiş gibi parlak
    hb = bulanik(h, 2.0)
    cukur = np.clip((hb - h) / 0.55, 0, 1)
    cikinti = np.clip((h - hb) / 0.6, 0, 1)
    e = e * (1 - 0.30 * cukur) + 0.13 * cikinti
    e = e - 0.5 * g["yarik"]
    # vida başı: plakadan biraz ayrı ton (ayrı parça), sağ üstünde küçük parlama
    e = e + g["vida"] * 0.04
    renk = rampa_renk(np.clip(e, 0, 1.3), mal["rampa"])
    # patina: çukurlarda ve köşelerde koyu kahve-yeşil; vida çevrelerinde ve süslemenin dibinde biraz yeşilimsi pas
    kir = uc * np.clip((kir_g - 0.50) * 2.4, 0, 1) * np.clip(1 - g["ic"] / 30.0, 0.25, 1)
    pat = np.clip(0.90 * cukur + 0.75 * kir * (1 - cikinti), 0, 1)
    renk = karis(renk, np.asarray(mal["patina"], np.float32), 0.62 * pat)
    vida_cevre = np.zeros_like(x)
    for (vx, vy) in g["vidalar"]:
        r = np.sqrt((x - vx) ** 2 + (y - vy) ** 2)
        vida_cevre = np.maximum(vida_cevre, np.exp(-((r - TB_VIDA_R - 1.2) / 1.6) ** 2))
    pas = np.clip(vida_cevre * (0.4 + 0.9 * kir_g) + 0.5 * yum(-g["sus"] / 2.0 + 1.2) * (1 - g["kabartma"]) * g["zemin"] * kir_g, 0, 1)
    renk = karis(renk, np.asarray(mal["pas"], np.float32), 0.34 * pas)
    # ince taneler / çukurcuklar ve birkaç kılcal çizik (uç dilimlerinde)
    renk = renk * (1 - 0.22 * uc * np.clip((tane - 0.80) * 5, 0, 1) * (1 - g["vida"]))[..., None]
    for (ax, ay, bx, by) in ((30.0, 46.0, 58.0, 50.5), (W - 78.0, 24.0, W - 50.0, 22.0), (W - 70.0, 84.0, W - 44.0, 90.0), (52.0, 86.5, 74.0, 84.0)):
        cz, _ = segment_mesafe(x, y, ax, ay, bx, by)
        renk = karis(renk, np.asarray(mal["rampa"][4][1], np.float32), kapsa(cz - 0.25, 0.7) * 0.40 * uc)
        cz2, _ = segment_mesafe(x, y, ax, ay + 0.8, bx, by + 0.8)
        renk = karis(renk, np.asarray(mal["rampa"][1][1], np.float32), kapsa(cz2 - 0.25, 0.7) * 0.30 * uc)
    t.boya(kapsa(govde - 0.6), (30, 20, 12), 0.80)            # en dışta ince koyu çizgi (duvarla temas)
    t.boya(kapsa(govde), np.clip(renk, 0, 255))
    return t.kaydet(ad) if kaydet else t


# ---------------------------------------------------------------------------------------------------------------- plakanın gölgesi
GOLGE_W, GOLGE_H = 120, 110
GOLGE_TASMA = 24                       # plakanın yüzü görselde bu kadar içeride (USS'te 12 px taşar)


def tabela_golge(toon):
    """Plakanın duvara düşen gölgesi (ayrı öğe: fare üstünde plaka kalkınca uzar ve koyulaşır, basınca altına girer).
    9 dilim: dört yandan 40 (USS'te ölçek 0.5)."""
    t = Tuval(GOLGE_W, GOLGE_H)
    x, y = t.x, t.y
    d = yuvarlak_kutu(x, y, GOLGE_TASMA, GOLGE_TASMA, GOLGE_W - GOLGE_TASMA, GOLGE_H - GOLGE_TASMA, TB_R)
    if toon:
        t.boya(kapsa(d), LACIVERT, 0.38)
        return t.kaydet("tabela_toon_golge")
    # yakın (keskin, koyu) + uzak (yaygın) iki katman: plaka duvara yapışık duruyor
    a = 0.58 * bulanik(kapsa(d + 1.0), 2.2) + 0.42 * bulanik(kapsa(d + 3.0), 6.0)
    t.boya(a, (14, 9, 12), 0.86)
    return t.kaydet("tabela_golge")


# ---------------------------------------------------------------------------------------------------------------- ışık süzmesi
PARLAMA_W, PARLAMA_H = 128, 112        # USS'te 64 × plakanın boyu; koddan soldan sağa kaydırılır (plakanın yüzüne kırpılır)


def tabela_parlama(toon):
    """Fare üstünde plakanın üzerinden geçen ışık süzmesi: eğik (üstü sağa yatık) parlak bant + yanında ince ikinci bant;
    kenarlarda tamamen saydam. Klasik yumuşak, toon sert kenarlı."""
    t = Tuval(PARLAMA_W, PARLAMA_H)
    x, y = t.x, t.y
    u = (x - PARLAMA_W * 0.44) + (y - PARLAMA_H / 2) * 0.40
    if toon:
        a = np.maximum(kapsa(np.abs(u) - 8.0) * 0.50, kapsa(np.abs(u - 19.0) - 2.6) * 0.50)
        t.boya(a, (255, 255, 255))
        return t.kaydet("tabela_toon_parlama")
    a = 0.60 * np.exp(-(u / 12.0) ** 2) + 0.30 * np.exp(-((u - 27.0) / 4.0) ** 2)
    t.boya(a, (255, 250, 230))
    return t.kaydet("tabela_parlama")


# ---------------------------------------------------------------------------------------------------------------- kâğıt bant

BANT_W, BANT_H = 340, 84


def yirtik_uc(y, h, sol, adim=5.0, derin=6.0, tohum=0):
    """Bandın yırtık ucu: y'ye göre x kayması (dişli, düzensiz)."""
    rng = np.random.default_rng(tohum)
    n = int(h / adim) + 3
    nok = rng.random(n) * derin
    nok[::2] *= 0.35
    xs = np.arange(n) * adim
    return np.interp(y, xs, nok)


def bant(toon):
    t = Tuval(BANT_W, BANT_H)
    x, y = t.x, t.y
    pay_ust, pay_alt = 6, 12
    x0, x1 = 6.0, BANT_W - 8.0
    sol = x0 + yirtik_uc(y, BANT_H, True, tohum=3)
    sag = x1 - yirtik_uc(y, BANT_H, False, tohum=7)
    # hafif dalgalı üst / alt kenar
    ust = pay_ust + 0.8 * np.sin(x / 23.0)
    alt = BANT_H - pay_alt + 0.8 * np.sin(x / 31.0 + 1.3)
    d = np.maximum.reduce([sol - x, x - sag, ust - y, y - alt])
    kap = kapsa(d, 0.8)
    if toon:
        golge = kapsa(np.maximum.reduce([sol + 3 - x, x - sag - 3, ust + 4 - y, y - alt - 4]), 0.8)
        t.boya(golge, LACIVERT, 0.22)
        renk = tam((248, 202, 88), t)
        renk = np.where((y > alt - 7)[..., None], np.asarray((226, 170, 60), np.float32), renk)
        renk = np.where((y < ust + 4)[..., None], np.asarray((252, 222, 140), np.float32), renk)
        t.boya(kap, renk)
    else:
        golge = bulanik(kapsa(np.maximum.reduce([sol + 1 - x, x - sag - 1, ust + 2.5 - y, y - alt - 2.5]), 0.8), 2.2)
        t.boya(golge, (60, 46, 30), 0.30)
        # krep kâğıdın ince kırışıkları (dikey) ve lifler
        kiris = gurultu(BANT_H, BANT_W, 1.0)
        kiris = 0.5 * kiris + 0.5 * np.sin(x * 2.3 + gurultu(BANT_H, BANT_W, 6.0) * 6.0) * 0.5 + 0.25
        renk = karis(np.asarray((236, 220, 172), np.float32), np.asarray((220, 198, 140), np.float32), np.clip(kiris, 0, 1)[..., None])
        # uçlarda yırtık kenar hafif koyu ve opak
        uc = np.clip(1 - np.minimum(x - sol, sag - x) / 4.0, 0, 1)
        renk = renk * (1 - 0.10 * uc[..., None])
        t.boya(kap, renk, 0.93)
        # üst kenarda ince parlaklık
        t.boya(kap * np.clip(1 - (y - ust) / 3.0, 0, 1), (255, 250, 230), 0.5)
    return t.kaydet("bant_toon" if toon else "bant")


# ---------------------------------------------------------------------------------------------------------------- fosforlu kalem

FOSFOR_W, FOSFOR_H = 260, 80


def fosfor():
    t = Tuval(FOSFOR_W, FOSFOR_H)
    x, y = t.x, t.y
    # keski uçlu kalemin sürüşü: başı ve sonu eğik, üst / alt kenar hafif dalgalı
    egim = 0.30
    bas = 10 + (y - FOSFOR_H / 2) * egim
    son = FOSFOR_W - 10 + (y - FOSFOR_H / 2) * egim
    ust = 7 + 1.4 * np.sin(x / 19.0) + 0.8 * np.sin(x / 7.3 + 1.0)
    alt = FOSFOR_H - 7 + 1.4 * np.sin(x / 23.0 + 2.0) + 0.8 * np.sin(x / 6.1)
    d = np.maximum.reduce([bas - x, x - son, ust - y, y - alt])
    kap = kapsa(d, 1.0)
    # mürekkep: temel 0.78; yatay izler; başta ve sonda kalem durduğu için koyu birikinti; kenarlarda bir tık koyu
    iz = gurultu(FOSFOR_H, 6, 1.0)[:, :1]
    iz = np.asarray(Image.fromarray((iz[:, 0:1] * 255).astype(np.uint8).repeat(FOSFOR_W * SS, axis=1)), np.float32)[:, :] / 255.0
    yogun = 0.74 + 0.10 * (iz - 0.5)
    yogun += 0.20 * np.clip(1 - (x - bas) / 9.0, 0, 1) + 0.16 * np.clip(1 - (son - x) / 7.0, 0, 1)
    yogun += 0.10 * np.clip(1 - np.minimum(y - ust, alt - y) / 4.0, 0, 1)
    t.boya(kap * np.clip(yogun, 0, 1), (255, 255, 255))
    return t.kaydet("fosfor")


# ---------------------------------------------------------------------------------------------------------------- tükenmez tik

TIK_W = 96


def segment_mesafe(x, y, ax, ay, bx, by):
    px, py = x - ax, y - ay
    vx, vy = bx - ax, by - ay
    h = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0, 1)
    return np.sqrt((px - vx * h) ** 2 + (py - vy * h) ** 2), h


def tik():
    t = Tuval(TIK_W, TIK_W)
    x, y = t.x, t.y
    # hızlı atılmış tik: kısa iniş, uzun kavisli çıkış; çıkışta kalem hafifler (incelir, solar)
    noktalar = [(16, 50), (26, 60), (38, 76), (52, 56), (68, 34), (88, 12)]
    kalinlik = [3.2, 4.0, 4.6, 4.0, 3.2, 2.0]
    yog = [0.95, 1.0, 1.0, 0.95, 0.85, 0.6]
    kap = np.zeros_like(x)
    for i in range(len(noktalar) - 1):
        (ax, ay), (bx, by) = noktalar[i], noktalar[i + 1]
        d, h = segment_mesafe(x, y, ax, ay, bx, by)
        k = kalinlik[i] * (1 - h) + kalinlik[i + 1] * h
        o = yog[i] * (1 - h) + yog[i + 1] * h
        kap = np.maximum(kap, kapsa(d - k, 1.0) * o)
    # başta küçük mürekkep damlası
    kap = np.maximum(kap, kapsa(daire(x, y, 16.5, 50.5, 4.2), 1.0))
    # tükenmezin ince izleri
    kap *= 0.88 + 0.12 * gurultu(TIK_W, TIK_W, 1.2)
    t.boya(kap, (255, 255, 255))
    return t.kaydet("tik")


# ---------------------------------------------------------------------------------------------------------------- metal ray

RAY_W, RAY_H = 300, 40


def ray(toon):
    t = Tuval(RAY_W, RAY_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = 3, 5, RAY_W - 3, RAY_H - 7
    govde = yuvarlak_kutu(x, y, x0, y0, x1, y1, 10)
    oluk = yuvarlak_kutu(x, y, x0 + 34, (y0 + y1) / 2 - 3.2, x1 - 34, (y0 + y1) / 2 + 3.2, 3.2)
    v = np.clip((y - y0) / (y1 - y0), 0, 1)
    if toon:
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 2, y0 + 4, x1 + 2, y1 + 4, 10)), LACIVERT, 0.25)
        t.boya(kapsa(govde), LACIVERT)
        renk = tam((176, 182, 204), t)
        renk = np.where((y < y0 + 10)[..., None], np.asarray((214, 220, 236), np.float32), renk)
        renk = np.where((y > y1 - 8)[..., None], np.asarray((138, 142, 170), np.float32), renk)
        t.boya(kapsa(govde + 3), renk)
        t.boya(kapsa(oluk), LACIVERT)
        for cx in (x0 + 17, x1 - 17):
            t.boya(kapsa(daire(x, y, cx, (y0 + y1) / 2, 6.5)), LACIVERT)
            t.boya(kapsa(daire(x, y, cx, (y0 + y1) / 2, 4.2)), (214, 220, 236))
            t.boya(kapsa(np.abs(x - cx + (y - (y0 + y1) / 2) * 0.5) - 1.0) * kapsa(daire(x, y, cx, (y0 + y1) / 2, 4.2)), LACIVERT)
    else:
        g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 1, y0 + 3, x1 + 1, y1 + 3, 10)), 2.5)
        t.boya(g, (20, 16, 12), 0.45)
        # fırçalanmış çelik: dikey geçiş (silindir gibi) + yatay ince çizikler
        cizik = gurultu(RAY_H, 4, 0.6)[:, :1]
        cizik = np.repeat(cizik, RAY_W * SS, axis=1)
        tepe = 1 - np.abs(v - 0.30) * 1.6
        renk = karis(np.asarray((92, 96, 104), np.float32), np.asarray((226, 230, 236), np.float32), np.clip(tepe, 0, 1)[..., None])
        renk = renk * (0.94 + 0.10 * cizik[..., None])
        t.boya(kapsa(govde), (46, 46, 50))
        t.boya(kapsa(govde + 1.2), renk)
        # oluk: içi koyu, üst kenarı gölgeli, alt kenarı parlak
        t.boya(kapsa(oluk - 1.2), (250, 250, 252), 0.45)
        t.boya(kapsa(oluk), (24, 24, 28))
        t.boya(kapsa(oluk) * np.clip(((y0 + y1) / 2 - y + 3.2) / 3.0, 0, 1), (6, 6, 8), 0.6)
        # uçlarda yıldız başlı vida
        for cx in (x0 + 17, x1 - 17):
            cy = (y0 + y1) / 2
            r = daire(x, y, cx, cy, 6.2)
            vrenk = karis(np.asarray((236, 238, 242), np.float32), np.asarray((104, 108, 116), np.float32), np.clip((y - cy + 6) / 12, 0, 1)[..., None])
            t.boya(kapsa(r + 0.0), (36, 36, 40))
            t.boya(kapsa(r + 1.0), vrenk)
            ic = kapsa(r + 1.0)
            for aci in (0.6, 0.6 + np.pi / 2):
                c, s = np.cos(aci), np.sin(aci)
                t.boya(kapsa(np.abs((x - cx) * s - (y - cy) * c) - 0.8) * ic * kapsa(r + 2.2), (40, 40, 46), 0.85)
    return t.kaydet("ray_toon" if toon else "ray")


# ---------------------------------------------------------------------------------------------------------------- fader başlığı

TOPUZ_W, TOPUZ_H = 72, 84


def topuz(toon):
    t = Tuval(TOPUZ_W, TOPUZ_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = 8, 6, TOPUZ_W - 8, TOPUZ_H - 12
    govde = yuvarlak_kutu(x, y, x0, y0, x1, y1, 9)
    yuz = yuvarlak_kutu(x, y, x0 + 4, y0 + 3, x1 - 4, y1 - 9, 6)   # üst yüz (alt kenarda kalınlık görünür)
    if toon:
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 3, y0 + 6, x1 + 3, y1 + 6, 9)), LACIVERT, 0.30)
        t.boya(kapsa(govde), LACIVERT)
        t.boya(kapsa(govde + 3.5), (196, 136, 44))
        t.boya(kapsa(yuz), (248, 196, 76))
        t.boya(kapsa(yuz) * (y < y0 + 15), (252, 220, 130))
        for k in (-1, 1):
            cy = (y0 + y1 - 6) / 2 + k * 15
            t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 9, cy - 1.8, x1 - 9, cy + 1.8, 1.8)) * kapsa(yuz), (196, 136, 44))
        cy = (y0 + y1 - 6) / 2
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 6, cy - 2.6, x1 - 6, cy + 2.6, 2.4)), (255, 255, 255))
        t.boya(kapsa(np.abs(yuvarlak_kutu(x, y, x0 + 6, cy - 2.6, x1 - 6, cy + 2.6, 2.4)) - 0.9), LACIVERT)
    else:
        g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 2, y0 + 6, x1 + 2, y1 + 5, 9)), 3)
        t.boya(g, (12, 8, 4), 0.55)
        t.boya(kapsa(govde), (70, 36, 8))
        v = np.clip((y - y0) / (y1 - y0), 0, 1)
        yan = karis(np.asarray((214, 124, 34), np.float32), np.asarray((140, 70, 14), np.float32), v[..., None])
        t.boya(kapsa(govde + 1.3), yan)
        vy = np.clip((y - y0) / (y1 - 9 - y0), 0, 1)
        ust = karis(np.asarray((255, 206, 120), np.float32), np.asarray((238, 150, 50), np.float32), vy[..., None])
        t.boya(kapsa(yuz), ust)
        # tırtıklar: ince yatay oluklar (koyu çizgi + altında açık çizgi)
        cy0 = (y0 + y1 - 6) / 2
        for k in range(-3, 4):
            if k == 0:
                continue
            cy = cy0 + k * 6.2
            t.boya(kapsa(np.abs(y - cy) - 0.7) * kapsa(yuz + 3.5), (150, 78, 14), 0.75)
            t.boya(kapsa(np.abs(y - cy - 1.6) - 0.5) * kapsa(yuz + 3.5), (255, 226, 160), 0.6)
        # beyaz gösterge çizgisi
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 5, cy0 - 1.8, x1 - 5, cy0 + 1.8, 1.6)), (255, 252, 244))
        # parlaklık
        t.boya(kapsa(yuz) * np.clip(1 - (y - y0 - 3) / 6.0, 0, 1), (255, 255, 255), 0.35)
    return t.kaydet("topuz_toon" if toon else "topuz")


# ---------------------------------------------------------------------------------------------------------------- klavye tuşu

TUS_W, TUS_H = 132, 116


def tus(toon):
    """Açık gri keycap; rengi USS'te tint ile çarpılır (beyaza yakın olduğu için tint rengi tuşun rengi olur)."""
    t = Tuval(TUS_W, TUS_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = 6, 4, TUS_W - 6, TUS_H - 12
    etek = yuvarlak_kutu(x, y, x0, y0, x1, y1, 16)
    # üst yüz: iki yandan ve önden daralan (hafif eğim / perspektif: ön duvar daha geniş görünür)
    fy0, fy1 = y0 + 6, y1 - 26
    daral = np.clip((y - fy0) / (fy1 - fy0), 0, 1) * 3.0
    yuz = yuvarlak_kutu(x, y, x0 + 11 + daral * 0, fy0, x1 - 11, fy1, 11)
    yuz = np.maximum(yuz, np.maximum(x0 + 9 + daral - x, x - (x1 - 9 - daral)))
    if toon:
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 2, y0 + 6, x1 + 2, y1 + 6, 16)), LACIVERT, 0.28)
        t.boya(kapsa(etek), LACIVERT)
        t.boya(kapsa(etek + 3.2), (178, 178, 192))
        t.boya(kapsa(etek + 3.2) * (y < fy0 + 4), (214, 214, 226))
        t.boya(kapsa(yuz + 1.6), (150, 150, 166))
        t.boya(kapsa(yuz), (255, 255, 255))
        t.boya(kapsa(yuz) * (y > fy1 - 9), (236, 236, 244))
    else:
        g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 1, y0 + 6, x1 + 1, y1 + 5, 16)), 3)
        t.boya(g, (20, 14, 8), 0.50)
        t.boya(kapsa(etek), (84, 82, 86))
        # etek: önü koyu, yanları orta, arkası açık
        v = np.clip((y - y0) / (y1 - y0), 0, 1)
        yanrenk = karis(np.asarray((226, 224, 222), np.float32), np.asarray((158, 154, 152), np.float32), v[..., None] ** 0.8)
        t.boya(kapsa(etek + 1.4), yanrenk)
        # üst yüz: hafif içbükey (ortası bir tık koyu), üst kenarı ışık alır
        fv = np.clip((y - fy0) / (fy1 - fy0), 0, 1)
        fx = np.clip(np.abs(x - TUS_W / 2) / (TUS_W / 2 - 20), 0, 1)
        icb = 1 - 0.05 * (1 - fx ** 2) * (1 - np.abs(fv - 0.5) * 2)
        yuzrenk = karis(np.asarray((255, 255, 254), np.float32), np.asarray((236, 234, 230), np.float32), fv[..., None])
        yuzrenk = yuzrenk * icb[..., None]
        t.boya(kapsa(yuz + 1.2), (196, 194, 190))
        t.boya(kapsa(yuz), yuzrenk)
        t.boya(kapsa(np.abs(yuz + 1.0) - 0.6) * (y < fy0 + 6), (255, 255, 255), 0.8)
    return t.kaydet("tus_toon" if toon else "tus")


# ---------------------------------------------------------------------------------------------------------------- önizleme

def yukle(ad):
    return Image.open(os.path.join(CIKTI, ad + ".png")).convert("RGBA")


def boya_carp(im, tint, alfa=1.0):
    """USS'teki -unity-background-image-tint-color gibi: rengi çarpar (alfa: opacity)."""
    arr = np.asarray(im, np.float32).copy()
    arr[..., :3] *= np.asarray(tint[:3], np.float32) / 255.0
    arr[..., 3] *= alfa
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def dokuz(im, w, h, sl, ust, sag, alt, olcek, tint=None):
    """9 dilimli germe (Unity -unity-slice-*: dilimler görselin pikseli, olcek: -unity-slice-scale). im: ad ya da resim."""
    if isinstance(im, str):
        im = yukle(im)
    if tint is not None:
        im = boya_carp(im, tint, tint[3] if len(tint) > 3 else 1.0)
    iw, ih = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [0, sl, iw - sag, iw]
    ys = [0, ust, ih - alt, ih]
    dx = [0, round(sl * olcek), w - round(sag * olcek), w]
    dy = [0, round(ust * olcek), h - round(alt * olcek), h]
    for i in range(3):
        for j in range(3):
            if xs[i + 1] <= xs[i] or ys[j + 1] <= ys[j] or dx[i + 1] <= dx[i] or dy[j + 1] <= dy[j]:
                continue
            parca = im.crop((xs[i], ys[j], xs[i + 1], ys[j + 1])).resize((dx[i + 1] - dx[i], dy[j + 1] - dy[j]), Image.LANCZOS)
            out.alpha_composite(parca, (dx[i], dy[j]))
    return out


# "← Ana menü" plakasının USS / koddaki ölçüleri (px): AyarlarSahne.uss > ".ays-tabela…" ve UiAyarlarTabela.cs ile aynı tutulur
OZ_TAB_H, OZ_TAB_EN_AZ, OZ_TAB_BOSLUK, OZ_GOLGE_TASMA, OZ_PARLAMA_W, OZ_DILIM_OLCEK = 56.0, 176.0, 44.0, 12.0, 64.0, 0.5
OZ_YAZI_TIPI = os.path.join(KOK, "Resources", "Fonts", "ComicRelief-Bold.ttf")
OZ_OK_TIPI = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"   # "←" Comic Relief'te yok (oyunda yedek yazı tipinden gelir)


def tuval_resim(t):
    """Tuval → PIL resmi (dosyaya yazmadan; önizlemede nikel seçeneği)."""
    o = kuculte(t.a, t.w, t.h)
    al = o[..., 3:]
    rgb = np.where(al > 1e-5, o[..., :3] / np.maximum(al, 1e-5), 0)
    return Image.fromarray((np.clip(np.concatenate([rgb, al], axis=2), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def tabela_ciz(metin, toon, k, durum="normal", suzme=0.5, plaka=None):
    """Plakayı oyundaki gibi kurar (gölge, plaka, yazı, ışık süzmesi), saydam zeminde. k: ekran pikseli / USS pikseli; durum:
    normal / ustunde / basili (UiAyarlarTabela.cs'deki kalkma 0 / 1 / −1); suzme: fare üstündeyken ışık süzmesinin yolu
    (0–1; None: yok); plaka: verilirse "tabela" görselinin yerine bu resim (nikel seçeneği).
    Döner: (resim, plakanın sol üst köşesinin resimdeki x'i, y'si, plakanın USS genişliği)."""
    from PIL import ImageDraw, ImageFont
    s = "_toon" if toon else ""
    yazi = ImageFont.truetype(OZ_YAZI_TIPI, max(6, int(round(15.0 * k))))
    ok = ImageFont.truetype(OZ_OK_TIPI, max(6, int(round(14.2 * k)))) if os.path.exists(OZ_OK_TIPI) else yazi
    harfler, tpx = [], 0.0
    for kr in metin:
        f = ok if (kr in "←→" or not yazi.getmask(kr).getbbox()) and kr != " " else yazi
        harfler.append((kr, f, tpx))
        tpx += f.getlength(kr) + 0.5 * k
    W = max(OZ_TAB_EN_AZ, math.ceil(tpx / k + 2 * OZ_TAB_BOSLUK))
    kalk = {"normal": 0.0, "ustunde": 1.0, "basili": -1.0}[durum]
    pay = 28.0
    cw, ch = int((W + 2 * pay) * k), int((OZ_TAB_H + 2 * pay) * k)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox, oy = pay * k, pay * k
    # gölge duvarda kalır: kalkınca sol alta uzar ve koyulaşır, basınca plakanın altına girer (UiAyarlarTabela.cs > AysTabelaYaz)
    gx, gy, ga = -1.5 - 1.0 * kalk, 4.0 + 2.5 * kalk, 0.80 + 0.20 * kalk
    gw, gh = int((W + 2 * OZ_GOLGE_TASMA) * k), int((OZ_TAB_H + 2 * OZ_GOLGE_TASMA) * k)
    g = dokuz(boya_carp(yukle("tabela" + s + "_golge"), (255, 255, 255), ga), gw, gh, 40, 40, 40, 40, OZ_DILIM_OLCEK * k)
    im.alpha_composite(g, (int(ox + (gx - OZ_GOLGE_TASMA) * k), int(oy + (gy - OZ_GOLGE_TASMA) * k)))
    # plaka (boya çarpanı USS'teki gibi), yazı (kazınmış: koyu dolgu, alt kenarında ışık yakalayan pah = text-shadow)
    if toon:
        tint = {"normal": (240, 236, 232), "ustunde": (255, 255, 255), "basili": (222, 214, 222)}[durum]
        renk = {"normal": (36, 26, 58), "ustunde": (96, 30, 44), "basili": (80, 24, 36)}[durum]
        isik = None
    else:
        tint = {"normal": (226, 220, 214), "ustunde": (255, 252, 244), "basili": (204, 196, 190)}[durum]
        renk = {"normal": (38, 25, 16), "ustunde": (58, 24, 8), "basili": (44, 20, 8)}[durum]
        isik = (255, 240, 190, 122)
    yy = -1.5 * kalk if kalk > 0 else -1.0 * kalk        # kalkınca 1,5 px yukarı, basınca 1 px aşağı
    olc = 1.0 + (0.015 * kalk if kalk < 0 else 0.0)
    pw, ph = int(W * k), int(OZ_TAB_H * k)
    kat = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    kat.alpha_composite(dokuz(plaka if plaka is not None else yukle("tabela" + s), pw, ph, 96, 50, 96, 50, OZ_DILIM_OLCEK * k, tint))
    d = ImageDraw.Draw(kat)
    tx = (pw - tpx) / 2
    kutu = yazi.getbbox("Ana")
    ty = (OZ_TAB_H / 2 + 0.5) * k - (kutu[1] + kutu[3]) / 2
    for gecis in (0, 1):
        for (kr, f, xx) in harfler:
            kay = 0 if f is yazi else -0.5 * k
            if gecis == 0 and isik is not None:
                d.text((tx + xx, ty + kay + 1.0 * k), kr, font=f, fill=isik)
            elif gecis == 1:
                d.text((tx + xx, ty + kay), kr, font=f, fill=renk + (255,))
    if durum == "ustunde" and suzme is not None:
        # ışık süzmesi: plakanın yüzüne kırpılır (1 px içeriden, köşe 3 px), soldan sağa kayar, başta ve sonda söner
        par = boya_carp(yukle("tabela" + s + "_parlama").resize((int(OZ_PARLAMA_W * k), ph - int(2 * k)), Image.LANCZOS),
                        (255, 255, 255), math.sin(math.pi * min(1.0, max(0.0, suzme))) ** 0.6)
        px_ = int(round((-OZ_PARLAMA_W + (W - 2 + OZ_PARLAMA_W) * suzme + 1) * k))
        tmp = Image.new("RGBA", (pw + 2 * par.size[0], ph), (0, 0, 0, 0))
        tmp.alpha_composite(par, (px_ + par.size[0], int(k)))
        pk = tmp.crop((par.size[0], 0, par.size[0] + pw, ph))
        mk = Image.new("L", (pw, ph), 0)
        ImageDraw.Draw(mk).rounded_rectangle((int(k), int(k), pw - int(k) - 1, ph - int(k) - 1), radius=int(3 * k), fill=255)
        pk.putalpha(Image.fromarray((np.asarray(pk.getchannel("A"), np.float32) * np.asarray(mk, np.float32) / 255.0).astype(np.uint8)))
        kat.alpha_composite(pk)
    if olc != 1.0:
        kw, kh = max(1, int(round(pw * olc))), max(1, int(round(ph * olc)))
        kat2 = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        kat2.alpha_composite(kat.resize((kw, kh), Image.LANCZOS), ((pw - kw) // 2, (ph - kh) // 2))
        kat = kat2
    im.alpha_composite(kat, (int(ox), int(round(oy + yy * k))))
    return im, ox, oy, W


def eski_tabelayi_sil(img, kutu):
    """Ekran görüntüsündeki eski tabelayı çevresindeki duvarla doldurur (yalnız önizleme için; OpenCV)."""
    import cv2
    a = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    m = np.zeros(a.shape[:2], np.uint8)
    m[kutu[1]:kutu[3], kutu[0]:kutu[2]] = 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    yum_ = cv2.GaussianBlur(a, (0, 0), 4)
    mm = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255.0
    a = (a * (1 - mm) + yum_ * mm).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")


def basligi_kaydir(img, kutu, dx):
    """Ekran görüntüsündeki başlık bloğunu (açık yazı, koyu duvar) dx piksel sağa kaydırır: plaka eski tabeladan genişse oyunda
    başlık satırda sağa kayar; önizleme de öyle göstersin (yalnız önizleme için; OpenCV)."""
    import cv2
    a = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    x0, y0, x1, y1 = kutu
    gri = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    zemin = cv2.morphologyEx(gri, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))          # yazısız duvarın parlaklığı
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = ((gri - zemin)[y0:y1, x0:x1] > 14).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    bos = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
    alfa = cv2.GaussianBlur(m, (0, 0), 0.8).astype(np.float32)[..., None] / 255.0
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    alfa_k = cv2.warpAffine(alfa, M, (a.shape[1], a.shape[0]))
    if alfa_k.ndim == 2:
        alfa_k = alfa_k[..., None]
    a_k = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]))
    son = (bos * (1 - alfa_k) + a_k * alfa_k).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(son, cv2.COLOR_BGR2RGB)).convert("RGBA")


def tabela_onizleme(yol, ekran_klasik=None, ekran_toon=None, olcek=0.752, oyun_x=6, oyun_y=100, eski=(14, 100, 146, 172),
                    baslik=(150, 104, 520, 176), baslik_x=203.0):
    """"← Ana menü" plakasının önizlemesi: (verilirse) gerçek ekran görüntüsünün üstünde yerinde (eski tabela silinir; olcek:
    görüntünün pikseli / USS pikseli, oyun_x / oyun_y: oyun alanının görüntüdeki sol üstü; baslik: görüntüdeki başlık bloğunun
    kutusu, baslik_x: başlığın o görüntüdeki sol kenarı (USS px): plaka genişse başlık oyundaki gibi sağa kaydırılır) + yakından normal / fare üstünde
    (ışık süzmesinin üç anı) / basılı + nikel seçeneği + uzun yazılı diller (9 dilim). Toon ekran görüntüsü verilmezse toon
    plaka da klasik görüntünün üstünde gösterilir."""
    from PIL import ImageDraw, ImageFont
    etiket = ImageFont.truetype(OZ_YAZI_TIPI, 19)
    kucuk = ImageFont.truetype(OZ_YAZI_TIPI, 15)
    G = 1456
    nikel = tuval_resim(tabela(False, "nikel", kaydet=False))
    satirlar = []

    def duvar(h):
        zem = np.zeros((h, G, 4), np.float32)
        gec = np.linspace(0, 1, G, dtype=np.float32)[None, :, None]
        zem[..., :3] = np.asarray((78, 70, 78), np.float32) * (1 - gec) + np.asarray((104, 94, 96), np.float32) * gec
        zem[..., 3] = 255
        return Image.fromarray(zem.astype(np.uint8), "RGBA")

    for toon, ekran in ((False, ekran_klasik), (True, ekran_toon or ekran_klasik)):
        ad = "TOON" if toon else "KLASİK"
        if ekran and os.path.exists(ekran):
            e = eski_tabelayi_sil(Image.open(ekran).convert("RGBA"), eski)
            tab, px, py, W = tabela_ciz("← Ana menü", toon, olcek)
            # başlık bloğu plakanın sağında: kabın solu 28 + plaka + sağ boşluk 24 px
            e = basligi_kaydir(e, baslik, (28 + W + 24 - baslik_x) * olcek)
            # plakanın solu 28 px (ays-ust iç boşluğu), üstü 14 + 2 = 16 px
            e.alpha_composite(tab, (int(round(oyun_x + 28 * olcek - px)), int(round(oyun_y + 16 * olcek - py))))
            kes = e.crop((0, oyun_y - 4, 728, oyun_y + 236)).resize((G, 480), Image.LANCZOS)
            kd = ImageDraw.Draw(kes)
            not_ = ad + " · ekranda yerinde (2x büyütülmüş ekran görüntüsü" + ("; sahne klasik render" if toon and not ekran_toon else "") + ")"
            kd.rectangle((G - 30 - kd.textlength(not_, font=kucuk), 440, G, 480), fill=(20, 18, 22, 255))
            kd.text((G - 16, 450), not_, font=kucuk, fill=(255, 220, 150, 255), anchor="ra")
            satirlar.append(kes)
        # yakın (3x): normal / fare üstünde (süzme başta, ortada, sonda) / basılı
        zem = duvar(590)
        d = ImageDraw.Draw(zem)
        hucreler = (("normal", None, "normal"), ("ustunde", 0.5, "fare üstünde: 1,5 px kalkar, gölge uzar ve koyulaşır, ışık süzmesi geçer"),
                    ("basili", None, "basılı: içe basılır (1 px aşağı, hafif küçülür, kararır)"),
                    ("ustunde", 0.22, "ışık süzmesi · baş"), ("ustunde", 0.50, "orta"), ("ustunde", 0.80, "son (~0,6 sn, soldan sağa)"))
        for i, (durum, suz, yazi) in enumerate(hucreler):
            buyuk = i < 3
            kk = 2.5 if buyuk else 2.0
            tab, px, py, W = tabela_ciz("← Ana menü", toon, kk, durum, suz)
            cx = (250 + 478 * i) if buyuk else (250 + 478 * (i - 3))
            ustY = 46 if buyuk else 340
            zem.alpha_composite(tab, (int(cx - W * kk / 2 - px), int(ustY - py)))
            d.text((cx, ustY + OZ_TAB_H * kk + 34), yazi, font=kucuk, fill=(255, 255, 255, 215), anchor="ma")
        d.text((16, 552), ad + " · yakından (üst sıra 2,5x, alt sıra 2x)", font=etiket, fill=(255, 220, 150, 255))
        satirlar.append(zem)
    # nikel seçeneği (klasik; varsayılan pirinç)
    zem = duvar(250)
    d = ImageDraw.Draw(zem)
    for i, (durum, suz, plaka, yazi) in enumerate((("normal", None, None, "pirinç (varsayılan)"), ("normal", None, nikel, "nikel · normal"),
                                                    ("ustunde", 0.5, nikel, "nikel · fare üstünde"))):
        tab, px, py, W = tabela_ciz("← Ana menü", False, 2.0, durum, suz, plaka)
        cx = 250 + 478 * i
        zem.alpha_composite(tab, (int(cx - W - px), int(40 - py)))
        d.text((cx, 40 + OZ_TAB_H * 2 + 30), yazi, font=kucuk, fill=(255, 255, 255, 215), anchor="ma")
    d.text((16, 212), "Malzeme seçeneği · nikel kaplama (Tools/ayarlar_kontrol_gorselleri.py > TABELA_MALZEME = \"nikel\")", font=etiket, fill=(255, 220, 150, 255))
    satirlar.append(zem)
    # diller: yazıya göre uzar (köşe süslemeleri ve vidalar bozulmaz)
    zem = duvar(330)
    d = ImageDraw.Draw(zem)
    x, yy = 30, 34
    for metin, toon in (("← Menu", False), ("← Menú principal", False), ("← Вернуться в главное меню", False), ("← Hauptmenü", True),
                        ("← Menu principal", True), ("← Powrót do menu głównego", True)):
        tab, px, py, W = tabela_ciz(metin, toon, 1.5)
        if x + W * 1.5 > G - 20:
            x, yy = 30, yy + 130
        zem.alpha_composite(tab, (int(x - px), int(yy - py)))
        x += int(W * 1.5) + 50
    d.text((16, 292), "Diller · yazıya göre uzar (9 dilim): vidalar ve kıvrım süslemeleri aynı kalır, ortadaki çerçeve çizgileri ve tarama uzar", font=etiket, fill=(255, 220, 150, 255))
    satirlar.append(zem)
    cikti = Image.new("RGBA", (G, sum(s_.size[1] for s_ in satirlar) + 6 * (len(satirlar) - 1)), (20, 18, 22, 255))
    yy = 0
    for s_ in satirlar:
        cikti.alpha_composite(s_, (0, yy))
        yy += s_.size[1] + 6
    cikti.convert("RGB").save(yol)


def onizleme(yol):
    """Görsellerin kâğıt üstünde, USS'teki ölçek ve renklerle kaba önizlemesi (yalnız göz kontrolü için)."""
    W, H = 1100, 760
    img = Image.new("RGBA", (W, H), (246, 240, 226, 255))

    for satir, toon in enumerate((False, True)):
        oy = satir * 380
        s = "_toon" if toon else ""
        tab, px, py, _ = tabela_ciz("← Ana menü", toon, 1.0)
        img.alpha_composite(tab, (int(24 - px), int(oy + 18 - py)))
        img.alpha_composite(dokuz("bant" + s, 170, 42, 30, 0, 30, 0, 0.5), (260, oy + 20))
        sec = (246, 164, 58, 0.80) if not toon else (244, 196, 64, 0.85)
        img.alpha_composite(dokuz("fosfor", 150, 34, 30, 0, 30, 0, 0.5, sec), (470, oy + 26))
        img.alpha_composite(dokuz("ray" + s, 380, 13, 40, 0, 40, 0, 0.33), (20, oy + 120))
        img.alpha_composite(yukle("topuz" + s).resize((24, 28), Image.LANCZOS), (150, oy + 113))
        tk = yukle("tik").resize((30, 30), Image.LANCZOS)
        arr = np.asarray(tk, np.float32)
        arr[..., :3] *= np.asarray((30, 52, 140), np.float32) / 255.0
        img.alpha_composite(Image.fromarray(arr.astype(np.uint8), "RGBA"), (440, oy + 104))
        for k, tint in enumerate(((246, 242, 232), (255, 255, 255), (252, 206, 96))):
            img.alpha_composite(dokuz("tus" + s, 68, 34, 26, 20, 26, 40, 0.3, tint), (520 + k * 80, oy + 104))
    img.convert("RGB").save(yol)


def main():
    os.makedirs(CIKTI, exist_ok=True)
    yazilan = [fosfor(), tik()]
    for toon in (False, True):
        yazilan += [tabela(toon), tabela_golge(toon), tabela_parlama(toon), bant(toon), ray(toon), topuz(toon), tus(toon)]
    print("AyarlarKontrol: " + ", ".join(yazilan))
    if "--onizleme" in sys.argv:
        onizleme(sys.argv[sys.argv.index("--onizleme") + 1])
    if "--tabela-onizleme" in sys.argv:
        i = sys.argv.index("--tabela-onizleme")
        ek = [a for a in sys.argv[i + 2:i + 4] if not a.startswith("--")]
        tabela_onizleme(sys.argv[i + 1], *ek)


if __name__ == "__main__":
    main()
