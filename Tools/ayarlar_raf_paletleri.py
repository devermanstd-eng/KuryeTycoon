# -*- coding: utf-8 -*-
"""
Ayarlar ekranında tezgâhın altındaki çekmecelerin SEKME ETİKETLERİ (DİL, ŞEHİR, SES, EKRAN, GRAFİK, KLAVYE) için renk
paletleri: normal / üzerine gelince / seçili. Palet tek sabitle seçilir: Scripts/UI/Arayuz/UiAyarlarTabela.cs >
AysEtiketPalet (Simdiki = 0: sarı seçili + lacivert üstünde, USS'in asıl kuralları; 1–5 aşağıdaki PALETLER).
Kod yalnız Ayarlar köküne "ays-raf-N" sınıfını ekler; renkler USS'te (AyarlarSahne.uss ve AyarlarToon.uss'teki
">>> ays-raf" … "<<< ays-raf" arası bu betikle ÜRETİLİR: elle düzenleme, PALETLER tablosunu değiştirip --uss çalıştır).

VURGULAR: palet Simdiki'yken (kara tahta levha + açık yazı aynen kalır) yalnız ÜZERİNE GELİNCE ve SEÇİLİ durumlarını
değiştiren kombinasyonlar: UiAyarlarTabela.cs > AysEtiketVurgu (Simdiki = 0: sarı seçili + lacivert üstünde; 1–5 aşağıdaki
VURGULAR). Köke "ays-etv-N" sınıfı eklenir; USS'te ">>> ays-raf: vurgu" … "<<< ays-raf: vurgu" arası. Palet 1–5 seçiliyse
vurgu uygulanmaz (paletin kendi üstünde / seçili renkleri geçerli).

Seçili etiketin YAZI rengi satır içi stille konur (UiAyarlarSahne.cs > AysVurguYaz; satır içi stil USS'i ezer): o yüzden
aynı renk UiAyarlarTabela.cs > AysEtiketSeciliYazi / AysEtiketVurguSeciliYazi tablolarında da durur. --uss ve --kontrol ikisinin tuttuğuna bakar.

Kullanım (repo kökünden):
  python3 Tools/ayarlar_raf_paletleri.py --uss                   iki USS'teki üretilen blokları yeniden yazar
  python3 Tools/ayarlar_raf_paletleri.py --kontrol               USS blokları ve C# tablosu PALETLER ile aynı mı (yazmaz)
  python3 Tools/ayarlar_raf_paletleri.py --kontrast              paletlerin yazı / zemin kontrast oranları (WCAG)
  python3 Tools/ayarlar_raf_paletleri.py --onizleme klasor genis.png serit.png
  python3 Tools/ayarlar_raf_paletleri.py --onizleme-vurgu klasor genis.png serit.png     (VURGULAR: vurgu_N_*.png, karsilastirma2.png)
        gerçek ekran görüntülerinde her palet (etiketler yeniden boyanır): genis = tezgâhın göründüğü görüntü (1907 px
        genişlikte, DİL seçili), serit = çekmece şeridinin kırpması (1499 px, DİL üstünde + ŞEHİR seçili).
        Etiketlerin yeri GENIS_KUTU / SERIT_KUTU'da (o iki görüntüye göre ölçüldü; başka görüntüde değiştir).
"""
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USS_KLASIK = os.path.join(KOK, "Resources", "UI", "Arayuz", "AyarlarSahne.uss")
USS_TOON = os.path.join(KOK, "Resources", "UI", "Arayuz", "AyarlarToon.uss")
CS_TABELA = os.path.join(KOK, "Scripts", "UI", "Arayuz", "UiAyarlarTabela.cs")
YAZI_TIPI = os.path.join(KOK, "Resources", "Fonts", "ComicRelief-Bold.ttf")

ETIKETLER = ["DİL", "ŞEHİR", "SES", "EKRAN", "GRAFİK", "KLAVYE"]

# Şimdiki (palet 0, toon) renkler: yalnız önizlemedeki "Şimdiki" satırı ve kontrast dökümü için (burada üretilmez).
# normal: düğme saydam, sahnedeki kara tahta levha görünür (zemin = levhanın ortalama rengi).
SIMDIKI = {
    "ad": "0 · Şimdiki (sarı seçili, lacivert üstünde)", "enum": "Simdiki",
    "n": {"zemin": None, "kenar": None, "yazi": (240, 240, 255)},
    "u": {"zemin": (46, 42, 96), "kenar": (150, 150, 222), "yazi": (252, 206, 96)},
    "s": {"zemin": (244, 190, 72), "kenar": (150, 92, 28), "yazi": (36, 26, 58)},
    "levha": (48, 50, 58),
}

# palet N (1…). n = normal, u = üzerine gelince, s = seçili. zemin = dolgu; kenar = kenar çizgisi (klasikte dört yanda
# 1 px, toon'da yalnız altta 3 px "kalınlık"); yazi = yazı rengi. golge = yazının 1 px altındaki ince gölge / ışık
# (r, g, b, alfa 0–1; kazıma ya da kabartma hissi) ya da None.
PALETLER = [
    {"ad": "1 · Pirinç levha (kazıma yazı; seçili: koyu zemin, pirinç yazı)", "enum": "Pirinc",
     "n": {"zemin": (176, 142, 84), "kenar": (112, 84, 44), "yazi": (52, 34, 16), "golge": (255, 236, 190, 0.55)},
     "u": {"zemin": (206, 172, 108), "kenar": (128, 96, 50), "yazi": (40, 26, 12), "golge": (255, 244, 210, 0.65)},
     "s": {"zemin": (58, 38, 24), "kenar": (226, 186, 110), "yazi": (242, 208, 132), "golge": None}},
    {"ad": "2 · Krem emaye etiket (seçili: bordo)", "enum": "KremBordo",
     "n": {"zemin": (236, 226, 202), "kenar": (176, 160, 128), "yazi": (66, 42, 26), "golge": None},
     "u": {"zemin": (250, 244, 226), "kenar": (140, 40, 48), "yazi": (124, 30, 40), "golge": None},
     "s": {"zemin": (138, 34, 44), "kenar": (84, 16, 24), "yazi": (255, 240, 216), "golge": None}},
    {"ad": "3 · Yeşil emaye (seçili: krem, yeşil yazı)", "enum": "YesilEmaye",
     "n": {"zemin": (36, 82, 64), "kenar": (20, 50, 40), "yazi": (238, 230, 204), "golge": None},
     "u": {"zemin": (52, 110, 86), "kenar": (24, 60, 46), "yazi": (255, 250, 232), "golge": None},
     "s": {"zemin": (238, 228, 198), "kenar": (36, 82, 64), "yazi": (24, 62, 46), "golge": None}},
    {"ad": "4 · Ceviz kakma (seçili: bakır)", "enum": "CevizBakir",
     "n": {"zemin": (72, 44, 28), "kenar": (44, 26, 16), "yazi": (224, 196, 156), "golge": None},
     "u": {"zemin": (100, 62, 38), "kenar": (196, 112, 66), "yazi": (246, 222, 186), "golge": None},
     "s": {"zemin": (198, 112, 64), "kenar": (120, 58, 28), "yazi": (40, 20, 10), "golge": None}},
    {"ad": "5 · Dymo şerit (siyah; seçili: kırmızı)", "enum": "Dymo",
     "n": {"zemin": (26, 26, 30), "kenar": (8, 8, 10), "yazi": (244, 244, 240), "golge": (0, 0, 0, 0.45)},
     "u": {"zemin": (62, 62, 68), "kenar": (20, 20, 24), "yazi": (255, 255, 255), "golge": (0, 0, 0, 0.45)},
     "s": {"zemin": (192, 40, 38), "kenar": (120, 18, 20), "yazi": (255, 255, 255), "golge": (0, 0, 0, 0.40)}},
]

# vurgu N (1…): palet Simdiki'nin üstünde yalnız u (üzerine gelince) ve s (seçili). Renkler 3 ya da 4 bileşenli (4.: alfa 0–1;
# yarı saydam zemin kara tahta levhanın dokusunu gösterir). cerceve = N: kenar dört yanda N px (tebeşir çerçeve; toon'daki
# "yalnız altta 3 px" yerine); yoksa kenar görünümün kendi kalınlığında (klasik 1 px dört yan, toon altta 3 px).
_N = SIMDIKI["n"]
VURGULAR = [
    {"ad": "A · Tebeşir kremi (seçili: krem zemin, koyu yazı; üstünde: açılmış kara tahta + tebeşir çizgi)", "enum": "TebesirKrem",
     "n": _N,
     "u": {"zemin": (74, 78, 90), "kenar": (226, 220, 204), "yazi": (255, 255, 255), "golge": None},
     "s": {"zemin": (238, 230, 208), "kenar": (168, 150, 118), "yazi": (40, 36, 44), "golge": None}},
    {"ad": "B · Bakır / pas turuncu (seçili: bakır zemin, koyu yazı; üstünde: sıcak koyu + bakır çizgi)", "enum": "BakirPas",
     "n": _N,
     "u": {"zemin": (70, 56, 52), "kenar": (214, 128, 80), "yazi": (246, 196, 160), "golge": None},
     "s": {"zemin": (208, 116, 66), "kenar": (126, 58, 28), "yazi": (44, 20, 8), "golge": None}},
    {"ad": "C · Tebeşir yeşili (seçili: okul tahtası yeşili, krem yazı; üstünde: yeşilimsi koyu + açık yeşil çizgi)", "enum": "TebesirYesil",
     "n": _N,
     "u": {"zemin": (52, 66, 62), "kenar": (128, 184, 150), "yazi": (196, 232, 208), "golge": None},
     "s": {"zemin": (58, 112, 88), "kenar": (28, 66, 50), "yazi": (246, 242, 224), "golge": None}},
    {"ad": "D · Tebeşir çerçeve (seçili: levha koyu kalır, 2 px tebeşir çerçeve; üstünde: soluk çerçeve)", "enum": "TebesirCerceve",
     "n": _N,
     "u": {"zemin": (255, 255, 255, 0.07), "kenar": (244, 238, 220, 0.50), "yazi": (255, 255, 255), "golge": None, "cerceve": 1},
     "s": {"zemin": (30, 32, 40), "kenar": (244, 238, 220), "yazi": (255, 246, 222), "golge": None, "cerceve": 2}},
    {"ad": "E · Bordo / mühür kırmızısı (seçili: bordo zemin, krem yazı; üstünde: bordomsu koyu + gül çizgi)", "enum": "Bordo",
     "n": _N,
     "u": {"zemin": (72, 50, 56), "kenar": (206, 110, 104), "yazi": (255, 216, 206), "golge": None},
     "s": {"zemin": (150, 44, 46), "kenar": (88, 18, 22), "yazi": (255, 238, 214), "golge": None}},
]

# Önizleme: etiket düğmelerinin ekran görüntüsündeki kutuları (ilk düğmenin sol üstü, en, boy, adım) ve durumları.
GENIS_KUTU = {"x0": 273, "y0": 319, "en": 164, "boy": 38, "adim": 242, "genislik": 1907, "durum": "sunnnn"}
SERIT_KUTU = {"x0": 53, "y0": 56, "en": 164, "boy": 38, "adim": 242, "genislik": 1499, "durum": "usnnnn"}


# ------------------------------------------------------------------ renk yardımcıları
def onalti(renk):
    return "#%02X%02X%02X" % tuple(renk[:3])


def parlaklik(renk):
    def k(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * k(renk[0]) + 0.7152 * k(renk[1]) + 0.0722 * k(renk[2])


def kontrast(a, b):
    la, lb = parlaklik(a), parlaklik(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def _rgb(r):
    if len(r) > 3:
        return "rgba(%d, %d, %d, %.2f)" % (r[0], r[1], r[2], r[3])
    return "rgb(%d, %d, %d)" % tuple(r[:3])


def _duz(renk, zemin):
    """Yarı saydam rengi zeminin üstünde düzleştirir (kontrast ve onaltılık döküm için)."""
    if renk is None:
        return zemin
    if len(renk) < 4:
        return tuple(renk)
    return tuple(int(round(renk[i] * renk[3] + zemin[i] * (1 - renk[3]))) for i in range(3))


def _piksel(renk):
    return tuple(renk[:3]) + (int(round(renk[3] * 255)) if len(renk) > 3 else 255,)


def _golge(g):
    # her durumda yazılır: bir durumun gölgesi öbürüne taşmasın (yoksa saydam)
    if g is None:
        return "text-shadow: 0px 0px 0px rgba(0, 0, 0, 0);"
    return "text-shadow: 0px 1px 0px rgba(%d, %d, %d, %.2f);" % (g[0], g[1], g[2], g[3])


# ------------------------------------------------------------------ USS
def uss_etiket(toon):
    """Üretilen blok. Toon dosyasında kök seçici '.gs.ays.toon.ays-raf-N' (AyarlarToon.uss'in '.gs.ays.toon …' kurallarını geçsin)."""
    s = []
    for i, p in enumerate(PALETLER, 1):
        kok = (".gs.ays.toon.ays-raf-%d" if toon else ".gs.ays.ays-raf-%d") % i
        e = kok + " Button.gs-dg.ays-etiket"
        s.append("/* %s */" % p["ad"])
        for durum, secici in (("n", [e]),
                              ("u", [e + ":hover", e + ".ustunde"]),
                              ("s", [e + ".secili", e + ".secili:hover", e + ".secili.ustunde"])):
            d = p[durum]
            s.append("%s { background-color: %s; border-color: %s; color: %s; %s }" % (
                ",\n".join(secici), _rgb(d["zemin"]), _rgb(d["kenar"]), _rgb(d["yazi"]), _golge(d["golge"])))
    return "\n".join(s) + "\n"


def uss_vurgu(toon):
    """Üretilen blok: palet Simdiki'nin üstünde yalnız üstünde / seçili (normal kurala dokunmaz)."""
    s = []
    for i, p in enumerate(VURGULAR, 1):
        kok = (".gs.ays.toon.ays-etv-%d" if toon else ".gs.ays.ays-etv-%d") % i
        e = kok + " Button.gs-dg.ays-etiket"
        s.append("/* %s */" % p["ad"])
        for durum, secici in (("u", [e + ":hover", e + ".ustunde"]),
                              ("s", [e + ".secili", e + ".secili:hover", e + ".secili.ustunde"])):
            d = p[durum]
            cerceve = " border-width: %dpx;" % d["cerceve"] if d.get("cerceve") else ""
            s.append("%s { background-color: %s; border-color: %s;%s color: %s; }" % (
                ",\n".join(secici), _rgb(d["zemin"]), _rgb(d["kenar"]), cerceve, _rgb(d["yazi"])))
    return "\n".join(s) + "\n"


def _uss_desen(ad="etiket"):
    return re.compile(r"(/\* >>> ays-raf: %s[^\n]*\n).*?(/\* <<< ays-raf: %s \*/)" % (ad, ad), re.S)


def uss_yaz(yaz=True):
    """İki USS'teki '>>> ays-raf: etiket' … '<<< ays-raf: etiket' arasını yeniden yazar (yaz=False: yalnız karşılaştırır)."""
    tamam = True
    for yol, toon in ((USS_KLASIK, False), (USS_TOON, True)):
        with open(yol, encoding="utf-8") as f:
            metin = f.read()
        yeni = metin
        for ad, blok in (("etiket", uss_etiket(toon)), ("vurgu", uss_vurgu(toon))):
            desen = _uss_desen(ad)
            if not desen.search(yeni):
                raise SystemExit("%s: '>>> ays-raf: %s' işareti yok" % (os.path.basename(yol), ad))
            yeni = desen.sub(lambda m, blok=blok: m.group(1) + blok + m.group(2), yeni)
        if yeni != metin:
            tamam = False
            if yaz:
                with open(yol, "w", encoding="utf-8", newline="\n") as f:
                    f.write(yeni)
        print("%s: %s" % (os.path.basename(yol), "aynı" if yeni == metin else ("yazıldı" if yaz else "FARKLI")))
    return tamam


def cs_kontrol():
    """UiAyarlarTabela.cs: enum adları ve seçili yazı tabloları PALETLER / VURGULAR ile aynı sırada / renkte mi."""
    with open(CS_TABELA, encoding="utf-8") as f:
        metin = f.read()
    tamam = True
    for enum, tablo, liste in (("AysEtiketPaleti", "AysEtiketSeciliYazi", PALETLER),
                               ("AysEtiketVurgusu", "AysEtiketVurguSeciliYazi", VURGULAR)):
        m = re.search(r"enum %s\s*\{(.*?)\}" % enum, metin, re.S)
        adlar = re.findall(r"(\w+)\s*=\s*(\d+)", m.group(1)) if m else []
        beklenen = [("Simdiki", "0")] + [(p["enum"], str(i)) for i, p in enumerate(liste, 1)]
        if adlar != beklenen:
            tamam = False
            print("UiAyarlarTabela.cs: enum %s FARKLI: %s (beklenen %s)" % (enum, adlar, beklenen))
        m = re.search(r"%s\s*=\s*\{(.*?)\};" % tablo, metin, re.S)
        renkler = [tuple(int(v) for v in r) for r in re.findall(r"new Color32\((\d+),\s*(\d+),\s*(\d+),\s*255\)", m.group(1))] if m else []
        beklenen = [tuple(p["s"]["yazi"]) for p in liste]
        if renkler != beklenen:
            tamam = False
            print("UiAyarlarTabela.cs: %s FARKLI: %s (beklenen %s)" % (tablo, renkler, beklenen))
    if tamam:
        print("UiAyarlarTabela.cs: aynı")
    return tamam


def kontrast_dok():
    levha = SIMDIKI["levha"]
    for p in [SIMDIKI] + PALETLER + VURGULAR:
        print(p["ad"])
        for durum, ad in (("n", "normal "), ("u", "üstünde"), ("s", "seçili ")):
            d = p[durum]
            zemin = _duz(d["zemin"], levha)   # saydam / yarı saydam zemin: levhanın üstünde düzleşmiş hâli
            print("   %s  zemin %s  kenar %s  yazı %s  kontrast %4.1f : 1" % (
                ad, onalti(zemin) if d["zemin"] else "(levha)", onalti(_duz(d["kenar"], levha)) if d["kenar"] else "   —   ",
                onalti(d["yazi"]), kontrast(d["yazi"], zemin)))


# ------------------------------------------------------------------ önizleme (ekran görüntüsünü yeniden boyar)
BUYUT = 4   # kenar yumuşatma: etiket 4 kat büyük çizilir, küçültülür


def _yazi(boy):
    return ImageFont.truetype(YAZI_TIPI, boy)


def _aralikli_en(ciz, metin, yazi, aralik):
    return sum(ciz.textlength(c, font=yazi) for c in metin) + aralik * (len(metin) - 1)


def _aralikli_yaz(ciz, x, y, metin, yazi, aralik, renk):
    for c in metin:
        ciz.text((x, y), c, font=yazi, fill=renk)
        x += ciz.textlength(c, font=yazi) + aralik


def etiket_ciz(resim, x0, y0, en, boy, metin, d, levha):
    """Toon görünümündeki düğme: 4 px yuvarlak köşe, altta 3 px kenar, ortada kalın yazı (Comic Relief Bold, 1 px aralık)."""
    b = BUYUT
    # önce eski düğmeyi / yazıyı sil: levhanın düz rengi (sahnedeki kara tahta levha)
    ImageDraw.Draw(resim).rectangle([x0, y0, x0 + en - 1, y0 + boy - 1], fill=levha)
    yama = Image.new("RGBA", (en * b, boy * b), (0, 0, 0, 0))
    c = ImageDraw.Draw(yama)
    alt = 3   # yazının ortalandığı alanın altındaki kenar payı
    if d["zemin"] is not None and d.get("cerceve"):
        # dört yanda çerçeve (tebeşir çizgi): kenar renginde dolu kutu, içinde zemin
        k = d["cerceve"]
        alt = 0
        c.rounded_rectangle([0, 0, en * b - 1, boy * b - 1], radius=4 * b, fill=_piksel(d["kenar"]))
        c.rounded_rectangle([k * b, k * b, (en - k) * b - 1, (boy - k) * b - 1], radius=max(1, 4 - k) * b, fill=_piksel(d["zemin"]))
    elif d["zemin"] is not None:
        c.rounded_rectangle([0, 0, en * b - 1, boy * b - 1], radius=4 * b, fill=_piksel(d["kenar"]))
        c.rounded_rectangle([0, 0, en * b - 1, (boy - 3) * b - 1], radius=4 * b, fill=_piksel(d["zemin"]))
        c.rectangle([0, (boy - 8) * b, en * b - 1, (boy - 3) * b - 1], fill=_piksel(d["zemin"]))   # alt kenar düz çizgi
    yazi = _yazi(int(round(boy * 0.40 * b)))
    aralik = 1 * b
    w = _aralikli_en(c, metin, yazi, aralik)
    kutu = c.textbbox((0, 0), "DEHK", font=yazi)   # büyük harf yüksekliğine göre ortala (İ / Ş'nin noktası kaydırmasın)
    x = (en * b - w) / 2.0
    y = ((boy - alt) * b - (kutu[3] + kutu[1])) / 2.0
    g = d.get("golge")
    if g is not None:
        _aralikli_yaz(c, x, y + 1 * b, metin, yazi, aralik, (g[0], g[1], g[2], int(round(g[3] * 255))))
    _aralikli_yaz(c, x, y, metin, yazi, aralik, tuple(d["yazi"]) + (255,))
    yama = yama.resize((en, boy), Image.LANCZOS)
    resim.paste(yama, (x0, y0), yama)


def boyali(resim, kutu, palet):
    """Ekran görüntüsünün kopyasında altı etiketi palete göre yeniden boyar. Görüntü kutunun ölçüldüğü genişlikte değilse ölçekler."""
    r = resim.convert("RGB").copy()
    o = r.width / float(kutu["genislik"])
    levha = palet.get("levha", SIMDIKI["levha"])
    for i, metin in enumerate(ETIKETLER):
        d = palet[kutu["durum"][i]]
        if d["zemin"] is None:
            continue   # saydam düğme (palet Simdiki'nin normal durumu): sahnedeki levha ve yazısı olduğu gibi kalır
        etiket_ciz(r, int(round((kutu["x0"] + kutu["adim"] * i) * o)), int(round(kutu["y0"] * o)),
                   int(round(kutu["en"] * o)), int(round(kutu["boy"] * o)), metin, d, levha)
    return r


def _baslik(en, metin, boy=40, yazi_boy=20, zemin=(34, 26, 22), renk=(246, 236, 214)):
    b = Image.new("RGB", (en, boy), zemin)
    ImageDraw.Draw(b).text((14, (boy - yazi_boy) // 2 - 2), metin, font=_yazi(yazi_boy), fill=renk)
    return b


def _renk_satiri(en, palet, boy=54):
    """Paletin dokuz rengi: durum başına zemin / kenar / yazı kutucukları ve onaltılık kodları."""
    b = Image.new("RGB", (en, boy), (46, 36, 30))
    c = ImageDraw.Draw(b)
    kucuk = _yazi(13)
    x = 14
    for durum, ad in (("n", "normal"), ("u", "üstünde"), ("s", "seçili")):
        d = palet[durum]
        c.text((x, 6), ad, font=kucuk, fill=(246, 236, 214))
        xx = x
        for anahtar in ("zemin", "kenar", "yazi"):
            renk = d[anahtar]
            if renk is None:
                c.rectangle([xx, 26, xx + 22, 46], outline=(150, 140, 126))
                c.text((xx + 28, 28), "saydam", font=kucuk, fill=(200, 190, 172))
            else:
                duz = _duz(renk, SIMDIKI["levha"])
                c.rectangle([xx, 26, xx + 22, 46], fill=duz, outline=(20, 14, 12))
                c.text((xx + 28, 28), onalti(duz) + ("*" if len(renk) > 3 else ""), font=kucuk, fill=(226, 214, 190))
            xx += 104
        x += 104 * 3 + 30
    return b


def _ust_uste(parcalar, zemin=(34, 26, 22)):
    en = max(p.width for p in parcalar)
    t = Image.new("RGB", (en, sum(p.height for p in parcalar)), zemin)
    y = 0
    for p in parcalar:
        t.paste(p, (0, y))
        y += p.height
    return t


def onizleme(klasor, genis_yol, serit_yol, vurgu=False):
    """vurgu=False: PALETLER (palet_N_*.png, karsilastirma.png); True: VURGULAR (vurgu_N_*.png, karsilastirma2.png)."""
    os.makedirs(klasor, exist_ok=True)
    genis = Image.open(genis_yol).convert("RGB")
    serit = Image.open(serit_yol).convert("RGB")
    yollar = []
    liste, enum, on_ek, ozet = (VURGULAR, "AysEtiketVurgusu", "vurgu", "karsilastirma2.png") if vurgu else (PALETLER, "AysEtiketPaleti", "palet", "karsilastirma.png")
    ust = "Ayarlar · çekmece etiketleri: %s (DİL = üzerine gelinmiş, ŞEHİR = seçili, öbürleri normal)" % (
        "üstünde / seçili kombinasyonları, normal aynı" if vurgu else "paletler")
    karsilastirma = [_baslik(serit.width, ust, 48, 22)]
    for i, p in enumerate([SIMDIKI] + liste):
        g = genis if i == 0 else boyali(genis, GENIS_KUTU, p)
        s = serit if i == 0 else boyali(serit, SERIT_KUTU, p)
        karsilastirma += [_baslik(serit.width, ("0 · Şimdiki (sarı seçili, lacivert üstünde)" if i == 0 else p["ad"]) + "   ·   %s.%s = %d" % (enum, p["enum"], i), 40, 17 if vurgu else 20), s]
        if i == 0:
            continue
        # tek palet: tezgâhlı geniş görüntü (DİL seçili, ŞEHİR üstünde) + şerit (2 kat büyütülmüş orta kısım) + renk kodları
        buyuk = s.crop((0, 40, min(s.width, genis.width // 2), 110)).resize((min(s.width, genis.width // 2) * 2, 140), Image.LANCZOS)
        tek = _ust_uste([
            _baslik(genis.width, p["ad"] + "   ·   %s.%s = %d" % (enum, p["enum"], i), 48, 22),
            g.crop((0, 0, genis.width, min(genis.height, 400))),
            _baslik(genis.width, "yakından (2×): DİL = üzerine gelinmiş, ŞEHİR = seçili, SES = normal", 34, 16),
            buyuk,
            _renk_satiri(genis.width, p),
        ])
        yol = os.path.join(klasor, "%s_%d_%s.png" % (on_ek, i, p["enum"].lower()))
        tek.save(yol)
        yollar.append(yol)
    yol = os.path.join(klasor, ozet)
    _ust_uste(karsilastirma).save(yol)
    yollar.append(yol)
    for y in yollar:
        print(y)


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == "--uss":
        uss_yaz(True)
        if not cs_kontrol():
            raise SystemExit(1)
    elif a[0] == "--kontrol":
        t1 = uss_yaz(False)
        t2 = cs_kontrol()
        if not (t1 and t2):
            raise SystemExit(1)
    elif a[0] == "--kontrast":
        kontrast_dok()
    elif a[0] in ("--onizleme", "--onizleme-vurgu") and len(a) == 4:
        onizleme(a[1], a[2], a[3], vurgu=a[0] == "--onizleme-vurgu")
    else:
        print(__doc__)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
