"""Toon "pass" yontemi: ORIJINAL malzemelerle TEK Cycles cizimi + render pass'leri -> toon birlesiminin RENK ve ISIK girdileri.

Kullanan betikler: ana_menu_garaj.py (kayitlar_sahne.py ve ayarlar_sahne.py onun toon_ciz'ini kullanir), kurulum_sahne.py,
odul_duvari.py, rozet_kutusu.py. Bu dosya kendi basina hicbir sey cizmez; betikler toon kipinde (ve cfg toon_yontem "pass"
iken: varsayilan) bunu AYRI bir ad alaninda calistirir (exec; adlar tg_ on ekli) ve tg_ciz / tg_renk_isik'i cagirir.
Orijinal (toon olmayan) kiplerde bu dosya hic yuklenmez.

NEDEN (14.12, "detaylar cok gitmis"): eski toon yolu malzemeleri duz emisyonlu RENK malzemeleriyle degistirip desenleri
nicemliyor / gurultuyu duzluyordu; kagit yazilari, etiketler, ahsap damari, kumas, kir, cizik, normal map kabartilari ve kucuk
nesnelerin golgeleri orada oluyordu. Yeni yol malzemelere HIC dokunmaz:
  1) Sahne orijinal malzemelerle, betigin kendi ciz'i ile (ayni ornek sayisi, ayni denoiser) BIR kez cizilir; cikti cok katmanli
     EXR (View Layer pass'leri: Combined, Diffuse Color / Direct / Indirect, Glossy Color / Direct / Indirect, Transmission Color /
     Direct / Indirect, Emission, Environment, AO, Normal). Eski iki cizimden (RENK + ISIK) kisa: tek cizim.
  2) EXR burada saf numpy ile okunur (tg_exr_oku: NONE / ZIP / ZIPS sikistirma, half / float). Blender'in resim API'si cok
     katmanli EXR'nin pass'lerini Python'a vermiyor; compositor dugum API'si 4.x -> 5.x degisti (scene.node_tree yok). Bu yol
     ikisine de bagli degil.
  3) tg_renk_isik pass'lerden eski yolun IKI dosyasini (toon_renk.png ve toon_isik.png; ayni anlam, ayni bicim) uretir; betiklerin
     kademe birlesimi (esikler, varyant paletleri, gece tonlari, rehberli suzgec, yamalarin tabanin cevresinde birlesmesi,
     sirket katmanlari) HIC degismeden calisir:
       RENK = DiffCol (butun dokular, yazilar, etiketler, kir, damar AYNEN; goruntu degeri), hafif doygunluk (toon_pass_doygunluk)
              x AYRINTI (isigin yuksek frekansli bileseni: kabarti, temas golgesi, kucuk nesne golgesi; toon_ayrinti_isik)
              + kademeli parlama (Glossy; toon_parlak) ; isik yayanlarda / camda kendi renkleri, gokte kendi rengi.
       ISIK = beyaz (toon_beyaz) x Isik x AO (temas golgesi; tavanda yok) x pozlama, goruntu degeri. Isik yayanlar macenta
              (eski isaret: birlesim onlara kademe uygulamaz), gok kendi parlakliginda.
     Birlesim: SONUC = RENK x T(ISIK) (T: dusuk frekansa indirilmis isigin 3-4 sert kademesi, lavanta-lacivert golge tonlari,
     isigin rengi korunur). Ayrinti RENK'in icinde oldugu icin kademelemeden SONRA da kalir.
  Isik (L) nasil bulunur (toon_pass_isik_kaynak):
     "ham"     : L = DiffDir + DiffInd (pass'ler denoise EDILMEZ: az ornekte kumlu).
     "goruntu" : L = (Combined - Emisyon - Gok - Gecirgenlik - Parlama) / DiffCol, DiffCol > 0.02 olan yerlerde. Combined
                 denoise edilmistir: isik denoise'lu sonuctan turetilir, temiz (OIDN albedo rehberli: doku sinirlari korunur).
     "karma"   : (VARSAYILAN) "goruntu", ama yalniz yaygin (diffuse) isigin baskin oldugu piksellerde; parlak / metal / cam
                 piksellerde (orada bolme kararsiz) "ham". En saglami bu.
  Metal (DiffCol ~ 0, Glossy Color yuksek): albedo olarak Glossy Color, isik olarak yansima kullanilir (toon_metal).
Satirlar alttan yukari (Blender piksel sirasi; betiklerin _oku'su gibi). Hicbir fonksiyon betiklerin globallerine dayanmaz.
"""
import os
import struct
import zlib

TG_PARLAKLIK = (0.2126, 0.7152, 0.0722)

# cfg anahtarlari (betigin AYAR'inda / cfg.json'da yoksa bunlar). Betikler toon_yontem'i ve baslicalarini kendi toon
# sozluklerine de yazar (belge olsun diye); burada hepsinin varsayilani var.
TG_VARSAYILAN = dict(
    toon_yontem="pass",                 # "pass" (varsayilan): orijinal malzemeler + render pass'leri | "eski": RENK / ISIK iki cizim
    toon_pass_isik_kaynak="karma",      # isik nereden: "karma" | "goruntu" (denoise'lu Combined / DiffCol) | "ham" (DiffDir + DiffInd)
    toon_pass_doygunluk=1.15,           # DiffCol'un toplam doygunluk carpani (sahnenin toon_doygunluk'u buna gore olceklenir)
    toon_ayrinti_isik=0.5,              # isigin yuksek frekansli bileseninin (L / dusuk frekansli L) kademeli sonuca geri eklenen payi (0-1)
    toon_ayrinti_yaricap=6.0,           # ... dusuk frekans suzgecinin yaricapi (piksel, 1920 genislikte): bundan kucuk ayrinti geri gelir
    toon_ayrinti_kenar=0.06,            # ... kenar esigi (goruntu degeri): bundan buyuk sicrama (buyuk golge kenari) kademede kalir, eklenmez
    toon_ayrinti_olu=0.012,             # ... bundan kucuk oynama (kalan gurultu) eklenmez
    toon_ayrinti_sinir=(0.45, 1.5),     # ... carpanin alt / ust siniri
    toon_parlak=0.6,                    # kademeli parlama (Glossy) payi (0 = yok)
    toon_parlak_esik=(0.10, 0.35),      # ... parlamanin iki kademesinin esigi (pozlanmis dogrusal parlaklik)
    toon_parlak_kademe=(0.16, 0.42),    # ... kademelerin eklenen parlakligi (goruntu degeri)
    toon_metal=(0.22, 0.42),            # Glossy Color parlakligi bu araliktaysa (ve DiffCol kucukse) metal: albedo = Glossy Color
    toon_renk_sade=0.0,                 # istege bagli hafif renk sadelestirme (0 = KAPALI; 0.3 civari: ince gurultu duzlenir, yazi kalir)
    toon_isik_yayan_esik=(0.40, 0.70),  # pikselin isiginin bu orani emisyon / gecirgenlikse "isik yayan" (kademe uygulanmaz)
    toon_exr_codec="ZIP",               # ara EXR'nin sikistirmasi: "ZIP" | "ZIPS" | "NONE" (bu okuyucu yalniz bunlari bilir)
    toon_exr_derinlik="16",             # "16" (half) | "32" (float)
    toon_exr_sakla=False,               # ara EXR silinmesin (hata ayiklama)
)

# acilacak View Layer pass'leri (ozellik adi). Olmayan ozellik (surum farki) log'a yazilir, atlanir.
TG_GECIS_ADLARI = (
    "use_pass_combined", "use_pass_diffuse_color", "use_pass_diffuse_direct", "use_pass_diffuse_indirect",
    "use_pass_glossy_color", "use_pass_glossy_direct", "use_pass_glossy_indirect",
    "use_pass_transmission_color", "use_pass_transmission_direct", "use_pass_transmission_indirect",
    "use_pass_emit", "use_pass_environment", "use_pass_ambient_occlusion", "use_pass_normal",
)
# EXR'deki pass adlari (Cycles) -> bizim adlarimiz ayni; kanal sirasi
TG_KANAL_SIRA = {"Normal": ("X", "Y", "Z"), "Vector": ("X", "Y", "Z", "W")}
_TG_SATIR = {0: 1, 2: 1, 3: 16}          # EXR sikistirma kodu -> blok basina satir (NONE, ZIPS, ZIP)


def tg_ayar(ayar_sozluk):
    """Betigin AYAR'indan okuyan getter: ayar(ad) -> AYAR[ad] (yoksa TG_VARSAYILAN[ad])."""
    def al(ad):
        v = ayar_sozluk.get(ad) if hasattr(ayar_sozluk, 'get') else None
        return TG_VARSAYILAN.get(ad) if v is None else v
    return al


def tg_etkin(ayar_sozluk):
    """cfg toon_yontem 'pass' mi (varsayilan evet)."""
    return str(tg_ayar(ayar_sozluk)('toon_yontem')).strip().lower() != "eski"


# ------------------------------------------------------------------ EXR okuyucu (saf numpy + zlib)
def _tg_zip_ac(veri, beklenen, np):
    """OpenEXR ZIP / ZIPS blogu: zlib -> ongorucu geri (t[i] = t[i-1] + t[i] - 128) -> bayt ayirmasi geri (ilk yari cift,
    ikinci yari tek baytlar)."""
    t = np.frombuffer(zlib.decompress(veri), dtype=np.uint8)
    if t.size != beklenen:
        raise ValueError("EXR ZIP blogu beklenen boyda degil (%d != %d)" % (t.size, beklenen))
    u = np.empty(t.size, dtype=np.int64)
    u[0] = t[0]
    if t.size > 1:
        u[1:] = t[1:].astype(np.int64) - 128
    u = (np.cumsum(u) & 255).astype(np.uint8)
    yari = (t.size + 1) // 2
    cik = np.empty(t.size, dtype=np.uint8)
    cik[0::2] = u[:yari]
    cik[1::2] = u[yari:]
    return cik


def tg_exr_oku(yol):
    """Tek parcali, satirli (scanline) EXR -> {pass adi: (h, w, k) float32}, satirlar ALTTAN YUKARI. Cok katmanli kanal adlari
    "<katman>.<pass>.<kanal>" (Blender: "ViewLayer.DiffCol.R"); katmansiz "R" / "G" / "B" / "A" -> "Combined". Birden cok
    katman varsa pass'i en cok olan (DiffCol'u olan) alinir."""
    import numpy as np
    with open(yol, "rb") as fh:
        veri = fh.read()
    if veri[:4] != b"\x76\x2f\x31\x01":
        raise ValueError("EXR degil: %s" % yol)
    surum = struct.unpack_from("<I", veri, 4)[0]
    if surum & 0x200 or surum & 0x800 or surum & 0x1000:
        raise ValueError("EXR dosyasi karo / derin / cok parcali (desteklenmiyor): bayrak %#x" % surum)
    p = 8
    oz = {}
    while True:
        e = veri.index(b"\0", p)
        ad = veri[p:e].decode("latin-1")
        p = e + 1
        if not ad:
            break
        e = veri.index(b"\0", p)
        tur = veri[p:e].decode("latin-1")
        p = e + 1
        n = struct.unpack_from("<i", veri, p)[0]
        p += 4
        oz[ad] = (tur, veri[p:p + n])
        p += n
    kanallar = []
    b = oz["channels"][1]
    q = 0
    while True:
        e = b.index(b"\0", q)
        ad = b[q:e].decode("latin-1")
        q = e + 1
        if not ad:
            break
        pt = struct.unpack_from("<i", b, q)[0]
        q += 8                          # pixel_type + pLinear (1) + ayrilmis (3)
        xs, ys = struct.unpack_from("<ii", b, q)
        q += 8
        if xs != 1 or ys != 1:
            raise ValueError("EXR kanali alt ornekli (desteklenmiyor): %s" % ad)
        kanallar.append((ad, pt))
    sik = oz["compression"][1][0]
    if sik not in _TG_SATIR:
        raise ValueError("EXR sikistirmasi desteklenmiyor (kod %d; cfg toon_exr_codec ZIP / ZIPS / NONE olmali)" % sik)
    x0, y0, x1, y1 = struct.unpack("<iiii", oz["dataWindow"][1][:16])
    w, h = x1 - x0 + 1, y1 - y0 + 1
    satir = _TG_SATIR[sik]
    nblok = (h + satir - 1) // satir
    ofs = struct.unpack_from("<%dQ" % nblok, veri, p)
    boy = [4 if pt in (0, 2) else 2 for _ad, pt in kanallar]
    tip = {0: "<u4", 1: "<f2", 2: "<f4"}
    satir_bayt = w * sum(boy)
    ham = {ad: np.zeros((h, w), dtype=np.float32) for ad, _pt in kanallar}
    for o in ofs:
        yb, n = struct.unpack_from("<ii", veri, o)
        blok = veri[o + 8:o + 8 + n]
        sn = min(satir, y1 - yb + 1)
        beklenen = satir_bayt * sn
        if sik == 0 or n == beklenen:
            a = np.frombuffer(blok, dtype=np.uint8)
        else:
            a = _tg_zip_ac(blok, beklenen, np)
        a = a[:beklenen].reshape(sn, satir_bayt)
        k = 0
        for (ad, pt), bb in zip(kanallar, boy):
            parca = np.ascontiguousarray(a[:, k:k + w * bb]).view(tip[pt]).reshape(sn, w)
            ham[ad][yb - y0:yb - y0 + sn] = parca.astype(np.float32)
            k += w * bb
    # pass'lere grupla (katman adi atilir)
    gruplar = {}
    for ad in ham:
        par = ad.split(".")
        if len(par) >= 3:
            katman, ps, kn = ".".join(par[:-2]), par[-2], par[-1]
        elif len(par) == 2:
            katman, ps, kn = "", par[0], par[1]
        else:
            katman, ps, kn = "", "Combined", par[0]
        gruplar.setdefault(katman, {}).setdefault(ps, {})[kn] = ham[ad]
    if not gruplar:
        raise ValueError("EXR'de kanal yok")
    # en cok pass'i olan katman (DiffCol'u olan once): "Composite" gibi yalniz Combined tasiyan katmanlar secilmez
    sec = sorted(gruplar, key=lambda k: (0 if "DiffCol" in gruplar[k] else 1, -len(gruplar[k]), k))[0]
    cik = {}
    for ps, kn in gruplar[sec].items():
        sira = TG_KANAL_SIRA.get(ps)
        if sira is None or not all(s in kn for s in sira):
            sira = [s for s in ("R", "G", "B", "A") if s in kn] + sorted(s for s in kn if s not in ("R", "G", "B", "A"))
        cik[ps] = np.stack([kn[s] for s in sira], axis=2)[::-1].copy()      # alttan yukari
        for s_ in list(kn):
            kn[s_] = None                                                    # bellek: kanallar birer birer birakilir
    ham.clear()
    return cik


# ------------------------------------------------------------------ Blender tarafi
def _tg_dene(nesne, ad, deger, eski, anahtar, log):
    try:
        eski[anahtar] = getattr(nesne, ad)
        setattr(nesne, ad, deger)
        return True
    except Exception as e:
        log("toon pass: ayarlanamadi:", ad, e)
        return False


def tg_ac(sc, ao_mesafe, ayar, log=print):
    """Pass'leri ve cok katmanli EXR ciktisini acar; eski degerleri dondurur (tg_kapat). Blender 4.x: file_format
    'OPEN_EXR_MULTILAYER'; 5.x: media_type 'MULTI_LAYER_IMAGE' + 'OPEN_EXR' (hangisi tutarsa)."""
    eski = {}
    vl = sc.view_layers[0]
    for ad in TG_GECIS_ADLARI:
        _tg_dene(vl, ad, True, eski, ("vl", ad), log)
    im = sc.render.image_settings
    if hasattr(im, "media_type"):
        _tg_dene(im, "media_type", 'MULTI_LAYER_IMAGE', eski, ("im", "media_type"), log)
    try:
        eski[("im", "file_format")] = im.file_format
    except Exception:
        pass
    tamam = False
    for ff in ('OPEN_EXR_MULTILAYER', 'OPEN_EXR'):
        try:
            im.file_format = ff
            tamam = True
            break
        except Exception:
            pass
    if not tamam:
        raise RuntimeError("toon pass: EXR cikti bicimi ayarlanamadi")
    _tg_dene(im, "color_mode", 'RGBA', eski, ("im", "color_mode"), log)
    _tg_dene(im, "color_depth", str(ayar('toon_exr_derinlik')), eski, ("im", "color_depth"), log)
    _tg_dene(im, "exr_codec", str(ayar('toon_exr_codec')), eski, ("im", "exr_codec"), log)
    try:
        _tg_dene(im, "use_preview", False, eski, ("im", "use_preview"), lambda *a: None)
    except Exception:
        pass
    w = getattr(sc, "world", None)
    if w is not None and ao_mesafe is not None:
        try:
            _tg_dene(w.light_settings, "distance", float(ao_mesafe), eski, ("ls", "distance"), log)
        except Exception:
            pass
    return eski


def tg_kapat(sc, eski, log=print):
    """tg_ac'in degistirdiklerini geri yazar (once bicim, sonra derinlik / renk kipi: PNG'ye gecerli degerler)."""
    vl = sc.view_layers[0]
    im = sc.render.image_settings
    sira = [("im", "media_type"), ("im", "file_format"), ("im", "color_mode"), ("im", "color_depth"), ("im", "exr_codec"),
            ("im", "use_preview")]
    for k in sira:
        if k in eski:
            try:
                setattr(im, k[1], eski[k])
            except Exception as e:
                log("toon pass: geri yazilamadi:", k[1], e)
    for k, v in eski.items():
        try:
            if k[0] == "vl":
                setattr(vl, k[1], v)
            elif k[0] == "ls" and sc.world is not None:
                setattr(sc.world.light_settings, k[1], v)
        except Exception as e:
            log("toon pass: geri yazilamadi:", k[1], e)


def tg_ciz(sc, ciz, y_exr, ao_mesafe, ayar, log=print):
    """ciz(yol) betigin kendi cizimi (cozunurluk, kirpma, ornek sayisi onun): pass'ler acik, cikti cok katmanli EXR.
    -> tg_exr_oku sonucu. Ara EXR okunduktan sonra silinir (toon_exr_sakla)."""
    eski = tg_ac(sc, ao_mesafe, ayar, log)
    try:
        if os.path.exists(y_exr):
            os.remove(y_exr)
        ciz(y_exr)
    finally:
        tg_kapat(sc, eski, log)
    yol = y_exr
    if not os.path.exists(yol):
        # surume gore uzanti eklenmis / degismis olabilir
        kok = os.path.splitext(y_exr)[0]
        for aday in (kok + ".exr", y_exr + ".exr"):
            if os.path.exists(aday):
                yol = aday
                break
    g = tg_exr_oku(yol)
    if "Combined" not in g or "DiffCol" not in g:
        raise RuntimeError("toon pass: EXR'de Combined / DiffCol yok (pass'ler: %s)" % sorted(g))
    eksik = [p for p in ("DiffDir", "DiffInd", "GlossCol", "GlossDir", "GlossInd", "Emit", "Env", "AO", "Normal") if p not in g]
    if eksik:
        log("toon pass: EXR'de olmayan pass'ler (sifir sayildi):", eksik)
    if not ayar('toon_exr_sakla'):
        try:
            os.remove(yol)
        except Exception:
            pass
    return g


# ------------------------------------------------------------------ numpy birlesimi
def tg_srgb(x, np):
    """Dogrusal -> goruntu degeri (sRGB; Blender 'Standard' gorunum donusumu), 0-1'e kirpilir."""
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1.0 / 2.4) - 0.055).astype(np.float32)


def tg_dogrusal(x, np):
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.04045, x / 12.92, np.power((x + 0.055) / 1.055, 2.4)).astype(np.float32)


def _tg_lum(a, np):
    return a[..., 0] * TG_PARLAKLIK[0] + a[..., 1] * TG_PARLAKLIK[1] + a[..., 2] * TG_PARLAKLIK[2]


def _tg_ss(a, b, x, np):
    t = np.clip((x - a) / max(1e-6, b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def tg_kutu(a, r, np):
    """Kutu ortalamasi (2r+1 kare; kenar tekrarlanir), iki eksende ayri."""
    if r < 1:
        return a
    a = a.astype(np.float64)
    for eksen in (0, 1):
        dolgu = [(0, 0)] * a.ndim
        dolgu[eksen] = (r + 1, r)
        c = np.cumsum(np.pad(a, dolgu, mode='edge'), axis=eksen)
        n = a.shape[eksen]
        a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=eksen) - np.take(c, np.arange(0, n), axis=eksen)) / (2 * r + 1)
    return a.astype(np.float32)


def tg_rehberli(p, r, eps, np):
    """Kendi kendine rehberli suzgec (He 2010): degisimi eps'ten kucuk yerler duzlenir, buyuk sicramalar kalir."""
    m = tg_kutu(p, r, np)
    v = np.maximum(tg_kutu(p * p, r, np) - m * m, 0.0)
    a = v / (v + eps)
    b = m - a * m
    return tg_kutu(a, r, np) * p + tg_kutu(b, r, np)


def tg_renk_isik(g, ayar, poz, px_x, doy_carpan=1.0, ao_tavan=1.0, log=print):
    """Pass'ler (tg_exr_oku) -> (renk, isik, bilgi). renk / isik: (h, w, 4) goruntu degerleri, duz (straight) alfa = Combined'in
    alfasi (opak cizimde 1); eski yolun toon_renk.png / toon_isik.png'siyle ayni anlam. poz: isik ciziminin pozlamasi (durak;
    eski ISIK ciziminin view_settings.exposure'u). px_x: olcek (1920 genislik = 1). doy_carpan: DiffCol'un doygunlugu once bununla
    olceklenir (birlesim sonra kendi toon_doygunluk'unu uygular: toplam = toon_pass_doygunluk). ao_tavan: asagi bakan yuzlerde
    AO payi (0 = yok). bilgi: tani icin ortalamalar."""
    import numpy as np
    C = g["Combined"].astype(np.float32)
    h, w = C.shape[0], C.shape[1]
    sifir = np.zeros((h, w, 3), dtype=np.float32)

    def p3(ad):
        a = g.get(ad)
        if a is None or a.shape[0] != h or a.shape[1] != w:
            return sifir
        a = a.astype(np.float32)
        if a.shape[2] >= 3:
            return a[:, :, :3]
        return np.repeat(a[:, :, :1], 3, axis=2)
    al = np.clip(C[:, :, 3], 0.0, 1.0) if C.shape[2] >= 4 else np.ones((h, w), dtype=np.float32)
    var = al > 1e-4
    ia = np.where(var, 1.0 / np.maximum(al, 1e-4), 0.0).astype(np.float32)[:, :, None]
    Cc = C[:, :, :3]
    Dc, Dd, Di = p3("DiffCol"), p3("DiffDir"), p3("DiffInd")
    Gc, Gd, Gi = p3("GlossCol"), p3("GlossDir"), p3("GlossInd")
    Tc, Td, Ti = p3("TransCol"), p3("TransDir"), p3("TransInd")
    Em, Ev = p3("Emit"), p3("Env")
    # saydam filmde gok Combined'a girmez ama Env pass'inde kalir (kenar piksellerinde): yalniz tam opak piksellerde say
    Ev = Ev * (al > 0.999)[:, :, None]
    # metal: DiffCol ~ 0 ve Glossy Color yuksek -> albedo Glossy Color, isik yansima
    m0, m1 = [float(x) for x in ayar('toon_metal')]
    wm = (_tg_ss(m0, m1, _tg_lum(Gc * ia, np), np) * (1.0 - _tg_ss(0.04, 0.12, _tg_lum(Dc * ia, np), np)))[:, :, None]
    A = Dc + wm * Gc                                     # premultiplied albedo
    Ld, Lg = Dd + Di, Gd + Gi
    Ab = np.maximum(A, 1e-5)
    Lraw = np.where(A > 1e-5, (Dc * Ld + wm * Gc * Lg) / Ab, Ld)
    Gek = (1.0 - wm) * Gc * Lg                           # eklenecek parlama (premultiplied)
    Tr = Tc * (Ti + Td)
    kaynak = str(ayar('toon_pass_isik_kaynak')).strip().lower()
    L = Lraw
    wv = None
    if kaynak in ("goruntu", "karma"):
        Limg = np.maximum(Cc - Em - Ev - Tr - Gek, 0.0) / Ab
        wv = _tg_ss(0.02, 0.06, _tg_lum(A * ia, np), np)
        if kaynak == "karma":
            dif = _tg_lum(A * Lraw, np)
            top = dif + _tg_lum(Gek, np) + _tg_lum(Tr, np) + _tg_lum(Em, np) + _tg_lum(Ev, np)
            wv = wv * _tg_ss(0.55, 0.80, dif / np.maximum(top, 1e-6), np)
        L = Lraw + (Limg - Lraw) * wv[:, :, None]
    # temas golgesi (AO pass'i; eski ISIK cizimindeki AO dugumunun karsiligi), asagi bakan yuzlerde (tavan) yok
    gao = float(ayar('toon_ao') or 0.0)
    if gao > 1e-4 and "AO" in g:
        ao = g["AO"][:, :, 0].astype(np.float32) * ia[:, :, 0]
        fa = 1.0 - gao * (1.0 - np.clip((ao - 0.35) / 0.60, 0.0, 1.0))
        if "Normal" in g and float(ao_tavan) < 0.999:
            nz = g["Normal"][:, :, 2].astype(np.float32) * ia[:, :, 0]
            asagi = np.clip((-nz - 0.3) / 0.3, 0.0, 1.0)
            fa = 1.0 - (1.0 - fa) * (1.0 - asagi * (1.0 - float(ao_tavan)))
        L = L * fa[:, :, None]
    k = float(2.0 ** float(poz))
    beyaz = float(ayar('toon_beyaz') or 0.6)
    isik = tg_srgb(L * (beyaz * k), np)
    # isik yayanlar (emisyon, cam) ve gok
    As = A * ia
    Es, Vs, Ts = Em * ia, Ev * ia, Tr * ia
    ltop = np.maximum(_tg_lum(Cc * ia, np), 1e-6)
    e0, e1 = [float(x) for x in ayar('toon_isik_yayan_esik')]
    me = _tg_ss(e0, e1, _tg_lum(Es + Ts, np) / ltop, np) * (ltop > 1e-4)
    mv = _tg_ss(e0, e1, _tg_lum(Vs, np) / ltop, np) * (ltop > 1e-4)
    renk = tg_srgb(As, np)
    if abs(float(doy_carpan) - 1.0) > 1e-4:
        gri = renk.mean(axis=2, keepdims=True)
        renk = gri + (renk - gri) * float(doy_carpan)
    sade = float(ayar('toon_renk_sade') or 0.0)
    if sade > 1e-4:
        rs = max(1, int(round(2.0 * px_x / 1920.0)))
        duz = np.stack([tg_rehberli(renk[:, :, c], rs, 0.02 ** 2, np) for c in range(3)], axis=2)
        renk = renk + (duz - renk) * sade
    # AYRINTI: isigin kucuk olcekli bileseni (kabarti, temas golgesi, kucuk nesne golgesi) RENK'e carpan olarak
    ka = float(ayar('toon_ayrinti_isik') or 0.0)
    mod = None
    if ka > 1e-4:
        ld = _tg_lum(isik, np)
        r = max(1, int(round(float(ayar('toon_ayrinti_yaricap')) * px_x / 1920.0)))
        dusuk = tg_rehberli(ld, r, float(ayar('toon_ayrinti_kenar')) ** 2, np)
        d = (ld + 0.02) / (dusuk + 0.02) - 1.0
        olu = float(ayar('toon_ayrinti_olu'))
        d = np.sign(d) * np.maximum(np.abs(d) - olu, 0.0)
        s0, s1 = [float(x) for x in ayar('toon_ayrinti_sinir')]
        mod = np.clip(1.0 + ka * d, s0, s1)
        mod = 1.0 + (mod - 1.0) * (1.0 - np.maximum(me, mv))
        renk = renk * mod[:, :, None]
    # kademeli parlama (Glossy): iki sert kademe, rengi yansimanin rengi
    kg = float(ayar('toon_parlak') or 0.0)
    if kg > 1e-4:
        Gs = Gek * ia * k
        gl = _tg_lum(Gs, np)
        t1, t2 = [float(x) for x in ayar('toon_parlak_esik')]
        c1, c2 = [float(x) for x in ayar('toon_parlak_kademe')]
        q = c1 * _tg_ss(t1 * 0.92, t1 * 1.08, gl, np) + (c2 - c1) * _tg_ss(t2 * 0.92, t2 * 1.08, gl, np)
        kro = np.where((gl > 1e-4)[:, :, None], np.clip(Gs / np.maximum(gl, 1e-4)[:, :, None], 0.6, 1.4), 1.0)
        ek = np.clip(kg * q[:, :, None] * kro, 0.0, 1.0) * (1.0 - me)[:, :, None]
        renk = 1.0 - (1.0 - np.clip(renk, 0.0, 1.0)) * (1.0 - ek)
    renk = np.clip(renk, 0.0, 1.0)

    def normal(c):
        mx = np.maximum(c.max(axis=2, keepdims=True), 1.0)
        return tg_srgb(c / mx, np)
    # gok: eski RENK ciziminde gok kendi renginde (guc 1), ISIK'ta kendi parlakliginda: aynisi
    mv3, me3 = mv[:, :, None], me[:, :, None]
    renk = renk * (1.0 - mv3) + normal(Vs) * mv3
    isik = isik * (1.0 - mv3) + tg_srgb(Vs * k, np) * mv3
    # isik yayan / cam: kendi renkleri (ekran resmi dahil; eski RENK cizimi gibi pozlamasiz, en parlak kanal en cok 1), isikta
    # macenta isaret
    renk = renk * (1.0 - me3) + normal(Es + Ts) * me3
    mac = np.array([1.0, 0.0, 1.0], dtype=np.float32)
    isik = isik * (1.0 - me3) + mac * me3
    rk = np.zeros((h, w, 4), dtype=np.float32)
    ik = np.zeros((h, w, 4), dtype=np.float32)
    v3 = var[:, :, None]
    rk[:, :, :3] = np.where(v3, np.clip(renk, 0.0, 1.0), 0.0)
    ik[:, :, :3] = np.where(v3, np.clip(isik, 0.0, 1.0), 0.0)
    rk[:, :, 3] = al
    ik[:, :, 3] = al
    bilgi = dict(isik_yayan=float(me.mean()), gok=float(mv.mean()), metal=float(wm.mean()),
                 goruntu_payi=float(wv.mean()) if wv is not None else 0.0,
                 ayrinti=float(np.abs(mod - 1.0).mean()) if mod is not None else 0.0)
    return rk, ik, bilgi
