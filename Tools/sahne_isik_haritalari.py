# -*- coding: utf-8 -*-
"""Menu sahneleri (toon): aksam / gece ic isik haritalari. Blender GEREKMEZ (PIL + numpy); sahne YENIDEN RENDER EDILINCE calistir:

    python3 Tools/sahne_isik_haritalari.py                      # butun sahneler (kayitlar, ayarlar)
    python3 Tools/sahne_isik_haritalari.py --sahne kayitlar     # yalniz biri
    python3 Tools/sahne_isik_haritalari.py --onizleme /tmp/x    # harita YAZMAZ: once / sonra resimleri (odul duvari dahil)

Neden: bu sahneler kapali koseler (pencere yok), tek render'lari var (gunduz / lambalar yanik). Aksam ve gece eskiden butun
resmin ustune TEK DUZ renk seriliyordu (UiSahneCanli.cs > ScDonemTonu, UiKayitlarCanli.cs > KycToonDonemTonu): lambanin
aydinlattigi yer de uzak kose de ayni oranda soluyordu. Ana menu garajindaki yontem (Tools/ana_menu_garaj_isik_haritalari.py,
UiAnaMenuGaraj.cs > AmgIcIsik*): iki harita, duz renkle alfa karisimi olarak sahnenin ustune konur (UI Toolkit'te carpim yok):

  Resources/UI/KayitlarToon/ic_isik.png   lambanin isik havuzu ve halesi   (arayuz SICAK renkle boyar: calisma lambasi, tungsten)
  Resources/UI/KayitlarToon/ic_koyu.png   lambadan uzak yerler             (arayuz koyu maviyle boyar)
  Resources/UI/AyarlarToon/ic_isik.png    floresanin havuzu ve halesi      (arayuz SERIN BEYAZLA boyar: floresan)
  Resources/UI/AyarlarToon/ic_koyu.png    floresandan uzak yerler

(beyaz RGB + alfa; rengi ve gucu arayuz verir: UiSahneCanli.cs > ScIcIsik*, UiKayitlarCanli.cs, UiAyarlarCanli.cs.)
Odul duvarinda harita YOK: orada her sayfanin lambasi ayri yanar (isik_<sayfa>.png katmanlari), bu yuzden aksam / gece tonu
lamba katmanlarinin ALTINA duz renk olarak konur (UiAlbumCanli.cs > odcGece): yanan lambanin isigi karartmanin ustunde kalir.
Bu betik onun yalniz onizlemesini cizer.

Nasil: (1) lambanin yeri sahnenin yerlesim.json'undan (Blender betigi yazar: kayitlar_sahne.py > kys_canli lamba / lambaHedef,
ayarlar_sahne.py > ays_canli floresan + tahta); (2) havuzlar sahne.png'nin parlakligindan (toon'da isikli kademe acik, golge
kademesi koyu: ESIK ile ayrilir). Parlaklik tek basina yetmez (golgedeki beyaz kagit da acik), bu yuzden lambaya uzaklikla
carpilir. Deterministik: ayni girdiyle ayni dosyalar. Onizlemedeki renk / guc sabitleri C# ile ELLE ayni tutulur (asagida).
"""
import argparse
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Resources", "UI")
CW = 960                       # calisma genisligi (piksel); yumusatma yaricaplari 1920 genislik icin yazildi
A_HAVUZ, A_HALE = 0.28, 0.18   # isik haritasinin alfasi: havuzun ici + cevresindeki hale
A_KOYU = 0.40                  # koyu haritanin en yuksek alfasi
S_HAVUZ, S_HALE, S_ORTAM = 10, 60, 170    # yumusatma (piksel, 1920 genislikte)


def _kayitlar_lamba(j):
    """Calisma lambasi: abajurun agzi > isigin duvarda baktigi nokta (eksen); yaricap 0 (nokta kaynak)."""
    c = j["canli"]
    return [((c["lamba"]["x"], c["lamba"]["y"]), (c["lambaHedef"]["x"], c["lambaHedef"]["y"]), 0.0)]


def _ayarlar_lamba(j):
    """Floresan tup: tupun ortasi > tahtanin ortasi (isik asagi duser); yaricap = tupun yari boyu (resim genisligine oran)."""
    f, t = j["canli"]["floresan"], j["tahta"]
    cx = (f["x0"] + f["x1"]) * 0.5
    return [((cx, (f["y0"] + f["y1"]) * 0.5), (cx, (t["y0"] + t["y1"]) * 0.5), (f["x1"] - f["x0"]) * 0.5)]


# esik: "isikli kademe" parlakligi (goruntu degeri). yakin / genis: lambaya uzakligin yumusak siniri (resim YUKSEKLIGINE oran):
# yakin = isik haritasi (havuz), genis = "burasi hala aydinlik" (koyu harita baslamaz). k_ortam: ortam isiginin ne kadar cabuk
# "aydinlik" sayildigi. boy: yazilan haritanin boyu (yumusak: kucuk yeter).
SAHNELER = {
    "kayitlar": dict(klasor="KayitlarToon", lamba=_kayitlar_lamba, esik=0.62, yakin=0.42, genis=0.50, k_ortam=1.7, boy=(640, 360)),
    "ayarlar": dict(klasor="AyarlarToon", lamba=_ayarlar_lamba, esik=0.60, yakin=0.40, genis=0.55, k_ortam=1.7, boy=(800, 360)),
}

# ---- onizleme: C# ile AYNI tut. (renk, aksam gucu, gece gucu)
ON_KOYU = ((0.03, 0.04, 0.11), 0.60, 1.00)                      # UiSahneCanli.cs > ScIcKoyuRenk, ScIcIsikYaz
ON_ISIK = {"kayitlar": ((1.00, 0.72, 0.40), 0.30, 0.42),        # UiKayitlarCanli.cs > KycIcIsik*
           "ayarlar": ((0.90, 0.95, 1.00), 0.22, 0.30)}         # UiAyarlarCanli.cs > AycIcIsik*
ON_ESKI = {"kayitlar": (((0.42, 0.32, 0.40), 0.06), ((0.12, 0.10, 0.14), 0.10)),     # KycToonDonemTonu (aksam, gece)
           "ayarlar": (((0.34, 0.32, 0.70), 0.075), ((0.05, 0.08, 0.24), 0.13)),     # ScDonemTonu
           "odul": (((0.34, 0.32, 0.70), 0.075), ((0.05, 0.08, 0.24), 0.13))}
ON_ODUL = (((0.10, 0.09, 0.22), 0.20), ((0.03, 0.04, 0.11), 0.36))                   # UiAlbumCanli.cs > OdcGeceTonu (aksam, gece)


def _bulanik(m, s, w):
    """m: 0-1 dizi; s: yaricap (1920 genislikte piksel), calisma genisligine olceklenir."""
    g = Image.fromarray((np.clip(m, 0, 1) * 255 + 0.5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s * w / 1920.0))
    return np.asarray(g).astype(np.float32) / 255


def _uzaklik(w, h, a, b, r):
    """Her pikselin a-b dogru parcasina uzakligi (piksel), r yaricapi dusulmus (kapsul). a, b resimde 0-1; r genislige oran."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ax, ay, bx, by = a[0] * w, a[1] * h, b[0] * w, b[1] * h
    dx, dy = bx - ax, by - ay
    l2 = max(1e-6, dx * dx + dy * dy)
    s = np.clip(((xx - ax) * dx + (yy - ay) * dy) / l2, 0, 1)
    return np.maximum(0, np.hypot(xx - (ax + s * dx), yy - (ay + s * dy)) - r * w)


def haritalar(ad):
    """(isik, koyu): 0-1 alfa dizileri (calisma boyunda)."""
    s = SAHNELER[ad]
    kl = os.path.join(KOK, s["klasor"])
    j = json.load(open(os.path.join(kl, "yerlesim.json"), encoding="utf-8"))
    im = Image.open(os.path.join(kl, "sahne.png")).convert("RGB")
    w, h = CW, int(round(CW * im.size[1] / im.size[0]))
    g = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    lum = g @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    parlak = np.clip((lum - (s["esik"] - 0.04)) / 0.08, 0, 1)        # isikli kademe (yumusak esik)
    d = None
    for a, b, r in s["lamba"](j):
        u = _uzaklik(w, h, a, b, r)
        d = u if d is None else np.minimum(d, u)
    yakin = np.exp(-(d / (s["yakin"] * h)) ** 2)
    genis = np.exp(-(d / (s["genis"] * h)) ** 2)
    havuz = _bulanik(parlak * yakin, S_HAVUZ, w)
    hale = _bulanik(parlak * yakin, S_HALE, w)
    hale = np.clip(hale / max(1e-3, float(np.percentile(hale, 99.5))), 0, 1)
    isik = np.clip(A_HAVUZ * havuz + A_HALE * hale, 0, 1)
    ortam = _bulanik(parlak, S_ORTAM, w)                               # lambadan uzakta da aydinlik yer (oda isigi) kararmasin
    ortam = np.clip(ortam / max(1e-3, float(np.percentile(ortam, 99.5))), 0, 1)
    ortam = np.maximum(ortam, genis)
    koyu = A_KOYU * (1 - np.clip(ortam * s["k_ortam"], 0, 1)) ** 1.5
    return isik, koyu


def yaz(alfa, yol, boy):
    """Beyaz RGB + alfa PNG (kucultulmus: haritalar yumusak)."""
    a = Image.fromarray((np.clip(alfa, 0, 1) * 255 + 0.5).astype(np.uint8)).resize(boy, Image.LANCZOS)
    Image.merge("RGBA", (Image.new("L", boy, 255),) * 3 + (a,)).save(yol, optimize=True)
    print(os.path.relpath(yol, KOK), boy, os.path.getsize(yol), "bayt")


# ---------------------------------------------------------------- onizleme (oyunda kullanilmaz)

def _boya(g, renk, alfa):
    """Duz renkle alfa karisimi. g: h x w x 3 (0-1); alfa: sayi ya da h x w."""
    a = np.asarray(alfa, np.float32)
    a = a[..., None] if a.ndim == 2 else a
    return g * (1 - a) + np.array(renk, np.float32) * a


def _izgara(kareler, yazilar, yol, en=960):
    """2 x 2: ust sira aksam (once, sonra), alt sira gece."""
    h = int(round(en * kareler[0].shape[0] / kareler[0].shape[1]))
    t = Image.new("RGB", (en * 2 + 6, h * 2 + 6), (0, 0, 0))
    for i, (k, y) in enumerate(zip(kareler, yazilar)):
        im = Image.fromarray((np.clip(k, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((en, h), Image.LANCZOS)
        c = ImageDraw.Draw(im)
        c.rectangle([0, 0, 9 + 7 * len(y), 20], fill=(0, 0, 0))
        c.text((5, 4), y, fill=(255, 255, 255))
        t.paste(im, ((i % 2) * (en + 6), (i // 2) * (h + 6)))
    t.save(yol, quality=88)
    print("onizleme:", yol)


def onizleme(ad, klasor):
    s = SAHNELER[ad]
    isik, koyu = haritalar(ad)
    im = Image.open(os.path.join(KOK, s["klasor"], "sahne.png")).convert("RGB")
    h, w = isik.shape
    g = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    kareler = []
    for n in (0, 1):   # aksam, gece
        er, ea = ON_ESKI[ad][n]
        kareler.append(_boya(g, er, ea))
        y = _boya(g, ON_KOYU[0], koyu * ON_KOYU[1 + n])
        kareler.append(_boya(y, ON_ISIK[ad][0], isik * ON_ISIK[ad][1 + n]))
    _izgara(kareler, ["aksam ONCE", "aksam SONRA", "gece ONCE", "gece SONRA"], os.path.join(klasor, ad + "_onizleme.jpg"))


def onizleme_odul(klasor):
    """Odul duvari: soldaki iki lamba yanik, sagdaki sonuk. Once: ton lamba katmanlarinin USTUNDE; sonra: ALTINDA (daha guclu)."""
    kl = os.path.join(KOK, "OdulDuvariToon")
    taban = Image.open(os.path.join(kl, "sahne.png")).convert("RGB")
    yerler = {}
    for satir in open(os.path.join(KOK, "OdulDuvari", "yerlesim.txt"), encoding="utf-8"):
        p = satir.split("#")[0].split()
        if len(p) >= 4 and p[0] == "isik":
            yerler[int(p[1])] = (int(float(p[2])), int(float(p[3])))

    def lambalar(rgb):
        t = Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGBA")
        for n in (0, 1):
            t.alpha_composite(Image.open(os.path.join(kl, "isik_%d.png" % n)).convert("RGBA"), yerler[n])
        return np.asarray(t.convert("RGB")).astype(np.float32) / 255

    g = np.asarray(taban).astype(np.float32) / 255
    kareler = []
    for n in (0, 1):
        er, ea = ON_ESKI["odul"][n]
        kareler.append(_boya(lambalar(g), er, ea))
        yr, ya = ON_ODUL[n]
        kareler.append(lambalar(_boya(g, yr, ya)))
    _izgara(kareler, ["aksam ONCE", "aksam SONRA", "gece ONCE", "gece SONRA"], os.path.join(klasor, "odul_onizleme.jpg"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Menu sahnelerinin aksam / gece ic isik haritalari (toon).")
    ap.add_argument("--sahne", default="hepsi", choices=sorted(SAHNELER) + ["hepsi"])
    ap.add_argument("--onizleme", metavar="KLASOR", help="harita yazma; once / sonra resimlerini bu klasore yaz")
    a = ap.parse_args()
    adlar = sorted(SAHNELER) if a.sahne == "hepsi" else [a.sahne]
    if a.onizleme:
        os.makedirs(a.onizleme, exist_ok=True)
        for ad in adlar:
            onizleme(ad, a.onizleme)
        if a.sahne == "hepsi":
            onizleme_odul(a.onizleme)
    else:
        for ad in adlar:
            isik, koyu = haritalar(ad)
            kl = os.path.join(KOK, SAHNELER[ad]["klasor"])
            yaz(isik, os.path.join(kl, "ic_isik.png"), SAHNELER[ad]["boy"])
            yaz(koyu, os.path.join(kl, "ic_koyu.png"), SAHNELER[ad]["boy"])
