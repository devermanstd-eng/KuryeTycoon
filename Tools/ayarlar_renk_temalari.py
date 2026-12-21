# -*- coding: utf-8 -*-
"""
Ayarlar ekranının RENK TEMALARI: "← Ana menü" düğmesi + bölüm başlığı bandı + seçili seçenek (fosforlu kalem + tükenmez halka)
birlikte değişir. Tema tek sabitle seçilir: Scripts/UI/Arayuz/UiAyarlarTabela.cs > AysRenkTema (0 = şimdiki sarı; 1–6 = A–F).
Kod yalnız Ayarlar köküne "ays-tema-N" sınıfını ekler; renkler USS'te (AyarlarSahne.uss ve AyarlarToon.uss'teki
">>> ays-tema" … "<<< ays-tema" arası bu betikle ÜRETİLİR: elle düzenleme, aşağıdaki TEMALAR tablosunu değiştirip --uss çalıştır).

Bandın rengi görselin içinde olduğu için (bant.png / bant_toon.png sarı) temalar renksiz kopyalarını kullanır:
bant_beyaz.png / bant_toon_beyaz.png (gri tonlu; rengi USS'te -unity-background-image-tint-color ile çarpılır). Yüzün gri
düzeyi BANT_YUZ_KLASIK / BANT_YUZ_TOON: tint = istenen yüz rengi / düzey (en açık şerit tam beyaz kalsın diye).

Kullanım (repo kökünden):
  python3 Tools/ayarlar_renk_temalari.py --maske                 bant_beyaz.png, bant_toon_beyaz.png (Resources/UI/AyarlarKontrol/)
  python3 Tools/ayarlar_renk_temalari.py --uss                   iki USS'teki üretilen blokları yeniden yazar
  python3 Tools/ayarlar_renk_temalari.py --kontrast              temaların yazı / zemin kontrast oranları (WCAG)
  python3 Tools/ayarlar_renk_temalari.py --onizleme cikti.png ayarlar_ekrani.jpg grafik_kirpma.png
                                                                 gerçek ekran görüntüsünde her tema (yeniden boyanmış)
"""
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ayarlar_kontrol_gorselleri as G   # noqa: E402  (Tuval, bant'ın yardımcıları, geri_ciz)

KOK = G.KOK
USS_KLASIK = os.path.join(KOK, "Resources", "UI", "Arayuz", "AyarlarSahne.uss")
USS_TOON = os.path.join(KOK, "Resources", "UI", "Arayuz", "AyarlarToon.uss")

BANT_YUZ_KLASIK = 0.89   # bant_beyaz.png: krep kâğıdın ortalama gri düzeyi (240 ↔ 214)
BANT_YUZ_TOON = 0.90     # bant_toon_beyaz.png: yüz 0.90, üst parlak şerit 1.00, alt kademe 0.75

# Şimdiki (tema 0) renkler: önizlemede "Şimdiki" etiketi ve kontrast dökümü için (USS'in asıl kuralları; burada üretilmez).
SIMDIKI = {
    "ad": "Şimdiki (sarı)", "kisa": "Şimdiki",
    "bant": (248, 202, 88), "bant_yazi": (36, 26, 58),
    "secili": (244, 196, 64), "secili_kenar": (34, 58, 150), "secili_yazi": (36, 26, 58),
    "dugme": (209, 195, 132), "dugme_kontur": (65, 53, 27), "dugme_yazi": (65, 53, 27), "dugme_ic": (255, 250, 226, 0.55),
}

# tema N (1…): bant = bandın yüz rengi; secili = fosforlu kalem; secili_kenar = tükenmez halka; dugme = "← Ana menü" dolgusu,
# dugme_kontur = kontur + alttaki kalınlık, dugme_ic = konturun içindeki ince çizgi (alfa 0–1).
TEMALAR = [
    {"ad": "A · Mürekkep laciverti", "kisa": "A",
     "bant": (46, 58, 140), "bant_yazi": (255, 246, 220),
     "secili": (150, 180, 240), "secili_kenar": (30, 54, 140), "secili_yazi": (30, 24, 60),
     "dugme": (242, 234, 212), "dugme_kontur": (36, 26, 58), "dugme_yazi": (36, 26, 58), "dugme_ic": (255, 255, 255, 0.65)},
    {"ad": "B · Kiremit (turuncu kablo)", "kisa": "B",
     "bant": (178, 68, 30), "bant_yazi": (255, 244, 224),
     "secili": (246, 160, 96), "secili_kenar": (150, 58, 20), "secili_yazi": (48, 20, 8),
     "dugme": (232, 120, 62), "dugme_kontur": (66, 28, 12), "dugme_yazi": (58, 24, 10), "dugme_ic": (255, 226, 190, 0.55)},
    {"ad": "C · Adaçayı yeşili", "kisa": "C",
     "bant": (146, 170, 124), "bant_yazi": (28, 40, 24),
     "secili": (184, 208, 150), "secili_kenar": (62, 104, 56), "secili_yazi": (28, 40, 24),
     "dugme": (170, 190, 142), "dugme_kontur": (40, 56, 34), "dugme_yazi": (34, 48, 28), "dugme_ic": (240, 250, 220, 0.55)},
    {"ad": "D · Mühür kırmızısı (bordo)", "kisa": "D",
     "bant": (150, 36, 48), "bant_yazi": (255, 240, 218),
     "secili": (240, 158, 150), "secili_kenar": (142, 34, 46), "secili_yazi": (58, 12, 18),
     "dugme": (158, 42, 52), "dugme_kontur": (56, 12, 18), "dugme_yazi": (255, 240, 218), "dugme_ic": (255, 200, 190, 0.45)},
    {"ad": "E · Kraft kahve + krem", "kisa": "E",
     "bant": (196, 156, 104), "bant_yazi": (48, 30, 14),
     "secili": (224, 188, 138), "secili_kenar": (104, 68, 34), "secili_yazi": (48, 30, 14),
     "dugme": (112, 78, 46), "dugme_kontur": (50, 32, 16), "dugme_yazi": (255, 244, 220), "dugme_ic": (255, 236, 200, 0.50)},
    {"ad": "F · Mint / teal", "kisa": "F",
     "bant": (64, 168, 156), "bant_yazi": (8, 44, 40),
     "secili": (142, 220, 200), "secili_kenar": (20, 120, 110), "secili_yazi": (12, 50, 46),
     "dugme": (104, 200, 182), "dugme_kontur": (16, 58, 54), "dugme_yazi": (12, 50, 46), "dugme_ic": (230, 255, 248, 0.55)},
]


def ac(renk, t):
    """Rengi beyaza doğru t kadar açar."""
    return tuple(int(round(c + (255 - c) * t)) for c in renk[:3])


def koyu(renk, t):
    return tuple(int(round(c * (1 - t))) for c in renk[:3])


def dugme_ustunde(t):
    return ac(t["dugme"], 0.16)


def dugme_basili(t):
    return koyu(t["dugme"], 0.11)


def onalti(renk):
    return "#%02X%02X%02X" % tuple(renk[:3])


def parlaklik(renk):
    def d(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * d(renk[0]) + 0.7152 * d(renk[1]) + 0.0722 * d(renk[2])


def kontrast(a, b):
    la, lb = parlaklik(a), parlaklik(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# ---------------------------------------------------------------------------------------------------------------- renksiz bant

def bant_beyaz(toon):
    """ayarlar_kontrol_gorselleri.py > bant ile aynı biçim (yırtık uç, dalgalı kenar, gölge), renksiz: rengi USS'te tint."""
    t = G.Tuval(G.BANT_W, G.BANT_H)
    x, y = t.x, t.y
    pay_ust, pay_alt = 6, 12
    x0, x1 = 6.0, G.BANT_W - 8.0
    sol = x0 + G.yirtik_uc(y, G.BANT_H, True, tohum=3)
    sag = x1 - G.yirtik_uc(y, G.BANT_H, False, tohum=7)
    ust = pay_ust + 0.8 * np.sin(x / 23.0)
    alt = G.BANT_H - pay_alt + 0.8 * np.sin(x / 31.0 + 1.3)
    kap = G.kapsa(np.maximum.reduce([sol - x, x - sag, ust - y, y - alt]), 0.8)
    if toon:
        golge = G.kapsa(np.maximum.reduce([sol + 3 - x, x - sag - 3, ust + 4 - y, y - alt - 4]), 0.8)
        t.boya(golge, G.LACIVERT, 0.22)
        g = 255.0 * BANT_YUZ_TOON
        renk = G.tam((g, g, g), t)
        renk = np.where((y > alt - 7)[..., None], np.asarray((191, 191, 191), np.float32), renk)
        renk = np.where((y < ust + 4)[..., None], np.asarray((255, 255, 255), np.float32), renk)
        t.boya(kap, renk)
    else:
        rng = np.random.default_rng(20261222)
        golge = G.bulanik(G.kapsa(np.maximum.reduce([sol + 1 - x, x - sag - 1, ust + 2.5 - y, y - alt - 2.5]), 0.8), 2.2)
        t.boya(golge, (60, 46, 30), 0.30)
        kiris = G.gurultu(G.BANT_H, G.BANT_W, 1.0, rng)
        kiris = 0.5 * kiris + 0.5 * np.sin(x * 2.3 + G.gurultu(G.BANT_H, G.BANT_W, 6.0, rng) * 6.0) * 0.5 + 0.25
        renk = G.karis(np.asarray((240, 240, 240), np.float32), np.asarray((214, 214, 214), np.float32), np.clip(kiris, 0, 1)[..., None])
        uc = np.clip(1 - np.minimum(x - sol, sag - x) / 4.0, 0, 1)
        renk = renk * (1 - 0.10 * uc[..., None])
        t.boya(kap, renk, 0.93)
        t.boya(kap * np.clip(1 - (y - ust) / 3.0, 0, 1), (255, 255, 255), 0.5)
    return t.kaydet("bant_toon_beyaz" if toon else "bant_beyaz")


def bant_tint(renk, toon):
    d = BANT_YUZ_TOON if toon else BANT_YUZ_KLASIK
    return tuple(min(255, int(round(c / d))) for c in renk[:3])


# ---------------------------------------------------------------------------------------------------------------- USS üretimi

def _rgb(r):
    return "rgb(%d, %d, %d)" % tuple(r[:3])


def _rgba(r, a):
    return "rgba(%d, %d, %d, %.2f)" % (r[0], r[1], r[2], a)


def _secim(kok, ek):
    """Seçim şeridi / çip / dil kartı seçicileri; ek: '' / ':hover' / seçili (iki durum)."""
    a = kok + " .ays-ayar "
    if ek == ":hover":
        return [a + ".secenekler > .secenek:hover", a + ".yz-cipler > .yz-cip:hover", a + ".dil-secim > .dil-kart:hover"]
    return [a + ".secenekler > .secenek.secili", a + ".secenekler > .secenek.secili:hover",
            a + ".yz-cipler > .yz-cip.secili", a + ".yz-cipler > .yz-cip.secili:hover",
            a + ".dil-secim > .dil-kart.dil-secili", a + ".dil-secim > .dil-kart.dil-secili:hover"]


def uss_kontroller(toon):
    s = []
    for n, t in enumerate(TEMALAR, 1):
        kok = ".gs.ays%s.ays-tema-%d" % (".toon" if toon else "", n)
        s.append("/* tema %d: %s */" % (n, t["ad"]))
        s.append("%s .ays-ayar .bolum-yazi {\n    color: %s;\n    background-image: resource(\"UI/AyarlarKontrol/%s\");\n"
                 "    -unity-background-image-tint-color: %s;\n}"
                 % (kok, _rgb(t["bant_yazi"]), "bant_toon_beyaz" if toon else "bant_beyaz", _rgb(bant_tint(t["bant"], toon))))
        s.append(",\n".join(_secim(kok, ":hover")) + " { -unity-background-image-tint-color: %s; }"
                 % _rgba(t["secili"], 0.40 if toon else 0.32))
        s.append(",\n".join(_secim(kok, "secili")) + " {\n    border-color: %s;\n    -unity-background-image-tint-color: %s;\n    color: %s;\n}"
                 % (_rgb(t["secili_kenar"]), _rgba(t["secili"], 0.95 if toon else 0.90), _rgb(t["secili_yazi"])))
        s.append("%s .ays-ayar .dil-secim > .dil-kart.dil-secili > .dil-ad { color: %s; }" % (kok, _rgb(t["secili_yazi"])))
    return "\n".join(s)


def uss_dugme():
    s = []
    for n, t in enumerate(TEMALAR, 1):
        d = ".gs.ays.ays-tema-%d Button.ays-geri" % n
        ic = t["dugme_ic"]
        s.append("/* tema %d: %s */" % (n, t["ad"]))
        s.append("%s > .ays-geri-alt { background-color: %s; }" % (d, _rgb(t["dugme_kontur"])))
        s.append("%s > .ays-geri-yuz { border-color: %s; background-color: %s; }" % (d, _rgb(t["dugme_kontur"]), _rgb(t["dugme"])))
        s.append("%s:hover > .ays-geri-yuz { background-color: %s; }" % (d, _rgb(dugme_ustunde(t))))
        s.append("%s:active > .ays-geri-yuz,\n%s:hover:active > .ays-geri-yuz { background-color: %s; }" % (d, d, _rgb(dugme_basili(t))))
        s.append("%s > .ays-geri-yuz > .ays-geri-ic { border-color: %s; }" % (d, _rgba(ic, ic[3])))
        s.append("%s > .ays-geri-yuz > .ays-geri-ok { -unity-background-image-tint-color: %s; }" % (d, _rgb(t["dugme_yazi"])))
        s.append("%s > .ays-geri-yuz > .ays-geri-yazi,\n%s:hover > .ays-geri-yuz > .ays-geri-yazi,\n%s:active > .ays-geri-yuz > .ays-geri-yazi { color: %s; }"
                 % (d, d, d, _rgb(t["dugme_yazi"])))
    return "\n".join(s)


def uss_yaz():
    """İki USS'teki '>>> ays-tema: <ad>' … '<<< ays-tema: <ad>' arasını yeniden yazar (işaret satırları yerinde kalır)."""
    for yol, bloklar in ((USS_KLASIK, {"kontroller": uss_kontroller(False), "dugme": uss_dugme()}),
                         (USS_TOON, {"kontroller": uss_kontroller(True)})):
        with open(yol, encoding="utf-8") as f:
            metin = f.read()
        for ad, govde in bloklar.items():
            desen = re.compile(r"(/\* >>> ays-tema: %s[^\n]*\n).*?(/\* <<< ays-tema: %s \*/)" % (ad, ad), re.S)
            if not desen.search(metin):
                raise SystemExit("%s: '>>> ays-tema: %s' işareti yok" % (os.path.basename(yol), ad))
            metin = desen.sub(lambda m: m.group(1) + govde + "\n" + m.group(2), metin)
        with open(yol, "w", encoding="utf-8", newline="\n") as f:
            f.write(metin)
        print("yazıldı:", os.path.relpath(yol, KOK))


def kontrast_dok():
    kagit = (240, 234, 216)
    for t in [SIMDIKI] + TEMALAR:
        sec = tuple(int(round(0.78 * c + 0.22 * k)) for c, k in zip(t["secili"], kagit))   # fosfor maskesi ~%78 opak, altı kâğıt
        print("%-30s bant %4.1f   seçili %4.1f   düğme %4.1f   halka/kâğıt %4.1f"
              % (t["ad"], kontrast(t["bant"], t["bant_yazi"]), kontrast(sec, t["secili_yazi"]),
                 kontrast(t["dugme"], t["dugme_yazi"]), kontrast(t["secili_kenar"], kagit)))


# ---------------------------------------------------------------------------------------------------------------- önizleme
# Gerçek ekran görüntüsü YENİDEN BOYANIR (yazı, bayrak, el çizimi biçim yerinde kalsın diye): her piksel kaynak renklerin
# (kâğıt, sarı yüz, lacivert yazı, tükenmez halka) karışımı olarak çözülür, ağırlıklar aynı kalıp renkler temanınkiyle değişir.
# "← Ana menü" düğmesi ise silinip USS ölçüleriyle yeniden çizilir (G.geri_ciz).

def _agirlik(pik, renkler):
    """pik (N, 3) → üç renk için toplamı 1 olan ağırlıklar (en küçük kareler, 0–1'e kırpılıp yeniden ölçeklenir) + hata.
    (Dört renk birden çözülmez: kâğıt, sarı, lacivert ve tükenmez mavisi neredeyse aynı düzlemde, çözüm kararsız.)"""
    C = np.asarray(renkler, np.float64)
    A = np.vstack([C.T, np.full((1, len(C)), 400.0)])          # son satır: toplam = 1 (ağır)
    b = np.vstack([pik.T.astype(np.float64), np.full((1, len(pik)), 400.0)])
    w = np.linalg.lstsq(A, b, rcond=None)[0].T
    w = np.clip(w, 0, 1)
    w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
    hata = np.abs(w @ C - pik).max(1)
    return w, hata


def yeniden_boya(a, kutu, kaynak, hedef, bant):
    """a: float RGB dizi (yerinde değişir). kutu: (x0, y0, x1, y1). kaynak / hedef: {'kagit','yuz','yazi','kenar'} renkleri.
    Her piksel iki kez çözülür: (kâğıt, yüz, lacivert yazı) ve (kâğıt, yüz, mavi çizgi); hatası küçük olan geçer. Mavi çizgi
    seçili hapta tükenmez halkadır (temanın halka rengine döner), bantta oyuncunun işaretleme çizgisi (olduğu gibi kalır).
    bant: True → bandın üst / alt kenar şeritlerindeki koyuluk yazı değil yüzün kademesidir (yüz renginin koyusu olur)."""
    x0, y0, x1, y1 = kutu
    h, gen = y1 - y0, x1 - x0
    blok = a[y0:y1, x0:x1].reshape(-1, 3)
    P, Y = kaynak["kagit"], kaynak["yuz"]
    N, B = np.asarray(kaynak["yazi"], np.float64), np.asarray(kaynak["kenar"], np.float64)
    Y = np.asarray(Y, np.float64)
    w1, h1 = _agirlik(blok, [P, Y, N])
    w2, h2 = _agirlik(blok, [P, Y, B])
    mavi = (h2 + 4 < h1)[:, None]
    w = np.where(mavi, w2, w1)
    hata = np.where(mavi[:, 0], h2, h1)
    guven = np.clip(1.8 - hata / 30.0, 0, 1)[:, None]          # bayrağın kırmızısı gibi yabancı renkler: dokunma
    wp, wy, wk = w[:, 0:1], w[:, 1:2], w[:, 2:3]
    wy = wy * np.clip((wy - 0.22) / 0.25, 0, 1)                # kâğıdın kendi sarımsı benekleri boyanmasın
    Y2, N2 = np.asarray(hedef["yuz"], np.float64), np.asarray(hedef["yazi"], np.float64)
    if bant:
        # bandın satırları: yüzün çoğunlukta olduğu satırlar; ilk 4 ve son 5 satır kenar şeridi
        dolu = (wy.reshape(h, gen) > 0.5).sum(1) > gen * 0.3
        ys = np.where(dolu)[0]
        ic = np.zeros(h, bool)
        if len(ys):
            ic[ys.min() + 4:ys.max() - 4] = True
        ic = np.repeat(ic, gen)[:, None]
        yuzde = wy / np.maximum(wy + wp, 1e-3)
        yazi = np.where(ic & ~mavi, wk, 0.0)
        kademe = np.where(~ic & ~mavi, wk * yuzde, 0.0)        # kâğıttaki gölge (yuzde ≈ 0) lacivert kalır
        degisim = wy * (Y2 - Y) + yazi * (N2 - N) + kademe * (Y2 * 0.35 - N)
    else:
        B2 = np.asarray(hedef["kenar"], np.float64)
        degisim = wy * (Y2 - Y) + np.where(mavi, wk * (B2 - B), wk * (N2 - N))
    a[y0:y1, x0:x1] = np.clip(blok + degisim * guven, 0, 255).reshape(h, gen, 3)


def bant_ciz(a, kutu, kaynak, tema, metin):
    """Ekrandaki bandı siler (kâğıt: çevreden doldurma) ve USS'teki gibi yeniden çizer: bant_toon_beyaz × tint (9 dilim,
    -unity-slice-scale 0.5), üstünde Comic Relief Bold 21 px yazı (harf arası 1.5), hepsi −1° dönük. Ölçek bandın ekrandaki
    eninden. a: float RGB dizi (yerinde değişir); oyuncunun mavi işaretleme çizgisine dokunulmaz."""
    import cv2
    x0, y0, x1, y1 = kutu
    h, gen = y1 - y0, x1 - x0
    blok = a[y0:y1, x0:x1].reshape(-1, 3)
    P, Y = kaynak["kagit"], np.asarray(kaynak["yuz"], np.float64)
    w1, h1 = _agirlik(blok, [P, Y, kaynak["yazi"]])
    w2, h2 = _agirlik(blok, [P, Y, kaynak["kenar"]])
    mavi = (h2 + 4 < h1) & (w2[:, 2] > 0.25)
    sari = (w1[:, 1] > 0.5).reshape(h, gen)
    ys, xs = np.where(sari.sum(1) > gen * 0.3)[0], np.where(sari.sum(0) > h * 0.3)[0]
    bx0, bx1, by0, by1 = x0 + xs.min(), x0 + xs.max() + 1, y0 + ys.min(), y0 + ys.max() + 1
    # ölçek bandın ekrandaki eninden: öğe = yazı + iç boşluk 22 + 24; görünen yüz iki uçta 3 + 4 px içeride
    olcu, _ = G._harfler(metin, G._tip(G.OZ_TOON_TIPI, 21 * 8), G._tip(G.OZ_YEDEK_TIPI, 20 * 8), 1.5 * 8)
    yazi_w = (olcu[-1][2] + olcu[-1][1].getlength(olcu[-1][0])) / 8.0
    k = (bx1 - bx0) / (yazi_w + 46.0 - 7.0)
    elh = (by1 - by0) * 84.0 / 66.0 / k                          # bandın görünen yüzü görselin 84 pikselinin 66'sı
    # sil (çevresiyle birlikte alınan parçada: doldurma kenardaki kâğıttan beslenir)
    maske = np.zeros(a.shape[:2], np.uint8)
    maske[y0:y1, x0:x1] = (((w1[:, 1] + w1[:, 2]) > 0.22) & ~mavi).reshape(h, gen).astype(np.uint8) * 255
    maske = cv2.dilate(maske, np.ones((5, 5), np.uint8))
    c = 10
    cy0, cy1, cx0, cx1 = max(0, y0 - c), min(a.shape[0], y1 + c), max(0, x0 - c), min(a.shape[1], x1 + c)
    a[cy0:cy1, cx0:cx1] = cv2.inpaint(np.clip(a[cy0:cy1, cx0:cx1], 0, 255).astype(np.uint8), maske[cy0:cy1, cx0:cx1], 4, cv2.INPAINT_TELEA)
    # çiz (4 kat büyük, sonra küçült)
    S = 4
    kk = k * S
    ew, eh = int(round((bx1 - bx0) * S + 7 * kk)), int(round(elh * kk))
    kat = G.dokuz("bant_toon_beyaz", ew, eh, 30, 0, 30, 0, 0.5 * kk, bant_tint(tema["bant"], True))
    yazi, yedek = G._tip(G.OZ_TOON_TIPI, 21 * kk), G._tip(G.OZ_YEDEK_TIPI, 20 * kk)
    harfler, _ = G._harfler(metin, yazi, yedek, 1.5 * kk)
    d = ImageDraw.Draw(kat)
    kb = yazi.getbbox("GRA")
    ty = (4.0 + (elh - 13.0) / 2.0) * kk - (kb[1] + kb[3]) / 2
    for (kr, f, xx) in harfler:
        d.text((22 * kk + xx, ty), kr, font=f, fill=tuple(tema["bant_yazi"]) + (255,))
    kat = kat.rotate(1.0, resample=Image.BICUBIC, expand=True)
    kat = kat.resize((max(1, kat.width // S), max(1, kat.height // S)), Image.LANCZOS)
    cx, cy = (bx0 + bx1) / 2.0 + 0.5 * k, by0 - 6.0 / 84.0 * elh * k + elh * k / 2.0
    px, py = int(round(cx - kat.width / 2.0)), int(round(cy - kat.height / 2.0))
    ka = np.asarray(kat, np.float64)
    sx0, sy0 = max(0, -px), max(0, -py)
    sx1, sy1 = min(kat.width, a.shape[1] - px), min(kat.height, a.shape[0] - py)
    al = ka[sy0:sy1, sx0:sx1, 3:] / 255.0
    hedef = a[py + sy0:py + sy1, px + sx0:px + sx1]
    a[py + sy0:py + sy1, px + sx0:px + sx1] = hedef * (1 - al) + ka[sy0:sy1, sx0:sx1, :3] * al


def _ornekle(a, kutu, kosul):
    x0, y0, x1, y1 = kutu
    b = a[y0:y1, x0:x1].reshape(-1, 3)
    m = kosul(b)
    return np.median(b[m], axis=0) if m.sum() > 8 else None


def _sari(b):
    return (b[:, 0] > 228) & (b[:, 1] > 178) & (b[:, 1] < 225) & (b[:, 2] < 150)


def _lacivert(b):
    return (b[:, 0] < 75) & (b[:, 1] < 65) & (b[:, 2] < 100)


def _kagit(b):
    return (b.min(1) > 205) & ((b.max(1) - b.min(1)) < 40)


def _mavi(b):
    return (b[:, 2] > 115) & (b[:, 0] < 95) & (b[:, 1] < 110) & (b[:, 2] - b[:, 0] > 60)


def boyali(resim, bolgeler, tema):
    """resim: PIL RGB; bolgeler: [(kutu, 'bant:<yazı>' | 'secili')]; tema None → olduğu gibi. Bant silinip yeniden çizilir
    (bant_ciz), seçili hap yeniden boyanır (yeniden_boya)."""
    if tema is None:
        return resim.copy()
    a = np.asarray(resim.convert("RGB"), np.float64).copy()
    kaynak_a = np.asarray(resim.convert("RGB"), np.float64)
    for kutu, tur in bolgeler:
        bant = False
        kaynak = {"kagit": _ornekle(kaynak_a, kutu, _kagit), "yuz": _ornekle(kaynak_a, kutu, _sari),
                  "yazi": _ornekle(kaynak_a, kutu, _lacivert), "kenar": _ornekle(kaynak_a, kutu, _mavi)}
        if kaynak["kagit"] is None:
            kaynak["kagit"] = np.asarray((238.0, 232.0, 216.0))
        if kaynak["yazi"] is None:
            kaynak["yazi"] = np.asarray((40.0, 30.0, 60.0))
        if kaynak["kenar"] is None:
            kaynak["kenar"] = np.asarray((40.0, 62.0, 150.0))
        if tur.startswith("bant:"):
            bant_ciz(a, kutu, kaynak, tema, tur[5:])
            continue
        else:
            # fosfor maskesi yarı saydam: ekrandaki sarı zaten kâğıtla karışmış; hedef de aynı oranda karışsın
            k = np.asarray(kaynak["kagit"])
            hedef = {"yuz": 0.80 * np.asarray(tema["secili"], np.float64) + 0.20 * k, "yazi": tema["secili_yazi"],
                     "kenar": tema["secili_kenar"]}
        yeniden_boya(a, kutu, kaynak, hedef, bant)
    return Image.fromarray(a.astype(np.uint8), "RGB")


def dugme_degistir(resim, kutu, k, tema, buyut):
    """Ekrandaki "← Ana menü" düğmesini siler (duvar: çevreden doldurma), resmi buyut kat büyütür, düğmeyi tema renkleriyle
    USS ölçüsünde (k × buyut) yeniden çizer. kutu: düğmenin yüzü + kalınlığı (ekran pikseli). tema None → yalnız büyütür."""
    import cv2
    if tema is None:
        return resim.resize((int(resim.width * buyut), int(resim.height * buyut)), Image.LANCZOS)
    x0, y0, x1, y1 = kutu
    arr = np.asarray(resim.convert("RGB")).copy()
    maske = np.zeros(arr.shape[:2], np.uint8)
    maske[y0 - 3:y1 + 4, x0 - 3:x1 + 4] = 255
    # duvar yatay çizgili (boru): satır satır, kutunun iki yanındaki renklerin arası
    for y in range(y0 - 3, y1 + 4):
        sol, sag = arr[y, x0 - 9:x0 - 4].mean(0), arr[y, x1 + 5:x1 + 10].mean(0)
        t = np.linspace(0, 1, x1 - x0 + 7)[:, None]
        arr[y, x0 - 3:x1 + 4] = sol * (1 - t) + sag * t
    arr = cv2.inpaint(arr, cv2.dilate(maske, np.ones((3, 3), np.uint8)) - maske, 3, cv2.INPAINT_TELEA)
    buyuk = Image.fromarray(arr).resize((int(resim.width * buyut), int(resim.height * buyut)), Image.LANCZOS).convert("RGBA")
    eski = (G.GERI_KONTUR, dict(G.GERI_STIL))
    try:
        G.GERI_KONTUR = tuple(tema["dugme_kontur"])
        G.GERI_STIL["tema"] = {"dolgu": tuple(tema["dugme"]), "ustunde": dugme_ustunde(tema), "basili": dugme_basili(tema),
                               "ic": tuple(tema["dugme_ic"]), "yazi": tuple(tema["dugme_yazi"])}
        dg, ox, oy, _ = G.geri_ciz("← Ana menü", k * buyut, "tema", "normal")
    finally:
        G.GERI_KONTUR = eski[0]
        G.GERI_STIL.clear()
        G.GERI_STIL.update(eski[1])
    buyuk.alpha_composite(dg, (int(round(x0 * buyut - ox)), int(round(y0 * buyut - oy))))
    return buyuk.convert("RGB")


# 17_ayarlar.jpg (1456 × 819, Unity penceresi; oyun görüntüsü 1456 px geniş → k = 1456 / 1920) içindeki yerler
EKRAN_K = 1456 / 1920.0
EKRAN_KIRP = (0, 95, 560, 312)
EKRAN_DUGME = (21, 121, 118, 150)
EKRAN_BOLGE = [((398, 205, 474, 244), "bant:DİL"), ((397, 263, 548, 305), "secili")]
# Grafik sekmesinin kırpması (893 × 462, oyuncunun işaretlediği): bantlar ve seçili haplar
GRAFIK_BOLGE = [((44, 16, 188, 60), "bant:GRAFİK"), ((44, 196, 218, 242), "bant:GÖRÜNÜM"),
                ((666, 74, 876, 120), "secili"), ((666, 150, 876, 194), "secili"),
                ((458, 280, 876, 330), "secili"), ((42, 390, 322, 436), "secili")]


def onizleme(yol, ekran_yol, grafik_yol):
    ekran = Image.open(ekran_yol).convert("RGB")
    grafik = Image.open(grafik_yol).convert("RGB")
    buyut = 1.6
    kx0, ky0, kx1, ky1 = EKRAN_KIRP
    ust_w, ust_h = int((kx1 - kx0) * buyut), int((ky1 - ky0) * buyut)
    W = max(ust_w, grafik.width)
    BAS = 96
    karo_h = BAS + ust_h + 6 + grafik.height
    sutun, ara = 4, 18
    liste = [None] + TEMALAR
    satir = (len(liste) + sutun - 1) // sutun
    tuval = Image.new("RGB", (ara + sutun * (W + ara), ara + satir * (karo_h + ara)), (30, 27, 40))
    buyuk_tip = G._tip(G.OZ_TOON_TIPI, 30)
    kucuk = G._tip(G.OZ_KLASIK_TIPI, 15)
    for i, tema in enumerate(liste):
        t = tema or SIMDIKI
        ox, oy = ara + (i % sutun) * (W + ara), ara + (i // sutun) * (karo_h + ara)
        d = ImageDraw.Draw(tuval)
        d.rectangle((ox, oy, ox + W - 1, oy + karo_h - 1), fill=(46, 42, 60))
        d.text((ox + 14, oy + 8), t["ad"] + ("" if tema else "  — tema 0"), font=buyuk_tip, fill=(255, 250, 235))
        if tema:
            d.text((ox + W - 14, oy + 18), "AysRenkTema = %d" % i, font=kucuk, fill=(200, 196, 220), anchor="ra")
        # renk kutucukları + kodlar
        kutular = [("düğme", t["dugme"], t["dugme_yazi"]), ("kontur", t["dugme_kontur"], None), ("bant", t["bant"], t["bant_yazi"]),
                   ("seçili", t["secili"], t["secili_yazi"]), ("halka", t["secili_kenar"], None)]
        cx = ox + 14
        for ad, renk, yazi in kutular:
            d.rounded_rectangle((cx, oy + 54, cx + 30, oy + 84), radius=6, fill=tuple(renk[:3]), outline=(255, 255, 255), width=1)
            if yazi:
                d.text((cx + 15, oy + 69), "Aa", font=kucuk, fill=tuple(yazi[:3]), anchor="mm")
            d.text((cx + 36, oy + 54), ad, font=kucuk, fill=(200, 196, 220))
            d.text((cx + 36, oy + 70), onalti(renk), font=kucuk, fill=(255, 250, 235))
            cx += 170
        # üst: Ayarlar ekranı (düğme + başlık + bant + seçili dil)
        e = boyali(ekran, EKRAN_BOLGE, tema)
        e = dugme_degistir(e, EKRAN_DUGME, EKRAN_K, tema, buyut)
        e = e.crop((int(kx0 * buyut), int(ky0 * buyut), int(kx0 * buyut) + ust_w, int(ky0 * buyut) + ust_h))
        tuval.paste(e, (ox + (W - ust_w) // 2, oy + BAS))
        # alt: Grafik sekmesi
        g = boyali(grafik, GRAFIK_BOLGE, tema)
        tuval.paste(g, (ox + (W - grafik.width) // 2, oy + BAS + ust_h + 6))
    # boş kalan son karo: açıklama
    i = len(liste)
    if i < sutun * satir:
        ox, oy = ara + (i % sutun) * (W + ara), ara + (i // sutun) * (karo_h + ara)
        d = ImageDraw.Draw(tuval)
        d.rectangle((ox, oy, ox + W - 1, oy + karo_h - 1), fill=(46, 42, 60))
        d.text((ox + 24, oy + 20), "Ayarlar renk temaları", font=buyuk_tip, fill=(255, 250, 235))
        orta = G._tip(G.OZ_KLASIK_TIPI, 21)
        satirlar = [
            "Her tema üç öğeyi birlikte değiştirir:",
            "  1. “← Ana menü” düğmesi (dolgu, kontur, yazı, iç çizgi, alt kalınlık)",
            "  2. bölüm başlığı bandı (DİL, GRAFİK, GÖRÜNÜM …)",
            "  3. seçili seçenek: fosforlu kalem dolgusu + tükenmez halka",
            "",
            "Biçim, ölçü ve yazı tipi aynı; yalnız renk değişir.",
            "Alt sekme etiketi, tuşlar, fader ve “ORDER PLEASE · AYARLAR”",
            "yazısı sarı kalır (temanın dışında).",
            "",
            "Seçim: UiAyarlarTabela.cs > AysRenkTema",
            "  0 = şimdiki sarı (varsayılan)",
        ] + ["  %d = %s" % (n, t["ad"]) for n, t in enumerate(TEMALAR, 1)] + [
            "",
            "Karışık da olur: ör. “düğme A, bant D, seçili F”.",
            "",
            "Önizleme: gerçek ekran görüntüsü yeniden boyandı;",
            "düğme USS ölçüleriyle yeniden çizildi.",
        ]
        for n, s in enumerate(satirlar):
            d.text((ox + 24, oy + 80 + n * 30), s, font=orta, fill=(226, 222, 240))
    tuval.save(yol)
    print("önizleme:", yol, tuval.size)


def main():
    if "--maske" in sys.argv:
        print("AyarlarKontrol:", bant_beyaz(False), bant_beyaz(True))
    if "--uss" in sys.argv:
        uss_yaz()
    if "--kontrast" in sys.argv:
        kontrast_dok()
    if "--onizleme" in sys.argv:
        i = sys.argv.index("--onizleme")
        onizleme(sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3])


if __name__ == "__main__":
    main()
