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
ISIK_KODLARI = ("lamba",)   # isik degisimi kareleri (alan farka gore)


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

    def varyantlar(self, ad, F, x0, y0, degisen, alt=None):
        """ad_v_<v>.png: renk = F x oran (değişen yerde komşudan), alfa = F alfası x yama alfası. alt (v -> (h, w, 3)): verilirse
        kenar tam örtücü (yukarıdaki açıklama). Döndürür: {v: varyantın rengi (alt verilmişse karışık hali)}."""
        h, w = F.shape[:2]
        bolge = _genislet(degisen, max(1, int(round(2 * self.s))))
        out = {}
        for v in self.O:
            yol = self.yol("%s_v_%s" % (ad, v))
            if not os.path.exists(yol):
                continue
            o = self.O[v][y0:y0 + h, x0:x0 + w]
            a = self.A[v][y0:y0 + h, x0:x0 + w]
            gec = a > 0.02
            o2 = _doldur(o, bolge & gec, gec)
            # yeri değişen parçada (açılan kapak) komşudan gelen oranın rengi yarıya iner: arkadaki duvarın / masanın renkli
            # ışığı parçaya olduğundan doygun (mavi) vurmasın; parlaklığı kalır
            lum = (o2 * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
            o2 = np.where((bolge & gec)[:, :, None], lum + 0.5 * (o2 - lum), o2)
            V = np.zeros((h, w, 4), np.float32)
            renk = np.clip(F[:, :, :3] * o2, 0.0, 1.0)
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
                if k.get("kod") in ISIK_KODLARI:
                    # isik degisimi (lamba): yalniz farkin yumusatilmisi belirgin olan yer (abajur ve isik havuzu); dikdortgen
                    # genis oldugu icin toon cizgisinin gurultusu baska esyalarin (mont, bisiklet) ustune binmesin
                    fark = np.abs(F[:, :, :3] - Sr).max(2) * (w_eski > 0.004)
                    m = _gauss(fark, max(2, int(round(5 * self.s)))) > 0.012
                    m = _genislet(m, max(2, int(round(4 * self.s))))
                else:
                    yakin = _yakin(w_eski, self.s)
                    m = (w_eski > 0.12) & yakin
                    m = _genislet(m, max(1, int(round(1.5 * self.s))))
                yeni = m.astype(np.float32)
                # alfa sıfırlanan yerde renk sahneye döner (sert kenarda dikiş olmasın)
                F[:, :, :3] = np.where((w_eski > 0.004)[:, :, None], F[:, :, :3], Sr)
                F[:, :, 3] = yeni
                _yaz(F, self.yol(ad))
                for son in ("_ana", "_ikincil"):
                    yol = self.yol(ad + son)
                    if os.path.exists(yol):
                        G = _oku(yol)
                        maske = np.where(w_eski > 0.02, G[:, :, 3] / np.maximum(w_eski, 1e-3), 0.0)
                        G[:, :, 3] = np.clip(maske, 0.0, 1.0) * yeni
                        _yaz(G, yol)
                degisen = (np.abs(F[:, :, :3] - Sr).max(2) > 0.03) & (yeni > 0.02)
                self.varyantlar(ad, F, x0, y0, degisen)
                say += 1
        return say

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
            _yaz(B, self.yol(kod + "_arka"))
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
                for ek in ("_ana", "_ikincil"):
                    y2 = self.yol(kod + son + ek)
                    if os.path.exists(y2):   # şirket rengi katmanı: kenar şeridinde boya yok (şerit sahnenin rengi)
                        G = _oku(y2)
                        G[:, :, 3] *= (~kenar).astype(np.float32)
                        _yaz(G, y2)
                self.varyantlar(kod + son, F, x0, y0, np.zeros(F.shape[:2], bool))
            if n.get("golge"):
                n["golge"] = False   # sahnenin gölgesi arka katmanda kaldı
                degisti = True
            say += 1
        if degisti:
            c["duzeltSurum"] = SURUM
            yol = os.path.join(self.d, "garaj_yerlesim.json")
            with open(yol, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(self.j, fh, indent=2)
                fh.write("\n")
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
    log("garaj_kare_duzelt: %s: %d kare, %d canlı nesne düzeltildi" % (d, k, c))


if __name__ == "__main__":
    for d in sys.argv[1:]:
        duzelt(d)
