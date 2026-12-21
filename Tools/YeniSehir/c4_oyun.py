#!/usr/bin/env python3
"""
Kurye Tycoon — C4-3 oyun verisi (C4_PLAN.md). yerlesim.json + arsalar.json → Resources/YeniSehir/oyun.json; yalnız numpy.

Neden ayrı dosya: yerlesim.json ve arsalar.json karışık türlü diziler içerir ([k, [x0, y0, ...]] gibi); Unity'nin JsonUtility'si
bunları okuyamaz. Bu betik C#'ın (Scripts/World/YeniSehir.cs) JsonUtility ile okuyacağı düz dizilere çevirir, kapı eşlemesini ve
YolOturt'u C#'taki kurallarla aynı biçimde Python'da sınar. c4_yerlesim.py her çalıştırmada sonunda çağırır; tek başına da çalışır:

    python3 Tools/YeniSehir/c4_oyun.py            # oyun.json + YeniSehirTest/c4/oyun_denetim.txt

oyun.json şeması (surum 1; uzunluklar kare, 1 kare = 14 m görünür boy; C# YeniSehir.Veri ile alan alan aynı):
  surum, plan (SehirPlani.Kimlik), W, H, menzil (YolOturt menzili)
  siniflar   [{ileri: [...], park: [...]}] sınıf sırasıyla (0 boş; 1 ana, 2 cadde, 3 sokak, 4 mews)
  kenar_s    kenar → sınıf; kenar_bas (kenar sayısı + 1) → nx / ny (orta çizgi noktaları, a'dan b'ye)
  dizin_bas  (W·H + 1), dizin_k: kare (x, y) için yakın kenarlar dizin_k[dizin_bas[y·W + x] : dizin_bas[y·W + x + 1]]
  cokgen_tur katman (0 kaldırım, 1 kavşak köşesi kaldırımı, 2 taşıt yolu, 3 mews küp taş yüzeyi, 4 kavşak);
             cokgen_bas (çokgen sayısı + 1) → cokgen_xy (x0, y0, x1, y1, ...; saat yönünün tersi, ardışık eş nokta yok)
  arsalar    [{tur, tip, k, yan, s0, s1, x, y (ön yüz ortası, bina çizgisinde), aci (ön yön, derece, +x'ten saat yönünün
             tersine), en, derin, geri, bina, tx, ty (binanın kaydolduğu kare: ilk adres satırının karesi, yoksa sahip, yoksa
             arsanın içindeki yapı karesi), kose (0 / 1), adres (0 / 1), es (ikiz evin eşi, −1), ex, ey (eşle ortak sınır, ön yüzde)}]
  adres_x, adres_y   her yola bakan yapı karesi (3 125)
  adres_bas (+1) → adres_arsa  karenin arsaları (ilki ana arsa)
  adres_kapi   kapı arsası: karenin arsalarından yolu GetDoor'un kapı karesinden geçen ilk arsa (yoksa ana arsa)
  adres_kapi_tur  0 ana arsa kapının yolunda, 1 sıradaki başka arsa, 2 köşe arsasının yan cephesi, 3 kapı arka / yan sokakta
  adres_kx, adres_ky, adres_ken, adres_kaci  kapı arsasıyla aynı cephe hattındaki (aynı k, yan) satır arsalarının ön yüzü:
              orta nokta, toplam cephe, ön yön (dükkân ve merkez ofis binası buraya kurulur)
  denetim    metin (bu betiğin sınama özeti)
"""
import json, math, os, sys
from collections import defaultdict

import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.normpath(os.path.join(BURA, "..", ".."))
YERLESIM = os.path.join(KOK, "Resources", "YeniSehir", "yerlesim.json")
ARSALAR = os.path.join(KOK, "Resources", "YeniSehir", "arsalar.json")
PLAN = os.path.join(KOK, "Resources", "Sehir", "plan.json")
CIKTI = os.path.join(KOK, "Resources", "YeniSehir", "oyun.json")
DENETIM = os.path.join(KOK, "YeniSehirTest", "c4", "oyun_denetim.txt")

KAT_KALDIRIM, KAT_KOSE, KAT_TASIT, KAT_MEWS, KAT_KAVSAK = 0, 1, 2, 3, 4


def r3(v):
    return round(float(v), 3)


def temiz_cokgen(xy):
    """Ardışık eş noktaları (ve kapanış tekrarını) atar; 3'ten az nokta kalırsa None."""
    P = [(xy[i], xy[i + 1]) for i in range(0, len(xy) - 1, 2)]
    Q = []
    for p in P:
        if not Q or abs(p[0] - Q[-1][0]) > 1e-4 or abs(p[1] - Q[-1][1]) > 1e-4:
            Q.append(p)
    while len(Q) > 1 and abs(Q[0][0] - Q[-1][0]) <= 1e-4 and abs(Q[0][1] - Q[-1][1]) <= 1e-4:
        Q.pop()
    return Q if len(Q) >= 3 else None


def _cap(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def dogrusal_at(Q):
    """Doğru üstündeki ara noktaları atar (kulak kesme bunları içbükey sayıp atlıyor, bazen takılıyordu)."""
    """Ayrıca geri dönen sivri uçları (a, b, a) atar: alanı yok, kulak kesmeyi takıyordu."""
    degisti = True
    while degisti and len(Q) >= 3:
        degisti = False
        for i in range(len(Q)):
            a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            lab, lbc = math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1])
            if lab < 1e-4 or lbc < 1e-4 or abs(_cap(a, b, c)) <= 3e-3 * lab * lbc:
                Q = Q[:i] + Q[i + 1:]
                degisti = True
                break
    return Q


def _kesisim(a, b, c, d):
    """[a, b] ve [c, d] parçalarının iç kesişimi (uçlar hariç) ya da None."""
    d1, d2, d3, d4 = _cap(a, b, c), _cap(a, b, d), _cap(c, d, a), _cap(c, d, b)
    if d1 * d2 < 0 and d3 * d4 < 0:
        t = d3 / (d3 - d4)
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    return None


def basit_parcalar(Q, derinlik=0):
    """Kendini kesen çokgeni kesişim noktalarından basit halkalara böler (üreticinin kaldırım şeridi iç dönemeçte katlanıyor;
    kulak kesme böyle çokgende çokgenin dışına taşan üçgenler üretiyordu). Halkaların birleşimi çokgenin kapladığı yerdir."""
    n = len(Q)
    if n < 3:
        return []
    if derinlik < 40:
        for i in range(n):
            a, b = Q[i], Q[(i + 1) % n]
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                X = _kesisim(a, b, Q[j], Q[(j + 1) % n])
                if X is None:
                    continue
                X = (round(X[0], 3), round(X[1], 3))
                h1 = Q[:i + 1] + [X] + Q[j + 1:]
                h2 = [X] + Q[i + 1:j + 1]
                return basit_parcalar(h1, derinlik + 1) + basit_parcalar(h2, derinlik + 1)
    Q = temiz_cokgen([v for p in Q for v in p])
    if Q is None:
        return []
    Q = dogrusal_at(Q)
    if len(Q) < 3 or abs(alan(Q)) < 1e-5:
        return []
    return [Q]


# ------------------------------------------------------------------ C# OrganikSehir3D.Poligon'un kopyası (kulak kesme)
def kulak_kes(p):
    """OrganikSehir3D.Poligon ile aynı kural: üçgen listesi ve 'kalan' (kesilemeyen köşe sayısı, 0 ise tam)."""
    n = len(p)
    if n < 3:
        return [], n
    alan = 0.0
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        alan += a[0] * b[1] - b[0] * a[1]
    idx = [i if alan > 0 else n - 1 - i for i in range(n)]
    guvenlik = n * n
    uc = []

    def icinde(q, a, b, c):
        d1 = (q[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (q[1] - b[1])
        d2 = (q[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (q[1] - c[1])
        d3 = (q[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (q[1] - a[1])
        neg = d1 < 0 or d2 < 0 or d3 < 0
        pos = d1 > 0 or d2 > 0 or d3 > 0
        return not (neg and pos)

    while len(idx) > 3 and guvenlik > 0:
        guvenlik -= 1
        kesildi = False
        m = len(idx)
        for i in range(m):
            ia, ib, ic = idx[(i + m - 1) % m], idx[i], idx[(i + 1) % m]
            a, b, c = p[ia], p[ib], p[ic]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-7:
                continue
            ic_var = False
            for k in idx:
                if k in (ia, ib, ic):
                    continue
                if icinde(p[k], a, b, c):
                    ic_var = True
                    break
            if ic_var:
                continue
            uc.append((a, b, c))
            idx.pop(i)
            kesildi = True
            break
        if not kesildi:
            break
    if len(idx) == 3:
        uc.append((p[idx[0]], p[idx[1]], p[idx[2]]))
        return uc, 0
    return uc, len(idx)


def alan(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


# ------------------------------------------------------------------ C# YolOturt.Nokta'nın kopyası
class Oturt:
    def __init__(self, v):
        self.W, self.H = v["W"], v["H"]
        self.menzil = v["menzil"]
        self.ileri = [s["ileri"] for s in v["siniflar"]]
        self.ks = v["kenar_s"]
        self.kb = v["kenar_bas"]
        self.nx, self.ny = v["nx"], v["ny"]
        self.db, self.dk = v["dizin_bas"], v["dizin_k"]

    def nokta(self, p, yon, durum, serit=0):
        """durum: dict(kenar, isaret). Dönüş: (şerit noktası ya da None, merkez çizgisine uzaklık)."""
        x = min(self.W - 1, max(0, int(round(p[0])))); y = min(self.H - 1, max(0, int(round(p[1]))))
        i = y * self.W + x
        en_k, en_d, en_q, en_u = -1, 1e9, None, None
        onceki = durum.get("kenar", -1)
        on_d, on_q, on_u = 1e9, None, None
        for j in range(self.db[i], self.db[i + 1]):
            k = self.dk[j]
            for m in range(self.kb[k], self.kb[k + 1] - 1):
                ax, ay, bx, by = self.nx[m], self.ny[m], self.nx[m + 1], self.ny[m + 1]
                abx, aby = bx - ax, by - ay
                L2 = abx * abx + aby * aby
                if L2 < 1e-10:
                    continue
                t = max(0.0, min(1.0, ((p[0] - ax) * abx + (p[1] - ay) * aby) / L2))
                qx, qy = ax + abx * t, ay + aby * t
                d = math.hypot(qx - p[0], qy - p[1])
                L = math.sqrt(L2)
                if d < en_d:
                    en_k, en_d, en_q, en_u = k, d, (qx, qy), (abx / L, aby / L)
                if k == onceki and d < on_d:
                    on_d, on_q, on_u = d, (qx, qy), (abx / L, aby / L)
        if en_k < 0:
            return None, 1e9
        if onceki >= 0 and on_q is not None and on_d <= en_d + 0.12:        # kenar değişiminde gecikme (titremesin)
            en_k, en_d, en_q, en_u = onceki, on_d, on_q, on_u
        dot = yon[0] * en_u[0] + yon[1] * en_u[1]
        yl = math.hypot(*yon)
        if en_k == onceki and (yl < 1e-6 or abs(dot) < 0.3 * yl):
            isaret = durum.get("isaret", 1.0)
        elif yl < 1e-6:
            isaret = durum.get("isaret", 1.0)
        else:
            isaret = 1.0 if dot >= 0 else -1.0
        il = self.ileri[self.ks[en_k]]
        o = il[min(serit, len(il) - 1)] * isaret
        L = (en_q[0] - en_u[1] * o, en_q[1] + en_u[0] * o)
        if math.hypot(L[0] - p[0], L[1] - p[1]) > self.menzil:
            return None, en_d
        durum["kenar"], durum["isaret"] = en_k, isaret
        return L, en_d


def kur(yerlesim, arsalar, plan_yol=PLAN):
    sys.path.insert(0, BURA)
    import c4_yerlesim as Y
    plan = Y.Plan(plan_yol)
    W, H = yerlesim["W"], yerlesim["H"]
    assert arsalar["kenar_sayisi"] == len(yerlesim["kenarlar"]), "arsalar.json başka bir yerlesim.json çalıştırmasından"
    assert yerlesim["plan"] == plan.kimlik == arsalar["plan"], "plan kimliği uyuşmuyor"
    out = dict(surum=1, plan=yerlesim["plan"], W=W, H=H, menzil=yerlesim["oturt"]["menzil"])
    sn = yerlesim["siniflar"]
    out["siniflar"] = [dict(ileri=[], park=[])] + [dict(ileri=sn[str(s)]["ileri"], park=sn[str(s)]["park"]) for s in range(1, 5)]
    kenar = yerlesim["kenarlar"]
    out["kenar_s"] = [e["s"] for e in kenar]
    kb, nx, ny = [0], [], []
    for e in kenar:
        nx += [r3(v) for v in e["x"]]; ny += [r3(v) for v in e["y"]]; kb.append(len(nx))
    out["kenar_bas"], out["nx"], out["ny"] = kb, nx, ny
    out["dizin_bas"], out["dizin_k"] = yerlesim["oturt"]["dizin"]["bas"], yerlesim["oturt"]["dizin"]["k"]

    # ---- çokgenler (katman sırası C# çiziminde z ile)
    s_ = yerlesim["seritler"]
    ct, cb, cxy = [], [0], []
    say = defaultdict(int)
    def ekle(tur, xy):
        Q = temiz_cokgen([r3(v) for v in xy])
        if Q is None:
            say["atilan"] += 1
            return
        parca = basit_parcalar(Q)
        if len(parca) != 1:
            say["bolunen"] += 1
        for Q in parca:
            ct.append(tur)
            for x, y in Q:
                cxy.append(r3(x)); cxy.append(r3(y))
            cb.append(len(cxy) // 2)
            say[tur] += 1
    for k, yan, xy in s_["kaldirim"]:
        ekle(KAT_KALDIRIM, xy)
    for d, xy in s_["kavsak_kaldirim"]:
        ekle(KAT_KOSE, xy)
    for k, xy in s_["tasit"]:
        ekle(KAT_MEWS if kenar[k]["s"] == 4 else KAT_TASIT, xy)
    for d, xy in s_["kavsak"]:
        ekle(KAT_KAVSAK, xy)
    for tur, xy in s_.get("dolgu", []):
        ekle(KAT_KALDIRIM, xy)
    out["cokgen_tur"], out["cokgen_bas"], out["cokgen_xy"] = ct, cb, cxy

    # ---- arsalar
    A = arsalar["arsalar"]
    satir_kare = {}                       # arsa → ilk adres satırının karesi
    for r in arsalar["adres"]:
        for j in r[2:]:
            satir_kare.setdefault(j, (r[0], r[1]))
    yol = plan.yol
    def kayit_karesi(i, a):
        if i in satir_kare:
            return satir_kare[i]
        if a["sahip"] is not None:
            return tuple(a["sahip"])
        if a["kareler"]:
            return tuple(a["kareler"][0])
        ang = math.radians(a["aci"])
        f = (math.cos(ang), math.sin(ang))
        for d in (0.5, 0.8, 1.2, 0.3, 1.6, 0.0):
            d = min(d, max(0.05, a["derin"]))
            x = int(round(a["on"][0] - f[0] * d)); y = int(round(a["on"][1] - f[1] * d))
            if 0 <= x < W and 0 <= y < H and not yol[y, x] and not plan.su[y, x]:
                return (x, y)
        return (min(W - 1, max(0, int(round(a["on"][0])))), min(H - 1, max(0, int(round(a["on"][1])))))
    ars = []
    for i, a in enumerate(A):
        tx, ty = kayit_karesi(i, a)
        ars.append(dict(tur=a["tur"], tip=a["tip"], k=a["k"], yan=a["yan"], s0=r3(a["s"][0]), s1=r3(a["s"][1]),
                        x=r3(a["on"][0]), y=r3(a["on"][1]), aci=round(a["aci"], 2), en=r3(a["en"]), derin=r3(a["derin"]),
                        geri=r3(a["geri"]), bina=r3(a["bina"]), tx=int(tx), ty=int(ty), kose=1 if a["kose"] else 0,
                        adres=int(a["adres"]), es=-1, ex=0.0, ey=0.0))
    # ikiz evler: aynı cephe hattında art arda iki ikiz arsası bir çift (ortak duvar ortak sınırda)
    hat = defaultdict(list)
    for i, a in enumerate(A):
        hat[(a["k"], a["yan"])].append(i)
    cift = 0
    for l in hat.values():
        l.sort(key=lambda i: A[i]["s"][0])
        j = 0
        while j + 1 < len(l):
            p, q = A[l[j]], A[l[j + 1]]
            if p["tur"] == "ikiz" and q["tur"] == "ikiz" and abs(p["s"][1] - q["s"][0]) < 0.03 and not p["kose"] and not q["kose"]:
                t = p["en"] / max(1e-6, p["en"] + q["en"])
                bx = p["on"][0] + (q["on"][0] - p["on"][0]) * t
                by = p["on"][1] + (q["on"][1] - p["on"][1]) * t
                for u, v in ((l[j], l[j + 1]), (l[j + 1], l[j])):
                    ars[u]["es"], ars[u]["ex"], ars[u]["ey"] = v, r3(bx), r3(by)
                cift += 1
                j += 2
            else:
                j += 1
    out["arsalar"] = ars

    # ---- adresler ve kapı arsası (CityMap.GetDoor: ilk yol komşusu sol, sağ, aşağı, yukarı)
    kapi = {b: d for b, d in Y.kapilar(plan)}
    db, dk = out["dizin_bas"], out["dizin_k"]
    ax_, ay_, abas, aars, akapi, aktur, akx, aky, aken, akaci = [], [], [0], [], [], [], [], [], [], []
    tur_say = [0, 0, 0, 0]
    kapisiz = 0
    for r in sorted(arsalar["adres"], key=lambda r: (r[0], r[1])):
        t = (r[0], r[1]); l = r[2:]
        ax_.append(t[0]); ay_.append(t[1]); aars += l; abas.append(len(aars))
        d = kapi.get(t)
        sec, tur = l[0], 3
        if d is None:
            kapisiz += 1
        else:
            i = d[1] * W + d[0]
            yakin = set(dk[db[i]:db[i + 1]])
            if A[l[0]]["k"] in yakin:
                sec, tur = l[0], 0
            else:
                for j in l[1:]:
                    if A[j]["k"] in yakin:
                        sec, tur = j, 1
                        break
                else:
                    for j in l:
                        if A[j]["kose"] and A[j]["kose"]["k"] in yakin:
                            sec, tur = j, 2
                            break
        tur_say[tur] += 1
        akapi.append(sec); aktur.append(tur)
        g = [j for j in l if A[j]["k"] == A[sec]["k"] and A[j]["yan"] == A[sec]["yan"]]
        en = sum(A[j]["en"] for j in g)
        cx = sum(A[j]["on"][0] * A[j]["en"] for j in g) / max(1e-6, en)
        cy = sum(A[j]["on"][1] * A[j]["en"] for j in g) / max(1e-6, en)
        akx.append(r3(cx)); aky.append(r3(cy)); aken.append(r3(en)); akaci.append(round(A[sec]["aci"], 2))
    out.update(adres_x=ax_, adres_y=ay_, adres_bas=abas, adres_arsa=aars, adres_kapi=akapi, adres_kapi_tur=aktur,
               adres_kx=akx, adres_ky=aky, adres_ken=aken, adres_kaci=akaci)
    bilgi = dict(cokgen=dict(say), cift=cift, kapi_tur=tur_say, kapisiz=kapisiz, plan=plan)
    return out, bilgi


def denetle(v, bilgi, dogrulama=600):
    """C#'ın okuyacağı alanları sınar: diziler, dizin aralıkları, kulak kesme, YolOturt kapsaması, kapı eşlemesi."""
    sys.path.insert(0, BURA)
    import c4_yerlesim as Y
    plan = bilgi["plan"]
    satir = []
    hata = []
    W, H = v["W"], v["H"]
    nK = len(v["kenar_s"])
    if len(v["kenar_bas"]) != nK + 1 or v["kenar_bas"][-1] != len(v["nx"]) or len(v["nx"]) != len(v["ny"]):
        hata.append("kenar dizileri")
    if any(v["kenar_bas"][i + 1] - v["kenar_bas"][i] < 2 for i in range(nK)):
        hata.append("2'den az noktalı kenar")
    if len(v["dizin_bas"]) != W * H + 1 or v["dizin_bas"][-1] != len(v["dizin_k"]) or any(k < 0 or k >= nK for k in v["dizin_k"]):
        hata.append("dizin")
    if any(s < 1 or s > 4 for s in v["kenar_s"]) or len(v["siniflar"]) != 5 or any(not v["siniflar"][s]["ileri"] for s in range(1, 5)):
        hata.append("sınıflar")
    nC = len(v["cokgen_tur"])
    if len(v["cokgen_bas"]) != nC + 1 or v["cokgen_bas"][-1] * 2 != len(v["cokgen_xy"]):
        hata.append("çokgen dizileri")
    nA = len(v["arsalar"])
    for a in v["arsalar"]:
        if not (0 <= a["tx"] < W and 0 <= a["ty"] < H) or not (0 <= a["k"] < nK) or a["es"] >= nA:
            hata.append("arsa alanı"); break
    nR = len(v["adres_x"])
    for ad in ("adres_y", "adres_kapi", "adres_kapi_tur", "adres_kx", "adres_ky", "adres_ken", "adres_kaci"):
        if len(v[ad]) != nR:
            hata.append(ad)
    if len(v["adres_bas"]) != nR + 1 or v["adres_bas"][-1] != len(v["adres_arsa"]) or any(j < 0 or j >= nA for j in v["adres_arsa"]):
        hata.append("adres satırları")
    satir.append("dizi denetimi: " + ("TAMAM" if not hata else "HATA " + ", ".join(hata)))
    # C# sınıflarının alanları (Scripts/World/YeniSehir.cs: Veri, Arsa, Sinif) ile JSON anahtarları birebir aynı mı
    cs = os.path.join(KOK, "Scripts", "World", "YeniSehir.cs")
    if os.path.exists(cs):
        import re
        metin = open(cs, encoding="utf-8").read()
        def alanlar(sinif):
            m = re.search(r"public class " + sinif + r"\s*\{(.*?)\n        \}", metin, re.S)
            if not m:
                return None
            ad = {}
            for tur, adlar in re.findall(r"public\s+([\w\[\]]+)\s+([\w\s,]+);", m.group(1)):
                for a in adlar.split(","):
                    ad[a.strip()] = tur
            return ad
        def tur_uyar(tur, deger):
            # JsonUtility: int alana ondalıklı sayı yazılmasın; dizilerin öğeleri de
            if tur.endswith("[]"):
                return isinstance(deger, list) and all(tur_uyar(tur[:-2], x) for x in deger[:2000])
            if tur == "int":
                return isinstance(deger, int) and not isinstance(deger, bool)
            if tur == "float":
                return isinstance(deger, (int, float)) and not isinstance(deger, bool)
            if tur == "string":
                return isinstance(deger, str)
            return True
        for sinif, ornek in (("Veri", v), ("Arsa", v["arsalar"][0]), ("Sinif", v["siniflar"][1])):
            a_cs = alanlar(sinif)
            if a_cs is None:
                hata.append("C# sınıfı yok: " + sinif); continue
            eksik_cs = sorted(set(ornek) - set(a_cs))
            eksik_js = sorted(set(a_cs) - set(ornek) - ({"denetim"} if sinif == "Veri" else set()))
            if eksik_cs or eksik_js:
                hata.append(f"C# {sinif} alanları: JSON'da olup C#'ta olmayan {eksik_cs}, C#'ta olup JSON'da olmayan {eksik_js}")
            ornekler = v["arsalar"] if sinif == "Arsa" else v["siniflar"][1:] if sinif == "Sinif" else [ornek]
            yanlis = sorted({ad for o in ornekler for ad, tur in a_cs.items() if ad in o and not tur_uyar(tur, o[ad])})
            if yanlis:
                hata.append(f"C# {sinif} alan türü uymuyor: {yanlis}")
        satir.append("C# alan denetimi (YeniSehir.cs Veri / Arsa / Sinif ↔ oyun.json): " + ("TAMAM" if not any("C#" in h for h in hata) else "HATA"))

    # kulak kesme (C# Poligon ile aynı kural): bütün çokgenler tam üçgenlenmeli
    def icinde(q, P):
        x, y = q
        c = False
        for i in range(len(P)):
            a, b = P[i], P[i - 1]
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
                c = not c
        return c
    eksik, alan_fark, disari_uc, disari_alan = 0, 0.0, 0, 0.0
    xy = v["cokgen_xy"]
    for c in range(nC):
        P = [(xy[2 * i], xy[2 * i + 1]) for i in range(v["cokgen_bas"][c], v["cokgen_bas"][c + 1])]
        uc, kalan = kulak_kes(P)
        A0 = abs(alan(P))
        A1 = sum(abs(alan(list(t))) for t in uc)
        if kalan and A0 - A1 > 0.005 * A0:        # takılıp kalan köşeler alansızsa (doğrusal) eksik sayılmaz
            eksik += 1
        if A0 > 1e-6:
            alan_fark = max(alan_fark, abs(A1 - A0) / A0)
        for t in uc:
            a_ = abs(alan(list(t)))
            if a_ > 1e-5 and not icinde(((t[0][0] + t[1][0] + t[2][0]) / 3, (t[0][1] + t[1][1] + t[2][1]) / 3), P):
                disari_uc += 1; disari_alan += a_
    if eksik or alan_fark > 0.01 or disari_uc:
        hata.append("kulak kesme")
    satir.append(f"çokgen {nC} (katman {bilgi['cokgen']}); C# Poligon kuralıyla alanı eksik üçgenlenen {eksik}, en büyük alan farkı "
                 f"%{100 * alan_fark:.2f}, çokgen dışına taşan üçgen {disari_uc} ({disari_alan:.3f} kare²)")

    # YolOturt: bütün yol kare merkezleri ve FindPath + Yumusat yolculuklarının örnekleri (hareket yönüyle)
    O = Oturt(v)
    ys_, xs_ = np.nonzero(plan.yol)
    merkez_disi, merkez_en = 0, 0.0
    for x, y in zip(xs_, ys_):
        L, _ = O.nokta((float(x), float(y)), (0.0, 0.0), {})
        if L is None:
            merkez_disi += 1
        else:
            merkez_en = max(merkez_en, math.hypot(L[0] - x, L[1] - y))
    satir.append(f"YolOturt yol kare merkezi {len(xs_)}: menzil ({O.menzil}) dışı {merkez_disi}, şerit noktasına en uzak {merkez_en:.3f} kare")
    yollar = Y.yolculuk_ornekleri(plan, dogrulama, 20261221)
    n, disari, sicrama, ters = 0, 0, 0, 0
    uz = []
    for p, bina in yollar:
        P = Y.yolculuk_noktalari(p, bina, 0.25)
        durum = {}
        onceki = None
        for i in range(len(P)):
            yon = (P[i] - P[i - 1]) if i > 0 else (P[1] - P[0] if len(P) > 1 else np.zeros(2))
            L, _ = O.nokta((float(P[i][0]), float(P[i][1])), (float(yon[0]), float(yon[1])), durum)
            n += 1
            if L is None:
                disari += 1; onceki = None
                continue
            uz.append(math.hypot(L[0] - P[i][0], L[1] - P[i][1]))
            if onceki is not None and math.hypot(L[0] - onceki[0], L[1] - onceki[1]) > 0.6:
                sicrama += 1
            # soldan akış: şerit noktası hareket yönünün solunda mı (orta çizgiye göre)
            onceki = L
    uz = np.array(uz) if uz else np.zeros(1)
    satir.append(f"YolOturt yolculuk ({len(yollar)} yolculuk, 0,25 adım, {n} örnek): menzil dışı {disari}, şeride uzaklık ortanca "
                 f"{np.median(uz):.3f} / %95 {np.percentile(uz, 95):.3f} / en {uz.max():.3f} kare; 0,6 kareden büyük şerit sıçraması "
                 f"{sicrama} (C# görüntüde yumuşatır)")
    # soldan akış sınaması: düz bir kenar boyunca a→b ve b→a giden iki noktanın şerit noktası yönün solunda
    sol_ok, sol_n = 0, 0
    for k in range(0, nK, 7):
        a0, a1 = v["kenar_bas"][k], v["kenar_bas"][k + 1]
        if a1 - a0 < 2:
            continue
        ax, ay, bx, by = v["nx"][a0], v["ny"][a0], v["nx"][a0 + 1], v["ny"][a0 + 1]
        L_ = math.hypot(bx - ax, by - ay)
        if L_ < 0.3 or v["siniflar"][v["kenar_s"][k]]["ileri"][0] <= 0:
            continue
        u = ((bx - ax) / L_, (by - ay) / L_)
        m = ((ax + bx) / 2, (ay + by) / 2)
        for sgn in (1, -1):
            d = {"kenar": k}
            L, _ = O.nokta(m, (u[0] * sgn, u[1] * sgn), d)
            if L is None or d.get("kenar") != k:
                continue
            sol_n += 1
            # sol: (hareket × (L − m)).z > 0
            if (u[0] * sgn) * (L[1] - m[1]) - (u[1] * sgn) * (L[0] - m[0]) > 0:
                sol_ok += 1
    satir.append(f"soldan akış: şerit noktası hareket yönünün solunda {sol_ok} / {sol_n}")

    kt = bilgi["kapi_tur"]
    tum = max(1, sum(kt))
    satir.append(f"kapı eşlemesi ({tum} adres, kapısız {bilgi['kapisiz']}): ana arsa kapının yolunda %{100 * kt[0] / tum:.1f}, "
                 f"satırdaki başka arsa %{100 * kt[1] / tum:.1f}, köşe arsasının yan cephesi %{100 * kt[2] / tum:.1f}, "
                 f"arka / yan sokak (bina ana yoluna bakar, kurye arka girişe) %{100 * kt[3] / tum:.1f}")
    # kapı arsasının ön yüzü kapı karesine ne kadar yakın (dükkân binası bu arsaya kurulur)
    kapi = {b: d for b, d in Y.kapilar(plan)}
    uzak = []
    for i in range(nR):
        t = (v["adres_x"][i], v["adres_y"][i])
        d = kapi.get(t)
        if d is None or v["adres_kapi_tur"][i] == 3:
            continue
        a = v["arsalar"][v["adres_kapi"][i]]
        uzak.append(math.hypot(a["x"] - d[0], a["y"] - d[1]))
    uzak = np.array(uzak) if uzak else np.zeros(1)
    satir.append(f"kapı arsasının ön yüzü ile kapı karesi arası: ortanca {np.median(uzak):.2f}, %95 {np.percentile(uzak, 95):.2f} kare")
    satir.append(f"arsa {nA}, ikiz çifti {bilgi['cift']}, adres {nR}")
    return satir, hata


def yaz(yerlesim_yol=YERLESIM, arsa_yol=ARSALAR, cikti=CIKTI, plan_yol=PLAN, denetim_yol=DENETIM, dogrulama=600):
    yerlesim = json.load(open(yerlesim_yol, encoding="utf-8"))
    arsalar = json.load(open(arsa_yol, encoding="utf-8"))
    v, bilgi = kur(yerlesim, arsalar, plan_yol)
    satir, hata = denetle(v, bilgi, dogrulama)
    v["denetim"] = " | ".join(satir)
    with open(cikti, "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, separators=(",", ":"))
    # okuma sınaması: dosyadan yeniden okunan değerler aynı mı
    geri = json.load(open(cikti, encoding="utf-8"))
    for ad in ("kenar_s", "kenar_bas", "dizin_bas", "dizin_k", "cokgen_tur", "cokgen_bas", "adres_arsa", "adres_kapi"):
        if geri[ad] != v[ad]:
            hata.append("yeniden okuma: " + ad)
    satir.append(f"oyun.json {os.path.getsize(cikti) / 1e6:.2f} MB")
    os.makedirs(os.path.dirname(denetim_yol), exist_ok=True)
    with open(denetim_yol, "w", encoding="utf-8") as f:
        f.write("\n".join(satir) + "\n")
    print("C4-3 oyun.json:\n  " + "\n  ".join(satir))
    if hata:
        print("HATA: " + ", ".join(hata))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(yaz())
