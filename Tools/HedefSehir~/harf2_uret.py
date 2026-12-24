#!/usr/bin/env python3
"""Dükkân ve kurum tabelalarının harflerini harf2.h'ye yazar (yalnız yazı takımı değişecekse çalıştırılır; fonttools ister).
Kullanım: python3 -I harf2_uret.py ComicRelief-Bold.ttf 'Lora-Italic[wght].ttf' 'Gelasio[wght].ttf' Poppins-Bold.ttf 'Montserrat[wght].ttf' 'Gelasio-Italic[wght].ttf' > harf2.h
Yazı tipleri SIL OFL lisanslı. Büyük ve küçük harf, rakam, noktalama; kuyruklar (g p q y j) taban çizgisinin altına iner.
Birim: büyük harf boyu 200. Akış (kısa sayılar): biçim*2+ayrıntı, harf, ilerleme, köşe, çevre, üçgen sayısı, sonra köşeler, çevre boyları, üçgenler.
Harf arası düzeltme (kern) HARF2_K dizisinde: biçim, sol, sağ, fark."""
import importlib.util
import os
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

_s = importlib.util.spec_from_file_location('hu', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harf_uret.py'))
hu = importlib.util.module_from_spec(_s); _a = sys.argv; sys.argv = ['x']; _o = sys.stdout; sys.stdout = open(os.devnull, 'w'); _s.loader.exec_module(hu); sys.stdout = _o; sys.argv = _a

BUYUK = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&.,-+'!:"
KUCUK = "abcdefghijklmnopqrstuvwxyz"
E_AKSAN = 1                                     # kod 1 = é (Café)


def kernler(f, ad2c):
    """GPOS 'kern' çiftleri (yalnız kullanılan harfler)"""
    K = {}
    if 'GPOS' not in f:
        return K
    g = f['GPOS'].table
    ix = {i for r in g.FeatureList.FeatureRecord if r.FeatureTag == 'kern' for i in r.Feature.LookupListIndex}
    for i in sorted(ix):
        for st in g.LookupList.Lookup[i].SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if st.LookupType != 2:
                continue
            kap = set(st.Coverage.glyphs)
            if st.Format == 1:
                for a, ps in zip(st.Coverage.glyphs, st.PairSet):
                    if a in ad2c:
                        for r in ps.PairValueRecord:
                            if r.SecondGlyph in ad2c and r.Value1:
                                K.setdefault((a, r.SecondGlyph), getattr(r.Value1, 'XAdvance', 0) or 0)
            else:
                for a in ad2c:
                    if a not in kap:
                        continue
                    s1 = st.ClassDef1.classDefs.get(a, 0)
                    for b in ad2c:
                        v = st.Class1Record[s1].Class2Record[st.ClassDef2.classDefs.get(b, 0)].Value1
                        if v:
                            K.setdefault((a, b), getattr(v, 'XAdvance', 0) or 0)
    return K


def birlestir(gs, ad):
    """üst üste binen çevreleri birleştir (değişken yazı tiplerinde sık); skia yoksa olduğu gibi"""
    try:
        import pathops
        p = pathops.Path(); gs[ad].draw(p.getPen(glyphSet=gs)); p.simplify(fix_winding=True)
        k = DecomposingRecordingPen({}); p.draw(k)

        class G:
            width = gs[ad].width

            def draw(self, pen):
                k.replay(pen)
        return {ad: G()}
    except ImportError:
        return gs


H, KL, top = [], [], {}
for bic, yol in enumerate(sys.argv[1:7]):
    for ek, ag in (((bic, 700),) if bic != 4 else ((4, 600), (6, 700))):
        f = TTFont(yol)
        if 'fvar' in f:
            f = instantiateVariableFont(f, {'wght': ag})
        gs, cm = f.getGlyphSet(), f.getBestCmap()
        o = 200 / (f['OS/2'].sCapHeight or 700)
        har = {c: ord(c) for c in BUYUK + (KUCUK if bic != 4 else '')}
        if bic != 4:
            har['é'] = E_AKSAN
        for lod, tol in ((0, 1.1 if bic in (3, 4) else 2.0), (1, 20.)):      # düz yazı tiplerinde yuvarlaklar iri, daha sık böl
            for u, kod in har.items():
                ad = cm[ord(u)]
                cv = hu.cevreler(birlestir(gs, ad), ad, o, tol)
                if not cv:
                    continue
                if hu.alan(max(cv, key=lambda r: abs(hu.alan(r)))) < 0:
                    cv = [r[::-1] for r in cv]
                dis = [r for r in cv if hu.alan(r) > 0]; dl = [r for r in cv if hu.alan(r) < 0]
                V, C, T = [], [], []
                for d in dis:
                    v, k, t = hu.ucgenle(d, [q for q in dl if hu.icinde(q[0], d)])
                    b = len(V); V += v; C += k; T += [tuple(b + x for x in z) for z in t]
                top[ek, lod] = top.get((ek, lod), 0) + len(T)
                H += [ek * 2 + lod, kod, round(gs[ad].width * o), len(V), len(C), len(T)] + [x for p in V for x in p] + C + [x for t in T for x in t]
        H_bos = round(gs[cm[32]].width * o)
        KL += [ek, 32, 32, H_bos]               # (32,32) = boşluk eni
        ad2c = {cm[ord(u)]: k for u, k in har.items()}
        for (a, b), v in kernler(f, ad2c).items():
            v = round(v * o)
            if abs(v) >= 3:
                KL += [ek, ad2c[a], ad2c[b], v]
        sys.stderr.write('biçim %d: lod0 ort %.0f lod1 ort %.0f üçgen\n' % (ek, top[ek, 0] / len(har), top[ek, 1] / len(har)))


def dizi(ad, L):
    print('static const short %s[]={' % ad)
    for i in range(0, len(L), 400):
        print(','.join(map(str, L[i:i + 400])) + ',')
    print('};')


print('// harf2_uret.py çıktısı: tabela yazı tipleri (elle düzenlenmez). Biçim: 0 Comic Relief 1 Lora eğik 2 Gelasio 3 Poppins 4 Montserrat SemiBold 5 Gelasio eğik 6 Montserrat Bold')
print('#pragma once')
dizi('HARF2_', H)
dizi('HARF2_K', KL)
