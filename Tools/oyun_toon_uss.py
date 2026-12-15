#!/usr/bin/env python3
"""Oyun içi toon arayüzünün taban stilini üretir (toon turu, deneme).

Kullanım (repo kökünden):  python3 Tools/oyun_toon_uss.py

Resources/UI/Arayuz/Kurye.uss ve HudV2.uss'teki BÜTÜN renk bildirimlerini okur ve aynı kuralları ".toon" sınıfının altında,
renkleri toon paletine (düz lacivert yüzeyler, lavanta kenar, beyaz yazı, doygun vurgular) çevirerek
Resources/UI/Arayuz/OyunToonTaban.uss'e yazar. İki ana dosyaya dokunmaz.

Neden bütün renk bildirimleri (var(...) olanlar dahil): her kuralın seçicisi tam bir sınıf güçlenir (".x" → ".toon .x",
".hud-v2 .x" → ".toon.hud-v2 .x"); böylece üretilen kurallar asıllarını ezer ama kendi aralarındaki öncelik sırası asıl
dosyalardakiyle birebir aynı kalır. Yalnız rgb'li kurallar çevrilseydi, var(...) kullanan daha güçlü bir asıl kural
zayıf kuralın toon kopyasına yenilirdi.

Elle yazılan tasarım kararları (değişkenler, düğmeler, sekmeler, istisnalar) OyunToon.uss'te; o dosya bundan SONRA yüklenir.
Kurye.uss ya da HudV2.uss'e renkli yeni kural eklenince bu betik yeniden çalıştırılır.
"""
import colorsys
import os
import re

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USS = os.path.join(KOK, "Resources", "UI", "Arayuz")

# Toon paleti (AnaMenuToon.uss ile aynı aile)
DERIN = (16, 14, 40)        # çukur, ray, en koyu
PANEL = (30, 28, 66)        # panel yüzü
KART = (42, 40, 92)         # kart
KABARIK = (56, 53, 118)     # düğme, kabarık kutu
USTUNDE = (72, 68, 146)     # üstüne gelince
LAVANTA = (150, 150, 222)   # kenar
LAVANTA_SOLUK = (104, 102, 178)
LAVANTA_ACIK = (214, 214, 248)
BEYAZ = (244, 244, 255)     # yazı
SOLUK = (190, 190, 236)     # ikincil yazı
MUREKKEP = (36, 26, 58)     # sarı / açık zemin üstünde yazı
IYI = (112, 226, 128)
KOTU = (255, 120, 104)
UYARI = (255, 180, 88)
MAVI = (130, 184, 255)
KEHRIBAR = (116, 88, 40)    # soluk sarı zeminlerin (uyarı kutusu, yaklaşan vade) koyu karşılığı

RENK_OZELLIKLERI = {
    "color", "background-color", "border-color", "border-top-color", "border-right-color", "border-bottom-color",
    "border-left-color", "-unity-background-image-tint-color", "-unity-text-outline-color",
}

# Bu turda başka ajanların ekranları (kurulum, ana menü, kayıtlar, ayarlar sahnesi, rozet panosu, ödül duvarı) ve yükleme
# perdesi (OyunToon.uss'te elle): seçicisinde bunlardan biri geçen kural atlanır.
ATLA = re.compile(r"\.(kurulum|anamenu|am-|ag-|gs\b|gs-|ks-|kys|ays|pano|yukleme|od-|rk-|test-|fps)")

RGB = re.compile(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)")


def parlaklik(c):
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255.0


def hsv(c):
    h, s, v = colorsys.rgb_to_hsv(c[0] / 255.0, c[1] / 255.0, c[2] / 255.0)
    return h * 360.0, s, v


def karistir(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def notr_mu(c):
    """Gri / krem / sıcak koyu / mor mürekkep: tonu taşınmayan renkler."""
    h, s, v = hsv(c)
    if v < 0.34 and s < 0.62 and not (70 <= h <= 200):
        return True          # koyu kömür, koyu mürekkep (yeşil hariç)
    if 225 <= h <= 300 and s < 0.5:
        return True          # mor-gri mürekkep tonları
    if 25 <= h <= 65:
        return s < 0.165 or (v < 0.8 and s < 0.36)   # krem, bej
    return s < 0.07


def vurgu(c):
    """Doygun rengin ailesi."""
    h, _, _ = hsv(c)
    if h < 22 or h >= 335:
        return KOTU
    if h < 62:
        return UYARI
    if h < 175:
        return IYI
    return MAVI


def tam_ton(c):
    h, _, _ = hsv(c)
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, 0.74, 1.0)
    return (int(r * 255), int(g * 255), int(b * 255))


def zemin(c, a, ustunde):
    if a == 0:
        return c, a
    h, s, v = hsv(c)
    if a < 1:
        if max(c) <= 10:
            return c, a                                   # siyah karartma
        if v < 0.12:
            return (14, 12, 36), a                        # sıcak siyah yarı saydam zemin (harita etiketi, perde) → lacivert
        if notr_mu(c) and v < 0.5:
            if a >= 0.5:
                return (12, 10, 34), a                    # perde
            return (170, 170, 255), min(1.0, a * 1.6)     # ince mürekkep katmanı → lavanta
        if notr_mu(c):
            if a >= 0.85:
                return PANEL, a                           # yarı saydam krem yüz
            return (200, 200, 255), a                     # ince krem katmanı
        return c, a
    if notr_mu(c):
        if v < 0.35:                                      # klasik koyu tema
            if v < 0.095:
                return DERIN, a
            if v < 0.15:
                return PANEL, a
            if v < 0.185:
                return KART, a
            if v < 0.23:
                return KABARIK, a
            return USTUNDE, a
        if v > 0.8:                                       # açık tema
            if ustunde:
                return USTUNDE, a
            if s < 0.03:
                return KART, a
            return (PANEL if v >= 0.975 else DERIN), a
        return USTUNDE, a
    if v > 0.85 and s < 0.6 and (s < 0.45 or 25 <= h <= 65):   # soluk renkli zemin (açık kırmızı / yeşil / mavi / sarı)
        if 25 <= h <= 65:
            return (USTUNDE if ustunde else KEHRIBAR), a  # soluk sarı: koyu kehribar (lacivertle karışınca çamur oluyordu)
        return karistir(KART, tam_ton(c), 0.3), a
    if v < 0.4 and 200 <= h <= 260:                       # koyu lacivert (yükleme, telefon)
        return PANEL, a
    return c, a


def yazi(c, a, acik_zemin):
    if a == 0:
        return c, a
    l = parlaklik(c)
    if acik_zemin:
        return (MUREKKEP if l < 0.5 else c), a
    if notr_mu(c):
        if l > 0.6:
            h, s, v = hsv(c)
            return (BEYAZ if v > 0.9 else SOLUK), a
        return (BEYAZ if l < 0.22 else SOLUK), a
    if l < 0.42:
        return vurgu(c), a
    return c, a


def kenar(c, a, alt):
    if a == 0:
        return c, a
    l = parlaklik(c)
    if not notr_mu(c):
        h, s, v = hsv(c)
        if s < 0.3 and v > 0.75:                          # soluk mavi-gri kenar
            return LAVANTA_SOLUK, a
        return c, a
    if a < 1:
        return LAVANTA, a
    if l > 0.9:
        return LAVANTA_ACIK, a
    if l < 0.25:
        return (DERIN if alt else LAVANTA), a
    return (DERIN if alt else LAVANTA_SOLUK), a


def golge(deger):
    """Yazı gölgesi: bulanık / parıltı yok; sert, kaymış koyu gölge kalır (haritanın üstündeki yazılar okunsun)."""
    m = RGB.search(deger)
    olcu = re.findall(r"(-?[\d.]+)(?:px)?", deger[:m.start()] if m else deger)
    x = float(olcu[0]) if len(olcu) > 0 else 0.0
    y = float(olcu[1]) if len(olcu) > 1 else 0.0
    if x == 0 and y == 0:
        y = 1.0
    a = 0.9
    if m and m.group(4) is not None:
        a = max(0.75, float(m.group(4)))
    return "%gpx %gpx 0 %s" % (x, y, bicim(DERIN, a))


def bicim(c, a):
    if a >= 1:
        return "rgb(%d, %d, %d)" % c
    return "rgba(%d, %d, %d, %s)" % (c[0], c[1], c[2], ("%.3f" % a).rstrip("0").rstrip("."))


def oku(deger):
    m = RGB.fullmatch(deger.strip())
    if not m:
        return None
    c = tuple(int(round(float(m.group(i)))) for i in (1, 2, 3))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    return c, a


def kurallar(metin):
    metin = re.sub(r"/\*.*?\*/", "", metin, flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", metin):
        secici = " ".join(m.group(1).split())
        bildirimler = []
        for b in m.group(2).split(";"):
            if ":" not in b:
                continue
            ad, deger = b.split(":", 1)
            bildirimler.append((ad.strip(), deger.strip()))
        yield secici, bildirimler


def secici_cevir(secici):
    cikti = []
    for parca in secici.split(","):
        parca = parca.strip()
        if not parca or parca == ":root" or ATLA.search(parca):
            continue
        if parca == ".hud-v2":
            continue                                      # değişken bloğu: OyunToon.uss'te elle
        if parca.startswith(".hud-v2 "):
            cikti.append(".toon.hud-v2 " + parca[len(".hud-v2 "):])
        elif parca.startswith(".hud-v2"):
            cikti.append(".toon" + parca)
        else:
            cikti.append(".toon " + parca)
    return cikti


def cevir(dosya):
    with open(os.path.join(USS, dosya), encoding="utf-8") as f:
        metin = f.read()
    satirlar = []
    for secici, bildirimler in kurallar(metin):
        hedef = secici_cevir(secici)
        if not hedef:
            continue
        ustunde = ":hover" in secici or ":active" in secici
        # önce zemin: yazı rengi kuralın kendi zeminine göre seçilir
        yeni_zemin = None
        for ad, deger in bildirimler:
            if ad == "background-color":
                r = oku(deger)
                if r:
                    yeni_zemin = zemin(r[0], r[1], ustunde)
        acik_zemin = yeni_zemin is not None and yeni_zemin[1] >= 0.9 and parlaklik(yeni_zemin[0]) > 0.5
        cikti = []
        for ad, deger in bildirimler:
            if ad == "text-shadow":
                cikti.append("text-shadow: " + golge(deger))
                continue
            if ad.startswith("--"):
                # alt ağaçta yeniden tanımlanan renk değişkeni (ör. ".hud-v2 .olaylar { --yazi: mürekkep }"): toon karşılığı
                r = oku(deger)
                if r is None:
                    continue
                c, a = r
                if ad in ("--yazi", "--soluk", "--etiket", "--iyi", "--kotu", "--uyari", "--sari"):
                    c, a = yazi(c, a, False)
                elif ad in ("--cizgi", "--kenar", "--kenar-ust", "--cerceve", "--taban"):
                    c, a = kenar(c, a, ad == "--taban")
                else:
                    c, a = zemin(c, a, False)
                cikti.append("%s: %s" % (ad, bicim(c, a)))
                continue
            if ad not in RENK_OZELLIKLERI:
                continue
            r = oku(deger)
            if r is None:
                cikti.append("%s: %s" % (ad, deger))      # var(...) ve anahtar sözcükler aynen (öncelik sırası korunsun)
                continue
            c, a = r
            if ad == "background-color":
                c, a = zemin(c, a, ustunde)
            elif ad == "color":
                c, a = yazi(c, a, acik_zemin)
            elif ad == "-unity-text-outline-color":
                c, a = (DERIN, a) if notr_mu(c) and parlaklik(c) < 0.4 else (c, a)
            elif ad == "-unity-background-image-tint-color":
                c, a = (BEYAZ, a) if notr_mu(c) and parlaklik(c) < 0.4 else (c, a)
            else:
                c, a = kenar(c, a, ad == "border-bottom-color")
            cikti.append("%s: %s" % (ad, bicim(c, a)))
        if cikti:
            satirlar.append("%s { %s; }" % (",\n".join(hedef), "; ".join(cikti)))
    return satirlar


def main():
    bas = (
        "/* Oyun içi toon arayüzü, TABAN (toon turu, deneme). BU DOSYA ÜRETİLİR: elle düzenleme, Tools/oyun_toon_uss.py'yi çalıştır.\n"
        "   Kurye.uss ve HudV2.uss'teki bütün renk bildirimlerinin \".toon\" altındaki karşılığı: aynı kurallar, bir sınıf daha güçlü\n"
        "   seçiciyle, renkler toon paletine çevrilmiş (düz lacivert yüzey, lavanta kenar, beyaz yazı; yazı gölgesi yok).\n"
        "   Tasarım kararları ve istisnalar OyunToon.uss'te (bundan sonra yüklenir). \"toon\" sınıfı yokken hiçbir şeyi değiştirmez. */\n"
    )
    parcalar = [bas]
    for dosya in ("Kurye.uss", "HudV2.uss"):
        satirlar = cevir(dosya)
        parcalar.append("\n/* ================================================================ %s (%d kural) */\n" % (dosya, len(satirlar)))
        parcalar.append("\n".join(satirlar) + "\n")
    hedef = os.path.join(USS, "OyunToonTaban.uss")
    with open(hedef, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(parcalar))
    print("yazıldı:", hedef)


if __name__ == "__main__":
    main()
