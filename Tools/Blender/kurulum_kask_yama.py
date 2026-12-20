#!/usr/bin/env python3
"""
Kurulum sahnesi: askidaki KASKIN sabit yamasi (u249). Blender gerektirmez; duz python3 + numpy + Pillow.

Neden: arayuz montu sallarken sahne resmini ag olarak buker (Scripts/UI/Arayuz/UiKurulumMont.cs). Kask montun hemen
saginda, kendi kancasinda asili; agin bukulme bolgesine girdigi icin montla birlikte sallaniyordu. Bu arac her render
klasoru (Resources/UI/Kurulum ve Resources/UI/KurulumToon) icin:
  kask_yama.png  : kaskin bolgesi sahne.png'den (RGB), alfa = bolge x (1 - mont maskesi). Arayuz bunu mont sallanirken
                   agin USTUNE sabit cizer: kask, kayislari, golgesi ve arkasindaki duvar kimildamaz; montun pikselleri
                   (alfa 0) agdan gelir.
  kask_yama.json : yamanin sahnedeki yeri (0-1) ve "tutma" izgarasi (2 px'lik hucreler, 0-1): agin bukulmesi bu
                   oranda bastirilir (1: hic kimildamaz). Yamanin yumusatilmis alfasi: montun kenari yumusakca gecer,
                   kaskin agdaki kopyasi yerinden oynamaz (yamanin kenarinda hayalet kalmaz).
  kask_yama_ana.png / kask_yama_ikincil.png (u358: kabuk sirket ana rengi): ayni bolgede katman_ana / katman_ikincil'in
                   pikselleri (gri isik), alfa = katmanin alfasi x yamanin alfasi. Arayuz kask_yama.png'nin ustunde sirket
                   rengiyle boyar (bos cikan yazilmaz, eskisi silinir).
Mont maskesi: montun sahnede GORUNEN kaplamasi = mont_katman.png alfasi x (1 - mont_kask.png alfasi) (mont katmani,
yerlesim.json > montKatman; u358'den beri kask da ANA oldugu icin boyanan katmanlarin alfasi montu kasktan ayirmaz). Mont
katmani yoksa eski yol: katman_ana / katman_ikincil'in alfasi (o zaman kaskin kabugu da maskeye girer: uyari yazilir).
Kaskin yeri kurulum_sahne.py'deki kask_ciz geometrisinin (KASK_MERKEZ / KASK_DONUS; u358 yol kaski) kamera izdusumu
(asagidaki KASK_* kutusu; kutunun 8 kosesi izdusurulur): oradaki yer ya da olcu degisirse burayi da guncelle.

Calistirma (repo kokunden, Kurulum sahnesi her yeniden render edildikten sonra; Unity'de Kurye Tycoon > Blender >
"Kurulum sahnesini uret" ve "(toon deneme)" sonrasi):
    python3 Tools/Blender/kurulum_kask_yama.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image

KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
KLASORLER = ("Resources/UI/Kurulum", "Resources/UI/KurulumToon")

# kurulum_sahne.py ile ayni kamera (KAM_*, TW, A_UST) ve kask (u358 kask_ciz: dunyada siperlik ucundan arka ayar carkina,
# kabugun tepesinden / kuyruk kaburgalarindan tokanin altina; u358b: KASK_MERKEZ = (-2.205, -0.128, 1.780))
KAM_X, KAM_Y, KAM_Z = -0.65, -6.5, 1.5
TW, A_UST = 0.985, 0.20
TH = TW * 9.0 / 16.0
KASK_X0, KASK_X1 = -2.376, -2.052       # siperligin ucu .. arka cark / kuyruk
KASK_Y0, KASK_Y1 = -0.236, -0.020       # kamera yani .. duvar yani
KASK_Z0, KASK_Z1 = 1.596, 1.905         # tokanin alti .. kabugun tepesi
PAY = 16              # px (1080 yukseklikte): kaskin cevresinde sabit kalan duvar payi
KENAR = 16            # px: yamanin dis kenarinda yumusak gecis
TUTMA_HUCRE = 2      # px: tutma izgarasinin hucresi
TUTMA_BULANIK = 4    # px: tutmanin yumusatilmasi (mont kenarinda)


def resimde(x, y, z):
    t = y - KAM_Y
    return (0.5 + (x - KAM_X) / (TW * t), (A_UST - (z - KAM_Z) / t) / TH)


def bulanik(a, r):
    """Kutu bulaniklastirma (3 gecis ~ Gauss), kenarlar uzatilir."""
    if r <= 0:
        return a
    k = 2 * r + 1
    for _ in range(3):
        p = np.pad(a, ((r, r), (r, r)), mode='edge')
        c = np.pad(np.cumsum(np.cumsum(p, 0), 1), ((1, 0), (1, 0)))
        a = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / float(k * k)
    return a


def isle(klasor):
    d = os.path.join(KOK, klasor)
    sahne_yol = os.path.join(d, "sahne.png")
    yer_yol = os.path.join(d, "yerlesim.json")
    if not (os.path.isfile(sahne_yol) and os.path.isfile(yer_yol)):
        print("atlandi (sahne.png / yerlesim.json yok):", klasor)
        return False
    sahne = np.asarray(Image.open(sahne_yol).convert("RGB")).astype(np.float32) / 255.0
    H, W = sahne.shape[:2]
    s = H / 1080.0
    yer = json.load(open(yer_yol, encoding="utf-8"))

    # montun maskesi: montun gorunen kaplamasi (mont katmanindan; yoksa boyanan katmanlarin alfasi), sahnedeki yerinde
    mont = np.zeros((H, W), dtype=np.float32)
    mk = yer.get("montKatman") or {}
    mk_yol, kk_yol = os.path.join(d, "mont_katman.png"), os.path.join(d, "mont_kask.png")
    if mk and os.path.isfile(mk_yol):
        a = np.asarray(Image.open(mk_yol).convert("RGBA"))[:, :, 3].astype(np.float32) / 255.0
        if mk.get("kask") and os.path.isfile(kk_yol):
            ka = np.asarray(Image.open(kk_yol).convert("RGBA"))[:, :, 3].astype(np.float32) / 255.0
            hh, ww = min(a.shape[0], ka.shape[0]), min(a.shape[1], ka.shape[1])
            a = a[:hh, :ww] * (1.0 - ka[:hh, :ww])
        x0, y0 = int(round(mk["x0"] * W)), int(round(mk["y0"] * H))
        h, w = min(a.shape[0], H - y0), min(a.shape[1], W - x0)
        mont[y0:y0 + h, x0:x0 + w] = a[:h, :w]
    else:
        print("UYARI: mont katmani yok (%s): mont maskesi boyanan katmanlardan, kaskin kabugu da maskeye girer" % klasor)
        for k in yer.get("katmanlar", []):
            yol = os.path.join(d, "katman_%s.png" % k["kod"])
            if not os.path.isfile(yol):
                continue
            a = np.asarray(Image.open(yol).convert("RGBA"))[:, :, 3].astype(np.float32) / 255.0
            x0, y0 = int(round(k["x0"] * W)), int(round(k["y0"] * H))
            h, w = min(a.shape[0], H - y0), min(a.shape[1], W - x0)
            mont[y0:y0 + h, x0:x0 + w] = np.maximum(mont[y0:y0 + h, x0:x0 + w], a[:h, :w])

    # kaskin dikdortgeni (kutunun 8 kosesinin izdusumu + pay)
    kose = [resimde(x, y, z) for x in (KASK_X0, KASK_X1) for y in (KASK_Y0, KASK_Y1) for z in (KASK_Z0, KASK_Z1)]
    u0, u1 = min(k[0] for k in kose), max(k[0] for k in kose)
    v0, v1 = min(k[1] for k in kose), max(k[1] for k in kose)
    pay = PAY * s
    x0, x1 = int(np.floor(u0 * W - pay)), int(np.ceil(u1 * W + pay))
    y0, y1 = int(np.floor(v0 * H - pay)), int(np.ceil(v1 * H + pay))
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    h, w = y1 - y0, x1 - x0

    # bolge: icte 1, dis kenarda KENAR px'te 0'a iner; montun piksellerinde 0
    ys = np.minimum(np.arange(h), np.arange(h)[::-1]).astype(np.float32)[:, None]
    xs = np.minimum(np.arange(w), np.arange(w)[::-1]).astype(np.float32)[None, :]
    bolge = np.clip((np.minimum(ys, xs) + 0.5) / (KENAR * s), 0.0, 1.0)
    bolge = bolge * bolge * (3.0 - 2.0 * bolge)
    alfa = bolge * (1.0 - mont[y0:y1, x0:x1])

    cik = np.zeros((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = sahne[y0:y1, x0:x1]
    cik[:, :, 3] = alfa
    Image.fromarray(np.clip(cik * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(d, "kask_yama.png"))

    # u358: kaskin boyanan parcalari (kabuk: ana): katman_<kod>.png'nin bu bolgedeki pikselleri, alfa x yamanin alfasi
    boyali = {}
    for k in yer.get("katmanlar", []):
        kod = "ana" if int(k.get("renk", 0)) == 0 else "ikincil"
        yol = os.path.join(d, "katman_%s.png" % k["kod"])
        if not os.path.isfile(yol):
            continue
        kat = np.asarray(Image.open(yol).convert("RGBA")).astype(np.float32) / 255.0
        kx0, ky0 = int(round(k["x0"] * W)), int(round(k["y0"] * H))
        tam = np.zeros((h, w, 4), dtype=np.float32)
        # katmanin yamayla kesisen kismi
        ax0, ay0 = max(x0, kx0), max(y0, ky0)
        ax1, ay1 = min(x1, kx0 + kat.shape[1]), min(y1, ky0 + kat.shape[0])
        if ax1 > ax0 and ay1 > ay0:
            tam[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] = kat[ay0 - ky0:ay1 - ky0, ax0 - kx0:ax1 - kx0]
        tam[:, :, 3] *= alfa
        boyali[kod] = np.maximum(boyali[kod], tam) if kod in boyali else tam
    for kod in ("ana", "ikincil"):
        hedef = os.path.join(d, "kask_yama_%s.png" % kod)
        b = boyali.get(kod)
        if b is None or float(b[:, :, 3].max()) < 0.02:
            for eski in (hedef, hedef + ".meta"):
                if os.path.isfile(eski):
                    os.remove(eski)
            continue
        Image.fromarray(np.clip(b * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGBA").save(hedef)
        print("yazildi:", klasor, os.path.basename(hedef))

    # tutma izgarasi: yumusatilmis alfa, TUTMA_HUCRE px'lik hucrelerin ortalamasi (ustten asagi, soldan saga)
    tut = bulanik(alfa, max(1, int(round(TUTMA_BULANIK * s))))
    c = max(1, int(round(TUTMA_HUCRE * s)))
    ny, nx = (h + c - 1) // c, (w + c - 1) // c
    p = np.pad(tut, ((0, ny * c - h), (0, nx * c - w)), mode='edge')
    izgara = p.reshape(ny, c, nx, c).mean(axis=(1, 3))
    veri = {
        "aciklama": "Kurulum: askidaki kaskin sabit yamasi (kask_yama.png) ve agin tutma izgarasi; Tools/Blender/kurulum_kask_yama.py yazar.",
        "x0": round(x0 / float(W), 5), "y0": round(y0 / float(H), 5), "x1": round(x1 / float(W), 5), "y1": round(y1 / float(H), 5),
        "nx": int(nx), "ny": int(ny),
        "tutma": [round(float(v), 3) for v in izgara.reshape(-1)],
    }
    with open(os.path.join(d, "kask_yama.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("yazildi:", klasor, "kask_yama %dx%d px, tutma %dx%d" % (w, h, nx, ny))
    return True


if __name__ == "__main__":
    n = sum(1 for k in KLASORLER if isle(k))
    sys.exit(0 if n else 1)
