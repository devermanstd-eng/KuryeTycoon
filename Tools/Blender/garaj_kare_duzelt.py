# -*- coding: utf-8 -*-
"""
Ana menü garajı: canlı katmanların ve karelerin ışık varyantlarını sahneyle birebir uyduran son işlem (u254).

Sorun (u253'e kadar): kareler (k_pedal_*, k_zil_*, k_canta_*) ve sallanan eşyaların arka katmanı (mont_arka, tabela_arka)
yumuşak (bulanık) alfa ile yazılıyordu. Arayüz önce tabanı (taban ışık 'ic'), üstüne varyantı (varyant alfası = alfa x yama
alfası) koyduğu için yarı saydam kenarda tabanın ışığı varyantın altından sızar: hata = w(1-w)(taban - varyant). Akşam / gece
gibi koyu ışıklarda eşyanın çevresinde açık renkli bir hale olur. Bir de varyant oranı (yama / sahne) 1 piksel bulanıklaştırılıyordu:
toon gölgelerinin keskin kenarında çizgi kalıyordu. Mont arka katmanı sahnedeki montun gölgesini de siliyordu.

Düzeltme (yeniden render yok; Blender'ın yazdığı dosyalardan):
- Kareler: alfa sert (0 / 1); eşyadan uzaktaki ince farklar (toon çizgisinin iki çizim arasındaki oynaması) atılır. Değişmeyen
  pikselde renk sahneyle aynı olduğundan sert kenar görünmez. Sert alfada taban + varyant (alfa x yama alfası x yama saydamlığı)
  sahnenin kendi yama karışımıyla birebir aynıdır (yama saydamlığı 'nefes'le sürekli oynasa da).
- Arka katmanlar: nesnenin siluetinin dışı sahnenin kendisi (gölge dahil), alfa sert; siluetin içi nesnesiz duvar.
- Varyantlar: renk = katman x (yama / sahne) bulanıklaştırılmadan; değişen (nesnenin yeri değişen) piksellerde oran komşu
  değişmeyen piksellerden doldurulur. Alfa = katmanın yeni alfası x yama alfası.
- Sallanan nesnenin kendisi (mont, tabela): yarı saydam kenar pikselleri sahnenin kendi rengiyle doldurulur, alfa sert. Duruşta
  taban ve varyant sahneyle birebir aynı; nesne sallanırken bu ince şerit nesneyle döner (toon çizgisi gibi).
- Gölge katmanı (mont_golge, tabela_golge) kapatılır: sahnenin gölgesi arka katmanda yerinde kaldığı için ikinci gölge çift karartır.

Yalnız numpy (Blender'ın Python'unda da çalışır). Kullanım:
  python3 garaj_kare_duzelt.py <Resources/UI/AnaMenu klasörü> [<klasör2> ...]
ana_menu_garaj.py garaj kareleri ve canlı nesneler yazıldıktan sonra bunu kendisi çağırır (duzelt(CIKTI)).
"""
import json
import os
import sys

import numpy as np

SURUM = 1
# Alani farka gore belirlenen kareler: kod -> (esik, yumusatma, genisletme; piksel, 1920 genislikte). Dikdortgenleri genis;
# toon cizgisinin iki cizim arasindaki oynamasi baska esyalarin (mont, bisiklet, cantanin onundeki arma) ustune binmesin.
FARK_ALAN = {"lamba": (0.012, 5, 4), "canta": (0.06, 4, 3), "dizustu": (0.04, 4, 9)}
# Isik kareleri: sonuk halin karanligi bu kadar guclendirilir (sahnedeki lamba toon'da kisik; sonunce fark belirsizdi). Bir kez
# uygulanir (yerlesimde kaydin "isikGuc" alani); Blender yeniden cizince kayit yenilenir.
ISIK_GUC = {"lamba": 1.7}
# Sirket rengi katmani siluetin kenarina kadar uzatilan canli nesneler: kod -> en cok kac piksel (1920 genislikte). Sahnedeki
# sabit katman (garaj_katman_ana / _ikincil) da ayni siluetle uzatilir (u256: montun cevresindeki beyaz cizgi).
RENK_KENAR = {"mont": 8}
# Isigi kendinden gelen kareler (dizustu ekrani): sahnenin isik yamalari (aksam, gece...) bu isik ACIKKEN cizildi. Isik
# toplamsaldir (ekranin parlakligi her saatte ayni), oransal degil: sonuk halde yamanin rengi = yama - (sahne - sonuk kare).
# Oranla (yama / sahne) carpilinca koyu saatlerde ekranin isigi duvarda kaliyordu (u258: aksam / gecede kapali dizustunun
# arkasinda isikli dikdortgen).
ISIK_EK = {"dizustu"}
EKRAN_PAY = 40   # piksel (1920 genislikte): kapali dizustunun cevresinde oranin parlakligi uzaktaki sahneyle sinirlanir
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
# Karede isigi degisen pikselin rengi sahne x yumusak oran (u259: toon yari ton noktalari lekesi): _oran_yumusat
ORAN_YUMUSAT = set()   # u259 denendi: lamba sonukken masa yeniden aydinlaniyordu, dizustu kapaginda klavye cizgileri; kapali


_OKU = None   # ana_menu_garaj.py kendi okuyucu / yazıcısını verir (Blender'da PIL yok)
_YAZ = None


def _oku(yol):
    if _OKU is not None:
        return _OKU(yol)
    try:
        from PIL import Image
        return np.asarray(Image.open(yol).convert("RGBA")).astype(np.float32) / 255.0
    except ImportError:
        import bpy  # Blender içinde
        im = bpy.data.images.load(yol, check_existing=False)
        try:
            w, h = im.size
            a = np.empty(w * h * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            a = a.reshape(h, w, 4)[::-1].copy()
            # Blender sRGB PNG'yi pikselde doğrusal olmadan verir (byte resim); PIL ile aynı (0-1)
            return a
        finally:
            bpy.data.images.remove(im)


def _yaz(a, yol):
    if _YAZ is not None:
        _YAZ(np.clip(a, 0.0, 1.0).astype(np.float32), yol)
        return
    a8 = (np.clip(a, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    try:
        from PIL import Image
        Image.fromarray(a8, "RGBA").save(yol)
    except ImportError:
        import bpy
        h, w = a8.shape[:2]
        im = bpy.data.images.new("duzelt_gecici", w, h, alpha=True)
        try:
            im.pixels.foreach_set((a8[::-1].astype(np.float32) / 255.0).ravel())
            im.filepath_raw = yol
            im.file_format = 'PNG'
            im.save()
        finally:
            bpy.data.images.remove(im)


def _kaydir_max(m, r):
    """r piksellik (yaklaşık daire) genişletme; m bool."""
    out = m.copy()
    h, w = m.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r + r:
                continue
            ys0, ys1 = max(0, dy), min(h, h + dy)
            xs0, xs1 = max(0, dx), min(w, w + dx)
            out[ys0:ys1, xs0:xs1] |= m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def _genislet(m, r):
    while r > 0:   # büyük yarıçap: küçük adımlarla (hızlı)
        a = min(r, 3)
        m = _kaydir_max(m, a)
        r -= a
    return m


def _daralt(m, r):
    return ~_genislet(~m, r)


def _kutu(a, r):
    """Ayrılabilir kutu bulanıklığı (kenarda kırpılmış pencere ortalaması)."""
    if r <= 0:
        return a
    def bir(x, eksen):
        x = np.moveaxis(x, eksen, 0)
        n = x.shape[0]
        c = np.cumsum(np.concatenate([np.zeros((1,) + x.shape[1:], x.dtype), x], 0), 0)
        i = np.arange(n)
        lo = np.clip(i - r, 0, n)
        hi = np.clip(i + r + 1, 0, n)
        sh = (n,) + (1,) * (x.ndim - 1)
        y = (c[hi] - c[lo]) / (hi - lo).reshape(sh).astype(x.dtype)
        return np.moveaxis(y, 0, eksen)
    return bir(bir(a, 0), 1)


def _gauss(a, r):
    for _ in range(3):
        a = _kutu(a, r)
    return a


def _doldur(o, bolge, gecerli):
    """bolge'deki oranı (h, w, 3) bolge dışındaki geçerli piksellerden doldurur (normalize bulanıklık, küçükten büyüğe)."""
    m = (gecerli & ~bolge).astype(np.float32)
    out = o.copy()
    kalan = bolge.copy()
    for r in (2, 5, 12, 30):
        wm = _gauss(m, r)
        num = _gauss(o * m[:, :, None], r)
        ok = kalan & (wm > 0.03)
        out[ok] = num[ok] / wm[ok][:, None]
        kalan &= ~ok
        if not kalan.any():
            break
    return out


def _benzer_doldur(o, F, S, hedef, aday, s, uzak=40.0, sig=30.0):
    """Cismi degisen piksellerin orani: yakindaki degismeyen ve rengi (sahnede) bu pikselin yeni rengine benzeyen piksellerin
    oraninin agirlikli ortalamasi (acilan duvar duvardan, kapagin ici cantanin govdesinden; renk ve uzaklik agirligi)."""
    ys, xs = np.nonzero(hedef)
    cand = _genislet(hedef, max(4, int(round(uzak * s)))) & aday
    cy, cx = np.nonzero(cand)
    if len(cy) == 0:
        return np.ones((len(ys), 3), np.float32)
    if len(cy) > 6000:
        sec = np.random.RandomState(7).choice(len(cy), 6000, replace=False)
        cy, cx = cy[sec], cx[sec]
    cS, cO = S[cy, cx], o[cy, cx]
    sd = (sig * s) ** 2
    sc = 0.10 ** 2
    out = np.empty((len(ys), 3), np.float32)
    med = np.median(cO, axis=0)
    for i in range(0, len(ys), 1500):
        py, px = ys[i:i + 1500], xs[i:i + 1500]
        pf = F[py, px]
        d2 = (py[:, None] - cy[None, :]) ** 2 + (px[:, None] - cx[None, :]) ** 2
        c2 = ((pf[:, None, :] - cS[None, :, :]) ** 2).sum(2)
        w = np.exp(-d2 / sd - c2 / sc).astype(np.float32)
        ws = w.sum(1)
        r = (w @ cO) / np.maximum(ws, 1e-6)[:, None]
        out[i:i + 1500] = np.where((ws > 1e-3)[:, None], r, med)
    return out


def _renk_kenar(katmanlar, sil, S, r):
    """u256: şirket rengi katmanları (ana / ikincil, aynı boyda (h, w, 4)) montun siluetinin kenarına kadar uzatılır. Önceden
    siluetin dış 1-5 pikseli boyanmıyordu: sahnedeki beyaz mont orada kalıyor, montun çevresinde beyaz bir çizgi oluyordu.
    Boyanmayan siluet pikseli en yakın boyalı komşunun katmanını alır (r adım, 8 komşu); gölgesi (toon'un koyu kenar çizgisi)
    kalsın diye renk, sahnede bu pikselin parlaklığının komşununkine oranıyla çarpılır (0,6–1; klasikte kenarın yarı saydam duvar karışımı fazla karartmasın). Döndürür: boyanan piksel sayısı."""
    h, w = sil.shape
    lum = (S[:, :, :3] * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2)
    boyali = np.zeros((h, w), bool)
    for G in katmanlar:
        boyali |= G[:, :, 3] > 0.04
    hedef = sil & ~boyali
    if not hedef.any() or not boyali.any():
        return 0
    kaynak_l = np.where(boyali, lum, 0.0).astype(np.float32)
    say = 0
    komsu = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    for _ in range(r):
        if not hedef.any():
            break
        yeni = np.zeros((h, w), bool)
        for dy, dx in komsu:
            ys0, ys1 = max(0, dy), min(h, h + dy)
            xs0, xs1 = max(0, dx), min(w, w + dx)
            al = hedef[ys0:ys1, xs0:xs1] & ~yeni[ys0:ys1, xs0:xs1] & boyali[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            if not al.any():
                continue
            yy, xx = np.nonzero(al)
            ty, tx = yy + ys0, xx + xs0
            sy, sx = ty - dy, tx - dx
            oran = np.clip(lum[ty, tx] / np.maximum(kaynak_l[sy, sx], 1e-3), 0.6, 1.0)
            for G in katmanlar:
                G[ty, tx, :3] = G[sy, sx, :3] * oran[:, None]
                G[ty, tx, 3] = G[sy, sx, 3]
            kaynak_l[ty, tx] = kaynak_l[sy, sx]
            yeni[ty, tx] = True
        if not yeni.any():
            break
        boyali |= yeni
        hedef &= ~yeni
        say += int(yeni.sum())
    return say


def _oran_yumusat(F, Sr, m, r):
    """u259: Karede yalniz isigi degisen (cismi ayni) piksellerde kare = sahne x yumusak oran. Toon cizimi her render'da
    golgeyi ve isik havuzunu kendi yari ton noktalariyla basiyordu: sonuk lamba / kapali dizustu masada noktali, cevresinden
    kopuk bir leke birakiyordu. Cismi degisen pikseller (acilan duvar, kapak) oldugu gibi kalir. F (h, w, 4) yerinde degisir."""
    rgb = F[:, :, :3]
    Fn = rgb / np.maximum(rgb.sum(2, keepdims=True), 1e-3)
    Sn = Sr / np.maximum(Sr.sum(2, keepdims=True), 1e-3)
    q = (rgb + 0.02) / (Sr + 0.02)
    ql = q.mean(2)
    ayni = m & (np.abs(Fn - Sn).sum(2) < 0.10) & (ql > 0.2) & (ql < 5.0)
    # cismi degisenin hemen cevresi de haric (ekranin ince koyu cercevesi duvarla 'ayni' sanilir; acik ekran geri gelmesin)
    ayni &= ~_genislet(m & ~ayni & (np.abs(rgb - Sr).max(2) > 0.03), max(2, r))
    if not ayni.any():
        return F
    w = ayni.astype(np.float32)
    wb = _gauss(w, r)
    qb = _gauss(q * w[:, :, None], r) / np.maximum(wb, 1e-4)[:, :, None]
    yeni = np.clip(Sr * qb + 0.02 * (qb - 1.0), 0.0, 1.0)
    F[:, :, :3] = np.where(ayni[:, :, None], yeni, rgb)
    return F


def _satir_doldur(o, hedef, aday, n=6):
    """hedef piksellerin oranı aynı satırdaki en yakın sol ve sağ n aday pikselin oranının ortancasından (uzaklığa göre
    doğrusal). Duvar gibi yatay katmanlı arka planda (pano kenarı, duvarın boyalı alt yarısı) çizgiler kesintisiz sürer; ortanca
    tek bir aykırı pikselin satır boyu çizgi bırakmasını önler. Satırda aday yoksa dokunmaz."""
    out = o.copy()
    h, w = hedef.shape
    for y in range(h):
        t = np.nonzero(hedef[y])[0]
        a = np.nonzero(aday[y])[0]
        if len(t) == 0 or len(a) == 0:
            continue
        i = np.searchsorted(a, t)
        # her hedef pikselin solundaki ve sagindaki n aday (yoksa eksik)
        sol_i = i[:, None] - 1 - np.arange(n)[None, :]
        sag_i = i[:, None] + np.arange(n)[None, :]
        sol_ok = sol_i >= 0
        sag_ok = sag_i < len(a)
        ov = o[y]
        def ortanca(idx, ok):
            v = ov[a[np.clip(idx, 0, len(a) - 1)]]           # (k, n, 3)
            v = np.where(ok[:, :, None], v, np.nan)
            return np.nanmedian(v, axis=1) if ok.any() else np.zeros((len(t), 3), np.float32)
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                vs, vr = ortanca(sol_i, sol_ok), ortanca(sag_i, sag_ok)
        ds = np.where(sol_ok[:, 0], t - a[np.clip(i - 1, 0, len(a) - 1)], 10 ** 6).astype(np.float32)
        dr = np.where(sag_ok[:, 0], a[np.clip(i, 0, len(a) - 1)] - t, 10 ** 6).astype(np.float32)
        ws = np.where(sol_ok[:, 0], 1.0 / np.maximum(ds, 1.0), 0.0)[:, None]
        wr = np.where(sag_ok[:, 0], 1.0 / np.maximum(dr, 1.0), 0.0)[:, None]
        vs = np.nan_to_num(vs)
        vr = np.nan_to_num(vr)
        out[y, t] = (vs * ws + vr * wr) / np.maximum(ws + wr, 1e-6)
    return out


def _yakin(w, s):
    """Eşyanın yakını: ince farklar (çizgiler, gürültü) atılır, gövde ve hemen çevresi (gölgesi) kalır."""
    cekirdek = w > 0.5
    r = max(1, int(round(2 * s)))
    cekirdek = _genislet(_daralt(cekirdek, r), r)
    return _genislet(cekirdek, max(2, int(round(14 * s))))




class _Sahne:
    def __init__(self, d):
        self.d = d
        with open(os.path.join(d, "garaj_yerlesim.json"), "r", encoding="utf-8") as fh:
            self.j = json.load(fh)
        self.S = _oku(os.path.join(d, "garaj.png"))[:, :, :3]
        self.H, self.W = self.S.shape[:2]
        self.s = self.W / 1920.0
        ik = self.j.get("isik") or {"x0": 0, "y0": 0, "x1": 1, "y1": 1}
        ox, oy = int(round(float(ik.get("x0", 0)) * self.W)), int(round(float(ik.get("y0", 0)) * self.H))
        self.O, self.A = {}, {}
        for v in self.j.get("isikVaryantlar") or []:
            yol = os.path.join(d, "garaj_isik_%s.png" % v)
            if not os.path.exists(yol):
                continue
            P = _oku(yol)
            h, w = P.shape[:2]
            h, w = min(h, self.H - oy), min(w, self.W - ox)
            o = np.ones((self.H, self.W, 3), np.float32)
            a = np.zeros((self.H, self.W), np.float32)
            Sp = self.S[oy:oy + h, ox:ox + w]
            o[oy:oy + h, ox:ox + w] = np.clip(P[:h, :w, :3] / np.maximum(Sp, 1.0 / 255.0), 0.05, 4.0)
            a[oy:oy + h, ox:ox + w] = P[:h, :w, 3]
            o[a <= 0.02] = 1.0
            self.O[v], self.A[v] = o, a

    def yol(self, ad):
        return os.path.join(self.d, "Canli", ad + ".png")

    def boyali_alfa(self, x0, y0, h, w):
        """u358: sahnedeki sabit sirket rengi katmanlarinin (garaj_katman_*.png) bu dikdortgendeki birlesik alfasi (h, w)."""
        a = np.zeros((h, w), np.float32)
        for k in self.j.get("katmanlar") or []:
            yol = os.path.join(self.d, "garaj_katman_%s.png" % k.get("kod"))
            if not os.path.exists(yol):
                continue
            K = _oku(yol)
            kx0, ky0 = int(round(float(k["x0"]) * self.W)), int(round(float(k["y0"]) * self.H))
            ax0, ay0 = max(x0, kx0), max(y0, ky0)
            ax1, ay1 = min(x0 + w, kx0 + K.shape[1]), min(y0 + h, ky0 + K.shape[0])
            if ax1 <= ax0 or ay1 <= ay0:
                continue
            p = K[ay0 - ky0:ay1 - ky0, ax0 - kx0:ax1 - kx0, 3]
            a[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] = np.maximum(a[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0], p)
        return np.clip(a, 0.0, 1.0)

    def varyantlar(self, ad, F, x0, y0, degisen, alt=None, ek=False, yarat=False):
        """ad_v_<v>.png: renk = F x oran (değişen yerde komşudan), alfa = F alfası x yama alfası. alt (v -> (h, w, 3)): verilirse
        kenar tam örtücü (yukarıdaki açıklama). Döndürür: {v: varyantın rengi (alt verilmişse karışık hali)}."""
        h, w = F.shape[:2]
        Sr3 = self.S[y0:y0 + h, x0:x0 + w]
        # isik kareleri: yamada ekranin kenari ve parlamasi tabandakinden birkac piksel genis / kayik; oran orada guvenilmez, bolge
        # genis (dizustu karesinin alani da bu yuzden 9 piksel genisletilir, FARK_ALAN)
        bolge = _genislet(degisen, max(1, int(round((8 if ek else 2) * self.s))))
        out = {}
        for v in self.O:
            yol = self.yol("%s_v_%s" % (ad, v))
            if not os.path.exists(yol) and not yarat:
                continue
            o = self.O[v][y0:y0 + h, x0:x0 + w]
            a = self.A[v][y0:y0 + h, x0:x0 + w]
            gec = a > 0.02
            # yeri degisen parca (acilan kapak, kapanan dizustu, sonen lambanin havuzu): orani cevresindeki degismeyen
            # seridin ortancasi (tek deger; komsu tek bir duvarin / cekmecenin renkli isigi parcaya vurmasin)
            # yalniz isigi degisen (cismi ayni kalan) pikselde sahnenin kendi orani dogrudur: rengin tonu ayni, yalniz parlakligi
            # degismis (dizustu ekraninin panoya vuran isigi, lambanin havuzu). Cismi degisenler (kapak, ekran) cevreden.
            if alt is None:
                Fn = F[:, :, :3] / np.maximum(F[:, :, :3].sum(2, keepdims=True), 1e-3)
                Sn = Sr3 / np.maximum(Sr3.sum(2, keepdims=True), 1e-3)
                oran_l = (F[:, :, :3].sum(2) + 0.02) / (Sr3.sum(2) + 0.02)
                ayni_cisim = (np.abs(Fn - Sn).sum(2) < 0.06) & (oran_l > 0.25) & (oran_l < 4.0)
            else:
                ayni_cisim = np.zeros(F.shape[:2], bool)
            if ek:
                # isik toplamsal: sonuk haldeki varyant = yama - (sahne - kare) (cismi ayni, yalniz isigi degisen piksel)
                P = Sr3 * o
                cikar = np.clip(Sr3 - F[:, :, :3], 0.0, None)
                o_ek = np.clip(P - cikar, 0.0, 1.0) / np.maximum(F[:, :, :3], 1.0 / 255.0)
                o = np.where(gec[:, :, None], np.minimum(o_ek, o), o)
                # yamada ekranin isigi tabanda gorunmeyen yerlere de vuruyor (tabanda zaten beyaz kagit, kapak): ekranin cevresinde
                # oranin parlakligi, ekran isiginin ulasmadigi uzak sahne pikselinin oranindan (yumusak) en cok %10 fazla olur
                pay = max(4, int(round(EKRAN_PAY * self.s)))
                wx0, wy0 = max(0, x0 - 2 * pay), max(0, y0 - 2 * pay)
                wx1, wy1 = min(self.W, x0 + w + 2 * pay), min(self.H, y0 + h + 2 * pay)
                ow = self.O[v][wy0:wy1, wx0:wx1]
                lw = (ow * LUM).sum(2)
                yak = np.zeros((wy1 - wy0, wx1 - wx0), bool)
                yak[y0 - wy0:y0 - wy0 + h, x0 - wx0:x0 - wx0 + w] = degisen
                yak = _genislet(yak, pay)
                gw = self.A[v][wy0:wy1, wx0:wx1] > 0.02
                lf = _doldur(lw[:, :, None].repeat(3, 2), yak, gw)[:, :, 0]
                tavan = 1.10 * lf[y0 - wy0:y0 - wy0 + h, x0 - wx0:x0 - wx0 + w]
                # yumusak gecis: kapali dizustunun hemen cevresinde tam, payin sonunda hic (sinir cizgisi kalmasin)
                agw = np.clip(_gauss(yak.astype(np.float32), max(2, pay // 3)) * 2.0 - 1.0, 0.0, 1.0)
                agk = agw[y0 - wy0:y0 - wy0 + h, x0 - wx0:x0 - wx0 + w]
                lo = (o * LUM).sum(2)
                olc = np.where(lo > tavan, tavan / np.maximum(lo, 1e-4), 1.0)
                olc = 1.0 - agk * (1.0 - olc)
                o = o * olc[:, :, None]
                # cismi degisen (kapak, ekran, acilan duvar) ve hemen cevresi (ekranin ince koyu cercevesi duvarla 'ayni cisim'
                # sanilir): oran cevredeki duzeltilmis orandan yumusak, soldurulmus (u259)
                # 23.12: cismi degisen bolgenin icindeki kucuk "ayni cisim" adalari da (ekrandaki, rengi duvara benzeyen bir
                # simge: kapali dizustunun arkasinda duvarda ucgen bir iz kaliyordu) bolgeye katilir (kapama: genislet + daralt)
                kp = max(3, int(round(8 * self.s)))
                cis = degisen & ~ayni_cisim
                cis = cis | _daralt(_genislet(cis, kp), kp)
                geo = _genislet(cis, max(2, int(round(3 * self.s))))
                bolge = geo
            # isik karelerinde bolgenin hepsi iki yandan (ekranin koyu cercevesi duvarla 'ayni cisim' sanilip tabanin
            # parlakligini tasiyordu: kapali ekranin yerinde acik renkli bir cerceve kaliyordu)
            ic_b = bolge & gec & (np.ones_like(ayni_cisim) if ek else ~ayni_cisim)
            o2 = o.copy()
            if ic_b.any():
                if ek:
                    # 23.12 (kullanici: "laptopu kapatmama ragmen isigi duruyor"): kapanan ekranin actigi duvar / masa. Eskiden
                    # oran hemen cevredeki (ekranin isiginin vurdugu) piksellerden alinip yari yariya griye cekiliyordu: aksam /
                    # gecede duvarda ekranin yerinde acik, yesilimsi-gri bir dikdortgen kaliyordu (lacivert gece duvarinda
                    # "isik hala yaniyor" gibi). Artik oran, ekran isiginin ULASMADIGI uzaktaki (EKRAN_PAY otesi) benzer renkli
                    # piksellerin SAHNEDEKI (duzeltilmemis) oranindan, soldurulmadan.
                    uz = _genislet(bolge, max(4, int(round(EKRAN_PAY * self.s))))
                    o2[ic_b] = _benzer_doldur(self.O[v][y0:y0 + h, x0:x0 + w], F[:, :, :3], Sr3, ic_b, gec & ~uz, self.s,
                                              uzak=3.5 * EKRAN_PAY, sig=2.0 * EKRAN_PAY)
                else:
                    o2[ic_b] = _benzer_doldur(o, F[:, :, :3], Sr3, ic_b, gec & ~bolge, self.s)
                    lum = (o2 * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
                    o2 = np.where(ic_b[:, :, None], lum + 0.5 * (o2 - lum), o2)
            V = np.zeros((h, w, 4), np.float32)
            renk = np.clip(F[:, :, :3] * o2, 0.0, 1.0)
            if ek:
                # 23.12 (kullanici: "masanin ustundeki golgelendirme yanlis"): cismi AYNI kalan, yalniz ekran isigi degisen
                # piksellerde (masa ortusu, kagitlar, pano) varyant = yamanin kendisi. Eskiden ekran isigi cikarilip parlaklik
                # uzaktaki sahneyle sinirlaniyordu; toon kademeleri iki cizimde farkli yere dustugu icin kapali dizustunun
                # cevresinde masada acik / koyu lekeler kaliyordu (acikken masa temiz, kapaninca lekeli). Yamanin kendi pikseli
                # acik haldeki masayla birebir ayni golgelendirmeyi verir; ekranin masaya vuran zayif isigi kalir (lekeden iyi).
                ayni_kal = ayni_cisim & ~bolge & gec
                renk = np.where(ayni_kal[:, :, None], np.clip(Sr3 * self.O[v][y0:y0 + h, x0:x0 + w], 0.0, 1.0), renk)
            if alt is not None and v in alt:
                al = F[:, :, 3:4]
                renk = alt[v] * (1.0 - al) + renk * al
                V[:, :, 3] = (F[:, :, 3] > 0.004) * a
            else:
                V[:, :, 3] = F[:, :, 3] * a
            V[:, :, :3] = renk
            _yaz(V, yol)
            out[v] = renk
        return out

    def kareler(self, kodlar=None):
        say = 0
        guclenen = []
        for k in ((self.j.get("canliKare") or {}).get("kareler") or []):
            if kodlar is not None and k.get("kod") not in kodlar:
                continue
            x0, y0 = int(round(k["kx0"] * self.W)), int(round(k["ky0"] * self.H))
            for i in range(1, int(k["kare"]) + 1):
                ad = "k_%s_%d" % (k["kod"], i)
                if not os.path.exists(self.yol(ad)):
                    continue
                F = _oku(self.yol(ad))
                h, w = F.shape[:2]
                Sr = self.S[y0:y0 + h, x0:x0 + w]
                w_eski = F[:, :, 3].copy()
                if k.get("kod") in FARK_ALAN:
                    esik, yr, gr = FARK_ALAN[k["kod"]]
                    fark = np.abs(F[:, :, :3] - Sr).max(2) * (w_eski > 0.004)
                    m = _gauss(fark, max(2, int(round(yr * self.s)))) > esik
                    m = _genislet(m, max(2, int(round(gr * self.s))))
                    g = ISIK_GUC.get(k["kod"], 1.0)
                    if g != 1.0 and not k.get("isikGuc"):
                        F[:, :, :3] = np.where(m[:, :, None], np.clip(Sr - g * (Sr - F[:, :, :3]), 0.0, 1.0), F[:, :, :3])
                        guclenen.append(k)
                else:
                    yakin = _yakin(w_eski, self.s)
                    m = (w_eski > 0.12) & yakin
                    m = _genislet(m, max(1, int(round(1.5 * self.s))))
                yeni = m.astype(np.float32)
                # alfa sıfırlanan yerde renk sahneye döner (sert kenarda dikiş olmasın)
                F[:, :, :3] = np.where((w_eski > 0.004)[:, :, None], F[:, :, :3], Sr)
                F[:, :, 3] = yeni
                if k.get("kod") in ORAN_YUMUSAT:
                    _oran_yumusat(F, Sr, yeni > 0.5, max(1, int(round(3 * self.s))))
                _yaz(F, self.yol(ad))
                for son in ("_ana", "_ikincil"):
                    yol = self.yol(ad + son)
                    if os.path.exists(yol):
                        G = _oku(yol)
                        maske = np.where(w_eski > 0.02, G[:, :, 3] / np.maximum(w_eski, 1e-3), 0.0)
                        G[:, :, 3] = np.clip(maske, 0.0, 1.0) * yeni
                        _yaz(G, yol)
                degisen = (np.abs(F[:, :, :3] - Sr).max(2) > 0.03) & (yeni > 0.02)
                self.varyantlar(ad, F, x0, y0, degisen, ek=k.get("kod") in ISIK_EK)
                say += 1
        if guclenen:
            for k in guclenen:
                k["isikGuc"] = ISIK_GUC.get(k["kod"], 1.0)
            self.yerlesim_yaz()
        return say

    def statik_kenar(self):
        """u256: sahnedeki sabit şirket rengi katmanları (garaj_katman_*.png) RENK_KENAR nesnelerinin siluetinin kenarına kadar
        uzatılır; gerekirse katmanın kırpma dikdörtgeni büyütülür (yerleşimde x0..y1). Tekrar çalışınca bir şey değişmez."""
        kats = [k for k in (self.j.get("katmanlar") or []) if os.path.exists(os.path.join(self.d, "garaj_katman_%s.png" % k["kod"]))]
        if not kats:
            return 0
        say = 0
        for n in (self.j.get("canli") or {}).get("nesneler") or []:
            kod = n.get("kod")
            if kod not in RENK_KENAR or not os.path.exists(self.yol(kod)):
                continue
            N = _oku(self.yol(kod))
            h, w = N.shape[:2]
            x0, y0 = int(round(n["x0"] * self.W)), int(round(n["y0"] * self.H))
            sil = N[:, :, 3] > 0.004
            if os.path.exists(self.yol(kod + "_on")):
                sil |= _oku(self.yol(kod + "_on"))[:, :, 3] > 0.004
            ys, xs = np.nonzero(sil)
            if len(ys) == 0:
                continue
            bx0, by0, bx1, by1 = x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1
            tam = []
            for k in kats:
                yol = os.path.join(self.d, "garaj_katman_%s.png" % k["kod"])
                G = _oku(yol)
                kx0, ky0 = int(round(k["x0"] * self.W)), int(round(k["y0"] * self.H))
                gh, gw = G.shape[:2]
                T = np.zeros((self.H, self.W, 4), np.float32)
                T[ky0:ky0 + gh, kx0:kx0 + gw] = G[:min(gh, self.H - ky0), :min(gw, self.W - kx0)]
                tam.append((k, yol, T, (kx0, ky0, kx0 + gw, ky0 + gh)))
            Sb = self.S[y0:y0 + h, x0:x0 + w]
            parca = [T[y0:y0 + h, x0:x0 + w].copy() for _, _, T, _ in tam]
            ek = _renk_kenar(parca, sil, Sb, max(2, int(round(RENK_KENAR[kod] * self.s))))
            if not ek:
                continue
            say += ek
            for (k, yol, T, (kx0, ky0, kx1, ky1)), P in zip(tam, parca):
                T[y0:y0 + h, x0:x0 + w] = P
                dolu = T[:, :, 3] > 0.0
                yy, xx = np.nonzero(dolu)
                if len(yy) == 0:
                    continue
                nx0, ny0 = min(kx0, int(xx.min())), min(ky0, int(yy.min()))
                nx1, ny1 = max(kx1, int(xx.max()) + 1), max(ky1, int(yy.max()) + 1)
                _yaz(T[ny0:ny1, nx0:nx1].copy(), yol)
                if (nx0, ny0, nx1, ny1) != (kx0, ky0, kx1, ky1):
                    k["x0"], k["y0"] = round(nx0 / self.W, 5), round(ny0 / self.H, 5)
                    k["x1"], k["y1"] = round(nx1 / self.W, 5), round(ny1 / self.H, 5)
                    self.yerlesim_yaz()
        return say

    def kare_varyantlari(self, kodlar, yarat=False):
        """Yalniz kare varyantlarini yeniden yazar (kare dosyalari zaten duzeltilmisse; alfaya dokunmaz). yarat: eksik varyant
        dosyalarini da yazar ve yerlesimdeki 'varyantlar' listesini tamamlar (u258: klasikte canta / dizustu varyantsizdi,
        aksam / gecede gunduz isikli kalıyordu)."""
        say = 0
        for k in ((self.j.get("canliKare") or {}).get("kareler") or []):
            if k.get("kod") not in kodlar:
                continue
            x0, y0 = int(round(k["kx0"] * self.W)), int(round(k["ky0"] * self.H))
            for i in range(1, int(k["kare"]) + 1):
                ad = "k_%s_%d" % (k["kod"], i)
                if not os.path.exists(self.yol(ad)):
                    continue
                F = _oku(self.yol(ad))
                h, w = F.shape[:2]
                Sr = self.S[y0:y0 + h, x0:x0 + w]
                degisen = (np.abs(F[:, :, :3] - Sr).max(2) > 0.03) & (F[:, :, 3] > 0.02)
                self.varyantlar(ad, F, x0, y0, degisen, ek=k.get("kod") in ISIK_EK, yarat=yarat)
                say += 1
            if yarat:
                k["varyantlar"] = sorted(v for v in self.O if os.path.exists(self.yol("k_%s_1_v_%s" % (k["kod"], v))))
        if yarat:
            self.yerlesim_yaz()
        return say

    def sonuk_kareler(self, kod="dizustu", lamba="lamba", hangi=None):
        """u259: <kod> karelerinin lamba SONUKKEN hali (k_<kod>_<i>_s.png + _s_v_<v>.png). Kareler lamba yanikken cizildi; lamba
        sonunce lambanin karesi dizustunun altinda kaldigi icin kapali dizustunun karesi masayi yeniden lambayla aydinlatiyordu.
        Lamba toplamsal cikarilir: gorunen = (lamba yanik gorunen) - (lamba yanik - lamba sonuk gorunen), ayni isik varyantinda.
        hangi: kare numaralari (None: son kare; anahtar esyada durulan kare odur). Arayuz lamba sonukse bunlari gosterir."""
        kk = {k["kod"]: k for k in ((self.j.get("canliKare") or {}).get("kareler") or [])}
        if kod not in kk or lamba not in kk:
            return 0
        k, kl = kk[kod], kk[lamba]
        x0, y0 = int(round(k["kx0"] * self.W)), int(round(k["ky0"] * self.H))
        lx0, ly0 = int(round(kl["kx0"] * self.W)), int(round(kl["ky0"] * self.H))
        yl = self.yol("k_%s_%d" % (lamba, int(kl["kare"])))
        if not os.path.exists(yl):
            return 0
        FL = _oku(yl)
        lh, lw = FL.shape[:2]
        say = 0
        for i in (hangi or [int(k["kare"])]):
            ad = "k_%s_%d" % (kod, i)
            if not os.path.exists(self.yol(ad)):
                continue
            F = _oku(self.yol(ad))
            h, w = F.shape[:2]
            Sr = self.S[y0:y0 + h, x0:x0 + w]

            def lamba_kes(A):
                # tam sahne boyunda bir katmandan dizustunun dikdortgenine (lambanin karesi disinda saydam)
                T = np.zeros((self.H, self.W, A.shape[2]), np.float32)
                T[ly0:ly0 + lh, lx0:lx0 + lw] = A[:min(lh, self.H - ly0), :min(lw, self.W - lx0)]
                return T[y0:y0 + h, x0:x0 + w]
            L = lamba_kes(FL)
            aL = L[:, :, 3:4]
            on_taban = Sr
            off_taban = Sr * (1 - aL) + L[:, :, :3] * aL
            a7 = F[:, :, 3:4]
            # cismi degisen yer (kapak, acilan duvar): lambanin farki acik dizustunun klavyesinde / ekraninda olculdu; oraya
            # cevredeki (cismi ayni) farktan yumusak doldurulur (yoksa kapakta klavyenin cizgileri cikar)
            Fn = F[:, :, :3] / np.maximum(F[:, :, :3].sum(2, keepdims=True), 1e-3)
            Sn = Sr / np.maximum(Sr.sum(2, keepdims=True), 1e-3)
            fark7 = np.abs(F[:, :, :3] - Sr).max(2) > 0.03
            geo = _genislet(fark7 & (a7[:, :, 0] > 0.5), max(2, int(round(3 * self.s))))
            bilinen = ~geo

            def farki(on_, off_):
                R = on_ - off_
                return _doldur(R, geo, bilinen) if geo.any() and bilinen.any() else R
            G = F.copy()
            G[:, :, :3] = np.clip(F[:, :, :3] - farki(on_taban, off_taban), 0.0, 1.0)
            _yaz(G, self.yol(ad + "_s"))
            for v in self.O:
                yv = self.yol("%s_v_%s" % (ad, v))
                ylv = self.yol("k_%s_%d_v_%s" % (lamba, int(kl["kare"]), v))
                if not os.path.exists(yv):
                    continue
                V = _oku(yv)
                pa = self.A[v][y0:y0 + h, x0:x0 + w][:, :, None]
                Pv = Sr * self.O[v][y0:y0 + h, x0:x0 + w]
                on = Sr * (1 - pa) + Pv * pa                       # lamba yanik, dizustu acik gorunen
                off = on * (1 - aL) + L[:, :, :3] * aL           # lamba sonuk (taban kare)
                if os.path.exists(ylv):
                    VL = lamba_kes(_oku(ylv))
                    b = VL[:, :, 3:4]
                    off = off * (1 - b) + VL[:, :, :3] * b
                va = V[:, :, 3:4]
                dz = (on * (1 - a7) + F[:, :, :3] * a7)
                dz = dz * (1 - va) + V[:, :, :3] * va              # kapali dizustu gorunen (lamba yanik)
                hedef = np.clip(dz - farki(on, off), 0.0, 1.0)
                # V' renk: hedef = G(1 - va') + V' va'  (va' = V alfasi, karenin icinde)
                vv = np.where(va > 0.02, (hedef - G[:, :, :3] * (1 - va)) / np.maximum(va, 0.02), V[:, :, :3])
                V2 = V.copy()
                V2[:, :, :3] = np.clip(vv, 0.0, 1.0)
                _yaz(V2, self.yol("%s_s_v_%s" % (ad, v)))
            say += 1
        return say

    def yerlesim_yaz(self):
        with open(os.path.join(self.d, "garaj_yerlesim.json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(self.j, fh, indent=2)
            fh.write("\n")

    def canli(self, kodlar=None):
        c = self.j.get("canli") or {}
        say = 0
        degisti = False
        for n in c.get("nesneler") or []:
            if kodlar is not None and n.get("kod") not in kodlar:
                continue
            if not n.get("dosya"):
                continue
            kod = n["kod"]
            x0, y0 = int(round(n["x0"] * self.W)), int(round(n["y0"] * self.H))
            if not os.path.exists(self.yol(kod)) or not os.path.exists(self.yol(kod + "_arka")):
                continue
            N = _oku(self.yol(kod))
            h, w = N.shape[:2]
            Sr = self.S[y0:y0 + h, x0:x0 + w]
            # siluet: nesnenin (ve ön parçanın) sert alfası; duruşta tam bu pikselleri nesne örter, dışı sahnenin kendisi
            ic = N[:, :, 3] > 0.004
            if os.path.exists(self.yol(kod + "_on")):
                ic |= _oku(self.yol(kod + "_on"))[:, :, 3] > 0.004
            # arka: siluetin dışı sahnenin kendisi (gölge yerinde), içi nesnesiz duvar; alfa sert
            B = _oku(self.yol(kod + "_arka"))
            kapsa = _genislet((B[:, :, 3] > 0.02) | ic, 1)
            B[:, :, :3] = np.where(ic[:, :, None], B[:, :, :3], Sr)
            B[:, :, 3] = kapsa.astype(np.float32)
            # u358: siluetin disinda arka sahnenin kendisi; orada sirket rengi katmani (montun yanindaki kaskin kabugu) varsa arka
            # saydam: altindaki taban + boyanan sabit katman gorunur (gri kalmaz). Siluetin icindeki boyanan parca (montun
            # arkasinda kalan kabuk) <kod>_arka_ana / _ikincil'den boyanir; onlar da yalniz siluetin icinde kalir.
            boyali = self.boyali_alfa(x0, y0, B.shape[0], B.shape[1])
            B[:, :, 3] *= np.where(ic, 1.0, 1.0 - boyali)
            _yaz(B, self.yol(kod + "_arka"))
            for ek in ("_ana", "_ikincil"):
                y2 = self.yol(kod + "_arka" + ek)
                if os.path.exists(y2):
                    G = _oku(y2)
                    hh, ww = min(G.shape[0], ic.shape[0]), min(G.shape[1], ic.shape[1])
                    G[:hh, :ww, 3] *= ic[:hh, :ww].astype(np.float32)
                    _yaz(G, y2)
            self.varyantlar(kod + "_arka", B, x0, y0, ic)
            # nesne ve ön parça: kenar (yarı saydam) pikselleri sahnenin kendisi, alfa sert: duruşta taban da varyant da sahneyle
            # birebir aynı; sallanırken bu ince şerit nesneyle döner (toon çizgisi gibi, fark görünmez)
            for son in ("", "_on"):
                yol = self.yol(kod + son)
                if not os.path.exists(yol):
                    continue
                F = _oku(yol)
                sert = F[:, :, 3] > 0.004
                # kenar şeridi: yarı saydamlar ve içeride 2 piksel (sahnede orada toon çizgisi ve gölge kenarı var)
                kenar = sert & ~_daralt(F[:, :, 3] >= 0.98, max(1, int(round(2 * self.s))))
                F[:, :, :3] = np.where(kenar[:, :, None], Sr, F[:, :, :3])
                F[:, :, 3] = sert.astype(np.float32)
                _yaz(F, yol)
                renkler = []
                for ek in ("_ana", "_ikincil"):
                    y2 = self.yol(kod + son + ek)
                    if os.path.exists(y2):   # şirket rengi katmanı: kenar şeridinde boya yok (şerit sahnenin rengi)
                        G = _oku(y2)
                        G[:, :, 3] *= (~kenar).astype(np.float32)
                        renkler.append((G, y2))
                if kod in RENK_KENAR and renkler:
                    # u256: montun kenarı da boyanır (beyaz çizgi kalmasın)
                    _renk_kenar([G for G, _ in renkler], sert, Sr, max(2, int(round(RENK_KENAR[kod] * self.s))))
                for G, y2 in renkler:
                    _yaz(G, y2)
                self.varyantlar(kod + son, F, x0, y0, np.zeros(F.shape[:2], bool))
            if n.get("golge"):
                n["golge"] = False   # sahnenin gölgesi arka katmanda kaldı
                degisti = True
            say += 1
        if degisti:
            c["duzeltSurum"] = SURUM
            self.yerlesim_yaz()
        return say


def duzelt(d, log=print, oku=None, yaz=None, kodlar=None):
    """oku(yol) -> (h, w, 4) yukarıdan aşağı, 0-1; yaz(dizi, yol). Verilmezse PIL. kodlar: yalnız bu eşyalar (kare ya da canlı
    nesne kodu; None: hepsi). Yalnız yeni çizilenler verilmeli: düzeltilmiş dosyayı ikinci kez düzeltmek alfayı 1-2 piksel büyütür."""
    global _OKU, _YAZ
    _OKU, _YAZ = oku, yaz
    try:
        sh = _Sahne(d)
    except Exception as ex:
        log("garaj_kare_duzelt: atlandı (%s): %s" % (d, ex))
        return
    k = sh.kareler(kodlar)
    c = sh.canli(kodlar)
    e = sh.statik_kenar() if kodlar is None or any(x in kodlar for x in RENK_KENAR) else 0
    sn = sh.sonuk_kareler() if kodlar is None or "dizustu" in kodlar or "lamba" in kodlar else 0
    try:   # 23.12: canta karesindeki kopuk ada, sallanan nesnelerin beyaz kenari / arka tonu (hata uretimi durdurmasin)
        kare_ada_temizle(sh, kodlar, log)
        sallanan_duzelt(sh, kodlar, log)
    except Exception as ex:
        log("garaj_kare_duzelt: 23.12 son duzeltmeler atlandi: %s" % ex)
    log("garaj_kare_duzelt: %s: %d kare, %d canlı nesne düzeltildi; sabit renk katmanı kenarı: %d piksel; lamba sönükken dizüstü: %d" % (d, k, c, e, sn))


# ------------------------------------------------------------------ sallanan nesneler: beyaz "hayalet" (23.12)
# Kullanici: "Monta ne zaman tiklasam mont kendisi oynamakla kalmiyor, orijinal hali de arkasinda beyaz olarak sallaniyor;
# sanki bir hayaleti var. Marka tabelasi da ayni." Iki ayri neden, ikisi de dosyalarda:
#  1) KENAR SERIDI: nesnenin (mont, tabela) kenarindaki 2-3 piksellik serit sahnenin kendi rengiyle doldurulur (durusta sahneyle
#     birebir olsun diye) ve sirket rengi katmani o seritte KESILIR. Sahnedeki nesne beyaz (renksiz) cizildigi icin serit beyazdir:
#     nesne sallaninca renkli govdenin cevresinde onunla birlikte donen beyaz bir kenar gorunur (tabelada butun cevre; montta
#     u256'da kismen boyanmisti). Duzeltme: renk katmanlari siluetin kenarina kadar uzatilir (_kenar_boya; koyu parcalar, orn.
#     tabelanin aski demirleri, boyanmaz).
#  2) ARKA KATMAN: nesnenin arkasindaki duvar "nesnesiz" cizilir, yani nesnenin KENDI golgesi olmadan, aydinlik. Nesnenin
#     duvara dusen golgesi ise siluetin disinda, sahnede sabit durur. Nesne yana kayinca arkasindan, golgenin ortasinda, nesne
#     biciminde aydinlik (gece: lambanin beyaz isigi) bir alan cikar: beyaz bir kopya gibi. Duzeltme: arkanin siluet ici, tonu
#     siluetin hemen DISINDAKI sahneye uyacak bicimde ayarlanir (_arka_ton): golge tarafinda golge tonuna iner, aydinlik tarafta
#     ayni kalir; duvarin dokusu (catlak, aski) korunur. Acilan aralik her kenarda yanindaki sahneyle ayni tonda olur.
# Ikisi de durusta gorunmez (arkanin ici nesnenin altinda; serit nesnenin kendi pikselinde). Bir kez uygulanir (yerlesimde
# nesnenin "arkaTon" alani); Blender yeniden cizince kayit yenilenir ve canli() sonunda yeniden uygulanir.
ARKA_TON_SURUM = 1


def _ic_doldur(rgb, ic, kaynak):
    """ic'teki pikselleri kaynak (bool; ic'in disinda) piksellerinden iceri dogru doldurur (komsu ortalamasi, sonra yumusatma)."""
    h, w = ic.shape
    out = np.where(kaynak[:, :, None], rgb, 0.0).astype(np.float32)
    bilinen = kaynak.copy()
    kalan = ic & ~bilinen
    komsu = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    for _ in range(h + w):
        if not kalan.any():
            break
        top = np.zeros((h, w, 3), np.float32)
        say = np.zeros((h, w), np.float32)
        for dy, dx in komsu:
            ys0, ys1 = max(0, dy), min(h, h + dy)
            xs0, xs1 = max(0, dx), min(w, w + dx)
            b = bilinen[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            top[ys0:ys1, xs0:xs1] += out[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx] * b[:, :, None]
            say[ys0:ys1, xs0:xs1] += b
        yeni = kalan & (say > 0)
        if not yeni.any():
            break
        out[yeni] = top[yeni] / say[yeni][:, None]
        bilinen |= yeni
        kalan &= ~yeni
    # ic: komsu ortalamasiyla yumusat (sinir sabit): kenardan kenara yumusak gecis, cizgi kalmaz
    for _ in range(40):
        y = _kutu(out, 1)
        out = np.where((ic & bilinen)[:, :, None], y, out)
    return out, bilinen


def _arka_ton(B, ic, s):
    """Arka katmanin (h, w, 4) siluet icini, tonu siluetin hemen disindaki sahneye uyacak bicimde ayarlar (yerinde). ic: nesnenin
    silueti. Dondurur: degisen piksel sayisi."""
    if not ic.any():
        return 0
    halka = _genislet(ic, max(2, int(round(4 * s)))) & ~ic & (B[:, :, 3] > 0.5)
    if not halka.any():
        return 0
    dolgu, bilinen = _ic_doldur(B[:, :, :3], ic, halka)
    hedef = ic & bilinen
    r = max(2, int(round(7 * s)))
    # ton orani: yumusak (dolgu / arka); doku arkadan. Yumusatma yalniz siluetin icinden (disaridaki golge / esya karismasin)
    m = hedef.astype(np.float32)
    wm = np.maximum(_gauss(m, r), 1e-3)[:, :, None]
    yd = _gauss(dolgu * m[:, :, None], r) / wm
    ya = _gauss(B[:, :, :3] * m[:, :, None], r) / wm
    oran = np.clip(yd / np.maximum(ya, 1.0 / 255.0), 0.15, 1.6)
    yeni = np.clip(B[:, :, :3] * oran, 0.0, 1.0)
    B[:, :, :3] = np.where(hedef[:, :, None], yeni, B[:, :, :3])
    return int(hedef.sum())


def _kenar_boya(katmanlar, sert, Sr, s):
    """Sirket rengi katmanlarini (liste; (h, w, 4), yerinde) nesnenin siluetinin (sert) kenarina kadar uzatir: kenardaki
    boyanmamis, ACIK renkli (sahnede boyanan yuzeyin parlakligina yakin) pikseller en yakin boyali komsunun boyasini alir.
    Koyu parcalar (aski demiri, manset, fermuar) boyanmaz. Dondurur: boyanan piksel sayisi."""
    boyali = np.zeros(sert.shape, bool)
    for G in katmanlar:
        boyali |= G[:, :, 3] > 0.04
    if not boyali.any():
        return 0
    lum = (Sr * LUM).sum(2)
    acik = lum >= 0.6 * float(np.median(lum[boyali & sert])) if (boyali & sert).any() else np.zeros(sert.shape, bool)
    serit = sert & ~_daralt(sert, max(2, int(round(6 * s))))
    return _renk_kenar(katmanlar, serit & acik, Sr, max(3, int(round(8 * s))))


def sallanan_duzelt(sh, kodlar=None, log=print):
    """Diskteki (duzeltilmis) canli nesne katmanlarina yukaridaki iki duzeltmeyi uygular; nesne basina bir kez (arkaTon)."""
    c = sh.j.get("canli") or {}
    say = 0
    for n in c.get("nesneler") or []:
        kod = n.get("kod")
        if (kodlar is not None and kod not in kodlar) or not n.get("dosya") or n.get("tur") != "sallanan":
            continue
        if not os.path.exists(sh.yol(kod)) or not os.path.exists(sh.yol(kod + "_arka")):
            continue
        x0, y0 = int(round(n["x0"] * sh.W)), int(round(n["y0"] * sh.H))
        N = _oku(sh.yol(kod))
        h, w = N.shape[:2]
        Sr = sh.S[y0:y0 + h, x0:x0 + w]
        sert = N[:, :, 3] > 0.004
        # 1) renk katmanlari kenara kadar
        renkler = [(_oku(sh.yol(kod + ek)), sh.yol(kod + ek)) for ek in ("_ana", "_ikincil") if os.path.exists(sh.yol(kod + ek))]
        kb = _kenar_boya([G for G, _ in renkler], sert, Sr, sh.s) if renkler else 0
        if kb:
            for G, y2 in renkler:
                _yaz(G, y2)
        # 2) arka katman ve varyantlari: siluet ici cevredeki sahnenin tonuna (bir kez)
        at = 0
        if int(n.get("arkaTon") or 0) < ARKA_TON_SURUM:
            ic = sert.copy()
            if os.path.exists(sh.yol(kod + "_on")):
                ic |= _oku(sh.yol(kod + "_on"))[:, :, 3] > 0.004
            adlar = [kod + "_arka"] + ["%s_arka_v_%s" % (kod, v) for v in (n.get("varyantlar") or [])]
            for ad in adlar:
                if not os.path.exists(sh.yol(ad)):
                    continue
                B = _oku(sh.yol(ad))
                if B.shape[:2] != ic.shape:
                    continue
                d = _arka_ton(B, ic, sh.s)
                if d:
                    _yaz(B, sh.yol(ad))
                    at += 1
            n["arkaTon"] = ARKA_TON_SURUM
            sh.yerlesim_yaz()
        log("garaj_kare_duzelt: %s: renk kenari %d piksel, arka tonu %d dosya" % (kod, kb, at))
        say += 1
    return say


# 23.12 (kullanici: "canta acikken cantanin sag ustunde minicik bir leke"): canta karelerinde asil parcadan (acilan kapak ve
# agiz) KOPUK kucuk adalar. Karenin alani iki cizimin farkindan cikar (FARK_ALAN); toon cizgisinin iki render arasinda oynadigi
# yerde (cantanin on yuzundeki fermuar ucu, masanin cekmecesi) kucuk bir ada kaliyor, kare orada sahnenin ve sirket rengi
# katmaninin ustune BOYASIZ (gri) render pikseli koyuyordu. kod -> asil parcanin en az bu orani kadar olmayan adalar silinir.
KARE_ADA = {"canta": 0.25}


def _adalar(m):
    """Bagli bilesenler (4 komsu): [(piksel sayisi, maske)] buyukten kucuge. Kucuk maskeler icin (yalniz numpy)."""
    h, w = m.shape
    kalan = m.copy()
    out = []
    while kalan.any():
        y, x = np.argwhere(kalan)[0]
        b = np.zeros((h, w), bool)
        b[y, x] = True
        while True:
            g = b.copy()
            g[1:, :] |= b[:-1, :]
            g[:-1, :] |= b[1:, :]
            g[:, 1:] |= b[:, :-1]
            g[:, :-1] |= b[:, 1:]
            g &= kalan
            if g.sum() == b.sum():
                break
            b = g
        out.append((int(b.sum()), b))
        kalan &= ~b
    out.sort(key=lambda t: -t[0])
    return out


def kare_ada_temizle(sh, kodlar=None, log=print):
    """KARE_ADA karelerinde (ve varyant / renk katmanlarinda) kopuk kucuk adalarin alfasini sifirlar. Tekrar calisinca degismez."""
    say = 0
    for k in ((sh.j.get("canliKare") or {}).get("kareler") or []):
        kod = k.get("kod")
        if kod not in KARE_ADA or (kodlar is not None and kod not in kodlar):
            continue
        for i in range(1, int(k["kare"]) + 1):
            ad = "k_%s_%d" % (kod, i)
            if not os.path.exists(sh.yol(ad)):
                continue
            F = _oku(sh.yol(ad))
            ad_l = _adalar(F[:, :, 3] > 0.02)
            if len(ad_l) < 2:
                continue
            sil = np.zeros(F.shape[:2], bool)
            for n, b in ad_l[1:]:
                if n < KARE_ADA[kod] * ad_l[0][0]:
                    sil |= b
            if not sil.any():
                continue
            sil = _genislet(sil, 1)
            sil &= ~ad_l[0][1]
            yollar = [sh.yol(ad), sh.yol(ad + "_ana"), sh.yol(ad + "_ikincil")] + [sh.yol("%s_v_%s" % (ad, v)) for v in (k.get("varyantlar") or [])]
            for yol in yollar:
                if not os.path.exists(yol):
                    continue
                G = _oku(yol)
                if G.shape[:2] != sil.shape:
                    continue
                G[:, :, 3] = np.where(sil, 0.0, G[:, :, 3])
                _yaz(G, yol)
            say += int(sil.sum())
            log("garaj_kare_duzelt: %s: kopuk ada silindi (%d piksel)" % (ad, int(sil.sum())))
    return say


def sonra(d, log=print):
    """Render'dan ve duzelt()'ten SONRA, yeniden render etmeden uygulanabilen 23.12 duzeltmeleri (duzelt() bunlari kendisi de
    cagirir; eski betikle cizilmis dosyalar icin): python3 garaj_kare_duzelt.py --sonra <Resources/UI/AnaMenuToon>"""
    global _OKU, _YAZ
    _OKU, _YAZ = None, None
    sh = _Sahne(d)
    kare_ada_temizle(sh, log=log)
    sallanan_duzelt(sh, log=log)


def varyant_yenile(d, kod="dizustu", log=print):
    """23.12: yeniden render ETMEDEN, bir karenin (isik karesi: dizustu) isik varyantlarini diskteki DUZELTILMIS karelerden
    yeniden turetir (k_<kod>_<i>_v_*.png ve lamba sonukken k_<kod>_<n>_s*.png). Karenin kendisine (renk, alfa) dokunmaz;
    tekrar calisinca ayni dosyalar. Kullanim: python3 garaj_kare_duzelt.py --varyant-yenile <Resources/UI/AnaMenuToon>"""
    global _OKU, _YAZ
    _OKU, _YAZ = None, None
    sh = _Sahne(d)
    say = 0
    for k in ((sh.j.get("canliKare") or {}).get("kareler") or []):
        if k.get("kod") != kod:
            continue
        x0, y0 = int(round(k["kx0"] * sh.W)), int(round(k["ky0"] * sh.H))
        for i in range(1, int(k["kare"]) + 1):
            ad = "k_%s_%d" % (kod, i)
            if not os.path.exists(sh.yol(ad)):
                continue
            F = _oku(sh.yol(ad))
            Sr = sh.S[y0:y0 + F.shape[0], x0:x0 + F.shape[1]]
            degisen = (np.abs(F[:, :, :3] - Sr).max(2) > 0.03) & (F[:, :, 3] > 0.02)
            sh.varyantlar(ad, F, x0, y0, degisen, ek=kod in ISIK_EK)
            say += 1
    sn = sh.sonuk_kareler() if kod in ("dizustu", "lamba") else 0
    log("garaj_kare_duzelt: %s: %s varyantlari yenilendi: %d kare; lamba sonukken dizustu: %d" % (d, kod, say, sn))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--varyant-yenile":
        for d in sys.argv[2:]:
            varyant_yenile(d)
    elif len(sys.argv) > 1 and sys.argv[1] == "--sonra":   # render yok: canta karesindeki leke, mont / tabela "hayaleti"
        for d in sys.argv[2:]:
            sonra(d)
    else:
        for d in sys.argv[1:]:
            duzelt(d)
