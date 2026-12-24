#!/usr/bin/env python3
"""Ham şehir verisini sıkıştırıp Resources/YeniSehir'e yazar. Depoda 10 MB'tan büyük dosya istenmez:
sıkıştırılmış veri 9 MB'ı geçerse ad.bytes, ad_2.bytes, ad_3.bytes diye bölünür (okuyan: HedefSehir.Ac)."""
import glob, gzip, os, sys, uuid
ham, hedef = sys.argv[1], sys.argv[2]


def meta(yol):
    if not os.path.exists(yol + '.meta'):
        open(yol + '.meta', 'w').write('fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % uuid.uuid4().hex)


# küçük dosyalar sıkıştırılmaz: raylar, oto yıkama cepleri, fabrika bacaları (HedefRay, AracKiri, BacaDumani okur)
for ad in ('ray', 'yikama', 'baca'):
    yol = os.path.join(hedef, 'hedef_%s.bytes' % ad)
    open(yol, 'wb').write(open('%s.%s' % (ham, ad), 'rb').read())
    meta(yol)
SINIR = 9_000_000
for son, ad in (('', 'hedef_sehir'), ('.yakin', 'hedef_yakin'), ('.cevre', 'hedef_cevre')):
    z = gzip.compress(open(ham + son, 'rb').read(), 9, mtime=0)
    n = max(1, -(-len(z) // SINIR))
    adim = -(-len(z) // n)
    for k in range(n):
        yol = os.path.join(hedef, ad + ('' if k == 0 else '_%d' % (k + 1)) + '.bytes')
        open(yol, 'wb').write(z[k * adim:(k + 1) * adim])
        meta(yol)
    for eski in glob.glob(os.path.join(hedef, ad + '_*.bytes')):      # artık gerekmeyen parça
        if int(eski[:-6].rsplit('_', 1)[1]) > n:
            os.remove(eski); os.path.exists(eski + '.meta') and os.remove(eski + '.meta')
