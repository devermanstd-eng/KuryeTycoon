# -*- coding: utf-8 -*-
"""Menu sahneleri (toon): aksam / gece ic isik haritalari. Blender GEREKMEZ (PIL + numpy); sahne YENIDEN RENDER EDILINCE calistir:

    python3 Tools/sahne_isik_haritalari.py                      # butun sahneler (kayitlar, ayarlar, odul)
    python3 Tools/sahne_isik_haritalari.py --sahne kayitlar     # yalniz biri
    python3 Tools/sahne_isik_haritalari.py --onizleme /tmp/x    # harita YAZMAZ: once / sonra resimleri (odul duvari ve
                                                                # ana menu garaji + canli katmanlari dahil; garajin haritalarini oteki betik yazar)

Neden: bu sahneler kapali koseler (pencere yok), tek render'lari var (gunduz / lambalar yanik). Aksam ve gece eskiden butun
resmin ustune TEK DUZ renk seriliyordu (UiSahneCanli.cs > ScDonemTonu, UiKayitlarCanli.cs > KycToonDonemTonu): lambanin
aydinlattigi yer de uzak kose de ayni oranda soluyordu. Ana menu garajindaki yontem (Tools/ana_menu_garaj_isik_haritalari.py,
UiAnaMenuGaraj.cs > AmgIcIsik*): iki harita, duz renkle alfa karisimi olarak sahnenin ustune konur (UI Toolkit'te carpim yok):

  Resources/UI/KayitlarToon/ic_isik.png   lambanin isik havuzu ve halesi   (arayuz cok hafif ilik beyazla boyar: calisma lambasi)
  Resources/UI/KayitlarToon/ic_koyu.png   isik havuzunun DISI              (arayuz koyu maviyle boyar; gece aksamdan guclu)
  Resources/UI/AyarlarToon/ic_isik.png    floresanin havuzu ve halesi      (arayuz cok hafif notr beyazla boyar: floresan)
  Resources/UI/AyarlarToon/ic_koyu.png    isik havuzunun DISI
Arayuzun ustune YAZI yazdigi kagitlar (kayit kartlari, takvim, ayarlar defteri) koyu haritada korunur (KAGIT_KOYU): okunur kalir.

(beyaz RGB + alfa; rengi ve gucu arayuz verir: UiSahneCanli.cs > ScIcIsik*, UiKayitlarCanli.cs, UiAyarlarCanli.cs.)
Odul duvari (--sahne odul): orada her sayfanin lambasi AYRI yanar (isik_<sayfa>.png katmanlari), bu yuzden koyu harita parcali:

  Resources/UI/OdulDuvariToon/ic_koyu.png       butun lambalar YANIKKEN karanlik kalan yerler (hep gorunur)
  Resources/UI/OdulDuvariToon/ic_koyu_<n>.png   <n>. sayfanin lambasinin aydinlattigi yer (o lamba SONUKKEN gorunur)

Arayuz hepsini ayni koyu renkle ust uste koyar (UiAlbumCanli.cs > OdcIcKoyu*): yanan lambanin havuzu acik kalir, sonuk lambanin
panosu ve koseler kararir; hepsi sonukken karartma duzdur. Lambanin isigi isik_<n>.png'nin alfasindan (isik farki) okunur.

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
A_KOYU = 0.85                  # koyu haritanin en yuksek alfasi (havuzun DISI; gucu arayuz donemle carpar)
T_KOYU = 0.08                  # havuzun icinde kalan pay (gece havuz da bir tik kisilsin; A_KOYU'nun orani)
S_AYDIN, S_KAGIT = 90, 34    # yumusatma (piksel, 1920 genislikte)


def _kayitlar_lamba(j):
    """Calisma lambasi: abajurun agzi > isigin duvarda baktigi nokta (eksen); yaricap 0 (nokta kaynak)."""
    c = j["canli"]
    return [((c["lamba"]["x"], c["lamba"]["y"]), (c["lambaHedef"]["x"], c["lambaHedef"]["y"]), 0.0)]


def _ayarlar_lamba(j):
    """Floresan tup: tupun ortasi > tahtanin ortasi (isik asagi duser); yaricap = tupun yari boyu (resim genisligine oran)."""
    f, t = j["canli"]["floresan"], j["tahta"]
    cx = (f["x0"] + f["x1"]) * 0.5
    return [((cx, (f["y0"] + f["y1"]) * 0.5), (cx, (t["y0"] + t["y1"]) * 0.5), (f["x1"] - f["x0"]) * 0.5)]


def _kayitlar_kagit(j):
    """Ustune arayuzun YAZI yazdigi kagitlar (render'da bos kagit): uc klips panonun kagidi ve duvar takvimi."""
    k = [(y["x0"], y["y0"], y["x1"], y["y1"]) for y in j["yuvalar"]]
    t = j["canli"].get("takvimSayfa")
    return k + ([(t["x0"], t["y0"], t["x1"], t["y1"])] if t else [])


def _ayarlar_kagit(j):
    """Ayarlarin yazildigi defter sayfasi."""
    t = j["sayfa"]
    return [(t["x0"], t["y0"], t["x1"], t["y1"])]


# esik: "isikli kademe" parlakligi (goruntu degeri). yakin / genis: lambaya uzakligin yumusak siniri (resim YUKSEKLIGINE oran):
# yakin = isik haritasi (sicak / beyaz havuz), genis = aydinlik bolge (koyu haritanin BASLAMADIGI yer). k_aydin: havuzun ne kadar
# cabuk "tam aydinlik" sayildigi. kagit: arayuzun ustune koyu murekkeple yazdigi kagitlar; koyu harita buralarda en cok
# KAGIT_KOYU (A_KOYU'nun orani) kadar: yazi her donemde okunur. boy: yazilan haritanin boyu (yumusak: kucuk yeter).
KAGIT_KOYU = 0.22
SAHNELER = {
    "kayitlar": dict(klasor="KayitlarToon", lamba=_kayitlar_lamba, kagit=_kayitlar_kagit, esik=0.62, yakin=0.42, genis=0.62,
                     k_aydin=1.5, boy=(640, 360)),
    "ayarlar": dict(klasor="AyarlarToon", lamba=_ayarlar_lamba, kagit=_ayarlar_kagit, esik=0.60, yakin=0.40, genis=0.50,
                    k_aydin=1.5, boy=(800, 360)),
}

# ---- onizleme: C# ile AYNI tut. (renk, aksam gucu, gece gucu)
ON_KOYU = ((0.03, 0.04, 0.11), 0.54, 0.86)                      # UiSahneCanli.cs > ScIcKoyuRenk, ScIcKoyuAksam / Gece
# isik haritasi COK hafif (kullanici: "isik fazla sari; ilk halindeki isigin rengi gercege daha yakin"): havuz render'daki
# rengi ve parlakligiyla kalir, renklendirilmez; iyilestirmenin ozu havuzun DISININ kararmasi.
ON_ISIK = {"kayitlar": ((1.00, 0.90, 0.78), 0.05, 0.08),        # UiKayitlarCanli.cs > KycIcIsik*
           "ayarlar": ((0.95, 0.97, 1.00), 0.04, 0.06)}         # UiAyarlarCanli.cs > AycIcIsik*
ON_GARAJ = ((1.00, 0.88, 0.72), 0.10, 0.16)                     # UiAnaMenuGaraj.cs > AmgIcSicakRenk, AmgIcIsikYaz
ON_ESKI = {"kayitlar": (((0.42, 0.32, 0.40), 0.06), ((0.12, 0.10, 0.14), 0.10)),     # KycToonDonemTonu (aksam, gece)
           "ayarlar": (((0.34, 0.32, 0.70), 0.075), ((0.05, 0.08, 0.24), 0.13)),     # ScDonemTonu
           "odul": (((0.34, 0.32, 0.70), 0.075), ((0.05, 0.08, 0.24), 0.13))}
ON_ODUL = (((0.10, 0.09, 0.22), 0.40), ((0.03, 0.04, 0.11), 0.75))                   # UiAlbumCanli.cs > OdcIcKoyu* (aksam, gece)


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
    # Isik haritasi = render'in KENDI aydinlik kademesi (lambaya uzaklikla agirlikli), YUMUSATILMADAN (yalniz 1,5 piksel kenar):
    # yumusatilmis havuz / hale esyalarin ve toon golgelerinin ustune tasiyip golgeleri aydinlatiyordu (kullanici: "isiklandirma
    # golgeleri bozdu"). Golgedeki piksel haritanin disinda kalir.
    isik = (A_HAVUZ + A_HALE) * _bulanik(parlak * yakin, 1.5, w)
    # Koyu harita yalniz KARARTIR ve genis yumusaktir: bir bolgede golgeyi de isigi da ayni oranda karartir, toon golge
    # sinirlarini ve esya kenarlarini bozmaz (hale olusmaz).
    # aydinlik bolge: lambanin cevresindeki isikli kademe, genis yumusatilmis (gecis yumusak). Disinda kalan her yer kararir
    # (yalniz uzak koseler degil): aksam belirgin, gece cok daha koyu (gucu arayuz verir).
    aydin = _bulanik(parlak * genis, S_AYDIN, w)
    aydin = np.clip(aydin / max(1e-3, float(np.percentile(aydin, 99.5))) * s["k_aydin"], 0, 1)
    aydin = aydin * aydin * (3 - 2 * aydin)
    koyu = T_KOYU + (1 - T_KOYU) * (1 - aydin) ** 1.3
    # yazi yazilan kagitlar: koyu harita en cok KAGIT_KOYU (kenari yumusak: kagit cevresiyle birlikte hafifce aydinlik kalir)
    m = Image.new("L", (w, h), 0)
    for x0, y0, x1, y1 in s["kagit"](j):
        ImageDraw.Draw(m).rectangle([x0 * w, y0 * h, x1 * w, y1 * h], fill=255)
    kagit = np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(S_KAGIT * w / 1920.0))).astype(np.float32) / 255
    kagit = np.clip(kagit * 1.6, 0, 1)
    koyu = koyu * (1 - kagit) + np.minimum(koyu, KAGIT_KOYU) * kagit
    return isik, A_KOYU * koyu


ODUL_BOY = (640, 360)
ODUL_KAZANC, S_ODUL = 2.4, 46     # lamba katmaninin alfasi > "aydinlik" (kazanc), yumusatma (piksel, 1920 genislikte)


def _odul_isik_yerleri():
    """yerlesim.txt > isik <sayfa> <x> <y> <g> <h> (sahne pikseli)."""
    yerler = {}
    for satir in open(os.path.join(KOK, "OdulDuvari", "yerlesim.txt"), encoding="utf-8"):
        p = satir.split("#")[0].split()
        if len(p) >= 4 and p[0] == "isik":
            yerler[int(p[1])] = (int(float(p[2])), int(float(p[3])))
    return yerler


def haritalar_odul():
    """(taban, {sayfa: lamba}): taban = hep gorunen koyu harita; lamba = o sayfanin lambasi sonukken eklenen. Toplam (hepsi
    sonuk) duz A_KOYU; lamba yaninca kendi parcasi kalkar. Yumusak, yalniz karartir (golge sinirlarini bozmaz)."""
    kl = os.path.join(KOK, "OdulDuvariToon")
    W0, H0 = Image.open(os.path.join(kl, "sahne.png")).size
    w, h = CW, int(round(CW * H0 / W0))
    isik = {}
    for n, (x, y) in sorted(_odul_isik_yerleri().items()):
        yol = os.path.join(kl, "isik_%d.png" % n)
        if not os.path.exists(yol):
            continue
        t = Image.new("L", (W0, H0), 0)
        t.paste(Image.open(yol).convert("RGBA").getchannel("A"), (x, y))
        a = np.asarray(t.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
        isik[n] = np.clip(_bulanik(a, S_ODUL, w) * ODUL_KAZANC, 0, 1)
    top = sum(isik.values()) if isik else np.zeros((h, w), np.float32)
    aydin = np.clip(top, 0, 1)
    aydin = aydin * aydin * (3 - 2 * aydin)
    taban = A_KOYU * (1 - aydin)
    lamba = {n: A_KOYU * aydin * v / np.maximum(top, 1e-4) for n, v in isik.items()}
    return taban, lamba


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


def _izgara(kareler, yazilar, yol, en=960, sutun=2):
    """Izgara (varsayilan 2 x 2: ust sira aksam once / sonra, alt sira gece)."""
    h = int(round(en * kareler[0].shape[0] / kareler[0].shape[1]))
    satir = (len(kareler) + sutun - 1) // sutun
    t = Image.new("RGB", (en * sutun + 6 * (sutun - 1), h * satir + 6 * (satir - 1)), (0, 0, 0))
    for i, (k, y) in enumerate(zip(kareler, yazilar)):
        im = Image.fromarray((np.clip(k, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((en, h), Image.LANCZOS)
        c = ImageDraw.Draw(im)
        c.rectangle([0, 0, 9 + 7 * len(y), 20], fill=(0, 0, 0))
        c.text((5, 4), y, fill=(255, 255, 255))
        t.paste(im, ((i % sutun) * (en + 6), (i // sutun) * (h + 6)))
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
    """Odul duvari: soldaki iki lamba yanik, sagdaki sonuk. Once: duz ton her seyin ustunde; sonra: parcali koyu harita."""
    kl = os.path.join(KOK, "OdulDuvariToon")
    t = Image.open(os.path.join(kl, "sahne.png")).convert("RGBA")
    yerler = _odul_isik_yerleri()
    for n in (0, 1):
        t.alpha_composite(Image.open(os.path.join(kl, "isik_%d.png" % n)).convert("RGBA"), yerler[n])
    taban, lamba = haritalar_odul()
    h, w = taban.shape
    g = np.asarray(t.convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    kareler = []
    for n in (0, 1):
        er, ea = ON_ESKI["odul"][n]
        kareler.append(_boya(g, er, ea))
        yr, ya = ON_ODUL[n]
        kareler.append(_boya(_boya(g, yr, taban * ya), yr, lamba[2] * ya))
    _izgara(kareler, ["aksam ONCE", "aksam SONRA", "gece ONCE", "gece SONRA"], os.path.join(klasor, "odul_onizleme.jpg"))


def onizleme_anamenu(klasor):
    """Ana menu garaji (haritalari Tools/ana_menu_garaj_isik_haritalari.py yazar): once = yalniz aksam / gece yamasi, sonra =
    yama + garaj_ic_koyu + garaj_ic_sicak (UiAnaMenuGaraj.cs > AmgIcIsikYaz: sicak ON_GARAJ; koyu aksam 1, gece 0,35)."""
    kl = os.path.join(KOK, "AnaMenuToon")

    def oku(ad):
        return np.asarray(Image.open(os.path.join(kl, ad)).convert("RGBA").resize((960, 540), Image.LANCZOS)).astype(np.float32) / 255

    s, k = oku("garaj_ic_sicak.png")[..., 3], oku("garaj_ic_koyu.png")[..., 3]
    kareler = []
    for ad, hs, hk in (("aksam", ON_GARAJ[1], 1.0), ("gece", ON_GARAJ[2], 0.35)):
        g = oku("garaj_isik_%s.png" % ad)[..., :3]
        kareler.append(g)
        kareler.append(_boya(_boya(g, (0.03, 0.04, 0.11), k * hk), ON_GARAJ[0], s * hs))
    _izgara(kareler, ["aksam ONCE", "aksam SONRA", "gece ONCE", "gece SONRA"], os.path.join(klasor, "anamenu_onizleme.jpg"))


def onizleme_anamenu_katman(klasor, olcek=2):
    """Ana menu, gece, tiklanabilir canli katmanlar ACIK (mont, tabela: yerlesim > canli > nesneler; sarkac acisi 0), ekran
    2 kat buyuk (doku buyutulunce saydam kenar genisler: oyundaki gibi). Once: katman = gunduz tabani + gece varyanti ust uste
    (tabanin kenardan sizmasi: nesnenin cevresinde acik kontur). Sonra: yalniz varyant (UiAnaMenuEtkilesim.cs > AmoSetSizintiKes).
    Ikisinde de isik haritalari katmanlarin USTUNDE (oyundaki sira): katman ve sahne ayni tonu alir."""
    kl = os.path.join(KOK, "AnaMenuToon")
    j = json.load(open(os.path.join(kl, "garaj_yerlesim.json"), encoding="utf-8"))
    W2, H2 = 1920 * olcek, 1080 * olcek
    sahne = Image.open(os.path.join(kl, "garaj_isik_gece.png")).convert("RGBA").resize((W2, H2), Image.BILINEAR)

    def harita(ad):
        return np.asarray(Image.open(os.path.join(kl, ad)).convert("RGBA").resize((W2, H2), Image.BILINEAR)).astype(np.float32)[..., 3] / 255

    sicak, koyu = harita("garaj_ic_sicak.png"), harita("garaj_ic_koyu.png")
    kutu = (int(0.58 * W2), int(0.08 * H2), int(0.96 * W2), int(0.50 * H2))
    kareler = []
    for tabanli in (True, False):
        t = sahne.copy()
        for n in j["canli"]["nesneler"]:
            if not n.get("dosya"):
                continue
            x0, y0 = int(round(n["x0"] * W2)), int(round(n["y0"] * H2))
            boy = (int(round(n["x1"] * W2)) - x0, int(round(n["y1"] * H2)) - y0)
            for ek in ("_arka", "", "_on"):
                for ad in ([n["kod"] + ek] if tabanli else []) + [n["kod"] + ek + "_v_gece"]:
                    yol = os.path.join(kl, "Canli", ad + ".png")
                    if os.path.exists(yol):
                        t.alpha_composite(Image.open(yol).convert("RGBA").resize(boy, Image.BILINEAR), (x0, y0))
        g = np.asarray(t.convert("RGB")).astype(np.float32) / 255
        g = _boya(_boya(g, (0.03, 0.04, 0.11), koyu * 0.35), ON_GARAJ[0], sicak * ON_GARAJ[2])
        kareler.append(g[kutu[1]:kutu[3], kutu[0]:kutu[2]])
    _izgara(kareler, ["gece, katmanlar acik ONCE (taban + varyant)", "gece, katmanlar acik SONRA (yalniz varyant)"],
            os.path.join(klasor, "anamenu_katman_onizleme.jpg"), en=960, sutun=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Menu sahnelerinin aksam / gece ic isik haritalari (toon).")
    ap.add_argument("--sahne", default="hepsi", choices=sorted(SAHNELER) + ["odul", "hepsi"])
    ap.add_argument("--onizleme", metavar="KLASOR", help="harita yazma; once / sonra resimlerini bu klasore yaz")
    a = ap.parse_args()
    adlar = sorted(SAHNELER) if a.sahne == "hepsi" else [x for x in [a.sahne] if x in SAHNELER]
    odul = a.sahne in ("hepsi", "odul")
    if a.onizleme:
        os.makedirs(a.onizleme, exist_ok=True)
        for ad in adlar:
            onizleme(ad, a.onizleme)
        if odul:
            onizleme_odul(a.onizleme)
        if a.sahne == "hepsi":
            onizleme_anamenu(a.onizleme)
            onizleme_anamenu_katman(a.onizleme)
    else:
        for ad in adlar:
            isik, koyu = haritalar(ad)
            kl = os.path.join(KOK, SAHNELER[ad]["klasor"])
            yaz(isik, os.path.join(kl, "ic_isik.png"), SAHNELER[ad]["boy"])
            yaz(koyu, os.path.join(kl, "ic_koyu.png"), SAHNELER[ad]["boy"])
        if odul:
            taban, lamba = haritalar_odul()
            kl = os.path.join(KOK, "OdulDuvariToon")
            yaz(taban, os.path.join(kl, "ic_koyu.png"), ODUL_BOY)
            for n, v in sorted(lamba.items()):
                yaz(v, os.path.join(kl, "ic_koyu_%d.png" % n), ODUL_BOY)
