#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · eksik çeviri listesi (u165)

Önce dil_sar.py'yi çalıştır (kaliplar.txt güncellenir), sonra repo kökünden (Assets/KuryeTycoon):

    python3 Tools/Dil/dil_eksik.py              # en.txt'de karşılığı olmayan kalıplar (dosya<TAB>kalıp)
    python3 Tools/Dil/dil_eksik.py --ekle       # eksikleri en.txt'nin sonuna "kalıp<TAB>" olarak ekler (İngilizcesini yaz)

Ürün adları (Data/Menus.cs) ayrıca: Menus.Parse adı Dil.L ile çevirir; yeni ürün eklersen adını en.txt'ye de yaz.
"""
import os, sys
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EN = os.path.join(KOK, 'Resources', 'Dil', 'en.txt')
tablo = set()
for l in open(EN, encoding='utf-8'):
    if '\t' not in l:
        continue
    tablo.add(l.split('\t', 1)[0])
eksik = []
for l in open(os.path.join(KOK, 'Tools', 'Dil', 'kaliplar.txt'), encoding='utf-8'):
    if '\t' not in l:
        continue
    dosya, kalip = l.rstrip('\n').split('\t', 1)
    if kalip not in tablo:
        eksik.append((dosya, kalip))
for d, k in eksik:
    print('%s\t%s' % (d, k))
if '--ekle' in sys.argv and eksik:
    with open(EN, 'a', encoding='utf-8', newline='\n') as f:
        for _, k in eksik:
            f.write('%s\t\n' % k)
print('eksik: %d' % len(eksik), file=sys.stderr)
