#!/usr/bin/env python3
"""Yaka kartindaki vesikaligin (rozet panosu) 2B taslagi: Blender'siz, PIL ile.

Sekiller Tools/Blender/rozet_kutusu.py > kimlik_portre_sekilleri'nden OKUNUR (kopya yok: o fonksiyon saf Python; bu betik
dosyadan yalniz o fonksiyonu ayiklayip calistirir, bpy gerekmez). Blender'da render almadan once karakterin oranlarina,
renklerine ve kucuk boyda okunurluguna bakmak icin. Isik, golge, toon gecisi ve PVC kilif YOK: yalniz duz baski.

Kullanim (repo kokunden):
    python3 Tools/kimlik_portre_onizleme.py [cikti_klasoru]
Cikti (varsayilan: Tools/Blender/_onizleme/, git'e girmez): yaka_portre.png (buyuk), yaka_portre_kucuk.png (oyundaki boya yakin,
uc sirket renginde), yaka_portre_renkler.png (uc sirket rengi yan yana).
"""
import ast
import math
import os
import sys

from PIL import Image, ImageDraw

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYNAK = os.path.join(KOK, "Tools", "Blender", "rozet_kutusu.py")
EN, BOY = 0.34, 0.42                       # vesikaligin olcusu (kart birimi; ms_kimlik: fx1 - fx0, fy1 - fy0)
# ornek sirket renkleri (ana, ikinci): oyunda oyuncunun sirketinden gelir
RENKLER = [((232, 106, 44), (255, 214, 150)), ((46, 110, 200), (190, 215, 245)), ((40, 150, 110), (245, 225, 160))]


def sekilleri_yukle():
    with open(KAYNAK, encoding="utf-8") as fh:
        agac = ast.parse(fh.read())
    for d in agac.body:
        if isinstance(d, ast.FunctionDef) and d.name == "kimlik_portre_sekilleri":
            ns = {"math": math}
            exec(compile(ast.Module(body=[d], type_ignores=[]), KAYNAK, "exec"), ns)
            return ns["kimlik_portre_sekilleri"]
    raise SystemExit("kimlik_portre_sekilleri bulunamadi: " + KAYNAK)


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def carp(renk, gri):
    return tuple(max(0, min(255, int(round(c * gri)))) for c in renk)


def yuvarlak(d, kutu, r, renk):
    d.rounded_rectangle(kutu, radius=r, fill=renk)


def ciz(sekiller, px_en, ana, ikinci, ss=4):
    """Vesikalik px_en genisliginde; ss: kenar yumusatma icin buyuk cizip kucultme carpani."""
    k = px_en * ss / EN
    W, H = int(round(EN * k)), int(round(BOY * k))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    yuvarlak(d, (0, 0, W - 1, H - 1), 0.026 * k, carp(ikinci, 0.78) + (255,))                       # fon (ikinci renk)
    ux, uy, ug, uh = 0.015 * k, (BOY - (BOY - 0.11) - 0.095) * k, (EN - 0.03) * k, 0.19 * k           # fonun ustu bir ton acik
    yuvarlak(d, (ux, uy, ux + ug, uy + uh), 0.02 * k, carp(ikinci, 0.90) + (255,))
    for _ad, pts, renk, _kat, grup in sorted(sekiller, key=lambda s: s[3]):
        dolgu = hex_rgb(renk) if isinstance(renk, str) else carp(ana if grup == 'A' else ikinci, renk)
        d.polygon([(x * k, (BOY - y) * k) for x, y in pts], fill=dolgu + (255,))
    return im.resize((W // ss, H // ss), Image.LANCZOS)


def ana():
    cikti = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "Tools", "Blender", "_onizleme")
    os.makedirs(cikti, exist_ok=True)
    sekiller = sekilleri_yukle()(EN / 2, 0.0)                                                        # fc = ortasi, fy0 = 0
    for _ad, pts, _r, kat, _g in sekiller:                                                           # hizli saglik denetimi
        assert len(pts) >= 3 and 2 <= kat <= 7.5, _ad
        assert all(0.0 <= x <= EN and 0.0 <= y <= BOY for x, y in pts), "vesikaligin disina tasiyor: " + _ad
    buyuk = ciz(sekiller, 680, *RENKLER[0])
    buyuk.save(os.path.join(cikti, "yaka_portre.png"))
    for ad, px, bosluk in (("yaka_portre_renkler.png", 340, 24), ("yaka_portre_kucuk.png", 56, 10)):
        parcalar = [ciz(sekiller, px, a, i) for a, i in RENKLER]
        w, h = parcalar[0].size
        sayfa = Image.new("RGBA", (len(parcalar) * (w + bosluk) + bosluk, h + 2 * bosluk), (247, 245, 240, 255))
        for n, p in enumerate(parcalar):
            sayfa.alpha_composite(p, (bosluk + n * (w + bosluk), bosluk))
        sayfa.save(os.path.join(cikti, ad))
    print("yazildi:", cikti, "(%d sekil)" % len(sekiller))


if __name__ == "__main__":
    ana()
