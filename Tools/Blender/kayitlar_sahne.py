# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - "Kayitli oyunlar" ekraninin sahnesi (uc klips pano = uc kayit yuvasi).
Unity: Kurye Tycoon > Blender > Kayitlar sahnesini uret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir; Text
Editor'den de olur. Oyunda gercek zamanli 3D yok: UiKayitlarSahne.cs bu PNG'leri ust uste dizer, kayit kartlarinin icerigini
(arma, ad, gun, kasa, dugmeler) kagitlarin ustune yazar.

Sahne: ana menu, kurulum ekrani ve odul duvariyla AYNI kucuk kurye garaji; bu duvar ana menu kamerasinin ARKASINDAKI duvar
(garaj planinda y = ODA_Y_ON: oteki uc duvar kepenk, kurulum duvari ve odul duvari). Kamera duvara DIK bakar (kagitlar resimde
duz dikdortgen: arayuz yazisi perspektifsiz, tam kenarlara oturur) ve yakin plandir (kagit ~365 x 547 piksel: kart okunur).
  - duvarda yatay tahtalardan ahsap pano, ustunde civilere asili uc klips pano (sunta levha, metal klips, tel aski).
    Her klipste bir dosya (kagittan biraz buyuk karton, sag kenarinda tirnak) ve ustunde duz bir kagit; kagidin ustunde klipsin
    hemen altinda basili bir bant ve ince bir cizgi.
  - solda: duvarda anahtar askiligi (etiketli anahtarlar), galvaniz elektrik borusu ve anahtar kutusu, onde sac dosya dolabinin
    ustu (klasorler, kucuk arsiv kutusu); sagda: duvar takvimi, sag ustte emaye abajurlu calisma lambasi (sicak isik havuzu),
    onde ust uste koliler (bant rulosu); panonun altinda duvar boyunca sarkan kablo, en altta garajin yesil yagli boya kusagi.
  Yer (zemin) kadrajda yok: kartlarin okunmasi icin yakin plan secildi; "yerde koli" kadraja alttan giren koli yigini oldu.

SIRKET RENGI (yuva basina): dosya + bant ANA, bandin altindaki cizgi IKINCIL malzeme (notr gri: kurulum_sahne.py > boyanir).
Kurulumdaki maske cizimi (maske_ciz: ana kirmizi, ikincil yesil, gerisi holdout) bir kez yapilir, maske yuvalara SUTUN olarak
bolunur (yuvalar yatayda ayrik) ve alti saydam katman yazilir. Arayuz dolu yuvayi kaydin sirket renklerine, bos yuvayi notr
karton rengine boyar (bos dosya, bos kagit).

Malzemeler, geometri yardimcilari, koli, isik / cizim / maske / katman yazicilari kurulum_sahne.py'den; boyali sac, takvim
cizgisi (cizgi), duvar kusagi (duvar_kusagi) ana_menu_garaj.py'den gelir: ana_menu_garaj.py'nin sonundaki "ana()" cagrisindan
onceki kismi BU betigin ad alaninda calistirilir (o da kurulum_sahne.py'yi ayni sekilde yukler; iki dosya da degismez, orada
yapilan malzeme degisikligi buraya da yansir). Kamera ve isik dili ayni (Cycles, AgX, pozlama, alan derinligi, gurultu giderme).

Ciktilar (Resources/UI/Kayitlar/; PNG .meta'larini Unity uretir, ice aktarma ayari Editor/ArayuzDokuAyari.cs):
  sahne.png                       opak sahne (AYAR genislik x yukseklik; varsayilan 1920 x 1080)
  katman_yuva<N>_ana.png          saydam, kirpilmis: N. yuvanin dosyasi ve bandi (N = 1..3)
  katman_yuva<N>_ikincil.png      saydam, kirpilmis: N. yuvanin bant cizgisi
  yerlesim.json                   BU BETIK YAZAR: kagitlarin, bantlarin, katmanlarin resimdeki yeri (0-1; x saga, y asagi),
                                  "cover" hizasi, guvenli alan. UiKayitlarSahne.cs okur. Elle degistirme.
                                  "canli": hareketli arayuz katmanlarinin (UiKayitlarCanli.cs) tutundugu yerler: calisma
                                  lambasi, anahtarlar, takvimin kosesi, klips panolar (kys_canli).
Ayar: ~/FoxCourier/hud_icons_final/kayitlar_sahne/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.45, "ampul": 90, "ornek": 128}).
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek; ayni dosyalara yazar).
YALNIZ YERLESIM (render yok, saniyeler): KURYE_KAYITLAR_SADECE=yerlesim (Unity: Kurye Tycoon > Blender > Kayitlar sahnesi:
yalniz yerlesim). Sahne kurulmaz; kagit / bant dikdortgenleri ve guvenli alan asagidaki sabitlerden yeniden hesaplanir,
diskteki yerlesim.json'un katmanlar dizisi ve bant isiklari oldugu gibi kalir. Klips panolarin yeri / kamera degistiyse
resimler eskir: tam uretim gerekir. GEOMETRI bolumu saf Python oldugu icin ayni is Blender'siz de yapilir (bolumu calistirip
kys_eski_yerlesim + kys_yerlesim_yaz cagirmak yeter).
Olcu metre; x saga, z yukari, kamera -Y'den +Y'ye dik bakar (duvar y = 0).
"""
import os
import math
import json

# ================================================================== GEOMETRI (saf Python; Blender gerekmez)
# Bu bolum (KYS-GEOMETRI-BASLA .. KYS-GEOMETRI-BITTI) yalniz math kullanir: Blender'siz sayisal kontrol bu bolumu calistirir
# (kamera izdusumu ile kagit dikdortgenleri dogru mu, guvenli alan 4:3'e sigiyor mu). Sahne cizimi AYNI sabitleri kullanir.
# KYS-GEOMETRI-BASLA
KYS_YUVA = 3
# Kamera: (x, y, z), +Y'ye dik bakar. KYS_TW: yatay tanjant genisligi (duvarda ~1.89 m); KYS_A_UST: ust kenarin egimi.
KYS_KAM = (0.0, -3.2, 1.60)
KYS_TW = 0.592
KYS_A_UST = 0.1344
# Ahsap pano (duvarda): x, z sinirlari; on yuzu y = KYS_PANO_Y
KYS_PANO = dict(x0=-0.70, x1=0.70, z0=1.13, z1=1.93)
KYS_PANO_Y = -0.026
# Klips panolar: merkez x'leri; levha (sunta), dosya, kagit (merkez z = KYS_KAGIT_Z)
KYS_YUVA_X = (-0.44, 0.0, 0.44)
KYS_LEVHA = dict(g=0.40, z0=1.195, z1=1.815)
KYS_KAGIT = dict(g=0.36, y=0.54)
KYS_KAGIT_Z = 1.495
KYS_DOSYA = dict(yan=0.0125, alt=0.0125, ust=0.005, tirnak_g=0.020, tirnak_z0=0.105, tirnak_z1=0.205)
# y duzlemleri (kameraya dogru eksi): levha onu, dosya onu, kagit onu, baski (bant ve cizgi) onu
KYS_Y_LEVHA = KYS_PANO_Y - 0.007
KYS_Y_DOSYA = KYS_Y_LEVHA - 0.0015
KYS_Y_KAGIT = KYS_Y_DOSYA - 0.0030
KYS_Y_BASKI = KYS_Y_KAGIT - 0.0002
# Bant (kagidin ust kenarindan asagi; klipsin cenesinin altinda) ve altindaki ince cizgi
KYS_BANT = dict(ust=0.045, alt=0.097)
KYS_CIZGI = dict(ust=0.1000, alt=0.1055)
KYS_KLIPS_UST = 1.862        # klipsin kolunun ust ucu (guvenli alanin ust siniri)
KYS_HIZA = (0.5, 0.25)       # pencere resimden genis / darken tasan kismin ne kadari soldan / ustten kirpilir
# Cevredeki esyalar (cizimleri asagida: ky_anahtarlik_ciz, ky_takvim_ciz, ky_lamba_ciz AYNI sabitleri kullanir). Arayuzun
# hareketli katmanlari (UiKayitlarCanli.cs) yerlerini bunlardan alir: kys_canli -> yerlesim.json > canli.
KYS_LEVHA_KOSE = 0.014       # sunta levhanin kose yaricapi
KYS_CIVI_Z = 0.036           # klips panonun asildigi civi: levhanin ust kenarindan bu kadar yukarida (panonun sallanma / olcek ekseni)
# Anahtar askiligi: ahsap cita (x0, x1, z0, z1; on yuzu y = KYS_ASKI_Y) ve kancalardaki anahtarlar (x, etiket rengi, egim, boy)
KYS_ASKI = dict(x0=-0.94, x1=-0.80, z0=1.790, z1=1.826)
KYS_ASKI_Y = -0.016
KYS_ANAHTARLAR = ((-0.915, '#C8331F', 0.10, 0.050), (-0.870, '#2F5E8C', -0.07, 0.044), (-0.825, '#D9A22E', 0.05, 0.056))
KYS_ANAHTAR_Y = -0.0325      # anahtarlarin ve etiketlerin durdugu duzlem
# Duvar takvimi: sayfa (x0, x1, z0, z1; on yuzu y = KYS_TAKVIM_Y). Gun izgarasi 7 x 5: kys_takvim_izgara.
KYS_TAKVIM = dict(x0=0.745, x1=0.925, z0=1.46, z1=1.74)
KYS_TAKVIM_Y = -0.017
# Calisma lambasi: abajurun tepesi ve isigin baktigi nokta (duvarda); ampul tepeden 0.04, abajurun agzi 0.095 m ileride
KYS_LAMBA = (0.80, -0.30, 1.905)
KYS_LAMBA_HEDEF = (0.50, -0.02, 1.36)
KYS_LAMBA_AGIZ = 0.095


def kys_th(px_x, px_y):
    return KYS_TW * float(px_y) / float(px_x)


def kys_resimde(x, y, z, th):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1). kurulum_sahne.py > resimde ile ayni hesap."""
    t = y - KYS_KAM[1]
    return (0.5 + (x - KYS_KAM[0]) / (KYS_TW * t), (KYS_A_UST - (z - KYS_KAM[2]) / t) / th)


def kys_yuva_kutulari(i):
    """i. yuvanin dunya dikdortgenleri (x0, x1, z0, z1): levha, dosya, kagit, bant, cizgi."""
    cx = KYS_YUVA_X[i]
    kg, ky = KYS_KAGIT['g'], KYS_KAGIT['y']
    kx0, kx1 = cx - kg / 2.0, cx + kg / 2.0
    kz0, kz1 = KYS_KAGIT_Z - ky / 2.0, KYS_KAGIT_Z + ky / 2.0
    d = KYS_DOSYA
    return dict(
        levha=(cx - KYS_LEVHA['g'] / 2.0, cx + KYS_LEVHA['g'] / 2.0, KYS_LEVHA['z0'], KYS_LEVHA['z1']),
        dosya=(kx0 - d['yan'], kx1 + d['yan'], kz0 - d['alt'], kz1 + d['ust']),
        kagit=(kx0, kx1, kz0, kz1),
        bant=(kx0, kx1, kz1 - KYS_BANT['alt'], kz1 - KYS_BANT['ust']),
        cizgi=(kx0, kx1, kz1 - KYS_CIZGI['alt'], kz1 - KYS_CIZGI['ust']))


def kys_alan(k, y, th):
    """Duvara paralel dunya dikdortgeni (x0, x1, z0, z1; duzlemi y) -> resimdeki yeri (u0, v0, u1, v1)."""
    u0, v0 = kys_resimde(k[0], y, k[3], th)
    u1, v1 = kys_resimde(k[1], y, k[2], th)
    return (u0, v0, u1, v1)


def kys_sutunlar(th):
    """Maskeyi yuvalara bolen sutun sinirlari (u; KYS_YUVA + 1 deger): bir dosyanin sag ucu (tirnak dahil) ile sonraki
    dosyanin sol kenari arasindaki boslugun ortasi, uclarda 0 ve 1."""
    sinir = [0.0]
    for i in range(KYS_YUVA - 1):
        sag = kys_yuva_kutulari(i)['dosya'][1] + KYS_DOSYA['tirnak_g']
        sol = kys_yuva_kutulari(i + 1)['dosya'][0]
        sinir.append(kys_resimde((sag + sol) / 2.0, KYS_Y_DOSYA, KYS_KAGIT_Z, th)[0])
    return sinir + [1.0]


def kys_guvenli(th):
    """Her pencere oraninda gorunmesi gereken alan: uc levha (klipsin ustunden levhanin altina), kucuk payla."""
    a = kys_yuva_kutulari(0)['levha']
    b = kys_yuva_kutulari(KYS_YUVA - 1)['levha']
    u0, v0 = kys_resimde(a[0], KYS_Y_LEVHA, KYS_KLIPS_UST, th)
    u1, v1 = kys_resimde(b[1], KYS_Y_LEVHA, a[2], th)
    return (u0 - 0.006, v0 - 0.006, u1 + 0.006, v1 + 0.008)


def kys_takvim_izgara():
    """Takvimin gun izgarasi (gx0, gx1, gz0, gz1) ve hucre boyu (cw, ch): 7 sutun x 5 satir, ust satir gz1'de."""
    T = KYS_TAKVIM
    h = T['z1'] - T['z0']
    gx0, gx1, gz0, gz1 = T['x0'] + 0.01, T['x1'] - 0.01, T['z0'] + 0.012, T['z1'] - h * 0.50
    return gx0, gx1, gz0, gz1, (gx1 - gx0) / 7.0, (gz1 - gz0) / 5.0


def _kys_kirp(a):
    return min(1.0, max(0.0, a))


def kys_canli(th):
    """Hareketli arayuz katmanlarinin (UiKayitlarCanli.cs) tutundugu yerler; hepsi resimde 0-1 (x saga, y asagi).
    m: o derinlikte 1 metrenin resim genisligine orani (arayuz metreyi piksele bununla cevirir).
      lamba / lambaHedef: abajurun agzinin ortasi ve isigin duvarda baktigi nokta (toz zerreleri bu eksenin cevresinde).
      anahtarlar: her anahtarin (halka, anahtar, etiket, duvardaki golgesi) kesilecek dikdortgeni ve kancadaki donme noktasi.
      takvim: sayfanin sag alt kosesi (kenarlari hucre ortalarinda: izgara cizgisi dikis yerine denk gelmez), donme noktasi
              sol ust kosesi.
      panolar: her klips panonun levhasi (x0..y1; kose: kose yaricapi, resim genisligine oran), asildigi civi (px, py: fare
               ustundeyken olcegin sabit noktasi), klipsin ortasi (kx, ky) ve dosyanin levhadan tasan tirnagi (tx0..ty1)."""
    def nokta(x, y, z):
        u, v = kys_resimde(x, y, z, th)
        return {"x": round(u, 5), "y": round(v, 5), "m": round(1.0 / (KYS_TW * (y - KYS_KAM[1])), 5)}

    def kesit(x0, x1, z0, z1, y, px, pz):
        a = kys_alan((x0, x1, z0, z1), y, th)
        p = kys_resimde(px, y, pz, th)
        return {"x0": round(_kys_kirp(a[0]), 5), "y0": round(_kys_kirp(a[1]), 5), "x1": round(_kys_kirp(a[2]), 5), "y1": round(_kys_kirp(a[3]), 5),
                "px": round(p[0], 5), "py": round(p[1], 5)}

    # calisma lambasi: agiz = tepe + yon * KYS_LAMBA_AGIZ
    lp, lh = KYS_LAMBA, KYS_LAMBA_HEDEF
    d = [lh[k] - lp[k] for k in range(3)]
    boy = math.sqrt(sum(c * c for c in d))
    agiz = [lp[k] + d[k] / boy * KYS_LAMBA_AGIZ for k in range(3)]
    # anahtarlar: kesit citanin hemen altindan golgenin ucuna; yanlarda komsu anahtarin kesitine dayanir (aralik 0.045 m)
    z0 = KYS_ASKI['z0']
    anahtarlar = [kesit(x - 0.027, x + 0.018, z0 - 0.118, z0 - 0.0015, KYS_ANAHTAR_Y, x, z0 - 0.003) for (x, _r, _a, _b) in KYS_ANAHTARLAR]
    # takvim: sag alt kose (sutun 4.5'ten, satir 2.5'ten itibaren), disarida duvar payi (sayfanin golgesi de doner)
    T = KYS_TAKVIM
    gx0, _gx1, _gz0, gz1, cw, ch = kys_takvim_izgara()
    tx, tz = gx0 + 4.5 * cw, gz1 - 2.5 * ch
    takvim = kesit(tx, T['x1'] + 0.012, T['z0'] - 0.012, tz, KYS_TAKVIM_Y, tx, tz)
    panolar = []
    for i in range(KYS_YUVA):
        K = kys_yuva_kutulari(i)
        lv, ds = K['levha'], K['dosya']
        cx = KYS_YUVA_X[i]
        a = kys_alan(lv, KYS_Y_LEVHA, th)
        civi = kys_resimde(cx, KYS_Y_LEVHA, lv[3] + KYS_CIVI_Z, th)
        klips = kys_resimde(cx, KYS_Y_KAGIT, lv[3] - 0.02, th)
        zc, h2 = (ds[2] + ds[3]) / 2.0, (ds[3] - ds[2]) / 2.0
        t = kys_alan((lv[1], ds[1] + KYS_DOSYA['tirnak_g'] + 0.005, zc + h2 - KYS_DOSYA['tirnak_z1'] - 0.006, zc + h2 - KYS_DOSYA['tirnak_z0'] + 0.006),
                     KYS_Y_DOSYA, th)
        m = 1.0 / (KYS_TW * (KYS_Y_LEVHA - KYS_KAM[1]))
        panolar.append({"x0": round(a[0], 5), "y0": round(a[1], 5), "x1": round(a[2], 5), "y1": round(a[3], 5),
                        "px": round(civi[0], 5), "py": round(civi[1], 5), "kx": round(klips[0], 5), "ky": round(klips[1], 5),
                        "tx0": round(t[0], 5), "ty0": round(t[1], 5), "tx1": round(t[2], 5), "ty1": round(t[3], 5),
                        "kose": round(KYS_LEVHA_KOSE * m, 5), "m": round(m, 5)})
    return {"lamba": nokta(*agiz), "lambaHedef": nokta(*lh), "anahtarlar": anahtarlar, "takvim": takvim, "panolar": panolar}


KYS_SURUM = 1
KYS_ACIKLAMA = (
    "Kayitli oyunlar sahnesinin yerlesimi. Tools/Blender/kayitlar_sahne.py YAZAR (elle degistirme), UiKayitlarSahne.cs okur. "
    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). yuvalar: her kayit yuvasinin kagidi (x0, y0, x1, y1; "
    "arayuz kart icerigini buraya yazar), kagida basili bant (bx0, by0, bx1, by1; yuva numarasi buraya) ve bandin isigi "
    "(r, g, b: ana katmanin o bolgedeki parlakligi; bant yazisi ikincil renk x bu isik). katmanlar: sirket rengine boyanan "
    "saydam PNG'ler (katman_<kod>.png; yuva 0 tabanli, renk 0 = ana, 1 = ikincil). hizaX / hizaY: pencere orani resimden "
    "farkliyken tasan kismin ne kadari soldan / ustten kirpilir (0-1). guvenli: her oranda gorunmesi gereken alan (uc klips "
    "pano); arayuz sahneyi buna gore kaydirir / kucultur. kamera: sahnenin kamerasi (metre; kontrol icin). canli: hareketli "
    "katmanlarin (UiKayitlarCanli.cs) tutundugu yerler: lamba / lambaHedef (abajurun agzi, isigin baktigi nokta; m: o "
    "derinlikte 1 metrenin resim genisligine orani), anahtarlar ve takvim (kesilip dondurulen dikdortgen ve donme noktasi "
    "px, py), panolar (levha, civi px / py, klips kx / ky, tirnak tx0..ty1, kose yaricapi).")


def kys_yerlesim(px_x, px_y, katmanlar=(), isiklar=None):
    """yerlesim.json'un icerigi. katmanlar: [{'kod', 'yuva', 'renk', 'x0', 'y0', 'x1', 'y1'}]; isiklar: yuva -> [r, g, b]."""
    th = kys_th(px_x, px_y)
    yuvalar = []
    for i in range(KYS_YUVA):
        k = kys_yuva_kutulari(i)
        ka = kys_alan(k['kagit'], KYS_Y_KAGIT, th)
        ba = kys_alan(k['bant'], KYS_Y_BASKI, th)
        isik = (isiklar or {}).get(i) or [1.0, 1.0, 1.0]
        yuvalar.append({"x0": round(ka[0], 5), "y0": round(ka[1], 5), "x1": round(ka[2], 5), "y1": round(ka[3], 5),
                        "bx0": round(ba[0], 5), "by0": round(ba[1], 5), "bx1": round(ba[2], 5), "by1": round(ba[3], 5),
                        "r": round(float(isik[0]), 4), "g": round(float(isik[1]), 4), "b": round(float(isik[2]), 4)})
    g = kys_guvenli(th)
    return {
        "aciklama": KYS_ACIKLAMA,
        "surum": KYS_SURUM,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "hizaX": KYS_HIZA[0],
        "hizaY": KYS_HIZA[1],
        "guvenli": {"x0": round(g[0], 5), "y0": round(g[1], 5), "x1": round(g[2], 5), "y1": round(g[3], 5)},
        "yuvalar": yuvalar,
        "katmanlar": list(katmanlar),
        "kamera": {"x": KYS_KAM[0], "y": KYS_KAM[1], "z": KYS_KAM[2], "yaw": 0.0, "tw": KYS_TW, "ust": KYS_A_UST},
        "canli": kys_canli(th),
    }


def kys_yerlesim_yaz(yol, px_x, px_y, katmanlar=(), isiklar=None):
    veri = kys_yerlesim(px_x, px_y, katmanlar, isiklar)
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    return veri


def kys_eski_yerlesim(yol):
    """Diskteki yerlesim.json'dan (varsa) katmanlar ve bant isiklari: yalniz-yerlesim kipi bunlari korur."""
    try:
        with open(yol, encoding="utf-8") as fh:
            eski = json.load(fh)
    except Exception:
        return [], {}
    katmanlar = [k for k in (eski.get("katmanlar") or []) if isinstance(k, dict) and k.get("kod")]
    isiklar = {}
    for i, y in enumerate(eski.get("yuvalar") or []):
        if isinstance(y, dict) and all(a in y for a in ("r", "g", "b")):
            isiklar[i] = [y["r"], y["g"], y["b"]]
    return katmanlar, isiklar
# KYS-GEOMETRI-BITTI


# ================================================================== Blender
_kok = os.environ.get("KURYE_TYCOON_KOK", "")

# ana_menu_garaj.py'nin yardimcilari (o da kurulum_sahne.py'ninkileri yukler): dosyanin sonundaki "try: ana()" cagrisindan
# onceki kisim bu ad alaninda calistirilir. Hicbir sey cizmez. Asagida bizim sabitlerimiz (kamera, AYAR, cikti) ustune yazilir.
_amg_yol = os.path.join(_kok, "Tools", "Blender", "ana_menu_garaj.py") if _kok else "ana_menu_garaj.py"
with open(_amg_yol, encoding="utf-8") as _fh:
    _amg_kaynak = _fh.read()
_amg_son = _amg_kaynak.rfind("\ntry:\n    ana()")
if _amg_son < 0:
    raise RuntimeError("ana_menu_garaj.py'nin sonunda ana() cagrisi bulunamadi (yardimcilar yuklenemedi)")
exec(compile(_amg_kaynak[:_amg_son] + "\n", _amg_yol, 'exec'))
del _amg_kaynak

import random
from mathutils import Vector, Matrix

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kayitlar_sahne")
CIKTI = os.path.join(_kok, "Resources", "UI", "Kayitlar") if _kok else OUT_DIR

# Pozlama, ampul rengi, calisma lambasi ve alan derinligi kurulum / ana menu garajiyla ayni dilde (tonlar tutsun). Gunes ve toz
# hacmi yok (kapali kose; cizim hizli): tek tam kare + tek maske cizimi.
AYAR = dict(genislik=1920, yukseklik=1080, ornek=192, ornek_maske=40, pozlama=0.35, png_sikistirma=90,
            ampul=70.0,         # tavandaki emaye abajurlu ampul (kadraj disinda; W): panoyu ustten, hafif soldan aydinlatir
            masa_lambasi=5.0,   # sag ustteki calisma lambasi (W): takvime ve sagdaki kagida sicak isik havuzu
            dolgu=12.0,         # kamera tarafindan cok hafif ilik dolgu (W)
            gok=0.02,           # dunya arka plani (kapali oda: neredeyse karanlik)
            fstop=2.4, odak=3.16,
            katman_kazanc=1.6)

# Kamera (kurulum_sahne.py ile ayni duzen; ana_menu_garaj.py'nin resimde'si KAM_YAW = 0 ile dik bakar). Degerler GEOMETRI'den.
KAM_X, KAM_Y, KAM_Z = KYS_KAM
KAM_YAW = 0.0
TW, A_UST = KYS_TW, KYS_A_UST
TH = TW * 9.0 / 16.0

ODA = dict(x0=-3.0, x1=3.0, y_on=-6.0)      # kose: duvarin kadraja giren kismi ~1.9 m; oda isik yansisin diye kapali


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


# ------------------------------------------------------------------ duvar ve oda
def ky_oda_ciz():
    """Sivali duvar (garajla ayni siva, yesil yagli boya kusak, cizgi, supurgelik), beton zemin, tavan ve cevre duvarlar
    (kadrajda yalniz arka duvar var; otekiler isik yansimasi icin), duvarda galvaniz boru ve anahtar kutusu."""
    bt, sv = beton(), siva()
    x0, x1, yo = ODA['x0'], ODA['x1'], ODA['y_on']
    kutu(x0 - 0.3, x1 + 0.3, yo - 0.3, 0.3, -0.25, 0.0, bt, bevel=0.0)
    kutu(x0 - 0.2, x1 + 0.2, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)                              # arka duvar (yuzu y = 0)
    kutu(x0 - 0.2, x0, yo - 0.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(x1, x1 + 0.2, yo - 0.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(x0 - 0.2, x1 + 0.2, yo - 0.2, yo, 0.0, 3.2, sv, bevel=0.0)
    kutu(x0 - 0.2, x1 + 0.2, yo - 0.2, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)       # tavan
    duvar_kusagi(x0, x1, 0.0, 0.0, 'x')
    # elektrik borusu (yukaridan iner) ve anahtar kutusu: panonun solunda
    gal = metal('#9A9DA1', 0.45)
    xb = -0.75
    boru((xb, -0.03, 2.20), (xb, -0.03, 1.51), 0.009, gal, segs=14)
    for z in (1.98, 1.62):
        yol_boru([(xb - 0.025, -0.002, z), (xb - 0.02, -0.036, z), (xb, -0.041, z), (xb + 0.02, -0.036, z), (xb + 0.025, -0.002, z)],
                 0.006, gal, segs=6, yassi=0.35, ad="Kelepce")
    kutu(xb - 0.04, xb + 0.04, -0.035, 0.0, 1.40, 1.51, plastik('#E4E0D6', 0.45), bevel=0.006)
    kutu(xb - 0.015, xb + 0.015, -0.042, -0.03, 1.43, 1.48, plastik('#F4F1EA', 0.35), bevel=0.003)
    # panonun altinda duvar boyunca sarkan uzatma kablosu (anahtar kutusundan saga)
    yol_boru(egri([(xb, -0.02, 1.40), (xb + 0.01, -0.016, 1.26), (-0.70, -0.014, 1.12), (-0.52, -0.012, 1.075), (-0.20, -0.012, 1.092),
                   (0.12, -0.012, 1.066), (0.42, -0.012, 1.088), (0.66, -0.016, 1.06), (0.80, -0.03, 1.02)], 8),
             0.0038, plastik('#141416', 0.5), segs=7, ad="Kablo")
    for x in (-0.36, 0.27):                                                                   # kablo kroseleri
        kutu(x - 0.006, x + 0.006, -0.019, 0.0, 1.07, 1.10, plastik('#E9E6DE', 0.4), bevel=0.002)


def ky_pano_ciz():
    """Ahsap pano: bes yatay tahta (aralari derzli, uclari vidali), duvara iki dikme ile bagli."""
    P = KYS_PANO
    n = 5
    ara = 0.0025
    h = (P['z1'] - P['z0'] - ara * (n - 1)) / n
    tonlar = (('#5A3A1E', '#9A6A3A'), ('#553619', '#946435'), ('#5E3E22', '#A06E3E'), ('#58381C', '#986838'), ('#5C3C20', '#9C6C3C'))
    vida = metal('#8E9196', 0.4, 0.9)
    for i in range(n):
        z0 = P['z0'] + i * (h + ara)
        koyu, acik = tonlar[i % len(tonlar)]
        kutu(P['x0'], P['x1'], KYS_PANO_Y, -0.006, z0, z0 + h, ahsap(koyu, acik, 0.55, 'X', 12.0 + i, 0.10, 0.7), bevel=0.0025, seg=2)
        for x in (P['x0'] + 0.035, P['x1'] - 0.035):
            for dz in (0.3, 0.7):
                cyl(0.0045, 0.002, vida, (x, KYS_PANO_Y - 0.0008, z0 + h * dz), axis='Y', bevel=0.0005, segs=10)
    dikme = ahsap('#3A2414', '#6A4626', 0.6, 'Z', 10.0, 0.05, 0.8)
    for x in (P['x0'] + 0.035, P['x1'] - 0.035):
        kutu(x - 0.03, x + 0.03, -0.006, 0.0, P['z0'] + 0.01, P['z1'] - 0.01, dikme, bevel=0.0)


# ------------------------------------------------------------------ klips pano (yuva)
def ky_klips_pano_ciz(i):
    """i. kayit yuvasi: civide tel askiyla asili sunta levha, metal klips, dosya (ANA), duz kagit, kagida basili bant (ANA) ve
    cizgi (IKINCIL). Kagit ve bant kameraya paralel duz yuzeyler: resimdeki yerleri kys_yuva_kutulari'ndan (yerlesim.json)."""
    K = kys_yuva_kutulari(i)
    cx = KYS_YUVA_X[i]
    rnd = random.Random(31 + i)
    # levha (koseleri yuvarlak sunta)
    lv = K['levha']
    lw, lh = lv[1] - lv[0], lv[3] - lv[2]
    prism(yuvarlak_dikdortgen(lw, lh, KYS_LEVHA_KOSE), 0.005, ahsap('#4E361F', '#80603A', 0.62, 'Z', 16.0, 0.0, 0.5),
          loc=(cx, KYS_Y_LEVHA + 0.0025, (lv[2] + lv[3]) / 2.0), bevel=0.0012, seg=2)
    # dosya (ANA): kagittan biraz buyuk karton, sag kenarinda tirnak
    ds = K['dosya']
    d = KYS_DOSYA
    zc = (ds[2] + ds[3]) / 2.0
    w2, h2 = (ds[1] - ds[0]) / 2.0, (ds[3] - ds[2]) / 2.0
    t0, t1 = h2 - d['tirnak_z1'], h2 - d['tirnak_z0']
    pts = [(-w2, -h2), (w2, -h2), (w2, t0), (w2 + d['tirnak_g'], t0 + 0.006), (w2 + d['tirnak_g'], t1 - 0.006), (w2, t1), (w2, h2), (-w2, h2)]
    ana_boya(prism(pts, 0.0015, boyanir('mat'), loc=(cx, KYS_Y_DOSYA + 0.00075, zc), bevel=0.0))
    # alttaki yaprak (hafif donuk, koseleri dosyanin kenar payinda gorunur) ve ustteki DUZ kagit
    kg = K['kagit']
    kw, kh = kg[1] - kg[0], kg[3] - kg[2]
    kz = (kg[2] + kg[3]) / 2.0
    yaprak(kw, kh, kagit('#EDE7D8'), (cx + rnd.uniform(-0.002, 0.002), KYS_Y_DOSYA - 0.0007, kz - 0.002), rz=rnd.choice((-1, 1)) * rnd.uniform(0.008, 0.014),
           kivrik=0.0008, tohum=7 + i, yatay=False)
    kutu(kg[0], kg[1], KYS_Y_KAGIT, KYS_Y_KAGIT + 0.0004, kg[2], kg[3], kagit('#F4EFE3'), bevel=0.0)
    # basili bant (ANA) ve cizgi (IKINCIL): kagidin yuzeyinde, 0.2 mm
    bn, cz = K['bant'], K['cizgi']
    ana_boya(kutu(bn[0], bn[1], KYS_Y_BASKI, KYS_Y_KAGIT, bn[2], bn[3], boyanir('mat'), bevel=0.0))
    iki_boya(kutu(cz[0], cz[1], KYS_Y_BASKI, KYS_Y_KAGIT, cz[2], cz[3], boyanir('mat'), bevel=0.0))
    # klips: yayli rulo, kagidi tutan cene, kol, iki percin; ustte tel aski ve civi
    krom = metal('#B9BCC0', 0.30, 0.6)
    zt = lv[3]
    cyl(0.0085, 0.13, krom, (cx, KYS_Y_KAGIT - 0.0095, zt - 0.014), axis='X', bevel=0.001, segs=20)
    box((0.15, 0.0025, 0.056), krom, (cx, KYS_Y_KAGIT - 0.0042, zt - 0.042), rot=(0.10, 0, 0), bevel=0.001)
    box((0.11, 0.0025, 0.046), krom, (cx, KYS_Y_KAGIT - 0.0135, zt + 0.012), rot=(0.32, 0, 0), bevel=0.001)
    box((0.15, 0.004, 0.006), krom, (cx, KYS_Y_KAGIT - 0.0025, zt - 0.0685), bevel=0.0015)                 # cenenin kivrik ucu
    for s in (-1, 1):
        cyl(0.0042, 0.002, metal('#8E9196', 0.4, 0.9), (cx + s * 0.052, KYS_Y_KAGIT - 0.0062, zt - 0.03), axis='Y', bevel=0.0005, segs=10)
    civi_z = zt + KYS_CIVI_Z
    torus(0.013, 0.0014, metal('#6E7176', 0.42), (cx, KYS_Y_LEVHA - 0.004, civi_z - 0.012), axis='Y', seg=28, rseg=6)
    cyl(0.0028, 0.03, metal('#6E7176', 0.42), (cx, KYS_PANO_Y - 0.013, civi_z), axis='Y', bevel=0.0, segs=8)
    cyl(0.006, 0.0018, metal('#8E9196', 0.4), (cx, KYS_PANO_Y - 0.0285, civi_z), axis='Y', bevel=0.0005, segs=12)


# ------------------------------------------------------------------ cevre: anahtarlar, takvim, dolap, koliler, lamba
def ky_anahtarlik_ciz():
    """Duvarda ahsap anahtar askiligi (uc kanca): halkali anahtarlar, renkli plastik etiketler."""
    x0, x1, z0, z1 = KYS_ASKI['x0'], KYS_ASKI['x1'], KYS_ASKI['z0'], KYS_ASKI['z1']
    kutu(x0, x1, KYS_ASKI_Y, 0.0, z0, z1, ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 14.0, 0.12, 0.7), bevel=0.003, seg=2)
    pirinc = metal('#B9A56A', 0.35, 0.8)
    celik = metal('#A7A9AC', 0.35, 0.8)
    for k, (x, renk, aci, boy) in enumerate(KYS_ANAHTARLAR):
        yol_boru([(x, -0.016, z0 + 0.014), (x, -0.030, z0 + 0.010), (x, -0.034, z0 + 0.002), (x, -0.030, z0 - 0.004), (x, -0.026, z0 - 0.002)],
                 0.0016, celik, segs=6, ad="Kanca")
        zh = z0 - 0.014
        torus(0.011, 0.0011, celik, (x, -0.031, zh), axis='Y', seg=24, rseg=6)
        # anahtar: bas (disk) + govde; halkadan hafif egik sarkar
        cyl(0.0095, 0.0018, pirinc, (x + 0.004, -0.0325, zh - 0.016), axis='Y', bevel=0.0005, segs=16)
        box((0.0065, 0.0018, boy), pirinc, (x + 0.004 + math.sin(aci) * boy * 0.5, -0.0325, zh - 0.022 - boy * 0.5), rot=(0, aci, 0), bevel=0.0006)
        # plastik etiket
        box((0.020, 0.003, 0.034), plastik(renk, 0.4, 0.2), (x - 0.008, -0.0345, zh - 0.030), rot=(0, -aci * 1.5, 0), bevel=0.003)
        box((0.013, 0.0006, 0.016), kagit('#F7F4EC'), (x - 0.008, -0.0362, zh - 0.032), rot=(0, -aci * 1.5, 0), bevel=0.0)


def ky_takvim_ciz():
    """Civide asili kucuk duvar takvimi (ana menu garajindaki takvimin kucugu): ustte fotograf, altta gun izgarasi; iki gun
    kirmizi halkali (fatura gunleri), gecen gunler carpili. Panonun saginda, calisma lambasinin isiginda."""
    x0, x1, z0, z1 = KYS_TAKVIM['x0'], KYS_TAKVIM['x1'], KYS_TAKVIM['z0'], KYS_TAKVIM['z1']
    xm = (x0 + x1) / 2
    w, h = x1 - x0, z1 - z0
    cyl(0.003, 0.04, metal('#8E9196', 0.35), (xm, -0.02, z1 + 0.018), axis='Y', bevel=0.0, segs=8)
    yaprak(0.11, 0.15, yazili_kagit('#F2EDE0', '#3A3C46', 150.0, 'Z'), (x0 + 0.03, -0.012, z0 + 0.06), rz=0.10, kivrik=0.003, tohum=5, yatay=False)
    kutu(x0, x1, -0.017, -0.015, z0, z1, kagit('#FBF8EF'), bevel=0.0)
    foto = _mat(('am_takvim_foto',), "Am_takvim_foto", '#5C86A8', 0.6, None)
    kutu(x0 + 0.01, x1 - 0.01, -0.0185, -0.017, z1 - h * 0.40, z1 - 0.01, foto, bevel=0.0)
    kutu(x0 + 0.01, x1 - 0.01, -0.0186, -0.0172, z1 - h * 0.40, z1 - h * 0.30, duz('#C9A15A', 0.6), bevel=0.0)
    kutu(x0 + 0.01, x1 - 0.01, -0.0186, -0.0172, z1 - h * 0.47, z1 - h * 0.43, duz('#B3261E', 0.6), bevel=0.0)
    for k in range(7):
        cyl(0.003, 0.009, metal('#4A4F55', 0.4), (x0 + 0.02 + k * (w - 0.04) / 6.0, -0.019, z1 + 0.001), axis='X', bevel=0.0, segs=8)
    ink = duz('#55575E', 0.7)
    gx0, gx1, gz0, gz1, cw, ch = kys_takvim_izgara()
    for i in range(8):
        x = gx0 + (gx1 - gx0) * i / 7.0
        cizgi(x, gz0, x, gz1, ink, y=-0.0178, kal=0.0009)
    for j in range(6):
        z = gz0 + (gz1 - gz0) * j / 5.0
        cizgi(gx0, z, gx1, z, ink, y=-0.0178, kal=0.0009)
    kirmizi = duz('#B3261E', 0.5)
    for (c, r) in ((2, 1), (5, 3)):
        torus(min(cw, ch) * 0.36, 0.0009, kirmizi, (gx0 + (c + 0.5) * cw, -0.0182, gz1 - (r + 0.5) * ch), axis='Y', seg=24, rseg=6, rz=0.0004)
    for c in range(7):
        for r in range(2):
            if r == 1 and c > 2:
                continue
            ccx, ccz = gx0 + (c + 0.5) * cw, gz1 - (r + 0.5) * ch
            cizgi(ccx - cw * 0.3, ccz - ch * 0.3, ccx + cw * 0.3, ccz + ch * 0.3, ink, y=-0.0182, kal=0.0009)


def ky_klasor(x, y0, y1, z0, h, renk, en=0.055):
    """Dik duran klasor (sirti kameraya): plastik kapli karton, sirtinda etiket ve parmak deligi."""
    kutu(x - en / 2.0, x + en / 2.0, y0, y1, z0, z0 + h, plastik(renk, 0.45, 0.15), bevel=0.003)
    kutu(x - en * 0.34, x + en * 0.34, y0 - 0.0006, y0, z0 + h * 0.52, z0 + h * 0.84, kagit('#F7F4EC'), bevel=0.0)
    kutu(x - en * 0.24, x + en * 0.24, y0 - 0.0010, y0 - 0.0006, z0 + h * 0.74, z0 + h * 0.78, duz('#2A2C33', 0.6), bevel=0.0)
    torus(0.0095, 0.002, metal('#C6CACF', 0.3), (x, y0 - 0.0008, z0 + h * 0.16), axis='Y', seg=20, rseg=6)
    cyl(0.0085, 0.001, duz('#0E0F10', 0.9), (x, y0 - 0.0006, z0 + h * 0.16), axis='Y', bevel=0.0, segs=16)


def ky_dolap_ciz():
    """Sol onde sac dosya dolabi (yalniz ustu kadrajda): ustunde uc klasor ve kucuk bir arsiv kutusu."""
    ust = 1.02
    kutu(-1.30, -0.40, -0.46, -0.01, 0.0, ust, sac_boya('#5E6B66', 0.42, 0.35), bevel=0.004)
    kutu(-1.31, -0.39, -0.47, -0.005, ust - 0.012, ust, sac_boya('#566360', 0.40, 0.3), bevel=0.003)          # ust tabla kenari
    for x, renk, h, y1 in ((-0.855, '#1F3A5C', 0.305, -0.04), (-0.795, '#1C1D21', 0.300, -0.035), (-0.735, '#6E1F24', 0.310, -0.045)):
        ky_klasor(x, y1 - 0.245, y1, ust, h, renk)
    koli(-0.56, -0.20, ust, 0.17, 0.13, 0.105, '#A87E50', 0.14, True)


def ky_koliler_ciz():
    """Sag onde ust uste uc koli (en usttekinin ustu ve on yuzu kadraja alttan girer), ustunde bant rulosu."""
    koli(0.80, -0.36, 0.0, 0.52, 0.44, 0.42, '#B48A58', 0.05, True, '#C9B58C', True)
    koli(0.79, -0.35, 0.424, 0.44, 0.38, 0.36, '#A87E50', -0.10)
    koli(0.80, -0.34, 0.788, 0.36, 0.30, 0.30, '#C09A68', 0.08, True, '#C9B58C', True)
    bant = _mat(('bant', '#C9B58C'), "Ks_bant", '#C9B58C', 0.28, None, kaplama=0.4)
    torus(0.042, 0.011, bant, (0.86, -0.30, 1.106), seg=32, rseg=10, rz=0.014)
    torus(0.031, 0.004, karton('#8A6A3C'), (0.86, -0.30, 1.106), seg=24, rseg=6, rz=0.014)


def ky_lamba_ciz():
    """Sag ustte duvar kollu calisma lambasi (ana menu garajindaki kiskacli lambanin aynisi abajur): kol kadrajin ustunden
    gelir, emaye abajur asagi ve panoya donuk; sicak isik havuzu takvime ve sagdaki klips panoya duser."""
    em = emaye('#2E4A40')
    dm = metal('#3A3D42', 0.4)
    lp = Vector(KYS_LAMBA)
    hd = (Vector(KYS_LAMBA_HEDEF) - lp).normalized()
    boru((0.93, -0.01, 2.16), (0.93, -0.06, 2.10), 0.007, dm, segs=10)
    boru((0.93, -0.06, 2.10), tuple(lp - hd * 0.02), 0.007, dm, segs=10)
    kok_ac("Ky_calisma_lambasi", tuple(lp), hd.to_track_quat('-Z', 'Y').to_euler())
    try:
        lathe([(0.0, 0.0), (0.03, 0.0), (0.075, -0.09), (0.078, -0.095), (0.0, -0.02)], em, (0, 0, 0.0), sub=1, segs=28)
        sph(0.014, isikli('#FFD79A', 60.0), (0, 0, -0.04))
    finally:
        kok_kapat()
    isik('SPOT', "Ky_calisma_lambasi", tuple(lp + hd * 0.05), tuple(lp + hd), float(AYAR['masa_lambasi']), (1.0, 0.78, 0.52),
         spot_size=math.radians(80), spot_blend=0.6, shadow_soft_size=0.03)
    yol_boru(egri([tuple(lp), (0.87, -0.20, 2.02), (0.93, -0.05, 2.13), (0.95, -0.02, 2.22)], 8), 0.003, plastik('#141416', 0.5), segs=6, ad="Kablo")


def ky_isiklari_kur():
    """Garajin dili: tavandaki sicak ampul (kadraj disinda; kurulumdaki ampulun rengi) panoyu ustten ve hafif soldan aydinlatir
    (klipslerin golgesi kagida duser), kamera tarafindan cok hafif ilik dolgu. Calisma lambasi kendi fonksiyonunda."""
    isik('SPOT', "Ky_ampul", (-0.35, -1.25, 2.55), (0.0, 0.0, 1.45), float(AYAR['ampul']), (1.0, 0.80, 0.56),
         spot_size=math.radians(120), spot_blend=0.6, shadow_soft_size=0.05)
    ld = isik('AREA', "Ky_dolgu", (0.6, -3.0, 2.35), (0.0, 0.0, 1.4), float(AYAR['dolgu']), (1.0, 0.92, 0.82), shape='RECTANGLE', size=3.0, size_y=1.5)
    try:
        ld.visible_camera = False
    except Exception:
        pass


# ------------------------------------------------------------------ katmanlar (yuva basina) ve yerlesim
def ky_katmanlari_yaz(sahne, m_ana, m_iki, px_x, px_y):
    """Maskeyi (ana, ikincil; tam kare) yuvalara sutun olarak boler ve alti katmani yazar. Donus: (katman kayitlari, bant
    isiklari {yuva: [r, g, b]}). Bandin isigi az once yazilan ana katmandan (katman = sahne x kazanc)."""
    import numpy as np
    th = kys_th(px_x, px_y)
    sut = kys_sutunlar(th)
    w = sahne.shape[1]
    katmanlar, isiklar = [], {}
    for i in range(KYS_YUVA):
        xa, xb = max(0, int(round(sut[i] * w))), min(w, int(round(sut[i + 1] * w)))
        for kod, renk_no, maske in (("ana", 0, m_ana), ("ikincil", 1, m_iki)):
            ad = "yuva%d_%s" % (i + 1, kod)
            yol = os.path.join(CIKTI, "katman_%s.png" % ad)
            try:
                alfa = np.zeros_like(maske)
                alfa[:, xa:xb] = maske[:, xa:xb]
                k = katman_yaz(sahne, alfa, yol)
            except Exception:
                log("HATA katman", ad, "\n" + traceback.format_exc())
                k = None
            if k is None:
                continue
            katmanlar.append({"kod": ad, "yuva": i, "renk": renk_no,
                              "x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)})
            if renk_no == 0:
                try:
                    ba = kys_alan(kys_yuva_kutulari(i)['bant'], KYS_Y_BASKI, th)
                    isik_ = katman_isigi(_oku(yol), k, (ba[0] + ba[2]) / 2.0, (ba[1] + ba[3]) / 2.0, (ba[2] - ba[0]) * 0.35, (ba[3] - ba[1]) * 0.3)
                    if isik_ is not None:
                        isiklar[i] = isik_
                except Exception:
                    log("HATA bant isigi", ad, "\n" + traceback.format_exc())
    return katmanlar, isiklar


def ky_izdusum_kontrol():
    """Blender kamerasinin izdusumu (ana_menu_garaj.py > resimde, KAM_YAW = 0) ile GEOMETRI bolumundeki kys_resimde ayni mi."""
    th = TH
    en_buyuk = 0.0
    for p in ((-0.62, KYS_Y_KAGIT, 1.765), (0.62, KYS_Y_KAGIT, 1.225), (0.0, 0.0, 1.0), (0.9, -0.3, 1.9)):
        a, b = resimde(*p), kys_resimde(p[0], p[1], p[2], th)
        en_buyuk = max(en_buyuk, abs(a[0] - b[0]), abs(a[1] - b[1]))
    if en_buyuk > 1e-6:
        log("UYARI: izdusum farki %.6f (resimde / kys_resimde): yerlesim kagitlara oturmayabilir" % en_buyuk)
    else:
        log("izdusum kontrolu tamam (fark %.2e)" % en_buyuk)


# ------------------------------------------------------------------ ana
def ana():
    global SC, ROOT, TH
    os.makedirs(OUT_DIR, exist_ok=True)
    ayar_oku()
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    yalniz_yerlesim = "yerlesim" in set(s.strip() for s in os.environ.get("KURYE_KAYITLAR_SADECE", "").split(",") if s.strip())
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    sahne_yol = os.path.join(CIKTI, "sahne.png")
    yer_yol = os.path.join(CIKTI, "yerlesim.json")
    if yalniz_yerlesim:
        # render yok, sahne kurulmaz: dikdortgenler sabitlerden; katmanlar ve bant isiklari diskteki yerlesim.json'dan
        boy = resim_boyu(sahne_yol) if os.path.exists(sahne_yol) else None
        if boy is not None:
            px_x, px_y = boy
        else:
            log("UYARI: sahne.png yok; yerlesim varsayilan boyla (%d x %d) yaziliyor, arayuz sahne.png olmadan eski gorunumu kullanir" % (px_x, px_y))
        katmanlar, isiklar = kys_eski_yerlesim(yer_yol)
        veri = kys_yerlesim_yaz(yer_yol, px_x, px_y, katmanlar, isiklar)
        log("YALNIZ YERLESIM (render yok) yazildi", yer_yol, "boy", px_x, px_y, "kagitlar",
            [(y["x0"], y["y0"], y["x1"], y["y1"]) for y in veri["yuvalar"]], "katmanlar", [k["kod"] for k in katmanlar])
        log("KAYITLAR SAHNESI BITTI ->", CIKTI)
        return
    TH = TW * float(px_y) / float(px_x)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek)
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("KayitlarSahne_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("KayitlarSahne_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (1.0, 0.82, 0.62, 1)
            bg.inputs[1].default_value = float(AYAR['gok'])
        cd = bpy.data.cameras.new("KayitlarSahne_Cam")
        cd.sensor_width = 36
        cd.sensor_fit = 'HORIZONTAL'
        cd.type = 'PERSP'
        cd.lens = 36.0 / TW
        cd.shift_x = 0.0
        cd.shift_y = (A_UST - TH / 2.0) / TW
        cd.clip_start = 0.1
        cd.clip_end = 60.0
        try:
            cd.dof.use_dof = True
            cd.dof.focus_distance = float(AYAR['odak'])
            cd.dof.aperture_fstop = float(AYAR['fstop'])
        except Exception as e:
            log("alan derinligi yok:", e)
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("KayitlarSahne_Cam", cd)
        SC.collection.objects.link(cam)
        SC.camera = cam
        cam.location = (KAM_X, KAM_Y, KAM_Z)
        cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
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
        ky_izdusum_kontrol()

        t1 = time.time()
        ROOT = None
        parcalar = [("oda", ky_oda_ciz), ("pano", ky_pano_ciz)]
        for i in range(KYS_YUVA):
            parcalar.append(("klips pano %d" % (i + 1), (lambda i_=i: ky_klips_pano_ciz(i_))))
        parcalar += [("anahtarlik", ky_anahtarlik_ciz), ("takvim", ky_takvim_ciz), ("dolap", ky_dolap_ciz),
                     ("koliler", ky_koliler_ciz), ("lamba", ky_lamba_ciz)]
        for ad, fn in parcalar:
            try:
                fn()
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        ky_isiklari_kur()
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        # 1) sahne (opak)
        ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("sahne.png %.1f MB, %.0f sn" % (mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 2) maske (saydam; isik yok, gurultu giderme kapali; ana ve ikincil tek cizimde) ve yuva basina sirket rengi katmanlari
        t2 = time.time()
        sahne = _oku(sahne_yol)
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        try:
            SC.cycles.use_denoising = False
            SC.cycles.max_bounces = 0
            SC.cycles.use_adaptive_sampling = False
        except Exception:
            pass
        katmanlar, isiklar = [], {}
        try:
            maske_yol = os.path.join(OUT_DIR, "maske.png")
            maske_ciz(maske_yol, px_x, px_y)
            m_ana, m_iki = maske_oku(maske_yol)
            katmanlar, isiklar = ky_katmanlari_yaz(sahne, m_ana, m_iki, px_x, px_y)
        except Exception:
            log("HATA maskeler (katmansiz devam)\n" + traceback.format_exc())
        log("maske ve katmanlar %.0f sn" % (time.time() - t2), [k["kod"] for k in katmanlar])
        if len(katmanlar) != KYS_YUVA * 2:
            log("UYARI: %d katman yazildi (beklenen %d): eksik yuva notr gri kalir" % (len(katmanlar), KYS_YUVA * 2))
        veri = kys_yerlesim_yaz(yer_yol, px_x, px_y, katmanlar, isiklar)
        log("yazildi", yer_yol, "kagitlar", [(y["x0"], y["y0"], y["x1"], y["y1"]) for y in veri["yuvalar"]], "guvenli", veri["guvenli"])
        log("ok kayitlar sahnesi %.1fs" % (time.time() - t1))
    finally:
        temizle()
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
        log("KAYITLAR SAHNESI BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
