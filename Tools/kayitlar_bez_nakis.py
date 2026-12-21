# Kurye Tycoon · Kayıtlı oyunlar ekranı: açıklama bezinin üstündeki yazı İPLİKLE İŞLENMİŞ (nakış) olarak (u388;
# UiKayitlarBez.cs > "nakış yazı" bölümü, anahtar: UiKayitlarSahne.cs > KysBezNakis). Erman: "Bunun üstünde yazanları örgü
# gibi yazmak istiyorum, fontla yazınca kötü duruyor, yapay duruyor."
#
# Çıktı (her dil × her stil): Resources/UI/ArayuzToon/BezNakis/nakis_<stil>_<dil>.png + nakis.txt (dizin: arayüz buradan
# ölçüyü ve metnin özetini okur; metin değişmişse ya da resim yoksa eski yazıya (Label) düşer). Hepsi prosedürel.
#
# NASIL: yazı tipi yalnız HARFİN BİÇİMİ için kullanılır (kalıp); ekrana yazı tipi çizilmez.
#   1) Metin, arayüzdeki sığdırmanın (UiKayitlarBez.cs > KysBezSigdir: SigOlc / SigSatir) aynısıyla satırlara bölünür; bezin
#      eni ve boy sınırı yerlesim.json'dan (KysBezYerHesapla'nın aynısı). Arayüz bezin boyunu bu resimden türetir.
#   2) Her satır yüksek çözünürlükte maske olarak çizilir (Arapça birleşik harfler ve yön: Pillow + raqm), maskenin
#      İSKELETİ (orta çizgisi) çıkarılır, iskelet yollara ayrılır (uçlar, kavşaklar, halkalar).
#   3) SAP İŞİ (varsayılan): her yol kısa düz dikişlere bölünür (iğne ardı: bir dikişin bittiği delikten öbürü başlar;
#      eğride dikiş kısalır). Noktalar (i, ü, nokta, iki nokta) birer DÜĞÜM (Fransız düğümü).
#   4) Her dikiş bükümlü bir iplik parçası olarak aydınlatılır: yuvarlak kesit (ışıklı üst kenar, gölgeli alt kenar;
#      sahnenin lambası sağ üstte), bükümün çapraz çizgileri, uçlarda kumaşa dalış (incelir, koyulaşır), deliklerde küçük
#      çukur gölgesi, kumaşa düşen ince gölge, komşu dikişe düşen gölge. Boy, yön, kalınlık ve renk dikişten dikişe azıcık
#      değişir (el işi).
# Varsayılan teknik (u388, oyuncunun seçimi): "kanavice" (kanvasın örgüsüne oturan X dikişleri). Öbürleri: "sap" (iğne ardı,
# yukarıda anlatılan; küçük boyda yazı tipine yakın duruyor), "saten" (harfin gövdesini
# kaplayan sık paralel dikişler: bu boyda dikişler seçilmiyor, kabartma baskı gibi kalıyor).
#
# Ölçüler UiKayitlarBez.cs'teki Kbn* sabitleriyle aynı olmalı (K: doku px / tasarım px).
#
# Kullanım (repo kökünden, Unity'ye gerek yok; numpy, Pillow (raqm'li), opencv-python, scikit-image, fonttools):
#   python3 Tools/kayitlar_bez_nakis.py                 # bütün diller × iki stil → Resources/UI/ArayuzToon/BezNakis
#   python3 Tools/kayitlar_bez_nakis.py --dil tr,de     # yalnız bu diller (dizin dosyasındaki öbür satırlar korunur)
#   python3 Tools/kayitlar_bez_nakis.py --cikti /tmp/x  # başka klasöre
# Yeni PNG'lerin .meta'sı yoksa yazılır (yeni GUID); var olan .meta'ya dokunulmaz.
# Çeviri (Resources/Dil/<dil>.txt) ya da sahne (yerlesim.json) değişince yeniden çalıştır.
import os, sys, math, json, uuid, zlib, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "Resources", "UI", "ArayuzToon", "BezNakis")
METIN_TR = "Bir kaydı yükle ya da boş bir yuvada yeni şirket kur. Oyun her gece kendini o yuvaya kaydeder."
DILLER = ["tr", "en", "de", "fr", "es", "it", "pt", "ru", "pl", "hu", "ja", "zh", "ko", "ar"]
STILLER = ["toon", "klasik"]

# ---- ölçüler
K = 3                      # doku pikseli / tasarım pikseli (UiKayitlarBez.cs > KbnK)
SS = 3                     # üretimde üst örnekleme
Q = K * SS                 # üretim pikseli / tasarım pikseli
PAY = 4                    # yazı bloğunun çevresindeki pay (tasarım px: gölge, taşan uçlar; KbnPay)
TG, TY = 1920.0, 1080.0    # sahnenin tasarım boyu

# ---- UiKayitlarBez.cs sabitleri (yerleşim ve sığdırma; değişirse burada da değiştir)
KbzKenarPay, KbzAnahtarGorunen = 10.0, 0.80
KbzEnAzBoy, KbzTercihBoy, KbzEnCokBoy, KbzIcX, KbzIcY = 44.0, 80.0, 132.0, 19.0, 8.5
KbzEnYapisik, KbzSolPayYapisik, KbzUstBoslukYapisik = 256.0, 9.0, 8.0
KbzBoruPay, KbzSigortaPay, KbzDarEn, KbzIcXDar = 0.30, 8.0, 200.0, 13.0
KbzSigortaBant, KbzSatirCezasi = 0.16, 0.93
KbzEtiketBoy, KbzEtiketHalka = 118.0, 7.5
# nakışta yazı boyu (tasarım px): en çok, rahat alt sınır (bez tercih edilen boyu aşmadan), en az (dikişler bundan küçük
# harfte birbirine girer: bez gerekirse sigorta kutusunun önüne uzar)
NAKIS_YAZI_EN_COK, NAKIS_YAZI_RAHAT, NAKIS_YAZI_EN_AZ = 13.0, 11.0, 10.0
SATIR_ORAN_EN_COK = 1.30   # satır aralığı / yazı boyu üst sınırı (el yazısı ve CJK yazı tiplerinin kendi aralığı çok geniş)

# sahnenin ışığı: lamba sağ üstte (kayitlar_bez_kumas.py ile aynı yön); x sağa, y aşağı, z kumaştan dışarı
ISIK_YON = np.array([0.50, -0.60, 0.62], np.float32)
ISIK_YON /= np.linalg.norm(ISIK_YON)
GOLGE_KAY = (-0.30, 0.42)  # ipliğin kumaşa düşen gölgesi (tasarım px: sola aşağı)

STIL = {
    # iplik: koyu lacivert (toon: sahnenin lavanta gölgeleriyle uyumlu, biraz canlı; klasik: daha koyu, mat). Gölge rengi kumaşınkiyle aynı.
    "toon": dict(iplik=(44, 50, 104), parlak=(176, 184, 232), golge=(52, 38, 66), golge_alfa=0.62, ortam=0.34, yayik=1.05, parlama=0.30,
                 kademe=True),
    "klasik": dict(iplik=(36, 40, 76), parlak=(150, 158, 204), golge=(24, 17, 14), golge_alfa=0.64, ortam=0.32, yayik=1.02, parlama=0.20,
                   kademe=False),
}

# ---- yazı tipleri: yalnız harf kalıbı. Latin / Kiril: projedeki el yazısı (Comic Relief: iki stilde de; elle işlenmiş yazıya
# en yakın, tek kalınlıkta çizgi). Japonca / Çince / Korece / Arapça: oyun da sistem yazı tipini kullanır (Dil.cs > yaziTipleri);
# burada ilk bulunan (macOS, Windows, Linux yolları).
YAZI_LATIN = os.path.join(KOK, "Resources", "Fonts", "ComicRelief-Regular.ttf")
YAZI_SISTEM = {
    "ja": [("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0), ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
           ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0), ("C:/Windows/Fonts/YuGothR.ttc", 0), ("C:/Windows/Fonts/meiryo.ttc", 0)],
    "zh": [("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2), ("/System/Library/Fonts/PingFang.ttc", 0),
           ("/System/Library/Fonts/STHeiti Light.ttc", 0), ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0), ("C:/Windows/Fonts/msyh.ttc", 0)],
    "ko": [("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 1), ("/System/Library/Fonts/AppleSDGothicNeo.ttc", 0),
           ("C:/Windows/Fonts/malgun.ttf", 0)],
    "ar": [("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0), ("/System/Library/Fonts/GeezaPro.ttc", 0),
           ("/System/Library/Fonts/Supplemental/GeezaPro.ttc", 0), ("C:/Windows/Fonts/tahoma.ttf", 0), ("C:/Windows/Fonts/arial.ttf", 0)],
}
# dile göre dikiş ayarı: iplik kalınlığı (yarıçap, tasarım px), dikiş boyu, harf arası, yazı boyu çarpanı
DIL_AYAR = {
    "varsayilan": dict(yari=0.60, dikis=2.7, aralik=0.055, boy=1.0),
    "ja": dict(yari=0.46, dikis=2.1, aralik=0.05, boy=1.0),
    "zh": dict(yari=0.46, dikis=2.1, aralik=0.05, boy=1.0),
    "ko": dict(yari=0.50, dikis=2.2, aralik=0.04, boy=1.0),
    "ar": dict(yari=0.55, dikis=2.5, aralik=0.0, boy=1.0),
}


def ayar(kod):
    return DIL_AYAR.get(kod, DIL_AYAR["varsayilan"])


def cjk_mi(c):
    o = ord(c)
    return (0x2E80 <= o < 0xA000) or (0xF900 <= o < 0xFB00) or (0xFF00 <= o < 0xFFF0) or (0xAC00 <= o < 0xD7B0)


def yazi_yolu(kod):
    if kod in YAZI_SISTEM:
        for yol, ix in YAZI_SISTEM[kod]:
            if os.path.exists(yol):
                return yol, ix
        raise RuntimeError("'%s' için yazı tipi bulunamadı (YAZI_SISTEM listesine ekle)" % kod)
    return YAZI_LATIN, 0


_yazi = {}


def yazi(kod, boy):
    a = (kod if kod in YAZI_SISTEM else "", round(boy * 16))
    if a not in _yazi:
        yol, ix = yazi_yolu(kod)
        _yazi[a] = ImageFont.truetype(yol, boy, index=ix, layout_engine=ImageFont.Layout.RAQM)
    return _yazi[a]


def yazi_secenek(kod):
    return dict(direction="rtl", language="ar") if kod == "ar" else dict(direction="ltr")


def satir_orani(kod):
    from fontTools.ttLib import TTFont
    yol, ix = yazi_yolu(kod)
    f = TTFont(yol, fontNumber=ix, lazy=True)
    h = f["hhea"]
    return min(SATIR_ORAN_EN_COK, (h.ascent - h.descent + h.lineGap) / f["head"].unitsPerEm)


def fnv(metin):
    """FNV-1a 32 bit, UTF-16 kod birimleri üstünde (C#: foreach (char c in s) { h ^= c; h *= 16777619; })."""
    h = 2166136261
    b = metin.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8)
        h = (h * 16777619) & 0xFFFFFFFF
    return "%08x" % h


def ceviri(kod):
    if kod == "tr":
        return METIN_TR
    with open(os.path.join(KOK, "Resources", "Dil", kod + ".txt"), encoding="utf-8") as f:
        for s in f:
            p = s.rstrip("\n").split("\t")
            if len(p) >= 2 and p[0] == METIN_TR:
                return p[1].replace("\\n", " ")
    return None


# ------------------------------------------------------------------ yerleşim (UiKayitlarBez.cs > KysBezYerHesapla, yapışık / arkadan bantlı hâl)

def yer_hesapla(stil, etiket_boy=KbzEtiketBoy):
    kl = "KayitlarToon" if stil == "toon" else "Kayitlar"
    with open(os.path.join(KOK, "Resources", "UI", kl, "yerlesim.json"), encoding="utf-8") as f:
        c = json.load(f)["canli"]
    a, ask = c["anahtarlar"], c["askilik"]
    ust = ask["y1"] * TY
    for k in a:
        ust = max(ust, (k["y0"] + (k["y1"] - k["y0"]) * KbzAnahtarGorunen) * TY)
    if stil == "toon":
        ust = max(ust, a[min(1, len(a) - 1)]["py"] * TY + (etiket_boy - KbzEtiketHalka))
    ust += KbzUstBoslukYapisik
    alt = ust + KbzEnCokBoy
    ia = c["isikAnahtari"]
    if ia["y0"] * TY > ust + KbzEnAzBoy:
        alt = min(alt, ia["y0"] * TY - KbzKenarPay)
    cx = (ask["x0"] + ask["x1"]) / 2 * TG
    sol, sag = KbzSolPayYapisik, TG * 0.5
    for p in c.get("panolar") or []:
        if p["x0"] * TG > cx:
            sag = min(sag, p["x0"] * TG - KbzKenarPay)
    for n in c.get("notlar") or []:
        nx0 = (n["x"] - n["g"] / 2) * TG
        ny0, ny1 = n["y"] * TY - n["b"] * TG / 2, n["y"] * TY + n["b"] * TG / 2
        if nx0 > cx and ny1 > ust - KbzKenarPay and ny0 < alt + KbzKenarPay:
            sag = min(sag, nx0 - KbzKenarPay)
    if (ia["x0"] + ia["x1"]) / 2 * TG > cx:
        sag = min(sag, ((ia["x0"] + ia["x1"]) / 2 - (ia["x1"] - ia["x0"]) * KbzBoruPay) * TG)
    x0 = max(sol, cx - KbzEnYapisik / 2)
    x1 = min(sag, x0 + KbzEnYapisik)
    if x1 - x0 < KbzEnYapisik:
        x0 = max(sol, x1 - KbzEnYapisik)
    encok = alt - ust
    th = min(KbzTercihBoy, encok)
    sg = c.get("sigorta")
    if sg and sg["x1"] * TG > x0 and sg["x0"] * TG < x1 and sg["y1"] * TY > ust:
        if sg["y0"] * TY - KbzSigortaPay - ust >= KbzEnAzBoy:
            th = min(encok, sg["y0"] * TY - KbzSigortaPay - ust)
        else:
            th = min(max((sg["y0"] + (sg["y1"] - sg["y0"]) * KbzSigortaBant) * TY - ust, KbzEnAzBoy), th)
    return dict(x=round(x0), y=round(ust), g=round(x1 - x0), encok=encok, tercih=th)


# ------------------------------------------------------------------ satırlara bölme (SigOlc / SigSatir + bezin sığdırması)

KAPANAN = set("。、，．！？）」』】》：；.,!?)؟،")


def belirtecler(metin, kod):
    """(parça, öncekiyle bitişik mi) listesi: sözcükler; Japonca / Çince'de tek tek karakter (kapanan noktalama öncekine yapışık)."""
    out = []
    for w in metin.replace("\n", " ").split(" "):
        if not w:
            continue
        if kod in ("ja", "zh") and any(cjk_mi(c) for c in w):
            for i, c in enumerate(w):
                if i > 0 and c in KAPANAN:
                    out[-1] = (out[-1][0] + c, out[-1][1])
                else:
                    out.append((c, i > 0))
        else:
            out.append((w, False))
    return out


def satirlara_bol(metin, kod, f, aw):
    """f boyunda aw enine sarar; bir parça tek başına sığmıyorsa None. Döner: satır metinleri."""
    ft = yazi(kod, 100.0)
    sc = yazi_secenek(kod)
    k = f / 100.0 * ayar(kod)["boy"]
    ek = ayar(kod)["aralik"] * f      # harf arası (dikişler birbirine girmesin)
    bosluk = (ft.getlength("a a") - ft.getlength("aa")) * k + ek
    satirlar, x = [[]], 0.0
    for parca, bitisik in belirtecler(metin, kod):
        w = ft.getlength(parca, **sc) * k + ek * len(parca)
        if w > aw:
            return None
        ara = 0.0 if x <= 0 or bitisik else bosluk
        if x > 0 and x + ara + w > aw:
            satirlar.append([(parca, False)])
            x = w
        else:
            satirlar[-1].append((parca, bitisik))
            x += ara + w
    return ["".join(("" if (b or i == 0) else " ") + p for i, (p, b) in enumerate(s)) for s in satirlar]


def sigdir(metin, kod, yer):
    """Bezin enine ve boy sınırlarına göre yazı boyu ve satırlar. Döner: (f, satırlar, satır oranı) ya da None."""
    g = yer["g"]
    icx = KbzIcXDar if g < KbzDarEn else KbzIcX
    en = (g - 2 * icx) * 0.97
    so = satir_orani(kod)
    # 1) rahat boyda, sigorta kutusunun üstünde; 2) en az boya kadar, yine kutunun üstünde; 3) bez uzayabildiği kadar
    for alt_boy, en_cok_h in ((NAKIS_YAZI_RAHAT, yer["tercih"]), (NAKIS_YAZI_EN_AZ, yer["tercih"]), (NAKIS_YAZI_EN_AZ, yer["encok"])):
        iyi = None
        f = NAKIS_YAZI_EN_COK
        while f >= alt_boy - 0.01:
            sat = satirlara_bol(metin, kod, f, en)
            if sat and len(sat) * so * f + 2 * KbzIcY <= en_cok_h:
                puan = f * KbzSatirCezasi ** (len(sat) - 1)
                if iyi is None or puan > iyi[0]:
                    iyi = (puan, f, sat)
            f -= 0.25
        if iyi:
            return iyi[1], iyi[2], so
    return None


# ------------------------------------------------------------------ harf kalıbı → iskelet yolları

def satir_maskesi(satir, kod, f):
    """Satırın maskesi (üretim pikselinde, uint8) ve taban çizgisine göre yeri: (maske, sol, üst, en (ilerleme))."""
    ft = yazi(kod, f * Q * ayar(kod)["boy"])
    sc = yazi_secenek(kod)
    ek = ayar(kod)["aralik"] * f * Q
    if ek > 0 and kod != "ar":
        # harf arası açılarak: her harf kendi yerinde (Pillow'da harf arası ayarı yok)
        xs, x = [], 0.0
        for i, c in enumerate(satir):
            xs.append(x)
            x += ft.getlength(c, **sc) + ek
            if i + 1 < len(satir):
                x += ft.getlength(satir[i:i + 2], **sc) - ft.getlength(c, **sc) - ft.getlength(satir[i + 1], **sc)   # çift ayarı (kerning)
        en = x - ek
    else:
        xs, en = None, ft.getlength(satir, **sc)
    asc, desc = ft.getmetrics()
    pay = int(f * Q * 0.6)
    W, H = int(en) + 2 * pay, asc + desc + 2 * pay
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    if xs is None:
        d.text((pay, pay + asc), satir, font=ft, fill=255, anchor="ls", **sc)
    else:
        for c, x in zip(satir, xs):
            if c != " ":
                d.text((pay + x, pay + asc), c, font=ft, fill=255, anchor="ls", **sc)
    return np.asarray(im), -pay, -(pay + asc), en


def iskelet_yollari(maske, f):
    """Maskeden (bool) orta çizgi yolları ve noktalar. Döner: (yollar: [(noktalar (n, 2) xy, kapalı mı)], düğümler: [(x, y, yarıçap)]).
    Küçük yuvarlak parçalar (i'nin noktası, nokta, iki nokta) iskelet yerine düğüm olur."""
    from skimage.morphology import skeletonize
    m = maske.copy()
    dugumler = []
    n, etiket, ist, merkez = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    nokta_boy = 0.21 * f * Q
    for i in range(1, n):
        w, h, alan = ist[i, cv2.CC_STAT_WIDTH], ist[i, cv2.CC_STAT_HEIGHT], ist[i, cv2.CC_STAT_AREA]
        if alan < 6:
            m[etiket == i] = False
        elif max(w, h) <= nokta_boy and min(w, h) >= 0.55 * max(w, h):
            dugumler.append((merkez[i][0], merkez[i][1], 0.5 * math.sqrt(w * h)))
            m[etiket == i] = False
    uzak = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    sk = skeletonize(m)
    H, W = sk.shape
    ys, xs = np.nonzero(sk)
    pts = set(zip(xs.tolist(), ys.tolist()))
    kom8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]

    def kom(p):
        return [(p[0] + dx, p[1] + dy) for dx, dy in kom8 if (p[0] + dx, p[1] + dy) in pts]

    der = {p: len(kom(p)) for p in pts}
    # kavşak pikselleri kümelenir (iskelet kavşakta birkaç piksellik düğüm bırakır): küme tek köşe sayılır
    kav = np.zeros((H, W), np.uint8)
    for p, d in der.items():
        if d >= 3:
            kav[p[1], p[0]] = 1
    nk, kav_et, _, kav_mer = cv2.connectedComponentsWithStats(kav, connectivity=8)

    def kose(p):
        e = kav_et[p[1], p[0]]
        if e > 0:
            return ("k", int(e))
        if der[p] == 1 or der[p] == 0:
            return ("u", p)
        return None

    gorulen = set()
    kenarlar = []   # (köşe a, köşe b, noktalar)
    for p in pts:
        ka = kose(p)
        if ka is None:
            continue
        for q in kom(p):
            if kose(q) is not None and kose(q)[0] == "k" and ka[0] == "k" and kose(q) == ka:
                continue   # aynı kümenin içi
            if (p, q) in gorulen:
                continue
            yol = [p, q]
            gorulen.add((p, q))
            while kose(yol[-1]) is None:
                ileri = [r for r in kom(yol[-1]) if r != yol[-2]]
                # düz komşu çaprazdan önce (iskelette köşe kısaltması olmasın)
                ileri.sort(key=lambda r: abs(r[0] - yol[-1][0]) + abs(r[1] - yol[-1][1]))
                if not ileri:
                    break
                yol.append(ileri[0])
            gorulen.add((yol[-1], yol[-2]))
            kb = kose(yol[-1])
            if kb is None:
                kb = ("u", yol[-1])
            kenarlar.append([ka, kb, yol])
    # halkalar (köşesi olmayan kapalı yollar: o, 0)
    kullanilan = set()
    for _, _, yol in kenarlar:
        kullanilan.update(yol)
    yollar = []
    for p in pts:
        if p in kullanilan or der[p] != 2:
            continue
        yol = [p]
        kullanilan.add(p)
        while True:
            ileri = [r for r in kom(yol[-1]) if r not in kullanilan]
            ileri.sort(key=lambda r: abs(r[0] - yol[-1][0]) + abs(r[1] - yol[-1][1]))
            if not ileri:
                break
            yol.append(ileri[0])
            kullanilan.add(ileri[0])
        if len(yol) > 6:
            yollar.append((np.array(yol, np.float32), True))

    def kose_yeri(k):
        return (float(kav_mer[k[1]][0]), float(kav_mer[k[1]][1])) if k[0] == "k" else (float(k[1][0]), float(k[1][1]))

    def boy(yol):
        a = np.array(yol, np.float32)
        return float(np.hypot(*(a[1:] - a[:-1]).T).sum()) if len(a) > 1 else 0.0

    # kısa çıkıntılar (iskeletin köşelerde bıraktığı kıllar) atılır: ucu açık, öbür ucu kavşak, boyu oradaki çizgi kalınlığı kadar
    temiz = []
    for ka, kb, yol in kenarlar:
        acik = (ka[0] == "u") + (kb[0] == "u")
        if ka[0] == "k" and kb[0] == "k" and ka == kb and boy(yol) < 4:
            continue
        if acik == 1:
            kk = ka if ka[0] == "k" else kb
            kx, ky = kose_yeri(kk)
            r = float(uzak[int(round(ky)), int(round(kx))])
            if boy(yol) < 0.85 * r + 1.0:
                continue
        temiz.append([ka, kb, yol])
    # aynı yol iki yönden de bulunmuş olabilir: yinelenenleri at
    tek, gor = [], set()
    for ka, kb, yol in temiz:
        a = (yol[0], yol[1], yol[-1], len(yol))
        b = (yol[-1], yol[-2], yol[0], len(yol))
        if a in gor or b in gor:
            continue
        gor.add(a)
        tek.append([ka, kb, yol])
    # kavşakta uçlar kümenin ortasına bağlanır; açık uçlar çizginin yuvarlak ucuna doğru biraz uzatılır
    hazir = []
    for ka, kb, yol in tek:
        a = np.array(yol, np.float32)
        if ka[0] == "k":
            a = np.vstack([np.array([kose_yeri(ka)], np.float32), a[1:]]) if len(a) > 1 else a
        if kb[0] == "k":
            a = np.vstack([a[:-1], np.array([kose_yeri(kb)], np.float32)]) if len(a) > 1 else a
        hazir.append([ka, kb, a])
    # kavşakta en düz devam eden iki kol tek yol olur (dikiş kavşakta kesilmez: t'nin gövdesi, a'nın karnı)
    degisti = True
    while degisti:
        degisti = False
        kol = {}
        for i, (ka, kb, a) in enumerate(hazir):
            if ka[0] == "k":
                kol.setdefault(ka, []).append((i, 0))
            if kb[0] == "k":
                kol.setdefault(kb, []).append((i, 1))
        for k, liste in kol.items():
            if len(liste) < 2:
                continue
            en_iyi = None
            for x in range(len(liste)):
                for y in range(x + 1, len(liste)):
                    (i, ui), (j, uj) = liste[x], liste[y]
                    if i == j:
                        continue
                    yon = []
                    for (e, u) in ((i, ui), (j, uj)):
                        a = hazir[e][2]
                        adim = min(len(a) - 1, max(2, int(0.25 * f * Q)))
                        v = (a[adim] - a[0]) if u == 0 else (a[-1 - adim] - a[-1])
                        yon.append(v / (np.linalg.norm(v) + 1e-6))
                    c = float(np.dot(yon[0], yon[1]))   # -1: tam karşılıklı
                    if c < -0.80 and (en_iyi is None or c < en_iyi[0]):
                        en_iyi = (c, (i, ui), (j, uj))
            if en_iyi:
                _, (i, ui), (j, uj) = en_iyi
                ai = hazir[i][2] if ui == 1 else hazir[i][2][::-1]     # i: kavşakta biter
                aj = hazir[j][2] if uj == 0 else hazir[j][2][::-1]     # j: kavşakta başlar
                bas = hazir[i][0] if ui == 1 else hazir[i][1]
                son = hazir[j][1] if uj == 0 else hazir[j][0]
                yeni = [bas, son, np.vstack([ai, aj[1:]])]
                hazir = [h for n_, h in enumerate(hazir) if n_ not in (i, j)] + [yeni]
                degisti = True
                break
    for ka, kb, a in hazir:
        if len(a) < 2:
            continue
        for uc, kk in ((0, ka), (1, kb)):
            if kk[0] != "u":
                continue
            adim = min(len(a) - 1, max(2, int(0.12 * f * Q)))
            p = a[0] if uc == 0 else a[-1]
            v = (a[0] - a[adim]) if uc == 0 else (a[-1] - a[-1 - adim])
            v = v / (np.linalg.norm(v) + 1e-6)
            r = float(uzak[int(np.clip(round(p[1]), 0, H - 1)), int(np.clip(round(p[0]), 0, W - 1))])
            ek = (p + v * 0.80 * r)[None, :]
            a = np.vstack([ek, a]) if uc == 0 else np.vstack([a, ek])
        kapali = ka[0] == "k" and ka == kb and False
        yollar.append((a.astype(np.float32), kapali))
    return yollar, dugumler, uzak


def yumusat(a, kapali, s):
    """Yolu yumuşatır (iskeletin piksel basamakları gitsin); açık yolda uçlar yerinde kalır."""
    if len(a) < 5 or s <= 0:
        return a
    n = int(max(1, round(s * 2.5)))
    cek = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    cek /= cek.sum()
    if kapali:
        b = np.vstack([a[-n:], a, a[:n]])
    else:
        b = np.vstack([np.repeat(a[:1], n, 0) * 2 - a[n:0:-1] if len(a) > n else np.repeat(a[:1], n, 0),
                       a,
                       np.repeat(a[-1:], n, 0) * 2 - a[-2:-n - 2:-1] if len(a) > n else np.repeat(a[-1:], n, 0)])
    out = np.stack([np.convolve(b[:, 0], cek, "valid"), np.convolve(b[:, 1], cek, "valid")], 1)
    if not kapali:
        out[0], out[-1] = a[0], a[-1]
    return out.astype(np.float32)


def yay_boyu(a):
    d = np.hypot(*(a[1:] - a[:-1]).T)
    return np.concatenate([[0.0], np.cumsum(d)])


def yol_noktasi(a, s, t):
    i = int(np.clip(np.searchsorted(s, t) - 1, 0, len(a) - 2))
    u = (t - s[i]) / max(1e-6, s[i + 1] - s[i])
    return a[i] * (1 - u) + a[i + 1] * u


def dikislere_bol(a, kapali, boy, en_az, tolerans):
    """Yolu düz dikişlere böler: hedef boy; eğride (dikiş yoldan toleranstan çok ayrılıyorsa) ikiye bölünür. Döner: yay
    konumları listesi (dikiş uçları)."""
    if kapali:
        a = np.vstack([a, a[:1]])
    s = yay_boyu(a)
    L = float(s[-1])
    if L < 1e-3:
        return a, s, []
    n = max(1, int(round(L / boy)))
    uclar = [L * i / n for i in range(n + 1)]

    def sapma(t0, t1):
        p0, p1 = yol_noktasi(a, s, t0), yol_noktasi(a, s, t1)
        d = p1 - p0
        dl = float(np.linalg.norm(d)) + 1e-6
        en = 0.0
        for k in (0.25, 0.5, 0.75):
            p = yol_noktasi(a, s, t0 + (t1 - t0) * k)
            en = max(en, abs(float((p[0] - p0[0]) * d[1] - (p[1] - p0[1]) * d[0])) / dl)
        return en

    out = [uclar[0]]
    for i in range(n):
        yigin = [(uclar[i], uclar[i + 1])]
        while yigin:
            t0, t1 = yigin.pop()
            if t1 - t0 > 2 * en_az and sapma(t0, t1) > tolerans:
                tm = 0.5 * (t0 + t1)
                yigin.append((tm, t1))
                yigin.append((t0, tm))
            else:
                out.append(t1)
    return a, s, out


# ------------------------------------------------------------------ iplik çizimi

class Tuval:
    """Üretim pikselinde katmanlar: iplik (renk + alfa) ve kumaşa düşen gölge (alfa)."""

    def __init__(self, w, h, stil, tohum):
        self.w, self.h, self.st = w, h, STIL[stil]
        self.renk = np.zeros((h, w, 3), np.float32)
        self.alfa = np.zeros((h, w), np.float32)
        self.golge = np.zeros((h, w), np.float32)
        self.rs = np.random.RandomState(tohum)

    def _kutu(self, x0, y0, x1, y1, pay):
        ax0, ay0 = max(0, int(math.floor(min(x0, x1) - pay))), max(0, int(math.floor(min(y0, y1) - pay)))
        ax1, ay1 = min(self.w, int(math.ceil(max(x0, x1) + pay)) + 1), min(self.h, int(math.ceil(max(y0, y1) + pay)) + 1)
        if ax1 <= ax0 or ay1 <= ay0:
            return None
        X, Y = np.meshgrid(np.arange(ax0, ax1, dtype=np.float32) + 0.5, np.arange(ay0, ay1, dtype=np.float32) + 0.5)
        return (slice(ay0, ay1), slice(ax0, ax1)), X, Y

    def _isik(self, nx, ny, nz, ton, doku):
        st = self.st
        yayik = np.maximum(0.0, nx * ISIK_YON[0] + ny * ISIK_YON[1] + nz * ISIK_YON[2])
        if st["kademe"]:
            # toon: ışık iki kademeye yaklaşır (yumuşak basamak), parlama küçük ve net
            yayik = 0.55 * yayik + 0.45 * (0.25 + 0.75 * (1 / (1 + np.exp(-(yayik - 0.52) * 9.0))))
        isik = (st["ortam"] + st["yayik"] * yayik) * doku
        par = st["parlama"] * np.clip((yayik - 0.72) / 0.28, 0, 1) ** 2
        taban = np.array(st["iplik"], np.float32) / 255.0 * ton
        parlak = np.array(st["parlak"], np.float32) / 255.0
        return np.clip(taban[None, None, :] * isik[..., None] + parlak[None, None, :] * par[..., None], 0, 1)

    def dikis(self, p0, p1, yari, ton=1.0, bukum_faz=0.0, dalis=1.0, delik=True):
        """p0 → p1 arası tek dikiş (üretim px). yari: iplik yarıçapı; dalis: uçların kumaşa girişi (0: girmez)."""
        d = np.array(p1, np.float32) - np.array(p0, np.float32)
        L = float(np.linalg.norm(d))
        if L < 0.5:
            return
        ax, ay = d / L
        gx, gy = GOLGE_KAY[0] * Q, GOLGE_KAY[1] * Q
        k = self._kutu(p0[0], p0[1], p1[0], p1[1], yari * 2.4 + abs(gx) + abs(gy) + 2)
        if k is None:
            return
        sl, X, Y = k

        def yerel(X, Y):
            rx, ry = X - p0[0], Y - p0[1]
            return rx * ax + ry * ay, -rx * ay + ry * ax

        u, v = yerel(X, Y)
        uc = np.clip(u, 0, L)
        # iplik ortada dolgun, uçlara doğru incelir (kumaşa çekilir)
        orta = np.clip(np.sin(np.pi * np.clip(uc / L, 0, 1)), 0, 1)
        r = yari * (1.0 - 0.32 * dalis * (1 - orta ** 0.6))
        uz = np.hypot(u - uc, v)
        a = np.clip(r - uz + 0.5, 0, 1)
        # yüzey yönü: kesit yuvarlak; uçlarda kumaşa doğru eğilir
        nv = np.clip(v / np.maximum(r, 1e-3), -1, 1)
        na = np.clip((u - uc) / np.maximum(r, 1e-3), -1, 1)
        egim = dalis * 0.55 * np.cos(np.pi * np.clip(uc / L, 0, 1)) * (1 - orta) ** 1.5   # uçlarda ipliğin yüzeyi aşağı bakar
        na = np.clip(na - egim, -1, 1)
        # büküm: iki katlı ipliğin sarmal olukları (eksene ~35° çapraz çizgiler)
        adim = yari * 2.3
        faz = 2 * np.pi * (u / adim + 0.42 * nv) + bukum_faz
        oluk = np.sin(faz)
        nx3 = ax * (na + 0.20 * np.cos(faz)) + (-ay) * nv
        ny3 = ay * (na + 0.20 * np.cos(faz)) + ax * nv
        nz3 = np.sqrt(np.clip(1 - np.clip(na, -1, 1) ** 2 * 0.8 - nv ** 2, 0.02, 1))
        nn = np.sqrt(nx3 ** 2 + ny3 ** 2 + nz3 ** 2)
        lif = 1.0 + 0.05 * self.rs.standard_normal(u.shape).astype(np.float32)
        doku = (1.0 + 0.20 * oluk) * lif * (1.0 - 0.34 * dalis * (1 - orta) ** 2)
        renk = self._isik(nx3 / nn, ny3 / nn, nz3 / nn, ton, doku)
        # gölge: kumaşa (sola aşağı) ve alttaki dikişlere
        ug, vg = yerel(X - gx, Y - gy)
        ugc = np.clip(ug, 0, L)
        uzg = np.hypot(ug - ugc, vg)
        g = np.clip(1 - (uzg - yari * 0.55) / (yari * 1.25), 0, 1) ** 1.5
        self.golge[sl] = np.maximum(self.golge[sl], g * 0.80)
        # temas gölgesi: ipliğin hemen dibinde ince koyuluk (kumaşa gömülü)
        t = np.clip(1 - (uz - yari * 0.8) / (yari * 0.9), 0, 1) ** 2
        self.golge[sl] = np.maximum(self.golge[sl], t * 0.45)
        if delik and dalis > 0:
            for (hx, hy) in (p0, p1):
                hd = np.hypot(X - hx, Y - hy)
                self.golge[sl] = np.maximum(self.golge[sl], np.exp(-0.5 * (hd / (yari * 0.95)) ** 2) * 0.95 * dalis)
        alt = self.renk[sl]
        alt *= (1 - 0.42 * g * (1 - a))[..., None]   # alttaki dikişe düşen gölge
        alt[:] = alt * (1 - a[..., None]) + renk * a[..., None]
        self.alfa[sl] = self.alfa[sl] + a * (1 - self.alfa[sl])

    def dugum(self, x, y, yari, ton=1.0):
        """Fransız düğümü: küçük yuvarlak, sarmal oluklu tümsek."""
        gx, gy = GOLGE_KAY[0] * Q, GOLGE_KAY[1] * Q
        k = self._kutu(x, y, x, y, yari * 2.6 + abs(gx) + abs(gy) + 2)
        if k is None:
            return
        sl, X, Y = k
        rx, ry = X - x, Y - y
        uz = np.hypot(rx, ry)
        a = np.clip(yari - uz + 0.5, 0, 1)
        q = np.clip(uz / yari, 0, 1)
        aci = np.arctan2(ry, rx)
        oluk = np.sin(aci * 2 + q * 7.0 + self.rs.uniform(0, 6.28))
        nx3 = rx / yari * 0.9 + 0.18 * oluk * (-ry / np.maximum(uz, 1e-3))
        ny3 = ry / yari * 0.9 + 0.18 * oluk * (rx / np.maximum(uz, 1e-3))
        nz3 = np.sqrt(np.clip(1 - q * q * 0.85, 0.05, 1))
        nn = np.sqrt(nx3 ** 2 + ny3 ** 2 + nz3 ** 2)
        lif = 1.0 + 0.05 * self.rs.standard_normal(uz.shape).astype(np.float32)
        renk = self._isik(nx3 / nn, ny3 / nn, nz3 / nn, ton, (1.0 + 0.12 * oluk) * lif)
        uzg = np.hypot(rx - gx, ry - gy)
        g = np.clip(1 - (uzg - yari * 0.6) / (yari * 1.1), 0, 1) ** 1.5
        self.golge[sl] = np.maximum(self.golge[sl], g * 0.85)
        self.golge[sl] = np.maximum(self.golge[sl], np.clip(1 - (uz - yari * 0.85) / (yari * 0.7), 0, 1) ** 2 * 0.5)
        alt = self.renk[sl]
        alt *= (1 - 0.42 * g * (1 - a))[..., None]
        alt[:] = alt * (1 - a[..., None]) + renk * a[..., None]
        self.alfa[sl] = self.alfa[sl] + a * (1 - self.alfa[sl])

    def bitir(self):
        """Doku çözünürlüğünde RGBA (uint8, düz alfa; saydam yerlerin rengi iplik rengi: kenarda koyu hale olmasın)."""
        st = self.st
        ga = np.clip(self.golge, 0, 1) * st["golge_alfa"]
        gr = np.array(st["golge"], np.float32) / 255.0
        a = self.alfa + ga * (1 - self.alfa)
        on = self.renk * self.alfa[..., None] + gr[None, None, :] * (ga * (1 - self.alfa))[..., None]   # önceden çarpılmış
        h, w = self.h // SS, self.w // SS
        on = cv2.resize(on, (w, h), interpolation=cv2.INTER_AREA)
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        renk = np.where(a[..., None] > 1e-4, on / np.maximum(a, 1e-4)[..., None], gr[None, None, :])
        out = np.dstack([np.clip(renk, 0, 1), np.clip(a, 0, 1)])
        return (out * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ teknikler

def sap_isi(tv, yollar, dugumler, kod, f, rs):
    """İğne ardı / sap işi: yol boyunca uç uca düz dikişler."""
    ay = ayar(kod)
    yari = ay["yari"] * Q
    sirali = sorted(yollar, key=lambda y: (float(y[0][:, 0].min()) // (f * Q * 0.5), float(y[0][:, 1].min())))
    for a, kapali in sirali:
        a = yumusat(a, kapali, 0.20 * Q)
        boy = ay["dikis"] * Q * rs.uniform(0.92, 1.08)
        a2, s, uclar = dikislere_bol(a, kapali, boy, 0.55 * ay["dikis"] * Q, 0.20 * Q)
        if len(uclar) < 2:
            continue
        pts = [yol_noktasi(a2, s, t) for t in uclar]
        # el işi: delikler çizgiden azıcık sapar
        pts = [p + rs.normal(0, 0.055 * Q, 2).astype(np.float32) for p in pts]
        if kapali:
            pts[-1] = pts[0]
        ton0 = rs.uniform(0.95, 1.05)
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            # iğne ardı: dikiş bir önceki deliğe geri döner; uçlar delikte azıcık üst üste gelir
            d = p1 - p0
            dl = float(np.linalg.norm(d)) + 1e-6
            bind = -min(0.10 * yari, 0.1 * dl)   # delikte dikişler arasında iğne deliği kadar boşluk kalır
            tv.dikis(p0 - d / dl * bind, p1 + d / dl * bind, yari * rs.uniform(0.93, 1.07), ton0 * rs.uniform(0.94, 1.06), rs.uniform(0, 6.28))
    for (x, y, r) in dugumler:
        tv.dugum(x + rs.normal(0, 0.04 * Q), y + rs.normal(0, 0.04 * Q), max(yari * 1.25, min(r * 1.05, yari * 1.7)), rs.uniform(0.95, 1.05))


def saten(tv, yollar, dugumler, uzak, kod, f, rs):
    """Saten dikiş: çizginin gövdesi, yola çapraz sık paralel dikişlerle kaplanır (karşılaştırma için)."""
    yari = 0.26 * Q
    adim = 0.50 * Q
    H, W = uzak.shape
    for a, kapali in yollar:
        a = yumusat(a, kapali, 0.25 * Q)
        if kapali:
            a = np.vstack([a, a[:1]])
        s = yay_boyu(a)
        L = float(s[-1])
        n = max(1, int(L / adim))
        ton0 = rs.uniform(0.95, 1.05)
        for i in range(n + 1):
            t = L * i / n
            p = yol_noktasi(a, s, t)
            q = yol_noktasi(a, s, min(L, t + 2.0)) - yol_noktasi(a, s, max(0, t - 2.0))
            q = q / (np.linalg.norm(q) + 1e-6)
            aci = math.radians(62 + rs.uniform(-5, 5))   # yola göre çapraz
            yx = q[0] * math.cos(aci) - q[1] * math.sin(aci)
            yy = q[0] * math.sin(aci) + q[1] * math.cos(aci)
            r = float(uzak[int(np.clip(round(p[1]), 0, H - 1)), int(np.clip(round(p[0]), 0, W - 1))])
            yb = max(0.5 * Q, r * 1.25) * rs.uniform(0.92, 1.08)
            tv.dikis((p[0] - yx * yb, p[1] - yy * yb), (p[0] + yx * yb, p[1] + yy * yb), yari, ton0 * rs.uniform(0.93, 1.07), rs.uniform(0, 6.28),
                     dalis=0.8, delik=False)
    for (x, y, r) in dugumler:
        tv.dugum(x, y, max(0.7 * Q, r * 1.1), rs.uniform(0.95, 1.05))


def kanavice(tv, maske, x0, y0, hucre, rs):
    """Kanaviçe: maskenin kapladığı her hücreye bir X dikişi (önce \\, üstüne /). hucre: üretim px."""
    H, W = maske.shape
    ny, nx = int(H // hucre), int(W // hucre)
    yari = 0.21 * hucre
    for j in range(ny):
        for i in range(nx):
            b = maske[int(j * hucre):int((j + 1) * hucre), int(i * hucre):int((i + 1) * hucre)]
            if b.size == 0 or b.mean() < 0.24:
                continue
            cx0, cy0 = x0 + i * hucre, y0 + j * hucre
            k = 0.10 * hucre
            sap = lambda: rs.normal(0, 0.03 * hucre)
            ton = rs.uniform(0.93, 1.07)
            tv.dikis((cx0 + k + sap(), cy0 + k + sap()), (cx0 + hucre - k + sap(), cy0 + hucre - k + sap()), yari, ton, rs.uniform(0, 6.28))
            tv.dikis((cx0 + k + sap(), cy0 + hucre - k + sap()), (cx0 + hucre - k + sap(), cy0 + k + sap()), yari, ton * 1.03, rs.uniform(0, 6.28))


# ------------------------------------------------------------------ üretim

def uret(metin, kod, stil, teknik="sap", yer=None, sig=None):
    """Nakış yazısı. Döner: (RGBA uint8 (doku px), bilgi: tasarım pikselinde en / boy (payla), yazı bloğu en / boy, yazı boyu, satırlar)."""
    yer = yer or yer_hesapla(stil)
    sig = sig or sigdir(metin, kod, yer)
    if sig is None:
        return None, None
    f, satirlar, so = sig
    ft = yazi(kod, f * Q * ayar(kod)["boy"])
    asc, desc = ft.getmetrics()
    adim = so * f * Q
    maskeler = [satir_maskesi(s, kod, f) for s in satirlar]
    blok_en = max(m[3] for m in maskeler)
    blok_boy = adim * len(satirlar)
    W = int(math.ceil(blok_en / Q)) * Q + 2 * PAY * Q
    Hh = int(math.ceil(blok_boy / Q)) * Q + 2 * PAY * Q
    W += (-W) % (Q * 2)
    Hh += (-Hh) % (Q * 2)
    tohum = zlib.crc32((kod + "|" + stil + "|" + teknik + "|" + metin).encode("utf-8")) & 0x7FFFFFFF
    rs = np.random.RandomState(tohum)
    tv = Tuval(W, Hh, stil, tohum ^ 0x5A5A)
    ust0 = (Hh - blok_boy) / 2.0
    for i, (mk, mx, my, en) in enumerate(maskeler):
        # satır ortalı; taban çizgisi satır kutusunun içinde ortalanmış yükseklikte; el işi: satır azıcık kayık
        bx = (W - en) / 2.0 + rs.normal(0, 0.10 * Q)
        by = ust0 + i * adim + (adim - (asc + desc)) / 2.0 + asc + rs.normal(0, 0.08 * Q)
        ox, oy = bx + mx, by + my
        if teknik == "kanavice":
            hucre = f * Q / 8.0     # x yüksekliği ~4 hücre: bu boyda sığan en iri ızgara
            gx0 = math.floor(ox / hucre) * hucre
            gy0 = math.floor(oy / hucre) * hucre
            tam = np.zeros((int(mk.shape[0] + hucre * 2), int(mk.shape[1] + hucre * 2)), np.float32)
            dx, dy = int(round(ox - gx0)), int(round(oy - gy0))
            tam[dy:dy + mk.shape[0], dx:dx + mk.shape[1]] = mk / 255.0
            kanavice(tv, tam, gx0, gy0, hucre, rs)
            continue
        yollar, dugumler, uzak = iskelet_yollari(mk > 110, f)
        yollar = [(a + np.array([ox, oy], np.float32), k) for a, k in yollar]
        dugumler = [(x + ox, y + oy, r) for x, y, r in dugumler]
        if teknik == "saten":
            uz = np.zeros((Hh, W), np.float32)
            y0, x0 = int(round(oy)), int(round(ox))
            ya, xa = max(0, y0), max(0, x0)
            yb, xb = min(Hh, y0 + uzak.shape[0]), min(W, x0 + uzak.shape[1])
            uz[ya:yb, xa:xb] = uzak[ya - y0:yb - y0, xa - x0:xb - x0]
            saten(tv, yollar, dugumler, uz, kod, f, rs)
        else:
            sap_isi(tv, yollar, dugumler, kod, f, rs)
    rgba = tv.bitir()
    bilgi = dict(en=W // Q, boy=Hh // Q, blok_en=blok_en / Q, blok_boy=blok_boy / Q, f=f, satirlar=satirlar, g=yer["g"])
    return rgba, bilgi


PNG_META = """fileFormatVersion: 2
guid: %s
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {}
  serializedVersion: 13
  mipmaps:
    mipMapMode: 0
    enableMipMap: 1
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
    flipGreenChannel: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMipmapLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: 2
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 0
  lightmap: 0
  compressionQuality: 50
  spriteMode: 0
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {x: 0.5, y: 0.5}
  spritePixelsToUnits: 100
  spriteBorder: {x: 0, y: 0, z: 0, w: 0}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 1
  spriteTessellationMethod: 0
  spriteTessellationDetail: -1
  spriteGeometrySubdivision: -1
  textureType: 0
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 0
  swizzle: 50462976
  cookieLightType: 0
  platformSettings:
  - serializedVersion: 4
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 0
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  - serializedVersion: 4
    buildTarget: Standalone
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 0
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    customData:
    physicsShape: []
    bones: []
    spriteID:
    internalID: 0
    vertices: []
    indices:
    edges: []
    weights: []
    secondaryTextures: []
    spriteCustomMetadata:
      entries: []
    nameFileIdTable: {}
  mipmapLimitGroupName:
  pSDRemoveMatte: 0
  userData:
  assetBundleName:
  assetBundleVariant:
"""
DUZ_META = """fileFormatVersion: 2
guid: %s
%s:
  externalObjects: {}
  userData:
  assetBundleName:
  assetBundleVariant:
"""
KLASOR_META = """fileFormatVersion: 2
guid: %s
folderAsset: yes
DefaultImporter:
  externalObjects: {}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def meta_yaz(yol, sablon, *ek):
    """.meta yoksa yeni GUID ile yazar; varsa dokunmaz (GUID değişmez)."""
    if os.path.exists(yol + ".meta"):
        return
    with open(yol + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write(sablon % ((uuid.uuid4().hex,) + ek))


DIZIN_BASLIK = ("# Açıklama bezinin nakış yazıları (Tools/kayitlar_bez_nakis.py üretir; elle düzenleme). Sütunlar (sekmeyle):\n"
                "# stil\tdil\tmetnin özeti (FNV-1a 32, UTF-16)\tresmin eni\tboyu (tasarım px, payla)\tyazı bloğunun eni\tboyu\tyazı boyu\tbezin eni\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dil", default=",".join(DILLER))
    ap.add_argument("--stil", default=",".join(STILLER))
    ap.add_argument("--cikti", default=CIKTI)
    ap.add_argument("--teknik", default="kanavice", choices=["sap", "saten", "kanavice"])
    a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)
    repo_ici = os.path.abspath(a.cikti).startswith(KOK + os.sep)
    if repo_ici:
        meta_yaz(a.cikti, KLASOR_META)
    dizin_yolu = os.path.join(a.cikti, "nakis.txt")
    satir = {}
    if os.path.exists(dizin_yolu):
        with open(dizin_yolu, encoding="utf-8") as f:
            for s in f:
                p = s.rstrip("\n").split("\t")
                if len(p) >= 9 and not s.startswith("#"):
                    satir[(p[0], p[1])] = s.rstrip("\n")
    for stil in a.stil.split(","):
        yer = yer_hesapla(stil)
        for kod in a.dil.split(","):
            metin = ceviri(kod)
            if not metin:
                print("! %s: çeviri yok, atlandı" % kod)
                continue
            rgba, b = uret(metin, kod, stil, a.teknik, yer)
            if rgba is None:
                print("! %s %s: yazı beze sığmadı, atlandı (arayüz eski yazıyı gösterir)" % (stil, kod))
                satir.pop((stil, kod), None)
                continue
            yol = os.path.join(a.cikti, "nakis_%s_%s.png" % (stil, kod))
            Image.fromarray(rgba, "RGBA").save(yol, optimize=True)
            if repo_ici:
                meta_yaz(yol, PNG_META)
            satir[(stil, kod)] = "\t".join([stil, kod, fnv(metin), str(b["en"]), str(b["boy"]), "%.1f" % b["blok_en"], "%.1f" % b["blok_boy"],
                                            "%.2f" % b["f"], str(b["g"])])
            print("%-6s %s  yazı %.2f px, %d satır, resim %d × %d (tasarım %d × %d), bez eni %d, %d KB" % (
                stil, kod, b["f"], len(b["satirlar"]), rgba.shape[1], rgba.shape[0], b["en"], b["boy"], b["g"], os.path.getsize(yol) // 1024))
    with open(dizin_yolu, "w", encoding="utf-8", newline="\n") as f:
        f.write(DIZIN_BASLIK)
        for stil in STILLER:
            for kod in DILLER:
                if (stil, kod) in satir:
                    f.write(satir[(stil, kod)] + "\n")
    if repo_ici:
        meta_yaz(dizin_yolu, DUZ_META, "TextScriptImporter")


if __name__ == "__main__":
    main()
