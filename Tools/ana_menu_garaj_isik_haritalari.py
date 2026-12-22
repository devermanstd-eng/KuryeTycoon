# -*- coding: utf-8 -*-
"""Ana menu garaji: arayuzun kullandigi uc yardimci harita (u400). Blender GEREKMEZ (PIL + numpy); render'dan SONRA calistir:

    python3 Tools/ana_menu_garaj_isik_haritalari.py

Yazdiklari (beyaz RGB + alfa; rengi arayuz boyar):
  Resources/UI/AnaMenu/garaj_far_maske.png      Gecen arabanin far isiginin dusebilecegi yer: BOS zemin (esyalarin ustu ve
                                                duvarlar disarida) + kepenk araliginin kendisi. Iki stil de bunu kullanir (ayni
                                                kamera). UiAnaMenuDetay.cs > AmdFarCizim isik orgusunu bu dokuyla carpar.
  Resources/UI/AnaMenuToon/garaj_ic_sicak.png   Toon aksam / gece: ic lambalarin (tavan ampulu, masa lambasi, raf lambasi) isik
                                                havuzlari + cevrelerindeki yumusak hale. Arayuz COK hafif ilik beyazla ustune koyar
                                                (havuz yamadaki rengiyle kalir); sirket tabelasinin levhasi haritadan dusulur.
  Resources/UI/AnaMenuToon/garaj_ic_koyu.png    Toon aksam / gece: lambalardan UZAK yerler (koseler). Arayuz koyu maviyle ustune koyar.
                                                (UiAnaMenuGaraj.cs > AmgIcIsik*)

Ic isik haritalari garaj_isik_gece.png'nin aydinlik kademesinden cikar (gece yalniz ic lambalar yanar): parlak pikseller
maskelenir (kepenk araligi = disarisi ve floresan haric). Sicak harita YUMUSATILMAZ (golge sinirlari korunur); koyu harita genis
yumusatilir (yalniz karartir: golgeyi de isigi da ayni oranda, sinirlari bozmaz). Lamba ya da esya yer degistirirse (yeniden
render) bu betik yeniden calistirilmali; ZEMIN cokgeni elle cizildi (1920 x 1080 resim pikseli): esya tasinirsa guncelle.
"""
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Resources", "UI")
W, H = 1920, 1080

# Bos zemin (saat yonunde): kepenk esigi > bisikletin / masa ayaginin alti > cantanin solu ve golgesi > sag kutularin alti >
# resmin alti > sol alt (guc istasyonu, sarj aleti, priz ve kablolarin alti) > soldaki koli yigininin sag alti.
ZEMIN = [(770, 668), (1095, 636), (1150, 640), (1172, 700), (1262, 724), (1350, 726), (1356, 812), (1400, 836), (1500, 850),
         (1560, 846), (1620, 862), (1700, 862), (1860, 892), (1920, 905), (1920, 1080), (0, 1080), (0, 835), (660, 812),
         (690, 714), (766, 700)]

# ic isik haritalarinin ayarlari
ESIK = 0.30                    # gece yamasinda "aydinlik kademe" parlakligi (goruntu degeri)
S_ORTAM = 170                  # koyu haritanin yumusatmasi (piksel, 1920 genislikte); sicak harita yumusatilmaz
A_HAVUZ, A_HALE = 0.28, 0.18   # sicak haritanin alfasi: havuzun ici + cevresindeki hale
A_KOYU, K_ORTAM = 0.40, 1.8    # koyu haritanin en yuksek alfasi; ortam isiginin ne kadar cabuk "aydinlik" sayildigi


def _cam(yerlesim):
    """Kepenk araliginin (cam yuzeyi) resimdeki dortgeni (piksel)."""
    j = json.load(open(yerlesim, encoding="utf-8"))
    cam = [e for e in j["ekranlar"] if e["kod"] == "cam"][0]
    return [(cam[k + "x"] * W, cam[k + "y"] * H) for k in "abcd"], j


def far_maske():
    q, _ = _cam(os.path.join(KOK, "AnaMenu", "garaj_yerlesim.json"))
    z = Image.new("L", (W, H), 0)
    ImageDraw.Draw(z).polygon(ZEMIN, fill=255)
    z = z.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(3))      # iceri cek, kenari yumusat (esyaya tasmasin)
    k = Image.new("L", (W, H), 0)
    ImageDraw.Draw(k).polygon(q, fill=255)
    k = k.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    return np.maximum(np.asarray(z), np.asarray(k))


def _bulanik(m, s):
    g = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))
    return np.asarray(g).astype(np.float32) / 255


def ic_isik():
    toon = os.path.join(KOK, "AnaMenuToon")
    q, jt = _cam(os.path.join(toon, "garaj_yerlesim.json"))   # jt: toon yerlesiminin tamami (tabela icin)
    _, j0 = _cam(os.path.join(KOK, "AnaMenu", "garaj_yerlesim.json"))   # floresan tupun yeri orijinal yerlesimde
    g = np.asarray(Image.open(os.path.join(toon, "garaj_isik_gece.png")).convert("RGB")).astype(np.float32) / 255
    parlak = (g @ np.array([0.2126, 0.7152, 0.0722], np.float32) > ESIK).astype(np.float32)
    d = Image.new("L", (W, H), 0)
    ImageDraw.Draw(d).polygon(q, fill=255)
    kapi = np.asarray(d.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    parlak *= 1.0 - (kapi > 0.02)                                       # disarisi ic lamba degil
    ortam = _bulanik(parlak, S_ORTAM)                                   # floresan da "aydinlik" (kosesi kararmasin)
    ortam = np.clip(ortam / max(1e-3, np.percentile(ortam, 99.5)), 0, 1)
    t = j0.get("floresanTup") or {}
    if t:   # floresan serin beyaz: sicak haritaya girmez (tup ve tavandaki havuzu)
        fx0, fx1 = int((t["x0"] - 0.10) * W), int((t["x1"] + 0.10) * W)
        parlak[0:int((t["y1"] + 0.07) * H), max(0, fx0):fx1] = 0
    # Sicak harita = yamanin KENDI aydinlik kademesi, YUMUSATILMADAN (yalniz 1,5 piksel kenar). Eskiden 10 + 60 piksel
    # yumusatiliyordu (havuz + hale): isik esyalarin ve toon golgelerinin USTUNE tasiyor, cantanin / kolilerin / montun cevresinde
    # hale, masa altindaki sert golgede aydinlanma oluyordu (kullanici: "isiklandirma golgeleri bozdu"). Artik golgedeki piksel
    # haritanin disinda: golge sinirlari render'daki gibi kalir.
    sicak = (A_HAVUZ + A_HALE) * _bulanik(parlak, 1.5) * (1 - kapi)
    # sirket tabelasi (beyaz levha, ustunde logo ve ad): sicak katman levhayi kreme boyayip logoyla adi solduruyordu
    # (kullanici: "tabelayi soldurup beyazlatiyor"). Levhanin dortgeni (yerlesim > tabela) sicak haritadan dusulur: tabela
    # yamadaki kendi isigiyla kalir. Kenar yumusak (cevresindeki duvarin sicakligi levhaya dogru soner).
    tb = jt.get("tabela")
    if tb:
        t = Image.new("L", (W, H), 0)
        ImageDraw.Draw(t).polygon([(tb[k + "x"] * W, tb[k + "y"] * H) for k in "abcd"], fill=255)
        t = np.asarray(t.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255
        sicak *= 1.0 - t
    koyu = np.clip(A_KOYU * (1 - np.clip(ortam * K_ORTAM, 0, 1)) ** 1.5, 0, 1) * (1 - kapi)
    return sicak, koyu


def yaz(alfa, yol, boy):
    """alfa: 0-1 ya da 0-255 dizi. Beyaz RGB + alfa PNG (kucultulmus: haritalar yumusak)."""
    a = alfa if alfa.dtype == np.uint8 else (np.clip(alfa, 0, 1) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(a).resize(boy, Image.LANCZOS)
    rgba = Image.merge("RGBA", (Image.new("L", boy, 255),) * 3 + (im,))
    rgba.save(yol, optimize=True)
    print(os.path.relpath(yol, KOK), boy, os.path.getsize(yol), "bayt")


if __name__ == "__main__":
    yaz(far_maske(), os.path.join(KOK, "AnaMenu", "garaj_far_maske.png"), (960, 540))
    s, k = ic_isik()
    yaz(s, os.path.join(KOK, "AnaMenuToon", "garaj_ic_sicak.png"), (640, 360))
    yaz(k, os.path.join(KOK, "AnaMenuToon", "garaj_ic_koyu.png"), (640, 360))
