#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · eksik çeviri listesi (u165)

Önce dil_sar.py'yi çalıştır (kaliplar.txt güncellenir), sonra repo kökünden (Assets/KuryeTycoon):

    python3 Tools/Dil/dil_eksik.py              # her dil tablosunda (Resources/Dil/*.txt) karşılığı olmayan kalıplar
    python3 Tools/Dil/dil_eksik.py en           # yalnız bir dil
    python3 Tools/Dil/dil_eksik.py --ekle       # eksikleri tabloların sonuna "kalıp<TAB>" olarak ekler (çevirisini yaz)

Ürün adları (Data/Menus.cs) ayrıca: Menus.Parse adı Dil.L ile çevirir; yeni ürün eklersen adını tablolara da yaz.
"""
import glob, os, sys
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
kaliplar = []
for l in open(os.path.join(KOK, 'Tools', 'Dil', 'kaliplar.txt'), encoding='utf-8'):
    if '\t' not in l:
        continue
    kaliplar.append(l.rstrip('\n').split('\t', 1))
diller = [a for a in sys.argv[1:] if not a.startswith('--')]
toplam = 0
for yol in sorted(glob.glob(os.path.join(KOK, 'Resources', 'Dil', '*.txt'))):
    kod = os.path.splitext(os.path.basename(yol))[0]
    if diller and kod not in diller:
        continue
    tablo = set()
    for l in open(yol, encoding='utf-8'):
        if '\t' in l:
            tr, c = l.rstrip('\n').split('\t', 1)
            if c.strip():
                tablo.add(tr)
    eksik = []
    for dosya, kalip in kaliplar:
        if kalip not in tablo and kalip not in [e[1] for e in eksik]:
            eksik.append((dosya, kalip))
    for d, k in eksik:
        print('%s\t%s\t%s' % (kod, d, k))
    if '--ekle' in sys.argv and eksik:
        with open(yol, 'a', encoding='utf-8', newline='\n') as f:
            for _, k in eksik:
                f.write('%s\t\n' % k)
    toplam += len(eksik)
    print('%s: eksik %d' % (kod, len(eksik)), file=sys.stderr)
print('toplam eksik: %d' % toplam, file=sys.stderr)
