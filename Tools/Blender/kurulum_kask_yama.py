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
Mont maskesi: katman_ana / katman_ikincil'in alfasi (montun govdesi ikincil + ana; yerlesim.json > katmanlar).
Kaskin yeri kurulum_sahne.py'deki kask_ciz(-2.215, -0.125, 1.77) geometrisinin kamera izdusumu (asagidaki KASK_*):
oradaki yer degisirse burayi da guncelle.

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

# kurulum_sahne.py ile ayni kamera (KAM_*, TW, A_UST) ve kask (kask_ciz: kabuk yaricapi 0.128, kayis ucu hz - 0.232)
KAM_X, KAM_Y, KAM_Z = -0.65, -6.5, 1.5
TW, A_UST = 0.985, 0.20
TH = TW * 9.0 / 16.0
KASK_X, KASK_Y, KASK_Z = -2.215, -0.125, 1.77
KASK_YARI, KASK_UST, KASK_ALT = 0.135, 0.075, 0.235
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

    # montun maskesi: boyanan katmanlarin alfasi, sahnedeki yerinde
    mont = np.zeros((H, W), dtype=np.float32)
    for k in yer.get("katmanlar", []):
        yol = os.path.join(d, "katman_%s.png" % k["kod"])
        if not os.path.isfile(yol):
            continue
        a = np.asarray(Image.open(yol).convert("RGBA"))[:, :, 3].astype(np.float32) / 255.0
        x0, y0 = int(round(k["x0"] * W)), int(round(k["y0"] * H))
        h, w = min(a.shape[0], H - y0), min(a.shape[1], W - x0)
        mont[y0:y0 + h, x0:x0 + w] = np.maximum(mont[y0:y0 + h, x0:x0 + w], a[:h, :w])

    # kaskin dikdortgeni (+ pay)
    (u0, v0), (u1, _), (_, v1) = (resimde(KASK_X - KASK_YARI, KASK_Y, KASK_Z + KASK_UST),
                                  resimde(KASK_X + KASK_YARI, KASK_Y, KASK_Z + KASK_UST),
                                  resimde(KASK_X, KASK_Y, KASK_Z - KASK_ALT))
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
