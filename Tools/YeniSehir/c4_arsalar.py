#!/usr/bin/env python3
"""
Kurye Tycoon — C4-2 arsalar ve bina yönü (C4_PLAN.md). c4_yerlesim.py çağırır (tek başına çalışmaz); yalnız numpy + Pillow.

Yazar: Resources/YeniSehir/arsalar.json (C# yalnız okur; C4-3 binaları buraya koyar), YeniSehirTest/c4/arsa_*.png önizlemeleri.
Kenar sırası (k) aynı çalıştırmanın yerlesim.json > kenarlar sırasıdır (kenar_sayisi ile denetlenir).

Yöntem (Londra kent dokusu; kaynaklar Resources/YeniSehir/OKU.md > Arsalar):
- Her kenarın iki yanında bir "cephe hattı" (bina çizgisi): orta çizgiden taşıt yolu yarısı + kaldırım kadar uzakta. Hat kavşakta
  bina çizgisi köşesinde (Xo) biter; düz devam eden kavşakta (T'nin karşı yanı) düğüme kadar sürer; köprüde yoktur.
- Oyunun yola bakan yapı kareleri (CityMap: yol komşusu olan, yol / su olmayan, semti O H E B V U M C W A) bir cephe hattına
  bağlanır: karenin yol komşularının yakınından geçen kenarlar arasından önce sınıfı büyük olan (ana yol > cadde > sokak > mews),
  sonra bina çizgisine yakın olan. Böylece köşe kareleri ve iki yola bakan kareler ana caddeye bakar.
- Hat üstünde kareler sıralanır; her kare iki komşusunun ortasına kadar cephe payı alır (en çok 0,7 kare öteye). Aynı türdeki
  ardışık paylar birleşip türün gerçek cephe genişliklerine bölünür (sıra ev 4,5–6 m, dükkân 5–7,5 m, ikiz ev 7–9 m, ...).
  Kare almayan ama arkası yapı semti olan cephe boşlukları adressiz dolgu arsalarıyla dolar (sokak sırası kesilmez).
- Köşe: iki cephe hattı köşede buluşunca sınıfı büyük yolun uç arsası köşe arsası olur (kose: yan cephenin kenarı ve aralığı);
  küçük yolun köşeden 0,5–1,2 kare içindeki arsaları kalkar, kareleri köşe arsasına geçer.
- Derinlik: bütün arsa ön yüzlerinin (köşede yan cephenin de) Voronoi bölüşümü (sıçramalı taşma, 10 px / kare): sırt sırta
  bloklar orta çizgide, kavşak köşeleri açıortayda bölünür. Ön yüzden her 0,08 karede bir ışın; kaldırımda, yasak karede (park, su,
  meydan, nehir kıyısı, mezarlık, demiryolu, kır) ya da başka arsanın bölgesinde durur; türün en büyük derinliği aşılmaz.

arsalar.json (surum 1; uzunluklar kare):
  plan, W, H, kenar_sayisi; turler {tür: tip, en_m [en az, tipik, en çok], derin_m, geri_m, bina_m, aciklama}; semt_tur, park_tur
  arsalar [{k, yan (+1 sol / −1 sağ, a'dan b'ye bakınca), s [s0, s1] (orta çizgi yayı), tip (carsi, konut, park_kenari, sanayi,
           kule, kampus, avm), tur (TUR anahtarı), on [x, y] (ön yüz ortası, bina çizgisinde), aci (ön yön: arsadan yola, derece,
           +x'ten saat yönünün tersine), en (ön yüz boyu), derin (ışınların ortancası), geri (önerilen ön bahçe / avlu),
           bina (önerilen bina derinliği), kareler [[x, y], ...] (arsadaki adresler: CityMap yapı kareleri), sahip [x, y] (arsa o
           karenin cephe payında; sıra evin öbür evleri; adressiz dolguda null), kose null | {k, yan, s} (yan cephe), adres 0/1,
           cokgen [x0, y0, ...] (saat yönünün tersi)}]
  adres  [[x, y, ana arsa, öbür arsalar...], ...]  her yola bakan yapı karesi (3 125) → arsaları
  arka   [[x, y, arsa], ...]  arsanın içinde kalan iç kareler (arka bahçe / avlu); listede olmayan iç kareler blok içi
  denetim  erişim ve yerleşim ölçüleri (c4_arsalar.denetle)
"""
import json, math, os, random
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw

M = 1.0 / 14.0                     # 1 m kaç kare (KARE_M = 14 m)

# Arsa türleri. en: cephe genişliği (m) [en az, tipik, en çok]; derin: arsanın en büyük derinliği (m, bina + bahçe / avlu);
# geri: bina ön cephesinin bina çizgisinden geri çekilmesi (m, ön bahçe / avlu); bina: önerilen bina derinliği (m).
TUR = {
    "carsi":         dict(tip="carsi",       en=(5.0, 6.0, 7.5),   derin=30, geri=0.0, bina=15,
                          aciklama="high street: zemin katı dükkân, üstü konut; bina çizgisinde, arkada servis avlusu"),
    "teras":         dict(tip="konut",       en=(4.5, 5.2, 6.0),   derin=28, geri=1.8, bina=10,
                          aciklama="Viktorya sıra evi: dar cephe, 1,8 m ön bahçe / bodrum boşluğu, arkada uzun bahçe"),
    "mews":          dict(tip="konut",       en=(4.0, 5.0, 6.0),   derin=9,  geri=0.0, bina=8,
                          aciklama="mews evi: eski ahır, ara sokağa sıfır, bahçesiz; arkası büyük evlerin bahçesine yaslanır"),
    "ikiz":          dict(tip="konut",       en=(7.0, 8.0, 9.0),   derin=40, geri=6.0, bina=9,
                          aciklama="1930'lar ikiz evi (çiftin yarısı): 6 m ön bahçe / araç yolu, uzun arka bahçe"),
    "villa":         dict(tip="konut",       en=(15.0, 19.0, 25.0), derin=50, geri=8.0, bina=13,
                          aciklama="müstakil villa: geniş cephe, derin ön ve arka bahçe"),
    "ucra":          dict(tip="konut",       en=(12.0, 15.0, 20.0), derin=40, geri=6.0, bina=10,
                          aciklama="şehir kenarı müstakil ev / bungalov"),
    "kule":          dict(tip="kule",        en=(25.0, 30.0, 40.0), derin=40, geri=5.0, bina=22,
                          aciklama="apartman / kule bloğu: geniş arsa, önde avlu"),
    "kampus":        dict(tip="kampus",      en=(30.0, 40.0, 60.0), derin=60, geri=8.0, bina=25,
                          aciklama="fakülte binası: ön avlu"),
    "sanayi":        dict(tip="sanayi",      en=(20.0, 30.0, 45.0), derin=60, geri=5.0, bina=35,
                          aciklama="depo / atölye: geniş cephe, önde yükleme avlusu, arkada açık depolama"),
    "avm":           dict(tip="avm",         en=(40.0, 60.0, 90.0), derin=80, geri=10.0, bina=45,
                          aciklama="AVM / istasyon: blok boyu tek arsa, önde meydan / otopark"),
    "park_teras":    dict(tip="park_kenari", en=(6.0, 7.0, 8.0),   derin=26, geri=1.8, bina=12,
                          aciklama="parka bakan büyük sıra ev (daha geniş, daha yüksek)"),
    "park_villa":    dict(tip="park_kenari", en=(15.0, 19.0, 25.0), derin=45, geri=6.0, bina=13,
                          aciklama="parka bakan müstakil ev"),
    "park_apartman": dict(tip="park_kenari", en=(20.0, 26.0, 32.0), derin=35, geri=3.0, bina=18,
                          aciklama="parka bakan mansion block (Viktorya / Edward apartmanı)"),
}
SEMT_TUR = {"M": "carsi", "O": "teras", "E": "ikiz", "B": "ikiz", "V": "villa", "U": "ucra", "H": "kule", "C": "kampus",
            "W": "sanayi", "A": "avm"}
PARK_TUR = {"teras": "park_teras", "ikiz": "park_villa", "villa": "park_villa", "ucra": "park_villa", "kule": "park_apartman"}
YAPI_SEMT = set(SEMT_TUR)           # bina konan semtler (CityMap: müşteri / dükkân semtleri + AVM)
YASAK_SEMT = set("PZRGD.")          # arsa giremez: park, meydan, nehir kıyısı, mezarlık, demiryolu, kır (+ su, harita dışı)
PAY_KARE = 0.7                      # bir karenin cephe payı, izdüşümünden en çok bu kadar öte
BITISIK = 0.35                      # izdüşümleri bundan yakın kareler tek kare grubu (aynı cephe payı)
ADAY_UZAK = 1.1                     # kare merkezi bina çizgisinden bu kadar arkadaysa o hatta bağlanabilir
ISIN_ADIM = 0.04


def _Y():
    import c4_yerlesim as Y          # yardımcı geometri (çağıran betik)
    return Y


def hat_ucu(Y, kenar, koseler, k, yan, uc):
    """(k, yan) cephe hattının uc (0 a, 1 b) ucundaki s ve köşe bilgisi: (s, kose_kaydi | None)."""
    e = kenar[k]
    d = e["a"] if uc == 0 else e["b"]
    for w in koseler.get(d, []):
        # köşe i kolu sol yanı (a'dan çıkan kenarda yan +1), j kolu sağ yanı
        for kk, ucx, yanx, diger in ((w["ki"], w["uci"], 1 if w["uci"] == 0 else -1, ("kj", "ucj", -1)),
                                     (w["kj"], w["ucj"], -1 if w["ucj"] == 0 else 1, ("ki", "uci", 1))):
            if kk == k and ucx == uc and yanx == yan:
                k2, uc2 = w[diger[0]], w[diger[1]]
                yan2 = (diger[2] if uc2 == 0 else -diger[2])
                if w["xo"] is None:
                    th = math.degrees((w["a1"] - w["a0"]) % (2 * math.pi)) or 360.0
                    if th >= 160:                 # düz devam (T'nin karşı yanı) ya da dirseğin dış yanı: hat düğüme kadar
                        return (0.0 if uc == 0 else e["L"]), None
                    s = e["t"][0] if uc == 0 else e["L"] - e["t"][1]
                    return s, None
                P = e["P"]; ss = Y.uzunluklar(P)
                dd, t, q = Y.nokta_parca_uzak(w["xo"], P[:-1], P[1:])
                i = int(np.argmin(dd))
                s = float(ss[i] + t[i] * (ss[i + 1] - ss[i]))
                return s, dict(d=d, k2=k2, yan2=yan2, uc2=uc2, xo=w["xo"])
    return (0.0 if uc == 0 else e["L"]), None


def arsalar_kur(plan, kenar, dugum, koseler, kaplama_poligonlari, kapilar, dizin):
    Y = _Y()
    W, H = plan.W, plan.H
    # ---- kaplama (yol + kaldırım) rasteri: derinlik ışınlarının engeli
    ras = Y.Raster(W, H)
    for Q in kaplama_poligonlari:
        ras.ciz(Q)
    yasak = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            yasak[y, x] = bool(plan.su[y, x]) or plan.zone[y, x] in YASAK_SEMT or plan.harf[y, x] == "P"
    park_kare = np.isin(plan.zone, ["P", "G"]) | (plan.harf == "P")

    def kare_bilgi(P):
        """Noktaların karesi: (yasak mı, yol mu, semt harfi)."""
        r = np.rint(P).astype(int)
        ic = (r[:, 0] >= 0) & (r[:, 0] < W) & (r[:, 1] >= 0) & (r[:, 1] < H)
        rx, ry = np.clip(r[:, 0], 0, W - 1), np.clip(r[:, 1], 0, H - 1)
        return ~ic | yasak[ry, rx], ic & plan.yol[ry, rx], plan.zone[ry, rx]

    seg_A, seg_B, seg_K, seg_S = [], [], [], []
    for k, e in enumerate(kenar):
        P = e["P"]; ss = Y.uzunluklar(P)
        for i in range(len(P) - 1):
            seg_A.append(P[i]); seg_B.append(P[i + 1]); seg_K.append(k); seg_S.append(ss[i])
    seg_A, seg_B, seg_K, seg_S = map(np.array, (seg_A, seg_B, seg_K, seg_S))
    seg_k = defaultdict(list)
    for j, k in enumerate(seg_K):
        seg_k[int(k)].append(j)

    def izdusum(p, k):
        """p'nin k orta çizgisine izdüşümü: (uzaklık, s, yan, uçtan taşma)."""
        js = seg_k[k]
        A, B = seg_A[js], seg_B[js]
        ab = B - A
        L2 = np.maximum((ab * ab).sum(1), 1e-12)
        tr = ((p - A) * ab).sum(1) / L2
        t = np.clip(tr, 0, 1)
        q = A + ab * t[:, None]
        d = np.sqrt(((q - p) ** 2).sum(1))
        i = int(np.argmin(d))
        Lseg = math.sqrt(L2[i])
        s = float(seg_S[js[i]] + t[i] * Lseg)
        cr = ab[i, 0] * (p[1] - A[i, 1]) - ab[i, 1] * (p[0] - A[i, 0])
        tasma = max(0.0, -tr[i], tr[i] - 1) * Lseg if (i == 0 and tr[i] < 0) or (i == len(js) - 1 and tr[i] > 1) else 0.0
        return float(d[i]), s, (1 if cr > 0 else -1), tasma

    # ---- 1) yola bakan yapı kareleri → cephe hattı
    kapi = {b: dk for b, dk in kapilar}
    yapi_kare = []
    for y in range(H):
        for x in range(W):
            if plan.yol[y, x] or plan.su[y, x] or plan.zone[y, x] not in YAPI_SEMT:
                continue
            if any(plan.yolmu(x + dx, y + dy) for dx, dy in Y.YON):
                yapi_kare.append((x, y))
    hat_kare = defaultdict(list)          # (k, yan) → [(s, kare, uzaklık)]
    bagsiz = []
    for (x, y) in yapi_kare:
        p = np.array([x, y], float)
        aday = set()
        for dx, dy in Y.YON:
            nx, ny = x + dx, y + dy
            if plan.yolmu(nx, ny):
                i = ny * W + nx
                aday |= set(dizin["k"][dizin["bas"][i]:dizin["bas"][i + 1]])
        i = y * W + x
        aday |= set(dizin["k"][dizin["bas"][i]:dizin["bas"][i + 1]])
        en = None
        # önce sıkı: bina çizgisinin en çok ADAY_UZAK gerisi, sınıfı büyük yol önce (köşe ana caddeye); olmazsa gevşek: merdiven
        # biçimli geniş kare öbekleri ve çıkmaz ucunun ötesindeki kareler için en yakın hat
        for uzak_, tasma_, sinif_once in ((ADAY_UZAK, 0.9, True), (1.9, 1.7, False)):
            for k in sorted(aday):
                e = kenar[k]
                c, f = Y.yari(e["sinif"])
                d, s, yan, tasma = izdusum(p, k)
                geri = d - (c + f)
                if geri > uzak_ or tasma > tasma_ or d < c * 0.5:
                    continue
                yakin = round(max(geri, 0.0) + tasma, 3)
                anahtar = (e["sinif"], yakin, k) if sinif_once else (yakin, e["sinif"], k)
                if en is None or anahtar < en[0]:
                    en = (anahtar, k, yan, s, d)
            if en is not None:
                break
        if en is None:
            bagsiz.append((x, y)); continue
        _, k, yan, s, d = en
        hat_kare[(k, yan)].append((s, (x, y), d))

    # ---- 2) cephe hatları: uçlar, köprüler, kare grupları, paylar
    def tur_sec(zonlar, k, yan, s_orta):
        z = max(sorted(set(zonlar)), key=lambda q: zonlar.count(q))
        t = SEMT_TUR.get(z, "teras")
        if kenar[k]["sinif"] == 4 and t in ("teras", "ikiz", "carsi"):
            return "mews"
        if t in PARK_TUR:
            # karşı yan park mı (yolun öbür yanında, bina çizgisinin 0,4–1,6 kare ötesi)
            e = kenar[k]; P = e["P"]; ss = Y.uzunluklar(P)
            c, f = Y.yari(e["sinif"])
            say = 0
            for ds in (-0.4, 0.0, 0.4):
                q = Y.nokta_s(P, ss, s_orta + ds)
                u = Y.birim(Y.nokta_s(P, ss, s_orta + ds + 0.1) - Y.nokta_s(P, ss, s_orta + ds - 0.1))
                for dd in (0.5, 1.2, 2.0, 2.8):
                    r = q - Y.dik(u) * yan * (c + f + dd)
                    rx, ry = int(np.rint(r[0])), int(np.rint(r[1]))
                    if 0 <= rx < W and 0 <= ry < H and park_kare[ry, rx]:
                        say += 1
            if say >= 4:                    # 12 örneğin en az 4'ü park / mezarlık: karşı yan park
                return PARK_TUR[t]
        return t

    hatlar = {}
    for k, e in enumerate(kenar):
        for yan in (1, -1):
            s0, kose0 = hat_ucu(Y, kenar, koseler, k, yan, 0)
            s1, kose1 = hat_ucu(Y, kenar, koseler, k, yan, 1)
            if s1 - s0 < 0.2:
                continue
            araliklar = [[s0, s1]]
            for b0, b1 in e["kopru"]:
                yeni = []
                for a0, a1 in araliklar:
                    if b1 + 0.4 <= a0 or b0 - 0.4 >= a1:
                        yeni.append([a0, a1]); continue
                    if b0 - 0.4 - a0 > 0.2: yeni.append([a0, b0 - 0.4])
                    if a1 - (b1 + 0.4) > 0.2: yeni.append([b1 + 0.4, a1])
                araliklar = yeni
            hatlar[(k, yan)] = dict(s0=s0, s1=s1, kose=[kose0, kose1], araliklar=araliklar)

    arsalar = []
    kayip_hat = []                       # hattı olmayan (çok kısa hat) kenara bağlanan kareler

    def arsa_ekle(k, yan, a0, a1, tur, kareler, dolgu=False, sahip=None):
        arsalar.append(dict(k=k, yan=yan, s0=a0, s1=a1, tur=tur, kareler=list(kareler), kose=None, dolgu=dolgu, sahip=sahip))

    for (k, yan), h in sorted(hatlar.items()):
        e = kenar[k]
        liste = sorted(hat_kare.get((k, yan), []))
        rnd = random.Random(f"arsa:{k}:{yan}")
        # her kare en yakın aralığa (köprü boşluğunun ya da hat ucunun ötesindeki kare uca yaslanır)
        ar_ = h["araliklar"]
        ara_kare = defaultdict(list)
        for s, t, d in liste:
            j = min(range(len(ar_)), key=lambda j: max(ar_[j][0] - s, 0.0, s - ar_[j][1]))
            ara_kare[j].append((min(max(s, ar_[j][0]), ar_[j][1]), t, d))
        if not ar_ and liste:
            kayip_hat.extend(t for _, t, _ in liste)
        for j_ar, (a0, a1) in enumerate(ar_):
            ic = sorted(ara_kare[j_ar])
            # kare grupları (izdüşümü çok yakın kareler tek grup)
            gruplar = []
            for s, t, d in ic:
                if gruplar and s - gruplar[-1]["s"][-1] < BITISIK:
                    gruplar[-1]["s"].append(s); gruplar[-1]["t"].append(t)
                else:
                    gruplar.append(dict(s=[s], t=[t]))
            for g in gruplar:
                g["c"] = float(np.mean(g["s"]))
            # paylar
            for i, g in enumerate(gruplar):
                sol = a0 if i == 0 else None
                if i > 0:
                    p_ = gruplar[i - 1]["c"]
                    sol = (p_ + g["c"]) / 2 if g["c"] - p_ <= 2 * PAY_KARE + 0.2 else g["c"] - PAY_KARE
                else:
                    sol = a0 if g["c"] - a0 <= PAY_KARE + 0.35 else g["c"] - PAY_KARE
                if i < len(gruplar) - 1:
                    n_ = gruplar[i + 1]["c"]
                    sag = (g["c"] + n_) / 2 if n_ - g["c"] <= 2 * PAY_KARE + 0.2 else g["c"] + PAY_KARE
                else:
                    sag = a1 if a1 - g["c"] <= PAY_KARE + 0.35 else g["c"] + PAY_KARE
                g["a"], g["b"] = max(a0, sol), min(a1, sag)
                zon = [plan.zone[t[1], t[0]] for t in g["t"]]
                g["tur"] = tur_sec(zon, k, yan, g["c"])
            # aynı türden bitişik paylar tek dizi → türün cephe genişliklerine böl
            diziler = []
            for g in gruplar:
                if g["b"] - g["a"] < 1e-3:
                    g["b"] = g["a"] + 1e-3
                if diziler and diziler[-1]["tur"] == g["tur"] and abs(diziler[-1]["b"] - g["a"]) < 1e-6:
                    diziler[-1]["b"] = g["b"]; diziler[-1]["g"].append(g)
                else:
                    diziler.append(dict(tur=g["tur"], a=g["a"], b=g["b"], g=[g]))
            for dz in diziler:
                en_min, en_tip, en_max = (v * M for v in TUR[dz["tur"]]["en"])
                L = dz["b"] - dz["a"]
                n = max(1, int(round(L / en_tip)))
                if n > 1 and L / n < en_min:
                    n -= 1
                w = np.array([1.0 + rnd.uniform(-0.12, 0.12) for _ in range(n)])
                sinir = dz["a"] + np.concatenate([[0.0], np.cumsum(w / w.sum() * L)])
                for j in range(n):
                    b0, b1 = float(sinir[j]), float(sinir[j + 1])
                    kar = [t for g in dz["g"] for s, t in zip(g["s"], g["t"]) if b0 - 1e-9 <= s < b1 + 1e-9 or
                           (j == n - 1 and s >= b1) or (j == 0 and s < b0)]
                    orta = (b0 + b1) / 2
                    sg = min(dz["g"], key=lambda g: 0 if g["a"] <= orta <= g["b"] else min(abs(orta - g["a"]), abs(orta - g["b"])))
                    arsa_ekle(k, yan, b0, b1, dz["tur"], kar, sahip=sg["t"][0])
            # boşluklar: kare almayan ama arkası yapı semti olan cephe (adressiz dolgu arsaları; sokak sırası kesilmesin)
            dolu = sorted((g["a"], g["b"]) for g in gruplar)
            bos, onc = [], a0
            for b0, b1 in dolu:
                if b0 - onc > 1e-3: bos.append((onc, b0))
                onc = max(onc, b1)
            if a1 - onc > 1e-3: bos.append((onc, a1))
            for b0, b1 in bos:
                orta = (b0 + b1) / 2
                P = e["P"]; ss = Y.uzunluklar(P)
                c, f = Y.yari(e["sinif"])
                q = Y.nokta_s(P, ss, orta); u = Y.birim(Y.nokta_s(P, ss, orta + 0.1) - Y.nokta_s(P, ss, orta - 0.1))
                ornek = np.array([q + Y.dik(u) * yan * (c + f + dd) for dd in (0.5, 1.0, 1.5)])
                ys, yl, zn = kare_bilgi(ornek)
                zonlar = [z for z, a_, b_ in zip(zn, ys, yl) if not a_ and not b_ and z in YAPI_SEMT]
                if ys[0] or ys[1] or not zonlar:
                    continue
                tur = tur_sec(zonlar, k, yan, orta)
                en_min, en_tip, _ = (v * M for v in TUR[tur]["en"])
                L = b1 - b0
                if L < max(en_min, 0.3):
                    continue
                n = max(1, int(round(L / en_tip)))
                sinir = np.linspace(b0, b1, n + 1)
                for j in range(n):
                    arsa_ekle(k, yan, float(sinir[j]), float(sinir[j + 1]), tur, [], dolgu=True)

    for key, l in sorted(hat_kare.items()):
        if key not in hatlar:
            kayip_hat.extend(t for _, t, _ in l)

    # ---- 3) cephe geometrisi
    def cephe(a):
        e = kenar[a["k"]]; P = e["P"]; ss = Y.uzunluklar(P)
        c, f = Y.yari(e["sinif"])
        Q = Y.parca(P, ss, a["s0"], a["s1"])
        if Y.uzunluklar(Q)[-1] < 1e-4:
            return None, None, None
        F = Y.ofset(Q, a["yan"] * (c + f))
        orta = (a["s0"] + a["s1"]) / 2
        u = Y.birim(Y.nokta_s(P, ss, min(orta + 0.05, e["L"])) - Y.nokta_s(P, ss, max(orta - 0.05, 0.0)))
        n = Y.dik(u) * a["yan"]                    # yoldan araziye
        return Q, F, n

    def hat_noktalari(k, yan, s0, s1, adim):
        """(k, yan) bina çizgisi üstünde [s0, s1] aralığında noktalar ve araziye bakan normaller."""
        e = kenar[k]; P = e["P"]; ss = Y.uzunluklar(P)
        c, f = Y.yari(e["sinif"])
        n = max(2, int(math.ceil((s1 - s0) / adim)) + 1)
        ts = np.linspace(s0, s1, n)
        out, nn = [], []
        for t in ts:
            u = Y.birim(Y.nokta_s(P, ss, min(t + 0.05, e["L"])) - Y.nokta_s(P, ss, max(t - 0.05, 0.0)))
            v = Y.dik(u) * yan
            out.append(Y.nokta_s(P, ss, t) + v * (c + f)); nn.append(v)
        return ts, np.array(out), np.array(nn)

    for a in arsalar:
        a["_geo"] = cephe(a)
    kayip = kayip_hat + [t for a in arsalar if a["_geo"][0] is None for t in a["kareler"]]      # boysuz arsaların kareleri (sonda dağıtılır)
    arsalar = [a for a in arsalar if a["_geo"][0] is not None]

    # ---- 4) köşeler: büyük yolun uç arsası köşe arsası (sığ); küçük yolun o derinlikteki arsaları kalkar, kareleri köşeye geçer
    hat_arsa = defaultdict(list)
    for i, a in enumerate(arsalar):
        hat_arsa[(a["k"], a["yan"])].append(i)
    for key in hat_arsa:
        hat_arsa[key].sort(key=lambda i: arsalar[i]["s0"])
    sil = set()
    kose_say = 0
    islenen = set()
    for (k, yan), h in sorted(hatlar.items()):
        for uc in (0, 1):
            kz = h["kose"][uc]
            if kz is None:
                continue
            k2, yan2, uc2 = kz["k2"], kz["yan2"], kz["uc2"]
            anahtar = tuple(sorted([(k, yan, uc), (k2, yan2, uc2)]))
            if anahtar in islenen or (k2, yan2) not in hatlar:
                continue
            islenen.add(anahtar)
            e1, e2 = kenar[k], kenar[k2]
            # büyük yol: sınıfı küçük olan (ana yol > cadde > sokak > mews); eşitse uzun kenar
            if (e1["sinif"], -e1["L"], k) <= (e2["sinif"], -e2["L"], k2):
                ana, yan_ = (k, yan, uc), (k2, yan2, uc2)
            else:
                ana, yan_ = (k2, yan2, uc2), (k, yan, uc)
            la = [i for i in hat_arsa.get(ana[:2], []) if i not in sil]
            ly = [i for i in hat_arsa.get(yan_[:2], []) if i not in sil]
            ha, hy = hatlar[ana[:2]], hatlar[yan_[:2]]
            if not la or (ana[2] == 0 and hy["kose"][yan_[2]] is None):
                continue
            kidx = la[0] if ana[2] == 0 else la[-1]
            ka = arsalar[kidx]
            uc_s = ha["s0"] if ana[2] == 0 else ha["s1"]
            if abs((ka["s0"] if ana[2] == 0 else ka["s1"]) - uc_s) > 0.05 or ka["kose"] is not None:
                continue                                  # hattın ucunda arsa yok (köprü, park) ya da zaten köşe
            t = TUR[ka["tur"]]
            # köşe binasının yan cephesi: ön bahçe + bina derinliği kadar (en az 0,5, en çok 1,2 kare ≈ 17 m)
            D = min(max((t["geri"] + t["bina"]) * M + 0.15, 0.5), 1.2)
            uc_y = hy["s0"] if yan_[2] == 0 else hy["s1"]
            D = min(D, max(0.0, hy["s1"] - hy["s0"]) * 0.5)
            ka["kose"] = dict(k=yan_[0], yan=yan_[1], s=[round(min(uc_y, uc_y + (D if yan_[2] == 0 else -D)), 3),
                                                        round(max(uc_y, uc_y + (D if yan_[2] == 0 else -D)), 3)])
            ka["kose_derin"] = D
            kose_say += 1
            for i in ly:
                b = arsalar[i]
                if yan_[2] == 0:
                    kes = uc_y + D
                    if b["s0"] >= kes:
                        continue
                    if b["s1"] - kes > 0.3:
                        b["s0"] = kes; b["_geo"] = cephe(b)
                    else:
                        sil.add(i); ka["kareler"] += b["kareler"]
                else:
                    kes = uc_y - D
                    if b["s1"] <= kes:
                        continue
                    if kes - b["s0"] > 0.3:
                        b["s1"] = kes; b["_geo"] = cephe(b)
                    else:
                        sil.add(i); ka["kareler"] += b["kareler"]
    kalan = [i for i in range(len(arsalar)) if i not in sil and arsalar[i]["_geo"][0] is not None]
    kayip += [t for i in range(len(arsalar)) if i not in sil and arsalar[i]["_geo"][0] is None for t in arsalar[i]["kareler"]]

    # ---- 5) derinlik: bina çizgilerinin Voronoi bölüşümü (sıçramalı taşma, 10 px / kare) + ışınlar
    # Her pikselin sahibi en yakın arsa ön yüzü (köşe arsasında yan cephesi de): sırt sırta bloklar orta çizgide, kavşak
    # köşeleri açıortayda, iç bükey dirsekler kendiliğinden bölünür. Işın kaldırımda, yasak karede ya da başka arsanın
    # bölgesinde durur; türün en büyük derinliği aşılmaz.
    R_ = 10
    PAYR = 3
    GW, GH = (W + 2 * PAYR) * R_, (H + 2 * PAYR) * R_

    def pix(P):
        return ((P[:, 0] + 0.5 + PAYR) * R_), ((P[:, 1] + 0.5 + PAYR) * R_)

    lab = np.full((GH, GW), -1, np.int32)
    sx = np.full((GH, GW), np.nan, np.float32)
    sy = np.full((GH, GW), np.nan, np.float32)
    for no, i in enumerate(kalan):
        a = arsalar[i]
        a["_no"] = no
        _, Pf, _ = hat_noktalari(a["k"], a["yan"], a["s0"], a["s1"], 0.04)
        parcalar = [Pf]
        if a["kose"]:
            _, Ps, _ = hat_noktalari(a["kose"]["k"], a["kose"]["yan"], a["kose"]["s"][0], a["kose"]["s"][1], 0.04)
            parcalar.append(Ps)
        for Pp in parcalar:
            fx, fy = pix(Pp)
            ix, iy = fx.astype(int), fy.astype(int)
            ok = (ix >= 0) & (ix < GW) & (iy >= 0) & (iy < GH)
            lab[iy[ok], ix[ok]] = no; sx[iy[ok], ix[ok]] = fx[ok]; sy[iy[ok], ix[ok]] = fy[ok]
    yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32)
    yy += 0.5; xx += 0.5
    adim = 64
    adimlar = []
    while adim >= 1:
        adimlar.append(adim); adim //= 2
    adimlar.append(1)

    def kaydir(A, dy, dx, bos):
        B = np.full_like(A, bos)
        ys0, ys1 = max(0, dy), GH + min(0, dy)
        xs0, xs1 = max(0, dx), GW + min(0, dx)
        B[ys0:ys1, xs0:xs1] = A[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
        return B

    for st in adimlar:
        en_d = (sx - xx) ** 2 + (sy - yy) ** 2
        en_d[np.isnan(en_d)] = np.inf
        for dy in (-st, 0, st):
            for dx in (-st, 0, st):
                if dx == 0 and dy == 0:
                    continue
                cx_, cy_ = kaydir(sx, dy, dx, np.nan), kaydir(sy, dy, dx, np.nan)
                d = (cx_ - xx) ** 2 + (cy_ - yy) ** 2
                d[np.isnan(d)] = np.inf
                iyi = d < en_d
                if iyi.any():
                    lab[iyi] = kaydir(lab, dy, dx, -1)[iyi]
                    sx[iyi] = cx_[iyi]; sy[iyi] = cy_[iyi]; en_d[iyi] = d[iyi]
    del sx, sy, xx, yy

    tmax = max(v["derin"] for v in TUR.values()) * M + 0.1
    adim_t = np.arange(0.1, tmax, ISIN_ADIM)
    son, dusen = [], []
    for i in kalan:
        a = arsalar[i]
        no = a["_no"]
        dmax = TUR[a["tur"]]["derin"] * M
        L = a["s1"] - a["s0"]
        ic = min(0.06, L * 0.2)
        ts, Pf, Nf = hat_noktalari(a["k"], a["yan"], a["s0"] + ic, a["s1"] - ic, 0.08)
        ad = adim_t[adim_t <= dmax + 1e-9]
        R = Pf[:, None, :] + Nf[:, None, :] * ad[None, :, None]
        Rf = R.reshape(-1, 2)
        kap = ras.var_cok(Rf)
        ys, _, _ = kare_bilgi(Rf)
        fx, fy = pix(Rf)
        ix, iy = np.clip(fx.astype(int), 0, GW - 1), np.clip(fy.astype(int), 0, GH - 1)
        baska = lab[iy, ix] != no
        dur = (kap | ys | baska).reshape(len(ts), len(ad))
        derin = np.where(dur.any(1), ad[np.argmax(dur, 1)] - ISIN_ADIM, dmax)
        derin = np.where(dur[:, 0], 0.0, derin)
        if a.get("kose_derin") is not None:
            derin = np.minimum(derin, max(a["kose_derin"], 0.3))
        iyi = derin >= 0.12
        if np.median(derin) < 0.12 and iyi.sum() >= 2:
            # ön yüzün bir ucu başka yolun kaldırımında (kavşak köşesi, iç bükey dirsek): arsa iyi ışınların en uzun dizisine daralır
            en_bas, en_boy, bas = 0, 0, None
            for j, v in enumerate(list(iyi) + [False]):
                if v and bas is None:
                    bas = j
                if not v and bas is not None:
                    if j - bas > en_boy:
                        en_bas, en_boy = bas, j - bas
                    bas = None
            yarim = (ts[1] - ts[0]) / 2 if len(ts) > 1 else 0.0
            y0 = a["s0"] if en_bas == 0 else float(ts[en_bas]) - yarim
            y1 = a["s1"] if en_bas + en_boy == len(ts) else float(ts[en_bas + en_boy - 1]) + yarim
            if y1 - y0 >= 0.15:
                a["s0"], a["s1"] = y0, y1
                ts, derin = ts[en_bas:en_bas + en_boy], derin[en_bas:en_bas + en_boy]
                a["_geo"] = cephe(a)
                a["daralan"] = 1
        if np.median(derin) < 0.12 or a["_geo"][0] is None:
            a["_neden"] = ("kaldirim" if kap.reshape(dur.shape)[:, :3].any() else "yasak" if ys.reshape(dur.shape)[:, :3].any()
                           else "komsu")
            dusen.append(i); continue
        derin = np.maximum(derin, 0.05)
        # çokgen: ön yüz (tam [s0, s1]) + ışın uçları (uçlarda en yakın ışının derinliği)
        ts_f, Pf_f, Nf_f = hat_noktalari(a["k"], a["yan"], a["s0"], a["s1"], 0.08)
        d_f = np.interp(ts_f, ts, derin)
        Bk = Pf_f + Nf_f * d_f[:, None]
        Bk = Y.rdp(Bk, 0.03, lambda p, q: True)
        G = np.concatenate([Pf_f, Bk[::-1]])
        if abs(Y.alan(G)) < 1e-4:
            dusen.append(i); continue
        a["G"] = G if Y.alan(G) > 0 else G[::-1]
        a["derin"] = float(np.median(derin))
        a["derin_min"] = float(derin.min())
        son.append(i)
    del lab
    # düşen arsaların (ve hiçbir hatta bağlanamayan karelerin) kareleri: yolun karşısına geçmeden en yakın kalan arsaya
    son_merk = np.array([arsalar[j]["G"].mean(0) for j in son])
    aktarilan = 0
    for t in [t for i in dusen for t in arsalar[i]["kareler"]] + bagsiz + kayip:
        p = np.array(t, float)
        d_ = np.hypot(*(son_merk - p).T)
        sec = None
        for j_ in np.argsort(d_)[:10]:
            q = son_merk[j_]
            n_ = max(2, int(math.ceil(d_[j_] / 0.05)))
            hat = p[None] + (q - p)[None] * (np.arange(n_ + 1)[:, None] / n_)
            if ras.var_cok(hat).mean() < 0.3:
                sec = son[int(j_)]; break
        if sec is None:
            sec = son[int(np.argmin(d_))]
        arsalar[sec]["kareler"].append(t); aktarilan += 1
    secili = [arsalar[i] for i in son]
    secili.sort(key=lambda a: (a["k"], a["yan"], a["s0"]))

    # etiket rasteri (son çokgenler): kare → arsa ve çakışma ölçüsü
    dizi = np.full((GH, GW), -1, np.int32)
    sayac = np.zeros((GH, GW), np.uint8)
    for n_, a in enumerate(secili):                   # piksel merkezi çokgenin içindeyse (sınır pikselleri iki kez sayılmaz)
        fx, fy = pix(a["G"])
        bx0, by0 = int(max(0, math.floor(fx.min()))), int(max(0, math.floor(fy.min())))
        bx1, by1 = int(min(GW, math.ceil(fx.max()) + 1)), int(min(GH, math.ceil(fy.max()) + 1))
        if bx1 <= bx0 or by1 <= by0:
            continue
        X_, Y_ = np.meshgrid(np.arange(bx0, bx1), np.arange(by0, by1))
        Pm = np.c_[(X_.ravel() + 0.5) / R_ - 0.5 - PAYR, (Y_.ravel() + 0.5) / R_ - 0.5 - PAYR]
        ic_ = icinde(Pm, a["G"])
        ys_, xs_ = Y_.ravel()[ic_], X_.ravel()[ic_]
        dizi[ys_, xs_] = n_
        sayac[ys_, xs_] += 1
    ortusme = round(100 * float((sayac >= 2).sum()) / max(1, int((sayac >= 1).sum())), 3)
    del sayac

    # ---- 6) kayıtlar
    out = []
    for a in secili:
        e = kenar[a["k"]]
        Q, F, n = a["_geo"]
        t = TUR[a["tur"]]
        Lf = Y.uzunluklar(F)
        on = Y.nokta_s(F, Lf, Lf[-1] / 2)
        en = float(a["s1"] - a["s0"])
        # dar blokta (CityMap blokları çoğu yerde 2–3 kare derin) bina ve ön bahçe küçülür, arkada bahçe / avlu kalır
        bina = min(t["bina"] * M, a["derin"] * (0.65 if t["geri"] > 0 or a["tur"] != "mews" else 1.0))
        geri = min(t["geri"] * M, max(0.0, a["derin"] - bina) * 0.35)
        kareler = sorted(set(map(tuple, a["kareler"])))
        out.append(dict(
            k=a["k"], yan=a["yan"], s=[round(a["s0"], 3), round(a["s1"], 3)], tip=t["tip"], tur=a["tur"],
            on=[round(float(on[0]), 3), round(float(on[1]), 3)],
            aci=round(math.degrees(math.atan2(-n[1], -n[0])), 1),
            en=round(Lf[-1], 3), derin=round(a["derin"], 3), geri=round(geri, 3), bina=round(bina, 3),
            kareler=[list(t_) for t_ in kareler], sahip=list(a["sahip"]) if a["sahip"] else None,
            kose=a["kose"], adres=1 if kareler else 0,
            cokgen=[round(float(v), 3) for v in a["G"].reshape(-1)]))
    # kare → arsa: yola bakan yapı kareleri (adres) ve arsanın içinde kalan iç kareler (arka bahçe / avlu)
    adres = {}
    for n_, a in enumerate(out):
        for t_ in a["kareler"]:
            adres.setdefault(tuple(t_), []).append(n_)
    for n_, a in enumerate(out):                      # aynı karenin cephe payındaki komşu evler (sıra evin öbür evleri)
        if a["sahip"] and tuple(a["sahip"]) in adres and n_ not in adres[tuple(a["sahip"])]:
            adres[tuple(a["sahip"])].append(n_)
    kare_arsa = np.full(W * H, -1, np.int32)
    for y in range(H):
        for x in range(W):
            i_ = int((x + 0.5 + PAYR) * R_); j_ = int((y + 0.5 + PAYR) * R_)
            v = int(dizi[j_, i_])
            kare_arsa[y * W + x] = v
    return dict(arsalar=out, adres=adres, kare_arsa=kare_arsa, yapi_kare=yapi_kare, bagsiz=bagsiz, ortusme=ortusme,
                daralan=sum(1 for i in son if arsalar[i].get("daralan")),
                kose=kose_say, dusen=len(dusen), aktarilan=aktarilan, ras=ras,
                kapi=kapi)


def denetle(plan, kenar, dizin, sonuc):
    """Erişim ve yerleşim denetimi: her yola bakan yapı karesinin arsası var mı, arsa ön yüzü kaldırımda mı, kapı karesi
    arsanın yolunun yakınında mı, arsa yola / kaldırıma taşıyor mu."""
    Y = _Y()
    W, H = plan.W, plan.H
    ras = sonuc["ras"]
    ars = sonuc["arsalar"]
    adres = sonuc["adres"]
    yk = sonuc["yapi_kare"]
    eksik = [t for t in yk if t not in adres]
    # ön yüz: bina çizgisinin hemen önü (0,05 kare yol yanına) kaldırım mı
    on_ok = 0
    for a in ars:
        e = kenar[a["k"]]
        ang = math.radians(a["aci"])
        p = np.array(a["on"]) + np.array([math.cos(ang), math.sin(ang)]) * 0.05
        on_ok += bool(ras.var_cok(p[None])[0])
    # kapı: kapı karesinin yakın kenarları arasında arsanın kenarı (ya da köşe arsasında yan cephenin kenarı) var mı
    kapi_ok, kapi_yan, kapi_say = 0, 0, 0
    for t, l in adres.items():
        dk = sonuc["kapi"].get(t)
        if dk is None:
            continue
        kapi_say += 1
        i = dk[1] * W + dk[0]
        yakin = set(dizin["k"][dizin["bas"][i]:dizin["bas"][i + 1]])
        a = ars[l[0]]
        if a["k"] in yakin:
            kapi_ok += 1
        elif a["kose"] and a["kose"]["k"] in yakin:
            kapi_yan += 1
    # arsa içinde kaplama (yol / kaldırım) oranı: her arsadan örnek noktalar
    ornek, toplam = 0, 0
    rnd = random.Random(5)
    for a in ars:
        G = np.array(a["cokgen"]).reshape(-1, 2)
        x0, y0 = G.min(0); x1, y1 = G.max(0)
        P = np.c_[[rnd.uniform(x0, x1) for _ in range(40)], [rnd.uniform(y0, y1) for _ in range(40)]]
        ic = icinde(P, G)
        P = P[ic]
        toplam += len(P)
        ornek += int(ras.var_cok(P).sum())
    # kare → ana arsası uzaklığı (kare merkezi arsanın içindeyse 0)
    uz = []
    for t, l in adres.items():
        G = np.array(ars[l[0]]["cokgen"]).reshape(-1, 2)
        p = np.array(t, float)
        if icinde(p[None], G)[0]:
            uz.append(0.0); continue
        d, _, _ = Y.nokta_parca_uzak(p, G, np.roll(G, -1, 0))
        uz.append(float(d.min()))
    uz = np.array(uz) if uz else np.zeros(1)
    # yol kare merkezi arsa içinde mi
    ka = sonuc["kare_arsa"]
    yol_arsada = int(sum(1 for y in range(H) for x in range(W) if plan.yol[y, x] and ka[y * W + x] >= 0))
    return dict(yapi_kare=len(yk), arsasiz=len(eksik), arsasiz_ornek=eksik[:20], bagsiz=len(sonuc["bagsiz"]),
                ortusme_yuzde=sonuc["ortusme"],
                on_kaldirimda=round(100 * on_ok / max(1, len(ars)), 2), kapi_kare=kapi_say,
                kapi_ayni_yol=round(100 * kapi_ok / max(1, kapi_say), 2), kapi_kose_yan=round(100 * kapi_yan / max(1, kapi_say), 2),
                arsada_kaplama=round(100 * ornek / max(1, toplam), 3), yol_kare_arsada=yol_arsada,
                kare_arsa_uzak={"ic": round(100 * float((uz == 0).mean()), 2), "p50": round(float(np.median(uz)), 3),
                                "p95": round(float(np.percentile(uz, 95)), 3), "en": round(float(uz.max()), 3)})


def icinde(P, G):
    """Noktalar çokgenin içinde mi (çift-tek kuralı)."""
    x, y = P[:, 0][:, None], P[:, 1][:, None]
    xa, ya = G[:, 0][None], G[:, 1][None]
    xb, yb = np.roll(G[:, 0], -1)[None], np.roll(G[:, 1], -1)[None]
    with np.errstate(divide="ignore", invalid="ignore"):
        kes = ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / (yb - ya) + xa)
    return (kes.sum(1) % 2) == 1


def yaz(plan, kenar, sonuc, denetim, yol):
    W, H = plan.W, plan.H
    ka = sonuc["kare_arsa"]
    arka = [[x, y, int(ka[y * W + x])] for y in range(H) for x in range(W)
            if not plan.yol[y, x] and ka[y * W + x] >= 0 and (x, y) not in sonuc["adres"]]
    veri = dict(
        surum=1, plan=plan.kimlik, W=W, H=H, kenar_sayisi=len(kenar),
        turler={k: dict(tip=v["tip"], en_m=list(v["en"]), derin_m=v["derin"], geri_m=v["geri"], bina_m=v["bina"],
                        aciklama=v["aciklama"]) for k, v in TUR.items()},
        semt_tur=SEMT_TUR, park_tur=PARK_TUR,
        arsalar=sonuc["arsalar"],
        adres=[[t[0], t[1], l[0]] + l[1:] for t, l in sorted(sonuc["adres"].items())],
        arka=arka,
        denetim=denetim,
    )
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    return os.path.getsize(yol), len(arka)


# ============================================================ önizleme
TUR_RENK = {
    "carsi": (214, 96, 64), "teras": (196, 150, 92), "mews": (150, 110, 160), "ikiz": (232, 196, 120), "villa": (140, 186, 110),
    "ucra": (176, 200, 150), "kule": (110, 130, 190), "kampus": (90, 170, 180), "sanayi": (128, 128, 128), "avm": (200, 80, 140),
    "park_teras": (70, 150, 90), "park_villa": (60, 130, 70), "park_apartman": (40, 110, 110),
}


def onizleme(plan, kenar, yerlesim, sonuc, yol, olcek, pencere=None, ok=True):
    Y = _Y()
    if pencere is None:
        x0, y0, x1, y1 = -1.5, -1.5, plan.W + 0.5, plan.H + 0.5
    else:
        x0, y0, x1, y1 = pencere
    gw, gh = int((x1 - x0) * olcek), int((y1 - y0) * olcek)
    img = Image.new("RGB", (gw, gh), (205, 214, 186))
    dr = ImageDraw.Draw(img)

    def px(Q):
        return [((x - x0) * olcek, (y1 - y) * olcek) for x, y in Q]

    for y in range(plan.H):
        for x in range(plan.W):
            if not (x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1):
                continue
            z = plan.zone[y, x]
            c = (120, 160, 170) if plan.su[y, x] else (160, 190, 130) if (plan.harf[y, x] == "P" or z in "PG") else \
                (186, 201, 160) if z == "." else (225, 222, 205) if z == "Z" else (214, 220, 200)
            dr.polygon(px([(x - 0.5, y - 0.5), (x + 0.5, y - 0.5), (x + 0.5, y + 0.5), (x - 0.5, y + 0.5)]), fill=c)
    for Q in yerlesim["kaldirim"]:
        dr.polygon(px(Q), fill=(196, 192, 182))
    for Q in yerlesim["kk"]:
        dr.polygon(px(Q), fill=(214, 206, 190))
    for Q in yerlesim["tasit"]:
        dr.polygon(px(Q), fill=(70, 70, 76))
    for Q in yerlesim["kv"]:
        dr.polygon(px(Q), fill=(84, 80, 92))
    cizgi = max(1, int(olcek * 0.025))
    for a in sonuc["arsalar"]:
        G = np.array(a["cokgen"]).reshape(-1, 2)
        r = TUR_RENK[a["tur"]]
        acik = tuple(int(v + (255 - v) * 0.55) for v in r)
        dolu = a["adres"] or a["sahip"]
        if not dolu:                                   # adressiz dolgu arsası: türün rengi, soluk
            r = tuple(int(v * 0.45 + 150 * 0.55) for v in r); acik = tuple(int(v + (255 - v) * 0.6) for v in r)
        dr.polygon(px(G), fill=acik, outline=(90, 84, 76))
        # önerilen bina izdüşümü (bina çizgisinden geri + bina derinliği)
        ang = math.radians(a["aci"]); yolyon = np.array([math.cos(ang), math.sin(ang)])
        e = kenar[a["k"]]; P = e["P"]; ss = Y.uzunluklar(P); c, f = Y.yari(e["sinif"])
        Q = Y.parca(P, ss, a["s"][0], a["s"][1])
        if Y.uzunluklar(Q)[-1] > 1e-4:
            B0 = Y.ofset(Q, a["yan"] * (c + f + a["geri"])); B1 = Y.ofset(Q, a["yan"] * (c + f + a["geri"] + a["bina"]))
            dr.polygon(px(np.concatenate([B0, B1[::-1]])), fill=r)
        if a["kose"]:
            (qx, qy), = px([a["on"]])
            rr = olcek * 0.09
            dr.ellipse([qx - rr, qy - rr, qx + rr, qy + rr], outline=(20, 20, 20), width=cizgi)
        if ok and olcek >= 20:
            m = G.mean(0)
            p0 = np.array(a["on"]) - yolyon * min(a["derin"] * 0.6, 0.5)
            p1 = np.array(a["on"]) - yolyon * 0.03
            (ax, ay), (bx, by) = px([p0, p1])
            dr.line([(ax, ay), (bx, by)], fill=(30, 30, 30), width=cizgi)
            v = np.array([bx - ax, by - ay]); L = max(1e-6, math.hypot(*v)); v = v / L
            nn = np.array([-v[1], v[0]]); hs = olcek * 0.08
            dr.polygon([(bx, by), tuple(np.array([bx, by]) - v * hs + nn * hs * 0.6),
                        tuple(np.array([bx, by]) - v * hs - nn * hs * 0.6)], fill=(30, 30, 30))
    if olcek >= 20:
        for (x, y) in sonuc["yapi_kare"]:
            if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
                (qx, qy), = px([(x, y)])
                r_ = max(1.5, olcek * 0.04)
                dr.ellipse([qx - r_, qy - r_, qx + r_, qy + r_], fill=(255, 255, 255) if (x, y) in sonuc["adres"] else (255, 0, 0))
    # açıklama
    y_ = 6
    for t, r in TUR_RENK.items():
        dr.rectangle([6, y_, 20, y_ + 10], fill=r)
        dr.text((24, y_ - 1), t, fill=(20, 20, 20))
        y_ += 14
    img.save(yol)
