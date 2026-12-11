# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - ana menudeki AYARLAR ekraninin sahnesi: garajin atolye kosesi.
Unity: Kurye Tycoon > Blender > Ayarlar sahnesini üret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir; Text
Editor'den de olur. Oyunda gercek zamanli 3D yok: UiAyarlarSahne.cs bu PNG'leri ust uste dizer.

Sahne: ana menudeki, kurulumdaki ve odul duvarindaki AYNI garajin atolye kosesi; kamera arka duvara DUZ bakar (duvar y = 0,
resim duzlemine paralel: tahta ve etiketler resimde duz dikdortgendir, perspektif gerekmez).
  - ortada, duvarda buyuk KARA TAHTA (ahsap cerceve, tebesir rafi, tebesirler, silgi). Ayar icerigi bunun yazi yuzeyine
    oturur (yerlesim.json > tahta). Beyaz tahta yerine koyu tahta: butun 3D ekranlarin ortak dili koyu zemin + krem yazi +
    altin vurgu; ayar kontrolleri (AnaMenu.uss > ".gs .gs-ayar") bu dil icin cizildi ve koyu tahtada ek perde gerekmeden
    okunur. Beyaz tahta ana menu garajinin duvarinda zaten var; burada parlak beyaz bir dikdortgen ekranin %35'ini kaplardi.
  - tahtanin altinda ahsap tezgah; ustunde BES SEKME NESNESI yan yana (soldan saga, ayar bolumlerinin sirasi):
    dil = kucuk dunya kuresi, sehir = katlanmis sehir haritasi (yaninda pusula ve kalem), ses = eski ahsap radyo,
    ekran = kucuk tuplu televizyon, grafik = mini sehpada fotograf makinesi. Her nesnenin altindaki cekmecenin onunde pirinc
    cerceveli koyu bir ETIKET LEVHASI var: arayuz sekme dugmesini tam ustune koyar (yerlesim.json > sekmeler[].etiket).
  - secili sekmenin nesnesine isik duser: her nesne icin ayri bir spot; sahne.png'de hepsi SONUK. Her spot icin yalniz o
    bolge yanik ve sonuk cizilir, yama = sahne + (yanik - sonuk) (ana menu garajindaki floresan yamasinin fark yontemi:
    degismeyen pikseller sahneyle birebir ayni, dikis olmaz), kenarlari yumusak saydam -> vurgu_<kod>.png.
  - iki yanda delikli alet panolari (anahtar takimi, cekic, pense, tornavidalar, testere, su terazisi, serit metre, kavanoz
    rafi, ic lastik, kangal uzatma kablosu), sagda sigorta kutusu, tezgahta mengene, alet cantasi, coklu priz ve kablolar,
    kupa, bant; duvarda ayni yesil yagli boya kusak, z 2.52'deki elektrik borusu, tahtanin ustunde ayni atolye floresani,
    kadrajin disinda (sol ustte) ayni emaye abajurlu ampul. Isik ve pozlama ana menu garajinin ic isiklariyla ayni dil.
  - ustte (duvarin ust seridi) baslik ve "Ana menu" dugmesi icin yer bos: arayuz oraya yazar.

GENIS RESIM: resim 16:9'dan genis cizilir (varsayilan 2400 x 1080, 20:9); onemli her sey ortadaki 16:9'un da icinde
(yerlesim.json > guvenli). Arayuz resmi ekrana "cover" serer: 16:9'da iki yan kirpilir, daha genis ekranda yanlardaki
panolar acilir; guvenli alan hic kirpilmaz (cok dar / cok genis ekranda resim kuculur, kenarda koyu serit kalir).

Malzemeler ve yardimcilar ana_menu_garaj.py'den (o da kurulum_sahne.py ve hud_simgeler.py'yi yukler): o dosyanin sonundaki
"ana()" cagrisindan onceki kismi BU betigin ad alaninda calistirilir (dosyalar degismez; orada yapilan malzeme degisikligi
buraya da yansir). Beton, siva, yesil kusak, ahsap, metal, delikli pano, sac boya, floresan ve ampul oradan.

Ciktilar (Resources/UI/Ayarlar/; PNG .meta'larini Unity uretir, ice aktarma ayari Editor/ArayuzDokuAyari.cs):
  sahne.png          opak sahne (AYAR genislik x yukseklik), spotlar sonuk
  vurgu_<kod>.png    kod = dil | sehir | ses | ekran | grafik: o nesnenin spotu yanarken bolgenin yamasi (kenari yumusak)
  yerlesim.json      BU BETIK YAZAR: tahtanin yazi yuzeyi, nesnelerin, etiket levhalarinin ve yamalarin resimdeki yeri
                     (0-1; x saga, y asagi), guvenli alan, kamera. UiAyarlarSahne.cs okur. Elle degistirme.
Ayar: ~/FoxCourier/hud_icons_final/ayarlar_sahne/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.5, "vurgu": 18, "ornek": 128}).
Sure: varsayilan ayarla (GPU) ~15-25 dk hedef; uzarsa cfg.json'da "ornek" dusur (96) ya da "genislik" 1920 yap.
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek; ayni dosyalara yazar).
YALNIZ YERLESIM (render yok): KURYE_AYARLAR_SADECE=yerlesim (Unity: Kurye Tycoon > Blender > Ayarlar sahnesi: yalnız
yerleşim). Hicbir sey kurulmaz ve cizilmez: yerlesim.json yalniz asagidaki sabitlerden (kamera, tahta, tezgah, nesne
yerleri) hesaplanir; boy diskteki sahne.png'den (yoksa AYAR). Bu kip Blender'siz da calisir:
    KURYE_AYARLAR_SADECE=yerlesim KURYE_TYCOON_KOK=<Assets/KuryeTycoon> python3 Tools/Blender/ayarlar_sahne.py
Sahnede nesne / tahta / kamera sabiti degistiyse yerlesim yetmez: tam uretim gerekir (resim eski kalir).
Olcu metre; x saga, z yukari, kamera -Y'den +Y'ye dik bakar (arka duvar y = 0).
"""
import os
import sys
import json
import math
import time
import struct
import traceback

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
AYS_YALNIZ_YERLESIM = "yerlesim" in set(s.strip() for s in os.environ.get("KURYE_AYARLAR_SADECE", "").split(",") if s.strip())

if not AYS_YALNIZ_YERLESIM:
    # ------------------------------------------------------------------ ana_menu_garaj.py'nin yardimcilari (ayni ad alaninda)
    # Dosyanin sonundaki "try: ana()" cagrisindan onceki kisim: kurulum_sahne.py ve hud_simgeler.py (kutuphane kipinde),
    # malzemeler, geometri yardimcilari, delikli pano, sac boya, duvar kusagi, floresan, yama yazicilari. Hicbir sey cizmez.
    # Asagida bizim sabitlerimiz (AYAR, cikti klasoru, floresanin yeri) onlarin ustune yazilir.
    _amg_yol = os.path.join(_kok, "Tools", "Blender", "ana_menu_garaj.py") if _kok else "ana_menu_garaj.py"
    with open(_amg_yol, encoding="utf-8") as _fh:
        _amg_kaynak = _fh.read()
    _amg_son = _amg_kaynak.rfind("\ntry:\n    ana()")
    if _amg_son < 0:
        raise RuntimeError("ana_menu_garaj.py'nin sonunda ana() cagrisi bulunamadi (yardimcilar yuklenemedi)")
    exec(compile(_amg_kaynak[:_amg_son] + "\n", _amg_yol, 'exec'))
    del _amg_kaynak
else:
    def log(*a):
        print(" ".join(str(x) for x in a))

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "ayarlar_sahne")
CIKTI = os.path.join(_kok, "Resources", "UI", "Ayarlar") if _kok else OUT_DIR

AYAR = dict(genislik=2400, yukseklik=1080, ornek=160, ornek_kare=64, pozlama=0.35, png_sikistirma=90,
            ampul=55.0,          # emaye abajurlu ampul (W; kadrajin disinda, sol ustte: sol panoya ve tezgaha sicak havuz)
            floresan=6.0,        # tahtanin ustundeki floresan tupun isimasi
            floresan_isik=36.0,  # floresanin altindaki sicak beyaz alan isigi (W): tahtayi ve tezgahi yikar
            dolgu=22.0,          # kamera tarafindan cok hafif dolgu (W)
            vurgu=14.0,          # secili sekmenin nesnesine dusen spot (W)
            toz=0.0,             # havadaki toz (bu kosede gunes huzmesi yok: kapali, render hizli)
            fstop=2.8, odak=4.0)

# ------------------------------------------------------------------ sahnenin olculeri (yerlesim bunlardan hesaplanir)
# Kamera: AYS_KAM'da, +Y'ye dik bakar. AYS_TW169: ortadaki 16:9'luk kadrajin yatay tanjant genisligi (resim daha genisse
# yanlara eklenir, dikey ayni kalir); AYS_A_UST: resmin ust kenarinin egimi (duvarda z = 2.70).
AYS_KAM = (0.0, -4.2, 1.6)
AYS_TW169 = 0.94
AYS_A_UST = (2.70 - AYS_KAM[2]) / (0.0 - AYS_KAM[1])
AYS_TH = AYS_TW169 * 9.0 / 16.0

# Kara tahta (arka duvarda): disi (cerceve haric) x0..x1, z0..z1; yuzu y = TAHTA_Y. Cerceve TAHTA_CERCEVE kalinliginda.
TAHTA = dict(x0=-1.12, x1=1.12, z0=1.20, z1=2.40)
TAHTA_Y = -0.022
TAHTA_CERCEVE = 0.04
TAHTA_PAY = 0.035            # yazi yuzeyi tahtanin kenarindan bu kadar iceride (metre)

# Tezgah: tablanin ust yuzu z = TEZGAH_Z, on kenari y = TEZGAH_ON; x -TEZGAH_X .. TEZGAH_X (kadrajdan tasar).
TEZGAH_Z = 0.90
TEZGAH_ON = -0.70
TEZGAH_X = 3.0

# Sekme nesneleri (ayar bolumlerinin sirasi: UiAnaMenu.AyarBolumu 0..4): kod, tezgahtaki x merkezi.
AYS_SEKMELER = (("dil", -1.16), ("sehir", -0.58), ("ses", 0.0), ("ekran", 0.58), ("grafik", 1.16))
NESNE_Y = -0.36              # nesnelerin tezgahtaki y merkezi
NESNE_YARI_EN, NESNE_YARI_DERIN, NESNE_BOY = 0.17, 0.14, 0.27   # her nesnenin sigdigi kutu (cizimler bunu asmaz)

# Etiket levhasi (cekmecenin onunde, yuzu y = ETIKET_Y): x merkez -+ ETIKET_YARI_EN, z ETIKET_Z0 .. ETIKET_Z1.
ETIKET_Y = -0.6975
ETIKET_YARI_EN = 0.17
ETIKET_Z0, ETIKET_Z1 = 0.745, 0.825

# Vurgu spotu ve yamasi: spot (x merkez, VURGU_ISIK_Y, VURGU_ISIK_Z)'den nesneye bakar; yama x merkez -+ VURGU_YARI_EN.
VURGU_ISIK_Y, VURGU_ISIK_Z = -1.25, 2.05
VURGU_YARI_EN = 0.42

# Floresan (ana_menu_garaj.py > floresan_ciz bu adlari kullanir): tahtanin ustunde, ortada.
FL_X, FL_Y, FL_Z = 0.0, -0.075, 2.60
FL_BOY = 1.24

YERLESIM_SURUM = 1
YERLESIM_ACIKLAMA = (
    "Ayarlar sahnesinin (atolye kosesi) yerlesimi. Tools/Blender/ayarlar_sahne.py YAZAR (elle degistirme), "
    "UiAyarlarSahne.cs okur. Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). genislik / yukseklik: "
    "resmin cizildigi boy (ice aktarmada kuculse de oran bundan). tahta: kara tahtanin yazi yuzeyi (ayar icerigi buraya "
    "oturur); tahtaDis: cercevesiyle tahta. sekmeler: ayar bolumlerinin sirasiyla (dil, sehir, ses, ekran, grafik) "
    "tezgahtaki nesneler; nesne: nesnenin kutusu (tiklanir alan), etiket: cekmecedeki etiket levhasi (sekme dugmesi tam "
    "ustune konur), vurgu: vurgu_<kod>.png yamasinin yeri (o nesnenin spotu yanarken; piksele yuvarlanmis). guvenli: her "
    "ekranda gorunmesi gereken alan (arayuz resmi 'cover' serer ama bu alani kirpmaz). kamera: sahnenin kamerasi (metre; "
    "tw169 ortadaki 16:9 kadrajin yatay tanjant genisligi, ust resmin ust kenarinin egimi).")

VURGU = {}       # kod -> spot nesnesi


def ays_ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


# ------------------------------------------------------------------ yerlesim (yalniz hesap: Blender gerekmez)
def ays_tw(px_x, px_y):
    """Resmin yatay tanjant genisligi: dikey kadraj sabit (AYS_TH), genislik resmin oraniyla."""
    return AYS_TH * float(px_x) / float(px_y)


def ays_resimde(p, px_x, px_y):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1). Kamera +Y'ye dik bakar (kurulum_sahne.py > resimde ile ayni
    hesap; resim 16:9'dan genisse u ortadaki 16:9'a gore daralir)."""
    t = max(1e-4, p[1] - AYS_KAM[1])
    return (0.5 + (p[0] - AYS_KAM[0]) / (ays_tw(px_x, px_y) * t), (AYS_A_UST - (p[2] - AYS_KAM[2]) / t) / AYS_TH)


def ays_kutu(noktalar, px_x, px_y):
    """Dunya noktalarinin resimdeki sinir dikdortgeni (u0, v0, u1, v1), resme kirpilmis."""
    uv = [ays_resimde(p, px_x, px_y) for p in noktalar]
    us, vs = [q[0] for q in uv], [q[1] for q in uv]
    return (max(0.0, min(us)), max(0.0, min(vs)), min(1.0, max(us)), min(1.0, max(vs)))


def ays_alan(k):
    return {"x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)}


def tahta_noktalari(pay):
    """Tahtanin yuzundeki dikdortgenin iki kosesi (pay > 0: iceride, pay < 0: cerceveyle disarida)."""
    T = TAHTA
    return [(T['x0'] + pay, TAHTA_Y, T['z1'] - pay), (T['x1'] - pay, TAHTA_Y, T['z0'] + pay)]


def nesne_noktalari(cx):
    return [(cx + sx * NESNE_YARI_EN, NESNE_Y + sy * NESNE_YARI_DERIN, z)
            for sx in (-1, 1) for sy in (-1, 1) for z in (TEZGAH_Z, TEZGAH_Z + NESNE_BOY)]


def etiket_noktalari(cx):
    return [(cx - ETIKET_YARI_EN, ETIKET_Y, ETIKET_Z1), (cx + ETIKET_YARI_EN, ETIKET_Y, ETIKET_Z0)]


def vurgu_noktalari(cx):
    """Spotun aydinlattigi bolge: tezgahin on kenarindan duvara, nesnenin iki yani; duvarda tahtanin alt kenarina kadar."""
    return [(cx + sx * VURGU_YARI_EN, y, z) for sx in (-1, 1)
            for (y, z) in ((TEZGAH_ON, TEZGAH_Z - 0.06), (TEZGAH_ON, TEZGAH_Z + NESNE_BOY + 0.03), (0.0, TEZGAH_Z), (0.0, 1.32))]


def vurgu_alani_px(cx, px_x, px_y):
    """Vurgu yamasinin piksel dikdortgeni (x0, y0, x1, y1; sol ustten), resme kirpilmis."""
    k = ays_kutu(vurgu_noktalari(cx), px_x, px_y)
    return (max(0, int(math.floor(k[0] * px_x))), max(0, int(math.floor(k[1] * px_y))),
            min(px_x, int(math.ceil(k[2] * px_x))), min(px_y, int(math.ceil(k[3] * px_y))))


def yerlesim_veri(px_x, px_y):
    sekmeler = []
    us, vs = [], []
    for kod, cx in AYS_SEKMELER:
        n = ays_kutu(nesne_noktalari(cx), px_x, px_y)
        e = ays_kutu(etiket_noktalari(cx), px_x, px_y)
        v = vurgu_alani_px(cx, px_x, px_y)
        sekmeler.append({"kod": kod, "nesne": ays_alan(n), "etiket": ays_alan(e),
                         "vurgu": ays_alan((v[0] / float(px_x), v[1] / float(px_y), v[2] / float(px_x), v[3] / float(px_y)))})
        us += [n[0], n[2], e[0], e[2]]
        vs += [n[1], n[3], e[1], e[3]]
    dis = ays_kutu(tahta_noktalari(-TAHTA_CERCEVE), px_x, px_y)
    us += [dis[0], dis[2]]
    vs += [dis[1], dis[3]]
    guvenli = (max(0.0, min(us) - 0.012), max(0.0, min(vs) - 0.02), min(1.0, max(us) + 0.012), min(1.0, max(vs) + 0.015))
    return {
        "aciklama": YERLESIM_ACIKLAMA,
        "surum": YERLESIM_SURUM,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "guvenli": ays_alan(guvenli),
        "tahta": ays_alan(ays_kutu(tahta_noktalari(TAHTA_PAY), px_x, px_y)),
        "tahtaDis": ays_alan(dis),
        "sekmeler": sekmeler,
        "kamera": {"x": AYS_KAM[0], "y": AYS_KAM[1], "z": AYS_KAM[2], "tw169": AYS_TW169, "ust": round(AYS_A_UST, 5)},
    }


def ays_yerlesim_yaz(px_x, px_y):
    yol = os.path.join(CIKTI, "yerlesim.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(yerlesim_veri(px_x, px_y), fh, indent=2)
        fh.write("\n")
    log("yazildi", yol)


def png_boyu(yol):
    """PNG'nin boyu (genislik, yukseklik) dosya basligindan; okunamazsa None (Blender gerekmez)."""
    try:
        with open(yol, "rb") as fh:
            b = fh.read(24)
        if len(b) < 24 or b[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", b[16:24])
        return (int(w), int(h)) if w > 0 and h > 0 else None
    except Exception:
        return None


# ------------------------------------------------------------------ ek malzemeler
def kara_tahta(renk='#24332D'):
    """Kara tahta: koyu yesil-gri mat yuzey, tebesir tozu bulutlari ve yatay silgi izleri."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        toz = _aralik(nt, _gurultu(nt, v, 2.2, 5.0, 0.62, 0.6), 0.35, 0.75, 0.0, 1.0)
        renk_s = _karistir(nt, toz, _ton(col, 0.85), _ton(col, 1.35))
        iz = _aralik(nt, _gurultu(nt, _koord(nt, (1.2, 1.0, 7.0), rastgele=False), 3.0, 3.0, 0.55), 0.5, 0.8, 0.0, 0.3)
        renk_s = _karistir(nt, iz, renk_s, (0.30, 0.33, 0.31))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, toz, 0.0, 1.0, 0.55, 0.8), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 400.0, 2.0, 0.5), 0.03, 0.0005)
    return _mat(('ays_kara_tahta', renk), "Ays_kara_tahta", renk, 0.65, kur, yansima=0.3)


def kure_mat():
    """Dunya kuresi: mavi deniz (ton farki), gurultuden kitalar (yesil / toprak), parlak vernik."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        kara = _aralik(nt, _gurultu(nt, v, 24.0, 5.0, 0.62, 0.4), 0.52, 0.55, 0.0, 1.0)
        deniz = _karistir(nt, _aralik(nt, _gurultu(nt, v, 9.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.75), _ton(col, 1.2))
        toprak = _karistir(nt, _aralik(nt, _gurultu(nt, v, 60.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), hx('#7E9A52'), hx('#C9B27A'))
        _bag(nt, _karistir(nt, kara, deniz, toprak), b.inputs["Base Color"])
    return _mat(('ays_kure',), "Ays_kure", '#3E7FB5', 0.3, kur, kaplama=0.5)


# ------------------------------------------------------------------ oda: ayni garajin duvari
def atolye_oda_ciz():
    """Beton zemin, sivali arka duvar (yesil yagli boya kusak, cizgi, supurgelik: ana menu garajindaki duvar_kusagi), yan
    duvarlar, tavan ve kameranin arkasindaki duvar (isik sizmasin, yansima olsun); arka duvarda z 2.52'de elektrik borusu,
    kelepceleri ve tezgahin ustunde bir priz."""
    bt, sv = beton(), siva()
    kutu(-6.7, 6.7, -8.2, 0.3, -0.25, 0.0, bt, bevel=0.0)
    kutu(-6.5, 6.5, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(-6.7, -6.5, -8.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(6.5, 6.7, -8.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(-6.7, 6.7, -8.2, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)
    kutu(-6.7, 6.7, -8.2, -8.0, 0.0, 3.2, sv, bevel=0.0)
    duvar_kusagi(-6.5, 6.5, 0.0, 0.0, 'x')
    gal = metal('#9A9DA1', 0.45)
    kel_m = metal('#6E7176', 0.4)
    boru((-6.5, -0.03, 2.52), (6.5, -0.03, 2.52), 0.011, gal, segs=16)
    for i in range(13):
        x = -5.4 + i * 0.9
        yol_boru([(x, -0.002, 2.495), (x, -0.036, 2.50), (x, -0.043, 2.52), (x, -0.036, 2.54), (x, -0.002, 2.545)], 0.006, gal,
                 segs=6, yassi=0.35, ad="Kelepce")
        cyl(0.004, 0.003, kel_m, (x, -0.004, 2.553), axis='Y', bevel=0.0008, segs=8)
    # buat (borunun ustunde, solda) ve tezgahin ustundeki priz (kablosu coklu prize iner: tezgah_ustu_ciz)
    kutu(-0.66, -0.56, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    kutu(0.245, 0.335, -0.016, 0.0, 1.04, 1.13, plastik('#E4E0D6', 0.45), bevel=0.005)


# ------------------------------------------------------------------ kara tahta (ayar icerigi bunun ustune yazilir)
def kara_tahta_ciz():
    """Kara tahta: mat koyu yuzey (yazi yuzeyi bos: arayuz yazar), gonyeli ahsap cerceve, altinda tebesir rafi (uc tebesir,
    kecesi asinmis silgi), ust cercevede iki aski halkasi."""
    T = TAHTA
    k = TAHTA_CERCEVE
    kutu(T['x0'], T['x1'], TAHTA_Y, -0.004, T['z0'], T['z1'], kara_tahta(), bevel=0.0)
    cy_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 12.0, 0.12, 0.7)
    cd_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'Z', 12.0, 0.12, 0.7)
    kutu(T['x0'] - k, T['x1'] + k, -0.042, -0.004, T['z1'], T['z1'] + k, cy_, bevel=0.005, seg=3)
    kutu(T['x0'] - k, T['x1'] + k, -0.042, -0.004, T['z0'] - k, T['z0'], cy_, bevel=0.005, seg=3)
    kutu(T['x0'] - k, T['x0'], -0.042, -0.004, T['z0'], T['z1'], cd_, bevel=0.005, seg=3)
    kutu(T['x1'], T['x1'] + k, -0.042, -0.004, T['z0'], T['z1'], cd_, bevel=0.005, seg=3)
    pir = metal('#B9A56A', 0.35, 0.8)
    for x in (T['x0'] + 0.25, T['x1'] - 0.25):
        torus(0.012, 0.0025, pir, (x, -0.02, T['z1'] + k + 0.008), axis='Y', seg=20, rseg=8)
    # tebesir rafi: cercevenin altinda, one cikik; onunde alcak bir kenar
    zr = T['z0'] - k
    kutu(T['x0'] + 0.10, T['x1'] - 0.10, -0.10, -0.004, zr - 0.012, zr + 0.004, cy_, bevel=0.003, seg=2)
    kutu(T['x0'] + 0.10, T['x1'] - 0.10, -0.104, -0.096, zr - 0.012, zr + 0.016, cy_, bevel=0.003, seg=2)
    for x, renk, rz in ((-0.72, '#F2F0EA', 0.06), (-0.63, '#F3E08A', -0.10), (-0.20, '#F2F0EA', 0.02)):
        cyl(0.005, 0.07, duz(renk, 0.9), (x, -0.062, zr + 0.009), rot=(0, 0, rz), axis='X', bevel=0.001, segs=10)
    box((0.12, 0.045, 0.022), ahsap('#6A4A28', '#B58A52', 0.5, 'X', 12.0, 0.1, 0.5), (0.70, -0.058, zr + 0.027), rot=(0, 0, -0.05), bevel=0.004, seg=2)
    box((0.12, 0.045, 0.012), kumas('#3A3C40', 0.95, 500.0), (0.70, -0.058, zr + 0.010), rot=(0, 0, -0.05), bevel=0.003, seg=2)


# ------------------------------------------------------------------ tezgah, cekmeceler, etiket levhalari
def tezgah_ciz():
    """Ahsap tezgah: uc kalasli kalin tabla, on alinlik, her sekme nesnesinin altinda bir cekmece; cekmecenin onunde pirinc
    cerceveli koyu etiket levhasi (arayuz sekme dugmesini ustune koyar) ve altinda pirinc kulp; iki ucta ve ortada ayaklar."""
    ust = ahsap('#5A3A1E', '#A87A48', 0.55, 'X', 9.0, 0.08, 0.9)
    govde = ahsap('#3E2A18', '#7A5632', 0.6, 'X', 10.0, 0.05, 0.8)
    cek = ahsap('#4A321C', '#8A6238', 0.55, 'X', 11.0, 0.10, 0.7)
    for ya, yb in ((TEZGAH_ON, -0.47), (-0.468, -0.238), (-0.236, -0.006)):
        kutu(-TEZGAH_X, TEZGAH_X, ya, yb, TEZGAH_Z - 0.045, TEZGAH_Z, ust, bevel=0.004, seg=2)
    kutu(-TEZGAH_X, TEZGAH_X, -0.684, -0.66, 0.58, TEZGAH_Z - 0.045, govde, bevel=0.003, seg=2)
    for x in (-2.9, -1.45, 0.0, 1.45, 2.9):
        kutu(x - 0.045, x + 0.045, -0.655, -0.565, 0.0, TEZGAH_Z - 0.045, govde, bevel=0.004, seg=2)
        kutu(x - 0.045, x + 0.045, -0.10, -0.01, 0.0, TEZGAH_Z - 0.045, govde, bevel=0.004, seg=2)
    pir = metal('#B9A56A', 0.35, 0.8)
    levha = plastik('#1E2422', 0.45, 0.2)
    zc = (ETIKET_Z0 + ETIKET_Z1) / 2.0
    for kod, cx in AYS_SEKMELER:
        kutu(cx - 0.27, cx + 0.27, -0.695, -0.684, 0.60, 0.85, cek, bevel=0.004, seg=2)
        kutu(cx - ETIKET_YARI_EN, cx + ETIKET_YARI_EN, ETIKET_Y, -0.695, ETIKET_Z0, ETIKET_Z1, levha, bevel=0.0)
        c = 0.008                                                      # pirinc cerceve (levhanin cevresinde, biraz onde)
        kutu(cx - ETIKET_YARI_EN - c, cx + ETIKET_YARI_EN + c, -0.702, -0.695, ETIKET_Z1, ETIKET_Z1 + c, pir, bevel=0.0015, seg=2)
        kutu(cx - ETIKET_YARI_EN - c, cx + ETIKET_YARI_EN + c, -0.702, -0.695, ETIKET_Z0 - c, ETIKET_Z0, pir, bevel=0.0015, seg=2)
        kutu(cx - ETIKET_YARI_EN - c, cx - ETIKET_YARI_EN, -0.702, -0.695, ETIKET_Z0, ETIKET_Z1, pir, bevel=0.0015, seg=2)
        kutu(cx + ETIKET_YARI_EN, cx + ETIKET_YARI_EN + c, -0.702, -0.695, ETIKET_Z0, ETIKET_Z1, pir, bevel=0.0015, seg=2)
        for s in (-1, 1):
            cyl(0.0035, 0.003, pir, (cx + s * (ETIKET_YARI_EN + c + 0.012), -0.6965, zc), axis='Y', bevel=0.0005, segs=10)
        cyl(0.011, 0.10, pir, (cx, -0.706, 0.685), axis='X', bevel=0.003, segs=16)                               # kulp
        for s in (-1, 1):
            cyl(0.006, 0.014, pir, (cx + s * 0.04, -0.700, 0.685), axis='Y', bevel=0.001, segs=10)


# ------------------------------------------------------------------ sekme nesneleri (yerel koordinat: tezgahin ustu z = 0)
def kure_ciz():
    """Dil: kucuk dunya kuresi. Torna ahsap taban, pirinc meridyen yayi, 23.5 derece egik kure, kutup pimleri."""
    pir = metal('#B9A56A', 0.35, 0.8)
    lathe([(0.0, 0.024), (0.034, 0.024), (0.058, 0.007), (0.062, 0.0), (0.0, 0.0)], ahsap('#3A2414', '#7A5230', 0.4, 'X', 14.0, 0.3, 0.4),
          (0, 0, 0), sub=1, segs=32)
    cz, R, egim = 0.145, 0.095, math.radians(23.5)
    a0, a1 = math.pi / 2 - egim - 0.10, 3 * math.pi / 2 - egim + 0.10
    yay = [(R * math.cos(a0 + (a1 - a0) * i / 28.0), 0.0, cz + R * math.sin(a0 + (a1 - a0) * i / 28.0)) for i in range(29)]
    yol_boru(yay, 0.004, pir, segs=8, ad="Kure_yay", yassi=1.6)
    boru((0.0, 0.0, 0.02), yay[-1], 0.005, pir, segs=10)
    ex = (math.sin(egim), 0.0, math.cos(egim))
    for s in (-1, 1):
        boru((s * ex[0] * 0.083, 0.0, cz + s * ex[2] * 0.083), (s * ex[0] * 0.097, 0.0, cz + s * ex[2] * 0.097), 0.003, pir, segs=8)
    sph(0.085, kure_mat(), (0, 0, cz), rot=(0, egim, 0.6))


def harita_nesnesi_ciz():
    """Sehir: akordeon gibi katlanmis, yari acik ayakta duran sehir haritasi (kurulumdaki harita kagidi); onunde kirmizi
    kalem ve kucuk pirinc pusula."""
    w, h, derin = 0.30, 0.21, 0.065

    def fn(u, v):
        p = u * 4.0
        k = min(3, int(p))
        f = p - k
        tri = f if k % 2 == 0 else 1.0 - f
        return ((u - 0.5) * w, (tri - 0.5) * derin + 0.02 + 0.018 * v, 0.001 + v * h)
    ob = ag(fn, 40, 10, harita_kagidi(), ad="Katli_harita", kalinlik=0.0005)
    _keskin(ob, 25.0)
    cyl(0.0038, 0.15, plastik('#B3261E', 0.4, 0.3), (-0.03, -0.095, 0.0038), rot=(0, 0, 0.22), axis='X', bevel=0.001, segs=6)
    pir = metal('#B9A56A', 0.35, 0.8)
    lathe([(0.0, 0.013), (0.027, 0.013), (0.030, 0.010), (0.030, 0.0), (0.0, 0.0)], pir, (0.105, -0.085, 0.0), sub=1, segs=28)
    cyl(0.024, 0.002, duz('#F2EDE0', 0.5), (0.105, -0.085, 0.0135), bevel=0.0, segs=28)
    box((0.036, 0.004, 0.0012), duz('#B3261E', 0.5), (0.105, -0.085, 0.0152), rot=(0, 0, 0.9), bevel=0.0)


def radyo_ciz():
    """Ses: eski ahsap radyo. Kumas hoparlor izgarasi ve pirinc citalar, isikli kadran ve ibre, iki bakalit dugme, tasima
    sapi, egik teleskopik anten."""
    govde = ahsap('#4A2C16', '#8A5A30', 0.4, 'X', 12.0, 0.35, 0.5)
    pir = metal('#B9A56A', 0.35, 0.8)
    bak = plastik('#2A2420', 0.35, 0.3)
    box((0.30, 0.11, 0.165), govde, (0, 0, 0.0925), bevel=0.012, seg=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.010, 0.012, bak, (sx * 0.12, sy * 0.035, 0.006), bevel=0.002, segs=12)
    box((0.165, 0.004, 0.115), kumas('#B79A6A', 0.9, 300.0), (-0.055, -0.0555, 0.0925), bevel=0.0)
    for i in range(5):
        box((0.168, 0.003, 0.004), pir, (-0.055, -0.0585, 0.0465 + i * 0.023), bevel=0.0008, seg=2)
    box((0.098, 0.004, 0.048), M('#F2DFA6', 0.3, 0.2, 1.2), (0.085, -0.0555, 0.125), bevel=0.0)
    for i in range(9):
        box((0.0012, 0.0015, 0.010 if i % 2 else 0.016), duz('#3A2A1A', 0.6), (0.045 + i * 0.010, -0.058, 0.137), bevel=0.0)
    box((0.002, 0.002, 0.042), duz('#B3261E', 0.5), (0.098, -0.0585, 0.125), bevel=0.0)
    for x in (0.058, 0.112):
        cyl(0.015, 0.014, bak, (x, -0.062, 0.062), axis='Y', bevel=0.003, segs=24)
        box((0.002, 0.002, 0.012), duz('#E8E2D6', 0.5), (x, -0.0695, 0.068), bevel=0.0)
    yol_boru(egri([(-0.09, 0.0, 0.172), (-0.08, 0.0, 0.205), (0.08, 0.0, 0.205), (0.09, 0.0, 0.172)], 8), 0.006, bak, segs=10, ad="Radyo_sap")
    cel = metal('#C6CACF', 0.25, 0.4)
    boru((0.12, 0.03, 0.172), (0.162, 0.03, 0.258), 0.0025, cel, segs=8)
    sph(0.0045, cel, (0.162, 0.03, 0.258))


def tv_ciz():
    """Ekran: kucuk tuplu televizyon. Bej plastik kasa, koyu cerceve, hafif isiyan yuvarlak koseli ekran, iki dugme, hoparlor
    yariklari, guc isigi."""
    kasa = plastik('#CFC6B0', 0.5)
    koyu = plastik('#2A2826', 0.4)
    box((0.27, 0.22, 0.20), kasa, (0, 0, 0.115), bevel=0.014, seg=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.012, 0.015, koyu, (sx * 0.10, sy * 0.08, 0.0075), bevel=0.002, segs=12)
    prism(yuvarlak_dikdortgen(0.190, 0.155, 0.022), 0.006, koyu, (-0.03, -0.111, 0.118), bevel=0.0)
    prism(yuvarlak_dikdortgen(0.168, 0.133, 0.020), 0.004, M('#7FA6A8', 0.08, 0.8, 0.7), (-0.03, -0.1145, 0.118), bevel=0.0)
    for z in (0.168, 0.128):
        cyl(0.013, 0.012, plastik('#2A2826', 0.35, 0.3), (0.10, -0.114, z), axis='Y', bevel=0.003, segs=20)
    for i in range(5):
        box((0.036, 0.003, 0.004), duz('#3A3632', 0.8), (0.10, -0.1105, 0.058 + i * 0.011), bevel=0.0)
    sph(0.003, M('#3CFF6A', 0.3, 0.0, 6.0), (0.10, -0.111, 0.040))


def kamera_ciz():
    """Grafik: mini sehpada eski fotograf makinesi. Deri kapli govde, krom ust kapak ve vizor tumsegi, objektif (krom halka,
    koyu mavi cam), deklansor ve kadran; uc bacakli alcak sehpa."""
    deri = plastik('#1C1D21', 0.55)
    krom = metal('#C6CACF', 0.25, 0.4)
    koyu = metal('#3A3D42', 0.4)
    for a in (90.0, 210.0, 330.0):
        r = math.radians(a)
        boru((0.0, 0.0, 0.088), (0.075 * math.cos(r), 0.075 * math.sin(r), 0.004), 0.0045, koyu, segs=10)
        sph(0.006, kaucuk(), (0.075 * math.cos(r), 0.075 * math.sin(r), 0.006))
    cyl(0.013, 0.032, koyu, (0, 0, 0.098), bevel=0.002, segs=16)
    box((0.150, 0.058, 0.082), deri, (0, 0, 0.155), bevel=0.008, seg=3)
    box((0.152, 0.060, 0.018), krom, (0, 0, 0.205), bevel=0.004, seg=2)
    box((0.050, 0.050, 0.022), krom, (0, 0, 0.222), bevel=0.006, seg=2)
    cyl(0.034, 0.050, deri, (0, -0.054, 0.155), axis='Y', bevel=0.004, segs=32)
    cyl(0.036, 0.008, krom, (0, -0.070, 0.155), axis='Y', bevel=0.001, segs=32)
    cyl(0.027, 0.003, M('#27344A', 0.03, 1.0), (0, -0.0805, 0.155), axis='Y', bevel=0.0, segs=32)
    cyl(0.008, 0.010, krom, (0.055, 0.0, 0.219), bevel=0.002, segs=12)
    cyl(0.014, 0.012, krom, (-0.052, 0.0, 0.220), bevel=0.002, segs=20)
    box((0.020, 0.003, 0.012), M('#27344A', 0.05, 0.8), (0.050, -0.0305, 0.185), bevel=0.0)


NESNE_CIZ = {"dil": (kure_ciz, 0.0), "sehir": (harita_nesnesi_ciz, 0.06), "ses": (radyo_ciz, 0.0), "ekran": (tv_ciz, -0.10),
             "grafik": (kamera_ciz, 0.22)}


def sekme_nesneleri_ciz():
    """Bes sekme nesnesi tezgahta, AYS_SEKMELER'deki x'lerde (her biri kendi kokunde; ikinci deger yerel z donusu, radyan)."""
    for kod, cx in AYS_SEKMELER:
        fn, rz = NESNE_CIZ[kod]
        kok_ac("Ays_nesne_" + kod, (cx, NESNE_Y, TEZGAH_Z), (0, 0, rz))
        try:
            fn()
        except Exception:
            log("HATA nesne", kod, "(atlandi)\n" + traceback.format_exc())
        finally:
            kok_kapat()


# ------------------------------------------------------------------ delikli panolar ve aletler
PY = -0.030      # delikli panonun yuzu (y)


def alet_panosu(x0, x1, z0, z1):
    """Delikli pano (ana menu garajindaki delikli_pano malzemesi), arkasinda duvardan aralik citalar, cevresinde ince cita."""
    kutu(x0, x1, PY, PY + 0.012, z0, z1, delikli_pano('#9C7C58', 0.025, 'X'), bevel=0.0)
    cita = ahsap('#5A3A1E', '#9A6A3A', 0.6, 'X', 12.0, 0.05, 0.7)
    cita_d = ahsap('#5A3A1E', '#9A6A3A', 0.6, 'Z', 12.0, 0.05, 0.7)
    k = 0.03
    kutu(x0 - k, x1 + k, -0.038, -0.002, z1, z1 + k, cita, bevel=0.004, seg=2)
    kutu(x0 - k, x1 + k, -0.038, -0.002, z0 - k, z0, cita, bevel=0.004, seg=2)
    kutu(x0 - k, x0, -0.038, -0.002, z0, z1, cita_d, bevel=0.004, seg=2)
    kutu(x1, x1 + k, -0.038, -0.002, z0, z1, cita_d, bevel=0.004, seg=2)


def kanca(x, z, boy=0.03):
    cel = metal('#8E9196', 0.35)
    boru((x, PY, z), (x, PY - boy, z), 0.002, cel, segs=8)
    boru((x, PY - boy, z), (x, PY - boy, z + 0.012), 0.002, cel, segs=8)


def cekic(x, z):
    """Cekic, basi yukarida iki kancada (z: basin ortasi)."""
    cyl(0.011, 0.26, ahsap('#6A4A28', '#B58A52', 0.5, 'Z', 12.0, 0.15, 0.5), (x, PY - 0.02, z - 0.14), bevel=0.003, segs=16)
    box((0.105, 0.028, 0.03), metal('#4A4D52', 0.35), (x + 0.008, PY - 0.02, z), bevel=0.004, seg=2)
    kanca(x - 0.03, z - 0.02)
    kanca(x + 0.035, z - 0.02)


def anahtar_takimi(x, z, n=5):
    """Kombine anahtarlar, soldan saga buyuyen; yildiz agizlari kancada (z: halkalarin hizasi)."""
    m = metal('#B4B7BC', 0.28, 0.6)
    for i in range(n):
        L, xi = 0.11 + 0.022 * i, x + i * 0.05
        box((0.011 + 0.001 * i, 0.004, L), m, (xi, PY - 0.012, z - 0.012 - L / 2), bevel=0.0015, seg=2)
        torus(0.011 + 0.0012 * i, 0.0035, m, (xi, PY - 0.012, z), axis='Y', seg=24, rseg=8)
        for s in (-1, 1):
            box((0.005, 0.004, 0.016), m, (xi + s * (0.007 + 0.0008 * i), PY - 0.012, z - 0.012 - L - 0.006), bevel=0.001, seg=2)
        kanca(xi, z + 0.004, 0.02)


def tornavidalar(x, z, renkler):
    """Tornavidalar ahsap bir citanin deliklerinde: saplar ustte, uclar altta (z: citanin alti)."""
    n = len(renkler)
    kutu(x - 0.03, x + (n - 1) * 0.05 + 0.03, PY - 0.04, PY, z, z + 0.012, ahsap('#5A3A1E', '#9A6A3A', 0.6, 'X', 12.0, 0.05, 0.7), bevel=0.002, seg=2)
    cel = metal('#8E9196', 0.35)
    for i, r in enumerate(renkler):
        xi = x + i * 0.05
        cyl(0.012, 0.085, plastik(r, 0.4, 0.2), (xi, PY - 0.02, z + 0.012 + 0.0425), bevel=0.004, segs=16)
        cyl(0.003, 0.11, cel, (xi, PY - 0.02, z - 0.05), bevel=0.0, segs=8)


def pense(x, z):
    """Pense, mafsalindan kancada: kirmizi kapli iki sap asagi acilir."""
    m = metal('#5A5D62', 0.35)
    sap = plastik('#B3261E', 0.45)
    for s in (-1, 1):
        capsule((x + s * 0.006, PY - 0.015, z - 0.005), (x + s * 0.028, PY - 0.015, z - 0.13), 0.007, sap)
        box((0.011, 0.008, 0.06), m, (x + s * 0.006, PY - 0.015, z + 0.035), rot=(0, s * 0.06, 0), bevel=0.002, seg=2)
    cyl(0.008, 0.010, m, (x, PY - 0.015, z + 0.005), axis='Y', bevel=0.001, segs=12)
    kanca(x, z + 0.012, 0.025)


def testere(x, z):
    """El testeresi: ahsap sap solda (x, z sapin ortasi), sac bicak saga uzanir; bicagin ortasinda kanca."""
    prism([(0.0, 0.045), (0.42, 0.012), (0.42, -0.022), (0.0, -0.055)], 0.0015, metal('#C6CACF', 0.25, 0.5), (x + 0.05, PY - 0.012, z), bevel=0.0)
    prism([(-0.07, 0.055), (0.06, 0.06), (0.07, -0.06), (-0.04, -0.07), (-0.075, -0.02)], 0.02,
          ahsap('#6A4A28', '#B58A52', 0.5, 'X', 12.0, 0.15, 0.5), (x, PY - 0.016, z), bevel=0.004, seg=2)
    kanca(x + 0.30, z + 0.026, 0.02)
    kanca(x - 0.02, z + 0.062, 0.03)


def serit_metre(x, z):
    rb((0.07, 0.035, 0.065), plastik('#E2B21E', 0.4, 0.2), (x, PY - 0.022, z), r=0.012)
    box((0.03, 0.002, 0.03), duz('#1A1A1A', 0.5), (x, PY - 0.0405, z), bevel=0.0)
    box((0.012, 0.004, 0.014), metal('#C6CACF', 0.3), (x + 0.036, PY - 0.022, z - 0.024), bevel=0.001, seg=2)
    kanca(x, z + 0.034, 0.03)


def su_terazisi(x, z, L=0.5):
    box((L, 0.022, 0.05), plastik('#E2B21E', 0.45, 0.1), (x, PY - 0.016, z), bevel=0.003, seg=2)
    for dx in (-L * 0.32, 0.0, L * 0.32):
        cyl(0.007, 0.036, M('#B8F06A', 0.1, 0.6, 0.25), (x + dx, PY - 0.028, z), axis='X', bevel=0.002, segs=12)
    kanca(x - L * 0.3, z - 0.027, 0.035)
    kanca(x + L * 0.3, z - 0.027, 0.035)


def kablo_kangali(x, z):
    """Kangal yapilmis turuncu uzatma kablosu, kalin bir kancada (z: kancanin hizasi); fisi asagi sarkar."""
    m = plastik('#E8731C', 0.45, 0.1)
    cel = metal('#8E9196', 0.35)
    boru((x, PY, z), (x, PY - 0.075, z), 0.004, cel, segs=10)
    boru((x, PY - 0.075, z), (x, PY - 0.075, z + 0.028), 0.004, cel, segs=10)
    for i in range(7):
        torus(0.115 + 0.004 * math.sin(i * 1.7), 0.0055, m, (x + 0.004 * math.cos(i * 2.1), PY - 0.016 - 0.0075 * i, z - 0.112),
              rot=(0.03 * math.sin(i * 1.3), 0.04 * math.cos(i * 0.9), 0), axis='Y', seg=48, rseg=8)
    yol_boru(egri([(x + 0.085, PY - 0.045, z - 0.19), (x + 0.10, PY - 0.045, z - 0.29), (x + 0.07, PY - 0.04, z - 0.35)], 8), 0.0055, m, segs=8, ad="Kablo")
    box((0.03, 0.022, 0.045), plastik('#1C1D21', 0.4), (x + 0.068, PY - 0.04, z - 0.372), rot=(0, 0.2, 0), bevel=0.005, seg=2)


def kavanoz_rafi(x, z, n=3):
    """Kucuk ahsap raf (z: ust yuzu) ve ustunde vida / somun dolu cam kavanozlar (kapaklari renkli)."""
    kutu(x, x + n * 0.085 + 0.02, PY - 0.105, PY, z - 0.016, z, ahsap('#5A3A1E', '#9A6A3A', 0.6, 'X', 12.0, 0.05, 0.7), bevel=0.003, seg=2)
    cel = metal('#6E7176', 0.4)
    for xb in (x + 0.02, x + n * 0.085):
        boru((xb, PY - 0.09, z - 0.016), (xb, PY, z - 0.09), 0.004, cel, segs=8)
    for i in range(n):
        xi = x + 0.052 + i * 0.085
        cyl(0.032, 0.085, cam('#E8F0EC', 0.05), (xi, PY - 0.055, z + 0.0425), bevel=0.004, segs=24)
        cyl(0.027, 0.03 + 0.012 * (i % 2), metal(('#8E9196', '#B9A56A', '#5A5D62')[i % 3], 0.45), (xi, PY - 0.055, z + 0.02 + 0.006 * (i % 2)), bevel=0.0, segs=20)
        cyl(0.034, 0.012, plastik(('#B3261E', '#2F5E8C', '#3E6B4A')[i % 3], 0.4), (xi, PY - 0.055, z + 0.091), bevel=0.003, segs=24)


def ic_lastik(x, z):
    """Civide asili iki yedek ic lastik (z: civinin hizasi)."""
    boru((x, PY, z), (x, PY - 0.07, z + 0.008), 0.004, metal('#6E7176', 0.42), segs=8)
    for i, r in enumerate((0.17, 0.16)):
        torus(r, 0.014, kaucuk(), (x + 0.015 * i, PY - 0.025 - 0.03 * i, z - r - 0.004), axis='Y', seg=64, rseg=12)


def sigorta_kutusu(x0, x1, z0, z1):
    """Sigorta kutusu (ana menu garajindakinin aynisi): sac kutu, kapak, cam pencere, uyari etiketi, ustte borular."""
    sac = sac_boya('#A9ABA6', 0.4, 0.3)
    kutu(x0, x1, -0.11, 0.0, z0, z1, sac, bevel=0.008)
    kutu(x0 + 0.01, x1 - 0.01, -0.118, -0.11, z0 + 0.01, z1 - 0.01, sac_boya('#B6B8B2', 0.4, 0.35), bevel=0.003)
    kutu(x0 + 0.10, x1 - 0.10, -0.121, -0.118, z1 - 0.14, z1 - 0.06, cam('#9AA3A8', 0.08), bevel=0.0)
    box((0.07, 0.002, 0.06), duz('#E2B21E', 0.5), (x1 - 0.08, -0.1195, z0 + 0.10), bevel=0.0)
    box((0.03, 0.002, 0.025), duz('#1A1A1A', 0.5), (x1 - 0.08, -0.1205, z0 + 0.10), bevel=0.0)
    cyl(0.01, 0.02, plastik('#1A1A1C', 0.5), (x0 + 0.04, -0.128, z0 + 0.20), axis='Y', bevel=0.002, segs=12)
    gal = metal('#9A9DA1', 0.45)
    for dx in (0.07, 0.17, 0.27):
        boru((x0 + dx, -0.05, z1), (x0 + dx, -0.05, 2.52), 0.009, gal, segs=12)


def panolar_ciz():
    """Sol pano (tam boy) ve sag pano (ustunde sigorta kutusu): aletler. Ortadaki 16:9'da panolarin ic kenarlari gorunur;
    daha genis ekranda dis taraftaki aletler de acilir."""
    alet_panosu(-2.62, -1.26, 1.20, 2.40)
    anahtar_takimi(-1.90, 2.29, 5)
    cekic(-1.50, 2.27)
    pense(-1.36, 2.24)
    tornavidalar(-1.92, 1.80, ('#B3261E', '#E2B21E', '#2F5E8C', '#3E6B4A', '#1C1D21'))
    kablo_kangali(-1.50, 1.87)
    kavanoz_rafi(-1.95, 1.42, 3)
    serit_metre(-1.48, 1.44)
    testere(-2.52, 2.20)
    su_terazisi(-2.30, 1.95, 0.5)
    ic_lastik(-2.30, 1.76)
    alet_panosu(1.26, 2.62, 1.20, 1.98)
    pense(1.40, 1.88)
    anahtar_takimi(1.62, 1.92, 4)
    testere(1.50, 1.62)
    tornavidalar(1.36, 1.36, ('#2F5E8C', '#B3261E', '#E2B21E', '#1C1D21'))
    serit_metre(1.80, 1.40)
    ic_lastik(2.25, 1.93)
    kavanoz_rafi(2.02, 1.38, 3)
    sigorta_kutusu(1.44, 1.78, 2.06, 2.46)


# ------------------------------------------------------------------ tezgahin ustu: mengene, alet cantasi, priz ve kablolar
def tezgah_ustu_ciz():
    """Sekme nesnelerinin arasinda ve iki ucta: sagda tezgah mengenesi, solda kirmizi sac alet cantasi, radyo ile televizyonun
    arasinda coklu priz (duvardaki prizden inen kablo, iki cihazin fisleri), kupa, bant rulosu, kursun kalem, vida kavanozu."""
    cel = metal('#8E9196', 0.35)
    # mengene (sag uc)
    kok_ac("Ays_mengene", (1.66, -0.50, TEZGAH_Z), (0, 0, 0.0))
    dok = sac_boya('#3F5E7A', 0.45, 0.4)
    box((0.13, 0.17, 0.02), dok, (0, 0.03, 0.01), bevel=0.004, seg=2)
    box((0.07, 0.09, 0.07), dok, (0, 0.06, 0.055), bevel=0.006, seg=2)
    box((0.045, 0.12, 0.04), dok, (0, -0.02, 0.07), bevel=0.004, seg=2)
    box((0.12, 0.025, 0.06), dok, (0, 0.012, 0.105), bevel=0.004, seg=2)
    box((0.12, 0.025, 0.06), dok, (0, -0.068, 0.105), bevel=0.004, seg=2)
    box((0.12, 0.004, 0.02), cel, (0, -0.0025, 0.125), bevel=0.0008, seg=2)
    box((0.12, 0.004, 0.02), cel, (0, -0.0535, 0.125), bevel=0.0008, seg=2)
    cyl(0.008, 0.10, cel, (0, -0.125, 0.07), axis='Y', bevel=0.001, segs=12)
    cyl(0.005, 0.14, cel, (0, -0.165, 0.07), rot=(0, 0.6, 0), bevel=0.001, segs=10)
    kok_kapat()
    # alet cantasi (sol uc)
    kok_ac("Ays_alet_cantasi", (-1.66, -0.38, TEZGAH_Z), (0, 0, 0.08))
    kirmizi = sac_boya('#A32A1E', 0.4, 0.4)
    box((0.34, 0.17, 0.13), kirmizi, (0, 0, 0.065), bevel=0.008, seg=2)
    box((0.345, 0.175, 0.035), sac_boya('#8E2419', 0.4, 0.5), (0, 0, 0.148), bevel=0.008, seg=2)
    yol_boru(egri([(-0.07, 0.0, 0.165), (-0.06, 0.0, 0.195), (0.06, 0.0, 0.195), (0.07, 0.0, 0.165)], 8), 0.006, cel, segs=10, ad="Canta_sap")
    for s in (-1, 1):
        box((0.03, 0.006, 0.04), cel, (s * 0.10, -0.089, 0.125), bevel=0.002, seg=2)
    kok_kapat()
    # coklu priz (radyo ile televizyonun arasinda, duvara yakin) ve kablolar
    kok_ac("Ays_coklu_priz", (0.29, -0.11, TEZGAH_Z), (0, 0, 0.05))
    box((0.26, 0.06, 0.04), plastik('#ECE8DE', 0.4), (0, 0, 0.02), bevel=0.01)
    for k in range(3):
        cyl(0.018, 0.004, plastik('#D8D4CA', 0.4), (-0.085 + k * 0.065, 0, 0.041), bevel=0.001, segs=20)
    box((0.022, 0.03, 0.012), M('#E0301E', 0.3, 0.0, 1.5), (0.112, 0, 0.044), bevel=0.003)
    kok_kapat()
    beyaz, siyah = plastik('#E8E4DA', 0.5), plastik('#141416', 0.5)
    z = TEZGAH_Z
    yol_boru(egri([(0.29, -0.03, 1.085), (0.30, -0.06, 1.0), (0.33, -0.075, z + 0.012), (0.40, -0.10, z + 0.02)], 10), 0.0045, beyaz, segs=7, ad="Uzatma")
    yol_boru(egri([(0.10, -0.30, z + 0.03), (0.16, -0.20, z + 0.005), (0.20, -0.13, z + 0.005), (0.215, -0.115, z + 0.045)], 8), 0.003, siyah, segs=6, ad="Kablo")
    yol_boru(egri([(0.50, -0.27, z + 0.03), (0.44, -0.19, z + 0.005), (0.36, -0.14, z + 0.005), (0.345, -0.108, z + 0.045)], 8), 0.003, siyah, segs=6, ad="Kablo")
    for x in (0.215, 0.345):
        box((0.03, 0.03, 0.025), siyah, (x, -0.112, z + 0.053), bevel=0.005, seg=2)
    # kupa (kure ile haritanin arasinda), bant rulosu ve kalem, vida kavanozu
    kx, ky = -0.87, -0.20
    lathe([(0.0, 0.0), (0.038, 0.0), (0.041, 0.09), (0.036, 0.09), (0.034, 0.008), (0.0, 0.008)], plastik('#E8E2D6', 0.25, 0.6), (kx, ky, z), sub=1, segs=28)
    torus(0.024, 0.006, plastik('#E8E2D6', 0.25, 0.6), (kx + 0.046, ky, z + 0.048), axis='Y', seg=20, rseg=8)
    cyl(0.034, 0.003, duz('#2A160A', 0.2), (kx, ky, z + 0.075), bevel=0.0, segs=24)
    torus(0.042, 0.011, kagit('#D9C48A', 0.6), (0.87, -0.22, z + 0.011), seg=40, rseg=10, rz=0.011)
    cyl(0.0036, 0.16, plastik('#E2B21E', 0.4, 0.2), (0.86, -0.44, z + 0.0036), rot=(0, 0, 0.5), axis='X', bevel=0.0008, segs=6)
    cyl(0.03, 0.075, cam('#E8F0EC', 0.05), (-0.29, -0.13, z + 0.0375), bevel=0.004, segs=24)
    cyl(0.026, 0.035, metal('#8E9196', 0.45), (-0.29, -0.13, z + 0.02), bevel=0.0, segs=20)


# ------------------------------------------------------------------ isiklar
def atolye_isiklari_kur():
    """Ana menu garajinin ic isik dili: tahtanin ustunde floresan (floresan_ciz'de), kadrajin disinda sicak ampul
    (ampul_ciz, yerlestir ile), kamera tarafindan cok hafif ilik dolgu. Her sekme nesnesi icin bir spot (sahnede sonuk;
    vurgu yamalari cizilirken sirayla yanar)."""
    ld = isik('AREA', "Ays_dolgu", (AYS_KAM[0], -6.6, 2.4), (0.0, 0.0, 1.3), float(AYAR['dolgu']), (1.0, 0.92, 0.82),
              shape='RECTANGLE', size=5.0, size_y=2.5)
    try:
        ld.visible_camera = False
    except Exception:
        pass
    for kod, cx in AYS_SEKMELER:
        lo = isik('SPOT', "Ays_vurgu_" + kod, (cx, VURGU_ISIK_Y, VURGU_ISIK_Z), (cx, NESNE_Y, TEZGAH_Z + 0.10), 0.0, (1.0, 0.84, 0.62),
                  spot_size=math.radians(27.0), spot_blend=0.7, shadow_soft_size=0.03)
        try:
            lo.visible_camera = False
        except Exception:
            pass
        VURGU[kod] = lo
    if float(AYAR.get('toz', 0.0)) > 0:
        try:
            h = kutu(-6.1, 6.1, -7.6, -0.85, 0.35, 2.65, hacim_mat(float(AYAR['toz'])), bevel=0.0)
            h.name = "Ays_hacim"
            HACIM.append(h)
        except Exception as e:
            log("toz hacmi kurulamadi:", e)


def vurgu_ayarla(kod):
    """Yalniz verilen kodun spotu yanar (None: hepsi sonuk)."""
    for k, lo in VURGU.items():
        lo.data.energy = float(AYAR['vurgu']) if k == kod else 0.0


def vurgu_yamalari_ciz(sahne, px_x, px_y, ornek):
    """Her sekme nesnesi icin: bolge spot sonuk ve yanik cizilir (az ornek, tozsuz), yama = sahne + (yanik - sonuk)."""
    import numpy as np
    for h in HACIM:
        h.hide_render = True
    try:
        for kod, cx in AYS_SEKMELER:
            t2 = time.time()
            try:
                alan = vurgu_alani_px(cx, px_x, px_y)
                y0, y1 = os.path.join(OUT_DIR, "vurgu_%s_0.png" % kod), os.path.join(OUT_DIR, "vurgu_%s_1.png" % kod)
                vurgu_ayarla(None)
                ciz(y0, px_x, px_y, ornek, alan)
                vurgu_ayarla(kod)
                ciz(y1, px_x, px_y, ornek, alan)
                k0, k1 = _oku(y0), _oku(y1)
                taban = _kirp(sahne, alan, sahne.shape[0])
                hh, ww = min(taban.shape[0], k0.shape[0], k1.shape[0]), min(taban.shape[1], k0.shape[1], k1.shape[1])
                renk = np.clip(taban[:hh, :ww, :3] + (k1[:hh, :ww, :3] - k0[:hh, :ww, :3]), 0.0, 1.0)
                n = yama_yaz(renk, os.path.join(CIKTI, "vurgu_%s.png" % kod), yumusak=max(8, int(26 * px_y / 1080)))
                log("vurgu yamasi", kod, "%.2f MB, %.0f sn" % (n / 1048576.0, time.time() - t2), alan)
            except Exception:
                log("HATA vurgu yamasi", kod, "(atlandi)\n" + traceback.format_exc())
    finally:
        vurgu_ayarla(None)
        for h in HACIM:
            h.hide_render = False


# ------------------------------------------------------------------ ana
def ays_yalniz_yerlesim():
    """Render yok: yerlesim.json yalniz sabitlerden. Boy diskteki sahne.png'den (yoksa AYAR)."""
    os.makedirs(CIKTI, exist_ok=True)
    try:
        ays_ayar_oku()
    except Exception as e:
        log("cfg.json okunamadi:", e)
    px_x, px_y = int(AYAR['genislik']), int(AYAR['yukseklik'])
    boy = png_boyu(os.path.join(CIKTI, "sahne.png"))
    if boy is not None:
        px_x, px_y = boy
    log("YALNIZ YERLESIM (render yok); boy", px_x, px_y, "(diskteki sahne.png)" if boy is not None else "(AYAR; sahne.png yok)")
    ays_yerlesim_yaz(px_x, px_y)
    log("AYARLAR SAHNESI YERLESIMI BITTI ->", CIKTI)


def ana():
    global SC, ROOT
    os.makedirs(OUT_DIR, exist_ok=True)
    ays_ayar_oku()
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    tw = ays_tw(px_x, px_y)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek)
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("AyarlarSahne_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("AyarlarSahne_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.02, 0.018, 0.016, 1)      # kapali oda: dunya isigi yok denecek kadar
            bg.inputs[1].default_value = 0.05
        cd = bpy.data.cameras.new("AyarlarSahne_Cam")
        cd.sensor_width = 36
        cd.sensor_fit = 'HORIZONTAL'
        cd.type = 'PERSP'
        cd.lens = 36.0 / tw
        cd.shift_x = 0.0
        cd.shift_y = (AYS_A_UST - AYS_TH / 2.0) / tw
        cd.clip_start = 0.1
        cd.clip_end = 60.0
        try:
            cd.dof.use_dof = True
            cd.dof.focus_distance = float(AYAR['odak'])
            cd.dof.aperture_fstop = float(AYAR['fstop'])
        except Exception as e:
            log("alan derinligi yok:", e)
        _MADE['cameras'].append(cd)
        cam_o = bpy.data.objects.new("AyarlarSahne_Cam", cd)
        SC.collection.objects.link(cam_o)
        SC.camera = cam_o
        cam_o.location = AYS_KAM
        cam_o.rotation_euler = (math.pi / 2, 0.0, 0.0)
        r = SC.render
        r.engine = 'CYCLES'
        r.film_transparent = False
        r.resolution_percentage = 100
        r.image_settings.file_format = 'PNG'
        r.image_settings.color_mode = 'RGB'
        try:
            r.image_settings.color_depth = '8'
            r.image_settings.compression = int(AYAR['png_sikistirma'])
        except Exception:
            pass
        for vt in ('AgX', 'Filmic', 'Standard'):
            try:
                SC.view_settings.view_transform = vt
                break
            except Exception:
                pass
        try:
            SC.view_settings.look = 'None'
        except Exception:
            pass
        SC.view_settings.exposure = float(AYAR['pozlama'])
        try:
            SC.cycles.use_denoising = True
        except Exception:
            pass
        for ad, deger in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.025), ("adaptive_min_samples", 32), ("max_bounces", 6),
                          ("diffuse_bounces", 3), ("glossy_bounces", 4), ("transmission_bounces", 2),
                          ("transparent_max_bounces", 4), ("caustics_reflective", False), ("caustics_refractive", False),
                          ("sample_clamp_indirect", 8.0), ("volume_bounces", 0)):
            try:
                setattr(SC.cycles, ad, deger)
            except Exception:
                pass
        try:
            r.use_persistent_data = True
        except Exception:
            pass
        try:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
                SC.cycles.device = 'GPU'
        except Exception as e:
            log("gpu:", e)
        log("sahne hazir, gorunum", SC.view_settings.view_transform, "aygit", SC.cycles.device)

        t1 = time.time()
        ROOT = None
        parcalar = (
            ("oda", atolye_oda_ciz),
            ("kara tahta", kara_tahta_ciz),
            ("tezgah", tezgah_ciz),
            ("sekme nesneleri", sekme_nesneleri_ciz),
            ("panolar ve aletler", panolar_ciz),
            ("tezgahin ustu", tezgah_ustu_ciz),
            ("floresan", floresan_ciz),
            # kurulumdaki emaye abajurlu ampul (-1.15, -0.95): sola ve biraz one tasinir (kadrajin ustunde kalir; sol
            # panoya ve tezgaha sicak havuz, tahtada yansimasi olmaz)
            ("ampul", lambda: yerlestir(ampul_ciz, d=(-0.75, -0.25, 0.0))),
        )
        for ad, fn in parcalar:
            try:
                fn()
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        atolye_isiklari_kur()
        vurgu_ayarla(None)
        log("kuruldu: %d nesne %.1fs" % (len(OBJS), time.time() - t1))

        # 1) sahne (opak; spotlar sonuk)
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("sahne.png %.1f MB, %.0f sn" % (mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 2) vurgu yamalari (her sekme nesnesinin spotu)
        t2 = time.time()
        try:
            sahne = _oku(sahne_yol)
            vurgu_yamalari_ciz(sahne, px_x, px_y, max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek']))))
        except Exception:
            log("HATA vurgu yamalari (atlandi)\n" + traceback.format_exc())
        log("vurgu yamalari %.0f sn" % (time.time() - t2))

        # 3) yerlesim
        ays_yerlesim_yaz(px_x, px_y)
        log("ok ayarlar sahnesi %.1fs" % (time.time() - t1))
    finally:
        temizle()
        FLORESAN.clear()
        VURGU.clear()
        try:
            if win:
                win.scene = prev
        except Exception as e:
            log("sahne geri:", e)
        try:
            for o in list(SC.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.scenes.remove(SC)
            bpy.data.worlds.remove(world)
            for m in _MADE['materials']:
                bpy.data.materials.remove(m)
            for l in _MADE['lights']:
                bpy.data.lights.remove(l)
            for c in _MADE['cameras']:
                bpy.data.cameras.remove(c)
        except Exception as e:
            log("temizlik:", e)
        log("AYARLAR SAHNESI BITTI ->", CIKTI)


try:
    if AYS_YALNIZ_YERLESIM:
        ays_yalniz_yerlesim()
    else:
        ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
