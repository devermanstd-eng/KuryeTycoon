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
  2) EXR burada saf numpy ile okunur (tg_exr_oku: tek parcali (4.x) ve cok parcali (5.x: her pass ayri parca, uzun pass adlari
     "Diffuse Color" -> "DiffCol"); NONE / RLE / ZIPS / ZIP sikistirma (ara EXR'nin codec'i ZIP'e zorlanir; PIZ okunmaz), half /
     float). 14.12: gercek Blender 5.3.1 ciktisiyla (cok parcali, ZIP, half, 15 parca) dogrulandi. Blender'in resim API'si cok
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
    toon_goruntu_albedo=(0.04, 0.10),   # isik goruntuden yalniz albedo parlakligi (dogrusal) bunun ustundeyse; altinda temizlenmis ham isik
                                        # (koyu ahsap / lastik: bolme hatayi buyutur; 14.12 oncesi 0.02-0.06)
    toon_ham_temizle=6.0,               # ham isigin (DiffDir + DiffInd) normal rehberli temizlik yaricapi (piksel, 1920 genislikte; 0 = yok)
    toon_ham_temizle_sigma=0.03,        # ... normal benzerligi olcegi (1 - n.n0; kucuk = yuz yonu kenarinda keskin)
    toon_parlak=0.6,                    # kademeli parlama (Glossy) payi (0 = yok)
    toon_parlak_esik=(0.10, 0.35),      # ... parlamanin iki kademesinin esigi (pozlanmis dogrusal parlaklik)
    toon_parlak_kademe=(0.16, 0.42),    # ... kademelerin eklenen parlakligi (goruntu degeri)
    toon_metal=(0.22, 0.42),            # Glossy Color parlakligi bu araliktaysa (ve DiffCol kucukse) metal: albedo = Glossy Color
    toon_metal_yaygin=(0.004, 0.015),   # ... VE DiffCol parlakligi bunun altindaysa (gercek metalde yaygin renk 0; 14.12 oncesi 0.04-0.12:
                                        # vernikli koyu ahsap metal sayiliyordu)
    toon_koyu_kaldir=0.22,              # koyu renklerin acilma ussu (0 = yok): parlaklik l < toon_koyu_esik ise renk x (l / esik)^-bu
    toon_koyu_esik=0.40,                # ... (goruntu degeri); carpan en cok 1 + 2 x toon_koyu_kaldir
    toon_renk_sade=0.0,                 # istege bagli hafif renk sadelestirme (0 = KAPALI; 0.3 civari: ince gurultu duzlenir, yazi kalir)
    toon_isik_yayan_esik=(0.40, 0.70),  # pikselin isiginin bu orani emisyon / gecirgenlikse "isik yayan" (kademe uygulanmaz)
    toon_exr_codec="ZIP",               # ara EXR'nin sikistirmasi: "ZIP" | "ZIPS" | "RLE" | "NONE" (bu okuyucu yalniz bunlari bilir; PIZ DEGIL)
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
# EXR sikistirma kodu -> blok basina satir (NONE, RLE, ZIPS, ZIP). PIZ (4) / PXR24 / B44 / DWA okunmaz: ara EXR'nin codec'i
# tg_ac'te ZIP'e zorlanir (toon_exr_codec).
_TG_SATIR = {0: 1, 1: 1, 2: 1, 3: 16}
_TG_SIK_AD = {0: "NONE", 1: "RLE", 2: "ZIPS", 3: "ZIP", 4: "PIZ", 5: "PXR24", 6: "B44", 7: "B44A", 8: "DWAA", 9: "DWAB"}
# Blender 5.x cok parcali EXR'de pass'lerin UZUN adlari ("Diffuse Color") -> kisa adlar (4.x / Cycles: "DiffCol")
TG_PASS_AD = {
    "Image": "Combined", "Combined": "Combined",
    "Diffuse Color": "DiffCol", "Diffuse Direct": "DiffDir", "Diffuse Indirect": "DiffInd",
    "Glossy Color": "GlossCol", "Glossy Direct": "GlossDir", "Glossy Indirect": "GlossInd",
    "Transmission Color": "TransCol", "Transmission Direct": "TransDir", "Transmission Indirect": "TransInd",
    "Emission": "Emit", "Environment": "Env", "Ambient Occlusion": "AO", "Noisy Image": "Noisy",
    "Shadow Catcher": "Shadow Catcher", "Mist": "Mist", "Depth": "Depth",
}
# okunmayan (bellek) pass'ler: denoiser'in gurultulu kopyasi ve denoise verileri
TG_PASS_ATLA = ("Noisy", "Denoising", "Noisy Image")


def _tg_zip_ac(veri, beklenen, np):
    """OpenEXR ZIP / ZIPS blogu: zlib -> ongorucu geri (t[i] = t[i-1] + t[i] - 128) -> bayt ayirmasi geri (ilk yari cift,
    ikinci yari tek baytlar)."""
    t = np.frombuffer(zlib.decompress(veri), dtype=np.uint8)
    if t.size != beklenen:
        raise ValueError("EXR ZIP blogu beklenen boyda degil (%d != %d)" % (t.size, beklenen))
    return _tg_ongoru_geri(t, np)


def _tg_ongoru_geri(t, np):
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


def _tg_rle_ac(veri, beklenen, np):
    """OpenEXR RLE blogu: (n < 0: -n ham bayt) / (n >= 0: sonraki bayt n + 1 kez), sonra ZIP'teki ongoru + ayirma."""
    cik = bytearray()
    i, n = 0, len(veri)
    while i < n:
        c = struct.unpack_from("b", veri, i)[0]
        i += 1
        if c < 0:
            cik += veri[i:i - c]
            i -= c
        else:
            cik += veri[i:i + 1] * (c + 1)
            i += 1
    t = np.frombuffer(bytes(cik), dtype=np.uint8)
    if t.size != beklenen:
        raise ValueError("EXR RLE blogu beklenen boyda degil (%d != %d)" % (t.size, beklenen))
    return _tg_ongoru_geri(t, np)


def _tg_baslik_oku(veri, p):
    """Bir EXR basligi (oznitelik listesi, bos adla biter) -> (sozluk ad -> (tur, bayt), yeni konum)."""
    oz = {}
    while True:
        e = veri.index(b"\0", p)
        ad = veri[p:e].decode("latin-1")
        p = e + 1
        if not ad:
            return oz, p
        e = veri.index(b"\0", p)
        tur = veri[p:e].decode("latin-1")
        p = e + 1
        n = struct.unpack_from("<i", veri, p)[0]
        p += 4
        oz[ad] = (tur, veri[p:p + n])
        p += n


def _tg_kanallar(b):
    kanallar = []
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
    return kanallar


def _tg_pass_ayir(ad, parca_adi=""):
    """Kanal adi -> (katman, pass (kisa ad), kanal). "ViewLayer.Diffuse Color.R" -> ("ViewLayer", "DiffCol", "R");
    "ViewLayer.DiffCol.R" -> ayni; katmansiz "R" -> ("", "Combined", "R"). Cok parcali dosyada noktasiz kanal adi parca adiyla
    tamamlanir."""
    if "." not in ad and parca_adi:
        ad = parca_adi + "." + ad
    par = ad.split(".")
    if len(par) >= 3:
        katman, ps, kn = ".".join(par[:-2]), par[-2], par[-1]
    elif len(par) == 2:
        katman, ps, kn = "", par[0], par[1]
    else:
        katman, ps, kn = "", "Combined", par[0]
    return katman, TG_PASS_AD.get(ps, ps), kn


def tg_exr_bilgi(yol):
    """Tani: EXR'nin parcalari -> [(parca adi, tur, sikistirma adi, (w, h), [kanal adlari])] (piksel okunmaz)."""
    with open(yol, "rb") as fh:
        veri = fh.read(1 << 20)
    surum = struct.unpack_from("<I", veri, 4)[0]
    p, cik = 8, []
    while True:
        oz, p = _tg_baslik_oku(veri, p)
        if not oz:
            break
        x0, y0, x1, y1 = struct.unpack("<iiii", oz["dataWindow"][1][:16])
        sik = oz["compression"][1][0]
        cik.append((oz.get("name", ("", b""))[1].rstrip(b"\0").decode("latin-1"),
                    oz.get("type", ("", b"scanlineimage"))[1].rstrip(b"\0").decode("latin-1"),
                    _TG_SIK_AD.get(sik, str(sik)), (x1 - x0 + 1, y1 - y0 + 1), [a for a, _ in _tg_kanallar(oz["channels"][1])]))
        if not (surum & 0x1000):
            break
    return cik


def tg_exr_oku(yol, atla=TG_PASS_ATLA):
    """Satirli (scanline) EXR -> {pass adi: (h, w, k) float32}, satirlar ALTTAN YUKARI. Tek parcali (Blender 4.x cok katmanli)
    ve COK PARCALI (Blender 5.x: her pass ayri parca, bayrak 0x1000) dosyalar; sikistirma NONE / RLE / ZIPS / ZIP; half / float /
    uint. Kanal adlari "<katman>.<pass>.<kanal>" (4.x "ViewLayer.DiffCol.R", 5.x "ViewLayer.Diffuse Color.R": TG_PASS_AD ile
    kisa adlara); katmansiz "R" / "G" / "B" / "A" -> "Combined". Birden cok katman varsa pass'i en cok olan (DiffCol'u olan)
    alinir. atla: okunmayan pass'ler (kisa ad; bellek)."""
    import numpy as np
    with open(yol, "rb") as fh:
        veri = fh.read()
    if veri[:4] != b"\x76\x2f\x31\x01":
        raise ValueError("EXR degil: %s" % yol)
    surum = struct.unpack_from("<I", veri, 4)[0]
    cok = bool(surum & 0x1000)
    if surum & 0x800:
        raise ValueError("EXR dosyasi derin (deep) veri (desteklenmiyor): bayrak %#x" % surum)
    if (surum & 0x200) and not cok:
        raise ValueError("EXR dosyasi karolu (tiled; desteklenmiyor): bayrak %#x" % surum)
    # basliklar: tek parcada bir tane; cok parcada bos baslikla (tek \0) biten liste
    p = 8
    parcalar = []
    while True:
        oz, p = _tg_baslik_oku(veri, p)
        if not oz:
            break
        parcalar.append(oz)
        if not cok:
            break
    if not parcalar:
        raise ValueError("EXR basligi bos")
    bilgi = []
    for i, oz in enumerate(parcalar):
        tur = oz.get("type", ("", b"scanlineimage"))[1].rstrip(b"\0").decode("latin-1")
        ad = oz.get("name", ("", b""))[1].rstrip(b"\0").decode("latin-1")
        if tur != "scanlineimage":
            raise ValueError("EXR parcasi '%s' satirli degil (tur %s; desteklenmiyor)" % (ad, tur))
        kanallar = _tg_kanallar(oz["channels"][1])
        sik = oz["compression"][1][0]
        if sik not in _TG_SATIR:
            raise ValueError("EXR sikistirmasi desteklenmiyor: %s (parca '%s'; cfg toon_exr_codec ZIP / ZIPS / NONE olmali)"
                             % (_TG_SIK_AD.get(sik, str(sik)), ad))
        x0, y0, x1, y1 = struct.unpack("<iiii", oz["dataWindow"][1][:16])
        satir = _TG_SATIR[sik]
        h = y1 - y0 + 1
        nblok = (h + satir - 1) // satir
        if "chunkCount" in oz:
            nblok = struct.unpack("<i", oz["chunkCount"][1][:4])[0]
        bilgi.append(dict(ad=ad, kanallar=kanallar, sik=sik, pen=(x0, y0, x1, y1), satir=satir, nblok=nblok))
    # offset tablolari parca sirasiyla
    for b in bilgi:
        b["ofs"] = struct.unpack_from("<%dQ" % b["nblok"], veri, p)
        p += 8 * b["nblok"]
    tip = {0: "<u4", 1: "<f2", 2: "<f4"}
    ham = {}
    for pi, b in enumerate(bilgi):
        x0, y0, x1, y1 = b["pen"]
        w, h = x1 - x0 + 1, y1 - y0 + 1
        kanallar = b["kanallar"]
        boy = [4 if pt in (0, 2) else 2 for _ad, pt in kanallar]
        satir_bayt = w * sum(boy)
        anahtar = [(_tg_pass_ayir(a, b["ad"]), pt) for a, pt in kanallar]
        oku = [ps not in atla for (_k, ps, _kn), _pt in anahtar]
        if not any(oku):
            continue
        hedef = [np.zeros((h, w), dtype=tip[pt].replace("<u4", "<f4")) if o else None
                 for ((_k, _ps, _kn), pt), o in zip(anahtar, oku)]
        for o in b["ofs"]:
            if cok:
                parca_no, yb, n = struct.unpack_from("<iii", veri, o)
                if parca_no != pi:
                    raise ValueError("EXR parca numarasi tutmuyor (%d != %d)" % (parca_no, pi))
                bas = o + 12
            else:
                yb, n = struct.unpack_from("<ii", veri, o)
                bas = o + 8
            blok = veri[bas:bas + n]
            sn = min(b["satir"], y1 - yb + 1)
            beklenen = satir_bayt * sn
            if b["sik"] == 0 or n == beklenen:
                a = np.frombuffer(blok, dtype=np.uint8)
            elif b["sik"] == 1:
                a = _tg_rle_ac(blok, beklenen, np)
            else:
                a = _tg_zip_ac(blok, beklenen, np)
            a = a[:beklenen].reshape(sn, satir_bayt)
            k = 0
            for (_ad, pt), bb, hd in zip(kanallar, boy, hedef):
                if hd is not None:
                    parca = np.ascontiguousarray(a[:, k:k + w * bb]).view(tip[pt]).reshape(sn, w)
                    hd[yb - y0:yb - y0 + sn] = parca
                k += w * bb
        for (an, _pt), hd in zip(anahtar, hedef):
            if hd is not None:
                ham[an] = hd
    # pass'lere grupla (katman adi atilir)
    gruplar = {}
    for (katman, ps, kn), a in ham.items():
        gruplar.setdefault(katman, {}).setdefault(ps, {})[kn] = a
    if not gruplar:
        raise ValueError("EXR'de kanal yok")
    # en cok pass'i olan katman (DiffCol'u olan once): "Composite" gibi yalniz Combined tasiyan katmanlar secilmez
    sec = sorted(gruplar, key=lambda k: (0 if "DiffCol" in gruplar[k] else 1, -len(gruplar[k]), k))[0]
    cik = {}
    for ps, kn in gruplar[sec].items():
        sira = TG_KANAL_SIRA.get(ps)
        if sira is None or not all(s in kn for s in sira):
            sira = [s for s in ("R", "G", "B", "A") if s in kn] + sorted(s for s in kn if s not in ("R", "G", "B", "A"))
        cik[ps] = np.stack([kn[s].astype(np.float32) for s in sira], axis=2)[::-1].copy()      # alttan yukari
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


TG_RESIM_AYAR = ("media_type", "file_format", "color_mode", "color_depth", "exr_codec", "use_preview")   # geri yazma sirasi da bu


def tg_ac(sc, ao_mesafe, ayar, log=print):
    """Pass'leri ve cok katmanli EXR ciktisini acar; eski degerleri dondurur (tg_kapat).
    Blender 4.x: file_format 'OPEN_EXR_MULTILAYER'. Blender 5.x: file_format'ta o deger YOK; cok katman image_settings.media_type =
    'MULTI_LAYER_IMAGE' ile secilir, file_format sonra 'OPEN_EXR'. Bicim ayarlarinin HEPSI hicbir sey degismeden once okunur
    (5.x'te media_type degisince file_format 'OPEN_EXR_MULTILAYER' okunuyor ve color_depth EXR'nin '32'si oluyordu: geri yazma
    PNG'de gecersiz degerlerle patliyordu)."""
    eski = {}
    vl = sc.view_layers[0]
    for ad in TG_GECIS_ADLARI:
        _tg_dene(vl, ad, True, eski, ("vl", ad), log)
    im = sc.render.image_settings
    for ad in TG_RESIM_AYAR:
        if hasattr(im, ad):
            try:
                eski[("im", ad)] = getattr(im, ad)
            except Exception:
                pass
    tamam = False
    if hasattr(im, "media_type"):
        # Blender 5.x
        # media_type secildikten sonra file_format'in gecerli degeri surume gore degisiyor: bazi 5.x'lerde 'OPEN_EXR', bazilarinda
        # yalniz 'OPEN_EXR_MULTILAYER' (21.12: "enum OPEN_EXR not found in ('OPEN_EXR_MULTILAYER')" uyarisi buradandi; cizim
        # asagidaki 4.x dalinda dogru bicimi secip pass yontemiyle surdu, eski yonteme DUSMEDI). Ikisi de sessizce denenir.
        try:
            im.media_type = 'MULTI_LAYER_IMAGE'
            hata = None
            for bicim in ('OPEN_EXR_MULTILAYER', 'OPEN_EXR'):
                try:
                    im.file_format = bicim
                    tamam = True
                    break
                except Exception as e:
                    hata = e
            if not tamam:
                log("toon pass: 5.x cok katmanli EXR secilemedi:", hata)
        except Exception as e:
            log("toon pass: 5.x cok katmanli EXR secilemedi:", e)
    if not tamam:
        # Blender 4.x
        try:
            im.file_format = 'OPEN_EXR_MULTILAYER'
            tamam = True
        except Exception as e:
            log("toon pass: cok katmanli EXR secilemedi:", e)
    if not tamam:
        raise RuntimeError("toon pass: cok katmanli EXR cikti bicimi ayarlanamadi")
    for ad, deger in (("color_mode", 'RGBA'), ("color_depth", str(ayar('toon_exr_derinlik'))),
                      ("exr_codec", str(ayar('toon_exr_codec')))):
        try:
            setattr(im, ad, deger)
        except Exception as e:
            log("toon pass: ayarlanamadi:", ad, e)
    # okuyucu yalniz NONE / RLE / ZIPS / ZIP bilir: codec tutmadiysa (or. PIZ kaldiysa) simdiden soyle
    try:
        if str(im.exr_codec) not in ("ZIP", "ZIPS", "NONE", "RLE"):
            log("toon pass: UYARI exr_codec", im.exr_codec, "(okuyucu ZIP / ZIPS / NONE / RLE bilir)")
    except Exception:
        pass
    try:
        im.use_preview = False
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
    """tg_ac'in degistirdiklerini geri yazar. Sira: media_type (5.x), file_format, color_mode, color_depth, exr_codec: her deger
    bir oncekinin gecerli kildigi kumeden (PNG'ye donunce '8' / '16')."""
    vl = sc.view_layers[0]
    im = sc.render.image_settings
    for ad in TG_RESIM_AYAR:
        k = ("im", ad)
        if k not in eski:
            continue
        try:
            if getattr(im, ad) != eski[k]:
                setattr(im, ad, eski[k])
        except Exception as e:
            log("toon pass: geri yazilamadi:", ad, e)
    for k, v in eski.items():
        try:
            if k[0] == "vl":
                setattr(vl, k[1], v)
            elif k[0] == "ls" and sc.world is not None:
                setattr(sc.world.light_settings, k[1], v)
        except Exception as e:
            log("toon pass: geri yazilamadi:", k[1], e)


def tg_iz(metin):
    """Hata izi (traceback.format_exc()) log'a: "Traceback (most recent call last)" satiri "Iz:" olur. Unity'nin BlenderCalistir'i
    log'da o metni gorunce hata penceresi aciyor; pass yolu hatasinda eski yola dusus beklenen bir durum (hata degil)."""
    return str(metin).replace("Traceback (most recent call last):", "Iz (en son cagri sonda):").replace("Traceback", "Iz")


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


def tg_ham_temizle(L, N, r, adim, sigma, np):
    """Ham isigin (DiffDir + DiffInd; denoise EDILMEMIS, az ornekte kumlu) kenar korumali temizligi: normal rehberli ortak
    ikili suzgec (joint bilateral). Komsu piksel, normali benziyorsa (ayni yuzey) agirlik alir: koyu / parlak malzemelerde
    (masa onu, canta, lastik; orada isik goruntuden bolunemez) kum gider, yuz yonu degisen kenar kalir. r: yaricap (piksel),
    adim: ornek araligi, sigma: (1 - n.n0) olcegi (kucuk = keskin)."""
    if r < 1 or N is None:
        return L
    h, w = L.shape[0], L.shape[1]
    Np = np.pad(N, ((r, r), (r, r), (0, 0)), mode='edge')
    Lp = np.pad(L, ((r, r), (r, r), (0, 0)), mode='edge')
    top = np.zeros_like(L)
    ag = np.zeros((h, w), dtype=np.float32)
    s2 = 2.0 * (0.5 * r) ** 2
    for dy in range(-r, r + 1, adim):
        for dx in range(-r, r + 1, adim):
            n2 = Np[r + dy:r + dy + h, r + dx:r + dx + w]
            d = 1.0 - (N * n2).sum(axis=2)
            wt = (np.exp(-np.maximum(d, 0.0) / sigma) * np.float32(np.exp(-(dy * dy + dx * dx) / s2))).astype(np.float32)
            top += Lp[r + dy:r + dy + h, r + dx:r + dx + w] * wt[:, :, None]
            ag += wt
    return (top / np.maximum(ag, 1e-6)[:, :, None]).astype(np.float32)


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
    # (gercek metalde Principled'in yaygin rengi SIFIR; vernikli koyu ahsap / koyu boya: DiffCol kucuk ama sifir degil, Glossy Color
    # yanal bakista yuksek -> metal sayilip gri boyaniyordu: masa ustu. Esik bu yuzden cok dusuk: toon_metal_yaygin)
    d0, d1 = [float(x) for x in ayar('toon_metal_yaygin')]
    wm = (_tg_ss(m0, m1, _tg_lum(Gc * ia, np), np) * (1.0 - _tg_ss(d0, d1, _tg_lum(Dc * ia, np), np)))[:, :, None]
    A = Dc + wm * Gc                                     # premultiplied albedo
    Ld, Lg = Dd + Di, Gd + Gi
    # ham isik ve yansima pass'leri denoise EDILMEMIS: koyu / parlak piksellerde (asagida "ham"in payi) ve kademeli parlamada
    # kumlu (masa onu, vernikli masa ustunde cizgiler). Normal rehberli temizlik (toon_ham_temizle).
    rt = int(round(float(ayar('toon_ham_temizle') or 0.0) * px_x / 1920.0))
    if rt >= 1 and "Normal" in g:
        Nn = g["Normal"][:, :, :3].astype(np.float32) * ia
        Nn = Nn / np.maximum(np.sqrt((Nn * Nn).sum(axis=2, keepdims=True)), 1e-4)
        sg = float(ayar('toon_ham_temizle_sigma'))
        Ld = tg_ham_temizle(Ld, Nn, rt, max(1, rt // 3), sg, np)
        Lg = tg_ham_temizle(Lg, Nn, rt, max(1, rt // 3), sg, np)
        del Nn
    Ab = np.maximum(A, 1e-5)
    Lraw = np.where(A > 1e-5, (Dc * Ld + wm * Gc * Lg) / Ab, Ld)
    Gek = (1.0 - wm) * Gc * Lg                           # eklenecek parlama (premultiplied)
    Tr = Tc * (Ti + Td)
    kaynak = str(ayar('toon_pass_isik_kaynak')).strip().lower()
    L = Lraw
    wv = None
    if kaynak in ("goruntu", "karma"):
        # parlaklik goruntuden (denoise'lu), renk tonu (sicak lamba / serin gok) temizlenmis ham isiktan: kanal kanal bolme koyu
        # ve doygun albedoda (koyu ahsabin mavi kanali ~0.007) hatayi buyutup isiga renkli cizgi (damar) basiyordu
        ls_ = _tg_lum(np.maximum(Cc - Em - Ev - Tr - Gek, 0.0), np) / np.maximum(_tg_lum(A, np), 1e-5)
        lr_ = _tg_lum(Lraw, np)
        ton = np.where((lr_ > 1e-4)[:, :, None], np.clip(Lraw / np.maximum(lr_, 1e-4)[:, :, None], 0.5, 2.0), 1.0)
        Limg = ton * ls_[:, :, None]
        del ls_, lr_, ton
        g0, g1 = [float(x) for x in ayar('toon_goruntu_albedo')]
        wv = _tg_ss(g0, g1, _tg_lum(A * ia, np), np)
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
    # koyu yuzeyler (koyu ahsap masa, siyah canta, lastik): gercek albedo toon kademesiyle (golge x 0.33) neredeyse siyaha iner,
    # kademeler ve ayrinti okunmaz. Parlakligi esigin altinda kalan renkler hafifce (us egrisi) acilir; ton korunur.
    kk = float(ayar('toon_koyu_kaldir') or 0.0)
    if kk > 1e-4:
        l0 = float(ayar('toon_koyu_esik'))
        lr = np.maximum(_tg_lum(renk, np), 1e-3)
        olc = np.clip(np.power(np.clip(lr / l0, 0.03, 1.0), -kk), 1.0, 1.0 + 2.0 * kk)
        renk = renk * olc[:, :, None]
        del lr, olc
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
        # esikten once kenar korumali duzleme: genis parlamada (vernikli masa) kademe siniri benek / cizgi olmasin
        rp = max(1, int(round(3.0 * px_x / 1920.0)))
        gl = np.maximum(tg_rehberli(gl, rp, 0.05 ** 2, np), 0.0)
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
