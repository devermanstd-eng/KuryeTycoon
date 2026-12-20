#!/usr/bin/env python3
"""
Kurye Tycoon: HUD v2'nin karanlık modu (u270, deneme dalı).

Resources/UI/Arayuz/HudV2.uss'teki renkli her kuralın karanlık karşılığını Resources/UI/Arayuz/Karanlik.uss'e yazar:
seçicinin başına ".hud-v2.karanlik" gelir (açık kuraldan daha güçlü), renk özelliğe göre çevrilir:
  • zemin (background-color): krem / beyaz yüzler → koyu lacivert-kömür yüzler; sarı / mavi / pembe vurgu zeminleri → koyu tonları
  • yazı (color): koyu mürekkep → açık; soluk mor-gri → açık gri; koyu yeşil / kırmızı / turuncu yazı → açık tonları
  • çerçeve (border-*-color): koyu mürekkep → en koyu çizgi; bej / açık çerçeve → koyu gri-lacivert
  • canlı renkler (şirket mavisi, sarı vurgu, kırmızı düğme...) aynen kalır.
El ile düzeltilecekler dosyanın sonundaki ELLE bölümünde (üretilen kuralları ezer). HudV2.uss değişince yeniden çalıştır:
  python3 Tools/Arayuz/karanlik_uret.py
"""
import colorsys
import os
import re

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GIRDI = os.path.join(KOK, "Resources", "UI", "Arayuz", "HudV2.uss")
CIKTI = os.path.join(KOK, "Resources", "UI", "Arayuz", "Karanlik.uss")

# ---- karanlık palet (gece mesaisi: lacivert-kömür, açık mürekkep)
YUZ = (32, 35, 48)          # panel yüzü
KART = (41, 45, 61)         # kart, düğme
KART_UST = (52, 57, 77)     # üstüne gelince
CUKUR = (24, 26, 36)        # çukur şerit, iç zemin
CERCEVE = (62, 67, 89)      # ince çerçeve
CERCEVE_KOYU = (8, 9, 14)   # mürekkep dış çizgi
YAZI = (236, 238, 246)
SOLUK = (162, 168, 194)
SARI_ZEMIN = (52, 61, 108)  # u272: açık sarı vurgu zemini → lacivert-çivit (koyu sarı kahverengi duruyordu: kullanıcı geri bildirimi)
MAVI_ZEMIN = (36, 50, 78)
PEMBE_ZEMIN = (78, 38, 42)
YESIL_ZEMIN = (30, 62, 44)
YESIL_YAZI = (104, 220, 136)
KIRMIZI_YAZI = (255, 128, 114)
TURUNCU_YAZI = (255, 178, 92)


BAS = """/* Kurye Tycoon: HUD v2 karanlık modu (u270, deneme dalı). Bu dosya ÜRETİLİR: Tools/Arayuz/karanlik_uret.py (elle değiştirme).
   Ayarlar > Oyun > "Karanlık mod": .karanlik sınıfı .hud-v2 ile aynı katmanlara eklenir (UiHudV2.cs > HudV2Uygula).
   Renkler: yüz rgb(32,35,48) · kart rgb(41,45,61) · çukur rgb(24,26,36) · çerçeve rgb(62,67,89) · yazı rgb(236,238,246) ·
   soluk rgb(162,168,194). Şirket rengi, sarı vurgu ve renkli düğmeler açık temadaki gibi. */

.hud-v2.karanlik {
    --v2-golge-renk: rgba(0, 0, 0, 0.45);
    --v2-cizgi-renk: rgba(4, 5, 10, 0.92);
    --v2-disk-golge-renk: rgba(0, 0, 0, 0.45);
    --zemin: rgb(32, 35, 48);
    --zemin-koyu: rgb(22, 24, 33);
    --yuzen: rgba(32, 35, 48, 0.97);
    --kart: rgb(41, 45, 61);
    --kart-ust: rgb(52, 57, 77);
    --kagit-acik: rgb(36, 39, 53);
    --dugme: rgb(44, 48, 65);
    --dugme-ust: rgb(56, 61, 82);
    --cerceve: rgb(8, 9, 14);
    --cizgi: rgba(236, 238, 246, 0.1);
    --kenar: rgb(62, 67, 89);
    --kenar-ust: rgb(78, 84, 110);
    --taban: rgb(8, 9, 14);
    --cukur: rgb(24, 26, 36);
    --yazi: rgb(236, 238, 246);
    --soluk: rgb(162, 168, 194);
    --etiket: rgb(214, 190, 140);
    --iyi: rgb(104, 220, 136);
    --kotu: rgb(255, 128, 114);
    --uyari: rgb(255, 178, 92);
    --sari: rgb(255, 204, 72);
    --ton-03: rgba(236, 238, 246, 0.03);
    --ton-04: rgba(236, 238, 246, 0.04);
    --ton-045: rgba(236, 238, 246, 0.045);
    --ton-05: rgba(236, 238, 246, 0.05);
    --ton-06: rgba(236, 238, 246, 0.06);
    --ton-07: rgba(236, 238, 246, 0.07);
    --ton-08: rgba(236, 238, 246, 0.08);
    --ton-1: rgba(236, 238, 246, 0.1);
    --ton-12: rgba(236, 238, 246, 0.12);
    --ton-13: rgba(236, 238, 246, 0.13);
    --ton-14: rgba(236, 238, 246, 0.14);
    --ton-18: rgba(236, 238, 246, 0.18);
    --ton-2: rgba(236, 238, 246, 0.2);
    --ton-22: rgba(236, 238, 246, 0.22);
    --ton-25: rgba(236, 238, 246, 0.25);
    --ton-3: rgba(236, 238, 246, 0.3);
    --ton-32: rgba(236, 238, 246, 0.32);
    --ton-35: rgba(236, 238, 246, 0.35);
    --ton-45: rgba(236, 238, 246, 0.45);
    --ton-5: rgba(236, 238, 246, 0.5);
    color: rgb(236, 238, 246);
}
"""

ELLE = """/* panel yüzünün üst ışık çizgisi ve alt kalınlığı (açık temada beyaz / bej) */
.hud-v2.karanlik .v2z-yuz { background-color: rgb(32, 35, 48); border-top-color: rgb(58, 63, 84); border-bottom-color: rgb(22, 24, 33); }
/* şirket armasının beyaz halkası (plaket şirket renginde) */
.hud-v2.karanlik .logo { border-color: rgb(255, 255, 255); }
/* haritadaki etiketler: koyu hap, açık yazı (gündüz haritada da okunur) */
.hud-v2.karanlik .harita-etiket { background-color: rgba(28, 31, 43, 0.92); border-color: rgba(0, 0, 0, 0.55); }

/* u272: seçenek şeridi (araç: bisiklet / scooter …, zorluk, hız) tepsisi çukur; seçili olan şirket renginde (U.Secenekler) */
.hud-v2.karanlik .secenekler { background-color: rgb(24, 26, 36); border-color: rgb(8, 9, 14); }
.hud-v2.karanlik .secenek:hover { background-color: rgb(52, 57, 77); }
/* ince ayraçlar ve yol bağları: çizgi rengi */
.hud-v2.karanlik .olaylar-ayrac,
.hud-v2.karanlik .yol-bag { background-color: rgb(62, 67, 89); }
/* uyarı hapları ve kutuları: koyu kart, kehribar yazı ve kenar (koyu sarı zemin kahverengi duruyordu) */
.hud-v2.karanlik .hedef-kalan,
.hud-v2.karanlik .v2d-seri,
.hud-v2.karanlik .rehber-adim { background-color: rgb(41, 45, 61); color: rgb(255, 200, 96); border-width: 1px; border-color: rgba(255, 196, 80, 0.55); }
.hud-v2.karanlik .fis-vade.yakin,
.hud-v2.karanlik .v2d-fatura.acil,
.hud-v2.karanlik .yz-metin.uyari-renk { background-color: rgb(41, 45, 61); border-color: rgb(236, 168, 44); }
.hud-v2.karanlik .yz-metin.uyari-renk { color: rgb(255, 200, 96); }
.hud-v2.karanlik .bilgi-kutusu { background-color: rgb(36, 50, 78); border-color: rgb(8, 9, 14); }
/* canlı sarı zeminlerin üstündeki yazı koyu kalır */
.hud-v2.karanlik .dock-oge.aktif .dock-yazi { color: rgb(30, 28, 48); }
/* u312: üstüne gelince ad etiketi nötr koyu (seçili etiket şirket renginde, UiPencere.cs) */
.hud-v2.karanlik .dock-oge:hover .dock-yazi { color: rgb(236, 238, 246); background-color: rgb(52, 57, 77); }
/* u323: seçili dil kartı çivit zemin, açık yazı (karanlıkta kartın zemini koyu kalıyor, yazısı da koyuydu: seçili dil okunmuyordu) */
.hud-v2.karanlik .dil-kart.dil-secili { background-color: rgb(52, 61, 108); }
.hud-v2.karanlik .dil-kart.dil-secili .dil-ad { color: rgb(236, 238, 246); }
.hud-v2.karanlik Button.dg.masa-dg.uyari { color: rgb(30, 28, 48); }
.hud-v2.karanlik Button.dg.masa-dg.uyari { background-color: rgb(255, 216, 90); }
.hud-v2.karanlik .yz-slider.unity-base-slider--horizontal:hover .unity-base-slider__dragger { background-color: rgb(255, 222, 120); }
/* menü tepsisindeki seçili disk: çivit (açık temada açık sarı) */
.hud-v2.karanlik .dock-oge.aktif .dock-disk { background-color: rgb(52, 61, 108); }
"""


def ayristir(s):
    s = s.strip()
    m = re.match(r"rgba?\(([^)]*)\)", s)
    p = [float(x) for x in m.group(1).split(",")]
    a = p[3] if len(p) > 3 else None
    return (int(p[0]), int(p[1]), int(p[2])), a


def yaz(rgb, a):
    if a is None:
        return "rgb(%d, %d, %d)" % tuple(rgb)
    return "rgba(%d, %d, %d, %s)" % (rgb[0], rgb[1], rgb[2], ("%.3f" % a).rstrip("0").rstrip("."))


def parlaklik(rgb):
    r, g, b = [x / 255.0 for x in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def hsv(rgb):
    return colorsys.rgb_to_hsv(*[x / 255.0 for x in rgb])


def ton_adi(rgb, esik=0.16):
    h, s, v = hsv(rgb)
    h *= 360
    if s < esik:
        return "gri"
    if h < 18 or h >= 335:
        return "kirmizi"
    if h < 48:
        return "turuncu"
    if h < 70:
        return "sari"
    if h < 170:
        return "yesil"
    if h < 255:
        return "mavi"
    if h < 300:
        return "mor"
    return "pembe"


def zemin(rgb, a, ustune=False):
    L = parlaklik(rgb)
    h, s, v = hsv(rgb)
    t = ton_adi(rgb)
    if a is not None and a <= 0.001:
        return rgb, a       # tamamen saydam
    if a is not None and a < 0.999 and L < 0.35:
        # koyu yarı saydam katman: hafif olanı (ince zemin, hap) açık tül olur; güçlü olanı (gölge, karartma) koyu kalır
        if a <= 0.25:
            return YAZI, a
        return (0, 0, 0), min(1.0, a * 1.35)
    if ustune and L >= 0.62 and s < 0.35:
        return KART_UST, a  # üstüne gelince: yüzden açık (açık temadaki gibi fark edilsin)
    t = ton_adi(rgb, 0.08)
    renkli_ton = t in ("yesil", "mavi", "pembe", "kirmizi", "mor") or (t in ("sari", "turuncu") and s > 0.17)   # krem değil, sarı   # açık yeşil / mavi / pembe zemin: anlamı var (tamam, bilgi, gecikti)
    if L >= 0.62 and s <= 0.22 and not renkli_ton:
        # açık ve renksize yakın: açıklık kademesi korunur (beyaz kart yüzün üstünde kabarık, krem şerit çukur, bej ayraç çizgi)
        if L >= 0.985:
            return KART, a
        if L >= 0.975:
            return YUZ, a
        if L >= 0.90:
            return CUKUR, a
        return CERCEVE, a
    if L >= 0.62 and s > 0.55:
        return rgb, a       # canlı vurgu (sarı seçili kart, dolum çubuğu, konfeti): aynen; üstündeki yazı ELLE'de koyu
    if L >= 0.62:
        if t in ("sari", "turuncu"):
            return SARI_ZEMIN, a
        if t == "mavi":
            return MAVI_ZEMIN, a
        if t in ("pembe", "kirmizi", "mor"):
            return PEMBE_ZEMIN, a
        if t == "yesil":
            return YESIL_ZEMIN, a
        return YUZ, a
    return rgb, a           # canlı / koyu zeminler aynen


def yazi(rgb, a):
    L = parlaklik(rgb)
    h, s, v = hsv(rgb)
    t = ton_adi(rgb)
    if L >= 0.55:
        return rgb, a       # açık yazı (renkli düğme üstü) aynen
    if s > 0.55:
        if t == "yesil":
            return YESIL_YAZI, a
        if t in ("kirmizi", "pembe"):
            return KIRMIZI_YAZI, a
        if t in ("turuncu", "sari"):
            return TURUNCU_YAZI, a
        if t == "mavi" and s > 0.6:
            return (130, 178, 255), a
    if v < 0.36:
        return YAZI, a      # mürekkep (koyu mor-lacivert)
    return SOLUK, a


def cerceve(rgb, a):
    L = parlaklik(rgb)
    h, s, v = hsv(rgb)
    if L < 0.16:
        return CERCEVE_KOYU, a
    if s < 0.32 and L >= 0.30:
        return CERCEVE, a
    return rgb, a


def cevir(ozellik, deger, ustune=False):
    def tek(m):
        rgb, a = ayristir(m.group(0))
        if ozellik == "color" or ozellik == "-unity-text-outline-color":
            r = yazi(rgb, a)
        elif ozellik.startswith("border"):
            r = cerceve(rgb, a)
        elif ozellik in ("background-color", "-unity-background-image-tint-color"):
            r = zemin(rgb, a, ustune) if ozellik == "background-color" else (rgb, a)
        elif ozellik == "text-shadow":
            r = (rgb, a)
        else:
            r = (rgb, a)
        return yaz(*r)
    return re.sub(r"rgba?\([^)]*\)", tek, deger)


def seciciler(s):
    cik = []
    for p in s.split(","):
        p = p.strip()
        if not p:
            continue
        if p.startswith(".hud-v2"):
            cik.append(".hud-v2.karanlik" + p[len(".hud-v2"):])
        else:
            cik.append(".hud-v2.karanlik " + p)
    return cik


def main():
    metin = open(GIRDI, encoding="utf-8").read()
    metin = re.sub(r"/\*.*?\*/", "", metin, flags=re.S)
    cikti = []
    sayi = 0
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", metin):
        sec, govde = m.group(1).strip(), m.group(2)
        if sec.startswith(".hud-v2") and sec.split(",")[0].strip() == ".hud-v2":
            continue            # değişken bloğu: aşağıda elle
        bildirimler = []
        for b in govde.split(";"):
            if ":" not in b:
                continue
            oz, de = b.split(":", 1)
            oz, de = oz.strip(), de.strip()
            if "rgb" not in de or oz.startswith("--v2-"):
                continue
            if oz.startswith("--"):
                # kuralın içinde yeniden tanımlanan renk değişkeni (Dikkat kartı, hedefler, durum kartları: --yazi / --soluk)
                tur = "color" if oz in ("--yazi", "--soluk", "--etiket", "--iyi", "--kotu", "--uyari", "--sari") else \
                      "border-color" if oz in ("--cizgi", "--kenar", "--kenar-ust", "--cerceve", "--taban") else "background-color"
                yeni = cevir(tur, de, ":hover" in sec)
            else:
                yeni = cevir(oz, de, ":hover" in sec)
            if yeni != de:
                bildirimler.append("%s: %s;" % (oz, yeni))
        if bildirimler:
            sayi += 1
            cikti.append(",\n".join(seciciler(sec)) + " { " + " ".join(bildirimler) + " }")
    bas, son = BAS, ELLE
    with open(CIKTI, "w", encoding="utf-8") as f:
        f.write(bas.rstrip() + "\n\n/* ---------------------------------------------------------------- üretilen kurallar (" + str(sayi) +
                " kural; HudV2.uss'ten, karanlik_uret.py) */\n\n")
        f.write("\n".join(cikti))
        f.write("\n\n/* ---------------------------------------------------------------- ELLE (karanlik_uret.py > ELLE) */\n\n")
        f.write(son.strip() + "\n")
    print("YAZILDI", CIKTI, sayi, "kural")


if __name__ == "__main__":
    main()
