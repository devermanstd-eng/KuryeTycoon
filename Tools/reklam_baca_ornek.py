#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · reklam panosu ve baca verisi: örnek üretici ve düzen denetimi

    python3 Tools/reklam_baca_ornek.py                 # geçici klasöre örnek yazar, geri okur, C# okuma sırasıyla karşılaştırır
    python3 Tools/reklam_baca_ornek.py --klasor X      # örnekleri X'e yazar
    python3 Tools/reklam_baca_ornek.py --oku X         # X'teki hedef_reklam.bytes / hedef_baca.bytes dosyalarını denetler ve özetler

Biçim (küçük uçlu, sıkıştırmasız):
    hedef_reklam.bytes  'RKL1', int32 n, n × (float x, z, y, yaw, en, boy; int32 tur, tx, ty)      36 bayt
    hedef_baca.bytes    'BCA1', int32 n, n × (float x, z, y, cap; int32 tur)                       20 bayt
Uzunluklar metre, y zeminden. yaw derece, yüzün baktığı yön: 0 kuzey (+z), 90 batı (−x), 180 güney, 270 doğu; yani (−sin, cos).
atan2(z, x) açısından çevirmek için 90 çıkar. Örnekler oyuna konmaz; denemek için Resources/YeniSehir'e elle kopyala, sonra sil.
"""
import argparse, math, os, re, struct, sys, tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TUR = ['bina duvarı', 'çatı üstü', 'yol kenarı', 'durak ekranı', 'kaldırım raketi', 'meydan ekranı', 'köprü pankartı', 'stadyum kenarı']
OLCU = [(6, 9, 4), (10, 4, 18), (8, 4, 5), (1.2, 1.8, 0.6), (1.2, 1.8, 0.5), (8, 4.5, 6), (12, 1.4, 6), (6, 0.9, 0.1)]   # en, boy, y
BICIM = {  # dosya: (imza, kayıt, alanlar, C# dosyası)
    'hedef_reklam.bytes': (b'RKL1', '<6f3i', ['x', 'z', 'y', 'yaw', 'en', 'boy', 'tur', 'tx', 'ty'], 'ReklamPanolari.cs'),
    'hedef_baca.bytes': (b'BCA1', '<4fi', ['x', 'z', 'y', 'cap', 'tur'], 'BacaDumani.cs'),
}


def ornek():
    """Şehrin ortasında (kare 40, 40) her türden panolar, iki yana bakan; ve bir sıra baca."""
    pano, baca = [], []
    for t, (en, boy, y) in enumerate(OLCU):
        for k in range(4):
            x, z = (40 + t * 1.5) * 14.0, (40 + k * 1.5) * 14.0
            pano.append((x, z, y, k * 90.0, en, boy, t, round(x / 14), round(z / 14)))
    for k in range(30):
        t = k % 3
        baca.append(((40 + k % 10) * 14.0 + 3, (47 + k // 10) * 14.0, (9.0, 25.0, 6.0)[t], (0.5, 2.2, 0.25)[t], t))
    return {'hedef_reklam.bytes': pano, 'hedef_baca.bytes': baca}


def yaz(klasor, veri):
    os.makedirs(klasor, exist_ok=True)
    for ad, satirlar in veri.items():
        imza, kayit, _, _ = BICIM[ad]
        with open(os.path.join(klasor, ad), 'wb') as f:
            f.write(imza + struct.pack('<i', len(satirlar)))
            for s in satirlar:
                f.write(struct.pack(kayit, *s))


def oku(yol):
    ad = os.path.basename(yol)
    imza, kayit, alanlar, _ = BICIM[ad]
    b = open(yol, 'rb').read()
    if len(b) < 8 or b[:4] not in (imza, imza[::-1]):
        sys.exit('%s: imza yanlış (%r)' % (ad, b[:4]))
    n = struct.unpack_from('<i', b, 4)[0]
    boy = struct.calcsize(kayit)
    if n < 0 or len(b) != 8 + n * boy:
        sys.exit('%s: boy yanlış (n %d, beklenen %d, dosya %d)' % (ad, n, 8 + n * boy, len(b)))
    r = [struct.unpack_from(kayit, b, 8 + i * boy) for i in range(n)]
    son_tur = len(TUR) - 1 if 'reklam' in ad else 2
    for i, s in enumerate(r):
        d = dict(zip(alanlar, s))
        olculer = [d[a] for a in ('en', 'boy', 'cap') if a in d]
        if not all(math.isfinite(v) for v in s) or min(olculer) <= 0 or not 0 <= d['tur'] <= son_tur:
            sys.exit('%s: %d. kayıt geçersiz %r (oyun bütün dosyayı reddeder)' % (ad, i, d))
    return r


def ozet(ad, r):
    alan = BICIM[ad][2].index('tur')
    say = {}
    for s in r:
        say[s[alan]] = say.get(s[alan], 0) + 1
    adlar = TUR if 'reklam' in ad else ['gri duman', 'beyaz buhar', 'ince egzoz']
    print('%s: %d kayıt · %s' % (ad, len(r), ', '.join('%s %d' % (adlar[t], n) for t, n in sorted(say.items()))))


def cs_denetle():
    """C# Oku() metodundaki alan sırası, türleri ve KayitBoyu buradaki biçimle aynı mı."""
    for ad, (_, kayit, alanlar, cs) in BICIM.items():
        metin = open(os.path.join(KOK, 'Scripts', 'World', cs), encoding='utf-8').read()
        sira = re.findall(r'\bh\.(\w+) = ([FI])\(\);', metin)
        turler = 'f' * sum(t == 'F' for _, t in sira) + 'i' * sum(t == 'I' for _, t in sira)
        beklenen = ''.join(c * int(n or 1) for n, c in re.findall(r'(\d*)([fi])', kayit))
        boy = int(re.search(r'KayitBoyu = (\d+)', metin).group(1))
        if [a for a, _ in sira] != alanlar or turler != beklenen or boy != struct.calcsize(kayit):
            sys.exit('%s: okuma düzeni farklı: %r, %s, %d bayt' % (cs, sira, turler, boy))
        print('%s: C# okuma sırası aynı (%s, %d bayt)' % (cs, ' '.join(alanlar), boy))


def main():
    a = argparse.ArgumentParser(description='Reklam panosu ve baca verisi: örnek üretici ve denetim')
    a.add_argument('--klasor')
    a.add_argument('--oku')
    a = a.parse_args()
    cs_denetle()
    klasor = a.oku or a.klasor or tempfile.mkdtemp(prefix='reklam_baca_')
    veri = ornek()
    if not a.oku:
        yaz(klasor, veri)
        print('yazıldı: ' + klasor)
    bulunan = 0
    for ad in BICIM:
        yol = os.path.join(klasor, ad)
        if a.oku and not os.path.exists(yol):
            print(ad + ': yok')
            continue
        r = oku(yol)
        bulunan += 1
        if not a.oku:
            for s, g in zip(veri[ad], r):
                if any(abs(x - y) > 1e-3 for x, y in zip(s, g)):
                    sys.exit('%s: geri okunan değer farklı %r %r' % (ad, s, g))
        ozet(ad, r)
    if not bulunan:
        sys.exit('dosya bulunamadı: ' + klasor)


if __name__ == '__main__':
    main()
