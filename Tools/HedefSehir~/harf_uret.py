#!/usr/bin/env python3
"""Tabela harflerinin çokgenlerini harf.h'ye yazar (yalnız harf seti değişecekse çalıştırılır; fonttools ister).
Kullanım: python3 -I harf_uret.py 'Roboto[wdth,wght].ttf' 'Bitter[wght].ttf' Poppins-Bold.ttf > harf.h
Kaynak yazı tipleri SIL OFL lisanslı (Roboto dar kalın, Bitter; rakamlar Poppins, iki biçimde ortak). Küçük harfler: i o u c s g e = İ Ö Ü Ç Ş Ğ É.
Birim: büyük harf boyu 200. Her harf: ilerleme, köşeler, çevreler (dış ve delikler), üçgenler."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.varLib.instancer import instantiateVariableFont

HARFLER = {c: c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&.-+'"}
HARFLER.update({'i': 'İ', 'o': 'Ö', 'u': 'Ü', 'c': 'Ç', 's': 'Ş', 'g': 'Ğ', 'e': 'É'})


def cevreler(gs, ad, o, tol):
    k = DecomposingRecordingPen(gs); gs[ad].draw(k)
    c, r, p0 = [], [], None

    def egri(f):
        # eğriyi kirişe göre böl
        a, m, b = f(0), f(.5), f(1)
        d = ((m[0] - (a[0] + b[0]) / 2) ** 2 + (m[1] - (a[1] + b[1]) / 2) ** 2) ** .5
        n = max(1, min(6, round((d / tol) ** .5 + .15)))
        for i in range(1, n + 1):
            r.append(f(i / n))
    for op, a in k.value:
        a = [(x * o, y * o) for x, y in a] if a and a[0] is not None else a
        if op == 'moveTo':
            r = [a[0]]
        elif op == 'lineTo':
            r.append(a[0])
        elif op == 'qCurveTo':
            nk = list(a)
            p = r[-1]
            for i in range(len(nk) - 1):
                q = nk[i]
                s = nk[i + 1] if i == len(nk) - 2 else ((q[0] + nk[i + 1][0]) / 2, (q[1] + nk[i + 1][1]) / 2)
                egri(lambda t, p=p, q=q, s=s: tuple((1 - t) ** 2 * p[j] + 2 * t * (1 - t) * q[j] + t * t * s[j] for j in (0, 1)))
                p = s
        elif op == 'curveTo':
            p = r[-1]; q, w, s = a
            egri(lambda t: tuple((1 - t) ** 3 * p[j] + 3 * t * (1 - t) ** 2 * q[j] + 3 * t * t * (1 - t) * w[j] + t ** 3 * s[j] for j in (0, 1)))
        elif op in ('closePath', 'endPath'):
            c.append(r)
    son = []
    for r in c:
        r = [(round(x), round(y)) for x, y in r]
        r = [p for i, p in enumerate(r) if p != r[i - 1]]
        for esik in (.0, tol * .45):          # düz giden ve çok yakın köşeleri at
            i = 0
            while i < len(r) and len(r) > 3:
                a, b, d = r[i - 1], r[i], r[(i + 1) % len(r)]
                L = ((d[0] - a[0]) ** 2 + (d[1] - a[1]) ** 2) ** .5 or 1
                u = abs((b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])) / L
                if u <= esik + .6:
                    r.pop(i)
                else:
                    i += 1
        if len(r) > 2:
            son.append(r)
    return son


def alan(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) / 2


def icinde(p, r):
    ic = False
    for i in range(len(r)):
        a, b = r[i - 1], r[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            ic = not ic
    return ic


def kes(a, b, c, d):
    def s(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return s(a, b, c) * s(a, b, d) < 0 and s(c, d, a) * s(c, d, b) < 0


def ucgenle(dis, delik):
    """köşe numaraları listesi; delikler köprüyle dışa bağlanır, sonra kulak kesme"""
    P = list(dis); ix = list(range(len(dis))); tum = [dis] + delik; ofs = [0]
    for r in tum[:-1]:
        ofs.append(ofs[-1] + len(r))
    V = [p for r in tum for p in r]
    for h in sorted(range(len(delik)), key=lambda h: -max(p[0] for p in delik[h])):
        r = delik[h]; b = ofs[h + 1]; en = None
        for j, p in enumerate(r):
            for i, v in enumerate(ix):
                q = V[v]; m = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
                if en and m >= en[0]:
                    continue
                if any(kes(p, q, V[ix[k - 1]], V[ix[k]]) for k in range(len(ix))) or any(kes(p, q, z[k - 1], z[k]) for z in delik for k in range(len(z))):
                    continue
                o = V[ix[i - 1]]; s = V[ix[(i + 1) % len(ix)]]      # köprü iç açıda olsun
                c1 = (q[0] - o[0]) * (p[1] - o[1]) - (q[1] - o[1]) * (p[0] - o[0]); c2 = (s[0] - q[0]) * (p[1] - q[1]) - (s[1] - q[1]) * (p[0] - q[0])
                dk = (q[0] - o[0]) * (s[1] - q[1]) - (q[1] - o[1]) * (s[0] - q[0])
                if (c1 > 0 and c2 > 0) if dk > 0 else (c1 > 0 or c2 > 0):
                    en = (m, i, j)
        _, i, j = en
        ix = ix[:i + 1] + [b + (j + k) % len(r) for k in range(len(r) + 1)] + ix[i:]
    T = []
    while len(ix) > 3:
        en = None
        for i in range(len(ix)):
            a, b, c = V[ix[i - 1]], V[ix[i]], V[ix[(i + 1) % len(ix)]]
            d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if d <= 0:
                if d == 0:
                    en = (9e9, i); break
                continue
            ok = True
            for v in ix:
                p = V[v]
                if p in (a, b, c):
                    continue
                if all((y[0] - x[0]) * (p[1] - x[1]) - (y[1] - x[1]) * (p[0] - x[0]) >= 0 for x, y in ((a, b), (b, c), (c, a))):
                    ok = False; break
            if ok:
                L = [((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2) ** .5 for x, y in ((a, b), (b, c), (c, a))]
                k = d / max(L) ** 2
                if en is None or k > en[0]:
                    en = (k, i)
        if en is None:
            sys.stderr.write("kulak yok\n"); break
        i = en[1]
        if en[0] < 9e8:
            T.append((ix[i - 1], ix[i], ix[(i + 1) % len(ix)]))
        ix.pop(i)
    if len(ix) == 3:
        T.append(tuple(ix))
    return V, [len(r) for r in tum], T


def yaz(yol, st):
    f = TTFont(yol)
    if 'fvar' in f:
        ek = {a.axisTag for a in f['fvar'].axes}
        f = instantiateVariableFont(f, {'wght': 800, 'wdth': 82} if 'wdth' in ek else {'wght': 700})
    gs = f.getGlyphSet(); cm = f.getBestCmap(); cap = f['OS/2'].sCapHeight or 700; o = 200 / cap
    top = [0, 0]
    for lod, tol in ((0, 3.2), (1, 17.)):
        for c, u in HARFLER.items():
            if c.isdigit() != (st == 2):
                continue
            ad = cm[ord(u)]; cv = cevreler(gs, ad, o, tol)
            isaret = -1 if sum(1 for r in cv if alan(r) < 0) * 1 and alan(max(cv, key=lambda r: abs(alan(r)))) < 0 else 1
            cv = [r if isaret > 0 else r[::-1] for r in cv]
            dis = [r for r in cv if alan(r) > 0]; dl = [r for r in cv if alan(r) < 0]
            V, C, T = [], [], []
            for d in dis:
                v, k, t = ucgenle(d, [q for q in dl if icinde(q[0], d)])
                b = len(V); V += v; C += k; T += [tuple(b + x for x in z) for z in t]
            top[lod] += len(T)
            print('{%d,%d,%d,{%s},{%s},{%s}},' % (st % 2 * 2 + lod, ord(c), round(gs[ad].width * o), ','.join('%d,%d' % p for p in V), ','.join(map(str, C)), ','.join('%d,%d,%d' % t for t in T)))
    sys.stderr.write('%s: %s üçgen\n' % (yol, top))


if __name__ != '__main__':
    sys.argv = ['x']
print('// harf_uret.py çıktısı: tabela harfleri (elle düzenlenmez). st*2+ayrıntı, harf, ilerleme, köşeler, çevre boyları, üçgenler')
print('#pragma once\nstruct HarfV{int s,c,en;std::vector<short> v;std::vector<short> k;std::vector<short> t;};\nstatic const std::vector<HarfV> HARF_V={')
for st, y in enumerate(sys.argv[1:4]):
    yaz(y, st)
print('};')
