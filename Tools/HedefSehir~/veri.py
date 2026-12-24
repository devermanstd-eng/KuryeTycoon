#!/usr/bin/env python3
"""oyun.json + yerlesim.json + plan.json -> veri.txt (uret.cpp'nin okuduğu düz metin). Kullanım: python3 veri.py <depo kökü> <veri.txt>"""
import json, sys
K, cikti = sys.argv[1], sys.argv[2]
o = json.load(open(K + '/Resources/YeniSehir/oyun.json'))
y = json.load(open(K + '/Resources/YeniSehir/yerlesim.json'))
p = json.load(open(K + '/Resources/Sehir/plan.json'))
f = open(cikti, 'w')
w = lambda *a: print(*a, file=f)
A = o['arsalar']
w('ARSA', len(A))
for a in A:
    w(a['tur'], a['k'], a['yan'], a['s0'], a['s1'], a['x'], a['y'], a['aci'], a['en'], a['derin'], a['geri'], a['bina'], a['tx'], a['ty'], a['kose'], a['es'], a['ex'], a['ey'])
E = y['kenarlar']
w('KENAR', len(E))
for i, e in enumerate(E):
    b0, b1 = o['kenar_bas'][i], o['kenar_bas'][i + 1]
    k = e['kopru']
    w(e['s'], e['t'][0], e['t'][1], e['L'], len(k), *[v for r in k for v in r], b1 - b0, *[v for j in range(b0, b1) for v in (o['nx'][j], o['ny'][j])])
T = o['cokgen_tur']
w('COKGEN', len(T))
for i, t in enumerate(T):
    b0, b1 = o['cokgen_bas'][i], o['cokgen_bas'][i + 1]
    w(t, b1 - b0, *o['cokgen_xy'][2 * b0:2 * b1])
S = y['isaretler']
w('ISARET', len(S))
for s in S:
    r = s.get('s', 0)
    r = r if isinstance(r, list) else [r, r]
    w(s['tur'], s.get('k', -1), s.get('yan', 0), r[0], r[1], s.get('d', 0), s.get('x', 0), s.get('y', 0), s.get('aci', 0), s.get('en', 0), s.get('boy', 0))
B = y['kopruler']
w('KOPRU', len(B))
for b in B:
    w(b['k'], b['s'][0], b['s'][1], b['tabla'], b['sinif'])
ray = p['demiryolu'] if isinstance(p['demiryolu'], list) else [p['demiryolu']]
mez = p['mezarlik'] if isinstance(p['mezarlik'], list) else [p['mezarlik']]
for ad, L in (('SU', p['su']), ('PARK', p['park']), ('RAY', [r for r in ray if r]), ('MEZAR', [m for m in mez if m])):
    w(ad, len(L))
    for c in L:
        w(len(c['x']), *[v for q in zip(c['x'], c['y']) for v in q])
T = p['tarlalar']
w('TARLA', len(T))
for t in T:
    w(t['tur'], t['aci'], len(t['x']), *[v for q in zip(t['x'], t['y']) for v in q])
Y = p['kirYollari']
w('KIRYOL', len(Y))
for r in Y:
    w(r['sinif'], len(r['x']), *[v for q in zip(r['x'], r['y']) for v in q])
N = p['kirNehir']
w('KIRNEHIR', len(N))
for r in N:
    w(len(r['x']), *[v for q in zip(r['x'], r['y'], r['g']) for v in q])
K = p['kirEvleri']
w('KIREV', len(K['x']))
for q in zip(K['tur'], K['aci'], K['x'], K['y']): w(*q)
K = p['ciftlikYapilari']
w('CIFTYAPI', len(K['x']))
for q in zip(K['tur'], K['aci'], K['x'], K['y']): w(*q)
K = p['ciftlikler']
w('CIFTLIK', len(K['x']))
for q in zip(K['x'], K['y']): w(*q)
# oyun kareleri (merkez garajının karesi: yol, bölge, semt)
w('PLANKARE', p['H'])
for r in range(p['H']):
    w(p['kare'][r], p['zone'][r], p['bolge'][r])
f.close()
