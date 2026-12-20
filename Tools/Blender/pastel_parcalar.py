# -*- coding: utf-8 -*-
"""
KURYE TYCOON · BİNA ATÖLYESİ: PASTEL MODÜLER PARÇALAR VE BİRLEŞTİRİCİ

"Birkaç blok koy, kasabaya dönüşsün" (Little City / Townscaper tarzı) bina kurma sisteminin parça kütüphanesi ve
birleştirme kurallarının Python hâli. Geometri çekirdeği bolge_modelleri.py'den gelir (saf Python).

  • Parçalar: hücreye göre normalize (hücre 2,8 × 2,8 m taban, 3 m kat; kök hücrenin alt ortası, parçanın "önü" −Y).
    Duvar panelleri hücrenin ön yüzüne göre çizilir; birleştirici 90°'lik dönüşlerle diğer yüzlere koyar.
  • Renkler rol olarak yazılır: malzeme adı "Pastel_<etiket>_@D" (duvar), "@d" (duvarın koyusu), "@C" (çatı),
    "@c" (çatının koyusu), "@K" (kapı / panjur vurgusu). Birleştirici bunları bloğun seçili rengiyle değiştirir:
    "Pastel_Duvar_bcd9ea" gibi. Sabit renkler doğrudan "Pastel_<etiket>_<rrggbb>".
  • Unity tarafı parçaları FBX'ten değil, bu betiğin yazdığı JSON'dan okur (Resources/Atolye/pastel_parcalar.json):
    Blender gerekmez, araç parçaları anında kurar. Köşeler yüz başına ayrıdır (düz gölgeleme); normalleri Unity hesaplar. Parça değişince:  python3 Tools/Blender/pastel_parcalar.py --json
  • Birleştirme kuralları (bina()) Scripts/World/Atolye/AtolyeKurucu.cs'teki C# birleştiricisiyle AYNI olmalı: birini değiştirince öbürünü de.
  • v6 (Londra mimarisi): sanat stili aynı, mimari Londra. Eski parçalar aynı adla Londra hâlini aldı (giyotin pencere,
    Victoria tarzı dükkân cephesi, sade arduvaz çatı); bloğun tarz alanı 5 ve üstü Londra üsluplarıdır (USLUPLAR tablosu:
    Georgian, Victorian, beyaz sıva, mews, Portland taşı, gotik, tuğla depo); çatı tarzı 7 parapet arkasında mansart.
    Kalem çizgisi inceldi; "Pastel_Iz_*" malzemeli yüzeyler (tuğla / arduvaz sırası izi, cam kayıtları) kontur almaz.
    Ayrıntı: dosyada "LONDRA MİMARİSİ (v6)" bölümü.
  • v7 (gerçekçi ağaçlar): gövde + dal iskeleti + yaprak kümeleri, dört yaprak tonu (roller Y, y, a, m), kaynaklı köşeler
    (g.vn: yumuşak gölgeleme), üç ayrıntı düzeyi (JSON: parcalar / hafifler / uzaklar), kışın çıplak dal (oyunda
    gölgelendirici kırpar; önizlemede yaprak rengi KIS_RENGI). Ayrıntı: "GERÇEKÇİ AĞAÇLAR (v7)" bölümü.

  • v9 (çevre): ağaç taçları dolu iç kütle + yaprak sürgünleri (her türden daha çok varyant, yaşa göre biçim; yeni türler:
    akçaağaç, süs kirazı, sarıçam, porsuk), kat kat dallı ladin, sürgünlü çalılar; sokak donatıları, park ve nehir öğeleri
    gerçek ölçüde yeniden çizildi (torna gövdeli Victoria lambası, çıtalı bank, K6 kulübe, pillar box, fıskiye, atlıkarınca,
    müzik köşkü, tekneler, kuğu ...). Malzeme adındaki işaretler (_Salin_, _Hisir_, _Titrek_, _Saz_, _Dalga_, _Akis_,
    _Doner_, _Sark_) köşe animasyonunu seçer (rüzgâr, bayrak, su, dönme; Resources/Gorsel/CevreAnimasyon.hlsl).
    Kütüphane üç dosyaya yazılır (10 MB sınırı): pastel_parcalar.json (bina parçaları + tablolar), pastel_agac.json,
    pastel_cevre.json. Ayrıntı: "AĞAÇLAR v9" ve "ÇEVRE v9" bölümleri.
  • u100 (bölge mantığı): merkez sık ve yüksek, dışa doğru müstakil evler, en dışta ücra kır evleri, kuzeybatıda villa muhiti.
    Yeni parçalar ("u100: BÖLGE MANTIĞI PARÇALARI" bölümü): yüzme havuzu, şezlong, tuğla bahçe duvarı ve kapısı, çakıl yol, odunluk,
    çiftlik kapısı, taş baca (süs); portiko (kapi_portiko), Edwardian (ed_), modern villa (mv_), garaj (gj_), kır evi (kr_), ahır (ah_),
    mansion block (mb_), cam giydirme kule (ck_, kule_tepe), AVM (avm_: kanopili giriş, atriyum, çatı feneri), açık otopark (op_).
    Yeni üsluplar USLUPLAR'ın SONUNDA (kosk_georgian, kosk_victorian, kosk_edwardian, modern_villa, garaj, kir, ahir, mansion,
    modern_cam, modern_avm, modern_otopark); yeni türler (öneki "Bolge"): kosk, villa_modern (bölge villa), kir_evi (ucra),
    apartman (karma), galeri (avm), ofis (kule). 19 örnek tasarım: _ornekler_u100(). Kural farkı tek satır (C# ile aynı): adı
    "modern" ile başlayan her üslup düz çatıda baca yerine klima alır. AtolyeKurucu.Bolgeler'e "villa" ve "ucra" eklendi.

  • u101 (yaşayan şehir): kapı kanatları, giyotin pencerelerin alt kanadı ve kır evinin iki kanatlı pencereleri oyunda açılır.
    Kanat yüzleri malzeme adındaki "_Kanat_" işaretiyle ve parçanın "kanat" alanıyla (JSON) ayrılır; hareketi köşe
    gölgelendiricisi yapar. Kapalı hâl ve uzak görünüm (hafif) eskisiyle aynı. Ayrıntı: "YAŞAYAN ŞEHİR (u101)" bölümü.
    Önizleme: --onizleme klasor acik (parçalar kapalı / açık yan yana + örnek binalar).

Çalıştırma (Blender gerekmez):
  python3 Tools/Blender/pastel_parcalar.py --json                 parça kütüphanesini Unity için yazar (üç dosya)
  python3 Tools/Blender/pastel_parcalar.py --onizleme klasor      parça kataloğu + örnek binalar (PNG, kolaj)
  python3 Tools/Blender/pastel_parcalar.py --onizleme klasor acik açılan kapı ve pencereler (kapalı / açık)
  python3 Tools/Blender/pastel_parcalar.py --ornekler klasor      örnek tasarımları JSON olarak yazar (araçta "İçe aktar")
  python3 Tools/Blender/pastel_parcalar.py --sahneler             örnek sahneleri Resources/Atolye/Sahneler altına yazar

Ölçek: oyunda bölge binaları 14 m arsaya göre sabit ölçekle yerleşir (City3D.ArsaOlculu). 5 × 5 hücre = 14 m: bir hücre bir
pencere aksı kadar (2,8 m), kat 3 m; Bolge_* binalarıyla (kat ~3,05–3,3 m) yan yana aynı ölçüde durur.
"""

import json
import math
import os
import random
import sys


def _cekirdek():
    if "bolge_modelleri" in sys.modules:
        return sys.modules["bolge_modelleri"]
    adaylar = []
    kok = os.environ.get("KURYE_TYCOON_KOK")
    if kok:
        adaylar.append(os.path.join(kok, "Tools", "Blender"))
    try:
        adaylar.append(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        pass
    adaylar.append(os.path.join(os.getcwd(), "Tools", "Blender"))
    import importlib.util
    for klasor in adaylar:
        yol = os.path.join(klasor, "bolge_modelleri.py")
        if os.path.isfile(yol):
            spec = importlib.util.spec_from_file_location("bolge_modelleri", yol)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["bolge_modelleri"] = mod
            spec.loader.exec_module(mod)
            return mod
    raise RuntimeError("bolge_modelleri.py bulunamadi")


B = _cekirdek()
G, C = B.G, B.C
kutu, obox, cubuk, silindir, dsil, top, prizma, kati = B.kutu, B.obox, B.cubuk, B.silindir, B.dsil, B.top, B.prizma, B.kati

# ================================== ÖLÇÜLER VE RENKLER ==================================
HUCRE = 2.8                 # hücre tabanı (m)
KAT = 3.0                   # kat yüksekliği (m); parçalar bu boyda çizilir
# u358 (C1a): Georgian / Victorian / Londra üsluplarında ve dükkân, market, kamu, simge yapılarında zemin kat daha yüksek
# (ZEMIN_KAT); üst katlar KAT. Birleştirici zemin kat parçalarını düşeyde ZEMIN_KAT / KAT ölçekler (pencere, kapı, vitrin, tabela
# bandı, köşe, iniş borusu), ölçeklenmemesi gerekenleri (harf, simge, tente, iç mekân lambası, çiçek kutusu, fener) aynı oranda
# yukarı kaldırır. Bina başına tek değer (zemin_boyu): bir tasarımdaki bütün bloklar aynı kat çizgisinde kalır.
# AtolyeKurucu.cs: ZeminBoyu, KatZ (değerler JSON'dan: zeminKat, yuksekZeminGrup, yuksekZeminUslup).
ZEMIN_KAT = 3.6
YUKSEK_ZEMIN_GRUP = ["Dükkân", "Market", "Simge", "Kamu"]
YUKSEK_ZEMIN_USLUP = ["georgian", "victorian", "siva", "portland", "gotik", "kosk_georgian", "kosk_victorian", "kosk_edwardian", "mansion"]
A = HUCRE / 2
IZGARA = 5                  # 5 × 5 hücre = 14 m arsa
KAT_SAYISI = 8
DK = 0.2                    # duvar panelinin kalınlığı (hücrenin içine doğru)

# Bloğun tarzı
APARTMAN, FACHWERK, TAS, KAIDE, MERDIVEN = 0, 1, 2, 3, 4
# 5 ve üstü Londra üslupları (USLUPLAR tablosu; tarz − USLUP_TABAN = tablo sırası)
USLUP_TABAN = 5
GEORGIAN, VICTORIAN, SIVA_TERAS, MEWS, PORTLAND_T, GOTIK, DEPO = 5, 6, 7, 8, 9, 10, 11
TARZ_AD = ["Boyalı sıva teras (pastel)", "Yarı ahşap (Tudor) ev", "Taş kule", "Taş kaide / teras", "Taş merdiven"]

# 0–9 pastel boyalı sıva (Notting Hill); 10–16 Londra (v6): 10 sarı "London stock" tuğla · 11 koyu stock · 12 kırmızı tuğla ·
# 13 koyu kırmızı tuğla · 14 krem-beyaz sıva (stucco) · 15 Portland taşı · 16 kahve tuğla (depo, mews)
DUVAR_RENK = ["#bcd9ea", "#f3c6cf", "#d9c8ea", "#f6ecc9", "#c5e6d0", "#f7d9b5", "#f4f1e8", "#e9b9a6", "#cfd6e6", "#f2e3a1",
              "#dcc594", "#cfb384", "#d3927a", "#c58069", "#f4efe2", "#e6e2d8", "#bfa98f"]
# 0–5 eski; 6 gri-mavi arduvaz · 7 açık arduvaz · 8 kırmızımsı kiremit (bazı Victorian evler) · 9 kurşun grisi
CATI_RENK = ["#c8553f", "#e08a45", "#5f8fb8", "#6fa37a", "#8a5a78", "#7d7f8c", "#8795a8", "#a3adba", "#b9705a", "#7f8c90"]
# kapı renkleri (Londra): kırmızı, lacivert, siyah, yeşil, sarı, petrol, mürdüm, gök mavisi
VURGU_RENK = ["#b8382f", "#2c3d70", "#34333a", "#2f6048", "#e2b33c", "#3f7d74", "#6b4a7a", "#5f8fb8"]
# 0–5 eski; 6 koyu yeşil · 7 bordo · 8 lacivert · 9 krem (düz renk tenteler)
TENTE_RENK = ["#c8553f", "#3f7d74", "#3f5f8a", "#d9a441", "#8a5a78", "#5a8f4a", "#2f6048", "#7a2f38", "#2c3d70", "#efe6cf"]
# yaz açık / yaz koyu / ilkbahar / sonbahar turuncu / kızıl / sarı / çiçekli pembe / kış (karlı)
YAPRAK_RENK = ["#8fbf7a", "#6fa968", "#a9c96a", "#e0a04a", "#c9603f", "#e8c95a", "#f2b6c8", "#dfe3e6"]
KIS_RENGI = 7               # bu yaprak renginde önizleme kışı gösterir: yaprak döken ağaçlar çıplak, dallarda kar
TAS_RENK = "#cfc8ba"

HEX = B.HEX


def PM(etiket, hexv):
    """Sabit renkli pastel malzeme: "Pastel_<etiket>_<rrggbb>"."""
    hexv = hexv.lower().lstrip("#")
    ad = "Pastel_%s_%s" % (etiket, hexv)
    HEX[ad] = "#" + hexv
    return ad


def ROL(etiket, rol, ornek):
    """Rol renkli malzeme ("Pastel_Duvar_@D"): birleştirici bloğun rengini koyar. ornek: katalog resmindeki renk."""
    ad = "Pastel_%s_@%s" % (etiket, rol)
    HEX[ad] = ornek
    return ad


D = ROL("Duvar", "D", "#bcd9ea")
D2 = ROL("Duvar", "d", "#a9c6d8")
CT = ROL("Cati", "C", "#c8553f")
CT2 = ROL("Cati", "c", "#ad4835")
VR = ROL("Vurgu", "K", "#3f7d74")
TN = ROL("Tente", "T", "#c8553f")
YP = ROL("Yaprak", "Y", "#8fbf7a")
YP2 = ROL("Yaprak", "y", "#7aa868")
KABUK = ROL("Kabuk", "k", "#3e4a3a")        # taç öbeklerinin ters kabuğu (dış hat çizgisi)
YAZI = PM("Yazi", "#fff6dc")
SILME = PM("Silme", "#fbf7ee")
SILME2 = PM("Silme", "#e9e2d2")
CAM = PM("Cam", "#bcd6f0")
CAM2 = PM("Cam", "#a8c8e8")
VIT = PM("Vitrin", "#bcd6f0")
AHSAP = PM("Ahsap", "#8a6247")
AHSAP2 = PM("Ahsap", "#5d4336")
SIVA = PM("Siva", "#f6f0e2")
TAS = PM("Tas", TAS_RENK)
TAS2 = PM("Tas", "#b5ad9d")
TAS3 = PM("Tas", "#dcd6ca")
DEMIR = PM("Demir", "#4a4550")
SAKSI = PM("Saksi", "#c9785a")
YAPRAK = PM("Yaprak", "#8fbf7a")
ISIK = PM("Isik", "#ffe9b0")
ISIK_SOKAK = PM("Isik_Sokak", "#ffe9b0")      # sokak lambası başı: GeceIsiklari gerçek ışık kaynağı koyar (IsStreetLamp)
PIRINC = PM("Pirinc", "#d9b45a")
CICEK = [PM("Cicek", h) for h in ("#e8607a", "#f5c84a", "#ffffff", "#b58ad9")]


def koyu(hexv, f=0.86):
    return B.koyu(hexv, f)


def karis(h1, h2, t):
    """İki rengin karışımı (t = 0 → h1, 1 → h2). C#: AtolyeKurucu.Karis (aynı yuvarlama: aşağı)."""
    a, b = h1.lstrip("#"), h2.lstrip("#")
    return "#%02x%02x%02x" % tuple(int(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))


def yaprak_tonlari(yp):
    """Yaprak renginden dört ton: Y orta, y koyu (küme altı), a açık sarımsı (ışık), m gölge yanı (yeşilde mavimsi;
    sonbahar gibi sıcak renkte kızıl: aynı ağaçta sarı-turuncu-kızıl karışır). C#: AtolyeKurucu.YaprakTonlari."""
    h = yp.lstrip("#")
    sicak = int(h[0:2], 16) > int(h[2:4], 16)
    # g (v9): taç içinin derin gölgesi (yaprak sürgünlerinin altındaki dolu kütle). C#: AtolyeKurucu.YaprakTonlari (derin)
    return dict(Y=yp, y=koyu(yp, 0.88), a=karis(yp, "#f6ecaa", 0.32),
                m=karis(koyu(yp, 0.92), "#c0503a", 0.42) if sicak else karis(koyu(yp, 0.9), "#5f8fa8", 0.24),
                g=karis(koyu(yp, 0.74), "#7a3a30", 0.3) if sicak else karis(koyu(yp, 0.74), "#3f6f78", 0.3))


def cer(o, n, L):
    return C(o, (-n[1], n[0]), n, L)


def on():
    """Hücrenin ön (−Y) yüzünün cephesi: u soldan sağa 0…HUCRE, o dışarı."""
    return cer((-A, -A), (0, -1), HUCRE)


def meyve(g, x, y, z, r, mat, n=6, rz=None):
    rz = rz or r
    alt, ust = [], []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        alt.append((x + math.cos(a) * r, y + math.sin(a) * r, z))
        ust.append((x + math.cos(a) * r * 0.58, y + math.sin(a) * r * 0.58, z + rz * 0.78))
    kati(g, alt + ust, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))], mat, ic=(x, y, z + rz * 0.3))


# ================================== PARÇALAR ==================================
PARCA = {}          # ad -> üretici
PARCA_BILGI = {}    # ad -> (grup, açıklama, hedef)
PARCA_HAFIF = {}    # ad -> uzak görünüm üreticisi (yoksa küçük katılar atılarak türetilir)


def parca(grup, aciklama, hedef=""):
    """hedef: çevre modeli tek başına prefab kaydedilirken gideceği havuz ("agac", "cali", "donati:<tür>")."""
    def sar(fn):
        PARCA[fn.__name__] = fn
        PARCA_BILGI[fn.__name__] = (grup, aciklama, hedef)
        return fn
    return sar


def ekle(ad, grup, aciklama, fn, hedef="", hafif=None):
    PARCA[ad] = fn
    PARCA_BILGI[ad] = (grup, aciklama, hedef)
    if hafif:
        PARCA_HAFIF[ad] = hafif


# ---- u339 (C3 / T2, gerçek pencere derinliği): parça çizilirken duvar panelleri ve pencereler toplanır (_BOSLUK), parça bitince
# (parca_g) panel pencerelerin yerinde gerçekten açılır (boşluğun yan yüzleri = söve derinliği) ve pencere duvarın içine oturur:
# cam ve doğrama yüzeyin 11 cm gerisinde, taş denizlik dışarı taşar, üstte taş lento. Paneli olmayan pencere (başka bir gövdeye
# çizilen) eski biçimde, yüzeyde kalır.
_BOSLUK = None
PENCERE_DERIN = 0.11
# u342 (Erman): şimdilik YALNIZ BİNA: tasarımların süsleri (arsa, çit, ağaç, bank, kasa, hayvan ...) önizlemede ve oyunda kurulmaz;
# binanın parçası olan süsler (taş baca) kalır. C# karşılığı: GercekciMalzeme.BinaSusu
YALNIZ_BINA = True
BINA_SUSLERI = {"tas_baca", "akaryakit_kanopi", "akaryakit_pompa", "drive_thru_penceresi", "cikma_tabela"}   # u350: müstakil ticari yapıların parçaları


def panel(g, c, mat=None, z0=0.0, z1=KAT):
    """Duvar panelinin gövdesi (hücrenin içine DK kadar)."""
    if _BOSLUK is not None:
        _BOSLUK.append(("panel", g, c, mat or D, z0, z1))
        return
    c.kutu(g, 0, HUCRE, -DK, 0, z0, z1, mat or D, arka=True)


def _panel_bosluklu(g, c, mat, z0, z1, acik):
    """Paneli açıklıklarla (u0, u1, za, zb) böler: açıklık sütunlarında yalnız altı ve üstü, aralarda tam yükseklik."""
    us = sorted(set([0.0, HUCRE] + [max(0.0, min(HUCRE, x)) for a in acik for x in (a[0], a[1])]))
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 1e-4:
            continue
        delik = sorted((max(z0, a[2]), min(z1, a[3])) for a in acik if a[0] <= ua + 1e-4 and a[1] >= ub - 1e-4 and a[3] > z0 and a[2] < z1)
        z = z0
        for (da, db) in delik:
            if da > z + 1e-4:
                c.kutu(g, ua, ub, -DK, 0, z, da, mat, arka=True)
            z = max(z, db)
        if z1 > z + 1e-4:
            c.kutu(g, ua, ub, -DK, 0, z, z1, mat, arka=True)


def _pencere_gomulu(g, c, u0, u1, z0, z1, bolme=1, yatay=True, cam=None, t=0.12):
    """Duvarın içine oturan pencere: söve boşluğu panelde; cam ve doğrama PENCERE_DERIN gerisinde; taş denizlik ve lento."""
    cam = cam or CAM
    d = -PENCERE_DERIN
    tc = 0.06                                       # kasa kalınlığı
    c.kutu(g, u0, u1, d - 0.03, d - 0.015, z0, z1, cam)
    for (a0, a1, b0, b1) in ((u0, u0 + tc, z0, z1), (u1 - tc, u1, z0, z1), (u0, u1, z0, z0 + tc), (u0, u1, z1 - tc, z1)):
        c.kutu(g, a0, a1, d - 0.015, d + 0.04, b0, b1, SILME)
    for i in range(1, bolme + 1):
        uu = u0 + (u1 - u0) * i / (bolme + 1)
        c.kutu(g, uu - 0.025, uu + 0.025, d - 0.015, d + 0.02, z0, z1, SILME)
    if yatay:
        zz = (z0 + z1) / 2 if bolme == 1 else z0 + (z1 - z0) * 0.62
        c.kutu(g, u0, u1, d - 0.015, d + 0.045, zz - 0.035, zz + 0.035, SILME)   # giyotin buluşma rayı (üst kanat önde)
    # taş denizlik: duvardan 6 cm taşar, iki yandan 7 cm uzar; altında damlalık gölgesi kendiliğinden (toon)
    c.kutu(g, u0 - 0.07, u1 + 0.07, d, 0.06, z0 - 0.07, z0, SILME2)
    # taş lento (düz kemer): açıklığın üstünde, yüzeyde hafif çıkıntı
    c.kutu(g, u0 - 0.06, u1 + 0.06, -0.01, 0.025, z1, z1 + 0.2, SILME2)


def _bosluk_bitir():
    """Toplanan panelleri ve pencereleri çizer (parca_g)."""
    global _BOSLUK
    kayit, _BOSLUK = _BOSLUK, None
    if not kayit:
        return
    paneller = [k for k in kayit if k[0] == "panel"]
    pencereler = [k for k in kayit if k[0] == "pencere"]
    panelli = set(id(k[2]) for k in paneller)
    aciklar = [k for k in kayit if k[0] == "acik"]
    for (_, g, c, mat, z0, z1) in paneller:
        acik = [(k[3], k[4], k[5], k[6]) for k in pencereler if k[2] is c and not k[7]['kemer']]
        acik += [(k[3], k[4], k[5], k[6]) for k in aciklar if k[2] is c]
        _panel_bosluklu(g, c, mat, z0, z1, acik)
    for (_, g, c, u0, u1, z0, z1, oz) in pencereler:
        if id(c) in panelli and not oz['kemer']:
            _pencere_gomulu(g, c, u0, u1, z0, z1, oz['bolme'], oz['yatay'], oz['cam'], oz['t'])
        else:
            _pencere_yuzey(g, c, u0, u1, z0, z1, **oz)


def pencere(g, c, u0, u1, z0, z1, kemer=False, bolme=1, yatay=True, cam=CAM, t=0.12):
    """Pencere: u339'dan beri paneli olan cephede duvarın içine gömülü (_pencere_gomulu); yoksa yüzeyde (_pencere_yuzey)."""
    if _BOSLUK is not None:
        _BOSLUK.append(("pencere", g, c, u0, u1, z0, z1, dict(kemer=kemer, bolme=bolme, yatay=yatay, cam=cam, t=t)))
        return
    _pencere_yuzey(g, c, u0, u1, z0, z1, kemer, bolme, yatay, cam, t)


def _pencere_yuzey(g, c, u0, u1, z0, z1, kemer=False, bolme=1, yatay=True, cam=CAM, t=0.12):
    """Eski pencere (yüzeyde): gök mavisi cam, kalın beyaz çerçeve, artı biçimli kayıt, denizlik."""
    dc = 0.1                                       # çerçevenin duvardan çıkması
    c.kutu(g, u0, u1, 0, 0.015, z0, z1, cam)
    c.kutu(g, u0 - t, u0, 0, dc, z0 - t, z1 + (0 if kemer else t), SILME)
    c.kutu(g, u1, u1 + t, 0, dc, z0 - t, z1 + (0 if kemer else t), SILME)
    c.kutu(g, u0, u1, 0, dc, z0 - t, z0, SILME)
    if kemer:
        r = (u1 - u0) / 2
        um = (u0 + u1) / 2
        c.yarim_disk(g, um, z1, r, 0, 0.015, cam, n=8)
        n = 6
        R = r + t / 2
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            cubuk(g, c.p(um + R * math.cos(a0), dc / 2, z1 + R * math.sin(a0)), c.p(um + R * math.cos(a1), dc / 2, z1 + R * math.sin(a1)), t, SILME, dc)
    else:
        c.kutu(g, u0, u1, 0, dc, z1, z1 + t, SILME)
    for i in range(1, bolme + 1):
        uu = u0 + (u1 - u0) * i / (bolme + 1)
        c.kutu(g, uu - 0.03, uu + 0.03, 0.015, 0.06, z0, z1, SILME)
    if yatay:
        zz = (z0 + z1) / 2 if bolme == 1 else z0 + (z1 - z0) * 0.62
        c.kutu(g, u0, u1, 0.015, 0.06, zz - 0.03, zz + 0.03, SILME)
    c.kutu(g, u0 - t - 0.07, u1 + t + 0.07, 0, 0.17, z0 - t - 0.07, z0 - t, SILME2)       # denizlik


def cicek_kutusu(g, c, u0, u1, z):
    c.kutu(g, u0, u1, 0.05, 0.3, z - 0.26, z - 0.04, AHSAP)
    n = max(3, int((u1 - u0) / 0.2))
    for i in range(n):
        p = c.p(u0 + 0.09 + (u1 - u0 - 0.18) * i / (n - 1), 0.175, z - 0.04)
        meyve(g, p[0], p[1], p[2], 0.12, YAPRAK)
        meyve(g, p[0], p[1], p[2] + 0.08, 0.065, CICEK[i % len(CICEK)], n=5)


# ---------------------------------------------------------------- duvarlar: pastel apartman

@parca("duvar", "Düz duvar")
def duvar_duz(g):
    panel(g, on())


@parca("duvar", "Tek pencere")
def duvar_pencere(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.85, 1.95, 0.95, 2.45)


@parca("duvar", "Çift pencere")
def duvar_cift(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.4, 1.2, 0.95, 2.45, bolme=0)
    pencere(g, c, 1.6, 2.4, 0.95, 2.45, bolme=0)


@parca("duvar", "Kemerli pencere")
def duvar_kemerli(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.9, 1.9, 0.95, 2.0, kemer=True)


@parca("duvar", "Fransız balkonlu kapı-pencere")
def duvar_balkon(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.8, 2.0, 0.25, 2.5, bolme=1)
    c.kutu(g, 0.5, 2.3, 0, 0.55, 0.08, 0.18, SILME2)                     # balkon tablası
    for uu in (0.52, 2.28):
        c.kutu(g, uu - 0.02, uu + 0.02, 0.5, 0.54, 0.18, 1.1, DEMIR)
    c.kutu(g, 0.5, 2.3, 0.5, 0.54, 1.06, 1.1, DEMIR)
    n = 9
    for i in range(1, n):
        uu = 0.5 + 1.8 * i / n
        c.kutu(g, uu - 0.012, uu + 0.012, 0.51, 0.53, 0.18, 1.06, DEMIR)
    for uu in (0.52, 2.28):
        c.kutu(g, uu - 0.02, uu + 0.02, 0.02, 0.5, 1.06, 1.1, DEMIR)


@parca("duvar", "Saksılı pencere")
def duvar_saksi(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.85, 1.95, 1.0, 2.45)
    cicek_kutusu(g, c, 0.75, 2.05, 0.9)


@parca("duvar", "Panjurlu pencere")
def duvar_panjur(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.95, 1.85, 0.95, 2.45)
    for a, b in ((0.42, 0.84), (1.96, 2.38)):
        c.kutu(g, a, b, 0, 0.05, 0.9, 2.5, VR)
        for i in range(1, 7):
            zz = 0.9 + 1.6 * i / 7
            c.kutu(g, a + 0.04, b - 0.04, 0.05, 0.065, zz - 0.02, zz + 0.02, SILME2)


@parca("duvar", "Yuvarlak pencere")
def duvar_yuvarlak(g):
    c = on()
    panel(g, c)
    p = c.p(1.4, 0.0, 1.75)
    silindir(g, (p[0], p[1], p[2]), (p[0], p[1] - 0.07, p[2]), 0.56, 0.56, 12, SILME)
    silindir(g, (p[0], p[1] - 0.07, p[2]), (p[0], p[1] - 0.085, p[2]), 0.45, 0.45, 12, CAM)
    c.kutu(g, 1.375, 1.425, 0.085, 0.1, 1.3, 2.2, SILME)
    c.kutu(g, 0.95, 1.85, 0.085, 0.1, 1.725, 1.775, SILME)


@parca("duvar", "İki dar pencere")
def duvar_dar(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.55, 1.05, 0.8, 2.5, bolme=0)
    pencere(g, c, 1.75, 2.25, 0.8, 2.5, bolme=0)


@parca("duvar", "Geniş atölye penceresi")
def duvar_genis(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.45, 2.35, 0.9, 2.5, bolme=2)


# ---------------------------------------------------------------- duvarlar: yarı ahşap (fachwerk)

def _kiris(g, c, noktalar, t=0.13):
    """Ahşap kirişler: (u0, z0, u1, z1) çizgileri, duvarın önünde."""
    for u0, z0, u1, z1 in noktalar:
        cubuk(g, c.p(u0, 0.03, z0), c.p(u1, 0.03, z1), t, AHSAP, 0.06)


def _fachwerk_cerceve(g, c):
    panel(g, c, SIVA)
    _kiris(g, c, [(0.065, 0, 0.065, KAT), (HUCRE - 0.065, 0, HUCRE - 0.065, KAT), (0, 0.065, HUCRE, 0.065), (0, KAT - 0.065, HUCRE, KAT - 0.065)])


@parca("fachwerk", "Yarı ahşap: çapraz kirişli")
def fachwerk_capraz(g):
    c = on()
    _fachwerk_cerceve(g, c)
    _kiris(g, c, [(1.4, 0.13, 1.4, KAT - 0.13), (0.13, 0.13, 1.33, KAT - 0.13), (HUCRE - 0.13, 0.13, 1.47, KAT - 0.13)], 0.11)


@parca("fachwerk", "Yarı ahşap: pencereli")
def fachwerk_pencere(g):
    c = on()
    _fachwerk_cerceve(g, c)
    _kiris(g, c, [(0.75, 0.13, 0.75, KAT - 0.13), (2.05, 0.13, 2.05, KAT - 0.13), (0.75, 0.82, 2.05, 0.82), (0.75, 2.5, 2.05, 2.5),
                  (0.13, 0.13, 0.69, 0.76), (HUCRE - 0.13, 0.13, 2.11, 0.76)], 0.11)
    c.kutu(g, 0.82, 1.98, 0, 0.03, 0.89, 2.43, CAM)
    c.kutu(g, 1.375, 1.425, 0.03, 0.05, 0.89, 2.43, SILME)
    c.kutu(g, 0.82, 1.98, 0.03, 0.05, 1.63, 1.68, SILME)


@parca("fachwerk", "Yarı ahşap: X kirişli")
def fachwerk_x(g):
    c = on()
    _fachwerk_cerceve(g, c)
    _kiris(g, c, [(0.13, 0.13, HUCRE - 0.13, KAT - 0.13), (0.13, KAT - 0.13, HUCRE - 0.13, 0.13), (0, 1.5, HUCRE, 1.5)], 0.11)


@parca("fachwerk", "Yarı ahşap: saksılı pencere")
def fachwerk_saksi(g):
    c = on()
    _fachwerk_cerceve(g, c)
    _kiris(g, c, [(0.75, 0.13, 0.75, KAT - 0.13), (2.05, 0.13, 2.05, KAT - 0.13), (0.75, 0.95, 2.05, 0.95), (0.75, 2.5, 2.05, 2.5)], 0.11)
    c.kutu(g, 0.82, 1.98, 0, 0.03, 1.02, 2.43, CAM)
    c.kutu(g, 1.375, 1.425, 0.03, 0.05, 1.02, 2.43, SILME)
    cicek_kutusu(g, c, 0.8, 2.0, 1.0)


# ---------------------------------------------------------------- duvarlar: taş

def _tas_orgu(g, c, rnd, z0=0.0, z1=KAT):
    panel(g, c, TAS, z0, z1)
    for _ in range(9):
        u = rnd.uniform(0.15, HUCRE - 0.75)
        z = z0 + rnd.uniform(0.15, z1 - z0 - 0.5)
        c.kutu(g, u, u + rnd.uniform(0.4, 0.62), 0, 0.03, z, z + rnd.uniform(0.24, 0.34), rnd.choice((TAS2, TAS3)))


@parca("tas", "Taş duvar")
def tas_duvar(g):
    _tas_orgu(g, on(), random.Random(3))


@parca("tas", "Taş duvar: mazgal pencere")
def tas_mazgal(g):
    c = on()
    _tas_orgu(g, c, random.Random(5))
    c.kutu(g, 1.22, 1.58, 0, 0.05, 0.95, 2.35, TAS3)
    c.kutu(g, 1.31, 1.49, 0.05, 0.06, 1.05, 2.25, DEMIR)


@parca("tas", "Taş duvar: kemerli pencere")
def tas_kemerli(g):
    c = on()
    _tas_orgu(g, c, random.Random(7))
    pencere(g, c, 0.95, 1.85, 1.0, 1.95, kemer=True, bolme=1, yatay=False, cam=CAM2)


# ---------------------------------------------------------------- zemin kat

def _kapi_kanadi(g, c, u0, u1, z1, mat):
    c.kutu(g, u0, u1, 0, 0.04, 0.12, z1, mat)
    w = u1 - u0
    c.kutu(g, u0 + 0.1, u1 - 0.1, 0.04, 0.06, 0.25, 0.25 + (z1 - 0.4) * 0.42, D2 if mat == SILME else AHSAP2 if mat == AHSAP else SILME2)
    c.kutu(g, u0 + 0.1, u1 - 0.1, 0.04, 0.06, 0.25 + (z1 - 0.4) * 0.5, z1 - 0.15, AHSAP2 if mat == AHSAP else SILME2)
    c.kutu(g, u1 - 0.2, u1 - 0.12, 0.04, 0.1, 0.12 + z1 * 0.42, 0.12 + z1 * 0.48, PIRINC)
    return w


@parca("zemin", "Ahşap kapı (sundurmalı)")
def kapi_ahsap(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.72, 2.08, 0, 0.09, 0.0, 2.42, SILME)
    _kapi_kanadi(g, c, 0.86, 1.94, 2.28, VR)
    c.kutu(g, 0.6, 2.2, 0, 0.5, 0.0, 0.12, TAS)                               # eşik basamağı
    c.kutu(g, 0.55, 2.25, 0, 0.6, 2.5, 2.58, VR)                               # sundurma
    for uu in (0.62, 2.18):
        cubuk(g, c.p(uu, 0.02, 2.2), c.p(uu, 0.55, 2.5), 0.05, AHSAP2)
    p = c.p(2.38, 0.16, 1.9)                                                    # fener
    kutu(g, p[0] - 0.07, p[0] + 0.07, p[1] - 0.07, p[1] + 0.07, 1.9, 2.1, ISIK, atla=())
    kutu(g, p[0] - 0.09, p[0] + 0.09, p[1] - 0.09, p[1] + 0.09, 2.1, 2.14, DEMIR, atla=())
    c.kutu(g, 2.36, 2.4, 0, 0.16, 2.14, 2.18, DEMIR)


@parca("zemin", "Kemerli kapı")
def kapi_kemerli(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.78, 0.9, 0, 0.1, 0.0, 1.75, TAS3)
    c.kutu(g, 1.9, 2.02, 0, 0.1, 0.0, 1.75, TAS3)
    n = 7
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        cubuk(g, c.p(1.4 + 0.56 * math.cos(a0), 0.05, 1.75 + 0.56 * math.sin(a0)), c.p(1.4 + 0.56 * math.cos(a1), 0.05, 1.75 + 0.56 * math.sin(a1)), 0.13, TAS3, 0.1)
    c.kutu(g, 0.9, 1.9, 0, 0.04, 0.1, 1.75, AHSAP)
    c.yarim_disk(g, 1.4, 1.75, 0.5, 0, 0.04, AHSAP, n=8)
    c.kutu(g, 1.385, 1.415, 0.04, 0.055, 0.1, 2.2, AHSAP2)
    for zz in (0.5, 1.5):
        c.kutu(g, 0.9, 1.9, 0.04, 0.06, zz, zz + 0.07, DEMIR)
    c.kutu(g, 0.7, 2.1, 0, 0.45, 0.0, 0.1, TAS)


@parca("zemin", "Dükkân vitrini")
def vitrin(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.09, 0.0, 0.5, VR)                       # kaide panosu
    c.kutu(g, 0.27, HUCRE - 0.27, 0.09, 0.11, 0.1, 0.4, SILME2)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.02, 0.5, 2.15, VIT)
    for uu in (0.15, 1.34, HUCRE - 0.27):
        c.kutu(g, uu, uu + 0.12, 0, 0.1, 0.5, 2.15, SILME)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.1, 2.15, 2.28, SILME)
    c.kutu(g, 0.27, HUCRE - 0.27, 0.02, 0.06, 1.62, 1.68, SILME)


@parca("zemin", "Geniş vitrin (tek cam)")
def vitrin_genis(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.09, 0.0, 0.3, VR)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.02, 0.3, 2.15, VIT)
    for uu in (0.1, HUCRE - 0.2):
        c.kutu(g, uu, uu + 0.1, 0, 0.1, 0.3, 2.15, SILME)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.1, 2.15, 2.28, SILME)
    c.kutu(g, 0.5, 1.1, 0.02, 0.03, 0.9, 1.5, PM("Afis", "#f5c84a"))             # camda kampanya kâğıdı
    c.kutu(g, 0.56, 1.04, 0.03, 0.04, 1.25, 1.38, VR)


@parca("zemin", "Vitrinli cam kapı")
def kapi_vitrin(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.15, 1.2, 0, 0.09, 0.0, 0.5, VR)
    c.kutu(g, 0.15, 1.2, 0, 0.02, 0.5, 2.15, VIT)
    c.kutu(g, 0.15, 0.27, 0, 0.1, 0.5, 2.15, SILME)
    c.kutu(g, 1.2, 1.32, 0, 0.11, 0.0, 2.28, SILME)
    c.kutu(g, 2.5, 2.62, 0, 0.11, 0.0, 2.28, SILME)
    c.kutu(g, 0.15, 2.62, 0, 0.11, 2.15, 2.28, SILME)
    c.kutu(g, 1.32, 2.5, 0, 0.02, 0.12, 2.15, VIT)
    c.kutu(g, 1.32, 2.5, 0.02, 0.06, 0.12, 0.45, VR)
    c.kutu(g, 1.32, 2.5, 0.02, 0.06, 1.1, 1.17, VR)
    c.kutu(g, 2.3, 2.38, 0.03, 0.1, 1.0, 1.3, PIRINC)
    c.kutu(g, 1.2, 2.62, 0, 0.4, 0.0, 0.12, TAS)


@parca("zemin", "Otomatik cam kapı (market)")
def kapi_otomatik(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.25, 0.37, 0, 0.11, 0.0, 2.28, SILME)
    c.kutu(g, HUCRE - 0.37, HUCRE - 0.25, 0, 0.11, 0.0, 2.28, SILME)
    c.kutu(g, 0.25, HUCRE - 0.25, 0, 0.11, 2.1, 2.28, PM("Metal", "#9aa3ab"))
    if KANAT and kapi_boslugu(g, c, 0.88, 1.92, 0.05, 2.1):
        # u101: ortadaki iki cam kanat yanlara kayar (sabit yan camların önüne), ardında karanlık niş
        e = 0.002
        for ua, ub in ((0.37, 0.88), (1.92, HUCRE - 0.37)):
            c.kutu(g, ua, ub, 0, 0.02, 0.05, 2.1, VIT)
        for ua, ub in ((0.55, 0.88), (1.92, 2.25)):
            c.kutu(g, ua, ub, 0.02, 0.03, 1.15, 1.25, VR)
        for ua, ub, ma, mb, sa, sb, kay in ((0.88, 1.4 - e, 1.37, 1.4 - e, 0.88, 1.05, -0.5), (1.4 + e, 1.92, 1.4 + e, 1.43, 1.75, 1.92, 0.5)):
            with kanat(g, K_KAYAR, c.u[0] * kay, c.u[1] * kay):
                c.kutu(g, ua, ub, 0, 0.02, 0.05, 2.1, VIT, arka=True)
                c.kutu(g, ma, mb, 0.02, 0.05, 0.05, 2.1, PM("Metal", "#9aa3ab"))
                c.kutu(g, sa, sb, 0.02, 0.03, 1.15, 1.25, VR)
    else:
        c.kutu(g, 0.37, HUCRE - 0.37, 0, 0.02, 0.05, 2.1, VIT)
        c.kutu(g, 1.37, 1.43, 0.02, 0.05, 0.05, 2.1, PM("Metal", "#9aa3ab"))
        for uu in (0.8, 2.0):
            c.kutu(g, uu - 0.25, uu + 0.25, 0.02, 0.03, 1.15, 1.25, VR)             # camdaki uyarı şeridi
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.5, 0.0, 0.05, PM("Paspas", "#7d7f8c"))


@parca("zemin", "Tente (çizgili)")
def tente(g):
    c = on()
    n = 7
    for i in range(n):
        a, b = 0.06 + (HUCRE - 0.12) * i / n, 0.06 + (HUCRE - 0.12) * (i + 1) / n
        m = TN if i % 2 == 0 else SILME
        pts = [c.p(a, 0.1, 2.3), c.p(b, 0.1, 2.3), c.p(b, 1.0, 1.98), c.p(a, 1.0, 1.98)]
        q = [(p[0], p[1], p[2] - 0.035) for p in pts]
        kati(g, pts + q, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], m)
        c.kutu(g, a, b, 0.98, 1.0, 1.8, 1.98, m)
    for uu in (0.08, HUCRE - 0.08):
        cubuk(g, c.p(uu, 0.05, 1.9), c.p(uu, 0.95, 1.99), 0.03, DEMIR)


@parca("zemin", "Tabela bandı (cephe)")
def tabela_bant(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, 0, 0.13, 2.3, 2.78, VR)
    c.kutu(g, 0.0, HUCRE, 0, 0.16, 2.78, 2.84, SILME)
    c.kutu(g, 0.0, HUCRE, 0, 0.16, 2.26, 2.3, SILME)


@parca("zemin", "Zemin kat penceresi (parmaklıklı)")
def zemin_pencere(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.8, 2.0, 0.95, 2.05, bolme=1, yatay=False)
    for i in range(6):
        uu = 0.86 + 1.08 * i / 5
        c.kutu(g, uu - 0.012, uu + 0.012, 0.1, 0.12, 0.95, 2.05, DEMIR)
    c.kutu(g, 0.8, 2.0, 0.1, 0.12, 1.48, 1.51, DEMIR)


@parca("zemin", "Garaj / depo kapısı")
def kapi_garaj(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.3, 2.5, 0, 0.08, 0.0, 2.4, SILME)
    c.kutu(g, 0.42, 2.38, 0.02, 0.06, 0.05, 2.28, VR)
    for i in range(1, 6):
        zz = 0.05 + 2.23 * i / 6
        c.kutu(g, 0.42, 2.38, 0.06, 0.075, zz - 0.02, zz + 0.02, SILME2)


# ---------------------------------------------------------------- köşeler, bantlar, kaide

@parca("kose", "Dış köşe: beyaz pilastr")
def kose_dis(g):
    kutu(g, -A - 0.05, -A + 0.2, -A - 0.05, -A + 0.2, 0, KAT, SILME)


@parca("kose", "Dış köşe: dişli köşe taşları")
def kose_tas(g):
    z, i = 0.0, 0
    while z < KAT - 0.01:
        w = 0.42 if i % 2 == 0 else 0.28
        kutu(g, -A - 0.04, -A + w, -A - 0.04, -A + (0.7 - w), z + 0.02, z + 0.36, TAS3, atla=())
        z += 0.375
        i += 1


@parca("kose", "Dış köşe: ahşap dikme")
def kose_ahsap(g):
    kutu(g, -A - 0.04, -A + 0.16, -A - 0.04, -A + 0.16, 0, KAT, AHSAP)


@parca("kose", "İç köşe dolgusu")
def kose_ic(g):
    kutu(g, -A, -A + DK, -A, -A + DK, 0, KAT, D)


@parca("bant", "Kat silmesi (beyaz)")
def silme(g):
    c = on()
    c.kutu(g, -0.06, HUCRE + 0.06, 0, 0.09, -0.12, 0.0, SILME)
    c.kutu(g, -0.1, HUCRE + 0.1, 0, 0.14, -0.045, 0.0, SILME2)


@parca("bant", "Kat kirişi (ahşap)")
def silme_ahsap(g):
    c = on()
    c.kutu(g, -0.06, HUCRE + 0.06, 0, 0.1, -0.16, 0.02, AHSAP2)
    for i in range(6):
        uu = 0.2 + i * 0.48
        c.kutu(g, uu, uu + 0.12, 0.1, 0.2, -0.16, -0.02, AHSAP)                 # kiriş başları


@parca("bant", "Taş kaide (zemin)")
def kaide(g):
    c = on()
    c.kutu(g, -0.07, HUCRE + 0.07, 0, 0.08, 0.0, 0.42, TAS2)
    c.kutu(g, -0.09, HUCRE + 0.09, 0, 0.1, 0.42, 0.5, TAS3)


@parca("bant", "Alt döşeme (boşluk üstü)")
def taban(g):
    kutu(g, -A, A, -A, A, -0.18, 0.0, SILME2, atla=())


@parca("kemer", "Kemerli geçit yüzü (altı boş)")
def kemer(g):
    c = on()
    r = 1.05
    zc = KAT - 0.18 - r - 0.25
    # kemerin üstü: ortada yarım daire boşluk bırakan dilimler
    n = 8
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        u0, u1 = 1.4 + r * math.cos(a1), 1.4 + r * math.cos(a0)
        zalt = zc + r * min(math.sin(a0), math.sin(a1))
        c.kutu(g, u0, u1, -0.3, 0, zalt, KAT - 0.18, TAS, arka=True)
        cubuk(g, c.p(1.4 + r * math.cos(a0), 0.02, zc + r * math.sin(a0)), c.p(1.4 + r * math.cos(a1), 0.02, zc + r * math.sin(a1)), 0.16, TAS3, 0.36)
    for a, b in ((0.0, 1.4 - r), (1.4 + r, HUCRE)):
        c.kutu(g, a, b, -0.3, 0, 0.0, KAT - 0.18, TAS, arka=True)
    c.kutu(g, 1.28, 1.52, 0, 0.07, zc + r - 0.02, zc + r + 0.3, TAS2)             # kilit taşı


@parca("kemer", "Geçit ayağı (köşe)")
def kemer_ayak(g):
    kutu(g, -A - 0.04, -A + 0.42, -A - 0.04, -A + 0.42, 0, KAT - 0.18, TAS)
    kutu(g, -A - 0.08, -A + 0.46, -A - 0.08, -A + 0.46, 0, 0.3, TAS2)
    kutu(g, -A - 0.08, -A + 0.46, -A - 0.08, -A + 0.46, KAT - 0.42, KAT - 0.3, TAS3, atla=())


# ---------------------------------------------------------------- çatı karoları (yarım hücre, 1,4 × 1,4; köşe yükseklikleri 0 / 1 m)
# Kök: karonun (0, 0) köşesi, x ve y 0…1,4. Birleştirici döndürür, z'yi çatı eğimine göre ölçekler ve katına kaldırır.

def _cati_yuzu(g, h00, h10, h11, h01, capraz, sira=None):
    a, b, c_, d = (0, 0, h00), (A, 0, h10), (A, A, h11), (0, A, h01)
    ucgenler = [(a, b, c_), (a, c_, d)] if capraz == 0 else [(a, b, d), (b, c_, d)]
    for t in ucgenler:
        alt = [(p[0], p[1], p[2] - 0.14) for p in t]
        kati(g, list(t) + alt, [[0, 1, 2], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], [CT, None, CT2, CT2, CT2])


@parca("cati", "Çatı karosu: eğim (saçaktan yukarı)")
def cati_egim(g):
    _cati_yuzu(g, 0, 0, 1, 1, 0)
    for i in range(1, 4):                        # kiremit sıraları
        y = A * i / 4
        z = i / 4.0
        obox(g, (A / 2, y, z + 0.03), (A / 2, 0, 0), (0, 0.05, 0.036), (0, -0.012, 0.017), CT2)


@parca("cati", "Çatı karosu: dış köşe (kırma)")
def cati_kose(g):
    _cati_yuzu(g, 0, 0, 1, 0, 0)
    cubuk(g, (0, 0, 0.04), (A, A, 1.04), 0.12, CT2, 0.09)


@parca("cati", "Çatı karosu: iç köşe (vadi)")
def cati_vadi(g):
    _cati_yuzu(g, 0, 1, 1, 1, 0)


@parca("cati", "Çatı karosu: semer")
def cati_semer(g):
    _cati_yuzu(g, 1, 0, 1, 0, 1)


@parca("cati", "Çatı karosu: düz tepe")
def cati_duz(g):
    kutu(g, 0, A, 0, A, -0.14, 0.0, CT, atla=("zn",))


@parca("cati", "Saçak (çatı eteği)")
def sacak(g):
    c = on()
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.26, -0.1, 0.02, SILME)
    c.kutu(g, -0.02, HUCRE + 0.02, 0.2, 0.3, -0.03, 0.07, CT2)
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.12, -0.24, -0.1, SILME2)


@parca("cati", "Saçak köşesi")
def sacak_kose(g):
    kutu(g, -A - 0.3, -A, -A - 0.3, -A, -0.1, 0.07, CT2, atla=())
    kutu(g, -A - 0.26, -A, -A - 0.26, -A, -0.24, -0.1, SILME2, atla=())


@parca("cati", "Düz çatı (teras)")
def duz_cati(g):
    kutu(g, -A, A, -A, A, 0.0, 0.08, PM("Teras", "#d9d2c4"))
    for i in range(2):
        for j in range(2):
            if (i + j) % 2 == 0:
                kutu(g, -A + i * A + 0.04, -A + (i + 1) * A - 0.04, -A + j * A + 0.04, -A + (j + 1) * A - 0.04, 0.08, 0.1, PM("Teras", "#cbc3b3"))


@parca("cati", "Korkuluk duvarı (parapet)")
def korkuluk(g):
    c = on()
    c.kutu(g, 0, HUCRE, -DK, 0, 0.0, 0.75, D, arka=True)
    c.kutu(g, -0.05, HUCRE + 0.05, -DK - 0.04, 0.06, 0.75, 0.85, SILME, arka=True)


@parca("cati", "Demir korkuluk")
def korkuluk_demir(g):
    c = on()
    c.kutu(g, 0, HUCRE, -0.1, -0.05, 0.95, 1.0, DEMIR, arka=True)
    c.kutu(g, 0, HUCRE, -0.1, -0.05, 0.1, 0.14, DEMIR, arka=True)
    for i in range(13):
        uu = 0.03 + (HUCRE - 0.06) * i / 12
        c.kutu(g, uu - 0.014, uu + 0.014, -0.09, -0.06, 0.0, 0.95, DEMIR, arka=True)


@parca("cati", "Kale daması (mazgallı korkuluk)")
def dama(g):
    c = on()
    c.kutu(g, 0, HUCRE, -0.3, 0.06, 0.0, 0.5, TAS, arka=True)
    c.kutu(g, -0.04, HUCRE + 0.04, -0.3, 0.12, -0.14, 0.0, TAS2, arka=True)
    for i in range(3):
        uu = 0.14 + i * 0.94
        c.kutu(g, uu, uu + 0.64, -0.3, 0.06, 0.5, 1.0, TAS, arka=True)
        c.kutu(g, uu - 0.03, uu + 0.67, -0.33, 0.09, 1.0, 1.08, TAS3, arka=True)


@parca("cati", "Kule tepesi: sivri külah")
def kule_sivri(g):
    e = A + 0.28
    kutu(g, -e, e, -e, e, -0.12, 0.06, SILME, atla=())
    kati(g, [(-e, -e, 0.06), (e, -e, 0.06), (e, e, 0.06), (-e, e, 0.06), (0, 0, 5.2)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], CT)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        cubuk(g, (sx * e, sy * e, 0.1), (0, 0, 5.24), 0.1, CT2, 0.08)
    for i in range(1, 5):
        t = i / 5.0
        ee = e * (1 - t) + 0.02
        kutu(g, -ee, ee, -ee, ee, 0.06 + 5.14 * t - 0.02, 0.06 + 5.14 * t + 0.03, CT2, atla=())
    cubuk(g, (0, 0, 5.1), (0, 0, 5.9), 0.05, DEMIR)
    meyve(g, 0, 0, 5.55, 0.11, PIRINC)
    kati(g, [(0, 0, 5.72), (0, 0, 5.92), (0.42, 0, 5.82)], [[0, 1, 2], [2, 1, 0]], VR)


@parca("cati", "Kule tepesi: soğan kubbe")
def kule_kubbe(g):
    e = A + 0.2
    kutu(g, -e, e, -e, e, -0.12, 0.06, SILME, atla=())
    profil = [(1.3, 0.06), (1.5, 0.7), (1.35, 1.5), (0.8, 2.3), (0.28, 2.9), (0.1, 3.6)]
    for (r0, z0), (r1, z1) in zip(profil, profil[1:]):
        dsil(g, 0, 0, z0, z1, r0, 8, CT, r1=r1, kapak=(False, False))
    dsil(g, 0, 0, 3.6, 3.62, 0.1, 8, CT)
    cubuk(g, (0, 0, 3.6), (0, 0, 4.2), 0.05, DEMIR)
    meyve(g, 0, 0, 4.1, 0.12, PIRINC)


# ---------------------------------------------------------------- çatı ayrıntıları ve aksesuarlar

@parca("ayrinti", "Baca (tuğla)")
def baca(g):
    tg = PM("Tugla", "#c98a72")
    kutu(g, -0.3, 0.3, -0.25, 0.25, -1.2, 1.5, tg)
    kutu(g, -0.36, 0.36, -0.31, 0.31, 1.5, 1.62, SILME, atla=())
    kutu(g, -0.32, 0.32, -0.27, 0.27, 1.25, 1.36, SILME, atla=())
    for sx in (-0.14, 0.14):
        dsil(g, sx, 0, 1.62, 1.95, 0.1, 6, PM("Tugla", "#b3745e"), kapak=(False, True), kapak_mat=DEMIR)


@parca("ayrinti", "Baca (ince, şapkalı)")
def baca_ince(g):
    kutu(g, -0.18, 0.18, -0.18, 0.18, -1.2, 1.8, SIVA)
    kutu(g, -0.24, 0.24, -0.24, 0.24, 1.8, 1.88, SILME2, atla=())
    kati(g, [(-0.3, -0.3, 2.05), (0.3, -0.3, 2.05), (0.3, 0.3, 2.05), (-0.3, 0.3, 2.05), (0, 0, 2.35)], [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], CT2)
    for sx, sy in ((-0.2, -0.2), (0.2, -0.2), (0.2, 0.2), (-0.2, 0.2)):
        cubuk(g, (sx, sy, 1.88), (sx, sy, 2.05), 0.04, DEMIR)


@parca("ayrinti", "Çatı penceresi")
def cati_penceresi(g):
    # kök: hücrenin ön kenarının ortası, saçak hizası; çatı eğimine oturur (öne bakar)
    kutu(g, -0.55, 0.55, 0.25, 1.6, 0.0, 1.25, D, atla=("zn", "yp"))
    prizma(g, [(-0.7, 0.12, 1.25), (0.7, 0.12, 1.25), (0, 0.12, 1.85)], (0, 1.6, 0), CT)
    kutu(g, -0.36, 0.36, 0.22, 0.25, 0.3, 1.05, CAM)
    for a, b, p, q in ((-0.44, -0.36, 0.22, 1.13), (0.36, 0.44, 0.22, 1.13), (-0.44, 0.44, 0.22, 0.3), (-0.44, 0.44, 1.05, 1.13), (-0.025, 0.025, 0.3, 1.05)):
        kutu(g, a, b, 0.19, 0.25, p, q, SILME, atla=())


@parca("ayrinti", "Dış merdiven (üst kata)")
def dis_merdiven(g):
    # hücrenin ön yüzü boyunca soldan sağa bir kat yükselir
    c = on()
    n = 12
    for i in range(n):
        u0 = 0.1 + (HUCRE - 0.9) * i / n
        c.kutu(g, u0, u0 + (HUCRE - 0.9) / n + 0.02, 0, 0.85, KAT * i / n, KAT * (i + 1) / n, TAS3 if i % 2 else TAS)
    c.kutu(g, HUCRE - 0.8, HUCRE, 0, 0.85, KAT - 0.2, KAT, TAS)                    # sahanlık
    c.kutu(g, HUCRE - 0.8, HUCRE - 0.6, 0.6, 0.85, 0.0, KAT - 0.2, TAS2)
    cubuk(g, c.p(0.1, 0.8, 0.95), c.p(HUCRE - 0.8, 0.8, KAT + 0.95), 0.05, DEMIR)
    cubuk(g, c.p(HUCRE - 0.8, 0.8, KAT + 0.95), c.p(HUCRE, 0.8, KAT + 0.95), 0.05, DEMIR)
    for i in range(0, n + 1, 3):
        uu = 0.1 + (HUCRE - 0.9) * i / n
        cubuk(g, c.p(uu, 0.8, KAT * i / n), c.p(uu, 0.8, KAT * i / n + 0.95), 0.04, DEMIR)
    cubuk(g, c.p(HUCRE - 0.02, 0.8, KAT), c.p(HUCRE - 0.02, 0.8, KAT + 0.95), 0.04, DEMIR)


@parca("ayrinti", "Geniş taş merdiven (bir hücre)")
def tas_merdiven(g):
    # hücreyi doldurur; önden (−Y) arkaya doğru bir kat (3 m) yükselir: taş kaidenin üstüne çıkar
    n = 10
    for i in range(n):
        y0 = -A + HUCRE * i / n
        kutu(g, -A + 0.18, A - 0.18, y0, A, KAT * i / n, KAT * (i + 1) / n, TAS3 if i % 2 else TAS)
    for sx in (-1, 1):
        x0, x1 = (A - 0.18, A) if sx > 0 else (-A, -A + 0.18)
        kutu(g, x0, x1, -A, A, 0.0, 0.55, TAS2)
        prizma(g, [(x0, -A, 0.55), (x0, A, 0.55), (x0, A, KAT + 0.55)], (x1 - x0, 0, 0), TAS2)
        kutu(g, x0 - 0.03, x1 + 0.03, -A - 0.03, -A + 0.3, 0.55, 0.8, TAS3, atla=())


@parca("ayrinti", "Fıçı")
def fici(g):
    for (r0, z0), (r1, z1) in (((0.3, 0.0), (0.36, 0.42)), ((0.36, 0.42), (0.3, 0.84))):
        dsil(g, 0, 0, z0, z1, r0, 10, AHSAP, r1=r1, kapak=(False, z1 > 0.5), kapak_mat=AHSAP2)
    for z in (0.12, 0.66):
        dsil(g, 0, 0, z, z + 0.05, 0.345, 10, DEMIR, kapak=(False, False))


@parca("ayrinti", "Paspas")
def paspas(g):
    kutu(g, -0.5, 0.5, -0.3, 0.3, 0.0, 0.03, PM("Paspas", "#b5754f"))
    kutu(g, -0.4, 0.4, -0.2, 0.2, 0.03, 0.036, PM("Paspas", "#d19a6c"))


@parca("ayrinti", "Saksı (çiçekli)")
def saksi(g):
    dsil(g, 0, 0, 0, 0.36, 0.2, 8, SAKSI, r1=0.27, kapak=(False, True), kapak_mat=AHSAP2)
    top(g, (0, 0, 0.62), 0.32, 0.32, 0.3, YAPRAK)
    for i in range(5):
        a = i * 1.26
        meyve(g, math.cos(a) * 0.2, math.sin(a) * 0.2, 0.74, 0.08, CICEK[i % len(CICEK)], n=5)


@parca("ayrinti", "Asma tabela")
def tabela(g):
    c = on()
    c.kutu(g, 1.36, 1.44, 0, 0.9, 2.6, 2.66, DEMIR)
    cubuk(g, c.p(1.4, 0.02, 2.25), c.p(1.4, 0.5, 2.62), 0.035, DEMIR)
    c.kutu(g, 1.37, 1.43, 0.25, 0.85, 1.95, 2.5, VR, arka=True)
    for s in (-1, 1):
        p = c.p(1.4 + s * 0.035, 0.55, 2.22)
        silindir(g, p, c.p(1.4 + s * 0.045, 0.55, 2.22), 0.16, 0.16, 8, SILME)


@parca("ayrinti", "Duvar feneri")
def fener(g):
    c = on()
    cubuk(g, c.p(1.4, 0.0, 2.25), c.p(1.4, 0.28, 2.25), 0.035, DEMIR)
    p = c.p(1.4, 0.28, 1.95)
    kutu(g, p[0] - 0.08, p[0] + 0.08, p[1] - 0.08, p[1] + 0.08, 1.95, 2.18, ISIK, atla=())
    kutu(g, p[0] - 0.11, p[0] + 0.11, p[1] - 0.11, p[1] + 0.11, 2.18, 2.22, DEMIR, atla=())


@parca("ayrinti", "Bank")
def bank(g):
    for sx in (-0.6, 0.6):
        kutu(g, sx - 0.04, sx + 0.04, -0.2, 0.2, 0, 0.42, DEMIR)
    kutu(g, -0.75, 0.75, -0.22, 0.2, 0.42, 0.48, AHSAP, atla=())
    kutu(g, -0.75, 0.75, 0.16, 0.22, 0.6, 0.9, AHSAP, atla=())


@parca("ayrinti", "Sarmaşık (duvarda)")
def sarmasik(g):
    c = on()
    rnd = random.Random(11)
    cubuk(g, c.p(0.3, 0.03, 0.0), c.p(0.42, 0.03, 1.6), 0.06, AHSAP2)
    for i in range(9):
        p = c.p(0.25 + rnd.uniform(0, 0.9), 0.06, 0.9 + i * 0.22 + rnd.uniform(-0.1, 0.1))
        top(g, p, 0.3, 0.12, 0.24, YAPRAK if i % 3 else PM("Yaprak", "#7aae6a"), rnd, 0.12)


# ---------------------------------------------------------------- kullanım türlerine özel cephe parçaları

@parca("zemin", "Çiçek kutusu (pencere altı)")
def cicek_kutusu_p(g):
    cicek_kutusu(g, on(), 0.75, 2.05, 0.82)


@parca("kamu", "Sütunlu cephe")
def sutunlu(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.95, 1.85, 0.9, 2.1)
    for uu in (0.25, HUCRE - 0.25):
        p = c.p(uu, 0.55, 0)
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 0.0, 0.2, TAS3)
        dsil(g, p[0], p[1], 0.2, 2.45, 0.15, 8, SILME, r1=0.13, kapak=(False, False))
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 2.45, 2.6, SILME, atla=())
    c.kutu(g, 0.0, HUCRE, 0, 0.8, 2.6, 2.95, SILME)
    c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.86, 2.95, 3.03, SILME2)
    c.kutu(g, 0.0, HUCRE, 0, 0.8, 0.0, 0.08, TAS)


@parca("kamu", "Sütunlu giriş (kapı + basamak)")
def kapi_sutunlu(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.8, 2.0, 0, 0.1, 0.0, 2.4, SILME)
    c.kutu(g, 0.92, 1.88, 0.02, 0.06, 0.25, 2.28, VR)
    c.kutu(g, 1.385, 1.415, 0.06, 0.075, 0.25, 2.28, SILME2)
    for uu in (1.1, 1.66):
        c.kutu(g, uu - 0.12, uu + 0.12, 0.06, 0.075, 1.3, 2.05, CAM)
    for uu in (0.25, HUCRE - 0.25):
        p = c.p(uu, 0.55, 0)
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 0.25, 0.42, TAS3)
        dsil(g, p[0], p[1], 0.42, 2.45, 0.15, 8, SILME, r1=0.13, kapak=(False, False))
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 2.45, 2.6, SILME, atla=())
    c.kutu(g, 0.0, HUCRE, 0, 0.8, 2.6, 2.95, SILME)
    c.prizma_uc(g, -0.05, HUCRE + 0.05, 0.1, 0.86, 2.95, 0.7, SILME2)
    for i in range(3):
        c.kutu(g, 0.0, HUCRE, 0, 0.8 + 0.3 * (2 - i), 0.085 * i, 0.085 * (i + 1), TAS3 if i % 2 else TAS)


@parca("kamu", "Cephe saati")
def saat_cephe(g):
    c = on()
    p = c.p(1.4, 0.0, 1.7)
    silindir(g, p, (p[0], p[1] - 0.1, p[2]), 0.8, 0.8, 12, VR)
    silindir(g, (p[0], p[1] - 0.1, p[2]), (p[0], p[1] - 0.13, p[2]), 0.66, 0.66, 12, SILME)
    c.kutu(g, 1.375, 1.425, 0.13, 0.15, 1.7, 2.2, DEMIR)
    c.kutu(g, 1.4, 1.75, 0.13, 0.15, 1.675, 1.725, DEMIR)
    for i in range(4):
        a = i * math.pi / 2
        q = c.p(1.4 + 0.55 * math.cos(a), 0.13, 1.7 + 0.55 * math.sin(a))
        kutu(g, q[0] - 0.04, q[0] + 0.04, q[1] - 0.015, q[1], q[2] - 0.04, q[2] + 0.04, DEMIR, atla=())


@parca("kamu", "Cephe artısı (hastane / eczane)")
def hac_cephe(g):
    c = on()
    c.kutu(g, 0.75, 2.05, 0, 0.08, 1.05, 2.35, SILME)
    c.kutu(g, 1.2, 1.6, 0.08, 0.13, 1.2, 2.2, VR)
    c.kutu(g, 0.9, 1.9, 0.08, 0.13, 1.5, 1.9, VR)


@parca("kamu", "Bayrak direği (çatıda)")
def bayrak(g):
    cubuk(g, (0, 0, -1.0), (0, 0, 3.6), 0.07, PM("Metal", "#c9ccd0"))
    meyve(g, 0, 0, 3.6, 0.09, PIRINC)
    kutu(g, 0.04, 1.25, -0.02, 0.02, 2.75, 3.5, VR, atla=())
    kutu(g, 0.04, 1.25, -0.025, 0.025, 3.02, 3.23, SILME, atla=())


@parca("sanayi", "Sac duvar (oluklu)")
def sac_duvar(g):
    c = on()
    panel(g, c, PM("Sac", "#b9c2c8"))
    for i in range(9):
        uu = 0.16 + i * 0.31
        c.kutu(g, uu - 0.05, uu + 0.05, 0, 0.035, 0.05, KAT - 0.05, PM("Sac", "#a3adb4"))


@parca("sanayi", "Açık kepenkli tamirhane ağzı")
def garaj_acik(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.25, HUCRE - 0.25, 0, 0.02, 0.0, 2.45, PM("Ic", "#5a5560"))
    c.kutu(g, 0.15, 0.27, 0, 0.1, 0.0, 2.55, SILME)
    c.kutu(g, HUCRE - 0.27, HUCRE - 0.15, 0, 0.1, 0.0, 2.55, SILME)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.14, 2.45, 2.62, PM("Metal", "#9aa3ab"))
    for i in range(4):
        c.kutu(g, 0.27, HUCRE - 0.27, 0.02, 0.07, 1.85 + i * 0.15, 1.97 + i * 0.15, VR if i % 2 else SILME2)
    c.kutu(g, 0.5, 1.3, 0.02, 0.5, 0.0, 0.5, PM("Metal", "#7d8590"))               # içeride tezgâh / kasa
    p = c.p(2.0, 0.3, 0)
    for k in range(3):
        silindir(g, (p[0], p[1], 0.12 + k * 0.22), (p[0], p[1], 0.3 + k * 0.22), 0.3, 0.3, 8, PM("Lastik", "#3d3b42"))


@parca("sanayi", "Sera camı")
def sera_cam(g):
    c = on()
    c.kutu(g, 0, HUCRE, -0.06, 0, 0.0, 0.45, TAS, arka=True)
    c.kutu(g, 0, HUCRE, -0.04, -0.02, 0.45, KAT, CAM, arka=True)
    for uu in (0.0, 0.9, 1.84, HUCRE - 0.06):
        c.kutu(g, uu, uu + 0.06, -0.06, 0.0, 0.45, KAT, SILME, arka=True)
    for zz in (1.7, KAT - 0.07):
        c.kutu(g, 0, HUCRE, -0.06, 0.0, zz, zz + 0.07, SILME, arka=True)


@parca("sanayi", "Fabrika bacası (çatıda)")
def baca_fabrika(g):
    tg = PM("Tugla", "#c98a72")
    dsil(g, 0, 0, -1.0, 6.0, 0.45, 8, tg, r1=0.32, kapak=(False, True), kapak_mat=DEMIR)
    for z, m in ((5.2, SILME), (5.55, PM("Tugla", "#c8553f")), (4.85, PM("Tugla", "#c8553f"))):
        dsil(g, 0, 0, z, z + 0.3, 0.38, 8, m, kapak=(True, True))


@parca("simge", "Büyük kemerli pencere")
def kemer_cam(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.4, 2.4, 0, 0.015, 0.35, 1.7, CAM)
    c.yarim_disk(g, 1.4, 1.7, 1.0, 0, 0.015, CAM, n=10)
    for uu in (0.28, 2.4):
        c.kutu(g, uu, uu + 0.12, 0, 0.1, 0.25, 1.7, SILME)
    c.kutu(g, 0.28, 2.52, 0, 0.1, 0.23, 0.35, SILME)
    n = 8
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        cubuk(g, c.p(1.4 + 1.06 * math.cos(a0), 0.05, 1.7 + 1.06 * math.sin(a0)), c.p(1.4 + 1.06 * math.cos(a1), 0.05, 1.7 + 1.06 * math.sin(a1)), 0.12, SILME, 0.1)
    c.kutu(g, 1.37, 1.43, 0.015, 0.06, 0.35, 2.7, SILME)
    c.kutu(g, 0.4, 2.4, 0.015, 0.06, 1.67, 1.73, SILME)
    for uu in (0.9, 1.9):
        c.kutu(g, uu - 0.025, uu + 0.025, 0.015, 0.05, 0.35, 1.7, SILME)


@parca("konut", "Cumba (bay window)")
def bay_window(g):
    c = on()
    panel(g, c)
    # üç yüzlü çıkma: ortada geniş, yanlarda eğik camlar
    pts = [c.p(0.45, 0, 0.5), c.p(0.9, 0.55, 0.5), c.p(1.9, 0.55, 0.5), c.p(2.35, 0, 0.5)]
    prizma(g, [(p[0], p[1], 0.0) for p in pts], (0, 0, 0.75), D)
    prizma(g, [(p[0], p[1], 0.75) for p in pts], (0, 0, 1.6), CAM)
    prizma(g, [(p[0], p[1], 2.35) for p in [c.p(0.38, 0, 0), c.p(0.86, 0.62, 0), c.p(1.94, 0.62, 0), c.p(2.42, 0, 0)]], (0, 0, 0.18), SILME)
    prizma(g, [(p[0], p[1], 0.68) for p in [c.p(0.38, 0, 0), c.p(0.86, 0.62, 0), c.p(1.94, 0.62, 0), c.p(2.42, 0, 0)]], (0, 0, 0.09), SILME)
    for a, b in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[3])):
        for q in (a, b):
            cubuk(g, (q[0], q[1], 0.77), (q[0], q[1], 2.35), 0.1, SILME)
    m = c.p(1.4, 0.56, 0)
    cubuk(g, (m[0], m[1], 0.77), (m[0], m[1], 2.35), 0.06, SILME)
    cubuk(g, c.p(0.92, 0.56, 1.6), c.p(1.88, 0.56, 1.6), 0.06, SILME)


@parca("konut", "Merdivenli kapı (korkuluklu)")
def kapi_merdivenli(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.82, 1.98, 0, 0.1, 0.5, 2.75, SILME)
    c.kutu(g, 0.95, 1.85, 0.02, 0.06, 0.5, 2.3, VR)
    c.kutu(g, 0.95, 1.85, 0.02, 0.04, 2.36, 2.65, CAM)
    c.kutu(g, 1.68, 1.75, 0.06, 0.11, 1.35, 1.45, PIRINC)
    c.kutu(g, 0.6, 2.2, 0, 0.8, 0.0, 0.5, TAS)
    for i in range(3):
        c.kutu(g, 0.7, 2.1, 0.8 + i * 0.28, 1.08 + i * 0.28, 0.0, 0.5 - (i + 1) * 0.125, TAS3 if i % 2 else TAS2)
    for uu in (0.63, 2.17):
        cubuk(g, c.p(uu, 0.05, 1.4), c.p(uu, 0.78, 1.4), 0.04, DEMIR)
        cubuk(g, c.p(uu, 0.78, 1.4), c.p(uu, 1.6, 0.9), 0.04, DEMIR)
        for oo, zz in ((0.78, 0.5), (1.6, 0.0)):
            cubuk(g, c.p(uu, oo, zz), c.p(uu, oo, zz + 0.9), 0.035, DEMIR)


@parca("cati", "Testere çatı dişi (sanayi)")
def cati_testere(g):
    cam = [(-A, A, 0.0), (A, A, 0.0), (A, A, 1.5), (-A, A, 1.5)]
    kati(g, [(-A, -A, 0.0), (A, -A, 0.0), (A, A, 0.0), (-A, A, 0.0), (-A, A, 1.5), (A, A, 1.5)],
         [[0, 1, 5, 4], [2, 3, 4, 5], [0, 3, 4], [1, 2, 5]], [CT, CAM, D, D])
    for i in range(1, 4):
        x = -A + HUCRE * i / 4
        cubuk(g, (x, A + 0.01, 0.05), (x, A + 0.01, 1.45), 0.05, SILME)


# ---------------------------------------------------------------- tabela simgeleri (bandın sol ucunda yuvarlak madalyon)

def _madalyon(g):
    c = on()
    p = c.p(1.4, 0.13, 2.54)
    silindir(g, p, (p[0], p[1] - 0.04, p[2]), 0.3, 0.3, 10, SILME)
    return c


def _simge(ad, aciklama):
    def sar(fn):
        def uret(g):
            fn(g, _madalyon(g))
        ekle("simge_" + ad, "simge", aciklama, uret)
        return fn
    return sar


@_simge("burger", "Simge: burger")
def _s_burger(g, c):
    c.kutu(g, 1.22, 1.58, 0.17, 0.2, 2.6, 2.7, PM("Simge", "#e0a04a"))
    c.kutu(g, 1.2, 1.6, 0.17, 0.21, 2.52, 2.59, PM("Simge", "#7a4a35"))
    c.kutu(g, 1.2, 1.6, 0.17, 0.2, 2.47, 2.515, PM("Simge", "#7fb86a"))
    c.kutu(g, 1.22, 1.58, 0.17, 0.2, 2.38, 2.46, PM("Simge", "#e0a04a"))


@_simge("pizza", "Simge: pizza dilimi")
def _s_pizza(g, c):
    c.prizma_uc(g, 1.2, 1.6, 0.17, 0.2, 2.72, -0.36, PM("Simge", "#f0c060"))
    c.kutu(g, 1.2, 1.6, 0.17, 0.21, 2.7, 2.75, PM("Simge", "#c98a4a"))
    for uu, zz in ((1.34, 2.62), (1.46, 2.56), (1.4, 2.48)):
        c.kutu(g, uu - 0.03, uu + 0.03, 0.2, 0.21, zz - 0.03, zz + 0.03, PM("Simge", "#c8453f"))


@_simge("fincan", "Simge: fincan")
def _s_fincan(g, c):
    c.kutu(g, 1.25, 1.52, 0.17, 0.2, 2.42, 2.62, VR)
    c.kutu(g, 1.52, 1.6, 0.17, 0.2, 2.5, 2.58, VR)
    c.kutu(g, 1.2, 1.57, 0.17, 0.2, 2.37, 2.4, VR)
    for uu in (1.32, 1.44):
        c.kutu(g, uu, uu + 0.03, 0.17, 0.2, 2.65, 2.73, PM("Simge", "#b5ada0"))


@_simge("balik", "Simge: balık")
def _s_balik(g, c):
    c.kutu(g, 1.25, 1.52, 0.17, 0.2, 2.48, 2.6, PM("Simge", "#5f8fb8"))
    c.prizma_uc(g, 1.5, 1.66, 0.17, 0.2, 2.54, 0.0001, PM("Simge", "#5f8fb8"))
    c.kutu(g, 1.52, 1.62, 0.17, 0.2, 2.45, 2.63, PM("Simge", "#5f8fb8"))
    c.kutu(g, 1.29, 1.32, 0.2, 0.21, 2.55, 2.58, DEMIR)


@_simge("hac", "Simge: artı (eczane / sağlık)")
def _s_hac(g, c):
    c.kutu(g, 1.34, 1.46, 0.17, 0.2, 2.36, 2.72, VR)
    c.kutu(g, 1.22, 1.58, 0.17, 0.2, 2.48, 2.6, VR)


@_simge("kitap", "Simge: kitap")
def _s_kitap(g, c):
    c.kutu(g, 1.2, 1.39, 0.17, 0.2, 2.42, 2.66, VR)
    c.kutu(g, 1.41, 1.6, 0.17, 0.2, 2.42, 2.66, VR)
    for zz in (2.5, 2.57):
        c.kutu(g, 1.23, 1.36, 0.2, 0.21, zz, zz + 0.02, SILME)
        c.kutu(g, 1.44, 1.57, 0.2, 0.21, zz, zz + 0.02, SILME)


@_simge("cicek", "Simge: çiçek")
def _s_cicek(g, c):
    c.kutu(g, 1.385, 1.415, 0.17, 0.2, 2.34, 2.56, PM("Simge", "#6fa968"))
    for du, dz in ((0, 0.09), (0.09, 0), (-0.09, 0), (0, -0.09)):
        c.kutu(g, 1.36 + du, 1.44 + du, 0.17, 0.2, 2.58 + dz, 2.66 + dz, PM("Simge", "#e8607a"))
    c.kutu(g, 1.37, 1.43, 0.2, 0.21, 2.59, 2.65, PM("Simge", "#f5c84a"))


@_simge("ekmek", "Simge: ekmek")
def _s_ekmek(g, c):
    c.kutu(g, 1.2, 1.6, 0.17, 0.2, 2.44, 2.62, PM("Simge", "#d9a05a"))
    c.kutu(g, 1.24, 1.56, 0.17, 0.2, 2.62, 2.67, PM("Simge", "#d9a05a"))
    for uu in (1.28, 1.39, 1.5):
        c.kutu(g, uu, uu + 0.03, 0.2, 0.21, 2.5, 2.62, PM("Simge", "#a8703a"))


@_simge("sepet", "Simge: alışveriş sepeti")
def _s_sepet(g, c):
    c.kutu(g, 1.22, 1.58, 0.17, 0.2, 2.42, 2.58, VR)
    c.kutu(g, 1.27, 1.3, 0.17, 0.2, 2.58, 2.7, VR)
    c.kutu(g, 1.5, 1.53, 0.17, 0.2, 2.58, 2.7, VR)
    c.kutu(g, 1.27, 1.53, 0.17, 0.2, 2.68, 2.71, VR)


@_simge("bardak", "Simge: bardak (pub)")
def _s_bardak(g, c):
    c.kutu(g, 1.27, 1.5, 0.17, 0.2, 2.38, 2.64, PM("Simge", "#e0a04a"))
    c.kutu(g, 1.25, 1.52, 0.17, 0.21, 2.64, 2.72, SILME2)
    c.kutu(g, 1.5, 1.58, 0.17, 0.2, 2.46, 2.6, PM("Simge", "#e0a04a"))


@_simge("et", "Simge: et (kasap)")
def _s_et(g, c):
    c.kutu(g, 1.22, 1.5, 0.17, 0.2, 2.44, 2.66, PM("Simge", "#c8453f"))
    c.kutu(g, 1.28, 1.44, 0.2, 0.21, 2.5, 2.6, PM("Simge", "#f0b0a8"))
    c.kutu(g, 1.5, 1.62, 0.17, 0.2, 2.52, 2.58, SILME2)


@_simge("yildiz", "Simge: yıldız (genel)")
def _s_yildiz(g, c):
    c.kutu(g, 1.3, 1.5, 0.17, 0.2, 2.44, 2.64, VR)
    p = c.p(1.4, 0.2, 2.54)
    dkare = 0.14
    obox(g, (p[0], p[1] - 0.005, p[2]), (dkare * 0.707, 0, dkare * 0.707), (0, 0.006, 0), (-dkare * 0.707, 0, dkare * 0.707), PM("Simge", "#f5c84a"))


# ---------------------------------------------------------------- piksel harfler (tabela yazısı; her harf bir parça)

HARF = {
    "A": ".###. #...# #...# ##### #...# #...# #...#", "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.", "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####", "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .###.", "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": "##### ..#.. ..#.. ..#.. ..#.. ..#.. #####", "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "K": "#...# #..#. #.#.. ##... #.#.. #..#. #...#", "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#", "N": "#...# ##..# #.#.# #..## #...# #...# #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.", "P": "####. #...# #...# ####. #.... #.... #....",
    "Q": ".###. #...# #...# #...# #.#.# #..#. .##.#", "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.", "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.", "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# ##.## #...#", "X": "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..", "Z": "##### ....# ...#. ..#.. .#... #.... #####",
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.", "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ...#. ..#.. .#... #####", "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.", "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.", "7": "##### ....# ...#. ..#.. ..#.. ..#.. ..#..",
    "8": ".###. #...# #...# .###. #...# #...# .###.", "9": ".###. #...# #...# .#### ....# ....# .###.",
    "&": ".##.. #..#. #.#.. .#... #.#.# #..#. .##.#", "'": "..#.. ..#.. ..... ..... ..... ..... .....",
    "-": "..... ..... ..... .###. ..... ..... .....", "/": "....# ....# ...#. ..#.. .#... #.... #....",
    ".": "..... ..... ..... ..... ..... ..... ..#..",
}
HARF_OZEL = {"&": "ve", "'": "kesme", "-": "tire", "/": "bolu", ".": "nokta"}


def harf_adi(ch, sans=False):
    """Karakterin parça adı (boşluk ve bilinmeyenler için None). Scripts/World/Atolye/AtolyeKurucu.cs'teki HarfAdi ile aynı.
    sans: düz harf takımı ("harfs_", u355)."""
    on = "harfs_" if sans else "harf_"
    ch = ch.upper()
    if ch in HARF_OZEL:
        return on + HARF_OZEL[ch]
    if ch in HARF:
        return on + ch.lower()
    return None


def _harf_uret(sekil):
    def uret(g):
        # yerel: x 0…5, z 0…7 (piksel = 1 birim), y 0 (duvar) … −1 (dışarı); birleştirici piksel boyuna ölçekler
        for r, satir in enumerate(sekil.split(" ")):
            i = 0
            while i < 5:
                if satir[i] != "#":
                    i += 1
                    continue
                j = i
                while j < 5 and satir[j] == "#":
                    j += 1
                kutu(g, i, j, -1.0, 0.0, 6 - r, 7 - r, YAZI, atla=("yp",))
                i = j
    return uret


# ---- u344 (T4, Erman: "dükkân adlarının tabela tasarımları kötü"): harfler gerçek yazı tipinden (Gelasio Bold, OFL; Georgia
# metrikli klasik tabela serifi). Parça adları ve kutusu aynı (x 0…5, z 0…7, y 0…−1; birleştirici piksel boyuna ölçekler), bu yüzden
# tabela yerleşimi (Python ve C#) değişmedi. Glif ana hatları fontTools ile okunur, eğriler düzleştirilir, delikli çokgen kulak kesme
# ile üçgenlenir, yüz + yan duvarlar olarak 1 birim kabartılır. Yazı tipi yoksa eski piksel harfler.
HARF_FONT = os.environ.get("KURYE_HARF_FONT", "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf")


HARF_FONT_SANS = os.environ.get("KURYE_HARF_FONT_SANS", "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf")


def _font_glifleri(yol=None):
    yol = yol or HARF_FONT
    try:
        from fontTools.ttLib import TTFont
        from fontTools.pens.recordingPen import RecordingPen
        try:
            from fontTools.varLib import instancer
        except Exception:
            instancer = None
    except Exception:
        return None
    if not os.path.isfile(yol):
        return None
    f = TTFont(yol)
    if instancer is not None and "fvar" in f:
        f = instancer.instantiateVariableFont(f, {"wght": 700})
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    cap = getattr(f["OS/2"], "sCapHeight", 0) or 700
    sonuc = {}
    for ch in list(HARF.keys()):
        gad = cmap.get(ord(ch))
        if gad is None:
            continue
        pen = RecordingPen()
        gs[gad].draw(pen)
        konturlar, cur = [], []
        for op, args in pen.value:
            if op == "moveTo":
                cur = [args[0]]
            elif op == "lineTo":
                cur.append(args[0])
            elif op == "qCurveTo":
                pts = list(args)
                p0 = cur[-1]
                # TrueType ikinci derece: ardışık kontrol noktaları arasında örtük noktalar
                ctrl = pts[:-1]
                son = pts[-1]
                segs = []
                for i in range(len(ctrl)):
                    c = ctrl[i]
                    e = son if i == len(ctrl) - 1 else ((ctrl[i][0] + ctrl[i + 1][0]) / 2, (ctrl[i][1] + ctrl[i + 1][1]) / 2)
                    segs.append((c, e))
                for (c, e) in segs:
                    for k in range(1, 5):
                        t = k / 4.0
                        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * e[0]
                        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * e[1]
                        cur.append((x, y))
                    p0 = e
            elif op == "curveTo":
                p0 = cur[-1]
                c1, c2, e = args
                for k in range(1, 6):
                    t = k / 5.0
                    mt = 1 - t
                    cur.append((mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * e[0],
                                mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * e[1]))
            elif op in ("closePath", "endPath"):
                if len(cur) >= 3:
                    if cur[0] == cur[-1]:
                        cur = cur[:-1]
                    konturlar.append(cur)
                cur = []
        if konturlar:
            sonuc[ch] = (konturlar, cap)
    return sonuc


def _alan(k):
    return sum(k[i][0] * k[(i + 1) % len(k)][1] - k[(i + 1) % len(k)][0] * k[i][1] for i in range(len(k))) / 2.0


def _icinde(p, k):
    x, y = p
    ic = False
    for i in range(len(k)):
        x0, y0 = k[i]
        x1, y1 = k[(i + 1) % len(k)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            ic = not ic
    return ic


def _kopru(dis, delik):
    """Deliği dış konturla kesişmeyen bir köprüyle birleştirir (earcut yaklaşımı: deliğin en sağ noktası ile ondan sağdaki en yakın
    görünür dış köşe)."""
    hi = max(range(len(delik)), key=lambda i: delik[i][0])
    h = delik[hi]
    def kesisir(a, b, c, d):
        def yon(p, q, r):
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        d1, d2, d3, d4 = yon(c, d, a), yon(c, d, b), yon(a, b, c), yon(a, b, d)
        return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0))
    aday = sorted(range(len(dis)), key=lambda i: (dis[i][0] - h[0]) ** 2 + (dis[i][1] - h[1]) ** 2)
    sec = aday[0]
    for i in aday:
        p = dis[i]
        ok = True
        for j in range(len(dis)):
            a, b = dis[j], dis[(j + 1) % len(dis)]
            if j == i or (j + 1) % len(dis) == i:
                continue
            if kesisir(h, p, a, b):
                ok = False
                break
        if ok:
            for j in range(len(delik)):
                a, b = delik[j], delik[(j + 1) % len(delik)]
                if j == hi or (j + 1) % len(delik) == hi:
                    continue
                if kesisir(h, p, a, b):
                    ok = False
                    break
        if ok:
            sec = i
            break
    dl = delik[hi:] + delik[:hi] + [delik[hi]]
    return dis[:sec + 1] + dl + [dis[sec]] + dis[sec + 1:]


def _kulak_kes(pol):
    """Basit çokgeni (saat yönünün tersi) üçgenler: kulak kesme."""
    n = len(pol)
    idx = list(range(n))
    tri = []
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    say = 0
    while len(idx) > 3 and say < 20000:
        say += 1
        bulundu = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pol[i0], pol[i1], pol[i2]
            if cross(a, b, c) <= 1e-9:
                continue
            ic = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = pol[j]
                if p == a or p == b or p == c:
                    continue
                if cross(a, b, p) >= 0 and cross(b, c, p) >= 0 and cross(c, a, p) >= 0:
                    ic = True
                    break
            if ic:
                continue
            tri.append((i0, i1, i2))
            del idx[k]
            bulundu = True
            break
        if not bulundu:
            break
    if len(idx) == 3:
        tri.append(tuple(idx))
    return tri


_GLIFLER = {}            # yazı tipi yolu → glifler

# Harflerin yazı tipindeki genişliği (büyük harf yüksekliği 7 birim; Gelasio Bold'dan ölçüldü). Tabela dizgisi orantılı: her harf
# kendi genişliği + HARF_ARA kadar ilerler, boşluk HARF_BOSLUK. AtolyeKurucu.cs'teki HarfAdim ile aynı.
HARF_ADIM = {'&': 7.73, "'": 1.37, '-': 2.88, '.': 1.91, '/': 3.62, '0': 6.07, '1': 3.82, '2': 5.26, '3': 5.58, '4': 5.89,
             '5': 5.37, '6': 5.61, '7': 5.01, '8': 5.74, '9': 5.61, 'A': 7.77, 'B': 6.78, 'C': 6.32, 'D': 7.6, 'E': 6.45,
             'F': 5.94, 'G': 7.48, 'H': 8.27, 'I': 3.51, 'J': 5.63, 'K': 7.6, 'L': 6.26, 'M': 9.7, 'N': 8.23, 'O': 7.35,
             'P': 6.31, 'Q': 7.35, 'R': 7.21, 'S': 5.45, 'T': 6.64, 'U': 7.79, 'V': 8.12, 'W': 10.0, 'X': 8.03, 'Y': 7.73,
             'Z': 6.25}
HARF_ARA = 0.9
HARF_BOSLUK = 2.6


# u355 (E1): market, süpermarket, fast food, benzinlik: düz harf (Montserrat Bold, OFL); parçalar "harfs_*". C#: HarfAdimSans.
HARF_ADIM_SANS = {'&': 6.7, "'": 1.33, '-': 2.83, '.': 1.95, '/': 4.69, '0': 6.0, '1': 3.02, '2': 5.61, '3': 5.57, '4': 6.49,
                  '5': 5.57, '6': 5.78, '7': 5.61, '8': 5.89, '9': 5.78, 'A': 7.85, 'B': 6.42, 'C': 6.68, 'D': 7.04, 'E': 5.42,
                  'F': 5.29, 'G': 6.77, 'H': 6.42, 'I': 1.62, 'J': 4.81, 'K': 6.68, 'L': 5.13, 'M': 7.89, 'N': 6.42, 'O': 7.65,
                  'P': 6.07, 'Q': 8.01, 'R': 6.2, 'S': 5.82, 'T': 6.1, 'U': 6.34, 'V': 7.65, 'W': 10.0, 'X': 7.07, 'Y': 7.05,
                  'Z': 6.12}


def harf_adim(ch, sans=False):
    return (HARF_ADIM_SANS if sans else HARF_ADIM).get(ch.upper(), HARF_BOSLUK)


def satir_genislik(m, sans=False):
    return sum(harf_adim(ch, sans) + HARF_ARA for ch in m) - HARF_ARA


def tabela_dizgi(metin, gen, sans=False):
    """Bant tabela yazısının satırları: [(satır, piksel boyu, satır ortası z)]. AtolyeKurucu.cs: TabelaDizgi."""
    px = min(0.038, gen / max(satir_genislik(metin, sans), 1.0))
    if px >= 0.024 or " " not in metin:
        return [(metin, px, 2.54)]
    orta = len(metin) / 2.0
    bol = min((i for i, ch in enumerate(metin) if ch == " "), key=lambda i: (abs(i - orta), i))
    a, b = metin[:bol], metin[bol + 1:]
    px = min(0.024, gen / max(satir_genislik(a, sans), satir_genislik(b, sans), 1.0))
    return [(a, px, 2.655), (b, px, 2.425)]


def _font_harf_uret(ch, yedek, yol=None, mat=None):
    yol = yol or HARF_FONT
    mat = mat or YAZI

    def uret(g):
        if yol not in _GLIFLER:
            try:
                _GLIFLER[yol] = _font_glifleri(yol) or {}
            except Exception as e:
                print("UYARI harf yazi tipi okunamadi:", e)
                _GLIFLER[yol] = {}
        veri = _GLIFLER[yol].get(ch)
        if not veri:
            return yedek(g)
        konturlar, cap = veri
        s = 7.0 / cap
        xs = [p[0] for k in konturlar for p in k]
        x0, x1 = min(xs), max(xs)
        gen = (x1 - x0) * s
        sx = min(1.0, 10.0 / max(gen, 1e-6))
        ox = 0.0                                          # sol kenar 0'da; genişlik HARF_ADIM'da (orantılı aralık)
        def d(p):
            return ((p[0] - x0) * s * sx + ox, p[1] * s)
        kk = [[d(p) for p in k] for k in konturlar]
        dislar = [k for k in kk if _alan(k) < 0]       # TrueType: dış konturlar saat yönünde
        delikler = [k for k in kk if _alan(k) >= 0]
        if not dislar:
            dislar, delikler = delikler, []
        for dis in dislar:
            dis = dis[::-1]                              # saat yönünün tersine
            icdekiler = [h for h in delikler if _icinde(h[0], dis)]
            pol = dis
            for h in sorted(icdekiler, key=lambda h: -max(p[0] for p in h)):
                pol = _kopru(pol, h[::-1])               # delik saat yönünde
            for (i0, i1, i2) in _kulak_kes(pol):
                a, b, c = pol[i0], pol[i1], pol[i2]
                g.yuz([(a[0], -1.0, a[1]), (c[0], -1.0, c[1]), (b[0], -1.0, b[1])], mat)       # ön yüz (−y'ye bakar)
        for k in kk:                                      # yan duvarlar
            for i in range(len(k)):
                a, b = k[i], k[(i + 1) % len(k)]
                g.yuz([(a[0], 0.0, a[1]), (b[0], 0.0, b[1]), (b[0], -1.0, b[1]), (a[0], -1.0, a[1])], mat)
    return uret


for _ch, _sekil in HARF.items():
    ekle(harf_adi(_ch), "harf", "Harf: " + _ch, _font_harf_uret(_ch, _harf_uret(_sekil)))
    ekle(harf_adi(_ch, True), "harf", "Harf (düz): " + _ch, _font_harf_uret(_ch, _harf_uret(_sekil), HARF_FONT_SANS))
# u358 (E2): camda yaldız yazı için yaldız serif harfler ("harfy_*"; yalnız türlerin camYazi sözcüklerinde geçenler, kütüphane şişmesin).
# Birleştirici parça yoksa harfi atlar (Python ve C# aynı).
YALDIZ = PM("Pirinc", "#c9a44a")
for _ch in "ABCDEFHIKLMNOPRSTWY":
    ekle("harfy_" + _ch.lower(), "harf", "Yaldız harf (camda): " + _ch, _font_harf_uret(_ch, _harf_uret(HARF[_ch]), None, YALDIZ))
    PARCA_HAFIF["harfy_" + _ch.lower()] = lambda g: None        # uzak görünümde harf yok (kütüphanede yer kaplamasın)


# ---------------------------------------------------------------- çevre: dükkân önü ve sokak dekorları (kök: tabanın ortası)

def _cevre(aciklama, hedef=""):
    return parca("cevre", aciklama, hedef)


for _ad in ("fici", "saksi", "bank", "paspas"):
    PARCA_BILGI[_ad] = ("cevre", PARCA_BILGI[_ad][1], {"bank": "donati:bank", "saksi": "donati:saksi"}.get(_ad, ""))


@_cevre("Kafe masası ve iki sandalye")
def masa(g):
    dsil(g, 0, 0, 0, 0.72, 0.05, 6, DEMIR, kapak=(False, False))
    dsil(g, 0, 0, 0.72, 0.77, 0.45, 10, SILME, kapak=(True, True))
    for s in (-1, 1):
        kutu(g, s * 0.75 - 0.2, s * 0.75 + 0.2, -0.2, 0.2, 0.4, 0.46, AHSAP, atla=())
        kutu(g, s * 0.93 - 0.03, s * 0.93 + 0.03, -0.2, 0.2, 0.46, 0.92, AHSAP, atla=())
        for dx in (-0.16, 0.16):
            for dy in (-0.16, 0.16):
                cubuk(g, (s * 0.75 + dx, dy, 0), (s * 0.75 + dx, dy, 0.4), 0.04, DEMIR)
    dsil(g, 0.1, 0.05, 0.77, 0.9, 0.05, 6, PM("Cicek", "#f5c84a"), kapak=(False, True))


@_cevre("Menü panosu (A tabela)")
def menu_panosu(g):
    for s in (-1, 1):
        obox(g, (0, s * 0.14, 0.5), (0.3, 0, 0), (0, s * 0.012, 0.004), (0, -s * 0.14, 0.5), AHSAP2)
        obox(g, (0, s * 0.165, 0.52), (0.24, 0, 0), (0, s * 0.004, 0.001), (0, -s * 0.1, 0.38), PM("Tahta", "#4a5a52"))
        for i in range(3):
            obox(g, (0, s * (0.2 - i * 0.035), 0.72 - i * 0.14), (0.16 - 0.03 * (i % 2), 0, 0), (0, s * 0.004, 0), (0, 0, 0.025), YAZI)


@_cevre("Alışveriş arabası yeri")
def araba_yeri(g):
    mt = PM("Metal", "#c9ccd0")
    for s in (-0.55, 0.55):
        cubuk(g, (s, -0.5, 0), (s, -0.5, 1.0), 0.05, mt)
        cubuk(g, (s, 0.5, 0), (s, 0.5, 1.0), 0.05, mt)
        cubuk(g, (s, -0.5, 1.0), (s, 0.5, 1.0), 0.05, mt)
    for i in range(3):
        y = -0.3 + i * 0.3
        kutu(g, -0.35, 0.35, y - 0.2, y + 0.2, 0.35, 0.8, mt, atla=("zp",))
        kutu(g, -0.33, 0.33, y - 0.18, y + 0.18, 0.5, 0.52, VR, atla=())
        for sx in (-0.28, 0.28):
            dsil(g, sx, y, 0.0, 0.1, 0.06, 5, DEMIR)
            cubuk(g, (sx, y, 0.1), (sx, y, 0.35), 0.03, mt)


@_cevre("Kasalar (meyve / sebze)")
def kasalar(g):
    renk = ("#d8402f", "#f08a2a", "#8ab84a", "#f2d04a")
    for i, (x, y, z) in enumerate(((-0.45, 0, 0), (0.45, 0, 0), (0, 0.02, 0.3), (-0.5, -0.62, 0))):
        kutu(g, x - 0.4, x + 0.4, y - 0.28, y + 0.28, z, z + 0.28, AHSAP if i % 2 else PM("Ahsap", "#b08a62"))
        kutu(g, x - 0.34, x + 0.34, y - 0.22, y + 0.22, z + 0.28, z + 0.3, PM("Dolgu", "#5d4336"), atla=())
        for a in range(3):
            for b in range(2):
                meyve(g, x - 0.22 + a * 0.22, y - 0.1 + b * 0.2, z + 0.29, 0.1, PM("Meyve", renk[i]))


@_cevre("Çiçek kovaları (çiçekçi)")
def cicek_kovalari(g):
    for i, (x, y) in enumerate(((-0.6, 0), (0, 0.1), (0.6, 0), (-0.3, -0.5), (0.35, -0.5))):
        dsil(g, x, y, 0, 0.38, 0.16, 7, PM("Metal", "#9aa3ab"), r1=0.2, kapak=(False, True), kapak_mat=YAPRAK)
        for k in range(4):
            a = k * 1.6 + i
            meyve(g, x + math.cos(a) * 0.1, y + math.sin(a) * 0.1, 0.42 + (k % 2) * 0.08, 0.09, CICEK[(i + k) % len(CICEK)], n=5)


@_cevre("Ahşap çit (bir hücre)", "donati:cit_ahsap")
def cit_ahsap(g):
    for i in range(8):
        x = -A + 0.18 + i * 0.35
        kutu(g, x - 0.06, x + 0.06, -0.03, 0.03, 0.0, 0.95, SILME)
        prizma(g, [(x - 0.06, -0.03, 0.95), (x + 0.06, -0.03, 0.95), (x, -0.03, 1.07)], (0, 0.06, 0), SILME)
    for z in (0.3, 0.7):
        kutu(g, -A, A, 0.03, 0.07, z, z + 0.09, SILME2, atla=())


@_cevre("Alçak taş duvar (bir hücre)")
def tas_duvar_alcak(g):
    kutu(g, -A, A, -0.2, 0.2, 0.0, 0.7, TAS)
    kutu(g, -A - 0.02, A + 0.02, -0.24, 0.24, 0.7, 0.8, TAS3, atla=())
    rnd = random.Random(4)
    for _ in range(5):
        x = rnd.uniform(-A + 0.1, A - 0.6)
        z = rnd.uniform(0.08, 0.4)
        kutu(g, x, x + rnd.uniform(0.35, 0.5), -0.215, 0.215, z, z + 0.22, TAS2, atla=())


@_cevre("Çit bitkisi (budanmış, bir hücre)")
def cit_bitki(g):
    kutu(g, -A, A, -0.3, 0.3, 0.0, 1.0, YP)
    kutu(g, -A + 0.05, A - 0.05, -0.25, 0.25, 1.0, 1.08, YP2, atla=())


@_cevre("Çiçek tarhı", "donati:cicek_havuzu")
def cicek_tarhi(g):
    kutu(g, -1.0, 1.0, -0.5, 0.5, 0.0, 0.16, TAS3)
    kutu(g, -0.9, 0.9, -0.4, 0.4, 0.16, 0.2, PM("Toprak", "#8a6a55"), atla=())
    rnd = random.Random(8)
    for i in range(14):
        x, y = rnd.uniform(-0.8, 0.8), rnd.uniform(-0.32, 0.32)
        meyve(g, x, y, 0.2, 0.11, YAPRAK)
        meyve(g, x, y, 0.28, 0.07, CICEK[i % len(CICEK)], n=5)


# ---- arsa zemini (v10): bina tasarımlarında boş hücrelere konur, arsa çıplak kalmasın (bir hücre: 2,8 × 2,8 m)
# "_Iz" etiketi: kalem konturu almaz (arsa zemini hücre hücre çizgi ızgarasına dönmesin)
ARSA_CIM = PM("Cim_Iz", "#8cc46a")      # u124: soluk pastel yerine canlı bahçe çimi (kışın da yeşil kalsın)
ARSA_CIM2 = PM("Cim_Iz", "#97c977")
ARSA_TAS = PM("Meydan_Iz", "#ddd2bf")
ARSA_TAS2 = PM("Meydan_Iz", "#cfc3ae")


@_cevre("Arsa zemini: çim (bir hücre)")
def arsa_cim(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.04, ARSA_CIM)
    for i, (x, y, r) in enumerate(((-0.7, 0.5, 0.35), (0.6, -0.4, 0.28), (0.1, 0.9, 0.22))):
        kutu(g, x - r, x + r, y - r * 0.6, y + r * 0.6, 0.04, 0.05, ARSA_CIM2, atla=())


@_cevre("Arsa zemini: taş avlu (bir hücre)")
def arsa_avlu(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.05, ARSA_TAS)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                kutu(g, -e + i * e / 2 + 0.03, -e + (i + 1) * e / 2 - 0.03, -e + j * e / 2 + 0.03, -e + (j + 1) * e / 2 - 0.03, 0.05, 0.06, ARSA_TAS2, atla=())


@_cevre("Arsa zemini: çimli bahçe, kenarında çiçek tarhı (bir hücre)")
def arsa_bahce(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.04, ARSA_CIM)
    kutu(g, -e, e, e - 0.35, e, 0.04, 0.14, PM("Toprak", "#9b7a5c"))
    for i in range(6):
        meyve(g, -e + 0.25 + i * 0.47, e - 0.17, 0.2, 0.12, CICEK[i % len(CICEK)], n=5)


# ---------------------------------------------------------------- eksik sokak donatıları (v10: şehir yalnız atölye modelleriyle)

_GRI = PM("Metal", "#7d8590")
_YESIL_M = PM("Metal", "#4f7a5f")


@_cevre("Reklam panosu (iki ayaklı)", "donati:reklam_panosu")
def reklam_panosu(g):
    for sx in (-0.9, 0.9):
        cubuk(g, (sx, 0, 0), (sx, 0, 1.2), 0.07, _GRI)
    kutu(g, -1.2, 1.2, -0.08, 0.08, 1.2, 2.7, PM("Ahsap", "#5d4336"))
    kutu(g, -1.1, 1.1, -0.1, -0.08, 1.3, 2.6, PM("Afis", "#f5c84a"), atla=())
    kutu(g, -1.0, 0.1, -0.11, -0.1, 1.45, 2.4, PM("Afis", "#e8607a"), atla=())
    kutu(g, 0.2, 1.0, -0.11, -0.1, 1.9, 2.45, PM("Afis", "#5f8fb8"), atla=())


@_cevre("Büfe / gazete kulübesi", "donati:bufe")
def bufe(g):
    kutu(g, -0.9, 0.9, -0.7, 0.7, 0.0, 2.2, PM("Ahsap", "#2f6048"))
    kutu(g, -0.75, 0.75, -0.71, -0.69, 0.95, 1.8, VIT, atla=())
    kutu(g, -1.0, 1.0, -0.95, 0.8, 2.2, 2.32, PM("Tente", "#c8553f"))
    kutu(g, -0.8, 0.8, -0.95, -0.7, 0.9, 0.98, SILME)
    kutu(g, -0.6, 0.6, -0.72, -0.7, 1.9, 2.15, PM("Afis", "#fff6dc"), atla=())


@_cevre("Yangın musluğu", "donati:yangin_musluk")
def yangin_musluk(g):
    kr = PM("Kirmizi", "#c8413a")
    dsil(g, 0, 0, 0, 0.08, 0.16, 8, kr)
    dsil(g, 0, 0, 0.08, 0.62, 0.11, 8, kr)
    top(g, (0, 0, 0.66), 0.12, 0.12, 0.08, kr)
    for s in (-1, 1):
        cubuk(g, (0, 0, 0.45), (0.17 * s, 0, 0.45), 0.05, kr)


@_cevre("Trafo kutusu", "donati:trafo")
def trafo(g):
    kutu(g, -0.55, 0.55, -0.3, 0.3, 0.0, 1.25, _YESIL_M)
    kutu(g, -0.6, 0.6, -0.35, 0.35, 1.25, 1.31, _GRI, atla=())
    kutu(g, -0.45, -0.02, -0.31, -0.3, 0.1, 1.1, PM("Metal", "#5d8a6c"), atla=())
    kutu(g, 0.02, 0.45, -0.31, -0.3, 0.1, 1.1, PM("Metal", "#5d8a6c"), atla=())
    kutu(g, -0.1, 0.1, -0.32, -0.31, 0.95, 1.05, PM("Afis", "#f5c84a"), atla=())


@_cevre("Geri dönüşüm kumbaraları", "donati:geri_donusum")
def geri_donusum(g):
    for i, h in enumerate(("#3f7d4a", "#3f5f8a", "#d9a441")):
        x = -0.75 + i * 0.75
        kutu(g, x - 0.33, x + 0.33, -0.33, 0.33, 0.0, 1.25, PM("Metal", h))
        dsil(g, x, 0, 1.25, 1.45, 0.28, 8, PM("Metal", h), r1=0.12, kapak=(False, True))
        kutu(g, x - 0.12, x + 0.12, -0.34, -0.33, 0.95, 1.05, DEMIR, atla=())


@_cevre("Elektrikli araç şarj istasyonu", "donati:sarj")
def sarj(g):
    kutu(g, -0.22, 0.22, -0.15, 0.15, 0.0, 1.5, PM("Metal", "#e8ecef"))
    kutu(g, -0.18, 0.18, -0.16, -0.15, 0.9, 1.3, PM("Afis", "#3fa86a"), atla=())
    kutu(g, -0.24, 0.24, -0.17, 0.17, 1.5, 1.58, _GRI, atla=())
    cubuk(g, (0.22, -0.1, 0.9), (0.5, -0.3, 0.1), 0.03, DEMIR)


@_cevre("Trafik lambası", "donati:trafik_lambasi")
def trafik_lambasi(g):
    dsil(g, 0, 0, 0, 3.0, 0.07, 6, DEMIR_S)
    kutu(g, -0.16, 0.16, -0.18, 0.06, 2.0, 2.95, DEMIR_S)
    for i, h in enumerate(("#e0453a", "#f2b23a", "#4fb36a")):
        z = 2.8 - i * 0.3
        dsil(g, 0, -0.19, z - 0.1, z + 0.1, 0.09, 8, PM("Isik", h))


@_cevre("Saman balyası", "donati:saman_balyasi")
def saman_balyasi(g):
    silindir(g, (-0.6, 0, 0.6), (0.6, 0, 0.6), 0.6, 0.6, 10, PM("Saman", "#e3c26a"))
    for x in (-0.3, 0.3):
        silindir(g, (x - 0.02, 0, 0.6), (x + 0.02, 0, 0.6), 0.61, 0.61, 10, PM("Saman", "#c9a24f"))


@_cevre("Modern sokak lambası", "donati:lamba_modern")
def lamba_modern(g):
    dsil(g, 0, 0, 0, 4.2, 0.07, 6, _GRI, r1=0.05)
    cubuk(g, (0, 0, 4.15), (0.8, 0, 4.25), 0.05, _GRI)
    kutu(g, 0.55, 1.05, -0.13, 0.13, 4.12, 4.28, _GRI)
    kutu(g, 0.6, 1.0, -0.1, 0.1, 4.08, 4.12, ISIK_SOKAK, atla=())


def _levha(g, sekil, renk, yazi=None):
    dsil(g, 0, 0, 0, 2.2, 0.04, 6, _GRI)
    if sekil == "daire":
        dsil(g, 0, -0.06, 1.85, 1.87, 0.32, 12, renk)
        silindir(g, (0, -0.05, 2.15), (0, -0.07, 2.15), 0.3, 0.3, 12, renk)
    elif sekil == "ucgen":
        cokgen(g, C((-0.32, -0.05), (1, 0), (0, -1), 0.64), [(0, 1.8), (0.64, 1.8), (0.32, 2.35)], renk, 0.02)
    else:
        kutu(g, -0.3, 0.3, -0.07, -0.04, 1.8, 2.4, renk)
    if yazi:
        kutu(g, -0.15, 0.15, -0.09, -0.07, 1.98, 2.22, yazi, atla=())


@_cevre("Trafik işareti: dur", "donati:isaret_dur")
def isaret_dur(g):
    _levha(g, "daire", PM("Levha", "#c8413a"), PM("Levha", "#fbf7ee"))


@_cevre("Trafik işareti: yol ver", "donati:isaret_yol_ver")
def isaret_yol_ver(g):
    _levha(g, "ucgen", PM("Levha", "#fbf7ee"))


@_cevre("Trafik işareti: yaya geçidi", "donati:isaret_yaya")
def isaret_yaya(g):
    _levha(g, "kare", PM("Levha", "#3f6fb0"), PM("Levha", "#fbf7ee"))


@_cevre("Trafik işareti: park yeri", "donati:isaret_park")
def isaret_park(g):
    _levha(g, "kare", PM("Levha", "#3f6fb0"), PM("Levha", "#fbf7ee"))


@_cevre("Elektrik direği (ahşap)", "donati:elektrik_diregi")
def elektrik_diregi(g):
    dsil(g, 0, 0, 0, 7.0, 0.13, 6, PM("Ahsap", "#7a5a44"), r1=0.1)
    kutu(g, -0.9, 0.9, -0.06, 0.06, 6.4, 6.55, PM("Ahsap", "#6a4d3a"))
    for x in (-0.75, 0.0, 0.75):
        dsil(g, x, 0, 6.55, 6.72, 0.05, 6, PM("Seramik", "#e8e4dc"))


@_cevre("Arsa zemini: gölet (bir hücre)")
def arsa_gol(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.02, ARSA_TAS)
    kutu(g, -e + 0.25, e - 0.25, -e + 0.25, e - 0.25, 0.02, 0.06, PM("Su", "#8fc3dd"))
    for a, b, c, d in ((-e, e, -e, -e + 0.25), (-e, e, e - 0.25, e), (-e, -e + 0.25, -e, e), (e - 0.25, e, -e, e)):
        kutu(g, a, b, c, d, 0.02, 0.12, ARSA_TAS2)        # taş kenar


@_cevre("Sebze bahçesi")
def sebze_bahcesi(g):
    kutu(g, -1.3, 1.3, -0.9, 0.9, 0.0, 0.1, PM("Toprak", "#8a6a55"))
    for i in range(4):
        y = -0.66 + i * 0.44
        kutu(g, -1.2, 1.2, y - 0.13, y + 0.13, 0.1, 0.17, PM("Toprak", "#7a5a48"), atla=())
        for k in range(7):
            x = -1.05 + k * 0.35
            if i % 2:
                meyve(g, x, y, 0.17, 0.13, PM("Yaprak", "#7fb86a"))
            else:
                meyve(g, x, y, 0.17, 0.09, PM("Yaprak", "#6fa968"), n=5, rz=0.3)
                if k % 2:
                    meyve(g, x + 0.05, y, 0.3, 0.05, PM("Meyve", "#d8402f"), n=5)
    for sx in (-1.3, 1.3):
        for sy in (-0.9, 0.9):
            cubuk(g, (sx, sy, 0), (sx, sy, 0.5), 0.07, AHSAP)


@_cevre("Sokak lambası", "donati:lamba_klasik")
def sokak_lambasi(g):
    dsil(g, 0, 0, 0, 0.3, 0.14, 6, DEMIR, r1=0.08)
    dsil(g, 0, 0, 0.3, 3.3, 0.05, 6, DEMIR, kapak=(False, False))
    cubuk(g, (0, 0, 3.25), (0.45, 0, 3.25), 0.04, DEMIR)
    kutu(g, 0.33, 0.57, -0.12, 0.12, 2.85, 3.15, ISIK_SOKAK, atla=())
    kati(g, [(0.28, -0.17, 3.15), (0.62, -0.17, 3.15), (0.62, 0.17, 3.15), (0.28, 0.17, 3.15), (0.45, 0, 3.4)],
         [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], DEMIR)


@_cevre("Çöp kutusu", "donati:cop_kutusu")
def cop_kutusu(g):
    dsil(g, 0, 0, 0, 0.8, 0.24, 8, PM("Metal", "#5f8f6a"), r1=0.28, kapak=(False, True), kapak_mat=DEMIR)
    dsil(g, 0, 0, 0.8, 0.86, 0.3, 8, DEMIR, kapak=(True, True))


@_cevre("Posta kutusu", "donati:posta_kutusu")
def posta_kutusu(g):
    kr = PM("Posta", "#c8453f")
    kutu(g, -0.22, 0.22, -0.18, 0.18, 0.0, 0.12, DEMIR)
    kutu(g, -0.2, 0.2, -0.16, 0.16, 0.12, 1.05, kr)
    silindir(g, (-0.2, 0, 1.05), (0.2, 0, 1.05), 0.16, 0.16, 8, kr)
    kutu(g, -0.14, 0.14, -0.17, -0.16, 0.8, 0.86, DEMIR, atla=())
    kutu(g, -0.1, 0.1, -0.17, -0.16, 0.45, 0.65, SILME, atla=())


@_cevre("Otobüs durağı", "donati:durak")
def durak(g):
    mt = PM("Metal", "#7d8590")
    for sx in (-1.3, 1.3):
        cubuk(g, (sx, 0.5, 0), (sx, 0.5, 2.4), 0.08, mt)
        cubuk(g, (sx, -0.4, 2.3), (sx, 0.5, 2.4), 0.06, mt)
    kutu(g, -1.45, 1.45, -0.55, 0.6, 2.38, 2.46, VR, atla=())
    kutu(g, -1.3, 1.3, 0.5, 0.53, 0.5, 2.3, CAM, atla=())
    kutu(g, -1.0, 1.0, 0.1, 0.45, 0.42, 0.48, AHSAP, atla=())
    for sx in (-0.8, 0.8):
        kutu(g, sx - 0.04, sx + 0.04, 0.12, 0.43, 0, 0.42, DEMIR)
    cubuk(g, (1.7, 0, 0), (1.7, 0, 2.6), 0.06, mt)
    kutu(g, 1.5, 1.9, -0.03, 0.03, 2.2, 2.6, PM("Levha", "#3f5f8a"), atla=())


@_cevre("Kuyu")
def kuyu(g):
    dsil(g, 0, 0, 0, 0.8, 0.7, 10, TAS, kapak=(False, False))
    dsil(g, 0, 0, 0.8, 0.9, 0.78, 10, TAS3, kapak=(True, True))
    dsil(g, 0, 0, 0.55, 0.56, 0.6, 10, PM("Su", "#7ab8d6"))
    for sx in (-0.62, 0.62):
        cubuk(g, (sx, 0, 0.9), (sx, 0, 2.1), 0.1, AHSAP)
    prizma(g, [(-0.95, -0.6, 2.05), (-0.95, 0.6, 2.05), (-0.95, 0, 2.6)], (1.9, 0, 0), CT)
    silindir(g, (-0.6, 0, 1.75), (0.6, 0, 1.75), 0.07, 0.07, 6, AHSAP2)
    cubuk(g, (0, 0, 1.75), (0, 0, 1.15), 0.025, DEMIR)
    dsil(g, 0, 0, 0.95, 1.2, 0.13, 6, AHSAP, r1=0.16)


@_cevre("Odun yığını")
def odun_yigini(g):
    for sx in (-0.9, 0.9):
        cubuk(g, (sx, 0, 0), (sx, 0, 1.0), 0.08, AHSAP2)
    for k in range(4):
        for i in range(6 - (k % 2)):
            x = -0.72 + i * 0.29 + (k % 2) * 0.145
            silindir(g, (x, -0.3, 0.14 + k * 0.24), (x, 0.3, 0.14 + k * 0.24), 0.13, 0.13, 6, AHSAP, kapak_mat=PM("Ahsap", "#d9b58a"))


@_cevre("Bisiklet park yeri", "donati:bisiklet_park")
def bisiklet_park(g):
    mt = PM("Metal", "#c9ccd0")
    for i in range(3):
        x = -0.7 + i * 0.7
        cubuk(g, (x, -0.35, 0), (x, -0.35, 0.75), 0.05, mt)
        cubuk(g, (x, 0.35, 0), (x, 0.35, 0.75), 0.05, mt)
        cubuk(g, (x, -0.35, 0.75), (x, 0.35, 0.75), 0.05, mt)
    for d in (-0.45, 0.45):
        silindir(g, (-0.38, d, 0.33), (-0.32, d, 0.33), 0.33, 0.33, 10, PM("Lastik", "#3d3b42"))
    cubuk(g, (-0.35, -0.45, 0.33), (-0.35, 0, 0.62), 0.04, VR)
    cubuk(g, (-0.35, 0.45, 0.33), (-0.35, 0.28, 0.85), 0.04, VR)
    cubuk(g, (-0.35, -0.1, 0.8), (-0.35, 0.28, 0.82), 0.04, VR)
    cubuk(g, (-0.35, -0.05, 0.33), (-0.35, -0.12, 0.84), 0.04, VR)


@_cevre("Çeşme", "donati:cesme")
def cesme(g):
    dsil(g, 0, 0, 0, 0.45, 1.3, 10, TAS, kapak=(False, False))
    dsil(g, 0, 0, 0.45, 0.55, 1.38, 10, TAS3, kapak=(True, True))
    dsil(g, 0, 0, 0.38, 0.4, 1.2, 10, PM("Su", "#7ab8d6"))
    dsil(g, 0, 0, 0.4, 1.3, 0.2, 8, TAS3, r1=0.14, kapak=(False, False))
    dsil(g, 0, 0, 1.3, 1.4, 0.55, 8, TAS, r1=0.62, kapak=(True, True), kapak_mat=PM("Su", "#7ab8d6"))
    dsil(g, 0, 0, 1.4, 1.8, 0.08, 6, TAS3)


@_cevre("Heykel (kaideli)", "donati:heykel")
def heykel(g):
    kutu(g, -0.5, 0.5, -0.5, 0.5, 0.0, 0.25, TAS2)
    kutu(g, -0.38, 0.38, -0.38, 0.38, 0.25, 1.2, TAS)
    kutu(g, -0.44, 0.44, -0.44, 0.44, 1.2, 1.3, TAS3, atla=())
    br = PM("Bronz", "#7fa89a")
    kutu(g, -0.16, 0.16, -0.1, 0.1, 1.3, 2.2, br)
    top(g, (0, 0, 2.38), 0.15, 0.15, 0.17, br)
    cubuk(g, (0.16, 0, 2.1), (0.5, -0.1, 2.5), 0.08, br)
    cubuk(g, (-0.16, 0, 2.1), (-0.28, 0, 1.6), 0.08, br)


@_cevre("Kayık")
def kayik(g):
    kati(g, [(-1.3, 0, 0.1), (-0.7, -0.5, 0.05), (0.9, -0.5, 0.05), (1.2, 0, 0.1), (0.9, 0.5, 0.05), (-0.7, 0.5, 0.05),
             (-1.6, 0, 0.55), (-0.8, -0.65, 0.5), (1.0, -0.65, 0.5), (1.35, 0, 0.55), (1.0, 0.65, 0.5), (-0.8, 0.65, 0.5)],
         [[0, 1, 2, 3, 4, 5], [0, 1, 7, 6], [1, 2, 8, 7], [2, 3, 9, 8], [3, 4, 10, 9], [4, 5, 11, 10], [5, 0, 6, 11]], VR)
    kutu(g, -0.75, 0.95, -0.55, 0.55, 0.3, 0.34, AHSAP, atla=())
    for x in (-0.3, 0.5):
        kutu(g, x - 0.12, x + 0.12, -0.6, 0.6, 0.42, 0.47, PM("Ahsap", "#b08a62"), atla=())
    cubuk(g, (0.1, -0.75, 0.55), (0.9, -1.3, 0.3), 0.05, AHSAP2)


@_cevre("İskele (ahşap)")
def iskele(g):
    for i in range(7):
        y = -1.3 + i * 0.44
        kutu(g, -0.7, 0.7, y - 0.2, y + 0.2, 0.5, 0.58, AHSAP if i % 2 else PM("Ahsap", "#b08a62"), atla=())
    for sx in (-0.65, 0.65):
        for y in (-1.3, 0.0, 1.3):
            dsil(g, sx, y, -0.3, 0.9, 0.09, 6, AHSAP2, kapak=(False, True))


@_cevre("Kaya")
def kaya(g):
    top(g, (0, 0, 0.3), 0.7, 0.55, 0.45, TAS2, random.Random(3), 0.22)
    top(g, (0.55, 0.2, 0.18), 0.35, 0.3, 0.26, TAS, random.Random(5), 0.2)


@_cevre("Kütük")
def kutuk(g):
    dsil(g, 0, 0, 0, 0.45, 0.34, 8, AHSAP2, r1=0.3, kapak=(False, True), kapak_mat=PM("Ahsap", "#d9b58a"))
    dsil(g, 0, 0, 0.45, 0.46, 0.16, 8, PM("Ahsap", "#c49a6c"))
    cubuk(g, (0.3, 0, 0.05), (0.55, 0.1, 0.0), 0.12, AHSAP2)


@_cevre("Koyun")
def koyun(g):
    yun = PM("Yun", "#f4efe4")
    top(g, (0, 0, 0.55), 0.5, 0.32, 0.3, yun, random.Random(2), 0.1)
    top(g, (0.52, 0, 0.72), 0.16, 0.13, 0.15, PM("Yun", "#4a4550"))
    for sx in (-0.28, 0.28):
        for sy in (-0.15, 0.15):
            cubuk(g, (sx, sy, 0), (sx, sy, 0.35), 0.07, PM("Yun", "#4a4550"))


@_cevre("Ot öbeği")
def ot_obegi(g):
    for i in range(5):
        a = i * 1.26
        meyve(g, math.cos(a) * 0.12, math.sin(a) * 0.12, 0, 0.09, YP if i % 2 else YP2, n=4, rz=0.42 + 0.1 * (i % 3))


@_cevre("Çiçek öbeği")
def cicek_obegi(g):
    for i in range(4):
        a = i * 1.57 + 0.4
        x, y = math.cos(a) * 0.14, math.sin(a) * 0.14
        meyve(g, x, y, 0, 0.07, YAPRAK, n=4, rz=0.3)
        meyve(g, x, y, 0.2, 0.07, CICEK[i % len(CICEK)], n=5)


# ================================== ZEMİN PARÇALARI (sahne: çim, yol, kaldırım, meydan, patika, su, tarh, çit, yükselti) ==================================
# Hücre karoları yalnız üst yüzdür (yanları yok: yan yana karoların eki çizilmez); kenar parçaları on() cephe çerçevesindedir
# (u: kenar boyunca 0…HUCRE, o: dışa) ve dönüşle dört kenara / köşeye konur. Kurallar: zemin_yerlesim() = AtolyeKurucu.ZeminYerlesim.

KADEME = 1.2                 # bir yükselti kademesi (m)
ETEK = 0.6                   # sahnenin dış kenarındaki toprak eteğin boyu (m)
YOL_Z, KALDIRIM_Z, CIM_Z, SU_Z = 0.0, 0.12, 0.05, -0.38
# u359 (C2-b): yeni türler listenin sonunda (Sahne Atölyesi fırça sırası eski türlerde değişmez)
ZEMIN_TUR = [("cim", "Çim"), ("yol", "Yol (asfalt; kaldırımı kendiliğinden)"), ("kaldirim", "Kaldırım"), ("meydan", "Arnavut kaldırımı meydan"),
             ("patika", "Toprak patika"), ("su", "Su / kanal (taş kenarlı)"), ("tarh", "Çiçek tarhı"), ("cit", "Çit bitkisi"),
             ("tarla", "Tarla (sürülmüş, buğday ya da yeşil ekin; alan başına)"), ("otopark", "Otopark (2,4 × 4,8 m park yerleri, araç yolu)"),
             ("rihtim", "Rıhtım (suyun kenarında granit harpuştalı gezinti yolu)")]
SERT_ZEMIN = ("yol", "kaldirim", "meydan", "su", "otopark", "rihtim")
CIM = [PM("Cim", "#bfe0a8"), PM("Cim", "#aed396"), PM("Cim", "#cfe8b8"), PM("Cim", "#9fc888")]
ASFALT = PM("Asfalt", "#958f9c")
ASFALT2 = PM("Asfalt", "#878190")
KALDIRIM = PM("Kaldirim", "#e6dfd0")
KALDIRIM2 = PM("Kaldirim", "#d8d0bf")
TOPRAK = PM("Toprak", "#d9c09a")
TOPRAK2 = PM("Toprak", "#c4a67c")
SU = PM("Su", "#9fd0e0")
SU2 = PM("Su", "#c4e6ee")


def _z(aciklama):
    return parca("zemin_karo", aciklama)


def _ust(g, x0, x1, y0, y1, z, mat):
    """Yalnız üst yüz (yukarı bakar)."""
    g.yuz([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)
    g.sid += 1


def _tutam(g, x, y, z, rnd, mat):
    """Çim tutamı: üç ince üçgen yaprak."""
    for k in range(3):
        a = rnd.uniform(0, math.pi)
        dx, dy = math.cos(a) * 0.07, math.sin(a) * 0.07
        h = rnd.uniform(0.16, 0.3)
        tx, ty = rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06)
        g.yuz([(x - dx, y - dy, z), (x + dx, y + dy, z), (x + tx, y + ty, z + h)], mat)
        g.yuz([(x + dx, y + dy, z), (x - dx, y - dy, z), (x + tx, y + ty, z + h)], mat)
    g.sid += 1


def _cim(tohum, cicek=False, toprak=False):
    def fn(g):
        rnd = random.Random(tohum)
        _ust(g, -A, A, -A, A, CIM_Z, CIM[0])
        for i in range(3):                                   # renk lekeleri (düzgün olmayan dörtgenler)
            cx, cy = rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8)
            rx, ry = rnd.uniform(0.3, 0.6), rnd.uniform(0.22, 0.45)
            pts = [(cx + rx * math.cos(a + 0.4) * rnd.uniform(0.75, 1.1), cy + ry * math.sin(a + 0.4) * rnd.uniform(0.75, 1.1), CIM_Z + 0.004 + i * 0.001)
                   for a in (0, math.pi / 3, 2 * math.pi / 3, math.pi, 4 * math.pi / 3, 5 * math.pi / 3)]
            g.yuz(pts, CIM[1 + i % 2])
            g.sid += 1
        for i in range(5):
            _tutam(g, rnd.uniform(-1.2, 1.2), rnd.uniform(-1.2, 1.2), CIM_Z, rnd, CIM[3] if i % 2 else CIM[1])
        if cicek:
            for i in range(5):
                meyve(g, rnd.uniform(-1.1, 1.1), rnd.uniform(-1.1, 1.1), CIM_Z, 0.06, CICEK[i % len(CICEK)], n=5, rz=0.1)
        if toprak:
            cx, cy = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)
            pts = [(cx + 0.42 * math.cos(a) * rnd.uniform(0.7, 1.1), cy + 0.3 * math.sin(a) * rnd.uniform(0.7, 1.1), CIM_Z + 0.008) for a in [k * math.pi / 3 for k in range(6)]]
            g.yuz(pts, TOPRAK)
            g.sid += 1
    return fn


ekle("z_cim_0", "zemin_karo", "Çim (tutamlı)", _cim(1))
ekle("z_cim_1", "zemin_karo", "Çim (çiçekli)", _cim(2, cicek=True))
ekle("z_cim_2", "zemin_karo", "Çim (toprak lekeli)", _cim(3, toprak=True))


@_z("Yol: asfalt")
def z_yol(g):
    _ust(g, -A, A, -A, A, YOL_Z, ASFALT)
    rnd = random.Random(5)
    for i in range(2):                                       # yama / leke
        cx, cy = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6)
        g.yuz([(cx - 0.35, cy - 0.2, YOL_Z + 0.012), (cx + 0.3, cy - 0.26, YOL_Z + 0.012), (cx + 0.38, cy + 0.18, YOL_Z + 0.012), (cx - 0.28, cy + 0.24, YOL_Z + 0.012)], ASFALT2)
        g.sid += 1


@_z("Yol: şerit çizgisi (kesikli; y ekseni boyunca)")
def z_serit(g):
    for y0 in (-1.25, -0.25, 0.75):
        _ust(g, -0.07, 0.07, y0, y0 + 0.6, YOL_Z + 0.025, SERIT)


@_z("Yol: iki şerit arası çizgi (x ekseni boyunca, hücrenin arka kenarında)")
def z_serit_kenar(g):
    for x0 in (-1.25, -0.25, 0.75):
        _ust(g, x0, x0 + 0.6, A - 0.07, A + 0.07, YOL_Z + 0.025, SERIT)


@_z("Yol: yaya geçidi (y ekseni boyunca giden yolda)")
def z_gecit(g):
    for i in range(5):
        x = -0.82 + i * 0.41
        _ust(g, x - 0.13, x + 0.13, -0.8, 0.8, YOL_Z + 0.025, SERIT)


@_z("Yol: rögar kapağı")
def z_rogar(g):
    dsil(g, 0.45, 0.3, YOL_Z, YOL_Z + 0.012, 0.3, 10, DEMIR, kapak=(False, True))
    for i in range(3):
        _ust(g, 0.25, 0.65, 0.2 + i * 0.09, 0.24 + i * 0.09, YOL_Z + 0.016, ASFALT2)


SERIT = PM("Serit", "#fbf7ee")      # u358 (C2-a): yol boyası bina silmesinden ayrı (GercekciMalzeme: beyaz / sarı, desensiz)
BORDUR = PM("Bordur", "#9a9894")    # u358 (C2-a): granit bordür (GercekciMalzeme: _Orgu 3, 0,9 m blok)


def _kaldirim_seridi(g, c, u0, u1):
    """Yol kenarı: 60 cm kaldırım + yola bakan bordür taşı. u359 (C2-b): kaldırım tek parça, düz üst; Londra plakları ve derzleri
    malzemeden gelir (GercekciMalzeme: Kaldirim → _Doseme 1, 0,7 m plak). Eski iki tonlu 0,8 m karolar derzleri ikiliyordu."""
    c.kutu(g, u0, u1, -0.46, 0.0, YOL_Z, KALDIRIM_Z, KALDIRIM, arka=True)
    c.kutu(g, u0, u1, -0.6, -0.46, YOL_Z, KALDIRIM_Z + 0.02, BORDUR, arka=True)


@parca("zemin_kenar", "Yol kenarı: kaldırım şeridi + bordür")
def z_bordur(g):
    _kaldirim_seridi(g, on(), 0.6, HUCRE - 0.6)


@parca("zemin_kenar", "Yol kenarı: şeridin köşeye uzayan başı")
def z_bordur_uc(g):
    _kaldirim_seridi(g, on(), 0.0, 0.6)


@parca("zemin_kenar", "Yol kenarı: şeridin köşeye uzayan sonu")
def z_bordur_son(g):
    _kaldirim_seridi(g, on(), HUCRE - 0.6, HUCRE)


@parca("zemin_kenar", "Yol köşesi: kaldırım karesi + L bordür")
def z_bordur_kose(g):
    kutu(g, -A, -A + 0.46, -A, -A + 0.46, YOL_Z, KALDIRIM_Z, KALDIRIM, atla=("zn",))
    kutu(g, -A + 0.46, -A + 0.6, -A, -A + 0.6, YOL_Z, KALDIRIM_Z + 0.02, BORDUR, atla=("zn",))
    kutu(g, -A, -A + 0.46, -A + 0.46, -A + 0.6, YOL_Z, KALDIRIM_Z + 0.02, BORDUR, atla=("zn",))


@_z("Kaldırım (Londra beton plağı; plak ve derz malzemeden)")
def z_kaldirim(g):
    # u359 (C2-b): düz üst yüz. Eski dama karolar (0,7 m, iki ton) malzemenin plak derziyle (_Doseme 1) iki kat derz veriyordu.
    _ust(g, -A, A, -A, A, KALDIRIM_Z, KALDIRIM)


def _meydan(tohum):
    def fn(g):
        rnd = random.Random(tohum)
        m = [PM("Meydan", "#d9cbb6"), PM("Meydan", "#cbbba3"), PM("Meydan", "#e3d7c4"), PM("Meydan", "#bfae96")]
        _ust(g, -A, A, -A, A, KALDIRIM_Z, m[0])
        for j in range(7):                                   # şaşırtmalı taş sıraları
            y0 = -A + j * 0.4
            x = -A + (0.0 if j % 2 == 0 else -0.2)
            while x < A - 0.05:
                w = rnd.uniform(0.3, 0.5)
                a, b = max(-A, x + 0.03), min(A, x + w - 0.03)
                if b - a > 0.12 and rnd.random() < 0.62:
                    _ust(g, a, b, y0 + 0.03, y0 + 0.37, KALDIRIM_Z + 0.006, m[1 + rnd.randrange(3)])
                x += w
    return fn


ekle("z_meydan_0", "zemin_karo", "Arnavut kaldırımı", _meydan(4))
ekle("z_meydan_1", "zemin_karo", "Arnavut kaldırımı (varyant)", _meydan(9))


@_z("Toprak patika (çim üstünde)")
def z_patika(g):
    _ust(g, -A, A, -A, A, CIM_Z, TOPRAK)
    rnd = random.Random(6)
    for i in range(4):
        cx, cy = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9)
        g.yuz([(cx - 0.3, cy - 0.16, CIM_Z + 0.004), (cx + 0.26, cy - 0.2, CIM_Z + 0.004), (cx + 0.32, cy + 0.15, CIM_Z + 0.004), (cx - 0.22, cy + 0.2, CIM_Z + 0.004)], TOPRAK2)
        g.sid += 1
    for i in range(6):                                       # çakıl
        meyve(g, rnd.uniform(-1.2, 1.2), rnd.uniform(-1.2, 1.2), CIM_Z, 0.06, TAS3, n=5, rz=0.05)
    for i in range(3):
        _tutam(g, rnd.choice((-1.25, 1.25)) + rnd.uniform(-0.08, 0.08), rnd.uniform(-1.2, 1.2), CIM_Z, rnd, CIM[3])


@_z("Su (ince dalga çizgili)")
def z_su(g):
    _ust(g, -A, A, -A, A, SU_Z, SU)
    rnd = random.Random(8)
    for i in range(5):
        cx, cy = rnd.uniform(-0.9, 0.7), -1.1 + i * 0.52 + rnd.uniform(-0.08, 0.08)
        w = rnd.uniform(0.35, 0.7)
        _ust(g, cx, cx + w, cy, cy + 0.035, SU_Z + 0.004, SU2)
        _ust(g, cx + w * 0.5, cx + w * 1.3, cy + 0.1, cy + 0.13, SU_Z + 0.004, SU2)


@parca("zemin_kenar", "Su kenarı: taş rıhtım duvarı")
def z_su_kenar(g):
    c = on()
    c.kutu(g, 0.26, HUCRE - 0.26, -0.26, 0.0, SU_Z - 0.3, 0.06, TAS, arka=True)
    for i in range(4):
        a, b = 0.26 + (HUCRE - 0.52) * i / 4, 0.26 + (HUCRE - 0.52) * (i + 1) / 4
        c.kutu(g, a + 0.015, b - 0.015, -0.3, 0.0, 0.06, 0.13, TAS3 if i % 2 else TAS2, arka=True)


@parca("zemin_kenar", "Su kenarı: köşe babası")
def z_su_kose(g):
    kutu(g, -A, -A + 0.3, -A, -A + 0.3, SU_Z - 0.3, 0.2, TAS2, atla=("zn",))
    kutu(g, -A - 0.0, -A + 0.34, -A - 0.0, -A + 0.34, 0.2, 0.27, TAS3, atla=())


def _tarh(tohum):
    def fn(g):
        rnd = random.Random(tohum)
        _ust(g, -A, A, -A, A, CIM_Z, CIM[0])
        kutu(g, -1.15, 1.15, -1.15, 1.15, CIM_Z, CIM_Z + 0.14, TAS3, atla=("zn",))
        kutu(g, -1.05, 1.05, -1.05, 1.05, CIM_Z + 0.14, CIM_Z + 0.17, PM("Toprak", "#8a6a52"), atla=("zn",))
        for i in range(4):
            for j in range(4):
                x, y = -0.78 + i * 0.52 + rnd.uniform(-0.08, 0.08), -0.78 + j * 0.52 + rnd.uniform(-0.08, 0.08)
                meyve(g, x, y, CIM_Z + 0.17, 0.16, YAPRAK, n=5, rz=0.2)
                meyve(g, x, y, CIM_Z + 0.32, 0.09, CICEK[(i * 3 + j + tohum) % len(CICEK)], n=5)
    return fn


ekle("z_tarh_0", "zemin_karo", "Çiçek tarhı", _tarh(1))
ekle("z_tarh_1", "zemin_karo", "Çiçek tarhı (varyant)", _tarh(2))


@_z("Çit bitkisi: orta")
def z_cit_orta(g):
    kutu(g, -0.4, 0.4, -0.4, 0.4, CIM_Z, 1.05, YP, atla=("zn",))
    kutu(g, -0.34, 0.34, -0.34, 0.34, 1.05, 1.13, YP2, atla=("zn",))


@parca("zemin_kenar", "Çit bitkisi: komşu çite uzanan kol")
def z_cit_kol(g):
    c = on()
    c.kutu(g, 1.0, 1.8, -1.0, 0.0, CIM_Z, 1.02, YP, arka=True)
    c.kutu(g, 1.06, 1.74, -1.0, 0.0, 1.02, 1.1, YP2, arka=True)


@parca("zemin_kenar", "Yükselti kenarı: toprak yamaç (boyu z ölçeğiyle)")
def z_yamac(g):
    c = on()
    prizma(g, [c.p(0, 0, 0.0), c.p(0, 0.75, -1.0), c.p(0, -0.02, -1.0)], (c.u[0] * HUCRE, c.u[1] * HUCRE, 0), TOPRAK)
    c.kutu(g, 0.0, HUCRE, -0.02, 0.1, -0.06, 0.012, CIM[1], arka=True)                       # üst kenarda sarkan çim
    for i, (u, o, zz) in enumerate(((0.5, 0.25, -0.33), (1.5, 0.45, -0.6), (2.2, 0.2, -0.27), (1.0, 0.6, -0.8))):
        p = c.p(u, o + 0.02, zz)
        meyve(g, p[0], p[1], p[2], 0.1, TAS3 if i % 2 else CIM[3], n=5, rz=0.08)


@parca("zemin_kenar", "Yükselti kenarı: taş istinat duvarı (boyu z ölçeğiyle)")
def z_istinat(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, -0.02, 0.16, -1.0, 0.0, TAS, arka=True)
    rnd = random.Random(14)
    for j in range(3):
        zz = -0.95 + j * 0.32
        u = 0.0 if j % 2 == 0 else -0.35
        while u < HUCRE - 0.1:
            w = rnd.uniform(0.5, 0.8)
            a, b = max(0.0, u + 0.02), min(HUCRE, u + w - 0.02)
            if b - a > 0.2:
                c.kutu(g, a, b, 0.16, 0.19, zz, zz + 0.27, TAS2 if rnd.random() < 0.5 else TAS3)
            u += w
    c.kutu(g, -0.02, HUCRE + 0.02, -0.06, 0.22, 0.0, 0.09, TAS3, arka=True)                  # harpuşta


@parca("zemin_kenar", "Sahne kenarı: toprak etek (boyu z ölçeğiyle)")
def z_etek(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, -0.06, 0.0, -1.0, 0.0, TOPRAK2, arka=True)
    c.kutu(g, 0.0, HUCRE, -0.06, 0.012, -0.2, 0.0, TOPRAK, arka=True)


# ================================== AYRINTI KATMANI (v4) ==================================
# Aynı adlı parçalar burada yeniden tanımlanır (sonraki tanım geçerlidir): pencereler derin pervazlı, söveli, perdeli;
# köşeler dişli taşlı; silmeler profilli; saçaklar konsollu ve oluklu; kiremitler kademeli ve oluklu; dükkân cepheleri
# dilimli tenteli, çerçeveli tabelalı. Kurallar (yerlesim) yalnız üç yerde değişti: APT_UST'a yeni pencereler, düz duvar
# varyantları (duz_varyant) ve iniş borulu köşe (kose_boru). Uzak görünüm (LOD1) eski sade parçalarla kalır.

PERDE = [PM("Perde", "#f6ead2"), PM("Perde", "#e9c9c0"), PM("Perde", "#c9dcc4"), PM("Perde", "#d9d0e6")]
TUGLA = PM("Tugla", "#c98a72")
TUGLA2 = PM("Tugla", "#b3745e")
METAL = PM("Metal", "#9aa3ab")
OLUK = PM("Metal", "#7d8790")


def _sade(ad):
    """Parçanın şimdiki (sade) üreticisini uzak görünüm için saklar."""
    if ad in PARCA and ad not in PARCA_HAFIF:
        PARCA_HAFIF[ad] = PARCA[ad]


for _ad in ("kose_dis", "silme", "kaide", "sacak", "cati_egim", "cati_kose", "cati_semer", "tabela_bant", "duvar_duz", "baca", "cati_penceresi"):
    _sade(_ad)


def pencere(g, c, u0, u1, z0, z1, kemer=False, bolme=1, yatay=True, cam=CAM, t=0.12, perde=1, sove=True):
    """Pencere: cam duvar yüzünde, kalın çerçeve 10 cm önde (derin pervaz gölgesi), kayıtlar, denizlik + konsollar,
    alın taşı ve kilit taşı, cam arkasında perde / stor. perde: 0 yok · 1 iki yana toplanmış · 2 stor · 3 tek yanda + lamba."""
    dc = 0.1
    w = u1 - u0
    c.kutu(g, u0, u1, 0, 0.015, z0, z1, cam)
    # pervazın iç gölgesi (üstte ve solda koyu bant: çerçeve derin görünür)
    c.kutu(g, u0, u1, 0.015, 0.028, z1 - 0.07, z1, D2)
    c.kutu(g, u0, u0 + 0.05, 0.015, 0.028, z0, z1 - 0.07, D2)
    # perde / stor (camın hemen önünde, kayıtların arkasında)
    pm = PERDE[int(round(u0 * 10 + z1 * 7 + w * 3)) % len(PERDE)]
    if perde == 1 and w >= 0.7:
        pw = w * 0.2
        for a, b in ((u0 + 0.05, u0 + 0.05 + pw), (u1 - pw, u1)):
            c.kutu(g, a, b, 0.028, 0.036, z0 + 0.02, z1 - 0.07, pm)
        c.kutu(g, u0 + 0.05, u1, 0.028, 0.04, z1 - 0.17, z1 - 0.07, pm)                    # farbala
    elif perde == 2:
        c.kutu(g, u0 + 0.05, u1, 0.028, 0.036, z0 + (z1 - z0) * 0.55, z1 - 0.07, pm)
        c.kutu(g, u0 + 0.05, u1, 0.028, 0.045, z0 + (z1 - z0) * 0.55 - 0.03, z0 + (z1 - z0) * 0.55, SILME2)
    elif perde == 3:
        c.kutu(g, u0 + 0.05, u0 + 0.05 + w * 0.3, 0.028, 0.036, z0 + 0.02, z1 - 0.07, pm)
        p = c.p(u1 - w * 0.25, 0.03, z0 + 0.02)
        c.kutu(g, u1 - w * 0.25 - 0.012, u1 - w * 0.25 + 0.012, 0.028, 0.04, z0, z0 + 0.3, DEMIR)
        c.kutu(g, u1 - w * 0.25 - 0.1, u1 - w * 0.25 + 0.1, 0.028, 0.045, z0 + 0.3, z0 + 0.46, ISIK)   # içeride abajur
    # çerçeve
    c.kutu(g, u0 - t, u0, 0, dc, z0 - t, z1 + (0 if kemer else t), SILME)
    c.kutu(g, u1, u1 + t, 0, dc, z0 - t, z1 + (0 if kemer else t), SILME)
    c.kutu(g, u0, u1, 0, dc, z0 - t, z0, SILME)
    if kemer:
        r = w / 2
        um = (u0 + u1) / 2
        c.yarim_disk(g, um, z1, r, 0, 0.015, cam, n=8)
        n = 6
        R = r + t / 2
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            cubuk(g, c.p(um + R * math.cos(a0), dc / 2, z1 + R * math.sin(a0)), c.p(um + R * math.cos(a1), dc / 2, z1 + R * math.sin(a1)), t, SILME, dc)
        if sove:                                                                              # kemerin kilit taşı
            c.kutu(g, um - 0.09, um + 0.09, 0, dc + 0.05, z1 + r - 0.02, z1 + r + t + 0.1, TAS3)
    else:
        c.kutu(g, u0, u1, 0, dc, z1, z1 + t, SILME)
        if sove:                                                                              # alın taşı + kilit taşı
            c.kutu(g, u0 - t - 0.08, u1 + t + 0.08, 0, dc + 0.04, z1 + t, z1 + t + 0.09, SILME2)
            um = (u0 + u1) / 2
            c.kutu(g, um - 0.08, um + 0.08, 0, dc + 0.07, z1 + 0.02, z1 + t + 0.14, TAS3)
    for i in range(1, bolme + 1):
        uu = u0 + w * i / (bolme + 1)
        c.kutu(g, uu - 0.03, uu + 0.03, 0.036, 0.07, z0, z1, SILME)
    if yatay:
        zz = (z0 + z1) / 2 if bolme == 1 else z0 + (z1 - z0) * 0.62
        c.kutu(g, u0, u1, 0.036, 0.07, zz - 0.03, zz + 0.03, SILME)
    c.kutu(g, u0 - t - 0.07, u1 + t + 0.07, 0, 0.18, z0 - t - 0.07, z0 - t, SILME2)          # denizlik
    if sove:
        for uu in (u0 - t + 0.02, u1 + t - 0.12):                                             # denizlik konsolları
            c.kutu(g, uu, uu + 0.1, 0, 0.12, z0 - t - 0.2, z0 - t - 0.07, SILME2)


def _panjur(g, c, a, b, z0, z1, acik=True):
    """Lamelli panjur kanadı (açıkken duvara yaslı, kapalıyken pencerenin önünde)."""
    o0 = 0.0 if acik else 0.1
    c.kutu(g, a, b, o0, o0 + 0.05, z0, z1, VR)
    n = 9
    for i in range(1, n):
        zz = z0 + (z1 - z0) * i / n
        c.kutu(g, a + 0.04, b - 0.04, o0 + 0.05, o0 + 0.068, zz - 0.022, zz + 0.022, SILME2)
    for zz in (z0 + 0.18, z1 - 0.18):                                                         # menteşeler
        c.kutu(g, (a if acik and a < 1.4 else b - 0.05) if acik else a, ((a + 0.05) if acik and a < 1.4 else b) if acik else a + 0.05,
               o0 + 0.05, o0 + 0.075, zz - 0.03, zz + 0.03, DEMIR)


@parca("duvar", "Panjurlu pencere (açık panjur)")
def duvar_panjur(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.95, 1.85, 0.95, 2.45, perde=1)
    _panjur(g, c, 0.38, 0.8, 0.86, 2.56)
    _panjur(g, c, 2.0, 2.42, 0.86, 2.56)


@parca("duvar", "Panjurlu pencere (bir kanadı kapalı)")
def duvar_panjur_kapali(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.95, 1.85, 0.95, 2.45, perde=0)
    _panjur(g, c, 0.38, 0.8, 0.86, 2.56)
    _panjur(g, c, 1.4, 1.87, 0.9, 2.5, acik=False)


@parca("duvar", "Storlu pencere")
def duvar_stor(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.8, 2.0, 0.95, 2.45, bolme=1, perde=2)
    c.kutu(g, 0.55, 2.25, 0.18, 0.21, 0.5, 0.72, DEMIR)                                      # pencere önü demir saksılık
    for uu in (0.57, 2.2):
        c.kutu(g, uu, uu + 0.03, 0, 0.2, 0.5, 0.72, DEMIR)
    for i in range(3):
        p = c.p(0.85 + i * 0.55, 0.1, 0.62)
        dsil(g, p[0], p[1], 0.58, 0.74, 0.08, 5, SAKSI, r1=0.1, kapak=(False, True), kapak_mat=AHSAP2)
        meyve(g, p[0], p[1], 0.74, 0.11, CICEK[i % len(CICEK)], n=5)


@parca("duvar", "Alınlıklı pencere (üçgen alınlık, lambalı)")
def duvar_alinlik(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.9, 1.9, 0.9, 2.3, bolme=1, perde=3, sove=False)
    c.kutu(g, 0.68, 2.12, 0, 0.15, 2.42, 2.5, SILME2)
    c.prizma_uc(g, 0.7, 2.1, 0, 0.13, 2.5, 0.32, SILME)
    for uu in (0.72, 1.96):
        c.kutu(g, uu, uu + 0.12, 0, 0.13, 0.62, 0.72, SILME2)


@parca("duvar", "Fransız balkonlu kapı-pencere (dökme demir)")
def duvar_balkon(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.8, 2.0, 0.25, 2.5, bolme=1, perde=1, sove=False)
    c.kutu(g, 0.42, 2.38, 0, 0.62, 0.06, 0.18, SILME2)                                       # balkon tablası
    c.kutu(g, 0.38, 2.42, 0, 0.66, 0.18, 0.22, SILME)
    for uu in (0.55, 2.13):                                                                   # konsollar
        c.prizma_uc(g, uu, uu + 0.12, 0, 0.0, 0, 0, SILME2) if False else prizma(
            g, [c.p(uu, 0, 0.06), c.p(uu, 0.5, 0.06), c.p(uu, 0, -0.3)], tuple(x * 0.12 for x in (c.u[0], c.u[1], 0)), SILME2)
    z0, z1 = 0.22, 1.12
    for uu in (0.44, 2.36):
        c.kutu(g, uu - 0.025, uu + 0.025, 0.56, 0.61, z0, z1 + 0.06, DEMIR)
        c.kutu(g, uu - 0.02, uu + 0.02, 0.02, 0.58, z1 - 0.04, z1, DEMIR)
        c.kutu(g, uu - 0.012, uu + 0.012, 0.02, 0.58, z0 + 0.1, z0 + 0.13, DEMIR)
    c.kutu(g, 0.44, 2.36, 0.56, 0.61, z1 - 0.04, z1, DEMIR)
    c.kutu(g, 0.44, 2.36, 0.565, 0.605, z0 + 0.1, z0 + 0.13, DEMIR)
    n = 8
    for i in range(n):                                                                         # desen: çubuk + çapraz
        ua, ub = 0.44 + 1.92 * i / n, 0.44 + 1.92 * (i + 1) / n
        c.kutu(g, ua - 0.011, ua + 0.011, 0.575, 0.595, z0, z1 - 0.04, DEMIR)
        if i % 2 == 0:
            cubuk(g, c.p(ua, 0.585, z0 + 0.13), c.p(ub, 0.585, z1 - 0.04), 0.02, DEMIR)
        else:
            cubuk(g, c.p(ua, 0.585, z1 - 0.04), c.p(ub, 0.585, z0 + 0.13), 0.02, DEMIR)
    for uu, ci in ((0.62, 0), (2.18, 1)):                                                     # saksılar
        p = c.p(uu, 0.36, 0.22)
        dsil(g, p[0], p[1], 0.22, 0.42, 0.09, 6, SAKSI, r1=0.12, kapak=(False, True), kapak_mat=AHSAP2)
        meyve(g, p[0], p[1], 0.42, 0.14, YAPRAK, n=5)
        meyve(g, p[0], p[1], 0.52, 0.07, CICEK[ci], n=5)


def _siva_lekesi(g, c, u, z, w, h):
    c.kutu(g, u, u + w, 0, 0.006, z, z + h, D2)


@parca("duvar", "Düz duvar (sıva lekeli, süs bantlı)")
def duvar_duz(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.0, HUCRE, 0, 0.03, 2.06, 2.14, D2)                                            # süs bandı
    _siva_lekesi(g, c, 0.5, 0.75, 0.55, 0.35)
    _siva_lekesi(g, c, 1.7, 1.3, 0.7, 0.28)
    cubuk(g, c.p(2.2, 0.004, 2.0), c.p(2.32, 0.004, 1.6), 0.012, D2, 0.008)                   # ince çatlak
    cubuk(g, c.p(2.32, 0.004, 1.6), c.p(2.26, 0.004, 1.32), 0.012, D2, 0.008)


@parca("duvar", "Düz duvar: sıvası dökülmüş, tuğlası görünen")
def duvar_duz_tugla(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.0, HUCRE, 0, 0.03, 2.06, 2.14, D2)
    c.kutu(g, 0.55, 1.75, 0, 0.012, 0.7, 1.55, TUGLA2)
    for j in range(5):
        zz = 0.72 + j * 0.165
        for i in range(4):
            uu = 0.57 + i * 0.3 + (0.15 if j % 2 else 0.0)
            if uu + 0.26 <= 1.76:
                c.kutu(g, uu, uu + 0.26, 0.012, 0.03, zz, zz + 0.13, TUGLA)
    _siva_lekesi(g, c, 1.85, 1.9, 0.5, 0.3)
    p = c.p(2.3, 0.06, 0.0)                                                                    # ev numarası
    c.kutu(g, 2.12, 2.44, 0, 0.03, 1.5, 1.74, PM("Emaye", "#3d5a8a"))
    c.kutu(g, 2.2, 2.36, 0.03, 0.04, 1.56, 1.68, SILME)


@parca("duvar", "Düz duvar: klima, elektrik kutusu, kablo")
def duvar_duz_kutu(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.0, HUCRE, 0, 0.03, 2.06, 2.14, D2)
    c.kutu(g, 0.5, 1.35, 0.02, 0.36, 1.5, 2.0, SILME2)                                        # klima dış ünitesi
    c.kutu(g, 0.56, 1.0, 0.36, 0.38, 1.56, 1.94, METAL)
    for i in range(4):
        c.kutu(g, 0.58, 0.98, 0.38, 0.39, 1.6 + i * 0.09, 1.63 + i * 0.09, DEMIR)
    for uu in (0.56, 1.25):
        cubuk(g, c.p(uu, 0.0, 1.32), c.p(uu, 0.34, 1.5), 0.035, DEMIR)
    c.kutu(g, 1.9, 2.3, 0, 0.12, 0.9, 1.5, METAL)                                              # elektrik kutusu
    c.kutu(g, 1.94, 2.26, 0.12, 0.13, 0.94, 1.46, OLUK)
    c.kutu(g, 2.2, 2.24, 0.13, 0.15, 1.15, 1.25, PM("Emaye", "#f2c35a"))
    c.kutu(g, 2.08, 2.12, 0, 0.04, 1.5, KAT, DEMIR)                                            # kablo borusu
    c.kutu(g, 1.3, 2.1, 0, 0.03, 1.78, 1.81, DEMIR)


@parca("kose", "Dış köşe: pilastr + dişli köşe taşları")
def kose_dis(g):
    kutu(g, -A - 0.05, -A + 0.2, -A - 0.05, -A + 0.2, 0.0, KAT, SILME)
    kutu(g, -A - 0.09, -A + 0.24, -A - 0.09, -A + 0.24, 0.0, 0.16, SILME2, atla=())            # taban
    kutu(g, -A - 0.09, -A + 0.24, -A - 0.09, -A + 0.24, KAT - 0.13, KAT - 0.03, SILME2, atla=())   # başlık
    z, i = 0.34, 0
    while z < KAT - 0.5:
        w = 0.46 if i % 2 == 0 else 0.32
        kutu(g, -A - 0.075, -A + w, -A - 0.075, -A + (0.78 - w), z, z + 0.34, SILME2, atla=("zn",))
        z += 0.58
        i += 1


@parca("kose", "Dış köşe: pilastr + yağmur iniş borusu")
def kose_boru(g):
    PARCA["kose_dis"](g)
    x, y = -A + 0.42, -A - 0.11
    dsil(g, x, y, 0.0, KAT, 0.055, 6, OLUK, kapak=(False, False))
    for zz in (0.5, 1.9):                                                                      # kelepçeler
        kutu(g, x - 0.075, x + 0.075, y - 0.075, -A, zz, zz + 0.05, DEMIR, atla=())


PARCA_HAFIF["kose_boru"] = PARCA_HAFIF["kose_dis"]


@parca("bant", "Kat silmesi (profilli, dişli)")
def silme(g):
    c = on()
    c.kutu(g, -0.06, HUCRE + 0.06, 0, 0.07, -0.2, -0.12, SILME2)
    c.kutu(g, -0.08, HUCRE + 0.08, 0, 0.11, -0.12, -0.05, SILME)
    c.kutu(g, -0.11, HUCRE + 0.11, 0, 0.16, -0.05, 0.0, SILME2)
    for i in range(3):                                                                         # diş sırası
        uu = 0.3 + i * 0.95
        c.kutu(g, uu, uu + 0.3, 0.07, 0.105, -0.2, -0.125, SILME)


@parca("bant", "Taş kaide (derzli, bodrum menfezli)")
def kaide(g):
    c = on()
    c.kutu(g, -0.07, HUCRE + 0.07, 0, 0.08, 0.0, 0.42, TAS2)
    c.kutu(g, -0.09, HUCRE + 0.09, 0, 0.11, 0.42, 0.5, TAS3)
    c.kutu(g, 1.4 - 0.012, 1.4 + 0.012, 0.08, 0.086, 0.02, 0.42, TAS)                          # düşey derz
    c.kutu(g, -0.07, HUCRE + 0.07, 0.08, 0.086, 0.2, 0.222, TAS)                               # yatay derz
    c.kutu(g, 0.2, 0.56, 0.08, 0.1, 0.1, 0.3, DEMIR)                                           # bodrum menfezi


@parca("cati", "Saçak (konsollu korniş, saçak tahtası, yağmur oluğu)")
def sacak(g):
    c = on()
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.26, -0.1, 0.02, SILME)
    c.kutu(g, -0.02, HUCRE + 0.02, 0.2, 0.3, -0.03, 0.07, CT2)
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.12, -0.24, -0.1, SILME2)
    c.kutu(g, -0.02, HUCRE + 0.02, 0.26, 0.3, -0.14, -0.03, AHSAP2)                            # saçak tahtası
    c.kutu(g, -0.02, HUCRE + 0.02, 0.3, 0.42, -0.1, -0.03, OLUK)                               # yağmur oluğu
    c.kutu(g, -0.02, HUCRE + 0.02, 0.33, 0.39, -0.03, -0.025, DEMIR)
    for i in range(3):                                                                         # konsollar
        uu = 0.3 + i * 1.05
        prizma(g, [c.p(uu, 0.02, -0.1), c.p(uu, 0.24, -0.1), c.p(uu, 0.02, -0.36)], (c.u[0] * 0.1, c.u[1] * 0.1, 0), SILME2)


def _kiremit(g, x0=0.0, x1=None, n=4):
    """Eğimli karonun kiremit sıraları: her sıra aşağı ucunda kalın (kademeli), üstünde üç oluk sırtı."""
    x1 = A if x1 is None else x1
    for i in range(n):
        y0, y1 = A * i / n, A * (i + 1) / n
        z0, z1 = i / float(n), (i + 1) / float(n)
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z0 + 0.075), (x0, y0, z0 + 0.075), (x0, y1, z1 + 0.012), (x1, y1, z1 + 0.012)]
        kati(g, v, [[0, 1, 2, 3], [3, 2, 5, 4], [0, 3, 4], [1, 5, 2]], [CT2, CT, CT2, CT2])
    m = 3
    for j in range(m):
        x = x0 + (x1 - x0) * (j + 0.5) / m
        obox(g, (x, A / 2 + 0.01, 0.5 + 0.05), (0.045, 0, 0), (0, A / 2 - 0.02, 0.5 - 0.014), (0, -0.012, 0.017), CT2, ("1-", "1+"))


@parca("cati", "Çatı karosu: eğim (kademeli, oluklu kiremit)")
def cati_egim(g):
    _cati_yuzu(g, 0, 0, 1, 1, 0)
    _kiremit(g)


def _mahya(g, p0, p1, n=4):
    """Mahya kiremitleri: sırt boyunca bindirmeli yarım boru parçaları."""
    for i in range(n):
        a = tuple(p0[k] + (p1[k] - p0[k]) * i / n for k in range(3))
        b = tuple(p0[k] + (p1[k] - p0[k]) * (i + 0.86) / n for k in range(3))
        cubuk(g, (a[0], a[1], a[2] + 0.02), (b[0], b[1], b[2] + 0.05), 0.17, CT2, 0.11)


@parca("cati", "Çatı karosu: dış köşe (kırma, mahya kiremitli)")
def cati_kose(g):
    _cati_yuzu(g, 0, 0, 1, 0, 0)
    _mahya(g, (0, 0, 0.03), (A, A, 1.03))


@parca("cati", "Çatı karosu: semer (mahya kiremitli)")
def cati_semer(g):
    _cati_yuzu(g, 1, 0, 1, 0, 1)
    _mahya(g, (0, 0, 1.03), (A, A, 1.03), 3)


@parca("ayrinti", "Baca (tuğla, başlıklı, çift künk)")
def baca(g):
    kutu(g, -0.3, 0.3, -0.25, 0.25, -1.2, 1.5, TUGLA)
    for j in range(6):                                                                         # tuğla sıraları (derz)
        zz = 0.1 + j * 0.22
        kutu(g, -0.305, 0.305, -0.255, 0.255, zz, zz + 0.022, TUGLA2, atla=("zn", "zp"))
    kutu(g, -0.34, 0.34, -0.29, 0.29, 1.2, 1.3, TUGLA2, atla=())
    kutu(g, -0.38, 0.38, -0.33, 0.33, 1.5, 1.62, SILME, atla=())
    kutu(g, -0.33, 0.33, -0.28, 0.28, 1.62, 1.68, SILME2, atla=())
    for sx in (-0.14, 0.14):
        dsil(g, sx, 0, 1.68, 2.02, 0.1, 6, TUGLA2, r1=0.085, kapak=(False, True), kapak_mat=DEMIR)
        dsil(g, sx, 0, 2.02, 2.07, 0.12, 6, TUGLA, kapak=(True, True))


@parca("ayrinti", "Çatı penceresi (çıkıntılı, alınlıklı)")
def cati_penceresi(g):
    kutu(g, -0.58, 0.58, 0.18, 1.6, 0.0, 1.2, D, atla=("zn", "yp"))
    kutu(g, -0.64, 0.64, 0.12, 0.2, 0.0, 0.1, SILME2, atla=())                                 # denizlik
    prizma(g, [(-0.78, 0.04, 1.2), (0.78, 0.04, 1.2), (0, 0.04, 1.86)], (0, 1.6, 0), CT)
    prizma(g, [(-0.6, 0.02, 1.26), (0.6, 0.02, 1.26), (0, 0.02, 1.74)], (0, 0.05, 0), SILME)   # alınlık yüzü
    kutu(g, -0.82, 0.82, 0.0, 0.1, 1.14, 1.22, SILME2, atla=())                                # saçak tahtası
    kutu(g, -0.36, 0.36, 0.15, 0.18, 0.28, 1.02, CAM)
    kutu(g, -0.36, 0.36, 0.13, 0.15, 0.8, 1.02, PERDE[0], atla=())
    for a, b, p, q in ((-0.46, -0.36, 0.2, 1.12), (0.36, 0.46, 0.2, 1.12), (-0.46, 0.46, 0.2, 0.28), (-0.46, 0.46, 1.02, 1.12), (-0.025, 0.025, 0.28, 1.02), (-0.36, 0.36, 0.62, 0.67)):
        kutu(g, a, b, 0.1, 0.18, p, q, SILME, atla=())
    meyve(g, 0.0, 0.3, 1.86, 0.07, PIRINC, n=5, rz=0.22)                                       # tepe süsü


@parca("zemin", "Tabela bandı (çerçeveli, kaz boynu lambalı)")
def tabela_bant(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, 0, 0.13, 2.3, 2.78, VR)
    c.kutu(g, 0.0, HUCRE, 0, 0.17, 2.78, 2.85, SILME)
    c.kutu(g, 0.0, HUCRE, 0, 0.17, 2.25, 2.3, SILME)
    cubuk(g, c.p(1.4, 0.15, 2.9), c.p(1.4, 0.42, 3.0), 0.03, DEMIR)                            # kaz boynu lamba
    cubuk(g, c.p(1.4, 0.42, 3.0), c.p(1.4, 0.5, 2.88), 0.03, DEMIR)
    p = c.p(1.4, 0.5, 2.8)
    dsil(g, p[0], p[1], 2.78, 2.9, 0.11, 6, DEMIR, r1=0.04, kapak=(False, True))
    meyve(g, p[0], p[1], 2.74, 0.05, ISIK, n=5, rz=0.05)


@parca("zemin", "Tente (çizgili, dilimli etekli)")
def tente(g):
    c = on()
    n = 7
    for i in range(n):
        a, b = 0.06 + (HUCRE - 0.12) * i / n, 0.06 + (HUCRE - 0.12) * (i + 1) / n
        m = TN if i % 2 == 0 else SILME
        pts = [c.p(a, 0.1, 2.3), c.p(b, 0.1, 2.3), c.p(b, 1.0, 1.98), c.p(a, 1.0, 1.98)]
        q = [(p[0], p[1], p[2] - 0.035) for p in pts]
        kati(g, pts + q, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], m)
        # dilimli etek: dikdörtgen + altında yarım yuvarlak (üçgen dilim)
        c.kutu(g, a, b, 0.98, 1.0, 1.86, 1.98, m)
        um = (a + b) / 2
        prizma(g, [c.p(a, 0.98, 1.86), c.p(b, 0.98, 1.86), c.p(um + (b - a) * 0.28, 0.98, 1.76), c.p(um - (b - a) * 0.28, 0.98, 1.76)],
               (c.n[0] * 0.02, c.n[1] * 0.02, 0), m)
    for uu in (0.08, HUCRE - 0.08):
        cubuk(g, c.p(uu, 0.05, 1.9), c.p(uu, 0.95, 1.99), 0.03, DEMIR)
        cubuk(g, c.p(uu, 0.05, 1.55), c.p(uu, 0.95, 1.97), 0.025, DEMIR)                       # payanda
    c.kutu(g, 0.04, HUCRE - 0.04, 0.02, 0.12, 2.17, 2.26, METAL)                               # tente / kepenk kutusu (tabelanın altında)


def _vitrin_urun(g, c, u0, u1, z, rnd):
    """Vitrin içi: alçak raf + ürün dizisi (camın hemen önünde)."""
    c.kutu(g, u0, u1, 0.02, 0.07, z, z + 0.04, SILME2)
    uu = u0 + 0.06
    renk = ("#d94f3d", "#e8a23a", "#f2d04a", "#5a9a4a", "#2f7d8c", "#8a4a6b", "#f4f0e6", "#7ab8d6")
    while uu < u1 - 0.14:
        w = rnd.uniform(0.11, 0.2)
        c.kutu(g, uu, uu + w, 0.022, 0.06, z + 0.04, z + 0.04 + rnd.uniform(0.14, 0.34), PM("Urun", rnd.choice(renk)))
        uu += w + 0.05


@parca("zemin", "Dükkân vitrini (ürün dizili)")
def vitrin(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.09, 0.0, 0.5, VR)                                       # kaide panosu
    c.kutu(g, 0.27, HUCRE - 0.27, 0.09, 0.11, 0.1, 0.4, SILME2)
    c.kutu(g, 0.33, HUCRE - 0.33, 0.11, 0.12, 0.16, 0.34, VR)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.02, 0.5, 2.15, VIT)
    for uu in (0.15, 1.34, HUCRE - 0.27):
        c.kutu(g, uu, uu + 0.12, 0, 0.1, 0.5, 2.15, SILME)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.1, 2.15, 2.28, SILME)
    c.kutu(g, 0.27, HUCRE - 0.27, 0.02, 0.06, 1.62, 1.68, SILME)
    rnd = random.Random(21)
    _vitrin_urun(g, c, 0.28, 1.33, 0.5, rnd)
    _vitrin_urun(g, c, 1.47, HUCRE - 0.28, 0.5, rnd)
    c.kutu(g, 0.4, 1.2, 0.02, 0.03, 1.72, 2.1, PERDE[0])                                       # üst camlarda yarım perde
    c.kutu(g, 1.6, 2.4, 0.02, 0.03, 1.72, 2.1, PERDE[0])
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.16, 0.5, 0.55, SILME2)                                    # vitrin eşiği


@parca("zemin", "Geniş vitrin (tek cam, ürün dizili, kampanya kâğıtlı)")
def vitrin_genis(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.09, 0.0, 0.3, VR)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.02, 0.3, 2.15, VIT)
    for uu in (0.1, HUCRE - 0.2):
        c.kutu(g, uu, uu + 0.1, 0, 0.1, 0.3, 2.15, SILME)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.1, 2.15, 2.28, SILME)
    c.kutu(g, 0.06, HUCRE - 0.06, 0, 0.15, 0.3, 0.35, SILME2)
    c.kutu(g, 0.5, 1.1, 0.02, 0.03, 1.1, 1.7, PM("Afis", "#f5c84a"))                           # kampanya kâğıdı
    c.kutu(g, 0.56, 1.04, 0.03, 0.04, 1.45, 1.58, VR)
    c.kutu(g, 0.56, 1.04, 0.03, 0.04, 1.2, 1.26, DEMIR)
    _vitrin_urun(g, c, 0.24, HUCRE - 0.24, 0.35, random.Random(22))
    for uu in (0.7, 1.4, 2.1):                                                                 # vitrin spotları
        c.kutu(g, uu - 0.05, uu + 0.05, 0.02, 0.07, 2.06, 2.13, ISIK)


@parca("zemin", "Vitrinli cam kapı (üst ışıklıklı, zilli)")
def kapi_vitrin(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.15, 1.2, 0, 0.09, 0.0, 0.5, VR)
    c.kutu(g, 0.15, 1.2, 0, 0.02, 0.5, 2.15, VIT)
    c.kutu(g, 0.15, 0.27, 0, 0.1, 0.5, 2.15, SILME)
    c.kutu(g, 1.2, 1.32, 0, 0.11, 0.0, 2.28, SILME)
    c.kutu(g, 2.5, 2.62, 0, 0.11, 0.0, 2.28, SILME)
    c.kutu(g, 0.15, 2.62, 0, 0.11, 2.15, 2.28, SILME)
    _vitrin_urun(g, c, 0.28, 1.19, 0.5, random.Random(23))
    c.kutu(g, 1.32, 2.5, 0, 0.02, 0.12, 1.86, VIT)                                             # kapı camı
    c.kutu(g, 1.32, 2.5, 0, 0.02, 1.92, 2.15, CAM)                                             # üst ışıklık
    c.kutu(g, 1.32, 2.5, 0.02, 0.07, 1.86, 1.92, SILME)
    c.kutu(g, 1.32, 2.5, 0.02, 0.06, 0.12, 0.45, VR)
    c.kutu(g, 1.38, 2.44, 0.06, 0.07, 0.18, 0.39, SILME2)
    c.kutu(g, 1.32, 2.5, 0.02, 0.06, 1.1, 1.17, VR)
    c.kutu(g, 2.3, 2.38, 0.03, 0.1, 1.0, 1.3, PIRINC)
    c.kutu(g, 1.6, 2.2, 0.02, 0.03, 1.3, 1.5, PM("Afis", "#f4f0e6"))                           # "AÇIK" kartı
    c.kutu(g, 1.2, 2.62, 0, 0.42, 0.0, 0.12, TAS)
    c.kutu(g, 1.26, 2.56, 0.42, 0.66, 0.0, 0.06, TAS2)
    cubuk(g, c.p(2.7, 0.0, 2.1), c.p(2.7, 0.2, 2.1), 0.025, DEMIR)                             # kapı zili
    p = c.p(2.7, 0.2, 2.0)
    dsil(g, p[0], p[1], 1.96, 2.08, 0.07, 6, PIRINC, r1=0.02, kapak=(False, True))


def _basamak_korkuluk(g, c, u, o0, o1, z0, z1):
    cubuk(g, c.p(u, o0, z0 + 0.85), c.p(u, o1, z1 + 0.85), 0.04, DEMIR)
    for o, z in ((o0, z0), (o1, z1)):
        cubuk(g, c.p(u, o, z), c.p(u, o, z + 0.85), 0.035, DEMIR)
    p = c.p(u, o1, z1 + 0.85)
    meyve(g, p[0], p[1], p[2], 0.045, PIRINC, n=5)


def _saksi_cifti(g, c, ua, ub, o):
    for uu, ci in ((ua, 0), (ub, 3)):
        p = c.p(uu, o, 0)
        dsil(g, p[0], p[1], 0.0, 0.34, 0.13, 6, SAKSI, r1=0.17, kapak=(False, True), kapak_mat=AHSAP2)
        top(g, (p[0], p[1], 0.62), 0.2, 0.2, 0.3, YAPRAK)
        meyve(g, p[0], p[1], 0.86, 0.07, CICEK[ci], n=5)


@parca("zemin", "Ahşap kapı (panelli, üst ışıklıklı, kanopili, basamaklı)")
def kapi_ahsap(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.72, 2.08, 0, 0.1, 0.0, 2.62, SILME)                                            # söve
    c.kutu(g, 0.86, 1.94, 0, 0.04, 0.24, 2.1, VR)                                              # kanat
    for a, b in ((0.94, 1.36), (1.44, 1.86)):                                                  # paneller
        c.kutu(g, a, b, 0.04, 0.06, 0.34, 1.0, D2)
        c.kutu(g, a + 0.05, b - 0.05, 0.06, 0.07, 0.4, 0.94, VR)
        c.kutu(g, a, b, 0.04, 0.06, 1.1, 1.98, D2)
        c.kutu(g, a + 0.05, b - 0.05, 0.06, 0.07, 1.16, 1.92, VR)
    c.kutu(g, 1.74, 1.82, 0.06, 0.12, 1.02, 1.1, PIRINC)                                       # tokmak
    c.kutu(g, 1.25, 1.55, 0.06, 0.075, 1.3, 1.38, PIRINC)                                      # mektup ağzı
    c.kutu(g, 0.86, 1.94, 0, 0.02, 2.16, 2.5, CAM)                                             # üst ışıklık
    c.kutu(g, 0.86, 1.94, 0.02, 0.06, 2.1, 2.16, SILME)
    for uu in (1.22, 1.58):
        c.kutu(g, uu - 0.02, uu + 0.02, 0.02, 0.05, 2.16, 2.5, SILME)
    c.kutu(g, 0.55, 2.25, 0, 0.62, 0.0, 0.12, TAS)                                             # iki basamak
    c.kutu(g, 0.62, 2.18, 0, 0.36, 0.12, 0.24, TAS3)
    c.kutu(g, 0.5, 2.3, 0, 0.7, 2.68, 2.76, VR)                                                # kanopi
    c.kutu(g, 0.46, 2.34, 0, 0.74, 2.76, 2.8, SILME)
    for uu in (0.6, 2.1):
        prizma(g, [c.p(uu, 0.0, 2.68), c.p(uu, 0.58, 2.68), c.p(uu, 0.0, 2.2)], (c.u[0] * 0.1, c.u[1] * 0.1, 0), SILME2)
    p = c.p(2.38, 0.18, 1.9)                                                                   # duvar feneri
    kutu(g, p[0] - 0.07, p[0] + 0.07, p[1] - 0.07, p[1] + 0.07, 1.9, 2.12, ISIK, atla=())
    kutu(g, p[0] - 0.1, p[0] + 0.1, p[1] - 0.1, p[1] + 0.1, 2.12, 2.16, DEMIR, atla=())
    kutu(g, p[0] - 0.05, p[0] + 0.05, p[1] - 0.05, p[1] + 0.05, 1.86, 1.9, DEMIR, atla=())
    c.kutu(g, 2.36, 2.4, 0, 0.18, 2.16, 2.2, DEMIR)
    c.kutu(g, 0.32, 0.6, 0, 0.03, 1.55, 1.75, PM("Emaye", "#3d5a8a"))                          # ev numarası
    c.kutu(g, 0.39, 0.53, 0.03, 0.04, 1.6, 1.7, SILME)
    c.kutu(g, 0.3, 0.62, 0, 0.14, 1.0, 1.32, VR)                                               # posta kutusu
    c.kutu(g, 0.34, 0.58, 0.14, 0.15, 1.22, 1.26, DEMIR)
    _saksi_cifti(g, c, 0.36, 2.44, 0.42)


@parca("konut", "Merdivenli kapı (sıra ev: korkuluklu basamak, üst ışıklık)")
def kapi_merdivenli(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.82, 1.98, 0, 0.1, 0.5, 2.82, SILME)
    c.kutu(g, 0.95, 1.85, 0.02, 0.06, 0.5, 2.3, VR)
    for a, b in ((1.02, 1.36), (1.44, 1.78)):
        c.kutu(g, a, b, 0.06, 0.075, 0.62, 1.3, D2)
        c.kutu(g, a, b, 0.06, 0.075, 1.42, 2.2, D2)
    c.kutu(g, 0.95, 1.85, 0.02, 0.04, 2.36, 2.72, CAM)
    c.kutu(g, 1.38, 1.42, 0.04, 0.06, 2.36, 2.72, SILME)
    c.kutu(g, 1.68, 1.75, 0.06, 0.12, 1.35, 1.45, PIRINC)
    c.kutu(g, 0.6, 2.2, 0, 0.8, 0.0, 0.5, TAS)
    for i in range(3):
        c.kutu(g, 0.7, 2.1, 0.8 + i * 0.28, 1.08 + i * 0.28, 0.0, 0.5 - (i + 1) * 0.125, TAS3 if i % 2 else TAS2)
    for uu in (0.66, 2.14):
        _basamak_korkuluk(g, c, uu, 0.72, 1.6, 0.5, 0.06)
    c.kutu(g, 0.7, 2.1, 0, 0.5, 2.88, 2.94, SILME2)                                            # küçük saçak
    c.kutu(g, 2.2, 2.46, 0, 0.03, 1.6, 1.8, PM("Emaye", "#3d5a8a"))
    p = c.p(0.5, 0.16, 2.0)
    kutu(g, p[0] - 0.07, p[0] + 0.07, p[1] - 0.07, p[1] + 0.07, 2.0, 2.2, ISIK, atla=())
    kutu(g, p[0] - 0.1, p[0] + 0.1, p[1] - 0.1, p[1] + 0.1, 2.2, 2.24, DEMIR, atla=())


DUZ_VARYANT = ["duvar_duz_tugla", "duvar_duz_kutu"]


def duz_varyant(x, y, i, k, tohum):
    """Düz apartman duvarının varyantı (altıda bir tuğla yamalı, altıda bir klimalı / kutulu). C#: AtolyeKurucu.DuzVaryant."""
    v = karma(x * 4 + i, y, k, tohum + 61) % 6
    return DUZ_VARYANT[v] if v < len(DUZ_VARYANT) else "duvar_duz"


# ---------------------------------------------------------------- iç mekân (zemin kat; çatı kalkınca görünür)
# Mobilya parçaları bir hücreye sığar; ön yüzü (−Y) müşterinin durduğu taraf (kapı koridoruna bakar), arkası hücrenin dibinde.

def _ic(aciklama):
    return parca("ic", aciklama)


def _urunler(g, x0, x1, y, z, rnd, h=0.24, d=0.16, w0=0.2, w1=0.42):
    renk = ("#d94f3d", "#e8a23a", "#f2d04a", "#5a9a4a", "#2f7d8c", "#3d5a8a", "#8a4a6b", "#f4f0e6", "#7ab8d6", "#e07a9a")
    x = x0
    while x < x1 - 0.12:
        w = rnd.uniform(w0, w1)
        kutu(g, x, min(x1, x + w) - 0.03, y - d, y, z, z + rnd.uniform(h * 0.6, h), PM("Urun", rnd.choice(renk)), atla=("zn",))
        x += w


@_ic("Zemin: karo")
def ic_zemin_karo(g):
    kutu(g, -A, A, -A, A, 0.0, 0.03, PM("Karo", "#efe6d2"), atla=("zn",))
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                g.yuz([(-A + i * 0.7, -A + j * 0.7, 0.034), (-A + (i + 1) * 0.7, -A + j * 0.7, 0.034), (-A + (i + 1) * 0.7, -A + (j + 1) * 0.7, 0.034), (-A + i * 0.7, -A + (j + 1) * 0.7, 0.034)], PM("Karo", "#a9cfc6"))
    g.sid += 1


@_ic("Zemin: ahşap")
def ic_zemin_ahsap(g):
    for i in range(5):
        kutu(g, -A + i * 0.56, -A + (i + 1) * 0.56, -A, A, 0.0, 0.03 + 0.002 * (i % 2), PM("Parke", "#d9b58a" if i % 2 else "#cfa878"), atla=("zn",))


@_ic("Zemin: beton")
def ic_zemin_beton(g):
    kutu(g, -A, A, -A, A, 0.0, 0.03, PM("Beton", "#cfcac0"), atla=("zn",))
    kutu(g, -0.06, 0.06, -A, A, 0.03, 0.034, PM("Beton", "#e8d27a"), atla=("zn",))


# u347 (C1d): ahır içi. Eskiden ahırlar "konut" türündeydi, içine oturma odası, çalışma masası ve kitaplık kuruluyordu.
@_ic("Ahır bölmesi: tahta ara duvarlar, alçak kapı, samanlı taban, yemlik")
def ic_ahir_bolme(g):
    ah = PM("Ahsap", "#8a6a48")
    sm = PM("Saman", "#d6b85e")
    kutu(g, -1.3, 1.3, 0.05, A - 0.05, 0.03, 0.06, sm, atla=("zn",))                      # saman serili taban
    for x in (-1.36, 1.3):                                                                # ara duvarlar (1.3 m)
        kutu(g, x, x + 0.06, 0.0, A - 0.02, 0.0, 1.3, ah)
        kutu(g, x - 0.02, x + 0.08, -0.04, 0.04, 0.0, 1.45, ah)                           # dikme
    for z in (0.35, 0.8):                                                                  # önde alçak kapı (iki tahta)
        kutu(g, -1.3, 1.3, -0.02, 0.02, z, z + 0.16, ah)
    kutu(g, -0.7, 0.7, A - 0.42, A - 0.05, 0.75, 0.95, ah)                                # yemlik
    kutu(g, -0.66, 0.66, A - 0.38, A - 0.09, 0.95, 1.05, sm)


@_ic("Saman istifi (ahır içi, köşeli balyalar)")
def ic_saman_istif(g):
    sm = PM("Saman", "#d6b85e")
    sm2 = PM("Saman", "#c4a450")
    for j, (x, y, z) in enumerate(((-0.9, 0.55, 0.0), (0.1, 0.55, 0.0), (-0.9, 1.0, 0.0), (0.1, 1.0, 0.0), (-0.4, 0.75, 0.42))):
        kutu(g, x, x + 0.9, y, y + 0.42, z, z + 0.42, sm if j % 2 == 0 else sm2)
        kutu(g, x + 0.2, x + 0.23, y - 0.005, y + 0.425, z + 0.02, z + 0.4, sm2)            # bağ ipleri
        kutu(g, x + 0.67, x + 0.7, y - 0.005, y + 0.425, z + 0.02, z + 0.4, sm2)


@_ic("Tavan lambası (sarkıt)")
def ic_lamba(g):
    cubuk(g, (0, 0, KAT - 0.05), (0, 0, KAT - 0.6), 0.025, DEMIR)
    dsil(g, 0, 0, KAT - 0.82, KAT - 0.6, 0.26, 8, VR, r1=0.07, kapak=(False, True))
    meyve(g, 0, 0, KAT - 0.84, 0.09, ISIK, n=6, rz=-0.1)


@_ic("Kasa bankosu")
def ic_kasa(g):
    kutu(g, -1.1, 1.1, 0.0, 0.6, 0.0, 1.0, VR)
    kutu(g, -1.15, 1.15, -0.05, 0.65, 1.0, 1.05, AHSAP, atla=())
    kutu(g, 0.45, 0.9, 0.12, 0.5, 1.05, 1.18, PM("Kasa", "#4a4550"))
    kutu(g, 0.49, 0.85, 0.4, 0.48, 1.18, 1.46, PM("Kasa", "#4a4550"))
    kutu(g, 0.53, 0.81, 0.39, 0.4, 1.24, 1.41, ISIK, atla=())
    kutu(g, -0.9, -0.5, 0.15, 0.45, 1.05, 1.1, PM("Metal", "#c9ccd0"))
    _urunler(g, -1.0, 1.0, -0.05, 0.25, random.Random(2), 0.14, 0.1)


@_ic("Market rafı (çift yüzlü)")
def ic_raf(g):
    kutu(g, -1.15, 1.15, -0.05, 0.75, 0.0, 0.1, SILME2)
    kutu(g, -1.15, 1.15, 0.32, 0.38, 0.1, 1.5, SILME2)
    rnd = random.Random(7)
    for i, z in enumerate((0.12, 0.55, 0.98)):
        dd = 0.36 - i * 0.07
        kutu(g, -1.15, 1.15, 0.35 - dd, 0.35 + dd, z - 0.03, z, SILME, atla=())
        _urunler(g, -1.1, 1.1, 0.35 - dd + 0.18, z, rnd, w0=0.4, w1=0.7)
        _urunler(g, -1.1, 1.1, 0.35 + dd, z, rnd, w0=0.4, w1=0.7)


@_ic("Soğutucu dolap")
def ic_sogutucu(g):
    kutu(g, -1.2, 1.2, 0.5, 1.2, 0.0, 2.0, SILME)
    kutu(g, -1.1, 1.1, 0.48, 0.5, 0.3, 1.7, ISIK, atla=())
    kutu(g, -1.2, 1.2, 0.44, 0.5, 1.7, 2.0, PM("Sogutucu", "#5f8fb8"))
    rnd = random.Random(4)
    for z in (0.32, 0.78, 1.24):
        kutu(g, -1.1, 1.1, 0.3, 0.5, z - 0.03, z, PM("Metal", "#c9ccd0"), atla=())
        for i in range(6):
            kutu(g, -1.02 + i * 0.36, -0.76 + i * 0.36, 0.34, 0.46, z, z + 0.3, PM("Sise", rnd.choice(("#c8453f", "#7fb86a", "#e0a04a", "#bcd6f0", "#6b4a35"))), atla=("zn", "yp"))
    for x in (-1.2, -0.02, 1.16):
        kutu(g, x, x + 0.06, 0.28, 0.5, 0.25, 1.75, PM("Metal", "#9aa3ab"))


@_ic("Meyve sebze standı")
def ic_manav(g):
    for i, (z, y) in enumerate(((0.35, 0.0), (0.6, 0.45), (0.85, 0.9))):
        kutu(g, -1.1, 1.1, y, y + 0.45, 0.0, z, AHSAP)
        for k in range(4):
            x = -0.82 + k * 0.55
            kutu(g, x - 0.24, x + 0.24, y + 0.04, y + 0.41, z, z + 0.1, PM("Ahsap", "#b08a62"))
            for a in range(2):
                meyve(g, x - 0.11 + a * 0.22, y + 0.22, z + 0.1, 0.11, PM("Meyve", ("#d8402f", "#f08a2a", "#8ab84a", "#f2d04a", "#7a3a6a")[(i * 2 + k) % 5]), n=5)


@_ic("Sipariş tezgâhı (menü panolu)")
def ic_tezgah(g):
    kutu(g, -1.2, 1.2, 0.0, 0.55, 0.0, 1.0, VR)
    kutu(g, -1.25, 1.25, -0.05, 0.6, 1.0, 1.05, SILME, atla=())
    for x in (-0.7, 0.5):
        kutu(g, x - 0.18, x + 0.18, 0.15, 0.4, 1.05, 1.3, PM("Kasa", "#4a4550"))
    kutu(g, -1.2, 1.2, 1.25, 1.32, 1.9, 2.6, PM("Tahta", "#4a5a52"))
    for i in range(3):
        kutu(g, -1.05 + i * 0.75, -0.45 + i * 0.75, 1.24, 1.25, 2.0, 2.5, (ISIK, SILME, PM("Afis", "#f5c84a"))[i], atla=())
    kutu(g, -0.45, -0.1, 0.1, 0.4, 1.05, 1.12, PM("Tepsi", "#c8553f"))


@_ic("Mutfak (ızgara, fritöz, davlumbaz)")
def ic_mutfak(g):
    mt = PM("Metal", "#c9ccd0")
    kutu(g, -1.2, 1.2, 0.6, 1.3, 0.0, 0.9, mt)
    kutu(g, -1.1, -0.2, 0.7, 1.2, 0.9, 0.94, PM("Izgara", "#4a4550"), atla=())
    for i in range(3):
        meyve(g, -0.9 + i * 0.3, 0.95, 0.94, 0.1, PM("Simge", "#7a4a35"))
    for x in (0.2, 0.75):
        kutu(g, x, x + 0.4, 0.75, 1.15, 0.9, 1.0, PM("Yag", "#e0b45a"), atla=("zn",))
    kutu(g, -1.2, 1.2, 0.5, 1.35, 2.0, 2.4, mt)
    kutu(g, -0.3, 0.3, 0.8, 1.2, 2.4, KAT, mt)


@_ic("Masa ve dört sandalye")
def ic_masa(g):
    kutu(g, -0.5, 0.5, 0.2, 1.0, 0.7, 0.76, SILME, atla=())
    cubuk(g, (0, 0.6, 0), (0, 0.6, 0.7), 0.1, DEMIR)
    for sx, sy in ((-0.8, 0.6), (0.8, 0.6)):
        kutu(g, sx - 0.2, sx + 0.2, sy - 0.2, sy + 0.2, 0.0, 0.45, VR)
        kutu(g, sx + (0.14 if sx > 0 else -0.2), sx + (0.2 if sx > 0 else -0.14), sy - 0.2, sy + 0.2, 0.45, 0.95, VR)
    dsil(g, 0.15, 0.6, 0.76, 0.9, 0.05, 6, PM("Cicek", "#f5c84a"), kapak=(False, True))


@_ic("Taş fırın (pizza)")
def ic_tas_firin(g):
    tg = PM("Tugla", "#c98a72")
    kutu(g, -0.9, 0.9, 0.4, 1.3, 0.0, 0.9, TAS)
    dsil(g, 0, 0.85, 0.9, 1.5, 0.85, 8, tg, r1=0.5, kapak=(False, True))
    kutu(g, -0.3, 0.3, 0.02, 0.1, 0.95, 1.3, PM("Ates", "#f08a2a"))
    kutu(g, -0.25, 0.25, 0.7, 1.0, 1.5, KAT, tg)
    cubuk(g, (0.5, -0.2, 0.9), (1.1, 0.3, 0.2), 0.05, AHSAP)
    meyve(g, -1.05, 0.5, 0.0, 0.3, PM("Simge", "#f0c060"), n=8, rz=0.08)


@_ic("Döner ocağı ve tezgâh")
def ic_doner(g):
    mt = PM("Metal", "#c9ccd0")
    kutu(g, -1.2, 1.2, 0.2, 0.8, 0.0, 1.05, mt)
    dsil(g, -0.7, 0.5, 1.05, 1.1, 0.25, 8, mt, kapak=(True, True))
    dsil(g, -0.7, 0.5, 1.1, 1.9, 0.2, 8, PM("Simge", "#a8603a"), r1=0.12, kapak=(False, True))
    cubuk(g, (-0.7, 0.5, 1.05), (-0.7, 0.5, 2.1), 0.03, DEMIR)
    kutu(g, -1.05, -0.35, 0.8, 0.86, 1.05, 2.0, PM("Ates", "#f08a2a"))
    for i in range(3):
        kutu(g, 0.35 + i * 0.28, 0.58 + i * 0.28, 0.3, 0.7, 1.05, 1.12, PM("Meyve", ("#d8402f", "#8ab84a", "#f4f0e6")[i]), atla=("zn",))


@_ic("Sushi barı ve tabureler")
def ic_sushi(g):
    kutu(g, -1.2, 1.2, 0.5, 1.0, 0.0, 1.0, AHSAP2)
    kutu(g, -1.25, 1.25, 0.4, 1.05, 1.0, 1.05, PM("Ahsap", "#d9b58a"), atla=())
    for i in range(6):
        kutu(g, -1.0 + i * 0.36, -0.78 + i * 0.36, 0.55, 0.7, 1.05, 1.1, PM("Simge", ("#f0a090", "#f4f0e6", "#7fb86a")[i % 3]), atla=("zn",))
    for i in range(3):
        dsil(g, -0.8 + i * 0.8, 0.0, 0.0, 0.62, 0.05, 6, DEMIR, kapak=(False, False))
        dsil(g, -0.8 + i * 0.8, 0.0, 0.62, 0.7, 0.2, 8, VR, kapak=(True, True))


@_ic("Bar tezgâhı, musluklar, şişe rafı")
def ic_bar(g):
    kutu(g, -1.25, 1.25, 0.3, 0.8, 0.0, 1.05, AHSAP2)
    kutu(g, -1.3, 1.3, 0.22, 0.86, 1.05, 1.1, AHSAP, atla=())
    for x in (-0.75, -0.45, 0.65):
        cubuk(g, (x, 0.6, 1.1), (x, 0.6, 1.4), 0.05, PIRINC)
        cubuk(g, (x, 0.6, 1.38), (x, 0.45, 1.34), 0.04, PIRINC)
    rnd = random.Random(9)
    for z in (1.3, 1.75):
        kutu(g, -1.2, 1.2, 1.15, 1.38, z - 0.04, z, AHSAP, atla=())
        for i in range(10):
            dsil(g, -1.05 + i * 0.23, 1.26, z, z + 0.32, 0.06, 5, PM("Sise", rnd.choice(("#6b4a35", "#7fb86a", "#e0a04a", "#c8453f"))), r1=0.03, kapak=(False, True))
    for i in range(3):
        dsil(g, -0.8 + i * 0.8, -0.15, 0.0, 0.7, 0.05, 6, DEMIR, kapak=(False, False))
        dsil(g, -0.8 + i * 0.8, -0.15, 0.7, 0.78, 0.2, 8, AHSAP, kapak=(True, True))


@_ic("Kahve tezgâhı (makine, pasta dolabı)")
def ic_kahve(g):
    kutu(g, -1.2, 1.2, 0.3, 0.85, 0.0, 0.95, VR)
    kutu(g, -1.25, 1.25, 0.24, 0.9, 0.95, 1.0, AHSAP, atla=())
    kutu(g, 0.35, 1.05, 0.4, 0.8, 1.0, 1.5, PM("Metal", "#c9ccd0"))
    kutu(g, 0.45, 0.95, 0.36, 0.4, 1.1, 1.25, DEMIR)
    kutu(g, -1.1, 0.1, 0.32, 0.8, 1.0, 1.45, VIT)
    for i in range(4):
        meyve(g, -0.95 + i * 0.3, 0.3, 1.0, 0.1, PM("Simge", ("#f0b0c0", "#7a4a35", "#f5e6c0", "#e0a04a")[i]), n=8, rz=0.14)
    kutu(g, -1.2, 1.2, 1.25, 1.32, 1.9, 2.5, PM("Tahta", "#4a5a52"))


@_ic("Koltuk ve sehpa")
def ic_koltuk(g):
    kutu(g, -0.9, 0.9, 0.7, 1.25, 0.0, 0.45, VR)
    kutu(g, -0.9, 0.9, 1.1, 1.3, 0.45, 0.95, VR)
    for sx in (-1.0, 0.86):
        kutu(g, sx, sx + 0.14, 0.7, 1.3, 0.0, 0.62, VR)
    kutu(g, -0.4, 0.4, 0.0, 0.4, 0.0, 0.4, AHSAP)
    kutu(g, -0.15, 0.1, 0.1, 0.3, 0.4, 0.43, SILME, atla=())


@_ic("Ekmek rafı")
def ic_ekmek(g):
    kutu(g, -1.2, 1.2, 1.0, 1.3, 0.0, 2.0, AHSAP)
    for z in (0.5, 1.0, 1.5):
        kutu(g, -1.15, 1.15, 0.6, 1.0, z - 0.04, z, PM("Ahsap", "#d9b58a"), atla=())
        for i in range(6):
            meyve(g, -0.95 + i * 0.38, 0.8, z, 0.15, PM("Simge", ("#d9a05a", "#c98a4a", "#e0b070")[i % 3]), n=6, rz=0.16)
    kutu(g, -1.2, 1.2, 0.0, 0.5, 0.0, 0.9, VIT)
    kutu(g, -1.2, 1.2, 0.0, 0.5, 0.9, 0.95, SILME, atla=())


@_ic("Et tezgâhı (soğutmalı, asılı etler)")
def ic_et(g):
    kutu(g, -1.2, 1.2, 0.2, 0.8, 0.0, 0.8, SILME)
    kutu(g, -1.2, 1.2, 0.2, 0.8, 0.8, 1.05, VIT)
    for i in range(5):
        kutu(g, -1.0 + i * 0.43, -0.7 + i * 0.43, 0.18, 0.2, 0.84, 1.0, PM("Simge", ("#c8453f", "#e08a80", "#a8342f")[i % 3]), atla=())
    cubuk(g, (-1.2, 1.2, 2.2), (1.2, 1.2, 2.2), 0.04, DEMIR)
    for i in range(5):
        dsil(g, -0.9 + i * 0.45, 1.2, 1.5, 2.15, 0.1, 5, PM("Simge", "#b84a3a"), r1=0.05, kapak=(True, False))


@_ic("Çiçek standı")
def ic_cicek(g):
    for i, (z, y) in enumerate(((0.3, 0.2), (0.6, 0.65), (0.9, 1.05))):
        kutu(g, -1.1, 1.1, y, y + 0.4, 0.0, z, SILME2)
        for k in range(4):
            x = -0.8 + k * 0.53
            dsil(g, x, y + 0.2, z, z + 0.3, 0.13, 6, PM("Metal", "#9aa3ab"), r1=0.17, kapak=(False, True), kapak_mat=YAPRAK)
            for a in range(2):
                meyve(g, x - 0.07 + a * 0.14, y + 0.2, z + 0.34, 0.09, CICEK[(i + k + a) % len(CICEK)], n=5)


@_ic("Kitaplık")
def ic_kitaplik(g):
    kutu(g, -1.2, 1.2, 0.9, 1.3, 0.0, 2.1, AHSAP)
    rnd = random.Random(12)
    for z in (0.1, 0.6, 1.1, 1.6):
        kutu(g, -1.15, 1.15, 0.85, 0.9, z, z + 0.42, AHSAP2, atla=())
        x = -1.1
        while x < 1.05:
            w = rnd.uniform(0.3, 0.55)
            kutu(g, x, x + w - 0.01, 0.72, 0.9, z, z + rnd.uniform(0.28, 0.4), PM("Urun", rnd.choice(("#c8453f", "#3f5f8a", "#6fa968", "#d9a441", "#8a5a78", "#f4f0e6"))), atla=("zn",))
            x += w
    kutu(g, -0.6, 0.6, -0.1, 0.4, 0.0, 0.7, AHSAP2)
    _urunler(g, -0.55, 0.55, 0.3, 0.7, rnd, 0.1, 0.3)


@_ic("Eczane rafı ve banko")
def ic_eczane(g):
    kutu(g, -1.2, 1.2, 1.0, 1.3, 0.0, 2.2, SILME)
    rnd = random.Random(5)
    for z in (0.4, 0.85, 1.3, 1.75):
        kutu(g, -1.15, 1.15, 0.8, 1.0, z - 0.03, z, SILME2, atla=())
        x = -1.1
        while x < 1.0:
            kutu(g, x, x + 0.14, 0.82, 0.98, z, z + rnd.uniform(0.15, 0.3), PM("Urun", rnd.choice(("#f4f0e6", "#7ab8d6", "#8ab84a", "#f0b0c0"))), atla=("zn",))
            x += 0.18
    kutu(g, -1.2, 1.2, 0.0, 0.5, 0.0, 1.0, SILME)
    kutu(g, -1.2, 1.2, -0.02, 0.0, 0.3, 0.7, VR, atla=())
    kutu(g, -0.12, 0.12, -0.04, -0.02, 0.35, 0.65, SILME, atla=())
    kutu(g, -0.25, 0.25, -0.04, -0.02, 0.44, 0.56, SILME, atla=())


@_ic("Kamu bankosu (camlı gişe)")
def ic_gise(g):
    kutu(g, -1.25, 1.25, 0.3, 0.8, 0.0, 1.05, AHSAP)
    kutu(g, -1.25, 1.25, 0.5, 0.54, 1.05, 1.9, VIT)
    for x in (-1.25, -0.02, 1.21):
        kutu(g, x, x + 0.06, 0.46, 0.58, 1.05, 1.95, AHSAP2)
    kutu(g, -1.25, 1.25, 0.44, 0.6, 1.9, 2.0, AHSAP2, atla=())
    kutu(g, -0.3, 0.3, 0.4, 0.46, 2.05, 2.35, PM("Kasa", "#4a4550"))
    kutu(g, -0.2, 0.2, 0.39, 0.4, 2.12, 2.28, ISIK, atla=())


@_ic("Bekleme sandalyeleri")
def ic_bekleme(g):
    for i in range(4):
        x = -0.9 + i * 0.6
        kutu(g, x - 0.24, x + 0.24, 0.8, 1.25, 0.38, 0.45, VR, atla=())
        kutu(g, x - 0.24, x + 0.24, 1.2, 1.27, 0.45, 0.95, VR, atla=())
    for x in (-1.1, 1.1):
        kutu(g, x - 0.04, x + 0.04, 0.85, 1.2, 0.0, 0.38, DEMIR)
    cubuk(g, (-1.1, 1.0, 0.36), (1.1, 1.0, 0.36), 0.05, DEMIR)
    saksi_x = -1.0
    dsil(g, saksi_x, 0.2, 0, 0.35, 0.16, 7, SAKSI, r1=0.2, kapak=(False, True), kapak_mat=AHSAP2)
    top(g, (saksi_x, 0.2, 0.7), 0.28, 0.28, 0.4, YAPRAK)


@_ic("Sedye ve serum")
def ic_sedye(g):
    kutu(g, -0.95, 0.95, 0.5, 1.2, 0.55, 0.7, SILME, atla=())
    kutu(g, 0.55, 0.9, 0.6, 1.1, 0.7, 0.8, PM("Yastik", "#bcd6f0"))
    kutu(g, -0.9, 0.4, 0.52, 1.18, 0.7, 0.74, PM("Yastik", "#a9cfc6"), atla=("zn",))
    for sx in (-0.85, 0.85):
        for sy in (0.6, 1.1):
            cubuk(g, (sx, sy, 0.08), (sx, sy, 0.55), 0.05, PM("Metal", "#c9ccd0"))
            dsil(g, sx, sy, 0.0, 0.1, 0.06, 5, DEMIR)
    cubuk(g, (1.15, 0.4, 0), (1.15, 0.4, 1.8), 0.035, PM("Metal", "#c9ccd0"))
    kutu(g, 1.08, 1.22, 0.36, 0.44, 1.45, 1.75, VIT)


@_ic("Ofis masası")
def ic_ofis(g):
    kutu(g, -0.9, 0.9, 0.5, 1.2, 0.72, 0.78, AHSAP, atla=())
    for sx in (-0.85, 0.75):
        kutu(g, sx, sx + 0.1, 0.55, 1.15, 0.0, 0.72, AHSAP2)
    kutu(g, -0.3, 0.3, 0.9, 0.96, 0.78, 1.2, PM("Kasa", "#4a4550"))
    kutu(g, -0.26, 0.26, 0.89, 0.9, 0.84, 1.16, ISIK, atla=())
    kutu(g, 0.45, 0.8, 0.6, 0.85, 0.78, 0.86, SILME)
    kutu(g, -0.25, 0.25, 1.35, 1.4, 0.0, 0.95, VR)
    kutu(g, -0.25, 0.25, 1.0, 1.4, 0.4, 0.47, VR, atla=())


@_ic("İtfaiye aracı")
def ic_itfaiye(g):
    kr = PM("Arac", "#c8342f")
    kutu(g, -1.2, 1.2, 0.2, 1.2, 0.35, 1.3, kr)
    kutu(g, -1.2, -0.4, 0.2, 1.2, 1.3, 1.9, kr)
    kutu(g, -1.22, -1.2, 0.3, 1.1, 1.35, 1.8, VIT, atla=())
    kutu(g, -1.15, -0.5, 0.18, 0.2, 1.4, 1.8, VIT, atla=())
    for x in (-0.75, 0.7):
        for y in (0.2, 1.2):
            silindir(g, (x, y - 0.08, 0.35), (x, y + 0.08, 0.35), 0.35, 0.35, 8, PM("Lastik", "#3d3b42"))
    kutu(g, -0.3, 1.15, 0.45, 0.95, 1.3, 1.42, PM("Metal", "#c9ccd0"))
    for i in range(6):
        kutu(g, -0.2 + i * 0.25, -0.14 + i * 0.25, 0.45, 0.95, 1.42, 1.46, PM("Metal", "#9aa3ab"), atla=())
    kutu(g, -0.95, -0.65, 0.55, 0.85, 1.9, 2.0, PM("Isik", "#7ab8ff"))
    kutu(g, 0.0, 1.0, 0.18, 0.2, 0.75, 0.9, SILME, atla=())


@_ic("Okul sıraları")
def ic_sira(g):
    for j in range(2):
        for i in range(2):
            x, y = -0.6 + i * 1.2, 0.2 + j * 0.9
            kutu(g, x - 0.45, x + 0.45, y, y + 0.35, 0.62, 0.67, PM("Ahsap", "#d9b58a"), atla=())
            kutu(g, x - 0.4, x + 0.4, y - 0.4, y - 0.15, 0.38, 0.43, AHSAP, atla=())
            for sx in (x - 0.42, x + 0.36):
                kutu(g, sx, sx + 0.06, y - 0.4, y + 0.35, 0.0, 0.62, DEMIR)


@_ic("Kara tahta ve öğretmen masası")
def ic_tahta(g):
    kutu(g, -1.2, 1.2, 1.3, 1.36, 0.9, 2.1, PM("Tahta", "#4a5a52"))
    kutu(g, -1.25, 1.25, 1.28, 1.38, 0.84, 0.9, AHSAP, atla=())
    for i in range(3):
        kutu(g, -0.9 + i * 0.3, 0.0 + i * 0.3, 1.29, 1.3, 1.75 - i * 0.25, 1.8 - i * 0.25, SILME, atla=())
    kutu(g, -0.6, 0.6, 0.5, 1.0, 0.0, 0.75, AHSAP)
    top(g, (0.3, 0.75, 0.93), 0.16, 0.16, 0.16, PM("Su", "#7ab8d6"))


@_ic("Okuma masası")
def ic_okuma(g):
    kutu(g, -1.0, 1.0, 0.3, 1.1, 0.7, 0.76, AHSAP, atla=())
    for sx in (-0.9, 0.8):
        kutu(g, sx, sx + 0.1, 0.35, 1.05, 0.0, 0.7, AHSAP2)
    for x in (-0.5, 0.5):
        kutu(g, x - 0.18, x + 0.18, 0.5, 0.75, 0.76, 0.79, SILME)
        cubuk(g, (x, 0.95, 0.76), (x, 0.95, 1.1), 0.03, PIRINC)
        meyve(g, x, 0.95, 1.1, 0.12, PM("Isik", "#8fe0a0"), n=6, rz=0.1)
        kutu(g, x - 0.2, x + 0.2, -0.15, 0.2, 0.0, 0.45, VR)


@_ic("Palet rafı (depo)")
def ic_palet(g):
    mt = PM("Metal", "#3f6fb0")
    for x in (-1.2, 1.14):
        for y in (0.5, 1.24):
            kutu(g, x, x + 0.06, y, y + 0.06, 0.0, 2.6, mt)
    rnd = random.Random(3)
    for z in (0.12, 1.2, 2.2):
        kutu(g, -1.2, 1.2, 0.5, 1.3, z - 0.08, z, PM("Metal", "#e08a45"), atla=())
        for i in range(2):
            x = -0.6 + i * 1.2
            kutu(g, x - 0.5, x + 0.5, 0.55, 1.25, z, z + 0.1, AHSAP)
            kutu(g, x - 0.45, x + 0.45, 0.6, 1.2, z + 0.1, z + rnd.uniform(0.5, 0.85), PM("Karton", "#c49a6c"))


@_ic("Forklift")
def ic_forklift(g):
    sr = PM("Arac", "#e8b83a")
    kutu(g, -0.5, 0.5, 0.3, 1.3, 0.2, 0.9, sr)
    kutu(g, -0.5, 0.5, 0.9, 1.3, 0.9, 1.1, PM("Kasa", "#4a4550"))
    for x in (-0.45, 0.45):
        cubuk(g, (x, 0.35, 0.9), (x, 0.35, 1.9), 0.06, DEMIR)
        cubuk(g, (x, 1.1, 0.9), (x, 1.1, 1.9), 0.06, DEMIR)
        cubuk(g, (x * 0.6, 0.25, 0.1), (x * 0.6, 0.25, 2.1), 0.07, DEMIR)
        kutu(g, x * 0.6 - 0.05, x * 0.6 + 0.05, -0.35, 0.25, 0.1, 0.16, DEMIR)
        for y in (0.45, 1.15):
            silindir(g, (x - 0.06, y, 0.2), (x + 0.06, y, 0.2), 0.2, 0.2, 8, PM("Lastik", "#3d3b42"))
    kutu(g, -0.5, 0.5, 0.3, 1.15, 1.9, 1.95, sr, atla=())
    kutu(g, -0.4, 0.4, -0.3, 0.2, 0.16, 0.7, PM("Karton", "#c49a6c"))


@_ic("Kaldırıcıda araba (tamirhane)")
def ic_lift(g):
    for x in (-1.15, 1.05):
        kutu(g, x, x + 0.1, 0.6, 0.75, 0.0, 2.0, PM("Metal", "#3f6fb0"))
    kutu(g, -1.1, 1.1, 0.35, 1.0, 1.0, 1.08, PM("Metal", "#3f6fb0"), atla=())
    ar = PM("Arac", "#7ab8d6")
    kutu(g, -0.95, 0.95, 0.25, 1.1, 1.2, 1.6, ar)
    kutu(g, -0.5, 0.5, 0.3, 1.05, 1.6, 1.95, VIT)
    for x in (-0.6, 0.6):
        for y in (0.25, 1.1):
            silindir(g, (x, y - 0.06, 1.2), (x, y + 0.06, 1.2), 0.22, 0.22, 8, PM("Lastik", "#3d3b42"))
    kutu(g, 1.25, 1.38, 0.9, 1.3, 0.0, 0.9, PM("Arac", "#c8342f"))


@_ic("Makine bandı (fabrika)")
def ic_makine(g):
    mt = PM("Metal", "#9aa3ab")
    kutu(g, -1.3, 1.3, 0.5, 1.0, 0.5, 0.62, PM("Lastik", "#3d3b42"))
    for x in (-1.2, 0.0, 1.1):
        kutu(g, x, x + 0.1, 0.55, 0.95, 0.0, 0.5, mt)
    kutu(g, -0.5, 0.4, 0.3, 1.2, 0.62, 1.6, PM("Makine", "#5f8f6a"))
    kutu(g, -0.3, 0.2, 0.28, 0.3, 1.0, 1.4, ISIK, atla=())
    dsil(g, -0.05, 0.75, 1.6, 2.3, 0.15, 6, mt)
    for i in range(3):
        kutu(g, 0.55 + i * 0.25, 0.72 + i * 0.25, 0.65, 0.85, 0.62, 0.8, PM("Karton", "#c49a6c"))


@_ic("Resepsiyon (otel / hastane)")
def ic_resepsiyon(g):
    kutu(g, -1.2, 1.2, 0.4, 0.9, 0.0, 1.1, VR)
    kutu(g, -1.25, 1.25, 0.34, 0.96, 1.1, 1.16, PM("Mermer", "#f4f0e6"), atla=())
    kutu(g, -1.2, 1.2, 0.38, 0.4, 0.2, 0.9, PIRINC, atla=())
    dsil(g, 0.8, 0.65, 1.16, 1.28, 0.09, 6, PIRINC, r1=0.02)
    kutu(g, -0.9, -0.5, 0.5, 0.8, 1.16, 1.2, SILME)
    kutu(g, -1.1, 1.1, 1.3, 1.36, 1.3, 2.2, AHSAP)
    for i in range(8):
        kutu(g, -0.95 + i * 0.26, -0.8 + i * 0.26, 1.28, 1.3, 1.5 + (i % 2) * 0.3, 1.62 + (i % 2) * 0.3, PIRINC, atla=())


@_ic("Koltuk sıraları (opera)")
def ic_koltuklar(g):
    kr = PM("Kadife", "#a8342f")
    for j in range(3):
        for i in range(4):
            x, y = -0.9 + i * 0.6, 0.0 + j * 0.5
            kutu(g, x - 0.24, x + 0.24, y, y + 0.3, 0.1 * j, 0.42 + 0.1 * j, kr)
            kutu(g, x - 0.24, x + 0.24, y + 0.3, y + 0.38, 0.1 * j, 0.9 + 0.1 * j, kr)


@_ic("Sahne ve perde")
def ic_sahne(g):
    kutu(g, -A, A, 0.3, A, 0.0, 0.8, AHSAP)
    kr = PM("Kadife", "#a8342f")
    for i in range(7):
        x = -A + i * 0.4
        if 2 <= i <= 4:
            kutu(g, x, x + 0.4, A - 0.15, A - 0.05, 2.3, KAT, kr)
        else:
            kutu(g, x, x + 0.4, A - 0.15 - 0.03 * (i % 2), A - 0.05, 0.8, KAT, kr)
    kutu(g, -0.3, 0.3, 0.7, 1.0, 0.8, 1.4, PM("Kasa", "#4a4550"))


@_ic("Pazar tezgâhı")
def ic_pazar(g):
    kutu(g, -1.1, 1.1, 0.3, 1.1, 0.0, 0.85, AHSAP)
    for x in (-1.05, 1.05):
        cubuk(g, (x, 0.35, 0.85), (x, 0.35, 2.1), 0.06, AHSAP2)
        cubuk(g, (x, 1.05, 0.85), (x, 1.05, 2.1), 0.06, AHSAP2)
    for i in range(6):
        kutu(g, -1.2 + i * 0.4, -0.8 + i * 0.4, 0.2, 1.2, 2.1, 2.16, TN if i % 2 == 0 else SILME, atla=())
    for k in range(4):
        x = -0.8 + k * 0.53
        for b in range(3):
            meyve(g, x, 0.45 + b * 0.22, 0.85, 0.12, PM("Meyve", ("#d8402f", "#f08a2a", "#8ab84a", "#f2d04a")[k]), n=5)


@_ic("Yürüyen merdiven")
def ic_yuruyen(g):
    mt = PM("Metal", "#9aa3ab")
    prizma(g, [(-0.5, -0.2, 0.0), (-0.5, 1.3, 0.0), (-0.5, 1.3, 2.6)], (1.0, 0, 0), mt)
    for i in range(9):
        t = i / 9.0
        kutu(g, -0.4, 0.4, -0.2 + 1.5 * t, -0.2 + 1.5 * (t + 0.11), 2.6 * t, 2.6 * t + 0.3, PM("Lastik", "#3d3b42"))
    for x in (-0.5, 0.44):
        cubuk(g, (x + 0.03, -0.2, 0.9), (x + 0.03, 1.3, 3.5), 0.06, PM("Lastik", "#3d3b42"))


@_ic("Mağaza askılığı ve raf")
def ic_askilik(g):
    cubuk(g, (-1.0, 0.7, 1.5), (1.0, 0.7, 1.5), 0.04, PM("Metal", "#c9ccd0"))
    for x in (-1.0, 1.0):
        cubuk(g, (x, 0.7, 0), (x, 0.7, 1.5), 0.04, PM("Metal", "#c9ccd0"))
    for i in range(9):
        kutu(g, -0.85 + i * 0.2, -0.72 + i * 0.2, 0.5, 0.9, 0.7, 1.45, PM("Urun", ("#d94f3d", "#3d5a8a", "#f2d04a", "#5a9a4a", "#e07a9a", "#f4f0e6")[i % 6]))
    kutu(g, -0.5, 0.5, -0.2, 0.2, 0.0, 0.5, SILME)
    _urunler(g, -0.45, 0.45, 0.15, 0.5, random.Random(6), 0.15, 0.3)


@_ic("Oturma odası (koltuk, halı, lamba)")
def ic_oturma(g):
    kutu(g, -1.1, 1.1, -0.9, 0.7, 0.03, 0.045, PM("Hali", "#c98a8a"), atla=("zn",))
    kutu(g, -0.9, 0.9, 0.75, 1.25, 0.0, 0.45, PM("Kumas", "#7a9ab8"))
    kutu(g, -0.9, 0.9, 1.1, 1.3, 0.45, 0.95, PM("Kumas", "#7a9ab8"))
    kutu(g, -0.4, 0.4, -0.1, 0.3, 0.0, 0.4, AHSAP)
    cubuk(g, (1.15, 1.1, 0), (1.15, 1.1, 1.5), 0.04, DEMIR)
    dsil(g, 1.15, 1.1, 1.5, 1.8, 0.22, 7, ISIK, r1=0.12, kapak=(False, True))
    kutu(g, -1.3, -1.0, 0.4, 1.2, 0.0, 1.6, AHSAP2)


@_ic("Hortum makaraları ve hortum rafı (itfaiye)")
def ic_hortum(g):
    kr = PM("Arac", "#c8342f")
    for x in (-0.7, 0.5):
        silindir(g, (x - 0.14, 1.05, 1.1), (x + 0.14, 1.05, 1.1), 0.42, 0.42, 10, kr)
        silindir(g, (x - 0.1, 1.05, 1.1), (x + 0.1, 1.05, 1.1), 0.34, 0.34, 10, PM("Hortum", "#e8d9a8"))
        kutu(g, x - 0.2, x + 0.2, 1.0, 1.35, 0.0, 0.7, PM("Metal", "#9aa3ab"))
    kutu(g, -1.25, 1.25, 1.1, 1.38, 1.9, 1.96, PM("Metal", "#9aa3ab"), atla=())
    for i in range(5):
        kutu(g, -1.1 + i * 0.46, -0.75 + i * 0.46, 1.12, 1.36, 1.96, 2.12, PM("Hortum", "#e8d9a8" if i % 2 else "#d9c48a"))
    dsil(g, 1.15, 0.9, 0.0, 0.62, 0.11, 6, kr, kapak=(False, True))
    dsil(g, 1.15, 0.9, 0.62, 0.74, 0.05, 5, DEMIR)


@_ic("Soyunma dolapları ve bank")
def ic_dolap(g):
    for i in range(4):
        x = -1.2 + i * 0.6
        kutu(g, x, x + 0.56, 0.9, 1.35, 0.0, 1.9, PM("Metal", "#7a9ab8" if i % 2 else "#6b8aa8"))
        kutu(g, x + 0.1, x + 0.46, 0.88, 0.9, 1.5, 1.7, DEMIR, atla=())
        kutu(g, x + 0.44, x + 0.5, 0.86, 0.9, 0.9, 1.0, PM("Metal", "#c9ccd0"))
    kutu(g, -1.0, 1.0, 0.2, 0.55, 0.42, 0.48, AHSAP, atla=())
    for x in (-0.9, 0.82):
        kutu(g, x, x + 0.08, 0.25, 0.5, 0.0, 0.42, DEMIR)


@_ic("Ekipman askısı (ceket, kask, çizme)")
def ic_ekipman(g):
    cubuk(g, (-1.2, 1.25, 1.7), (1.2, 1.25, 1.7), 0.05, DEMIR)
    kutu(g, -1.25, 1.25, 1.1, 1.38, 1.95, 2.0, AHSAP, atla=())
    for i in range(5):
        x = -1.0 + i * 0.5
        kutu(g, x - 0.19, x + 0.19, 1.12, 1.3, 0.85, 1.68, PM("Ceket", "#e8b83a"))
        kutu(g, x - 0.19, x + 0.19, 1.1, 1.12, 1.1, 1.18, SILME, atla=())
        meyve(g, x, 1.24, 2.0, 0.17, PM("Arac", "#c8342f"), n=6, rz=0.2)
        kutu(g, x - 0.12, x + 0.12, 1.0, 1.3, 0.0, 0.35, PM("Lastik", "#3d3b42"))


@_ic("Muayene yatağı (perde bölmeli)")
def ic_muayene(g):
    mt = PM("Metal", "#c9ccd0")
    kutu(g, -0.5, 0.45, 0.3, 1.3, 0.5, 0.62, SILME, atla=())
    kutu(g, -0.45, 0.4, 1.0, 1.28, 0.62, 0.72, PM("Yastik", "#bcd6f0"))
    kutu(g, -0.5, 0.45, 0.32, 0.95, 0.62, 0.66, PM("Yastik", "#a9cfc6"), atla=("zn",))
    for x in (-0.45, 0.4):
        for y in (0.38, 1.22):
            cubuk(g, (x, y, 0.0), (x, y, 0.5), 0.05, mt)
    cubuk(g, (-1.2, 0.1, 2.1), (-1.2, 1.38, 2.1), 0.04, mt)
    cubuk(g, (-1.2, 0.1, 2.1), (0.2, 0.1, 2.1), 0.04, mt)
    for i in range(4):
        kutu(g, -1.22 - 0.02 * (i % 2), -1.18, 0.14 + i * 0.31, 0.45 + i * 0.31, 0.35, 2.08, PM("Perde", "#a9cfc6" if i % 2 else "#bfe0d8"))
    for i in range(3):
        kutu(g, -1.15 + i * 0.3, -0.85 + i * 0.3, 0.08, 0.12 + 0.02 * (i % 2), 0.35, 2.08, PM("Perde", "#bfe0d8" if i % 2 else "#a9cfc6"))
    dsil(g, 0.95, 0.9, 0.0, 0.45, 0.04, 5, mt, kapak=(False, False))
    dsil(g, 0.95, 0.9, 0.45, 0.52, 0.17, 7, VR, kapak=(True, True))
    kutu(g, 0.75, 1.2, 1.1, 1.38, 0.0, 0.8, SILME)


@_ic("Tekerlekli sandalye ve ecza dolabı")
def ic_tekerlekli(g):
    mt = PM("Metal", "#9aa3ab")
    kutu(g, -0.85, -0.35, 0.55, 1.0, 0.45, 0.5, VR, atla=())
    kutu(g, -0.85, -0.35, 0.98, 1.04, 0.5, 1.0, VR, atla=())
    for x in (-0.9, -0.3):
        silindir(g, (x - 0.03, 0.85, 0.32), (x + 0.03, 0.85, 0.32), 0.32, 0.32, 10, mt)
        silindir(g, (x - 0.02, 0.45, 0.1), (x + 0.02, 0.45, 0.1), 0.1, 0.1, 6, DEMIR)
        cubuk(g, (x, 1.04, 0.5), (x, 1.14, 1.05), 0.04, DEMIR)
    kutu(g, 0.3, 1.2, 1.0, 1.38, 0.0, 1.8, SILME)
    kutu(g, 0.36, 0.73, 0.98, 1.0, 0.95, 1.7, VIT, atla=())
    kutu(g, 0.77, 1.14, 0.98, 1.0, 0.95, 1.7, VIT, atla=())
    kutu(g, 0.62, 0.88, 0.96, 0.98, 0.35, 0.61, PM("Arac", "#c8342f"), atla=())
    kutu(g, 0.71, 0.79, 0.94, 0.96, 0.38, 0.58, SILME, atla=())
    kutu(g, 0.65, 0.85, 0.94, 0.96, 0.44, 0.52, SILME, atla=())


@_ic("Bilgi panosu, su sebili, saksı")
def ic_pano(g):
    kutu(g, -1.0, 0.3, 1.3, 1.36, 0.9, 2.0, PM("Tahta", "#d9c9a8"))
    kutu(g, -1.05, 0.35, 1.28, 1.38, 0.84, 0.9, AHSAP, atla=())
    rnd = random.Random(8)
    for i in range(3):
        for j in range(2):
            kutu(g, -0.9 + i * 0.4, -0.6 + i * 0.4, 1.28, 1.3, 1.05 + j * 0.45, 1.4 + j * 0.45, PM("Afis", rnd.choice(("#f4f0e6", "#f5c84a", "#a9cfc6", "#f0b0c0"))), atla=())
    kutu(g, 0.6, 1.0, 0.95, 1.35, 0.0, 1.0, SILME)
    dsil(g, 0.8, 1.15, 1.0, 1.45, 0.15, 7, PM("Su", "#7ab8d6"), kapak=(False, True))
    dsil(g, -1.05, 0.9, 0.0, 0.4, 0.18, 7, SAKSI, r1=0.23, kapak=(False, True), kapak_mat=AHSAP2)
    top(g, (-1.05, 0.9, 0.85), 0.3, 0.3, 0.45, YAPRAK)


@_ic("Saksılı bitkiler ve bank (dolgu)")
def ic_bitki(g):
    for x, h in ((-0.95, 1.0), (0.95, 0.8)):
        dsil(g, x, 1.0, 0.0, 0.45, 0.2, 7, SAKSI, r1=0.26, kapak=(False, True), kapak_mat=AHSAP2)
        top(g, (x, 1.0, 0.45 + h * 0.55), 0.34, 0.34, h * 0.5, YAPRAK)
    kutu(g, -0.55, 0.55, 0.85, 1.2, 0.4, 0.46, AHSAP, atla=())
    kutu(g, -0.55, 0.55, 1.2, 1.26, 0.46, 0.85, AHSAP, atla=())
    for x in (-0.5, 0.42):
        kutu(g, x, x + 0.08, 0.9, 1.2, 0.0, 0.4, DEMIR)


@_ic("Sipariş poşeti (tezgâhta)")
def ic_poset(g):
    kg = PM("Karton", "#c49a6c")
    kati(g, [(-0.12, -0.08, 0), (0.12, -0.08, 0), (0.12, 0.08, 0), (-0.12, 0.08, 0), (-0.14, -0.09, 0.34), (0.14, -0.09, 0.34), (0.14, 0.09, 0.34), (-0.14, 0.09, 0.34)],
         [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], kg)
    kutu(g, -0.15, 0.15, -0.035, 0.035, 0.29, 0.35, PM("Karton", "#a8824f"), atla=())
    kutu(g, -0.07, 0.07, -0.092, -0.088, 0.1, 0.22, VR, atla=())


@parca("zemin", "Kepenk (kapalı dükkânda iner)")
def kepenk(g):
    c = on()
    n = 18
    for i in range(n):
        z0, z1 = 2.28 * i / n, 2.28 * (i + 1) / n
        c.kutu(g, 0.12, HUCRE - 0.12, 0.11, 0.15 if i % 2 else 0.135, z0, z1, PM("Kepenk", "#aab1b5") if i % 2 else PM("Kepenk", "#8f979c"))


# ---------------------------------------------------------------- ağaçlar ve çalılar (tohumlu varyantlar)
GOVDE = PM("Govde", "#8a6a55")


def bulut(g, c, rx, ry, rz, tohum, mat=None, kabuk=True, t=0.07):
    """Taç öbeği: pürüzlü küre + (kabuk) biraz büyük, yüzleri ters koyu kopyası: öbeğin dış hattında kalem çizgisi gibi durur."""
    top(g, c, rx, ry, rz, mat or YP, random.Random(tohum), 0.1)
    if kabuk:
        tmp = G("k")
        top(tmp, c, rx + t, ry + t, rz + t, KABUK, random.Random(tohum), 0.1)
        for f in tmp.f:
            g.yuz([tmp.v[i] for i in reversed(f)], KABUK)
        g.sid += 1


def _govde(g, h, rnd, hafif, kal=0.3):
    if hafif:
        cubuk(g, (0, 0, 0), (0, 0, h), kal * 0.85, GOVDE)
        return (0.0, 0.0, h)
    ex, ey = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2)
    orta = (ex, ey, h * 0.55)
    ust = (ex * 0.3, ey * 0.3, h)
    cubuk(g, (0, 0, 0), orta, kal, GOVDE)
    cubuk(g, orta, ust, kal * 0.75, GOVDE)
    return ust


def _agac(g, tip, tohum, hafif=False):
    rnd = random.Random(tohum * 31 + len(tip))
    kb = not hafif
    if tip == "yuvarlak":
        h = rnd.uniform(2.0, 2.8)
        u = _govde(g, h, rnd, hafif)
        bulut(g, (u[0], u[1], h + 1.0), 1.45, 1.4, 1.2, tohum, kabuk=kb)
        if not hafif:
            n = 1 + tohum % 2
            for i in range(n):
                a = rnd.uniform(0, 6.28)
                bulut(g, (u[0] + math.cos(a) * 1.0, u[1] + math.sin(a) * 1.0, h + 0.5 + rnd.uniform(0, 0.9)), 0.95, 0.95, 0.8, tohum + i + 3, mat=YP2 if i else YP)
            if tohum % 2 == 0:       # çatallı gövde: yan dal
                cubuk(g, (u[0] * 0.5, u[1] * 0.5, h * 0.5), (u[0] + 0.7, u[1] - 0.3, h + 0.2), 0.16, GOVDE)
    elif tip == "cam":
        h = rnd.uniform(0.8, 1.3)
        cubuk(g, (0, 0, 0), (0, 0, h + 0.3), 0.26, GOVDE)
        kat = 2 if hafif else 3 + tohum % 2
        r, z = rnd.uniform(1.25, 1.5), h
        for i in range(kat):
            dz = 1.7 - i * 0.15
            dsil(g, 0, 0, z, z + dz, r, 7, YP2 if i % 2 else YP, r1=0.0, kapak=(True, False))
            z += dz * 0.55
            r *= 0.74
    elif tip == "sogut":
        h = rnd.uniform(2.2, 2.7)
        u = _govde(g, h, rnd, hafif, 0.34)
        bulut(g, (u[0], u[1], h + 0.7), 1.7, 1.6, 1.0, tohum, kabuk=kb)
        if not hafif:
            for i in range(9):
                a = i * 0.7 + rnd.uniform(-0.1, 0.1)
                x, y = u[0] + math.cos(a) * 1.45, u[1] + math.sin(a) * 1.35
                L = rnd.uniform(1.0, 1.7)
                obox(g, (x, y, h + 0.5 - L / 2), (0.17 * math.sin(a), -0.17 * math.cos(a), 0), (0.05 * math.cos(a), 0.05 * math.sin(a), 0), (0, 0, L / 2), YP2)
    elif tip == "kavak":
        h = rnd.uniform(1.0, 1.5)
        cubuk(g, (0, 0, 0), (0, 0, h + 0.5), 0.24, GOVDE)
        bulut(g, (0, 0, h + 2.4), 0.75, 0.75, 2.5, tohum, kabuk=kb)
        if not hafif:
            bulut(g, (0.25, 0.1, h + 1.2), 0.6, 0.6, 1.2, tohum + 5, mat=YP2, kabuk=False)
    elif tip == "meyve":
        h = rnd.uniform(1.4, 1.8)
        u = _govde(g, h, rnd, hafif, 0.24)
        bulut(g, (u[0], u[1], h + 0.7), 1.15, 1.1, 0.9, tohum, kabuk=kb)
        if not hafif:
            bulut(g, (u[0] + 0.6, u[1] + 0.3, h + 0.5), 0.75, 0.7, 0.6, tohum + 2, mat=YP2)
            mm = PM("Meyve", ("#d8402f", "#f08a2a", "#f2b6c8")[tohum % 3])
            for i in range(8):
                a, b = rnd.uniform(0, 6.28), rnd.uniform(-0.3, 0.9)
                rr = 1.12 * math.cos(b * 0.9)
                meyve(g, u[0] + math.cos(a) * rr, u[1] + math.sin(a) * rr * 0.95, h + 0.65 + math.sin(b) * 0.8, 0.1, mm, n=5)
    elif tip == "ciplak":
        h = rnd.uniform(2.0, 2.6)
        u = _govde(g, h, rnd, hafif)
        for i in range(2 if hafif else 5):
            a = i * 1.3 + rnd.uniform(-0.2, 0.2)
            L = rnd.uniform(0.9, 1.5)
            bas = (u[0] * 0.6, u[1] * 0.6, h * rnd.uniform(0.6, 1.0))
            uc = (bas[0] + math.cos(a) * L, bas[1] + math.sin(a) * L, bas[2] + L * 0.9)
            cubuk(g, bas, uc, 0.12, GOVDE)
            if not hafif:
                cubuk(g, uc, (uc[0] + math.cos(a + 0.8) * 0.5, uc[1] + math.sin(a + 0.8) * 0.5, uc[2] + 0.5), 0.07, GOVDE)
    else:   # çalı
        bulut(g, (0, 0, 0.45), 0.7, 0.65, 0.5, tohum, kabuk=kb)
        if not hafif and tohum % 3:
            bulut(g, (0.55, 0.15, 0.35), 0.5, 0.45, 0.38, tohum + 4, mat=YP2)
        if tohum % 3 == 2 and not hafif:
            for i in range(6):
                a = i * 1.05
                meyve(g, math.cos(a) * 0.45, math.sin(a) * 0.42, 0.7 + 0.1 * (i % 2), 0.08, CICEK[i % len(CICEK)], n=5)


AGAC_TIP = [("yuvarlak", 4, "Ağaç: yuvarlak taçlı", "agac"), ("cam", 3, "Ağaç: çam", "agac"), ("sogut", 2, "Ağaç: söğüt", "agac"),
            ("kavak", 2, "Ağaç: kavak", "agac"), ("meyve", 3, "Ağaç: meyve ağacı", "agac"), ("ciplak", 1, "Ağaç: çıplak (kış)", "agac"),
            ("cali", 3, "Çalı", "cali")]
for _tip, _n, _acik, _hedef in AGAC_TIP:
    for _i in range(1, _n + 1):
        _ad = ("cali_%d" % _i) if _tip == "cali" else "agac_%s_%d" % (_tip, _i)
        ekle(_ad, "agac", "%s %d" % (_acik, _i), (lambda g, t=_tip, s=_i: _agac(g, t, s)), _hedef, hafif=(lambda g, t=_tip, s=_i: _agac(g, t, s, True)))


# ================================== LONDRA MİMARİSİ (v6) ==================================
# Sanat stili aynı (pastel renk, kalem kontur, kâğıt); binaların MİMARİSİ Londra. Bu bölüm:
#   • ortak yardımcılar: konturu çizilmeyen ince "iz" yüzeyleri (Pastel_Iz_*: tuğla / arduvaz sırası, cam kayıtları, demir
#     çubuklar), tek yüzlü levhalar, giyotin (sash) pencere, kemerler, mızrak başlı dökme demir korkuluk, bodrum aydınlığı;
#   • eski parçaların Londra hâli (aynı adla: pencereler, dükkân cephesi, tabela panosu, tente, çatı karoları, saçak, baca…);
#   • yeni duvar üslupları (bloğun tarz alanı 5 ve üstü, USLUP tablosu): Georgian sıra ev, Victorian tuğla, beyaz sıva
#     (Belgravia), mews, Portland taşı (neoklasik), Victorian gotik, tuğla depo;
#   • parapet arkasında arduvaz mansart çatı (CT_PARAPET) ve sıra bacalar; Londra sokak donatıları.
# Kural değişiklikleri (yerlesim / _cati / kenarlar) AtolyeKurucu.cs ile aynı tutulur; USLUP tablosu JSON'a yazılır.

DEMIR_S = PM("Demir", "#3b3a42")            # siyah dökme demir (saf siyah değil)
SIVA_L = PM("Siva", "#f4efe2")              # krem-beyaz sıva (stucco)
SIVA_L2 = PM("Siva", "#e4dccb")
PORTLAND = PM("Tas", "#e6e2d8")             # Portland taşı
PORTLAND2 = PM("Tas", "#d3cec2")
KURSUN = PM("Kursun", "#aab2ba")            # kurşun kaplama (çatı penceresi, cumba üstü)
KULAH = PM("Kulah", "#d39472")              # seramik baca külahı
KULAH2 = PM("Kulah", "#e6caa0")
BOYA_SARI = PM("Boya", "#f0c94a")
KIRMIZI = PM("Kirmizi", "#c8413a")          # telefon kulübesi, posta kutusu
IZ_D = ROL("Iz", "d", "#a9c6d8")            # duvarın koyusu (tuğla sırası izi)
IZ_C = ROL("Iz", "c", "#ad4835")            # çatının koyusu (arduvaz sırası izi)
IZ_BEYAZ = PM("Iz", "#fbf7ee")              # cam kayıtları
IZ_SIVA = PM("Iz", "#dcd4c2")               # sıva derzi (rustika)
IZ_TAS = PM("Iz", "#c9c3b6")
IZ_DEMIR = PM("Iz", "#3b3a42")              # korkuluk çubukları
IZ_GOLGE = PM("Iz", "#77727e")              # bodrum aydınlığının tabanı
IZ_PERDE = [PM("Iz", "#f3e7cf"), PM("Iz", "#e6c6bd"), PM("Iz", "#c8dac3"), PM("Iz", "#d6cde3")]
IZ_KARO = [PM("Iz", "#3b3a42"), PM("Iz", "#f4efe2"), PM("Iz", "#c98a72")]
IZ_PIRINC = PM("Iz", "#d9b45a")
IZ_KABARTMA = PM("Iz", "#d8d2dc")           # kapı panellerinin ışık alan kenarı
CAM_BUZLU = PM("Cam", "#dbe7e6")            # pub'ın buzlu camı


def levha(g, pts, mat, cift=False):
    """Tek yüzlü ince levha (kendi katısı). cift: arka yüzü de çizilir."""
    g.sid += 1
    g.yuz(list(pts), mat)
    if cift:
        pts = list(pts)
        g.yuz([pts[0]] + pts[:0:-1], mat)       # ilk köşe başta kalır: içbükey levhada yelpaze üçgenleme ters üçgen vermesin
    g.sid += 1


def cokgen(g, c, uz, mat, o=0.03, cift=False):
    """Cephe düzleminde levha: (u, z) köşeleri dışarıdan bakınca saat yönünün tersine."""
    levha(g, [c.p(u, o, z) for u, z in uz], mat, cift)


def iz(g, c, u0, u1, z0, z1, mat, o=0.012):
    """Cephe yüzünde dikdörtgen iz (malzemesi Pastel_Iz_* ise konturu çizilmez)."""
    cokgen(g, c, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], mat, o)


def yer_levha(g, c, u0, u1, o0, o1, z, mat):
    """Yukarı bakan yatay levha (cephe ekseninde: u boyunca, o dışarı)."""
    levha(g, [c.p(u0, o1, z), c.p(u1, o1, z), c.p(u1, o0, z), c.p(u0, o0, z)], mat)


# ---------------------------------------------------------------- YAŞAYAN ŞEHİR (u101): açılan kapı ve pencere kanatları
# Kapı kanatları, giyotin pencerelerin alt kanadı ve iki kanatlı pencereler oyunda AÇILIR. Ayrı nesne yoktur: hareket
# köşe gölgelendiricisinde hesaplanır (Resources/Gorsel/CevreAnimasyon.hlsl, mod 9 "Kanat"), mesh tek parça kalır.
#   • Kanadın yüzleri malzeme adındaki "_Kanat_" işaretiyle ayrılır ("Pastel_Vurgu_Kanat_@K"; öbür animasyon işaretleri
#     gibi) ve parçanın "kanat" alanında anlatılır: kanat başına 6 sayı [tip, v0, v1, a, b, c]; v0–v1 kanadın köşe
#     aralığı (parçanın "v" dizisinde; yüzler köşe paylaşmaz), a, b, c tipe göre (parça ekseninde, metre):
#       1 kapı (menteşeli, içeri)     a, b = menteşe (x, y) · c = açı (radyan, işaretli: + saat yönünün tersine)
#       2 pencere (menteşeli, dışarı) a, b = menteşe (x, y) · c = açı
#       3 sürgü (giyotin alt kanat)   a = yukarı yol · c = pencere no (aynı pencerenin perdesiyle ortak rastgelelik)
#       4 kayar kapı (otomatik)       a, b = kayma (x, y)
#       5 perde (açık pencerede uçar) a = askı kotu (z) · c = pencere no
#   • Kapının arkasında duvar paneli deliktir, içeride karanlık bir niş vardır (kapi_boslugu); pencerenin alt kanadının
#     arkasında karanlık iç yüzey ve (pencerelerin yarısında) perde. Hepsi kanat kapalıyken görünmez: kapalı hâl eskisiyle aynı.
#   • KANAT = False iken parçalar eski (tek parça, işaretsiz) hâliyle çizilir: uzak görünüm (hafif_parca) böyle kurulur,
#     LOD1 mesh'i ve malzeme sayısı değişmez.
#   • C# karşılığı: AtolyeKurucu.ParcaVeri.kanat, AtolyeKurucu.AnimKanat, Topla() içindeki "kanatlar" bölümü.
KANAT = True
KANAT_ISARET = "_Kanat_"
K_KAPI, K_PENCERE, K_SURGU, K_KAYAR, K_PERDE = 1, 2, 3, 4, 5
KAPI_ACI = 1.48             # gölgelendiricideki sabitlerle aynı (CevreAnimasyon.hlsl: CA_Kanat)
PENCERE_ACI = 1.05
IZ_IC = PM("Iz", "#3f3a47")             # açık kapının / pencerenin ardındaki karanlık
IZ_PASPAS = PM("Iz", "#6f6459")         # kapı nişinin tabanı
PERDE_AC = PM("Iz", "#f6eedd")          # açık pencerede uçan tül


def kanat_mat(mat):
    """ "Pastel_<etiket>_<renk>" → "Pastel_<etiket>_Kanat_<renk>" (rol adlarında da: "…_Kanat_@K")."""
    if KANAT_ISARET in mat:
        return mat
    bas, son = mat.rsplit("_", 1)
    yeni = bas + KANAT_ISARET + son
    HEX[yeni] = HEX[mat]
    return yeni


class kanat(object):
    """with kanat(g, tip, a, b, c): … bloğunda eklenen yüzler bir kanattır (KANAT kapalıyken hiçbir şey yapmaz)."""

    def __init__(self, g, tip, a=0.0, b=0.0, c=0.0):
        self.g, self.tip, self.abc = g, tip, (a, b, c)

    def __enter__(self):
        self.f0 = len(self.g.f)
        return self

    def __exit__(self, *hata):
        g = self.g
        if not KANAT or self.tip == 0 or len(g.f) == self.f0:      # tip 0: boş blok (kanat açılmıyor)
            return False
        for i in range(self.f0, len(g.f)):
            g.fm[i] = g.mi(kanat_mat(g.mats[g.fm[i]]))
        if getattr(g, "kanat", None) is None:
            g.kanat = []
        g.kanat.append((self.tip, g.f[self.f0:], self.abc))      # yüzlerin kendisi (dizin değil: araya yüz girip çıkabilir)
        g.kanatli = True
        return False


def kapi_mentese(g, c, u_mentese, u_uc, tip=K_KAPI):
    """Menteşeli kanat: menteşe u_mentese'de (cephe düzleminde), kanat u_uc'a uzanır. Kapı içeri, pencere dışarı açılır."""
    p = c.p(u_mentese, 0.0, 0.0)
    yon = 1.0 if u_uc > u_mentese else -1.0          # cephe ekseni u'yu +açıyla çevirmek içeri (−n) götürür
    return kanat(g, tip, p[0], p[1], KAPI_ACI * yon if tip == K_KAPI else -PENCERE_ACI * yon)


def _yonlu(g, pts, n, mat):
    """Tek yüz; normali n yönüne bakacak sırayla."""
    pts = list(pts)
    nn = B.newell(pts)
    if nn[0] * n[0] + nn[1] * n[1] + nn[2] * n[2] < 0:
        pts.reverse()
    g.yuz(pts, mat)


def kapi_boslugu(g, c, u0, u1, z0, z1, derin=None):
    """Kapı parçasının duvar panelinde (panel(): hücre boyu, KAT yüksekliğinde kutu) kanadın arkasına boşluk açar ve
    içeriye karanlık bir niş koyar (kanat içeri açılınca görünür). Panel bulunamazsa False (kanat açılmaz).
    Kapalı kapıda görünüm değişmez: boşluk tam kanadın arkasındadır."""
    if not KANAT:
        return False

    def anahtar(p):
        return (round(p[0], 4), round(p[1], 4), round(p[2], 4))

    def bul(o):
        hedef = sorted(anahtar(c.p(u, o, z)) for u in (0.0, HUCRE) for z in (0.0, KAT))
        for i, f in enumerate(g.f):
            if len(f) == 4 and sorted(anahtar(g.v[j]) for j in f) == hedef:
                return i
        return None

    if bul(0.0) is None:
        return False
    sid0 = g.sid
    for o, dis in ((0.0, True), (-DK, False)):
        i = bul(o)
        if i is None:
            continue
        mat, sid = g.mats[g.fm[i]], g.fs[i]
        del g.f[i], g.fm[i], g.fs[i]
        g.sid = sid
        for ua, ub, za, zb in ((0.0, u0, 0.0, KAT), (u1, HUCRE, 0.0, KAT), (u0, u1, z1, KAT), (u0, u1, 0.0, z0)):
            if ub - ua < 1e-6 or zb - za < 1e-6:
                continue
            pts = [c.p(ua, o, za), c.p(ub, o, za), c.p(ub, o, zb), c.p(ua, o, zb)]
            g.yuz(pts if dis else pts[::-1], mat)
    # niş: içe bakan yüzler (binanın içinden bakınca görünmez), tabanı paspas renginde
    d = -(derin if derin is not None else max(1.15, (u1 - u0) + 0.12))
    n3, u3 = (c.n[0], c.n[1], 0.0), (c.u[0], c.u[1], 0.0)
    g.sid = sid0 + 1
    _yonlu(g, [c.p(u0, 0, z0), c.p(u0, d, z0), c.p(u0, d, z1), c.p(u0, 0, z1)], u3, IZ_IC)
    _yonlu(g, [c.p(u1, 0, z0), c.p(u1, d, z0), c.p(u1, d, z1), c.p(u1, 0, z1)], (-u3[0], -u3[1], 0.0), IZ_IC)
    _yonlu(g, [c.p(u0, 0, z1), c.p(u1, 0, z1), c.p(u1, d, z1), c.p(u0, d, z1)], (0.0, 0.0, -1.0), IZ_IC)
    _yonlu(g, [c.p(u0, d, z0), c.p(u1, d, z0), c.p(u1, d, z1), c.p(u0, d, z1)], n3, IZ_IC)
    _yonlu(g, [c.p(u0, 0, z0), c.p(u1, 0, z0), c.p(u1, d, z0), c.p(u0, d, z0)], (0.0, 0.0, 1.0), IZ_PASPAS)
    g.sid = sid0 + 2
    g.kanatli = True
    return True


def kanat_arkasi(g, c, u0, u1, z0, z1, mat, o=0.0):
    """Kanadın arka yüzü (içeri bakar): kanat açılınca arkası boş görünmesin. Kanat bloğunun içinde çağrılır."""
    if KANAT:
        levha(g, [c.p(u0, o, z1), c.p(u1, o, z1), c.p(u1, o, z0), c.p(u0, o, z0)], mat)


def kanat_ac(g, kapi=1.0, pencere=None):
    """Önizleme: parçanın kanatları açılmış kopyası (gölgelendiricideki hareketin aynısı, parça ekseninde).
    kapi: kapıların açıklığı (0–1); pencere: pencere no → açıklık veren işlev (None: pencereler kapalı)."""
    kl = getattr(g, "kanat", None)
    if not kl:
        return g
    hangi = {}
    for tip, yuzler, abc in kl:
        for f in yuzler:
            hangi[id(f)] = (tip, abc)
    y = G(g.ad)
    for f, mi, sd in zip(g.f, g.fm, g.fs):
        pts = [g.v[i] for i in f]
        k = hangi.get(id(f))
        if k:
            tip, (a, b, cc) = k
            if tip in (K_KAPI, K_PENCERE):
                m = kapi if tip == K_KAPI else (pencere(a * 7 + b * 3) if pencere else 0.0)
                m = m * m * (3 - 2 * m)
                cs, sn = math.cos(cc * m), math.sin(cc * m)
                pts = [(a + (p[0] - a) * cs - (p[1] - b) * sn, b + (p[0] - a) * sn + (p[1] - b) * cs, p[2]) for p in pts]
            elif tip == K_SURGU:
                m = pencere(cc) if pencere else 0.0
                m = m * m * (3 - 2 * m)
                pts = [(p[0], p[1], p[2] + a * m) for p in pts]
            elif tip == K_KAYAR:
                m = kapi * kapi * (3 - 2 * kapi)
                pts = [(p[0] + a * m, p[1] + b * m, p[2]) for p in pts]
            elif tip == K_PERDE:
                m = pencere(cc) if pencere else 0.0
                # uçan tül: askıdan aşağı doğru dışarı (−y: ön cephe ekseni) savrulur
                pts = [(p[0], p[1] - 0.22 * m * min(1.0, max(0.0, (a - p[2]) / 0.5)), p[2]) for p in pts]
        y.sid = sd
        y.yuz(pts, g.mats[mi])
    return y


def tugla_izi(g, c, tohum, n=4, u0=0.12, u1=HUCRE - 0.12, z0=0.15, z1=KAT - 0.2, yasak=None, mat=None):
    """Çok hafif tuğla dokusu: birkaç kısa sıra izi (iki sıra, yarım tuğla kaydırmalı). yasak: (u0, u1, z0, z1) pencere boşluğu."""
    rnd = random.Random(tohum)
    for i in range(n):
        w = rnd.uniform(0.3, 0.55)
        u = rnd.uniform(u0, u1 - w - 0.15)
        z = z0 + (z1 - z0) * (i + rnd.uniform(0.15, 0.85)) / n
        if yasak and u + w + 0.15 > yasak[0] - 0.12 and u < yasak[1] + 0.12 and z + 0.12 > yasak[2] - 0.2 and z < yasak[3] + 0.35:
            continue
        iz(g, c, u, u + w, z, z + 0.018, mat or IZ_D)
        iz(g, c, u + 0.13, u + w * 0.6 + 0.13, z + 0.085, z + 0.103, mat or IZ_D)


def rustika(g, c, u0=0.0, u1=HUCRE, z0=0.0, z1=KAT - 0.12, adim=0.44, yasak=None, mat=None):
    """Rustika bantları: sıvada yatay derz izleri. yasak: (u0, u1, z0, z1) boşluk (derz iki parçaya bölünür)."""
    z = z0 + adim
    while z < z1 - 0.1:
        if yasak and yasak[2] - 0.05 < z < yasak[3] + 0.05:
            if yasak[0] - u0 > 0.1:
                iz(g, c, u0, yasak[0] - 0.06, z, z + 0.022, mat or IZ_SIVA)
            if u1 - yasak[1] > 0.1:
                iz(g, c, yasak[1] + 0.06, u1, z, z + 0.022, mat or IZ_SIVA)
        else:
            iz(g, c, u0, u1, z, z + 0.022, mat or IZ_SIVA)
        z += adim


def _yay(um, zs, r, tip="yarim", n=6):
    """Kemer eğrisinin (u, z) noktaları: sağ üzengiden tepeye, oradan sol üzengiye.
    tip: yarim (yarım daire) · basik (basık yay) · sivri (gotik sivri kemer)."""
    pts = []
    if tip == "sivri":
        m = max(2, n // 2)
        for i in range(m + 1):
            a = (math.pi / 3) * i / m
            pts.append((um - r + 2 * r * math.cos(a), zs + 2 * r * math.sin(a)))
        for i in range(1, m + 1):
            a = 2 * math.pi / 3 + (math.pi / 3) * i / m
            pts.append((um + r + 2 * r * math.cos(a), zs + 2 * r * math.sin(a)))
        return pts
    k = 0.32 if tip == "basik" else 1.0
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((um + r * math.cos(a), zs + r * k * math.sin(a)))
    return pts


def kemer_halka(g, c, um, zs, r, t, mat, tip="yarim", n=6, o=0.05):
    """Kemer sövesi: iç yarıçap r, kalınlık t; dilim dilim levha (konturu çizilir)."""
    ic = _yay(um, zs, r, tip, n)
    f = (r + t) / r
    dis = [(um + (u - um) * f, zs + (z - zs) * f) for u, z in ic]
    g.sid += 1
    for i in range(len(ic) - 1):
        g.yuz([c.p(ic[i][0], o, ic[i][1]), c.p(dis[i][0], o, dis[i][1]), c.p(dis[i + 1][0], o, dis[i + 1][1]), c.p(ic[i + 1][0], o, ic[i + 1][1])], mat)
    g.sid += 1


def _kemerli_acik(g, c, u0, u1, za, zs, r, tip, n=14):
    """Kemerli boşluğu dikey şeritlere böler (_BOSLUK 'acik'): şerit tepesi kemer eğrisinin şerit ortasındaki yüksekliği."""
    um = (u0 + u1) / 2
    egri = _yay(um, zs, r, tip, 24)
    def yuk(u):
        en = zs
        for (a, b) in zip(egri, egri[1:]):
            lo, hi = min(a[0], b[0]), max(a[0], b[0])
            if lo - 1e-6 <= u <= hi + 1e-6 and hi - lo > 1e-6:
                t = (u - a[0]) / (b[0] - a[0])
                en = max(en, a[1] + (b[1] - a[1]) * t)
        return en
    for i in range(n):
        ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        _BOSLUK.append(("acik", g, c, ua, ub, za, yuk((ua + ub) / 2)))


def _acik_kaydir(g, c, u0, u1, z0, z1, d):
    """u341: paneli olan cephede (u0–u1, z0–z1) boşluğu açar ve d kadar gerideki cephe düzlemini döndürür (vitrin camı ve
    kayıtları oraya çizilir); panel yoksa aynı cephe."""
    if _BOSLUK is not None and any(k[0] == "panel" and k[2] is c for k in _BOSLUK):
        _BOSLUK.append(("acik", g, c, u0, u1, z0, z1))
        return C((c.o[0] - c.n[0] * d, c.o[1] - c.n[1] * d), c.u, c.n, c.L)
    return c


def sash(g, c, u0, u1, z0, z1, bolme=(3, 2), bas="duz", perde=1, cam=CAM, t=0.06, d=0.05, denizlik=True, cerceve=SILME):
    """Giyotin (sash) pencere: ince beyaz kasa, ortada buluşma kaydı, cam kayıtları iz olarak (6/6 → bolme=(3, 2),
    2/2 → (2, 1), 1/1 → (1, 1)), taş denizlik. bas: duz · yarim · basik · sivri (kemerli baş; z1 üzengi kotu).
    perde: 0 yok · 1 stor (üstte) · 2 iki yanda perde.
    u339: paneli olan cephede (panel bu parçada önce çizildiyse) pencere duvarın içine gömülür: panelde kasa ölçüsünde boşluk
    (_BOSLUK 'acik'), pencerenin tamamı (açılan kanatlar dahil) PENCERE_DERIN gerideki düzlemde, taş denizlik dışarı taşar.
    Kemerli başlı pencereler şimdilik yüzeyde (kemerin köşe boşlukları kapanmadan açılamaz)."""
    if (_BOSLUK is not None and any(k[0] == "panel" and k[2] is c for k in _BOSLUK)):
        if bas == "duz":
            _BOSLUK.append(("acik", g, c, u0 - t, u1 + t, z0 - t, z1 + t))
        else:
            # kemerli baş (u340): boşluk 14 dikey şeritle kemer eğrisini izler (şerit tepesi eğrinin o noktadaki yüksekliği);
            # basamaklar yüzeydeki kemer sövesinin (aşağıda) arkasında kalır
            _kemerli_acik(g, c, u0 - t, u1 + t, z0 - t, z1, (u1 - u0) / 2 + t, bas)
            kemer_halka(g, c, (u0 + u1) / 2, z1, (u1 - u0) / 2 + t * 0.5, t * 1.6, cerceve, bas, 10, 0.03)
        if denizlik:
            c.kutu(g, u0 - t - 0.06, u1 + t + 0.06, -PENCERE_DERIN, 0.07, z0 - t - 0.07, z0 - t, PORTLAND)
        if denizlik:
            c.kutu(g, u0 - t - 0.06, u1 + t + 0.06, -PENCERE_DERIN, 0.07, z0 - t - 0.07, z0 - t, PORTLAND)
        c2 = C((c.o[0] - c.n[0] * PENCERE_DERIN, c.o[1] - c.n[1] * PENCERE_DERIN), c.u, c.n, c.L)
        return sash(g, c2, u0, u1, z0, z1, bolme, bas, perde, cam, t, d, False, cerceve)
    w = u1 - u0
    um = (u0 + u1) / 2
    zm = (z0 + z1) / 2 if bas == "duz" else z0 + (z1 - z0) * 0.56
    # u101: düz başlı pencerenin alt kanadı açılır (yukarı kayar); kemerli pencereler sabit
    ac = KANAT and bas == "duz" and zm - z0 >= 0.3
    govde = [(u0 - t / 2, z0 - t / 2), (u1 + t / 2, z0 - t / 2)]
    if ac:
        no = g.pencere_no = getattr(g, "pencere_no", 0) + 1
        g.kanatli = True
        cokgen(g, c, [(u0 - t / 2, zm), (u1 + t / 2, zm), (u1 + t / 2, z1 + t / 2), (u0 - t / 2, z1 + t / 2)], cam, 0.012)      # üst kanadın camı
        iz(g, c, u0, u1, z0, zm, IZ_IC, 0.004)                                                                              # alt kanadın ardı
        if no % 2 == 1:
            with kanat(g, K_PERDE, zm, 0.0, no):
                iz(g, c, u0 + 0.02, u0 + w * 0.46, z0 + 0.02, zm, PERDE_AC, 0.008)
    elif bas == "duz":
        cokgen(g, c, govde + [(u1 + t / 2, z1 + t / 2), (u0 - t / 2, z1 + t / 2)], cam, 0.012)
    else:
        cokgen(g, c, govde + _yay(um, z1, w / 2 + t / 2, bas, 6), cam, 0.012)
    pm = IZ_PERDE[int(round(u0 * 10 + z1 * 7 + w * 3)) % len(IZ_PERDE)]
    if perde == 1:
        iz(g, c, u0, u1, z1 - (z1 - z0) * 0.3, z1, pm, 0.016)
    elif perde == 2:
        iz(g, c, u0, u0 + w * 0.2, z0, z1, pm, 0.016)
        iz(g, c, u1 - w * 0.2, u1, z0, z1, pm, 0.016)
    nx, ny = bolme
    for i in range(1, nx):                                    # düşey cam kayıtları
        uu = u0 + w * i / nx
        iz(g, c, uu - 0.014, uu + 0.014, zm if ac else z0, z1, IZ_BEYAZ, 0.02)
    for a, b in (((zm, z1),) if ac else ((z0, zm), (zm, z1))):     # her kanatta yatay kayıtlar
        for j in range(1, ny):
            zz = a + (b - a) * j / ny
            iz(g, c, u0, u1, zz - 0.014, zz + 0.014, IZ_BEYAZ, 0.02)
    c.kutu(g, u0 - t, u0, 0, d, z0 - t, z1, cerceve)
    c.kutu(g, u1, u1 + t, 0, d, z0 - t, z1, cerceve)
    c.kutu(g, u0, u1, 0, d, z0 - t, z0, cerceve)
    if ac:
        # alt kanat (yukarı kayar): camı, kayıtları ve buluşma kaydı
        with kanat(g, K_SURGU, (zm - z0) * 0.82, 0.0, no):
            cokgen(g, c, govde + [(u1 + t / 2, zm), (u0 - t / 2, zm)], cam, 0.015)
            for i in range(1, nx):
                uu = u0 + w * i / nx
                iz(g, c, uu - 0.014, uu + 0.014, z0, zm, IZ_BEYAZ, 0.02)
            for j in range(1, ny):
                zz = z0 + (zm - z0) * j / ny
                iz(g, c, u0, u1, zz - 0.014, zz + 0.014, IZ_BEYAZ, 0.02)
            c.kutu(g, u0, u1, 0.012, d + 0.012, zm - 0.03, zm + 0.03, cerceve)
    else:
        c.kutu(g, u0, u1, 0.012, d + 0.012, zm - 0.03, zm + 0.03, cerceve)      # buluşma kaydı
    if bas == "duz":
        c.kutu(g, u0 - t, u1 + t, 0, d, z1, z1 + t, cerceve)
    else:
        kemer_halka(g, c, um, z1, w / 2, t, cerceve, bas, 6, d)
    if denizlik:
        c.kutu(g, u0 - t - 0.06, u1 + t + 0.06, 0, 0.14, z0 - t - 0.07, z0 - t, PORTLAND)


def duz_kemer(g, c, u0, u1, z, h=0.24, mat=None):
    """Düz tuğla kemer (gauged arch): pencerenin üstünde yelpaze kesimli lento (levha; konturu çizilir)."""
    cokgen(g, c, [(u0 - 0.06, z), (u1 + 0.06, z), (u1 + 0.17, z + h), (u0 - 0.17, z + h)], mat or D2, 0.022)


def tas_lento(g, c, u0, u1, z, h=0.2, mat=None):
    c.kutu(g, u0 - 0.14, u1 + 0.14, 0, 0.07, z, z + h, mat or PORTLAND)


def sacak_lento(g, c, u0, u1, z, alinlik=False, mat=None):
    """Sıva pencere başlığı: konsollu düz korniş (alinlik: üstünde üçgen alınlık)."""
    m = mat or SIVA_L
    c.kutu(g, u0 - 0.12, u1 + 0.12, 0, 0.07, z, z + 0.12, m)
    c.kutu(g, u0 - 0.2, u1 + 0.2, 0, 0.16, z + 0.12, z + 0.19, m)
    if alinlik:
        c.prizma_uc(g, u0 - 0.2, u1 + 0.2, 0, 0.13, z + 0.19, 0.26, m)


def parmaklik(g, c, u0, u1, o, z0=0.0, h=1.05, aralik=0.2, kaide=True):
    """Siyah dökme demir korkuluk (cepheye paralel): alçak taş kaide, alt ve üst ray, mızrak başlı çubuklar.
    Çubuklar iki yüzlü ince iz levhalarıdır (konturu çizilmez; uzak görünümde atılır)."""
    zb = z0
    if kaide:
        c.kutu(g, u0, u1, o - 0.08, o + 0.08, z0, z0 + 0.14, PORTLAND2, arka=True)
        zb = z0 + 0.14
    zt = z0 + h - 0.14
    c.kutu(g, u0, u1, o - 0.02, o + 0.02, zt, zt + 0.04, DEMIR_S, arka=True)
    c.kutu(g, u0, u1, o - 0.02, o + 0.02, zb + 0.07, zb + 0.11, DEMIR_S, arka=True)
    n = max(2, int(round((u1 - u0) / aralik)))
    g.sid += 1
    for i in range(n):
        uu = u0 + (u1 - u0) * (i + 0.5) / n
        govde = [c.p(uu - 0.014, o, zb), c.p(uu + 0.014, o, zb), c.p(uu + 0.014, o, zt + 0.1), c.p(uu - 0.014, o, zt + 0.1)]
        uc = [c.p(uu - 0.04, o, zt + 0.1), c.p(uu + 0.04, o, zt + 0.1), c.p(uu, o, zt + 0.24)]
        for pts in (govde, uc):
            g.yuz(pts, IZ_DEMIR)
            g.yuz(pts[::-1], IZ_DEMIR)
    g.sid += 1


def parmaklik_yan(g, c, u, o0, o1, z0=0.0, z1=None, h=1.05, n=4):
    """Cepheye dik korkuluk (basamak yanı): eğimli üst ray + dikmeler. z0: o0'daki taban kotu, z1: o1'deki."""
    z1 = z0 if z1 is None else z1
    cubuk(g, c.p(u, o0, z0 + h - 0.12), c.p(u, o1, z1 + h - 0.12), 0.04, DEMIR_S)
    for i in range(n):
        f = i / float(n - 1)
        oo, zz = o0 + (o1 - o0) * f, z0 + (z1 - z0) * f
        cubuk(g, c.p(u, oo, zz), c.p(u, oo, zz + h - 0.02), 0.03 if 0 < i < n - 1 else 0.045, DEMIR_S)


AVLU = 1.15          # bodrum aydınlığının derinliği: cepheden kaldırım korkuluğuna

# ---- u361: alan korkuluğu zemin kat ölçeğinden bağımsız. Gerçekte bodrum aydınlığının (area) ve ön bahçenin dökme demir
# korkuluğu kaldırımdan ~1,0–1,1 m (Victoria dönemi en çok ~4 ft) sabit boydadır; zemin kat 3,6 m'ye uzayınca (ZEMIN_KAT) parça
# düşeyde 1,2 kat ölçeklendiği için korkuluk da 1,26 m'ye uzuyordu. Artık kaldırım kenarındaki korkuluk (avlu() korkuluğu,
# bahce_duvari()) parçanın içinde değil, eşinde ("<parça>__korkuluk") çizilir: korkuluk_ayir(ad) asıl parçayı korkuluksuz,
# eşini yalnız korkulukla kurar; birleştirici eşi zemin katta aynı yere ölçeksiz (zs = 1) koyar. Basamak yanı korkulukları
# (parmaklik_yan) basamaklarla birlikte ölçeklenir, parçada kalır. AtolyeKurucu.cs: KorkulukEk, aynı kural.
KORKULUK_EK = "__korkuluk"
_KORKULUK_G = None       # None: korkuluk parçanın kendisine çizilir; değilse bu geometriye (eş parça ya da atılan geometri)


def _korkuluk_g(g):
    return g if _KORKULUK_G is None else _KORKULUK_G


def korkuluk_ayir(ad):
    """ad parçasının kaldırım korkuluğunu eş parçaya (ad + KORKULUK_EK) taşır: asıl parça korkuluksuz, eşi yalnız korkuluk."""
    asil = PARCA[ad]
    grup, aciklama, hedef = PARCA_BILGI[ad]

    def calistir(g, hedef_g):
        global _KORKULUK_G
        eski, _KORKULUK_G = _KORKULUK_G, hedef_g
        try:
            asil(g)
        finally:
            _KORKULUK_G = eski

    PARCA[ad] = lambda g: calistir(g, G(ad + "_atilan"))
    ekle(ad + KORKULUK_EK, grup, "Alan korkuluğu (u361: %s parçasının kaldırım korkuluğu; zemin kat ölçeğinden bağımsız)" % ad,
         lambda g: calistir(G(ad + "_atilan"), g))


def avlu(g, c, u0, u1, pencere_u=None, korkuluk=True):
    """Bodrum aydınlığı (light well): koyu çukur tabanı, bodrum penceresinin görünen üstü, kaldırım kenarında korkuluk
    (u361: korkuluk_ayir'la ayrılmış parçada eş parçaya çizilir)."""
    yer_levha(g, c, u0, u1, 0.0, AVLU - 0.08, 0.03, IZ_GOLGE)
    if pencere_u:
        a, b = pencere_u
        cokgen(g, c, [(a, 0.04), (b, 0.04), (b, 0.5), (a, 0.5)], CAM2, 0.012)
        c.kutu(g, a - 0.06, b + 0.06, 0, 0.06, 0.5, 0.57, SILME)
        iz(g, c, (a + b) / 2 - 0.014, (a + b) / 2 + 0.014, 0.04, 0.5, IZ_BEYAZ, 0.02)
    if korkuluk:
        parmaklik(_korkuluk_g(g), c, u0, u1, AVLU)


def panelli_kapi(g, c, u0, u1, z0, z1, mat=None, cift=False, cam_ust=False):
    """Panelli ahşap kapı kanadı (parlak renkli): kabartma paneller, pirinç tokmak ve mektup ağzı."""
    if _BOSLUK is not None and any(kk[0] == "panel" and kk[2] is c for kk in _BOSLUK):
        # u340: kapı duvarın içinde (kapı nişi): panelde kapı ölçüsünde boşluk, kanat 12 cm geride; eşik taşı nişin tabanında
        _BOSLUK.append(("acik", g, c, u0, u1, z0, z1))
        c.kutu(g, u0, u1, -0.14, 0.02, z0 - 0.03, z0, PORTLAND)
        c2 = C((c.o[0] - c.n[0] * 0.12, c.o[1] - c.n[1] * 0.12), c.u, c.n, c.L)
        return panelli_kapi(g, c2, u0, u1, z0, z1, mat, cift, cam_ust)
    m = mat or VR
    w, h = u1 - u0, z1 - z0
    um = (u0 + u1) / 2

    def govde(ua, ub, sutun):
        c.kutu(g, ua, ub, 0, 0.05, z0, z1, m)
        for a, b in sutun:
            for p, q in ((0.07, 0.36), (0.42, 0.7), (0.76, 0.93)):
                if cam_ust and p > 0.7:
                    cokgen(g, c, [(u0 + w * a, z0 + h * p), (u0 + w * b, z0 + h * p), (u0 + w * b, z0 + h * q), (u0 + w * a, z0 + h * q)], CAM2, 0.056)
                else:
                    c.kutu(g, u0 + w * a, u0 + w * b, 0.05, 0.068, z0 + h * p, z0 + h * q, m)
                    # kabartmanın ışık alan kenarı (koyu kapıda kontur görünmez: açık renkli ince iz)
                    iz(g, c, u0 + w * a, u0 + w * b, z0 + h * q - 0.016, z0 + h * q, IZ_KABARTMA, 0.07)
                    iz(g, c, u0 + w * a, u0 + w * a + 0.016, z0 + h * p, z0 + h * q, IZ_KABARTMA, 0.07)

    def aksam(ua, ub):
        """Tokmak ve mektup ağzının [ua, ub] dilimine düşen kısmı."""
        a, b = max(ua, u0 + w * 0.47), min(ub, u0 + w * 0.53)
        if b > a:
            c.kutu(g, a, b, 0.05, 0.11, z0 + h * 0.5, z0 + h * 0.56, PIRINC)                     # tokmak
        a, b = max(ua, u0 + w * 0.36), min(ub, u0 + w * 0.64)
        if b > a:
            iz(g, c, a, b, z0 + h * 0.385, z0 + h * 0.41, IZ_PIRINC, 0.07)                       # mektup ağzı

    sutunlar = ((0.1, 0.46), (0.54, 0.9))
    # u101: kanat menteşeli (içeri açılır); çift kapıda iki kanat ortadan ayrılır. Panel bulunamazsa eski tek parça hâl.
    if KANAT and kapi_boslugu(g, c, u0, u1, z0, z1):
        if cift:
            e = 0.002
            for ua, ub, mnt, uc, st in ((u0, um - e, u0, um, sutunlar[:1]), (um + e, u1, u1, um, sutunlar[1:])):
                with kapi_mentese(g, c, mnt, uc):
                    govde(ua, ub, st)
                    iz(g, c, max(ua, um - 0.012), min(ub, um + 0.012), z0, z1, IZ_DEMIR, 0.056)
                    aksam(ua, ub)
                    kanat_arkasi(g, c, ua, ub, z0, z1, m)
        else:
            with kapi_mentese(g, c, u0, u1):
                govde(u0, u1, sutunlar)
                aksam(u0, u1)
                kanat_arkasi(g, c, u0, u1, z0, z1, m)
        return
    govde(u0, u1, sutunlar)
    if cift:
        iz(g, c, um - 0.012, um + 0.012, z0, z1, IZ_DEMIR, 0.056)
    aksam(u0, u1)


def yelpaze(g, c, um, z, r, mat=CAM):
    """Yarım daire yelpaze ışıklık (fanlight): cam + ışınsal kayıtlar + kemer sövesi."""
    cokgen(g, c, _yay(um, z, r, "yarim", 6), mat, 0.012)
    for a in (math.pi / 4, math.pi / 2, 3 * math.pi / 4):
        p0, p1 = (um + 0.12 * math.cos(a), z + 0.12 * math.sin(a)), (um + r * math.cos(a), z + r * math.sin(a))
        nx, nz = -math.sin(a) * 0.013, math.cos(a) * 0.013
        cokgen(g, c, [(p0[0] + nx, p0[1] + nz), (p0[0] - nx, p0[1] - nz), (p1[0] - nx, p1[1] - nz), (p1[0] + nx, p1[1] + nz)], IZ_BEYAZ, 0.02)
    cokgen(g, c, _yay(um, z, 0.13, "yarim", 4), IZ_BEYAZ, 0.021)
    kemer_halka(g, c, um, z, r, 0.09, SILME, "yarim", 6, 0.06)


def basamaklar(g, c, u0, u1, o1, z, n=3, mat=None):
    """Kapıya çıkan basamaklar: sahanlık (cephede, z kotunda) + n basamak, o1'de kaldırıma iner."""
    do = (o1 - 0.42) / n
    c.kutu(g, u0, u1, 0, 0.42, 0.0, z, mat or PORTLAND)
    for i in range(n):
        c.kutu(g, u0, u1, 0.42 + i * do, 0.42 + (i + 1) * do, 0.0, z * (n - i) / (n + 1.0), PORTLAND2 if i % 2 == 0 else (mat or PORTLAND))


def saksi_k(g, x, y, z=0.0, r=0.16, cicek=0):
    dsil(g, x, y, z, z + 0.3, r * 0.8, 6, SAKSI, r1=r, kapak=(False, True), kapak_mat=AHSAP2)
    meyve(g, x, y, z + 0.3, r * 1.25, YAPRAK, n=6, rz=r * 1.6)
    meyve(g, x, y, z + 0.3 + r * 1.1, r * 0.5, CICEK[cicek % len(CICEK)], n=5)


def asili_sepet(g, x, y, z, cicek=0):
    """Asılı çiçek sepeti (pub): askı + yarım küre sepet + çiçekler."""
    cubuk(g, (x, y, z), (x, y, z + 0.4), 0.02, DEMIR_S)
    dsil(g, x, y, z - 0.22, z, 0.1, 6, AHSAP2, r1=0.24, kapak=(False, False))
    meyve(g, x, y, z - 0.02, 0.27, YAPRAK, n=6, rz=0.26)
    for i in range(3):
        a = i * 2.1 + 0.4
        meyve(g, x + math.cos(a) * 0.17, y + math.sin(a) * 0.17, z + 0.06, 0.09, CICEK[(cicek + i) % len(CICEK)], n=5)


# ---------------------------------------------------------------- eski parçaların Londra hâli (aynı adla)

for _ad in ("kose_dis", "kose_boru", "silme", "kaide", "sacak", "cati_egim", "cati_kose", "cati_semer", "tabela_bant", "duvar_duz", "baca", "cati_penceresi"):
    PARCA_HAFIF.pop(_ad, None)          # uzak görünüm artık yeni (sade) Londra parçalarından türetilir


def pencere(g, c, u0, u1, z0, z1, kemer=False, bolme=1, yatay=True, cam=CAM, t=0.12, perde=1, sove=True):
    """Pastel apartman (boyalı sıva teras) pencereleri de giyotin: eski çağrılar aynı imzayla Londra penceresi çizer."""
    w = u1 - u0
    nx = 3 if w >= 1.0 else 2 if w >= 0.7 else 1
    if kemer:
        sash(g, c, u0, u1, z0, z1, (nx, 2), "yarim", 1 if perde else 0, cam)
    else:
        sash(g, c, u0, u1, z0, z1, (nx, 2 if yatay else 1), "duz", 2 if perde == 1 and w >= 1.0 else 1 if perde else 0, cam)
        if sove:
            c.kutu(g, u0 - 0.13, u1 + 0.13, 0, 0.08, z1 + 0.06, z1 + 0.17, SILME)       # sıva başlık


@parca("duvar", "Tek giyotin pencere")
def duvar_pencere(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.88, 1.92, 0.85, 2.45)


@parca("duvar", "Çift giyotin pencere")
def duvar_cift(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.42, 1.2, 0.85, 2.45, perde=2)
    pencere(g, c, 1.6, 2.38, 0.85, 2.45, perde=2)


@parca("duvar", "Yarım daire başlı pencere")
def duvar_kemerli(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.9, 1.9, 0.85, 2.0, kemer=True)


@parca("duvar", "Saksılı pencere")
def duvar_saksi(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.88, 1.92, 0.95, 2.45)
    cicek_kutusu(g, c, 0.8, 2.0, 0.86)


@parca("duvar", "Giyotin pencere (2/2)")
def duvar_panjur(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.9, 1.9, 0.85, 2.45, (2, 1), perde=1)
    c.kutu(g, 0.77, 2.03, 0, 0.08, 2.51, 2.62, SILME)


@parca("duvar", "Giyotin pencere (storu inik)")
def duvar_panjur_kapali(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.9, 1.9, 0.85, 2.45, (2, 1), perde=0)
    iz(g, c, 0.9, 1.9, 1.5, 2.45, IZ_PERDE[0], 0.016)
    c.kutu(g, 0.77, 2.03, 0, 0.08, 2.51, 2.62, SILME)


@parca("duvar", "Pencere + demir saksılık")
def duvar_stor(g):
    c = on()
    panel(g, c)
    pencere(g, c, 0.85, 1.95, 0.95, 2.45)
    c.kutu(g, 0.7, 2.1, 0.2, 0.23, 0.5, 0.8, DEMIR_S)
    for uu in (0.7, 2.07):
        c.kutu(g, uu, uu + 0.03, 0, 0.22, 0.5, 0.8, DEMIR_S)
    for i in range(3):
        p = c.p(0.95 + i * 0.45, 0.11, 0.7)
        meyve(g, p[0], p[1], 0.68, 0.13, YAPRAK, n=5)
        meyve(g, p[0], p[1], 0.8, 0.07, CICEK[i % len(CICEK)], n=5)


@parca("duvar", "Alınlıklı pencere (sıva başlık + üçgen alınlık)")
def duvar_alinlik(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.88, 1.92, 0.8, 2.3, (3, 2), perde=2)
    sacak_lento(g, c, 0.88, 1.92, 2.36, alinlik=True, mat=SILME)


@parca("duvar", "Balkonlu uzun pencere (dökme demir korkuluk)")
def duvar_balkon(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.85, 1.95, 0.3, 2.5, (2, 2), perde=2, denizlik=False)
    c.kutu(g, 0.45, 2.35, 0, 0.5, 0.1, 0.2, SILME2)
    parmaklik(g, c, 0.48, 2.32, 0.46, 0.2, 0.95, 0.17, kaide=False)
    for uu in (0.48, 2.32):
        cubuk(g, c.p(uu, 0.02, 1.03), c.p(uu, 0.46, 1.03), 0.035, DEMIR_S)


@parca("duvar", "İki dar pencere")
def duvar_dar(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.52, 1.08, 0.8, 2.5, (1, 2), perde=1)
    sash(g, c, 1.72, 2.28, 0.8, 2.5, (1, 2), perde=1)


@parca("duvar", "Geniş atölye penceresi (küçük camlı)")
def duvar_genis(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.4, 2.4, 0.9, 2.5, (6, 2), perde=0)


@parca("duvar", "Yuvarlak pencere (öküz gözü)")
def duvar_yuvarlak(g):
    c = on()
    panel(g, c)
    pts = [(1.4 + 0.45 * math.cos(2 * math.pi * i / 10), 1.75 + 0.45 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
    cokgen(g, c, pts, CAM, 0.012)
    for i in range(10):
        a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        cokgen(g, c, [(1.4 + 0.45 * math.cos(a0), 1.75 + 0.45 * math.sin(a0)), (1.4 + 0.56 * math.cos(a0), 1.75 + 0.56 * math.sin(a0)),
                      (1.4 + 0.56 * math.cos(a1), 1.75 + 0.56 * math.sin(a1)), (1.4 + 0.45 * math.cos(a1), 1.75 + 0.45 * math.sin(a1))], SILME, 0.05)
    iz(g, c, 1.386, 1.414, 1.3, 2.2, IZ_BEYAZ, 0.02)
    iz(g, c, 0.95, 1.85, 1.736, 1.764, IZ_BEYAZ, 0.02)


@parca("duvar", "Düz duvar (kör pencere nişi)")
def duvar_duz(g):
    c = on()
    panel(g, c)
    cokgen(g, c, [(0.9, 0.85), (1.9, 0.85), (1.9, 2.45), (0.9, 2.45)], D2, 0.012)
    c.kutu(g, 0.82, 1.98, 0, 0.1, 0.72, 0.79, SILME2)


@parca("duvar", "Düz duvar (tuğla izi, sokak adı levhası)")
def duvar_duz_tugla(g):
    c = on()
    panel(g, c)
    tugla_izi(g, c, 31, 5)
    c.kutu(g, 0.5, 1.5, 0, 0.03, 2.2, 2.52, SILME)
    iz(g, c, 0.58, 1.42, 2.3, 2.42, IZ_DEMIR, 0.034)


@parca("duvar", "Düz duvar (iniş borusu, havalandırma)")
def duvar_duz_kutu(g):
    c = on()
    panel(g, c)
    c.kutu(g, 2.2, 2.3, 0, 0.1, 0.0, KAT, DEMIR_S)
    c.kutu(g, 2.16, 2.34, 0, 0.13, 2.3, 2.5, DEMIR_S)
    c.kutu(g, 0.6, 1.0, 0, 0.04, 0.4, 0.7, PORTLAND2)
    tugla_izi(g, c, 37, 3, u1=2.0)


@parca("zemin", "Zemin kat penceresi (giyotin, pencere korkuluklu)")
def zemin_pencere(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.85, 1.95, 0.95, 2.35, (3, 2), perde=1)
    c.kutu(g, 0.72, 2.08, 0, 0.08, 2.41, 2.52, SILME)
    parmaklik(g, c, 0.78, 2.02, 0.16, 0.88, 0.55, 0.16, kaide=False)


@parca("kose", "Dış köşe: sıva köşe taşları (quoin)")
def kose_dis(g):
    z, i = 0.02, 0
    while z < KAT - 0.2:
        w = 0.44 if i % 2 == 0 else 0.3
        kutu(g, -A - 0.035, -A + w, -A - 0.035, -A + (0.74 - w), z, z + 0.4, SILME, atla=())
        z += 0.5
        i += 1


@parca("kose", "İniş borusu (u343: Londra üsluplarında dış köşede, köşe parçasına ek; kat kat üst üste biner)")
def inis_borusu(g):
    x, y = -A + 0.42, -A - 0.07
    kutu(g, x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, KAT, DEMIR_S)
    kutu(g, x - 0.08, x + 0.08, y - 0.07, -A, 2.4, 2.46, DEMIR_S, atla=())        # duvar kelepçesi


@parca("kose", "Dış köşe: köşe taşları + dökme demir iniş borusu")
def kose_boru(g):
    PARCA["kose_dis"](g)
    x, y = -A + 0.6, -A - 0.07
    kutu(g, x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, KAT, DEMIR_S)
    kutu(g, x - 0.09, x + 0.09, y - 0.07, -A, 2.1, 2.16, DEMIR_S, atla=())


@parca("bant", "Kat silmesi (sıva)")
def silme(g):
    c = on()
    c.kutu(g, -0.04, HUCRE + 0.04, 0, 0.07, -0.16, -0.05, SILME)
    c.kutu(g, -0.07, HUCRE + 0.07, 0, 0.13, -0.05, 0.0, SILME2)


@parca("bant", "Taş kaide (sade)")
def kaide(g):
    c = on()
    c.kutu(g, -0.05, HUCRE + 0.05, 0, 0.06, 0.0, 0.4, PORTLAND2)
    c.kutu(g, -0.07, HUCRE + 0.07, 0, 0.09, 0.4, 0.46, PORTLAND)


@parca("cati", "Saçak (korniş, saçak tahtası, dökme demir oluk)")
def sacak(g):
    c = on()
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.12, -0.22, -0.08, SILME2)
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.26, -0.08, 0.02, SILME)
    c.kutu(g, -0.02, HUCRE + 0.02, 0.2, 0.34, -0.02, 0.09, CT2)                # kalın saçak ucu (arduvazın bittiği yer)
    # u358 (A2): kutu oluk kalktı; yarım yuvarlak oluk ayrı parça ("oluk"), yalnız saçak kenarında (alınlıkta yok)
    # u341: korniş altında konsol (modillion) sırası ve diş (dentil) bandı: gerçek Viktorya / Georgian saçağı
    for i in range(8):
        uu = 0.175 + i * 0.35
        c.kutu(g, uu - 0.045, uu + 0.045, 0, 0.22, -0.2, -0.08, SILME)
    for i in range(28):
        uu = 0.05 + i * 0.1
        c.kutu(g, uu - 0.025, uu + 0.025, 0, 0.06, -0.3, -0.22, SILME2)


@parca("cati", "Saçak köşesi")
def sacak_kose(g):
    kutu(g, -A - 0.34, -A, -A - 0.34, -A, -0.02, 0.09, CT2, atla=())
    kutu(g, -A - 0.26, -A, -A - 0.26, -A, -0.22, -0.02, SILME, atla=())


# ---- u358 (A2): yağmur oluğu. Dökme demir yarım yuvarlak oluk saçak ucunun hemen dışında (o 0,345…0,475, üst kenarı duvar
# tepesinde, z = 0); konsollar 0,7 m arayla. Birleştirici (_cati / AtolyeKurucu.Cati) yalnız saçak kenarına koyar: kenarın üç kafes
# noktası da çatı yüksekliği 0'da (alınlık kenarında orta nokta yüksek: oluk yok). Köşe: iki saçak kenarı birleşiyorsa köşe parçası,
# biri alınlıksa uç kapağı. Ağız: köşede iniş borusu varsa oluktan boruya kuğu boynu (boru saçak yüzündeyse düz, alınlık yüzündeyse
# köşeyi dönerek).
OLUK_O, OLUK_R = 0.41, 0.065


def _oluk_profil(n=6, r=OLUK_R):
    """Yarım yuvarlak kesit (o, z): önden (o büyük) alta, alttan arkaya."""
    return [(OLUK_O + r * math.cos(math.pi * i / n), -r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _oluk_kosu(g, c, u0, u1):
    pr = _oluk_profil()
    for (oa, za), (ob, zb) in zip(pr, pr[1:]):
        levha(g, [c.p(u0, oa, za), c.p(u0, ob, zb), c.p(u1, ob, zb), c.p(u1, oa, za)], IZ_DEMIR, cift=True)
    c.kutu(g, u0, u1, OLUK_O + OLUK_R - 0.012, OLUK_O + OLUK_R + 0.012, -0.014, 0.012, DEMIR_S)     # ön kenar boncuğu


def _oluk(g, ic0=False, ic1=False):
    """Hücre boyu oluk. ic0 / ic1: u = 0 / u = HUCRE ucu iç köşede (u361): oluk OLUK_IC kadar kısa, köşeyi oluk_ic_kose doldurur."""
    c = on()
    u0, u1 = (OLUK_IC if ic0 else 0.0), (HUCRE - OLUK_IC if ic1 else HUCRE)
    _oluk_kosu(g, c, u0, u1)
    for uu in (0.35, 1.05, 1.75, 2.45):                                            # konsollar
        if u0 < uu < u1:
            c.kutu(g, uu - 0.016, uu + 0.016, 0.3, OLUK_O + OLUK_R + 0.01, -OLUK_R - 0.012, -OLUK_R + 0.002, DEMIR_S)


@parca("cati", "Yağmur oluğu (u358: dökme demir yarım yuvarlak, konsollu; yalnız saçak kenarında)")
def oluk(g):
    _oluk(g)


# ---- u361: L biçimli çatının iç köşesi. İki saçak oluğu iç köşede birbirinin içinden geçiyor, uçlarına da uç kapağı geliyordu
# (iki oluk + iki kapak üst üste). Gerçekte iç köşede tek bir 90° iç köşe parçası (internal angle) olur: iki kol köşegende
# gönye ile birleşir, düz oluklar bu parçanın iki ucuna oturur. İç köşe: hücrenin i yüzü saçak kenarı, i köşesinin ötesindeki
# komşu (YON[i−1]) dolu ve çapraz hücrenin (i+1) yüzü de saçak kenarı. Oluk o uçta OLUK_IC kadar kısalır (oluk_ic*), köşe parçasını
# u = 0 ucu iç köşede olan yüz koyar (her iç köşede bir kez), uç kapağı konmaz. AtolyeKurucu.Cati: aynı kural.
OLUK_IC = OLUK_O + OLUK_R + 0.012       # öbür oluğun ön kenar boncuğunun dış yüzü: iç köşe parçasının kolları buraya kadar


ekle("oluk_ic", "cati", "Yağmur oluğu, u = 0 ucu iç köşede (u361: iç köşe parçasına kadar)", lambda g: _oluk(g, True, False))
ekle("oluk_ic_son", "cati", "Yağmur oluğu, u = HUCRE ucu iç köşede (u361)", lambda g: _oluk(g, False, True))
ekle("oluk_ic_iki", "cati", "Yağmur oluğu, iki ucu da iç köşede (u361)", lambda g: _oluk(g, True, True))


def oluk_parca(ic0, ic1):
    """Oluk parçasının adı (uçların iç köşede olup olmadığına göre). AtolyeKurucu.cs: OlukParca."""
    return ("oluk_ic_iki" if ic1 else "oluk_ic") if ic0 else ("oluk_ic_son" if ic1 else "oluk")


@parca("cati", "Oluk iç köşesi (u361: L çatının iç köşesinde tek 90° iç köşe parçası, iki kol köşegende gönyeli)")
def oluk_ic_kose(g):
    # kök: hücre ortası; köşe (−A, −A), bu yüzün u = 0 ucu. Kol 1 bu yüzün oluğu (u boyunca), kol 2 köşeden ötedeki duvarın (u = 0
    # düzlemi) oluğu (o boyunca, u = profilin o'su). Her profil noktası köşegende (u = o) başlar, OLUK_IC'de düz oluğa bağlanır.
    c = on()
    pr = _oluk_profil()
    E = OLUK_IC
    for (oa, za), (ob, zb) in zip(pr, pr[1:]):
        levha(g, [c.p(oa, oa, za), c.p(ob, ob, zb), c.p(E, ob, zb), c.p(E, oa, za)], IZ_DEMIR, cift=True)
        levha(g, [c.p(oa, oa, za), c.p(oa, E, za), c.p(ob, E, zb), c.p(ob, ob, zb)], IZ_DEMIR, cift=True)
    ob0, ob1 = OLUK_O + OLUK_R - 0.012, OLUK_O + OLUK_R + 0.012
    c.kutu(g, ob0, E, ob0, ob1, -0.014, 0.012, DEMIR_S)                             # ön kenar boncuğunun köşesi


@parca("cati", "Oluk köşesi (u358: iki saçak kenarının birleştiği dış köşe)")
def oluk_kose(g):
    # kök: hücre ortası; köşe (−A, −A). Ön kenarın oluğu köşeden dışarı, sol kenarınkinin hizasına uzar.
    c = on()
    _oluk_kosu(g, c, -(OLUK_O + OLUK_R), 0.0)
    sol = cer((-A, A), (-1, 0), HUCRE)                                              # sol yüz (u yukarıdan aşağı: köşe u = HUCRE)
    _oluk_kosu(g, sol, HUCRE, HUCRE + OLUK_O - OLUK_R)
    pr = _oluk_profil() + [(OLUK_O - OLUK_R, 0.0)]
    levha(g, [c.p(-(OLUK_O + OLUK_R), o, z) for o, z in pr], DEMIR_S, cift=True)    # dış uç kapalı


@parca("ayrinti", "Oluk uç kapağı (u358: alınlık köşesinde oluğun bittiği yer)")
def oluk_son(g):
    c = on()
    pr = _oluk_profil() + [(OLUK_O - OLUK_R, 0.0)]
    levha(g, [c.p(0.0, o, z) for o, z in pr], DEMIR_S, cift=True)


def _oluk_borusu(g, pts, r=0.045):
    for a, b in zip(pts, pts[1:]):
        cubuk(g, a, b, 2 * r, DEMIR_S)


@parca("ayrinti", "Oluk ağzı (u358: oluktan iniş borusuna kuğu boynu; boru oluğun yüzünde)")
def oluk_agiz(g):
    # kök: hücre ortası, u = 0; birleştirici kay ile borunun u'suna (0,42 / 0,6) kaydırır
    c = on()
    _oluk_borusu(g, [c.p(0.0, OLUK_O, -0.05), c.p(0.0, OLUK_O, -0.2), c.p(0.0, 0.07, -0.5), c.p(0.0, 0.07, -0.62)])
    c.kutu(g, -0.06, 0.06, 0.0, 0.12, -0.6, -0.55, DEMIR_S)                      # duvar kelepçesi


def _oluk_agiz_kose(g, ub):
    # boru alınlık yüzünde (bu parçanın yüzü, u = ub); oluk soldaki saçak yüzünde, ucu bu yüzün düzleminde (o = 0)
    c = on()
    _oluk_borusu(g, [c.p(-OLUK_O, -0.06, -0.05), c.p(-OLUK_O, -0.06, -0.2), c.p(-OLUK_O, 0.07, -0.28), c.p(ub, 0.07, -0.56), c.p(ub, 0.07, -0.66)])
    c.kutu(g, ub - 0.06, ub + 0.06, 0.0, 0.12, -0.64, -0.59, DEMIR_S)


ekle("oluk_agiz_kose", "ayrinti", "Oluk ağzı, köşeyi dönen (u358: boru alınlık yüzünde, u = 0,42)", lambda g: _oluk_agiz_kose(g, 0.42))
ekle("oluk_agiz_kose_b", "ayrinti", "Oluk ağzı, köşeyi dönen (u358: köşe borusu, u = 0,6)", lambda g: _oluk_agiz_kose(g, 0.6))


def _sira_izi(g, yuzler, n=2):
    """Çatı yüzünde birkaç çok ince yatay sıra izi (kontursuz). yuzler: (eşleyici, satırın x başlangıcı, ters mi)."""
    for es, x0, ters in yuzler:
        for i in range(n):
            v = A * (i + 0.8) / (n + 0.6)
            e = 0.02
            pts = [es(x0(v), v, v / A + e), es(A, v, v / A + e), es(A, v + 0.026, (v + 0.026) / A + e), es(x0(v + 0.026), v + 0.026, (v + 0.026) / A + e)]
            levha(g, pts[::-1] if ters else pts, IZ_C)


@parca("cati", "Çatı karosu: eğim (düz renk arduvaz, ince sıra izleri)")
def cati_egim(g):
    _cati_yuzu(g, 0, 0, 1, 1, 0)
    _sira_izi(g, [(lambda u, v, z: (u, v, z), lambda v: 0.0, False)], 4)          # u348 (B4): sıra izi 2 → 4 (seyrekti)


@parca("cati", "Çatı karosu: dış köşe (kırma, mahya şeritli)")
def cati_kose(g):
    _cati_yuzu(g, 0, 0, 1, 0, 0)
    cubuk(g, (0, 0, 0.03), (A, A, 1.03), 0.16, CT2, 0.1)
    _sira_izi(g, [(lambda u, v, z: (u, v, z), lambda v: v + 0.1, False), (lambda u, v, z: (v, u, z), lambda v: v + 0.1, True)], 2)


@parca("cati", "Mahya kapağı (x yönünde yarım hücre; birleştirici beşik / kırma çatının tepe çizgisine koyar)")
def cati_mahya_x(g):
    cubuk(g, (-0.01, 0, 0.03), (A + 0.01, 0, 0.03), 0.16, CT2, 0.1)


@parca("cati", "Mahya kapağı (y yönünde yarım hücre)")
def cati_mahya_y(g):
    cubuk(g, (0, -0.01, 0.03), (0, A + 0.01, 0.03), 0.16, CT2, 0.1)


@parca("cati", "Çatı karosu: semer (mahya şeritli)")
def cati_semer(g):
    _cati_yuzu(g, 1, 0, 1, 0, 1)
    cubuk(g, (0, 0, 1.03), (A, A, 1.03), 0.16, CT2, 0.1)


@parca("ayrinti", "Baca (tuğla gövde, taş başlık, seramik külahlar)")
def baca(g):
    kutu(g, -0.36, 0.36, -0.26, 0.26, -1.2, 1.5, D)
    kutu(g, -0.4, 0.4, -0.3, 0.3, 1.26, 1.36, D2, atla=())
    kutu(g, -0.42, 0.42, -0.32, 0.32, 1.5, 1.6, PORTLAND, atla=())
    for i, sx in enumerate((-0.2, 0.2)):
        dsil(g, sx, 0, 1.6, 1.98, 0.11, 6, KULAH if i == 0 else KULAH2, r1=0.085, kapak=(False, True), kapak_mat=DEMIR_S)


@parca("ayrinti", "Sıra baca (ortak duvarda: uzun tuğla kütle, sıra sıra külahlar)")
def baca_sira(g):
    kutu(g, -0.27, 0.27, -0.95, 0.95, -0.4, 2.55, D)
    kutu(g, -0.31, 0.31, -0.99, 0.99, 2.25, 2.35, D2, atla=())
    kutu(g, -0.33, 0.33, -1.01, 1.01, 2.55, 2.66, PORTLAND, atla=())
    for i in range(5):
        y = -0.72 + i * 0.36
        dsil(g, 0, y, 2.66, 3.02 + (0.08 if i % 2 else 0.0), 0.12, 6, KULAH if i % 3 else KULAH2, r1=0.09, kapak=(False, True), kapak_mat=DEMIR_S)


def _baca_sira_hafif(g):
    kutu(g, -0.27, 0.27, -0.95, 0.95, -0.4, 2.6, D)
    kutu(g, -0.12, 0.12, -0.8, 0.8, 2.6, 2.98, KULAH, atla=())


PARCA_HAFIF["baca_sira"] = _baca_sira_hafif


@parca("ayrinti", "Çatı penceresi (kurşun kaplı, giyotin)")
def cati_penceresi(g):
    # u352 (B5): gövde ve düz kurşun tepe çatının içine 2,3 m'ye kadar uzanır. Eskiden 1,6 m'de bitiyordu: kırma çatıda (eğim
    # 0,61) arka yüz çatıdan 0,33 m taşıyor, pencere çatıya oturmamış bir kutu gibi duruyordu. Beşik / mansartta da gömülü kalır.
    kutu(g, -0.55, 0.55, 0.2, 2.3, 0.0, 1.22, KURSUN, atla=("zn", "yp"))
    kutu(g, -0.63, 0.63, 0.12, 2.3, 1.22, 1.3, KURSUN, atla=())
    for x in (-0.6, 0.6):                                                          # kurşun yanak dikiş izi
        kutu(g, x - 0.012, x + 0.012, 0.12, 0.2, 1.22, 1.3, IZ_GOLGE, atla=())
    c = C((-0.55, 0.2), (1, 0), (0, -1), 1.1)
    sash(g, c, 0.2, 0.9, 0.28, 1.08, (2, 1), perde=1, t=0.05, d=0.04, denizlik=False)
    kutu(g, -0.6, 0.6, 0.1, 0.2, 0.12, 0.2, SILME, atla=())


@parca("ayrinti", "Mansart penceresi (parapetin arkasında, kurşun kaplı)")
def mansart_penceresi(g):
    # kök: hücrenin ön kenarının ortası, çatı tabanı; parapetin arkasında mansart eğimine oturur
    # u352 (B5): arka 1,7 → 2,75 m (Londra mansartının üst eğimi 0,21: eskiden arka yüz çatıdan 0,2 m taşıyordu)
    kutu(g, -0.5, 0.5, 0.42, 2.75, 0.3, 1.5, KURSUN, atla=("zn", "yp"))
    kutu(g, -0.57, 0.57, 0.35, 2.75, 1.5, 1.57, KURSUN, atla=())
    c = C((-0.5, 0.42), (1, 0), (0, -1), 1.0)
    sash(g, c, 0.18, 0.82, 0.62, 1.36, (2, 1), perde=1, t=0.05, d=0.04, denizlik=False)


@parca("cati", "Parapet (korniş + alçak duvar + taş harpuşta)")
def parapet(g):
    c = on()
    c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.1, -0.26, -0.12, PORTLAND2)
    c.kutu(g, -0.05, HUCRE + 0.05, 0, 0.22, -0.12, -0.02, PORTLAND)             # korniş
    c.kutu(g, 0, HUCRE, -DK, 0, -0.02, 0.78, D, arka=True)
    c.kutu(g, -0.03, HUCRE + 0.03, -DK - 0.04, 0.05, 0.78, 0.87, PORTLAND, arka=True)   # harpuşta


@parca("cati", "Parapet köşesi")
def parapet_kose(g):
    kutu(g, -A - 0.22, -A, -A - 0.22, -A, -0.12, -0.02, PORTLAND, atla=())
    kutu(g, -A - 0.1, -A, -A - 0.1, -A, -0.26, -0.12, PORTLAND2, atla=())
    kutu(g, -A - 0.05, -A + DK + 0.04, -A - 0.05, -A + DK + 0.04, 0.78, 0.87, PORTLAND, atla=())


@parca("cati", "Korkuluk duvarı (düz çatı parapeti, taş harpuştalı)")
def korkuluk(g):
    c = on()
    c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.16, -0.12, -0.02, PORTLAND)
    c.kutu(g, 0, HUCRE, -DK, 0, -0.02, 0.7, D, arka=True)
    c.kutu(g, -0.03, HUCRE + 0.03, -DK - 0.04, 0.05, 0.7, 0.79, PORTLAND, arka=True)


@parca("ayrinti", "Baca (düz çatıda: kısa tuğla baca, tek külah)")
def baca_ince(g):
    # kök çatıdan 0,9 m yukarıda (kural öyle koyar): gövde çatıya iner
    kutu(g, -0.24, 0.24, -0.24, 0.24, -1.0, 0.1, D)
    kutu(g, -0.29, 0.29, -0.29, 0.29, 0.1, 0.2, PORTLAND, atla=())
    dsil(g, 0, 0, 0.2, 0.56, 0.11, 6, KULAH, r1=0.085, kapak=(False, True), kapak_mat=DEMIR_S)


@parca("cati", "Düz çatı (kurşun / asfalt kaplama)")
def duz_cati(g):
    kutu(g, -A, A, -A, A, 0.0, 0.08, PM("Teras", "#b9bfc4"))


@parca("cati", "Demir korkuluk (mızrak başlı)")
def korkuluk_demir(g):
    parmaklik(g, on(), 0, HUCRE, -0.08, 0.0, 1.05, 0.2, kaide=False)


@parca("cati", "Kule tepesi: arduvaz külah")
def kule_sivri(g):
    e = A + 0.2
    kutu(g, -e, e, -e, e, -0.14, 0.04, PORTLAND, atla=())
    kati(g, [(-e, -e, 0.04), (e, -e, 0.04), (e, e, 0.04), (-e, e, 0.04), (0, 0, 4.6)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], CT)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        cubuk(g, (sx * e, sy * e, 0.08), (0, 0, 4.64), 0.1, CT2, 0.08)
    cubuk(g, (0, 0, 4.5), (0, 0, 5.3), 0.05, DEMIR_S)
    meyve(g, 0, 0, 4.95, 0.11, PIRINC)


@parca("cati", "Kule tepesi: kurşun kubbe (fenerli)")
def kule_kubbe(g):
    e = A + 0.15
    kutu(g, -e, e, -e, e, -0.14, 0.04, PORTLAND, atla=())
    profil = [(1.3, 0.04), (1.25, 0.7), (1.0, 1.4), (0.6, 1.9), (0.3, 2.1)]
    for (r0, z0), (r1, z1) in zip(profil, profil[1:]):
        dsil(g, 0, 0, z0, z1, r0, 8, CT, r1=r1, kapak=(False, False))
    dsil(g, 0, 0, 2.1, 2.7, 0.26, 8, PORTLAND, kapak=(False, True))
    dsil(g, 0, 0, 2.7, 3.1, 0.34, 8, CT, r1=0.03, kapak=(True, False))
    cubuk(g, (0, 0, 3.05), (0, 0, 3.6), 0.04, DEMIR_S)
    meyve(g, 0, 0, 3.45, 0.1, PIRINC)


# ---------------------------------------------------------------- dükkân cephesi (Victoria tarzı shopfront)

def _dukkan_pilastr(g, c, z1=2.3):
    """Hücrenin iki ucunda yarım pilastr (komşu hücreninkiyle birleşir): kaide + gövde."""
    for a, b in ((0.0, 0.12), (HUCRE - 0.12, HUCRE)):
        c.kutu(g, a, b, 0, 0.13, 0.0, z1, VR)
        c.kutu(g, a, b, 0, 0.16, 0.0, 0.5, VR)


def _kaide_panel(g, c, u0, u1, z1, n=2):
    """Vitrin altındaki alçak kaide (stall riser): boyalı ahşap, kabartma panolu."""
    c.kutu(g, u0, u1, 0, 0.1, 0.0, z1, VR)
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n + 0.08, u0 + (u1 - u0) * (i + 1) / n - 0.08
        cokgen(g, c, [(a, 0.1), (b, 0.1), (b, z1 - 0.1), (a, z1 - 0.1)], VR, 0.115)
    c.kutu(g, u0 - 0.02, u1 + 0.02, 0, 0.16, z1, z1 + 0.05, SILME2)             # vitrin eşiği


def _vitrin_ici(g, c, u0, u1, z, tohum, n=5):
    """Vitrindeki ürün dizisi: birkaç renkli iz (kontursuz)."""
    rnd = random.Random(tohum)
    renk = ("#d94f3d", "#e8a23a", "#f2d04a", "#5a9a4a", "#2f7d8c", "#8a4a6b", "#f4f0e6", "#7ab8d6")
    for i in range(n):
        a = u0 + (u1 - u0) * (i + 0.15) / n
        b = u0 + (u1 - u0) * (i + 0.8) / n
        iz(g, c, a, b, z, z + rnd.uniform(0.16, 0.36), PM("Iz", rnd.choice(renk)), 0.02)


@parca("zemin", "Dükkân vitrini (ahşap çerçeve, bölmeli cam, kaide panel)")
def vitrin(g):
    c = on()
    panel(g, c)
    _dukkan_pilastr(g, c)
    _kaide_panel(g, c, 0.12, HUCRE - 0.12, 0.55)
    ci = _acik_kaydir(g, c, 0.12, HUCRE - 0.12, 0.6, 2.2, 0.14)                   # u341: cam ve kayıtlar 14 cm geride
    cokgen(g, ci, [(0.12, 0.6), (HUCRE - 0.12, 0.6), (HUCRE - 0.12, 2.2), (0.12, 2.2)], VIT, 0.02)
    c.kutu(g, 0.12, HUCRE - 0.12, 0, 0.1, 2.2, 2.3, VR)
    ci.kutu(g, 0.12, HUCRE - 0.12, 0.02, 0.07, 1.76, 1.81, VR)                    # üst ışıklık kaydı (transom)
    for uu in (0.97, 1.83):
        ci.kutu(g, uu - 0.025, uu + 0.025, 0.02, 0.07, 0.6, 2.2, VR)
    for uu in (0.4, 0.69, 1.26, 1.54, 2.11, 2.4):                                  # üst ışıklıkların küçük camları
        iz(g, ci, uu - 0.012, uu + 0.012, 1.81, 2.2, IZ_BEYAZ, 0.03)
    _vitrin_ici(g, ci, 0.2, HUCRE - 0.2, 0.62, 21, 6)


@parca("zemin", "Geniş vitrin (tek cam, alçak kaide)")
def vitrin_genis(g):
    c = on()
    panel(g, c)
    _dukkan_pilastr(g, c)
    _kaide_panel(g, c, 0.12, HUCRE - 0.12, 0.38, 3)
    ci = _acik_kaydir(g, c, 0.12, HUCRE - 0.12, 0.43, 2.2, 0.14)                  # u341: cam ve kayıtlar 14 cm geride
    cokgen(g, ci, [(0.12, 0.43), (HUCRE - 0.12, 0.43), (HUCRE - 0.12, 2.2), (0.12, 2.2)], VIT, 0.02)
    c.kutu(g, 0.12, HUCRE - 0.12, 0, 0.1, 2.2, 2.3, VR)
    ci.kutu(g, 0.12, HUCRE - 0.12, 0.02, 0.07, 1.86, 1.91, VR)
    ci.kutu(g, 1.375, 1.425, 0.02, 0.07, 0.43, 2.2, VR)
    iz(g, ci, 0.45, 1.05, 1.1, 1.62, PM("Iz", "#f5c84a"), 0.024)                   # kampanya kâğıdı
    _vitrin_ici(g, ci, 0.2, HUCRE - 0.2, 0.45, 22, 6)


@parca("zemin", "Dükkân kapısı (girintili, camlı, üst ışıklıklı, karo eşikli)")
def kapi_vitrin(g):
    c = on()
    panel(g, c)
    _dukkan_pilastr(g, c)
    _kaide_panel(g, c, 0.12, 0.88, 0.55, 1)
    _kaide_panel(g, c, 1.92, HUCRE - 0.12, 0.55, 1)
    cokgen(g, c, [(0.12, 0.6), (0.88, 0.6), (0.88, 2.2), (0.12, 2.2)], VIT, 0.02)
    cokgen(g, c, [(1.92, 0.6), (HUCRE - 0.12, 0.6), (HUCRE - 0.12, 2.2), (1.92, 2.2)], VIT, 0.02)
    c.kutu(g, 0.12, HUCRE - 0.12, 0, 0.1, 2.2, 2.3, VR)
    for uu in (0.88, 1.86):
        c.kutu(g, uu, uu + 0.06, 0, 0.1, 0.0, 2.2, VR)
    # kapı kanadı: alt panel + büyük cam + üst ışıklık (u101: menteşeli, içeri açılır)
    acilir = kapi_boslugu(g, c, 0.94, 1.86, 0.08, 2.2)
    with kapi_mentese(g, c, 0.94, 1.86) if acilir else kanat(g, 0):
        cokgen(g, c, [(0.94, 0.08), (1.86, 0.08), (1.86, 2.2), (0.94, 2.2)], VIT, 0.014)
        c.kutu(g, 0.94, 1.86, 0.014, 0.05, 0.08, 0.62, VR)
        c.kutu(g, 0.94, 1.86, 0.014, 0.05, 1.84, 1.9, VR)
        for uu in (0.94, 1.78):
            c.kutu(g, uu, uu + 0.08, 0.014, 0.05, 0.62, 1.84, VR)
        cokgen(g, c, [(1.04, 0.16), (1.76, 0.16), (1.76, 0.54), (1.04, 0.54)], VR, 0.062)
        c.kutu(g, 1.68, 1.74, 0.05, 0.11, 1.05, 1.3, PIRINC)
        iz(g, c, 1.2, 1.6, 1.36, 1.52, PM("Iz", "#f4f0e6"), 0.03)                      # "OPEN" kartı
        if acilir:
            kanat_arkasi(g, c, 0.94, 1.86, 0.08, 2.2, VIT, 0.012)
    c.kutu(g, 0.9, 1.9, 0, 0.3, 0.0, 0.08, PORTLAND)                               # eşik
    for i in range(4):                                                             # karo eşik (dama)
        for j in range(2):
            a, b = 0.94 + i * 0.23, 0.94 + (i + 1) * 0.23
            yer_levha(g, c, a, b, 0.3 + j * 0.22, 0.52 + j * 0.22, 0.02, IZ_KARO[(i + j) % 2])
    _vitrin_ici(g, c, 0.18, 0.84, 0.62, 23, 2)
    _vitrin_ici(g, c, 1.96, HUCRE - 0.18, 0.62, 24, 2)


def _tabela_bant(g, sol=True, sag=True):
    c = on()
    c.kutu(g, 0.0, HUCRE, 0, 0.13, 2.3, 2.78, VR)
    c.kutu(g, 0.0, HUCRE, 0, 0.2, 2.78, 2.86, SILME)                              # korniş
    c.kutu(g, 0.0, HUCRE, 0, 0.16, 2.26, 2.3, SILME2)
    uclar = ([(0.0, 0.11)] if sol else []) + ([(HUCRE - 0.11, HUCRE)] if sag else [])
    for a, b in uclar:                                                             # konsollar: yalnız vitrin cephesinin iki ucunda
        c.kutu(g, a, b, 0, 0.19, 2.3, 2.9, VR)
        c.kutu(g, a, b, 0, 0.24, 2.62, 2.92, SILME)


@parca("zemin", "Tabela panosu (fascia: korniş, iki uçta konsol), tek hücrelik vitrin")
def tabela_bant(g):
    _tabela_bant(g)


# u344: çok hücreli vitrinde her hücrede konsol vardı, aradaki konsollar harfleri örtüyordu (DEP_RTMENT S_ORE). Artık konsol yalnız
# bandın iki ucunda: sol ucu, sağ ucu ve ara hücre ayrı parça. Birleştirici: tabela_bant_parca (Python) / TabelaBantParca (C#).
ekle("tabela_bant_sol", "zemin", "Tabela panosu: çok hücreli bandın sol ucu (yalnız solda konsol)", lambda g: _tabela_bant(g, sag=False))
ekle("tabela_bant_sag", "zemin", "Tabela panosu: çok hücreli bandın sağ ucu (yalnız sağda konsol)", lambda g: _tabela_bant(g, sol=False))
ekle("tabela_bant_orta", "zemin", "Tabela panosu: çok hücreli bandın ara hücresi (konsolsuz)", lambda g: _tabela_bant(g, False, False))


YUKSEK_KAPI = {"gt_kapi", "s_kapi", "rp_giris"}     # u345: tabela bandının yüksekliğine çıkan portallar (AtolyeKurucu.cs: YuksekKapi); u358: perakende cam girişi
# u358 (E2): saçak harfi. Kapı parçası → (harflerin saçak ön kenarından içeri uzaklığı (m), saçak üstü kotu (kat ölçeğinden önce), en geniş
# satır (m)). Bu kapılarda bant yok; tabela adı düz harflerle saçağın üstünde. AtolyeKurucu.cs: SacakYazi.
SACAK_YAZI = {"ck_giris": (1.3, 2.48, 2.3)}
# u358 (E2): camda yaldız yazı. Vitrin parçası → (camın dış yüzünün cepheye göre yeri: kay y = −A + bu, yazı ortası z (kat ölçeğinden
# önce), orta camın u ortası, en geniş sözcük (m)). AtolyeKurucu.cs: CamYaziYuz.
CAM_YAZI_YUZ = {"vitrin": (0.115, 1.2, 1.4, 0.74), "pub_cephe": (-0.022, 1.3, 1.4, 0.74)}
# u361: asılı tabela. Kapı parçası → (bant yerine konan pano parçası, yazının düşey kaydırması, dışa kaydırması (m)): yazı panonun
# ortasında (2,66; bantta 2,54) ve ön yüzünde (o 0,30; bantta 0,13). AtolyeKurucu.cs: AsiliTabela.
ASILI_TABELA = {"kiosk_kapak": ("kiosk_tabela", 0.12, 0.17)}


def tabela_bant_parca(j, n):
    if n == 1:
        return "tabela_bant"
    return "tabela_bant_sol" if j == 0 else ("tabela_bant_sag" if j == n - 1 else "tabela_bant_orta")


def _tabela_bant_hafif(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, 0, 0.14, 2.28, 2.86, VR)


for _ad in ("tabela_bant", "tabela_bant_sol", "tabela_bant_sag", "tabela_bant_orta"):
    PARCA_HAFIF[_ad] = _tabela_bant_hafif


@parca("zemin", "Tente (düz renk, katlanır kollu)")
def tente(g):
    c = on()
    pts = [c.p(0.06, 0.12, 2.26), c.p(HUCRE - 0.06, 0.12, 2.26), c.p(HUCRE - 0.06, 1.05, 1.92), c.p(0.06, 1.05, 1.92)]
    q = [(p[0], p[1], p[2] - 0.035) for p in pts]
    kati(g, pts + q, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], TN)
    c.kutu(g, 0.06, HUCRE - 0.06, 1.03, 1.05, 1.74, 1.92, TN)                      # düz etek
    for uu in (0.1, HUCRE - 0.1):                                                  # katlanır kollar
        cubuk(g, c.p(uu, 0.1, 1.62), c.p(uu, 1.0, 1.9), 0.028, DEMIR_S)
    c.kutu(g, 0.04, HUCRE - 0.04, 0.02, 0.13, 2.17, 2.27, AHSAP2)                  # tente kutusu (tabelanın altında)


@parca("zemin", "Ahşap kapı (panelli, dikdörtgen üst ışıklık, basamak)")
def kapi_ahsap(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.78, 0.9, 0, 0.09, 0.0, 2.62, SILME)
    c.kutu(g, 1.9, 2.02, 0, 0.09, 0.0, 2.62, SILME)
    c.kutu(g, 0.72, 2.08, 0, 0.14, 2.62, 2.74, SILME)
    panelli_kapi(g, c, 0.9, 1.9, 0.12, 2.12)
    cokgen(g, c, [(0.9, 2.18), (1.9, 2.18), (1.9, 2.62), (0.9, 2.62)], CAM, 0.012)
    c.kutu(g, 0.9, 1.9, 0, 0.06, 2.12, 2.18, SILME)
    for uu in (1.23, 1.57):
        iz(g, c, uu - 0.013, uu + 0.013, 2.18, 2.62, IZ_BEYAZ, 0.02)
    c.kutu(g, 0.6, 2.2, 0, 0.5, 0.0, 0.12, PORTLAND)
    p = c.p(2.36, 0.16, 1.9)                                                       # duvar feneri
    kutu(g, p[0] - 0.07, p[0] + 0.07, p[1] - 0.07, p[1] + 0.07, 1.9, 2.12, ISIK, atla=())
    kutu(g, p[0] - 0.1, p[0] + 0.1, p[1] - 0.1, p[1] + 0.1, 2.12, 2.16, DEMIR_S, atla=())
    c.kutu(g, 2.34, 2.38, 0, 0.16, 2.16, 2.2, DEMIR_S)


@parca("zemin", "Garaj / depo kapısı (çift kanat ahşap, demir menteşeli)")
def kapi_garaj(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.28, 0.4, 0, 0.08, 0.0, 2.5, PORTLAND)
    c.kutu(g, 2.4, 2.52, 0, 0.08, 0.0, 2.5, PORTLAND)
    c.kutu(g, 0.22, 2.58, 0, 0.1, 2.5, 2.66, PORTLAND)
    c.kutu(g, 0.4, 2.4, 0, 0.05, 0.03, 2.5, VR)
    iz(g, c, 1.388, 1.412, 0.03, 2.5, IZ_DEMIR, 0.056)
    for a, b in ((0.5, 1.3), (1.5, 2.3)):
        cokgen(g, c, [(a, 0.15), (b, 0.15), (b, 1.5), (a, 1.5)], VR, 0.066)
        cokgen(g, c, [(a, 1.65), (b, 1.65), (b, 2.35), (a, 2.35)], CAM2, 0.056)
        iz(g, c, (a + b) / 2 - 0.012, (a + b) / 2 + 0.012, 1.65, 2.35, IZ_BEYAZ, 0.06)
        iz(g, c, a, b, 1.99, 2.012, IZ_BEYAZ, 0.06)


@parca("konut", "Cumba (çokgen bay window, giyotin camlı)")
def bay_window(g):
    _cumba(g, on(), alt=True, ust_kapak=True)


@parca("konut", "Merdivenli kapı (yelpaze ışıklıklı, korkuluklu)")
def kapi_merdivenli(g):
    PARCA["g_kapi"](g)


# ---------------------------------------------------------------- pub

@parca("zemin", "Pub cephesi (cilalı koyu ahşap, buzlu cam, asılı çiçek sepeti)")
def pub_cephe(g):
    c = on()
    panel(g, c)
    _dukkan_pilastr(g, c)
    for a, b in ((0.0, 0.12), (HUCRE - 0.12, HUCRE)):                              # altın başlıklar
        c.kutu(g, a, b, 0, 0.17, 2.12, 2.24, PIRINC)
    c.kutu(g, 0.12, HUCRE - 0.12, 0, 0.1, 0.0, 1.0, VR)                            # yüksek ahşap kaide
    for i in range(3):
        a, b = 0.22 + i * 0.82, 0.22 + i * 0.82 + 0.7
        cokgen(g, c, [(a, 0.14), (b, 0.14), (b, 0.86), (a, 0.86)], VR, 0.115)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.15, 1.0, 1.05, VR)
    cokgen(g, c, [(0.12, 1.05), (HUCRE - 0.12, 1.05), (HUCRE - 0.12, 2.2), (0.12, 2.2)], CAM_BUZLU, 0.02)
    iz(g, c, 0.3, HUCRE - 0.3, 1.2, 1.7, PM("Iz", "#c5d6d4"), 0.024)               # buzlu camın oymalı bandı
    c.kutu(g, 0.12, HUCRE - 0.12, 0, 0.1, 2.2, 2.3, VR)
    c.kutu(g, 0.12, HUCRE - 0.12, 0.02, 0.07, 1.82, 1.87, VR)
    for uu in (0.97, 1.83):
        c.kutu(g, uu - 0.03, uu + 0.03, 0.02, 0.08, 1.05, 2.2, VR)
    p = c.p(1.4, 0.55, 0)
    cubuk(g, c.p(1.4, 0.13, 2.25), c.p(1.4, 0.55, 2.25), 0.03, DEMIR_S)
    asili_sepet(g, p[0], p[1], 1.85, 0)


@parca("zemin", "Pub kapısı (çift kanat, pirinç, fener, asılı resimli tabela)")
def pub_kapi(g):
    c = on()
    panel(g, c)
    _dukkan_pilastr(g, c)
    for a, b in ((0.0, 0.12), (HUCRE - 0.12, HUCRE)):
        c.kutu(g, a, b, 0, 0.17, 2.12, 2.24, PIRINC)
    c.kutu(g, 0.12, 0.8, 0, 0.1, 0.0, 2.3, VR)
    c.kutu(g, 2.0, HUCRE - 0.12, 0, 0.1, 0.0, 2.3, VR)
    cokgen(g, c, [(0.22, 0.14), (0.7, 0.14), (0.7, 0.86), (0.22, 0.86)], VR, 0.115)
    cokgen(g, c, [(2.1, 0.14), (2.58, 0.14), (2.58, 0.86), (2.1, 0.86)], VR, 0.115)
    cokgen(g, c, [(0.24, 1.1), (0.68, 1.1), (0.68, 2.1), (0.24, 2.1)], CAM_BUZLU, 0.105)
    cokgen(g, c, [(2.12, 1.1), (2.56, 1.1), (2.56, 2.1), (2.12, 2.1)], CAM_BUZLU, 0.105)
    c.kutu(g, 0.8, 2.0, 0, 0.1, 2.08, 2.3, VR)
    panelli_kapi(g, c, 0.86, 1.94, 0.1, 2.08, cift=True, cam_ust=True)
    c.kutu(g, 0.7, 2.1, 0, 0.42, 0.0, 0.1, PORTLAND)
    # asılı resimli tabela: hücrenin sol ucunda, cepheye dik
    cubuk(g, c.p(0.14, 0.14, 2.74), c.p(0.14, 1.12, 2.74), 0.045, DEMIR_S)
    cubuk(g, c.p(0.14, 0.14, 2.42), c.p(0.14, 0.62, 2.72), 0.03, DEMIR_S)
    c.kutu(g, 0.11, 0.17, 0.4, 1.06, 1.92, 2.66, VR, arka=True)
    for s, uu in ((-1, 0.105), (1, 0.175)):
        cy = C(c.p(uu, 0.4, 0)[:2], (0, -1), (s, 0), 0.66)
        pts = [(0.07, 1.99), (0.59, 1.99), (0.59, 2.59), (0.07, 2.59)]
        levha(g, [cy.p(u, 0, z) for u, z in (pts if s < 0 else pts[::-1])], PM("Iz", "#efe2c2"))
        daire = [(0.33 + 0.17 * math.cos(2 * math.pi * i / 8), 2.33 + 0.17 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
        levha(g, [cy.p(u, 0.004, z) for u, z in (daire if s < 0 else daire[::-1])], IZ_PIRINC)
    for zz in (2.66, 2.7):
        cubuk(g, c.p(0.14, 0.5, zz), c.p(0.14, 0.5, zz + 0.04), 0.02, DEMIR_S)
    p = c.p(HUCRE - 0.2, 0.3, 0)                                                    # fener
    cubuk(g, c.p(HUCRE - 0.2, 0.13, 2.2), c.p(HUCRE - 0.2, 0.3, 2.2), 0.03, DEMIR_S)
    kutu(g, p[0] - 0.08, p[0] + 0.08, p[1] - 0.08, p[1] + 0.08, 1.9, 2.14, ISIK, atla=())
    kutu(g, p[0] - 0.11, p[0] + 0.11, p[1] - 0.11, p[1] + 0.11, 2.14, 2.19, DEMIR_S, atla=())


# ---------------------------------------------------------------- Georgian / Regency sıra ev (g_)
# Zemin kat beyaz sıva + rustika; üst katlar tuğla (bloğun duvar rengi), üst katlara doğru küçülen 6/6 giyotin pencereler;
# önde bodrum aydınlığı ve mızrak başlı demir korkuluk; kapı parlak renkli, yelpaze ışıklıklı, basamaklı.

@parca("konut", "Georgian zemin (ön): sıva + rustika, 6/6 pencere, bodrum aydınlığı, demir korkuluk")
def g_zemin(g):
    c = on()
    panel(g, c, SIVA_L)
    rustika(g, c, yasak=(0.82, 1.98, 1.05, 2.7))
    sash(g, c, 0.88, 1.92, 1.15, 2.55, (3, 2), perde=1)
    cokgen(g, c, [(0.8, 2.61), (2.0, 2.61), (2.12, 2.84), (0.68, 2.84)], SIVA_L2, 0.02)      # sıva kemer taşları
    avlu(g, c, 0.0, HUCRE, (1.0, 1.8))


@parca("konut", "Georgian zemin (yan / arka): sıva + rustika, 6/6 pencere")
def g_zemin_yan(g):
    c = on()
    panel(g, c, SIVA_L)
    rustika(g, c, yasak=(0.82, 1.98, 0.9, 2.6))
    sash(g, c, 0.88, 1.92, 1.0, 2.45, (3, 2), perde=1)
    c.kutu(g, -0.04, HUCRE + 0.04, 0, 0.07, 0.0, 0.36, SIVA_L2)


@parca("konut", "Georgian kapı: parlak renkli panelli kapı, yelpaze ışıklık, pilastrlar, basamak, korkuluk, bodrum aydınlığı")
def g_kapi(g):
    c = on()
    panel(g, c, SIVA_L)
    rustika(g, c, yasak=(0.66, 2.14, 0.0, 3.0))
    zk = 0.45
    panelli_kapi(g, c, 0.9, 1.9, zk, 2.4)
    yelpaze(g, c, 1.4, 2.4, 0.5)
    for a, b in ((0.76, 0.9), (1.9, 2.04)):                                          # pilastrlar
        c.kutu(g, a, b, 0, 0.09, zk, 2.4, SILME)
        c.kutu(g, a - 0.03, b + 0.03, 0, 0.12, 2.32, 2.42, SILME2)
    basamaklar(g, c, 0.78, 2.02, AVLU, zk)
    for uu in (0.74, 2.06):
        parmaklik_yan(g, c, uu, 0.06, AVLU, zk, 0.0)
    avlu(g, c, 0.0, 0.7)
    avlu(g, c, 2.1, HUCRE)
    p = c.p(2.36, 0.12, 0)                                                            # fener
    kutu(g, p[0] - 0.06, p[0] + 0.06, p[1] - 0.06, p[1] + 0.06, 2.0, 2.2, ISIK, atla=())
    kutu(g, p[0] - 0.085, p[0] + 0.085, p[1] - 0.085, p[1] + 0.085, 2.2, 2.24, DEMIR_S, atla=())


def _g_ust(g, z0, z1, bolme, tohum, korkuluk=False):
    c = on()
    panel(g, c)
    sash(g, c, 0.88, 1.92, z0, z1, bolme, perde=1)
    duz_kemer(g, c, 0.88, 1.92, z1 + 0.06)
    tugla_izi(g, c, tohum, 4, yasak=(0.88, 1.92, z0, z1))
    if korkuluk:
        parmaklik(g, c, 0.8, 2.0, 0.17, z0 - 0.13, 0.62, 0.15, kaide=False)


ekle("g_kat1", "konut", "Georgian birinci kat: uzun 6/6 pencere, düz tuğla kemer", lambda g: _g_ust(g, 0.55, 2.5, (3, 2), 11))
ekle("g_kat1_korkuluk", "konut", "Georgian birinci kat: uzun pencere + dökme demir pencere korkuluğu", lambda g: _g_ust(g, 0.55, 2.5, (3, 2), 12, True))
ekle("g_ust", "konut", "Georgian üst kat: 6/6 pencere", lambda g: _g_ust(g, 0.8, 2.35, (3, 2), 13))
ekle("g_tavan", "konut", "Georgian en üst kat: küçük 3/3 pencere", lambda g: _g_ust(g, 1.0, 2.1, (3, 1), 14))


@parca("konut", "Georgian düz duvar: tuğla, kör pencere")
def g_duz(g):
    c = on()
    panel(g, c)
    cokgen(g, c, [(0.88, 0.8), (1.92, 0.8), (1.92, 2.35), (0.88, 2.35)], D2, 0.012)
    duz_kemer(g, c, 0.88, 1.92, 2.35)
    c.kutu(g, 0.8, 2.0, 0, 0.1, 0.72, 0.79, PORTLAND)
    tugla_izi(g, c, 15, 4, yasak=(0.88, 1.92, 0.8, 2.35))


@parca("bant", "Georgian zemin kat silmesi (sıva bant)")
def g_silme(g):
    c = on()
    c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.06, -0.14, -0.02, SIVA_L)
    c.kutu(g, -0.05, HUCRE + 0.05, 0, 0.11, -0.02, 0.06, SIVA_L2)


@parca("kose", "Georgian zemin köşesi (sıva köşe taşları)")
def g_kose(g):
    z, i = 0.02, 0
    while z < KAT - 0.3:
        w = 0.44 if i % 2 == 0 else 0.3
        kutu(g, -A - 0.03, -A + w, -A - 0.03, -A + (0.74 - w), z, z + 0.38, SIVA_L2, atla=())
        z += 0.44
        i += 1


# ---------------------------------------------------------------- beyaz sıva teras (Belgravia) (s_)
# Tamamı krem / beyaz sıva (bloğun duvar rengi), sütunlu portiko, birinci kat boyunca sürekli demir balkon.

def _s_zemin(g, on_yuz):
    c = on()
    panel(g, c)
    z0 = 1.1 if on_yuz else 0.95
    rustika(g, c, yasak=(0.8, 2.0, z0 - 0.1, z0 + 1.6), mat=IZ_D)
    sash(g, c, 0.9, 1.9, z0, z0 + 0.95, (3, 2), "yarim", perde=1)
    if on_yuz:
        avlu(g, c, 0.0, HUCRE, (1.0, 1.8))
    else:
        c.kutu(g, -0.04, HUCRE + 0.04, 0, 0.07, 0.0, 0.36, D2)


ekle("s_zemin", "konut", "Sıva teras zemin (ön): rustika, kemerli pencere, bodrum aydınlığı, korkuluk", lambda g: _s_zemin(g, True))
ekle("s_zemin_yan", "konut", "Sıva teras zemin (yan / arka)", lambda g: _s_zemin(g, False))


@parca("konut", "Sıva teras kapısı: sütunlu portiko, basamak, siyah kapı, korkuluk")
def s_kapi(g):
    c = on()
    panel(g, c)
    zk = 0.45
    panelli_kapi(g, c, 0.92, 1.88, zk, 2.2, mat=VR)
    cokgen(g, c, [(0.92, 2.26), (1.88, 2.26), (1.88, 2.5), (0.92, 2.5)], CAM, 0.012)
    c.kutu(g, 0.8, 0.92, 0, 0.08, zk, 2.56, SILME)
    c.kutu(g, 1.88, 2.0, 0, 0.08, zk, 2.56, SILME)
    c.kutu(g, 0.92, 1.88, 0, 0.06, 2.2, 2.26, SILME)
    basamaklar(g, c, 0.62, 2.18, AVLU + 0.25, zk)
    for uu in (0.5, 2.3):                                                             # Dor sütunlar
        p = c.p(uu, 1.02, 0)
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 0.0, zk + 0.12, D)
        dsil(g, p[0], p[1], zk + 0.12, 2.42, 0.15, 8, D, r1=0.13, kapak=(False, False))
        kutu(g, p[0] - 0.19, p[0] + 0.19, p[1] - 0.19, p[1] + 0.19, 2.42, 2.52, D, atla=())
    c.kutu(g, 0.26, 2.54, 0, 1.24, 2.52, 2.8, D)                                      # saçaklık
    c.kutu(g, 0.2, 2.6, 0, 1.3, 2.8, 2.9, SILME2)
    avlu(g, c, 0.0, 0.28)
    avlu(g, c, 2.52, HUCRE)


def _s_ust(g, z0, z1, bolme, alinlik, balkon=False, tohum=0):
    c = on()
    panel(g, c)
    sash(g, c, 0.88, 1.92, z0, z1, bolme, perde=2 if z1 - z0 > 1.6 else 1, denizlik=not balkon)
    for a, b in ((0.74, 0.82), (1.98, 2.06)):                                         # sıva söve
        c.kutu(g, a, b, 0, 0.06, z0 - 0.06, z1 + 0.06, SILME)
    sacak_lento(g, c, 0.88, 1.92, z1 + 0.06, alinlik, SILME)
    if balkon:
        c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.62, 0.02, 0.14, SILME2)                  # sürekli balkon tablası
        parmaklik(g, c, 0.0, HUCRE, 0.57, 0.14, 1.0, 0.18, kaide=False)
        for uu in (0.5, 2.3):                                                         # konsollar
            prizma(g, [c.p(uu, 0, 0.02), c.p(uu, 0.5, 0.02), c.p(uu, 0, -0.3)], (c.u[0] * 0.12, c.u[1] * 0.12, 0), SILME2)


ekle("s_kat1", "konut", "Sıva teras birinci kat (ön): uzun pencere, alınlıklı başlık, sürekli demir balkon", lambda g: _s_ust(g, 0.2, 2.2, (2, 2), True, True))
ekle("s_kat1_yan", "konut", "Sıva teras birinci kat (yan / arka): alınlıklı pencere", lambda g: _s_ust(g, 0.7, 2.2, (3, 2), True))
ekle("s_ust", "konut", "Sıva teras üst kat: kornişli pencere", lambda g: _s_ust(g, 0.8, 2.3, (3, 2), False))
ekle("s_tavan", "konut", "Sıva teras en üst kat: küçük pencere", lambda g: _s_ust(g, 1.0, 2.05, (3, 1), False))


@parca("konut", "Sıva düz duvar (kör niş)")
def s_duz(g):
    c = on()
    panel(g, c)
    cokgen(g, c, [(0.88, 0.8), (1.92, 0.8), (1.92, 2.3), (0.88, 2.3)], D2, 0.012)
    sacak_lento(g, c, 0.88, 1.92, 2.36, False, SILME)


# ---------------------------------------------------------------- Victorian / Edwardian tuğla ev (v_)
# Kırmızı tuğla (bloğun duvar rengi) + beyaz taş söveler; zemin ve birinci katta çokgen cumba; kemerli giriş, karo yol,
# alçak bahçe duvarı + korkuluk.

BAHCE = 1.75         # ön bahçe duvarının cepheden uzaklığı


def bahce_duvari(g, c, u0, u1):
    """Alçak tuğla bahçe duvarı + taş harpuşta + kısa demir korkuluk (u361: duvarıyla birlikte eş parçada, ölçeksiz)."""
    g = _korkuluk_g(g)
    c.kutu(g, u0, u1, BAHCE - 0.09, BAHCE + 0.09, 0.0, 0.48, D, arka=True)
    c.kutu(g, u0, u1, BAHCE - 0.12, BAHCE + 0.12, 0.48, 0.56, PORTLAND, arka=True)
    parmaklik(g, c, u0, u1, BAHCE, 0.56, 0.5, 0.2, kaide=False)


def _cumba(g, c, alt=True, ust_kapak=True, bahce=False, tohum=5):
    """Çokgen cumba (canted bay): tuğla etek, taş denizlik ve lento, üç yüzde giyotin cam. ust_kapak: üstü arduvaz / kurşun
    kırma çatıcıkla biter; değilse düz taş kornişle (üst kattaki cumba üstüne oturur)."""
    panel(g, c)
    dis = [(0.34, 0.0), (0.86, 0.66), (1.94, 0.66), (2.46, 0.0)]
    ic = [(0.4, 0.0), (0.9, 0.6), (1.9, 0.6), (2.4, 0.0)]
    zb = 0.82 if alt else 0.7

    def kat(nokta, z0, z1, mat):
        prizma(g, [c.p(u, o, z0) for u, o in nokta], (0, 0, z1 - z0), mat)
    kat(ic, 0.0, zb, D)
    kat(dis, zb, zb + 0.09, PORTLAND)
    kat(ic, zb + 0.09, 2.4, CAM)
    kat(dis, 2.4, 2.64, PORTLAND)
    for u, o in ic:                                                                   # taş dikmeler
        p = c.p(u, o, 0)
        kutu(g, p[0] - 0.07, p[0] + 0.07, p[1] - 0.07, p[1] + 0.07, zb + 0.09, 2.4, PORTLAND, atla=("zn", "zp"))
    zm = zb + 0.09 + (2.31 - zb) * 0.55
    for (ua, oa), (ub, ob) in zip(ic, ic[1:]):                                        # buluşma kayıtları
        cubuk(g, c.p(ua, oa + 0.012, zm), c.p(ub, ob + 0.012, zm), 0.05, SILME)
    iz(g, c, 1.386, 1.414, zb + 0.09, zm, IZ_BEYAZ, 0.61)
    iz(g, c, 1.386, 1.414, zm, 2.4, IZ_BEYAZ, 0.61)
    if ust_kapak:
        taban = [c.p(u, o, 2.64) for u, o in dis]
        tepe = [c.p(0.7, 0.0, 2.98), c.p(2.1, 0.0, 2.98)]
        kati(g, taban + tepe, [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5]], KURSUN, ic=c.p(1.4, 0.2, 2.6))
    else:
        kat(ic, 2.64, KAT, D)
    tugla_izi(g, c, tohum, 2, u0=0.1, u1=HUCRE - 0.1, z0=2.5, z1=2.9)
    if bahce and not YALNIZ_BINA:                       # u357: ön bahçe duvarı yalnız-bina kuralında yok (Sahne Atölyesi'nde)
        bahce_duvari(g, c, 0.0, HUCRE)


ekle("v_cumba", "konut", "Victorian zemin: çokgen cumba, önde alçak bahçe duvarı + korkuluk", lambda g: _cumba(g, on(), True, False, True, 5))
ekle("v_cumba_ust", "konut", "Victorian birinci kat: cumbanın devamı, üstü kurşun çatıcık", lambda g: _cumba(g, on(), False, True, False, 6))
ekle("v_cumba_tek", "konut", "Victorian zemin: tek katlı cumba (üstü kurşun çatıcık), bahçe duvarı", lambda g: _cumba(g, on(), True, True, True, 7))
# u361: kaldırım korkuluğu olan zemin kat parçaları (bahçe duvarı YALNIZ_BINA kuralında çizilmiyor: eşi boş kalırdı)
for _ad in ("g_zemin", "g_kapi", "s_zemin", "s_kapi") + (() if YALNIZ_BINA else ("v_cumba", "v_cumba_tek")):
    korkuluk_ayir(_ad)


@parca("konut", "Victorian kapı: taş kemerli giriş, vitray camlı kapı, karo yol, bahçe kapısı babaları")
def v_kapi(g):
    c = on()
    panel(g, c)
    zk = 0.24
    for a, b in ((0.72, 0.9), (1.9, 2.08)):                                           # taş söveler
        c.kutu(g, a, b, 0, 0.1, 0.0, 2.1, PORTLAND)
        c.kutu(g, a - 0.03, b + 0.03, 0, 0.13, 2.0, 2.12, PORTLAND2)
    kemer_halka(g, c, 1.4, 2.1, 0.5, 0.2, PORTLAND, "yarim", 6, 0.1)
    c.kutu(g, 1.31, 1.49, 0, 0.14, 2.56, 2.86, PORTLAND2)                            # kilit taşı
    panelli_kapi(g, c, 0.9, 1.9, zk, 2.1, cam_ust=True)
    cokgen(g, c, _yay(1.4, 2.1, 0.5, "yarim", 6), CAM2, 0.012)
    iz(g, c, 1.386, 1.414, 2.1, 2.6, IZ_BEYAZ, 0.02)
    c.kutu(g, 0.7, 2.1, 0, 0.5, 0.0, zk, PORTLAND)
    c.kutu(g, 0.76, 2.04, 0.5, 0.78, 0.0, zk / 2, PORTLAND2)
    if not YALNIZ_BINA:          # u357 (Erman: binaların etrafında dekor yok): karo yol, bahçe kapısı babaları ve duvarı Sahne Atölyesi'nde
        for i in range(4):                                                            # karo yol (dama)
            for j in range(3):
                yer_levha(g, c, 0.95 + j * 0.3, 1.25 + j * 0.3, 0.8 + i * 0.22, 1.02 + i * 0.22, 0.02, IZ_KARO[0 if (i + j) % 2 == 0 else 2])
        for a, b in ((0.66, 0.9), (1.9, 2.14)):                                       # bahçe kapısı babaları
            c.kutu(g, a, b, BAHCE - 0.12, BAHCE + 0.12, 0.0, 0.95, D, arka=True)
            c.kutu(g, a - 0.03, b + 0.03, BAHCE - 0.15, BAHCE + 0.15, 0.95, 1.04, PORTLAND, arka=True)
        bahce_duvari(g, c, 0.0, 0.66)
        bahce_duvari(g, c, 2.14, HUCRE)
    tugla_izi(g, c, 8, 2, z0=2.6, z1=2.9)


def _v_ust(g, cift, tohum, z0=0.8, z1=2.4):
    c = on()
    panel(g, c)
    if cift:
        sash(g, c, 0.5, 1.22, z0, z1, (1, 1), perde=1)
        sash(g, c, 1.58, 2.3, z0, z1, (1, 1), perde=1)
        c.kutu(g, 1.28, 1.52, 0, 0.07, z0 - 0.06, z1 + 0.06, PORTLAND)             # taş orta dikme
        tas_lento(g, c, 0.5, 2.3, z1 + 0.06)
        yasak = (0.5, 2.3, z0, z1)
    else:
        sash(g, c, 0.9, 1.9, z0, z1, (2, 1), perde=1)
        tas_lento(g, c, 0.9, 1.9, z1 + 0.06)
        c.kutu(g, 1.32, 1.48, 0, 0.1, z1 + 0.04, z1 + 0.32, PORTLAND2)             # kilit taşı
        yasak = (0.9, 1.9, z0, z1)
    tugla_izi(g, c, tohum, 4, yasak=yasak)


ekle("v_ust", "konut", "Victorian pencere: 2/2 giyotin, taş lento ve kilit taşı", lambda g: _v_ust(g, False, 21))
ekle("v_ust_cift", "konut", "Victorian çift pencere: taş orta dikmeli", lambda g: _v_ust(g, True, 22))
ekle("v_zemin", "konut", "Victorian zemin (yan / arka): 2/2 giyotin", lambda g: _v_ust(g, False, 23, 0.95, 2.4))


@parca("konut", "Victorian düz duvar: tuğla, taş bant")
def v_duz(g):
    c = on()
    panel(g, c)
    iz(g, c, 0.0, HUCRE, 1.5, 1.58, IZ_TAS, 0.012)
    tugla_izi(g, c, 24, 5)


@parca("bant", "Victorian kat silmesi (ince taş bant)")
def v_silme(g):
    c = on()
    c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.07, -0.1, 0.0, PORTLAND)


# ---------------------------------------------------------------- mews evi (m_)
# Arnavut kaldırımlı dar sokakta iki katlı: altta garaj kapısı, pastel boyalı tuğla, saksılar.

@parca("konut", "Mews zemin: çift kanatlı garaj kapısı (camlı üst), basık tuğla kemer, saksı")
def m_garaj(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.3, 2.5, 0, 0.05, 0.03, 2.3, VR)
    iz(g, c, 1.388, 1.412, 0.03, 2.3, IZ_DEMIR, 0.056)
    for a, b in ((0.4, 1.3), (1.5, 2.4)):
        cokgen(g, c, [(a, 0.15), (b, 0.15), (b, 1.45), (a, 1.45)], VR, 0.066)
        cokgen(g, c, [(a, 1.6), (b, 1.6), (b, 2.2), (a, 2.2)], CAM2, 0.056)
        for k in (1, 2):
            uu = a + (b - a) * k / 3
            iz(g, c, uu - 0.012, uu + 0.012, 1.6, 2.2, IZ_BEYAZ, 0.06)
    c.kutu(g, 0.2, 0.3, 0, 0.07, 0.0, 2.3, SILME)
    c.kutu(g, 2.5, 2.6, 0, 0.07, 0.0, 2.3, SILME)
    cokgen(g, c, [(0.2, 2.3), (2.6, 2.3), (2.68, 2.56), (0.12, 2.56)], D2, 0.03)         # düz tuğla kemer
    p = c.p(0.12, 0.28, 0)
    saksi_k(g, p[0], p[1], 0.0, 0.17, 1)


@parca("konut", "Mews kapısı: boyalı kapı, küçük pencere, saksılar, fener")
def m_kapi(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.42, 0.52, 0, 0.07, 0.0, 2.3, SILME)
    c.kutu(g, 1.42, 1.52, 0, 0.07, 0.0, 2.3, SILME)
    c.kutu(g, 0.42, 1.52, 0, 0.09, 2.3, 2.4, SILME)
    panelli_kapi(g, c, 0.52, 1.42, 0.08, 2.3, cam_ust=True)
    c.kutu(g, 0.4, 1.54, 0, 0.4, 0.0, 0.08, PORTLAND)
    sash(g, c, 1.85, 2.45, 1.1, 2.1, (2, 1), perde=1)
    for uu, ci in ((0.24, 0), (1.72, 3)):
        p = c.p(uu, 0.3, 0)
        saksi_k(g, p[0], p[1], 0.0, 0.16, ci)
    p = c.p(1.66, 0.14, 0)
    kutu(g, p[0] - 0.06, p[0] + 0.06, p[1] - 0.06, p[1] + 0.06, 1.95, 2.15, ISIK, atla=())
    kutu(g, p[0] - 0.085, p[0] + 0.085, p[1] - 0.085, p[1] + 0.085, 2.15, 2.19, DEMIR_S, atla=())


@parca("konut", "Mews üst kat: giyotin pencere + çiçek kutusu")
def m_ust(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.9, 1.9, 0.9, 2.25, (2, 2), perde=2)
    cokgen(g, c, [(0.84, 2.31), (1.96, 2.31), (2.04, 2.52), (0.76, 2.52)], D2, 0.022)
    cicek_kutusu(g, c, 0.82, 1.98, 0.8)


@parca("konut", "Mews üst kat: samanlık kapısı (uzun pencere, demir korkuluk)")
def m_ust_kapi(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.85, 1.95, 0.25, 2.3, (2, 2), perde=2, denizlik=False)
    cokgen(g, c, [(0.79, 2.36), (2.01, 2.36), (2.09, 2.57), (0.71, 2.57)], D2, 0.022)
    parmaklik(g, c, 0.75, 2.05, 0.14, 0.2, 0.9, 0.16, kaide=False)


@parca("konut", "Mews düz duvar (boyalı tuğla)")
def m_duz(g):
    c = on()
    panel(g, c)
    tugla_izi(g, c, 41, 4)


@parca("bant", "Mews silmesi (dişli tuğla sırası)")
def m_silme(g):
    c = on()
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.05, -0.12, 0.0, D2)


# ---------------------------------------------------------------- Portland taşı neoklasik (p_)
# Açık gri taş (bloğun duvar rengi): rustika zemin, pilastrlı üst katlar, alınlıklı pencereler, üstte saçaklık ve tavan arası.

def _pilastr(g, c, z0=0.0, z1=KAT):
    for a, b in ((0.0, 0.17), (HUCRE - 0.17, HUCRE)):
        c.kutu(g, a, b, 0, 0.1, z0, z1, D)
        c.kutu(g, a, b, 0, 0.14, z0, z0 + 0.16, D2)


def _p_zemin(g, kapi=False):
    c = on()
    panel(g, c)
    rustika(g, c, yasak=(0.7, 2.1, 0.5, 2.7), mat=IZ_D, adim=0.4)
    sash(g, c, 0.88, 1.92, 0.85, 1.85, (3, 2), "yarim", perde=1)
    kemer_halka(g, c, 1.4, 1.85, 0.58, 0.2, D2, "yarim", 6, 0.03)
    c.kutu(g, 1.31, 1.49, 0, 0.1, 2.36, 2.7, D2)                                      # kilit taşı
    c.kutu(g, -0.05, HUCRE + 0.05, 0, 0.08, 0.0, 0.42, D2)


ekle("p_zemin", "kamu", "Portland zemin: rustika, kemerli pencere, kilit taşı", lambda g: _p_zemin(g))


def _p_ust(g, z0, z1, alinlik, pilastr=True, sacaklik=False):
    c = on()
    panel(g, c)
    if pilastr:
        _pilastr(g, c, 0.0, KAT)
    if sacaklik:                                                                      # tavan arası: altta saçaklık (korniş)
        c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.12, 0.0, 0.2, D2)
        c.kutu(g, -0.06, HUCRE + 0.06, 0, 0.3, 0.2, 0.32, D)
    sash(g, c, 0.9, 1.9, z0, z1, (3, 2) if z1 - z0 > 1.2 else (3, 1), perde=1)
    for a, b in ((0.76, 0.84), (1.96, 2.04)):
        c.kutu(g, a, b, 0, 0.06, z0 - 0.06, z1 + 0.06, D2)
    sacak_lento(g, c, 0.9, 1.9, z1 + 0.06, alinlik, D2)


ekle("p_kat1", "kamu", "Portland birinci kat: pilastrlar, alınlıklı uzun pencere", lambda g: _p_ust(g, 0.55, 2.25, True))
ekle("p_ust", "kamu", "Portland üst kat: pilastrlar, kornişli pencere", lambda g: _p_ust(g, 0.75, 2.25, False))
ekle("p_tavan", "kamu", "Portland tavan arası: saçaklık üstünde küçük pencere", lambda g: _p_ust(g, 1.05, 2.05, False, False, True))


@parca("kamu", "Portland düz duvar: pilastrlar, kör niş")
def p_duz(g):
    c = on()
    panel(g, c)
    _pilastr(g, c)
    cokgen(g, c, [(0.9, 0.75), (1.9, 0.75), (1.9, 2.25), (0.9, 2.25)], D2, 0.012)
    sacak_lento(g, c, 0.9, 1.9, 2.31, False, D2)


@parca("bant", "Portland zemin kat silmesi")
def p_silme(g):
    c = on()
    c.kutu(g, -0.03, HUCRE + 0.03, 0, 0.08, -0.16, -0.04, D2)
    c.kutu(g, -0.06, HUCRE + 0.06, 0, 0.16, -0.04, 0.05, D)


@parca("kose", "Portland köşe: rustika köşe taşları")
def p_kose(g):
    z, i = 0.02, 0
    while z < KAT - 0.2:
        w = 0.5 if i % 2 == 0 else 0.34
        kutu(g, -A - 0.04, -A + w, -A - 0.04, -A + (0.84 - w), z, z + 0.42, D2, atla=())
        z += 0.5
        i += 1


@parca("kamu", "Sütunlu cephe (Portland taşı sütun dizisi, arkada kemerli pencere)")
def sutunlu(g):
    c = on()
    panel(g, c, PORTLAND)
    sash(g, c, 0.95, 1.85, 0.7, 1.5, (3, 2), "yarim", perde=1)
    for uu in (0.0, HUCRE):                                                           # hücre sınırında sütun (komşununkiyle çakışır)
        p = c.p(uu, 0.62, 0)
        kutu(g, p[0] - 0.21, p[0] + 0.21, p[1] - 0.21, p[1] + 0.21, 0.0, 0.2, PORTLAND2)
        dsil(g, p[0], p[1], 0.2, 1.98, 0.16, 8, PORTLAND, r1=0.135, kapak=(False, False))
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 1.98, 2.1, PORTLAND, atla=())
    # saçaklık tabela panosunun (2,3 m) altında biter: yazı frizde görünür
    c.kutu(g, 0.0, HUCRE, 0, 0.84, 2.1, 2.26, PORTLAND)
    c.kutu(g, 0.0, HUCRE, 0, 0.84, 0.0, 0.08, PORTLAND2)


@parca("kamu", "Sütunlu giriş (portiko: sütunlar, alınlık, çift kanat kapı, basamaklar)")
def kapi_sutunlu(g):
    c = on()
    panel(g, c, PORTLAND)
    c.kutu(g, 0.8, 0.92, 0, 0.1, 0.24, 2.1, PORTLAND2)
    c.kutu(g, 1.88, 2.0, 0, 0.1, 0.24, 2.1, PORTLAND2)
    panelli_kapi(g, c, 0.92, 1.88, 0.24, 2.08, cift=True, cam_ust=True)
    for uu in (0.0, HUCRE):
        p = c.p(uu, 0.62, 0)
        kutu(g, p[0] - 0.21, p[0] + 0.21, p[1] - 0.21, p[1] + 0.21, 0.0, 0.42, PORTLAND2)
        dsil(g, p[0], p[1], 0.42, 1.98, 0.16, 8, PORTLAND, r1=0.135, kapak=(False, False))
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 1.98, 2.1, PORTLAND, atla=())
    c.kutu(g, 0.0, HUCRE, 0, 0.84, 2.1, 2.26, PORTLAND)
    for i in range(3):
        c.kutu(g, 0.22, HUCRE - 0.22, 0, 0.84 + 0.3 * (2 - i) - 0.3, 0.08 * i, 0.08 * (i + 1), PORTLAND if i % 2 else PORTLAND2)


@parca("kamu", "Alınlık (çatıda: taş kaide, üçgen alınlık, madalyon, bayrak direği)")
def alinlik_tas(g):
    # kök: kapı hücresinin ortasından 0,3 m içeride, çatı tabanı. Cephe hizasında, parapetin üstüne oturur.
    c = C((-A, -A - 0.3), (1, 0), (0, -1), HUCRE)
    c.kutu(g, -0.02, HUCRE + 0.02, -0.5, 0.08, -0.02, 0.95, PORTLAND, arka=True)
    c.kutu(g, -0.1, HUCRE + 0.1, -0.5, 0.2, 0.95, 1.07, PORTLAND2, arka=True)
    c.prizma_uc(g, -0.1, HUCRE + 0.1, -0.5, 0.14, 1.07, 0.9, PORTLAND)
    p = c.p(1.4, 0.14, 1.4)
    silindir(g, p, (p[0], p[1] - 0.04, p[2]), 0.24, 0.24, 10, VR)
    cubuk(g, (0, -A, 1.9), (0, -A, 4.3), 0.06, PM("Metal", "#c9ccd0"))
    meyve(g, 0, -A, 4.3, 0.08, PIRINC)
    kutu(g, 0.04, 1.2, -A - 0.02, -A + 0.02, 3.5, 4.2, VR, atla=())
    kutu(g, 0.04, 1.2, -A - 0.026, -A + 0.026, 3.76, 3.94, SILME, atla=())


@parca("kamu", "Cephe saati (taş çerçeveli, siyah akrepli)")
def saat_cephe(g):
    c = on()
    p = c.p(1.4, 0.0, 1.7)
    silindir(g, p, (p[0], p[1] - 0.1, p[2]), 0.82, 0.82, 12, PORTLAND2)
    silindir(g, (p[0], p[1] - 0.1, p[2]), (p[0], p[1] - 0.13, p[2]), 0.66, 0.66, 12, SILME)
    iz(g, c, 1.375, 1.425, 1.7, 2.2, IZ_DEMIR, 0.14)
    iz(g, c, 1.4, 1.75, 1.675, 1.725, IZ_DEMIR, 0.14)
    for i in range(12):
        a = i * math.pi / 6
        u, z = 1.4 + 0.56 * math.cos(a), 1.7 + 0.56 * math.sin(a)
        s = 0.045 if i % 3 == 0 else 0.022
        iz(g, c, u - s, u + s, z - s, z + s, IZ_DEMIR, 0.14)


# ---------------------------------------------------------------- Victorian gotik (gt_): gar, kütüphane, okul
# Kırmızı tuğla + taş süsler: sivri kemerli pencereler, taş bantlar, payandalı köşeler, dik arduvaz çatı.

def _gt_duvar(g, c, tohum):
    panel(g, c)
    iz(g, c, 0.0, HUCRE, 0.5, 0.58, IZ_TAS, 0.012)
    iz(g, c, 0.0, HUCRE, 2.72, 2.8, IZ_TAS, 0.012)
    tugla_izi(g, c, tohum, 2, z0=0.7, z1=2.6, u0=0.1, u1=0.9)


def _gt_pencere(g, c, u0, u1, z0, zs, cam=CAM):
    """Sivri kemerli pencere + taş söve."""
    r = (u1 - u0) / 2
    sash(g, c, u0, u1, z0, zs, (2, 2), "sivri", perde=0, cam=cam, cerceve=PORTLAND)
    kemer_halka(g, c, (u0 + u1) / 2, zs, r + 0.06, 0.1, PORTLAND2, "sivri", 6, 0.07)


@parca("kamu", "Gotik pencere: sivri kemerli, taş söveli")
def gt_ust(g):
    c = on()
    _gt_duvar(g, c, 51)
    _gt_pencere(g, c, 0.95, 1.85, 0.8, 1.75)


@parca("kamu", "Gotik çift pencere: iki sivri kemer + üstte gül pencere")
def gt_ust_cift(g):
    c = on()
    _gt_duvar(g, c, 52)
    _gt_pencere(g, c, 0.62, 1.22, 0.8, 1.6)
    _gt_pencere(g, c, 1.58, 2.18, 0.8, 1.6)
    pts = [(1.4 + 0.2 * math.cos(2 * math.pi * i / 8), 2.42 + 0.2 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    cokgen(g, c, pts, CAM2, 0.012)
    pts2 = [(1.4 + 0.29 * math.cos(2 * math.pi * i / 8), 2.42 + 0.29 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    for i in range(8):
        j = (i + 1) % 8
        cokgen(g, c, [pts[i], pts2[i], pts2[j], pts[j]], PORTLAND, 0.05)


@parca("kamu", "Gotik zemin: sivri kemerli pencere, taş kaide")
def gt_zemin(g):
    c = on()
    _gt_duvar(g, c, 53)
    _gt_pencere(g, c, 0.95, 1.85, 0.95, 1.8)
    c.kutu(g, -0.05, HUCRE + 0.05, 0, 0.08, 0.0, 0.44, PORTLAND2)


@parca("kamu", "Gotik kapı: sivri kemerli taş portal, demir menteşeli ahşap kapı, basamak")
def gt_kapi(g):
    c = on()
    _gt_duvar(g, c, 54)
    # u345: eski portal (r 0.62, üzengi 1.75) dış halkasıyla 3.33 m'ye çıkıyor, üst katın döşemesine (3.0) ve tabela bandına
    # giriyordu. Şimdi kapı tepesi 2.44 m, dış halka 2.82 m (kat silmesinin altında); tabelalı binada bant bu hücreyi atlar.
    um, zs, r = 1.4, 1.5, 0.55
    cokgen(g, c, [(um - r, 0.16), (um + r, 0.16)] + _yay(um, zs, r, "sivri", 6), AHSAP2, 0.03)
    iz(g, c, um - 0.013, um + 0.013, 0.16, zs + r * 1.7, IZ_DEMIR, 0.036)
    for zz in (0.6, 1.4):
        iz(g, c, um - r + 0.06, um + r - 0.06, zz, zz + 0.05, IZ_DEMIR, 0.036)
    for a, b in ((um - r - 0.16, um - r), (um + r, um + r + 0.16)):
        c.kutu(g, a, b, 0, 0.14, 0.0, zs, PORTLAND)
    kemer_halka(g, c, um, zs, r, 0.16, PORTLAND, "sivri", 6, 0.14)
    kemer_halka(g, c, um, zs, r + 0.16, 0.07, PORTLAND2, "sivri", 6, 0.08)
    c.kutu(g, 0.4, 2.4, 0, 0.6, 0.0, 0.16, PORTLAND)
    c.kutu(g, 0.3, 2.5, 0.6, 0.9, 0.0, 0.08, PORTLAND2)


@parca("kamu", "Gotik düz duvar: tuğla, taş bantlar, haç biçimli taş süs")
def gt_duz(g):
    c = on()
    _gt_duvar(g, c, 55)
    cokgen(g, c, [(1.3, 1.2), (1.5, 1.2), (1.5, 2.2), (1.3, 2.2)], PORTLAND, 0.02)
    cokgen(g, c, [(1.0, 1.65), (1.8, 1.65), (1.8, 1.85), (1.0, 1.85)], PORTLAND, 0.021)


@parca("kose", "Gotik köşe: kademeli taş payanda")
def gt_kose(g):
    kutu(g, -A - 0.16, -A + 0.3, -A - 0.16, -A + 0.3, 0.0, 1.9, D)
    kutu(g, -A - 0.2, -A + 0.34, -A - 0.2, -A + 0.34, 1.9, 2.04, PORTLAND, atla=())
    kutu(g, -A - 0.08, -A + 0.24, -A - 0.08, -A + 0.24, 2.04, KAT, D)
    kutu(g, -A - 0.2, -A + 0.34, -A - 0.2, -A + 0.34, 0.0, 0.44, PORTLAND2)


@parca("kose", "Gotik üst köşe: ince payanda + taş başlık")
def gt_kose_ust(g):
    kutu(g, -A - 0.08, -A + 0.24, -A - 0.08, -A + 0.24, 0.0, KAT, D)
    kutu(g, -A - 0.12, -A + 0.28, -A - 0.12, -A + 0.28, KAT - 0.3, KAT - 0.18, PORTLAND, atla=())


# ---------------------------------------------------------------- tuğla depo / atölye (d_)

def _d_pencere(g, z0, zs, tohum):
    c = on()
    panel(g, c)
    sash(g, c, 0.7, 2.1, z0, zs, (4, 2), "basik", perde=0, cerceve=SILME2)
    kemer_halka(g, c, 1.4, zs, 0.76, 0.18, D2, "basik", 6, 0.03)
    tugla_izi(g, c, tohum, 3, yasak=(0.7, 2.1, z0, zs + 0.3))


ekle("d_ust", "sanayi", "Depo penceresi: basık kemerli, küçük camlı", lambda g: _d_pencere(g, 0.9, 2.0, 61))
ekle("d_zemin", "sanayi", "Depo zemin penceresi: basık kemerli, yüksek", lambda g: _d_pencere(g, 1.2, 2.1, 62))


@parca("sanayi", "Depo düz duvar: tuğla, taş bant")
def d_duz(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.0, HUCRE, 0, 0.04, 2.0, 2.12, PORTLAND2)
    tugla_izi(g, c, 63, 5, z1=1.9)


@parca("kose", "Depo köşesi: tuğla pilastr")
def d_kose(g):
    kutu(g, -A - 0.06, -A + 0.3, -A - 0.06, -A + 0.3, 0.0, KAT, D2)


# ---------------------------------------------------------------- fabrika (f_), modern market / hastane (mo_)

DEMIR_KAYIT = PM("Metal", "#4f565e")


def _f_pencere(g, z0, zs, tohum):
    """Fabrika penceresi: tuğla duvarda geniş, çok bölmeli demir doğramalı pencere, basık kemer, taş denizlik."""
    c = on()
    panel(g, c)
    sash(g, c, 0.32, HUCRE - 0.32, z0, zs, (6, 4), "basik", perde=0, cerceve=DEMIR_KAYIT)
    kemer_halka(g, c, HUCRE / 2, zs, (HUCRE - 0.64) / 2 + 0.06, 0.2, D2, "basik", 6, 0.03)
    c.kutu(g, 0.24, HUCRE - 0.24, 0, 0.12, z0 - 0.12, z0, PORTLAND2)
    tugla_izi(g, c, tohum, 2, yasak=(0.32, HUCRE - 0.32, z0, zs + 0.3))


ekle("f_ust", "sanayi", "Fabrika penceresi: geniş, demir doğramalı", lambda g: _f_pencere(g, 0.75, 2.25, 71))
ekle("f_zemin", "sanayi", "Fabrika zemin penceresi: yüksek, demir doğramalı", lambda g: _f_pencere(g, 0.95, 2.35, 72))


@parca("sanayi", "Fabrika kepengi: geniş yükleme kapısı, üstünde vinç kirişi")
def f_kapi(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.02, 0.0, 2.5, PM("Sac", "#7d8a94"))
    for i in range(10):
        zz = 0.1 + i * 0.24
        c.kutu(g, 0.22, HUCRE - 0.22, 0.02, 0.05, zz, zz + 0.04, PM("Sac", "#6c7882"))
    c.kutu(g, 0.1, 0.22, 0, 0.12, 0.0, 2.62, PORTLAND2)
    c.kutu(g, HUCRE - 0.22, HUCRE - 0.1, 0, 0.12, 0.0, 2.62, PORTLAND2)
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.14, 2.5, 2.66, PORTLAND2)
    c.kutu(g, HUCRE / 2 - 0.06, HUCRE / 2 + 0.06, 0, 0.7, 2.72, 2.86, DEMIR_KAYIT)      # vinç kirişi
    c.kutu(g, HUCRE / 2 - 0.02, HUCRE / 2 + 0.02, 0.6, 0.64, 2.3, 2.72, DEMIR_KAYIT)
    c.kutu(g, 0.15, 0.95, 0, 0.35, 0.0, 0.14, PM("Beton", "#b8b4ac"))                  # yükleme rampası ağzı
    c.kutu(g, HUCRE - 0.95, HUCRE - 0.15, 0, 0.35, 0.0, 0.14, PM("Beton", "#b8b4ac"))


MO_PANEL = ROL("Duvar", "d", "#d9dde0")
MO_METAL = PM("Metal", "#8d969e")


def _mo_paneller(g, c, z0, z1):
    for uu in (HUCRE / 3, 2 * HUCRE / 3):
        iz(g, c, uu - 0.012, uu + 0.012, z0, z1, IZ_D, 0.015)


@parca("market", "Modern cephe: kaplama paneller, üstte metal bant")
def mo_duz(g):
    c = on()
    panel(g, c)
    _mo_paneller(g, c, 0.0, KAT - 0.3)
    iz(g, c, 0.0, HUCRE, 1.48, 1.51, IZ_D, 0.015)
    c.kutu(g, 0, HUCRE, 0, 0.06, KAT - 0.3, KAT, MO_METAL)


@parca("market", "Modern üst kat: yatay şerit pencere")
def mo_ust(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0, HUCRE, 0, 0.015, 0.85, 2.3, CAM2)
    for uu in (0.0, HUCRE / 3, 2 * HUCRE / 3, HUCRE - 0.05):
        c.kutu(g, uu, uu + 0.05, 0, 0.06, 0.85, 2.3, MO_METAL)
    c.kutu(g, 0, HUCRE, 0, 0.08, 0.78, 0.85, MO_METAL)
    c.kutu(g, 0, HUCRE, 0, 0.06, 2.3, 2.36, MO_METAL)
    _mo_paneller(g, c, 2.36, KAT)


@parca("market", "Modern zemin: boydan cam vitrin, üstte marka renginde bant")
def mo_vitrin(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.05, HUCRE - 0.05, 0, 0.015, 0.12, 2.2, VIT)
    for uu in (0.0, HUCRE / 2 - 0.03, HUCRE - 0.06):
        c.kutu(g, uu, uu + 0.06, 0, 0.07, 0.0, 2.2, MO_METAL)
    c.kutu(g, 0, HUCRE, 0, 0.07, 0.0, 0.12, MO_METAL)
    c.kutu(g, 0, HUCRE, 0, 0.08, 2.2, 2.26, MO_METAL)
    _mo_paneller(g, c, 2.26, KAT - 0.3)                                          # üstü kaplama: tabela bandı buraya oturur
    c.kutu(g, 0, HUCRE, 0, 0.06, KAT - 0.3, KAT, MO_METAL)
    c.kutu(g, 0.35, 1.0, 0.016, 0.02, 1.0, 1.7, PM("Afis", "#f5c84a"))


@parca("cati", "Düz çatıda klima / havalandırma ünitesi (modern binalar)")
def cati_klima(g):
    # kök çatıdan 0,9 m yukarıda (baca_ince ile aynı kural): gövde çatıya iner
    kutu(g, -0.55, 0.55, -0.35, 0.35, -0.85, -0.1, MO_METAL)
    kutu(g, -0.5, 0.5, -0.3, 0.3, -0.1, -0.06, PM("Metal", "#a7afb6"), atla=())
    for sx in (-0.26, 0.26):
        dsil(g, sx, 0.0, -0.06, -0.02, 0.2, 8, PM("Metal", "#5f666d"), kapak=(False, True))
    kutu(g, 0.55, 0.75, -0.08, 0.08, -0.85, -0.55, PM("Metal", "#7b838a"))


# u350 (T6 / D6, Erman: "zincirlerin kendine ait binaları ve otoparkları olabiliyor"): müstakil ticari yapıların yapıya ait parçaları.
# Arsa süsü olarak konur (serbest yerleşim) ama binanın parçasıdır: BINA_SUSLERI / GercekciMalzeme.BinaSusu. Otopark zemini değil
# (o Sahne Atölyesi zemin türü).
@parca("market", "Akaryakıt kanopisi: 4 çelik sütun, marka renginde alın bandı, altta aydınlatma panelleri (8,4 × 5 m, 4,6 m net)")
def akaryakit_kanopi(g):
    gri = PM("Metal", "#c9ced3")
    for x in (-2.9, 2.9):
        for y in (-1.5, 1.5):
            kutu(g, x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.0, 4.6, gri)
            kutu(g, x - 0.24, x + 0.24, y - 0.24, y + 0.24, 0.0, 0.5, PM("Beton", "#bdb8ae"))     # çarpma koruması
    kutu(g, -4.2, 4.2, -2.5, 2.5, 4.6, 5.25, PM("Metal", "#eef0f2"))                              # tavan kutusu
    for (x0, x1, y0, y1) in ((-4.22, 4.22, -2.52, -2.5), (-4.22, 4.22, 2.5, 2.52), (-4.22, -4.2, -2.52, 2.52), (4.2, 4.22, -2.52, 2.52)):
        kutu(g, x0, x1, y0, y1, 4.75, 5.15, VR, atla=())                                           # alın bandı (marka rengi)
        kutu(g, x0, x1, y0, y1, 4.66, 4.72, PM("Metal", "#ffffff"), atla=())
    for x in (-3.0, -1.0, 1.0, 3.0):
        for y in (-1.4, 1.4):
            kutu(g, x - 0.5, x + 0.5, y - 0.35, y + 0.35, 4.585, 4.6, ISIK, atla=())


@parca("market", "Akaryakıt pompa adası: beton ada, iki yüzlü pompa, tabanca ve hortum")
def akaryakit_pompa(g):
    kutu(g, -0.42, 0.42, -1.4, 1.4, 0.0, 0.16, PM("Beton", "#cfcac0"))
    kutu(g, -0.45, 0.45, -1.43, -1.33, 0.0, 0.17, PM("Metal", "#e0b040"), atla=())               # uç tamponları
    kutu(g, -0.45, 0.45, 1.33, 1.43, 0.0, 0.17, PM("Metal", "#e0b040"), atla=())
    kutu(g, -0.28, 0.28, -0.5, 0.5, 0.16, 1.85, PM("Metal", "#eef0f2"))                           # gövde
    kutu(g, -0.3, 0.3, -0.52, 0.52, 1.85, 2.05, VR, atla=())                                     # marka başlığı
    for sx in (-1, 1):
        kutu(g, sx * 0.28, sx * 0.295, -0.22, 0.22, 1.25, 1.6, PM("Cam", "#2b3a44"), atla=())   # ekran
        kutu(g, sx * 0.28, sx * 0.31, -0.4, -0.3, 0.9, 1.2, PM("Metal", "#30363b"), atla=())   # tabanca
        cubuk(g, (sx * 0.3, -0.35, 0.9), (sx * 0.38, -0.2, 0.35), 0.025, PM("Metal", "#30363b"))
        cubuk(g, (sx * 0.38, -0.2, 0.35), (sx * 0.29, 0.1, 1.0), 0.025, PM("Metal", "#30363b"))


@parca("market", "Drive-thru penceresi: duvardan taşan çerçeve, sürgülü cam, servis rafı, marka renginde saçak (kök duvar yüzünde, ön −y)")
def drive_thru_penceresi(g):
    c = on()
    u0, u1 = HUCRE / 2 - 0.65, HUCRE / 2 + 0.65
    c.kutu(g, u0 - 0.12, u1 + 0.12, 0, 0.22, 0.85, 2.15, PM("Metal", "#5b6268"))                 # taşan çerçeve
    c.kutu(g, u0, u1, 0.2, 0.23, 1.0, 2.0, PM("Cam", "#a9c4d8"))
    c.kutu(g, HUCRE / 2 - 0.015, HUCRE / 2 + 0.015, 0.22, 0.24, 1.0, 2.0, PM("Metal", "#5b6268"))
    c.kutu(g, u0 - 0.05, u1 + 0.05, 0.22, 0.48, 0.97, 1.02, PM("Metal", "#c9ced3"))     # servis rafı
    c.kutu(g, u0 - 0.3, u1 + 0.3, 0, 0.9, 2.35, 2.45, VR)                                         # saçak
    c.kutu(g, u0 - 0.3, u1 + 0.3, 0.88, 0.9, 2.2, 2.45, VR)


@parca("ayrinti", "Çıkma tabela (pub): duvardan dik çıkan dövme demir kol, iki yüzlü boyalı levha, yaldız çerçeve (kök duvar yüzünde, ön −y)")
def cikma_tabela(g):
    dm = PM("Metal", "#2a2d30")
    yal = PM("Vurgu", "#b8923a")
    kutu(g, -0.08, 0.08, -0.04, 0.0, 3.0, 4.35, dm)                                    # duvar plakası
    kutu(g, -0.03, 0.03, -1.05, -0.02, 4.22, 4.28, dm)                                 # kol
    cubuk(g, (0.0, -0.02, 3.55), (0.0, -0.75, 4.22), 0.03, dm)                         # payanda
    for y in (-0.32, -0.92):                                                           # zincir halkaları
        kutu(g, -0.012, 0.012, y - 0.012, y + 0.012, 4.02, 4.22, dm)
    kutu(g, -0.04, 0.04, -0.98, -0.26, 3.12, 4.02, yal)                                # çerçeve
    kutu(g, -0.05, 0.05, -0.92, -0.32, 3.18, 3.96, VR)                                 # boyalı levha (marka rengi)
    for sx in (-1, 1):                                                                 # iki yüzde resim: kabaran bira bardağı
        kutu(g, sx * 0.05, sx * 0.055, -0.72, -0.52, 3.35, 3.72, PM("Vurgu", "#d9a441"))
        kutu(g, sx * 0.05, sx * 0.056, -0.73, -0.51, 3.72, 3.8, PM("Siva", "#f4efe2"))


# u348 (B6): düz çatı ayrıntıları. Kök çatı döşemesinin altında (duz_cati 0…0.08); birleştirici hücreye kaydırarak koyar.
@parca("cati", "Düz çatıda ışıklık: metal bordür üstünde eğik cam (market, ofis, depo)")
def cati_isiklik(g):
    kutu(g, -0.45, 0.45, -0.45, 0.45, 0.0, 0.3, PM("Metal", "#9aa3aa"))
    kati(g, [(-0.42, -0.42, 0.3), (0.42, -0.42, 0.3), (0.42, 0.42, 0.42), (-0.42, 0.42, 0.42),
             (-0.42, -0.42, 0.28), (0.42, -0.42, 0.28), (0.42, 0.42, 0.4), (-0.42, 0.42, 0.4)],
         [[0, 1, 2, 3], [4, 7, 6, 5]], [CAM, None])
    for x in (-0.14, 0.14):
        kutu(g, x - 0.015, x + 0.015, -0.43, 0.43, 0.3, 0.43, PM("Metal", "#7b838a"), atla=())


@parca("cati", "Düz çatıda çatı kapağı (bakım çıkışı: bordür ve metal kapak)")
def cati_kapak(g):
    kutu(g, -0.4, 0.4, -0.4, 0.4, 0.0, 0.32, PM("Metal", "#8d969e"))
    kutu(g, -0.44, 0.44, -0.44, 0.44, 0.32, 0.38, PM("Metal", "#a7afb6"), atla=())
    kutu(g, -0.05, 0.05, -0.46, -0.44, 0.24, 0.34, PM("Metal", "#5f666d"), atla=())


@parca("cati", "Düz çatıda merdiven / asansör kulesi (sıva kutu, çelik kapı, düz kapak; 3 katlı ve üstü binalarda)")
def cati_merdiven_kulesi(g):
    sv = PM("Siva", "#cbc5ba")
    kutu(g, -0.6, 0.6, -0.55, 0.55, 0.0, 2.4, sv)
    kutu(g, -0.66, 0.66, -0.61, 0.61, 2.4, 2.5, PM("Teras", "#a9afb4"), atla=())
    kutu(g, -0.3, 0.3, -0.565, -0.55, 0.08, 2.05, PM("Metal", "#6f777e"), atla=())           # çelik kapı
    kutu(g, 0.18, 0.24, -0.585, -0.565, 1.0, 1.08, PM("Metal", "#3f454a"), atla=())         # kol
    kutu(g, -0.4, 0.4, -0.75, -0.55, 0.0, 0.08, PM("Beton", "#bdb8ae"), atla=())            # eşik platformu
    kutu(g, 0.66, 0.72, -0.2, 0.2, 2.0, 2.15, PM("Metal", "#5f666d"), atla=())              # havalandırma ızgarası


@parca("kose", "Modern köşe: metal köşe profili")
def mo_kose(g):
    kutu(g, -A - 0.05, -A + 0.12, -A - 0.05, -A + 0.12, 0.0, KAT, MO_METAL)


@parca("bant", "Modern kat bandı: ince metal")
def mo_bant(g):
    c = on()
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.07, -0.08, 0.0, MO_METAL)


# ---------------------------------------------------------------- u358 (D6): perakende parkı kutusu (rp_) ve kiosk
# Perakende kutusu iki kat boyunda tek hacim: alt ve üst yüzler aynı trapez kaplama (kat bandı yok), alt kotta beton etek; giriş
# hücresinde marka renginde portal çerçeve ve boydan cam (üst katta cephe parçası rp_giris_ust ile parapetin üstüne çıkar).

def _rp_kaplama(g, c, z0, z1):
    panel(g, c)
    for i in range(1, 8):                                                           # trapez sac dikişleri
        uu = i * HUCRE / 8
        iz(g, c, uu - 0.01, uu + 0.01, z0, z1, IZ_D, 0.015)


@parca("market", "Perakende kutusu zemin: trapez kaplama, beton etek (u358)")
def rp_kaplama(g):
    c = on()
    _rp_kaplama(g, c, 0.45, KAT)
    c.kutu(g, 0.0, HUCRE, 0, 0.04, 0.0, 0.45, PM("Beton", "#b8b4ac"))
    c.kutu(g, 0.0, HUCRE, 0, 0.06, 0.45, 0.5, MO_METAL)                           # damlalık


@parca("market", "Perakende kutusu üst: trapez kaplama, tepede metal kapak (u358)")
def rp_kaplama_ust(g):
    c = on()
    _rp_kaplama(g, c, 0.0, KAT - 0.1)
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.06, KAT - 0.1, KAT, MO_METAL)


def _rp_portal(g, c, z0, z1):
    for a, b in ((0.0, 0.2), (HUCRE - 0.2, HUCRE)):                               # marka renginde portal ayakları
        c.kutu(g, a, b, 0, 0.28, z0, z1, VR)


def _rp_cam(g, c, z0, z1, kayit=True):
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.02, z0, z1, VIT)
    if kayit:
        for uu in (0.2 + (HUCRE - 0.4) * i / 4 for i in range(1, 4)):
            c.kutu(g, uu - 0.025, uu + 0.025, 0.02, 0.07, z0, z1, MO_METAL)


@parca("market", "Perakende kutusu girişi: portal çerçeve, boydan cam, otomatik kayar kapı (u358)")
def rp_giris(g):
    c = on()
    panel(g, c)
    _rp_portal(g, c, 0.0, KAT)
    _rp_cam(g, c, 2.35, KAT)
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.09, 2.27, 2.35, MO_METAL)                   # kapı üstü kayıt
    for ua, ub in ((0.2, 0.75), (HUCRE - 0.75, HUCRE - 0.2)):                    # yan sabit camlar
        c.kutu(g, ua, ub, 0, 0.02, 0.05, 2.27, VIT)
    for uu in (0.75, HUCRE - 0.8):
        c.kutu(g, uu, uu + 0.05, 0, 0.08, 0.0, 2.27, MO_METAL)
    if KANAT and kapi_boslugu(g, c, 0.8, HUCRE - 0.8, 0.05, 2.27):
        for ua, ub, kay in ((0.8, 1.4, -0.55), (1.4, HUCRE - 0.8, 0.55)):         # iki cam kanat yanlara kayar
            with kanat(g, K_KAYAR, c.u[0] * kay, c.u[1] * kay):
                c.kutu(g, ua, ub, 0, 0.02, 0.05, 2.27, VIT, arka=True)
                c.kutu(g, ua + 0.2, ub - 0.2, 0.02, 0.03, 1.1, 1.18, VR)
    else:
        c.kutu(g, 0.8, HUCRE - 0.8, 0, 0.02, 0.05, 2.27, VIT)
    c.kutu(g, 0.6, HUCRE - 0.6, 0, 0.9, 0.0, 0.04, PM("Paspas", "#7d7f8c"))


@parca("market", "Perakende kutusu giriş bölmesi üst katı: boydan cam, portal parapetin üstüne çıkar (u358, cephe parçası)")
def rp_giris_ust(g):
    c = on()
    _rp_portal(g, c, 0.0, KAT + 0.55)
    c.kutu(g, 0.0, HUCRE, 0, 0.28, KAT - 0.25, KAT + 0.55, VR)                  # portal başlığı
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.3, KAT + 0.55, KAT + 0.6, MO_METAL)
    c.kutu(g, 0.2, HUCRE - 0.2, 0.0, 0.03, 0.0, KAT - 0.25, VIT)                # cam (kaplamanın önünde)
    for uu in (0.2 + (HUCRE - 0.4) * i / 4 for i in range(1, 4)):
        c.kutu(g, uu - 0.025, uu + 0.025, 0.03, 0.08, 0.0, KAT - 0.25, MO_METAL)
    c.kutu(g, 0.2, HUCRE - 0.2, 0.03, 0.08, 1.4, 1.45, MO_METAL)


def _kiosk_tahta(g, c, z0, z1):
    panel(g, c, VR)
    for i in range(1, 14):                                                          # dikey lambri
        uu = i * HUCRE / 14
        iz(g, c, uu - 0.008, uu + 0.008, z0, z1, PM("Iz", "#24382e"), 0.012)
    for a, b in ((0.0, 0.1), (HUCRE - 0.1, HUCRE)):                               # köşe dikmeleri
        c.kutu(g, a, b, 0, 0.06, 0.0, KAT, VR)
    c.kutu(g, 0.0, HUCRE, 0, 0.05, 0.0, 0.2, PM("Beton", "#b8b4ac"))
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.1, KAT - 0.14, KAT, SILME)              # saçak altı silmesi


@parca("zemin", "Kiosk yan yüzü: boyalı ahşap lambri, afiş çerçevesi (u358)")
def kiosk_yan(g):
    c = on()
    _kiosk_tahta(g, c, 0.2, KAT - 0.14)
    c.kutu(g, 0.6, 2.2, 0, 0.05, 0.9, 2.1, DEMIR_S)                               # afiş çerçevesi
    cokgen(g, c, [(0.66, 0.96), (2.14, 0.96), (2.14, 2.04), (0.66, 2.04)], PM("Afis", "#efe6cf"), 0.052)
    cokgen(g, c, [(0.66, 1.5), (2.14, 1.5), (2.14, 2.04), (0.66, 2.04)], PM("Afis", "#b8382f"), 0.054)


# u361: kiosk tabelası saçak alın tahtasına asılı. Eskiden tabela bandı (2,26–2,92) saçağın konsol ve diş sırasına (2,70–2,92)
# giriyor, saçak tabelaya değiyordu. Parktaki büfe / gazete kulübelerinde tabela saçağın ön kenarından sarkan bir panodur: pano
# saçak altına üst çıtasıyla tutturulur, konsolların önünde (2 cm boşluk), kepenk kutusunun önünde (4 cm), oluğun gerisinde kalır.
@parca("zemin", "Kiosk tabelası (u361: saçak alın tahtasına asılı pano; konsolların ve kepenk kutusunun önünde, oluğun gerisinde)")
def kiosk_tabela(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, 0.24, 0.3, 2.42, 2.9, VR, arka=True)                   # pano
    c.kutu(g, 0.0, HUCRE, 0.22, 0.32, 2.9, 2.92, SILME, arka=True)               # üst çıta: saçak altına (2,92) vidalı
    c.kutu(g, 0.0, HUCRE, 0.23, 0.31, 2.4, 2.42, SILME2, arka=True)              # alt çıta


@parca("zemin", "Kiosk ön yüzü: servis kapağı, tezgâh, yarı inik kepenk ve kepenk kutusu (u358)")
def kiosk_kapak(g):
    c = on()
    _kiosk_tahta(g, c, 0.2, 1.0)
    c.kutu(g, 0.1, 0.35, 0, 0.06, 1.0, KAT - 0.14, VR)
    c.kutu(g, HUCRE - 0.35, HUCRE - 0.1, 0, 0.06, 1.0, KAT - 0.14, VR)
    c.kutu(g, 0.35, HUCRE - 0.35, 0, 0.06, 2.25, KAT - 0.14, VR)
    cokgen(g, c, [(0.35, 1.0), (HUCRE - 0.35, 1.0), (HUCRE - 0.35, 2.25), (0.35, 2.25)], IZ_IC, 0.004)        # açık kapağın ardı
    c.kutu(g, 0.6, 1.3, -0.15, -0.02, 1.0, 1.55, PM("Metal", "#c7ccd0"))          # içeride kahve makinesi / dolap
    c.kutu(g, 1.6, 2.3, -0.15, -0.02, 1.0, 1.9, PM("Vitrin", "#bcd6f0"))         # soğutucu camı
    c.kutu(g, 0.3, HUCRE - 0.3, -0.05, 0.36, 0.96, 1.02, PM("Metal", "#c7ccd0"))  # tezgâh
    for uu in (0.5, HUCRE - 0.5):
        cubuk(g, c.p(uu, 0.02, 0.72), c.p(uu, 0.32, 0.96), 0.04, DEMIR_S)        # tezgâh konsolları
    c.kutu(g, 0.3, HUCRE - 0.3, 0, 0.2, 2.25, 2.5, PM("Metal", "#9aa3ab"))      # kepenk kutusu
    for i in range(5):                                                              # yarı inik kepenk lamelleri
        z0 = 2.25 - (i + 1) * 0.07
        c.kutu(g, 0.36, HUCRE - 0.36, 0.06, 0.08 if i % 2 else 0.075, z0, z0 + 0.07, PM("Kepenk", "#aab1b5") if i % 2 else PM("Kepenk", "#8f979c"))


# ---------------------------------------------------------------- Londra sokak donatıları

def kare_yuz(n, e):
    """Merkezi kökte, yarı kenarı e olan karenin n yönüne bakan yüzünün cephe çerçevesi (u: 0…2e)."""
    return C((n[1] * e + n[0] * e, -n[0] * e + n[1] * e), (-n[1], n[0]), n, 2 * e)


@_cevre("Kırmızı telefon kulübesi (K6)", "donati:ilan_sutunu")
def telefon_kulubesi(g):
    e = 0.46
    kutu(g, -e - 0.04, e + 0.04, -e - 0.04, e + 0.04, 0.0, 0.1, DEMIR_S)
    kutu(g, -e, e, -e, e, 0.1, 2.3, KIRMIZI)
    kati(g, [(-e - 0.03, -e - 0.03, 2.3), (e + 0.03, -e - 0.03, 2.3), (e + 0.03, e + 0.03, 2.3), (-e - 0.03, e + 0.03, 2.3),
             (-e * 0.5, -e * 0.5, 2.5), (e * 0.5, -e * 0.5, 2.5), (e * 0.5, e * 0.5, 2.5), (-e * 0.5, e * 0.5, 2.5)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [0, 1, 2, 3]], KIRMIZI)
    for i, n in enumerate(YON):
        cy = kare_yuz(n, e)
        cokgen(g, cy, [(0.1, 0.35), (2 * e - 0.1, 0.35), (2 * e - 0.1, 1.98), (0.1, 1.98)], CAM2, 0.012)
        for k in (1, 2):
            uu = 0.1 + (2 * e - 0.2) * k / 3
            iz(g, cy, uu - 0.012, uu + 0.012, 0.35, 1.98, PM("Iz", "#c8413a"), 0.02)
        for k in range(1, 6):
            zz = 0.35 + 1.63 * k / 6
            iz(g, cy, 0.1, 2 * e - 0.1, zz - 0.012, zz + 0.012, PM("Iz", "#c8413a"), 0.02)
        iz(g, cy, 0.14, 2 * e - 0.14, 2.06, 2.22, PM("Iz", "#fbf7ee"), 0.012)           # "TELEPHONE" levhası


@_cevre("Kırmızı posta kutusu (pillar box)", "donati:posta_kutusu")
def posta_kutusu(g):
    dsil(g, 0, 0, 0.0, 0.16, 0.27, 10, DEMIR_S)
    dsil(g, 0, 0, 0.16, 1.2, 0.24, 10, KIRMIZI, kapak=(False, False))
    dsil(g, 0, 0, 1.2, 1.3, 0.29, 10, KIRMIZI)
    dsil(g, 0, 0, 1.3, 1.42, 0.27, 10, KIRMIZI, r1=0.1)
    c = C((-0.14, -0.245), (1, 0), (0, -1), 0.28)
    iz(g, c, 0.02, 0.26, 1.0, 1.06, IZ_DEMIR, 0.01)
    iz(g, c, 0.05, 0.23, 0.62, 0.86, PM("Iz", "#fbf7ee"), 0.01)


@_cevre("Siyah Victoria sokak lambası", "donati:lamba_klasik")
def sokak_lambasi(g):
    dsil(g, 0, 0, 0, 0.5, 0.17, 8, DEMIR_S, r1=0.1)
    dsil(g, 0, 0, 0.5, 0.62, 0.13, 8, DEMIR_S)
    dsil(g, 0, 0, 0.62, 3.0, 0.065, 6, DEMIR_S, r1=0.045, kapak=(False, False))
    cubuk(g, (-0.3, 0, 2.62), (0.3, 0, 2.62), 0.035, DEMIR_S)                          # merdiven kolu
    dsil(g, 0, 0, 3.0, 3.08, 0.12, 6, DEMIR_S)
    kati(g, [(-0.11, -0.11, 3.08), (0.11, -0.11, 3.08), (0.11, 0.11, 3.08), (-0.11, 0.11, 3.08),
             (-0.2, -0.2, 3.5), (0.2, -0.2, 3.5), (0.2, 0.2, 3.5), (-0.2, 0.2, 3.5)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 1, 2, 3], [4, 5, 6, 7]], ISIK_SOKAK)
    kati(g, [(-0.24, -0.24, 3.5), (0.24, -0.24, 3.5), (0.24, 0.24, 3.5), (-0.24, 0.24, 3.5), (0, 0, 3.74)],
         [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], DEMIR_S)
    meyve(g, 0, 0, 3.72, 0.05, DEMIR_S, n=5, rz=0.16)


def _sokak_lambasi_hafif(g):
    cubuk(g, (0, 0, 0), (0, 0, 3.1), 0.12, DEMIR_S)
    kutu(g, -0.17, 0.17, -0.17, 0.17, 3.1, 3.55, ISIK_SOKAK, atla=())


PARCA_HAFIF["sokak_lambasi"] = _sokak_lambasi_hafif


@_cevre("Siyah dökme demir bollard", "donati:baba")
def bollard(g):
    dsil(g, 0, 0, 0.0, 0.12, 0.13, 8, DEMIR_S)
    dsil(g, 0, 0, 0.12, 0.8, 0.09, 8, DEMIR_S, r1=0.075, kapak=(False, False))
    dsil(g, 0, 0, 0.62, 0.7, 0.085, 8, SILME, kapak=(False, False))
    dsil(g, 0, 0, 0.8, 0.86, 0.11, 8, DEMIR_S)
    meyve(g, 0, 0, 0.86, 0.09, DEMIR_S, n=6, rz=0.12)


@_cevre("Yeşil bank (dökme demir ayaklı)", "donati:bank")
def bank(g):
    ys = PM("Boya", "#4f7a5d")
    for sx in (-0.72, 0.72):
        kutu(g, sx - 0.04, sx + 0.04, -0.24, 0.24, 0, 0.44, DEMIR_S)
        kutu(g, sx - 0.04, sx + 0.04, 0.16, 0.24, 0.44, 0.92, DEMIR_S)
        kutu(g, sx - 0.05, sx + 0.05, -0.26, 0.2, 0.6, 0.65, DEMIR_S, atla=())          # kolçak
    kutu(g, -0.8, 0.8, -0.24, 0.18, 0.44, 0.5, ys, atla=())
    kutu(g, -0.8, 0.8, 0.15, 0.2, 0.58, 0.92, ys, atla=())


@_cevre("Belisha feneri (zebra geçidi; siyah-beyaz direk, turuncu küre)")
def belisha(g):
    for i in range(6):
        dsil(g, 0, 0, i * 0.38, (i + 1) * 0.38, 0.055, 6, DEMIR_S if i % 2 == 0 else SILME, kapak=(False, i == 5))
    top(g, (0, 0, 2.46), 0.2, 0.2, 0.2, PM("Isik", "#f7a83e"))
    dsil(g, 0, 0, 0.0, 0.08, 0.1, 6, DEMIR_S)


def _belisha_hafif(g):
    cubuk(g, (0, 0, 0), (0, 0, 2.3), 0.1, SILME)
    kutu(g, -0.17, 0.17, -0.17, 0.17, 2.28, 2.62, PM("Isik", "#f7a83e"), atla=())


PARCA_HAFIF["belisha"] = _belisha_hafif


@_cevre("Otobüs durağı (direk + kırmızı yuvarlak levha, camlı sığınak)", "donati:durak")
def durak(g):
    for sx in (-1.3, 1.3):
        cubuk(g, (sx, 0.5, 0), (sx, 0.5, 2.35), 0.07, DEMIR_S)
        cubuk(g, (sx, -0.35, 2.3), (sx, 0.5, 2.35), 0.05, DEMIR_S)
    kutu(g, -1.45, 1.45, -0.5, 0.6, 2.35, 2.43, KIRMIZI, atla=())
    levha(g, [(-1.26, 0.5, 0.45), (1.26, 0.5, 0.45), (1.26, 0.5, 2.25), (-1.26, 0.5, 2.25)], CAM2, cift=True)
    kutu(g, -1.0, 1.0, 0.1, 0.42, 0.42, 0.48, KIRMIZI, atla=())
    for sx in (-0.8, 0.8):
        kutu(g, sx - 0.04, sx + 0.04, 0.12, 0.4, 0, 0.42, DEMIR_S)
    cubuk(g, (1.9, 0, 0), (1.9, 0, 2.75), 0.07, DEMIR_S)                               # durak direği
    kutu(g, 1.94, 2.5, -0.025, 0.025, 2.2, 2.75, SILME, atla=())
    for s in (-1, 1):                                                                  # kırmızı yuvarlak levha (iki yüzde)
        pts = [(2.22 + 0.19 * math.cos(2 * math.pi * i / 10) * s, s * 0.03, 2.5 + 0.19 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
        levha(g, pts[::-1], PM("Iz", "#c8413a"))
        levha(g, [(2.0, s * 0.034, 2.47), (2.44, s * 0.034, 2.47), (2.44, s * 0.034, 2.53), (2.0, s * 0.034, 2.53)][::(-1 if s > 0 else 1)], PM("Iz", "#27386b"))
    kutu(g, 1.78, 2.02, -0.03, 0.03, 1.1, 1.7, SILME, atla=())                         # sefer çizelgesi


@_cevre("Siyah demir korkuluk (bir hücre; mızrak başlı, taş kaideli)")
def demir_korkuluk(g):
    parmaklik(g, C((-A, 0.0), (1, 0), (0, -1), HUCRE), 0.0, HUCRE, 0.0, 0.0, 1.25, 0.2)


@_cevre("Demir bahçe kapısı (taş babalar, alçak kapı)")
def demir_kapi(g):
    c = C((-A, 0.0), (1, 0), (0, -1), HUCRE)
    for a, b in ((0.0, 0.7), (2.1, HUCRE)):
        parmaklik(g, c, a, b, 0.0, 0.0, 1.25, 0.2)
    for uu in (0.82, 1.98):
        p = c.p(uu, 0, 0)
        kutu(g, p[0] - 0.13, p[0] + 0.13, p[1] - 0.13, p[1] + 0.13, 0.0, 1.35, PORTLAND)
        kutu(g, p[0] - 0.17, p[0] + 0.17, p[1] - 0.17, p[1] + 0.17, 1.35, 1.45, PORTLAND2, atla=())
        meyve(g, p[0], p[1], 1.45, 0.12, PORTLAND, n=6)


@_cevre("Polis feneri (mavi)")
def polis_feneri(g):
    dsil(g, 0, 0, 0, 0.3, 0.13, 6, DEMIR_S, r1=0.08)
    dsil(g, 0, 0, 0.3, 2.6, 0.05, 6, DEMIR_S, kapak=(False, False))
    kutu(g, -0.15, 0.15, -0.15, 0.15, 2.6, 3.0, PM("Isik", "#6f9be0"), atla=())
    kutu(g, -0.19, 0.19, -0.19, 0.19, 3.0, 3.06, DEMIR_S, atla=())


@_cevre("Çöp kutusu (siyah, altın bantlı)", "donati:cop_kutusu")
def cop_kutusu(g):
    dsil(g, 0, 0, 0, 0.85, 0.25, 8, DEMIR_S, r1=0.27, kapak=(False, True), kapak_mat=IZ_GOLGE)
    dsil(g, 0, 0, 0.6, 0.68, 0.275, 8, PIRINC, kapak=(False, False))
    dsil(g, 0, 0, 0.85, 0.9, 0.3, 8, DEMIR_S, kapak=(True, True))


# ---- yol: zebra geçidi, çift sarı çizgi

@_z("Yol: zebra geçidi (y ekseni boyunca giden yolda)")
def z_gecit(g):
    # u359 (C2-b): beyaz şeritler 0,35 m, aralar 0,35 m (koyu asfalt: siyah-beyaz zebra); 0,7 m adım hücreye tam oturur, iki
    # şeritli yolda yan yana hücrelerin şeritleri aynı düzende sürer. Belisha fenerleri donatı (C2'de yok).
    for x in (-1.05, -0.35, 0.35, 1.05):
        _ust(g, x - 0.175, x + 0.175, -1.25, 1.25, YOL_Z + 0.025, SERIT)


def _sari_cizgi(g, c, u0, u1):
    """Yol kenarında çift sarı çizgi (bordürün hemen önünde, asfaltta)."""
    for o in (-0.7, -0.82):
        levha(g, [c.p(u0, o, YOL_Z + 0.02), c.p(u1, o, YOL_Z + 0.02), c.p(u1, o - 0.06, YOL_Z + 0.02), c.p(u0, o - 0.06, YOL_Z + 0.02)], PM("Iz", "#f0c94a"))


@parca("zemin_kenar", "Yol kenarı: kaldırım şeridi + bordür + çift sarı çizgi")
def z_bordur(g):
    _kaldirim_seridi(g, on(), 0.6, HUCRE - 0.6)
    _sari_cizgi(g, on(), 0.6, HUCRE - 0.6)


@parca("zemin_kenar", "Yol kenarı: şeridin köşeye uzayan başı")
def z_bordur_uc(g):
    _kaldirim_seridi(g, on(), 0.0, 0.6)
    _sari_cizgi(g, on(), 0.0, 0.6)


@parca("zemin_kenar", "Yol kenarı: şeridin köşeye uzayan sonu")
def z_bordur_son(g):
    _kaldirim_seridi(g, on(), HUCRE - 0.6, HUCRE)
    _sari_cizgi(g, on(), HUCRE - 0.6, HUCRE)


# ================================== C2-b ZEMİN (u359): Londra yol kuralları, tarla, otopark, rıhtım ==================================
# Kurallar zemin_yerlesim() = AtolyeKurucu.ZeminYerlesim. Malzemeler: tarla Tarla / Ekin, otopark Asfalt + Serit + Bordur,
# rıhtım Kaldirim + Bordur (GercekciMalzeme.Renk / ZeminAyarla). Donatı yok (Belisha feneri, korkuluk, bank: sahne süsü, sonra).

@parca("zemin_kenar", "Yol: kavşak ağzında yol ver çizgisi (çift kesikli beyaz; T kavşağında tali yolda)")
def z_yolver(g):
    # İngiltere "give way": iki kesikli çizgi, 0,6 m çizgi 0,3 m boşluk, çizgi 0,15 m, aralık 0,15 m; ana yolun kenarında
    c = on()
    for o in (-0.15, -0.45):
        for u0 in (0.1, 1.0, 1.9):
            levha(g, [c.p(u0, o, YOL_Z + 0.025), c.p(u0 + 0.6, o, YOL_Z + 0.025), c.p(u0 + 0.6, o - 0.15, YOL_Z + 0.025),
                      c.p(u0, o - 0.15, YOL_Z + 0.025)], SERIT)


def _kavis_bordur(g, r_ic=0.46, r_dis=0.6, n=6):
    """Hücrenin (−A, −A) köşesinde çeyrek daire kaldırım + bordür (merkez köşe; kaldırım ve bordür düz parçalarla aynı genişlikte)."""
    cx, cy = -A, -A
    aci = [math.pi / 2 * i / n for i in range(n + 1)]
    g.yuz([(cx, cy, KALDIRIM_Z)] + [(cx + r_ic * math.cos(a), cy + r_ic * math.sin(a), KALDIRIM_Z) for a in aci], KALDIRIM)
    g.sid += 1
    for i in range(n):
        a0, a1 = aci[i], aci[i + 1]
        pts = []
        for r in (r_ic, r_dis):
            for a in (a0, a1):
                for z in (YOL_Z, KALDIRIM_Z + 0.02):
                    pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        # dizin: r*4 + a*2 + z  → üst, dış yan, iç yan (alt ve uçlar görünmez)
        kati(g, pts, [[1, 3, 7, 5], [4, 6, 7, 5], [0, 2, 3, 1]], BORDUR, ic=(cx + (r_ic + r_dis) / 2 * math.cos((a0 + a1) / 2),
                                                                         cy + (r_ic + r_dis) / 2 * math.sin((a0 + a1) / 2), (YOL_Z + KALDIRIM_Z) / 2))


@parca("zemin_kenar", "Yol köşesi: kavşakta yuvarlatılmış bordür (çeyrek daire, 0,6 m)")
def z_bordur_kavis(g):
    _kavis_bordur(g)


# ---- tarla: sürülmüş toprak, buğday, yeşil ekin. Sıralar parçada y boyunca (dönüşle x); alanın yönü ve ekini Karma ile alan
# başına seçilir (zemin_yerlesim). Kenarda ince çim payı (z_tarla_kenar); sıranın bittiği uçta baş (kes: uc = ön, iki = iki uç).
TARLA = PM("Tarla", "#8e6440")           # sürülmüş toprak (menü tarlası: kurulum_form 'surulmus')
TARLA_IZ = PM("Tarla", "#6e4a2e")        # karık dibi (menü 'cizgi')
TARLA_SIRT = PM("Tarla", "#9c7350")      # sırt üstü
EKIN_BUGDAY = PM("Ekin", "#e2be52")      # menü 'bugday'
EKIN_BUGDAY_UST = PM("Ekin", "#e8c766")  # menü 'saman'
EKIN_YESIL = PM("Ekin", "#5e9a3c")       # menü 'yesil_ekin'
EKIN_YESIL_ACIK = PM("Ekin", "#79ad4a")
TARLA_PAY = 0.25                         # kenardaki çim payı (m)
TARLA_BAS = 0.4                          # sıranın bittiği uçta boş baş (çim payı + dönüş)
TARLA_SIRA = (-0.9, -0.3, 0.3, 0.9)      # sıra eksenleri (0,6 m adım; hücre sınırında 1 m iz yolu)
TARLA_TUR = ("surum", "bugday", "yesil")


def _sira_govde(g, xc, y0, y1, w_alt, w_ust, z0, h, yan, ust, uc0, uc1):
    """y boyunca trapez kesitli sıra (sırt / ekin sırası). uc0 / uc1: ön / arka uç kapağı (sıra orada bitiyorsa)."""
    pts = [(xc - w_alt, y0, z0), (xc + w_alt, y0, z0), (xc + w_ust, y0, z0 + h), (xc - w_ust, y0, z0 + h),
           (xc - w_alt, y1, z0), (xc + w_alt, y1, z0), (xc + w_ust, y1, z0 + h), (xc - w_ust, y1, z0 + h)]
    yuz = [[0, 3, 7, 4], [1, 5, 6, 2], [3, 2, 6, 7]]
    mat = [yan, yan, ust]
    if uc0:
        yuz.append([0, 1, 2, 3]); mat.append(yan)
    if uc1:
        yuz.append([4, 7, 6, 5]); mat.append(yan)
    kati(g, pts, yuz, mat, ic=(xc, (y0 + y1) / 2, z0 + h * 0.4))


def _tarla(tur, kes):
    y0 = -A + (TARLA_BAS if kes in ("uc", "iki") else 0.0)
    y1 = A - (TARLA_BAS if kes == "iki" else 0.0)
    uc0, uc1 = kes in ("uc", "iki"), kes == "iki"

    def fn(g):
        if tur == "surum":
            _ust(g, -A, A, -A, A, CIM_Z, TARLA_IZ)
            for xc in TARLA_SIRA:                            # toprak sırtları (karıklar arası), 0,1 m
                _sira_govde(g, xc, y0, y1, 0.25, 0.07, CIM_Z, 0.1, TARLA, TARLA_SIRT, uc0, uc1)
        elif tur == "bugday":
            _ust(g, -A, A, -A, A, CIM_Z, TARLA)
            for xc in TARLA_SIRA:                            # buğday sırası 0,55 m; üstte başak tonu
                _sira_govde(g, xc, y0, y1, 0.25, 0.2, CIM_Z, 0.55, EKIN_BUGDAY, EKIN_BUGDAY_UST, uc0, uc1)
        else:
            _ust(g, -A, A, -A, A, CIM_Z, TARLA)
            for i, xc in enumerate(TARLA_SIRA):              # yeşil ekin: alçak sırt + 0,4 m arayla yaprak öbekleri
                _sira_govde(g, xc, y0, y1, 0.22, 0.14, CIM_Z, 0.06, TARLA, TARLA_SIRT, uc0, uc1)
                for j in range(7):
                    y = -1.2 + j * 0.4
                    if y - 0.18 < y0 or y + 0.18 > y1:
                        continue
                    meyve(g, xc, y, CIM_Z + 0.04, 0.2, EKIN_YESIL if (i + j) % 3 else EKIN_YESIL_ACIK, n=6, rz=0.26)
    return fn


for _tt in TARLA_TUR:
    for _kk in ("tam", "uc", "iki"):
        ekle("z_tarla_%s_%s" % (_tt, _kk), "zemin_karo", "Tarla: %s (%s)" % ({"surum": "sürülmüş toprak", "bugday": "buğday",
             "yesil": "yeşil ekin"}[_tt], {"tam": "sıralar sürer", "uc": "önde sıra başı", "iki": "iki uçta sıra başı"}[_kk]), _tarla(_tt, _kk))


@parca("zemin_kenar", "Tarla kenarı: ince çim payı")
def z_tarla_kenar(g):
    c = on()
    levha(g, [c.p(0.0, 0.0, CIM_Z + 0.008), c.p(HUCRE, 0.0, CIM_Z + 0.008), c.p(HUCRE, -TARLA_PAY, CIM_Z + 0.008),
              c.p(0.0, -TARLA_PAY, CIM_Z + 0.008)], CIM[0])
    rnd = random.Random(31)
    for u in (0.5, 1.6, 2.3):
        p = c.p(u + rnd.uniform(-0.15, 0.15), -0.12, CIM_Z)
        _tutam(g, p[0], p[1], CIM_Z, rnd, CIM[3] if u > 1 else CIM[1])


# ---- otopark: asfalt, beyaz park çizgileri (2,4 × 4,8 m yer), araç yolu. Alan başına düzen (zemin_yerlesim): araç yolu alanın uzun
# kenarı boyunca; yol ekseninin dik yönünde 6 hücrelik modül: dış park (2 m çizgi + arka çizgi; bordüre 0,8 m), iç park (2,8 m),
# iki hücre araç yolu (5,6 m), iç park, dış park. Park yerleri araç yoluna bakar. Çizgiler alan boyunca 2,4 m arayla: hücreye göre
# 6 evre (2,4 ile 2,8'in ortak katı 16,8 m = 6 hücre). Parçada boy ekseni x, araç yolu "d0"da +y, "d1"de −y yönünde.
PARK_EN, PARK_BOY, PARK_CIZGI = 2.4, 4.8, 0.1


def _park_cizgileri(k):
    """k evresindeki hücrede çizgi konumları (hücrenin −x kenarından, m)."""
    t = []
    j = int(math.ceil(HUCRE * k / PARK_EN - 1e-6))
    while PARK_EN * j - HUCRE * k < HUCRE - 1e-6:
        t.append(round(PARK_EN * j - HUCRE * k, 4))
        j += 1
    return t


def _otopark(rol, k):
    def fn(g):
        if rol == "i":
            ya, yb = -A, A
        elif rol == "d0":
            ya, yb = A - (PARK_BOY - HUCRE), A
        else:
            ya, yb = -A, -A + (PARK_BOY - HUCRE)
        for t in _park_cizgileri(k):
            x = -A + t
            _ust(g, x - PARK_CIZGI / 2, x + PARK_CIZGI / 2, ya, yb, YOL_Z + 0.02, SERIT)
        if rol != "i":                                   # park yerinin arka çizgisi
            yk = ya if rol == "d0" else yb
            _ust(g, -A, A, yk - PARK_CIZGI / 2, yk + PARK_CIZGI / 2, YOL_Z + 0.021, SERIT)
    return fn


@_z("Otopark: asfalt")
def z_otopark(g):
    _ust(g, -A, A, -A, A, YOL_Z, ASFALT)


for _rol in ("d0", "i", "d1"):
    for _k in range(6):
        ekle("z_otopark_%s_%d" % (_rol, _k), "zemin_karo", "Otopark çizgisi: %s park yeri, evre %d" % ({"d0": "dış (araç yolu +y)", "i": "iç",
             "d1": "dış (araç yolu −y)"}[_rol], _k), _otopark(_rol, _k))


@parca("zemin_kenar", "Otopark kenarı: granit bordür (kaldırım, çim ya da tarlaya bakan kenar)")
def z_otopark_bordur(g):
    on().kutu(g, 0.0, HUCRE, -0.15, 0.0, YOL_Z, KALDIRIM_Z + 0.02, BORDUR, arka=True)


# ---- rıhtım (embankment): suyun kenarında döşeli gezinti yolu; suya bakan kenarda granit harpuşta (suya 6 cm taşar) ve granit
# rıhtım duvarı; arada bir dökme demir bağlama babası ya da duvarda bağlama halkası. Su hücresi rıhtıma bakan kenarına kendi taş
# kenarını (z_su_kenar) koymaz.
BORDUR2 = PM("Bordur", "#8a8884")


@_z("Rıhtım: döşeli gezinti yolu (Londra plağı)")
def z_rihtim(g):
    _ust(g, -A, A, -A, A, KALDIRIM_Z, KALDIRIM)


def _rihtim_kenar(ek):
    def fn(g):
        c = on()
        c.kutu(g, 0.0, HUCRE, -0.1, 0.0, SU_Z - 0.3, KALDIRIM_Z - 0.1, BORDUR2, arka=True)          # rıhtım duvarı
        c.kutu(g, 0.0, HUCRE, -0.45, 0.06, KALDIRIM_Z - 0.1, KALDIRIM_Z + 0.05, BORDUR, arka=True)  # harpuşta
        if ek == "baba":                                   # bağlama babası: alçak, mantar başlı dökme demir
            p = c.p(HUCRE / 2, -0.24, 0)
            dsil(g, p[0], p[1], KALDIRIM_Z + 0.05, KALDIRIM_Z + 0.42, 0.13, 8, DEMIR_S, r1=0.11)
            dsil(g, p[0], p[1], KALDIRIM_Z + 0.42, KALDIRIM_Z + 0.5, 0.18, 8, DEMIR_S, kapak=(True, True))
        elif ek == "halka":                                # bağlama halkası: duvar yüzünde plaka + halka
            uc, zc, r = HUCRE / 2, KALDIRIM_Z - 0.32, 0.11
            c.kutu(g, uc - 0.07, uc + 0.07, 0.0, 0.025, zc + r - 0.06, zc + r + 0.07, DEMIR_S)
            n = 8
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                cubuk(g, c.p(uc + r * math.sin(a0), 0.05, zc + r * math.cos(a0)), c.p(uc + r * math.sin(a1), 0.05, zc + r * math.cos(a1)), 0.025, DEMIR_S)
    return fn


ekle("z_rihtim_kenar", "zemin_kenar", "Rıhtım kenarı: granit harpuşta + rıhtım duvarı", _rihtim_kenar(""))
ekle("z_rihtim_baba", "zemin_kenar", "Rıhtım kenarı: bağlama babalı", _rihtim_kenar("baba"))
ekle("z_rihtim_halka", "zemin_kenar", "Rıhtım kenarı: bağlama halkalı", _rihtim_kenar("halka"))


# ================================== GERÇEKÇİ AĞAÇLAR (v7) ==================================
# Sanat stili aynı (pastel renk, kalem kontur, kâğıt); ağaçların FORMU gerçekçi:
#   • gövde hafif eğri, kökte genişler; ana dallar gövdeden ayrılıp taça girer, ince dallar her yaprak kümesine uzanır
#     (kışın tam dal iskeleti kalır);
#   • taç tek top değil: dallara oturan 12–30 düzensiz, kabarık yaprak kümesi; kümenin üstü açık sarımsı, yanı orta,
#     gölge yanı mavimsi, altı koyu ton (aynı ağaçta dört ton: roller Y, y, a, m), üstünde birkaç yaprak lekesi;
#   • kontur yalnız büyük dış kümelerin ve gövdenin ters kabuğunda (Pastel_Kabuk_*); yaprak ve gövde yüzeyleri "iz"
#     malzemelidir (Pastel_Yaprak_Dok_Iz_*, Pastel_Govde_Iz_*): iç küme sınırlarına kalem çizgisi çekilmez;
#   • köşeler kaynaklıdır (g.vn): Unity'de yumuşak gölgelenir (düz yüzlü low-poly görünüm yok);
#   • yaprak döken türlerin yaprakları "Pastel_Yaprak_Dok_…" adlıdır: oyunda kış gelince gölgelendirici bunları kırpar
#     (_PastelKis), dallardaki kar şeritleri (Pastel_DalKar_…) yalnız o zaman görünür. Önizlemede kış = yaprak rengi 7.
#   • üç ayrıntı düzeyi: yakın (≤ ~1500 üçgen), hafif (≤ ~250), uzak (≤ 40; JSON "uzaklar").
# Malzeme adları mevsim / kar koduyla uyumlu: etiket hâlâ "Yaprak" (City3D.SehirMalzemesi adın ikinci parçasına bakar).

YD = ROL("Yaprak_Dok_Hisir_Iz", "Y", "#8fbf7a")          # yaprak döken: orta ton
YD_KOYU = ROL("Yaprak_Dok_Hisir_Iz", "y", "#7aa868")     # küme altı
YD_ACIK = ROL("Yaprak_Dok_Hisir_Iz", "a", "#b4d283")     # ışık alan üst (sarımsı)
YD_MAVI = ROL("Yaprak_Dok_Hisir_Iz", "m", "#6f9f84")     # gölge yanı (mavimsi)
KABUK_DOK = ROL("Kabuk_Dok_Hisir", "k", "#3e4a3a")       # yaprak döken tacın dış hattı (kışın gizlenir)
YS = ROL("Yaprak_Hisir_Iz", "Y", "#8fbf7a")              # her dem yeşil çalı (şimşir, lavanta): kışın da durur
YS_KOYU = ROL("Yaprak_Hisir_Iz", "y", "#7aa868")
YS_ACIK = ROL("Yaprak_Hisir_Iz", "a", "#b4d283")
YS_MAVI = ROL("Yaprak_Hisir_Iz", "m", "#6f9f84")
IGNE = [PM("Igne_Hisir_Iz", h) for h in ("#6f9c7c", "#5c8a72", "#86ad82", "#557f73")]     # iğne yapraklı: orta, koyu, açık, mavimsi
KABUK_IGNE = PM("Kabuk_Hisir", "#3d4f48")
KABUK_GOVDE = PM("Kabuk_Salin", "#5b4a44")
DAL_KAR = PM("DalKar_Salin_Iz", "#f4f6fa")
GOVDE_TON = {"kahve": ("#8a6a55", "#74574a"), "koyu": ("#77605a", "#614d4a"), "cinar": ("#b9b39c", "#a3977f"), "hus": ("#f1ede2", "#3f3d42"),
             "gri": ("#8f8a84", "#77716c")}
YD_DERIN = ROL("Yaprak_Dok_Hisir_Iz", "g", "#557f62")   # taç içi (v9): sürgünlerin altındaki dolu kütle
YS_DERIN = ROL("Yaprak_Hisir_Iz", "g", "#557f62")
IGNE.append(PM("Igne_Hisir_Iz", "#46695f"))              # iğne yapraklının derin gölgesi
GOVDE_TON["cam"] = ("#b9805f", "#96644c")                # sarıçamın kızıl kabuğu
GOVDE_TON["kiraz"] = ("#7d5a52", "#5f4340")
TON_DOK = (YD, YD_KOYU, YD_ACIK, YD_MAVI, YD_DERIN)
TON_SABIT = (YS, YS_KOYU, YS_ACIK, YS_MAVI, YS_DERIN)
TON_IGNE = (IGNE[0], IGNE[1], IGNE[2], IGNE[3], IGNE[4])
IGNE_KALEM = PM("Igne_Hisir_Iz", "#3d4f48")
# süs kirazı: pembe çiçek bulutu (sabit renk; oyunda mevsim boyaması sonbaharda turuncuya çeker, kışın dökülür)
TON_KIRAZ = tuple(PM("Yaprak_Dok_Hisir_Iz", h) for h in ("#f3bccb", "#e9a3b8", "#fbdde3", "#dc9ab8", "#c9809c"))
KIRAZ_KALEM = PM("Yaprak_Dok_Hisir_Iz", "#8a5a6c")


def _govde_mat(ton, koyu_mu=False):
    return PM("Govde_Salin_Iz", GOVDE_TON[ton][1 if koyu_mu else 0])


_OKTA = None


def _okta(detay):
    """Birim küre ağı: 0 → sekizyüzlü (8 üçgen), 1 → bir kez bölünmüş (32), 2 → iki kez (128)."""
    global _OKTA
    if _OKTA is None:
        _OKTA = {}
        v = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        _OKTA[0] = (list(v), list(f))
        for d in (1, 2):
            v = list(v)
            kenar = {}

            def orta(i, j):
                k = (min(i, j), max(i, j))
                if k not in kenar:
                    kenar[k] = len(v)
                    v.append(B.norm(B.mul(B.add(v[i], v[j]), 0.5)))
                return kenar[k]
            f2 = []
            for a, b, c in f:
                ab, bc, ca = orta(a, b), orta(b, c), orta(c, a)
                f2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
            f = f2
            _OKTA[d] = (list(v), list(f))
    return _OKTA[detay]


def _kume(g, c, rx, ry, rz, rnd, tonlar, detay=1, kabuk=None, puruz=0.2, leke=2, alt=0.62, ana=0):
    """Yaprak kümesi: kabarık, düzensiz küre (alt yarısı basık), köşeleri kaynaklı (yumuşak gölgelenir). Küme tek ana
    tondadır (ana: tonlar sırası), altı koyu ton. leke: yüzeyin hemen üstünde küçük yaprak lekeleri (kalem darbesi gibi;
    ana tondan açık / koyu). kabuk: verilirse biraz büyük ters kopya (dış hat çizgisi)."""
    v, f = _okta(detay)
    faz = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for p in v:
        k = 1.0 + rnd.uniform(-puruz, puruz) + 0.13 * math.sin(3.1 * p[0] + faz[0]) * math.cos(2.7 * p[1] + faz[1]) + 0.08 * math.sin(4.3 * p[2] + faz[2])
        z = p[2] * (alt if p[2] < 0 else 1.0)
        pts.append((c[0] + p[0] * rx * k, c[1] + p[1] * ry * k, c[2] + z * rz * k))
    g.sid += 1
    ust = []
    for a, b, d in f:
        P = [pts[a], pts[b], pts[d]]
        n = B.norm(B.newell(P))
        g.yuz(P, tonlar[1] if n[2] < -0.35 else tonlar[ana])
        if n[2] > -0.1:
            ust.append((P, n))
    acik, koyu_t = (tonlar[2] if ana != 2 else tonlar[0]), (tonlar[3] if ana != 3 else tonlar[1])
    for i in range(leke if ust else 0):                        # yaprak lekeleri: küçük üçgenler, yüzeyin 2,5 cm üstünde
        P, n = ust[rnd.randrange(len(ust))]
        w0, w1 = rnd.uniform(0.15, 0.6), rnd.uniform(0.15, 0.4)
        o = tuple(P[0][q] * (1 - w0 - w1) + P[1][q] * w0 + P[2][q] * w1 for q in range(3))
        u = B.norm(B.sub(P[1 + i % 2], P[0]))
        w = B.cross(n, u)
        s = rnd.uniform(0.09, 0.16)
        q0 = B.add(o, B.mul(n, 0.025))
        q1 = B.add(B.add(q0, B.mul(u, s * 1.6)), B.mul(w, s * 0.3))
        q2 = B.add(B.add(q0, B.mul(u, s * 0.6)), B.mul(w, s * 0.9))
        g.yuz([q0, q1, q2], acik if (n[2] > 0.3) == (i % 3 != 0) else koyu_t)
    if kabuk:
        t = 0.028
        for a, b, d in f:
            P = [pts[d], pts[b], pts[a]]
            g.yuz([(c[0] + (p[0] - c[0]) * (1 + t / max(rx, 0.2)), c[1] + (p[1] - c[1]) * (1 + t / max(ry, 0.2)), c[2] + (p[2] - c[2]) * (1 + t / max(rz, 0.2))) for p in P], kabuk)
    g.sid += 1


def _filiz(g, c, boy, rnd, mat, n=3):
    """Küme merkezinden yukarı / dışa açılan ince filiz dalları (iki yüzlü, sivrilen şerit): kışın ince dal dokusu."""
    g.sid += 1
    for i in range(n):
        a, e = rnd.uniform(0, 6.28), rnd.uniform(0.35, 1.25)
        L = boy * rnd.uniform(0.7, 1.15)
        d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
        te = (-math.sin(a) * 0.022, math.cos(a) * 0.022, 0.0)
        orta = B.add(B.add(c, B.mul(d, L * 0.55)), (0, 0, L * 0.08))
        uc = B.add(c, B.mul(d, L))
        for pts in ([B.sub(c, te), B.add(c, te), B.add(orta, B.mul(te, 0.6)), B.sub(orta, B.mul(te, 0.6))], [B.sub(orta, B.mul(te, 0.6)), B.add(orta, B.mul(te, 0.6)), uc]):
            g.yuz(pts, mat)
            g.yuz(pts[::-1], mat)
        if i == 0:
            yan = B.add(orta, (math.cos(a + 1.1) * L * 0.4, math.sin(a + 1.1) * L * 0.4, L * 0.3))      # yan filiz
            pts = [B.sub(orta, B.mul(te, 0.5)), B.add(orta, B.mul(te, 0.5)), yan]
            g.yuz(pts, mat)
            g.yuz(pts[::-1], mat)
    g.sid += 1


def _boru(g, yol, yaricap, kenar, mat, kapak=False, faz=0.0, kabuk=None, mat2=None, rnd=None):
    """Yol boyunca (nokta listesi) halka halka boru. yaricap: her nokta için sayı ya da (kenar uzunluğunda) liste.
    Son yarıçap 0,02'den küçükse uç sivrilir. kabuk: ters kopya (dış hat). mat2 + rnd: bazı yüzler ikinci tonda."""
    halkalar = []
    n = len(yol)
    for i, p in enumerate(yol):
        d = B.norm(B.sub(yol[min(i + 1, n - 1)], yol[max(i - 1, 0)]))
        # halka çerçevesi yol boyunca TUTARLI (v9): eskiden dik ve eğik halkalar ayrı eksen kullanıyor, eğri gövdede
        # halkalar birbirine göre dönüp gövdeyi boğumlu / kırık gösteriyordu
        ref = (1, 0, 0) if abs(d[0]) < 0.8 else (0, 1, 0)
        a = B.norm(B.sub(ref, B.mul(d, B.dot(ref, d))))
        b = B.cross(d, a)
        r = yaricap[i]
        h = []
        for k in range(kenar):
            t = 2 * math.pi * k / kenar + faz
            rk = r[k] if isinstance(r, (list, tuple)) else r
            h.append(B.add(p, B.add(B.mul(a, math.cos(t) * rk), B.mul(b, math.sin(t) * rk))))
        halkalar.append(h)
    g.sid += 1
    for i in range(n - 1):
        for k in range(kenar):
            j = (k + 1) % kenar
            m = mat2 if (mat2 and rnd and rnd.random() < 0.3) else mat
            g.yuz([halkalar[i][k], halkalar[i][j], halkalar[i + 1][j], halkalar[i + 1][k]], m)
    if kapak:
        g.yuz(halkalar[-1], mat)
    if kabuk:
        t = 0.045
        for i in range(n - 1):
            for k in range(kenar):
                j = (k + 1) % kenar
                q = []
                for (hi, kk) in ((i + 1, k), (i + 1, j), (i, j), (i, k)):
                    p, o = halkalar[hi][kk], yol[hi]
                    d = B.sub(p, o)
                    L = math.sqrt(B.dot(d, d)) or 1.0
                    q.append(B.add(p, B.mul(d, t / L)))
                g.yuz(q, kabuk)
    g.sid += 1


def _egri(p0, p1, rnd, sapma=0.12, sark=0.0, n=3):
    """p0 → p1 arası hafif eğri yol (n nokta): ortası rastgele yana kayar; sark > 0 ise uç aşağı sarkar, < 0 yukarı kıvrılır."""
    d = B.sub(p1, p0)
    L = math.sqrt(B.dot(d, d))
    yol = []
    kay = (rnd.uniform(-sapma, sapma) * L, rnd.uniform(-sapma, sapma) * L, rnd.uniform(0.0, sapma) * L)
    for i in range(n):
        t = i / float(n - 1)
        w = math.sin(math.pi * t)
        yol.append((p0[0] + d[0] * t + kay[0] * w, p0[1] + d[1] * t + kay[1] * w, p0[2] + d[2] * t + kay[2] * w - sark * L * t * t + sark * L * t))
    yol[-1] = p1
    return yol


# Tür tablosu. govde: (boy, yarıçap, ton) · tac: (merkezin gövde tepesinden yüksekliği, rx, ry, rz) · kume: (sayı, yarıçap alt, üst)
# sark: dal uçları sarkar (söğüt, huş) · bosluk: 0…1 kümeler arası boşluk (seyrek taç) · alt_dal: en alt dalın gövdedeki yeri (0…1)
AGAC_TUR = {
    "cinar":   dict(ad="Londra çınarı (benekli gövde, geniş yayvan taç)", govde=(3.5, 0.2, "cinar"), tac=(1.5, 2.35, 2.3, 1.55), kume=(20, 0.72, 1.0), sark=0.0, bosluk=0.25, alt_dal=0.72, lob=4),
    "mese":    dict(ad="Meşe (kalın gövde, düzensiz geniş taç)", govde=(2.3, 0.3, "koyu"), tac=(1.5, 2.6, 2.45, 1.7), kume=(22, 0.72, 1.05), sark=0.0, bosluk=0.3, alt_dal=0.6, lob=5),
    "ihlamur": dict(ad="Ihlamur (uzun oval taç)", govde=(2.3, 0.19, "kahve"), tac=(2.3, 1.55, 1.5, 2.45), kume=(20, 0.6, 0.85), sark=0.0, bosluk=0.15, alt_dal=0.8),
    "hus":     dict(ad="Huş (beyaz ince gövde, seyrek sarkık taç)", govde=(3.2, 0.11, "hus"), tac=(1.3, 1.25, 1.2, 1.9), kume=(13, 0.42, 0.62), sark=0.35, bosluk=0.6, alt_dal=0.6),
    "kavak":   dict(ad="Kavak (dar, uzun)", govde=(1.1, 0.17, "gri"), tac=(3.1, 0.8, 0.78, 3.2), kume=(17, 0.5, 0.68), sark=-0.2, bosluk=0.1, alt_dal=0.9),
    "kestane": dict(ad="At kestanesi (yuvarlak, yoğun taç)", govde=(2.4, 0.25, "kahve"), tac=(1.75, 2.05, 2.0, 1.85), kume=(22, 0.72, 0.98), sark=0.0, bosluk=0.08, alt_dal=0.75),
    "sogut":   dict(ad="Söğüt (sarkık)", govde=(2.3, 0.27, "koyu"), tac=(1.1, 2.2, 2.15, 1.3), kume=(15, 0.62, 0.85), sark=0.3, bosluk=0.3, alt_dal=0.7),
    "meyve":   dict(ad="Elma ağacı (kırmızı meyveli)", govde=(1.5, 0.15, "kahve"), tac=(0.95, 1.45, 1.4, 1.0), kume=(13, 0.5, 0.7), sark=0.0, bosluk=0.3, alt_dal=0.65, lob=3),
    "akcaagac": dict(ad="Akçaağaç (geniş, katlı taç)", govde=(2.5, 0.2, "gri"), tac=(1.7, 2.15, 2.1, 1.9), kume=(20, 0.68, 0.92), sark=0.0, bosluk=0.2, alt_dal=0.7, lob=4),
    "kiraz":   dict(ad="Süs kirazı (pembe çiçek bulutu, yayvan)", govde=(1.7, 0.13, "kiraz"), tac=(1.0, 1.8, 1.75, 1.05), kume=(15, 0.5, 0.7), sark=-0.1, bosluk=0.25, alt_dal=0.6, lob=3),
    "saricam": dict(ad="Sarıçam (kızıl çıplak gövde, tepede yassı iğne bulutları)", govde=(4.6, 0.19, "cam"), tac=(0.9, 1.9, 1.8, 0.85), kume=(9, 0.6, 0.85), sark=-0.25, bosluk=0.5, alt_dal=0.78, lob=3),
    "porsuk":  dict(ad="Porsuk / servi (koyu, sütun biçimli, her dem yeşil)", govde=(0.5, 0.15, "koyu"), tac=(2.7, 0.78, 0.76, 2.75), kume=(15, 0.5, 0.66), sark=-0.3, bosluk=0.0, alt_dal=0.9),
    "genc":    dict(ad="Genç sokak ağacı (koruma kafesli)", govde=(2.1, 0.06, "kahve"), tac=(0.85, 0.8, 0.78, 1.0), kume=(9, 0.36, 0.5), sark=0.0, bosluk=0.3, alt_dal=0.85),
}


def _iskelet(tur, tohum, yas=1.0):
    """Ağacın iskeleti (türe ve tohuma göre, ayrıntı düzeyinden bağımsız: üç düzey aynı ağacı çizer).
    Dönen: gövde yolu, gövde yarıçapları, kümeler [(merkez, yarıçap, dış mı)], dallar [(yol, r0, r1, derinlik)]."""
    T = AGAC_TUR[tur]
    rnd = random.Random(tohum * 7919 + sum(ord(ch) for ch in tur))
    boy, r, ton = T["govde"]
    boy *= rnd.uniform(0.92, 1.1)
    if yas != 1.0:
        # v9 · yaş: genç ağaç ince gövdeli, dar ve seyrek taçlı; yaşlı ağaç kalın gövdeli, geniş ve gür
        T = dict(T)
        r *= yas ** 1.4
        dz0, a0, b0, c0 = T["tac"]
        T["tac"] = (dz0 * yas ** 0.5, a0 * yas ** 0.85, b0 * yas ** 0.85, c0 * yas ** 0.6)
        n0, k00, k10 = T["kume"]
        T["kume"] = (max(6, int(round(n0 * yas ** 1.3))), k00 * yas ** 0.25, k10 * yas ** 0.25)
    egx, egy = rnd.uniform(-0.22, 0.22) * min(1.0, r / 0.2), rnd.uniform(-0.18, 0.18) * min(1.0, r / 0.2)
    govde = [(0.0, 0.0, 0.0), (egx * 0.1, egy * 0.1, min(0.5, boy * 0.2)), (egx * 0.5, egy * 0.5, boy * 0.42), (egx * 0.2, egy * 0.9, boy * 0.75), (egx * 0.6, egy * 0.5, boy)]
    tepe = govde[-1]
    dz, rx, ry, rz = T["tac"]
    k = rnd.uniform(0.92, 1.08)
    rx, ry, rz = rx * k, ry * k * rnd.uniform(0.93, 1.07), rz * rnd.uniform(0.93, 1.07)
    mrk = (tepe[0] + rnd.uniform(-0.15, 0.15), tepe[1] + rnd.uniform(-0.15, 0.15), boy + dz)
    n, k0, k1 = T["kume"]
    kumeler = []
    alt_sinir = boy * T["alt_dal"]
    # v9 · ana dal öbekleri (lob): taç tek bir top değil, birkaç ana dalın ucundaki yaprak kütleleri (aralarında girinti,
    # her varyantta başka yerde): aynı türün ağaçları birbirinin kopyası gibi durmaz
    lob = T.get("lob", 0)
    loblar = []
    if lob:
        a0 = rnd.uniform(0, 6.283)
        for j in range(lob):
            la = a0 + j * 6.283 / lob + rnd.uniform(-0.45, 0.45)
            lz = rnd.uniform(-0.5, 0.5) if j else 0.8                      # ilki tepe öbeği
            lr = math.sqrt(max(0.0, 1 - lz * lz)) * rnd.uniform(0.5, 0.72)
            loblar.append((math.cos(la) * lr, math.sin(la) * lr, lz * 0.72, rnd.uniform(0.34, 0.5)))
    for i in range(n):
        # altın açı sarmalı: taç elipsoidinin kabuğuna yakın, düzensiz
        f = (i + 0.5) / n
        zz = 1 - 1.75 * f                                        # 1 (tepe) … −0.75 (alt): tacın dibi açık kalır
        aci = i * 2.39996 + rnd.uniform(-0.35, 0.35)
        rr = math.sqrt(max(0.0, 1 - zz * zz))
        kat = rnd.uniform(0.6, 0.86) if i % 4 else rnd.uniform(0.2, 0.4)       # dörtte biri içeride: taç dolu, ama boşluklu
        c = (mrk[0] + math.cos(aci) * rr * rx * kat, mrk[1] + math.sin(aci) * rr * ry * kat, max(alt_sinir + 0.3, mrk[2] + zz * rz * kat))
        if lob:
            lx, ly, lz, lyr = loblar[i % lob]
            ic = i < lob                                             # her öbeğin ilk kümesi merkezinde (içeride, koyu)
            u = 0.0 if ic else rnd.uniform(0.55, 1.0) ** 0.6
            a2, e2 = rnd.uniform(0, 6.283), rnd.uniform(-0.6, 1.2)
            dx, dy, dz2 = math.cos(a2) * math.cos(e2), math.sin(a2) * math.cos(e2), math.sin(e2)
            c = (mrk[0] + (lx + dx * lyr * u) * rx, mrk[1] + (ly + dy * lyr * u) * ry, max(alt_sinir + 0.3, mrk[2] + (lz + dz2 * lyr * u * 0.8) * rz))
            kat = 0.3 if ic else 0.75
        kr = rnd.uniform(k0, k1) * (0.92 - 0.3 * T["bosluk"]) * (1.1 if kat > 0.5 else 0.95)
        kumeler.append((c, kr, kat > 0.5))
    # dallar: her küme merkezi, gövdeye daha yakın bağlanmış en yakın düğüme bağlanır (ağaç gibi dallanır)
    dugum = [(govde[3], 0), (tepe, 0)]
    dallar = []
    sira = sorted(range(n), key=lambda i: B.dot(B.sub(kumeler[i][0], tepe), B.sub(kumeler[i][0], tepe)))
    for i in sira:
        c = kumeler[i][0]
        en, eu = None, 1e9
        for p, der in dugum:
            d = B.sub(c, p)
            u = math.sqrt(B.dot(d, d)) * (1.0 + 0.25 * der)
            if u < eu and c[2] >= p[2] - 0.6:
                en, eu = (p, der), u
        if en is None:
            en = (tepe, 0)
        p, der = en
        der += 1
        r0 = r * (0.56 if der == 1 else 0.32 if der == 2 else 0.2)
        yol = _egri(p, c, rnd, 0.1, (T["sark"] if der > 1 else T["sark"] * 0.4) or -0.12)
        dallar.append((yol, max(0.03, r0), max(0.016, r0 * 0.42), der))
        dugum.append((c, der))
        dugum.append((yol[1], der))
    rg = [[r * (1.6 + 0.42 * math.sin(3 * (2 * math.pi * q / 8) + tohum)) for q in range(8)], r * 1.16, r, r * 0.84, r * 0.6]
    return dict(govde=govde, rg=rg, kumeler=kumeler, dallar=dallar, mrk=mrk, r3=(rx, ry, rz), ton=ton, boy=boy, r=r, rnd=rnd, T=T)


def _kabuk_izi(g, S, tur, rnd):
    """Kabuk dokusu: gövdede kısa düşey kalem taramaları; çınarda benekler, huşta siyah yatay izler."""
    govde, r, ton = S["govde"], S["r"], S["ton"]
    koyu_m = _govde_mat(ton, True)

    def nokta(t, aci, tasma=0.012):
        # gövde yolunda t (0…1) konumu + açıdaki yüzey noktası
        f = 1 + t * (len(govde) - 2)
        i = min(int(f), len(govde) - 2)
        u = f - i
        p = tuple(govde[i][k] + (govde[i + 1][k] - govde[i][k]) * u for k in range(3))
        rr = (r * 1.12 if i < 2 else r * 0.95) + tasma
        return (p[0] + math.cos(aci) * rr, p[1] + math.sin(aci) * rr, p[2]), (math.cos(aci), math.sin(aci), 0.0)
    if tur == "cinar":
        benek = (PM("Govde_Salin_Iz", "#ddd7bd"), PM("Govde_Salin_Iz", "#8f9a7a"), PM("Govde_Salin_Iz", "#a18a74"))
        for i in range(10):
            aci, t = rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.95)
            p, n = nokta(t, aci)
            te = (-n[1], n[0], 0)
            w, h = rnd.uniform(0.06, 0.1), rnd.uniform(0.14, 0.3)
            levha(g, [B.add(p, B.mul(te, -w)), B.add(B.add(p, B.mul(te, w * 0.8)), (0, 0, 0.04)), B.add(B.add(p, B.mul(te, w)), (0, 0, h)), B.add(B.add(p, B.mul(te, -w * 0.7)), (0, 0, h * 0.85))], benek[i % 3])
    elif tur == "hus":
        for i in range(9):
            aci, t = rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.98)
            p, n = nokta(t, aci)
            te = (-n[1], n[0], 0)
            w = rnd.uniform(0.04, 0.08)
            levha(g, [B.add(p, B.mul(te, -w)), B.add(p, B.mul(te, w)), B.add(B.add(p, B.mul(te, w * 0.7)), (0, 0, 0.035)), B.add(B.add(p, B.mul(te, -w * 0.8)), (0, 0, 0.03))], koyu_m)
    else:
        for i in range(8):
            aci, t = rnd.uniform(0, 6.28), rnd.uniform(0.02, 0.85)
            p, n = nokta(t, aci)
            te = (-n[1], n[0], 0)
            h = rnd.uniform(0.18, 0.4)
            levha(g, [B.add(p, B.mul(te, -0.012)), B.add(p, B.mul(te, 0.012)), B.add(B.add(p, B.mul(te, 0.012)), (0, 0, h)), B.add(B.add(p, B.mul(te, -0.012)), (0, 0, h))], koyu_m)


YD_KALEM = ROL("Yaprak_Dok_Hisir_Iz", "k", "#3e4a3a")      # yaprağın kalem kenarı (yaprak renginin koyusu; kışın kırpılır)
YS_KALEM = ROL("Yaprak_Hisir_Iz", "k", "#3e4a3a")

# Yaprak biçimleri (v8): (t, w) çiftleri; t = 0 sap … 1 uç, w = yarım genişlik (boya oranla). Ayna simetrik çizilir.
YAPRAK_BICIM = {
    "oval":  [(0.0, 0.0), (0.32, 0.3), (0.68, 0.17), (1.0, 0.0)],                                  # kestane, meyve, genç
    "lob":   [(0.0, 0.0), (0.42, 0.5), (0.56, 0.2), (1.0, 0.0)],                                    # çınar (loblu)
    "mese":  [(0.0, 0.0), (0.3, 0.3), (0.5, 0.14), (0.72, 0.26), (1.0, 0.0)],
    "kalp":  [(0.0, 0.0), (0.14, 0.4), (0.6, 0.24), (1.0, 0.0)],                                   # ıhlamur
    "kucuk": [(0.0, 0.0), (0.35, 0.4), (1.0, 0.0)],                                                # huş
    "ince":  [(0.0, 0.0), (0.4, 0.15), (1.0, 0.0)],                                                # kavak, söğüt
}
# tür → (biçim, yaprak boyu m, sayı çarpanı, sarkma 0…1)
YAPRAK_TUR = {"cinar": ("lob", 0.34, 1.0, 0.0), "mese": ("mese", 0.3, 1.0, 0.0), "ihlamur": ("kalp", 0.28, 1.1, 0.05),
              "hus": ("kucuk", 0.2, 1.15, 0.45), "kavak": ("ince", 0.26, 1.05, 0.0), "kestane": ("oval", 0.32, 1.05, 0.05),
              "sogut": ("ince", 0.36, 1.0, 0.85), "meyve": ("oval", 0.24, 1.0, 0.05), "genc": ("oval", 0.22, 1.0, 0.0),
              "akcaagac": ("lob", 0.32, 1.0, 0.05), "kiraz": ("kucuk", 0.2, 1.25, 0.1), "saricam": ("ince", 0.3, 1.0, -0.5), "porsuk": ("ince", 0.22, 1.15, -0.35)}
GUNES = B.norm((0.45, -0.55, 0.75))     # önizlemenin ve oyunun ana ışığına yakın: yaprak tonu bu yöne göre seçilir


def _yaprak_ciz(g, p, nl, t, boy, bicim, mat, kalem=None):
    """Tek yaprak: p sap noktası, nl yaprak yüzünün normali (dışa), t yaprak ekseni (sap → uç; nl'ye dik).
    kalem: verilirse yaprağın 1-2 cm arkasında biraz büyük koyu kopya (kalem kenarı gibi okunur)."""
    w = B.norm(B.cross(nl, t))
    P = bicim
    sag = [B.add(B.add(p, B.mul(t, a * boy)), B.mul(w, b * boy)) for a, b in P]
    sol = [B.add(B.add(p, B.mul(t, a * boy)), B.mul(w, -b * boy)) for a, b in P[1:-1]]
    pts = sag + sol[::-1]
    if B.dot(B.newell(pts), nl) < 0:
        pts = [pts[0]] + pts[:0:-1]             # sap noktası başta kalır (içbükey biçimde yelpaze üçgenleme bozulmasın)
    g.yuz(pts, mat)
    if kalem:
        geri = B.mul(nl, -0.025)
        k = 1.25
        # dört köşeli koyu baklava: sap, sağ en geniş, uç, sol en geniş
        en = max(P, key=lambda q: q[1])
        q0 = B.add(B.add(p, B.mul(t, -0.05 * boy)), geri)
        q1 = B.add(B.add(B.add(p, B.mul(t, en[0] * boy)), B.mul(w, en[1] * boy * k + 0.012)), geri)
        q2 = B.add(B.add(p, B.mul(t, boy * 1.07)), geri)
        q3 = B.add(B.add(B.add(p, B.mul(t, en[0] * boy)), B.mul(w, -en[1] * boy * k - 0.012)), geri)
        kp = [q0, q1, q2, q3]
        if B.dot(B.newell(kp), nl) < 0:
            kp = kp[::-1]
        g.yuz(kp, kalem)


def _surgun(g, p, nl, t, boy, bicim, mat, kalem=None, rnd=None, mat2=None):
    """v9 yaprak sürgünü: aynı saptan çıkan üç yaprak (ortadaki uzun, yanlar ±40° açık), tek düzlemde: taç tek tek
    konfeti yapraklar yerine düzenli yaprak demetleriyle kaplanır (pul pul, üst üste binen boya darbeleri gibi okunur).
    mat2: yan yapraklardan biri bu tonda (demet içinde ton oynaması). kalem: demetin arkasında koyu, biraz büyük uçurtma."""
    w = B.norm(B.cross(nl, t))
    ac = 0.72 + (rnd.uniform(-0.15, 0.15) if rnd else 0.0)
    for k, (aci, oran) in enumerate(((0.0, 1.0), (ac, 0.8), (-ac, 0.8))):
        ca, sa = math.cos(aci), math.sin(aci)
        tt = B.add(B.mul(t, ca), B.mul(w, sa))
        ww = B.add(B.mul(w, ca), B.mul(t, -sa))
        L = boy * oran
        sag = [B.add(B.add(p, B.mul(tt, a * L)), B.mul(ww, b * L)) for a, b in bicim]
        sol = [B.add(B.add(p, B.mul(tt, a * L)), B.mul(ww, -b * L)) for a, b in bicim[1:-1]]
        pts = sag + sol[::-1]
        if B.dot(B.newell(pts), nl) < 0:
            pts = [pts[0]] + pts[:0:-1]         # sap noktası başta kalır: yelpaze üçgenleme loblu (içbükey) yaprakta ters üçgen vermesin
        g.yuz(pts, mat2 if (mat2 and k == 1) else mat)
    if kalem:
        geri = B.mul(nl, -0.03)
        q0 = B.add(B.add(p, B.mul(t, -0.08 * boy)), geri)
        q1 = B.add(B.add(B.add(p, B.mul(t, 0.5 * boy)), B.mul(w, 0.78 * boy)), geri)
        q2 = B.add(B.add(p, B.mul(t, boy * 1.1)), geri)
        q3 = B.add(B.add(B.add(p, B.mul(t, 0.5 * boy)), B.mul(w, -0.78 * boy)), geri)
        kp = [q0, q1, q2, q3]
        if B.dot(B.newell(kp), nl) < 0:
            kp = kp[::-1]
        g.yuz(kp, kalem)


# sürgünde kullanılan sade yaprak biçimleri (köşe sayısı az: taçta yüzlerce sürgün var)
SURGUN_BICIM = {
    "oval":  [(0.0, 0.0), (0.42, 0.3), (1.0, 0.0)],
    "lob":   [(0.0, 0.0), (0.38, 0.46), (0.6, 0.2), (1.0, 0.0)],
    "mese":  [(0.0, 0.0), (0.3, 0.32), (0.55, 0.2), (1.0, 0.0)],
    "kalp":  [(0.0, 0.0), (0.2, 0.42), (1.0, 0.0)],
    "kucuk": [(0.0, 0.0), (0.4, 0.4), (1.0, 0.0)],
    "ince":  [(0.0, 0.0), (0.4, 0.17), (1.0, 0.0)],
}


def _yaprak_kumesi(g, c, rx, ry, rz, rnd, tonlar, kalem, tur, n, olcek=1.0, mrk=None, alt=0.62, ic_sinir=0.58, kalem_oran=1.0, surgun=False):
    """Kümenin yüzeyine n tek tek yaprak dağıtır (v8: "yaprak yaprak"). Yapraklar dışa ve biraz yukarı bakar, ekseni
    dışa / aşağı sarkar; tonu güneşe bakışa göre: ışık yanı açık sarımsı (a), orta (Y), gölge yanı mavimsi (m),
    altı koyu (y). Biraz içeride kalanlar koyu: taç derinlikli okunur."""
    bicim_ad, boy0, _, sark = YAPRAK_TUR.get(tur, YAPRAK_TUR["kestane"])
    bicim = YAPRAK_BICIM[bicim_ad]
    g.sid += 1
    for i in range(n):
        # yüzeyde düzgün dağılım (alt yarı seyrek)
        while True:
            z = rnd.uniform(-1.0, 1.0)
            if z >= -0.15 or rnd.random() < 0.55:
                break
        a = rnd.uniform(0, 6.283)
        s = math.sqrt(max(0.0, 1 - z * z))
        d = (s * math.cos(a), s * math.sin(a), z)
        u = 1.06 - (1.06 - ic_sinir) * rnd.random() ** 1.6      # katmanlı: çoğu dışta, bir kısmı derinde
        p = (c[0] + d[0] * rx * u, c[1] + d[1] * ry * u, c[2] + d[2] * rz * u * (alt if z < 0 else 1.0))
        nrm = B.norm((d[0] / max(rx, 0.1), d[1] / max(ry, 0.1), d[2] / max(rz, 0.1)))
        # taç ölçeğindeki normal (mrk'ten dışa): ton bunun güneşe bakışıyla seçilir
        tn = B.norm(B.sub(p, mrk)) if mrk else nrm
        isik = B.dot(B.norm(B.add(B.mul(tn, 0.7), B.mul(nrm, 0.3))), GUNES)
        r = rnd.uniform(-0.28, 0.28)
        derin = (1.06 - u) / max(0.05, 1.06 - ic_sinir)          # 0 dış … 1 en iç
        isik -= derin * 0.7
        if derin > 0.6 or (tn[2] < -0.5 and rnd.random() < 0.6):
            mat = tonlar[1]
        elif isik + r > (0.5 if surgun else 0.62):
            mat = tonlar[2]
        elif isik + r < 0.12:
            mat = tonlar[3]
        else:
            mat = tonlar[0]
        rast = B.norm((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        nl = B.norm(B.add(B.add(B.mul(nrm, 0.9), B.mul(rast, 0.35)), (0, 0, 0.25)))
        eks = B.add(B.add(B.mul(nrm, 0.6), (0, 0, -0.35 - 1.6 * sark)), B.mul(rast, 0.6))
        eks = B.sub(eks, B.mul(nl, B.dot(eks, nl)))
        if B.dot(eks, eks) < 1e-6:
            eks = B.cross(nl, (1, 0, 0))
        t = B.norm(eks)
        boy = boy0 * olcek * rnd.uniform(0.8, 1.2)
        kal = kalem if (derin < 0.2 and (kalem_oran >= 1.0 or rnd.random() < kalem_oran)) else None
        if surgun:
            yan = tonlar[2] if mat == tonlar[0] and rnd.random() < 0.4 else tonlar[0] if mat == tonlar[3] and rnd.random() < 0.4 else None
            _surgun(g, B.sub(p, B.mul(t, boy * 0.3)), nl, t, boy, SURGUN_BICIM[bicim_ad], mat, kal, rnd, yan)
        else:
            _yaprak_ciz(g, B.sub(p, B.mul(t, boy * 0.35)), nl, t, boy, bicim, mat, kal)
    g.sid += 1


def _sogut_sarkit(g, c, kr, rnd, tonlar, kalem, n_serit, olcek=1.0):
    """Söğüdün sarkan yaprak perdeleri: dış kümeden yere inen ince dalcık boyunca dizili ince uzun yapraklar."""
    bicim = YAPRAK_BICIM["ince"]
    for j in range(n_serit):
        a = rnd.uniform(0, 6.283)
        x, y = c[0] + math.cos(a) * kr * 0.85, c[1] + math.sin(a) * kr * 0.85
        L = rnd.uniform(1.0, 2.1)
        ust = (x, y, c[2] - kr * 0.1)
        dis = (math.cos(a), math.sin(a), 0.0)
        adim = 0.16 * olcek
        k = int(L / adim)
        for q in range(k):
            f = q / float(max(1, k))
            p = (ust[0] + dis[0] * 0.18 * f, ust[1] + dis[1] * 0.18 * f, ust[2] - L * f)
            yan = 1 if q % 2 else -1
            nl = B.norm((dis[0] + rnd.uniform(-0.4, 0.4), dis[1] + rnd.uniform(-0.4, 0.4), 0.15))
            w = B.cross(nl, (0, 0, 1))
            t = B.norm(B.add((0, 0, -1), B.mul(w, 0.45 * yan)))
            mat = tonlar[1] if rnd.random() < 0.25 else tonlar[2] if B.dot(nl, GUNES) > 0.3 else tonlar[0]
            _yaprak_ciz(g, p, nl, t, 0.3 * olcek * rnd.uniform(0.85, 1.15), bicim, mat, kalem)


def _kume9(g, c, rx, ry, rz, rnd, tonlar, ana, detay=1, kabuk=None, puruz=0.16, alt=0.7, isik_mrk=None):
    """v9 yaprak kütlesi: kabarık, düzensiz, kaynaklı köşeli küre. Yüz yüz tonlanır (boya darbesi gibi): güneşe bakan
    yüzler ana tonun bir açığı, alta bakanlar koyu, gölge yanı mavimsi. ana: kütlenin taçtaki yerine göre ana tonu
    (tonlar sırası: 0 orta, 1 koyu, 2 açık, 3 mavimsi). kabuk: biraz büyük ters kopya (dış hat)."""
    v, f = _okta(detay)
    faz = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for p in v:
        k = 1.0 + rnd.uniform(-puruz, puruz) + 0.14 * math.sin(3.1 * p[0] + faz[0]) * math.cos(2.7 * p[1] + faz[1]) + 0.09 * math.sin(4.3 * p[2] + faz[2])
        z = p[2] * (alt if p[2] < 0 else 1.0)
        pts.append((c[0] + p[0] * rx * k, c[1] + p[1] * ry * k, c[2] + z * rz * k))
    g.sid += 1
    for a, b, d in f:
        P = [pts[a], pts[b], pts[d]]
        n = B.norm(B.newell(P))
        isik = B.dot(n, _GUNES_UST) + rnd.uniform(-0.07, 0.07)
        if n[2] < -0.4:
            m = tonlar[1]
        elif ana == 1:
            m = tonlar[0] if isik > 0.7 else tonlar[1]
        elif ana == 2:
            m = tonlar[2] if isik > 0.25 else tonlar[0] if isik > -0.3 else tonlar[3]
        elif ana == 3:
            m = tonlar[0] if isik > 0.55 else tonlar[3] if isik > -0.45 else tonlar[1]
        else:
            m = tonlar[2] if isik > 0.72 else tonlar[0] if isik > -0.05 else tonlar[3]
        g.yuz(P, m)
    if kabuk:
        t = 0.024
        for a, b, d in f:
            P = [pts[d], pts[b], pts[a]]
            g.yuz([(c[0] + (p[0] - c[0]) * (1 + t / max(rx, 0.2)), c[1] + (p[1] - c[1]) * (1 + t / max(ry, 0.2)), c[2] + (p[2] - c[2]) * (1 + t / max(rz, 0.2))) for p in P], kabuk)
    g.sid += 1


_GUNES_UST = B.norm((0.3, -0.36, 0.88))     # kütle içi tonlama: ışık daha çok tepeden (üstü açık, yanı orta, altı koyu)


def _kume_tonu(c, mrk, dis):
    """Kütlenin taçtaki yerine göre ana tonu: içeridekiler koyu, güneş yanı / tepe açık, gölge yanı mavimsi."""
    if not dis:
        return 1
    tn = B.norm(B.sub(c, mrk))
    isik = B.dot(tn, GUNES)
    return 2 if isik > 0.42 else 3 if isik < -0.2 else 0


def _tac_yapraklari(g, S, tur, rnd, duzey, tonlar=None, kalem=None, kabuk=None):
    """v9 taç: her dal ucunda koyu, DOLU bir iç kütle (kaynaklı köşeli kabarık küre: taçın gölgesi, aralardan gök
    görünmez) + kütleyi pul pul örten yaprak sürgünleri (üçlü yaprak demetleri; ışığa göre dört ton: güneş yanı açık
    sarımsı, orta, gölge yanı mavimsi, alt ve iç koyu). Kenar çizgisi yapraklıdır; kalem dış hattı sürgünlerin bir
    kısmının arkasındaki koyu uçurtmadan gelir (kesik kesik, el çizimi gibi). v8'in tek tek yapraklı tacı seyrek ve
    dağınıktı; v7'nin çıplak küreleri balon gibiydi.
    duzey 0: ~20 kütle + ~330 sürgün (~1000 yaprak). duzey 1: sekizyüzlü kütleler (ışığa göre tonlu) + ~36 iri sürgün."""
    tonlar = tonlar or TON_DOK
    kalem = kalem if kalem is not None else YD_KALEM
    _, boy0, carp, _ = YAPRAK_TUR.get(tur, YAPRAK_TUR["kestane"])
    kumeler = S["kumeler"]
    mrk = S["mrk"]
    toplam_alan = sum(kr * kr * (1.0 if dis else 0.25) for _, kr, dis in kumeler) or 1.0
    hedef = (400 if duzey == 0 else 40) * carp * (0.75 if YAPRAK_TUR.get(tur, ('',))[0] in ('lob', 'mese') else 1.0)
    olcek = (0.46 if duzey == 0 else 0.95) / boy0                    # sürgün boyu ~0,5 m (türün yaprak boyundan bağımsız)
    olcek *= {"hus": 0.72, "kavak": 0.8, "genc": 0.75, "meyve": 0.8, "sogut": 0.85, "kiraz": 0.75, "porsuk": 0.7, "saricam": 0.9}.get(tur, 1.0)
    for c, kr, dis in kumeler:
        if duzey == 0:
            _kume9(g, c, kr * 0.9, kr * 0.9, kr * 0.78, rnd, (tonlar[4], tonlar[4], tonlar[4], tonlar[4]), 1, detay=1, puruz=0.1)
        else:
            # hafif düzeyde kütle bir ton koyu (y / g; ışık alan yüzü orta): yakın görünümün koyu içi + açık sürgün ortalamasına
            # yakın durur, düzey değişirken taç birden açılmaz
            _kume9(g, c, kr * 1.0, kr * 1.0, kr * 0.86, rnd, (tonlar[1], tonlar[4], tonlar[0], tonlar[4]), _kume_tonu(c, mrk, dis), detay=0, puruz=0.1)
        n = int(round(hedef * kr * kr * (1.0 if dis else 0.25) / toplam_alan))
        if n > 0:
            _yaprak_kumesi(g, c, kr * 0.98, kr * 0.98, kr * 0.84, rnd, tonlar, kalem if duzey == 0 else None, tur, n, olcek, mrk,
                           alt=0.7, ic_sinir=0.93, kalem_oran=0.3, surgun=True)
    if tur == "sogut":
        for c, kr, dis in kumeler:
            if dis:
                _sogut_sarkit(g, c, kr, rnd, tonlar, kalem if duzey == 0 else None, 3 if duzey == 0 else 1, olcek=1.25 if duzey == 0 else 2.2)


def _agac7(g, tur, tohum, duzey=0, yaprak=True, ek=None, tonlar=None, kalem=None, yas=1.0):
    """Gerçekçi ağaç. duzey: 0 yakın · 1 hafif (birkaç küme + gövde + ana dallar) · 2 uzak (gövde + iki küme).
    tonlar / kalem: taç malzemeleri (yoksa yaprak döken roller); yas: 0,75 genç … 1,25 yaşlı (_iskelet)."""
    S = _iskelet(tur, tohum, yas)
    tonlar = tonlar or TON_DOK
    rnd = random.Random(tohum * 31 + 5)
    gm = _govde_mat(S["ton"])
    govde, rg = S["govde"], S["rg"]
    if duzey == 2:
        _boru(g, [govde[0], govde[-1]], [S["r"] * 1.3, S["r"] * 0.8], 4, gm, kapak=False, faz=0.785)
        if yaprak:
            rx, ry, rz = S["r3"]
            _kume(g, S["mrk"], rx * 0.92, ry * 0.92, rz * 0.9, rnd, tonlar, detay=0, puruz=0.1, leke=0, alt=0.8)
            _kume(g, (S["mrk"][0] + rx * 0.2, S["mrk"][1] - ry * 0.15, S["mrk"][2] + rz * 0.25), rx * 0.7, ry * 0.7, rz * 0.7, rnd, tonlar, detay=0, puruz=0.1, leke=0, alt=0.8, ana=2)
        yumusat(g)
        return
    if duzey == 1:
        _boru(g, [govde[0], govde[2], govde[-1]], [S["r"] * 1.5, S["r"], S["r"] * 0.75], 4, gm, kapak=False, faz=0.785)
        for yol, r0, r1, der in S["dallar"]:
            if der == 1:
                _boru(g, [yol[0], yol[-1]], [r0, r1], 3, gm, kapak=False)
        if yaprak:
            _tac_yapraklari(g, S, tur, rnd, 1, tonlar, kalem)
        yumusat(g)
        return
    # ---- yakın görünüm
    _boru(g, govde, rg, 8, gm, kapak=False, kabuk=KABUK_GOVDE)
    for yol, r0, r1, der in S["dallar"]:
        if der == 1:
            _boru(g, yol, [r0, (r0 + r1) / 2, r1], 4, gm, kapak=False)
            a, b = yol[1], yol[2]                               # dalın üstünde kar şeridi (yalnız kışın görünür)
            d = B.norm(B.sub(b, a))
            yan = B.norm(B.cross(d, (0, 0, 1))) if abs(d[2]) < 0.95 else (1, 0, 0)
            w = r0 * 0.8
            ust = (0, 0, (r0 + r1) / 2 + 0.015)
            levha(g, [B.add(B.add(a, B.mul(yan, -w)), ust), B.add(B.add(a, B.mul(yan, w)), ust), B.add(B.add(b, B.mul(yan, w * 0.6)), ust), B.add(B.add(b, B.mul(yan, -w * 0.6)), ust)], DAL_KAR)
        else:
            _boru(g, yol, [r0, r0 * 0.75, r1], 3, gm, kapak=False)
    _kabuk_izi(g, S, tur, rnd)
    for c, kr, dis in S["kumeler"]:
        if dis:
            _filiz(g, c, kr * 1.05, rnd, gm, 2)
    if yaprak:
        _tac_yapraklari(g, S, tur, rnd, 0, tonlar, kalem)
    if ek:
        ek(g, S, rnd)
    yumusat(g)


def yumusat(g):
    """Köşe kaynağı: yaprak, gövde, iğne ve kabuk yüzlerinin aynı konumdaki köşelerine ortak (alan ağırlıklı) normal
    verir (g.vn). Unity'ye bu köşeler paylaşılarak yazılır (yumuşak gölgeleme); önizleme de bu normallerle boyar."""
    etiket = ("_Yaprak_", "_Govde_", "_Igne_", "_Kabuk_")
    top_ = {}
    yuz_n = []
    for f, mi in zip(g.f, g.fm):
        m = g.mats[mi]
        if not any(e in m for e in etiket):
            yuz_n.append(None)
            continue
        n = B.newell([g.v[i] for i in f])
        yuz_n.append(n)
        for i in f:
            k = (m.split("_")[1] == "Kabuk", round(g.v[i][0] * 500), round(g.v[i][1] * 500), round(g.v[i][2] * 500))
            a = top_.get(k)
            top_[k] = n if a is None else B.add(a, n)
    vn = [None] * len(g.v)
    for f, mi, n in zip(g.f, g.fm, yuz_n):
        if n is None:
            continue
        m = g.mats[mi]
        for i in f:
            k = (m.split("_")[1] == "Kabuk", round(g.v[i][0] * 500), round(g.v[i][1] * 500), round(g.v[i][2] * 500))
            t = top_[k]
            # iki yüzlü ince yüzeylerde (filiz dalları) ön ve arka yüzün normalleri birbirini götürür: köşe kaynaklanmaz
            # (paylaşılan köşeli çift yüz Unity'de sıfır normal → NaN → siyah daire)
            if t[0] * t[0] + t[1] * t[1] + t[2] * t[2] > 0.25 * (n[0] * n[0] + n[1] * n[1] + n[2] * n[2]):
                vn[i] = B.norm(t)
    g.vn = vn


def _ek_meyve(renk):
    def ek(g, S, rnd):
        mm = PM("Meyve_Salin", renk)
        for c, kr, dis in S["kumeler"]:
            if not dis:
                continue
            for j in range(2):
                a, b = rnd.uniform(0, 6.28), rnd.uniform(-0.5, 0.6)
                meyve(g, c[0] + math.cos(a) * kr * 0.95 * math.cos(b), c[1] + math.sin(a) * kr * 0.95 * math.cos(b), c[2] + math.sin(b) * kr * 0.6, 0.09, mm, n=5)
    return ek


def _ek_cicek(g, S, rnd):
    """At kestanesinin beyaz çiçek salkımları (mum gibi dik koniler), dış kümelerin üstünde."""
    bm = PM("Cicek_Hisir_Iz", "#fbf3ea")
    for c, kr, dis in S["kumeler"]:
        if not dis or c[2] < S["mrk"][2] - 0.3:
            continue
        for j in range(2):
            a = rnd.uniform(0, 6.28)
            x, y = c[0] + math.cos(a) * kr * 0.5, c[1] + math.sin(a) * kr * 0.5
            dsil(g, x, y, c[2] + kr * 0.55, c[2] + kr * 0.55 + 0.38, 0.09, 4, bm, r1=0.0, kapak=(False, False))


def _ek_sogut(g, S, rnd):
    """Söğüdün sarkan dal perdeleri: dış kümelerden yere doğru inen ince, iki yüzlü şeritler."""
    for c, kr, dis in S["kumeler"]:
        if not dis:
            continue
        for j in range(5):
            a = rnd.uniform(0, 6.28)
            x, y = c[0] + math.cos(a) * kr * 0.8, c[1] + math.sin(a) * kr * 0.8
            L = rnd.uniform(1.0, 2.0)
            te = (-math.sin(a) * 0.06, math.cos(a) * 0.06, 0)
            ust, alt = (x, y, c[2] - kr * 0.2), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, max(0.5, c[2] - kr * 0.2 - L))
            levha(g, [B.add(ust, B.mul(te, -1)), B.add(ust, te), B.add(alt, B.mul(te, 0.25)), B.add(alt, B.mul(te, -0.25))], YD_KOYU if j % 2 else YD, cift=True)


def _ek_kafes(g, S, rnd):
    """Genç sokak ağacının koruma kafesi: dört demir dikme + iki çember, yanında ahşap kazık ve bağ."""
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        cubuk(g, (math.cos(a) * 0.32, math.sin(a) * 0.32, 0), (math.cos(a) * 0.32, math.sin(a) * 0.32, 1.25), 0.03, DEMIR_S)
    for z in (0.45, 1.2):
        for i in range(4):
            a0, a1 = math.pi / 4 + i * math.pi / 2, math.pi / 4 + (i + 1) * math.pi / 2
            cubuk(g, (math.cos(a0) * 0.32, math.sin(a0) * 0.32, z), (math.cos(a1) * 0.32, math.sin(a1) * 0.32, z), 0.025, DEMIR_S)
    cubuk(g, (0.16, 0.05, 0), (0.16, 0.05, 1.7), 0.05, AHSAP)
    cubuk(g, (0.16, 0.05, 1.55), (0.02, 0.0, 1.55), 0.03, AHSAP2)


IGNE_BICIM = [(0.0, 0.0), (0.3, 0.2), (0.62, 0.13), (1.0, 0.0)]


def _cam7(g, tohum, duzey=0):
    """Ladin / köknar (v9): düz gövde, koyu dolu bir iç koni ve üst üste binen kat kat sarkık dallar (her dal üçlü iğne
    sürgünü: kenar çizgisi dişli, katlar okunur). İğne yapraklı: kışın da yeşil. Eskisi 5 katlı düz koniydi."""
    rnd = random.Random(tohum * 131 + 9)
    h = rnd.uniform(0.7, 1.1)
    R, boy = rnd.uniform(1.45, 1.75) * (0.85 if tohum % 3 == 0 else 1.0), rnd.uniform(6.2, 7.6)
    egik = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12))
    gm = _govde_mat("koyu")
    _boru(g, [(0, 0, 0), (0, 0, h + 0.6)], [0.22, 0.15], 4 if duzey else 7, gm, kapak=False, kabuk=None if duzey else KABUK_GOVDE)
    if duzey == 2:
        dsil(g, 0, 0, h, boy, R * 0.85, 5, IGNE[0], r1=0.0, kapak=(True, False))
        yumusat(g)
        return

    def eksen(z):
        f = (z - h) / (boy - h)
        return (egik[0] * f * f, egik[1] * f * f, z)
    # iç koni: dalların arasından görünen derin gölge
    n_ic = 5 if duzey else 8
    g.sid += 1
    alt = [(math.cos(6.283 * k / n_ic) * R * 0.62, math.sin(6.283 * k / n_ic) * R * 0.62, h + 0.25) for k in range(n_ic)]
    tepe = eksen(boy * 0.97)
    for k in range(n_ic):
        g.yuz([alt[k], alt[(k + 1) % n_ic], tepe], IGNE[4] if duzey == 0 else IGNE[1])
    g.yuz(alt[::-1], IGNE[4])
    kat = 4 if duzey else 8
    for i in range(kat):
        f = i / float(kat)
        z = h + 0.35 + (boy - h - 0.9) * f
        r = R * (1.0 - 0.86 * f ** 1.15)
        nb = (5 if i < 2 else 4) if duzey else max(4, int(round(9 - 4.5 * f)))
        faz = rnd.uniform(0, 6.283)
        o = eksen(z + r * 0.42)
        for k in range(nb):
            a = faz + 6.283 * k / nb + rnd.uniform(-0.18, 0.18)
            sark = rnd.uniform(0.42, 0.62) + 0.2 * (1 - f)
            t = B.norm((math.cos(a), math.sin(a), -sark))
            nl = B.norm((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.85))
            nl = B.norm(B.sub(nl, B.mul(t, B.dot(nl, t))))
            L = r * rnd.uniform(1.0, 1.22) * (1.25 if duzey else 1.0)
            isik = B.dot(nl, GUNES) + rnd.uniform(-0.2, 0.2)
            mat = IGNE[2] if isik > 0.62 else IGNE[3] if isik < 0.25 else IGNE[0]
            p = B.add(o, B.mul(t, r * 0.08))
            _surgun(g, p, nl, t, L, IGNE_BICIM, mat, IGNE_KALEM if (duzey == 0 and k % 2 == 0) else None, rnd, IGNE[0] if mat == IGNE[2] else None)
    # tepe sürgünü
    tp = eksen(boy - 0.75)
    for k in range(3):
        a = k * 2.094 + tohum
        g.yuz([(tp[0] + math.cos(a) * 0.2, tp[1] + math.sin(a) * 0.2, tp[2]), (tp[0] + math.cos(a + 2.094) * 0.2, tp[1] + math.sin(a + 2.094) * 0.2, tp[2]), eksen(boy)], IGNE[2] if k == 0 else IGNE[0])
    yumusat(g)


def _cali7(g, tip, tohum, duzey=0):
    """Çalılar (v9): yaprak kütlesi + yaprak sürgünleri (ağaç taçlarıyla aynı dil). genel: dağınık yaprak döken çalı ·
    simsir: budanmış küre · simsir_koni: budanmış koni (topiary) · ortanca: iri çiçek topları · lavanta: mor başaklar ·
    gul: gül çalısı · rododendron: koyu yapraklı, pembe-mor çiçek salkımlı."""
    rnd = random.Random(tohum * 53 + len(tip))
    sabit = tip in ("simsir", "simsir_koni", "lavanta", "rododendron")
    ton = TON_SABIT if sabit else TON_DOK
    kalem = (YS_KALEM if sabit else YD_KALEM) if duzey == 0 else None
    gm = _govde_mat("koyu")

    def kutle(c, rx, ry, rz, n, olcek, tur="genc", detay=1, alt=0.7, ic=0.93, budanmis=False):
        if duzey == 2:
            _kume9(g, c, rx, ry, rz, rnd, ton, 0, detay=0, puruz=0.08, alt=alt)
            return
        if duzey == 1:
            _kume9(g, c, rx, ry, rz, rnd, ton if budanmis else (ton[1], ton[4], ton[0], ton[4]), 0, detay=0, puruz=0.1, alt=alt)
            n, olcek = max(3, n // 5), olcek * 1.8
        else:
            if budanmis:
                _kume9(g, c, rx, ry, rz, rnd, ton, 0, detay=detay, puruz=0.035, alt=alt)
            else:
                _kume9(g, c, rx * 0.9, ry * 0.9, rz * 0.9, rnd, (ton[4], ton[4], ton[4], ton[4]), 1, detay=detay, puruz=0.08, alt=alt)
        k = 1.05 if budanmis else 1.0
        _yaprak_kumesi(g, c, rx * k, ry * k, rz * k, rnd, ton, kalem, tur, n, olcek, (c[0], c[1], c[2] - rz), alt=alt, ic_sinir=ic, kalem_oran=0.3, surgun=True)

    def cicekler(merkezler, renkler, r, n, yassi=0.75):
        if duzey == 2:
            return
        for i, (c, rx, rz) in enumerate(merkezler):
            for j in range(n if duzey == 0 else max(1, n // 3)):
                a, b = rnd.uniform(0, 6.283), rnd.uniform(0.1, 1.2)
                p = (c[0] + math.cos(a) * rx * 0.92 * math.cos(b), c[1] + math.sin(a) * rx * 0.92 * math.cos(b), c[2] + math.sin(b) * rz * 0.9)
                elips(g, (p[0], p[1], p[2]), r, r, r * yassi, renkler[(i + j + tohum) % len(renkler)], 1)

    if tip == "simsir":
        dsil(g, 0, 0, 0, 0.3, 0.06, 5, gm, kapak=(False, False))
        kutle((0, 0, 0.78), 0.66, 0.66, 0.64, 90, 0.5, "genc", detay=2 if duzey == 0 else 1, alt=0.9, ic=1.0, budanmis=True)
    elif tip == "simsir_koni":
        dsil(g, 0, 0, 0, 0.25, 0.06, 5, gm, kapak=(False, False))
        for i, (z, r) in enumerate(((0.5, 0.56), (0.8, 0.5), (1.1, 0.42), (1.38, 0.33), (1.62, 0.24), (1.84, 0.14))):
            kutle((0, 0, z), r, r, r * 0.95, 26 - i * 4, 0.5, "genc", alt=0.9, ic=1.0, budanmis=True)
    elif tip == "lavanta":
        kutle((0, 0, 0.24), 0.52, 0.5, 0.34, 30, 0.7, "kavak", alt=0.5)
        if duzey < 2:
            mor = (PM("Cicek_Hisir", "#9a86c8"), PM("Cicek_Hisir", "#b39ad6"), PM("Cicek_Hisir", "#8573b8"))
            for i in range(26 if duzey == 0 else 8):
                a, rr = rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.46)
                x, y = math.cos(a) * rr, math.sin(a) * rr
                z0 = 0.34 + 0.14 * (1 - rr / 0.46)
                ust = (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z0 + 0.38 + rnd.uniform(0, 0.14))
                cubuk(g, (x, y, z0 - 0.1), B.add(ust, (0, 0, -0.16)), 0.014, YS_KOYU)
                silindir(g, B.add(ust, (0, 0, -0.17)), ust, 0.035, 0.012, 4, mor[i % 3], kapak=(True, True))
    else:
        n = {"genel": 4, "ortanca": 5, "gul": 4, "rododendron": 5}[tip] if duzey < 2 else 1
        merkez = []
        for i in range(n):
            a = i * 2.4 + rnd.uniform(-0.3, 0.3) + tohum
            rr = 0.0 if i == 0 else rnd.uniform(0.34, 0.56)
            kr = rnd.uniform(0.42, 0.58) * (1.18 if i == 0 else 1.0) * (1.5 if duzey == 2 else 1.0) * (1.15 if tip == "rododendron" else 1.0)
            c = (math.cos(a) * rr, math.sin(a) * rr, kr * 0.74 + (0.14 if i == 0 else 0.0))
            merkez.append((c, kr, kr * 0.85))
            kutle(c, kr, kr, kr * 0.85, 40, 0.8 if tip != "rododendron" else 1.0, {"genel": "kestane", "ortanca": "ihlamur", "gul": "hus", "rododendron": "kavak"}[tip])
        if duzey == 0:
            for a in (0.3, 2.4, 4.4):
                cubuk(g, (0, 0, 0), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.5), 0.045, gm)
        if tip == "ortanca":
            cicekler(merkez, (PM("Cicek_Hisir", "#e9a3c1"), PM("Cicek_Hisir", "#a9b9e6"), PM("Cicek_Hisir", "#c9a3dc"), PM("Cicek_Hisir", "#f3d3df")), 0.15, 5)
        elif tip == "gul":
            cicekler(merkez, (PM("Cicek_Hisir", "#d8475a"), PM("Cicek_Hisir", "#ee8f9c"), PM("Cicek_Hisir", "#f6d3d6"), PM("Cicek_Hisir", "#c8344a")), 0.085, 8, 0.9)
        elif tip == "rododendron":
            cicekler(merkez, (PM("Cicek_Hisir", "#d86fa6"), PM("Cicek_Hisir", "#e79cc4"), PM("Cicek_Hisir", "#b85c9a")), 0.13, 5)
        elif tip == "genel" and tohum % 3 == 2:
            cicekler(merkez, tuple(PM("Cicek_Hisir", h) for h in ("#f5c84a", "#ffffff", "#f5c84a")), 0.06, 5, 0.9)
    yumusat(g)


YS_KABUK = ROL("Kabuk_Hisir", "k", "#3e4a3a")
PARCA_UZAK = {}     # ad -> en uzak görünüm üreticisi (yalnız ağaç ve çalılar; JSON "uzaklar")


def _agac_ekle(ad, aciklama, hedef, fn):
    """fn(g, duzey): üç ayrıntı düzeyini aynı adla kaydeder."""
    ekle(ad, "agac", aciklama, (lambda g, f=fn: f(g, 0)), hedef, hafif=(lambda g, f=fn: f(g, 1)))
    PARCA_UZAK[ad] = (lambda g, f=fn: f(g, 2))


# ad → (tür, tohum, ek). Eski adlar korunur (kayıtlı tasarımlar ve sahneler bozulmasın): yuvarlak = at kestanesi.
# v9: her türden daha çok varyant; varyantlar tohumla birlikte YAŞ da değiştirir (genç ince … yaşlı kalın ve geniş):
# aynı ağacın tekrar ettiği hissi kalmaz. ad → (tür, adet, ek, yaşlar, açıklama eki)
_YAS = (1.0, 0.82, 1.22, 0.92, 1.1)
_AGAC_AD = [("yuvarlak", "kestane", 4, None), ("kestane", "kestane", 3, _ek_cicek), ("cinar", "cinar", 5, None), ("mese", "mese", 3, None),
            ("ihlamur", "ihlamur", 3, None), ("hus", "hus", 3, None), ("kavak", "kavak", 2, None), ("sogut", "sogut", 2, None),
            ("meyve", "meyve", 3, "meyve"), ("genc", "genc", 2, _ek_kafes), ("akcaagac", "akcaagac", 2, None)]
for _on, _tur, _n, _ek in _AGAC_AD:
    for _i in range(1, _n + 1):
        _e = _ek_meyve(("#d8402f", "#e8662f", "#c8343a")[_i % 3]) if _ek == "meyve" else _ek
        _to = _i + (40 if _on == "kestane" else 0)
        _ys = 1.0 if _on == "genc" else _YAS[(_i - 1) % len(_YAS)]
        _agac_ekle("agac_%s_%d" % (_on, _i), "Ağaç: %s %d" % (AGAC_TUR[_tur]["ad"] + (", çiçekli" if _on == "kestane" else ""), _i), "agac",
                   (lambda g, d, t=_tur, s=_to, e=_e, y=_ys: _agac7(g, t, s, d, True, e if d == 0 else None, yas=y)))
for _i in range(1, 3):
    _agac_ekle("agac_kiraz_%d" % _i, "Ağaç: %s %d" % (AGAC_TUR["kiraz"]["ad"], _i), "agac",
               (lambda g, d, s=_i: _agac7(g, "kiraz", s + 3, d, True, None, TON_KIRAZ, KIRAZ_KALEM, yas=(1.0, 1.2)[s - 1])))
    _agac_ekle("agac_saricam_%d" % _i, "Ağaç: %s %d" % (AGAC_TUR["saricam"]["ad"], _i), "agac",
               (lambda g, d, s=_i: _agac7(g, "saricam", s, d, True, None, TON_IGNE, IGNE_KALEM, yas=(1.0, 1.15)[s - 1])))
    _agac_ekle("agac_porsuk_%d" % _i, "Ağaç: %s %d" % (AGAC_TUR["porsuk"]["ad"], _i), "agac",
               (lambda g, d, s=_i: _agac7(g, "porsuk", s, d, True, None, TON_IGNE, IGNE_KALEM, yas=(1.0, 0.85)[s - 1])))
for _i in range(1, 4):
    _agac_ekle("agac_cam_%d" % _i, "Ağaç: ladin / köknar (kat kat sarkık dallı) %d" % _i, "agac", (lambda g, d, s=_i: _cam7(g, s, d)))
_agac_ekle("agac_ciplak_1", "Ağaç: çıplak meşe (dal iskeleti)", "agac", (lambda g, d: _agac7(g, "mese", 9, d, False)))
for _i in range(1, 4):
    _agac_ekle("cali_%d" % _i, "Çalı %d" % _i, "cali", (lambda g, d, s=_i: _cali7(g, "genel", s, d)))
_agac_ekle("cali_simsir", "Çalı: şimşir küre (budanmış)", "cali", (lambda g, d: _cali7(g, "simsir", 1, d)))
_agac_ekle("cali_simsir_koni", "Çalı: şimşir koni (budanmış, topiary)", "cali", (lambda g, d: _cali7(g, "simsir_koni", 2, d)))
_agac_ekle("cali_ortanca", "Çalı: ortanca (renkli çiçek topları)", "cali", (lambda g, d: _cali7(g, "ortanca", 2, d)))
_agac_ekle("cali_lavanta", "Çalı: lavanta", "cali", (lambda g, d: _cali7(g, "lavanta", 3, d)))
_agac_ekle("cali_gul", "Çalı: gül (kırmızı ve pembe güller)", "cali", (lambda g, d: _cali7(g, "gul", 4, d)))
_agac_ekle("cali_rododendron", "Çalı: rododendron (koyu yaprak, pembe-mor salkımlar)", "cali", (lambda g, d: _cali7(g, "rododendron", 5, d)))


def uzak_parca(ad):
    """Parçanın en uzak görünümü (yalnız ağaç ve çalılarda; yoksa None)."""
    fn = PARCA_UZAK.get(ad)
    if fn is None:
        return None
    g = G(ad)
    fn(g)
    if getattr(g, "vn", None) is not None and len(g.vn) < len(g.v):
        g.vn.extend([None] * (len(g.v) - len(g.vn)))
    return g


# ================================== ÇEVRE v9: LONDRA SOKAK DONATILARI, PARK VE NEHİR ÖĞELERİ ==================================
# Eski donatılar birkaç kutudan ibaretti (4 kutuluk bank, 5 kutuluk büfe, düz direk lamba). v9'da hepsi gerçek ölçüde
# (metre) ve ayrıntılı yeniden çizildi: torna gövdeler (dökme demir lamba, pillar box, bollard, çeşme), çıtalı bank,
# K6 telefon kulübesi, çiçekli saksılar ... Aynı adla tanımlananlar eskisinin yerine geçer (tasarımlar ve sahneler bozulmaz).
#  • Torna / boru yüzeyleri kaynaklı köşelidir (g.vn: Unity'de yumuşak gölgelenir); yuvarlak gövdelerde 16 kenar:
#    komşu yüzler 22,5° (< 25°) olduğu için kalem dikey fasetleri çizmez, yalnız bilezik ve silmeleri çizer.
#  • ANİMASYON İŞARETLERİ (malzeme adının içinde; Unity: AtolyeKurucu.AnimModu → köşe renginin alfası → CevreAnimasyon.hlsl):
#      _Salin_  rüzgârda eğilir (gövde, dal)            _Hisir_  eğilir + yaprak titreşimi (taç, çalı)
#      _Titrek_ yalnız titreşir (saksı çiçeği, sepet)   _Saz_    kısa boylu eğilme (saz, uzun ot)
#      _Dalga_  bayrak (direğin çevresinde dalgalanır)  _Sark_   asılı bez (tente eteği, flama ipi)
#      _Akis_   su (çeşme perdesi, gölet yüzeyi)        _Doner_  parça kökünün çevresinde döner (atlıkarınca)
#    Kalem çizgisi (kenar şeritleri ve ters kabuk) aynı işareti taşır: çizgi yüzeyle birlikte oynar.

def _vn(g):
    vn = getattr(g, "vn", None)
    if vn is None:
        vn = g.vn = []
    if len(vn) < len(g.v):
        vn.extend([None] * (len(g.v) - len(vn)))
    return vn


def _yum(g, f0, f1=None):
    """f0 … f1 arasındaki yüzlerin aynı konumdaki köşelerine ortak (alan ağırlıklı) normal: yumuşak gölgeleme."""
    f1 = len(g.f) if f1 is None else f1
    vn = _vn(g)
    top_ = {}
    ns = []
    for fi in range(f0, f1):
        f = g.f[fi]
        n = B.newell([g.v[i] for i in f])
        ns.append(n)
        for i in f:
            k = (round(g.v[i][0] * 500), round(g.v[i][1] * 500), round(g.v[i][2] * 500))
            a = top_.get(k)
            top_[k] = n if a is None else B.add(a, n)
    for fi in range(f0, f1):
        for i in g.f[fi]:
            k = (round(g.v[i][0] * 500), round(g.v[i][1] * 500), round(g.v[i][2] * 500))
            t = top_[k]
            if t[0] * t[0] + t[1] * t[1] + t[2] * t[2] > 1e-12:
                vn[i] = B.norm(t)


def _cizgi_hex(hexv):
    """cizgi_rengi ile aynı (o aşağıda tanımlı): kalem çizgisi rengi = yüzey renginin koyusu, sıcak mor-kahveye kaymış."""
    h = hexv.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int((c[i] * 0.33 + k) * 255) for i, k in enumerate((0.17, 0.14, 0.18)))


def kabuk_mat(mat, ek=""):
    """Malzemenin kalem rengiyle ters kabuk malzemesi (dış hat). ek: animasyon işareti ("Salin", "Doner" ...)."""
    return PM("Kabuk" + ("_" + ek if ek else ""), _cizgi_hex(HEX[mat]))


def torna(g, x, y, profil, n, mat, kapak=(False, True), kabuk=None, faz=0.5, kapak_mat=None, yum=True, t=0.018):
    """Dik eksenli döner yüzey. profil: alttan üste [(yarıçap, z), ...]; mat: tek malzeme ya da dilim başına liste.
    kabuk: ters kabuk malzemesi (dış hat çizgisi; kabuk_mat). Yarıçapı 0 olan uç sivrilir (üçgen yelpaze)."""
    g.sid += 1
    f0 = len(g.f)
    hal = []
    for r, z in profil:
        hal.append([(x + math.cos(2 * math.pi * (k + faz) / n) * r, y + math.sin(2 * math.pi * (k + faz) / n) * r, z) for k in range(n)])
    for i in range(len(profil) - 1):
        m = mat[i] if isinstance(mat, (list, tuple)) else mat
        if m is None:
            continue
        for k in range(n):
            j = (k + 1) % n
            if profil[i + 1][0] < 1e-6:
                g.yuz([hal[i][k], hal[i][j], hal[i + 1][k]], m)
            elif profil[i][0] < 1e-6:
                g.yuz([hal[i][k], hal[i + 1][j], hal[i + 1][k]], m)
            else:
                g.yuz([hal[i][k], hal[i][j], hal[i + 1][j], hal[i + 1][k]], m)
    if yum:
        _yum(g, f0)
    km = kapak_mat or (mat[0] if isinstance(mat, (list, tuple)) else mat)
    if kapak[0] and profil[0][0] > 1e-6:
        g.yuz(hal[0][::-1], km)
    km = kapak_mat or (mat[-1] if isinstance(mat, (list, tuple)) else mat)
    if kapak[1] and profil[-1][0] > 1e-6:
        g.yuz(hal[-1], km)
    if kabuk:
        f1 = len(g.f)
        for i in range(len(profil) - 1):
            for k in range(n):
                j = (k + 1) % n
                q = []
                for (hi, kk) in ((i + 1, k), (i + 1, j), (i, j), (i, k)):
                    p = hal[hi][kk]
                    rr = profil[hi][0]
                    s = (rr + t) / rr if rr > 1e-6 else 1.0
                    q.append((x + (p[0] - x) * s, y + (p[1] - y) * s, p[2] + (t if (hi == len(profil) - 1 and rr < 1e-6) else 0.0)))
                if profil[i + 1][0] < 1e-6:
                    q = [q[0], q[2], q[3]]
                elif profil[i][0] < 1e-6:
                    q = [q[0], q[1], q[2]]
                g.yuz(q, kabuk)
        _yum(g, f1)
    g.sid += 1


def boru9(g, yol, r, n, mat, kapak=False, kabuk=None):
    """Yol boyunca yumuşak gölgeli boru (kuğu boynu lamba kolu, bisiklet demiri, sap). r: sayı ya da nokta başına liste."""
    f0 = len(g.f)
    rr = r if isinstance(r, (list, tuple)) else [r] * len(yol)
    _boru(g, yol, list(rr), n, mat, kapak=kapak, kabuk=kabuk)
    _yum(g, f0)


def yay(p0, p1, tepe, n=6):
    """p0 → p1 arası, ortası 'tepe' vektörü kadar kabaran yay (n + 1 nokta)."""
    return [tuple(p0[k] + (p1[k] - p0[k]) * (i / float(n)) + tepe[k] * math.sin(math.pi * i / float(n)) for k in range(3)) for i in range(n + 1)]


def bez(g, o, u, v, nu, nv, mat, sark=0.0):
    """İki yüzlü bez (bayrak, flama, tente eteği): o köşesinden u ve v kenar vektörleriyle, nu × nv bölmeli (dalga köşe
    animasyonunda görünsün diye bölünür). mat: tek malzeme ya da (i, j) → malzeme işlevi. sark: v boyunca ortası sarkar.
    Ön ve arka yüz AYRI köşelerle yazılır (paylaşılan köşeli çift yüz sıfır normal → NaN → siyah daire)."""
    g.sid += 1

    def nokta(i, j):
        a, b = i / float(nu), j / float(nv)
        return (o[0] + u[0] * a + v[0] * b, o[1] + u[1] * a + v[1] * b, o[2] + u[2] * a + v[2] * b - sark * math.sin(math.pi * a))
    for i in range(nu):
        for j in range(nv):
            m = mat(i, j) if callable(mat) else mat
            pts = [nokta(i, j), nokta(i + 1, j), nokta(i + 1, j + 1), nokta(i, j + 1)]
            g.yuz(pts, m)
            g.yuz(pts[::-1], m)
    g.sid += 1


# ---- bitki malzemeleri (sabit renk; saksı, tarh, sepet): yalnız titreşir, kışın da durur
TON_SAKSI = tuple(PM("Yaprak_Titrek_Iz", h) for h in ("#86b873", "#73a565", "#aacb80", "#6b9c7c", "#57836a"))
SAKSI_KALEM = PM("Yaprak_Titrek_Iz", "#46503f")
SAP = PM("Yaprak_Titrek_Iz", "#6f9a5c")
CICEK_T = [PM("Cicek_Titrek", h) for h in ("#e8607a", "#f5c84a", "#fbf7ee", "#b58ad9", "#f29a5a", "#ee9fbc", "#d8475a")]
CICEK_GOBEK = PM("Cicek_Titrek_Iz", "#f3d36a")
SU_AKIS = PM("Su_Akis_Iz", "#a9d6e6")           # akan su (perde, fıskiye)
SU_KOPUK = PM("Su_Akis_Iz", "#e6f4f6")
SU_YUZEY = PM("Su_Akis", "#8fc3dd")             # durgun su yüzeyi (hafif dalgalanır)
DOKME = PM("Demir_Iz", "#3b3a42")               # dökme demir, kontursuz (yumuşak torna; dış hattı ters kabuk çizer)
DOKME2 = PM("Demir_Iz", "#4b4954")
KB_DOKME = kabuk_mat(DOKME)
ALTIN = PM("Pirinc_Iz", "#d9b45a")
TIK = PM("Ahsap", "#b07a52")                    # bank çıtası (tik)
TIK2 = PM("Ahsap", "#9a6846")


def yesillik(g, c, rx, ry, rz, rnd, n=14, olcek=0.7, tonlar=None, tur="genc", kalem=None, alt=0.75):
    """Saksı / sepet / tarh yeşilliği: koyu dolu kütle + yaprak sürgünleri (ağaç taçlarıyla aynı dil), yalnız titreşir."""
    tonlar = tonlar or TON_SAKSI
    f0 = len(g.f)
    n = int(n * 2.2)
    _kume9(g, c, rx * 0.8, ry * 0.8, rz * 0.8, rnd, (tonlar[4], tonlar[4], tonlar[4], tonlar[4]), 1, detay=0 if rx < 0.25 else 1, puruz=0.08, alt=alt)
    _yaprak_kumesi(g, c, rx, ry, rz, rnd, tonlar, kalem if kalem is not None else SAKSI_KALEM, tur, n, olcek, (c[0], c[1], c[2] - rz), alt=alt,
                   ic_sinir=0.95, kalem_oran=0.3, surgun=True)
    _yum(g, f0)


def cicek9(g, x, y, z, h, renk, rnd, r=0.055, egik=0.06):
    """Saplı çiçek: ince sap (iki yüzlü şerit), dört-beş taç yapraklı çiçek başı (ortası sarı), bir yaprak."""
    a = rnd.uniform(0, 6.283)
    ust = (x + math.cos(a) * egik, y + math.sin(a) * egik, z + h)
    te = (-math.sin(a) * 0.008, math.cos(a) * 0.008, 0.0)
    g.sid += 1
    pts = [(x - te[0], y - te[1], z), (x + te[0], y + te[1], z), B.add(ust, te), B.sub(ust, te)]
    g.yuz(pts, SAP)
    g.yuz(pts[::-1], SAP)
    yo = (x + (ust[0] - x) * 0.45, y + (ust[1] - y) * 0.45, z + h * 0.45)
    b = a + 1.6
    yp = [yo, (yo[0] + math.cos(b) * 0.07, yo[1] + math.sin(b) * 0.07, yo[2] + 0.05), (yo[0] + math.cos(b + 0.5) * 0.12, yo[1] + math.sin(b + 0.5) * 0.12, yo[2] + 0.02)]
    g.yuz(yp, TON_SAKSI[2])
    g.yuz(yp[::-1], TON_SAKSI[0])
    n = 5
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0 = (ust[0] + math.cos(t0) * r, ust[1] + math.sin(t0) * r, ust[2] + r * 0.25)
        p1 = (ust[0] + math.cos(t1) * r, ust[1] + math.sin(t1) * r, ust[2] + r * 0.25)
        g.yuz([ust, p0, p1], renk)
        g.yuz([(ust[0], ust[1], ust[2] - r * 0.5), p1, p0], renk)
    g.yuz([(ust[0] + math.cos(k * 2.094) * r * 0.35, ust[1] + math.sin(k * 2.094) * r * 0.35, ust[2] + r * 0.3) for k in range(3)], CICEK_GOBEK)
    g.sid += 1


def cicek_serp(g, x0, x1, y0, y1, z, rnd, n, renkler=None, h=(0.22, 0.42), r=0.055):
    renkler = renkler or CICEK_T
    for i in range(n):
        cicek9(g, rnd.uniform(x0, x1), rnd.uniform(y0, y1), z, rnd.uniform(*h), renkler[rnd.randrange(len(renkler))], rnd, r * rnd.uniform(0.85, 1.2))


# ---------------------------------------------------------------- sokak lambaları

def _fener(g, x, y, z, olcek=1.0, mat=DOKME, kabuk=KB_DOKME):
    """Victoria tipi altıgen fener (z: fenerin tabanı): beşik, aşağı daralan camlı gövde, saçaklı külah, havalandırma
    başlığı ve mızrak tepe. Cam ISIK_SOKAK: GeceIsiklari gerçek ışık kaynağı koyar. Boy ≈ 0,95 m × ölçek."""
    s = olcek
    torna(g, x, y, [(0.03 * s, z - 0.02 * s), (0.11 * s, z + 0.03 * s), (0.125 * s, z + 0.07 * s)], 6, mat, kapak=(True, True), faz=0.0)
    z0, z1 = z + 0.07 * s, z + 0.55 * s
    r0, r1 = 0.12 * s, 0.21 * s
    g.sid += 1
    alt = [(x + math.cos(math.pi * k / 3) * r0, y + math.sin(math.pi * k / 3) * r0, z0) for k in range(6)]
    ust = [(x + math.cos(math.pi * k / 3) * r1, y + math.sin(math.pi * k / 3) * r1, z1) for k in range(6)]
    for k in range(6):
        j = (k + 1) % 6
        g.yuz([alt[k], alt[j], ust[j], ust[k]], ISIK_SOKAK)
    g.sid += 1
    for k in range(6):                                           # köşe çıtaları
        cubuk(g, alt[k], ust[k], 0.022 * s, DEMIR_S)
    torna(g, x, y, [(0.225 * s, z1 - 0.02 * s), (0.27 * s, z1 + 0.02 * s), (0.25 * s, z1 + 0.05 * s), (0.1 * s, z1 + 0.22 * s), (0.085 * s, z1 + 0.27 * s),
                    (0.11 * s, z1 + 0.29 * s), (0.05 * s, z1 + 0.34 * s), (0.018 * s, z1 + 0.37 * s), (0.03 * s, z1 + 0.4 * s), (0.0, z1 + 0.5 * s)],
          6, mat, kapak=(True, False), faz=0.0, kabuk=kabuk)


def _lamba_govde(g, boy=3.55, mat=DOKME, kabuk=KB_DOKME):
    """Dökme demir lamba gövdesi: sekizgen kaide, şişkin yivli boyun, bilezikler, yukarı incelen direk, merdiven kolu."""
    torna(g, 0, 0, [(0.2, 0.0), (0.2, 0.1), (0.165, 0.14), (0.165, 0.5), (0.185, 0.54), (0.14, 0.6)], 8, mat, kapak=(False, False), kabuk=kabuk)
    torna(g, 0, 0, [(0.14, 0.6), (0.1, 0.68), (0.125, 0.86), (0.115, 1.02), (0.08, 1.12), (0.1, 1.16), (0.1, 1.2), (0.07, 1.25),
                    (0.062, 2.2), (0.085, 2.24), (0.085, 2.29), (0.058, 2.33), (0.048, boy - 0.12), (0.075, boy - 0.08), (0.075, boy - 0.03), (0.05, boy)],
          10, mat, kapak=(False, True), kabuk=kabuk)
    for k in range(8):                                           # boyundaki yivler
        a = 2 * math.pi * (k + 0.5) / 8
        levha(g, [(math.cos(a - 0.12) * 0.128, math.sin(a - 0.12) * 0.128, 0.72), (math.cos(a + 0.12) * 0.128, math.sin(a + 0.12) * 0.128, 0.72),
                  (math.cos(a + 0.1) * 0.119, math.sin(a + 0.1) * 0.119, 1.0), (math.cos(a - 0.1) * 0.119, math.sin(a - 0.1) * 0.119, 1.0)], DOKME2)


def _merdiven_kolu(g, z, w=0.36):
    silindir(g, (-w, 0, z), (w, 0, z), 0.02, 0.02, 5, DEMIR_S)
    for s in (-1, 1):
        top(g, (s * w, 0, z), 0.04, 0.04, 0.04, DEMIR_S)


@_cevre("Victoria sokak lambası (dökme demir, altıgen fener; 4,6 m)", "donati:lamba_klasik")
def sokak_lambasi(g):
    _lamba_govde(g)
    _merdiven_kolu(g, 3.3)
    for k in range(3):                                           # fener beşiği: üç kıvrık kol
        a = k * 2.094 + 0.52
        boru9(g, [(0, 0, 3.5), (math.cos(a) * 0.1, math.sin(a) * 0.1, 3.58), (math.cos(a) * 0.1, math.sin(a) * 0.1, 3.68)], 0.014, 4, DOKME)
    _fener(g, 0, 0, 3.66)


def _asili_sepet9(g, x, y, z, rnd, r=0.26):
    """Asılı çiçek sepeti: üç zincir, yarım küre hasır sepet, taşan yeşillik ve sarkan çiçekler (titreşir)."""
    for k in range(3):
        a = k * 2.094
        cubuk(g, (x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85, z), (x, y, z + 0.42), 0.012, DEMIR_S)
    torna(g, x, y, [(0.0, z - 0.24), (r * 0.6, z - 0.2), (r * 0.95, z - 0.08), (r, z)], 8, PM("Hasir_Iz", "#7a5a40"), kapak=(False, False), kabuk=kabuk_mat(PM("Hasir_Iz", "#7a5a40")))
    yesillik(g, (x, y, z + 0.06), r * 1.25, r * 1.25, r * 0.85, rnd, 12, 0.62)
    for i in range(7):
        a = rnd.uniform(0, 6.283)
        cicek9(g, x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, z + rnd.uniform(-0.05, 0.12), rnd.uniform(0.08, 0.2), CICEK_T[(i * 3) % len(CICEK_T)], rnd, 0.06, 0.1)
    for i in range(5):                                           # sarkan sarmaşık
        a = rnd.uniform(0, 6.283)
        p = (x + math.cos(a) * r, y + math.sin(a) * r, z)
        q = (x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15, z - rnd.uniform(0.25, 0.5))
        te = (-math.sin(a) * 0.035, math.cos(a) * 0.035, 0)
        pts = [B.sub(p, te), B.add(p, te), q]
        g.yuz(pts, TON_SAKSI[i % 3])
        g.yuz(pts[::-1], TON_SAKSI[1])


@_cevre("Victoria sokak lambası, iki asılı çiçek sepetli", "donati:lamba_klasik")
def sokak_lambasi_sepetli(g):
    rnd = random.Random(31)
    _lamba_govde(g)
    for k in range(3):
        a = k * 2.094 + 0.52
        boru9(g, [(0, 0, 3.5), (math.cos(a) * 0.1, math.sin(a) * 0.1, 3.58), (math.cos(a) * 0.1, math.sin(a) * 0.1, 3.68)], 0.014, 4, DOKME)
    _fener(g, 0, 0, 3.66)
    for s in (-1, 1):                                            # kıvrık sepet kolları
        boru9(g, [(0, 0, 2.62), (s * 0.2, 0, 2.86), (s * 0.48, 0, 2.94), (s * 0.62, 0, 2.86)], [0.022, 0.02, 0.018, 0.016], 5, DOKME)
        boru9(g, [(0, 0, 2.45), (s * 0.18, 0, 2.52), (s * 0.3, 0, 2.74)], 0.014, 4, DOKME)
        _asili_sepet9(g, s * 0.62, 0, 2.42, rnd)


@_cevre("Victoria sokak lambası, çift fenerli (meydan)", "donati:lamba_klasik")
def sokak_lambasi_cift(g):
    _lamba_govde(g, 3.7)
    _merdiven_kolu(g, 2.9)
    for s in (-1, 1):
        boru9(g, [(0, 0, 3.45), (s * 0.22, 0, 3.72), (s * 0.5, 0, 3.74), (s * 0.62, 0, 3.6), (s * 0.62, 0, 3.52)], [0.03, 0.026, 0.022, 0.02, 0.02], 5, DOKME, kabuk=KB_DOKME)
        boru9(g, [(0, 0, 3.2), (s * 0.2, 0, 3.26), (s * 0.34, 0, 3.52)], 0.014, 4, DOKME)
        _fener(g, s * 0.62, 0, 3.5, 0.85)
    torna(g, 0, 0, [(0.05, 3.7), (0.07, 3.76), (0.03, 3.86), (0.045, 3.92), (0.0, 4.08)], 6, DOKME, kapak=(False, False), kabuk=KB_DOKME)


def _sokak_lambasi_hafif(g):
    dsil(g, 0, 0, 0, 0.55, 0.17, 6, DEMIR_S, r1=0.12, kapak=(False, False))
    dsil(g, 0, 0, 0.55, 3.7, 0.07, 5, DEMIR_S, r1=0.05, kapak=(False, False))
    dsil(g, 0, 0, 3.72, 4.2, 0.12, 6, ISIK_SOKAK, r1=0.2, kapak=(False, False))
    dsil(g, 0, 0, 4.2, 4.6, 0.26, 6, DEMIR_S, r1=0.0, kapak=(True, False))


PARCA_HAFIF["sokak_lambasi"] = _sokak_lambasi_hafif
PARCA_HAFIF["sokak_lambasi_sepetli"] = _sokak_lambasi_hafif

_GRI_K = PM("Metal_Iz", "#5f6670")              # modern direk (antrasit, kontursuz)
KB_GRI = kabuk_mat(_GRI_K)


def _modern_direk(g, boy=6.6, yon=1):
    torna(g, 0, 0, [(0.16, 0.0), (0.16, 0.08), (0.11, 0.12), (0.11, 0.9), (0.09, 0.95), (0.075, 1.0), (0.055, boy)], 10, _GRI_K, kapak=(False, True), kabuk=KB_GRI)
    kutu(g, -0.035, 0.035, -0.115, -0.105, 0.35, 0.62, PM("Metal", "#4f565e"), atla=())                      # bakım kapağı
    kol = [(0, 0, boy - 0.25), (0.25 * yon, 0, boy + 0.28), (0.75 * yon, 0, boy + 0.5), (1.3 * yon, 0, boy + 0.46)]
    boru9(g, kol, [0.045, 0.04, 0.036, 0.034], 6, _GRI_K, kabuk=KB_GRI)
    x = 1.3 * yon
    kati(g, [(x - 0.12 * yon, -0.13, boy + 0.4), (x + 0.62 * yon, -0.11, boy + 0.4), (x + 0.62 * yon, 0.11, boy + 0.4), (x - 0.12 * yon, 0.13, boy + 0.4),
             (x - 0.1 * yon, -0.1, boy + 0.52), (x + 0.5 * yon, -0.07, boy + 0.5), (x + 0.5 * yon, 0.07, boy + 0.5), (x - 0.1 * yon, 0.1, boy + 0.52)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], PM("Metal", "#5f6670"))
    levha(g, [(x - 0.08 * yon, -0.1, boy + 0.398), (x + 0.56 * yon, -0.085, boy + 0.398), (x + 0.56 * yon, 0.085, boy + 0.398), (x - 0.08 * yon, 0.1, boy + 0.398)][::yon], ISIK_SOKAK)


@_cevre("Modern sokak lambası (kuğu boynu kollu, 7 m)", "donati:lamba_modern")
def lamba_modern(g):
    _modern_direk(g)


FLAMA = [PM("Bayrak_Dalga", h) for h in ("#c8553f", "#f6ecc9", "#3f5f8a", "#e2b33c", "#3f7d74")]


@_cevre("Modern sokak lambası, şenlik flamalı", "donati:lamba_modern")
def lamba_modern_flamali(g):
    _modern_direk(g)
    for z in (3.3, 5.0):
        silindir(g, (0, 0, z), (0.72, 0, z), 0.016, 0.016, 4, PM("Metal", "#4f565e"))
    renk = FLAMA
    bez(g, (0.07, 0, 3.34), (0.62, 0, 0), (0, 0, 1.62), 3, 6, lambda i, j: renk[0] if 1 <= j <= 4 else renk[1])
    bez(g, (0.2, -0.004, 3.9), (0.36, 0, 0), (0, 0, 0.5), 2, 2, renk[3])
    bez(g, (0.2, 0.004, 3.9), (0.36, 0, 0), (0, 0, 0.5), 2, 2, renk[3])


@_cevre("Modern sokak lambası, çift kollu (cadde ortası)", "donati:lamba_orta")
def lamba_modern_cift(g):
    _modern_direk(g, 6.2, 1)
    kol = [(0, 0, 5.95), (-0.25, 0, 6.48), (-0.75, 0, 6.7), (-1.3, 0, 6.66)]
    boru9(g, kol, [0.045, 0.04, 0.036, 0.034], 6, _GRI_K, kabuk=KB_GRI)
    kutu(g, -1.92, -1.18, -0.12, 0.12, 6.6, 6.7, PM("Metal", "#5f6670"))
    levha(g, [(-1.86, -0.09, 6.598), (-1.86, 0.09, 6.598), (-1.22, 0.09, 6.598), (-1.22, -0.09, 6.598)], ISIK_SOKAK)


def _lamba_modern_hafif(g):
    dsil(g, 0, 0, 0, 6.6, 0.1, 5, PM("Metal", "#5f6670"), r1=0.06, kapak=(False, False))
    cubuk(g, (0, 0, 6.5), (1.3, 0, 7.05), 0.08, PM("Metal", "#5f6670"))
    kutu(g, 1.2, 1.9, -0.12, 0.12, 6.98, 7.1, ISIK_SOKAK, atla=())


for _ad in ("lamba_modern", "lamba_modern_flamali", "lamba_modern_cift"):
    PARCA_HAFIF[_ad] = _lamba_modern_hafif


# ---------------------------------------------------------------- bank

def _bank_ayak(g, x, mat=DEMIR_S, kol=True):
    """Dökme demir bank yanı: öne ve arkaya açılan ayaklar, arkalık dikmesi, kıvrık kolçak."""
    w = 0.025
    for (p0, p1) in (((-0.3, 0.0), (-0.24, 0.42)), ((0.26, 0.0), (0.2, 0.42)), ((0.2, 0.42), (0.3, 0.9))):
        cubuk(g, (x, p0[0], p0[1]), (x, p1[0], p1[1]), 0.05, mat, t2=w * 2)
    cubuk(g, (x, -0.24, 0.42), (x, 0.2, 0.42), 0.045, mat, t2=w * 2)
    cubuk(g, (x, -0.27, 0.2), (x, 0.23, 0.2), 0.03, mat, t2=w * 2)                 # ayak gergisi
    if kol:
        boru9(g, [(x, 0.24, 0.66), (x, 0.0, 0.67), (x, -0.22, 0.64), (x, -0.3, 0.56), (x, -0.26, 0.46), (x, -0.2, 0.42)], 0.022, 5, DOKME)


def _bank(g, citalar, yesil=False, orta_kol=False):
    ct = (PM("Boya", "#4f7a5d"), PM("Boya", "#456d52")) if yesil else citalar
    for x in (-0.82, 0.82):
        _bank_ayak(g, x)
    if orta_kol:
        _bank_ayak(g, 0.0)
    for i in range(5):                                           # oturak çıtaları (hafif içbükey)
        y = -0.25 + i * 0.105
        z = 0.445 + 0.012 * abs(i - 2)
        kutu(g, -0.9, 0.9, y - 0.043, y + 0.043, z, z + 0.035, ct[i % 2], atla=())
    for i in range(4):                                           # arkalık çıtaları (geriye yatık)
        f = i / 3.0
        y, z = 0.215 + 0.075 * f, 0.56 + 0.3 * f
        obox(g, (0, y, z), (0.9, 0, 0), (0, 0.016, -0.004), (0, 0.011, 0.043), ct[(i + 1) % 2])


@_cevre("Park bankı (tik çıtalı, dökme demir ayaklı; 1,8 m)", "donati:bank")
def bank(g):
    _bank(g, (TIK, TIK2))


@_cevre("Park bankı (yeşil boyalı, orta kolçaklı)", "donati:bank")
def bank_yesil(g):
    _bank(g, None, yesil=True, orta_kol=True)


@_cevre("Taş bank (Portland taşı, arkalıksız)", "donati:bank")
def bank_tas(g):
    for x in (-0.68, 0.68):
        kutu(g, x - 0.11, x + 0.11, -0.2, 0.2, 0.0, 0.08, PORTLAND2)
        kati(g, [(x - 0.09, -0.17, 0.08), (x + 0.09, -0.17, 0.08), (x + 0.09, 0.17, 0.08), (x - 0.09, 0.17, 0.08),
                 (x - 0.06, -0.12, 0.25), (x + 0.06, -0.12, 0.25), (x + 0.06, 0.12, 0.25), (x - 0.06, 0.12, 0.25),
                 (x - 0.1, -0.19, 0.4), (x + 0.1, -0.19, 0.4), (x + 0.1, 0.19, 0.4), (x - 0.1, 0.19, 0.4)],
             [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 9, 8], [5, 6, 10, 9], [6, 7, 11, 10], [7, 4, 8, 11]], PORTLAND, ic=(x, 0, 0.2))
    kutu(g, -0.92, 0.92, -0.24, 0.24, 0.4, 0.5, PORTLAND, atla=())
    kutu(g, -0.9, 0.9, -0.22, 0.22, 0.5, 0.52, PM("Tas", "#efebe1"), atla=("zn",))


PARCA_HAFIF["bank"] = lambda g: (kutu(g, -0.9, 0.9, -0.28, 0.2, 0.42, 0.48, TIK, atla=()), kutu(g, -0.9, 0.9, 0.2, 0.28, 0.5, 0.9, TIK, atla=()),
                                 kutu(g, -0.85, -0.79, -0.28, 0.28, 0, 0.42, DEMIR_S), kutu(g, 0.79, 0.85, -0.28, 0.28, 0, 0.42, DEMIR_S))


# ---------------------------------------------------------------- çöp kutusu, posta kutusu, bollard, yangın musluğu

@_cevre("Çöp kutusu (siyah dökme demir, altın bantlı; 1,05 m)", "donati:cop_kutusu")
def cop_kutusu(g):
    torna(g, 0, 0, [(0.25, 0.0), (0.25, 0.06), (0.225, 0.09), (0.25, 0.5), (0.26, 0.72), (0.275, 0.76), (0.275, 0.8), (0.24, 0.83)], 8, DOKME, kapak=(False, False), kabuk=KB_DOKME)
    torna(g, 0, 0, [(0.29, 0.86), (0.3, 0.9), (0.24, 0.98), (0.1, 1.03), (0.04, 1.04), (0.05, 1.08), (0.0, 1.11)], 8, DOKME, kapak=(True, False), kabuk=KB_DOKME)
    for k in range(4):                                           # külahı taşıyan dört dikme, aralar açık (atma ağzı)
        a = math.pi / 4 + k * math.pi / 2
        cubuk(g, (math.cos(a) * 0.235, math.sin(a) * 0.235, 0.82), (math.cos(a) * 0.235, math.sin(a) * 0.235, 0.87), 0.05, DEMIR_S)
    dsil(g, 0, 0, 0.8, 0.83, 0.2, 8, IZ_GOLGE, kapak=(False, True))
    for z in (0.14, 0.66):
        torna(g, 0, 0, [(0.256 if z > 0.5 else 0.232, z), (0.262 if z > 0.5 else 0.238, z + 0.035)], 8, ALTIN, kapak=(False, False), yum=False)
    for k in range(8):                                           # gövde panelleri (kabartma izi)
        a0, a1 = 2 * math.pi * (k + 0.5) / 8 + 0.1, 2 * math.pi * (k + 1.5) / 8 - 0.1
        levha(g, [(math.cos(a0) * 0.243, math.sin(a0) * 0.243, 0.24), (math.cos(a1) * 0.243, math.sin(a1) * 0.243, 0.24),
                  (math.cos(a1) * 0.257, math.sin(a1) * 0.257, 0.6), (math.cos(a0) * 0.257, math.sin(a0) * 0.257, 0.6)], DOKME2)
    levha(g, [(-0.06, -0.262, 0.36), (0.06, -0.262, 0.36), (0.06, -0.266, 0.5), (-0.06, -0.266, 0.5)], ALTIN)       # arma


@_cevre("Kırmızı posta kutusu (pillar box; 1,6 m)", "donati:posta_kutusu")
def posta_kutusu(g):
    kr = PM("Kirmizi_Iz", "#c8413a")
    kb = kabuk_mat(kr)
    torna(g, 0, 0, [(0.3, 0.0), (0.3, 0.16), (0.275, 0.2)], 16, DOKME, kapak=(False, True), kabuk=KB_DOKME)
    torna(g, 0, 0, [(0.255, 0.2), (0.255, 1.18), (0.27, 1.2), (0.27, 1.25), (0.255, 1.27), (0.255, 1.3), (0.315, 1.36), (0.325, 1.4), (0.3, 1.43),
                    (0.22, 1.5), (0.1, 1.55), (0.0, 1.565)], 16, kr, kapak=(False, False), kabuk=kb)
    c = C((-0.17, -0.258), (1, 0), (0, -1), 0.34)
    iz(g, c, 0.03, 0.31, 1.04, 1.12, IZ_DEMIR, 0.008)                                   # mektup ağzı
    kutu(g, -0.16, 0.16, -0.285, -0.25, 1.13, 1.155, PM("Kirmizi", "#b93a34"), atla=())  # ağzın saçağı
    iz(g, c, 0.07, 0.27, 0.72, 0.96, PM("Iz", "#fbf7ee"), 0.008)                         # toplama saatleri levhası
    iz(g, c, 0.09, 0.25, 0.86, 0.88, IZ_DEMIR, 0.012)
    iz(g, c, 0.09, 0.22, 0.8, 0.82, IZ_DEMIR, 0.012)
    iz(g, c, 0.12, 0.22, 0.42, 0.56, IZ_PIRINC, 0.008)                                   # kraliyet arması
    iz(g, c, 0.02, 0.32, 0.26, 0.275, PM("Iz", "#a8322d"), 0.008)                        # kapak dikişi
    iz(g, c, 0.02, 0.035, 0.26, 1.0, PM("Iz", "#a8322d"), 0.008)


@_cevre("Dökme demir bollard (beyaz bilezikli; 1 m)", "donati:baba")
def bollard(g):
    torna(g, 0, 0, [(0.14, 0.0), (0.14, 0.1), (0.1, 0.14), (0.085, 0.62), (0.105, 0.66), (0.105, 0.72), (0.08, 0.76), (0.075, 0.86), (0.1, 0.9), (0.1, 0.93),
                    (0.06, 0.97), (0.075, 1.02), (0.0, 1.08)], 10, [DOKME, DOKME, DOKME, DOKME, PM("Silme_Iz", "#fbf7ee"), DOKME, DOKME, DOKME, DOKME, DOKME, DOKME, DOKME],
          kapak=(False, False), kabuk=KB_DOKME)


@_cevre("Yangın musluğu (kırmızı; 0,8 m)", "donati:yangin_musluk")
def yangin_musluk(g):
    kr = PM("Kirmizi_Iz", "#c8413a")
    kb = kabuk_mat(kr)
    torna(g, 0, 0, [(0.17, 0.0), (0.17, 0.05), (0.12, 0.08), (0.11, 0.5), (0.135, 0.53), (0.135, 0.57), (0.115, 0.6), (0.09, 0.7), (0.04, 0.75), (0.045, 0.79), (0.0, 0.81)],
          10, kr, kapak=(False, False), kabuk=kb)
    for s in (-1, 1):
        silindir(g, (0, 0, 0.4), (0.19 * s, 0, 0.4), 0.055, 0.05, 8, PM("Kirmizi", "#c8413a"), kapak=(False, True), kapak_mat=PM("Kirmizi", "#a8322d"))
    silindir(g, (0, 0, 0.36), (0, -0.2, 0.36), 0.07, 0.065, 8, PM("Kirmizi", "#c8413a"), kapak=(False, True), kapak_mat=PM("Pirinc", "#d9b45a"))
    for k in range(4):
        a = k * math.pi / 2
        kutu(g, math.cos(a) * 0.15 - 0.02, math.cos(a) * 0.15 + 0.02, math.sin(a) * 0.15 - 0.02, math.sin(a) * 0.15 + 0.02, 0.05, 0.075, DEMIR_S, atla=())


# ---------------------------------------------------------------- K6 telefon kulübesi

@_cevre("Kırmızı telefon kulübesi (K6; 0,92 × 0,92 × 2,45 m)", "donati:ilan_sutunu")
def telefon_kulubesi(g):
    e = 0.44
    kr2 = PM("Kirmizi", "#b93a34")
    izk = PM("Iz", "#c8413a")
    kutu(g, -e - 0.04, e + 0.04, -e - 0.04, e + 0.04, 0.0, 0.1, DEMIR_S)                 # kaide
    for sx in (-1, 1):                                                                   # köşe dikmeleri
        for sy in (-1, 1):
            kutu(g, sx * e - 0.045, sx * e + 0.045, sy * e - 0.045, sy * e + 0.045, 0.1, 2.06, KIRMIZI)
    kutu(g, -e - 0.02, e + 0.02, -e - 0.02, e + 0.02, 2.06, 2.26, KIRMIZI, atla=())      # yazı kuşağı
    kutu(g, -e - 0.05, e + 0.05, -e - 0.05, e + 0.05, 2.26, 2.3, kr2, atla=())           # saçak silmesi
    kutu(g, -e + 0.05, e - 0.05, -e + 0.05, e - 0.05, 0.1, 0.13, IZ_GOLGE, atla=("zn",))  # iç zemin
    for i, n in enumerate(YON):
        cy = kare_yuz(n, e)
        w = 2 * e
        # alt panel + cam (arka yüz kapalı kırmızı pano: içinde telefon var)
        cy.kutu(g, 0.045, w - 0.045, -0.03, 0.0, 0.1, 0.42, KIRMIZI)
        iz(g, cy, 0.1, w - 0.1, 0.16, 0.36, PM("Iz", "#b93a34"), 0.004)
        if i == 2:
            cy.kutu(g, 0.045, w - 0.045, -0.03, 0.0, 0.42, 2.06, KIRMIZI)
        else:
            cokgen(g, cy, [(0.045, 0.42), (w - 0.045, 0.42), (w - 0.045, 2.0), (0.045, 2.0)], CAM2, -0.012)
            cy.kutu(g, 0.045, w - 0.045, -0.03, 0.0, 2.0, 2.06, KIRMIZI)
            # K6 cam kayıtları: sekiz sıra, ortada geniş, iki yanda dar cam
            for uu in (0.21, w - 0.21):
                iz(g, cy, uu - 0.011, uu + 0.011, 0.42, 2.0, izk, -0.004)
            for k in range(1, 8):
                zz = 0.42 + 1.58 * k / 8
                iz(g, cy, 0.045, w - 0.045, zz - 0.011, zz + 0.011, izk, -0.004)
            if i == 0:                                                                   # kapı kolu
                cy.kutu(g, 0.1, 0.13, 0.0, 0.03, 1.0, 1.25, PM("Pirinc", "#d9b45a"), arka=True)
        # "TELEPHONE" ışıklı levhası ve alınlık
        iz(g, cy, 0.12, w - 0.12, 2.1, 2.22, PM("Isik", "#fbf3dc"), 0.022)
        iz(g, cy, 0.22, w - 0.22, 2.145, 2.175, IZ_DEMIR, 0.026)
        yayp = [(w / 2 + (e + 0.05) * math.cos(math.pi * (1 - k / 8.0)), 2.3 + 0.16 * math.sin(math.pi * k / 8.0)) for k in range(9)]
        levha(g, [cy.p(u, 0.05, z) for u, z in yayp], KIRMIZI)
        iz(g, cy, w / 2 - 0.06, w / 2 + 0.06, 2.33, 2.42, IZ_PIRINC, 0.054)              # taç
    # tonoz çatı: dört alınlığın arasından yükselen basık kubbe
    k0, k1 = e + 0.05, 0.2
    kati(g, [(-k0, -k0, 2.3), (k0, -k0, 2.3), (k0, k0, 2.3), (-k0, k0, 2.3), (-k1, -k1, 2.46), (k1, -k1, 2.46), (k1, k1, 2.46), (-k1, k1, 2.46)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], kr2, ic=(0, 0, 2.3))
    kutu(g, -0.12, 0.12, e - 0.14, e - 0.06, 1.05, 1.5, DEMIR_S, atla=())                # içerideki telefon


def _telefon_hafif(g):
    kutu(g, -0.46, 0.46, -0.46, 0.46, 0.0, 2.3, KIRMIZI)
    kutu(g, -0.3, 0.3, -0.3, 0.3, 2.3, 2.46, KIRMIZI, atla=())
    for n in YON[:2] + YON[3:]:
        cy = kare_yuz(n, 0.46)
        cokgen(g, cy, [(0.1, 0.42), (0.82, 0.42), (0.82, 2.0), (0.1, 2.0)], CAM2, 0.01)


PARCA_HAFIF["telefon_kulubesi"] = _telefon_hafif


# ---------------------------------------------------------------- saksılar, tarh, çit

_PISMIS = PM("Saksi_Iz", "#c9785a")
_PISMIS2 = PM("Saksi_Iz", "#b5674c")
_TAS_IZ = PM("Tas_Iz", "#dcd6ca")
_TAS_IZ2 = PM("Tas_Iz", "#c9c3b6")
_TOPRAK = PM("Toprak_Iz", "#7a5a48")


@_cevre("Saksı (pişmiş toprak, çiçekli)", "donati:saksi")
def saksi(g):
    rnd = random.Random(11)
    torna(g, 0, 0, [(0.17, 0.0), (0.2, 0.04), (0.255, 0.34), (0.285, 0.35), (0.285, 0.41), (0.25, 0.41)], 10, _PISMIS, kapak=(False, False), kabuk=kabuk_mat(_PISMIS))
    dsil(g, 0, 0, 0.36, 0.38, 0.25, 10, _TOPRAK, kapak=(False, True))
    yesillik(g, (0, 0, 0.56), 0.33, 0.33, 0.27, rnd, 12, 0.62)
    for i in range(6):
        a = i * 1.047 + 0.3
        cicek9(g, math.cos(a) * 0.17, math.sin(a) * 0.17, 0.6, rnd.uniform(0.14, 0.26), CICEK_T[i % 4], rnd, 0.06, 0.05)


PARCA_HAFIF["saksi"] = lambda g: (dsil(g, 0, 0, 0, 0.4, 0.19, 6, _PISMIS, r1=0.27, kapak=(False, False)), top(g, (0, 0, 0.6), 0.32, 0.32, 0.26, TON_SAKSI[0]))


@_cevre("Taş saksı (kaideli Victoria vazosu, sardunyalı; 1,2 m)", "donati:saksi")
def saksi_tas(g):
    rnd = random.Random(12)
    kutu(g, -0.3, 0.3, -0.3, 0.3, 0.0, 0.12, PORTLAND2)
    torna(g, 0, 0, [(0.24, 0.12), (0.2, 0.18), (0.11, 0.26), (0.09, 0.36), (0.14, 0.42), (0.3, 0.52), (0.4, 0.74), (0.44, 0.78), (0.44, 0.84), (0.39, 0.84)],
          12, _TAS_IZ, kapak=(False, False), kabuk=kabuk_mat(_TAS_IZ))
    for k in range(12):                                          # kâse dilimleri (yiv izleri)
        a = 2 * math.pi * k / 12
        levha(g, [(math.cos(a - 0.05) * 0.31, math.sin(a - 0.05) * 0.31, 0.53), (math.cos(a + 0.05) * 0.31, math.sin(a + 0.05) * 0.31, 0.53),
                  (math.cos(a + 0.03) * 0.41, math.sin(a + 0.03) * 0.41, 0.74), (math.cos(a - 0.03) * 0.41, math.sin(a - 0.03) * 0.41, 0.74)], _TAS_IZ2)
    dsil(g, 0, 0, 0.78, 0.8, 0.39, 12, _TOPRAK, kapak=(False, True))
    yesillik(g, (0, 0, 0.98), 0.46, 0.46, 0.3, rnd, 18, 0.7)
    for i in range(11):
        a, rr = rnd.uniform(0, 6.283), rnd.uniform(0.05, 0.36)
        cicek9(g, math.cos(a) * rr, math.sin(a) * rr, 1.02, rnd.uniform(0.16, 0.3), CICEK_T[(0, 6, 5, 2)[i % 4]], rnd, 0.07, 0.06)


@_cevre("Yarım fıçı saksı (ahşap, lale ve nergisli)", "donati:saksi")
def saksi_fici(g):
    rnd = random.Random(13)
    ah = PM("Ahsap_Iz", "#8a6247")
    torna(g, 0, 0, [(0.36, 0.0), (0.43, 0.24), (0.42, 0.46), (0.38, 0.46)], 12, ah, kapak=(False, False), kabuk=kabuk_mat(ah))
    for z in (0.08, 0.34):
        torna(g, 0, 0, [(0.388 + (0.04 if z > 0.2 else 0.0), z), (0.398 + (0.035 if z > 0.2 else 0.0), z + 0.045)], 12, DOKME, kapak=(False, False), yum=False)
    for k in range(12):
        a = 2 * math.pi * k / 12
        levha(g, [(math.cos(a) * 0.366 - math.sin(a) * 0.006, math.sin(a) * 0.366 + math.cos(a) * 0.006, 0.01), (math.cos(a) * 0.366 + math.sin(a) * 0.006, math.sin(a) * 0.366 - math.cos(a) * 0.006, 0.01),
                  (math.cos(a) * 0.428 + math.sin(a) * 0.006, math.sin(a) * 0.428 - math.cos(a) * 0.006, 0.45), (math.cos(a) * 0.428 - math.sin(a) * 0.006, math.sin(a) * 0.428 + math.cos(a) * 0.006, 0.45)][::-1], PM("Ahsap_Iz", "#6f4e3a"))
    dsil(g, 0, 0, 0.4, 0.42, 0.38, 12, _TOPRAK, kapak=(False, True))
    yesillik(g, (0, 0, 0.5), 0.4, 0.4, 0.16, rnd, 12, 0.6)
    for i in range(14):
        a, rr = rnd.uniform(0, 6.283), rnd.uniform(0.04, 0.33)
        cicek9(g, math.cos(a) * rr, math.sin(a) * rr, 0.46, rnd.uniform(0.3, 0.5), CICEK_T[(1, 0, 2, 4)[i % 4]], rnd, 0.065, 0.04)


@_cevre("Üç katlı çiçek kulesi (dökme demir ayaklı; 1,7 m)", "donati:saksi")
def saksi_kule(g):
    rnd = random.Random(14)
    torna(g, 0, 0, [(0.26, 0.0), (0.26, 0.06), (0.1, 0.12), (0.055, 0.2), (0.045, 1.5)], 8, DOKME, kapak=(False, True), kabuk=KB_DOKME)
    for i, (z, r) in enumerate(((0.5, 0.5), (0.95, 0.38), (1.36, 0.26))):
        torna(g, 0, 0, [(0.06, z - 0.12), (r * 0.7, z - 0.08), (r, z + 0.02), (r + 0.02, z + 0.05), (r - 0.03, z + 0.05)], 12, DOKME2, kapak=(False, False), kabuk=KB_DOKME)
        yesillik(g, (0, 0, z + 0.12), r * 1.05, r * 1.05, 0.2, rnd, 16 - i * 3, 0.6)
        for k in range(12 - i * 3):
            a = rnd.uniform(0, 6.283)
            rr = r * rnd.uniform(0.55, 1.0)
            cicek9(g, math.cos(a) * rr, math.sin(a) * rr, z + 0.12, rnd.uniform(0.1, 0.22), CICEK_T[(i * 2 + k) % len(CICEK_T)], rnd, 0.06, 0.07)
    top(g, (0, 0, 1.56), 0.06, 0.06, 0.07, PM("Pirinc", "#d9b45a"))


@_cevre("Çiçek tarhı (taş bordürlü; 2,2 × 1,2 m)", "donati:cicek_havuzu")
def cicek_tarhi(g):
    rnd = random.Random(8)
    for a, b, c, d in ((-1.1, 1.1, -0.6, -0.5), (-1.1, 1.1, 0.5, 0.6), (-1.1, -1.0, -0.5, 0.5), (1.0, 1.1, -0.5, 0.5)):
        kutu(g, a, b, c, d, 0.0, 0.2, PORTLAND)
    kutu(g, -1.0, 1.0, -0.5, 0.5, 0.0, 0.14, _TOPRAK, atla=("zn", "xn", "xp", "yn", "yp"))
    for i in range(5):
        x = -0.8 + i * 0.4
        yesillik(g, (x + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.15, 0.15), 0.26), 0.3, 0.3, 0.17, rnd, 7, 0.55)
    sira = (CICEK_T[0], CICEK_T[1], CICEK_T[2], CICEK_T[3], CICEK_T[5])
    for i in range(34):
        x, y = rnd.uniform(-0.92, 0.92), rnd.uniform(-0.42, 0.42)
        cicek9(g, x, y, 0.2, rnd.uniform(0.2, 0.42), sira[int((x + 0.95) / 1.9 * 4.99)] if i % 4 else CICEK_T[6], rnd, 0.06, 0.05)


PARCA_HAFIF["cicek_tarhi"] = lambda g: (kutu(g, -1.1, 1.1, -0.6, 0.6, 0.0, 0.2, PORTLAND), kutu(g, -0.95, 0.95, -0.45, 0.45, 0.2, 0.4, TON_SAKSI[0], atla=("zn",)),
                                        kutu(g, -0.6, 0.6, -0.3, 0.3, 0.4, 0.5, CICEK_T[0], atla=("zn",)))


def _cit9(g, cicekli=False):
    """Budanmış şimşir çit (bir hücre, 1,1 m): hafif bombeli üst, kenarı yapraklı; uçları komşu hücreyle birleşir."""
    rnd = random.Random(77 + cicekli)
    f0 = len(g.f)
    n = 7
    kes = [(-0.31, 0.0), (-0.33, 0.55), (-0.27, 0.98), (-0.12, 1.1), (0.12, 1.1), (0.27, 0.98), (0.33, 0.55), (0.31, 0.0)]
    hal = []
    for i in range(n + 1):
        x = -A + HUCRE * i / n
        s = 0.0 if i in (0, n) else 1.0
        hal.append([(x, y * (1 + 0.06 * s * math.sin(i * 2.1 + k)), z * (1 + 0.035 * s * math.sin(i * 1.7 + k * 0.9)) if z > 0 else 0.0) for k, (y, z) in enumerate(kes)])
    for i in range(n):
        for k in range(len(kes) - 1):
            P = [hal[i][k], hal[i][k + 1], hal[i + 1][k + 1], hal[i + 1][k]][::-1]
            nz = B.norm(B.newell(P))
            isik = B.dot(nz, _GUNES_UST)
            g.yuz(P, YS_ACIK if isik > 0.75 else YS if isik > 0.2 else YS_MAVI if isik > -0.2 else YS_KOYU)
    _yum(g, f0)
    f1 = len(g.f)
    for i in range(44):                                          # yüzeyden taşan sürgünler
        x = rnd.uniform(-A + 0.2, A - 0.2)
        yan = rnd.choice((-1, 1))
        ust = rnd.random() < 0.45
        p = (x, yan * (0.2 if ust else 0.32), 1.08 if ust else rnd.uniform(0.25, 0.95))
        nl = B.norm((rnd.uniform(-0.2, 0.2), yan * (0.3 if ust else 1.0), 1.0 if ust else 0.3))
        t = B.norm((rnd.uniform(-0.6, 0.6), yan * 0.5, 0.2 if ust else -0.6))
        t = B.norm(B.sub(t, B.mul(nl, B.dot(t, nl))))
        _surgun(g, p, nl, t, rnd.uniform(0.14, 0.2), SURGUN_BICIM["oval"], (YS_ACIK, YS, YS_KOYU)[i % 3], YS_KALEM if i % 5 == 0 else None, rnd)
    _yum(g, f1)
    if cicekli:
        for i in range(16):
            x, yan = rnd.uniform(-A + 0.15, A - 0.15), rnd.choice((-1, 1))
            z = rnd.uniform(0.3, 1.05)
            top(g, (x, yan * (0.335 - max(0.0, z - 0.6) * 0.18), z), 0.06, 0.05, 0.06, PM("Cicek_Hisir", ("#f6d3d6", "#ee8f9c", "#fbf7ee")[i % 3]))


@_cevre("Çit bitkisi (budanmış şimşir çit, bir hücre)")
def cit_bitki(g):
    _cit9(g)


@_cevre("Çit bitkisi, çiçekli (gül çiti, bir hücre)")
def cit_bitki_cicekli(g):
    _cit9(g, True)


def _cit_hafif(g):
    kutu(g, -A, A, -0.3, 0.3, 0.0, 1.05, YS, atla=("zn",))


PARCA_HAFIF["cit_bitki"] = _cit_hafif
PARCA_HAFIF["cit_bitki_cicekli"] = _cit_hafif


@_cevre("Ahşap bahçe çiti (beyaz, sivri uçlu çıtalar; bir hücre)", "donati:cit_ahsap")
def cit_ahsap(g):
    for x in (-A + 0.06, A - 0.06):                              # kare kazıklar (piramit başlıklı)
        kutu(g, x - 0.055, x + 0.055, -0.01, 0.1, 0.0, 1.08, SILME2)
        kati(g, [(x - 0.07, -0.025, 1.08), (x + 0.07, -0.025, 1.08), (x + 0.07, 0.115, 1.08), (x - 0.07, 0.115, 1.08), (x, 0.045, 1.18)],
             [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]], SILME)
    for i in range(9):
        x = -A + 0.28 + i * 0.28
        h = 0.92 + 0.07 * math.sin(i * 0.39 * math.pi) * 0
        kati(g, [(x - 0.045, -0.03, 0.06), (x + 0.045, -0.03, 0.06), (x + 0.045, 0.0, 0.06), (x - 0.045, 0.0, 0.06),
                 (x - 0.045, -0.03, h), (x + 0.045, -0.03, h), (x + 0.045, 0.0, h), (x - 0.045, 0.0, h), (x, -0.03, h + 0.1), (x, 0.0, h + 0.1)],
             [[0, 1, 5, 8, 4], [3, 2, 6, 9, 7], [1, 2, 6, 5], [0, 3, 7, 4], [5, 6, 9, 8], [4, 7, 9, 8], [0, 1, 2, 3]], SILME, ic=(x, -0.015, 0.5))
    for z in (0.26, 0.72):
        kutu(g, -A + 0.1, A - 0.1, 0.0, 0.04, z, z + 0.09, SILME2, atla=())


@_cevre("Kır çiti (kestane kazık + iki ray, yosunlu; bir hücre)", "donati:cit_kir")
def cit_kir(g):
    rnd = random.Random(21)
    ah, ah2 = PM("Ahsap", "#9a8068"), PM("Ahsap", "#84705c")
    for i, x in enumerate((-A + 0.1, 0.0, A - 0.1)):
        e = rnd.uniform(-0.03, 0.03)
        obox(g, (x + e * 0.5, 0, 0.6), (0.06, 0, 0), (0, 0.055, 0), (e, 0, 0.6), ah2)
    for z in (0.42, 0.88):
        for a, b in ((-A + 0.1, 0.0), (0.0, A - 0.1)):
            dz = rnd.uniform(-0.03, 0.03)
            cubuk(g, (a - 0.08, -0.07, z + dz), (b + 0.08, -0.07, z - dz), 0.09, ah, t2=0.04)


# ---------------------------------------------------------------- bisiklet parkı

def _teker(g, c, r, mat):
    """Bisiklet tekeri (x eksenine dik): ince lastik halkası + jant telleri (iki yüzlü iz)."""
    n = 14
    g.sid += 1
    f0 = len(g.f)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for (ra, rb, xa, xb) in ((r, r, -0.022, 0.022), (r - 0.045, r, 0.022, 0.022), (r, r - 0.045, -0.022, -0.022), (r - 0.045, r - 0.045, 0.022, -0.022)):
            g.yuz([(c[0] + xa, c[1] + math.cos(a0) * ra, c[2] + math.sin(a0) * ra), (c[0] + xa, c[1] + math.cos(a1) * ra, c[2] + math.sin(a1) * ra),
                   (c[0] + xb, c[1] + math.cos(a1) * rb, c[2] + math.sin(a1) * rb), (c[0] + xb, c[1] + math.cos(a0) * rb, c[2] + math.sin(a0) * rb)], mat)
    _yum(g, f0)
    tel = PM("Iz", "#b9bec4")
    for i in range(6):
        a = math.pi * i / 6
        d = (0, math.cos(a) * (r - 0.04), math.sin(a) * (r - 0.04))
        w = (0, -math.sin(a) * 0.006, math.cos(a) * 0.006)
        pts = [B.sub(B.sub(c, d), w), B.add(B.sub(c, d), w), B.add(B.add(c, d), w), B.sub(B.add(c, d), w)]
        g.yuz(pts, tel)
        g.yuz(pts[::-1], tel)
    g.sid += 1


def bisiklet(g, x, y0, renk, sepet=True):
    """Şehir bisikleti (x sabit düzlemde, ön teker −y): kadro, sele, gidon, çamurluk, hasır sepet."""
    r = 0.33
    arka, on_ = (x, y0 + 0.52, r), (x, y0 - 0.52, r)
    lastik = PM("Lastik_Iz", "#3d3b42")
    _teker(g, arka, r, lastik)
    _teker(g, on_, r, lastik)
    orta, sele, gidon = (x, y0 + 0.05, 0.3), (x, y0 + 0.24, 0.86), (x, y0 - 0.36, 0.92)
    for p, q, t in ((orta, sele, 0.035), (orta, (x, y0 - 0.3, 0.78), 0.04), (sele, (x, y0 - 0.3, 0.8), 0.03), (orta, arka, 0.03), (sele, arka, 0.025), ((x, y0 - 0.32, 0.86), on_, 0.03)):
        cubuk(g, p, q, t, renk)
    cubuk(g, (x, y0 - 0.3, 0.78), gidon, 0.03, DEMIR_S)
    cubuk(g, (x - 0.24, y0 - 0.34, 0.95), (x + 0.24, y0 - 0.34, 0.95), 0.03, DEMIR_S)
    kutu(g, x - 0.07, x + 0.07, y0 + 0.14, y0 + 0.38, 0.86, 0.91, PM("Deri", "#6b4a3a"), atla=())
    dsil(g, x, y0 + 0.05, 0.27, 0.33, 0.07, 6, DEMIR_S)
    if sepet:
        kati(g, [(x - 0.16, y0 - 0.66, 0.72), (x + 0.16, y0 - 0.66, 0.72), (x + 0.16, y0 - 0.42, 0.72), (x - 0.16, y0 - 0.42, 0.72),
                 (x - 0.2, y0 - 0.7, 0.94), (x + 0.2, y0 - 0.7, 0.94), (x + 0.2, y0 - 0.4, 0.94), (x - 0.2, y0 - 0.4, 0.94)],
             [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 1, 2, 3]], PM("Hasir", "#b08a62"))


@_cevre("Bisiklet parkı (üç Sheffield demiri, iki bisiklet)", "donati:bisiklet_park")
def bisiklet_park(g):
    mt = PM("Metal_Iz", "#b9bec4")
    for i in range(3):
        x = -0.8 + i * 0.8
        boru9(g, [(x, -0.38, 0.0), (x, -0.38, 0.62), (x, -0.3, 0.76), (x, -0.16, 0.8), (x, 0.16, 0.8), (x, 0.3, 0.76), (x, 0.38, 0.62), (x, 0.38, 0.0)], 0.028, 6, mt, kabuk=kabuk_mat(mt))
        for y in (-0.38, 0.38):
            dsil(g, x, y, 0.0, 0.015, 0.07, 6, PM("Metal", "#9aa3ab"))
    bisiklet(g, -0.66, 0.0, PM("Boya", "#3f7d74"))
    bisiklet(g, 0.94, 0.04, PM("Boya", "#c8553f"), sepet=False)


def _bisiklet_park_hafif(g):
    for i in range(3):
        x = -0.8 + i * 0.8
        kutu(g, x - 0.03, x + 0.03, -0.38, 0.38, 0.0, 0.8, PM("Metal", "#b9bec4"))


PARCA_HAFIF["bisiklet_park"] = _bisiklet_park_hafif


# ---------------------------------------------------------------- büfe, reklam panosu, durak

@_cevre("Gazete büfesi (yeşil ahşap, çizgili tenteli; 2 × 1,5 × 2,9 m)", "donati:bufe")
def bufe(g):
    ys, ys2 = PM("Boya", "#2f6048"), PM("Boya", "#3d7558")
    krem = PM("Boya", "#f4efe2")
    w, d = 1.0, 0.7
    kutu(g, -w - 0.04, w + 0.04, -d - 0.04, d + 0.04, 0.0, 0.1, PORTLAND2)
    kutu(g, -w, w, -d, d, 0.1, 2.3, ys)
    for sx in (-1, 1):                                           # köşe pilastrları
        kutu(g, sx * w - 0.06, sx * w + 0.06, -d - 0.03, -d, 0.1, 2.3, ys2, atla=("zn", "yp"))
    c = C((-w, -d), (1, 0), (0, -1), 2 * w)
    for k in range(3):                                           # alt paneller
        iz(g, c, 0.12 + k * 0.6, 0.62 + k * 0.6, 0.22, 0.86, PM("Iz", "#3d7558"), 0.006)
    cokgen(g, c, [(0.12, 1.02), (2 * w - 0.12, 1.02), (2 * w - 0.12, 1.95), (0.12, 1.95)], PM("Vitrin", "#f3dfae"), 0.004)     # servis penceresi (gece yanar)
    for uu in (0.7, 1.3):
        iz(g, c, uu - 0.015, uu + 0.015, 1.02, 1.95, IZ_BEYAZ, 0.01)
    c.kutu(g, 0.06, 2 * w - 0.06, 0.0, 0.3, 0.94, 1.0, krem, arka=True)                   # tezgâh
    dergi = ("#e8607a", "#5f8fb8", "#f5c84a", "#8ab84a", "#b58ad9", "#f29a5a", "#fbf7ee", "#c8553f")
    for k in range(8):                                                                   # tezgâhta dergi ve gazeteler
        u0 = 0.12 + k * 0.22
        c.kutu(g, u0, u0 + 0.18, 0.04 + 0.03 * (k % 2), 0.27, 1.0, 1.02 + 0.015 * (k % 3), PM("Afis", dergi[k]), arka=True)
    for k in range(6):                                                                   # camın arkasında asılı dergiler
        iz(g, c, 0.18 + k * 0.28, 0.4 + k * 0.28, 1.5, 1.82, PM("Iz", dergi[(k + 3) % 8]), 0.012)
    c.kutu(g, -0.06, 2 * w + 0.06, -0.06, 0.1, 2.3, 2.4, krem, arka=True)                # saçak silmesi
    c.kutu(g, 0.2, 2 * w - 0.2, 0.0, 0.05, 2.02, 2.26, ys2, arka=True)                   # tabela
    iz(g, c, 0.42, 2 * w - 0.42, 2.09, 2.19, PM("Yazi", "#fff6dc"), 0.056)
    kutu(g, -w - 0.06, w + 0.06, -d, d + 0.06, 2.3, 2.4, krem, atla=("zn", "yn"))
    # kurşun kaplı kırma çatı + tepelik
    kati(g, [(-w - 0.12, -d - 0.12, 2.4), (w + 0.12, -d - 0.12, 2.4), (w + 0.12, d + 0.12, 2.4), (-w - 0.12, d + 0.12, 2.4),
             (-w * 0.45, -d * 0.3, 2.78), (w * 0.45, -d * 0.3, 2.78), (w * 0.45, d * 0.3, 2.78), (-w * 0.45, d * 0.3, 2.78)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [0, 1, 2, 3]], KURSUN, ic=(0, 0, 2.5))
    torna(g, 0, 0, [(0.07, 2.78), (0.05, 2.86), (0.08, 2.9), (0.0, 3.0)], 6, DOKME, kapak=(False, False))
    # çizgili tente (eteği sarkar ve dalgalanır)
    n = 8
    t1, t2 = PM("Tente_Sark", "#c8553f"), PM("Tente_Sark", "#f6ecc9")
    for i in range(n):
        a, b = -w - 0.05 + (2 * w + 0.1) * i / n, -w - 0.05 + (2 * w + 0.1) * (i + 1) / n
        m = t1 if i % 2 == 0 else t2
        pts = [(a, -d - 0.02, 2.28), (b, -d - 0.02, 2.28), (b, -d - 0.85, 2.0), (a, -d - 0.85, 2.0)]
        g.sid += 1
        g.yuz(pts[::-1], m)
        g.yuz(pts, m)
        g.sid += 1
        um = (a + b) / 2
        et = [(a, -d - 0.85, 2.0), (b, -d - 0.85, 2.0), (b, -d - 0.85, 1.88), (um, -d - 0.85, 1.8), (a, -d - 0.85, 1.88)]
        g.sid += 1
        g.yuz(et, m)
        g.yuz(et[::-1], m)
        g.sid += 1
    for sx in (-1, 1):
        cubuk(g, (sx * (w - 0.02), -d, 1.75), (sx * (w - 0.02), -d - 0.83, 1.99), 0.025, DEMIR_S)
    # yanında gazete sehpası
    kutu(g, w + 0.1, w + 0.55, -d - 0.25, -d + 0.2, 0.0, 0.06, DEMIR_S)
    obox(g, (w + 0.32, -d - 0.02, 0.55), (0.2, 0, 0), (0, 0.02, 0.006), (0, -0.12, 0.45), PM("Afis", "#fbf7ee"))
    obox(g, (w + 0.32, -d - 0.045, 0.72), (0.15, 0, 0), (0, 0.004, 0.001), (0, -0.03, 0.1), PM("Afis", "#34333a"))


def _bufe_hafif(g):
    kutu(g, -1.0, 1.0, -0.7, 0.7, 0.0, 2.4, PM("Boya", "#2f6048"))
    kati(g, [(-1.12, -0.82, 2.4), (1.12, -0.82, 2.4), (1.12, 0.82, 2.4), (-1.12, 0.82, 2.4), (-0.45, -0.2, 2.78), (0.45, -0.2, 2.78), (0.45, 0.2, 2.78), (-0.45, 0.2, 2.78)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], KURSUN, ic=(0, 0, 2.5))
    levha(g, [(-1.05, -0.72, 2.28), (-1.05, -1.55, 2.0), (1.05, -1.55, 2.0), (1.05, -0.72, 2.28)], PM("Tente", "#c8553f"), cift=True)


PARCA_HAFIF["bufe"] = _bufe_hafif


@_cevre("Reklam panosu (ahşap çerçeveli afiş panosu, dökme demir ayaklı)", "donati:reklam_panosu")
def reklam_panosu(g):
    for sx in (-1.05, 1.05):
        torna(g, sx, 0, [(0.1, 0.0), (0.1, 0.08), (0.055, 0.14), (0.045, 2.75), (0.07, 2.79), (0.03, 2.86), (0.05, 2.92), (0.0, 3.02)], 8, DOKME, kapak=(False, False), kabuk=KB_DOKME)
    kutu(g, -1.0, 1.0, -0.05, 0.05, 1.05, 2.7, PM("Ahsap", "#5d4336"))
    kati(g, [(-1.08, -0.08, 2.7), (1.08, -0.08, 2.7), (1.08, 0.08, 2.7), (-1.08, 0.08, 2.7), (-1.0, -0.04, 2.8), (1.0, -0.04, 2.8), (1.0, 0.04, 2.8), (-1.0, 0.04, 2.8)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], PM("Ahsap", "#4a352b"), ic=(0, 0, 2.7))
    for s in (-1, 1):
        c = C((-1.0 * s, -0.05 * s), (s, 0), (0, -s), 2.0)
        iz(g, c, 0.08, 1.92, 1.13, 2.62, PM("Iz", "#f6ecc9"), 0.004)
        iz(g, c, 0.12, 0.95, 1.2, 2.56, PM("Iz", "#f5c84a" if s > 0 else "#9fd0e0"), 0.008)
        iz(g, c, 0.2, 0.87, 1.9, 2.42, PM("Iz", "#e8607a" if s > 0 else "#fbf7ee"), 0.012)
        iz(g, c, 0.22, 0.85, 1.34, 1.44, PM("Iz", "#34333a"), 0.012)
        iz(g, c, 0.22, 0.7, 1.54, 1.62, PM("Iz", "#34333a"), 0.012)
        iz(g, c, 1.02, 1.88, 1.86, 2.56, PM("Iz", "#5f8fb8" if s > 0 else "#c8553f"), 0.008)
        iz(g, c, 1.02, 1.88, 1.2, 1.78, PM("Iz", "#3f7d74" if s > 0 else "#e2b33c"), 0.008)
        iz(g, c, 1.12, 1.78, 1.42, 1.56, PM("Iz", "#fbf7ee"), 0.012)


@_cevre("Otobüs durağı (kırmızı çerçeveli camlı sığınak, yuvarlak levhalı durak direği)", "donati:durak")
def durak(g):
    kr = KIRMIZI
    for sx in (-1.35, 1.35):
        for y in (0.55, -0.45):
            kutu(g, sx - 0.035, sx + 0.035, y - 0.035, y + 0.035, 0.0, 2.38, kr)
    # hafif kemerli çatı (beş dilim)
    n = 5
    for i in range(n):
        y0, y1 = -0.62 + 1.32 * i / n, -0.62 + 1.32 * (i + 1) / n
        z0, z1 = 2.38 + 0.12 * math.sin(math.pi * i / n), 2.38 + 0.12 * math.sin(math.pi * (i + 1) / n)
        obox(g, (0, (y0 + y1) / 2, (z0 + z1) / 2 + 0.02), (1.5, 0, 0), (0, (y1 - y0) / 2, (z1 - z0) / 2), (0, 0, 0.02), PM("Kirmizi", "#b93a34"))
    kutu(g, -1.5, 1.5, -0.66, -0.6, 2.3, 2.42, kr, atla=())                              # ön alınlık (hat numaraları)
    iz(g, C((-1.5, -0.66), (1, 0), (0, -1), 3.0), 0.3, 2.7, 2.33, 2.4, PM("Yazi", "#fff6dc"), 0.006)
    levha(g, [(-1.32, 0.55, 0.35), (1.32, 0.55, 0.35), (1.32, 0.55, 2.3), (-1.32, 0.55, 2.3)], CAM2, cift=True)      # arka cam
    levha(g, [(-1.35, -0.42, 0.35), (-1.35, 0.52, 0.35), (-1.35, 0.52, 2.3), (-1.35, -0.42, 2.3)], CAM2, cift=True)  # yan cam
    for z in (0.35, 1.3, 2.3):
        kutu(g, -1.35, 1.35, 0.53, 0.57, z - 0.025, z + 0.025, kr, atla=())
    c = C((1.385, 0.5), (0, -1), (1, 0), 0.9)                                            # yan reklam panosu
    c.kutu(g, 0.0, 0.9, -0.07, 0.0, 0.35, 2.3, PM("Metal", "#4f565e"), arka=True)
    for s, cc in ((1, c), (-1, C((1.315, -0.4), (0, 1), (-1, 0), 0.9))):
        iz(g, cc, 0.06, 0.84, 0.45, 2.2, PM("Vitrin", "#f6ecc9"), 0.004)
        iz(g, cc, 0.12, 0.78, 1.3, 2.1, PM("Iz", "#3f7d74" if s > 0 else "#e8607a"), 0.008)
        iz(g, cc, 0.16, 0.7, 0.75, 0.88, PM("Iz", "#34333a"), 0.008)
        iz(g, cc, 0.16, 0.56, 0.58, 0.68, PM("Iz", "#34333a"), 0.008)
    kutu(g, -1.2, 0.9, 0.2, 0.46, 0.5, 0.56, kr, atla=())                                # oturma tahtası
    for sx in (-1.0, 0.7):
        kutu(g, sx - 0.03, sx + 0.03, 0.3, 0.36, 0.0, 0.5, DEMIR_S)
    kutu(g, -0.95, -0.4, 0.5, 0.52, 1.05, 1.9, PM("Afis", "#fbf7ee"), atla=())           # hat haritası
    iz(g, C((-0.95, 0.5), (1, 0), (0, -1), 0.55), 0.05, 0.5, 1.5, 1.82, PM("Iz", "#c8413a"), 0.004)
    # durak direği: yuvarlak levha (roundel) + hat çizelgesi
    torna(g, 2.0, -0.3, [(0.09, 0.0), (0.09, 0.06), (0.045, 0.1), (0.04, 2.95), (0.0, 3.0)], 8, PM("Demir_Iz", "#3b3a42"), kapak=(False, False), kabuk=KB_DOKME)
    kutu(g, 2.04, 2.62, -0.325, -0.275, 2.3, 2.88, SILME, atla=())
    for s in (-1, 1):
        y = -0.3 + s * 0.028
        pts = [(2.33 + 0.2 * math.cos(2 * math.pi * i / 12) * s, y, 2.6 + 0.2 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
        levha(g, pts[::-1], PM("Iz", "#c8413a"))
        pts = [(2.33 + 0.12 * math.cos(2 * math.pi * i / 12) * s, y + s * 0.003, 2.6 + 0.12 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
        levha(g, pts[::-1], PM("Iz", "#fbf7ee"))
        levha(g, [(2.07, y + s * 0.006, 2.56), (2.59, y + s * 0.006, 2.56), (2.59, y + s * 0.006, 2.64), (2.07, y + s * 0.006, 2.64)][::(-1 if s > 0 else 1)], PM("Iz", "#27386b"))
    kutu(g, 1.9, 2.1, -0.36, -0.33, 1.1, 1.75, SILME, atla=())
    iz(g, C((1.9, -0.36), (1, 0), (0, -1), 0.2), 0.02, 0.18, 1.14, 1.71, PM("Iz", "#f4efe2"), 0.004)


def _durak_hafif(g):
    for sx in (-1.35, 1.35):
        kutu(g, sx - 0.04, sx + 0.04, 0.5, 0.58, 0.0, 2.38, KIRMIZI)
    kutu(g, -1.5, 1.5, -0.66, 0.7, 2.38, 2.48, KIRMIZI, atla=())
    levha(g, [(-1.32, 0.55, 0.35), (1.32, 0.55, 0.35), (1.32, 0.55, 2.3), (-1.32, 0.55, 2.3)], CAM2, cift=True)
    kutu(g, 1.96, 2.04, -0.34, -0.26, 0.0, 3.0, DEMIR_S)


PARCA_HAFIF["durak"] = _durak_hafif


# ---------------------------------------------------------------- çeşme, heykel, gölet

def su_perdesi(g, x, y, r0, z0, r1, z1, n=12, bol=4, mat=None, aralik=0.26):
    """Kâse kenarından dökülen su perdesi: n şerit, her şerit düşey 'bol' bölmeli (akış dalgası köşelerde görünür)."""
    for k in range(n):
        a0 = 2 * math.pi * (k + 0.5 - aralik / 2) / n
        a1 = 2 * math.pi * (k + 0.5 + aralik / 2) / n
        g.sid += 1
        for j in range(bol):
            f0, f1 = j / float(bol), (j + 1) / float(bol)
            ra, rb = r0 + (r1 - r0) * f0 ** 0.6, r0 + (r1 - r0) * f1 ** 0.6
            za, zb = z0 + (z1 - z0) * f0 * f0, z0 + (z1 - z0) * f1 * f1
            pts = [(x + math.cos(a0) * ra, y + math.sin(a0) * ra, za), (x + math.cos(a1) * ra, y + math.sin(a1) * ra, za),
                   (x + math.cos(a1) * rb, y + math.sin(a1) * rb, zb), (x + math.cos(a0) * rb, y + math.sin(a0) * rb, zb)]
            m = mat or (SU_KOPUK if j == bol - 1 else SU_AKIS)
            g.yuz(pts, m)
            g.yuz(pts[::-1], m)
        g.sid += 1


def su_yuzeyi(g, x, y, r, z, n=12, halka=2):
    """Yatay su yüzeyi (halka halka bölünmüş: köşe dalgası görünsün) + iki ince köpük halkası."""
    g.sid += 1
    for h in range(halka):
        ra, rb = r * h / float(halka), r * (h + 1) / float(halka)
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            if h == 0:
                g.yuz([(x, y, z), (x + math.cos(a0) * rb, y + math.sin(a0) * rb, z), (x + math.cos(a1) * rb, y + math.sin(a1) * rb, z)], SU_YUZEY)
            else:
                g.yuz([(x + math.cos(a0) * ra, y + math.sin(a0) * ra, z), (x + math.cos(a0) * rb, y + math.sin(a0) * rb, z),
                       (x + math.cos(a1) * rb, y + math.sin(a1) * rb, z), (x + math.cos(a1) * ra, y + math.sin(a1) * ra, z)], SU_YUZEY)
    g.sid += 1


def su_halkasi(g, x, y, r, z, n=10, w=0.035):
    g.sid += 1
    for k in range(n):
        if k % 3 == 2:
            continue
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        g.yuz([(x + math.cos(a0) * r, y + math.sin(a0) * r, z), (x + math.cos(a0) * (r + w), y + math.sin(a0) * (r + w), z),
               (x + math.cos(a1) * (r + w), y + math.sin(a1) * (r + w), z), (x + math.cos(a1) * r, y + math.sin(a1) * r, z)], SU_KOPUK)
    g.sid += 1


@_cevre("Çeşme (üç katlı Victoria fıskiyesi, sekizgen havuz; Ø 3,2 m, 2,9 m)", "donati:fiskiye")
def cesme(g):
    ts, ts2 = PM("Tas_Iz", "#d6d0c2"), PM("Tas_Iz", "#c2bbac")
    kb = kabuk_mat(ts)
    # sekizgen havuz duvarı + silmeli üst taş
    torna(g, 0, 0, [(1.62, 0.0), (1.62, 0.1), (1.54, 0.14), (1.54, 0.46), (1.64, 0.5), (1.64, 0.58), (1.36, 0.58), (1.36, 0.3)], 8, PORTLAND, kapak=(False, False), yum=False)
    for k in range(8):                                           # havuz duvarında kabartma panolar
        a0, a1 = 2 * math.pi * (k + 0.5) / 8 + 0.12, 2 * math.pi * (k + 1.5) / 8 - 0.12
        levha(g, [(math.cos(a0) * 1.44, math.sin(a0) * 1.44, 0.2), (math.cos(a1) * 1.44, math.sin(a1) * 1.44, 0.2),
                  (math.cos(a1) * 1.44, math.sin(a1) * 1.44, 0.4), (math.cos(a0) * 1.44, math.sin(a0) * 1.44, 0.4)], PM("Tas_Iz", "#bdb6a6"))
    su_yuzeyi(g, 0, 0, 1.37, 0.44, 8, 3)
    # gövde: kaide, alt kâse, boyun, üst kâse, tepe
    torna(g, 0, 0, [(0.42, 0.3), (0.42, 0.56), (0.3, 0.62), (0.2, 0.78), (0.16, 1.0), (0.22, 1.06), (0.5, 1.16), (0.86, 1.3), (0.92, 1.34), (0.92, 1.4), (0.8, 1.4)],
          16, ts, kapak=(False, False), kabuk=kb)
    su_yuzeyi(g, 0, 0, 0.8, 1.37, 12, 2)
    torna(g, 0, 0, [(0.16, 1.3), (0.12, 1.5), (0.1, 1.84), (0.14, 1.9), (0.3, 1.98), (0.48, 2.08), (0.52, 2.11), (0.52, 2.16), (0.44, 2.16)],
          12, ts, kapak=(False, False), kabuk=kb)
    su_yuzeyi(g, 0, 0, 0.44, 2.13, 10, 1)
    torna(g, 0, 0, [(0.09, 2.08), (0.07, 2.3), (0.11, 2.36), (0.13, 2.46), (0.07, 2.56), (0.05, 2.62)], 8, ts2, kapak=(False, True), kabuk=kb)
    # su: tepe fıskiyesi, iki kâseden dökülen perdeler, havuzda halkalar
    for k in range(5):
        a = 2 * math.pi * k / 5
        yol = [(math.cos(a) * 0.03, math.sin(a) * 0.03, 2.62), (math.cos(a) * 0.1, math.sin(a) * 0.1, 2.86), (math.cos(a) * 0.22, math.sin(a) * 0.22, 2.84),
               (math.cos(a) * 0.32, math.sin(a) * 0.32, 2.6), (math.cos(a) * 0.38, math.sin(a) * 0.38, 2.2)]
        g.sid += 1
        te = (-math.sin(a) * 0.022, math.cos(a) * 0.022, 0)
        for i in range(len(yol) - 1):
            pts = [B.sub(yol[i], te), B.add(yol[i], te), B.add(yol[i + 1], te), B.sub(yol[i + 1], te)]
            g.yuz(pts, SU_KOPUK if i < 2 else SU_AKIS)
            g.yuz(pts[::-1], SU_KOPUK if i < 2 else SU_AKIS)
        g.sid += 1
    su_perdesi(g, 0, 0, 0.53, 2.14, 0.66, 1.4, 10, 4)
    su_perdesi(g, 0, 0, 0.93, 1.38, 1.1, 0.46, 14, 5)
    for r in (0.62, 1.08, 1.2):
        su_halkasi(g, 0, 0, r, 0.447 if r > 1.0 else 1.375 if r < 0.7 else 0.447, 12)


def _cesme_hafif(g):
    dsil(g, 0, 0, 0, 0.58, 1.62, 8, PORTLAND, kapak=(False, True), kapak_mat=SU_YUZEY)
    dsil(g, 0, 0, 0.58, 1.3, 0.3, 6, PM("Tas_Iz", "#d6d0c2"), r1=0.2, kapak=(False, False))
    dsil(g, 0, 0, 1.3, 1.4, 0.7, 8, PM("Tas_Iz", "#d6d0c2"), r1=0.92, kapak=(False, True), kapak_mat=SU_YUZEY)
    dsil(g, 0, 0, 1.4, 2.6, 0.12, 6, PM("Tas_Iz", "#d6d0c2"), kapak=(False, True))
    dsil(g, 0, 0, 2.08, 2.16, 0.4, 8, PM("Tas_Iz", "#d6d0c2"), r1=0.52, kapak=(False, True), kapak_mat=SU_YUZEY)


PARCA_HAFIF["cesme"] = _cesme_hafif


@_cevre("İçme çeşmesi (dökme demir, Victoria; 1,5 m)", "donati:cesme")
def cesme_icme(g):
    yes = PM("Demir_Iz", "#3f5f52")
    kb = kabuk_mat(yes)
    kutu(g, -0.4, 0.4, -0.4, 0.4, 0.0, 0.1, PORTLAND2)
    torna(g, 0, 0, [(0.28, 0.1), (0.28, 0.2), (0.2, 0.26), (0.17, 0.7), (0.22, 0.76), (0.34, 0.86), (0.36, 0.9), (0.36, 0.94), (0.3, 0.94)], 8, yes, kapak=(False, False), kabuk=kb)
    su_yuzeyi(g, 0, 0, 0.3, 0.92, 8, 1)
    torna(g, 0, 0, [(0.1, 0.88), (0.08, 1.2), (0.12, 1.24), (0.12, 1.3), (0.05, 1.38), (0.07, 1.44), (0.0, 1.52)], 8, yes, kapak=(False, False), kabuk=kb)
    for s in (-1, 1):                                            # iki aslan ağzı lüle + ince su
        cubuk(g, (s * 0.08, 0, 1.12), (s * 0.17, 0, 1.1), 0.04, PM("Pirinc", "#d9b45a"))
        pts = [(s * 0.17, -0.012, 1.1), (s * 0.17, 0.012, 1.1), (s * 0.22, 0.012, 0.93), (s * 0.22, -0.012, 0.93)]
        g.yuz(pts, SU_AKIS)
        g.yuz(pts[::-1], SU_AKIS)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        levha(g, [(math.cos(a - 0.14) * 0.203, math.sin(a - 0.14) * 0.203, 0.3), (math.cos(a + 0.14) * 0.203, math.sin(a + 0.14) * 0.203, 0.3),
                  (math.cos(a + 0.14) * 0.178, math.sin(a + 0.14) * 0.178, 0.66), (math.cos(a - 0.14) * 0.178, math.sin(a - 0.14) * 0.178, 0.66)], PM("Demir_Iz", "#4d7062"))


@_cevre("Heykel (bronz, pelerinli figür; silmeli taş kaide, 3,4 m)", "donati:heykel")
def heykel(g):
    br, br2 = PM("Bronz_Iz", "#7fa89a"), PM("Bronz_Iz", "#6a9285")
    kb = kabuk_mat(br)
    kutu(g, -0.75, 0.75, -0.75, 0.75, 0.0, 0.16, PORTLAND2)
    kutu(g, -0.62, 0.62, -0.62, 0.62, 0.16, 0.3, PORTLAND)
    kutu(g, -0.46, 0.46, -0.46, 0.46, 0.3, 1.42, PORTLAND)
    kutu(g, -0.54, 0.54, -0.54, 0.54, 1.42, 1.5, PORTLAND2, atla=())
    kutu(g, -0.58, 0.58, -0.58, 0.58, 1.5, 1.58, PM("Tas", "#efebe1"), atla=())
    for n in YON:
        cy = kare_yuz(n, 0.46)
        iz(g, cy, 0.12, 0.8, 0.46, 1.26, IZ_TAS, 0.006)
    iz(g, kare_yuz(YON[0], 0.46), 0.24, 0.68, 0.7, 1.0, PM("Iz", "#7fa89a"), 0.012)       # bronz levha
    # figür: pelerin (torna), gövde, baş, uzanmış kol, baston
    torna(g, 0, 0.02, [(0.3, 1.58), (0.26, 1.9), (0.2, 2.4), (0.17, 2.7), (0.2, 2.86), (0.16, 3.0), (0.07, 3.04)], 8, br, kapak=(True, True), kabuk=kb)
    f0 = len(g.f)
    top(g, (0, 0.0, 3.18), 0.13, 0.14, 0.16, br)
    _yum(g, f0)
    torna(g, 0, 0, [(0.2, 3.26), (0.2, 3.28), (0.12, 3.3), (0.11, 3.4), (0.0, 3.42)], 8, br2, kapak=(True, False))          # şapka
    boru9(g, [(0.17, -0.02, 2.92), (0.34, -0.2, 2.86), (0.4, -0.42, 3.05)], [0.07, 0.055, 0.045], 5, br, kabuk=kb)           # uzanan kol
    boru9(g, [(-0.18, -0.02, 2.9), (-0.27, -0.1, 2.5), (-0.3, -0.2, 2.24)], [0.07, 0.055, 0.045], 5, br, kabuk=kb)
    cubuk(g, (-0.3, -0.24, 2.26), (-0.34, -0.34, 1.58), 0.03, br2)                       # baston
    f0 = len(g.f)
    top(g, (0.05, 0.02, 3.5), 0.07, 0.11, 0.06, PM("Tuy_Iz", "#b9bec4"))                 # kafasına konmuş güvercin
    top(g, (0.05, -0.08, 3.55), 0.04, 0.045, 0.04, PM("Tuy_Iz", "#9aa3ab"))
    _yum(g, f0)


def _heykel_hafif(g):
    kutu(g, -0.6, 0.6, -0.6, 0.6, 0.0, 0.3, PORTLAND2)
    kutu(g, -0.46, 0.46, -0.46, 0.46, 0.3, 1.58, PORTLAND)
    dsil(g, 0, 0, 1.58, 3.05, 0.3, 6, PM("Bronz_Iz", "#7fa89a"), r1=0.16, kapak=(False, True))
    top(g, (0, 0, 3.2), 0.14, 0.14, 0.16, PM("Bronz_Iz", "#7fa89a"))


PARCA_HAFIF["heykel"] = _heykel_hafif

SAZ = [PM("Saz_Saz_Iz", h) for h in ("#8fae6a", "#7a9a5c", "#a9c07a")]
SAZ_BAS = PM("Saz_Saz_Iz", "#7a5a40")
NILUFER = [PM("Nilufer_Akis_Iz", h) for h in ("#7fb07a", "#6c9c6f")]


def saz_demeti(g, x, y, z, rnd, n=7, boy=1.5, yay_=0.16):
    """Saz / kamış demeti: iki yüzlü, sivrilen, hafif eğik yapraklar (üç bölmeli: eğilme köşelerde görünür) + kahve başaklar."""
    g.sid += 1
    for i in range(n):
        a = rnd.uniform(0, 6.283)
        ox, oy = x + math.cos(a) * rnd.uniform(0, yay_), y + math.sin(a) * rnd.uniform(0, yay_)
        L = boy * rnd.uniform(0.65, 1.1)
        eg = rnd.uniform(0.05, 0.28) * L
        w = rnd.uniform(0.02, 0.032)
        te = (-math.sin(a + 1.2) * w, math.cos(a + 1.2) * w, 0.0)
        m = SAZ[i % 3]
        onceki = (ox, oy, z)
        ow = 1.0
        for j in range(1, 4):
            f = j / 3.0
            p = (ox + math.cos(a) * eg * f * f, oy + math.sin(a) * eg * f * f, z + L * f)
            nw = 1.0 - f * 0.95
            pts = [B.sub(onceki, B.mul(te, ow)), B.add(onceki, B.mul(te, ow)), B.add(p, B.mul(te, nw)), B.sub(p, B.mul(te, nw))] if j < 3 else \
                  [B.sub(onceki, B.mul(te, ow)), B.add(onceki, B.mul(te, ow)), p]
            g.yuz(pts, m)
            g.yuz(pts[::-1], m)
            onceki, ow = p, nw
        if i % 3 == 0:                                           # başak (kamış kedisi)
            p0 = (ox + math.cos(a) * eg * 0.55, oy + math.sin(a) * eg * 0.55, z + L * 0.78)
            silindir(g, p0, (p0[0] + math.cos(a) * eg * 0.1, p0[1] + math.sin(a) * eg * 0.1, p0[2] + 0.22), 0.028, 0.02, 4, SAZ_BAS)
    g.sid += 1


def nilufer(g, x, y, z, r, rnd, cicek=False):
    """Nilüfer yaprağı (bir dilimi eksik daire), isteğe bağlı beyaz-pembe çiçek."""
    a0 = rnd.uniform(0, 6.283)
    g.sid += 1
    pts = [(x, y, z)] + [(x + math.cos(a0 + 5.5 * k / 8) * r, y + math.sin(a0 + 5.5 * k / 8) * r, z) for k in range(9)]
    g.yuz(pts, NILUFER[int(r * 100) % 2])
    if cicek:
        for k in range(5):
            b = 2 * math.pi * k / 5
            g.yuz([(x, y, z + 0.02), (x + math.cos(b) * 0.09, y + math.sin(b) * 0.09, z + 0.07), (x + math.cos(b + 1.0) * 0.09, y + math.sin(b + 1.0) * 0.09, z + 0.07)],
                  PM("Nilufer_Akis_Iz", "#fbe9ee" if k % 2 else "#f3bccb"))
    g.sid += 1


@_cevre("Arsa zemini: gölet (bir hücre; taş kenarlı, nilüferli, sazlı)")
def arsa_gol(g):
    rnd = random.Random(41)
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.02, ARSA_TAS)
    g.sid += 1
    nb = 4                                                       # su yüzeyi 4 × 4 bölmeli (dalga köşelerde görünür); komşu hücreyle birleşir
    for i in range(nb):
        for j in range(nb):
            x0, x1 = -e + 0.22 + (HUCRE - 0.44) * i / nb, -e + 0.22 + (HUCRE - 0.44) * (i + 1) / nb
            y0, y1 = -e + 0.22 + (HUCRE - 0.44) * j / nb, -e + 0.22 + (HUCRE - 0.44) * (j + 1) / nb
            g.yuz([(x0, y0, 0.05), (x1, y0, 0.05), (x1, y1, 0.05), (x0, y1, 0.05)], SU_YUZEY)
    g.sid += 1
    for k in range(18):                                          # düzensiz kenar taşları
        f = k / 18.0 * 4
        s, t = int(f), f - int(f)
        u = -e + 0.13 + (HUCRE - 0.26) * t
        x, y = ((u, -e + 0.13), (e - 0.13, u), (-u, e - 0.13), (-e + 0.13, -u))[s]
        f0 = len(g.f)
        top(g, (x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), 0.04), rnd.uniform(0.2, 0.3), rnd.uniform(0.14, 0.2), rnd.uniform(0.08, 0.13),
            (ARSA_TAS2, PM("Tas_Iz", "#bdb6a6"), PM("Tas_Iz", "#d6d0c2"))[k % 3], rnd, 0.15)
        _yum(g, f0)
    for i in range(4):
        nilufer(g, rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.056, rnd.uniform(0.14, 0.24), rnd, i == 0)
    saz_demeti(g, -e + 0.5, e - 0.5, 0.05, rnd, 6, 1.1)
    su_halkasi(g, 0.3, -0.2, 0.3, 0.054, 10, 0.03)


def _arsa_gol_hafif(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.02, ARSA_TAS)
    levha(g, [(-e + 0.22, -e + 0.22, 0.05), (e - 0.22, -e + 0.22, 0.05), (e - 0.22, e - 0.22, 0.05), (-e + 0.22, e - 0.22, 0.05)], SU_YUZEY)


PARCA_HAFIF["arsa_gol"] = _arsa_gol_hafif


# ---------------------------------------------------------------- trafik: lamba, levhalar, belisha

_DIREK = PM("Metal_Iz", "#7d8590")
KB_DIREK = kabuk_mat(_DIREK)


@_cevre("Trafik lambası (İngiliz tipi: beyaz çerçeveli siyah kafa, yaya lambası, bas-geç kutusu)", "donati:trafik_lambasi")
def trafik_lambasi(g):
    torna(g, 0, 0, [(0.12, 0.0), (0.12, 0.1), (0.06, 0.16), (0.055, 3.5), (0.07, 3.52), (0.0, 3.58)], 8, _DIREK, kapak=(False, False), kabuk=KB_DIREK)
    kutu(g, -0.24, 0.24, -0.1, -0.06, 2.35, 3.5, SILME, atla=())                         # beyaz arka levha
    kutu(g, -0.17, 0.17, -0.3, -0.1, 2.45, 3.42, DEMIR_S)
    for i, h in enumerate(("#e0453a", "#f2b23a", "#4fb36a")):
        z = 3.24 - i * 0.3
        silindir(g, (0, -0.3, z), (0, -0.315, z), 0.1, 0.1, 10, PM("Isik", h), kapak=(False, True))
        for k in range(5):                                       # siperlik (üst yarım halka)
            a0, a1 = math.pi * k / 5, math.pi * (k + 1) / 5
            pts = [(math.cos(a0) * 0.115, -0.3, z + math.sin(a0) * 0.115), (math.cos(a1) * 0.115, -0.3, z + math.sin(a1) * 0.115),
                   (math.cos(a1) * 0.115, -0.44, z + math.sin(a1) * 0.115 - 0.02), (math.cos(a0) * 0.115, -0.44, z + math.sin(a0) * 0.115 - 0.02)]
            g.yuz(pts, IZ_DEMIR)
            g.yuz(pts[::-1], IZ_DEMIR)
    kutu(g, 0.08, 0.36, -0.14, 0.06, 1.75, 2.25, DEMIR_S)                                # yaya lambası (yana bakar)
    for i, h in enumerate(("#e0453a", "#4fb36a")):
        kutu(g, 0.36, 0.37, -0.1, 0.02, 2.03 - i * 0.22, 2.19 - i * 0.22, PM("Isik", h), atla=())
    kutu(g, -0.08, 0.08, -0.14, -0.05, 1.0, 1.24, PM("Boya", "#f0c94a"))                 # bas-geç kutusu
    kutu(g, -0.03, 0.03, -0.15, -0.14, 1.05, 1.1, IZ_DEMIR, atla=())


def _levha9(g, sekil):
    torna(g, 0, 0, [(0.08, 0.0), (0.08, 0.05), (0.04, 0.09), (0.038, 2.75), (0.0, 2.79)], 6, _DIREK, kapak=(False, False), kabuk=KB_DIREK)
    y = -0.05
    kirmizi, beyaz, mavi, siyah = PM("Levha", "#c8413a"), PM("Iz", "#fbf7ee"), PM("Levha", "#3f6fb0"), PM("Iz", "#34333a")

    def cok(n, r, zc, mat, yy, faz=0.0, sx=1.0):
        pts = [(math.cos(2 * math.pi * k / n + faz) * r * sx, yy, zc + math.sin(2 * math.pi * k / n + faz) * r) for k in range(n)]
        levha(g, pts if sx > 0 else pts[::-1], mat)
    if sekil == "dur":
        cok(8, 0.36, 2.32, kirmizi, y, math.pi / 8)
        cok(8, 0.36, 2.32, PM("Metal", "#9aa3ab"), y + 0.012, math.pi / 8, -1.0)
        cok(8, 0.31, 2.32, beyaz, y - 0.004, math.pi / 8)
        cok(8, 0.285, 2.32, PM("Iz", "#c8413a"), y - 0.008, math.pi / 8)
        for k, (u0, u1) in enumerate(((-0.2, -0.12), (-0.08, 0.0), (0.04, 0.12), (0.16, 0.22))):       # S T O P
            levha(g, [(u0, y - 0.012, 2.25), (u1, y - 0.012, 2.25), (u1, y - 0.012, 2.39), (u0, y - 0.012, 2.39)], beyaz)
    elif sekil == "yol_ver":
        ucg = lambda r, yy: [(-r, yy, 2.62), (0.0, yy, 2.62 - r * 1.73), (r, yy, 2.62)]
        levha(g, ucg(0.4, y), kirmizi)
        levha(g, ucg(0.4, y + 0.012)[::-1], PM("Metal", "#9aa3ab"))
        levha(g, [(-0.3, y - 0.004, 2.565), (0.0, y - 0.004, 2.565 - 0.3 * 1.73), (0.3, y - 0.004, 2.565)], beyaz)
        levha(g, [(-0.15, y - 0.008, 2.44), (0.15, y - 0.008, 2.44), (0.15, y - 0.008, 2.49), (-0.15, y - 0.008, 2.49)], siyah)
        levha(g, [(-0.09, y - 0.008, 2.34), (0.09, y - 0.008, 2.34), (0.09, y - 0.008, 2.39), (-0.09, y - 0.008, 2.39)], siyah)
    else:
        kutu(g, -0.3, 0.3, y, y + 0.012, 2.02, 2.68, PM("Metal", "#9aa3ab"), atla=())
        levha(g, [(-0.3, y - 0.002, 2.02), (0.3, y - 0.002, 2.02), (0.3, y - 0.002, 2.68), (-0.3, y - 0.002, 2.68)], mavi)
        levha(g, [(-0.27, y - 0.004, 2.05), (0.27, y - 0.004, 2.05), (0.27, y - 0.004, 2.065), (-0.27, y - 0.004, 2.065)], beyaz)
        levha(g, [(-0.27, y - 0.004, 2.635), (0.27, y - 0.004, 2.635), (0.27, y - 0.004, 2.65), (-0.27, y - 0.004, 2.65)], beyaz)
        if sekil == "park":                                      # beyaz P
            for (a, b, c, d) in ((-0.12, -0.04, 2.14, 2.56), (-0.04, 0.12, 2.48, 2.56), (-0.04, 0.12, 2.32, 2.4), (0.07, 0.15, 2.36, 2.52)):
                levha(g, [(a, y - 0.006, c), (b, y - 0.006, c), (b, y - 0.006, d), (a, y - 0.006, d)], beyaz)
        else:                                                    # beyaz üçgen içinde yaya + zebra çizgileri
            levha(g, [(-0.22, y - 0.006, 2.14), (0.22, y - 0.006, 2.14), (0.0, y - 0.006, 2.56)], beyaz)
            levha(g, [(-0.03, y - 0.008, 2.3), (0.03, y - 0.008, 2.3), (0.03, y - 0.008, 2.42), (-0.03, y - 0.008, 2.42)], siyah)
            cok(6, 0.035, 2.46, siyah, y - 0.008)
            for u in (-0.12, 0.0, 0.12):
                levha(g, [(u - 0.04, y - 0.008, 2.17), (u + 0.04, y - 0.008, 2.17), (u + 0.04, y - 0.008, 2.2), (u - 0.04, y - 0.008, 2.2)], siyah)
    for z in (2.2, 2.5):
        kutu(g, -0.05, 0.05, y + 0.012, 0.05, z - 0.015, z + 0.015, PM("Metal", "#7d8590"), atla=())


@_cevre("Trafik işareti: dur (sekizgen)", "donati:isaret_dur")
def isaret_dur(g):
    _levha9(g, "dur")


@_cevre("Trafik işareti: yol ver (ters üçgen)", "donati:isaret_yol_ver")
def isaret_yol_ver(g):
    _levha9(g, "yol_ver")


@_cevre("Trafik işareti: yaya geçidi", "donati:isaret_yaya")
def isaret_yaya(g):
    _levha9(g, "yaya")


@_cevre("Trafik işareti: park yeri", "donati:isaret_park")
def isaret_park(g):
    _levha9(g, "park")


@_cevre("Belisha feneri (zebra geçidi; siyah-beyaz direk, turuncu küre; 2,7 m)")
def belisha(g):
    sy, by = PM("Demir_Iz", "#3b3a42"), PM("Silme_Iz", "#fbf7ee")
    prof = [(0.1, 0.0), (0.1, 0.06), (0.055, 0.1)] + [(0.05, 0.1 + 0.39 * (i + 1)) for i in range(6)]
    torna(g, 0, 0, prof, 8, [sy, sy] + [sy if i % 2 == 0 else by for i in range(6)], kapak=(False, True), kabuk=KB_DOKME)
    f0 = len(g.f)
    top(g, (0, 0, 2.6), 0.19, 0.19, 0.19, PM("Isik", "#f7a83e"))
    _yum(g, f0)
    torna(g, 0, 0, [(0.07, 2.42), (0.09, 2.45), (0.07, 2.48)], 8, sy, kapak=(False, False))


# ---------------------------------------------------------------- altyapı: trafo, geri dönüşüm, şarj, elektrik direği

@_cevre("Trafo kutusu (yeşil sac dolap, panjurlu, beton kaideli)", "donati:trafo")
def trafo(g):
    ys, ys2 = PM("Metal", "#4f7a5f"), PM("Metal", "#5d8a6c")
    kutu(g, -0.68, 0.68, -0.4, 0.4, 0.0, 0.12, PM("Beton", "#c9c5bc"))
    kutu(g, -0.6, 0.6, -0.32, 0.32, 0.12, 1.42, ys)
    kati(g, [(-0.66, -0.38, 1.42), (0.66, -0.38, 1.42), (0.66, 0.38, 1.42), (-0.66, 0.38, 1.42), (-0.6, -0.3, 1.5), (0.6, -0.3, 1.5), (0.6, 0.3, 1.5), (-0.6, 0.3, 1.5)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [0, 1, 2, 3]], PM("Metal", "#7d8590"), ic=(0, 0, 1.44))
    c = C((-0.6, -0.32), (1, 0), (0, -1), 1.2)
    for u0 in (0.05, 0.62):
        c.kutu(g, u0, u0 + 0.53, 0.0, 0.015, 0.2, 1.36, ys2, arka=True)
        for k in range(5):                                       # havalandırma panjuru
            iz(g, c, u0 + 0.08, u0 + 0.45, 0.3 + k * 0.07, 0.33 + k * 0.07, PM("Iz", "#3d5f4a"), 0.02)
        c.kutu(g, u0 + (0.44 if u0 < 0.3 else 0.04), u0 + (0.49 if u0 < 0.3 else 0.09), 0.015, 0.04, 0.78, 0.9, PM("Metal", "#9aa3ab"), arka=True)
    cokgen(g, c, [(0.78, 1.0), (1.0, 1.0), (0.89, 1.2)], PM("Iz", "#f5c84a"), 0.02)       # tehlike üçgeni
    iz(g, c, 0.875, 0.905, 1.05, 1.13, IZ_DEMIR, 0.024)


@_cevre("Geri dönüşüm kumbaraları (üç çan kumbara)", "donati:geri_donusum")
def geri_donusum(g):
    for i, h in enumerate(("#4f8a5a", "#4f6f9a", "#d9a441")):
        x = -0.95 + i * 0.95
        m = PM("Metal_Iz", h)
        torna(g, x, 0, [(0.36, 0.0), (0.4, 0.08), (0.42, 0.9), (0.38, 1.2), (0.26, 1.42), (0.1, 1.52), (0.06, 1.56), (0.07, 1.62), (0.0, 1.66)], 12, m, kapak=(False, False), kabuk=kabuk_mat(m))
        torna(g, x, 0, [(0.425, 0.5), (0.43, 0.56)], 12, PM("Iz", "#fbf7ee"), kapak=(False, False), yum=False)
        for a in (-math.pi / 2, math.pi / 2):                    # atma delikleri (lastik conta)
            cx, cy = x + math.cos(a) * 0.405, math.sin(a) * 0.405
            pts = [(cx + math.cos(2 * math.pi * k / 8) * 0.09, cy + math.sin(a) * 0.012, 1.02 + math.sin(2 * math.pi * k / 8) * 0.09) for k in range(8)]
            levha(g, pts[::-1] if math.sin(a) > 0 else pts, IZ_DEMIR)
        cubuk(g, (x, 0, 1.62), (x, 0, 1.74), 0.03, DEMIR_S)
        boru9(g, [(x - 0.07, 0, 1.72), (x - 0.05, 0, 1.8), (x + 0.05, 0, 1.8), (x + 0.07, 0, 1.72)], 0.014, 4, DOKME)


@_cevre("Elektrikli araç şarj istasyonu", "donati:sarj")
def sarj(g):
    by, gr = PM("Metal", "#e8ecef"), PM("Metal", "#5f6670")
    kutu(g, -0.2, 0.2, -0.14, 0.14, 0.0, 0.08, gr)
    kati(g, [(-0.16, -0.1, 0.08), (0.16, -0.1, 0.08), (0.16, 0.1, 0.08), (-0.16, 0.1, 0.08), (-0.16, -0.12, 1.38), (0.16, -0.12, 1.38), (0.16, 0.1, 1.5), (-0.16, 0.1, 1.5)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], by, ic=(0, 0, 0.8))
    c = C((-0.16, -0.112), (1, 0), (0, -1), 0.32)
    iz(g, c, 0.04, 0.28, 0.95, 1.26, PM("Isik", "#9fe0c0"), 0.006)                        # ekran
    iz(g, c, 0.07, 0.25, 1.05, 1.08, PM("Iz", "#3fa86a"), 0.01)
    iz(g, c, 0.07, 0.19, 1.13, 1.16, PM("Iz", "#3fa86a"), 0.01)
    iz(g, c, 0.0, 0.32, 0.82, 0.86, PM("Iz", "#3fa86a"), 0.004)
    kutu(g, 0.16, 0.22, -0.06, 0.04, 0.72, 0.9, gr)                                      # tabanca yuvası
    boru9(g, [(0.2, -0.02, 0.74), (0.34, -0.06, 0.45), (0.36, -0.1, 0.16), (0.26, -0.1, 0.1), (0.2, -0.06, 0.3)], 0.018, 5, PM("Lastik_Iz", "#3d3b42"))


@_cevre("Elektrik direği (ahşap; travers, izolatörler, trafo, payanda; 8 m)", "donati:elektrik_diregi")
def elektrik_diregi(g):
    ah = PM("Ahsap_Iz", "#7a5a44")
    torna(g, 0, 0, [(0.15, 0.0), (0.135, 1.0), (0.1, 8.0)], 8, ah, kapak=(False, True), kabuk=kabuk_mat(ah))
    for z, w in ((7.3, 1.05), (6.6, 0.8)):
        kutu(g, -w, w, -0.16, -0.08, z, z + 0.12, PM("Ahsap", "#6a4d3a"))
        for s in (-1, 1):
            cubuk(g, (s * w * 0.72, -0.12, z), (0, -0.12, z - 0.5), 0.035, DEMIR_S)
        for x in ((-w + 0.12, -w * 0.45, w * 0.45, w - 0.12) if z > 7 else (-w + 0.12, w - 0.12)):
            cubuk(g, (x, -0.12, z + 0.12), (x, -0.12, z + 0.22), 0.025, DEMIR_S)
            torna(g, x, -0.12, [(0.04, z + 0.2), (0.06, z + 0.24), (0.04, z + 0.28), (0.055, z + 0.32), (0.0, z + 0.36)], 6, PM("Seramik_Iz", "#e8e4dc"), kapak=(True, False))
    torna(g, 0.3, 0, [(0.17, 5.5), (0.19, 5.56), (0.19, 6.1), (0.15, 6.16)], 8, PM("Metal_Iz", "#7d8590"), kapak=(True, True), kabuk=KB_DIREK)        # trafo kazanı
    kutu(g, 0.05, 0.2, -0.04, 0.04, 5.7, 5.95, DEMIR_S, atla=())
    for z in (1.6, 2.0, 2.4):                                                             # tırmanma basamakları
        cubuk(g, (-0.22, 0, z), (0.22, 0, z + 0.0), 0.022, DEMIR_S)
    levha(g, [(-0.07, -0.142, 1.5), (0.07, -0.142, 1.5), (0.07, -0.14, 1.72), (-0.07, -0.14, 1.72)], PM("Iz", "#f5c84a"))     # uyarı levhası


def _direk_hafif(g):
    dsil(g, 0, 0, 0, 8.0, 0.14, 5, PM("Ahsap_Iz", "#7a5a44"), r1=0.1, kapak=(False, True))
    kutu(g, -1.05, 1.05, -0.16, -0.08, 7.3, 7.42, PM("Ahsap", "#6a4d3a"))


PARCA_HAFIF["elektrik_diregi"] = _direk_hafif


# ---------------------------------------------------------------- kır: saman balyası, koyun, ot ve çiçek öbekleri, kayık

_SAMAN = (PM("Saman_Iz", "#e3c26a"), PM("Saman_Iz", "#d3b05a"), PM("Saman_Iz", "#ecd088"), PM("Saman_Iz", "#c9a24f"))


@_cevre("Saman balyası (yuvarlak rulo; Ø 1,3 m)", "donati:saman_balyasi")
def saman_balyasi(g):
    rnd = random.Random(5)
    n, r, w = 16, 0.65, 0.62
    f0 = len(g.f)
    g.sid += 1
    for k in range(n):                                           # sarım yüzeyi: şeritler iki tonda (sarılmış saman)
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        for j in range(4):
            x0, x1 = -w + 2 * w * j / 4, -w + 2 * w * (j + 1) / 4
            g.yuz([(x0, math.cos(a0) * r, r + math.sin(a0) * r), (x0, math.cos(a1) * r, r + math.sin(a1) * r),
                   (x1, math.cos(a1) * r, r + math.sin(a1) * r), (x1, math.cos(a0) * r, r + math.sin(a0) * r)], _SAMAN[(k * 3 + j * 2 + (k * j) % 2) % 3])
    _yum(g, f0)
    for s in (-1, 1):                                            # yüzler: iç içe halkalar (sarım izi)
        for i, rr in enumerate((r, r * 0.72, r * 0.44, r * 0.18)):
            pts = [(s * (w + 0.002 * i), math.cos(2 * math.pi * k / n) * rr, r + math.sin(2 * math.pi * k / n) * rr) for k in range(n)]
            levha(g, pts if s > 0 else pts[::-1], _SAMAN[(i + 1) % 4])
    for x in (-0.3, 0.3):                                        # ip
        f1 = len(g.f)
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            g.yuz([(x - 0.012, math.cos(a0) * (r + 0.006), r + math.sin(a0) * (r + 0.006)), (x - 0.012, math.cos(a1) * (r + 0.006), r + math.sin(a1) * (r + 0.006)),
                   (x + 0.012, math.cos(a1) * (r + 0.006), r + math.sin(a1) * (r + 0.006)), (x + 0.012, math.cos(a0) * (r + 0.006), r + math.sin(a0) * (r + 0.006))], PM("Iz", "#8a6a3a"))
        _yum(g, f1)
    g.sid += 1
    for i in range(10):                                          # dibe dökülmüş saman çöpleri
        a = rnd.uniform(0, 6.283)
        x, y = rnd.uniform(-0.8, 0.8), rnd.choice((-1, 1)) * rnd.uniform(0.45, 0.8)
        levha(g, [(x, y, 0.012), (x + math.cos(a) * 0.3, y + math.sin(a) * 0.3, 0.012), (x + math.cos(a) * 0.3 - math.sin(a) * 0.02, y + math.sin(a) * 0.3 + math.cos(a) * 0.02, 0.012)], _SAMAN[i % 4], cift=True)


@_cevre("Saman balyaları (dikdörtgen, üçlü istif)", "donati:saman_balyasi")
def saman_balyasi_istif(g):
    for i, (x, y, z, don) in enumerate(((-0.52, 0.0, 0.0, 0.0), (0.52, 0.05, 0.0, 0.08), (0.02, 0.0, 0.46, -0.06))):
        ca, sa = math.cos(don), math.sin(don)
        obox(g, (x, y, z + 0.23), (0.5 * ca, 0.5 * sa, 0), (-0.25 * sa, 0.25 * ca, 0), (0, 0, 0.23), {"*": PM("Saman", "#e3c26a"), "0-": PM("Saman", "#ecd088"), "0+": PM("Saman", "#ecd088")})
        for u in (-0.22, 0.22):
            obox(g, (x + u * ca, y + u * sa, z + 0.23), (0.012 * ca, 0.012 * sa, 0), (-0.255 * sa, 0.255 * ca, 0), (0, 0, 0.235), PM("Iz", "#8a6a3a"))
        for k in range(4):
            v = -0.18 + k * 0.12
            iz(g, C((x - 0.5 * ca + 0.25 * sa, y - 0.5 * sa - 0.25 * ca), (ca, sa), (sa, -ca), 1.0), 0.05, 0.95, z + 0.23 + v, z + 0.24 + v, PM("Iz", "#c9a24f"), 0.004)


@_cevre("Koyun (yünlü, kara yüzlü)")
def koyun(g):
    rnd = random.Random(2)
    yun, kara = PM("Yun_Iz", "#f4efe4"), PM("Yun_Iz", "#4a4550")
    kb = kabuk_mat(yun)
    f0 = len(g.f)
    for c, r in (((0.0, 0, 0.6), (0.44, 0.3, 0.3)), ((-0.24, 0, 0.66), (0.3, 0.29, 0.27)), ((0.26, 0, 0.66), (0.28, 0.27, 0.26)), ((0.0, 0, 0.78), (0.3, 0.24, 0.16))):
        _kume9(g, c, r[0], r[1], r[2], rnd, (yun, PM("Yun_Iz", "#ded7c8"), PM("Yun_Iz", "#fbf8f0"), PM("Yun_Iz", "#e6e0d6")), 0, detay=1, kabuk=kb, puruz=0.08, alt=0.85)
    top(g, (0.52, 0, 0.8), 0.13, 0.1, 0.12, kara)
    top(g, (0.62, 0, 0.74), 0.07, 0.07, 0.07, kara)
    _yum(g, f0)
    for s in (-1, 1):
        levha(g, [(0.47, s * 0.09, 0.86), (0.5, s * 0.2, 0.82), (0.53, s * 0.09, 0.82)], kara, cift=True)       # kulak
    for sx in (-0.26, 0.24):
        for sy in (-0.14, 0.14):
            dsil(g, sx, sy, 0.0, 0.42, 0.04, 6, kara, r1=0.06, kapak=(False, False))
    top(g, (-0.45, 0, 0.66), 0.07, 0.07, 0.07, yun)


OT = [PM("Ot_Saz_Iz", h) for h in ("#9fc888", "#8ab877", "#b6d69a", "#7aa86c")]


@_cevre("Ot öbeği (uzun çayır otu; rüzgârda eğilir)")
def ot_obegi(g):
    rnd = random.Random(3)
    g.sid += 1
    for i in range(14):
        a = rnd.uniform(0, 6.283)
        ox, oy = math.cos(a) * rnd.uniform(0, 0.16), math.sin(a) * rnd.uniform(0, 0.16)
        L, eg, w = rnd.uniform(0.3, 0.6), rnd.uniform(0.04, 0.2), rnd.uniform(0.014, 0.024)
        te = (-math.sin(a + 1.3) * w, math.cos(a + 1.3) * w, 0)
        orta = (ox + math.cos(a) * eg * 0.3, oy + math.sin(a) * eg * 0.3, L * 0.55)
        uc = (ox + math.cos(a) * eg, oy + math.sin(a) * eg, L)
        for pts in ([(ox - te[0], oy - te[1], 0), (ox + te[0], oy + te[1], 0), B.add(orta, B.mul(te, 0.7)), B.sub(orta, B.mul(te, 0.7))], [B.sub(orta, B.mul(te, 0.7)), B.add(orta, B.mul(te, 0.7)), uc]):
            g.yuz(pts, OT[i % 4])
            g.yuz(pts[::-1], OT[(i + 1) % 4])
    g.sid += 1


@_cevre("Çiçek öbeği (kır çiçekleri: papatya, gelincik, peygamber çiçeği)")
def cicek_obegi(g):
    rnd = random.Random(4)
    g.sid += 1
    for i in range(8):
        a = rnd.uniform(0, 6.283)
        ox, oy = math.cos(a) * rnd.uniform(0, 0.2), math.sin(a) * rnd.uniform(0, 0.2)
        L, w = rnd.uniform(0.18, 0.34), 0.016
        te = (-math.sin(a + 1.3) * w, math.cos(a + 1.3) * w, 0)
        uc = (ox + math.cos(a) * 0.08, oy + math.sin(a) * 0.08, L)
        pts = [(ox - te[0], oy - te[1], 0), (ox + te[0], oy + te[1], 0), uc]
        g.yuz(pts, TON_SAKSI[i % 3])
        g.yuz(pts[::-1], TON_SAKSI[1])
    g.sid += 1
    kir = (CICEK_T[2], CICEK_T[6], PM("Cicek_Titrek", "#7f9fe0"), CICEK_T[1], CICEK_T[2])
    for i in range(9):
        a, rr = rnd.uniform(0, 6.283), rnd.uniform(0.02, 0.24)
        cicek9(g, math.cos(a) * rr, math.sin(a) * rr, 0.0, rnd.uniform(0.2, 0.42), kir[i % 5], rnd, 0.05, 0.05)


def _kayik_govde(g, L, W, H, mat, mat2, n=7, burun=1.0):
    """Tekne gövdesi (x ileri): kaburga kaburga çizilir, başta sivrilir, kıçta küt; içi oyuk (iç yüz ayrı malzeme)."""
    kes = []
    for i in range(n + 1):
        f = i / float(n)
        x = -L / 2 + L * f
        gen = min(1.0, 0.74 + 0.7 * f) if f <= 0.5 else math.cos((f - 0.5) / 0.5 * math.pi / 2) ** (0.75 / burun)
        w = max(0.02, W / 2 * gen)
        yuk = H * (1.0 + 0.22 * (2 * f - 1) ** 2 + (0.2 * (f - 0.6) / 0.4 if f > 0.6 else 0.0))
        kes.append([(x, -w, yuk), (x, -w * 0.82, yuk * 0.45), (x, -w * 0.4, 0.04), (x, w * 0.4, 0.04), (x, w * 0.82, yuk * 0.45), (x, w, yuk)])
    f0 = len(g.f)
    g.sid += 1
    for i in range(n):
        for k in range(5):
            g.yuz([kes[i][k], kes[i + 1][k], kes[i + 1][k + 1], kes[i][k + 1]], mat)
    g.yuz([kes[0][k] for k in range(6)], mat)                    # kıç aynası
    _yum(g, f0, len(g.f) - 1)
    f1 = len(g.f)
    t = 0.05
    for i in range(n):                                           # iç yüz
        for k in range(5):
            q = [kes[i][k + 1], kes[i + 1][k + 1], kes[i + 1][k], kes[i][k]]
            g.yuz([(p[0], p[1] * (1 - t / max(0.1, abs(p[1])) if abs(p[1]) > t else 0.0), p[2] + (t if p[2] < H * 0.3 else 0.0)) for p in q], mat2)
    _yum(g, f1)
    g.sid += 1
    return kes


@_cevre("Kayık (ahşap sandal, kürekli; 3,6 m)")
def kayik(g):
    ah, ah2 = PM("Ahsap", "#b08a62"), PM("Ahsap", "#8a6247")
    boya = ROL("Vurgu_Iz", "K", "#3f7d74")
    kes = _kayik_govde(g, 3.6, 1.3, 0.42, boya, PM("Ahsap_Iz", "#c9a57c"))
    for i in range(len(kes) - 1):                                # küpeşte (üst kenar çıtası)
        for k in (0, 5):
            cubuk(g, B.add(kes[i][k], (0, 0, 0.01)), B.add(kes[i + 1][k], (0, 0, 0.01)), 0.05, ah2)
    for x, w in ((-1.0, 0.56), (0.0, 0.6), (0.95, 0.46)):        # oturaklar
        kutu(g, x - 0.12, x + 0.12, -w, w, 0.3, 0.335, ah, atla=())
    for s in (-1, 1):                                            # kürekler
        cubuk(g, (0.1, s * 0.62, 0.5), (-0.9, s * 1.5, 0.22), 0.035, ah2)
        obox(g, (-1.08, s * 1.66, 0.17), (0.2, -s * 0.18, 0.05), (0.03, 0.035, 0), (0, 0, 0.012), ah)
        dsil(g, 0.1, s * 0.62, 0.47, 0.56, 0.03, 5, DEMIR_S)


# ---------------------------------------------------------------- kafe masası (şemsiyeli)

@_cevre("Kafe masası (bistro takımı: yuvarlak masa, iki sandalye, şemsiye)")
def masa(g):
    torna(g, 0, 0, [(0.22, 0.0), (0.22, 0.02), (0.04, 0.06), (0.03, 0.7), (0.08, 0.72)], 8, DOKME, kapak=(False, False), kabuk=KB_DOKME)
    torna(g, 0, 0, [(0.4, 0.72), (0.42, 0.74), (0.4, 0.76)], 14, PM("Silme_Iz", "#fbf7ee"), kapak=(True, True), kabuk=kabuk_mat(PM("Silme_Iz", "#fbf7ee")))
    dsil(g, 0.12, 0.08, 0.76, 0.86, 0.035, 6, PM("Cam", "#bcd6f0"), r1=0.045, kapak=(False, True), kapak_mat=PM("Cicek", "#f29a5a"))
    dsil(g, -0.14, -0.05, 0.76, 0.8, 0.07, 8, PM("Silme", "#fbf7ee"), kapak=(False, True), kapak_mat=PM("Afis", "#8a6247"))
    for s in (-1, 1):                                            # bistro sandalyesi: çıtalı oturak, kıvrık sırtlık
        x = s * 0.72
        for dx in (-0.17, 0.17):
            for dy in (-0.17, 0.17):
                cubuk(g, (x + dx * 1.1, dy * 1.1, 0), (x + dx, dy, 0.45), 0.022, DEMIR_S)
        for k in range(4):
            yy = -0.18 + k * 0.12
            kutu(g, x - 0.19, x + 0.19, yy - 0.05, yy + 0.05, 0.45, 0.475, TIK if k % 2 else TIK2, atla=())
        xb = x + s * 0.19
        boru9(g, [(xb, -0.17, 0.45), (xb + s * 0.03, -0.17, 0.82), (xb + s * 0.04, -0.09, 0.9), (xb + s * 0.04, 0.09, 0.9), (xb + s * 0.03, 0.17, 0.82), (xb, 0.17, 0.45)], 0.014, 4, DOKME)
        for k in range(2):
            kutu(g, xb + s * 0.02, xb + s * 0.04, -0.15, 0.15, 0.6 + k * 0.12, 0.67 + k * 0.12, TIK, atla=())
    # şemsiye: sekiz dilim (iki renk), eteği sarkar
    cubuk(g, (0, 0, 0.76), (0, 0, 2.35), 0.035, TIK2)
    t1, t2 = PM("Semsiye_Sark", "#f6ecc9"), PM("Semsiye_Sark", "#c8553f")
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        m = t1 if k % 2 else t2
        tepe = (0, 0, 2.32)
        p0, p1 = (math.cos(a0) * 1.15, math.sin(a0) * 1.15, 1.95), (math.cos(a1) * 1.15, math.sin(a1) * 1.15, 1.95)
        g.sid += 1
        g.yuz([tepe, p0, p1], m)
        g.yuz([tepe, p1, p0], m)
        et = [p0, p1, (p1[0], p1[1], 1.86), ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, 1.8), (p0[0], p0[1], 1.86)]
        g.yuz(et, m)
        g.yuz(et[::-1], m)
        g.sid += 1
    top(g, (0, 0, 2.36), 0.04, 0.04, 0.05, PM("Pirinc", "#d9b45a"))


# ---------------------------------------------------------------- bayrak direği, flama ipi; bina bayrağı ve tente eteği (dalgalanan)

def _bayrak_bezi(g, x0, z0, w, h, renkler, nu=7, nv=3):
    """Direğe bağlı dikdörtgen bayrak (+x'e uzanır): üç yatay şerit; nu × nv bölmeli."""
    bez(g, (x0, 0, z0), (w, 0, 0), (0, 0, h), nu, nv, lambda i, j: renkler[j % len(renkler)])


@_cevre("Bayrak direği (beyaz direk, altın topuz, dalgalanan flama; 8 m)", "donati:bayrak_diregi")
def bayrak_diregi(g):
    by = PM("Silme_Iz", "#fbf7ee")
    kutu(g, -0.3, 0.3, -0.3, 0.3, 0.0, 0.14, PORTLAND2)
    torna(g, 0, 0, [(0.16, 0.14), (0.16, 0.24), (0.09, 0.3), (0.075, 1.0), (0.04, 7.8), (0.055, 7.82), (0.03, 7.88)], 8, by, kapak=(False, True), kabuk=kabuk_mat(by))
    f0 = len(g.f)
    top(g, (0, 0, 7.96), 0.09, 0.09, 0.09, PM("Pirinc_Iz", "#d9b45a"))
    _yum(g, f0)
    _bayrak_bezi(g, 0.05, 6.35, 2.1, 1.3, (FLAMA[4], FLAMA[1], FLAMA[3]))
    cubuk(g, (0.05, -0.03, 1.2), (0.05, -0.03, 7.7), 0.012, PM("Iz", "#8a8f96"))          # bayrak ipi
    kutu(g, 0.04, 0.1, -0.05, -0.01, 1.1, 1.22, DEMIR_S)


@parca("kamu", "Bayrak direği ve bayrak (dalgalanır)")
def bayrak(g):
    mt = PM("Metal_Iz", "#c9ccd0")
    torna(g, 0, 0, [(0.045, -1.0), (0.035, 3.6)], 6, mt, kapak=(False, True), kabuk=kabuk_mat(mt))
    meyve(g, 0, 0, 3.6, 0.09, PIRINC)
    vr = ROL("Bayrak_Dalga", "K", "#3f7d74")
    by = PM("Bayrak_Dalga", "#fbf7ee")
    bez(g, (0.04, 0, 2.72), (1.25, 0, 0), (0, 0, 0.8), 6, 3, lambda i, j: by if j == 1 else vr)


def _bayrak_hafif(g):
    cubuk(g, (0, 0, -1.0), (0, 0, 3.6), 0.07, PM("Metal", "#c9ccd0"))
    levha(g, [(0.04, 0, 2.72), (1.29, 0, 2.72), (1.29, 0, 3.52), (0.04, 0, 3.52)], ROL("Bayrak_Dalga", "K", "#3f7d74"), cift=True)


PARCA_HAFIF["bayrak"] = _bayrak_hafif
TN_SARK = ROL("Tente_Sark", "T", "#c8553f")


def _tente(g, cik=1.05, alt=1.92):
    c = on()
    pts = [c.p(0.06, 0.12, 2.26), c.p(HUCRE - 0.06, 0.12, 2.26), c.p(HUCRE - 0.06, cik, alt), c.p(0.06, cik, alt)]
    q = [(p[0], p[1], p[2] - 0.035) for p in pts]
    kati(g, pts + q, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], TN)
    # dilimli etek: altı dilim, her biri iki yüzlü (rüzgârda oynar: Tente_Sark)
    n = 6
    for i in range(n):
        a, b = 0.06 + (HUCRE - 0.12) * i / n, 0.06 + (HUCRE - 0.12) * (i + 1) / n
        um = (a + b) / 2
        et = [c.p(a, cik - 0.005, alt - 0.02), c.p(b, cik - 0.005, alt - 0.02), c.p(b, cik - 0.005, alt - 0.16), c.p(um, cik - 0.005, alt - 0.22), c.p(a, cik - 0.005, alt - 0.16)]
        g.sid += 1
        g.yuz(et, TN_SARK)
        g.yuz(et[::-1], TN_SARK)
        g.sid += 1
    for uu in (0.1, HUCRE - 0.1):                                                  # katlanır kollar
        cubuk(g, c.p(uu, 0.1, alt - 0.3), c.p(uu, cik - 0.05, alt - 0.02), 0.028, DEMIR_S)
    c.kutu(g, 0.04, HUCRE - 0.04, 0.02, 0.13, 2.17, 2.27, AHSAP2)                  # tente kutusu (tabelanın altında)




# u354 (D2): tenteler hep aynı açıda ve boydaydı. Bina başına üç boydan biri (tohumla; Python ve C# aynı: tente_parca / TenteParca).
@parca("ayrinti", "Tente (düz renk kanvas, katlanır kollu; eteği rüzgârda oynar)")
def tente(g):
    _tente(g)


@parca("ayrinti", "Kısa tente (0,7 m çıkma, dik)")
def tente_kisa(g):
    _tente(g, 0.72, 1.86)


@parca("ayrinti", "Uzun tente (1,5 m çıkma, yatık; kafe ve pub önü)")
def tente_uzun(g):
    _tente(g, 1.5, 2.0)


def tente_parca(tohum):
    return ("tente", "tente_kisa", "tente_uzun")[karma(tohum, 7, 7, 7) % 3]


def flama_ipi(g, p0, p1, n=9, sark=0.35, renkler=None):
    """İki nokta arasında sarkan ip + üçgen flamalar (şenlik süsü; rüzgârda oynar)."""
    renkler = renkler or [PM("Flama_Sark", h) for h in ("#c8553f", "#f5c84a", "#5f8fb8", "#f6ecc9", "#6fa968", "#e8607a")]
    ip = PM("Flama_Sark_Iz", "#6b6470")
    yol = yay(p0, p1, (0, 0, -sark), n * 2)
    d = B.norm(B.sub(p1, p0))
    g.sid += 1
    for i in range(len(yol) - 1):
        a, b = yol[i], yol[i + 1]
        pts = [a, b, (b[0], b[1], b[2] - 0.012), (a[0], a[1], a[2] - 0.012)]
        g.yuz(pts, ip)
        g.yuz(pts[::-1], ip)
    for i in range(n):
        a, b = yol[i * 2], yol[i * 2 + 2]
        o = (yol[i * 2 + 1][0], yol[i * 2 + 1][1], yol[i * 2 + 1][2] - 0.3)
        a2, b2 = B.add(a, B.mul(d, 0.03)), B.sub(b, B.mul(d, 0.03))
        g.yuz([a2, b2, o], renkler[i % len(renkler)])
        g.yuz([a2, o, b2], renkler[i % len(renkler)])
    g.sid += 1


# ---------------------------------------------------------------- park: atlıkarınca (döner), müzik köşkü, oyun alanı

def elips(g, c, rx, ry, rz, mat, detay=1, kabuk=None, eks=None):
    """Yumuşak gölgeli elipsoit (sekizyüzlüden). eks: (ileri, yan) birim vektörleri verilirse rx ileri, ry yana doğrudur."""
    v, f = _okta(detay)
    ex, ey = eks if eks else ((1, 0, 0), (0, 1, 0))
    pts = [(c[0] + ex[0] * p[0] * rx + ey[0] * p[1] * ry, c[1] + ex[1] * p[0] * rx + ey[1] * p[1] * ry, c[2] + p[2] * rz) for p in v]
    f0 = len(g.f)
    g.sid += 1
    ters = B.dot(B.cross(ex, ey), (0, 0, 1)) < 0
    for a, b, d in f:
        g.yuz([pts[a], pts[d], pts[b]] if ters else [pts[a], pts[b], pts[d]], mat)
    if kabuk:
        t = 0.02
        for a, b, d in f:
            P = [pts[b], pts[d], pts[a]] if ters else [pts[d], pts[b], pts[a]]
            g.yuz([tuple(c[k] + (p[k] - c[k]) * (1 + t / max(0.06, min(rx, ry, rz))) for k in range(3)) for p in P], kabuk)
    g.sid += 1
    _yum(g, f0)


def _at(g, cx, cy, z, aci, renk, yele, eyer, kb):
    """Atlıkarınca atı (burnu 'aci' yönüne bakar): gövde, boyun, baş, dört bacak (ön çifti kalkık), kuyruk, eyer."""
    ex, ey = (math.cos(aci), math.sin(aci), 0.0), (-math.sin(aci), math.cos(aci), 0.0)

    def P(u, v, w):
        return (cx + ex[0] * u + ey[0] * v, cy + ex[1] * u + ey[1] * v, z + w)
    elips(g, P(0, 0, 0), 0.42, 0.15, 0.17, renk, 1, kb, (ex, ey))
    boru9(g, [P(0.3, 0, 0.06), P(0.42, 0, 0.28), P(0.5, 0, 0.4)], [0.11, 0.085, 0.07], 5, renk, kabuk=kb)
    boru9(g, [P(0.46, 0, 0.42), P(0.6, 0, 0.36), P(0.7, 0, 0.27)], [0.075, 0.065, 0.045], 5, renk, kabuk=kb)
    for s in (-1, 1):
        levha(g, [P(0.44, s * 0.05, 0.47), P(0.49, s * 0.06, 0.49), P(0.45, s * 0.045, 0.57)], renk, cift=True)             # kulak
        boru9(g, [P(0.26, s * 0.09, -0.08), P(0.4, s * 0.09, -0.3), P(0.34, s * 0.09, -0.5)], [0.05, 0.04, 0.03], 4, renk)      # ön bacak (kalkık)
        boru9(g, [P(-0.28, s * 0.09, -0.08), P(-0.38, s * 0.09, -0.32), P(-0.5, s * 0.09, -0.52)], [0.055, 0.04, 0.03], 4, renk)
    for k in range(4):                                           # yele
        levha(g, [P(0.3 + k * 0.05, 0, 0.16 + k * 0.08), P(0.36 + k * 0.05, 0, 0.24 + k * 0.08), P(0.26 + k * 0.05, 0, 0.3 + k * 0.08)], yele, cift=True)
    levha(g, [P(-0.4, 0, 0.08), P(-0.62, 0, -0.02), P(-0.66, 0, -0.3), P(-0.5, 0, -0.1)], yele, cift=True)                     # kuyruk
    obox(g, P(-0.02, 0, 0.165), B.mul(ex, 0.15), B.mul(ey, 0.16), (0, 0, 0.022), eyer)                                         # eyer


@_cevre("Atlıkarınca (Victoria tipi, sekiz atlı; platform, atlar ve çadır döner; Ø 6,4 m)", "donati:atlikarinca")
def atlikarinca(g):
    D = "Doner"
    krem, kirm, altin = PM("Boya_" + D, "#f6ecc9"), PM("Boya_" + D, "#c8553f"), PM("Pirinc_" + D + "_Iz", "#d9b45a")
    mavi = PM("Boya_" + D, "#5f8fb8")
    # sabit taş kaide (basamaklı)
    torna(g, 0, 0, [(3.2, 0.0), (3.2, 0.1), (3.05, 0.1), (3.05, 0.2)], 16, PORTLAND, kapak=(False, True), yum=False)
    # dönen döşeme (ahşap, dilim dilim iki ton)
    ah1, ah2 = PM("Ahsap_" + D, "#b08a62"), PM("Ahsap_" + D, "#a07a56")
    n = 16
    g.sid += 1
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        P0, P1 = (math.cos(a0) * 2.92, math.sin(a0) * 2.92), (math.cos(a1) * 2.92, math.sin(a1) * 2.92)
        Q0, Q1 = (math.cos(a0) * 0.7, math.sin(a0) * 0.7), (math.cos(a1) * 0.7, math.sin(a1) * 0.7)
        g.yuz([(Q0[0], Q0[1], 0.32), (P0[0], P0[1], 0.32), (P1[0], P1[1], 0.32), (Q1[0], Q1[1], 0.32)], ah1 if k % 2 else ah2)
        g.yuz([(P0[0], P0[1], 0.2), (P1[0], P1[1], 0.2), (P1[0], P1[1], 0.32), (P0[0], P0[1], 0.32)], kirm)
    g.sid += 1
    # orta gövde: panolu, aynalı
    n = 8
    g.sid += 1
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        P0, P1 = (math.cos(a0) * 0.72, math.sin(a0) * 0.72), (math.cos(a1) * 0.72, math.sin(a1) * 0.72)
        g.yuz([(P0[0], P0[1], 0.32), (P1[0], P1[1], 0.32), (P1[0], P1[1], 3.0), (P0[0], P0[1], 3.0)], krem if k % 2 else mavi)
        am, r2 = (a0 + a1) / 2, 0.685
        te = (-math.sin(am) * 0.16, math.cos(am) * 0.16)
        o = (math.cos(am) * r2, math.sin(am) * r2)
        levha(g, [(o[0] - te[0], o[1] - te[1], 1.0), (o[0] + te[0], o[1] + te[1], 1.0), (o[0] + te[0], o[1] + te[1], 2.2), (o[0], o[1], 2.4), (o[0] - te[0], o[1] - te[1], 2.2)],
              PM("Ayna_" + D + "_Iz", "#cfe3ee") if k % 2 else PM("Boya_" + D + "_Iz", "#f3bccb"))
    g.sid += 1
    # atlar: sekiz direk, dönüşümlü iki yükseklik
    kb = PM("Kabuk_" + D, _cizgi_hex("#f6ecc9"))
    at_renk = [PM("At_" + D + "_Iz", h) for h in ("#fbf7ee", "#f3d9b5", "#d9c8ea", "#bcd9ea")]
    yeleler = [PM("At_" + D + "_Iz", h) for h in ("#e2b33c", "#8a6247", "#c8553f", "#3f5f8a")]
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        rr = 2.25 if k % 2 == 0 else 1.75
        x, y = math.cos(a) * rr, math.sin(a) * rr
        torna(g, x, y, [(0.025, 0.32), (0.025, 3.0)], 5, altin, kapak=(False, False))
        _at(g, x, y, 1.15 + (0.3 if k % 2 else 0.0), a + math.pi / 2, at_renk[k % 4], yeleler[k % 4], (kirm, mavi)[k % 2], kb)
    # çadır: on altı dilim, iki renk; saçak kuşağı, dilimli etek, ampuller
    n = 16
    g.sid += 1
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        m = kirm if k % 2 else krem
        p0, p1 = (math.cos(a0) * 3.15, math.sin(a0) * 3.15, 3.12), (math.cos(a1) * 3.15, math.sin(a1) * 3.15, 3.12)
        q0, q1 = (math.cos(a0) * 1.5, math.sin(a0) * 1.5, 3.95), (math.cos(a1) * 1.5, math.sin(a1) * 1.5, 3.95)
        g.yuz([p0, p1, q1, q0], m)
        g.yuz([q0, q1, (0, 0, 4.55)], m)
        g.yuz([(p0[0], p0[1], 2.86), (p1[0], p1[1], 2.86), p1, p0], krem if k % 2 else kirm)                  # saçak kuşağı
        g.yuz([p1, p0, (0, 0, 3.12)], PM("Boya_" + D + "_Iz", "#e9dcc0"))                                     # çadırın altı
        um = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        et = [(p0[0], p0[1], 2.86), (um[0], um[1], 2.7), (p1[0], p1[1], 2.86)]
        g.yuz(et[::-1], altin)
        g.yuz(et, altin)
        top(g, (um[0] * 1.005, um[1] * 1.005, 3.0), 0.05, 0.05, 0.05, PM("Isik_" + D, "#ffe9b0"))
    g.sid += 1
    torna(g, 0, 0, [(0.12, 4.5), (0.16, 4.6), (0.06, 4.7), (0.1, 4.8), (0.0, 5.0)], 8, altin, kapak=(False, False))


def _atlikarinca_hafif(g):
    dsil(g, 0, 0, 0.0, 0.32, 3.1, 12, PORTLAND, kapak=(False, True), kapak_mat=PM("Ahsap_Doner", "#b08a62"))
    dsil(g, 0, 0, 0.32, 3.0, 0.72, 8, PM("Boya_Doner", "#f6ecc9"), kapak=(False, False))
    for k in range(12):
        a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        m = PM("Boya_Doner", "#c8553f") if k % 2 else PM("Boya_Doner", "#f6ecc9")
        p0, p1 = (math.cos(a0) * 3.15, math.sin(a0) * 3.15, 3.0), (math.cos(a1) * 3.15, math.sin(a1) * 3.15, 3.0)
        g.yuz([p0, p1, (0, 0, 4.55)], m)
        g.yuz([(p0[0], p0[1], 2.8), (p1[0], p1[1], 2.8), p1, p0], m)


PARCA_HAFIF["atlikarinca"] = _atlikarinca_hafif


@_cevre("Müzik köşkü (Victoria park köşkü: sekizgen, dökme demir sütunlu, soğan çatılı, flamalı; Ø 5,6 m)", "donati:muzik_kosku")
def muzik_kosku(g):
    yes = PM("Demir_Iz", "#3f5f52")
    kb = kabuk_mat(yes)
    R = 2.6
    torna(g, 0, 0, [(R + 0.25, 0.0), (R + 0.25, 0.12), (R + 0.1, 0.12), (R + 0.1, 0.62), (R + 0.2, 0.66), (R + 0.2, 0.74)], 8, PORTLAND, kapak=(False, True), kapak_mat=PM("Ahsap", "#b08a62"), yum=False)
    for k in range(3):                                           # ön basamaklar (−Y)
        kutu(g, -0.8, 0.8, -R - 0.75 + k * 0.22, -R + 0.1, 0.0, 0.2 + k * 0.18, PORTLAND2)
    kose = [(math.cos(2 * math.pi * (k + 0.5) / 8) * (R - 0.05), math.sin(2 * math.pi * (k + 0.5) / 8) * (R - 0.05)) for k in range(8)]
    for k, (x, y) in enumerate(kose):
        torna(g, x, y, [(0.11, 0.74), (0.11, 0.9), (0.06, 0.96), (0.05, 3.2), (0.09, 3.26), (0.12, 3.36)], 6, yes, kapak=(False, True), kabuk=kb)
        x2, y2 = kose[(k + 1) % 8]
        on_ = abs((x + x2) / 2) < 0.5 and (y + y2) / 2 < 0       # ön açıklık: korkuluk yok
        if not on_:
            L = math.hypot(x2 - x, y2 - y)
            c = C((x, y), ((x2 - x) / L, (y2 - y) / L), (0, 0), L)
            cubuk(g, (x, y, 1.62), (x2, y2, 1.62), 0.045, DEMIR_S)
            cubuk(g, (x, y, 0.86), (x2, y2, 0.86), 0.035, DEMIR_S)
            g.sid += 1
            for i in range(9):
                u = L * (i + 0.5) / 9
                for pts in ([c.p(u - 0.012, 0, 0.86), c.p(u + 0.012, 0, 0.86), c.p(u + 0.012, 0, 1.62), c.p(u - 0.012, 0, 1.62)],
                            [c.p(u - 0.06, 0, 1.2), c.p(u, 0, 1.12), c.p(u + 0.06, 0, 1.2), c.p(u, 0, 1.28)]):
                    g.yuz(pts, IZ_DEMIR)
                    g.yuz(pts[::-1], IZ_DEMIR)
            g.sid += 1
        # saçak altı dantel köşebentleri
        for (xa, ya, xb, yb) in ((x, y, x2, y2), (x2, y2, x, y)):
            d = B.norm((xb - xa, yb - ya, 0))
            pts = [(xa, ya, 3.3), (xa + d[0] * 0.55, ya + d[1] * 0.55, 3.3), (xa + d[0] * 0.3, ya + d[1] * 0.3, 3.1), (xa, ya, 2.8)]
            g.yuz(pts, PM("Demir_Iz", "#4d7062"))
            g.yuz([pts[0]] + pts[:0:-1], PM("Demir_Iz", "#4d7062"))
        flama_ipi(g, (x, y, 3.2), (x2, y2, 3.2), 6, 0.3)
    bakir, bakir2 = PM("Cati", "#7fae9f"), PM("Cati", "#6c9a8c")
    torna(g, 0, 0, [(R + 0.35, 3.3), (R + 0.35, 3.42), (R + 0.2, 3.46)], 8, PM("Silme", "#fbf7ee"), kapak=(True, False), yum=False)
    torna(g, 0, 0, [(R + 0.3, 3.44), (2.2, 3.72), (1.3, 4.2), (0.7, 4.42), (0.5, 4.7), (0.62, 4.95), (0.5, 5.2), (0.16, 5.45)], 8, [bakir, bakir, bakir2, bakir, bakir2, bakir, bakir], kapak=(False, True), yum=False)
    torna(g, 0, 0, [(0.08, 5.45), (0.12, 5.55), (0.04, 5.68), (0.07, 5.78), (0.0, 6.1)], 6, ALTIN, kapak=(False, False))
    # içeride nota sehpaları ve tabureler
    for k in range(3):
        a = math.pi / 2 + (k - 1) * 0.9
        x, y = math.cos(a) * 1.3, math.sin(a) * 1.3
        cubuk(g, (x, y, 0.74), (x, y, 1.75), 0.025, DEMIR_S)
        obox(g, (x, y - 0.03, 1.82), (0.2, 0, 0), (0, 0.01, 0.004), (0, -0.06, 0.14), PM("Afis", "#fbf7ee"))
        dsil(g, x * 1.35, y * 1.35, 0.74, 1.2, 0.16, 6, PM("Ahsap", "#8a6247"), r1=0.18)


def _kosk_hafif(g):
    dsil(g, 0, 0, 0.0, 0.74, 2.8, 8, PORTLAND, kapak=(False, True))
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        cubuk(g, (math.cos(a) * 2.55, math.sin(a) * 2.55, 0.74), (math.cos(a) * 2.55, math.sin(a) * 2.55, 3.3), 0.1, PM("Demir_Iz", "#3f5f52"))
    dsil(g, 0, 0, 3.3, 4.6, 2.95, 8, PM("Cati", "#7fae9f"), r1=0.5, kapak=(True, True))
    dsil(g, 0, 0, 4.6, 5.5, 0.6, 8, PM("Cati", "#6c9a8c"), r1=0.1, kapak=(False, True))


PARCA_HAFIF["muzik_kosku"] = _kosk_hafif


@_cevre("Oyun alanı (salıncak, kaydırak, tahterevalli; kum zemin, 6 × 5 m)", "donati:oyun_alani")
def oyun_alani(g):
    rnd = random.Random(61)
    kirm, mavi, sari, yes = PM("Boya", "#d8604a"), PM("Boya", "#5f8fb8"), PM("Boya", "#f0c94a"), PM("Boya", "#6fa968")
    kutu(g, -3.0, 3.0, -2.5, 2.5, 0.0, 0.05, PM("Kum_Iz", "#ecdcb4"), atla=("zn",))
    for a, b, c, d in ((-3.1, 3.1, -2.6, -2.5), (-3.1, 3.1, 2.5, 2.6), (-3.1, -3.0, -2.5, 2.5), (3.0, 3.1, -2.5, 2.5)):
        kutu(g, a, b, c, d, 0.0, 0.16, PM("Ahsap", "#9a8068"))
    # salıncak (A çerçeve, iki oturak)
    for sx in (-2.5, -0.5):
        for sy in (-1, 1):
            cubuk(g, (sx, 1.2 + sy * 0.65, 0.05), (sx, 1.2, 2.3), 0.07, mavi)
    cubuk(g, (-2.6, 1.2, 2.3), (-0.4, 1.2, 2.3), 0.08, mavi)
    for x in (-2.0, -1.0):
        for dx in (-0.2, 0.2):
            cubuk(g, (x + dx, 1.2, 2.26), (x + dx, 1.25, 0.6), 0.015, DEMIR_S)
        kutu(g, x - 0.24, x + 0.24, 1.15, 1.35, 0.56, 0.6, kirm, atla=())
    # kaydırak: merdiven, sahanlık, oluk
    for sy in (-0.3, 0.3):
        cubuk(g, (1.0, -1.2 + sy, 0.05), (1.5, -1.2 + sy, 1.6), 0.05, sari)
        cubuk(g, (1.5, -1.2 + sy, 0.05), (1.5, -1.2 + sy, 2.25), 0.05, sari)
        cubuk(g, (2.0, -1.2 + sy, 0.05), (2.0, -1.2 + sy, 2.25), 0.05, sari)
        cubuk(g, (1.5, -1.2 + sy, 2.25), (2.0, -1.2 + sy, 2.25), 0.04, sari)
    for k in range(5):
        cubuk(g, (1.08 + k * 0.09, -1.5, 0.3 + k * 0.28), (1.08 + k * 0.09, -0.9, 0.3 + k * 0.28), 0.035, DEMIR_S)
    kutu(g, 1.45, 2.05, -1.55, -0.85, 1.56, 1.62, yes, atla=())
    oluk = [(2.05, 1.6), (2.5, 1.2), (3.1, 0.55), (3.7, 0.3), (4.0, 0.3)]
    for i in range(len(oluk) - 1):
        (x0, z0), (x1, z1) = oluk[i], oluk[i + 1]
        x0, x1 = x0 - 1.1, x1 - 1.1
        obox(g, ((x0 + x1) / 2 + 1.1 - 0.0, -1.2, (z0 + z1) / 2), ((x1 - x0) / 2, 0, (z1 - z0) / 2), (0, 0.27, 0), (0.012 * (z0 - z1), 0, 0.012 * (x1 - x0) + 0.012), kirm)
        for sy in (-0.28, 0.28):
            obox(g, ((x0 + x1) / 2 + 1.1, -1.2 + sy, (z0 + z1) / 2 + 0.08), ((x1 - x0) / 2, 0, (z1 - z0) / 2), (0, 0.015, 0), (0, 0, 0.08), PM("Boya", "#c8553f"))
    # tahterevalli
    kati(g, [(-1.75, -1.5, 0.05), (-1.25, -1.5, 0.05), (-1.25, -1.1, 0.05), (-1.75, -1.1, 0.05), (-1.5, -1.5, 0.55), (-1.5, -1.1, 0.55)],
         [[0, 1, 4], [3, 2, 5], [0, 3, 5, 4], [1, 2, 5, 4]], yes)
    obox(g, (-1.5, -1.3, 0.62), (1.4, 0, 0.22), (0, 0.1, 0), (-0.006, 0, 0.03), sari)
    for s in (-1, 1):
        cubuk(g, (-1.5 + s * 1.1, -1.3, 0.62 + s * 0.2), (-1.5 + s * 1.1, -1.3, 0.92 + s * 0.2), 0.03, DEMIR_S)
        cubuk(g, (-1.5 + s * 1.1, -1.45, 0.92 + s * 0.2), (-1.5 + s * 1.1, -1.15, 0.92 + s * 0.2), 0.03, DEMIR_S)
    # kum kalesi ve kova
    dsil(g, 0.2, 0.3, 0.05, 0.3, 0.22, 6, PM("Kum_Iz", "#e0cd9c"), r1=0.14, kapak=(False, True))
    dsil(g, 0.6, 0.1, 0.05, 0.24, 0.09, 6, kirm, r1=0.12, kapak=(False, True), kapak_mat=PM("Kum_Iz", "#e0cd9c"))


# ---------------------------------------------------------------- nehir: gezi teknesi, dar kanal teknesi, kürekli kayık, ördek, kuğu, sazlık
# Tekneler x ekseninde ileri bakar (burun +x), su hattı z = 0. NehirHayati bunları nehirde yüzdürür ve hafifçe sallar.

@parca("cevre", "Nehir: gezi teknesi (beyaz gövde, camlı salon, üstü açık güverte, kıçta bayrak; 14 m)", "nehir:tekne")
def tekne_gezi(g):
    by, lac = PM("Boya_Iz", "#f4efe2"), PM("Boya_Iz", "#2c3d70")
    kes = _kayik_govde(g, 14.0, 3.6, 1.0, by, PM("Ahsap_Iz", "#c9a57c"), n=9, burun=1.3)
    for i in range(len(kes) - 1):                                # su hattı şeridi ve küpeşte
        for k, s in ((0, -1), (5, 1)):
            a, b = kes[i][k], kes[i + 1][k]
            cubuk(g, a, b, 0.09, PM("Boya", "#2c3d70"))
    kutu(g, -6.4, 5.2, -1.55, 1.55, 0.78, 0.86, PM("Ahsap", "#b08a62"), atla=("zn",))      # güverte
    # salon: camlı, köşeleri yuvarlatılmış gibi (pahlı)
    kutu(g, -5.2, 3.2, -1.35, 1.35, 0.86, 1.2, PM("Boya", "#f4efe2"))
    kutu(g, -5.2, 3.2, -1.3, 1.3, 1.2, 2.3, PM("Cam", "#bcd6f0"))
    for i in range(9):
        x = -5.2 + i * 1.05
        kutu(g, x - 0.06, x + 0.06, -1.36, 1.36, 1.2, 2.3, PM("Boya", "#f4efe2"))
    kutu(g, -5.5, 3.5, -1.5, 1.5, 2.3, 2.42, PM("Boya", "#f4efe2"), atla=())
    kutu(g, -5.5, 3.5, -1.5, 1.5, 2.42, 2.46, PM("Ahsap", "#b08a62"), atla=("zn",))
    # üst güverte: korkuluk, sıralar, kaptan köşkü, baca
    for sy in (-1.45, 1.45):
        cubuk(g, (-5.45, sy, 3.3), (2.2, sy, 3.3), 0.045, PM("Metal", "#9aa3ab"))
        for i in range(9):
            x = -5.45 + i * 0.95
            cubuk(g, (x, sy, 2.46), (x, sy, 3.3), 0.03, PM("Metal", "#9aa3ab"))
    cubuk(g, (-5.45, -1.45, 3.3), (-5.45, 1.45, 3.3), 0.045, PM("Metal", "#9aa3ab"))
    for i in range(5):
        x = -4.6 + i * 1.2
        for sy in (-0.75, 0.75):
            kutu(g, x - 0.18, x + 0.18, sy - 0.5, sy + 0.5, 2.86, 2.92, PM("Boya", "#c8553f"), atla=())
            kutu(g, x - 0.2, x - 0.16, sy - 0.5, sy + 0.5, 2.92, 3.3, PM("Boya", "#c8553f"), atla=())
            kutu(g, x - 0.04, x + 0.04, sy - 0.04, sy + 0.04, 2.46, 2.86, PM("Metal", "#9aa3ab"))
    kutu(g, 2.3, 4.0, -0.95, 0.95, 2.46, 3.5, PM("Boya", "#f4efe2"))                      # kaptan köşkü
    kutu(g, 2.4, 4.02, -0.85, 0.85, 2.95, 3.38, PM("Cam", "#bcd6f0"), atla=("xn",))
    kutu(g, 2.2, 4.15, -1.05, 1.05, 3.5, 3.58, lac, atla=())
    torna(g, 0.6, 0, [(0.32, 2.46), (0.3, 3.6), (0.34, 3.64), (0.34, 3.74)], 10, [PM("Boya_Iz", "#c8553f"), PM("Boya_Iz", "#c8553f"), PM("Demir_Iz", "#3b3a42")], kapak=(False, True), kabuk=kabuk_mat(PM("Boya_Iz", "#c8553f")))
    for x in (-3.0, 0.0, 2.6):                                   # can simitleri
        for sy in (-1, 1):
            kutu(g, x - 0.22, x + 0.22, sy * 1.37 - 0.03, sy * 1.37 + 0.03, 1.4, 1.84, PM("Boya", "#f29a5a"), atla=())
    cubuk(g, (-6.6, 0, 0.9), (-6.6, 0, 3.4), 0.05, PM("Metal", "#9aa3ab"))               # kıç direği ve bayrak (dalgalanır; çapa: direk)
    bez(g, (-6.6, 0, 2.5), (-1.3, 0, 0), (0, 0, 0.8), 5, 2, lambda i, j: FLAMA[0] if j else FLAMA[1])


PARCA_CAPA = {"tekne_gezi": (-6.6, 0.0)}        # bayrak / döner parçanın çapası kökte değilse (model x, y); JSON: capa


@parca("cevre", "Nehir: dar kanal teknesi (narrowboat: koyu yeşil-kırmızı, yuvarlak lombozlu, damında saksılar; 13 m)", "nehir:tekne")
def tekne_kanal(g):
    rnd = random.Random(71)
    ys, kr = PM("Boya_Iz", "#2f6048"), PM("Boya", "#b8382f")
    _kayik_govde(g, 13.0, 2.2, 0.62, PM("Boya_Iz", "#34333a"), PM("Ahsap_Iz", "#8a6247"), n=9, burun=1.0)
    kutu(g, -6.0, 5.0, -0.98, 0.98, 0.5, 0.62, PM("Boya", "#34333a"), atla=("zn",))
    kutu(g, -4.6, 3.6, -0.86, 0.86, 0.62, 1.7, PM("Boya", "#2f6048"))                     # kamara
    kati(g, [(-4.7, -0.9, 1.7), (3.7, -0.9, 1.7), (3.7, 0.9, 1.7), (-4.7, 0.9, 1.7), (-4.7, -0.5, 1.86), (3.7, -0.5, 1.86), (3.7, 0.5, 1.86), (-4.7, 0.5, 1.86)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], PM("Boya", "#3d7558"), ic=(0, 0, 1.7))
    for s in (-1, 1):
        c = C((-4.6 * s, -0.86 * s), (s, 0), (0, -s), 8.2)
        iz(g, c, 0.3, 7.9, 0.74, 0.8, PM("Iz", "#e2b33c"), 0.006)                         # altın şerit
        iz(g, c, 0.3, 7.9, 1.56, 1.62, PM("Iz", "#b8382f"), 0.006)
        for k in range(5):                                       # yuvarlak pirinç lombozlar
            u = 1.0 + k * 1.55
            pts = [c.p(u + 0.2 * math.cos(2 * math.pi * q / 10), 0.008, 1.2 + 0.2 * math.sin(2 * math.pi * q / 10)) for q in range(10)]
            levha(g, pts, PM("Iz", "#d9b45a"))
            pts = [c.p(u + 0.15 * math.cos(2 * math.pi * q / 10), 0.012, 1.2 + 0.15 * math.sin(2 * math.pi * q / 10)) for q in range(10)]
            levha(g, pts, PM("Cam", "#bcd6f0"))
        iz(g, c, 6.4, 7.7, 0.9, 1.5, PM("Iz", "#b8382f"), 0.006)                          # boyalı pano (gül ve şato)
        iz(g, c, 6.6, 7.5, 1.0, 1.4, PM("Iz", "#e2b33c"), 0.01)
    for i in range(5):                                           # damda saksılar, odun, bisiklet yerine sandık
        x = -3.6 + i * 1.5
        dsil(g, x, 0.25 * (1 if i % 2 else -1), 1.86, 2.02, 0.13, 6, _PISMIS, r1=0.16, kapak=(False, False))
        yesillik(g, (x, 0.25 * (1 if i % 2 else -1), 2.12), 0.24, 0.24, 0.16, rnd, 6, 0.55)
        cicek9(g, x, 0.25 * (1 if i % 2 else -1), 2.14, 0.18, CICEK_T[i % 5], rnd, 0.07, 0.03)
    torna(g, 2.8, 0.4, [(0.09, 1.8), (0.08, 2.5), (0.11, 2.52), (0.11, 2.58)], 6, DOKME, kapak=(False, True), kabuk=KB_DOKME)          # soba bacası
    torna(g, 2.8, 0.4, [(0.09, 2.2), (0.095, 2.26)], 6, ALTIN, kapak=(False, False), yum=False)
    kutu(g, 3.6, 3.7, -0.3, 0.3, 0.62, 1.6, kr)                                           # baş kapısı
    kutu(g, -4.7, -4.6, -0.3, 0.3, 0.62, 1.6, kr)
    boru9(g, [(-6.2, 0, 0.7), (-6.0, 0, 1.3), (-5.2, 0, 1.45)], 0.035, 5, PM("Boya_Iz", "#b8382f"))                                     # dümen yekesi
    for s in (-1, 1):                                            # usturmaçalar (halat)
        for x in (-3.0, 2.0):
            top(g, (x, s * 1.08, 0.52), 0.12, 0.09, 0.18, PM("Hasir", "#b08a62"))


@parca("cevre", "Nehir: kürekli kayık (içinde kürekçi)", "nehir:tekne")
def tekne_kayik(g):
    kayik(g)
    ten, kazak = PM("Ten_Iz", "#f0cfae"), PM("Kumas_Iz", "#5f8fb8")
    torna(g, -0.1, 0, [(0.17, 0.33), (0.2, 0.6), (0.16, 0.88), (0.07, 0.93)], 7, kazak, kapak=(False, True), kabuk=kabuk_mat(kazak))
    f0 = len(g.f)
    top(g, (-0.1, 0, 1.06), 0.11, 0.11, 0.13, ten)
    _yum(g, f0)
    torna(g, -0.1, 0, [(0.2, 1.12), (0.2, 1.14), (0.12, 1.16), (0.11, 1.24), (0.0, 1.25)], 8, PM("Hasir_Iz", "#e3c26a"), kapak=(True, False))          # hasır şapka
    for s in (-1, 1):
        boru9(g, [(-0.1, s * 0.17, 0.82), (0.05, s * 0.36, 0.66), (0.12, s * 0.58, 0.52)], [0.05, 0.04, 0.035], 4, kazak)


def _kus(g, x, y, olcek, govde, bas, gaga, boyun=None, kanat=None):
    """Su kuşu (burun +x): gövde, kuyruk, boyun, baş, gaga."""
    s = olcek
    elips(g, (x, y, 0.07 * s), 0.24 * s, 0.15 * s, 0.12 * s, govde, 1)
    for sy in (-1, 1):                                           # kalkık kuyruk
        levha(g, [(x - 0.17 * s, y + sy * 0.07 * s, 0.1 * s), (x - 0.17 * s, y, 0.14 * s), (x - 0.36 * s, y, 0.2 * s)][::sy], kanat or govde)
    if boyun:                                                    # kuğu: S boyun
        boru9(g, [(x + 0.14 * s, y, 0.14 * s), (x + 0.24 * s, y, 0.3 * s), (x + 0.2 * s, y, 0.46 * s), (x + 0.27 * s, y, 0.56 * s)], [0.05 * s, 0.04 * s, 0.035 * s, 0.035 * s], 5, govde)
        hx, hz = x + 0.3 * s, 0.57 * s
    else:
        hx, hz = x + 0.22 * s, 0.24 * s
    f1 = len(g.f)
    top(g, (hx, y, hz), 0.075 * s, 0.065 * s, 0.065 * s, bas)
    _yum(g, f1)
    kati(g, [(hx + 0.05 * s, y - 0.03 * s, hz + 0.01 * s), (hx + 0.05 * s, y + 0.03 * s, hz + 0.01 * s), (hx + 0.05 * s, y, hz - 0.03 * s), (hx + 0.16 * s, y, hz - 0.02 * s)],
         [[0, 1, 3], [1, 2, 3], [2, 0, 3], [0, 1, 2]], gaga)
    if kanat:
        for sy in (-1, 1):
            levha(g, [(x + 0.1 * s, y + sy * 0.15 * s, 0.1 * s), (x - 0.22 * s, y + sy * 0.13 * s, 0.14 * s), (x - 0.08 * s, y + sy * 0.12 * s, 0.2 * s)][::sy], kanat)


@parca("cevre", "Nehir: ördek (yeşil başlı)", "nehir:ordek")
def ordek(g):
    _kus(g, 0, 0, 1.6, PM("Tuy_Iz", "#b7a48c"), PM("Tuy_Iz", "#3f7d5a"), PM("Gaga", "#f0b23a"), kanat=PM("Tuy_Iz", "#8f7d68"))


@parca("cevre", "Nehir: dişi ördek (kahverengi)", "nehir:ordek")
def ordek_disi(g):
    _kus(g, 0, 0, 1.5, PM("Tuy_Iz", "#9a7d62"), PM("Tuy_Iz", "#8a6d54"), PM("Gaga", "#d9903a"), kanat=PM("Tuy_Iz", "#7d6450"))


@parca("cevre", "Nehir: ördek yavrusu (sarı)", "nehir:yavru")
def ordek_yavru(g):
    _kus(g, 0, 0, 0.8, PM("Tuy_Iz", "#f2d67a"), PM("Tuy_Iz", "#f2d67a"), PM("Gaga", "#d9903a"))


@parca("cevre", "Nehir: kuğu", "nehir:kugu")
def kugu(g):
    _kus(g, 0, 0, 3.4, PM("Tuy_Iz", "#fbf8f2"), PM("Tuy_Iz", "#fbf8f2"), PM("Gaga", "#f08a3a"), boyun=True, kanat=PM("Tuy_Iz", "#ebe6da"))


@parca("cevre", "Nehir: sazlık (kıyı sazı demetleri; rüzgârda eğilir)", "nehir:sazlik")
def sazlik(g):
    rnd = random.Random(81)
    for (x, y, n, boy) in ((0.0, 0.0, 9, 1.9), (0.5, 0.3, 6, 1.5), (-0.45, 0.35, 6, 1.6), (0.2, -0.5, 5, 1.3)):
        saz_demeti(g, x, y, 0.0, rnd, n, boy, 0.2)


@parca("cevre", "Nehir: sazlık, küçük", "nehir:sazlik")
def sazlik_kucuk(g):
    rnd = random.Random(82)
    for (x, y, n, boy) in ((0.0, 0.0, 6, 1.4), (0.35, -0.2, 4, 1.1)):
        saz_demeti(g, x, y, 0.0, rnd, n, boy, 0.16)


@parca("cevre", "Nehir: nilüfer öbeği (su yüzeyinde yapraklar, bir iki çiçek)", "nehir:nilufer")
def nilufer_obegi(g):
    rnd = random.Random(83)
    for i in range(7):
        nilufer(g, rnd.uniform(-0.9, 0.9), rnd.uniform(-0.7, 0.7), 0.0, rnd.uniform(0.2, 0.36), rnd, i in (1, 4))


# ---------------------------------------------------------------- meydan güvercinleri (yerde yemlenen küçük sürü)

@_cevre("Güvercinler (yerde yemlenen beş kuş)", "donati:guvercin")
def guvercinler(g):
    rnd = random.Random(91)
    gri = (PM("Tuy_Iz", "#9aa3ab"), PM("Tuy_Iz", "#b9bec4"), PM("Tuy_Iz", "#7d8590"), PM("Tuy_Iz", "#e6e2d8"))
    for i in range(5):
        a = rnd.uniform(0, 6.283)
        x, y = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.5, 0.5)
        ex, ey = (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)
        egik = i % 2                                             # biri yem yer (başı yerde)
        elips(g, (x, y, 0.12), 0.15, 0.09, 0.085, gri[i % 4], 1, None, (ex, ey))
        hx, hy, hz = (x + ex[0] * 0.13, y + ex[1] * 0.13, 0.07) if egik else (x + ex[0] * 0.1, y + ex[1] * 0.1, 0.23)
        elips(g, (hx, hy, hz), 0.045, 0.04, 0.045, PM("Tuy_Iz", "#6f8a86"), 0, None, (ex, ey))
        levha(g, [(x - ex[0] * 0.1, y - ex[1] * 0.1, 0.13), (x - ex[0] * 0.26 + ey[0] * 0.04, y - ex[1] * 0.26 + ey[1] * 0.04, 0.1), (x - ex[0] * 0.26 - ey[0] * 0.04, y - ex[1] * 0.26 - ey[1] * 0.04, 0.1)], gri[(i + 2) % 4], cift=True)
        for s in (-1, 1):
            cubuk(g, (x + ey[0] * 0.03 * s, y + ey[1] * 0.03 * s, 0.0), (x + ey[0] * 0.03 * s, y + ey[1] * 0.03 * s, 0.07), 0.012, PM("Gaga", "#d8604a"))


# ================================== u100: BÖLGE MANTIĞI PARÇALARI ==================================
# Merkez sık ve yüksek (cam giydirme iş kulesi, modern AVM + açık katlı otopark, Victoria "mansion block"), dışa doğru
# müstakil evler, kuzeybatıda zengin villa muhiti (portikolu köşk, Edwardian malikâne, modern cam villa, garaj kanadı,
# yüzme havuzu), en dışta ücra kır evleri (taş kulübe, ahır kanadı, odunluk, taş baca). Hepsi veriyle bağlanır: yeni
# üsluplar USLUPLAR'ın sonunda (kosk_georgian … mansion), yeni türler TURLER'de (kosk, villa_modern, kir_evi, apartman,
# galeri, ofis). Birleştirme kuralı değişmedi; tek fark: adı "modern" ile başlayan her üslup düz çatıda klima alır.

ANTRASIT = PM("Metal", "#4f565e")
BETON = PM("Beton", "#cfcbc3")
BETON2 = PM("Beton", "#b8b4ac")
KOYU_IC = PM("Ic", "#5a5560")
SEDIR = PM("Ahsap", "#c79a6b")
SEDIR2 = PM("Ahsap", "#b3875c")
IZ_SEDIR = PM("Iz", "#a2774f")
BEYAZ_BOYA = PM("Boya", "#f3efe4")
IZ_GRI = PM("Iz", "#b9b4aa")
CAM_KANOPI = PM("Camlik", "#cfe3ee")        # saçak camı (pencere değil: gece yanmaz)

# ---------------------------------------------------------------- villa bahçesi: havuz, şezlong, bahçe duvarı, çakıl

HAVUZ_SU = PM("Su_Akis", "#86d2e4")          # durgun su yüzeyi (çeşme / gölet ile aynı işaret: hafif dalgalanır)
HAVUZ_SU2 = PM("Su_Akis", "#a4e0ec")         # sığ uç (basamaklar)
HAVUZ_CIZGI = PM("Su_Akis_Iz", "#63b9d0")    # dipteki kulvar çizgileri
TRAVERTEN = PM("Tas", "#ece4d2")
TRAVERTEN2 = PM("Tas", "#ddd3be")
KROM = PM("Metal_Iz", "#c9d0d6")


@_cevre("Yüzme havuzu (6,4 × 3,4 m: traverten kenar, sığ basamak, krom merdiven, tramplen)")
def havuz(g):
    L, W, k = 2.8, 1.3, 0.4
    for x0, x1, y0, y1 in ((-L - k, L + k, -W - k, -W), (-L - k, L + k, W, W + k), (-L - k, -L, -W, W), (L, L + k, -W, W)):
        kutu(g, x0, x1, y0, y1, 0.0, 0.12, TRAVERTEN)
    for i in range(8):                                               # kenar taşı derzleri
        x = -L - k + (2 * L + 2 * k) * (i + 0.5) / 8
        for y0, y1 in ((-W - k, -W), (W, W + k)):
            levha(g, [(x - 0.012, y0, 0.122), (x + 0.012, y0, 0.122), (x + 0.012, y1, 0.122), (x - 0.012, y1, 0.122)], IZ_GRI)
    g.sid += 1
    nx, ny = 8, 4                                                    # su yüzeyi bölmeli (dalga köşelerde görünür)
    for i in range(nx):
        for j in range(ny):
            x0, x1 = -L + 2 * L * i / nx, -L + 2 * L * (i + 1) / nx
            y0, y1 = -W + 2 * W * j / ny, -W + 2 * W * (j + 1) / ny
            g.yuz([(x0, y0, 0.07), (x1, y0, 0.07), (x1, y1, 0.07), (x0, y1, 0.07)], HAVUZ_SU2 if i == 0 else HAVUZ_SU)
    g.sid += 1
    for y in (-0.43, 0.43):                                          # kulvar çizgileri
        levha(g, [(-L + 1.0, y - 0.04, 0.072), (L - 0.3, y - 0.04, 0.072), (L - 0.3, y + 0.04, 0.072), (-L + 1.0, y + 0.04, 0.072)], HAVUZ_CIZGI)
    for i in range(2):                                               # sığ uçta iki basamak
        x = -L + 0.35 * (i + 1)
        levha(g, [(x - 0.02, -W, 0.073), (x + 0.02, -W, 0.073), (x + 0.02, W, 0.073), (x - 0.02, W, 0.073)], PM("Su_Akis_Iz", "#d3f1f6"))
    su_halkasi(g, 0.8, 0.2, 0.34, 0.074, 10, 0.03)
    for y in (-0.25, 0.25):                                          # krom merdiven (derin uç, yan kenar)
        yol = [(L - 0.9, W - 0.12 + 0.0, 0.08), (L - 0.9, W - 0.12, 0.85), (L - 0.9, W + 0.1, 0.98), (L - 0.9, W + 0.3, 0.85), (L - 0.9, W + 0.3, 0.12)]
        boru9(g, [(p[0] + y, p[1], p[2]) for p in yol], 0.025, 5, KROM)
    # tramplen (derin uçta): beton ayak + beyaz tahta
    kutu(g, L + 0.05, L + 0.35, -0.2, 0.2, 0.12, 0.5, TRAVERTEN2)
    kutu(g, L - 0.85, L + 0.4, -0.22, 0.22, 0.5, 0.56, BEYAZ_BOYA, atla=())


def _havuz_hafif(g):
    L, W, k = 2.8, 1.3, 0.4
    kutu(g, -L - k, L + k, -W - k, W + k, 0.0, 0.06, TRAVERTEN)
    levha(g, [(-L, -W, 0.07), (L, -W, 0.07), (L, W, 0.07), (-L, W, 0.07)], HAVUZ_SU)


PARCA_HAFIF["havuz"] = _havuz_hafif


@_cevre("Şezlong çifti ve şemsiye (havuz başı)")
def sezlong(g):
    for sx in (-0.75, 0.75):
        kutu(g, sx - 0.32, sx + 0.32, -0.75, 0.55, 0.26, 0.32, BEYAZ_BOYA, atla=())
        kutu(g, sx - 0.3, sx + 0.3, -0.73, 0.53, 0.32, 0.39, VR, atla=())
        obox(g, (sx, 0.82, 0.56), (0.32, 0, 0), (0, 0.26, 0.2), (0, -0.025, 0.032), BEYAZ_BOYA)        # sırtlık (kalkık)
        obox(g, (sx, 0.8, 0.6), (0.3, 0, 0), (0, 0.25, 0.19), (0, -0.03, 0.04), VR)
        for y in (-0.6, 0.4):
            for dx in (-0.27, 0.27):
                cubuk(g, (sx + dx, y, 0.0), (sx + dx, y, 0.27), 0.05, BEYAZ_BOYA)
    dsil(g, 0, 0.1, 0.0, 0.06, 0.24, 8, TRAVERTEN2, kapak=(False, True))
    cubuk(g, (0, 0.1, 0.06), (0, 0.1, 2.35), 0.05, SEDIR2)
    torna(g, 0, 0.1, [(1.3, 1.98), (0.72, 2.24), (0.05, 2.42)], 8, [TN, BEYAZ_BOYA], kapak=(False, True), yum=False)
    torna(g, 0, 0.1, [(1.3, 1.98), (1.3, 1.9)], 8, TN, kapak=(False, False), yum=False)


TUGLA_K = PM("Tugla", "#b9705a")
IZ_TUGLA = PM("Iz", "#a35f4c")


def _tugla_ayak(g, x, y, h=2.05, e=0.24, top_=True):
    """Tuğla bahçe duvarı ayağı: taş başlık + taş küre."""
    kutu(g, x - e, x + e, y - e, y + e, 0.0, h, TUGLA_K)
    kutu(g, x - e - 0.05, x + e + 0.05, y - e - 0.05, y + e + 0.05, h, h + 0.1, PORTLAND, atla=())
    if top_:
        f0 = len(g.f)
        top(g, (x, y, h + 0.3), 0.17, 0.17, 0.17, PORTLAND2)
        _yum(g, f0)
        dsil(g, x, y, h + 0.1, h + 0.16, 0.09, 6, PORTLAND2, kapak=(False, False))


@_cevre("Tuğla bahçe duvarı (1,7 m, taş harpuşta, bir ucunda küre başlıklı ayak; bir hücre)")
def bahce_duvari_tugla(g):
    kutu(g, -A, A, -0.11, 0.11, 0.0, 1.62, TUGLA_K)
    kutu(g, -A, A, -0.16, 0.16, 1.62, 1.72, PORTLAND, atla=())
    kutu(g, -A, A, -0.14, 0.14, 0.0, 0.2, PM("Tugla", "#a9634f"))
    for j, z in enumerate((0.48, 0.76, 1.04, 1.32)):                 # tuğla sırası izleri (iki yüzde)
        for y, s in ((-0.112, 1), (0.112, -1)):
            for i in range(3):
                x = -A + 0.3 + i * 0.85 + (0.3 if j % 2 else 0.0)
                pts = [(x, y, z), (x + 0.5, y, z), (x + 0.5, y, z + 0.022), (x, y, z + 0.022)]
                levha(g, pts if s > 0 else pts[::-1], IZ_TUGLA)
    _tugla_ayak(g, -A, 0.0)


@_cevre("Bahçe kapısı (tuğla ayaklar arasında kemerli ahşap çift kanat, yanlarda kısa duvar)")
def bahce_kapisi_tugla(g):
    for s in (-1, 1):
        x0, x1 = (0.95, A) if s > 0 else (-A, -0.95)
        kutu(g, x0, x1, -0.11, 0.11, 0.0, 1.62, TUGLA_K)
        kutu(g, x0, x1, -0.16, 0.16, 1.62, 1.72, PORTLAND, atla=())
        _tugla_ayak(g, s * 0.95, 0.0, 2.25, 0.26)
    # iki kanat: düşey tahtalar, üst kenarı ortaya doğru yükselir
    for s in (-1, 1):
        for i in range(4):
            x0, x1 = s * (0.02 + i * 0.165), s * (0.02 + (i + 1) * 0.165 - 0.015)
            h = 1.75 - i * 0.09
            kutu(g, min(x0, x1), max(x0, x1), -0.03, 0.03, 0.1, h, VR, atla=())
        kutu(g, min(s * 0.02, s * 0.68), max(s * 0.02, s * 0.68), -0.05, 0.05, 0.3, 0.4, DEMIR_S, atla=())
        kutu(g, min(s * 0.02, s * 0.68), max(s * 0.02, s * 0.68), -0.05, 0.05, 1.2, 1.3, DEMIR_S, atla=())
    meyve(g, 0.08, -0.06, 0.95, 0.045, PIRINC, n=5)


CAKIL = PM("Cakil_Iz", "#ddd4c2")
CAKIL2 = PM("Cakil_Iz", "#cdc2ad")


@_cevre("Arsa zemini: çakıl araba yolu (bir hücre)")
def arsa_cakil(g):
    e = HUCRE / 2
    rnd = random.Random(77)
    kutu(g, -e, e, -e, e, 0.0, 0.035, CAKIL)
    for _ in range(14):
        x, y, r = rnd.uniform(-e + 0.2, e - 0.2), rnd.uniform(-e + 0.2, e - 0.2), rnd.uniform(0.05, 0.13)
        kutu(g, x - r, x + r, y - r * 0.7, y + r * 0.7, 0.035, 0.042, CAKIL2 if rnd.random() < 0.7 else PM("Cakil_Iz", "#ebe4d6"), atla=())


# ---------------------------------------------------------------- u124: parsel zeminleri ve kenarları
# Şehirdeki her binanın arsası kendi zeminiyle döşenir (AtolyeKurucu: parsel düzeni). Hepsi bir hücre (2,8 × 2,8 m), üstü
# 4–5 cm; desenler üst yüzde ince levha (az üçgen). "_Iz": kalem konturu yok (hücre hücre çizgi ızgarası olmasın).

def _ust(g, x0, x1, y0, y1, z, mat):
    """Üstten görünen düz dörtgen (yalnız üst yüz)."""
    levha(g, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)


CIM_A = PM("Cim_Iz", "#8cc46a")
CIM_B = PM("Cim_Iz", "#88bf66")
PATIKA = PM("Meydan_Iz", "#d9d1c1")
PATIKA2 = PM("Meydan_Iz", "#c9c0ae")
BETON = PM("Beton_Iz", "#d2cfc7")
BETON_DERZ = PM("Beton_Iz", "#b7b3aa")
TUGLA_Z = PM("TuglaZemin_Iz", "#b9775a")
TUGLA_Z2 = PM("TuglaZemin_Iz", "#c98a69")
TUGLA_DERZ = PM("TuglaZemin_Iz", "#8f5a45")
PLAKA = PM("Meydan_Iz", "#d3cfc6")
PLAKA2 = PM("Meydan_Iz", "#c5c0b5")
PLAKA_DERZ = PM("Meydan_Iz", "#a9a49a")
ASFALT_P = PM("AsfaltZemin_Iz", "#6d7075")
ASFALT_P2 = PM("AsfaltZemin_Iz", "#64676c")
CIZGI_P = PM("Cizgi_Iz", "#eeece3")
VERANDA = PM("Ahsap_Iz", "#b78d64")
VERANDA2 = PM("Ahsap_Iz", "#a67c55")
BORDUR = PM("Beton", "#cbc7be")


@_cevre("Arsa zemini: çim (bir hücre; biçilmiş şeritli)")
def arsa_cim(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.04, CIM_A)
    for i in range(0, 4, 2):                                       # biçme şeritleri (ön-arka)
        _ust(g, -e + i * e / 2, -e + (i + 1) * e / 2, -e, e, 0.0405, CIM_B)


@_cevre("Arsa zemini: çimde taş basamaklı yürüme yolu (bir hücre; yol ön-arka)")
def arsa_patika(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.04, CIM_A)
    _ust(g, -e, -0.55, -e, e, 0.0405, CIM_B)
    _ust(g, -0.55, 0.55, -e, e, 0.0405, PATIKA2)                   # kenar taşı
    for i in range(4):
        y = -e + 0.08 + i * (HUCRE / 4)
        _ust(g, -0.47, 0.47, y, y + HUCRE / 4 - 0.12, 0.041, PATIKA)


@_cevre("Arsa zemini: beton araba yolu (bir hücre; derzli, tekerlek izli)")
def arsa_giris(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.045, BETON)
    for y in (-e + 0.02, 0.0):
        _ust(g, -e, e, y - 0.02, y + 0.02, 0.0455, BETON_DERZ)
    _ust(g, -0.02, 0.02, -e, e, 0.0455, BETON_DERZ)
    for x in (-0.85, 0.85):                                        # tekerlek izi (hafif koyu)
        _ust(g, x - 0.22, x + 0.22, -e, e, 0.0452, PM("Beton_Iz", "#c6c2b9"))


@_cevre("Arsa zemini: tuğla döşeme (bir hücre; şaşırtmalı sıra)")
def arsa_tugla(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.045, TUGLA_DERZ)
    n = 12
    s = HUCRE / n
    for j in range(n):
        y0 = -e + j * s
        _ust(g, -e, e, y0 + 0.02, y0 + s - 0.02, 0.0455, TUGLA_Z if j % 2 else TUGLA_Z2)
        k = 0.0 if j % 2 else 0.25
        for i in range(6):
            x = -e + k + i * 0.5
            if -e < x < e:
                _ust(g, x - 0.018, x + 0.018, y0, y0 + s, 0.0458, TUGLA_DERZ)


@_cevre("Arsa zemini: taş plaka döşeme (bir hücre; büyük kare plakalar)")
def arsa_tas(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.045, PLAKA_DERZ)
    for i in range(4):
        for j in range(4):
            x0, y0 = -e + i * e / 2, -e + j * e / 2
            _ust(g, x0 + 0.025, x0 + e / 2 - 0.025, y0 + 0.025, y0 + e / 2 - 0.025, 0.0455, PLAKA if (i * 3 + j * 5) % 4 else PLAKA2)


@_cevre("Arsa zemini: servis betonu (bir hücre; iri derz, birkaç leke)")
def arsa_beton(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.045, PM("Beton_Iz", "#c7c4bc"))
    _ust(g, -e, e, -0.02, 0.02, 0.0455, BETON_DERZ)
    _ust(g, -0.02, 0.02, -e, e, 0.0455, BETON_DERZ)
    rnd = random.Random(5)
    for _ in range(3):
        x, y, r = rnd.uniform(-1.0, 1.0), rnd.uniform(-1.0, 1.0), rnd.uniform(0.15, 0.3)
        _ust(g, x - r, x + r, y - r * 0.7, y + r * 0.7, 0.0456, PM("Beton_Iz", "#b9b6ae"))


@_cevre("Arsa zemini: otopark yeri (bir hücre; asfalt, iki yanda beyaz park çizgisi; araba ön-arka)")
def arsa_otopark(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.04, ASFALT_P)
    for x in (-e + 0.06, e - 0.06):
        _ust(g, x - 0.05, x + 0.05, -e, e, 0.0405, CIZGI_P)


@_cevre("Arsa zemini: asfalt (bir hücre; otopark geçişi, kamyon yolu)")
def arsa_asfalt(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.04, ASFALT_P)
    _ust(g, -0.6, 0.6, -0.9, 0.9, 0.0403, ASFALT_P2)


@_cevre("Arsa zemini: ahşap veranda (bir hücre; tahtalar yan yana)")
def arsa_veranda(g):
    e = HUCRE / 2
    kutu(g, -e, e, -e, e, 0.0, 0.12, VERANDA2)
    for i in range(14):
        x = -e + i * HUCRE / 14
        _ust(g, x + 0.012, x + HUCRE / 14 - 0.012, -e, e, 0.1205, VERANDA)


def _zemin_hafif(renk, z=0.045):
    def f(g):
        e = HUCRE / 2
        kutu(g, -e, e, -e, e, 0.0, z, renk)
    return f


for _ad, _r, _z in (("arsa_cim", CIM_A, 0.04), ("arsa_patika", CIM_A, 0.04), ("arsa_giris", BETON, 0.045), ("arsa_tugla", TUGLA_Z, 0.045),
                    ("arsa_tas", PLAKA, 0.045), ("arsa_beton", BETON, 0.045), ("arsa_otopark", ASFALT_P, 0.04), ("arsa_asfalt", ASFALT_P, 0.04),
                    ("arsa_veranda", VERANDA, 0.12)):
    PARCA_HAFIF[_ad] = _zemin_hafif(_r, _z)


@_cevre("Bordür (beton, 15 cm; bir hücre boyu)")
def bordur(g):
    kutu(g, -A, A, -0.08, 0.08, 0.0, 0.16, BORDUR)


@_cevre("Tel örgü çit (galvaniz direkler, üst boru, örgü; 1,8 m, bir hücre)", "donati:cit_tel")
def cit_tel(g):
    gri, gri2 = PM("Metal", "#9aa1a8"), PM("Metal", "#7f878f")
    for x in (-A + 0.05, A - 0.05):
        dsil(g, x, 0, 0.0, 1.85, 0.045, 6, gri2)
    cubuk(g, (-A, 0, 1.78), (A, 0, 1.78), 0.045, gri)
    cubuk(g, (-A, 0, 0.12), (A, 0, 0.12), 0.03, gri)
    for i in range(1, 12):                                        # örgü: ince düşey ve çapraz teller
        x = -A + i * HUCRE / 12
        kutu(g, x - 0.008, x + 0.008, -0.008, 0.008, 0.12, 1.76, gri, atla=())
    for z in (0.6, 1.2):
        kutu(g, -A, A, -0.008, 0.008, z - 0.008, z + 0.008, gri, atla=())


def _araba(g, renk, kombi=False):
    """Park etmiş otomobil (4,3 × 1,8 m; boyu y ekseninde, ön −y)."""
    gov, gov2 = PM("Boya", renk), PM("Boya", renk)
    cam = PM("Cam", "#4b5d6e")
    lastik = PM("Lastik", "#2c2d31")
    L, W = 2.15, 0.88
    kutu(g, -W, W, -L, L, 0.28, 0.78, gov)                                         # gövde
    kutu(g, -W + 0.04, W - 0.04, -L - 0.04, -L + 0.18, 0.3, 0.5, PM("Metal", "#8d9298"))   # tampon ön
    kutu(g, -W + 0.04, W - 0.04, L - 0.18, L + 0.04, 0.3, 0.5, PM("Metal", "#8d9298"))     # tampon arka
    yb, ys = (-0.55, 1.95) if kombi else (-0.55, 1.15)
    kati(g, [(-W + 0.08, yb - 0.45, 0.78), (W - 0.08, yb - 0.45, 0.78), (W - 0.08, ys + 0.2, 0.78), (-W + 0.08, ys + 0.2, 0.78),
             (-W + 0.16, yb, 1.32), (W - 0.16, yb, 1.32), (W - 0.16, ys, 1.32), (-W + 0.16, ys, 1.32)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], cam)        # kabin camı
    kutu(g, -W + 0.17, W - 0.17, yb + 0.02, ys - 0.02, 1.32, 1.37, gov2, atla=())        # tavan
    for sx in (-W - 0.01, W + 0.01):
        for sy in (-1.35, 1.35):
            kutu(g, sx - 0.12 if sx > 0 else sx, sx if sx > 0 else sx + 0.12, sy - 0.34, sy + 0.34, 0.0, 0.62, lastik)
    for sx in (-0.6, 0.6):                                                           # farlar, stoplar
        kutu(g, sx - 0.16, sx + 0.16, -L - 0.01, -L + 0.02, 0.58, 0.7, PM("Isik", "#f4f0d8"), atla=())
        kutu(g, sx - 0.16, sx + 0.16, L - 0.02, L + 0.01, 0.58, 0.7, PM("Isik", "#c94a3e"), atla=())


for _i, (_renk, _kombi) in enumerate((("#c0453a", False), ("#3f6ea8", False), ("#ecebe6", True), ("#5d6369", False),
                                     ("#3c7356", True), ("#d8a93a", False)), 1):
    ekle("park_araba_%d" % _i, "cevre", "Park etmiş otomobil (%s)" % _renk, (lambda r, k: (lambda g: _araba(g, r, k)))(_renk, _kombi))


# ---------------------------------------------------------------- ücra ev süsleri: odunluk, çiftlik kapısı, taş baca

@_cevre("Odunluk (sundurma çatılı açık baraka: istifli odun, kütük ve balta)")
def odunluk(g):
    for x in (-1.25, 1.25):
        cubuk(g, (x, -0.5, 0.0), (x, -0.5, 2.05), 0.11, AHSAP2)
        cubuk(g, (x, 0.5, 0.0), (x, 0.5, 1.6), 0.11, AHSAP2)
    kutu(g, -1.25, 1.25, 0.47, 0.53, 0.1, 1.55, AHSAP, atla=())                               # arka tahta perde
    for i in range(1, 8):
        x = -1.25 + i * 0.3125
        levha(g, [(x - 0.012, 0.468, 0.1), (x + 0.012, 0.468, 0.1), (x + 0.012, 0.468, 1.55), (x - 0.012, 0.468, 1.55)], IZ_SEDIR)
    for x in (-1.3, 1.3):                                                                       # yan perdeler (yarım)
        kutu(g, x - 0.03, x + 0.03, -0.1, 0.5, 0.1, 1.5, AHSAP, atla=())
    # tek eğimli çatı (öne yüksek)
    kati(g, [(-1.5, -0.8, 2.12), (1.5, -0.8, 2.12), (1.5, 0.72, 1.58), (-1.5, 0.72, 1.58),
             (-1.5, -0.8, 2.2), (1.5, -0.8, 2.2), (1.5, 0.72, 1.66), (-1.5, 0.72, 1.66)],
         [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], CT)
    uc = PM("Ahsap", "#d9b58a")
    for k in range(5):                                                                          # istif
        for i in range(8 - (k % 2)):
            x = -1.0 + i * 0.285 + (k % 2) * 0.14
            silindir(g, (x, -0.28, 0.14 + k * 0.245), (x, 0.4, 0.14 + k * 0.245), 0.13, 0.13, 6, AHSAP, kapak_mat=uc)
    dsil(g, 1.75, -0.55, 0.0, 0.42, 0.26, 8, AHSAP2, kapak=(False, True), kapak_mat=uc)         # kütük + balta
    cubuk(g, (1.75, -0.55, 0.42), (1.98, -0.5, 1.0), 0.04, SEDIR2)
    kutu(g, 1.66, 1.82, -0.59, -0.51, 0.42, 0.56, PM("Metal", "#8d969e"), atla=())


@_cevre("Çiftlik kapısı (beş çıtalı ahşap kapı, çapraz payanda; kır çitiyle aynı hizada; bir hücre)")
def ciftlik_kapisi(g):
    ah, ah2 = PM("Ahsap", "#9a8068"), PM("Ahsap", "#84705c")
    for x in (-A + 0.1, A - 0.1):
        kutu(g, x - 0.085, x + 0.085, -0.085, 0.085, 0.0, 1.38, ah2)
        kati(g, [(x - 0.085, -0.085, 1.38), (x + 0.085, -0.085, 1.38), (x + 0.085, 0.085, 1.38), (x - 0.085, 0.085, 1.38), (x, 0, 1.48)],
             [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], ah2, ic=(x, 0, 1.3))
    x0, x1 = -A + 0.22, A - 0.24
    for z in (0.22, 0.44, 0.66, 0.9, 1.16):
        kutu(g, x0, x1, -0.09, -0.05, z - 0.045, z + 0.045, ah, atla=())
    for x in (x0, x1 - 0.09, (x0 + x1) / 2 - 0.045):
        kutu(g, x, x + 0.09, -0.11, -0.05, 0.16, 1.24, ah, atla=())
    cubuk(g, (x0 + 0.06, -0.12, 0.2), ((x0 + x1) / 2, -0.12, 1.18), 0.08, ah, t2=0.03)
    cubuk(g, (x1 - 0.06, -0.12, 0.2), ((x0 + x1) / 2, -0.12, 1.18), 0.08, ah, t2=0.03)


@_cevre("Taş baca (duvara yaslanan dış ocak bacası: geniş etek, omuz, ince gövde, iki külah; 7 m)")
def tas_baca(g):
    # kök: bacanın duvara değen yüzünün alt ortası; baca −Y'ye (duvardan dışarı) çıkar. Süs açısıyla duvara çevrilir.
    rnd = random.Random(9)
    kutu(g, -0.75, 0.75, -0.6, 0.0, 0.0, 2.3, TAS)
    kati(g, [(-0.75, -0.6, 2.3), (0.75, -0.6, 2.3), (0.75, 0.0, 2.3), (-0.75, 0.0, 2.3),
             (-0.42, -0.5, 3.1), (0.42, -0.5, 3.1), (0.42, 0.0, 3.1), (-0.42, 0.0, 3.1)],
         [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], TAS3, ic=(0, -0.3, 2.6))
    kutu(g, -0.42, 0.42, -0.5, 0.0, 3.1, 6.7, TAS)
    kutu(g, -0.5, 0.5, -0.58, 0.08, 6.7, 6.84, TAS3, atla=())
    for sx in (-0.2, 0.2):
        dsil(g, sx, -0.25, 6.84, 7.22, 0.12, 6, KULAH, r1=0.09, kapak=(False, True), kapak_mat=DEMIR_S)
    for _ in range(12):                                                                         # taş örgü lekeleri (ön yüz)
        z = rnd.uniform(0.2, 6.2)
        w = 0.6 if z < 2.2 else 0.3
        x = rnd.uniform(-w, w - 0.25)
        y = -0.6 if z < 2.2 else -0.5
        if 2.2 <= z <= 3.2:
            continue
        kutu(g, x, x + rnd.uniform(0.25, 0.4), y - 0.025, y, z, z + rnd.uniform(0.18, 0.28), rnd.choice((TAS2, TAS3)), atla=())


# ---------------------------------------------------------------- köşk / villa girişi: portiko

@parca("konut", "Villa girişi: dört sütunlu portiko, üçgen alınlık, yelpaze ışıklıklı çift kapı, basamaklar")
def kapi_portiko(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.8, 0.94, 0, 0.1, 0.3, 2.14, SIVA_L)
    c.kutu(g, 1.86, 2.0, 0, 0.1, 0.3, 2.14, SIVA_L)
    c.kutu(g, 0.8, 2.0, 0, 0.12, 2.06, 2.14, SIVA_L)
    panelli_kapi(g, c, 0.94, 1.86, 0.3, 2.06, cift=True)
    yelpaze(g, c, 1.4, 2.14, 0.4)
    # sahanlık + iki basamak
    c.kutu(g, -0.08, HUCRE + 0.08, 0, 1.55, 0.0, 0.3, PORTLAND)
    c.kutu(g, 0.1, HUCRE - 0.1, 1.55, 1.85, 0.0, 0.2, PORTLAND2)
    c.kutu(g, 0.1, HUCRE - 0.1, 1.85, 2.15, 0.0, 0.1, PORTLAND)
    for uu in (0.14, 0.62, HUCRE - 0.62, HUCRE - 0.14):                                 # dört sütun (çifter)
        p = c.p(uu, 1.32, 0)
        kutu(g, p[0] - 0.17, p[0] + 0.17, p[1] - 0.17, p[1] + 0.17, 0.3, 0.42, PORTLAND2)
        dsil(g, p[0], p[1], 0.42, 2.3, 0.13, 8, SIVA_L, r1=0.11, kapak=(False, False))
        kutu(g, p[0] - 0.16, p[0] + 0.16, p[1] - 0.16, p[1] + 0.16, 2.3, 2.4, SIVA_L, atla=())
    for uu in (0.14, HUCRE - 0.14):                                                      # duvardaki yarım pilastrlar
        c.kutu(g, uu - 0.13, uu + 0.13, 0, 0.08, 0.3, 2.4, SIVA_L)
    c.kutu(g, -0.06, HUCRE + 0.06, 0, 1.52, 2.4, 2.66, SIVA_L)                           # arşitrav + friz
    c.kutu(g, -0.14, HUCRE + 0.14, 0, 1.6, 2.66, 2.74, PORTLAND)                         # korniş
    c.prizma_uc(g, -0.14, HUCRE + 0.14, 0.0, 1.6, 2.74, 0.62, SIVA_L)                    # alınlık (beşik çatılı)
    p = c.p(1.4, 1.605, 2.96)
    silindir(g, p, c.p(1.4, 1.63, 2.96), 0.13, 0.13, 8, PORTLAND2)
    p = c.p(1.4, 0.75, 2.38)                                                             # asılı fener
    cubuk(g, p, (p[0], p[1], 2.2), 0.02, DEMIR_S)
    kutu(g, p[0] - 0.07, p[0] + 0.07, p[1] - 0.07, p[1] + 0.07, 2.0, 2.2, ISIK, atla=())


def _portiko_hafif(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.94, 1.86, 0, 0.05, 0.3, 2.06, VR)
    c.kutu(g, -0.08, HUCRE + 0.08, 0, 1.55, 0.0, 0.3, PORTLAND)
    for uu in (0.2, HUCRE - 0.2):
        p = c.p(uu, 1.32, 0)
        kutu(g, p[0] - 0.14, p[0] + 0.14, p[1] - 0.14, p[1] + 0.14, 0.3, 2.4, SIVA_L)
    c.kutu(g, -0.06, HUCRE + 0.06, 0, 1.52, 2.4, 2.72, SIVA_L)
    c.prizma_uc(g, -0.14, HUCRE + 0.14, 0.0, 1.6, 2.72, 0.62, SIVA_L)


PARCA_HAFIF["kapi_portiko"] = _portiko_hafif


# ---------------------------------------------------------------- Edwardian malikâne (ed_): altı tuğla, üstü beyaz kaba sıva

def _ed_pencere(g, c, u0, u1, z0, z1):
    """Edwardian kanatlı pencere: üç göz, üstte küçük bölmeli vasistas, beyaz ahşap kasa, tuğla denizlik."""
    cokgen(g, c, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], CAM, 0.012)
    zt = z0 + (z1 - z0) * 0.7
    w = (u1 - u0) / 3.0
    for i in range(4):
        uu = u0 + w * i
        c.kutu(g, uu - 0.035, uu + 0.035, 0, 0.06, z0, z1, SILME)
    c.kutu(g, u0 - 0.035, u1 + 0.035, 0, 0.06, z1, z1 + 0.07, SILME)
    c.kutu(g, u0 - 0.035, u1 + 0.035, 0, 0.06, z0 - 0.07, z0, SILME)
    c.kutu(g, u0, u1, 0.012, 0.07, zt - 0.03, zt + 0.03, SILME)
    for i in range(3):
        for j in (1, 2):
            uu = u0 + w * i + w * j / 3.0
            iz(g, c, uu - 0.012, uu + 0.012, zt, z1, IZ_BEYAZ, 0.02)
        iz(g, c, u0 + w * i, u0 + w * (i + 1), (zt + z1) / 2 - 0.012, (zt + z1) / 2 + 0.012, IZ_BEYAZ, 0.02)
    iz(g, c, u0 + 0.04, u1 - 0.04, zt - 0.5, zt - 0.04, IZ_PERDE[0], 0.016)
    c.kutu(g, u0 - 0.12, u1 + 0.12, 0, 0.13, z0 - 0.15, z0 - 0.07, TUGLA)


@parca("konut", "Edwardian üst kat: beyaz kaba sıva, üç gözlü kanatlı pencere")
def ed_ust(g):
    c = on()
    panel(g, c, SIVA_L)
    _ed_pencere(g, c, 0.62, 2.18, 0.85, 2.3)
    for i, (u, z) in enumerate(((0.2, 0.4), (2.3, 2.6), (0.25, 2.5), (2.1, 0.3))):         # kaba sıva lekeleri
        iz(g, c, u, u + 0.28, z, z + 0.05, IZ_SIVA, 0.012)


@parca("konut", "Edwardian üst kat: camlı kapı + beyaz ahşap balkon (torna korkuluk, konsollar)")
def ed_balkon(g):
    c = on()
    panel(g, c, SIVA_L)
    cokgen(g, c, [(0.85, 0.12), (1.95, 0.12), (1.95, 2.3), (0.85, 2.3)], CAM, 0.012)
    for uu in (0.85, 1.4, 1.95):
        c.kutu(g, uu - 0.035, uu + 0.035, 0, 0.06, 0.12, 2.3, SILME)
    c.kutu(g, 0.81, 1.99, 0, 0.06, 2.3, 2.38, SILME)
    for zz in (0.75, 1.6):
        iz(g, c, 0.85, 1.95, zz - 0.012, zz + 0.012, IZ_BEYAZ, 0.02)
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.85, 0.0, 0.1, SILME)                                  # balkon döşemesi
    for uu in (0.4, HUCRE - 0.4):                                                          # konsollar
        kati(g, [c.p(uu - 0.05, 0, 0.0), c.p(uu + 0.05, 0, 0.0), c.p(uu + 0.05, 0.7, 0.0), c.p(uu - 0.05, 0.7, 0.0),
                 c.p(uu - 0.05, 0, -0.55), c.p(uu + 0.05, 0, -0.55)],
             [[0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 2], [0, 3, 4], [4, 3, 2, 5]], SILME, ic=c.p(uu, 0.2, -0.15))
    c.kutu(g, 0.2, HUCRE - 0.2, 0.76, 0.84, 0.95, 1.03, SILME, arka=True)                   # küpeşte
    for uu in (0.24, HUCRE - 0.24):
        c.kutu(g, uu - 0.04, uu + 0.04, 0.0, 0.84, 0.95, 1.03, SILME, arka=True)
        c.kutu(g, uu - 0.05, uu + 0.05, 0.75, 0.85, 0.1, 1.1, SILME, arka=True)
    g.sid += 1
    for i in range(11):                                                                    # korkuluk çubukları (iz)
        uu = 0.38 + i * (HUCRE - 0.76) / 10.0
        pts = [c.p(uu - 0.022, 0.8, 0.1), c.p(uu + 0.022, 0.8, 0.1), c.p(uu + 0.022, 0.8, 0.95), c.p(uu - 0.022, 0.8, 0.95)]
        g.yuz(pts, IZ_BEYAZ)
        g.yuz(pts[::-1], IZ_BEYAZ)
    g.sid += 1


# ---------------------------------------------------------------- modern villa (mv_): beyaz sıva, geniş cam, sedir kaplama, düz çatı

@parca("konut", "Modern villa: boydan boya cam cephe (antrasit doğrama, sürme kapı)")
def mv_cam(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.0, HUCRE, 0, 0.015, 0.08, 2.66, CAM)
    for uu in (0.0, HUCRE / 2 - 0.025, HUCRE - 0.05):
        c.kutu(g, uu, uu + 0.05, 0, 0.07, 0.0, 2.66, ANTRASIT)
    c.kutu(g, 0.0, HUCRE, 0, 0.08, 0.0, 0.08, ANTRASIT)
    c.kutu(g, 0.0, HUCRE, 0, 0.08, 2.66, 2.72, ANTRASIT)
    c.kutu(g, HUCRE / 2 + 0.12, HUCRE / 2 + 0.16, 0.015, 0.05, 1.0, 1.3, ANTRASIT)          # sürme kapı kolu


@parca("konut", "Modern villa: geniş yatay pencere")
def mv_pencere(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.3, HUCRE - 0.3, 0, 0.015, 0.95, 2.25, CAM)
    for a, b, z0, z1 in ((0.25, HUCRE - 0.25, 0.9, 0.95), (0.25, HUCRE - 0.25, 2.25, 2.3)):
        c.kutu(g, a, b, 0, 0.07, z0, z1, ANTRASIT)
    for uu in (0.25, 1.0, HUCRE - 0.3):
        c.kutu(g, uu, uu + 0.05, 0, 0.07, 0.95, 2.25, ANTRASIT)


@parca("konut", "Modern villa: düz beyaz duvar, dar düşey pencere")
def mv_duz(g):
    c = on()
    panel(g, c)
    c.kutu(g, 2.0, 2.36, 0, 0.015, 0.5, 2.4, CAM2)
    c.kutu(g, 1.96, 2.4, 0, 0.05, 0.45, 0.5, ANTRASIT)
    c.kutu(g, 1.96, 2.4, 0, 0.05, 2.4, 2.45, ANTRASIT)
    c.kutu(g, 1.96, 2.0, 0, 0.05, 0.5, 2.4, ANTRASIT)
    c.kutu(g, 2.36, 2.4, 0, 0.05, 0.5, 2.4, ANTRASIT)
    iz(g, c, 0.0, 1.8, 1.49, 1.51, IZ_D, 0.012)


@parca("konut", "Modern villa: sedir çıta kaplama")
def mv_ahsap(g):
    c = on()
    panel(g, c, SEDIR)
    for i in range(1, 12):
        uu = i * HUCRE / 12.0
        iz(g, c, uu - 0.014, uu + 0.014, 0.0, KAT, IZ_SEDIR, 0.012)
    c.kutu(g, 1.0, 1.8, 0, 0.015, 1.5, 2.3, CAM2)
    for a, b, z0, z1 in ((0.96, 1.84, 1.45, 1.5), (0.96, 1.84, 2.3, 2.35), (0.96, 1.0, 1.5, 2.3), (1.8, 1.84, 1.5, 2.3)):
        c.kutu(g, a, b, 0, 0.05, z0, z1, ANTRASIT)


@parca("konut", "Modern villa girişi: sedir pivot kapı, yan cam, düz beton saçak, ince çelik dikme")
def mv_kapi(g):
    c = on()
    panel(g, c)
    acilir = kapi_boslugu(g, c, 0.55, 1.75, 0.06, 2.4)
    with kapi_mentese(g, c, 0.55, 1.75) if acilir else kanat(g, 0):
        c.kutu(g, 0.55, 1.75, 0, 0.05, 0.06, 2.4, SEDIR)
        for i in range(1, 6):
            iz(g, c, 0.55 + i * 0.2 - 0.01, 0.55 + i * 0.2 + 0.01, 0.06, 2.4, IZ_SEDIR, 0.056)
        c.kutu(g, 1.6, 1.64, 0.05, 0.12, 0.8, 1.7, ANTRASIT)                                    # uzun kapı kolu
        if acilir:
            kanat_arkasi(g, c, 0.55, 1.75, 0.06, 2.4, SEDIR)
    c.kutu(g, 1.85, 2.4, 0, 0.015, 0.06, 2.4, CAM2)
    for a, b, z0, z1 in ((0.5, 2.45, 2.4, 2.46), (0.5, 0.55, 0.0, 2.4), (1.75, 1.85, 0.0, 2.4), (2.4, 2.45, 0.0, 2.4)):
        c.kutu(g, a, b, 0, 0.07, z0, z1, ANTRASIT)
    c.kutu(g, 0.1, HUCRE + 0.3, 0, 1.5, 2.52, 2.66, SILME)                                  # düz saçak
    p = c.p(HUCRE + 0.18, 1.38, 0)
    cubuk(g, (p[0], p[1], 0.0), (p[0], p[1], 2.52), 0.07, ANTRASIT)
    c.kutu(g, 0.35, 2.6, 0, 1.3, 0.0, 0.06, BETON)                                          # eşik levhası
    c.kutu(g, 0.18, 0.4, 0.02, 0.05, 1.5, 1.72, ANTRASIT)                                   # kapı numarası levhası
    iz(g, c, 0.24, 0.34, 1.55, 1.67, IZ_BEYAZ, 0.052)


@parca("bant", "Modern villa saçağı: ince beyaz konsol döşeme")
def mv_sacak(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, 0, 0.42, -0.16, 0.0, SILME)


@parca("kose", "Modern villa köşesi: saçak döşemesinin köşesi")
def mv_kose(g):
    kutu(g, -A - 0.42, -A, -A - 0.42, -A, KAT - 0.16, KAT, SILME, atla=())


@parca("cati", "Çatı terası: ahşap döşeme, pergola, iki koltuk ve masa (düz çatıda)")
def mv_teras(g):
    # kök: kapı hücresinin ortasından 0,3 m içeride, çatı tabanı
    kutu(g, -1.15, 1.15, -1.0, 0.9, 0.08, 0.14, SEDIR)
    for i in range(1, 8):
        y = -1.0 + i * 0.2375
        levha(g, [(-1.15, y - 0.01, 0.142), (1.15, y - 0.01, 0.142), (1.15, y + 0.01, 0.142), (-1.15, y + 0.01, 0.142)], IZ_SEDIR)
    for x in (-1.05, 1.05):
        for y in (-0.9, 0.8):
            cubuk(g, (x, y, 0.14), (x, y, 2.3), 0.09, ANTRASIT)
    for y in (-0.9, 0.8):
        kutu(g, -1.2, 1.2, y - 0.05, y + 0.05, 2.3, 2.42, ANTRASIT, atla=())
    for i in range(7):
        x = -1.05 + i * 0.35
        kutu(g, x - 0.03, x + 0.03, -1.1, 1.0, 2.42, 2.52, SEDIR2, atla=())
    for sx in (-0.55, 0.55):                                                                # iki koltuk
        kutu(g, sx - 0.28, sx + 0.28, -0.1, 0.5, 0.14, 0.42, BEYAZ_BOYA)
        kutu(g, sx - 0.28, sx + 0.28, 0.36, 0.5, 0.42, 0.8, BEYAZ_BOYA)
        kutu(g, sx - 0.24, sx + 0.24, -0.08, 0.36, 0.42, 0.5, VR, atla=())
    dsil(g, 0.0, -0.5, 0.14, 0.44, 0.05, 6, ANTRASIT)
    dsil(g, 0.0, -0.5, 0.44, 0.48, 0.3, 8, BEYAZ_BOYA, kapak=(True, True))


# ---------------------------------------------------------------- garaj kanadı (gj_): duvar bloğun renginde

@parca("konut", "Garaj kanadı: seksiyonel beyaz garaj kapısı (üst sırası camlı), fener, beton eşik")
def gj_kapi(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.22, 0.34, 0, 0.08, 0.0, 2.36, PORTLAND)
    c.kutu(g, HUCRE - 0.34, HUCRE - 0.22, 0, 0.08, 0.0, 2.36, PORTLAND)
    c.kutu(g, 0.16, HUCRE - 0.16, 0, 0.1, 2.36, 2.52, PORTLAND)
    c.kutu(g, 0.34, HUCRE - 0.34, 0, 0.04, 0.03, 2.36, BEYAZ_BOYA)
    for i in range(1, 4):
        zz = 0.03 + i * 2.33 / 4
        iz(g, c, 0.34, HUCRE - 0.34, zz - 0.012, zz + 0.012, IZ_GRI, 0.046)
    for i in range(4):                                                                      # üst sırada dört küçük cam
        u0 = 0.5 + i * 0.47
        cokgen(g, c, [(u0, 1.92), (u0 + 0.36, 1.92), (u0 + 0.36, 2.22), (u0, 2.22)], CAM2, 0.046)
    c.kutu(g, 1.3, 1.5, 0.04, 0.07, 0.5, 0.56, ANTRASIT)                                    # kol
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 0.7, 0.0, 0.035, BETON)
    c.kutu(g, 0.04, 0.14, 0.0, 0.14, 1.95, 2.02, DEMIR_S)                                   # fener
    c.kutu(g, 0.03, 0.15, 0.06, 0.18, 1.72, 1.95, ISIK)


@parca("konut", "Garaj kanadı: düz duvar, yüksekte küçük pencere")
def gj_duz(g):
    c = on()
    panel(g, c)
    sash(g, c, 1.0, 1.8, 1.55, 2.25, (2, 1), perde=0)


# ---------------------------------------------------------------- kır evi (kr_): moloz taş duvar, küçük pencere, tahta kapı


def _kr_duvar(g, c, tohum, yasak=None, n=11):
    """Moloz taş duvar: bloğun renginde gövde, üstünde düzensiz taş izleri (rol d: duvarın koyusu)."""
    panel(g, c)
    rnd = random.Random(tohum)
    k = 0
    while k < n:
        u = rnd.uniform(0.1, HUCRE - 0.6)
        z = rnd.uniform(0.1, KAT - 0.4)
        w, h = rnd.uniform(0.3, 0.5), rnd.uniform(0.16, 0.26)
        k += 1
        if yasak and u + w > yasak[0] and u < yasak[1] and z + h > yasak[2] and z < yasak[3]:
            continue
        cokgen(g, c, [(u + 0.03, z), (u + w - 0.03, z), (u + w, z + h * 0.5), (u + w - 0.04, z + h), (u + 0.04, z + h), (u, z + h * 0.5)], IZ_D, 0.012)


def _kr_pencere(g, c, u0, u1, z0, z1, kutu_=False):
    """Kır evi penceresi: derin oturmuş iki kanat, ahşap lento, taş denizlik."""
    um = (u0 + u1) / 2
    if KANAT:
        # u101: iki kanat dışarı açılır (menteşeler dış kenarlarda); ardında karanlık iç yüzey
        g.kanatli = True
        iz(g, c, u0, u1, z0, z1, IZ_IC, 0.004)
        for a, b, mnt in ((u0, um, u0), (um, u1, u1)):
            p = c.p(mnt, 0.012, 0.0)
            with kanat(g, K_PENCERE, p[0], p[1], -PENCERE_ACI if mnt == u0 else PENCERE_ACI):
                cokgen(g, c, [(a, z0), (b, z0), (b, z1), (a, z1)], CAM, 0.012)
                iz(g, c, a, b, (z0 + z1) / 2 - 0.012, (z0 + z1) / 2 + 0.012, IZ_BEYAZ, 0.02)
                iz(g, c, (a + b) / 2 - 0.012, (a + b) / 2 + 0.012, z0, z1, IZ_BEYAZ, 0.02)
                levha(g, [c.p(a, 0.011, z1), c.p(b, 0.011, z1), c.p(b, 0.011, z0), c.p(a, 0.011, z0)], CAM)      # kanadın arkası
    else:
        cokgen(g, c, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], CAM, 0.012)
    for uu in (u0, um, u1):
        c.kutu(g, uu - 0.035, uu + 0.035, 0, 0.05, z0, z1, SILME)
    c.kutu(g, u0 - 0.035, u1 + 0.035, 0, 0.05, z0 - 0.06, z0, SILME)
    c.kutu(g, u0 - 0.035, u1 + 0.035, 0, 0.05, z1, z1 + 0.06, SILME)
    if not KANAT:
        for a, b in ((u0, um), (um, u1)):
            iz(g, c, a, b, (z0 + z1) / 2 - 0.012, (z0 + z1) / 2 + 0.012, IZ_BEYAZ, 0.02)
            iz(g, c, (a + b) / 2 - 0.012, (a + b) / 2 + 0.012, z0, z1, IZ_BEYAZ, 0.02)
    c.kutu(g, u0 - 0.2, u1 + 0.2, 0, 0.08, z1 + 0.06, z1 + 0.26, AHSAP2)                    # ahşap lento
    c.kutu(g, u0 - 0.12, u1 + 0.12, 0, 0.14, z0 - 0.15, z0 - 0.06, TAS)                     # taş denizlik
    if kutu_:
        cicek_kutusu(g, c, u0 - 0.05, u1 + 0.05, z0 - 0.02)


@parca("konut", "Kır evi zemin: moloz taş duvar, iki kanatlı küçük pencere, çiçek kutusu")
def kr_pencere(g):
    c = on()
    _kr_duvar(g, c, 31, (0.7, 2.1, 0.7, 2.5))
    _kr_pencere(g, c, 0.92, 1.88, 1.0, 2.1, True)


@parca("konut", "Kır evi üst kat: saçak altında küçük pencere")
def kr_ust(g):
    c = on()
    _kr_duvar(g, c, 32, (0.8, 2.0, 0.6, 2.3))
    _kr_pencere(g, c, 1.0, 1.8, 0.95, 1.9)


@parca("konut", "Kır evi düz duvar: moloz taş")
def kr_duz(g):
    _kr_duvar(g, on(), 33, None, 14)


@parca("konut", "Kır evi kapısı: tahta kapı, taş söve, beşik çatılı ahşap sundurma, gül sarmaşığı, taş basamak")
def kr_kapi(g):
    c = on()
    _kr_duvar(g, c, 34, (0.5, 2.3, 0.0, 2.8), 12)
    c.kutu(g, 0.82, 0.95, 0, 0.09, 0.0, 2.1, TAS)
    c.kutu(g, 1.85, 1.98, 0, 0.09, 0.0, 2.1, TAS)
    c.kutu(g, 0.78, 2.02, 0, 0.11, 2.1, 2.3, TAS3)
    acilir = kapi_boslugu(g, c, 0.95, 1.85, 0.1, 2.1)
    with kapi_mentese(g, c, 0.95, 1.85) if acilir else kanat(g, 0):
        c.kutu(g, 0.95, 1.85, 0, 0.05, 0.1, 2.1, VR)
        for i in range(1, 5):
            iz(g, c, 0.95 + i * 0.18 - 0.01, 0.95 + i * 0.18 + 0.01, 0.1, 2.1, IZ_DEMIR, 0.056)
        for zz in (0.5, 1.75):                                                                  # demir menteşe kuşakları
            c.kutu(g, 0.97, 1.6, 0.05, 0.065, zz, zz + 0.06, DEMIR_S)
        cokgen(g, c, [(1.25, 1.35), (1.55, 1.35), (1.55, 1.65), (1.25, 1.65)], CAM2, 0.056)
        c.kutu(g, 1.68, 1.74, 0.05, 0.1, 1.02, 1.08, DEMIR_S)
        if acilir:
            kanat_arkasi(g, c, 0.95, 1.85, 0.1, 2.1, VR)
    c.kutu(g, 0.7, 2.1, 0, 0.55, 0.0, 0.1, TAS3)                                            # taş basamak
    # sundurma: iki payanda + beşik çatıcık
    for uu in (0.62, 2.18):
        cubuk(g, c.p(uu, 0.0, 1.75), c.p(uu, 0.8, 2.34), 0.08, AHSAP2)
        cubuk(g, c.p(uu, 0.0, 2.34), c.p(uu, 0.85, 2.34), 0.08, AHSAP2)
    sol, sag, tepe = 0.42, 2.38, 1.4
    for a, b in ((sol, tepe), (sag, tepe)):
        za, zb = 2.36, 2.95
        pts = [c.p(a, 0.0, za), c.p(a, 0.95, za), c.p(b, 0.95, zb), c.p(b, 0.0, zb)]
        ust = [(p[0], p[1], p[2] + 0.08) for p in pts]
        kati(g, pts + ust, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], CT, ic=c.p((a + b) / 2, 0.45, 2.7))
    cokgen(g, c, [(0.5, 2.4), (2.3, 2.4), (1.4, 2.93)], BEYAZ_BOYA, 0.9, cift=True)        # alınlık tahtası
    # gül sarmaşığı (kapının solunda)
    rnd = random.Random(5)
    for i in range(9):
        p = c.p(0.2 + rnd.uniform(0, 0.4), 0.06, 0.3 + i * 0.26)
        meyve(g, p[0], p[1], p[2], rnd.uniform(0.1, 0.16), YAPRAK, n=5)
        if i % 2 == 0:
            meyve(g, p[0] + 0.05, p[1] - 0.06, p[2] + 0.08, 0.06, CICEK[0], n=5)


@parca("kose", "Kır evi köşesi: iri köşe taşları (duvarın koyusu)")
def kr_kose(g):
    z, i = 0.0, 0
    while z < KAT - 0.01:
        w = 0.44 if i % 2 == 0 else 0.3
        kutu(g, -A - 0.035, -A + w, -A - 0.035, -A + (0.74 - w), z + 0.02, z + 0.4, D2, atla=())
        z += 0.5
        i += 1


# ---------------------------------------------------------------- ahır kanadı (ah_): tahta kaplama (bloğun renginde), taş etek



def _ah_duvar(g, c):
    panel(g, c)
    for i in range(1, 10):
        uu = i * HUCRE / 10.0
        iz(g, c, uu - 0.014, uu + 0.014, 0.42, KAT, IZ_D, 0.012)
    c.kutu(g, 0.0, HUCRE, 0, 0.05, 0.0, 0.42, TAS)
    for i, (u, w) in enumerate(((0.15, 0.5), (0.9, 0.42), (1.6, 0.55), (2.25, 0.4))):
        c.kutu(g, u, u + w, 0.05, 0.07, 0.08 + (i % 2) * 0.1, 0.3 + (i % 2) * 0.08, TAS2 if i % 2 else TAS3)


@parca("sanayi", "Ahır kanadı: tahta kaplama duvar, havalandırma yarıkları")
def ah_duz(g):
    c = on()
    _ah_duvar(g, c)
    for uu in (0.9, 1.4, 1.9):
        iz(g, c, uu - 0.05, uu + 0.05, 1.7, 2.4, IZ_GOLGE, 0.014)


@parca("sanayi", "Ahır kapısı: çift kanatlı büyük tahta kapı, beyaz çapraz kuşaklar, demir ray")
def ah_kapi(g):
    c = on()
    _ah_duvar(g, c)
    c.kutu(g, 0.3, HUCRE - 0.3, 0, 0.06, 0.0, 2.5, VR)
    iz(g, c, HUCRE / 2 - 0.012, HUCRE / 2 + 0.012, 0.0, 2.5, IZ_DEMIR, 0.066)
    for a, b in ((0.3, HUCRE / 2), (HUCRE / 2, HUCRE - 0.3)):
        for z0, z1 in ((0.08, 1.2), (1.3, 2.42)):
            c.kutu(g, a + 0.06, b - 0.06, 0.06, 0.085, z0, z0 + 0.09, SILME)
            c.kutu(g, a + 0.06, b - 0.06, 0.06, 0.085, z1 - 0.09, z1, SILME)
            c.kutu(g, a + 0.06, a + 0.15, 0.06, 0.085, z0, z1, SILME)
            c.kutu(g, b - 0.15, b - 0.06, 0.06, 0.085, z0, z1, SILME)
            cubuk(g, c.p(a + 0.1, 0.075, z0 + 0.05), c.p(b - 0.1, 0.075, z1 - 0.05), 0.09, SILME, t2=0.02)
    c.kutu(g, 0.15, HUCRE - 0.15, 0.02, 0.1, 2.52, 2.6, DEMIR_S)                             # ray
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.5, 0.0, 0.04, TAS3)                                     # taş eşik


def _ah_ust_duvar(g, c):
    panel(g, c)
    for i in range(1, 10):
        uu = i * HUCRE / 10.0
        iz(g, c, uu - 0.014, uu + 0.014, 0.0, KAT, IZ_D, 0.012)


@parca("sanayi", "Ahır üst kat: düz tahta kaplama (taş eteksiz), havalandırma yarıkları")
def ah_ust_duz(g):
    c = on()
    _ah_ust_duvar(g, c)
    for uu in (0.9, 1.4, 1.9):
        iz(g, c, uu - 0.05, uu + 0.05, 1.7, 2.4, IZ_GOLGE, 0.014)


@parca("sanayi", "Ahır üst kat: samanlık kapağı, vinç kirişi ve makara")
def ah_ust(g):
    c = on()
    _ah_ust_duvar(g, c)
    _ah_kapak(g, c)


@parca("sanayi", "Samanlık kapağı, vinç kirişi ve makara (yalnız süs; ahır türünde kapının üstüne, cephe)")
def ah_kapak(g):
    _ah_kapak(g, on())


def _ah_kapak(g, c):
    c.kutu(g, 0.85, 1.95, 0, 0.05, 0.3, 1.9, VR)
    for a, b, z0, z1 in ((0.85, 1.95, 0.3, 0.39), (0.85, 1.95, 1.81, 1.9), (0.85, 0.94, 0.3, 1.9), (1.86, 1.95, 0.3, 1.9)):
        c.kutu(g, a, b, 0.05, 0.075, z0, z1, SILME)
    cubuk(g, c.p(0.92, 0.065, 0.36), c.p(1.88, 0.065, 1.84), 0.09, SILME, t2=0.02)
    c.kutu(g, 1.34, 1.46, 0, 0.75, 2.3, 2.44, AHSAP2)                                           # vinç kirişi
    p = c.p(1.4, 0.65, 2.3)
    cubuk(g, p, (p[0], p[1], 1.85), 0.025, DEMIR_S)
    kutu(g, p[0] - 0.05, p[0] + 0.05, p[1] - 0.05, p[1] + 0.05, 1.75, 1.85, DEMIR_S, atla=())


# ---------------------------------------------------------------- Victoria "mansion block" (mb_): kırmızı tuğla + taş bantlar

def _mb_bantlar(g, c, z0=0.25, z1=KAT - 0.2, adim=0.55, yasak=None):
    z = z0
    while z < z1:
        if yasak and z + 0.16 > yasak[2] and z < yasak[3]:
            iz(g, c, 0.0, yasak[0], z, z + 0.16, IZ_TAS, 0.012)
            iz(g, c, yasak[1], HUCRE, z, z + 0.16, IZ_TAS, 0.012)
        else:
            iz(g, c, 0.0, HUCRE, z, z + 0.16, IZ_TAS, 0.012)
        z += adim


@parca("konut", "Mansion block zemin: tuğla + taş bantlı duvar, basık kemerli giyotin pencere")
def mb_zemin(g):
    c = on()
    panel(g, c)
    _mb_bantlar(g, c, yasak=(0.78, 2.02, 0.7, 2.75))
    sash(g, c, 0.9, 1.9, 0.85, 2.15, (2, 2), "basik", perde=1)
    kemer_halka(g, c, 1.4, 2.15, 0.56, 0.2, PORTLAND, "basik", 6, 0.04)
    c.kutu(g, 1.32, 1.48, 0, 0.09, 2.3, 2.6, PORTLAND2)
    c.kutu(g, 0.0, HUCRE, 0, 0.08, 0.0, 0.22, PORTLAND2)


@parca("konut", "Mansion block girişi: taş kemerli kapı, çift kanat, yelpaze ışıklık, fenerler, isim levhası")
def mb_kapi(g):
    c = on()
    panel(g, c)
    _mb_bantlar(g, c, yasak=(0.5, 2.3, 0.0, 3.0))
    c.kutu(g, 0.55, 0.85, 0, 0.14, 0.0, 2.05, PORTLAND)
    c.kutu(g, 1.95, 2.25, 0, 0.14, 0.0, 2.05, PORTLAND)
    c.kutu(g, 0.5, 0.9, 0, 0.18, 2.05, 2.15, PORTLAND2)
    c.kutu(g, 1.9, 2.3, 0, 0.18, 2.05, 2.15, PORTLAND2)
    panelli_kapi(g, c, 0.85, 1.95, 0.2, 2.1, cift=True, cam_ust=True)
    yelpaze(g, c, 1.4, 2.15, 0.55)
    kemer_halka(g, c, 1.4, 2.15, 0.6, 0.22, PORTLAND, "yarim", 8, 0.14)
    c.kutu(g, 1.31, 1.49, 0, 0.2, 2.72, 3.0, PORTLAND2)                                     # kilit taşı
    c.kutu(g, 0.6, 2.2, 0, 0.5, 0.0, 0.1, PORTLAND2)
    c.kutu(g, 0.7, 2.1, 0, 0.3, 0.1, 0.2, PORTLAND)
    for uu in (0.32, HUCRE - 0.32):                                                         # fenerler
        c.kutu(g, uu - 0.03, uu + 0.03, 0.0, 0.16, 2.0, 2.05, DEMIR_S)
        c.kutu(g, uu - 0.07, uu + 0.07, 0.08, 0.22, 1.72, 2.0, ISIK)
        c.kutu(g, uu - 0.09, uu + 0.09, 0.06, 0.24, 1.68, 1.72, DEMIR_S)
    c.kutu(g, 0.12, 0.5, 0.0, 0.03, 1.1, 1.4, PIRINC)                                       # isim / zil levhası


@parca("konut", "Mansion block üst kat: uzun camlı kapı, taş konsollu demir balkon")
def mb_balkon(g):
    c = on()
    panel(g, c)
    sash(g, c, 0.9, 1.9, 0.22, 2.3, (2, 2), perde=2, denizlik=False)
    tas_lento(g, c, 0.9, 1.9, 2.36, 0.22)
    c.kutu(g, 0.4, 2.4, 0, 0.6, 0.06, 0.18, PORTLAND)
    for uu in (0.6, 2.2):
        kati(g, [c.p(uu - 0.07, 0, 0.06), c.p(uu + 0.07, 0, 0.06), c.p(uu + 0.07, 0.5, 0.06), c.p(uu - 0.07, 0.5, 0.06),
                 c.p(uu - 0.07, 0, -0.4), c.p(uu + 0.07, 0, -0.4)],
             [[0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 2], [0, 3, 4], [4, 3, 2, 5]], PORTLAND2, ic=c.p(uu, 0.15, -0.1))
    parmaklik(g, c, 0.44, 2.36, 0.55, 0.18, 0.95, 0.19, kaide=False)
    parmaklik_yan(g, c, 0.44, 0.0, 0.55, 0.18, h=0.95, n=3)
    parmaklik_yan(g, c, 2.36, 0.0, 0.55, 0.18, h=0.95, n=3)
    tugla_izi(g, c, 41, 3, yasak=(0.4, 2.4, 0.0, 2.7))


# ---------------------------------------------------------------- cam giydirme iş kulesi (ck_)

CK_CAM = PM("Cam", "#a9cbe0")
CK_CAM2 = PM("Cam", "#94bdd6")
CK_SP = PM("Panel", "#7396b0")               # kat arası (spandrel) paneli
CK_SP2 = PM("Panel", "#64869f")
CK_METAL = PM("Metal", "#aab4bc")
GRANIT = PM("Tas", "#8f8c94")


def _ck(g, cam, kanat):
    """Cam giydirme cephe hücresi: altta kat arası paneli, üstünde boydan cam, üç göz; kanat: derin düşey alüminyum kanatlar."""
    c = on()
    panel(g, c, CK_SP)
    c.kutu(g, 0.0, HUCRE, 0, 0.015, 0.62, KAT, cam)
    iz(g, c, 0.0, HUCRE, 0.3, 0.33, PM("Iz", "#5d7d95"), 0.012)
    d = 0.26 if kanat else 0.07
    for uu in (0.0, HUCRE / 3, 2 * HUCRE / 3):
        c.kutu(g, uu - 0.025, uu + 0.025, 0, d, 0.0, KAT, CK_METAL)
    c.kutu(g, 0.0, HUCRE, 0, 0.06, 0.58, 0.64, CK_METAL)
    return c


ekle("ck_ust", "kamu", "Cam giydirme cephe: boydan cam, ince alüminyum kayıtlar, kat arası paneli", lambda g: _ck(g, CK_CAM, False))
ekle("ck_ust2", "kamu", "Cam giydirme cephe: koyu cam, derin düşey kanatlar", lambda g: _ck(g, CK_CAM2, True))


@parca("kamu", "Cam giydirme cephe: en üst kat, yüksek alüminyum taç bandı")
def ck_tavan(g):
    c = _ck(g, CK_CAM, False)
    c.kutu(g, -0.02, HUCRE + 0.02, 0, 0.14, 2.5, KAT, CK_METAL)
    iz(g, c, 0.0, HUCRE, 2.74, 2.76, IZ_GRI, 0.142)


@parca("kamu", "İş kulesi zemin: yüksek lobi camı, granit kaplı ayaklar")
def ck_lobi(g):
    c = on()
    panel(g, c, CK_SP2)
    c.kutu(g, 0.0, HUCRE, 0, 0.015, 0.14, 2.56, VIT)
    c.kutu(g, 0.0, HUCRE, 0, 0.09, 0.0, 0.14, GRANIT)
    c.kutu(g, 0.0, 0.17, 0, 0.12, 0.0, 2.56, GRANIT)
    c.kutu(g, HUCRE - 0.17, HUCRE, 0, 0.12, 0.0, 2.56, GRANIT)
    c.kutu(g, HUCRE / 2 - 0.025, HUCRE / 2 + 0.025, 0, 0.06, 0.14, 2.56, CK_METAL)
    c.kutu(g, 0.0, HUCRE, 0, 0.1, 2.56, KAT, CK_METAL)
    iz(g, c, 0.0, HUCRE, 2.78, 2.8, IZ_GRI, 0.102)
    iz(g, c, 0.3, 1.2, 0.2, 1.0, IZ_PERDE[2], 0.016)                                        # lobide bitki / koltuk izi


@parca("kamu", "İş kulesi girişi: döner kapı, cam lobi, ince çelik saçak, pirinç levha")
def ck_giris(g):
    c = on()
    panel(g, c, CK_SP2)
    c.kutu(g, 0.0, HUCRE, 0, 0.015, 0.05, 2.56, VIT)
    c.kutu(g, 0.0, 0.17, 0, 0.12, 0.0, 2.56, GRANIT)
    c.kutu(g, HUCRE - 0.17, HUCRE, 0, 0.12, 0.0, 2.56, GRANIT)
    c.kutu(g, 0.0, HUCRE, 0, 0.1, 2.56, KAT, CK_METAL)
    p = c.p(1.4, 0.05, 0)                                                                    # döner kapı tamburu
    dsil(g, p[0], p[1], 0.05, 2.2, 0.72, 12, VIT, kapak=(False, False))
    dsil(g, p[0], p[1], 2.2, 2.36, 0.76, 12, CK_METAL, kapak=(False, True))
    dsil(g, p[0], p[1], 0.0, 0.05, 0.76, 12, GRANIT, kapak=(False, True))
    for a in (0.0, math.pi / 2):                                                             # kanatlar
        dx, dy = math.cos(a + 0.5) * 0.7, math.sin(a + 0.5) * 0.7
        cubuk(g, (p[0] - dx, p[1] - dy, 2.18), (p[0] + dx, p[1] + dy, 2.18), 0.05, ANTRASIT)
    c.kutu(g, 0.15, HUCRE - 0.15, 0, 1.45, 2.38, 2.46, ANTRASIT)                             # saçak
    c.kutu(g, 0.2, HUCRE - 0.2, 0.05, 1.4, 2.46, 2.48, CAM_KANOPI)
    c.kutu(g, 0.3, HUCRE - 0.3, 0, 1.2, 0.0, 0.03, PM("Paspas", "#7d7f8c"))
    c.kutu(g, 2.3, 2.62, 0.015, 0.04, 1.3, 1.7, PIRINC)


@parca("kose", "Cam giydirme köşesi: ince alüminyum profil")
def ck_kose(g):
    kutu(g, -A - 0.04, -A + 0.06, -A - 0.04, -A + 0.06, 0.0, KAT, CK_METAL)


@parca("kamu", "İş kulesi düz yüz: kaplama panel (çekirdek duvarı)")
def ck_duz(g):
    c = on()
    panel(g, c, CK_SP)
    for uu in (HUCRE / 3, 2 * HUCRE / 3):
        iz(g, c, uu - 0.012, uu + 0.012, 0.0, KAT, PM("Iz", "#5d7d95"), 0.012)
    iz(g, c, 0.0, HUCRE, 1.49, 1.51, PM("Iz", "#5d7d95"), 0.012)


@parca("cati", "Kule tepesi: makine dairesi, panjurlu kasa, anten direği, kırmızı uyarı ışığı")
def kule_tepe(g):
    # kök: kapı hücresinin ortasından 0,3 m içeride, çatı tabanı
    kutu(g, -0.95, 0.95, -0.75, 0.75, 0.08, 1.7, CK_METAL)
    kutu(g, -1.0, 1.0, -0.8, 0.8, 1.7, 1.8, ANTRASIT, atla=())
    for i in range(5):
        z = 0.5 + i * 0.2
        levha(g, [(-0.7, -0.752, z), (0.7, -0.752, z), (0.7, -0.752, z + 0.07), (-0.7, -0.752, z + 0.07)], PM("Iz", "#77818a"))
    cubuk(g, (0.4, 0.2, 1.8), (0.4, 0.2, 5.6), 0.09, ANTRASIT, t2=0.05)
    for z, w in ((3.2, 0.45), (4.1, 0.32), (4.8, 0.22)):
        kutu(g, 0.4 - w, 0.4 + w, 0.18, 0.22, z, z + 0.04, ANTRASIT, atla=())
    meyve(g, 0.4, 0.2, 5.6, 0.1, PM("Isik", "#ff7a66"), n=6)
    dsil(g, -0.45, -0.2, 1.8, 1.95, 0.28, 8, PM("Metal", "#8d969e"), kapak=(False, True))    # havalandırma fanı
    dsil(g, -0.45, -0.2, 1.95, 1.97, 0.2, 8, ANTRASIT, kapak=(False, True))


# ---------------------------------------------------------------- modern AVM (avm_) ve açık katlı otopark (op_)

@parca("market", "AVM girişi: büyük cam giriş (dört kanat otomatik kapı), V dikmeli çelik-cam saçak (kanopi), saksılar")
def avm_giris(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.06, HUCRE - 0.06, 0, 0.015, 0.04, 2.12, VIT)
    for uu in (0.0, 0.7, 1.375, 2.05, HUCRE - 0.06):
        c.kutu(g, uu, uu + 0.06, 0, 0.07, 0.0, 2.12, MO_METAL)
    c.kutu(g, 0.0, HUCRE, 0, 0.08, 2.08, 2.14, MO_METAL)
    for uu in (1.04, 1.74):
        c.kutu(g, uu - 0.22, uu + 0.22, 0.015, 0.03, 1.12, 1.2, VR)                          # camdaki uyarı şeridi
    c.kutu(g, 0.1, HUCRE - 0.1, 0, 0.9, 0.0, 0.035, PM("Paspas", "#7d7f8c"))
    # kanopi: çelik çerçeve + cam, tabela bandının (2,26 m) hemen altında; iki V dikme
    c.kutu(g, -0.3, HUCRE + 0.3, 0.02, 1.95, 2.15, 2.25, ANTRASIT)
    c.kutu(g, -0.22, HUCRE + 0.22, 0.1, 1.87, 2.25, 2.265, CAM_KANOPI)
    for i in range(1, 4):
        uu = -0.3 + i * (HUCRE + 0.6) / 4.0
        levha(g, [c.p(uu - 0.02, 1.87, 2.267), c.p(uu + 0.02, 1.87, 2.267), c.p(uu + 0.02, 0.1, 2.267), c.p(uu - 0.02, 0.1, 2.267)], IZ_DEMIR)
    for uu in (0.05, HUCRE - 0.05):
        taban = c.p(uu, 1.7, 0.0)
        kutu(g, taban[0] - 0.12, taban[0] + 0.12, taban[1] - 0.12, taban[1] + 0.12, 0.0, 0.1, BETON2)
        for du in (-0.32, 0.32):
            cubuk(g, (taban[0], taban[1], 0.1), c.p(uu + du, 1.7, 2.15), 0.07, ANTRASIT)
    for uu in (-0.1, HUCRE + 0.1):                                                           # saksılar
        p = c.p(uu, 0.55, 0)
        kutu(g, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 0.0, 0.5, BETON)
        meyve(g, p[0], p[1], 0.5, 0.26, YAPRAK, n=6, rz=0.42)


@parca("market", "AVM üst kat: kaplama panel, vurgu renginde düşey kanatlar")
def avm_panel(g):
    c = on()
    panel(g, c)
    _mo_paneller(g, c, 0.0, KAT)
    for i in range(5):
        uu = 0.36 + i * 0.52
        c.kutu(g, uu - 0.035, uu + 0.035, 0, 0.24, 0.35, KAT - 0.35, VR if i % 2 == 0 else MO_METAL)


@parca("market", "AVM üst kat: kaplama panel, çerçeveli büyük afiş")
def avm_afis(g):
    c = on()
    panel(g, c)
    _mo_paneller(g, c, 0.0, KAT)
    c.kutu(g, 0.4, 2.4, 0, 0.05, 0.5, 2.5, MO_METAL)
    cokgen(g, c, [(0.47, 0.57), (2.33, 0.57), (2.33, 2.43), (0.47, 2.43)], PM("Afis", "#f1e6c8"), 0.052)
    cokgen(g, c, [(0.47, 0.57), (2.33, 0.57), (2.33, 1.2), (0.47, 1.5)], VR, 0.054)
    cokgen(g, c, [(1.75 + 0.34 * math.cos(2 * math.pi * i / 10), 1.85 + 0.34 * math.sin(2 * math.pi * i / 10)) for i in range(10)], PM("Afis", "#f5c84a"), 0.056)
    iz(g, c, 0.62, 1.3, 0.75, 0.83, IZ_BEYAZ, 0.058)
    iz(g, c, 0.62, 1.05, 0.92, 0.98, IZ_BEYAZ, 0.058)


@parca("market", "AVM üst kat: atriyum camı (boydan cam, metal ızgara kayıtlar)")
def avm_cam_ust(g):
    c = on()
    panel(g, c)
    c.kutu(g, 0.0, HUCRE, 0, 0.015, 0.12, KAT - 0.12, CAM2)
    for uu in (0.0, HUCRE / 3, 2 * HUCRE / 3, HUCRE - 0.05):
        c.kutu(g, uu, uu + 0.05, 0, 0.07, 0.12, KAT - 0.12, MO_METAL)
    for zz in (0.12, 1.47, KAT - 0.17):
        c.kutu(g, 0.0, HUCRE, 0, 0.07, zz, zz + 0.05, MO_METAL)


@parca("cati", "AVM çatı feneri: atriyumun üstünde piramit cam ışıklık")
def avm_fener(g):
    # kök: kapı hücresinin ortasından 0,3 m içeride, çatı tabanı
    e = 1.0
    kutu(g, -e, e, -e, e, 0.08, 0.38, SILME)
    taban = [(-e + 0.08, -e + 0.08, 0.38), (e - 0.08, -e + 0.08, 0.38), (e - 0.08, e - 0.08, 0.38), (-e + 0.08, e - 0.08, 0.38)]
    tepe = (0.0, 0.0, 1.25)
    kati(g, taban + [tepe], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], CAM2, ic=(0, 0, 0.5))
    for p in taban:
        cubuk(g, p, tepe, 0.05, MO_METAL)
    for a, b in zip(taban, taban[1:] + taban[:1]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.385)
        cubuk(g, m, (tepe[0], tepe[1], tepe[2] - 0.02), 0.035, MO_METAL)


ARABA_RENK = [PM("Araba", h) for h in ("#c8553f", "#3f6fd0", "#f4f1e8", "#4f565e", "#e2b33c", "#5a8f4a")]


def _op_kat(g, arabalar, levha_=False):
    """Açık katlı otopark cephesi: beton korkuluk bandı, üstünde açıklık (karanlık iç), kat döşemesi, park etmiş arabalar."""
    c = on()
    c.kutu(g, 0.0, HUCRE, -DK, -DK + 0.02, 0.0, KAT, KOYU_IC, arka=True)                    # karanlık iç (20 cm geride)
    c.kutu(g, 0.0, HUCRE, -DK, 0.04, 0.0, 1.05, BETON, arka=True)                           # korkuluk bandı
    c.kutu(g, 0.0, HUCRE, -DK, 0.06, 2.55, KAT, BETON, arka=True)                           # döşeme alnı
    c.kutu(g, 0.0, HUCRE, 0.04, 0.07, 0.9, 0.98, BETON2)
    for uu in (0.0, HUCRE - 0.14):
        c.kutu(g, uu, uu + 0.14, -DK, 0.02, 1.05, 2.55, BETON2, arka=True)
    cubuk(g, c.p(0.14, -0.06, 1.18), c.p(HUCRE - 0.14, -0.06, 1.18), 0.05, PM("Metal", "#8d969e"))
    for i, (u, renk) in enumerate(arabalar):                                                # arabaların korkuluk üstünden görünen kısmı
        ar = ARABA_RENK[renk % len(ARABA_RENK)]
        c.kutu(g, u, u + 1.0, -DK + 0.02, -0.03, 1.05, 1.24, ar)                              # gövde (burnu dışarı bakıyor)
        c.kutu(g, u + 0.12, u + 0.88, -DK + 0.02, -0.05, 1.24, 1.5, PM("Camlik", "#9bb7c9"))  # ön cam
        c.kutu(g, u + 0.1, u + 0.9, -DK + 0.02, -0.04, 1.5, 1.56, ar)                         # tavan
    iz(g, c, 0.2, HUCRE - 0.2, 2.76, 2.78, IZ_GRI, 0.062)
    if levha_:
        c.kutu(g, 1.05, 1.75, 0.06, 0.09, 0.2, 0.9, PM("Levha", "#2f5fb0"))
        for a, b, z0, z1 in ((1.26, 1.34, 0.32, 0.78), (1.34, 1.54, 0.7, 0.78), (1.46, 1.54, 0.56, 0.7), (1.34, 1.54, 0.52, 0.6)):
            iz(g, c, a, b, z0, z1, IZ_BEYAZ, 0.092)
    return c


ekle("op_kat", "sanayi", "Açık katlı otopark cephesi: beton korkuluk, karanlık açıklık, park etmiş arabalar", lambda g: _op_kat(g, ((0.3, 0), (1.55, 2))))
ekle("op_kat2", "sanayi", "Açık katlı otopark cephesi: tek araba, mavi P levhası", lambda g: _op_kat(g, ((1.6, 1),), True))
ekle("op_kat3", "sanayi", "Açık katlı otopark cephesi: iki araba", lambda g: _op_kat(g, ((0.25, 3), (1.5, 4))))


@parca("sanayi", "Otopark girişi: araç ağzı, kırmızı beyaz bariyer kolu, yükseklik çubuğu, P levhası")
def op_zemin(g):
    c = on()
    c.kutu(g, 0.0, HUCRE, -DK, -DK + 0.02, 0.0, KAT, KOYU_IC, arka=True)
    c.kutu(g, 0.0, HUCRE, -DK, 0.06, 2.4, KAT, BETON, arka=True)
    for uu in (0.0, HUCRE - 0.2):
        c.kutu(g, uu, uu + 0.2, -DK, 0.04, 0.0, 2.4, BETON2, arka=True)
    c.kutu(g, 0.2, HUCRE - 0.2, 0.0, 0.05, 2.22, 2.4, PM("Boya", "#f0c94a"))                # yükseklik çubuğu (sarı siyah)
    for i in range(5):
        uu = 0.3 + i * 0.48
        iz(g, c, uu, uu + 0.2, 2.22, 2.4, IZ_DEMIR, 0.052)
    p = c.p(0.42, 0.35, 0)                                                                   # bariyer
    kutu(g, p[0] - 0.12, p[0] + 0.12, p[1] - 0.12, p[1] + 0.12, 0.0, 1.05, PM("Boya", "#f0c94a"))
    for i in range(5):
        u0 = 0.5 + i * 0.38
        c.kutu(g, u0, u0 + 0.38, 0.32, 0.38, 0.92, 1.0, KIRMIZI if i % 2 == 0 else BEYAZ_BOYA)
    c.kutu(g, 0.85, 1.95, 0.06, 0.1, 2.5, 2.92, PM("Levha", "#2f5fb0"))                      # P levhası
    for a, b, z0, z1 in ((1.26, 1.33, 2.56, 2.86), (1.33, 1.5, 2.8, 2.86), (1.44, 1.5, 2.7, 2.8), (1.33, 1.5, 2.68, 2.73)):
        iz(g, c, a, b, z0, z1, IZ_BEYAZ, 0.102)
    c.kutu(g, 0.2, HUCRE - 0.2, 0, 0.6, 0.0, 0.03, PM("Asfalt", "#958f9c"))


@parca("kose", "Otopark köşesi: beton kolon")
def op_kose(g):
    kutu(g, -A - 0.04, -A + 0.3, -A - 0.04, -A + 0.3, 0.0, KAT, BETON)


# ================================== KULLANIM TÜRLERİ ==================================
# Her türün zemin katına kendine özgü parçalar gelir. Tablo JSON'a yazılır; Unity aynı tabloyu okur (kurallar ortak).
#   onek   : prefab adının başı (City3D havuzları ada bakar). "Bolge": Bolge_<bölge>. Dükkân adları oyundaki ShopModel önekleri.
#   tabela : varsayılan tabela yazısı (oyundaki İngilizce dükkân adları)        simge : tabela bandındaki madalyon
#   on     : zemin katta sokağa bakan yüz (kapı hücresi dışında)                 kapi  : kapı hücresinin yüzü
#   duvar  : bütün öteki yüzlerde duvar paneli (sera camı, sac ...)              tente : zemin kat ön yüzlerine tente
#   aks    : ön sıradaki hücrelerin önüne sırayla konan dekorlar                 cephe : kapı sütununun en üst katındaki cephe süsü
#   tepe   : kapı sütununun çatısına konan parça                                 vurgu : vurgu rengi (boşsa tohumdan)

YAZI_SANS = {"burger", "mcdanolds", "kfg", "pizza", "gyros", "hastane"}   # u355: modern zincirler ve hastane düz harf; gerisi serif


def _tur(ad, etiket, grup, onek="Bolge", tabela="", simge="", on="", kapi="", duvar="", tente=0, aks=(), cephe="", tepe="", vurgu="", bolge="karma",
         mimari=None, cam_yazi=(), bant_kat=0):
    """mimari: (üslup adı, duvar rengi, çatı rengi) ya da None. Verilirse türün binası fırçadaki tarzdan bağımsız o üslupla
    kurulur (taş kaide ve merdiven blokları hariç), çatı tarzı üslubunkidir; renkler boşsa bloğun rengi kalır."""
    kasa, ic, arka, zemin, calisan = IC_TUR.get(ad, IC_TUR["_"])
    us, dr, cr = mimari or ("", "", "")
    yazi = "sans" if grup == "Market" or ad in YAZI_SANS else ""      # u355 (E1): tabela yazı takımı
    return dict(ad=ad, etiket=etiket, grup=grup, onek=onek, tabela=tabela, simge=simge, on=on, kapi=kapi, duvar=duvar, tente=tente, yazi=yazi,
                aks=list(aks), cephe=cephe, tepe=tepe, vurgu=vurgu, bolge=bolge, uslup=us, duvarRenk=dr, catiRenk=cr,
                icKasa=kasa, ic=list(ic), icArka=arka, zemin=zemin, calisan=calisan, kepenk=1 if grup in ("Dükkân", "Market") else 0,
                camYazi=list(cam_yazi), bantKat=bant_kat)      # u358: camda yaldız yazı sözcükleri (E2), tabela bandının katı


# İç mekân: tür → (kasa hücresinin parçası, öteki hücrelerin parçaları (sırayla), kapı koridorunun dibindeki parça, zemin, çalışan sayısı)
_MK = ("ic_kasa", ("ic_raf", "ic_manav", "ic_raf", "ic_sogutucu"), "ic_sogutucu", "ic_zemin_karo", 1)
_FF = ("ic_tezgah", ("ic_masa", "ic_mutfak", "ic_masa"), "ic_mutfak", "ic_zemin_karo", 2)
IC_TUR = {
    "_": ("", ("ic_oturma", "ic_ofis", "ic_kitaplik"), "", "ic_zemin_ahsap", 0),
    "dukkan": ("ic_kasa", ("ic_raf", "ic_askilik"), "ic_raf", "ic_zemin_ahsap", 1),
    "burger": _FF, "mcdanolds": _FF, "kfg": _FF, "bufe": ("ic_tezgah", ("ic_mutfak", "ic_masa"), "", "ic_zemin_karo", 1),
    "pizza": ("ic_tezgah", ("ic_tas_firin", "ic_masa", "ic_masa"), "ic_tas_firin", "ic_zemin_karo", 2),
    "doner": ("ic_doner", ("ic_masa", "ic_mutfak"), "ic_masa", "ic_zemin_karo", 1), "gyros": ("ic_doner", ("ic_masa", "ic_mutfak"), "ic_masa", "ic_zemin_karo", 1),
    "sushi": ("ic_sushi", ("ic_masa", "ic_mutfak", "ic_masa"), "ic_masa", "ic_zemin_ahsap", 2),
    "kafe": ("ic_kahve", ("ic_koltuk", "ic_masa", "ic_koltuk"), "ic_masa", "ic_zemin_ahsap", 1),
    "balik": ("ic_tezgah", ("ic_mutfak", "ic_masa"), "ic_masa", "ic_zemin_karo", 1),
    "bistro": ("ic_bar", ("ic_masa", "ic_masa", "ic_mutfak"), "ic_masa", "ic_zemin_ahsap", 2),
    "pub": ("ic_bar", ("ic_masa", "ic_koltuk", "ic_masa"), "ic_masa", "ic_zemin_ahsap", 1),
    "firin": ("ic_kasa", ("ic_ekmek", "ic_ekmek", "ic_tas_firin"), "ic_ekmek", "ic_zemin_karo", 1),
    "kasap": ("ic_et", ("ic_sogutucu", "ic_et"), "ic_sogutucu", "ic_zemin_karo", 1),
    "cicekci": ("ic_kasa", ("ic_cicek", "ic_cicek"), "ic_cicek", "ic_zemin_ahsap", 1),
    "kitapci": ("ic_kasa", ("ic_kitaplik", "ic_kitaplik", "ic_okuma"), "ic_kitaplik", "ic_zemin_ahsap", 1),
    "eczane": ("ic_eczane", ("ic_raf", "ic_bekleme"), "ic_raf", "ic_zemin_karo", 1),
    "bakkal24": _MK, "minimart": _MK, "bakkal": _MK, "gece_market": _MK, "liman24": _MK, "koy_bakkal": _MK, "market": _MK, "supermarket": _MK, "benzinlik": _MK, "market24": _MK, "bio": _MK,
    "belediye": ("ic_gise", ("ic_bekleme", "ic_ofis", "ic_bekleme"), "ic_ofis", "ic_zemin_ahsap", 1),
    "postane": ("ic_gise", ("ic_bekleme", "ic_palet"), "ic_ofis", "ic_zemin_karo", 1),
    "hastane": ("ic_resepsiyon", ("ic_bekleme", "ic_muayene", "ic_pano", "ic_sedye", "ic_muayene", "ic_tekerlekli"), "ic_bekleme", "ic_zemin_karo", 1),
    "polis": ("ic_gise", ("ic_ofis", "ic_bekleme", "ic_ofis"), "ic_ofis", "ic_zemin_karo", 1),
    "itfaiye": ("ic_ofis", ("ic_itfaiye", "ic_itfaiye", "ic_hortum", "ic_ekipman", "ic_dolap", "ic_hortum", "ic_dolap", "ic_ekipman"), "", "ic_zemin_beton", 1),
    "okul": ("ic_tahta", ("ic_sira", "ic_sira", "ic_kitaplik"), "ic_sira", "ic_zemin_ahsap", 1),
    "kutuphane": ("ic_gise", ("ic_kitaplik", "ic_okuma", "ic_kitaplik", "ic_koltuk"), "ic_okuma", "ic_zemin_ahsap", 1),
    "depo": ("ic_ofis", ("ic_palet", "ic_forklift", "ic_palet"), "ic_palet", "ic_zemin_beton", 1),
    "ahir": ("", ("ic_ahir_bolme", "ic_ahir_bolme", "ic_saman_istif"), "ic_saman_istif", "ic_zemin_beton", 0),
    "garaj": ("ic_ofis", ("ic_lift", "ic_palet"), "ic_lift", "ic_zemin_beton", 1),
    "fabrika": ("ic_ofis", ("ic_makine", "ic_makine", "ic_palet"), "ic_makine", "ic_zemin_beton", 1),
    "sera": ("", ("ic_cicek", "ic_manav"), "ic_cicek", "ic_zemin_beton", 0),
    "gar": ("ic_gise", ("ic_bekleme", "ic_bekleme", "ic_kahve"), "ic_bekleme", "ic_zemin_karo", 1),
    "otel": ("ic_resepsiyon", ("ic_koltuk", "ic_masa", "ic_koltuk"), "ic_koltuk", "ic_zemin_ahsap", 1),
    "avm": ("ic_kasa", ("ic_askilik", "ic_raf", "ic_yuruyen", "ic_askilik"), "ic_askilik", "ic_zemin_karo", 1),
    "galeri": ("ic_kasa", ("ic_askilik", "ic_raf", "ic_yuruyen", "ic_askilik"), "ic_askilik", "ic_zemin_karo", 1),
    "ofis": ("ic_resepsiyon", ("ic_ofis", "ic_bekleme", "ic_ofis", "ic_bitki"), "ic_bekleme", "ic_zemin_karo", 1),
    "pazar": ("ic_pazar", ("ic_pazar", "ic_manav", "ic_pazar", "ic_cicek"), "ic_pazar", "ic_zemin_beton", 1),
    "opera": ("ic_gise", ("ic_koltuklar", "ic_koltuklar", "ic_sahne"), "ic_sahne", "ic_zemin_ahsap", 1),
    "kiosk": ("ic_tezgah", ("ic_mutfak",), "", "ic_zemin_karo", 1),
    "perakende": ("ic_kasa", ("ic_raf", "ic_palet", "ic_raf", "ic_raf", "ic_palet"), "ic_raf", "ic_zemin_beton", 1),
}
# Bir iç mekânda aynı mobilyadan en fazla kaç tane olabilir (yazılmayanlar IC_SINIR_VARSAYILAN). Sınır dolunca türün
# listesindeki sıradaki mobilyaya, o da dolunca IC_YEDEK'e geçilir; hepsi dolduysa hücre boş (açık alan) kalır.
IC_SINIR_VARSAYILAN = 6
IC_SINIR = {"ic_ahir_bolme": 25, "ic_saman_istif": 25, "ic_itfaiye": 2, "ic_hortum": 2, "ic_dolap": 3, "ic_ekipman": 3, "ic_sedye": 2, "ic_muayene": 4, "ic_tekerlekli": 2, "ic_pano": 2,
            "ic_bekleme": 3, "ic_tas_firin": 1, "ic_mutfak": 2, "ic_sahne": 1, "ic_yuruyen": 1, "ic_forklift": 2, "ic_lift": 2, "ic_makine": 4,
            "ic_koltuklar": 4, "ic_tahta": 1, "ic_kahve": 1, "ic_sogutucu": 4, "ic_manav": 3, "ic_kitaplik": 5, "ic_okuma": 4, "ic_ofis": 3,
            "ic_oturma": 2, "ic_koltuk": 4, "ic_bitki": 4, "ic_palet": 5, "ic_pazar": 5, "ic_cicek": 4, "ic_ekmek": 3, "ic_et": 2, "ic_askilik": 5}
IC_YEDEK = ["ic_bitki", "ic_koltuk", "ic_bekleme"]
_D = dict(on="vitrin", kapi="kapi_vitrin", tente=1)
_Y = dict(on="vitrin_genis", kapi="kapi_vitrin", tente=1)
TURLER = [
    _tur("konut", "Konut (genel)", "Konut", bolge="eski"),
    # u347 (C1d): ahır, ambar, samanlık (eskiden "konut": içleri ev gibi döşeniyordu). Ön cephe ve üst kat düz kaplama; tek büyük kapı
    # (kapı hücresinde), samanlık kapağı ve vinç kirişi kapının üstünde (cephe).
    _tur("ahir", "Ahır / ambar", "Konut", bolge="ucra", cephe="ah_kapak"),
    _tur("sira_evi", "Sıra evi (üsluba göre: Georgian, Victorian, sıva, mews)", "Konut", onek="Konut", bolge="eski"),
    _tur("villa", "Villa", "Konut", onek="Konut_villa", kapi="kapi_sutunlu", bolge="ev"),
    # u100: bölge havuzlarına giren konutlar (önek "Bolge"): zengin villa muhiti, ücra kır evi, merkezdeki apartman bloğu
    _tur("kosk", "Köşk / malikâne (köşk üsluplarında sütunlu portiko)", "Konut", bolge="villa"),
    _tur("villa_modern", "Modern villa (çatı teraslı)", "Konut", tepe="mv_teras", bolge="villa"),
    _tur("kir_evi", "Ücra kır evi", "Konut", aks=("saksi_fici",), bolge="ucra"),
    _tur("apartman", "Apartman bloğu (altı dükkânsız)", "Konut", bolge="karma"),
    _tur("dukkan", "Dükkân (genel)", "Dükkân", tabela="SHOP", simge="simge_yildiz", **_D),
    _tur("burger", "Fast food: Burger Queen", "Dükkân", onek="FastFood_burger_queen", tabela="BURGER QUEEN", simge="simge_burger", vurgu="#d9522b", aks=("masa", "menu_panosu"), **_Y),
    _tur("mcdanolds", "Fast food: McDanold's", "Dükkân", onek="FastFood_mcdanolds", tabela="MCDANOLD'S", simge="simge_burger", vurgu="#c8342f", aks=("masa", "cop_kutusu"), **_Y),
    _tur("kfg", "Fast food: KFG", "Dükkân", onek="Dukkan_kfg", tabela="KFG", simge="simge_burger", vurgu="#b5303a", aks=("menu_panosu",), **_Y),
    _tur("pizza", "Pizzacı: Pizza Hat", "Dükkân", onek="Dukkan_pizza_hat", tabela="PIZZA HAT", simge="simge_pizza", vurgu="#b5303a", aks=("masa",), **_D),
    _tur("doner", "Dönerci: Kebab King", "Dükkân", onek="Dukkan_doner_kral", tabela="KEBAB KING", simge="simge_et", vurgu="#c46a2b", aks=("menu_panosu",), **_D),
    _tur("gyros", "Gyros: Non-Stop Gyros", "Dükkân", onek="Dukkan_nonstop_gyros", tabela="NON-STOP GYROS", simge="simge_et", vurgu="#3f5f8a", aks=("masa",), **_D),
    _tur("sushi", "Sushi: Sushi Samurai", "Dükkân", onek="Dukkan_sushi_samurai", tabela="SUSHI SAMURAI", simge="simge_balik", vurgu="#3a3d42", aks=("saksi",), **_Y),
    _tur("kafe", "Kafe: Starbocks", "Dükkân", onek="Dukkan_starbocks", tabela="STARBOCKS", simge="simge_fincan", vurgu="#2f6b57", aks=("masa", "masa", "menu_panosu"), **_Y),
    _tur("balik", "Fish & chips: Fish & Ships", "Dükkân", onek="Dukkan_fish_ships", tabela="FISH & SHIPS", simge="simge_balik", vurgu="#3f6f9a", aks=("fici", "menu_panosu"), **_D),
    _tur("bufe", "Büfe: Station Snack Bar", "Dükkân", onek="Dukkan_otogar_bufe", tabela="SNACK BAR", simge="simge_fincan", vurgu="#d9a441", aks=("cop_kutusu",), **_D),
    # u358 (D6): kiosk / büfe: tek hücrelik müstakil yapı, servis kapağı ve kepenk, yan yüzler boyalı ahşap pano, piramit çatı
    _tur("kiosk", "Kiosk / büfe (tek hücre, servis kapağı)", "Dükkân", onek="Dukkan_kiosk", tabela="NEWS & COFFEE", vurgu="#2f4f40",
         kapi="kiosk_kapak", duvar="kiosk_yan"),
    _tur("bistro", "Bistro: Villa Gourmet", "Dükkân", onek="Dukkan_villa_gourmet", tabela="VILLA GOURMET", simge="simge_bardak", vurgu="#6b4a7a", aks=("masa", "saksi"), **_D),
    _tur("pub", "Pub", "Dükkân", tabela="THE OLD PUB", simge="simge_bardak", vurgu="#2f4f40", aks=("fici", "masa"), on="pub_cephe", kapi="pub_kapi", cam_yazi=("ALES", "WINES", "SPIRITS")),
    _tur("firin", "Fırın / pastane", "Dükkân", tabela="BAKERY", simge="simge_ekmek", vurgu="#c98a4a", aks=("kasalar",), **_D, cam_yazi=("BREAD", "CAKES", "PASTRY")),
    _tur("kasap", "Kasap / şarküteri", "Dükkân", tabela="BUTCHER", simge="simge_et", vurgu="#a8342f", **_D, cam_yazi=("BEEF", "LAMB", "PORK")),
    _tur("cicekci", "Çiçekçi", "Dükkân", tabela="FLOWERS", simge="simge_cicek", vurgu="#8a5a78", aks=("cicek_kovalari", "saksi"), **_D, cam_yazi=("FLOWERS", "PLANTS")),
    _tur("kitapci", "Kitapçı", "Dükkân", tabela="BOOKS", simge="simge_kitap", vurgu="#3f5f8a", aks=("bank",), **_D, cam_yazi=("BOOKS", "MAPS", "PRINTS")),
    _tur("eczane", "Eczane", "Dükkân", onek="Dukkan_eczane", tabela="PHARMACY", simge="simge_hac", vurgu="#3f8a5a", cephe="hac_cephe", on="vitrin", kapi="kapi_vitrin", cam_yazi=("CHEMIST",)),
    _tur("bakkal24", "Köşe bakkal: 24/7 Corner Store", "Dükkân", onek="Dukkan_abc_nonstop", tabela="24/7 CORNER STORE", simge="simge_sepet", vurgu="#3f7d74", aks=("kasalar",), **_D),
    _tur("minimart", "Bakkal: Mini Mart", "Dükkân", onek="Dukkan_mini_abc", tabela="MINI MART", simge="simge_sepet", vurgu="#d9822b", aks=("kasalar",), **_D),
    _tur("bakkal", "Köşe bakkalı: Corner Shop", "Dükkân", onek="Dukkan_bakkal", tabela="CORNER SHOP", simge="simge_sepet", vurgu="#c8553f", aks=("kasalar", "cicek_kovalari"), **_D),
    _tur("gece_market", "Bakkal: Day & Night Market", "Dükkân", onek="Dukkan_ejjel_nappali", tabela="DAY & NIGHT", simge="simge_sepet", vurgu="#2c3d70", aks=("kasalar",), **_D),
    _tur("liman24", "Bakkal: Harbour 24", "Dükkân", onek="Dukkan_kikoto_nonstop", tabela="HARBOUR 24", simge="simge_balik", vurgu="#3f6f9a", aks=("kasalar", "fici"), **_D),
    _tur("koy_bakkal", "Köy bakkalı: Village Store", "Dükkân", onek="Dukkan_falu_abc", tabela="VILLAGE STORE", simge="simge_sepet", vurgu="#5a8f4a", aks=("kasalar", "saksi"), **_D),
    _tur("market", "Market: Sparx Express", "Market", onek="Market_szpar_express", tabela="SPARX EXPRESS", simge="simge_sepet", vurgu="#2f8a4a", on="vitrin_genis", kapi="kapi_otomatik", aks=("araba_yeri", "kasalar"), mimari=("modern", "#e8ebee", "")),
    _tur("supermarket", "Süpermarket: InterSparx", "Market", onek="Market_interszpar", tabela="INTERSPARX", simge="simge_sepet", vurgu="#c8342f", on="vitrin_genis", kapi="kapi_otomatik", aks=("araba_yeri", "", "araba_yeri"), mimari=("modern", "#dfe4e8", "")),
    _tur("benzinlik", "Akaryakıt istasyonu: Go Fuel (kanopi, pompalar, market)", "Market", onek="Market_benzinlik", tabela="GO FUEL", simge="simge_sepet", vurgu="#1f7a4a", on="vitrin_genis", kapi="kapi_otomatik", mimari=("modern", "#eef0f2", "")),
    # u358 (D6): perakende parkı birimi: tek hacimli büyük kutu (iki kat boyu, içi tek kat), boydan cam giriş bölmesi, kaplama
    # paneller, üst katta marka bandı (bantKat = 1). Marka adı kurgusal.
    _tur("perakende", "Perakende parkı: BuildRite (yapı market kutusu)", "Market", onek="Market_perakende", tabela="BUILDRITE", vurgu="#d9822b",
         cephe="rp_giris_ust", mimari=("modern_perakende", "#d9dde0", ""), bant_kat=1),
    _tur("market24", "Market: Market 24", "Market", onek="Market_market_24", tabela="MARKET 24", simge="simge_sepet", vurgu="#3f6fd0", on="vitrin_genis", kapi="kapi_otomatik", aks=("kasalar",), mimari=("modern", "#e4e6ea", "")),
    _tur("bio", "Market: BioSparx", "Market", onek="Dukkan_bioszpar", tabela="BIOSPARX", simge="simge_cicek", vurgu="#5a8f4a", aks=("kasalar", "saksi"), **_D),
    _tur("belediye", "Belediye", "Kamu", onek="Kamu", tabela="TOWN HALL", on="sutunlu", kapi="kapi_sutunlu", cephe="saat_cephe", tepe="alinlik_tas", vurgu="#2c3d70", mimari=("portland", "#ece5d3", "#6f7781")),
    _tur("hastane", "Hastane", "Kamu", onek="Kamu", tabela="HOSPITAL", simge="simge_hac", kapi="kapi_otomatik", cephe="hac_cephe", vurgu="#c8342f", mimari=("modern", "#f0f1f3", "")),
    _tur("itfaiye", "İtfaiye", "Kamu", onek="Kamu", tabela="FIRE STATION", on="kapi_garaj", kapi="kapi_ahsap", vurgu="#c8342f", tepe="bayrak", mimari=("gotik", "#c25e4c", "#6f7781")),
    _tur("polis", "Polis", "Kamu", onek="Kamu", tabela="POLICE", simge="simge_yildiz", kapi="kapi_ahsap", vurgu="#2c3d70", aks=("polis_feneri",), mimari=("victorian", "#c4705a", "#6f7781")),
    _tur("postane", "Postane", "Kamu", onek="Kamu", tabela="POST OFFICE", kapi="kapi_vitrin", on="vitrin", vurgu="#b8382f", aks=("posta_kutusu",), mimari=("portland", "#e9e0cc", "#6f7781")),
    _tur("okul", "Okul", "Kamu", onek="Kamu", tabela="SCHOOL", cephe="saat_cephe", tepe="bayrak", vurgu="#2f6048", aks=("demir_korkuluk",), mimari=("gotik", "#d9c08c", "#6f7781")),
    _tur("kutuphane", "Kütüphane", "Kamu", onek="Kamu", tabela="LIBRARY", simge="simge_kitap", vurgu="#6b4a7a", mimari=("victorian", "#d9c08c", "#6f7781")),
    _tur("depo", "Depo", "Sanayi", onek="Sanayi_depo", tabela="DEPOT", on="kapi_garaj", kapi="kapi_garaj", vurgu="#2f6048", aks=("kasalar",), bolge="sanayi", mimari=("depo", "#b4664f", "#6f7781")),
    _tur("garaj", "Garaj / tamirhane", "Sanayi", onek="Sanayi_garaj", tabela="GARAGE", on="garaj_acik", kapi="kapi_ahsap", vurgu="#d9822b", aks=("fici",), bolge="sanayi", mimari=("depo", "#a87460", "#6f7781")),
    _tur("fabrika", "Fabrika", "Sanayi", onek="Sanayi_fabrika", tabela="FACTORY", kapi="kapi_garaj", tepe="baca_fabrika", vurgu="#2c3d70", bolge="sanayi", mimari=("fabrika", "#b9604b", "#6f7781")),
    _tur("sera", "Sera", "Sanayi", onek="Sanayi_sera", duvar="sera_cam", kapi="kapi_vitrin", vurgu="#5a8f4a", bolge="sanayi", mimari=("sera", "#f4f6f3", "#d4e7ee")),
    _tur("gar", "Gar", "Simge", tabela="CENTRAL STATION", cephe="saat_cephe", vurgu="#2f6048", mimari=("gotik", "#c25e4c", "#6f7781")),
    _tur("otel", "Otel", "Simge", tabela="GRAND HOTEL", simge="simge_yildiz", on="vitrin", kapi="kapi_vitrin", tente=1, tepe="bayrak", vurgu="#8a5a78", aks=("saksi",), mimari=("siva", "#f5f0e6", "#6f7781")),
    _tur("avm", "Büyük mağaza / AVM", "Simge", tabela="DEPARTMENT STORE", on="vitrin_genis", kapi="kapi_otomatik", tente=1, vurgu="#3f7d74", bolge="avm", mimari=("portland", "#e6dcc6", "#6f7781")),
    # u100: merkez. Modern (cam / kaplama) AVM ve iş kulesi; önekleri "Bolge": Bolge_avm / Bolge_kule havuzlarına girer
    # galeri: kendi mimarisi yok (bloklar modern_avm / modern_otopark tarzında çizilir: otopark katı karışabilsin); giriş kanopili
    _tur("galeri", "Modern AVM / galeri (kanopili cam giriş)", "Simge", tabela="GALLERIA", kapi="avm_giris", tepe="avm_fener", vurgu="#7a2f38", bolge="avm"),
    _tur("ofis", "Ofis / iş kulesi (cam giydirme)", "Simge", kapi="ck_giris", tepe="kule_tepe", vurgu="#2c3d70", bolge="kule", mimari=("modern_cam", "", "")),
    _tur("pazar", "Kapalı pazar", "Simge", tabela="MARKET HALL", on="kemer_cam", kapi="kapi_garaj", vurgu="#c46a2b", aks=("kasalar", "cicek_kovalari"), mimari=("depo", "#d4b483", "#6f7781")),
    _tur("merkez", "Merkez ofis (oyuncunun şirketi)", "Simge", onek="Merkez", tabela="HQ", kapi="kapi_otomatik", tepe="bayrak", vurgu="#3f6fd0",
         mimari=("modern", "#eef0f2", "")),
    _tur("opera", "Opera / tiyatro", "Simge", tabela="OPERA", on="sutunlu", kapi="kapi_sutunlu", vurgu="#8a2f4a", tepe="alinlik_tas", mimari=("portland", "#efe8d8", "#6f7781")),
]
TUR = {t["ad"]: t for t in TURLER}


def tur_bul(t):
    ad = t.get("tur") or ("dukkan" if t.get("dukkan") else "konut")
    return TUR.get(ad, TUR["konut"])


# ================================== PARÇA GEOMETRİSİ ==================================

_PARCA_G, _HAFIF_G, _KUCUK = {}, {}, {}


def parca_g(ad):
    g = _PARCA_G.get(ad)
    if g is None:
        g = G(ad)
        global _BOSLUK
        _BOSLUK = []                    # u339: panel ve pencereler toplanır, parça bitince gerçek boşluklarla çizilir
        try:
            PARCA[ad](g)
        finally:
            _bosluk_bitir()
        if getattr(g, "vn", None) is not None:
            _vn(g)                      # köşe normalleri listesi köşe sayısına tamamlanır (kısmen yumuşak parçalar)
        _PARCA_G[ad] = g
    return g


def hafif_parca(ad):
    """Parçanın uzak görünüm hâli: özel üreticisi varsa o; yoksa küçük katılar ve kabuklar atılır (boş kalırsa asıl parça)."""
    global KANAT, _BOSLUK
    g = _HAFIF_G.get(ad)
    if g is None:
        tam = parca_g(ad)
        KANAT = False                   # u101: uzak görünümde açılan kanat yok (eski, tek parça geometri)
        try:
            if ad in PARCA_HAFIF:
                g = G(ad)
                PARCA_HAFIF[ad](g)
                if getattr(g, "vn", None) is not None:
                    _vn(g)
            elif getattr(tam, "kanatli", False):
                tam = G(ad)
                _BOSLUK = []
                try:
                    PARCA[ad](tam)
                finally:
                    _bosluk_bitir()
        finally:
            KANAT = True
        if ad not in PARCA_HAFIF:
            h = B.hafif(tam, esik=0.3)
            g = G(ad)
            for f, mi, sd in zip(h.f, h.fm, h.fs):
                if "_Kabuk_" not in h.mats[mi]:
                    g.sid = sd
                    g.yuz([h.v[i] for i in f], h.mats[mi])
            if not g.f:
                g = tam
        _HAFIF_G[ad] = g
    return g


def kucuk(ad):
    """Küçük dekor mu (en büyük ölçüsü 1,2 m'nin altında)? Uzak görünümde atlanır."""
    k = _KUCUK.get(ad)
    if k is None:
        v = parca_g(ad).v
        k = _KUCUK[ad] = max(max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)) < 1.2
    return k


# ================================== BİRLEŞTİRİCİ ==================================
# Tasarım: dict(ad, bolge, tohum, tur, tabela, tente, bloklar=[dict(x, y, k, tarz, renk, cati, ct)],
#               susler=[dict(ad, x, y, aci, olcek, renk)]).
# x, y 0…IZGARA−1 (y = 0 sokak tarafı), k kat; süslerde x, y metre (arsa ortası 0, sokak −Y), aci derece.
# Kurallar Scripts/World/Atolye/AtolyeKurucu.cs ile aynı (karma fonksiyonu dahil): birini değiştirince öbürünü de değiştir.

def karma(a, b, c, d):
    h = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ (d * 2654435761)
    h &= 0xffffffff
    h ^= h >> 13
    h = (h * 0x5bd1e995) & 0xffffffff
    h ^= h >> 15
    return h


YON = [(0, -1), (1, 0), (0, 1), (-1, 0)]       # ön, sağ, arka, sol (dönüş 0, 1, 2, 3 × 90°)
APT_UST = ["duvar_pencere", "duvar_pencere", "duvar_cift", "duvar_kemerli", "duvar_saksi", "duvar_panjur", "duvar_dar", "duvar_balkon", "duvar_duz", "duvar_pencere",
           "duvar_alinlik", "duvar_panjur_kapali", "duvar_stor"]
FW_UST = ["fachwerk_pencere", "fachwerk_capraz", "fachwerk_saksi", "fachwerk_x", "fachwerk_pencere"]
TAS_UST = ["tas_duvar", "tas_mazgal", "tas_kemerli", "tas_duvar"]
SAKSI_ALIR = ("duvar_pencere", "duvar_cift", "duvar_panjur", "duvar_panjur_kapali")
# Çatı tarzı (bloğun ct alanı): 0 tarza göre · 1 kırma · 2 beşik · 3 mansart · 4 düz teras · 5 basamaklı alınlık · 6 testere
#                · 7 parapet arkasında arduvaz mansart (Londra): saçak yerine parapet, ortak duvarlarda sıra baca
CT_OTO, CT_KIRMA, CT_BESIK, CT_MANSART, CT_TERAS, CT_BASAMAK, CT_TESTERE, CT_PARAPET = range(8)
CATI_TARZ_AD = ["Tarza göre", "Kırma", "Beşik", "Mansart", "Düz teras (parapetli)", "Basamaklı alınlık (Hollanda)", "Testere (sanayi)",
                "Parapet arkasında mansart (Londra)"]
CATI_H = {CT_KIRMA: [0.0, 0.85, 1.7, 2.55, 3.4], CT_BESIK: [0.0, 1.25, 2.5, 3.75, 5.0], CT_MANSART: [0.0, 2.0, 2.45, 2.9, 3.35],
          CT_BASAMAK: [0.0, 1.25, 2.5, 3.75, 5.0], CT_PARAPET: [0.0, 1.3, 1.6, 1.9, 2.2]}
# köşe yükseklik deseni (h00, h10, h11, h01) → (karo, dönüş)
CATI_DESEN = {
    (0, 0, 0, 0): ("cati_duz", 0),
    (0, 0, 1, 1): ("cati_egim", 0), (1, 0, 0, 1): ("cati_egim", 1), (1, 1, 0, 0): ("cati_egim", 2), (0, 1, 1, 0): ("cati_egim", 3),
    (0, 0, 1, 0): ("cati_kose", 0), (0, 0, 0, 1): ("cati_kose", 1), (1, 0, 0, 0): ("cati_kose", 2), (0, 1, 0, 0): ("cati_kose", 3),
    (0, 1, 1, 1): ("cati_vadi", 0), (1, 0, 1, 1): ("cati_vadi", 1), (1, 1, 0, 1): ("cati_vadi", 2), (1, 1, 1, 0): ("cati_vadi", 3),
    (1, 0, 1, 0): ("cati_semer", 0), (0, 1, 0, 1): ("cati_semer", 1),
}
CATI_KAROLARI = ("cati_duz", "cati_egim", "cati_kose", "cati_vadi", "cati_semer")


# Londra duvar üslupları (bloğun tarz alanı USLUP_TABAN + sıra). Tablo JSON'a yazılır (usluplar); kurallar yerlesim() ve
# AtolyeKurucu.Yerlesim'de aynı:
#   kapi        : kapı hücresinin yüzü (türün kendi kapısı yoksa) ve konutta her kapiAralik hücrede bir yinelenen ek kapı
#   onZemin     : zemin katın öne (sokağa, −Y) bakan yüzleri (boşsa zemin)       zemin : zemin katın öbür yüzleri
#   onKat1/kat1 : birinci kat (ön / öbür yüzler; boşsa ust)                       ust   : ikinci kat ve üstü
#   tavan       : sütunun en üst katı (ikinci kat ve üstünde; boşsa ust)         duz   : cephe süsünün (saat…) arkasındaki düz duvar
#   koseZemin / kose : dış köşe parçası (boşsa yok)     kaide : zemin kat kaidesi     silmeZemin / silme : kat üstü silmesi
#   cati        : çatı tarzı "Tarza göre" iken kullanılan tarz
# Listelerden seçim sütun boyunca aynı karma ile yapılır (pencereler üst üste hizalı).
def _uslup(ad, etiket, kapi, zemin, ust, duz, on_zemin=(), kat1=(), on_kat1=(), tavan=(), kose="", kose_zemin="", kaide="",
           silme="", silme_zemin="", kapi_aralik=0, cati=CT_KIRMA):
    return dict(ad=ad, etiket=etiket, kapi=kapi, zemin=list(zemin), onZemin=list(on_zemin), kat1=list(kat1), onKat1=list(on_kat1),
                ust=list(ust), tavan=list(tavan), duz=duz, kose=kose, koseZemin=kose_zemin, kaide=kaide, silme=silme,
                silmeZemin=silme_zemin, kapiAralik=kapi_aralik, cati=cati)


USLUPLAR = [
    _uslup("georgian", "Georgian sıra ev (tuğla, sıva zemin, parapet)", "g_kapi", ["g_zemin_yan"], ["g_ust"], "g_duz", on_zemin=["g_zemin"],
           kat1=["g_kat1", "g_kat1", "g_kat1_korkuluk"], tavan=["g_tavan"], kose_zemin="g_kose", silme_zemin="g_silme", kapi_aralik=2, cati=CT_PARAPET),
    _uslup("victorian", "Victorian tuğla ev (cumbalı, taş söveli)", "v_kapi", ["v_zemin"], ["v_ust", "v_ust", "v_ust_cift"], "v_duz",
           on_zemin=["v_cumba"], on_kat1=["v_cumba_ust"], kaide="kaide", silme="v_silme", silme_zemin="v_silme", kapi_aralik=2, cati=CT_KIRMA),
    _uslup("siva", "Beyaz sıva teras (Belgravia: portiko, sürekli balkon)", "s_kapi", ["s_zemin_yan"], ["s_ust"], "s_duz", on_zemin=["s_zemin"],
           kat1=["s_kat1_yan"], on_kat1=["s_kat1"], tavan=["s_tavan"], kose="kose_dis", kose_zemin="kose_dis", silme="silme", silme_zemin="silme",
           kapi_aralik=2, cati=CT_PARAPET),
    _uslup("mews", "Mews evi (garaj kapılı, boyalı tuğla)", "m_kapi", ["m_duz", "m_ust"], ["m_ust", "m_ust_kapi", "m_ust"], "m_duz",
           on_zemin=["m_garaj"], silme="m_silme", silme_zemin="m_silme", kapi_aralik=2, cati=CT_PARAPET),
    _uslup("portland", "Portland taşı (neoklasik, pilastrlı)", "kapi_sutunlu", ["p_zemin"], ["p_ust"], "p_duz", kat1=["p_kat1"], tavan=["p_tavan"],
           kose="p_kose", kose_zemin="p_kose", silme_zemin="p_silme", cati=CT_PARAPET),
    _uslup("gotik", "Victorian gotik (kırmızı tuğla, sivri kemer)", "gt_kapi", ["gt_zemin"], ["gt_ust", "gt_ust_cift"], "gt_duz",
           kose="gt_kose_ust", kose_zemin="gt_kose", silme="v_silme", silme_zemin="v_silme", cati=CT_BESIK),
    _uslup("depo", "Tuğla depo / atölye", "kapi_garaj", ["d_zemin", "d_zemin", "d_duz"], ["d_ust"], "d_duz", kose="d_kose", kose_zemin="d_kose",
           kaide="kaide", silme="v_silme", silme_zemin="v_silme", cati=CT_BESIK),
    # türe özgü mimari (v9): yalnız türün kendisi seçer, fırçada da görünür
    _uslup("fabrika", "Fabrika (tuğla, demir doğramalı geniş pencere, testere çatı)", "f_kapi", ["f_zemin"], ["f_ust"], "d_duz",
           kose="d_kose", kose_zemin="d_kose", kaide="kaide", silme="v_silme", silme_zemin="v_silme", cati=CT_TESTERE),
    _uslup("modern", "Modern (kaplama paneller, şerit pencere, düz çatı)", "kapi_otomatik", ["mo_duz"], ["mo_ust"], "mo_duz",
           on_zemin=["mo_vitrin"], kose="mo_kose", kose_zemin="mo_kose", silme="mo_bant", silme_zemin="mo_bant", cati=CT_TERAS),
    _uslup("sera", "Sera (cam ve beyaz demir)", "kapi_vitrin", ["sera_cam"], ["sera_cam"], "sera_cam", cati=CT_BESIK),
    # u100 (bölge mantığı): yalnız SONA eklenir (sehir_tasarimlari.py ve kayıtlı tasarımlar tarz numarasına bakar).
    # Köşk üslupları sıra ev üsluplarının müstakil hâli: ek kapı yok (kapiAralik = 0), giriş portiko.
    _uslup("kosk_georgian", "Georgian köşk (tuğla, sıva zemin, portiko; ek kapı yok)", "kapi_portiko", ["g_zemin_yan"], ["g_ust"], "g_duz",
           kat1=["g_kat1", "g_kat1", "g_kat1_korkuluk"], tavan=["g_tavan"], kose="p_kose", kose_zemin="g_kose", silme_zemin="g_silme", cati=CT_KIRMA),
    _uslup("kosk_victorian", "Victoria köşkü (cumbalı tuğla; ek kapı yok)", "v_kapi", ["v_zemin"], ["v_ust", "v_ust", "v_ust_cift"], "v_duz",
           on_zemin=["v_cumba"], on_kat1=["v_cumba_ust"], kose="p_kose", kose_zemin="p_kose", kaide="kaide", silme="v_silme", silme_zemin="v_silme", cati=CT_KIRMA),
    _uslup("kosk_edwardian", "Edwardian malikâne (altı tuğla, üstü beyaz kaba sıva, ahşap balkon, portiko)", "kapi_portiko", ["v_zemin"], ["ed_ust"], "s_duz",
           on_zemin=["v_cumba_tek"], on_kat1=["ed_balkon", "ed_ust"], kaide="kaide", silme_zemin="v_silme", cati=CT_KIRMA),
    _uslup("modern_villa", "Modern villa (beyaz sıva, geniş cam, sedir kaplama, düz çatı)", "mv_kapi", ["mv_duz", "mv_pencere", "mv_ahsap"],
           ["mv_pencere", "mv_duz", "mv_ahsap"], "mv_duz", on_zemin=["mv_cam"], on_kat1=["mv_cam"], kose="mv_kose", kose_zemin="mv_kose",
           silme="mv_sacak", silme_zemin="mv_sacak", cati=CT_TERAS),
    _uslup("garaj", "Garaj kanadı (seksiyonel kapı; duvar bloğun renginde)", "gj_kapi", ["gj_duz"], ["gj_duz"], "gj_duz", on_zemin=["gj_kapi"],
           kose="kose_dis", kose_zemin="kose_dis", cati=CT_KIRMA),
    _uslup("kir", "Kır evi (moloz taş, küçük pencere, tahta kapı)", "kr_kapi", ["kr_pencere", "kr_duz", "kr_pencere"], ["kr_ust", "kr_ust", "kr_duz"],
           "kr_duz", kose="kr_kose", kose_zemin="kr_kose", cati=CT_BESIK),
    _uslup("ahir", "Ahır kanadı (tahta kaplama, büyük çift kapı, samanlık)", "ah_kapi", ["ah_duz"], ["ah_ust_duz"], "ah_duz",
           cati=CT_BESIK),                       # u347: ön cephede tek kapı (kapı hücresi), samanlık kapağı yalnız ahır türünde kapı üstünde
    _uslup("mansion", "Mansion block (kırmızı tuğla + taş bant, demir balkonlar)", "mb_kapi", ["mb_zemin"], ["v_ust", "mb_balkon", "v_ust_cift"], "v_duz",
           kat1=["mb_balkon", "v_ust", "mb_balkon"], kose="p_kose", kose_zemin="p_kose", silme="v_silme", silme_zemin="v_silme", cati=CT_PARAPET),
    _uslup("modern_cam", "Cam giydirme iş kulesi (boydan cam, alüminyum kayıt)", "ck_giris", ["ck_lobi"], ["ck_ust", "ck_ust2"], "ck_duz",
           tavan=["ck_tavan"], kose="ck_kose", kose_zemin="ck_kose", cati=CT_TERAS),
    _uslup("modern_avm", "Modern AVM (kaplama panel, kanatlar, afiş, atriyum camı)", "avm_giris", ["mo_duz"], ["avm_panel", "avm_afis", "avm_panel", "avm_cam_ust"],
           "mo_duz", on_zemin=["mo_vitrin"], kose="mo_kose", kose_zemin="mo_kose", silme="mo_bant", silme_zemin="mo_bant", cati=CT_TERAS),
    _uslup("modern_otopark", "Açık katlı otopark (beton korkuluk bantları)", "op_zemin", ["op_kat", "op_kat2", "op_kat3"], ["op_kat", "op_kat2", "op_kat3"],
           "op_kat", on_zemin=["op_zemin", "op_kat"], kose="op_kose", kose_zemin="op_kose", cati=CT_TERAS),
    # u358 (D6): perakende parkı kutusu ("modern" önekli: baca yok, klima var, iniş borusu yok). Kat bandı yok (içi tek hacim).
    _uslup("modern_perakende", "Perakende kutusu (trapez kaplama, boydan cam giriş)", "rp_giris", ["rp_kaplama"], ["rp_kaplama_ust"], "rp_kaplama_ust",
           kose="mo_kose", kose_zemin="mo_kose", cati=CT_TERAS),
]
KOSK_G, KOSK_V, KOSK_E, MODERN_VILLA, GARAJ, KIR, AHIR, MANSION, MODERN_CAM, MODERN_AVM, MODERN_OTOPARK = [
    USLUP_TABAN + [u["ad"] for u in USLUPLAR].index(a) for a in ("kosk_georgian", "kosk_victorian", "kosk_edwardian", "modern_villa", "garaj", "kir",
                                                                 "ahir", "mansion", "modern_cam", "modern_avm", "modern_otopark")]
TARZ_AD += [u["etiket"] for u in USLUPLAR]


def tur_mimarisi(b, T):
    """Türün kendi mimarisi varsa (TURLER: mimari) bloğun duvar tarzı o üsluba, çatı tarzı "Tarza göre"ye döner: fabrika,
    market, hastane, okul ... fırçada hangi tarz seçilmiş olursa olsun kendi binası olur. Taş kaide ve merdiven değişmez.
    C#: AtolyeKurucu.TurMimarisi."""
    ad = T.get("uslup")
    if not ad or b["tarz"] in (KAIDE, MERDIVEN):
        return b
    i = next((j for j, u in enumerate(USLUPLAR) if u["ad"] == ad), -1)
    if i < 0:
        return b
    return dict(b, tarz=USLUP_TABAN + i, ct=CT_OTO)


def uslup(tarz):
    """Tarzın Londra üslubu (tabloda yoksa None: eski tarzlar). C#: AtolyeKurucu.Uslup."""
    i = tarz - USLUP_TABAN
    return USLUPLAR[i] if 0 <= i < len(USLUPLAR) else None


def govdeli(tarz):
    """İçi olan, kapı alabilen gövde tarzı mı (kaide ve merdiven değil). C#: AtolyeKurucu.Govdeli."""
    return tarz in (APARTMAN, FACHWERK, TAS) or uslup(tarz) is not None


def zemin_boyu(T, bloklar):
    """u358 (C1a): tasarımın zemin kat yüksekliği. Zeminde en az iki gövdeli hücre varsa (kiosk gibi tek hücrelik yapılar alçak
    kalır) ve tür dükkân / market / simge / kamu ise ya da zemindeki bir blok Georgian / Victorian / Londra üslubundaysa
    ZEMIN_KAT, değilse KAT. bloklar: tur_mimarisi uygulanmış. C#: AtolyeKurucu.ZeminBoyu."""
    z0 = [b for b in bloklar if b["k"] == 0 and govdeli(b["tarz"])]
    if len(z0) < 2:
        return KAT
    if T["grup"] in YUKSEK_ZEMIN_GRUP:
        return ZEMIN_KAT
    for b in z0:
        U = uslup(b["tarz"])
        if U is not None and U["ad"] in YUKSEK_ZEMIN_USLUP:
            return ZEMIN_KAT
    return KAT


def kat_z(k, zk):
    """k. katın taban kotu (zemin kat zk boyunda, üstü KAT). C#: Durum.KatZ."""
    return 0.0 if k <= 0 else zk + (k - 1) * KAT


def _kafes(p):
    return ((p[0] - IZGARA) * A, (p[1] - IZGARA) * A)


def hucre_merkezi(x, y):
    return ((x - (IZGARA - 1) / 2.0) * HUCRE, (y - (IZGARA - 1) / 2.0) * HUCRE)


def cizgi_rengi(hexv):
    """Kalem çizgisi rengi: yüzey renginin koyusu ile sıcak koyu mor-kahvenin ortası (saf siyah değil)."""
    h = hexv.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    r = [c[i] * 0.33 + k for i, k in enumerate((0.17, 0.14, 0.18))]        # v6: daha açık (siyaha yakın değil)
    return "#%02x%02x%02x" % tuple(int(v * 255) for v in r)


DUVAR_GRUP = ["Duvar_On", "Duvar_Sag", "Duvar_Arka", "Duvar_Sol"]
GIZLI_GRUP = ("Ic", "Ampul", "Poset", "Kepenk")        # uzak görünümde (LOD1) ve tek parça önizlemede yok


def ic_plan(blok, kapi, T):
    """Zemin katın iç yerleşimi. Mobilyaların hepsi öne (−Y) bakar ve hücrenin arka yarısında durur: her sıranın ön yarısı
    yürüme koridorudur. Kapı sütunu (kapıdan arkaya) boş "geçit"tir; koridorlardan ulaşılamayan hücre kalırsa önündeki
    hücre de geçit olur (blok şekli ne olursa olsun kapıdan her hücreye yol açık). C# karşılığı: AtolyeKurucu.IcPlan.
    Dönen: hucreler (sıralı), gecit (küme), mobilya {hücre: parça}, kasa (hücre ya da None), kapi (x, y)."""
    Z = sorted((x, y) for (x, y, k), b in blok.items() if k == 0 and govdeli(b["tarz"]))
    plan = dict(hucreler=Z, gecit=set(), mobilya={}, kasa=None, kapi=(0, 0))
    if not kapi or not Z:
        plan["hucreler"] = []
        return plan
    zs = set(Z)
    ky, kx = kapi
    plan["kapi"] = (kx, ky)
    kolon = []
    y = ky
    while (kx, y) in zs:
        kolon.append((kx, y))
        y += 1
    E = set(kolon[:-1])
    while True:
        R, yigin = {(kx, ky)}, [(kx, ky)]
        while yigin:
            x, y = yigin.pop()
            for q, gec in (((x - 1, y), True), ((x + 1, y), True), ((x, y + 1), (x, y) in E), ((x, y - 1), (x, y - 1) in E)):
                if gec and q in zs and q not in R:
                    R.add(q)
                    yigin.append(q)
        if len(R) == len(zs):
            break
        ek = None
        for u in Z:
            if u in R:
                continue
            if (u[0], u[1] - 1) in R:
                ek = (u[0], u[1] - 1)       # öndeki hücre geçit olur
                break
            if (u[0], u[1] + 1) in R:
                ek = u
                break
        if ek is None:
            break                           # yalnız çaprazdan bağlı parça: olduğu gibi kalır
        E.add(ek)
    mob = {}
    say = {}

    def al(ad):
        """Mobilyanın sınırı dolmadıysa sayar ve True döner."""
        if say.get(ad, 0) >= IC_SINIR.get(ad, IC_SINIR_VARSAYILAN):
            return False
        say[ad] = say.get(ad, 0) + 1
        return True

    if T["icKasa"]:
        for c in ((kx + 1, ky), (kx - 1, ky), kolon[-1]):
            if c in zs and c not in E:
                plan["kasa"] = c
                mob[c] = T["icKasa"]
                al(T["icKasa"])
                break
    son = kolon[-1]
    if son not in E and son not in mob and T["icArka"] and al(T["icArka"]):
        mob[son] = T["icArka"]
    j = 0
    liste = T["ic"]
    for c in sorted(Z, key=lambda c: (c[1], c[0])):          # ön sıradan (sokak tarafı) arkaya, soldan sağa
        if c in E or c in mob or not liste:
            continue
        sec = None
        for d in range(len(liste)):
            ad = liste[(j + d) % len(liste)]
            if al(ad):
                sec = ad
                j += d + 1
                break
        if sec is None:
            for ad in IC_YEDEK:
                if al(ad):
                    sec = ad
                    break
        if sec:
            mob[c] = sec
    plan["gecit"] = E
    plan["mobilya"] = mob
    return plan


def yerlesim(t):
    """Tasarımdan parça yerleşimleri. Dönen: (yerler, çokgenler, kutular).
    yer: (parça, merkez x, merkez y, taban z, dönüş, z ölçeği, kaydırma, renkler, ölçek, açı)."""
    T = tur_bul(t)
    bloklar = [tur_mimarisi(b, T) for b in (t.get("bloklar") or [])]
    blok = {(b["x"], b["y"], b["k"]): b for b in bloklar}
    tohum = t.get("tohum", 1)
    metin = (t.get("tabela") or T["tabela"] or "").upper()
    yerler, cokgenler, kutular = [], [], []

    def dolu(x, y, k):
        b = blok.get((x, y, k))
        return b is not None and b["tarz"] != MERDIVEN

    def renk(b, yaprak=0):
        dv = T["duvarRenk"] or DUVAR_RENK[b["renk"] % len(DUVAR_RENK)]
        ct = T["catiRenk"] or CATI_RENK[b["cati"] % len(CATI_RENK)]
        vr = t.get("vurgu") or T["vurgu"] or VURGU_RENK[karma(tohum, b["renk"], b["cati"], 7) % len(VURGU_RENK)]
        yp = YAPRAK_RENK[yaprak % len(YAPRAK_RENK)]
        r = dict(D=dv, d=koyu(dv, 0.9), C=ct, c=koyu(ct, 0.86), K=vr, T=TENTE_RENK[t.get("tente", 0) % len(TENTE_RENK)], k=cizgi_rengi(yp))
        r.update(yaprak_tonlari(yp))
        r["kis"] = yaprak % len(YAPRAK_RENK) == KIS_RENGI          # önizleme: kışın yaprak döken ağaç çıplak
        return r

    zorla = [None]
    kapi_parca = [None]
    # u358 (C1a): zemin kat yüksekliği (bina başına), zemin kat parçalarının düşey ölçeği; ölçeklenmeyen parçalar kaldir() ile yükselir
    zk = zemin_boyu(T, list(blok.values()))
    ozk = zk / KAT

    def kaldir(kok):
        """Zemin katta kok yüksekliğindeki bir noktanın ölçekli kat içindeki yeri ile asıl yeri arasındaki fark."""
        return kok * (ozk - 1.0)

    def koy(ad, x, y, z, don, r, zs=1.0, kay=(0.0, 0.0), olcek=1.0, grup=None):
        """grup: prefabdaki ayrı çocuk (Govde, Cati, Duvar_On/Sag/Arka/Sol, Ic, Ampul, Poset, Kepenk). Verilmezse
        birinci kat ve üstü "Cati" (kamera yaklaşınca kalkan parça), zemin "Govde"."""
        cx, cy = hucre_merkezi(x, y)
        if grup is None:
            grup = zorla[0] or ("Cati" if z >= KAT - 0.01 else "Govde")
        cam = karma(x * 4 + don % 4, y, int(round(z / KAT)), tohum + 41) % 3      # pencere ışık grubu (gece ayrı ayrı yanar)
        yerler.append((ad, cx, cy, z, don % 4, zs, kay, r, olcek, 0.0, grup, cam))

    def on_acik(x, y):
        b = blok.get((x, y, 0))
        return b is not None and govdeli(b["tarz"]) and not dolu(x, y - 1, 0)

    # ---- kapı hücresi: sokağa (y küçük) en yakın, zemindeki açık ön yüzlerden biri
    on_yuzler = sorted((b["y"], b["x"]) for b in bloklar if b["k"] == 0 and on_acik(b["x"], b["y"]))
    kapi = None
    if on_yuzler:
        y_min = on_yuzler[0][0]
        adaylar = [p for p in on_yuzler if p[0] == y_min]
        kapi = adaylar[karma(tohum, len(adaylar), 3, 1) % len(adaylar)]
    kapi_ust = 0
    if kapi:
        while dolu(kapi[1], kapi[0], kapi_ust + 1):
            kapi_ust += 1

    for (x, y, k), b in sorted(blok.items()):
        tarz = b["tarz"]
        r = renk(b)
        z = kat_z(k, zk)
        zs_k = ozk if k == 0 else 1.0          # u358 (C1a): zemin kat parçaları düşeyde ölçeklenir
        if tarz == MERDIVEN:
            don = 0
            for i, (dx, dy) in enumerate(YON):
                if dolu(x + dx, y + dy, k):
                    don = (i + 2) % 4
                    break
            koy("tas_merdiven", x, y, z, don, r, zs=zs_k)
            continue
        alt_bos = k > 0 and not dolu(x, y, k - 1)
        if alt_bos:
            koy("taban", x, y, z, 0, r)
        kapi_hucresi = kapi == (y, x)
        U = uslup(tarz)
        sade = bool(T["duvar"]) and tarz == APARTMAN
        if tarz == KAIDE and k == 0 and dolu(x, y, 1):
            koy("taban", x, y, kat_z(1, zk), 0, r, olcek=0.97, grup="Govde")      # üst katlar kalkınca kaidenin üstü açık kalmasın
        for i, (dx, dy) in enumerate(YON):
            if dolu(x + dx, y + dy, k):
                continue
            dg = DUVAR_GRUP[i] if (k == 0 and tarz != KAIDE) else None      # zemin kat duvarı: kameraya bakınca iner
            h = karma(x * 4 + i, y, tohum, 11)                   # sütun boyunca aynı: pencereler üst üste hizalı
            hk = karma(x * 4 + i, y, tohum + k * 31, 17)
            kapi_yuzu = k == 0 and i == 0 and kapi_hucresi
            on_zemin = k == 0 and i == 0 and tarz != KAIDE
            cephe_yuzu = bool(T["cephe"]) and kapi_hucresi and i == 0 and k == kapi_ust and k > 0
            ek_kapi = False
            if tarz == KAIDE:
                ad = "tas_duvar"
            elif kapi_yuzu:
                ad = T["kapi"] or (U["kapi"] if U else "kapi_kemerli" if tarz == TAS else "kapi_ahsap")
            elif on_zemin and T["on"]:
                ad = T["on"]
            elif cephe_yuzu:
                ad = U["duz"] if U else "duvar_duz"
            elif sade:
                ad = T["duvar"]
            elif U:
                # Londra üslubu: kat ve yöne göre liste; konutta kapı sırasında her kapiAralik hücrede bir ek kapı
                if k == 0:
                    ek_kapi = (i == 0 and T["grup"] == "Konut" and U["kapiAralik"] > 0 and kapi is not None and y == kapi[0]
                               and (x - kapi[1]) % U["kapiAralik"] == 0)
                    liste = [U["kapi"]] if ek_kapi else (U["onZemin"] if i == 0 and U["onZemin"] else U["zemin"])
                elif k == 1:
                    liste = (U["onKat1"] if i == 0 and U["onKat1"] else U["kat1"]) or U["ust"]
                elif not dolu(x, y, k + 1):
                    liste = U["tavan"] or U["ust"]
                else:
                    liste = U["ust"]
                ad = liste[h % len(liste)]
                # u357 (D4): yan cephelerde (köşe binada ikinci sokak cephesi) her üç akstan biri üst katlarda sağır: iki cephe aynı
                # pencere dizisini tekrarlamaz. Sütun boyunca aynı (h), modern / cam üsluplarda yok. AtolyeKurucu.cs: aynı kural.
                if k >= 1 and i in (1, 3) and h % 3 == 0 and not ek_kapi and not U["ad"].startswith(("modern", "sera")):
                    ad = U["duz"]
            elif tarz == TAS:
                ad = TAS_UST[(h + (hk % 3 == 0)) % len(TAS_UST)]
            elif tarz == FACHWERK:
                ad = ("duvar_pencere" if h % 3 else "duvar_duz") if k == 0 else FW_UST[h % len(FW_UST)]
            elif k == 0:
                ad = "zemin_pencere" if h % 4 else "duvar_duz"
            else:
                ad = APT_UST[h % len(APT_UST)]
                if ad == "duvar_balkon" and hk % 2:
                    ad = "duvar_pencere"
            cizilen = ad
            if ad == "duvar_duz" and tarz == APARTMAN and not T["duvar"] and not cephe_yuzu:
                cizilen = duz_varyant(x, y, i, k, tohum)
            koy(cizilen, x, y, z, i, r, zs=zs_k, grup=dg)
            if k == 0 and cizilen + KORKULUK_EK in PARCA:
                koy(cizilen + KORKULUK_EK, x, y, z, i, r, grup=dg)       # u361: alan korkuluğu zemin kat ölçeğinden bağımsız
            if kapi_yuzu:
                kapi_parca[0] = cizilen                         # u345: tabela bandı yüksek portalı atlar
            if cephe_yuzu and tarz != KAIDE:
                koy(T["cephe"], x, y, z, i, r)
            if ad in SAKSI_ALIR and hk % 5 == 0:
                koy("cicek_kutusu_p", x, y, z + (kaldir(0.82) if k == 0 else 0.0), i, r, grup=dg)
            if on_zemin and T["tente"] and (kapi_yuzu or T["on"]):
                koy(tente_parca(tohum), x, y, z + kaldir(2.3), i, r, grup=dg)
            if T["kepenk"] and on_zemin and (kapi_yuzu or T["on"]):
                koy("kepenk", x, y, z, i, r, zs=zs_k, grup="Kepenk")
            # bantlar. Kaide: kapı, dükkân cephesi ve ek kapı yüzlerinde yok (o parçaların kendi eteği var)
            if k == 0 and tarz != KAIDE and not sade and not kapi_yuzu and not (on_zemin and T["on"]) and not ek_kapi:
                kd = U["kaide"] if U else "kaide"
                if kd:
                    koy(kd, x, y, z, i, r, zs=zs_k, grup=dg)
            if U:
                sm = U["silmeZemin"] if k == 0 else U["silme"]
                if sm:
                    koy(sm, x, y, kat_z(k + 1, zk), i, r)
            elif tarz == APARTMAN and not T["duvar"]:
                koy("silme", x, y, kat_z(k + 1, zk), i, r)
            elif tarz == FACHWERK and k > 0:
                koy("silme_ahsap", x, y, z, i, r)
            # tohumlu küçük aksesuarlar (yan ve arka yüzlerde; ön sıra türün dekorlarına kalır)
            if k == 0 and i != 0 and tarz in (APARTMAN, FACHWERK) and not T["duvar"] and not YALNIZ_BINA:
                a = karma(x, y, i, tohum + 5) % 14
                if a == 0:
                    koy("fici", x, y, z, i, r, kay=(0.7, -A - 0.45))
                elif a == 1:
                    koy("saksi", x, y, z, i, r, kay=(-0.8, -A - 0.38))
                elif a == 2 and ad == "duvar_duz":
                    koy("sarmasik", x, y, z, i, r, zs=zs_k, grup=dg)
            if kapi_yuzu and not U and not YALNIZ_BINA:
                koy("paspas", x, y, z, i, r, kay=(0.0, -A - 0.75))
            if k == 0 and tarz == APARTMAN and ad == "zemin_pencere" and karma(x, y, i, tohum + 9) % 5 == 0:
                koy("fener", x, y, z + kaldir(2.2), i, r, kay=(1.15, 0.0), grup=dg)
        # köşeler
        for i in range(4):
            (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
            a_bos, b_bos = not dolu(x + ax, y + ay, k), not dolu(x + bx, y + by, k)
            if a_bos and b_bos:
                if sade:
                    continue
                if U:
                    kose = U["koseZemin"] if k == 0 else U["kose"]
                    # u343: Londra üsluplarında da yağmur iniş borusu (dış köşelerin bir kısmında; sütun boyunca aynı)
                    if not U["ad"].startswith("modern") and karma(x, y, i, tohum + 73) % 3 == 0:
                        koy("inis_borusu", x, y, z, i, r, zs=zs_k)
                else:
                    kose = "kose_tas" if tarz in (TAS, KAIDE) else "kose_ahsap" if (tarz == FACHWERK and k > 0) else "kose_dis"
                    if kose == "kose_dis" and karma(x, y, i, tohum + 71) % 4 == 0:
                        kose = "kose_boru"          # sütun boyunca aynı: yağmur iniş borusu çatıdan yere iner
                if kose:
                    koy(kose, x, y, z, i, r, zs=zs_k)
            elif not U and not a_bos and not b_bos and not dolu(x + ax + bx, y + ay + by, k):
                koy("kose_ic", x, y, z, i, r, zs=zs_k)
        # altı boş: kemerli geçit
        if alt_bos and not blok.get((x, y, k - 1)):
            for i, (dx, dy) in enumerate(YON):
                if not dolu(x + dx, y + dy, k - 1):
                    koy("kemer", x, y, kat_z(k - 1, zk), i, r, zs=ozk if k == 1 else 1.0)
            for i in range(4):
                (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
                if not dolu(x + ax, y + ay, k - 1) and not dolu(x + bx, y + by, k - 1):
                    koy("kemer_ayak", x, y, kat_z(k - 1, zk), i, r, zs=ozk if k == 1 else 1.0)

    # ---- kapı sırası: tabela bandı + yazı + simge, ön dekorlar, çatı parçası
    if kapi:
        ky, kx = kapi
        r = renk(blok[(kx, ky, 0)])
        sira = [kx]
        x = kx - 1
        while on_acik(x, ky):
            sira.insert(0, x)
            x -= 1
        x = kx + 1
        while on_acik(x, ky):
            sira.append(x)
            x += 1
        # u345: yüksek portal (gotik kapı, sıva portiko) bant yüksekliğine çıkar: bant kapı hücresini atlar, bant, yazı ve simge
        # iki yandaki parçalardan uzun olana (eşitse sola); tek hücrede bant yok (Viktorya garı / okulu gibi).
        parcalar = [sira]
        if kapi_parca[0] in YUKSEK_KAPI:
            parcalar = [p for p in ([x for x in sira if x < kx], [x for x in sira if x > kx]) if p]
        yaz = max(parcalar, key=len) if parcalar else []
        # u358: bant türün bantKat katında (perakende kutusu: üst katta); zemin katta kat ölçeğiyle birlikte
        bk = T.get("bantKat", 0)
        zb, sb = kat_z(bk, zk), (ozk if bk == 0 else 1.0)
        bg = "Duvar_On" if bk == 0 else None
        sacak_yazi = SACAK_YAZI.get(kapi_parca[0])
        if metin and sacak_yazi:
            # u358 (E2): cam giriş saçağının üstünde ayakta duran düz harfler (bant yok): saçağın ön kenarında, ortalı
            o_on, z_ust, gen = sacak_yazi
            px = min(0.026, gen / max(satir_genislik(metin, True), 1.0))
            x = -A + (HUCRE - satir_genislik(metin, True) * px) / 2
            for ch in metin:
                ha = harf_adi(ch, True)
                if ha:
                    koy(ha, kx, ky, z_ust * ozk, 0, r, kay=(x, -A - o_on), olcek=px, grup="Duvar_On")
                x += (harf_adim(ch, True) + HARF_ARA) * px
        elif metin and yaz:
            asili = ASILI_TABELA.get(kapi_parca[0])        # u361: saçağa asılı pano (kiosk)
            for j, x in enumerate(yaz):                    # yazısız boş bant konmaz
                koy(asili[0] if asili else tabela_bant_parca(j, len(yaz)), x, ky, zb, 0, r, zs=sb, grup=bg)
            if asili:
                zb += asili[1] * sb
            o_yazi = 0.13 + (asili[2] if asili else 0.0)
            sira0 = yaz[0]
            W = len(yaz) * HUCRE
            sol = 0.75 if T["simge"] else 0.2
            # u344: orantılı dizgi (gerçek yazı tipi), bantta ortalı (eskiden 0.525 m harf 0.48 m banttan taşıyordu). Harf boyu en çok
            # 0.27 m (bandın ~%55'i); tek satırda 0.17 m'ye inmeden sığmazsa boşluktan iki satıra bölünür, yine de sığmazsa küçülür.
            sans = T.get("yazi") == "sans"
            for satir, px, zm in tabela_dizgi(metin, W - sol - 0.3, sans):
                x = -A + sol + (W - sol - 0.2 - satir_genislik(satir, sans) * px) / 2
                for ch in satir:
                    ha = harf_adi(ch, sans)
                    if ha:
                        koy(ha, sira0, ky, zb + zm * sb - 3.5 * px, 0, r, kay=(x, -A - o_yazi), olcek=px, grup=bg)
                    x += (harf_adim(ch, sans) + HARF_ARA) * px
            if T["simge"]:
                koy(T["simge"], sira0, ky, zb + 2.54 * (sb - 1.0), 0, r, kay=(-A + 0.4, 0.0), grup=bg)      # madalyon parçada hücrenin ortasında
        # u358 (E2): camda yaldız yazı. Geleneksel dükkânlarda (türün camYazi listesi) kapı dışındaki her vitrin hücresinin orta
        # camında bir sözcük (sırayla): yaldız serif harfler ("harfy_*"), camın dış yüzünde. Kapı sırasındaki ön yüz türün "on"
        # parçasıdır; parça CAM_YAZI_YUZ'da yoksa yazı yok.
        cy = T.get("camYazi") or []
        yuz = CAM_YAZI_YUZ.get(T["on"])
        if cy and yuz:
            o_cam, zc, uc, gen = yuz
            j = 0
            for x0 in sira:
                if x0 == kx:
                    continue
                soz = cy[j % len(cy)]
                j += 1
                px = min(0.024, gen / max(satir_genislik(soz), 1.0))
                x = -A + uc - satir_genislik(soz) * px / 2
                for ch in soz:
                    ha = harf_adi(ch)
                    if ha and "harfy_" + ha[5:] in PARCA:
                        koy("harfy_" + ha[5:], x0, ky, zc * ozk - 3.5 * px, 0, r, kay=(x, -A + o_cam), olcek=px, grup="Duvar_On")
                    x += (harf_adim(ch) + HARF_ARA) * px
        if T["aks"] and not YALNIZ_BINA:
            j = 0
            for x in sira:
                if x == kx:
                    continue
                ad = T["aks"][j % len(T["aks"])]
                j += 1
                if ad:
                    koy(ad, x, ky, 0.0, 0, r, kay=(0.0, -A - 1.05))
        if T["tepe"]:
            koy(T["tepe"], kx, ky, kat_z(kapi_ust + 1, zk), 0, r, kay=(0.0, 0.3))

    # ---- iç mekân (zemin kat): zemin kaplaması, tavan lambaları, türe göre mobilya
    plan = ic_plan(blok, kapi, T)
    for (x, y) in plan["hucreler"]:
        r = renk(blok[(x, y, 0)])
        koy(T["zemin"], x, y, 0.0, 0, r, grup="Ic")
        if (x + y) % 2 == (plan["kapi"][0] + plan["kapi"][1]) % 2:
            koy("ic_lamba", x, y, zk - KAT, 0, r, grup="Ampul")      # u358: tavan lambası zemin kat tavanında
        ad = plan["mobilya"].get((x, y))
        if ad:
            koy(ad, x, y, 0.0, 0, r, grup="Ic")
    if plan["kasa"] and T["kepenk"]:
        koy("ic_poset", plan["kasa"][0], plan["kasa"][1], 1.05, 0, renk(blok[plan["kasa"] + (0,)]), kay=(0.1, 0.45), grup="Poset")

    # ---- çatılar: her katta üstü açık hücreler; aynı tarz ve çatı tarzından bağlı bölgeler
    for k in sorted(set(b["k"] for b in bloklar)):
        ust = {(x, y): b for (x, y, kk), b in blok.items() if kk == k and b["tarz"] != MERDIVEN and not dolu(x, y, k + 1)}
        gorulen = set()
        for bas in sorted(ust):
            if bas in gorulen:
                continue
            anahtar = (ust[bas]["tarz"], ust[bas].get("ct", 0))
            bolge, yigin = [], [bas]
            gorulen.add(bas)
            while yigin:
                p = yigin.pop()
                bolge.append(p)
                for dx, dy in YON:
                    q = (p[0] + dx, p[1] + dy)
                    if q in ust and q not in gorulen and (ust[q]["tarz"], ust[q].get("ct", 0)) == anahtar:
                        gorulen.add(q)
                        yigin.append(q)
            # kaide / terasın üstü yerinde kalır; öbür çatılar (ve üst katlar) "Cati" grubunda kalkar
            cg = "Govde" if ust[bas]["tarz"] == KAIDE else "Cati"
            zorla[0] = cg
            n0, n1 = len(cokgenler), len(kutular)
            _cati(bolge, ust[bas], k, tohum, koy, renk, cokgenler, kutular, dolu, blok, bool(T["duvar"]), kat_z(k + 1, zk))
            zorla[0] = None
            for i in range(n0, len(cokgenler)):
                cokgenler[i] = tuple(cokgenler[i]) + (cg,)
            for i in range(n1, len(kutular)):
                kutular[i] = tuple(kutular[i]) + (cg,)

    # ---- arsa süsleri (serbest yerleşim)
    for s in t.get("susler") or []:
        if s["ad"] not in PARCA:
            continue
        if YALNIZ_BINA and s["ad"] not in BINA_SUSLERI:
            continue                    # u342: yalnız bina (çevre öğeleri sonra Sahne Atölyesi'nde)
        b0 = dict(renk=0, cati=s.get("renk", 0), tarz=0)
        r = renk(b0, s.get("renk", 0))
        r["K"] = VURGU_RENK[s.get("renk", 0) % len(VURGU_RENK)] if not T["vurgu"] else r["K"]
        yerler.append((s["ad"], s["x"], s["y"], 0.0, 0, 1.0, (0.0, 0.0), r, s.get("olcek", 1.0) or 1.0, math.radians(s.get("aci", 0.0)), "Govde", 0))
    return yerler, cokgenler, kutular


def _cati(bolge, b0, k, tohum, koy, renk, cokgenler, kutular, dolu, blok, sade, z=None):
    if z is None:
        z = (k + 1) * KAT                 # u358: birleştirici çatı tabanını kat_z ile verir (zemin kat yüksekliği)
    kume = set(bolge)
    xs, ys = [p[0] for p in bolge], [p[1] for p in bolge]
    gen, der = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    tarz, ct = b0["tarz"], b0.get("ct", 0)
    r = renk(b0)

    def kenar_parcasi(ad, kose_ad=None):
        # kenar parçası hücrenin kendi rengini alır (farklı renkli sıra evlerde parapet / saçak eve göre)
        for (x, y) in bolge:
            rr = renk(blok[(x, y, k)])
            for i, (dx, dy) in enumerate(YON):
                if (x + dx, y + dy) not in kume:
                    koy(ad, x, y, z, i, rr)
            if kose_ad:
                for i in range(4):
                    (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
                    if (x + ax, y + ay) not in kume and (x + bx, y + by) not in kume:
                        koy(kose_ad, x, y, z, i, rr)

    if tarz == KAIDE:
        for (x, y) in bolge:
            koy("duz_cati", x, y, z, 0, r)
            for i, (dx, dy) in enumerate(YON):
                if (x + dx, y + dy) not in kume and not blok.get((x + dx, y + dy, k)) and not dolu(x + dx, y + dy, k + 1):
                    koy("korkuluk_demir", x, y, z, i, r)
        return
    if ct == CT_OTO:
        if len(bolge) == 1 and k >= 2:
            x, y = bolge[0]                                   # ince yüksek yığın: kule tepesi
            if tarz == TAS:
                koy("duz_cati", x, y, z, 0, r)
                for i in range(4):
                    koy("dama", x, y, z, i, r)
            else:
                koy("kule_kubbe" if karma(x, y, k, tohum) % 4 == 0 else "kule_sivri", x, y, z, 0, r)
            return
        if tarz == TAS:
            for (x, y) in bolge:
                koy("duz_cati", x, y, z, 0, r)
            kenar_parcasi("dama")
            return
        U = uslup(tarz)
        ct = U["cati"] if U else (CT_BESIK if tarz == FACHWERK else CT_KIRMA)
    if ct == CT_TERAS:
        for (x, y) in bolge:
            koy("duz_cati", x, y, z, 0, r)
        kenar_parcasi("korkuluk")
        Ut = uslup(tarz)
        modern = Ut is not None and Ut["ad"].startswith("modern")    # modern binada (modern, modern_cam, modern_villa … u100) baca yok, klima ünitesi var
        # u348 (B6): her düz çatıda bir çıkış: 3 kat ve üstünde merdiven / asansör kulesi, altında çatı kapağı; ışıklıklar
        cikis = min(bolge, key=lambda p: (karma(p[0], p[1], k, tohum + 29), p[0], p[1]))
        koy("cati_merdiven_kulesi" if z >= 3 * KAT - 0.01 else "cati_kapak", cikis[0], cikis[1], z, 0, r, kay=(-0.7, 0.55))
        for (x, y) in bolge:
            if karma(x, y, k, tohum + 21) % (3 if modern else 6) == 0 and (x, y) != cikis:
                koy("cati_klima" if modern else "baca_ince", x, y, z + 0.9, 0, r, kay=(0.5, 0.4))
            if karma(x, y, k, tohum + 23) % 4 == 1 and (x, y) != cikis:
                koy("cati_isiklik", x, y, z, 0, r, kay=(-0.6, -0.6))
        return
    if ct == CT_TESTERE:
        for (x, y) in bolge:
            koy("cati_testere", x, y, z, 0, r)
        kenar_parcasi("sacak")
        return

    # ---- eğimli çatı: yarım hücrelik kafeste "dışarıya uzaklık" (kırma / mansart: 8 komşu; beşik: mahyaya dik eksen)
    besik = ct in (CT_BESIK, CT_BASAMAK)
    eksen = 0 if gen >= der else 1               # mahya ekseni (0: X boyunca)
    Hh = CATI_H[ct]
    ic = set()
    for (x, y) in bolge:
        for i in range(3):
            for j in range(3):
                ic.add((2 * x + i, 2 * y + j))
    d = {}
    for (px, py) in ic:
        cx0, cx1, cy0, cy1 = (px - 1) // 2, px // 2, (py - 1) // 2, py // 2
        if besik:
            if eksen == 0:
                once = (cx0, cy0) in kume or (cx1, cy0) in kume
                sonra = (cx0, cy1) in kume or (cx1, cy1) in kume
            else:
                once = (cx0, cy0) in kume or (cx0, cy1) in kume
                sonra = (cx1, cy0) in kume or (cx1, cy1) in kume
            sinir = not (once and sonra)
        else:
            sinir = not ((cx0, cy0) in kume and (cx1, cy0) in kume and (cx0, cy1) in kume and (cx1, cy1) in kume)
        d[(px, py)] = 0 if sinir else None
    komsular = ([(0, 1), (0, -1)] if eksen == 0 else [(1, 0), (-1, 0)]) if besik else \
        [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    kuyruk = [p for p in ic if d[p] == 0]
    adim = 0
    while kuyruk:
        adim += 1
        yeni = []
        for (px, py) in kuyruk:
            for dx, dy in komsular:
                q = (px + dx, py + dy)
                if q in d and d[q] is None:
                    d[q] = adim
                    yeni.append(q)
        kuyruk = yeni
    ust_sinir = 2 if ct == CT_PARAPET else 4          # parapet arkası: iki kademeden sonra düz kurşun tepe (çapraz kırık çizgileri olmasın)
    for p in d:
        d[p] = min(d[p] or 0, ust_sinir)

    cm = "Pastel_Cati_" + r["C"].lstrip("#")
    for (x, y) in bolge:
        for i in range(2):
            for j in range(2):
                px, py = 2 * x + i, 2 * y + j
                h = [d[(px, py)], d[(px + 1, py)], d[(px + 1, py + 1)], d[(px, py + 1)]]
                h0 = min(h)
                desen = tuple(v - h0 for v in h)
                if desen not in CATI_DESEN:
                    k4 = [_kafes((px, py)), _kafes((px + 1, py)), _kafes((px + 1, py + 1)), _kafes((px, py + 1))]
                    p4 = [(k4[n][0], k4[n][1], z + Hh[h[n]]) for n in range(4)]
                    cokgenler.append(([p4[0], p4[1], p4[2]], cm, (0, 0, 1)))
                    cokgenler.append(([p4[0], p4[2], p4[3]], cm, (0, 0, 1)))
                    continue
                ad, don = CATI_DESEN[desen]
                zs = (Hh[h0 + 1] - Hh[h0]) if h0 < 4 else 1.0
                koy(ad, x, y, z + Hh[h0], don, r, zs=zs, kay=(-A + i * A, -A + j * A))
    # u348 (B4): mahya kapağı. Kafes kenarının iki ucu aynı yükseklikte ve kenarın iki yanındaki noktalar daha alçaksa o kenar mahyadır
    # (beşik ve kırma çatının tepe çizgisi); eskiden iki eğim karosu kapaksız birleşiyordu. AtolyeKurucu.cs: aynı kural.
    for (px, py) in sorted(d):
        hp = d[(px, py)]
        if hp <= 0:
            continue
        for ad, (ex, ey), (nx, ny) in (("cati_mahya_x", (1, 0), (0, 1)), ("cati_mahya_y", (0, 1), (1, 0))):
            q = (px + ex, py + ey)
            if d.get(q) != hp:
                continue
            yan = [(px + nx, py + ny), (px - nx, py - ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny)]
            if all(v in d and d[v] < hp for v in yan):
                koy(ad, px // 2, py // 2, z + Hh[hp], 0, r, kay=(-A + (px % 2) * A, -A + (py % 2) * A))
    if ct == CT_PARAPET:
        # Londra: saçak yerine parapet; ortak duvar hizalarında sıra baca; ön kenarda mansart pencereleri
        kenar_parcasi("parapet", "parapet_kose")
        a0, a1 = (min(xs), max(xs)) if eksen == 0 else (min(ys), max(ys))            # mahya ekseni boyunca
        c0, c1 = (min(ys), max(ys)) if eksen == 0 else (min(xs), max(xs))            # mahyaya dik
        cb = (c0 + c1) // 2
        kayma = ((c0 + c1) / 2.0 - cb) * HUCRE                                       # bölge çift sıra derinse baca mahya çizgisinde
        for a in range(a0, a1 + 1):
            hx, hy = (a, cb) if eksen == 0 else (cb, a)
            if (hx, hy) not in kume:
                continue
            ky = kayma if eksen == 0 else -kayma
            if (a - a0) % 2 == 0:
                koy("baca_sira", hx, hy, z, eksen, r, kay=(-A + 0.3, ky))
            if a == a1:
                koy("baca_sira", hx, hy, z, eksen, r, kay=(A - 0.3, ky))
        for (x, y) in bolge:
            if karma(x, y, k, tohum + 21) % 2 == 0 and (x, y - 1) not in kume and d[(2 * x + 1, 2 * y + 1)] >= 1 and not sade:
                koy("mansart_penceresi", x, y, z, 0, r, kay=(0.0, -A))
        return
    kenar_parcasi("sacak", "sacak_kose")
    # u358 (A2): yağmur oluğu. Saçak kenarı: kenar dış yüz (komşu dolu değil) ve kenarın üç kafes noktasında çatı yüksekliği 0
    # (alınlık kenarında orta nokta yüksek: oluk yok). Köşede iki saçak kenarı birleşiyorsa köşe parçası; oluk bitiyorsa (komşu
    # hücrede devam etmiyorsa) uç kapağı; köşede iniş borusu varsa (yerlesim()'deki kuralla aynı) oluktan boruya ağız.
    # AtolyeKurucu.Cati: aynı kural, aynı sıra.
    def kenar_noktasi(x, y, i, s):
        if i == 0: return (2 * x + s, 2 * y)
        if i == 1: return (2 * x + 2, 2 * y + s)
        if i == 2: return (2 * x + 2 - s, 2 * y + 2)
        return (2 * x, 2 * y + 2 - s)

    def sacak_kenari(x, y, i):
        if (x, y) not in kume or dolu(x + YON[i][0], y + YON[i][1], k):
            return False
        return all(d[kenar_noktasi(x, y, i, s)] == 0 for s in range(3))

    def boru_u(x, y, i):
        """(x, y) hücresinin i köşesinde (k katında) iniş borusu varsa borunun i yüzündeki u'su, yoksa None."""
        (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
        if dolu(x + ax, y + ay, k) or dolu(x + bx, y + by, k):
            return None
        tz = blok[(x, y, k)]["tarz"]
        if sade and tz == APARTMAN:
            return None
        U = uslup(tz)
        if U:
            return 0.42 if not U["ad"].startswith("modern") and karma(x, y, i, tohum + 73) % 3 == 0 else None
        if tz in (TAS, KAIDE) or (tz == FACHWERK and k > 0):
            return None
        return 0.6 if karma(x, y, i, tohum + 71) % 4 == 0 else None

    def ic_bas(x, y, i):
        """u361: i yüzünün u = 0 ucu (i köşesi) iç köşede: köşenin ötesindeki komşu dolu, çapraz hücrenin (i+1) yüzü saçak kenarı."""
        (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
        return dolu(x + ax, y + ay, k) and sacak_kenari(x + ax + bx, y + ay + by, (i + 1) % 4)

    def ic_son(x, y, i):
        """u361: i yüzünün u = HUCRE ucu ((i+1) köşesi) iç köşede: ötesindeki komşu dolu, çapraz hücrenin (i+3) yüzü saçak kenarı."""
        (ax, ay), (bx, by) = YON[(i + 1) % 4], YON[i]
        return dolu(x + ax, y + ay, k) and sacak_kenari(x + ax + bx, y + ay + by, (i + 3) % 4)

    for (x, y) in bolge:
        rr = renk(blok[(x, y, k)])
        sk = [sacak_kenari(x, y, i) for i in range(4)]
        for i in range(4):
            if sk[i]:
                ib = ic_bas(x, y, i)
                koy(oluk_parca(ib, ic_son(x, y, i)), x, y, z, i, rr)
                if ib:
                    koy("oluk_ic_kose", x, y, z, i, rr)        # u361: iç köşe parçası (u = 0 ucu iç köşede olan yüz koyar)
        for i in range(4):
            a = (i + 3) % 4
            (ax, ay), (bx, by) = YON[a], YON[i]
            if sk[a] and sk[i]:
                koy("oluk_kose", x, y, z, i, rr)
            elif sk[i] and not sacak_kenari(x + ax, y + ay, i) and not ic_bas(x, y, i):
                koy("oluk_son", x, y, z, i, rr)
            elif sk[a] and not sacak_kenari(x + bx, y + by, a) and not ic_son(x, y, a):
                koy("oluk_son", x, y, z, a, rr, kay=(HUCRE, 0.0))
            bu = boru_u(x, y, i)
            if bu is not None:
                if sk[i]:
                    koy("oluk_agiz", x, y, z, i, rr, kay=(bu, 0.0))
                elif sk[a]:
                    koy("oluk_agiz_kose" if bu < 0.5 else "oluk_agiz_kose_b", x, y, z, i, rr)
    # alınlıklar: bölgenin dış kenarında çatı sıfırdan yüksekse dik duvar (basamaklı tarzda çatıyı aşan kalın basamaklar)
    am = "Pastel_Siva_f6f0e2" if tarz == FACHWERK else "Pastel_Duvar_" + r["D"].lstrip("#")
    for (x, y) in bolge:
        for i, (dx, dy) in enumerate(YON):
            if (x + dx, y + dy) in kume:
                continue
            for s in range(2):
                if i == 0: a, b_ = (2 * x + s, 2 * y), (2 * x + s + 1, 2 * y)
                elif i == 1: a, b_ = (2 * x + 2, 2 * y + s), (2 * x + 2, 2 * y + s + 1)
                elif i == 2: a, b_ = (2 * x + 2 - s, 2 * y + 2), (2 * x + 1 - s, 2 * y + 2)
                else: a, b_ = (2 * x, 2 * y + 2 - s), (2 * x, 2 * y + 1 - s)
                ha, hb = Hh[d[a]], Hh[d[b_]]
                if ha <= 0 and hb <= 0:
                    continue
                pa, pb = _kafes(a), _kafes(b_)
                if ct == CT_BASAMAK:
                    ust = max(ha, hb) + 0.45
                    x0, x1 = min(pa[0], pb[0]), max(pa[0], pb[0])
                    y0, y1 = min(pa[1], pb[1]), max(pa[1], pb[1])
                    # duvar dış yüzden 2 cm dışarı, 28 cm içeri
                    if dx: x0, x1 = (pa[0] - 0.28, pa[0] + 0.02) if dx > 0 else (pa[0] - 0.02, pa[0] + 0.28)
                    else: y0, y1 = (pa[1] - 0.28, pa[1] + 0.02) if dy > 0 else (pa[1] - 0.02, pa[1] + 0.28)
                    kutular.append((x0, x1, y0, y1, z, z + ust, am))
                    kutular.append((x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z + ust, z + ust + 0.09, SILME))
                else:
                    cokgenler.append(([(pa[0], pa[1], z), (pb[0], pb[1], z), (pb[0], pb[1], z + hb), (pa[0], pa[1], z + ha)], am, (dx, dy, 0)))
                    # kenar saçağı (u63): eğik üst kenar boyunca çatı 22 cm taşar, altında beyaz saçak tahtası (C#: AtolyeKurucu)
                    def _p(q, h, o, dz):
                        return (q[0] + dx * o, q[1] + dy * o, z + h + 0.05 + dz)
                    cokgenler.append(([_p(pa, ha, -0.06, 0), _p(pb, hb, -0.06, 0), _p(pb, hb, 0.22, 0), _p(pa, ha, 0.22, 0)], cm, (0, 0, 1)))
                    cokgenler.append(([_p(pa, ha, 0.22, 0), _p(pb, hb, 0.22, 0), _p(pb, hb, 0.22, -0.16), _p(pa, ha, 0.22, -0.16)], SILME, (dx, dy, 0)))
                    cokgenler.append(([_p(pa, ha, 0.22, -0.16), _p(pb, hb, 0.22, -0.16), _p(pb, hb, 0, -0.16), _p(pa, ha, 0, -0.16)], SILME, (0, 0, -1)))
    # baca ve çatı penceresi (tohumlu)
    for (x, y) in bolge:
        hh = karma(x, y, k, tohum + 21) % 7
        orta = d[(2 * x + 1, 2 * y + 1)]
        if hh == 0:
            koy("baca", x, y, z + Hh[orta], 0, r, kay=(0.35, 0.2))
        elif hh == 1 and ct in (CT_KIRMA, CT_MANSART) and (x, y - 1) not in kume and orta >= 1 and not sade:
            koy("cati_penceresi", x, y, z, 0, r, kay=(0.0, -A))


def _renkli(ad, r, cam=0):
    """Rol adını gerçek renge çevirir: "Pastel_Duvar_@D" → "Pastel_Duvar_bcd9ea". Pencere camları üç ışık grubuna dağılır
    (Pastel_Cam_, Pastel_Cam2_, Pastel_Cam3_: GeceIsiklari her grubu ayrı saatte yakar / söndürür)."""
    if cam and ad.startswith("Pastel_Cam_"):
        yeni = "Pastel_Cam%d_%s" % (cam + 1, ad[11:])
        HEX[yeni] = HEX[ad]
        return yeni
    i = ad.find("_@")
    if i < 0:
        return ad
    hexv = r[ad[i + 2:]]
    yeni = ad[:i + 1] + hexv.lstrip("#")
    HEX[yeni] = hexv
    return yeni


EN_KISA = 0.13        # bundan kısa kenar çizilmez (yakın görünüm). C#: AtolyeKurucu.EnKisa
# v6: çizgiler inceldi. 1,35 m ve uzun kenarlar (bina köşesi, saçak, mahya, kat çizgisi) × 1,0; ayrıntı kenarları × 0,45.
# "Pastel_Iz_" malzemeli yüzeyler (tuğla / arduvaz sırası izi, cam kayıtları, korkuluk çubukları) hiç kontur almaz.
KALIN_BOY, KALIN, INCE = 1.35, 1.0, 0.45      # C#: AtolyeKurucu aynı sabitler


def kenarlar(g, en_kisa=EN_KISA):
    """Kalem çizgileri: sert kenarlar (iki yüz arası > 25°) ve açık kenarlar. Aynı düzlemde yan yana gelen parçaların
    ek yerleri (panel – panel) çizilmez. Dönen: (p0, p1, "#rrggbb") listesi. C# karşılığı: AtolyeKurucu.Kenarlar."""
    kayit = {}
    for f, mi in zip(g.f, g.fm):
        mat = g.mats[mi]
        if "_Kabuk_" in mat or "_Yazi_" in mat or "_Iz_" in mat:
            continue
        pts = [g.v[i] for i in f]
        n = B.norm(B.newell(pts))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            ka = (round(a[0] * 200), round(a[1] * 200), round(a[2] * 200))
            kb = (round(b[0] * 200), round(b[1] * 200), round(b[2] * 200))
            if ka == kb:
                continue
            ic = B.cross(n, B.norm(B.sub(b, a)))            # yüzün içine doğru (kenara dik, yüz düzleminde)
            kayit.setdefault((ka, kb) if ka < kb else (kb, ka), []).append((n, ic, mat, a, b))
    cikti = []
    for L in kayit.values():
        a, b = L[0][3], L[0][4]
        if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 < en_kisa * en_kisa:
            continue
        ciz = len(L) == 1
        if not ciz:
            dikis = keskin = False
            for i in range(len(L)):
                for j in range(i + 1, len(L)):
                    dn = B.dot(L[i][0], L[j][0])
                    if dn > 0.985 and B.dot(L[i][1], L[j][1]) < -0.5:
                        dikis = True
                    if dn < 0.906:
                        keskin = True
            ciz = keskin and not dikis
        if ciz:
            # kademeli kalınlık: büyük kenarlar (bina köşesi, saçak, kat çizgisi) kalın, ayrıntı kenarları ince
            boy2 = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
            cikti.append((a, b, cizgi_rengi(HEX[L[0][2]]), KALIN if boy2 >= KALIN_BOY * KALIN_BOY else INCE))
    return cikti


def _mevsim_atla(mat, r):
    """Önizlemede oyundaki _PastelKis davranışının taslağı: kışın (yaprak rengi KIS_RENGI) yaprak döken yapraklar
    ("_Dok_") çizilmez; dallardaki kar ("_DalKar_") yalnız kışın çizilir. Unity'de bunu gölgelendirici yapar (mesh aynı)."""
    kis = r.get("kis", False)
    return ("_Dok_" in mat and kis) or ("_DalKar_" in mat and not kis)


def _normal_tasi(g, normaller, aci=0.0, don=0):
    """Eklenecek yüzün köşe normallerini (parça ekseninde) hedef geometriye taşır: g.yuz'dan HEMEN ÖNCE çağrılır."""
    vn = getattr(g, "vn", None)
    if vn is None:
        vn = g.vn = []
    while len(vn) < len(g.v):
        vn.append(None)
    ca, sa = math.cos(aci), math.sin(aci)
    for n in normaller:
        if n is not None:
            nx, ny = n[0], n[1]
            if aci:
                nx, ny = nx * ca - ny * sa, nx * sa + ny * ca
            for _ in range(don % 4):
                nx, ny = -ny, nx
            n = (nx, ny, n[2])
        vn.append(n)


def kanat_orani(cx, cy, z, don, no, oran):
    """Bir pencerenin açıklığı (0–1): açık pencere oranı "oran" iken. Yerleşime ve pencere no'suna bağlı sabit rastgelelik
    (C#: AtolyeKurucu.Topla aynı sayıyı köşeye yazar, gölgelendirici oranla karşılaştırır)."""
    h = (karma(int(round(cx * 10)), int(round(cy * 10)), int(round(z * 10)) + don * 7919, 97 + int(round(no))) & 1023) / 1024.0
    return min(1.0, max(0.0, (oran - h) * 6.0))


def bina(t, hafif=False, gizle=GIZLI_GRUP, acik=None):
    """Tasarımdan tek geometri (metre, arsa ortalı, ön −Y, zemin z = 0). g.cizgiler: kalem çizgileri.
    gizle: atlanacak gruplar (varsayılan: iç mekân ve kepenk; iç görünüm için ör. ("Cati", "Duvar_On", "Kepenk", "Poset")).
    acik: (kapı açıklığı, açık pencere oranı): önizlemede kanatlar açık çizilir (u101; oyunda gölgelendirici açar)."""
    yerler, cokgenler, kutular = yerlesim(t)
    if hafif:
        gizle = GIZLI_GRUP
    cokgenler = [c for c in cokgenler if c[3] not in gizle]
    kutular = [c[:7] for c in kutular if c[7] not in gizle]
    g = G(t.get("ad", "bina") + ("_Hafif" if hafif else ""))
    for ad, cx, cy, z, don, zs, kay, r, olcek, aci, ygrup, cam in yerler:
        if ygrup in gizle:
            continue
        grup = PARCA_BILGI[ad][0]
        if hafif:
            if grup in ("ayrinti", "harf", "simge") or (grup == "cevre" and kucuk(ad)):
                if ad not in ("tas_merdiven", "baca"):
                    continue
            pg = hafif_parca(ad)
        else:
            pg = parca_g(ad)
            if acik and getattr(pg, "kanat", None):
                pg = kanat_ac(pg, acik[0], lambda no: kanat_orani(cx, cy, z, don, no, acik[1]))
        karo = ad in CATI_KAROLARI
        ca, sa = math.cos(aci), math.sin(aci)
        pvn = getattr(pg, "vn", None)
        for f, mi in zip(pg.f, pg.fm):
            if _mevsim_atla(pg.mats[mi], r):
                continue
            if pvn:
                _normal_tasi(g, [pvn[i] for i in f], aci, don)
            pts = []
            for i in f:
                px, py, pz = pg.v[i]
                px, py, pz = px * olcek, py * olcek, pz * olcek
                if aci:
                    px, py = px * ca - py * sa, px * sa + py * ca
                if karo:
                    px, py = px - A / 2, py - A / 2
                    for _ in range(don):
                        px, py = -py, px
                    px, py = px + A / 2 + kay[0], py + A / 2 + kay[1]
                else:
                    px, py = px + kay[0], py + kay[1]
                    for _ in range(don):
                        px, py = -py, px
                pts.append((cx + px, cy + py, z + pz * zs))
            g.yuz(pts, _renkli(pg.mats[mi], r, cam))
        g.sid += 1
    for pts, mat, n, _ in cokgenler:
        if mat not in HEX:
            HEX[mat] = "#" + mat.rsplit("_", 1)[1]
        nn = B.newell(pts)
        if nn[0] * n[0] + nn[1] * n[1] + nn[2] * n[2] < 0:
            pts = pts[::-1]
        g.yuz(pts, mat)
        g.sid += 1
    for x0, x1, y0, y1, z0, z1, mat in kutular:
        if mat not in HEX:
            HEX[mat] = "#" + mat.rsplit("_", 1)[1]
        kutu(g, x0, x1, y0, y1, z0, z1, mat, atla=())
    g.cizgiler = kenarlar(g, 0.9 if hafif else EN_KISA)
    return g


# ================================== ÖRNEK TASARIMLAR ==================================

def _yigin(x, y, kat, tarz, renk, cati, k0=0, ct=0):
    return [dict(x=x, y=y, k=k0 + k, tarz=tarz, renk=renk, cati=cati, ct=ct) for k in range(kat)]


def _blok(x0, x1, y0, y1, kat, tarz=APARTMAN, renk=0, cati=0, ct=0, k0=0):
    b = []
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            b += _yigin(x, y, kat, tarz, renk, cati, k0, ct)
    return b


def _sus(ad, x, y, aci=0.0, olcek=1.0, renk=0):
    return dict(ad=ad, x=x, y=y, aci=aci, olcek=olcek, renk=renk)


def _o(ad, tur, bloklar, tohum=1, tente=0, tabela="", susler=(), bolge=None):
    return dict(ad=ad, bolge=bolge or TUR[tur]["bolge"], tohum=tohum, dukkan=False, tur=tur, tabela=tabela, tente=tente,
                bloklar=bloklar, susler=list(susler))


def _th(n, hedef, bas=1):
    """Kapının ön sıradaki n aday hücreden hedef sıradakine (soldan, 0'dan) denk geldiği ilk tohum (bas ve sonrası).
    Kapı seçimi yerlesim()'deki karma ile aynı; bulunan tohum tasarıma yazılır (Unity'de ayrıca hesap yok)."""
    t = bas
    while karma(t, n, 3, 1) % n != hedef:
        t += 1
    return t


def ornekler():
    """53 örnek tasarım: Londra mimarisi (v6). Adlar, türler ve tabela adları v4 ile aynı; bloklar Londra üsluplarında."""
    P = CT_PARAPET
    o = []
    # ---- ilk sekiz (konut ve karışık)
    # Notting Hill: üç pastel boyalı sıra ev, altta çay salonu
    o.append(_o("pastel_kuleler", "dukkan", _blok(1, 1, 1, 2, 3, APARTMAN, 1, 6, P) + _blok(2, 2, 1, 2, 3, APARTMAN, 0, 6, P) + _blok(3, 3, 1, 2, 3, APARTMAN, 3, 6, P),
                _th(3, 1, 3), 9, "TEA ROOM", bolge="eski"))
    # banliyö: altı tuğla, üstü yarı ahşap (Tudor taklidi) ev
    o.append(_o("fachwerk_ev", "konut", _blok(1, 3, 1, 2, 1, VICTORIAN, 12, 8) + _blok(1, 3, 1, 2, 1, FACHWERK, 3, 8, k0=1), _th(3, 1, 5)))
    # işçi kulübesi: iki katlı küçük tuğla ev, ön bahçe
    o.append(_o("kucuk_ev", "konut", _blok(1, 2, 1, 2, 2, VICTORIAN, 10, 6, CT_BESIK), _th(2, 0, 2), bolge="ev",
                susler=[_sus("agac_meyve_1", 4.2, -1.5), _sus("cit_bitki", 4.2, -5.9), _sus("cali_2", 3.6, 3.5)]))
    # mews girişi: iki yanda mews evleri, ortada kemerli geçit
    b = []
    for y in (1, 2):
        b += _yigin(0, y, 2, MEWS, 1, 6, 0, P) + _yigin(1, y, 2, MEWS, 4, 6, 0, P) + _yigin(3, y, 2, MEWS, 0, 6, 0, P) + _yigin(4, y, 2, MEWS, 3, 6, 0, P)
        b += _yigin(2, y, 1, MEWS, 6, 6, k0=1, ct=P)
    o.append(_o("kemerli_gecit", "konut", b, _th(4, 1, 7)))
    # Belgravia: beyaz sıva teras, sütunlu portikolar, sürekli balkon
    o.append(_o("kaideli_ev", "konut", _blok(0, 4, 1, 2, 4, SIVA_TERAS, 14, 6, P), _th(5, 0, 11)))
    # Victorian gotik kuleli ev
    o.append(_o("tas_kule", "konut", _yigin(1, 2, 5, GOTIK, 12, 6) + _blok(2, 3, 2, 3, 2, GOTIK, 12, 6, CT_BESIK), _th(1, 0, 13)))
    o.append(_o("kose_apartmani", "dukkan", _blok(0, 3, 1, 2, 3, GEORGIAN, 10, 6, P) + _blok(0, 1, 3, 4, 3, GEORGIAN, 10, 6, P), _th(4, 1, 17), 6, "CORNER CAFE", bolge="karma"))
    # dar, yüksek kırmızı tuğla "mansion block", iki yanında tek katlı büfe kanatları
    o.append(_o("ince_kule", "dukkan", _blok(2, 2, 1, 2, 3, VICTORIAN, 12, 6, CT_BESIK) + _yigin(3, 1, 1, VICTORIAN, 12, 6, 0, CT_TERAS) + _yigin(1, 1, 1, VICTORIAN, 12, 6, 0, CT_TERAS),
                _th(3, 1, 19), 8, "KIOSK", bolge="kule"))
    # ---- dükkân ve restoranlar (altta Victoria tarzı dükkân cephesi, üstte Londra evi)
    o.append(_o("burger_queen", "burger", _blok(1, 3, 1, 2, 3, GEORGIAN, 10, 6, P), _th(3, 1, 21), 0))
    o.append(_o("mcdanolds", "mcdanolds", _blok(0, 3, 1, 2, 2, VICTORIAN, 12, 6, P) + _yigin(4, 1, 3, VICTORIAN, 12, 6), _th(5, 1, 22), 3))
    o.append(_o("kfg", "kfg", _blok(1, 3, 1, 2, 2, SIVA_TERAS, 14, 6, P), _th(3, 1, 23), 0))
    o.append(_o("pizza_hat", "pizza", _blok(1, 2, 1, 2, 3, GEORGIAN, 11, 6, P), _th(2, 0, 24), 7))
    o.append(_o("kebab_king", "doner", _blok(1, 3, 1, 2, 2, VICTORIAN, 13, 6, CT_KIRMA), _th(3, 1, 25), 3))
    o.append(_o("nonstop_gyros", "gyros", _blok(1, 2, 1, 2, 2, APARTMAN, 0, 6, P), _th(2, 1, 26), 8))
    o.append(_o("sushi_samurai", "sushi", _blok(1, 3, 1, 2, 2, SIVA_TERAS, 14, 6, P), _th(3, 1, 27), 9))
    o.append(_o("starbocks", "kafe", _blok(0, 3, 1, 2, 2, GEORGIAN, 11, 6, P) + _blok(3, 3, 3, 3, 2, GEORGIAN, 11, 6, P), _th(4, 1, 28), 6,
                susler=[_sus("agac_cinar_2", -5.4, 4.5), _sus("bollard", 5.9, -5.6), _sus("sokak_lambasi", 5.8, -6.4)]))
    o.append(_o("fish_ships", "balik", _blok(1, 3, 1, 2, 2, VICTORIAN, 12, 6, CT_BESIK), _th(3, 1, 29), 8))
    o.append(_o("snack_bar", "bufe", _blok(2, 3, 1, 1, 1, VICTORIAN, 10, 6, CT_TERAS), _th(2, 0, 30), 3))
    o.append(_o("villa_gourmet", "bistro", _blok(1, 3, 1, 2, 3, SIVA_TERAS, 14, 6, P), _th(3, 1, 31), 7))
    o.append(_o("old_pub", "pub", _blok(1, 3, 1, 2, 2, VICTORIAN, 13, 6, CT_KIRMA), _th(3, 1, 32),
                susler=[_sus("cikma_tabela", -3.75, -4.2)]))   # u354 (E2): köşede çıkma tabela
    o.append(_o("bakery", "firin", _blok(1, 2, 1, 2, 2, APARTMAN, 5, 6, P), _th(2, 0, 33), 9))
    o.append(_o("butcher", "kasap", _blok(2, 3, 1, 2, 2, VICTORIAN, 12, 6, CT_BESIK), _th(2, 1, 34), 0))
    o.append(_o("flowers", "cicekci", _blok(1, 2, 1, 2, 2, APARTMAN, 1, 6, P), _th(2, 0, 35), 6))
    o.append(_o("books", "kitapci", _blok(1, 2, 1, 2, 3, VICTORIAN, 13, 6, CT_BESIK), _th(2, 1, 36), 8))
    o.append(_o("pharmacy", "eczane", _blok(1, 3, 1, 2, 2, GEORGIAN, 11, 6, P), _th(3, 1, 37)))
    o.append(_o("corner_store_247", "bakkal24", _blok(1, 3, 1, 2, 2, VICTORIAN, 10, 6, CT_KIRMA), _th(3, 1, 38), 6))
    o.append(_o("mini_mart", "minimart", _blok(1, 2, 1, 2, 2, APARTMAN, 4, 6, P), _th(2, 0, 39), 3))
    # ---- marketler
    o.append(_o("sparx_express", "market", _blok(0, 3, 1, 3, 1, VICTORIAN, 10, 6, CT_TERAS), _th(4, 1, 40)))
    # u350 (T6): müstakil ticari yapılar (arsada tek başına, otopark / yol Sahne Atölyesi'nde)
    MOD = USLUP_TABAN + [u["ad"] for u in USLUPLAR].index("modern")
    o.append(_o("go_fuel", "benzinlik", _blok(1, 3, 3, 4, 1, MOD, 10, 6, CT_TERAS), _th(3, 1, 60),
                susler=[_sus("akaryakit_kanopi", 0.0, -2.6), _sus("akaryakit_pompa", -1.9, -2.6), _sus("akaryakit_pompa", 1.9, -2.6)]))
    o.append(_o("mcdanolds_drive", "mcdanolds", _blok(0, 3, 1, 3, 1, MOD, 10, 6, CT_TERAS), _th(4, 1, 70), 3,
                susler=[_sus("drive_thru_penceresi", 2.8, 2.8, 90.0)]))       # doğu duvarı, arka hücre
    o.append(_o("burger_queen_drive", "burger", _blok(1, 4, 1, 3, 1, MOD, 10, 6, CT_TERAS), _th(4, 2, 80), 0,
                susler=[_sus("drive_thru_penceresi", -2.8, 2.8, -90.0)]))     # batı duvarı, arka hücre
    o.append(_o("starbocks_tek", "kafe", _blok(1, 3, 1, 2, 1, MOD, 10, 6, CT_TERAS), _th(3, 1, 90), 1))
    # u358 (D6): perakende parkı birimi (yapı market kutusu: 5 × 3 hücre, iki kat boyu, ortada boydan cam giriş, üstte marka bandı)
    # ve kiosk (tek hücre, servis kapağı, piramit çatı; tohum: çatıda baca çıkmasın)
    o.append(_o("retail_park", "perakende", _blok(0, 4, 1, 3, 2, MOD, 10, 6, CT_TERAS), _th(5, 2, 92)))
    o.append(_o("park_kiosk", "kiosk", _yigin(2, 2, 1, APARTMAN, 10, 6), next(t for t in range(94, 200) if karma(2, 2, 0, t + 21) % 7 > 1)))
    o.append(_o("intersparx", "supermarket", _blok(0, 4, 1, 3, 1, VICTORIAN, 12, 6, CT_TERAS) + _blok(1, 3, 2, 3, 1, VICTORIAN, 12, 6, CT_TERAS, k0=1), _th(5, 2, 41)))
    o.append(_o("market_24", "market24", _blok(1, 3, 1, 2, 2, GEORGIAN, 10, 6, P), _th(3, 1, 42)))
    o.append(_o("biosparx", "bio", _blok(1, 3, 1, 2, 2, APARTMAN, 4, 6, P), _th(3, 1, 43), 5))
    # ---- kamu
    o.append(_o("town_hall", "belediye", _blok(0, 4, 1, 2, 3, PORTLAND_T, 15, 6, P), _th(5, 2, 44)))
    o.append(_o("hospital", "hastane", _blok(0, 4, 1, 3, 3, VICTORIAN, 12, 6, CT_KIRMA), _th(5, 2, 45)))
    o.append(_o("fire_station", "itfaiye", _blok(0, 3, 1, 2, 2, VICTORIAN, 13, 6, CT_BESIK) + _yigin(4, 2, 4, VICTORIAN, 13, 6), _th(4, 3, 46)))
    o.append(_o("police", "polis", _blok(1, 3, 1, 2, 2, VICTORIAN, 12, 6, P), _th(3, 1, 47)))
    o.append(_o("post_office", "postane", _blok(1, 3, 1, 2, 2, PORTLAND_T, 15, 6, P), _th(3, 1, 48), 7))
    o.append(_o("school", "okul", _blok(0, 4, 1, 2, 2, GOTIK, 12, 6, CT_BESIK), _th(5, 2, 49),
                susler=[_sus("agac_cinar_1", -5.2, 4.6), _sus("agac_cinar_3", 5.0, 4.8), _sus("bank", 0, 3.6, 180)]))
    o.append(_o("library", "kutuphane", _blok(0, 4, 1, 2, 2, GOTIK, 13, 6, CT_BESIK) + _blok(1, 3, 3, 3, 2, GOTIK, 13, 6, CT_BESIK), _th(5, 2, 50)))
    # ---- sanayi (tuğla depo ve atölyeler)
    o.append(_o("depot", "depo", _blok(0, 4, 1, 3, 1, DEPO, 16, 6, CT_BESIK), _th(5, 2, 51)))
    o.append(_o("garage", "garaj", _blok(1, 3, 1, 2, 1, DEPO, 10, 6, CT_TERAS), _th(3, 2, 52)))
    o.append(_o("factory", "fabrika", _blok(0, 4, 1, 3, 2, DEPO, 16, 9, CT_TESTERE), _th(5, 2, 53)))
    o.append(_o("greenhouse", "sera", _blok(1, 3, 1, 3, 1, APARTMAN, 6, 7, CT_BESIK), _th(3, 1, 54),
                susler=[_sus("sebze_bahcesi", -5.4, 0, 90), _sus("kasalar", 5.3, -3)]))
    # ---- simge yapılar (14 m arsaya sığan boyda)
    o.append(_o("central_station", "gar", _blok(0, 4, 1, 2, 2, GOTIK, 12, 6, CT_BESIK) + _yigin(2, 1, 2, GOTIK, 12, 6, k0=2), _th(5, 2, 55)))
    o.append(_o("grand_hotel", "otel", _blok(1, 3, 1, 2, 5, SIVA_TERAS, 14, 6, P), _th(3, 1, 56), 7, bolge="kule"))
    o.append(_o("department_store", "avm", _blok(0, 4, 1, 3, 3, PORTLAND_T, 15, 6, P), _th(5, 2, 57), 6))
    o.append(_o("market_hall", "pazar", _blok(0, 4, 1, 3, 2, VICTORIAN, 12, 7, CT_BESIK), _th(5, 2, 58)))   # u353 (C1b): 1 → 2 kat (3 m gövde dev çatının altında, kapı cüce kalıyordu)
    o.append(_o("opera", "opera", _blok(0, 4, 1, 3, 2, PORTLAND_T, 15, 6, P) + _blok(1, 3, 2, 3, 1, PORTLAND_T, 15, 9, P, k0=2), _th(5, 2, 59)))
    # ---- konut çeşitleri
    # Georgian sıra evler: stock tuğla, sıva zemin, parapet arkasında mansart, üç renkli kapı
    o.append(_o("terrace_houses", "sira_evi", _blok(0, 1, 1, 2, 3, GEORGIAN, 10, 6, P) + _blok(2, 3, 1, 2, 3, GEORGIAN, 11, 6, P) + _blok(4, 4, 1, 2, 3, GEORGIAN, 10, 7, P), _th(5, 0, 60)))
    # müstakil sıva villa
    o.append(_o("villa", "villa", _blok(1, 3, 1, 3, 2, SIVA_TERAS, 14, 6, CT_KIRMA), _th(3, 1, 61),
                susler=[_sus("agac_cinar_1", -5.3, 4.5), _sus("cit_bitki", -5.6, -5.6), _sus("cit_bitki", 5.6, -5.6), _sus("cicek_tarhi", -5.4, -2.0, 90), _sus("cesme", 5.2, 4.6, 0, 0.6)]))
    # "Pont Street Dutch": kırmızı tuğla, basamaklı Hollanda alınlığı
    o.append(_o("dutch_gable", "konut", _blok(2, 2, 1, 2, 4, VICTORIAN, 12, 6, CT_BASAMAK) + _blok(3, 3, 1, 2, 2, VICTORIAN, 13, 6, CT_BASAMAK), _th(2, 0, 62)))
    # ---- süslenmiş arsalar
    # Victorian ikiz ev (semi-detached): cumbalı, kırmızımsı kiremit, ön bahçe
    o.append(_o("bahceli_ev", "konut", _blok(1, 4, 2, 3, 2, VICTORIAN, 12, 8, CT_KIRMA), _th(4, 1, 63), bolge="ev", susler=[
        _sus("cit_bitki", -5.6, -5.4), _sus("agac_meyve_2", -5.6, 2.2), _sus("agac_cinar_2", -4.9, 5.4, 0, 0.8),
        _sus("cali_3", 0.2, -5.6), _sus("cicek_obegi", -1.2, -5.2), _sus("cicek_obegi", 4.4, -5.4, 40, 1.0, 1), _sus("bank", -5.6, -2.0, 90)]))
    o.append(_o("kafe_onu", "kafe", _blok(1, 3, 2, 3, 2, APARTMAN, 1, 6, P), _th(3, 1, 64), 9, "CAFE ROSE", susler=[
        _sus("masa", -3.2, -4.2, 20), _sus("masa", 3.3, -4.4, -15), _sus("masa", -5.3, -1.8, 80), _sus("saksi", -1.3, -5.9), _sus("saksi", 1.3, -5.9),
        _sus("agac_cinar_3", 5.6, -1.2, 0, 0.8), _sus("sokak_lambasi", -6.2, -6.2), _sus("cop_kutusu", 6.2, -6.2), _sus("bisiklet_park", 5.6, 2.2, 90)]))
    # bahçe meydanının köşesi: demir korkuluk, çınarlar, yeşil banklar, telefon kulübesi, posta kutusu
    o.append(_o("park_kosesi", "konut", [], 65, bolge="eski", susler=[
        _sus("cesme", 0, 0.6), _sus("bank", -3.2, 0.6, 90), _sus("bank", 3.2, 0.6, -90), _sus("bank", 0, 3.8, 180), _sus("agac_cinar_1", -4.6, 4.4),
        _sus("agac_cinar_2", 4.7, 4.2), _sus("agac_cinar_3", -4.9, -2.2, 0, 0.9), _sus("cali_1", 4.6, -2.6), _sus("cali_2", 2.4, 5.6), _sus("cicek_tarhi", 0, -2.6),
        _sus("sokak_lambasi", -6.3, -6.3), _sus("telefon_kulubesi", 5.4, -6.2), _sus("posta_kutusu", 3.9, -6.3), _sus("bollard", -4.6, -6.5), _sus("bollard", -3.0, -6.5),
        _sus("demir_korkuluk", -5.6, -5.4), _sus("demir_korkuluk", -2.8, -5.4), _sus("demir_kapi", 0.0, -5.4), _sus("demir_korkuluk", 2.8, -5.4), _sus("demir_korkuluk", 5.6, -5.4)]
        + [_sus("cicek_obegi" if i % 2 else "ot_obegi", -1.8 + (i * 37 % 40) / 10.0, 1.6 + (i * 53 % 30) / 10.0, i * 40, 1.0, i) for i in range(6)]))
    # ---- v10: eski modeli kalan dükkânların atölye binaları (şehir yalnız atölye modelleriyle)
    o.append(_o("corner_shop", "bakkal", _blok(1, 3, 0, 2, 2, VICTORIAN, 12, 6, CT_KIRMA), _th(3, 1, 70), 0, "CORNER SHOP", bolge="karma",
                susler=[_sus("kasalar", -3.6, -5.4), _sus("cicek_kovalari", 3.8, -5.5), _sus("posta_kutusu", 5.8, -6.0)]))
    o.append(_o("corner_shop_2", "bakkal", _blok(0, 2, 0, 2, 3, GEORGIAN, 10, 6, P) + _blok(3, 3, 0, 1, 2, GEORGIAN, 10, 6, P), _th(3, 2, 71), 6, "CORNER SHOP", bolge="eski"))
    o.append(_o("day_night", "gece_market", _blok(1, 3, 0, 2, 3, APARTMAN, 8, 7, CT_PARAPET), _th(3, 1, 72), 8, "DAY & NIGHT", bolge="karma"))
    o.append(_o("harbour_24", "liman24", _blok(1, 3, 0, 2, 2, MEWS, 4, 6, P), _th(3, 0, 73), 2, "HARBOUR 24", bolge="karma",
                susler=[_sus("fici", -3.4, -5.6), _sus("kasalar", 3.6, -5.6)]))
    o.append(_o("village_store", "koy_bakkal", _blok(1, 3, 1, 2, 1, FACHWERK, 3, 0, CT_BESIK) + _blok(1, 3, 1, 2, 1, FACHWERK, 3, 0, CT_BESIK, k0=1), _th(3, 1, 74), 5,
                "VILLAGE STORE", bolge="ev", susler=[_sus("arsa_cim", hx, hy) for hx in (-5.6, -2.8, 0, 2.8, 5.6) for hy in (-5.6, 2.8, 5.6)]
                + [_sus("kasalar", -3.0, -5.0), _sus("saman_balyasi", 5.4, 4.6), _sus("agac_meyve_1", -5.2, 4.4)]))
    o += _ornekler_u100()
    o += _ornekler_u106()
    return o


def _ornekler_u100():
    """u100: bölge mantığı. Merkez sık ve yüksek (AVM, iş kuleleri, apartman blokları), dışa doğru müstakil evler, en dışta
    ücra kır evleri; kuzeybatıda zengin villa muhiti. Hepsi öneki "Bolge" olan türlerle (kosk, villa_modern, kir_evi,
    apartman, galeri, ofis): prefab adı Bolge_<bölge>_atolye_<ad>, City3D bölge havuzuna girer (villa, ucra, avm, kule,
    karma, eski). Tohumlar 101 ve üstü (eski örneklerle çakışmaz)."""
    P = CT_PARAPET
    o = []

    def hm(x, y):
        return ((x - 2) * HUCRE, (y - 2) * HUCRE)

    def arsa(b, ad="arsa_cim", ozel=None):
        """Boş hücrelere arsa zemini (ozel: {(x, y): parça ya da None})."""
        dolu = set((q["x"], q["y"]) for q in b if q["k"] == 0)
        ozel = ozel or {}
        return [_sus(ozel.get((x, y), ad), hm(x, y)[0], hm(x, y)[1]) for x in range(IZGARA) for y in range(IZGARA)
                if (x, y) not in dolu and ozel.get((x, y), ad)]

    def cit(ad, kenar="osar", atla=(), ozel=None, d=6.6):
        """Arsa çevresine çit: o ön (sokak), s sol, a sağ, r arka; atla: boş bırakılan (kenar, sıra), ozel: {(kenar, sıra): parça}."""
        ozel = ozel or {}
        s = []
        for k in kenar:
            for i in range(IZGARA):
                if (k, i) in atla:
                    continue
                u = (i - 2) * HUCRE
                x, y, aci = {"o": (u, -d, 0.0), "s": (-d, u, -90.0), "a": (d, u, 90.0), "r": (-u, d, 180.0)}[k]
                s.append(_sus(ozel.get((k, i), ad), x, y, aci))
        return s

    son = [100]

    def th(n, hedef, kosul=None):
        """Sıradaki benzersiz tohum (101'den başlar, hep artar): kapı n adaydan hedef sıradakine denk gelir; kosul(t) verilmişse o da sağlanır."""
        t = _th(n, hedef, son[0] + 1)
        while kosul is not None and not kosul(t):
            t = _th(n, hedef, t + 1)
        son[0] = t
        return t

    def klimasiz(x, y, k):
        """Koşul: (x, y, k) hücresinin düz çatısına klima gelmesin (_cati'deki karma): çatı feneri / kule tepesi oraya oturur."""
        return lambda t: karma(x, y, k, t + 21) % 3 != 0

    def ekle(ad, tur, b, tohum, bolge, susler=(), tabela="", vurgu=None):
        t = _o(ad, tur, b, tohum, 0, tabela, susler, bolge)
        if vurgu:
            t["vurgu"] = vurgu
        o.append(t)

    # ================= villa muhiti (City Park / Park Lane, Green Hill Heights) =================
    # modern düz çatılı cam villa: iki katlı cam kanat, tek katlı kanadın üstü pergolalı çatı terası, garaj, önde havuz
    b = (_blok(0, 3, 2, 3, 1, MODERN_VILLA, 6, 9, CT_TERAS) + _blok(0, 1, 2, 3, 1, MODERN_VILLA, 6, 9, CT_TERAS, k0=1)
         + _blok(4, 4, 2, 3, 1, GARAJ, 6, 9, CT_TERAS))
    ekle("cam_villa", "villa_modern", b, th(5, 2), "villa",
         arsa(b, ozel={(2, 0): "arsa_avlu", (2, 1): "arsa_avlu", (4, 0): "arsa_cakil", (4, 1): "arsa_cakil"})
         + cit("cit_bitki", "sar") + cit("tas_duvar_alcak", "o", atla=(("o", 2), ("o", 4)), d=6.75)
         + [_sus("havuz", -3.5, -4.25, 0, 0.8), _sus("sezlong", 2.7, -4.7, -90), _sus("agac_hus_1", -4.6, 5.5), _sus("agac_akcaagac_1", 4.4, 5.6, 40, 0.8),
            _sus("cali_simsir", 1.3, -1.9, 0, 0.7), _sus("cali_simsir", -1.4 + 0.0, 5.6, 0, 0.8), _sus("cali_lavanta", 3.9, -1.9), _sus("saksi_tas", -6.1, -1.9)])
    # Edwardian kırma çatılı malikâne: altı kırmızı tuğla ve cumba, üstü beyaz kaba sıva ve ahşap balkon, öne çıkan portikolu giriş kanadı
    b = (_blok(1, 4, 2, 3, 2, KOSK_E, 12, 8, CT_KIRMA) + _blok(2, 2, 1, 1, 2, KOSK_E, 12, 8, CT_KIRMA) + _blok(0, 0, 3, 3, 1, GARAJ, 12, 8, CT_KIRMA))
    ekle("edwardian_malikane", "kosk", b, th(1, 0), "villa",
         arsa(b, ozel={(0, 0): "arsa_cakil", (0, 1): "arsa_cakil", (0, 2): "arsa_cakil", (2, 0): "arsa_avlu"})
         + cit("cit_bitki", "sar") + cit("cit_ahsap", "o", atla=(("o", 0), ("o", 2)), d=6.8)
         + [_sus("cesme", 4.6, -4.3, 0, 0.6), _sus("cicek_tarhi", -2.9, -4.3, 90), _sus("cicek_tarhi", 1.9, -5.4), _sus("agac_kestane_1", 2.6, 5.5, 0, 0.85),
            _sus("agac_kiraz_1", -4.7, 5.3, 30, 0.9), _sus("cali_ortanca", 5.6, -1.9), _sus("cali_gul", 3.0, -1.9), _sus("bank", 5.9, 1.2, 90),
            _sus("cali_simsir_koni", -1.5, -3.3, 0, 0.8), _sus("cali_simsir_koni", 1.5, -3.3, 0, 0.8)])
    # kuleli Victoria köşkü: koyu kırmızı tuğla, giriş kulesi (arduvaz külah), cumbalar, demir parmaklık, porsuklar
    b = (_blok(1, 3, 2, 3, 2, KOSK_V, 13, 6, CT_KIRMA) + _yigin(1, 1, 4, KOSK_V, 13, 6) + _blok(4, 4, 3, 3, 1, GARAJ, 13, 6, CT_KIRMA))
    ekle("victoria_kosku", "kosk", b, th(1, 0), "villa",
         arsa(b, ozel={(4, 0): "arsa_cakil", (4, 1): "arsa_cakil", (4, 2): "arsa_cakil", (0, 2): "arsa_gol", (1, 0): "arsa_avlu"})
         + cit("cit_bitki", "sar") + cit("demir_korkuluk", "o", atla=(("o", 4),), ozel={("o", 1): "demir_kapi"}, d=6.8)
         + [_sus("agac_porsuk_1", -5.5, -4.2), _sus("agac_porsuk_2", 1.2, 5.6), _sus("agac_mese_1", -4.6, 5.0, 0, 0.8), _sus("cicek_tarhi", 1.6, -3.6),
            _sus("cali_gul", 3.0, -4.9), _sus("bank_yesil", -5.6, 2.6, 90), _sus("cali_rododendron", 0.4, -5.3), _sus("sokak_lambasi", -1.3, -5.4, 0, 0.7)])
    # simetrik Georgian köşk: üç katlı stock tuğla ana gövde, ortada portiko, iki yanda tek katlı kanatlar (soldaki garaj), çakıl avlu ve fıskiye
    b = (_blok(1, 3, 2, 3, 3, KOSK_G, 10, 6, P) + _blok(0, 0, 2, 3, 1, GARAJ, 10, 6, CT_KIRMA) + _blok(4, 4, 2, 3, 1, KOSK_G, 10, 6, CT_KIRMA))
    ekle("georgian_kosk", "kosk", b, th(5, 2), "villa",
         arsa(b, ozel=dict([((x, y), "arsa_cakil") for x in range(4) for y in (0, 1)]))
         + cit("cit_bitki", "sar") + cit("demir_korkuluk", "o", atla=(("o", 0),), ozel={("o", 1): "demir_kapi", ("o", 3): "demir_kapi"}, d=6.8)
         + [_sus("cesme", 0.0, -5.1, 0, 0.55), _sus("cali_simsir_koni", -2.2, -2.2), _sus("cali_simsir_koni", 2.2, -2.2), _sus("agac_ihlamur_1", -5.0, 5.6, 0, 0.8),
            _sus("agac_ihlamur_2", 5.0, 5.6, 0, 0.8), _sus("cali_simsir", 5.6, -2.2), _sus("cicek_tarhi", 5.4, -4.6, 90), _sus("heykel", 0.0, 5.6, 180, 0.7),
            _sus("cali_gul", -2.8, 5.6), _sus("cali_gul", 2.8, 5.6)])
    # bahçe duvarlı Hampstead evi: koyu stock tuğla, kırmızı kiremitli beşik çatılar, çapraz alınlıklı giriş kanadı, dış baca, tuğla bahçe duvarı
    b = (_blok(1, 3, 2, 3, 2, KOSK_V, 11, 8, CT_BESIK) + _blok(3, 3, 1, 1, 2, KOSK_V, 11, 8, CT_BESIK) + _blok(4, 4, 2, 2, 1, GARAJ, 11, 8, CT_BESIK))
    ekle("hampstead_evi", "kosk", b, th(1, 0), "villa",
         arsa(b, ozel={(4, 0): "arsa_cakil", (4, 1): "arsa_cakil", (3, 0): "arsa_avlu"})
         + cit("bahce_duvari_tugla", "osar", atla=(("o", 4),), ozel={("o", 3): "bahce_kapisi_tugla"}, d=6.7)
         + [_sus("tas_baca", 4.2, 2.8, 90, 1.2), _sus("agac_meyve_2", -5.0, -3.6), _sus("cali_gul", -1.6, -5.2), _sus("cali_ortanca", 0.6, -2.2),
            _sus("cali_lavanta", -2.6, -2.1), _sus("cali_lavanta", -3.6, -2.1), _sus("bank", -5.6, 0.0, -90), _sus("cicek_tarhi", -1.8, -3.6),
            _sus("agac_kiraz_2", 3.6, 5.3, 0, 0.9), _sus("sebze_bahcesi", -2.4, 5.5), _sus("cali_simsir", 5.4, 4.4)])

    # ================= ücra kır evleri (şehrin en dışı) =================
    # taş kır kulübesi: bal rengi moloz taş, tek kat, beşik çatı, dış ocak bacası, kuyu, sebze bahçesi
    b = _blok(1, 2, 2, 3, 1, KIR, 10, 7, CT_BESIK)
    ekle("tas_kulube", "kir_evi", b, th(2, 0), "ucra",
         arsa(b) + cit("cit_kir", "osar", ozel={("o", 1): "ciftlik_kapisi"}, d=6.75)
         + [_sus("tas_baca", 1.4, 1.4, 90, 0.85), _sus("kuyu", 4.4, -3.9), _sus("sebze_bahcesi", 4.3, 0.6, 90), _sus("sebze_bahcesi", 4.3, 3.6, 90),
            _sus("agac_meyve_1", -5.0, -4.3), _sus("agac_meyve_3", -5.3, 4.9), _sus("odun_yigini", -4.75, 1.6, 90), _sus("kasalar", 2.4, -2.4, 20),
            _sus("ot_obegi", -1.0, -4.9), _sus("ot_obegi", 1.6, -5.6, 50), _sus("cicek_obegi", -4.2, -1.9, 0, 1.0, 1), _sus("cicek_obegi", 0.4, -2.0, 30, 1.0, 3),
            _sus("kaya", 5.6, 5.6)])
    # ahır kanatlı çiftlik evi: gri taş iki katlı ev, yanında tahta kaplama ahır (alınlığı avluya bakar), saman, koyunlar
    b = _blok(0, 1, 1, 2, 2, KIR, 15, 6, CT_BESIK) + _blok(3, 4, 2, 4, 1, AHIR, 16, 8, CT_BESIK)
    ekle("ciftlik_evi", "kir_evi", b, th(2, 1), "ucra",
         arsa(b, ozel={(2, 1): "arsa_cakil", (3, 1): "arsa_cakil", (4, 1): "arsa_cakil", (2, 2): "arsa_cakil", (3, 0): "arsa_cakil"})
         + cit("tas_duvar_alcak", "o", atla=(("o", 3),), d=6.75) + cit("cit_kir", "sar", d=6.75)
         + [_sus("ciftlik_kapisi", 2.8, -6.75), _sus("saman_balyasi", 0.2, -1.0, 15), _sus("saman_balyasi_istif", 0.3, 3.3, 90), _sus("koyun", -4.6, 4.4, 30),
            _sus("koyun", -2.6, 5.3, 200), _sus("koyun", -5.4, 2.6, 110), _sus("agac_mese_1", -3.6, 4.9, 0, 0.75), _sus("kuyu", 5.2, -4.6),
            _sus("cit_kir", -5.6, 1.9), _sus("cit_kir", -2.8, 1.9), _sus("cit_kir", -0.9, 4.2, 90), _sus("kasalar", 0.1, -4.4, -10), _sus("fici", -0.9, -2.3)])
    # yarı ahşap kır evi: altı taş, üstü Tudor karkas, alınlığı yola bakar; yanında taş kiler, meyve bahçesi, beyaz tahta çit
    b = (_blok(1, 2, 1, 3, 1, KIR, 15, 0, CT_BESIK) + _blok(1, 2, 1, 3, 1, FACHWERK, 3, 0, CT_BESIK, k0=1) + _blok(3, 3, 2, 3, 1, KIR, 15, 0, CT_BESIK))
    # tohum: çatıda tek baca (_cati'deki karma)
    ekle("yari_ahsap_kir_evi", "kir_evi", b, th(2, 1, lambda t: sum(karma(q["x"], q["y"], q["k"], t + 21) % 7 == 0 for q in b if q["k"] == 1 or q["x"] == 3) == 1), "ucra",
         arsa(b, ozel={(2, 0): "arsa_avlu"}) + cit("cit_ahsap", "o", atla=(("o", 2),), d=6.8) + cit("cit_bitki", "sa") + cit("cit_kir", "r", d=6.75)
         + [_sus("agac_meyve_1", -5.2, -3.4), _sus("agac_meyve_2", -5.3, 1.2, 0, 1.0, 3), _sus("agac_meyve_3", 5.2, -3.8), _sus("agac_meyve_1", 5.3, 5.2, 80),
            _sus("sebze_bahcesi", 0.0, 5.6), _sus("cali_gul", 2.6, -2.2), _sus("cicek_obegi", -1.6, -4.6, 0, 1.0, 1), _sus("cicek_obegi", -2.8, -5.4, 40, 1.0, 2),
            _sus("cicek_obegi", 3.2, -5.2, 10, 1.0, 3), _sus("kasalar", -4.6, -1.2, 30), _sus("saman_balyasi", -4.9, 4.9, 60), _sus("bank", 5.7, 0.4, 90)])
    # odunluklu bir buçuk katlı ev: beyaz badanalı taş, alçak saçak, ortada duvar çatı penceresi, odunluk, dış baca, çamlar, elektrik direği
    b = _blok(1, 3, 2, 3, 1, KIR, 14, 5, CT_BESIK) + _yigin(2, 2, 1, KIR, 14, 5, k0=1, ct=CT_BESIK)
    ekle("odunluklu_ev", "kir_evi", b, th(3, 1), "ucra",
         arsa(b) + cit("cit_kir", "o", atla=(("o", 2), ("o", 4)), d=6.75) + cit("cit_kir", "s", atla=(("s", 3),), d=6.75) + cit("cit_kir", "r", atla=(("r", 0),), d=6.75)
         + [_sus("odunluk", -4.9, -4.3), _sus("tas_baca", 4.2, 1.4, 90, 0.85), _sus("agac_saricam_1", 5.4, 5.3), _sus("agac_saricam_2", -5.6, 5.2, 0, 0.9),
            _sus("elektrik_diregi", -6.2, -6.3), _sus("kutuk", -2.6, -3.4), _sus("kaya", 5.6, -1.6), _sus("kaya", 4.6, -5.4, 70, 0.7),
            _sus("saman_balyasi", 5.6, 2.0, 30), _sus("kasalar", 2.9, -2.3), _sus("ot_obegi", 1.6, -4.6), _sus("ot_obegi", -0.6, -5.8, 30), _sus("ot_obegi", 3.4, -6.0, 60),
            _sus("sebze_bahcesi", 0.0, 5.7)])

    # ================= merkez AVM'leri (Swan Centre, The Galleria) =================
    # Swan Centre: arsayı dolduran iki katlı beyaz mağaza bloğu, ortada üçüncü kat (atriyum), kanopili cam giriş, çatı feneri
    b = _blok(0, 4, 1, 4, 2, MODERN_AVM, 6, 9) + _blok(1, 3, 1, 3, 1, MODERN_AVM, 6, 9, k0=2)
    ekle("swan_centre", "galeri", b, th(5, 2, klimasiz(2, 1, 2)), "avm", [_sus("lamba_modern", -6.3, -6.2), _sus("bank_tas", 4.4, -5.9), _sus("cop_kutusu", 5.9, -5.9)],
         "SWAN CENTRE", "#2f6b7a")
    # Galleria: dört katlı krem kaplamalı mağaza kanadı, yanında dükkân üstü iki açık otopark katı
    b = (_blok(0, 4, 1, 4, 1, MODERN_AVM, 14, 9) + _blok(0, 2, 1, 4, 3, MODERN_AVM, 14, 9, k0=1) + _blok(3, 4, 1, 4, 2, MODERN_OTOPARK, 14, 9, k0=1))
    ekle("galleria", "galeri", b, th(5, 1, klimasiz(1, 1, 3)), "avm", [_sus("lamba_modern", 6.3, -6.2, 180), _sus("bisiklet_park", 4.6, -5.6)], "GALLERIA")
    # Mall: iki katlı gri mağaza bloğu, arka üç sıranın üstü açık otopark katı, zeminde araç girişi (sağ uç)
    b = (_blok(0, 3, 1, 4, 2, MODERN_AVM, 8, 9) + _blok(4, 4, 2, 4, 2, MODERN_AVM, 8, 9) + _blok(4, 4, 1, 1, 2, MODERN_OTOPARK, 8, 9)
         + _blok(0, 4, 2, 4, 1, MODERN_OTOPARK, 8, 9, k0=2))
    # tohum: sağ uçtaki otopark hücresinin ön yüzü araç girişi (op_zemin) olsun (yerlesim()'deki liste seçimiyle aynı karma)
    ekle("mall_otopark", "galeri", b, th(5, 2, lambda t: karma(4 * 4 + 0, 1, t, 11) % 2 == 0 and klimasiz(2, 1, 1)(t)), "avm", [_sus("isaret_park", 6.4, -6.0), _sus("lamba_modern", -6.3, -6.2)], "MALL", "#c46a2b")

    # ================= iş kuleleri (merkez; cam giydirme) =================
    # sekiz katlı cam kule: tek katlı lobi kaidesi üstünde 3 × 3 gövde
    b = _blok(0, 4, 1, 3, 1, MODERN_CAM, 8, 9) + _blok(1, 3, 1, 3, 7, MODERN_CAM, 8, 9, k0=1)
    ekle("cam_kule", "ofis", b, th(5, 2, klimasiz(2, 1, 7)), "kule", [_sus("lamba_modern", -6.3, -6.0), _sus("saksi_tas", -4.2, -5.2), _sus("saksi_tas", 4.2, -5.2)],
         "RIVERSIDE HOUSE")       # u358 (E2): ad, giriş saçağının üstünde harflerle
    # basamaklı kule: 2 · 4 · 6 · 8 kat, sağa doğru yükselir
    b = (_blok(0, 4, 1, 3, 2, MODERN_CAM, 6, 9) + _blok(1, 4, 1, 3, 2, MODERN_CAM, 6, 9, k0=2) + _blok(2, 4, 1, 2, 2, MODERN_CAM, 6, 9, k0=4)
         + _blok(3, 4, 1, 2, 2, MODERN_CAM, 6, 9, k0=6))
    ekle("basamakli_kule", "ofis", b, th(5, 3, klimasiz(3, 1, 7)), "kule", [_sus("bank_tas", -4.2, -5.4), _sus("agac_genc_1", -5.6, 5.4)])
    # ikiz kule: iki katlı ortak kaide, solda sekiz, sağda altı katlı kule (u346: kuleler 2 × 3 hücre; 2 × 2 hücre 8 kat için çok dardı)
    b = (_blok(0, 4, 1, 3, 2, MODERN_CAM, 15, 9) + _blok(0, 1, 1, 3, 6, MODERN_CAM, 15, 9, k0=2) + _blok(3, 4, 1, 3, 4, MODERN_CAM, 15, 9, k0=2))
    ekle("ikiz_kule", "ofis", b, th(5, 1, klimasiz(1, 1, 7)), "kule", [_sus("lamba_modern", 6.3, -6.0, 180), _sus("saksi_tas", 2.8, -5.2)])

    # ================= apartman blokları (çarşı ve eski şehir; altı dükkânsız) =================
    # Victoria "mansion block": kırmızı tuğla + taş bant, demir balkon sütunları, ortası beş, uçları dört kat
    b = _blok(0, 4, 1, 2, 4, MANSION, 12, 6, P) + _blok(1, 3, 1, 2, 1, MANSION, 12, 6, P, k0=4)
    ekle("mansion_block", "apartman", b, th(5, 2), "karma",
         cit("demir_korkuluk", "o", ozel={("o", 2): "demir_kapi"}, d=5.9)
         + [_sus("arsa_avlu", hm(x, y)[0], hm(x, y)[1]) for x in range(5) for y in (3, 4)]
         + [_sus("agac_cinar_2", -4.6, 4.6, 0, 0.8), _sus("bank_yesil", 2.0, 5.6, 180), _sus("bisiklet_park", 4.9, 3.4), _sus("saksi_tas", -1.9, -5.1), _sus("saksi_tas", 1.9, -5.1)])
    # köşe apartmanı: beyaz sıva L blok, köşede iki kat yükselen külahlı kule, arkada avlu
    b = (_blok(0, 4, 1, 2, 4, SIVA_TERAS, 14, 6, P) + _blok(0, 1, 3, 4, 4, SIVA_TERAS, 14, 6, P) + _yigin(4, 1, 2, SIVA_TERAS, 14, 6, k0=4))
    ekle("kose_blok", "apartman", b, th(5, 2), "eski",
         [_sus("arsa_avlu", hm(x, y)[0], hm(x, y)[1]) for x in (2, 3, 4) for y in (3, 4)]
         + [_sus("agac_cinar_3", 4.4, 4.6, 0, 0.75), _sus("bank_yesil", 1.4, 4.6, 90), _sus("sokak_lambasi", 6.3, -5.2)])
    # altı dükkânsız konut bloğu: pastel sıvalı dört katlı nokta blok, geri çekilmiş çatı katı, ön bahçe
    b = _blok(1, 3, 1, 3, 4, APARTMAN, 2, 7, CT_TERAS) + _blok(1, 3, 2, 3, 1, APARTMAN, 2, 7, CT_TERAS, k0=4)
    ekle("konut_blogu", "apartman", b, th(3, 1), "karma",
         arsa(b, ozel={(2, 0): "arsa_avlu"}) + cit("cit_bitki", "o", atla=(("o", 2),)) + cit("cit_bitki", "sar")
         + [_sus("agac_ihlamur_1", -5.5, -3.6, 0, 0.8), _sus("agac_ihlamur_3", 5.5, 4.6, 0, 0.8), _sus("bisiklet_park", 5.4, -3.6, 90), _sus("bank", -5.6, 1.6, -90),
            _sus("cali_ortanca", -2.2, -5.2), _sus("cali_ortanca", 2.3, -5.2), _sus("cop_kutusu", 5.4, -0.6)])
    # iç avlulu blok: U biçimli Georgian tuğla blok, avlu sokağa demir parmaklık ve kapıyla açılır; avluda çınar, banklar
    b = [q for q in _blok(0, 4, 1, 4, 4, GEORGIAN, 11, 6, P) if not (1 <= q["x"] <= 3 and q["y"] <= 3)]
    ekle("avlulu_blok", "apartman", b, th(2, 0), "eski",
         [_sus("arsa_avlu", hm(x, y)[0], hm(x, y)[1]) for x in (1, 2, 3) for y in (1, 2, 3)]
         + [_sus("demir_korkuluk", -2.8, -4.1), _sus("demir_kapi", 0.0, -4.1), _sus("demir_korkuluk", 2.8, -4.1), _sus("agac_cinar_2", 0.0, 0.6, 0, 0.7),
            _sus("bank_yesil", -2.6, 0.4, -90), _sus("bank_yesil", 2.6, 0.4, 90), _sus("cicek_tarhi", 0.0, 3.0), _sus("sokak_lambasi", 0.0, -2.2, 0, 0.8),
            _sus("saksi_tas", -3.4, -3.3), _sus("saksi_tas", 3.4, -3.3)])
    return o


def _ornekler_u106():
    """u106: kır yerleşimi (referans: İngiliz köyü ve çiftliği). Plan (sehir_uret.py) çiftlikleri avlu olarak verir: avlunun
    çevresinde çiftlik evi (bölge c_ev), ahır (c_ahir), ambar / samanlık (c_ambar), sundurma (c_sundurma); köy sokaklarının
    iki yanında köy evleri (koy). Hepsi "kir_evi" türünde (önek Bolge → Bolge_<bölge>_atolye_<ad>). Yapılar avluya / sokağa
    bakar (ön = y 0 tarafı). Arsa zemini konmaz: kırda zaten çimen (City3D kır sürümü arsa_ süslerini atar). Renkler sade:
    gri arduvaz ya da kırmızı kiremit çatı, taş, kahve tahta. Tohumlar 300 ve üstü."""
    o = []
    son = [300]

    def th(n, hedef, kosul=None):
        t = _th(n, hedef, son[0] + 1)
        while kosul is not None and not kosul(t):
            t = _th(n, hedef, t + 1)
        son[0] = t
        return t

    def bacasiz(b):
        """Koşul: çatının hiçbir hücresine baca gelmesin (_cati: karma(x, y, k, tohum + 21) % 7 == 0 → baca); ahır ve ambar."""
        ust = {}
        for q in b:
            ust[(q["x"], q["y"])] = max(ust.get((q["x"], q["y"]), -1), q["k"])
        return lambda t: all(karma(x, y, k, t + 21) % 7 != 0 for (x, y), k in ust.items())

    def ekle(ad, b, tohum, bolge, susler=(), tur="kir_evi"):
        o.append(_o(ad, tur, b, tohum, 0, "", susler, bolge))

    def yapi(ad, b, n, hedef, bolge, susler=()):
        """Ahır / ambar / sundurma: bacasız çatı, saksısız tür (konut: aks yok), kapı üslubun (ahır: büyük çift kapı)."""
        ekle(ad, b, th(n, hedef, bacasiz(b)), bolge, susler, tur="ahir")   # u347: ahır, ambar, samanlık, sundurma: konut değil

    def cit(ad, kenar, d=6.75, atla=()):
        s_ = []
        for k in kenar:
            for i in range(IZGARA):
                if (k, i) in atla:
                    continue
                u = (i - 2) * HUCRE
                x, y, aci = {"o": (u, -d, 0.0), "s": (-d, u, -90.0), "a": (d, u, 90.0), "r": (-u, d, 180.0)}[k]
                s_.append(_sus(ad, x, y, aci))
        return s_

    # ================= ahırlar (avlunun dibinde; büyük, iki kat yüksekliğinde samanlıklı) =================
    # kırmızı tahta ahır: 5 × 3 hücre, iki kat, kiremit beşik çatı, önde büyük çift kapı; saman balyaları
    b = _blok(0, 4, 1, 3, 2, AHIR, 16, 8, CT_BESIK)
    yapi("ahir_ahsap", b, 5, 2, "c_ahir",
         [_sus("saman_balyasi", -4.6, -2.6, 20), _sus("saman_balyasi", -3.2, -3.0, 70), _sus("saman_balyasi_istif", 5.6, 4.0, 90), _sus("fici", 5.0, -2.4)])
    # taş tabanlı ahır: altı moloz taş, üstü tahta samanlık, gri arduvaz çatı
    b = _blok(0, 4, 1, 2, 1, KIR, 10, 6, CT_BESIK) + _blok(0, 4, 1, 2, 1, AHIR, 16, 6, CT_BESIK, k0=1)
    yapi("ahir_tas", b, 5, 1, "c_ahir", [_sus("saman_balyasi", 3.4, -2.6, 10), _sus("kasalar", -4.8, -2.3), _sus("odun_yigini", -6.0, 4.8, 90)])
    # uzun ahır (hayvan barınağı): tek kat, alçak, kurşun grisi çatı; önünde koyunlar
    b = _blok(0, 4, 2, 3, 1, AHIR, 16, 9, CT_BESIK)
    yapi("ahir_uzun", b, 5, 3, "c_ahir",
         [_sus("koyun", -3.8, -1.2, 30), _sus("koyun", -1.6, -2.6, 200), _sus("koyun", 2.4, -1.0, 120), _sus("koyun", 4.2, -3.4, 300),
          _sus("saman_balyasi", 0.6, -4.2, 60)])

    # ================= ambarlar / samanlıklar (avlunun yanında) =================
    # tuğla ambar: tek kat yüksek, geniş kapı, kurşun grisi çatı
    b = _blok(0, 4, 1, 3, 1, DEPO, 16, 9, CT_BESIK)
    yapi("ambar_tugla", b, 5, 2, "c_ambar", [_sus("kasalar", -4.6, -2.4), _sus("fici", 4.6, -2.4), _sus("fici", 5.4, -1.6)])
    # tahta samanlık: iki kat, açık arduvaz çatı, yanında saman istifi
    b = _blok(1, 4, 1, 3, 2, AHIR, 11, 7, CT_BESIK)
    yapi("samanlik", b, 4, 1, "c_ambar",
         [_sus("saman_balyasi_istif", -4.6, 1.2, 90), _sus("saman_balyasi_istif", -4.6, 4.2, 90), _sus("saman_balyasi", -2.0, -3.2, 40)])

    # ================= sundurmalar (alçak, uzun) =================
    b = _blok(0, 4, 2, 3, 1, AHIR, 16, 7, CT_BESIK)
    yapi("sundurma_ahsap", b, 5, 1, "c_sundurma", [_sus("odun_yigini", -4.4, -1.4), _sus("kasalar", 2.8, -1.8), _sus("kutuk", 4.8, -2.6)])
    b = _blok(0, 3, 2, 3, 1, KIR, 15, 9, CT_BESIK)
    yapi("sundurma_tas", b, 4, 2, "c_sundurma", [_sus("fici", 5.4, 2.0), _sus("fici", 5.6, 3.2), _sus("kasalar", -2.0, -1.8, 15)])

    # ================= çiftlik evleri (avlunun girişinde, avluya bakar) =================
    # taş çiftlik evi: iki kat, gri arduvaz, iki dış baca, kuyu, sebze bahçesi
    b = _blok(1, 3, 1, 2, 2, KIR, 15, 6, CT_BESIK)
    ekle("ciftlik_evi_tas", b, th(3, 1), "c_ev",
         [_sus("tas_baca", -4.2, 0.0, -90, 1.15), _sus("tas_baca", 4.2, 0.0, 90, 1.15), _sus("kuyu", -5.0, -4.6), _sus("sebze_bahcesi", 0.0, 5.4),
          _sus("agac_meyve_1", 5.2, 5.0), _sus("saksi_fici", 2.6, -2.2)])
    # tuğla çiftlik evi: kırmızı tuğla, kırmızı kiremit, arkada tek katlı mutfak kanadı
    b = _blok(1, 3, 1, 2, 2, KIR, 12, 8, CT_BESIK) + _blok(2, 3, 3, 3, 1, KIR, 12, 8, CT_BESIK)
    ekle("ciftlik_evi_tugla", b, th(3, 1), "c_ev",
         [_sus("tas_baca", 4.2, 0.4, 90, 1.15), _sus("agac_meyve_2", -5.0, 4.4), _sus("odun_yigini", -4.6, -1.0, 90), _sus("saksi_fici", -2.6, -2.2)])
    # beyaz badanalı çiftlik evi: krem sıva, uzun ve alçak (bir buçuk kat), ortada çatı penceresi
    b = _blok(0, 3, 1, 2, 1, KIR, 14, 6, CT_BESIK) + _yigin(1, 1, 1, KIR, 14, 6, k0=1, ct=CT_BESIK) + _yigin(2, 1, 1, KIR, 14, 6, k0=1, ct=CT_BESIK)
    ekle("ciftlik_evi_beyaz", b, th(4, 1), "c_ev",
         [_sus("tas_baca", 5.4, 0.0, 90, 1.0), _sus("agac_kiraz_1", 5.0, 5.0, 0, 0.9), _sus("bank", -2.8, -2.4), _sus("saksi_fici", 1.2, -2.2)])

    # ================= köy evleri (köy sokaklarının iki yanı; sokağa bakar) =================
    # taş kulübe: tek kat + çatı katı, bal rengi taş, kırmızı kiremit, alçak taş duvarlı ön bahçe
    b = _blok(1, 3, 2, 3, 1, KIR, 10, 8, CT_BESIK) + _yigin(2, 2, 1, KIR, 10, 8, k0=1, ct=CT_BESIK)
    ekle("koy_kulubesi", b, th(3, 1), "koy",
         cit("tas_duvar_alcak", "o", atla=(("o", 2),)) + [_sus("tas_baca", 4.2, 3.0, 90, 0.9), _sus("cicek_obegi", -2.6, -4.6, 0, 1.0, 1),
                                                          _sus("cicek_obegi", 2.6, -4.4, 30, 1.0, 3), _sus("agac_meyve_3", -5.0, 5.2)])
    # Tudor köy evi: altı taş, üstü yarı ahşap karkas, gri arduvaz
    b = _blok(1, 3, 1, 2, 1, KIR, 15, 6, CT_BESIK) + _blok(1, 3, 1, 2, 1, FACHWERK, 3, 6, CT_BESIK, k0=1)
    ekle("koy_tudor", b, th(3, 1), "koy",
         cit("cit_ahsap", "o", atla=(("o", 2),), d=6.8) + [_sus("cali_gul", -2.6, -3.0), _sus("agac_meyve_1", 5.0, 5.0), _sus("sebze_bahcesi", -3.0, 5.4)])
    # beyaz köy evi: krem badana, iki kat, kırmızı kiremit, çit
    b = _blok(1, 3, 1, 2, 2, KIR, 14, 8, CT_BESIK)
    ekle("koy_beyaz", b, th(3, 1), "koy",
         cit("cit_bitki", "o", atla=(("o", 2),)) + [_sus("tas_baca", -4.2, 0.0, -90, 1.0), _sus("agac_kiraz_2", 5.0, 4.8, 0, 0.9), _sus("bank", 4.6, -2.6)])
    # tuğla ikiz ev: kırmızı tuğla, iki kat, 4 hücre geniş, iki kapı (ikiz)
    b = _blok(0, 3, 1, 2, 2, KIR, 12, 6, CT_BESIK)
    ekle("koy_ikiz", b, th(4, 1), "koy",
         cit("cit_kir", "o", atla=(("o", 1), ("o", 3))) + [_sus("tas_baca", 1.4, 2.8, 90, 0.9), _sus("sebze_bahcesi", -2.6, 5.4), _sus("agac_meyve_2", 3.6, 5.2)])
    # büyük taş ev (köyün eski evi): gri taş, iki kat, yanında tek katlı kanat, arduvaz
    b = _blok(1, 2, 1, 2, 2, KIR, 11, 9, CT_BESIK) + _blok(3, 4, 2, 2, 1, KIR, 11, 9, CT_BESIK)
    ekle("koy_tas_ev", b, th(2, 1), "koy",
         cit("tas_duvar_alcak", "o", atla=(("o", 1),)) + [_sus("tas_baca", -1.4, 3.0, 180, 1.0), _sus("agac_mese_1", -5.0, 5.0, 0, 0.75), _sus("cali_ortanca", 4.0, -1.8)])
    return o


# ================================== JSON (Unity) ==================================

# ================================== SAHNE (zemin + birden çok bina) ==================================

SAHNE_RENK = dict(D="#f6f0e2", d="#e3dccb", C="#c8553f", c="#ad4835", K="#3f7d74", T="#c8553f", k=cizgi_rengi(YAPRAK_RENK[0]), kis=False)
SAHNE_RENK.update(yaprak_tonlari(YAPRAK_RENK[0]))


def sahne_merkezi(n, x, y):
    return ((x - (n - 1) / 2.0) * HUCRE, (y - (n - 1) / 2.0) * HUCRE)


def zemin_alanlari(hz, tur_ad):
    """u359: tur_ad hücrelerinin bağlı alanları (4 komşu). hücre → (ax, ay, x0, y0, x1, y1): alanın sıralamada ilk hücresi
    (x, sonra y) ve sınır kutusu. C#: AtolyeKurucu.ZeminAlanlari (aynı sıra)."""
    alan = {}
    for h in sorted(hz):
        if hz[h][0] != tur_ad or h in alan:
            continue
        uye, yigin = [h], [h]
        alan[h] = None
        while yigin:
            x, y = yigin.pop()
            for dx, dy in YON:
                q = (x + dx, y + dy)
                if q in hz and hz[q][0] == tur_ad and q not in alan:
                    alan[q] = None
                    uye.append(q)
                    yigin.append(q)
        b = (h[0], h[1], min(p[0] for p in uye), min(p[1] for p in uye), max(p[0] for p in uye), max(p[1] for p in uye))
        for q in uye:
            alan[q] = b
    return alan


# kaldırım ve bordür için yol sayılan türler: otoparka yoldan girilir (bordür yok, köşede yuvarlatılmış bordür)
YOL_BAGLANTI = ("yol", "otopark")


def zemin_yerlesim(sh):
    """Sahnenin zemin parçaları (yer listesi; biçim yerlesim() ile aynı). Boyanmamış hücre çim, kademe 0.
    Yol: komşuya göre şerit / yaya geçidi / T kavşağı ağzında yol ver çizgisi / rögar; yol (ya da otopark) olmayan kenarına kaldırım
    şeridi + bordür, kavşak köşesinde yuvarlatılmış bordür. Su: taş kenar (rıhtıma bakan kenarda yok). Rıhtım: suya bakan kenarda
    granit harpuşta. Tarla: alan başına yön ve ekin, kenarda çim payı. Otopark: alan başına park düzeni, bordür. Çit: komşu çite kol.
    Kademe farkı olan kenara toprak yamaç (çim, patika, tarh, çit, tarla) ya da taş istinat duvarı (SERT_ZEMIN); dış kenara etek.
    C# karşılığı: AtolyeKurucu.ZeminYerlesim (karma dahil AYNI)."""
    n = sh.get("n", 16)
    tohum = sh.get("tohum", 1)
    hz = {}
    for x in range(n):
        for y in range(n):
            hz[(x, y)] = ("cim", 0)
    for h in sh.get("zemin") or []:
        if (h["x"], h["y"]) in hz:
            hz[(h["x"], h["y"])] = (h.get("t") or "cim", max(0, min(2, h.get("k", 0))))
    yerler = []
    r = SAHNE_RENK
    tarla_alan = zemin_alanlari(hz, "tarla")
    otopark_alan = zemin_alanlari(hz, "otopark")

    def tur(x, y):
        v = hz.get((x, y))
        return v[0] if v else None

    def koy(ad, x, y, z, don=0, zs=1.0):
        cx, cy = sahne_merkezi(n, x, y)
        yerler.append((ad, cx, cy, z, don % 4, zs, (0.0, 0.0), r, 1.0, 0.0, "Govde", 0))

    def tam_kavsak(x, y):
        """Hücre yol ve dört komşusu da yol (kavşak içi)."""
        return tur(x, y) == "yol" and all(tur(x + dx, y + dy) == "yol" for dx, dy in YON)

    def yolver(x, y, i):
        """(x, y)'den i yönünde ana yola dik giriliyor ve karşıda yol bitiyor mu (T kavşağı ağzı)?"""
        dx, dy = YON[i]
        px, py = YON[(i + 1) % 4]
        cx, cy, adim = x + dx, y + dy, 0
        while adim < 4 and tur(cx, cy) == "yol" and tur(cx + px, cy + py) == "yol" and tur(cx - px, cy - py) == "yol":
            cx, cy, adim = cx + dx, cy + dy, adim + 1
        return adim > 0 and tur(cx, cy) != "yol"

    for (x, y) in sorted(hz):
        t, k = hz[(x, y)]
        z = k * KADEME
        kom = [tur(x + dx, y + dy) for dx, dy in YON]
        if t == "yol":
            koy("z_yol", x, y, z)
            yol = [v == "yol" for v in kom]
            bag = [v in YOL_BAGLANTI for v in kom]
            c = sum(yol)
            yatay, dikey = yol[1] and yol[3], yol[0] and yol[2]
            eksen = None                                         # 0: y ekseni boyunca (ön–arka), 1: x ekseni boyunca
            if c == 1:
                eksen = 0 if (yol[0] or yol[2]) else 1
            elif yatay != dikey:
                eksen = 1 if yatay else 0
            if eksen is not None:
                kavsak = False                                   # yol boyunca komşu hücre kavşak içi mi (iki yönde de süren yol)
                ver = []                                         # T kavşağı ağzı: yol ver çizgisi bu yönlerde
                for i in ((1, 3) if eksen == 1 else (0, 2)):
                    if yol[i]:
                        if tam_kavsak(x + YON[i][0], y + YON[i][1]):
                            kavsak = True
                        for j in ((0, 2) if eksen == 1 else (1, 3)):   # u359: iki şeritli yolun öbür şeridi kavşağa değiyorsa
                            if yol[j] and tam_kavsak(x + YON[j][0] + YON[i][0], y + YON[j][1] + YON[i][1]):
                                kavsak = True                    # zebra yolun bütün enine (T kavşağında karşı şerit de)
                        if yolver(x, y, i):
                            ver.append(i)
                yan0, yan1 = (yol[0], yol[2]) if eksen == 1 else (yol[3], yol[1])
                if ver:
                    for i in ver:
                        koy("z_yolver", x, y, z, i)
                elif kavsak:
                    koy("z_gecit", x, y, z, eksen)
                elif not yan0 and not yan1:
                    koy("z_serit", x, y, z, eksen)               # tek şeritli yol: ortada kesikli çizgi
                elif yan1 and not yan0:
                    koy("z_serit_kenar", x, y, z, 0 if eksen == 1 else 3)   # iki şeritli yol: çizgi iki hücrenin sınırında (bir kez)
                if not kavsak and not ver and karma(x, y, 3, tohum) % 9 == 0:
                    koy("z_rogar", x, y, z, eksen)
            for i in range(4):
                if not bag[i]:
                    koy("z_bordur", x, y, z, i)
            for i in range(4):
                (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
                a, b = bag[(i + 3) % 4], bag[i]
                if not a and not b:
                    koy("z_bordur_kose", x, y, z, i)
                elif a and not b:
                    koy("z_bordur_uc", x, y, z, i)
                elif b and not a:
                    koy("z_bordur_son", x, y, z, (i + 3) % 4)
                elif tur(x + ax + bx, y + ay + by) not in YOL_BAGLANTI:
                    koy("z_bordur_kavis", x, y, z, i)            # kavşak köşesi: yuvarlatılmış bordür
        elif t == "kaldirim":
            koy("z_kaldirim", x, y, z)
        elif t == "meydan":
            koy("z_meydan_%d" % (karma(x, y, 5, tohum) % 2), x, y, z)
        elif t == "patika":
            koy("z_patika", x, y, z, karma(x, y, 6, tohum) % 4)
        elif t == "su":
            koy("z_su", x, y, z, karma(x, y, 7, tohum) % 4)
            su = [v == "su" for v in kom]
            for i in range(4):
                if not su[i] and kom[i] != "rihtim":
                    koy("z_su_kenar", x, y, z, i)
            for i in range(4):
                (ax, ay), (bx, by) = YON[(i + 3) % 4], YON[i]
                cevre = [v for v in (kom[(i + 3) % 4], kom[i], tur(x + ax + bx, y + ay + by)) if v != "su"]
                if cevre and any(v != "rihtim" for v in cevre):
                    koy("z_su_kose", x, y, z, i)
        elif t == "rihtim":
            koy("z_rihtim", x, y, z)
            for i in range(4):
                if kom[i] == "su":
                    h = karma(x, y, 11 + i, tohum) % 6
                    koy("z_rihtim_baba" if h == 0 else "z_rihtim_halka" if h == 1 else "z_rihtim_kenar", x, y, z, i)
        elif t == "tarla":
            ax, ay = tarla_alan[(x, y)][:2]
            e = karma(ax, ay, 9, tohum) % 2                       # sıra yönü: 0 y boyunca, 1 x boyunca
            ekin = TARLA_TUR[karma(ax, ay, 10, tohum) % 3]
            a0, a2 = kom[e] == "tarla", kom[e + 2] == "tarla"
            if a0 and a2:
                koy("z_tarla_%s_tam" % ekin, x, y, z, e)
            elif a0:
                koy("z_tarla_%s_uc" % ekin, x, y, z, e + 2)
            elif a2:
                koy("z_tarla_%s_uc" % ekin, x, y, z, e)
            else:
                koy("z_tarla_%s_iki" % ekin, x, y, z, e)
            for i in range(4):
                if kom[i] != "tarla":
                    koy("z_tarla_kenar", x, y, z, i)
        elif t == "otopark":
            koy("z_otopark", x, y, z)
            ax, ay, x0, y0, x1, y1 = otopark_alan[(x, y)]
            w, h = x1 - x0 + 1, y1 - y0 + 1
            e = 1 if w > h else 0 if h > w else karma(ax, ay, 12, tohum) % 2   # 1: araç yolu x boyunca
            if e == 1:
                s_, r_, don, rol = x - x0, y - y0, 0, {0: "d0", 1: "i", 4: "i", 5: "d1"}
            else:
                s_, r_, don, rol = y - y0, x - x0, 1, {0: "d1", 1: "i", 4: "i", 5: "d0"}
            if r_ % 6 in rol:
                koy("z_otopark_%s_%d" % (rol[r_ % 6], s_ % 6), x, y, z, don)
            for i in range(4):
                if kom[i] is not None and kom[i] not in YOL_BAGLANTI:
                    koy("z_otopark_bordur", x, y, z, i)
        elif t == "tarh":
            koy("z_tarh_%d" % (karma(x, y, 8, tohum) % 2), x, y, z)
        elif t == "cit":
            koy("z_cim_0", x, y, z)
            koy("z_cit_orta", x, y, z)
            for i in range(4):
                if kom[i] == "cit":
                    koy("z_cit_kol", x, y, z, i)
        else:
            koy("z_cim_%d" % (karma(x, y, 1, tohum) % 3), x, y, z, karma(x, y, 2, tohum) % 4)
        # yükselti kenarları ve sahnenin dış eteği
        for i, (dx, dy) in enumerate(YON):
            v = hz.get((x + dx, y + dy))
            if v is None:
                koy("z_etek", x, y, z, i, z + ETEK)
            elif v[1] < k:
                koy("z_istinat" if t in SERT_ZEMIN else "z_yamac", x, y, z, i, (k - v[1]) * KADEME)
    return yerler


def _yer_ekle(g, yer, hafif=False):
    """Bir yerleşimi geometriye ekler (bina() ile aynı dönüşüm)."""
    ad, cx, cy, z, don, zs, kay, r, olcek, aci, ygrup, cam = yer
    pg = hafif_parca(ad) if hafif else parca_g(ad)
    ca, sa = math.cos(aci), math.sin(aci)
    pvn = getattr(pg, "vn", None)
    for f, mi in zip(pg.f, pg.fm):
        if _mevsim_atla(pg.mats[mi], r):
            continue
        if pvn:
            _normal_tasi(g, [pvn[i] for i in f], aci, don)
        pts = []
        for i in f:
            px, py, pz = pg.v[i]
            px, py, pz = px * olcek, py * olcek, pz * olcek
            if aci:
                px, py = px * ca - py * sa, px * sa + py * ca
            px, py = px + kay[0], py + kay[1]
            for _ in range(don):
                px, py = -py, px
            pts.append((cx + px, cy + py, z + pz * zs))
        g.yuz(pts, _renkli(pg.mats[mi], r, cam))
    g.sid += 1


def sahne_kademe(sh, x, y):
    for h in sh.get("zemin") or []:
        if h["x"] == x and h["y"] == y:
            return max(0, min(2, h.get("k", 0)))
    return 0


def sahne(sh, tasarimlar=None, gece=None):
    """Sahnenin tek geometrisi: zemin + binalar (tasarım adıyla; 5 × 5 arsanın ortası verilen hücrede, don × 90° döner) + süsler.
    g.cizgiler: kalem çizgileri. gece: (malzeme, bina sırası, açık mı) → malzeme adı çeviren işlev (gece önizlemesi)."""
    n = sh.get("n", 16)
    tasarimlar = tasarimlar or {t["ad"]: t for t in ornekler()}
    g = G(sh.get("ad", "sahne"))
    zg = G("zemin")
    for yer in zemin_yerlesim(sh):
        _yer_ekle(zg, yer)
    susler = sh.get("susler") or []
    if susler:
        sg = bina(dict(ad="sus", tohum=sh.get("tohum", 1), tur="konut", bloklar=[], susler=susler))
        svn = getattr(sg, "vn", None)
        for f, mi in zip(sg.f, sg.fm):
            if svn:
                _normal_tasi(zg, [svn[j] if j < len(svn) else None for j in f])
            zg.yuz([sg.v[j] for j in f], sg.mats[mi])
    cz = kenarlar(zg)
    zvn = getattr(zg, "vn", None)
    for f, mi in zip(zg.f, zg.fm):
        if zvn:
            _normal_tasi(g, [zvn[j] if j < len(zvn) else None for j in f])
        g.yuz([zg.v[j] for j in f], gece(zg.mats[mi], -1, True) if gece else zg.mats[mi])
    if gece:
        cz = [(a, b, "#15131f", w) for a, b, c, w in cz]
    for bi, b in enumerate(sh.get("binalar") or []):
        t = tasarimlar.get(b["tasarim"])
        if not t:
            continue
        acik = not b.get("kapali")
        bg = bina(t, gizle=GIZLI_GRUP if acik else ("Ic", "Ampul", "Poset"))
        ox, oy = sahne_merkezi(n, b["x"], b["y"])
        oz = sahne_kademe(sh, b["x"], b["y"]) * KADEME + KALDIRIM_Z
        don = b.get("don", 0) % 4

        def cevir(p):
            px, py = p[0], p[1]
            for _ in range(don):
                px, py = -py, px
            return (ox + px, oy + py, oz + p[2])
        bvn = getattr(bg, "vn", None)
        for f, mi in zip(bg.f, bg.fm):
            if bvn:
                _normal_tasi(g, [bvn[j] if j < len(bvn) else None for j in f], 0.0, don)
            g.yuz([cevir(bg.v[j]) for j in f], gece(bg.mats[mi], bi, acik) if gece else bg.mats[mi])
        cz += [(cevir(a), cevir(b2), "#15131f" if gece else c, w) for a, b2, c, w in bg.cizgiler]
    g.cizgiler = cz
    return g


def _dikdortgen(x0, x1, y0, y1, t, k=0):
    return [dict(x=x, y=y, t=t, k=k) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def _zemin_birlestir(*parcalar):
    """Sonraki boya öncekinin üstüne yazar."""
    d = {}
    for l in parcalar:
        for h in l:
            d[(h["x"], h["y"])] = h
    return [d[k] for k in sorted(d)]


def _b(tasarim, x, y, don=0, kapali=False):
    v = dict(tasarim=tasarim, x=x, y=y, don=don)
    if kapali:
        v["kapali"] = True
    return v


def _sira(ad, x0, x1, y, aci=0.0):
    """Hücre ortalarına dizilmiş süsler (x0…x1 hücreleri, y sabit; sahne metresi). 16 hücrelik sahne için."""
    return [_sus(ad, (x - 7.5) * HUCRE, y, aci) for x in range(x0, x1 + 1)]


def sahneler():
    """Örnek sahneler (16 × 16 hücre = 44,8 m). y = 0 ön (kameraya yakın). v6: Londra."""
    S = []
    # 1) Kasaba meydanı: ortada arnavut kaldırımı meydan + çeşme, çevresinde yol, dükkânlar, köşede demir korkuluklu park
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 6, 7, "yol"), _dikdortgen(5, 6, 0, 15, "yol"),
        _dikdortgen(7, 15, 8, 15, "kaldirim"), _dikdortgen(7, 12, 0, 5, "meydan"), _dikdortgen(0, 4, 8, 15, "kaldirim"),
        _dikdortgen(13, 15, 0, 5, "cim"), _dikdortgen(0, 4, 0, 5, "cim"), _dikdortgen(1, 3, 2, 2, "patika"), _dikdortgen(2, 2, 0, 5, "patika"),
        _dikdortgen(3, 4, 4, 5, "tarh"), _dikdortgen(13, 15, 4, 5, "tarh"))
    S.append(dict(ad="kasaba_meydani", n=16, tohum=3, zemin=z,
                  binalar=[_b("burger_queen", 8, 10), _b("starbocks", 12, 10), _b("books", 2, 10), _b("pastel_kuleler", 2, 14, kapali=True),
                           _b("old_pub", 8, 14), _b("dutch_gable", 13, 14), _b("flowers", 14, 2, 3)],
                  susler=[_sus("cesme", 5.6, -12.6), _sus("bank", 2.8, -15.2, 0), _sus("bank", 8.4, -15.2, 0), _sus("sokak_lambasi", -1.0, -6.6),
                          _sus("sokak_lambasi", 13.0, -6.6), _sus("agac_cinar_1", -18.5, -13.0), _sus("agac_cinar_2", -11.0, -19.0),
                          _sus("agac_cinar_3", -11.5, -10.5, 0, 0.85), _sus("bank", -15.2, -16.0, 90), _sus("agac_cinar_1", 18.5, -17.0), _sus("masa", 10.0, -9.0),
                          _sus("cop_kutusu", -1.6, -10.2), _sus("heykel", 12.4, -16.5), _sus("telefon_kulubesi", -0.4, -16.6), _sus("posta_kutusu", -0.4, -14.6),
                          _sus("belisha", -9.6, -6.6), _sus("belisha", -3.0, -6.6), _sus("belisha", -9.6, 1.4), _sus("bollard", -0.8, -12.4), _sus("bollard", -0.8, -8.6)]
                  + _sira("demir_korkuluk", 0, 4, -6.9) ))
    # 2) Nehir kenarı (Thames): önde su, rıhtım kaldırımı, arkada Georgian sıra evler ve balıkçı; rıhtımda lambalar
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 2, 4, "su"), _dikdortgen(0, 15, 5, 6, "kaldirim"), _dikdortgen(0, 15, 7, 8, "yol"), _dikdortgen(0, 15, 9, 15, "kaldirim"),
        _dikdortgen(0, 15, 0, 1, "cim"), _dikdortgen(10, 11, 0, 8, "yol"), _dikdortgen(10, 11, 2, 4, "meydan"), _dikdortgen(13, 15, 12, 15, "cim"),
        _dikdortgen(0, 2, 0, 0, "tarh"))
    S.append(dict(ad="nehir_kenari", n=16, tohum=5, zemin=z,
                  binalar=[_b("terrace_houses", 2, 11), _b("fish_ships", 7, 11), _b("dutch_gable", 12, 11, kapali=True), _b("fachwerk_ev", 14, 14)],
                  susler=[_sus("kayik", -14.0, -14.2, 80), _sus("kayik", 2.0, -13.6, 100), _sus("iskele", -6.0, -9.8), _sus("sokak_lambasi", -18.0, -7.6),
                          _sus("sokak_lambasi", -4.0, -7.6), _sus("bank", -11.0, -7.4, 180), _sus("agac_cinar_1", -19.5, -20.0), _sus("agac_cinar_2", -8.0, -20.5),
                          _sus("agac_cinar_3", 18.0, -20.0), _sus("fici", 1.0, -7.0), _sus("kasalar", 3.4, -6.8), _sus("bisiklet_park", 17.0, -7.2),
                          _sus("telefon_kulubesi", 4.6, 3.4), _sus("posta_kutusu", 13.4, 3.2), _sus("bollard", -14.5, -4.0), _sus("bollard", -11.5, -4.0), _sus("bollard", -8.5, -4.0)]))
    # 3) Banliyö sokağı: ortada yol, iki yanında cumbalı ikiz evler, çit bitkileri, çınarlar
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 7, 8, "yol"), _dikdortgen(0, 15, 6, 6, "kaldirim"), _dikdortgen(0, 15, 9, 9, "kaldirim"),
        _dikdortgen(0, 1, 0, 1, "tarh"), _dikdortgen(14, 15, 0, 1, "tarh"), _dikdortgen(5, 5, 12, 15, "cit"), _dikdortgen(11, 11, 12, 15, "cit"))
    S.append(dict(ad="banliyo_sokagi", n=16, tohum=7, zemin=z,
                  binalar=[_b("bahceli_ev", 2, 12), _b("kucuk_ev", 8, 13), _b("fachwerk_ev", 13, 13), _b("kucuk_ev", 3, 2, 2), _b("bahceli_ev", 12, 3, 2)],
                  susler=[_sus("sokak_lambasi", -15.0, 4.4), _sus("sokak_lambasi", 5.0, 4.4), _sus("posta_kutusu", -9.0, 4.6), _sus("agac_cinar_1", -1.0, 17.0),
                          _sus("agac_cinar_2", 20.0, 17.5), _sus("agac_cinar_3", -2.0, -17.0), _sus("agac_meyve_2", 3.5, -19.0), _sus("durak", 11.0, -3.6, 180),
                          _sus("cop_kutusu", 6.6, -3.4), _sus("telefon_kulubesi", 17.5, 4.6), _sus("agac_cinar_2", -19.0, -3.6, 0, 0.8), _sus("agac_cinar_1", 0.0, -3.6, 0, 0.8)]))
    # 4) Tepe kasabası: arkada iki kademe yükselen teraslar (istinat duvarı, yamaç), önde yol ve su
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 0, 1, "su"), _dikdortgen(0, 15, 2, 2, "kaldirim"), _dikdortgen(0, 15, 3, 4, "yol"), _dikdortgen(0, 15, 5, 9, "kaldirim"),
        _dikdortgen(0, 15, 10, 15, "cim", 1), _dikdortgen(0, 6, 10, 15, "meydan", 1), _dikdortgen(9, 15, 13, 15, "cim", 2), _dikdortgen(7, 8, 10, 12, "tarh", 1),
        _dikdortgen(12, 13, 5, 9, "cim"), _dikdortgen(12, 12, 5, 9, "cit"))
    S.append(dict(ad="tepe_kasabasi", n=16, tohum=9, zemin=z,
                  binalar=[_b("town_hall", 3, 13), _b("tas_kule", 12, 14), _b("bakery", 2, 7), _b("pharmacy", 8, 7), _b("kemerli_gecit", 13, 8)],
                  susler=[_sus("agac_cinar_1", 8.0, 8.0), _sus("agac_cinar_2", 20.0, 9.0), _sus("agac_meyve_1", 16.0, 14.0), _sus("sokak_lambasi", -8.0, -15.4),
                          _sus("sokak_lambasi", 8.0, -15.4), _sus("bank", 0.0, -15.6, 180), _sus("kayik", -12.0, -20.4, 90), _sus("posta_kutusu", 3.0, -6.6),
                          _sus("telefon_kulubesi", -9.5, -6.4)]))
    # 5) Georgian meydanı (garden square): ortada demir korkuluklu, çınarlı bahçe; üç yanında sıra evler, önde sokak
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 0, 15, "kaldirim"), _dikdortgen(4, 11, 4, 11, "yol"), _dikdortgen(5, 10, 5, 10, "cim"),
        _dikdortgen(0, 15, 4, 4, "yol"), _dikdortgen(4, 4, 0, 3, "yol"), _dikdortgen(11, 11, 0, 3, "yol"),
        _dikdortgen(7, 7, 5, 10, "patika"), _dikdortgen(5, 10, 8, 8, "patika"), _dikdortgen(0, 0, 5, 15, "cim"), _dikdortgen(15, 15, 5, 15, "cim"),
        _dikdortgen(5, 10, 0, 1, "meydan"), _dikdortgen(6, 6, 6, 6, "tarh"), _dikdortgen(9, 9, 9, 9, "tarh"))
    kor = []
    for i in range(5, 11):
        u = (i - 7.5) * HUCRE
        kor.append(_sus("demir_kapi" if i == 7 else "demir_korkuluk", u, -8.25))
        kor.append(_sus("demir_kapi" if i == 7 else "demir_korkuluk", u, 8.25, 180))
        kor.append(_sus("demir_kapi" if i == 8 else "demir_korkuluk", -8.25, u, -90))
        kor.append(_sus("demir_kapi" if i == 8 else "demir_korkuluk", 8.25, u, 90))
    S.append(dict(ad="georgian_meydan", n=16, tohum=11, zemin=z,
                  binalar=[_b("kaideli_ev", 2, 14), _b("terrace_houses", 7, 14), _b("kaideli_ev", 12, 14),
                           _b("terrace_houses", 1, 10, 1), _b("terrace_houses", 14, 10, 3), _b("kemerli_gecit", 1, 2, 1), _b("kemerli_gecit", 14, 2, 3)],
                  susler=kor + [_sus("agac_cinar_1", -5.6, -5.4), _sus("agac_mese_1", 5.8, -5.2), _sus("agac_kestane_1", -5.4, 5.6), _sus("agac_cinar_3", 5.6, 5.8),
                                _sus("agac_cinar_2", 4.6, -0.4, 0, 0.8), _sus("bank", -3.0, 2.6, 180), _sus("bank", 3.4, 2.6, 180), _sus("bank", -0.6, -4.4, 90),
                                _sus("cali_ortanca", -6.6, 0.6), _sus("cali_simsir", 6.8, 2.6), _sus("cali_lavanta", 2.6, 6.8), _sus("cali_ortanca", -2.6, 6.6), _sus("heykel", 2.6, -2.4, 0, 0.8),
                                _sus("sokak_lambasi", -12.4, -12.4), _sus("sokak_lambasi", 12.4, -12.4), _sus("sokak_lambasi", -12.4, 12.3), _sus("sokak_lambasi", 12.4, 12.3),
                                _sus("telefon_kulubesi", 0.6, -18.4), _sus("posta_kutusu", -1.4, -18.2), _sus("bank", -5.6, -19.0), _sus("bank", 6.4, -19.0),
                                _sus("belisha", -6.9, -12.6), _sus("belisha", 6.9, -12.6), _sus("belisha", -6.9, -7.2), _sus("belisha", 6.9, -7.2),
                                _sus("agac_cinar_3", -4.0, -20.6, 0, 0.85), _sus("agac_cinar_1", 4.4, -20.8, 0, 0.85),
                                _sus("bollard", -7.4, -14.6), _sus("bollard", -3.6, -14.6), _sus("bollard", 0.2, -14.6), _sus("bollard", 4.0, -14.6), _sus("bollard", 7.4, -14.6)]))
    # 6) High street: iki şeritli ana cadde, arkada Victoria tarzı dükkân sırası ve pub; kavşakta zebra geçidi ve Belisha
    #    fenerleri; önde otobüs durağı, posta kutusu, telefon kulübesi, büfe, küçük yeşil alan
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 0, 15, "kaldirim"), _dikdortgen(0, 15, 6, 7, "yol"), _dikdortgen(8, 8, 0, 15, "yol"),
        _dikdortgen(0, 7, 11, 15, "cim"), _dikdortgen(9, 15, 11, 15, "cim"), _dikdortgen(0, 3, 0, 2, "cim"), _dikdortgen(12, 15, 0, 1, "meydan"),
        _dikdortgen(0, 0, 0, 2, "cit"), _dikdortgen(0, 3, 0, 0, "cit"), _dikdortgen(1, 2, 1, 1, "tarh"))
    S.append(dict(ad="high_street", n=16, tohum=13, zemin=z,
                  binalar=[_b("burger_queen", 1, 10), _b("pizza_hat", 4, 10), _b("old_pub", 6, 10), _b("books", 10, 10), _b("market_24", 12, 10),
                           _b("bakery", 15, 10), _b("snack_bar", 12, 2, 2)],
                  susler=[_sus("durak", -11.0, -5.4, 180), _sus("posta_kutusu", -4.4, -5.6), _sus("telefon_kulubesi", 4.4, -6.0), _sus("cop_kutusu", -6.2, -5.4),
                          _sus("sokak_lambasi", -17.0, -4.5), _sus("sokak_lambasi", -2.6, -4.5), _sus("sokak_lambasi", 4.4, 1.5), _sus("sokak_lambasi", 18.0, 1.5),
                          _sus("sokak_lambasi", -11.0, 1.5), _sus("sokak_lambasi", 12.0, -4.5),
                          _sus("belisha", -2.8, -4.5), _sus("belisha", -2.8, 1.5), _sus("belisha", 4.3, -4.5), _sus("belisha", 4.3, 1.5),
                          _sus("bollard", -1.6, -5.6), _sus("bollard", -1.6, -7.6), _sus("bollard", 3.2, -5.6), _sus("bollard", 3.2, -7.6),
                          _sus("agac_cinar_1", -15.4, -17.4), _sus("agac_cinar_2", 7.5, -11.5, 0, 0.85), _sus("agac_cinar_3", 19.6, -9.0, 0, 0.85),
                          _sus("bank", -15.5, -12.2, 180), _sus("bank", 15.0, -6.0), _sus("masa", 9.5, -17.5), _sus("masa", 15.5, -19.0, 40),
                          _sus("bisiklet_park", -8.0, -9.0), _sus("agac_mese_2", -12.0, 17.5), _sus("agac_ihlamur_1", 8.0, 18.0), _sus("agac_hus_1", 17.5, 16.0), _sus("agac_hus_2", 14.5, 18.5),
                          _sus("agac_genc_1", -14.0, 1.9), _sus("agac_genc_2", -6.2, 1.9), _sus("agac_genc_1", 9.6, 1.9), _sus("agac_genc_2", 15.4, 1.9),
                          _sus("cali_1", -19.0, 13.0), _sus("cali_3", 5.5, 13.0),
                          _sus("agac_cinar_3", -9.0, -14.5, 0, 0.9), _sus("agac_cinar_2", -4.5, -19.0, 0, 0.85), _sus("bank", -9.0, -17.4, 180),
                          _sus("cicek_kovalari", 10.4, 2.6), _sus("menu_panosu", -6.5, 2.4)]))
    # 7) u359 (C2-b) Londra örneği: önde nehir ve granit harpuştalı rıhtım, rıhtım boyunca iki şeritli cadde; ortada T kavşağıyla
    #    kuzeye giden sokak (ağzında yol ver çizgisi, caddede zebra). Caddeye bakan sıra evler ve köşe dükkânı, sokağın öbür yanında
    #    küçük meydana bakan pub. Arkada perakende parkı ile benzinlik ortak otoparkın araç yoluna, Sparx Express kendi otoparkına
    #    bakar; en arkada tarla şeridi. Donatı yok (YENI_SEHIR.md: şimdilik yalnız bina ve zemin).
    z = _zemin_birlestir(
        _dikdortgen(0, 15, 0, 1, "su"), _dikdortgen(0, 15, 2, 2, "rihtim"), _dikdortgen(0, 15, 3, 4, "yol"),
        _dikdortgen(0, 15, 5, 5, "kaldirim"), _dikdortgen(9, 9, 5, 15, "yol"), _dikdortgen(8, 8, 5, 15, "kaldirim"), _dikdortgen(10, 10, 5, 15, "kaldirim"),
        _dikdortgen(0, 4, 6, 6, "kaldirim"),                                   # sıra evlerin ön alanı
        _dikdortgen(11, 15, 5, 6, "meydan"),                                   # pubın önündeki küçük meydan
        _dikdortgen(0, 4, 8, 10, "otopark"), _dikdortgen(5, 8, 10, 10, "otopark"),   # perakende parkı + benzinlik: araç yolu sokağa açılır
        _dikdortgen(5, 8, 11, 13, "kaldirim"),                                 # benzinlik sahası (beton)
        _dikdortgen(11, 15, 10, 12, "otopark"), _dikdortgen(10, 10, 12, 12, "otopark"),   # Sparx otoparkı, girişi sokaktan
        _dikdortgen(0, 4, 14, 15, "tarla"))
    S.append(dict(ad="londra_ornek", n=16, tohum=17, zemin=z,
                  binalar=[_b("terrace_houses", 2, 7), _b("corner_shop", 6, 8), _b("old_pub", 13, 8),
                           _b("retail_park", 2, 12), _b("go_fuel", 6, 13), _b("sparx_express", 13, 14)],
                  susler=[]))
    return S


def sahne_json_yaz(klasor):
    os.makedirs(klasor, exist_ok=True)
    for sh in sahneler():
        with open(os.path.join(klasor, "sahne_%s.json" % sh["ad"]), "w", encoding="utf-8") as f:
            json.dump(sh, f, ensure_ascii=False, separators=(",", ":"))
    print("YAZILDI", klasor, len(sahneler()), "sahne")


def _unity_parca(ad, g):
    """Parçayı Unity'nin okuyacağı düz listelere çevirir. Koordinatlar MODEL ekseninde (metre, Z yukarı, ön −Y) kalır:
    eksen çevirisini C# tarafı yapar. Yüzler üçgenlenir; her malzeme bir alt-mesh."""
    v = []
    alt = {}
    vn = getattr(g, "vn", None)
    kaynak = {}          # yumuşak (g.vn'si olan) köşeler konuma göre paylaşılır: Unity normalleri yumuşak hesaplar, dosya küçülür
    ilk = {}             # yüz → ilk köşesinin dizini (u101: kanatların köşe aralığı)
    for f, mi in zip(g.f, g.fm):
        sira = []
        ilk[id(f)] = len(v) // 3
        for i in f:
            p = g.v[i]
            hb = 2 if "_Yaprak_" in g.mats[mi] else 3        # tek tek yapraklar: santimetre yeter (dosya küçük kalsın)
            q = (round(p[0], hb), round(p[1], hb), round(p[2], hb))
            if vn and i < len(vn) and vn[i] is not None:
                k = ("_Kabuk_" in g.mats[mi],) + q
                j = kaynak.get(k)
                if j is None:
                    j = kaynak[k] = len(v) // 3
                    v += list(q)
            else:
                j = len(v) // 3
                v += [round(p[0], 4), round(p[1], 4), round(p[2], 4)]
            sira.append(j)
        uc = alt.setdefault(g.mats[mi], [])
        for i in range(1, len(sira) - 1):
            a, b, c = sira[0], sira[i], sira[i + 1]
            if len({a, b, c}) < 3:
                continue
            # yuvarlamadan sonra alanı sıfıra inen (köşeleri bir doğruya düşen) üçgen atlanır: normali sıfır olur,
            # gölgelendiricide NaN verir, bloom / alan derinliği onu büyük siyah dairelere çevirir
            pa, pb, pc = v[a * 3:a * 3 + 3], v[b * 3:b * 3 + 3], v[c * 3:c * 3 + 3]
            n = B.cross(B.sub(pb, pa), B.sub(pc, pa))
            if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-10:
                continue
            uc += [a, b, c]
    grup, aciklama, hedef = PARCA_BILGI[ad]
    d = dict(ad=ad, grup=grup, aciklama=aciklama, hedef=hedef, kucuk=bool(kucuk(ad)), sinir=IC_SINIR.get(ad, 0), v=v, alt=[dict(malzeme=m, uc=u) for m, u in alt.items()])
    if ad in PARCA_CAPA:
        d["capa"] = list(PARCA_CAPA[ad])       # bayrağın / dönen parçanın çapası kökte değilse (model x, y)
    kl = getattr(g, "kanat", None)
    if kl and not vn:
        # u101: açılan kanatlar, kanat başına 6 sayı [tip, v0, v1, a, b, c] (dosya başındaki "YAŞAYAN ŞEHİR" notu)
        duz = []
        for tip, yuzler, (a, b, c) in kl:
            v0 = min(ilk[id(f)] for f in yuzler)
            v1 = max(ilk[id(f)] + len(f) for f in yuzler)
            assert v1 - v0 == sum(len(f) for f in yuzler), "kanat yüzleri art arda değil: " + ad
            duz += [tip, v0, v1, round(a, 4), round(b, 4), round(c, 4)]
        d["kanat"] = duz
    return d


# Çevre parçaları ayrı dosyalara yazılır (grup → dosya): tek dosya 10 MB sınırını aşıyordu. C#: AtolyeKurucu.EkDosyalar
EK_DOSYA = {"agac": "pastel_agac.json", "cevre": "pastel_cevre.json"}
BOYUT_SINIRI = 10 * 1024 * 1024    # depo kuralı: 10 MB'tan büyük dosya yok (Git LFS kullanılmıyor)


def json_yaz(yol):
    """Parça kütüphanesini üç dosyaya yazar: bina parçaları + tablolar (pastel_parcalar.json), ağaç ve çalılar
    (pastel_agac.json), sokak donatıları ile park / nehir öğeleri (pastel_cevre.json). Unity üçünü okuyup birleştirir
    (AtolyeKurucu.Yukle)."""
    ek_mi = lambda ad: PARCA_BILGI[ad][0] in EK_DOSYA
    parcalar = [_unity_parca(ad, parca_g(ad)) for ad in PARCA if not ek_mi(ad)]
    hafifler = [_unity_parca(ad, hafif_parca(ad)) for ad in PARCA if not ek_mi(ad)]
    veri = dict(surum=6, uzaklar=[], kisRengi=KIS_RENGI, tarzAd=TARZ_AD, uslupTaban=USLUP_TABAN, usluplar=USLUPLAR, hucre=HUCRE, kat=KAT, zeminKat=ZEMIN_KAT, yuksekZeminGrup=YUKSEK_ZEMIN_GRUP, yuksekZeminUslup=YUKSEK_ZEMIN_USLUP, izgara=IZGARA, duvarRenk=DUVAR_RENK, catiRenk=CATI_RENK, vurguRenk=VURGU_RENK,
                tenteRenk=TENTE_RENK, yaprakRenk=YAPRAK_RENK, icSinir=IC_SINIR_VARSAYILAN, icYedek=IC_YEDEK,
                kademe=KADEME, etek=ETEK, kaldirimZ=KALDIRIM_Z, zeminTur=[dict(ad=a, etiket=e) for a, e in ZEMIN_TUR], sertZemin=list(SERT_ZEMIN), catiTarz=CATI_TARZ_AD, turler=TURLER, parcalar=parcalar, hafifler=hafifler)
    dosyalar = [(yol, veri)]
    for grup, dosya in EK_DOSYA.items():
        adlar = [ad for ad in PARCA if PARCA_BILGI[ad][0] == grup]
        dosyalar.append((os.path.join(os.path.dirname(yol), dosya),
                         dict(surum=6, parcalar=[_unity_parca(ad, parca_g(ad)) for ad in adlar], hafifler=[_unity_parca(ad, hafif_parca(ad)) for ad in adlar],
                              uzaklar=[_unity_parca(ad, uzak_parca(ad)) for ad in adlar if ad in PARCA_UZAK])))      # en uzak görünüm (yalnız ağaç ve çalılar)
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    for y, v in dosyalar:
        with open(y, "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, separators=(",", ":"))
        boy = os.path.getsize(y)
        print("YAZILDI", y, "%d parca, %.0f KB" % (len(v["parcalar"]), boy / 1024.0))
        if boy > BOYUT_SINIRI:
            print("UYARI: %s 10 MB sınırını aşıyor (%.1f MB): parçaları sadeleştir ya da bir dosyaya daha böl" % (y, boy / 1048576.0))
    print("%d tur, ucgen (yakin / hafif): %d / %d" % (len(TURLER), sum(parca_g(ad).ucgen() for ad in PARCA), sum(hafif_parca(ad).ucgen() for ad in PARCA)))


def ornek_json_yaz(klasor):
    os.makedirs(klasor, exist_ok=True)
    for t in ornekler():
        with open(os.path.join(klasor, "atolye_%s.json" % t["ad"]), "w", encoding="utf-8") as f:
            json.dump(t, f, ensure_ascii=False, indent=1)
    print("YAZILDI", klasor, len(ornekler()), "ornek")


def depo_koku():
    kok = os.environ.get("KURYE_TYCOON_KOK")
    if kok:
        return kok
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(B.__file__)), "..", ".."))


# ================================== ÖNİZLEME ==================================
ARKA = (244, 238, 226)


def _kirp(im, boy, arka=ARKA):
    from PIL import Image, ImageChops
    fark = ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, arka)).convert("L").point(lambda p: 255 if p > 10 else 0)
    k = fark.getbbox()
    if not k:
        return im.resize((boy, boy))
    w = max(k[2] - k[0], k[3] - k[1]) * 1.08
    cx, cy = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
    kare = Image.new("RGB", (int(w), int(w)), arka)
    kare.paste(im, (int(w / 2 - cx), int(w / 2 - cy)))
    return kare.resize((boy, boy), Image.LANCZOS)


# u351: önizleme oyundaki gerçekçi paletle (GercekciMalzeme.cs: Renk). Pembe / mint / lila cepheler önizlemede de sıva ya da taş
# görünür; eski pastel önizleme için KURYE_ONIZLEME_PASTEL=1.
ONIZLEME_GERCEKCI = os.environ.get("KURYE_ONIZLEME_PASTEL", "") != "1"
_GM = {"TuglaSari": ("#B8986A", "#AE8E62", "#C2A476"), "TuglaKirmizi": ("#9A5440", "#8E4C3A", "#A65E48"),
       "Siva": ("#E9E4D8", "#E6DCC6", "#DDD6C8", "#EFEBE2"), "Tas": ("#D6CFC0", "#CFC6B4", "#DCD5C6"),
       "Arduvaz": ("#4A4F58", "#535860", "#454A52"), "Kiremit": ("#8E4A35", "#9A5540", "#7F4330"),
       "Vurgu": ("#1F2A44", "#1F3A2E", "#1B1C1E", "#4A1C22", "#2E3B33")}


def gercekci_hex(ad, hexv):
    """GercekciMalzeme.Renk'in Python karşılığı (yalnız önizleme; seçim karması C#'takiyle aynı)."""
    if not ad.startswith("Pastel_"):
        return hexv
    e = ad[7:].split("_")[0]
    if e.startswith("Cam"):
        e = "Cam"
    h6 = hexv.lstrip("#")
    r, g_, b = (int(h6[i:i + 2], 16) for i in (0, 2, 4))
    import colorsys
    hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g_ / 255.0, b / 255.0)
    hd = hh * 360.0
    k = ((r * 73856093) ^ (g_ * 19349663) ^ (b * 83492791)) & 0x7fffffff

    def sec(p):
        return _GM[p][k % len(_GM[p])]
    if e in ("Duvar", "Tugla"):
        if ss > 0.22 and vv < 0.85 and (hd < 22 or hd > 340):
            return sec("TuglaKirmizi")
        if ss > 0.22 and vv < 0.85 and 22 <= hd < 55:
            return sec("TuglaSari")
        if vv > 0.8 and ss < 0.25:
            return sec("Siva")
        return sec("Siva") if k % 2 == 0 else sec("Tas")
    if e == "Siva":
        return sec("Siva")
    if e in ("Tas", "Silme"):
        return sec("Tas")
    if e == "Cati":
        return sec("Kiremit") if (hd < 40 or hd > 340) and ss > 0.3 else sec("Arduvaz")
    if e == "Kursun":
        return "#7C8286"
    if e in ("Vurgu", "Kepenk", "Panel"):
        return sec("Vurgu")
    if e in ("Cam", "Vitrin"):
        return "#2B3440"
    # u359: zemin etiketleri (GercekciMalzeme.Renk, u358 C2-a + u359 C2-b; desenler önizlemede yok, yalnız taban renkleri)
    if e == "Cim":
        return "#869A5E" if vv > 0.895 else "#7F9459" if vv > 0.85 else "#788D53" if vv > 0.805 else "#71874F"
    if e == "Asfalt":
        return "#3C3C3F" if vv > 0.59 else "#333336"
    if e == "Kaldirim":
        return "#A6A39C" if vv > 0.875 else "#A09D96"
    if e == "Meydan":
        return ("#8C8378", "#837A70", "#958C80", "#7C746A")[k % 4]
    if e in ("Toprak", "Patika"):
        return "#B49A76" if vv > 0.81 else "#A38968" if vv > 0.65 else "#6E5644"
    if e == "Su":
        return "#4D6B66"
    if e == "Serit":
        return "#E2BC3A" if ss > 0.35 and 30 < hd < 70 else "#EEEDE8"
    if e == "Bordur":
        return ("#8E8D89", "#979591", "#86857F")[k % 3]
    if e == "Tarla":
        return "#9C7350" if vv > 0.59 else "#8E6440" if vv > 0.5 else "#6E4A2E"
    if e == "Ekin":
        if hd < 70:
            return "#E8C766" if vv > 0.895 else "#E2BE52"
        return "#79AD4A" if vv > 0.65 else "#5E9A3C"
    return hexv


def _ciz(g, boy, az=32, el=27, cizgiler=None):
    from bolge_onizleme import render
    renkler = {ad: gercekci_hex(ad, hx) for ad, hx in HEX.items()} if ONIZLEME_GERCEKCI else HEX
    im = render(g, renkler, size=int(boy * 1.5), az=az, el=el, arka=ARKA, kenar=0.12, pastel=True,
                cizgiler=cizgiler if cizgiler is not None else getattr(g, "cizgiler", None) or kenarlar(g))
    return _kirp(im, boy)


def _kolaj(resimler, adlar, sutun, boy, yol):
    from PIL import Image, ImageDraw
    satir = (len(resimler) + sutun - 1) // sutun
    k = Image.new("RGB", (sutun * boy, satir * (boy + 26)), ARKA)
    d = ImageDraw.Draw(k)
    for i, im in enumerate(resimler):
        k.paste(im, ((i % sutun) * boy, (i // sutun) * (boy + 26)))
        d.text(((i % sutun) * boy + 8, (i // sutun) * (boy + 26) + boy + 6), adlar[i], fill=(70, 60, 70))
    k.save(yol, quality=90)
    print(yol)


def _tek(ad, renk=0, olcek=1.0):
    return dict(ad=ad, tohum=1, tur="konut", bloklar=[], susler=[_sus(ad, 0, 0, 0, olcek, renk)])


def onizleme(klasor, sec=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(B.__file__)))
    os.makedirs(klasor, exist_ok=True)
    orn = ornekler()
    if not sec or "turler" in sec:
        res, adlar = [], []
        for t in orn:
            g = bina(t)
            if not g.v:
                print("%-18s bos (yalniz cevre ogesi vardi; YALNIZ_BINA)" % t["ad"])
                continue
            h = bina(t, hafif=True)
            print("%-18s %6d ucgen + %5d cizgi (hafif %5d + %4d)" % (t["ad"], g.ucgen(), len(g.cizgiler), h.ucgen(), len(h.cizgiler)))
            im = _ciz(g, 620)
            im.save(os.path.join(klasor, "ornek_%s.png" % t["ad"]))
            res.append(im)
            adlar.append("%s  [%s]" % (t["ad"], TUR[t["tur"]]["etiket"]))
        _kolaj(res, adlar, 7, 620, os.path.join(klasor, "turler_kolaj.jpg"))
    if not sec or "cevre" in sec:
        res, adlar = [], []
        for ad in PARCA:
            if PARCA_BILGI[ad][0] not in ("agac", "cevre"):
                continue
            g = bina(_tek(ad, 3 if ad in ("agac_yuvarlak_3", "agac_meyve_2") else 0))
            res.append(_ciz(g, 300, 28, 22))
            adlar.append("%s (%d / %d)" % (ad, parca_g(ad).ucgen(), hafif_parca(ad).ucgen()))
        for i, hx in enumerate(YAPRAK_RENK):                       # mevsim renkleri
            res.append(_ciz(bina(_tek("agac_yuvarlak_1", i)), 300, 28, 22))
            adlar.append("agac_yuvarlak_1, renk %d" % i)
        _kolaj(res, adlar, 9, 300, os.path.join(klasor, "cevre_kolaj.jpg"))
    if not sec or "parcalar" in sec:
        res, adlar = [], []
        for ad in PARCA:
            if PARCA_BILGI[ad][0] in ("agac", "cevre", "harf"):
                continue
            g = parca_g(ad)
            res.append(_ciz(g, 240, 28, 22, kenarlar(g)))
            adlar.append("%s (%d)" % (ad, g.ucgen()))
        _kolaj(res, adlar, 10, 240, os.path.join(klasor, "parca_katalogu.jpg"))
    if not sec or "kasaba" in sec:
        # referans benzeri kasaba: örnek binalar iki sokak boyunca, aralarda ağaç ve dekor
        sec_ad = ["pastel_kuleler", "starbocks", "dutch_gable", "town_hall", "fachwerk_ev", "burger_queen", "tas_kule", "bahceli_ev",
                  "villa_gourmet", "kemerli_gecit", "books", "park_kosesi", "terrace_houses", "flowers", "kaideli_ev", "old_pub"]
        ad2 = {t["ad"]: t for t in orn}
        sokak = G("kasaba")
        cz = []
        for i, ad in enumerate(sec_ad):
            g = bina(ad2[ad])
            ox, oy = (i % 4) * 15.5, -(i // 4) * 17.0
            for f, mi in zip(g.f, g.fm):
                sokak.yuz([(g.v[j][0] + ox, g.v[j][1] + oy, g.v[j][2]) for j in f], g.mats[mi])
            cz += [((a[0] + ox, a[1] + oy, a[2]), (b[0] + ox, b[1] + oy, b[2]), c) for a, b, c in g.cizgiler]
        zemin, yol = PM("Zemin", "#dfe6c8"), PM("Zemin", "#e9dfc9")
        kutu(sokak, -9, 56, -60, 9, -0.25, -0.05, zemin)
        for r in range(4):
            kutu(sokak, -9, 56, -r * 17.0 - 9.3, -r * 17.0 - 7.6, -0.05, -0.02, yol)
        from bolge_onizleme import render
        im = render(sokak, HEX, size=3000, az=30, el=31, arka=ARKA, pastel=True, cizgiler=cz)
        _kirp(im, 2400).save(os.path.join(klasor, "kasaba.jpg"), quality=90)
        print(os.path.join(klasor, "kasaba.jpg"))


    if not sec or "ic" in sec:
        # çatısı kalkmış, kameraya bakan iki duvarı inmiş iç görünümler
        ad2 = {t["ad"]: t for t in orn}
        sec_ad = [a for a in ("sparx_express", "burger_queen", "old_pub", "starbocks", "pharmacy", "hospital", "fire_station", "library",
                              "pizza_hat", "bakery", "butcher", "flowers", "books", "sushi_samurai", "school", "depot", "garage", "factory",
                              "town_hall", "grand_hotel", "market_hall", "opera", "department_store", "fachwerk_ev") if a in ad2]
        res, adlar = [], []
        for ad in sec_ad:
            g = bina(ad2[ad], gizle=("Cati", "Duvar_On", "Duvar_Sag", "Kepenk"))
            res.append(_ciz(g, 700, 32, 38))
            adlar.append("%s  [%s]" % (ad, TUR[ad2[ad]["tur"]]["etiket"]))
        _kolaj(res[:8], adlar[:8], 4, 700, os.path.join(klasor, "ic_mekan_kolaj.jpg"))
        _kolaj(res, adlar, 6, 700, os.path.join(klasor, "ic_mekan_hepsi.jpg"))
    if sec and "acik" in sec:
        # u101: açılan kapı ve pencereler. Parçalar kapalı / açık yan yana; örnek binalar kapılar açık, pencerelerin %45'i açık
        res, adlar = [], []
        for ad in PARCA:
            g = parca_g(ad)
            if not getattr(g, "kanat", None):
                continue
            res.append(_ciz(g, 360, 28, 22, kenarlar(g)))
            adlar.append("%s (kapali)" % ad)
            a = kanat_ac(g, 1.0, lambda no: 1.0)
            res.append(_ciz(a, 360, 28, 22, kenarlar(a)))
            adlar.append("%s (acik, %d kanat)" % (ad, len(g.kanat)))
        _kolaj(res, adlar, 8, 360, os.path.join(klasor, "acik_parcalar.jpg"))
        ad2 = {t["ad"]: t for t in orn}
        res, adlar = [], []
        for ad in ("terrace_houses", "bahceli_ev", "burger_queen", "sparx_express", "old_pub", "fachwerk_ev", "town_hall", "books"):
            if ad not in ad2:
                continue
            for etiket, ack in (("kapali", None), ("acik", (1.0, 0.45))):
                g = bina(ad2[ad], acik=ack)
                im = _ciz(g, 700, 24, 16)
                im.save(os.path.join(klasor, "acik_%s_%s.png" % (ad, etiket)))
                res.append(im)
                adlar.append("%s (%s)" % (ad, etiket))
        _kolaj(res, adlar, 4, 700, os.path.join(klasor, "acik_binalar.jpg"))
    if not sec or "gece" in sec:
        _gece(klasor, orn)
    if sec and "sahne" in sec:
        # örnek sahneler: gündüz + (ilki) gece. Yavaş: yalnız istenince (--onizleme <klasör> sahne [ad])
        for sh in sahneler():
            if len(sec) > 1 and sh["ad"] not in sec:
                continue
            sahne_ciz(sh).save(os.path.join(klasor, "sahne_%s.jpg" % sh["ad"]), quality=90)
            print(os.path.join(klasor, "sahne_%s.jpg" % sh["ad"]))
            if "gece" in sec or sh["ad"] == "kasaba_meydani":
                sahne_ciz(sh, gece=True).save(os.path.join(klasor, "sahne_%s_gece.jpg" % sh["ad"]), quality=90)


def gece_cevirici():
    """(işlev, renk sözlüğü): malzemeyi gece hâline çevirir. Pencereler üç grupta (bina sırasına göre bir kısmı sönük), açık
    dükkânın vitrini ve tabelası yanık, kapalınınki karanlık; sokak lambaları ve iç ışıklar yanık; geri kalan lacivert tonlu."""
    gece_hex = {}

    def cevir(mat, i, acik):
        hexv = HEX[mat]
        c = [int(hexv[j:j + 2], 16) for j in (1, 3, 5)]
        isik = None
        if mat.startswith("Pastel_Cam3_"):
            isik = None if (i % 2 == 0 or not acik) else (255, 214, 140)
        elif mat.startswith("Pastel_Cam2_"):
            isik = (255, 226, 160) if acik or i % 3 else None
        elif mat.startswith("Pastel_Cam_"):
            isik = (255, 236, 180) if acik else ((255, 226, 160) if i % 2 else None)
        elif mat.startswith("Pastel_Vitrin_"):
            isik = (255, 240, 200) if acik else None
        elif mat.startswith("Pastel_Isik_"):
            isik = (255, 240, 190)
        elif mat.startswith("Pastel_Yazi_"):
            isik = (255, 246, 220) if acik else (150, 150, 170)
        if isik is None:
            c = (int(c[0] * 0.30 + 8), int(c[1] * 0.33 + 10), int(c[2] * 0.47 + 22))
            ad = "G_%02x%02x%02x" % c
        else:
            c = isik
            ad = "GI_%02x%02x%02x" % c
        gece_hex[ad] = "#%02x%02x%02x" % c
        return ad
    return cevir, gece_hex


def sahne_ciz(sh, boy=2200, gece=False, az=30, el=33):
    """Sahnenin önizleme resmi (gündüz ya da gece)."""
    from bolge_onizleme import render
    if gece:
        cevir, hx = gece_cevirici()
        g = sahne(sh, gece=cevir)
        arka = (24, 28, 44)
        im = render(g, hx, size=int(boy * 1.25), az=az, el=el, arka=arka, pastel=True, cizgiler=g.cizgiler)
        return _kirp(im, boy, arka)
    g = sahne(sh)
    renkler = {ad: gercekci_hex(ad, hx) for ad, hx in HEX.items()} if ONIZLEME_GERCEKCI else HEX     # u359: oyundaki palet
    im = render(g, renkler, size=int(boy * 1.25), az=az, el=el, arka=ARKA, pastel=True, cizgiler=g.cizgiler)
    return _kirp(im, boy)


def _gece(klasor, orn):
    """Gece kasaba görünümü (yaklaşık): pencereler üç grupta (biri sönük), açık dükkânın vitrini ve tabelası yanık,
    kapalı dükkânın kepengi inik ve vitrini karanlık. Oyundaki GeceIsiklari + DukkanCanli davranışının taslağı."""
    from bolge_onizleme import render
    sec_ad = ["pastel_kuleler", "starbocks", "dutch_gable", "town_hall", "fachwerk_ev", "burger_queen", "tas_kule", "bahceli_ev",
              "villa_gourmet", "kemerli_gecit", "books", "old_pub", "terrace_houses", "flowers", "pharmacy", "sparx_express"]
    kapali = {"starbocks", "books", "flowers", "town_hall", "villa_gourmet"}
    ad2 = {t["ad"]: t for t in orn}
    gece_hex = {}

    def gece_mat(mat, acik, i):
        hexv = HEX[mat]
        c = [int(hexv[j:j + 2], 16) for j in (1, 3, 5)]
        isik = None
        if mat.startswith("Pastel_Cam3_"):
            isik = None if (i % 2 == 0 or not acik) else (255, 214, 140)
        elif mat.startswith("Pastel_Cam2_"):
            isik = (255, 226, 160) if acik or i % 3 else None
        elif mat.startswith("Pastel_Cam_"):
            isik = (255, 236, 180) if acik else ((255, 226, 160) if i % 2 else None)
        elif mat.startswith("Pastel_Vitrin_"):
            isik = (255, 240, 200) if acik else None
        elif mat.startswith("Pastel_Isik_"):
            isik = (255, 240, 190)
        elif mat.startswith("Pastel_Yazi_"):
            isik = (255, 246, 220) if acik else (150, 150, 170)
        if isik is None:
            c = (int(c[0] * 0.30 + 8), int(c[1] * 0.33 + 10), int(c[2] * 0.47 + 22))
            ad = "G_%02x%02x%02x" % c
        else:
            c = isik
            ad = "GI_%02x%02x%02x" % c
        gece_hex[ad] = "#%02x%02x%02x" % c
        return ad

    sokak = G("gece")
    cz = []
    for i, ad in enumerate(sec_ad):
        if ad not in ad2:
            continue
        acik = ad not in kapali
        g = bina(ad2[ad], gizle=("Ic", "Ampul", "Poset", "Kepenk") if acik else ("Ic", "Ampul", "Poset"))
        ox, oy = (i % 4) * 15.5, -(i // 4) * 17.0
        for f, mi in zip(g.f, g.fm):
            sokak.yuz([(g.v[j][0] + ox, g.v[j][1] + oy, g.v[j][2]) for j in f], gece_mat(g.mats[mi], acik, i))
        cz += [((a[0] + ox, a[1] + oy, a[2]), (b[0] + ox, b[1] + oy, b[2]), "#15131f") for a, b, c in g.cizgiler]
    gece_hex["G_zemin"] = "#2a3140"
    gece_hex["G_yol"] = "#353a4a"
    kutu(sokak, -9, 56, -60, 9, -0.25, -0.05, "G_zemin")
    for r in range(4):
        kutu(sokak, -9, 56, -r * 17.0 - 9.3, -r * 17.0 - 7.6, -0.05, -0.02, "G_yol")
    arka = (24, 28, 44)
    im = render(sokak, gece_hex, size=3000, az=30, el=31, arka=arka, pastel=True, cizgiler=cz)
    _kirp(im, 2400, arka).save(os.path.join(klasor, "gece_kasaba.jpg"), quality=90)
    print(os.path.join(klasor, "gece_kasaba.jpg"))


if __name__ == "__main__":
    if "--json" in sys.argv:
        json_yaz(os.path.join(depo_koku(), "Resources", "Atolye", "pastel_parcalar.json"))
    if "--ornekler" in sys.argv:
        # klasör verilmezse oyunun okuduğu yer: Resources/Atolye/Tasarimlar (her tasarım oyunda bir bina olur)
        i = sys.argv.index("--ornekler")
        hedef = sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith("--") else os.path.join(depo_koku(), "Resources", "Atolye", "Tasarimlar")
        ornek_json_yaz(hedef)
    if "--sahneler" in sys.argv:
        sahne_json_yaz(os.path.join(depo_koku(), "Resources", "Atolye", "Sahneler"))
    if "--onizleme" in sys.argv:
        i = sys.argv.index("--onizleme")
        onizleme(sys.argv[i + 1], sys.argv[i + 2:] or None)
