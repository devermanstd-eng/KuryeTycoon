# -*- coding: utf-8 -*-
"""Odul duvarinin kedisi: uzun tuylu, kabarik sarman (turuncu-krem tekir) yavru kedi. odul_duvari.py > render_kedi kullanir.

NEDEN: kedi eskiden arayuzde vektorle cizilen bir kuyruk ve patiden ibaretti ("cok yapay"). Burada gercek oranlarda bir model
kurulur ve farkli pozlarda kucuk karelere cizilir (kedi.png atlasi; fare.png ile ayni yontem). Arayuz: UiAlbumKedi.cs.

Referans (kullanicinin gonderdigi fotograf): havada ziplayan, uzun tuylu sarman yavru. Gogus, karin, cene ve patiler kremimsi
beyaz; sirt, bas ve kuyruk turuncu, yumusak tekir cizgili; kuyruk cok kabarik (sorguc gibi); gozler kehribar; pati
yastiklari ve burun pembe; kulak icinde acik renk tuy.

Dosya iki parca:
  1) SAF MATEMATIK (yalniz numpy; Blender gerekmez): pozlar, iskelet, govdeyi olusturan elipsoitler, tuy deseni. Blender'siz
     onizleme (Tools/kedi_onizleme.py) ve odul_duvari.py > canli_yaz (gozlerin karedeki yeri) bunu kullanir.
  2) BLENDER (kedi_kur): govde TEK PARCA organik kabuk: kas / kemik hatlarini veren hacimler (kurek kemigi, but, dirsek, diz,
     bilek, topuk, pati ve parmaklar, alin, yanak, biyik yastiklari) voksel yeniden orguyle birlestirilip yumusatilir (metaball
     gibi: gecisler dikissiz, ilkel sekil gorunmez). Desen UV'ye yazilir (U = tekir cizgisi, V = krem; poza bagli degil:
     cizgiler kareden kareye kaymaz). Klasikte ustune sac parcacigi (tuy) ekilir; tuy boyu bolgeye gore kose agirligindan.
     TOON'da (ve kedi_tuy kapaliyken) sac yok: kabugun ustune ~2600 TUY TUTAMI (geometri; tutam_uret) dizilir: konturda
     tirtikli tuy, gogus yelesi, yanakta favori, kulak ucunda ve icinde tutam, sorguc kuyruk. Tutamlar kokun yuzey normaliyle
     golgelenir (ic sakin, kontur tuylu).
     Yuz: iri kehribar goz (koyu cevre, bebek, parlama noktasi), pembe burun, agiz cizgisi, kalin beyaz biyiklar.
     2. tur (kullanici: "cok detaysiz ve dandik"): ilk surumde bacaklar cubuk, patiler kucuk, yuz gorunmez, toon'da siluet
     puruzsuz plastikti. Poz yine iskelet matematigiyle (ters kinematik) verilir; Blender armaturu yok (bulutta denenemedi).

Yerel eksenler: burun +x, sirt +z, kedinin solu +y (kamera -y'den bakar: kedinin SAG yani kameraya donuk). Olcu metre, zemin z = 0.
Kareler (KARELER; atlasta soldan saga, ustten asagi):
  kuyruk 0-5 : kedi DISARI bakar (vazgecmis, gidiyor), sagrisi ve havaya dikili kabarik kuyrugu; kuyruk sallanir, ucu kivrilir
  pati   0-3 : comelmis, iceri bakar; on patisini uzatir (0), kaldirir (1), ileri vurur (2), bastirir (3)
  bakis  0-3 : comelmis, basi kameraya donuk (0), gozunu kirpar (1), kulagini oynatir / basini egar (2), ileri bakar (3)
  zipla  0-4 : sicramaya hazirlanir (0), firlar (1), havada: on patiler acik, agzi acik (2; referanstaki an), iner (3), konar (4)
  donus  0   : oldugu yerde doner (yuzu kameraya); ziplayip konduktan sonra geri sicramadan once
"""
import math

import numpy as np

# ------------------------------------------------------------------ 1) saf matematik
KARELER = (("kuyruk", 6), ("pati", 4), ("bakis", 4), ("zipla", 5), ("donus", 1))
KARE_SAYISI = sum(n for _a, n in KARELER)
SUTUN = 4                     # 20 kare 4 x 5: 512 x 384'luk karelerle atlas 2048 x 1920 (Unity'nin 2048 sinirinda)

RENK_TURUNCU = '#E8913A'      # taban tuy rengi
RENK_CIZGI = '#B85A1E'        # tekir cizgileri (koyu turuncu)
RENK_KREM = '#F3E3C8'         # gogus, karin, cene, patiler
RENK_GOZ = '#E2A22A'          # kehribar
RENK_PEMBE = '#E7A7A0'        # burun, pati yastiklari, kulak ici

# TOON paleti (toon_boya): isik alan / golgede kalan yuz icin turuncu, tekir cizgisi ve krem. Mor / lavanta yok.
TOON_PALET = dict(turuncu=('#E8913A', '#A8582A'), cizgi=('#B85A1E', '#853F14'), krem=('#F3E3C8', '#D2B48C'))
TOON_ESIK = (-0.10, 0.35, 0.03)     # N.L: golge -> orta kademe, orta -> isik kademesi, gecis yari genisligi
ISIK_YON = (-0.30, -0.60, 0.74)     # toon boyamanin isik yonu (dunya; kamera -y'de: sol ust onden)
UV_ISIK = "kedi_isik"

# tuy boylari (m)
TUY = dict(govde=0.030, gogus=0.044, boyun=0.034, kafa=0.015, yanak=0.027, burun=0.005, kapak=0.004, on_ust=0.022, on_alt=0.010,
           arka_ust=0.030, arka_alt=0.010, pati=0.006, kuyruk=0.045, kulak=0.005)
TUY_EN_UZUN = 0.060


def mT(x, y, z):
    m = np.eye(4)
    m[0, 3], m[1, 3], m[2, 3] = x, y, z
    return m


def mR(aci, eksen):
    """mathutils.Matrix.Rotation ile ayni (sag el): 'Z' +aci burnu sola (+y) cevirir, 'Y' +aci burnu ASAGI indirir."""
    c, s = math.cos(aci), math.sin(aci)
    m = np.eye(4)
    if eksen == 'X':
        m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c
    elif eksen == 'Y':
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    else:
        m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
    return m


def mS(x, y, z):
    m = np.eye(4)
    m[0, 0], m[1, 1], m[2, 2] = x, y, z
    return m


def nk(M, p):
    """M ile donusturulmus nokta (3)."""
    return (M @ np.array([p[0], p[1], p[2], 1.0]))[:3]


def _v(*a):
    return np.array(a, dtype=float)


def _birim(v):
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 else _v(1.0, 0.0, 0.0)


def _ss(a, b, x):
    """smoothstep (a < b ya da a > b; dizi ya da sayi)."""
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _ik(a, t, l1, l2, ipucu):
    """Iki kemikli ters kinematik: eklem a, hedef t, kemik boylari l1 / l2, dirsegin (dizin) bukuldugu yan 'ipucu'.
    -> (dirsek, erisilen uc)."""
    d = t - a
    m = float(np.linalg.norm(d))
    n = d / m if m > 1e-9 else _v(0.0, 0.0, -1.0)
    mm = min(max(m, abs(l1 - l2) + 0.002), l1 + l2 - 0.002)
    uc = a + n * mm
    x = (l1 * l1 - l2 * l2 + mm * mm) / (2.0 * mm)
    y = math.sqrt(max(0.0, l1 * l1 - x * x))
    h = np.asarray(ipucu, dtype=float)
    dik = h - n * float(h.dot(n))
    dik = _birim(dik) if float(np.linalg.norm(dik)) > 1e-6 else _birim(np.cross(n, _v(0.0, 1.0, 0.0)))
    return a + n * x + dik * y, uc


# Pozlar. K / O: kalca ve omuz merkezi (x, z); boyun: (boy, yukari aci derece); bas: (sapma, yukari egim, yana yatma; derece;
# sapma eksi = kameraya); goz: 1 acik / 0 kapali; agiz: 1 acik; kulak: (sol, sag) geriye yatma derece; on / arka: patilerin
# merkezi (sol, sag) = ((x, y, z), (x, y, z)); kuyruk: a0 kokun yukari acisi (geriye gore), kivrim ucun toplam kivrilmasi,
# dalga / faz boyunca dalga, yan: yana salinim (m); donme: butun govdenin dusey eksende donmesi (derece; 180 = disari bakar,
# eksi = kameraya); taban: havadaki on patilerin yastiklarinin baktigi yon (yoksa yastik cizilmez).
_AYAKTA = dict(K=(-0.085, 0.200), O=(0.085, 0.195), kambur=0.0, boyun=(0.085, 48.0), bas=(0.0, 0.0, 0.0), goz=1, agiz=0,
               kulak=(0.0, 0.0), on=((0.090, 0.034, 0.012), (0.090, -0.034, 0.012)),
               arka=((-0.110, 0.038, 0.012), (-0.110, -0.038, 0.012)),
               kuyruk=dict(a0=62.0, kivrim=70.0, dalga=0.0, faz=0.0, yan=0.0, boy=0.25), donme=0.0, taban=None)
_COMELMIS = dict(K=(-0.085, 0.125), O=(0.075, 0.150), kambur=0.012, boyun=(0.078, 42.0), bas=(-30.0, 2.0, 0.0),
                 on=((0.120, 0.036, 0.012), (0.120, -0.036, 0.012)), arka=((-0.035, 0.052, 0.012), (-0.035, -0.052, 0.012)),
                 kuyruk=dict(a0=8.0, kivrim=55.0, dalga=0.0, faz=0.0, yan=0.02, boy=0.25))


def _poz(temel, **degisen):
    p = dict(_AYAKTA)
    p.update(temel)
    for k, v in degisen.items():
        if k == "kuyruk":
            kk = dict(p["kuyruk"])
            kk.update(v)
            p[k] = kk
        else:
            p[k] = v
    return p


def poz(ad, k):
    """ad karesinin k. pozu (sozluk)."""
    if ad == "kuyruk":
        # disari bakar, bir adim atmis; kuyruk dik, ucu soru isareti gibi; alti karede bir tam salinim, 3. ve 4. karede segirme
        f = 2.0 * math.pi * k / 6.0
        seg = (0.0, 0.0, 0.0, 1.0, -0.7, 0.0)[k % 6]
        return _poz({}, donme=180.0, bas=(8.0, -4.0, 0.0), boyun=(0.085, 42.0),
                    on=((0.105, 0.034, 0.012), (0.070, -0.034, 0.030)), arka=((-0.090, 0.038, 0.012), (-0.135, -0.038, 0.012)),
                    kuyruk=dict(a0=66.0 + 7.0 * math.sin(f), kivrim=78.0 + 16.0 * math.sin(f + 1.1) + 26.0 * seg, dalga=14.0,
                                faz=f, yan=0.030 * math.sin(f + 0.6), boy=0.26))
    if ad == "pati":
        # (x, z): kameraya yakin (sag) on patinin yeri; bas patiye bakar
        px, pz, bas_egim = ((0.215, 0.012, -10.0), (0.200, 0.070, -4.0), (0.245, 0.036, -8.0), (0.235, 0.011, -16.0))[k % 4]
        return _poz(_COMELMIS, O=(0.075, 0.135), bas=(-16.0, bas_egim, 0.0), boyun=(0.078, 30.0),
                    on=((0.115, 0.038, 0.012), (px, -0.030, pz)), kulak=(0.0, 0.0) if k != 2 else (14.0, 14.0),
                    kuyruk=dict(a0=6.0, kivrim=40.0 + 12.0 * (k % 2), yan=0.02 + 0.01 * k))
    if ad == "bakis":
        if k == 1:      # goz kirpma
            return _poz(_COMELMIS, goz=0)
        if k == 2:      # kulak oynar, bas yana yatar (merak)
            return _poz(_COMELMIS, bas=(-34.0, 4.0, 13.0), kulak=(0.0, 24.0))
        if k == 3:      # ileri (farenin gittigi yone) bakar: bas alcak ve ileride, pusu
            return _poz(_COMELMIS, bas=(-6.0, -4.0, 0.0), boyun=(0.082, 22.0), kulak=(6.0, 6.0),
                        kuyruk=dict(a0=4.0, kivrim=30.0, yan=-0.02))
        return _poz(_COMELMIS)
    if ad == "zipla":
        if k == 0:      # sicramaya hazirlik: on taraf yerde, sagri havada, kuyruk geride dumduz
            return _poz(_COMELMIS, K=(-0.085, 0.170), O=(0.075, 0.112), kambur=0.004, boyun=(0.080, 14.0), bas=(-10.0, 8.0, 0.0),
                        on=((0.125, 0.038, 0.012), (0.135, -0.038, 0.012)), arka=((-0.075, 0.046, 0.012), (-0.065, -0.046, 0.012)),
                        kulak=(8.0, 8.0), kuyruk=dict(a0=14.0, kivrim=18.0, yan=0.025, boy=0.25))
        if k == 1:      # firlar: arka ayaklar yeri iter, govde capraz, on patiler ileri yukari
            return _poz({}, K=(-0.075, 0.215), O=(0.055, 0.335), boyun=(0.082, 52.0), bas=(-12.0, 8.0, 0.0),
                        on=((0.170, 0.050, 0.420), (0.185, -0.050, 0.405)), arka=((-0.140, 0.040, 0.020), (-0.155, -0.040, 0.014)),
                        kulak=(10.0, 10.0), kuyruk=dict(a0=-12.0, kivrim=38.0, yan=0.0, boy=0.25))
        if k == 2:      # havada (referanstaki an): govde capraz, on patiler iki yana ve yukari acik, arka ayaklar sarkmis
            return _poz({}, K=(-0.055, 0.270), O=(0.060, 0.395), boyun=(0.080, 60.0), bas=(-36.0, 2.0, -6.0), agiz=1,
                        on=((0.120, 0.140, 0.530), (0.160, -0.135, 0.505)), arka=((-0.055, 0.045, 0.110), (-0.015, -0.050, 0.090)),
                        kulak=(4.0, 4.0), kuyruk=dict(a0=24.0, kivrim=-30.0, dalga=10.0, faz=1.0, yan=0.02, boy=0.26),
                        donme=-38.0, taban=(0.80, -0.55, 0.25))
        if k == 3:      # iner: on taraf asagida, on patiler yere uzanir, arka ayaklar geride
            return _poz({}, K=(-0.065, 0.320), O=(0.075, 0.235), boyun=(0.080, 14.0), bas=(-14.0, -6.0, 0.0),
                        on=((0.180, 0.045, 0.090), (0.205, -0.045, 0.070)), arka=((-0.170, 0.040, 0.310), (-0.185, -0.040, 0.285)),
                        kulak=(12.0, 12.0), kuyruk=dict(a0=48.0, kivrim=30.0, yan=0.0, boy=0.25), donme=-8.0)
        # konar: on patiler yerde ve ileride, gogus alcak, sagri yuksek, arka ayaklar yere degiyor
        return _poz({}, K=(-0.075, 0.215), O=(0.075, 0.135), kambur=0.006, boyun=(0.078, 26.0), bas=(-14.0, 2.0, 0.0),
                    on=((0.135, 0.040, 0.012), (0.150, -0.040, 0.012)), arka=((-0.105, 0.042, 0.012), (-0.085, -0.042, 0.016)),
                    kulak=(8.0, 8.0), kuyruk=dict(a0=58.0, kivrim=40.0, yan=0.02, boy=0.25))
    if ad == "donus":   # oldugu yerde doner: govde kameraya, bas biraz daha ileride
        return _poz({}, donme=-78.0, bas=(-10.0, 0.0, 5.0), boyun=(0.085, 40.0),
                    on=((0.090, 0.040, 0.012), (0.100, -0.030, 0.012)), arka=((-0.105, 0.044, 0.012), (-0.095, -0.036, 0.012)),
                    kuyruk=dict(a0=30.0, kivrim=50.0, yan=0.06, boy=0.25))
    raise ValueError("bilinmeyen kedi pozu: %s" % ad)


def kare_listesi():
    """Atlastaki sirayla (ad, k) listesi."""
    return [(ad, k) for ad, n in KARELER for k in range(n)]


def _kure(M, yari, tur, tuy, t=0.0):
    return dict(M=M @ mS(yari[0], yari[1], yari[2]), tur=tur, tuy=tuy, t=t, yari=tuple(yari))


def _zincir(liste, a, b, ra, rb, tur, tuy_a, tuy_b, t0, t1, yassi=1.0):
    """a'dan b'ye ust uste binen kureler (uzuv): yaricap ra -> rb, tuy boyu tuy_a -> tuy_b, t: t0 -> t1."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    boy = float(np.linalg.norm(b - a))
    n = max(2, int(math.ceil(boy / (0.55 * min(ra, rb)))) + 1)
    for i in range(n):
        u = i / float(n - 1)
        r = ra + (rb - ra) * u
        p = a + (b - a) * u
        liste.append(_kure(mT(p[0], p[1], p[2]), (r, r * yassi, r), tur, tuy_a + (tuy_b - tuy_a) * u, t0 + (t1 - t0) * u))


def iskelet(p):
    """Pozdan kedinin butun parcalari (kedinin yerel koordinatinda). -> sozluk:
    kureler: kabugu olusturan elipsoitler (M: birim kure -> yerel; tur; tuy boyu; t); G_ters / H_ters / omurga: desen icin govde
    ve bas cercevesi; kuyruk: (noktalar, yaricaplar); kulaklar; gozler; burun; agiz; biyiklar; yastiklar; Y: butun govdenin
    donmesi (kureler ve noktalar zaten donmus halde)."""
    Y = mR(math.radians(p["donme"]), 'Z')
    K = _v(p["K"][0], 0.0, p["K"][1])
    O = _v(p["O"][0], 0.0, p["O"][1])
    L = float(np.linalg.norm(O - K))
    egim = math.atan2(O[2] - K[2], O[0] - K[0])
    G = mT(K[0], K[1], K[2]) @ mR(-egim, 'Y')          # govde cercevesi: x kalcadan omuza
    ks = []
    kmb = p.get("kambur", 0.0)
    ks.append(_kure(G @ mT(0.0, 0.0, 0.0), (0.062, 0.052, 0.062), "govde", TUY["govde"]))
    ks.append(_kure(G @ mT(L * 0.5, 0.0, -0.004 + kmb), (0.070, 0.049, 0.055), "govde", TUY["govde"]))
    ks.append(_kure(G @ mT(L - 0.012, 0.0, -0.002), (0.062, 0.052, 0.060), "govde", TUY["govde"]))
    ks.append(_kure(G @ mT(L + 0.032, 0.0, -0.014), (0.038, 0.042, 0.050), "gogus", TUY["gogus"]))
    # boyun ve bas
    nb = nk(G, (L + 0.028, 0.0, 0.018))
    ba = math.radians(p["boyun"][1])
    hc = nb + _v(math.cos(ba), 0.0, math.sin(ba)) * p["boyun"][0]
    _zincir(ks, nb, hc, 0.044, 0.040, "boyun", TUY["boyun"], TUY["boyun"], 0.0, 1.0)
    sapma, yukari, yatma = [math.radians(a) for a in p["bas"]]
    H = mT(hc[0], hc[1], hc[2]) @ mR(sapma, 'Z') @ mR(-yukari, 'Y') @ mR(yatma, 'X')
    agiz = float(p.get("agiz", 0))
    ks.append(_kure(H, (0.060, 0.058, 0.054), "kafa", TUY["kafa"]))
    ks.append(_kure(H @ mT(0.020, 0.0, 0.020), (0.044, 0.046, 0.034), "kafa", TUY["kafa"]))            # alin
    ks.append(_kure(H @ mT(0.044, 0.0, -0.014), (0.026, 0.030, 0.020), "kafa", TUY["burun"]))          # burun kemeri
    for sy in (1.0, -1.0):
        ks.append(_kure(H @ mT(0.012, sy * 0.039, -0.019), (0.031, 0.025, 0.028), "kafa", TUY["yanak"]))   # yanak (favori)
        ks.append(_kure(H @ mT(0.056, sy * 0.0125, -0.0185), (0.0135, 0.0135, 0.0115), "kafa", TUY["burun"]))   # biyik yastigi
    ks.append(_kure(H @ mT(0.040, 0.0, -0.033 - 0.011 * agiz), (0.015, 0.017, 0.010), "kafa", TUY["burun"]))   # cene
    gozler, kapali = [], p.get("goz", 1) < 0.5
    for sy in (1.0, -1.0):
        gm = _v(0.0415, sy * 0.0265, 0.0100)
        gy = _birim(_v(1.0, sy * 0.30, 0.05))
        if kapali:
            ks.append(_kure(H @ mT(gm[0] + 0.0012, gm[1], gm[2]), (0.0136, 0.0140, 0.0130), "kafa", TUY["kapak"]))
        else:
            gozler.append(dict(merkez=nk(Y @ H, gm), r=0.0126, bebek=nk(Y @ H, gm + gy * 0.0086),
                               yon=(Y @ H)[:3, :3] @ gy, M=Y @ H @ mT(gm[0], gm[1], gm[2])))
    # kulaklar: taban kafatasinin ust yaninda; yukari ve disa; 'geri' ile geriye yatar
    kulaklar = []
    for i, sy in enumerate((1.0, -1.0)):
        geri = math.radians(p["kulak"][i])
        KM = H @ mT(-0.008, sy * 0.034, 0.038) @ mR(sy * -0.34, 'X') @ mR(-0.10 - geri, 'Y') @ mR(sy * 0.62, 'Z')
        kulaklar.append(dict(M=Y @ KM, yan=sy))
    # on bacaklar: omuz -> dirsek (geriye bukulur) -> bilek / pati
    yastiklar = []
    taban = p.get("taban")
    for i, sy in enumerate((1.0, -1.0)):
        om = nk(G, (L + 0.004, sy * 0.034, -0.030))
        hedef = _v(*p["on"][i])
        bilek_h = hedef + _v(-0.004, 0.0, 0.010) if hedef[2] < 0.03 else hedef
        dirsek, bilek = _ik(om, bilek_h, 0.088, 0.088, _v(-1.0, 0.0, 0.25))
        ks.append(_kure(G @ mT(L - 0.004, sy * 0.031, 0.006), (0.036, 0.022, 0.046), "govde", TUY["govde"]))      # kurek kemigi / omuz kasi
        _zincir(ks, om, dirsek, 0.029, 0.023, "on_bacak", TUY["on_ust"], TUY["on_ust"], 0.0, 0.5)
        ks.append(_kure(mT(*(dirsek + _v(-0.004, 0.0, 0.0))), (0.0235,) * 3, "on_bacak", TUY["on_ust"], 0.5))       # dirsek
        _zincir(ks, dirsek, bilek, 0.021, 0.017, "on_bacak", TUY["on_ust"], TUY["on_alt"], 0.5, 0.92)
        ks.append(_kure(mT(*bilek), (0.0185,) * 3, "on_bacak", TUY["on_alt"], 0.93))                                # bilek
        havada = hedef[2] >= 0.03
        yon = _birim(bilek - dirsek) if havada else _v(1.0, 0.0, 0.0)
        pm = bilek + yon * 0.012 if havada else _v(bilek[0] + 0.006, bilek[1], 0.0125)
        if havada:
            z_ = yon
            x_ = _birim(np.cross(_v(0.0, 1.0, 0.0), z_)) if abs(z_[1]) < 0.95 else _v(1.0, 0.0, 0.0)
            y_ = np.cross(z_, x_)
            PM = np.eye(4)
            PM[:3, 0], PM[:3, 1], PM[:3, 2], PM[:3, 3] = x_, y_, z_, pm
            ks.append(_kure(PM, (0.018, 0.023, 0.025), "pati", TUY["pati"], 1.0))
            for j in range(4):                                                    # parmaklar (uzuvun ucunda)
                ks.append(_kure(PM @ mT(0.002, (j - 1.5) * 0.0112, 0.019 - 0.003 * abs(j - 1.5)), (0.0085, 0.0070, 0.0100),
                                "pati", TUY["pati"], 1.0))
            if taban is not None:
                tb = _birim(_v(*taban))
                yastiklar.append(dict(merkez=nk(Y, pm + tb * 0.0125), yon=Y[:3, :3] @ tb, eksen=Y[:3, :3] @ yon))
        else:
            ks.append(_kure(mT(pm[0], pm[1], pm[2] + 0.002), (0.026, 0.023, 0.0155), "pati", TUY["pati"], 1.0))
            for j in range(4):                                                    # parmaklar (onde, yerde)
                ks.append(_kure(mT(pm[0] + 0.019 - 0.003 * abs(j - 1.5), pm[1] + (j - 1.5) * 0.0112, 0.0095),
                                (0.0105, 0.0072, 0.0090), "pati", TUY["pati"], 1.0))
    # arka bacaklar: kalca -> diz (ileri bukulur) -> topuk -> pati
    for i, sy in enumerate((1.0, -1.0)):
        kl = nk(G, (-0.006, sy * 0.036, -0.016))
        hedef = _v(*p["arka"][i])
        yerde = hedef[2] < 0.03
        if yerde:
            topuk_h = hedef + _v(-0.030, 0.0, 0.052)
        else:
            # havada: ayak bacagin devami gibi sarkar / geride kalir
            topuk_h = hedef - _birim(hedef - kl) * 0.058
        diz, topuk = _ik(kl, topuk_h, 0.086, 0.080, _v(1.0, 0.0, 0.15))
        ks.append(_kure(mT(*(kl + (diz - kl) * 0.30)) , (0.050, 0.031, 0.054), "arka_bacak", TUY["arka_ust"], 0.1))   # but
        _zincir(ks, kl, diz, 0.041, 0.027, "arka_bacak", TUY["arka_ust"], TUY["arka_ust"], 0.0, 0.45, yassi=0.76)
        ks.append(_kure(mT(*diz), (0.0275, 0.0235, 0.0275), "arka_bacak", TUY["arka_ust"], 0.45))                    # diz
        _zincir(ks, diz, topuk, 0.023, 0.016, "arka_bacak", TUY["arka_ust"], TUY["arka_alt"], 0.45, 0.75)
        ks.append(_kure(mT(*topuk), (0.0175,) * 3, "arka_bacak", TUY["arka_alt"], 0.76))                             # topuk
        if yerde:
            pm = _v(hedef[0], hedef[1], 0.0125)
            _zincir(ks, topuk, pm + _v(-0.008, 0.0, 0.004), 0.016, 0.015, "arka_bacak", TUY["arka_alt"], TUY["arka_alt"], 0.75, 0.95)
            ks.append(_kure(mT(pm[0], pm[1], pm[2] + 0.002), (0.027, 0.023, 0.0155), "pati", TUY["pati"], 1.0))
            for j in range(4):
                ks.append(_kure(mT(pm[0] + 0.020 - 0.003 * abs(j - 1.5), pm[1] + (j - 1.5) * 0.0112, 0.0095),
                                (0.0105, 0.0072, 0.0090), "pati", TUY["pati"], 1.0))
        else:
            yon = _birim(hedef - topuk)
            _zincir(ks, topuk, hedef, 0.016, 0.015, "arka_bacak", TUY["arka_alt"], TUY["arka_alt"], 0.75, 0.95)
            ks.append(_kure(mT(*(hedef + yon * 0.012)), (0.020, 0.022, 0.022), "pati", TUY["pati"], 1.0))
    # kuyruk: kokten uca noktalar (govde cercevesinde geriye), yaricap (deri) ve tuy boyu
    kq = p["kuyruk"]
    kok = nk(G, (-0.058, 0.0, 0.020))
    n = 16
    adim = kq["boy"] / n
    pts, rr, tt = [kok], [0.0125], [0.0]
    for i in range(n):
        s = (i + 0.5) / n
        a = math.radians(kq["a0"] + kq["kivrim"] * s ** 1.5 + kq["dalga"] * math.sin(kq["faz"] - 3.2 * s) * s) + egim * (1.0 - s) * 0.35
        yn = kq["yan"] * math.sin(1.6 * s + 0.4 * kq["faz"]) * 1.4
        d = _birim(_v(-math.cos(a), yn / max(adim, 1e-6) * 0.16, math.sin(a)))
        pts.append(pts[-1] + d * adim)
        u = (i + 1.0) / n
        rr.append(0.0125 - 0.0060 * u)
        tt.append(u)
    # govdeye baglanan ilk bogumlar kabuga da girer (kok dikissiz olsun)
    for i in range(0, 3):
        ks.append(_kure(mT(*pts[i]), (rr[i] * 1.5,) * 3, "kuyruk", TUY["kuyruk"] * (0.55 + 0.15 * i), tt[i]))
    # butun govdenin donmesi
    for k_ in ks:
        k_["M"] = Y @ k_["M"]
    pts = [nk(Y, q) for q in pts]
    YG, YH = Y @ G, Y @ H
    burun = dict(M=YH @ mT(0.0705, 0.0, -0.0075), yari=(0.0058, 0.0084, 0.0054))
    agiz_p = dict(M=YH @ mT(0.056, 0.0, -0.0300), yari=(0.012, 0.013, 0.0090)) if agiz > 0.5 else None
    biyik = []
    for sy in (1.0, -1.0):
        for i in range(4):
            a_ = nk(YH, (0.060, sy * 0.020, -0.018 + 0.0022 * (i - 1.5)))
            b_ = nk(YH, (0.046 + 0.007 * i, sy * 0.118, -0.036 + 0.019 * (i - 1.0)))
            biyik.append((a_, b_))
        biyik.append((nk(YH, (0.040, sy * 0.020, 0.028)), nk(YH, (0.043, sy * 0.046, 0.062))))     # kas biyigi
    # agiz cizgisi: burnun altindan asagi kisa cizgi, sonra iki yana kivrilan dudaklar (ters "Y")
    agiz_cizgi = []
    _a0, _a1 = (0.0725, 0.0, -0.0128), (0.0715, 0.0, -0.0205)
    agiz_cizgi.append((nk(YH, _a0), nk(YH, _a1)))
    for sy in (1.0, -1.0):
        _o = _a1
        for _q in ((0.0690, sy * 0.0075, -0.0242), (0.0640, sy * 0.0150, -0.0232), (0.0590, sy * 0.0205, -0.0200)):
            agiz_cizgi.append((nk(YH, _o), nk(YH, _q)))
            _o = _q
    return dict(kureler=ks, G_ters=np.linalg.inv(YG), H_ters=np.linalg.inv(YH), H=YH, omurga=L, kuyruk=(pts, rr, tt),
                kulaklar=kulaklar, gozler=gozler, burun=burun, agiz=agiz_p, agiz_cizgi=agiz_cizgi, biyiklar=biyik,
                yastiklar=yastiklar, Y=Y)


def kuyruk_deseni(t):
    """Kuyrukta t (0 kok .. 1 uc; dizi) -> (cizgi, krem, tuy boyu)."""
    t = np.asarray(t, dtype=float)
    cizgi = _ss(0.10, 0.70, np.sin(2.0 * math.pi * t * 5.5 + 0.6)) * 0.85 * _ss(0.02, 0.12, t)
    krem = 0.10 + 0.45 * _ss(0.80, 1.0, t)
    tuy = TUY["kuyruk"] * (0.62 + 0.38 * np.sin(np.clip(t * 1.25, 0.0, 1.0) * math.pi) ** 0.6) * (1.0 - 0.25 * _ss(0.85, 1.0, t))
    return cizgi, krem, tuy


def desen(isk, P):
    """Kabugun noktalari P (n, 3; kedinin yerel koordinati) -> (cizgi 0-1, krem 0-1, tuy boyu m, parca no).
    Her nokta en yakin (icinde en derinde oldugu) elipsoide verilir; desen o parcanin turune gore, govde / bas cercevesinde
    hesaplanir (poza bagli degil)."""
    P = np.asarray(P, dtype=float)
    n = P.shape[0]
    Ph = np.concatenate([P, np.ones((n, 1))], axis=1)
    ks = isk["kureler"]
    en, sec = np.full(n, 1e9), np.zeros(n, dtype=int)
    for i, k_ in enumerate(ks):
        q = (Ph @ np.linalg.inv(k_["M"]).T)[:, :3]
        d = np.sqrt((q * q).sum(axis=1))
        m = d < en
        en[m] = d[m]
        sec[m] = i
    pb = (Ph @ isk["G_ters"].T)[:, :3]
    ph = (Ph @ isk["H_ters"].T)[:, :3]
    L = isk["omurga"]
    a = pb[:, 0] / max(L, 1e-6)
    fi = np.arctan2(pb[:, 1], pb[:, 2])                       # 0: sirtin tepesi, +-pi: karin
    # tekir: sirt cizgisinden yanlara inen, geriye taranmis, kivrimli cizgiler; karina dogru incelir ve kopar
    af = np.abs(fi)
    kivrim = 0.55 * np.sin(2.6 * fi + 3.0 * a) + 0.30 * np.sin(9.0 * a + 1.7 * fi) + 0.18 * np.sin(17.0 * a - 3.1 * fi)
    bant = np.sin(2.0 * math.pi * a * 5.2 + 1.6 * kivrim - 1.3 * af)
    esik = 0.05 + 0.62 * _ss(0.25, 2.1, af)                        # asagi indikce cizgi incelir
    kopuk = 0.50 + 0.50 * _ss(-0.35, 0.25, np.sin(11.0 * a + 2.3 * fi + 0.7))
    g_cizgi = _ss(esik, esik + 0.20, bant) * _ss(2.25, 1.45, af) * kopuk
    g_cizgi = np.maximum(g_cizgi * 0.90, _ss(0.20, 0.07, af) * 0.85)     # omurga boyunca koyu serit
    g_krem = _ss(1.70, 2.40, af)
    cizgi, krem, tuy = np.zeros(n), np.zeros(n), np.zeros(n)
    turler = [k_["tur"] for k_ in ks]
    tuyler = np.array([k_["tuy"] for k_ in ks])
    tler = np.array([k_["t"] for k_ in ks])
    tuy[:] = tuyler[sec]
    t = tler[sec]
    for tur in set(turler):
        m = np.array([turler[i] == tur for i in sec])
        if not m.any():
            continue
        if tur == "govde":
            cizgi[m], krem[m] = g_cizgi[m], g_krem[m]
        elif tur == "gogus":
            # gogus yelesi: onde ve altta krem, ustte govdenin cizgileri surer
            o = (pb[m, 0] - L * 0.98) / 0.05 - pb[m, 2] / 0.045
            kr = _ss(-0.9, 0.7, o)
            krem[m] = np.maximum(kr, g_krem[m])
            cizgi[m] = g_cizgi[m] * (1.0 - kr)
        elif tur == "boyun":
            kr = _ss(0.010, -0.022, pb[m, 2] - (0.018 + (pb[m, 0] - L) * 0.55))
            krem[m] = kr * 0.9
            cizgi[m] = g_cizgi[m] * (1.0 - kr) * 0.8
        elif tur == "kafa":
            x, y, z = ph[m, 0], ph[m, 1], ph[m, 2]
            ay_ = np.abs(y)
            k1 = _ss(0.030, 0.048, x) * _ss(0.008, -0.006, z)                # burun yastigi (agiz cevresi)
            k2 = _ss(-0.014, -0.034, z) * _ss(-0.020, 0.015, x)              # cene, girtlak
            k3 = 0.55 * _ss(-0.008, -0.032, z)                               # yanaklarin alti (favori uclari acik)
            k4 = 0.50 * _ss(0.012, 0.004, ay_) * _ss(0.030, 0.046, x) * _ss(-0.004, 0.010, z)     # burun sirtinda ince acik serit
            krem[m] = np.clip(np.maximum(np.maximum(k1, k2), np.maximum(k3, k4)), 0.0, 1.0)
            # alinda "M": one dogru yelpaze gibi acilan dort cizgi; tepede enseye giden cizgiler
            alin = _ss(0.25, 0.80, np.sin(2.0 * math.pi * y / (0.016 + 0.10 * np.clip(0.05 - x, 0.0, 0.1)) + 1.57)) \
                * _ss(0.022, 0.038, z) * _ss(0.050, 0.020, x)
            # yanakta geriye taranmis iki uc cizgi; gozun dis kosesinden geriye "surme" cizgisi
            yanak = _ss(0.30, 0.85, np.sin(2.0 * math.pi * (z + 0.35 * x) / 0.018 + 0.6)) * _ss(0.034, 0.046, ay_) * _ss(0.030, -0.005, x) \
                * _ss(0.030, 0.012, z)
            surme = _ss(0.0050, 0.0015, np.abs(z - 0.010 + 0.25 * (0.030 - x))) * _ss(0.040, 0.047, ay_ + 0.3 * (0.03 - x)) * _ss(0.034, 0.022, x) \
                * _ss(-0.020, -0.005, x)
            cizgi[m] = np.clip(np.maximum(np.maximum(alin * 0.80, yanak * 0.60), surme * 0.85) * (1.0 - krem[m]), 0.0, 1.0)
        elif tur == "on_bacak":
            krem[m] = _ss(0.42, 0.74, t[m])
            # bilezikler: disa bakan yanda kalin, ice dogru incelip kopar
            dis = _ss(-0.2, 0.6, np.abs(pb[m, 1]) / 0.04 - 0.2)
            cizgi[m] = _ss(0.25, 0.70, np.sin(2.0 * math.pi * t[m] * 4.2 + 1.2 * np.sin(40.0 * pb[m, 0]))) * (1.0 - krem[m]) * (0.35 + 0.50 * dis)
        elif tur == "arka_bacak":
            krem[m] = np.maximum(_ss(0.62, 0.86, t[m]), g_krem[m] * (t[m] < 0.3))
            dis = _ss(-0.2, 0.6, np.abs(pb[m, 1]) / 0.045 - 0.2)
            cizgi[m] = _ss(0.25, 0.70, np.sin(2.0 * math.pi * t[m] * 4.6 + 1.0 + 1.3 * np.sin(36.0 * pb[m, 0]))) * (1.0 - krem[m]) * (0.40 + 0.50 * dis)
        elif tur == "pati":
            krem[m] = 1.0
        elif tur == "kuyruk":
            c_, k__, _t = kuyruk_deseni(t[m])
            cizgi[m], krem[m] = c_, k__
    return np.clip(cizgi, 0.0, 1.0), np.clip(krem, 0.0, 1.0), tuy, sec


def tutam_uret(isk, P, cizgi, krem, tuy, sec, adet=2600, boy_c=1.0, tohum=5):
    """Tuy TUTAMLARI (geometri): tuysuz (toon) kabugun ustune, siluette tirtikli tuy hissi veren yassi, sivri tutamlar.
    Kabugun noktalarindan (P; desen() ciktisiyla) tuy boyuyla orantili olasilikla secilen koklere birer tutam: kok yuzeyde,
    govdeye yatik (geriye ve asagi taranmis; goguste asagi sarkan yele, yanakta favori), ucu sivri. Yuz, burun ve patiler
    (kisa tuy) tutamsiz kalir. Ayrica kuyruk boyunca uca yatik iri tutamlar (sorguc), kulak uclarinda ve icinde tutamlar.
    Golgelendirme normali kokun yuzey normali (tutamlarin ici sakin, yalniz kontur tirtikli).
    -> sozluk: v (n, 3), f (m, 3; ucgenler), cizgi / krem (n), normal (n, 3)."""
    rng = np.random.default_rng(tohum)
    P = np.asarray(P, dtype=float)
    ks = isk["kureler"]
    merkez = np.array([k_["M"][:3, 3] for k_ in ks])
    turler = np.array([k_["tur"] for k_ in ks])
    Yr = isk["Y"][:3, :3]
    geri, asagi = Yr @ np.array([-1.0, 0.0, 0.0]), np.array([0.0, 0.0, -1.0])
    V, F_, C, K_, N_ = [], [], [], [], []

    def ekle(kok, n, yon, boy, en, c, k):
        """m adet tutam (diziler: kok (m,3), n (m,3) yuzey normali, yon (m,3) tutamin uzandigi yon, boy / en (m), c / k (m))."""
        m = len(kok)
        if m == 0:
            return
        yan = np.cross(yon, n)
        ym = np.linalg.norm(yan, axis=1)
        yan = np.where(ym[:, None] > 1e-6, yan / np.maximum(ym, 1e-9)[:, None], np.cross(yon, np.array([0.0, 0.0, 1.0]))[:, :])
        b0 = kok + yan * (en * 0.5)[:, None] - n * 0.002
        b1 = kok - yan * (en * 0.5)[:, None] - n * 0.002
        b2 = kok - yon * (boy * 0.30)[:, None] - n * 0.003
        b3 = kok + n * (en * 0.30)[:, None] + yon * (boy * 0.25)[:, None]
        uc = kok + yon * boy[:, None] - n * (boy * 0.10)[:, None]
        taban = sum(len(x) for x in V)
        V.append(np.concatenate([b0, b1, b2, b3, uc]))
        i0 = taban + np.arange(m)
        i1, i2, i3, i4 = i0 + m, i0 + 2 * m, i0 + 3 * m, i0 + 4 * m
        F_.append(np.concatenate([np.stack([i0, i3, i4], 1), np.stack([i3, i1, i4], 1), np.stack([i2, i3, i0], 1),
                                  np.stack([i1, i3, i2], 1), np.stack([i1, i0, i4], 1)]))
        C.append(np.concatenate([c, c, c, c, c * 0.85]))
        K_.append(np.concatenate([k, k, k, k, np.clip(k + 0.14, 0.0, 1.0)]))        # uc biraz acik
        nu = n + yon * 0.45
        nu /= np.linalg.norm(nu, axis=1)[:, None]
        N_.append(np.concatenate([n, n, n, n, nu]))

    # 1) govde: tuy boyuyla orantili olasilikla kokler
    Ph_ = (np.concatenate([P, np.ones((len(P), 1))], axis=1) @ isk["H_ters"].T)[:, :3]
    yuz = (turler[sec] == "kafa") & (Ph_[:, 0] > 0.012) & (Ph_[:, 2] > -0.030) & (Ph_[:, 2] < 0.036) & (np.abs(Ph_[:, 1]) < 0.046)
    uygun = np.nonzero((tuy >= 0.009) & ~yuz)[0]          # yuz (gozler, burun, agiz cevresi) tutamsiz: ifade okunur kalsin
    if len(uygun) > 0 and adet > 0:
        agirlik = tuy[uygun] ** 1.5
        sec_i = rng.choice(uygun, size=min(int(adet), len(uygun)), replace=False, p=agirlik / agirlik.sum())
        kok = P[sec_i]
        n = kok - merkez[sec[sec_i]]
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        tur = turler[sec[sec_i]]
        g = np.tile(geri * 0.42 + asagi * 0.30, (len(kok), 1))
        g[tur == "gogus"] = -geri * 0.10 + asagi * 0.75
        g[(tur == "on_bacak") | (tur == "arka_bacak")] = geri * 0.20 + asagi * 0.60
        kafa = tur == "kafa"
        if kafa.any():
            ph = (np.concatenate([kok[kafa], np.ones((int(kafa.sum()), 1))], axis=1) @ isk["H_ters"].T)[:, :3]
            yanlar = isk["H"][:3, 1][None, :] * np.sign(ph[:, 1])[:, None]
            g[kafa] = geri * 0.45 + asagi * 0.30 + yanlar * 0.35
        tg = g - n * (g * n).sum(axis=1)[:, None]
        tm = np.linalg.norm(tg, axis=1)
        tg = np.where(tm[:, None] > 0.08, tg / np.maximum(tm, 1e-9)[:, None], n)
        yon = tg * 0.85 + n * 0.50
        yon /= np.linalg.norm(yon, axis=1)[:, None]
        boy = tuy[sec_i] * 1.30 * boy_c * rng.uniform(0.70, 1.30, len(kok))
        ekle(kok, n, yon, boy, np.maximum(0.006, boy * 0.42), cizgi[sec_i], krem[sec_i])
    # 2) kuyruk: uca yatik iri tutamlar (sorguc) ve ucta demet
    pts, rr, tt = isk["kuyruk"]
    c_k, k_k, t_k = kuyruk_deseni(np.array(tt))
    kk, kn, ky, kb, kc, kkr = [], [], [], [], [], []
    for i in range(len(pts) - 1):
        tgt = _birim(pts[i + 1] - pts[i])
        a_ = _birim(np.cross(tgt, np.array([0.0, 1.0, 0.0])) if abs(tgt[1]) < 0.95 else np.cross(tgt, np.array([0.0, 0.0, 1.0])))
        b_ = np.cross(tgt, a_)
        for j in range(13):
            q = 2.0 * math.pi * (j + rng.random()) / 13.0
            rad = a_ * math.cos(q) + b_ * math.sin(q)
            u = rng.random()
            kk.append(pts[i] + (pts[i + 1] - pts[i]) * u + rad * rr[i] * 0.9)
            kn.append(rad)
            ky.append(_birim(tgt * 0.78 + rad * 0.62))
            kb.append(t_k[i] * 1.20 * boy_c * rng.uniform(0.8, 1.25))
            kc.append(c_k[i])
            kkr.append(k_k[i])
    tgt = _birim(pts[-1] - pts[-2])
    for j in range(9):
        sap = rng.normal(0.0, 0.35, 3)
        kk.append(pts[-1])
        kn.append(_birim(tgt + sap * 0.3))
        ky.append(_birim(tgt + sap))
        kb.append(t_k[-1] * 1.25 * boy_c)
        kc.append(c_k[-1])
        kkr.append(k_k[-1])
    kb = np.array(kb)
    ekle(np.array(kk), np.array(kn), np.array(ky), kb, np.maximum(0.008, kb * 0.50), np.array(kc), np.array(kkr))
    # 3) kulak: ucta ince tutamlar (vasak ucu gibi), icinde acik renk tuyler
    for kl in isk["kulaklar"]:
        KM = kl["M"]
        ex, ey, ez = KM[:3, 0], KM[:3, 1], KM[:3, 2]
        kok = np.array([nk(KM, (0.0, d_, 0.052)) for d_ in (-0.003, 0.0, 0.003)])
        yon = np.array([_birim(ez + ey * d_) for d_ in (-0.25, 0.0, 0.25)])
        ekle(kok, np.tile(ex, (3, 1)), yon, np.array([0.011, 0.016, 0.011]) * boy_c, np.full(3, 0.0055), np.full(3, 0.5), np.zeros(3))
        ic_k = np.array([nk(KM, (0.009, d_, 0.004 + 0.004 * abs(i_ - 2))) for i_, d_ in enumerate((-0.014, -0.007, 0.0, 0.007, 0.014))])
        ic_y = np.array([_birim(ez * 0.9 + ex * 0.45 + ey * d_) for d_ in (-0.35, -0.15, 0.0, 0.15, 0.35)])
        ekle(ic_k, np.tile(ex, (5, 1)), ic_y, np.array([0.020, 0.026, 0.028, 0.026, 0.020]) * boy_c, np.full(5, 0.0075), np.zeros(5), np.ones(5))
    if not V:
        return None
    return dict(v=np.concatenate(V), f=np.concatenate(F_).astype(int), cizgi=np.concatenate(C), krem=np.concatenate(K_),
                normal=np.concatenate(N_))


def renk_karistir(cizgi, krem):
    """Onizleme icin: desenden renk (n, 3; 0-1 sRGB)."""
    def hx(h):
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    c = hx(RENK_TURUNCU)[None, :] * (1.0 - cizgi[:, None]) + hx(RENK_CIZGI)[None, :] * cizgi[:, None]
    return c * (1.0 - krem[:, None]) + hx(RENK_KREM)[None, :] * krem[:, None]


def toon_boya(D, A=None):
    """KEDIYE OZEL TOON BOYAMA (sahnenin toon gecisinden bagimsiz: orada AO ve lavanta golge kademeleri tuy tutamlarini camurlu
    pembe-mora ceviriyordu; 3. tur). D: "veri" cizimi (h, w, 4; goruntu degeri, duz alfa): R = tekir cizgisi, G = krem,
    B = 0.5 + 0.5 x N.L (kose basina yazilmis isik; veri_malzemesi), alfa = tuylu parcalarin ortusu. Her piksel paletten
    boyanir: uc sert kademe (golge / orta / isik), turuncu - koyu turuncu cizgi - krem. A (varsa): sahnenin toon cizimi (gozler,
    burun, biyiklar, kulak ici, zemindeki golge); tuylu pikseller onun ustune konur. -> (h, w, 4) goruntu degeri, duz alfa."""
    D = np.asarray(D, dtype=np.float64)
    a = np.clip(D[..., 3], 0.0, 1.0)
    rgb = np.clip(D[..., :3], 0.0, 1.0)
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    cz, kr, nl = lin[..., 0:1], lin[..., 1:2], 2.0 * lin[..., 2] - 1.0

    def hx(h):
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])

    def karis(i):
        t = hx(TOON_PALET["turuncu"][i]) * (1.0 - cz) + hx(TOON_PALET["cizgi"][i]) * cz
        return t * (1.0 - kr) + hx(TOON_PALET["krem"][i]) * kr
    isikli, golge = karis(0), karis(1)
    orta = isikli * 0.55 + golge * 0.45
    e1, e2, g = TOON_ESIK
    w1 = _ss(e1 - g, e1 + g, nl)[..., None]
    w2 = _ss(e2 - g, e2 + g, nl)[..., None]
    c = golge + (orta - golge) * w1 + (isikli - orta) * w2
    cik = np.zeros(D.shape[:-1] + (4,), dtype=np.float32)
    if A is None:
        cik[..., :3] = c * (a > 0.0)[..., None]
        cik[..., 3] = a
        return cik
    A = np.asarray(A, dtype=np.float64)
    aa = np.clip(A[..., 3], 0.0, 1.0) if A.shape[-1] >= 4 else np.ones(a.shape)
    alfa = a + aa * (1.0 - a)
    renk = (c * a[..., None] + A[..., :3] * (aa * (1.0 - a))[..., None]) / np.maximum(alfa, 1e-4)[..., None]
    cik[..., :3] = np.clip(renk, 0.0, 1.0) * (alfa > 0.0)[..., None]
    cik[..., 3] = alfa
    return cik


def isik_degeri(normaller):
    """Kose normalleri (n, 3) -> toon boyamanin isik degeri 0.5 + 0.5 x N.L (n)."""
    n = np.asarray(normaller, dtype=float)
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    return 0.5 + 0.5 * (n @ _birim(np.array(ISIK_YON)))


def goz_yerleri(ad="bakis", k=0):
    """Pozun acik gozlerinin merkezleri (kedinin yerel koordinati). canli.json > kedi > goz icin."""
    return [g["merkez"] for g in iskelet(poz(ad, k))["gozler"]]


# ------------------------------------------------------------------ 2) Blender
def _hx4(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16) / 255.0) for i in (1, 3, 5)) + (1.0,)


def _ayarla(nesne, ad, deger):
    """Surume gore adi degisen / olmayan ozellikler icin: yazilabildiyse True."""
    try:
        setattr(nesne, ad, deger)
        return True
    except Exception:
        return False


def _girdi(dugum, adlar, deger):
    for ad in adlar:
        if ad in dugum.inputs:
            try:
                dugum.inputs[ad].default_value = deger
                return True
            except Exception:
                pass
    return False


def _mat4(Matrix, M):
    return Matrix([[float(M[i, j]) for j in range(4)] for i in range(4)])


_MALZEME = {}


def kedi_malzemeleri(bpy):
    """Tuy (UV'den: U = cizgi, V = krem; sac telinde kokten uca hafif acilir), goz, bebek, pembe, agiz, biyik. Bir kez kurulur."""
    if _MALZEME:
        return _MALZEME

    def yeni(ad):
        m = bpy.data.materials.new("odul_kedi_" + ad)
        try:
            m.use_nodes = True
        except Exception:
            pass
        return m

    def duz(ad, renk, puruz, cila=0.0, isik=0.0):
        m = yeni(ad)
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is not None:
            b.inputs["Base Color"].default_value = _hx4(renk)
            b.inputs["Roughness"].default_value = puruz
            _girdi(b, ("Coat Weight", "Clearcoat"), cila)
            _girdi(b, ("Coat Roughness", "Clearcoat Roughness"), 0.05)
            if isik > 0.0:
                _girdi(b, ("Emission Color", "Emission"), _hx4(renk))
                _girdi(b, ("Emission Strength",), isik)
        m.diffuse_color = _hx4(renk)
        return m

    tuy = yeni("tuy")
    nt = tuy.node_tree
    b = nt.nodes.get("Principled BSDF")
    try:
        uv = nt.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "kedi"
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv.outputs["UV"], ay.inputs[0])

        def karis(fac, a, c):
            try:
                n = nt.nodes.new("ShaderNodeMixRGB")
                ia, ib, out, ifac = n.inputs["Color1"], n.inputs["Color2"], n.outputs["Color"], n.inputs["Fac"]
            except Exception:
                n = nt.nodes.new("ShaderNodeMix")
                n.data_type = 'RGBA'
                ia, ib, out, ifac = n.inputs[6], n.inputs[7], n.outputs[2], n.inputs[0]
            for giris, deger in ((ia, a), (ib, c)):
                if isinstance(deger, tuple):
                    giris.default_value = deger
                else:
                    nt.links.new(deger, giris)
            if isinstance(fac, float):
                ifac.default_value = fac
            else:
                nt.links.new(fac, ifac)
            return out
        renk = karis(ay.outputs["X"], _hx4(RENK_TURUNCU), _hx4(RENK_CIZGI))
        renk = karis(ay.outputs["Y"], renk, _hx4(RENK_KREM))
        # sac telinde kok koyu, uc acik (tuyun derinligi); kabukta (tel degil) carpani 1
        try:
            hi = nt.nodes.new("ShaderNodeHairInfo")
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 1.0
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.62, 1.08
            nt.links.new(hi.outputs["Intercept"], mr.inputs["Value"])
            tel = nt.nodes.new("ShaderNodeMath")
            tel.operation = 'MULTIPLY'
            nt.links.new(hi.outputs["Is Strand"], tel.inputs[0])
            nt.links.new(mr.outputs["Result"], tel.inputs[1])
            kabuk = nt.nodes.new("ShaderNodeMath")       # 1 - Is Strand
            kabuk.operation = 'SUBTRACT'
            kabuk.inputs[0].default_value = 1.0
            nt.links.new(hi.outputs["Is Strand"], kabuk.inputs[1])
            kb = nt.nodes.new("ShaderNodeMath")
            kb.operation = 'MULTIPLY'
            kb.inputs[1].default_value = 0.80            # tellerin dibindeki deri biraz koyu (aralardan parlak gorunmesin)
            nt.links.new(kabuk.outputs[0], kb.inputs[0])
            top = nt.nodes.new("ShaderNodeMath")
            top.operation = 'ADD'
            nt.links.new(tel.outputs[0], top.inputs[0])
            nt.links.new(kb.outputs[0], top.inputs[1])
            koyu = nt.nodes.new("ShaderNodeVectorMath")
            koyu.operation = 'SCALE'
            nt.links.new(renk, koyu.inputs[0])
            nt.links.new(top.outputs[0], koyu.inputs["Scale"])
            renk = koyu.outputs[0]
        except Exception:
            pass
        nt.links.new(renk, b.inputs["Base Color"])
    except Exception as e:
        print("[odul_kedi] tuy malzemesi dugumleri kurulamadi (duz turuncu):", e)
        b.inputs["Base Color"].default_value = _hx4(RENK_TURUNCU)
    b.inputs["Roughness"].default_value = 0.92
    _girdi(b, ("Specular IOR Level", "Specular"), 0.18)
    _girdi(b, ("Sheen Weight", "Sheen"), 0.55)
    _girdi(b, ("Sheen Roughness",), 0.5)
    tuy.diffuse_color = _hx4(RENK_TURUNCU)
    _MALZEME.update(tuy=tuy, goz=duz("goz", RENK_GOZ, 0.10, 1.0, 0.25), bebek=duz("bebek", '#060505', 0.06, 1.0),
                    pembe=duz("pembe", RENK_PEMBE, 0.5), agiz=duz("agiz", '#8A3038', 0.55),
                    kulak_ici=duz("kulak_ici", '#EBB9AE', 0.7), biyik=duz("biyik", '#FFFBF2', 0.45, 0.0, 0.6),
                    goz_cevre=duz("goz_cevre", '#3A2112', 0.6), parlama=duz("parlama", '#FFFFFF', 0.2, 0.0, 3.0),
                    cizgi=duz("cizgi", '#4A261E', 0.7))
    return _MALZEME


def veri_malzemesi(bpy):
    """toon_boya'nin girdisini cizen isik yayan malzeme: renk = (UV "kedi".x = tekir cizgisi, UV "kedi".y = krem,
    UV "kedi_isik".x = 0.5 + 0.5 x N.L). Goruntu donusumu 'Standard', pozlama 0 iken PNG'ye sRGB kodlu yazilir."""
    if "veri" in _MALZEME:
        return _MALZEME["veri"]
    m = bpy.data.materials.new("odul_kedi_veri")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    cik = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    uv1 = nt.nodes.new("ShaderNodeUVMap")
    uv1.uv_map = "kedi"
    uv2 = nt.nodes.new("ShaderNodeUVMap")
    uv2.uv_map = UV_ISIK
    a1 = nt.nodes.new("ShaderNodeSeparateXYZ")
    a2 = nt.nodes.new("ShaderNodeSeparateXYZ")
    bir = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(uv1.outputs["UV"], a1.inputs[0])
    nt.links.new(uv2.outputs["UV"], a2.inputs[0])
    nt.links.new(a1.outputs["X"], bir.inputs["X"])
    nt.links.new(a1.outputs["Y"], bir.inputs["Y"])
    nt.links.new(a2.outputs["X"], bir.inputs["Z"])
    nt.links.new(bir.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], cik.inputs["Surface"])
    _MALZEME["veri"] = m
    return m


def kedi_kur(bpy, bmesh, Matrix, F, ad, k, kaydet, ayar=None, toon=False, gunluk=print):
    """Bir kareyi sahneye kurar. F: kedinin zemindeki yeri (mathutils 4x4; burun F'nin +x'i). kaydet(nesne): sahneye baglayan
    ve gruba yazan fonksiyon (odul_duvari.py > kaydet). ayar: kedi_tuy (tuy ekilsin mi), kedi_tuy_adet (tel sayisi carpani),
    kedi_tuy_boy (tuy boyu carpani), kedi_voksel (kabuk orgusunun adimi, m). -> olusturulan nesneler."""
    ayar = ayar or {}
    tuylu = bool(ayar.get("kedi_tuy", True)) and not toon
    adet_c = float(ayar.get("kedi_tuy_adet", 1.0))
    boy_c = float(ayar.get("kedi_tuy_boy", 1.0))
    voksel = max(0.002, float(ayar.get("kedi_voksel", 0.003)))
    sisir = 0.0 if tuylu else float(ayar.get("kedi_sisir", 0.25))     # tuysuz kabuk tuyun bir kismi kadar siser (gerisi tutamlar)
    tutam_adet = 0 if tuylu else int(2600 * float(ayar.get("kedi_tutam", 1.0)))
    mal = kedi_malzemeleri(bpy)
    isk = iskelet(poz(ad, k))
    sc = bpy.context.scene
    nesneler = []
    FY = F
    onek = "kedi_%s%d" % (ad, k)

    def yumusak(me):
        try:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        except Exception:
            for p_ in me.polygons:
                p_.use_smooth = True

    def bitir(me, malzeme, isim):
        me.materials.append(malzeme)
        yumusak(me)
        me.transform(FY)
        me.update()
        o = bpy.data.objects.new(isim, me)
        kaydet(o)
        nesneler.append(o)
        return o

    def elips_nesne(M, yari, malzeme, isim, u=16, v=10):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0,
                                  matrix=_mat4(Matrix, M @ mS(yari[0], yari[1], yari[2])))
        me = bpy.data.meshes.new(isim)
        bm.to_mesh(me)
        bm.free()
        return bitir(me, malzeme, isim)

    def uv_yaz(me, cizgi, krem):
        n = len(me.loops)
        if n == 0:
            return
        li = np.empty(n, dtype=np.int32)
        me.loops.foreach_get("vertex_index", li)
        uv = np.empty((n, 2), dtype=np.float32)
        uv[:, 0], uv[:, 1] = cizgi[li], krem[li]
        katman = me.uv_layers.get("kedi") or me.uv_layers.new(name="kedi")
        katman.data.foreach_set("uv", uv.ravel())

    def isik_yaz(me, normaller=None):
        """Toon boyamanin isik degeri kose basina ikinci UV katmanina (UV_ISIK). normaller yoksa orgunun kose normalleri."""
        try:
            nvx = len(me.vertices)
            if normaller is None:
                nr = np.empty(nvx * 3, dtype=np.float32)
                me.vertices.foreach_get("normal", nr)
                normaller = nr.reshape(nvx, 3)
            deger = isik_degeri(normaller)
            n = len(me.loops)
            li = np.empty(n, dtype=np.int32)
            me.loops.foreach_get("vertex_index", li)
            uv = np.zeros((n, 2), dtype=np.float32)
            uv[:, 0] = deger[li]
            katman = me.uv_layers.get(UV_ISIK) or me.uv_layers.new(name=UV_ISIK)
            katman.data.foreach_set("uv", uv.ravel())
        except Exception as e:
            gunluk("UYARI kedi: isik degeri yazilamadi (%s):" % me.name, e)

    def tuy_ek(o, tuy_boy, adet, cocuk, hizalama, normal, kok_en, karisik=0.02, tohum=7):
        """Sac parcacigi: tel boyu = en uzun boy x 'uzunluk' kose agirligi. hizalama: tellerin yattigi yon (dunya)."""
        try:
            vg = o.vertex_groups.new(name="uzunluk")
            w = np.clip(np.asarray(tuy_boy, dtype=float) / TUY_EN_UZUN, 0.02, 1.0)
            kademe = np.round(w * 24.0).astype(int)
            for kd in np.unique(kademe):
                vg.add(np.nonzero(kademe == kd)[0].tolist(), float(kd) / 24.0, 'REPLACE')
            md = o.modifiers.new("tuy", 'PARTICLE_SYSTEM')
            ps = md.particle_system
            s = ps.settings
            s.type = 'HAIR'
            s.count = max(50, int(adet * adet_c))
            s.hair_length = TUY_EN_UZUN * boy_c
            _ayarla(s, "hair_step", 3)
            _ayarla(s, "emit_from", 'FACE')
            _ayarla(s, "use_emit_random", True)
            _ayarla(s, "use_even_distribution", True)
            _ayarla(s, "distribution", 'RAND')
            _ayarla(s, "use_modifier_stack", True)
            _ayarla(s, "normal_factor", normal)
            _ayarla(s, "tangent_factor", 0.0)
            _ayarla(s, "object_align_factor", (float(hizalama[0]), float(hizalama[1]), float(hizalama[2])))
            _ayarla(s, "factor_random", 0.10)
            _ayarla(s, "child_type", 'INTERPOLATED')
            for ozellik in ("child_percent", "child_nbr"):
                if _ayarla(s, ozellik, 1):
                    break
            _ayarla(s, "rendered_child_count", int(cocuk))
            _ayarla(s, "child_length", 1.0)
            _ayarla(s, "child_radius", 0.006)
            _ayarla(s, "child_roundness", 0.3)
            _ayarla(s, "clump_factor", 0.25)
            _ayarla(s, "clump_shape", 0.2)
            _ayarla(s, "roughness_1", karisik)
            _ayarla(s, "roughness_1_size", 0.02)
            _ayarla(s, "roughness_2", karisik * 1.2)
            _ayarla(s, "roughness_2_size", 0.01)
            _ayarla(s, "roughness_endpoint", karisik * 0.8)
            _ayarla(s, "use_hair_bspline", True)
            _ayarla(s, "render_step", 3)
            _ayarla(s, "display_step", 2)
            _ayarla(s, "root_radius", kok_en)
            _ayarla(s, "tip_radius", kok_en * 0.12)
            _ayarla(s, "radius_scale", 1.0)
            _ayarla(s, "shape", 0.35)
            _ayarla(s, "use_close_tip", True)
            _ayarla(s, "material", 1)
            _ayarla(ps, "seed", tohum)
            ps.vertex_group_length = "uzunluk"
            _ayarla(o, "show_instancer_for_render", True)
            return True
        except Exception as e:
            gunluk("UYARI kedi: tuy ekilemedi (%s); kabuk tuysuz kalir:" % o.name, e)
            return False

    # ---- kabuk: butun elipsoitler tek orguda
    bm = bmesh.new()
    for k_ in isk["kureler"]:
        M = k_["M"]
        if sisir > 0.0:
            y = k_["yari"]
            ek = sisir * k_["tuy"]
            M = M @ mS((y[0] + ek) / y[0], (y[1] + ek) / y[1], (y[2] + ek) / y[2])
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=_mat4(Matrix, M))
    ham = bpy.data.meshes.new(onek + "_ham")
    bm.to_mesh(ham)
    bm.free()
    kabuk = ham
    try:
        gecici = bpy.data.objects.new(onek + "_gecici", ham)
        sc.collection.objects.link(gecici)
        md = gecici.modifiers.new("yeniden", 'REMESH')
        md.mode = 'VOXEL'
        md.voxel_size = voksel
        _ayarla(md, "adaptivity", 0.0)
        _ayarla(md, "use_smooth_shade", True)
        ym = gecici.modifiers.new("yumusat", 'SMOOTH')
        ym.factor = 0.55
        ym.iterations = 7 if tuylu else 10
        try:
            bpy.context.view_layer.update()
        except Exception:
            pass
        dg = bpy.context.evaluated_depsgraph_get()
        yeni = bpy.data.meshes.new_from_object(gecici.evaluated_get(dg))
        if len(yeni.vertices) > 200 and len(yeni.polygons) > 200:
            kabuk = yeni
        else:
            gunluk("UYARI kedi: yeniden orgu bos dondu; elipsoitler birlestirilmeden kullaniliyor")
            bpy.data.meshes.remove(yeni)
        bpy.data.objects.remove(gecici, do_unlink=True)
        if kabuk is not ham:
            bpy.data.meshes.remove(ham)
    except Exception as e:
        gunluk("UYARI kedi: yeniden orgu yapilamadi (elipsoitler birlestirilmeden kullaniliyor):", e)
        kabuk = ham
    kabuk.name = onek + "_kabuk"
    nv = len(kabuk.vertices)
    co = np.empty(nv * 3, dtype=np.float64)
    kabuk.vertices.foreach_get("co", co)
    cizgi, krem, tuy_boy, _sec = desen(isk, co.reshape(nv, 3))
    uv_yaz(kabuk, cizgi, krem)
    isik_yaz(kabuk)
    govde = bitir(kabuk, mal["tuy"], onek + "_govde")
    # tuyun yattigi yon: kedinin gerisine ve asagi (dunyada; govde donmusse onunla doner)
    R3 = np.array([[FY[i][j] for j in range(3)] for i in range(3)]) @ isk["Y"][:3, :3]
    geri = R3 @ np.array([-0.42, 0.0, 0.0]) + np.array([0.0, 0.0, -0.30])
    if tuylu:
        tuy_ek(govde, tuy_boy, 26000, 5, geri, 0.80, 0.0011, 0.022, 11)
    elif tutam_adet > 0:
        # tuysuz (toon): siluette tuy hissi veren tutamlar (geometri)
        try:
            tt_ = tutam_uret(isk, co.reshape(nv, 3), cizgi, krem, tuy_boy, _sec, tutam_adet, boy_c, 5 + 13 * k)
            if tt_ is not None:
                tme = bpy.data.meshes.new(onek + "_tutam")
                tme.from_pydata(tt_["v"].tolist(), [], tt_["f"].tolist())
                tme.update()
                uv_yaz(tme, tt_["cizgi"], tt_["krem"])        # tutam, kokundeki govdenin desenini tasir (cizgi / krem)
                isik_yaz(tme, tt_["normal"])
                to = bitir(tme, mal["tuy"], onek + "_tutam")
                # golgelendirme normali = kokun yuzey normali (tutamlarin ici sakin; yalniz kontur tirtikli)
                try:
                    _ayarla(tme, "use_auto_smooth", True)
                    R_ = np.array([[FY[i][j] for j in range(3)] for i in range(3)])
                    tme.normals_split_custom_set_from_vertices((tt_["normal"] @ R_.T).tolist())
                except Exception as e:
                    gunluk("kedi: tutam normalleri yazilamadi (tutamlar kendi normaliyle golgelenir):", e)
        except Exception as e:
            gunluk("UYARI kedi: tuy tutamlari kurulamadi:", e)

    # ---- kuyruk
    pts, rr, tt = isk["kuyruk"]
    n = len(pts)
    c_k, k_k, t_k = kuyruk_deseni(np.array(tt))
    bm = bmesh.new()
    kesit = 12
    cizgi_l, krem_l, tuy_l = [], [], []

    def halka(merkez, teget, r):
        a = np.cross(teget, np.array([0.0, 1.0, 0.0]))
        if float(np.linalg.norm(a)) < 1e-6:
            a = np.cross(teget, np.array([0.0, 0.0, 1.0]))
        a = _birim(a)
        b_ = _birim(np.cross(teget, a))
        return [bm.verts.new(tuple(merkez + (a * math.cos(2.0 * math.pi * j / kesit) + b_ * math.sin(2.0 * math.pi * j / kesit)) * r))
                for j in range(kesit)]

    if tuylu:
        # pul pul acik koniler: her pul uca dogru daralir -> yuzey normali uca yatik -> teller uca dogru yatar (sorguc)
        for i in range(n - 1):
            tg = _birim(pts[i + 1] - pts[i])
            A = halka(pts[i], tg, rr[i] * 1.7)
            B = halka(pts[i + 1], tg, rr[i + 1] * 0.45)
            for j in range(kesit):
                j2 = (j + 1) % kesit
                bm.faces.new((A[j], A[j2], B[j2], B[j]))
            cizgi_l += [c_k[i]] * kesit + [c_k[i + 1]] * kesit
            krem_l += [k_k[i]] * kesit + [k_k[i + 1]] * kesit
            tuy_l += [t_k[i]] * kesit + [t_k[i + 1]] * kesit
    else:
        # tuysuz (toon): kabarik, kapali tek boru (yaricap = deri + tuy)
        halkalar = []
        for i in range(n):
            tg = _birim(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            uc = 1.0 if i < n - 1 else 0.45
            halkalar.append(halka(pts[i], tg, (rr[i] + (sisir + 0.22) * t_k[i]) * uc))
            cizgi_l += [c_k[i]] * kesit
            krem_l += [k_k[i]] * kesit
            tuy_l += [t_k[i]] * kesit
        for i in range(n - 1):
            A, B = halkalar[i], halkalar[i + 1]
            for j in range(kesit):
                j2 = (j + 1) % kesit
                bm.faces.new((A[j], A[j2], B[j2], B[j]))
        bm.faces.new(halkalar[0][::-1])
        bm.faces.new(halkalar[-1])
    bm.verts.index_update()
    kme = bpy.data.meshes.new(onek + "_kuyruk")
    bm.to_mesh(kme)
    bm.free()
    uv_yaz(kme, np.array(cizgi_l), np.array(krem_l))
    kme.update()
    isik_yaz(kme)
    kuyruk = bitir(kme, mal["tuy"], onek + "_kuyruk")
    if tuylu:
        tuy_ek(kuyruk, np.array(tuy_l), 5200, 5, (0.0, 0.0, -0.10), 1.0, 0.0012, 0.030, 23)

    # ---- kulaklar: yassi koni (disi tuylu turuncu), ici pembe, icinde acik renk tuy
    for i, kl in enumerate(isk["kulaklar"]):
        KM = kl["M"]
        ek = sisir * 0.006
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=14, radius1=0.031 + ek, radius2=0.0030, depth=0.060 + ek,
                              matrix=_mat4(Matrix, KM @ mT(0.0, 0.0, 0.026) @ mS(0.34, 1.0, 1.0)))
        me = bpy.data.meshes.new(onek + "_kulak")
        bm.to_mesh(me)
        bm.free()
        nvk = len(me.vertices)
        uv_yaz(me, np.full(nvk, 0.30), np.zeros(nvk))
        me.update()
        isik_yaz(me)
        ko = bitir(me, mal["tuy"], onek + "_kulak%d" % i)
        if tuylu:
            tuy_ek(ko, np.full(nvk, TUY["kulak"]), 1500, 3, (0.0, 0.0, 0.0), 1.0, 0.0008, 0.01, 31 + i)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=12, radius1=0.0225, radius2=0.0018, depth=0.047,
                              matrix=_mat4(Matrix, KM @ mT(0.0080 + ek * 0.4, 0.0, 0.024) @ mS(0.16, 1.0, 1.0)))
        me = bpy.data.meshes.new(onek + "_kulak_ici")
        bm.to_mesh(me)
        bm.free()
        nvi = len(me.vertices)
        uv_yaz(me, np.zeros(nvi), np.ones(nvi))
        io = bitir(me, mal["kulak_ici"], onek + "_kulak_ici%d" % i)
        if tuylu:
            # kulak ici tuyu krem: ayri (tuy) malzeme yuvasi
            io.data.materials.append(mal["tuy"])
            if tuy_ek(io, np.full(nvi, 0.016), 260, 3, R3 @ np.array([0.35, 0.0, 0.0]), 0.5, 0.0007, 0.02, 41 + i):
                _ayarla(io.modifiers["tuy"].particle_system.settings, "material", 2)

    # ---- gozler, burun, agiz, pati yastiklari, biyiklar
    for i, g in enumerate(isk["gozler"]):
        elips_nesne(g["M"], (g["r"],) * 3, mal["goz"], onek + "_goz%d" % i, 20, 12)
        y = g["yon"]
        z_ = np.array([0.0, 0.0, 1.0])
        x_ = _birim(y)
        yy = _birim(np.cross(z_, x_))
        zz = np.cross(x_, yy)
        BM = np.eye(4)
        BM[:3, 0], BM[:3, 1], BM[:3, 2], BM[:3, 3] = x_, yy, zz, g["bebek"]
        elips_nesne(BM, (0.0046, 0.0044, 0.0082), mal["bebek"], onek + "_bebek%d" % i, 16, 10)
        # goz cevresi: gozun arkasinda, biraz iri koyu halka (surme); parlama: ust on yanda kucuk beyaz nokta
        CM_ = BM.copy()
        CM_[:3, 3] = g["merkez"] - x_ * 0.0030
        elips_nesne(CM_, (g["r"] * 0.80, g["r"] * 1.17, g["r"] * 1.13), mal["goz_cevre"], onek + "_goz_cevre%d" % i, 16, 10)
        pv = _birim(x_ * 0.75 + np.array([0.0, -0.35, 0.55]))
        PM_ = np.eye(4)
        PM_[:3, 3] = g["merkez"] + pv * (g["r"] * 0.93)
        elips_nesne(PM_, (0.0030, 0.0030, 0.0030), mal["parlama"], onek + "_parlama%d" % i, 10, 6)
    elips_nesne(isk["burun"]["M"], isk["burun"]["yari"], mal["pembe"], onek + "_burun", 12, 8)
    if isk["agiz"] is not None:
        elips_nesne(isk["agiz"]["M"], isk["agiz"]["yari"], mal["agiz"], onek + "_agiz", 12, 8)
    for i, ys in enumerate(isk["yastiklar"]):
        x_ = _birim(ys["yon"])
        z_ = _birim(ys["eksen"] - x_ * float(ys["eksen"].dot(x_)))
        y_ = np.cross(z_, x_)
        PM = np.eye(4)
        PM[:3, 0], PM[:3, 1], PM[:3, 2], PM[:3, 3] = x_, y_, z_, ys["merkez"]
        elips_nesne(PM, (0.0045, 0.0090, 0.0075), mal["pembe"], onek + "_yastik%d" % i, 10, 6)
        for j in range(4):
            q = (j - 1.5) * 0.0068
            elips_nesne(PM @ mT(0.0, q, 0.0125 - 0.0022 * abs(j - 1.5)), (0.0036, 0.0034, 0.0044), mal["pembe"], onek + "_parmak", 8, 6)
    cubuklar = [(a_, b_, 0.00125, 0.00045, mal["biyik"], "biyik") for (a_, b_) in isk["biyiklar"]]
    cubuklar += [(a_, b_, 0.00150, 0.00130, mal["cizgi"], "agiz_cizgi") for (a_, b_) in isk.get("agiz_cizgi", ())]
    for i, (a_, b_, r1_, r2_, cm_, cad_) in enumerate(cubuklar):
        a_, b_ = np.asarray(a_), np.asarray(b_)
        v = b_ - a_
        boy = float(np.linalg.norm(v))
        z_ = _birim(v)
        x_ = _birim(np.cross(z_, np.array([0.0, 0.0, 1.0]) if abs(z_[2]) < 0.95 else np.array([1.0, 0.0, 0.0])))
        y_ = np.cross(z_, x_)
        CM = np.eye(4)
        CM[:3, 0], CM[:3, 1], CM[:3, 2], CM[:3, 3] = x_, y_, z_, (a_ + b_) * 0.5
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=r1_, radius2=r2_, depth=max(boy, 1e-4),
                              matrix=_mat4(Matrix, CM))
        me = bpy.data.meshes.new(onek + "_" + cad_)
        bm.to_mesh(me)
        bm.free()
        bitir(me, cm_, onek + "_%s%d" % (cad_, i))
    return nesneler
