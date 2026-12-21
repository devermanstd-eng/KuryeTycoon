# Kurye Tycoon · Kayıtlı oyunlar ekranı: açıklama yazısının GERÇEKÇİ bez parçası (u380; UiKayitlarBez.cs > gerçekçi hâl,
# anahtar: UiKayitlarSahne.cs > KysBezGercekci). Erman: "Çok düz durdu gözüme, daha gerçekçi bir bez olması lazım."
# Çıktı: Resources/UI/ArayuzToon/bez_kumas_toon.png ve bez_kumas_klasik.png (aynı düzen; ton, kademe ve gölge rengi ayrı).
# Hepsi prosedürel (Blender ve kaynak resim gerekmez): ham pamuk / keten kanvas, elle kesilmiş, kenarları saçaklanmış.
#
# NEDEN TEK RESİM DEĞİL: bezin boyu dile göre değişir (en 130–256, boy 44–132 tasarım px). Dokuma gerilirse iplikler
# uzar; bu yüzden resim dört parçaya ayrıldı, her biri başka türlü eşlenir (hepsi tek dokuda, arayüz kendi ağını kurar):
#   1) KUMAŞ YAPRAĞI (0, 0) 608 × 320: en büyük boyda (288 × 144 tasarım px + çevresinde 8 px pay) bütün bir bez: görünür
#      bezayağı dokuma (çözgü / atkı iplikleri 2 px aralıklı, kalınlığı düzensiz, yer yer kalın: "slub"), lifler, lekeler,
#      kenarlarda dalgalı kesim ve saçak (ipliği çekilmiş uçlar, sarkan birkaç iplik), sağ altta kıvrılmış köşe (arkası
#      görünür). Arayüz bezi bu yapraktan KESER (germez): dört köşeye dayalı dört kopya üst üste, ortada birbirine
#      karışır. Dokuma deseni 4 tasarım pikselinde bir yinelenir, kaydırmalar 4'ün katıdır: iplikler üst üste biner.
#   2) SİLUET (616, 0) 304 × 160 (1×): yaprağın yumuşatılmış alfa kopyası, beyaz: duvardaki gölge (rengi koddan).
#   3) BEYAZ KARE (616, 168) 16 × 16: düz renkli ağlar (harekete bağlı kıvrım gölgesi) için.
#   4) IŞIK HARİTASI (0, 328) 512 × 192: bezin biçiminden (tutturma noktasından inen çapraz gergi kırışıkları, sarkan üst
#      köşeler, kalkık alt köşeler, hafif dalga ve buruşukluk: yükseklik alanı) sahnenin ışığıyla (sağ üstteki lamba)
#      hesaplanan GÖLGE: koyu renk + alfa. Bezin tamamına GERİLİR (yumuşak olduğu için gerilmesi göze batmaz) ve YAZININ
#      ÜSTÜNE çizilir: kırışıkta yazı da kararır. Alfa iki katı yazılır (arayüz renk uzayına göre 0,5 ya da ~1 ile çarpar).
#   5) BASKI YENMESİ (520, 328) 496 × 256: kumaş renginde, ipliklerin tepelerinde alfası yüksek benekler: yazının üstüne
#      çizilince mürekkep dokumaya sinmiş, yer yer yenmiş görünür. Yaprakla aynı iplik fazında, gerilmez.
# Bu ölçüler UiKayitlarBez.cs'teki Kbg* sabitleriyle aynı olmalı.
#
# Kullanım (repo kökünden, Unity'ye gerek yok; numpy, Pillow, opencv-python): python3 Tools/kayitlar_bez_kumas.py [çıktı klasörü]
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "Resources", "UI", "ArayuzToon")

# ---- ölçüler (tasarım px; doku = × K)
K = 2                      # doku pikseli / tasarım pikseli
SS = 3                     # üretimde üst örnekleme (K × SS = 6 px / tasarım px)
Q = K * SS
PAY = 8                    # yaprağın çevresindeki pay (saçak ve yumuşak kenar)
EN0, BOY0 = 288, 144       # yaprağın boyu
P = 2.0                    # iplik aralığı (desen 2 iplikte bir yinelenir: 4 px)
KULAK = 14.0               # sağ alttaki kıvrık köşenin kenarı
DOKU_G, DOKU_Y = 1024, 592
SIL = (616, 0)
BEYAZ = (616, 168, 16)
ISIK = (0, 328, 512, 192)
BASKI = (520, 328, 496, 256)
# sahnenin ışığı: lamba sağ üstte (yerlesim.json > canli > lamba); x sağa, y aşağı, z duvardan dışarı
ISIK_YON = np.array([0.50, -0.60, 0.62], np.float32)
ISIK_YON /= np.linalg.norm(ISIK_YON)

STIL = {
    # kumaş (ışıkta), atkı tonu, leke, gölge rengi, dokuma kabartısı, ışık haritası gücü, kenar çizgisi, siluet yumuşaklığı (tasarım px)
    "klasik": dict(kumas=(216, 203, 176), leke=(120, 96, 66), golge=(34, 25, 20), kabarti=0.28, gozenek=0.18, isik=0.82, kenar=0.16,
                   kenar_renk=(96, 78, 56), sil=1.7, kademe=False, lif=1.0),
    "toon": dict(kumas=(240, 227, 198), leke=(156, 120, 84), golge=(70, 56, 92), kabarti=0.22, gozenek=0.15, isik=1.00, kenar=0.40,
                 kenar_renk=(112, 84, 62), sil=0.8, kademe=True, lif=0.6),
}


def gurultu(rs, bicim, sx, sy=None):
    """Ortalaması 0, sapması 1 yumuşak gürültü (sx / sy: üretim pikselinde yumuşatma)."""
    n = rs.standard_normal(bicim).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sx, sigmaY=sy if sy is not None else sx, borderType=cv2.BORDER_REFLECT)
    return n / max(1e-6, float(n.std()))


def cizgi_gurultu(rs, n, s):
    """Kenar boyunca 0–1 yumuşak gürültü (n örnek, s yumuşatma)."""
    a = rs.standard_normal((1, n)).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), s, sigmaY=0.01, borderType=cv2.BORDER_REFLECT)[0]
    return np.clip(0.5 + 0.36 * a / max(1e-6, float(a.std())), 0, 1)


def yaprak(stil):
    """Kumaş yaprağı: (RGBA float 0–1, üretim çözünürlüğünde: alfa çarpılmamış), iplik tepesi (0–1), tam dokuma maskesi."""
    s = STIL[stil]
    rs = np.random.default_rng(380)
    Wd, Hd = EN0 + 2 * PAY, BOY0 + 2 * PAY
    W, H = Wd * Q, Hd * Q
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X = (xx + 0.5) / Q - PAY
    Y = (yy + 0.5) / Q - PAY

    # ---- bezayağı dokuma: çözgü (dik) ve atkı (yatay) iplikleri, biri ötekinin üstünden / altından
    Xw = X + 0.11 * gurultu(rs, (H, W), 7 * Q, 22 * Q)      # iplikler cetvelle çekilmiş gibi durmasın
    Yw = Y + 0.11 * gurultu(rs, (H, W), 22 * Q, 7 * Q)
    a, b = Xw / P, Yw / P
    i = np.floor(a).astype(np.int32)
    j = np.floor(b).astype(np.int32)
    fx, fy = a - i - 0.5, b - j - 0.5
    ni, nj = int(Wd / P) + 8, int(Hd / P) + 8
    ii, jj = np.clip(i + 6, 0, ni - 1), np.clip(j + 6, 0, nj - 1)
    en_w = rs.uniform(0.80, 1.0, ni).astype(np.float32)      # ipliğin eni (aralığın oranı)
    en_f = rs.uniform(0.80, 1.0, nj).astype(np.float32)
    ton_w = rs.standard_normal(ni).astype(np.float32)
    ton_f = rs.standard_normal(nj).astype(np.float32)
    # slub: iplik boyunca kalınlaşan / açılan yerler (iplik başına ayrı, iplik boyunca yumuşak)
    sl_w = gurultu(rs, (H, ni), 0.01, 9 * Q)
    sl_f = gurultu(rs, (nj, W), 9 * Q, 0.01)
    slw = np.take_along_axis(sl_w, ii, axis=1)
    slf = np.take_along_axis(sl_f, jj, axis=0)
    slw = np.clip(slw - 0.6, 0, 3)                            # yalnız tepeler: ara sıra kalın iplik
    slf = np.clip(slf - 0.6, 0, 3)
    gw = np.clip(en_w[ii] * (1 + 0.16 * slw), 0.7, 1.12)
    gf = np.clip(en_f[jj] * (1 + 0.16 * slf), 0.7, 1.12)
    pw = np.sqrt(np.clip(1 - (2 * fx / gw) ** 2, 0, 1))
    pf = np.sqrt(np.clip(1 - (2 * fy / gf) ** 2, 0, 1))
    tek_i = np.where(i % 2 == 0, 1.0, -1.0).astype(np.float32)
    tek_j = np.where(j % 2 == 0, 1.0, -1.0).astype(np.float32)
    hw = pw * (0.62 + 0.38 * tek_i * np.sin(math.pi * b))
    hf = pf * (0.62 - 0.38 * tek_j * np.sin(math.pi * a))
    tepe = np.maximum(hw, hf)
    cozgu = hw >= hf

    # ---- saçak: kesim çizgisi içe doğru hafif dalgalı; kenara koşut iplikler yer yer çekilmiş, dik iplikler uçları açıkta
    xi = np.clip(((X + PAY) * Q).astype(np.int32), 0, W - 1)
    yi = np.clip(((Y + PAY) * Q).astype(np.int32), 0, H - 1)
    kes = [1.15 * cizgi_gurultu(rs, n, 9 * Q) + 0.25 * cizgi_gurultu(rs, n, 1.2 * Q) for n in (W, W, H, H)]      # üst, alt, sol, sağ
    sac = [0.5 + 2.1 * cizgi_gurultu(rs, n, 3.0 * Q) ** 1.6 for n in (W, W, H, H)]                               # saçağın derinliği
    uc_w = [rs.uniform(-0.5, 1.7, ni).astype(np.float32) ** 1.0 for _ in range(2)]                               # iplik ucu: kesimin ne kadar dışında
    uc_f = [rs.uniform(-0.5, 1.7, nj).astype(np.float32) for _ in range(2)]
    d_ust, d_alt = Y - kes[0][xi], (BOY0 - Y) - kes[1][xi]
    d_sol, d_sag = X - kes[2][yi], (EN0 - X) - kes[3][yi]
    tam = (d_ust > sac[0][xi]) & (d_alt > sac[1][xi]) & (d_sol > sac[2][yi]) & (d_sag > sac[3][yi])
    # saçak iplikleri: ince, ucuna doğru biraz yana açılır
    ac_w = rs.uniform(-0.22, 0.22, ni).astype(np.float32)
    ac_f = rs.uniform(-0.22, 0.22, nj).astype(np.float32)
    dis_y = np.maximum(np.maximum(sac[0][xi] - d_ust, sac[1][xi] - d_alt), 0)
    dis_x = np.maximum(np.maximum(sac[2][yi] - d_sol, sac[3][yi] - d_sag), 0)
    ince_w = np.sqrt(np.clip(1 - ((fx + ac_w[ii] * dis_y * 0.5) / 0.27) ** 2, 0, 1))
    ince_f = np.sqrt(np.clip(1 - ((fy + ac_f[jj] * dis_x * 0.5) / 0.27) ** 2, 0, 1))
    yan_tam = (d_sol > sac[2][yi]) & (d_sag > sac[3][yi])
    dik_tam = (d_ust > sac[0][xi]) & (d_alt > sac[1][xi])
    sacak_w = (~dik_tam) & yan_tam & (d_ust > -uc_w[0][ii]) & (d_alt > -uc_w[1][ii]) & (ince_w > 0.05)
    sacak_f = (~yan_tam) & dik_tam & (d_sol > -uc_f[0][jj]) & (d_sag > -uc_f[1][jj]) & (ince_f > 0.05)
    alfa = (tam | sacak_w | sacak_f).astype(np.float32)

    # ---- dokumanın ışığı: iplik kabartısından normal, sahnenin ışığıyla
    yuk = cv2.GaussianBlur(tepe, (0, 0), 1.0)
    gy, gx = np.gradient(yuk)
    egim = 0.42 * Q                                         # iplik yüksekliği ~0,42 tasarım px
    nx, ny = -gx * egim, -gy * egim
    ndl = (nx * ISIK_YON[0] + ny * ISIK_YON[1] + ISIK_YON[2]) / np.sqrt(nx * nx + ny * ny + 1) / ISIK_YON[2]
    kab = np.clip(1 + s["kabarti"] * (ndl - 1), 0.5, 1.22)
    bosluk = np.clip(1 - tepe / 0.42, 0, 1)                 # ipliklerin arası: gölgeli gözenek
    kab *= 1 - s["gozenek"] * bosluk
    kab /= float(kab[tam].mean())                           # ortalama ton kumaşın rengi kalsın

    # ---- renk: ham kanvas; iplikten ipliğe ton, slub açık, lif pürüzü, çözgü / atkı farkı
    lif = np.where(cozgu, gurultu(rs, (H, W), 0.45 * Q, 3.0 * Q), gurultu(rs, (H, W), 3.0 * Q, 0.45 * Q))
    ince_lif = gurultu(rs, (H, W), 0.9)
    ton = 1 + np.where(cozgu, 0.040 * ton_w[ii] + 0.030 * slw, 0.040 * ton_f[jj] + 0.030 * slf - 0.022)
    ton *= 1 + s["lif"] * (0.030 * lif + 0.020 * ince_lif)
    ton *= 1 + 0.022 * gurultu(rs, (H, W), 26 * Q)          # genel alacalık
    renk = np.array(s["kumas"], np.float32)[None, None, :] / 255.0
    rgb = renk * (ton * kab)[..., None]
    # atkı biraz daha sıcak, çözgü biraz daha gri (doğal iplik)
    rgb[..., 2] *= np.where(cozgu, 1.012, 0.972)
    rgb[..., 0] *= np.where(cozgu, 0.994, 1.008)

    # saçak iplikleri: yuvarlak tek iplik, uçları açılmış (biraz açık)
    for m, ince, tn in ((sacak_w & ~tam, ince_w, ton_w[ii]), (sacak_f & ~tam, ince_f, ton_f[jj])):
        v = (0.70 + 0.34 * ince) * (1 + 0.04 * tn) * 1.03
        for c in range(3):
            rgb[..., c] = np.where(m, renk[0, 0, c] * v, rgb[..., c])

    # ---- lekeler ve eskime (garaj): yağ / pas lekeleri, kenarlarda kir, soluk halkalar
    leke = np.zeros((H, W), np.float32)
    for (lx, ly, r, guc) in ((34, BOY0 - 20, 15, 0.24), (EN0 - 52, 15, 10, 0.17), (EN0 - 34, BOY0 - 44, 7, 0.13), (70, 22, 6, 0.10)):
        d = np.hypot((X - lx) * (1 + 0.25 * gurultu(rs, (H, W), 9 * Q)), (Y - ly) * 1.25) / r
        leke += guc * (np.clip(1 - d, 0, 1) ** 0.6 * 0.6 + np.exp(-((d - 0.92) / 0.10) ** 2) * 0.55)     # içi + koyu kenar halkası
    kenar_kir = np.exp(-np.minimum(np.minimum(d_ust, d_alt * 0.7), np.minimum(d_sol, d_sag)) / 5.0)
    leke += 0.09 * kenar_kir * (0.6 + 0.4 * gurultu(rs, (H, W), 6 * Q))
    leke += 0.045 * np.clip(gurultu(rs, (H, W), 12 * Q) - 0.5, 0, 2)            # dağınık soluk kir
    benek = np.clip(gurultu(rs, (H, W), 0.7 * Q) - 2.6, 0, 1.5)                 # ufak koyu benekler (toz, talaş)
    leke += 0.16 * cv2.GaussianBlur(benek, (0, 0), 0.5 * Q)
    leke = np.clip(leke, 0, 0.45)[..., None]
    lr = np.array(s["leke"], np.float32)[None, None, :] / 255.0
    rgb = rgb * (1 - leke) + rgb * lr * 1.25 * leke

    # ---- kıvrık köşe (sağ alt): kat çizgisi (EN0 - KULAK, BOY0) – (EN0, BOY0 - KULAK); ötesi kesilir, arkası öne katlanır
    c0 = EN0 + BOY0 - KULAK
    ote = X + Y - c0                                         # > 0: kat çizgisinin ötesi (kesilen üçgen)
    kes_m = np.clip(0.5 - ote * Q / math.sqrt(2), 0, 1)      # kenarı yumuşak
    # kanat: kesilen üçgenin kat çizgisine göre aynası; arka yüz (lekesiz, bir ton koyu), biraz kabarık (tam yatmamış)
    mx = ((c0 - Y) + PAY) * Q - 0.5
    my = ((c0 - X) + PAY) * Q - 0.5
    ayna = cv2.remap(np.dstack([rgb, alfa]), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    kanat_a = ayna[..., 3] * np.clip(0.5 - ote * Q / math.sqrt(2), 0, 1) * (ote > -KULAK * 1.5)
    uzak = np.clip(-ote / (KULAK * 0.9), 0, 1)               # kat çizgisinden uzaklık (0 çizgide, 1 kanadın ucunda)
    kanat_ton = 0.80 + 0.20 * np.sin(np.clip(uzak * 1.6, 0, 1) * math.pi * 0.5) - 0.10 * uzak * uzak     # katta koyu, sırtında açık
    if s["kademe"]:
        kanat_ton = np.where(kanat_ton > 0.9, 0.96, 0.86)
    kanat_rgb = np.clip(ayna[..., :3] * 1.0 * kanat_ton[..., None], 0, 1)
    # kanadın kumaşa düşen gölgesi (ışık sağ üstten: gölge sola aşağı)
    kg = cv2.GaussianBlur(kanat_a, (0, 0), 0.9 * Q)
    kg = np.roll(np.roll(kg, int(-1.5 * Q), axis=1), int(1.3 * Q), axis=0)
    gr = np.array(s["golge"], np.float32)[None, None, :] / 255.0
    kga = (0.60 * kg)[..., None]
    rgb = rgb * (1 - kga) + gr * kga
    alfa = alfa * kes_m
    rgb = rgb * (1 - kanat_a[..., None]) + kanat_rgb * kanat_a[..., None]
    alfa = np.maximum(alfa, kanat_a)

    return np.dstack([np.clip(rgb, 0, 1), alfa]), np.clip((tepe - 0.45) / 0.55, 0, 1), tam, (X, Y)


def sarkan_iplikler(stil, w, h):
    """Kenarlardan sarkan birkaç uzun iplik (doku çözünürlüğünde RGBA)."""
    s = STIL[stil]
    rs = np.random.default_rng(77)
    k = K * 4
    im = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    acik = tuple(int(min(255, c * 1.02)) for c in s["kumas"])
    koyu = tuple(int(c * 0.66) for c in s["kumas"])

    def iplik(x, y, yon, boy, kivrim):
        n = 14
        pts = []
        for q in range(n + 1):
            t = q / n
            ox = kivrim * math.sin(t * 2.6 + yon[0]) * t * boy * 0.5
            px = x + yon[0] * boy * t + (-yon[1]) * ox + 0.6 * t * t * boy * (0.0 if abs(yon[1]) > 0.5 else 0.0)
            py = y + yon[1] * boy * t + yon[0] * ox + (0.35 * t * t * boy if abs(yon[0]) > 0.5 else 0.0)     # yana çıkan iplik ağırlıkla aşağı eğilir
            pts.append(((px + PAY) * k, (py + PAY) * k))
        d.line([(p[0] - 0.22 * k, p[1] + 0.22 * k) for p in pts], fill=koyu + (150,), width=max(1, int(0.55 * k)), joint="curve")
        d.line(pts, fill=acik + (235,), width=max(1, int(0.5 * k)), joint="curve")

    for (x, y, yon, boy, kv) in ((38.0, BOY0 - 0.4, (0.10, 1.0), 6.2, 0.5), (EN0 - 96.0, BOY0 - 0.4, (-0.16, 1.0), 4.6, -0.7),
                                 (EN0 - 40.0, BOY0 - 0.5, (0.06, 1.0), 5.4, 0.6), (112.0, BOY0 - 0.3, (0.2, 1.0), 3.6, 0.4),
                                 (0.5, BOY0 - 40.0, (-1.0, 0.25), 4.4, 0.5), (EN0 - 0.5, 30.0, (1.0, 0.2), 3.8, -0.5),
                                 (60.0, 0.6, (0.3, -1.0), 3.0, 0.8), (EN0 - 70.0, 0.6, (-0.25, -1.0), 2.6, -0.6)):
        iplik(x, y, yon, boy, kv)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def kucult(a, oran):
    """Alan ortalamasıyla küçültme; renk alfayla ağırlıklı (kenarda koyu saçak olmasın). a: (H, W, 4) 0–1."""
    h, w = a.shape[0] // oran, a.shape[1] // oran
    on = a.copy()
    on[..., :3] *= on[..., 3:4]
    on = cv2.resize(on, (w, h), interpolation=cv2.INTER_AREA)
    al = on[..., 3:4]
    on[..., :3] = np.where(al > 1e-4, on[..., :3] / np.maximum(al, 1e-4), 0)
    return on


def isik_haritasi(stil):
    """Bezin biçiminin gölgesi (512 × 192; bezin tamamına gerilir). Yükseklik alanı tasarım pikselinde, 256 × 96'lık beze göre."""
    s = STIL[stil]
    rs = np.random.default_rng(4242)
    w, h = ISIK[2], ISIK[3]
    g0, h0 = 256.0, 96.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = (xx + 0.5) / w * g0
    y = (yy + 0.5) / h * h0
    px = 2.0                                                # harita pikseli / tasarım pikseli
    u = (x - g0 / 2) / (g0 / 2)
    v = y / h0
    au = np.abs(u)
    r = np.hypot(x - g0 / 2, y)
    z = 3.4 * au ** 2.2 * (1 - v) ** 1.3                    # üst köşeler duvardan öne sarkar
    z += 2.2 * au ** 3 * v ** 3                             # alt köşeler hafif kalkık
    # tutturma noktasından aşağı ışınsal gergi kırışıkları (her yanda iki çapraz kırışık; iki yan birbirinin aynası değil)
    aci = np.arctan2(y, np.maximum(np.abs(x - g0 / 2), 1e-3))
    for yon, liste in ((-1, ((0.34, 1.35, 0.065), (0.92, 1.00, 0.090))),
                       (1, ((0.46, 1.10, 0.075), (1.04, 1.15, 0.080)))):
        yan = (u * yon > 0)
        for a0, guc, en in liste:
            govde = np.clip(r / 16.0, 0, 1) ** 1.2 * np.exp(-r / 150.0)
            # kırışık sırtı: bir yanı dik, öbür yanı yatık (keskin kat izi gibi okunur)
            da = (aci - a0 - 0.09 * np.sin(r * 0.035 + a0 * 9) - 0.0009 * r) / en
            z += yan * guc * govde * np.exp(-da * da) * (1 + 0.35 * np.tanh(da * 2))
    # yelpaze gibi açılan yumuşak dökümler ve genel dalga
    fi = np.arctan2(x - g0 / 2, y + 12.0)
    z += 0.50 * np.sin(fi * 3.4 + 0.8) * np.clip(r / 110.0, 0, 1)
    z += 0.42 * gurultu(rs, (h, w), 22 * px)
    # ince buruşukluk: keskin vadiler (yıkanmış, katlanıp açılmış bez)
    n1 = gurultu(rs, (h, w), 4.2 * px)
    n2 = gurultu(rs, (h, w), 2.0 * px)
    z += -0.085 * np.abs(n1) - 0.03 * np.abs(n2)
    # eski kat izi: bir kez ortadan katlanmış (dikey, tam ortada değil)
    z += -0.20 * np.exp(-((x - g0 * 0.335 - 1.2 * np.sin(y * 0.09)) / 1.3) ** 2)
    z += 0.14 * np.exp(-((x - g0 * 0.69 - 1.0 * np.sin(y * 0.07 + 2)) / 1.6) ** 2)
    z = cv2.GaussianBlur(z, (0, 0), 0.9)
    gy, gx = np.gradient(z)
    egim = 2.4 * px
    nx, ny = -gx * egim, -gy * egim
    ndl = (nx * ISIK_YON[0] + ny * ISIK_YON[1] + ISIK_YON[2]) / np.sqrt(nx * nx + ny * ny + 1) / ISIK_YON[2]
    ust = float(np.percentile(ndl, 93))
    koyu = np.clip(1 - ndl / ust, 0, 1) * s["isik"]
    # çukurlar biraz daha koyu (kendi gölgesi)
    cukur = cv2.GaussianBlur(z, (0, 0), 7 * px) - z
    koyu += 0.035 * np.clip(cukur / 0.5, 0, 1.5)
    if s["kademe"]:
        # toon: sahnenin kademeli gölge diline yakın, ama yumuşak: iki kademe, geçişleri kısa
        ys = cv2.GaussianBlur(koyu, (0, 0), 1.2)
        e1, e2 = float(np.percentile(ys, 62)), float(np.percentile(ys, 90))
        k1 = np.clip((ys - e1) / 0.022 + 0.5, 0, 1)
        k2 = np.clip((ys - e2) / 0.030 + 0.5, 0, 1)
        koyu = 0.30 * koyu + 0.055 * k1 + 0.085 * k2
    koyu = np.clip(koyu, 0, 0.34)
    # kenarda solma (ağ bezin dikdörtgeninde biter; kenar çizgisi görünmesin)
    kenar = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    koyu *= np.clip((kenar - 0.5) / 3.0, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = np.array(s["golge"], np.float32)[None, None, :] / 255.0
    out[..., 3] = np.clip(koyu * 2.0, 0, 1)                 # alfa iki katı (bkz. dosya başı)
    return out


def uret(stil):
    s = STIL[stil]
    a, tepe, tam, (X, Y) = yaprak(stil)
    yap = kucult(a, SS)                                     # 608 × 320
    hy, wy = yap.shape[:2]
    # sarkan iplikler (yaprağın altına / üstüne: bezin dışına taşan uçlar)
    ip = sarkan_iplikler(stil, wy, hy)
    ia = ip[..., 3:4] * (1 - 0.0)
    yap[..., :3] = yap[..., :3] * (1 - ia) + ip[..., :3] * ia
    yap[..., 3] = np.maximum(yap[..., 3], ip[..., 3])
    # kenar çizgisi: toon'da ince koyu kontur, klasikte kumaşın kalınlığı (hafif)
    al = yap[..., 3]
    ic = cv2.erode(al, np.ones((3, 3), np.uint8))
    kn = np.clip(al - ic, 0, 1) * (al > 0.5)
    kn = (kn * s["kenar"])[..., None]
    yap[..., :3] = yap[..., :3] * (1 - kn) + np.array(s["kenar_renk"], np.float32)[None, None, :] / 255.0 * kn

    atlas = np.zeros((DOKU_Y, DOKU_G, 4), np.float32)
    atlas[..., :3] = np.array(s["kumas"], np.float32)[None, None, :] / 255.0
    atlas[0:hy, 0:wy] = np.where(yap[..., 3:4] > 1e-3, yap, np.dstack([atlas[0:hy, 0:wy, :3], yap[..., 3]]))

    # siluet (1×): yaprağın alfası, yumuşak
    sil = cv2.resize(yap[..., 3], (wy // K, hy // K), interpolation=cv2.INTER_AREA)
    sil = cv2.GaussianBlur(sil, (0, 0), s["sil"])
    atlas[SIL[1]:SIL[1] + sil.shape[0], SIL[0]:SIL[0] + sil.shape[1], :3] = 1.0
    atlas[SIL[1]:SIL[1] + sil.shape[0], SIL[0]:SIL[0] + sil.shape[1], 3] = sil
    atlas[SIL[1] + sil.shape[0]:SIL[1] + sil.shape[0] + 8, SIL[0]:SIL[0] + sil.shape[1], :3] = 1.0
    # beyaz kare
    bx, by, bb = BEYAZ
    atlas[by:by + bb, bx:bx + bb] = 1.0
    # ışık haritası
    ix, iy, iw, ih = ISIK
    atlas[iy - 4:iy + ih + 4, ix:ix + iw + 4, :3] = np.array(s["golge"], np.float32)[None, None, :] / 255.0
    atlas[iy - 4:iy + ih + 4, ix:ix + iw + 4, 3] = 0
    atlas[iy:iy + ih, ix:ix + iw] = isik_haritasi(stil)
    # baskı yenmesi: yaprağın sol üst köşesiyle aynı iplik fazı (bezin (0, 0)'ından başlar)
    px, py, pw, ph = BASKI
    rs = np.random.default_rng(9)
    t = tepe[PAY * Q:PAY * Q + ph * SS, PAY * Q:PAY * Q + pw * SS]
    yenme = 0.04 + 0.30 * t ** 1.5 * (0.55 + 0.45 * np.clip(0.5 + 0.5 * gurultu(rs, t.shape, 1.2 * Q), 0, 1))
    asinma = np.clip(gurultu(rs, t.shape, 7 * Q) - 1.1, 0, 1.2)             # yer yer hafif silinmiş baskı
    yenme = yenme * (1 + 0.7 * asinma) + 0.05 * asinma
    yenme += 0.30 * np.clip(gurultu(rs, t.shape, 0.5 * Q) - 1.9, 0, 1)      # mürekkebin tutmadığı benekler
    yenme = cv2.resize(np.clip(yenme, 0, 0.7), (pw, ph), interpolation=cv2.INTER_AREA)
    atlas[py:py + ph, px:px + pw, :3] = yap[PAY * K:PAY * K + ph, PAY * K:PAY * K + pw, :3]
    atlas[py:py + ph, px:px + pw, 3] = yenme

    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, "bez_kumas_%s.png" % stil)
    Image.fromarray(np.clip(atlas * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGBA").save(yol, optimize=True)
    print("yazıldı:", yol, DOKU_G, "x", DOKU_Y, os.path.getsize(yol) // 1024, "KB")


if __name__ == "__main__":
    for st in ("toon", "klasik"):
        uret(st)
