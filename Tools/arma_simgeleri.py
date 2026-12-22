#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · şirket armasının simge ve desen resimleri

Resources/UI/Arma altındaki dosyaları üretir (hepsi beyaz + alfa, 256 × 256 px):
    simge_<kod>.png       simgenin kendisi; oyunda simge rengiyle boyanır
    simge_<kod>_ton.png   simgenin gölge tonu maskesi (isteğe bağlı); simgenin üstüne simge renginin biraz koyusuyla
                          boyanır, simge iki tonlu görünür. Dosya yoksa simge tek renk kalır.
    desen_<kod>.png       zemin deseni; ikincil renkle boyanır
Boyama -unity-background-image-tint-color ile (Scripts/UI/Arayuz/UiArma.cs; ton rengi: UiArma.TonRengi). Repo kökünden
(Assets/KuryeTycoon):

    python3 Tools/arma_simgeleri.py                    # bütün PNG'leri yeniden üretir; .meta'sı olmayana yeni GUID'li .meta yazar
    python3 Tools/arma_simgeleri.py --onizleme [yol]   # ayrıca göz kontrolü resmi (varsayılan /tmp/arma_onizleme.png): renkli
                                                       # zeminde iki tonlu bütün simgeler, altında 32 px'lik halleri ve desenler

Gerekli: rsvg-convert (macOS: brew install librsvg). Başka bağımlılık yok.

Simgeler 100 × 100 birimlik bir kutuda çizilir; kutu resmin ortadaki %70'ine yerleşir (kenarda %15 boşluk), böylece arma
küçükken de simge kenara yapışmaz. Bir simge katmanlardan oluşur: her katmanın "dolu" (beyaz) ve "oyuk" (dolunun içinden
kesilen) parçaları vardır. Resim tek renk maske olduğu için ayrıntı (jant, susam, dikiş, göz) oyukla verilir; ikinci ton
ayrı dosyadadır ve üretimde simgenin alfasıyla kırpılır (simgenin dışına taşmaz, oyuklar tonda da oyuk kalır).
Desenler bütün kareyi kaplar (256 birim); armanın yuvarlak köşesi oyunda kırpılır.

Çizim dili (yeni simge eklerken tut): köşeler yuvarlak, oyuk çizgi 4,5-5,5 birim, parçalar arası boşluk 5-6 birim, ışık sol
üstten (ton sağda / altta ya da ikincil parçada: tekerlek, sele, bant). Simgeler 24-40 px'te de çiziliyor (kurulum ızgarası,
kayıt kartı, mont): 4,5 birimden ince oyuk o boyda kaybolur. Gerçek bir markanın logosuna benzeyen simge çizme.

DİKKAT: yeni simge / desen eklerken UiArma.cs'teki listenin SONUNA ekle; kayıtlar sıra numarasını saklar, sıra değişmemeli.
Simgeye UiArma.SimgeAdlari'nda ad (Dil.L) ve Resources/Dil/*.txt dosyalarının sonuna çevirisi de gerekir.
"""
import math
import os
import subprocess
import sys
import tempfile
import uuid

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEDEF = os.path.join(KOK, "Resources", "UI", "Arma")
META_ORNEK = os.path.join(KOK, "Resources", "UI", "RozetKutusu", "kutu.png.meta")
BOY = 256
KUTU = 0.70   # simgenin resimde kapladığı pay


# ---------------------------------------------------------------------------------------------------------------------
# Çizim yardımcıları. Ortak dil: köşeler yuvarlak (stroke-linejoin round), oyuk çizgi 5 birim (en ince 4.5), parçalar arası
# boşluk 5-6 birim. 32 px'lik kutuda 1 birim ≈ 0,27 px: 4,5 birimden ince oyuk küçük boyda kaybolur.

TUM = '<rect x="-20" y="-20" width="140" height="140"/>'   # bütün kutu (ton katmanında "her yer")


def ciz(d, w=7.0, ek=""):
    """Dolu (beyaz) çizgi: yuvarlak uçlu, içi boş."""
    return ('<path d="%s" fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"%s/>'
            % (d, w, ek))


def kes(d, w=5.0, ek=""):
    """Oyuk çizgi (dolunun içinden kesilir): yuvarlak uçlu."""
    return ('<path d="%s" fill="none" stroke="#000" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"%s/>'
            % (d, w, ek))


def yumusak(sekil, w=4.0):
    """Köşeleri yuvarlatılmış dolu şekil (çevresine yuvarlak birleşimli çizgi)."""
    return '<g stroke="#fff" stroke-width="%s" stroke-linejoin="round">%s</g>' % (w, sekil)


def dondur(sekil, aci, mx=50, my=50):
    return '<g transform="rotate(%s %s %s)">%s</g>' % (aci, mx, my, sekil)


def kaydir(sekil, dx, dy):
    return '<g transform="translate(%s %s)">%s</g>' % (dx, dy, sekil)


def golge(sekil, dx=7, dy=7):
    """Ton katmanı: şeklin (dx, dy) yönündeki kenarında hilal biçimli gölge (şekil eksi ters yöne kaymış kopyası)."""
    return (TUM, kaydir(sekil, -dx, -dy))


def sag(x=50):
    """Ton katmanı: x'in sağında kalan her yer (simgenin sağ yarısı gölgede)."""
    return '<rect x="%s" y="-20" width="%s" height="140"/>' % (x, 120 - x)


def alt(y=50):
    return '<rect x="-20" y="%s" width="140" height="%s"/>' % (y, 120 - y)


def nokta(mx, my, r, aci):
    a = math.radians(aci)
    return mx + r * math.cos(a), my + r * math.sin(a)


def yildiz_nok(mx, my, dis, ic, n=5):
    return [nokta(mx, my, dis if i % 2 == 0 else ic, -90 + i * 180.0 / n) for i in range(n * 2)]


def cokgen(nok):
    return '<polygon points="%s"/>' % " ".join("%.1f,%.1f" % p for p in nok)


def yildiz(mx, my, dis, ic, n=5):
    return cokgen(yildiz_nok(mx, my, dis, ic, n))


def yildiz_yuz(mx, my, dis, ic, n=5):
    """Yıldızın her kolunun sağ yarısı (yontulmuş görünüm için ton)."""
    nok = yildiz_nok(mx, my, dis, ic, n)
    return "".join(cokgen([(mx, my), nok[i], nok[i + 1]]) for i in range(0, n * 2, 2))


def isinlar(n=8, uc=1.0, dip=19.0, en=7.0):
    """Güneşin ışınları: uca doğru incelen, köşeleri yuvarlak."""
    isin = '<polygon points="50,%s %s,%s %s,%s"/>' % (uc + 2, 50 + en, dip - 2, 50 - en, dip - 2)
    return yumusak("".join(dondur(isin, i * 360.0 / n) for i in range(n)), 4)


def dalgali_halka(mx, my, r, genlik, tur, adim=120):
    """Kapalı dalgalı çizgi (donutun krema kenarı)."""
    nok = []
    for i in range(adim):
        a = 2 * math.pi * i / adim
        rr = r + genlik * math.sin(tur * a)
        nok.append("%.1f %.1f" % (mx + rr * math.cos(a), my + rr * math.sin(a)))
    return "M" + " L".join(nok) + " Z"


def kivilcim(mx, my, r):
    """Dört köşeli ince yıldız (parıltı)."""
    k = r * 0.28
    return ('<path d="M%s %s Q%s %s %s %s Q%s %s %s %s Q%s %s %s %s Q%s %s %s %s Z"/>'
            % (mx, my - r, mx + k, my - k, mx + r, my, mx + k, my + k, mx, my + r, mx - k, my + k, mx - r, my, mx - k, my - k,
               mx, my - r))


# Sık kullanılan gövdeler (hem dolu hem ton hilali için)
_KALP = ('<path d="M50 94 C20 72 3 54 3 33 C3 17 15 6 29 6 C39 6 46 11 50 19 C54 11 61 6 71 6 C85 6 97 17 97 33 '
         'C97 54 80 72 50 94 Z"/>')
_KALKAN = '<path d="M50 1 L91 15 V46 C91 73 73 91 50 99 C27 91 9 73 9 46 V15 Z"/>'
_PIN = '<path d="M50 90 C50 90 18 58 18 34 C18 15 32 2 50 2 C68 2 82 15 82 34 C82 58 50 90 50 90 Z"/>'
_PATI = ('<path d="M50 48 C67 48 84 66 84 81 C84 93 71 95 63 91 C56 88 44 88 37 91 C29 95 16 93 16 81 C16 66 33 48 50 48 Z"/>'
         '<ellipse cx="15" cy="44" rx="10" ry="13" transform="rotate(-18 15 44)"/>'
         '<ellipse cx="36" cy="21" rx="11" ry="14" transform="rotate(-6 36 21)"/>'
         '<ellipse cx="64" cy="21" rx="11" ry="14" transform="rotate(6 64 21)"/>'
         '<ellipse cx="85" cy="44" rx="10" ry="13" transform="rotate(18 85 44)"/>')
_KANAT = ('<path d="M3 30 C3 15 15 7 30 9 L98 18 C94 32 83 39 67 40 L90 45 C85 57 74 62 59 61 L77 68 C70 79 57 83 43 80 '
          'C24 77 3 60 3 30 Z"/>')
_ALEV = ('<path d="M52 0 C56 22 82 36 82 64 C82 84 68 100 50 100 C32 100 18 84 18 64 C18 51 24 41 31 34 '
         'C33 45 37 50 42 50 C39 32 43 14 52 0 Z"/>')
_ZIL = ('<path d="M50 2 a8 8 0 0 1 8 8 v2 C72 17 81 31 81 49 V63 L92 76 V82 H8 V76 L19 63 V49 C19 31 28 17 42 12 V10 '
        'a8 8 0 0 1 8 -8 Z"/>')
_ROKET_GOVDE = '<path d="M50 0 C70 16 74 44 67 68 H33 C26 44 30 16 50 0 Z"/>'
_KEDI = ('<path d="M13 8 L36 25 Q50 21 64 25 L87 8 L89 44 Q92 52 92 60 C92 82 74 95 50 95 C26 95 8 82 8 60 Q8 52 11 44 Z"/>')
_TILKI = '<path d="M8 5 L38 27 H62 L92 5 L94 46 L50 97 L6 46 Z"/>'
_BAYKUS = ('<path d="M14 8 Q30 17 50 17 Q70 17 86 8 Q91 26 88 42 C93 68 77 93 50 93 C23 93 7 68 12 42 Q9 26 14 8 Z"/>')
_KASK = '<path d="M10 56 C10 28 30 9 54 9 C77 9 93 26 93 50 V72 Q93 89 76 89 H40 Q10 89 10 60 Z"/>'
_DALGA = ('<path d="M2 93 C2 50 28 13 62 13 C81 13 95 25 95 40 C95 52 85 59 76 55 C82 46 77 35 66 35 C50 35 45 56 61 70 '
          'C73 80 90 83 98 80 V93 Z"/>')
_TOP = ('<circle cx="50" cy="31" r="27"/><circle cx="30" cy="52" r="9"/><circle cx="50" cy="55" r="9"/>'
        '<circle cx="70" cy="52" r="9"/><rect x="24" y="38" width="52" height="14"/>')
_TACO = '<path d="M6 80 A44 44 0 0 1 94 80 Q94 87 87 87 H13 Q6 87 6 80 Z"/>'


def _taco_ic():
    # kabuğun arkasından taşan malzeme: yay üzerinde dönüşümlü büyük / küçük tümsekler
    p = []
    for i, aci in enumerate(range(188, 353, 18)):
        x, y = nokta(50, 80, 50, aci)
        p.append('<circle cx="%.1f" cy="%.1f" r="%s"/>' % (x, y, 9.5 if i % 2 == 0 else 7.5))
    return "".join(p)


# kod -> (katman listesi, ton). Katman = (dolu, oyuk): "oyuk" dolunun içinden kesilir. Ton = simgenin gölge tonuyla boyanacak
# bölgesi (katman listesi ya da tek dolu parçası); üretimde simgenin kendi alfasıyla kırpılır, dışına taşmaz. Ton yoksa None.
SIMGELER = [
    ("scooter", [
        # gövde: arka kaporta, basamak, ön siperlik, sele, gidon, arkada teslimat kutusu; tekerlek boşlukları, far ve kapak oyuk
        ('<path d="M5 73 V61 Q5 50 16 50 H45 Q50 50 50 55 V73 Z"/>'
         '<rect x="42" y="62" width="28" height="11" rx="3"/>'
         '<polygon points="60,73 69,25 79,25 90,65 83,73"/>'
         '<rect x="12" y="41" width="38" height="10" rx="5"/>'
         '<rect x="59" y="16" width="26" height="9" rx="4.5"/>'
         '<rect x="2" y="8" width="33" height="29" rx="5"/>',
         '<circle cx="20" cy="80" r="17.5"/><circle cx="80" cy="80" r="17.5"/>'
         '<circle cx="76.5" cy="43" r="4.6"/>' + kes("M2 18.5 H35", 4.5) + kes("M13 61 H34", 4.5)),
        ('<circle cx="20" cy="80" r="13.5"/><circle cx="80" cy="80" r="13.5"/>',
         '<circle cx="20" cy="80" r="7.5"/><circle cx="80" cy="80" r="7.5"/>'),
        ('<circle cx="20" cy="80" r="3.2"/><circle cx="80" cy="80" r="3.2"/>', ''),
    ], [('<circle cx="20" cy="80" r="14"/><circle cx="80" cy="80" r="14"/><rect x="12" y="41" width="38" height="10" rx="5"/>'
         '<rect x="2" y="21" width="33" height="16"/><rect x="59" y="16" width="26" height="9" rx="4.5"/>', '')]),
    ("bisiklet", [
        (ciz("M21 66 L37 36 H66 L47 66 Z M47 66 L35 30 M79 66 L64 22 M27 28 H43 M55 20 H72", 7)
         + '<g fill="none" stroke="#fff" stroke-width="7.5"><circle cx="21" cy="66" r="17"/><circle cx="79" cy="66" r="17"/></g>'
         + '<circle cx="47" cy="66" r="7"/><circle cx="21" cy="66" r="5"/><circle cx="79" cy="66" r="5"/>',
         '<circle cx="47" cy="66" r="2.6"/>'),
    ], [('<g fill="none" stroke="#fff" stroke-width="8.5"><circle cx="21" cy="66" r="17"/><circle cx="79" cy="66" r="17"/></g>'
         + ciz("M27 28 H43", 8), '')]),
    ("simsek", [
        (yumusak('<polygon points="60,2 19,56 44,56 35,98 83,41 56,41 69,2"/>', 4), ''),
    ], [('<polygon points="44,56 19,56 30,41 56,41 83,41 35,98"/>', '<polygon points="15,60 44,56 56,41 90,36 90,30 10,30"/>')]),
    ("roket", [
        (dondur(_ROKET_GOVDE
                + '<path d="M31 44 L11 68 V86 L35 72 Z"/><path d="M69 44 L89 68 V86 L65 72 Z"/>'
                + '<path d="M41 75 H59 L50 100 Z" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>', 45),
         dondur('<circle cx="50" cy="37" r="10.5"/>' + kes("M36 19 Q50 25 64 19", 4.5) + kes("M33 60 H67", 4.5), 45)),
        (dondur('<circle cx="50" cy="37" r="5"/>', 45), ''),
    ], [(dondur('<path d="M50 0 C70 16 74 44 67 68 H50 Z"/><path d="M69 44 L89 68 V86 L65 72 Z"/>'
                '<path d="M31 62 L11 76 V90 L35 76 Z"/><path d="M50 73 H62 L50 102 Z"/><circle cx="50" cy="37" r="6"/>', 45), '')]),
    ("yildiz", [
        (yumusak(yildiz(50, 53, 50, 21), 5), ''),
    ], [(yildiz_yuz(50, 53, 56, 25), '')]),
    ("tac", [
        (yumusak('<path d="M11 71 L8 33 L30 51 L50 17 L70 51 L92 33 L89 71 Z"/>', 5)
         + '<rect x="9" y="79" width="82" height="15" rx="5"/>'
         + '<circle cx="8" cy="28" r="7.5"/><circle cx="50" cy="11" r="7.5"/><circle cx="92" cy="28" r="7.5"/>',
         '<polygon points="50,43 57,54 50,65 43,54"/><circle cx="29" cy="86.5" r="3.6"/><circle cx="50" cy="86.5" r="3.6"/>'
         '<circle cx="71" cy="86.5" r="3.6"/>'),
    ], [('<polygon points="5,74 6,52 30,68 50,40 70,68 94,52 95,74"/><rect x="0" y="88" width="100" height="10"/>', '')]),
    ("burger", [
        # üst ekmek (susamlı), marul dalgası, köfte, peynir köşesi, alt ekmek
        ('<path d="M8 40 Q8 8 50 8 Q92 8 92 40 Q92 43 89 43 H11 Q8 43 8 40 Z"/>'
         + ciz("M7 53 q7.2 -7 14.4 0 t14.4 0 t14.4 0 t14.4 0 t14.4 0 t14.4 0", 6.5)
         + '<rect x="5" y="61" width="90" height="13" rx="6.5"/>'
         + '<path d="M10 79 H90 V82 Q90 94 78 94 H22 Q10 94 10 82 Z"/>',
         '<ellipse cx="30" cy="27" rx="4.8" ry="3.2" transform="rotate(-28 30 27)"/><ellipse cx="50" cy="19" rx="4.8" ry="3.2"/>'
         '<ellipse cx="70" cy="27" rx="4.8" ry="3.2" transform="rotate(28 70 27)"/>'
         '<ellipse cx="40" cy="33" rx="4.2" ry="2.9" transform="rotate(12 40 33)"/>'
         '<ellipse cx="61" cy="33" rx="4.2" ry="2.9" transform="rotate(-12 61 33)"/>'),
    ], [('<rect x="5" y="61" width="90" height="13" rx="6.5"/><rect x="0" y="33" width="100" height="12"/>'
         '<rect x="0" y="87" width="100" height="10"/>', '<ellipse cx="50" cy="20" rx="46" ry="16.5"/>')]),
    ("pizza", [
        # kabuk yayı + dilim; sucuk halkaları ve zeytin oyuk
        (yumusak('<path d="M6 25 Q50 0 94 25 L90 35 Q50 14 10 35 Z"/>', 4)
         + yumusak('<path d="M15 43 Q50 25 85 43 L50 97 Z"/>', 4),
         '<circle cx="38" cy="47" r="7.5"/><circle cx="62" cy="50" r="6.5"/><circle cx="50" cy="71" r="6.5"/>'
         '<circle cx="50" cy="38" r="2.8"/><circle cx="40" cy="62" r="2.8"/><circle cx="60" cy="64" r="2.8"/>'),
        ('<circle cx="38" cy="47" r="3"/>', ''),
    ], [('<path d="M0 30 Q50 -6 100 30 L92 40 Q50 14 8 40 Z"/><polygon points="50,100 50,60 90,36 96,44"/>', '')]),
    ("kutu", [
        # önden koli: kapak + gövde; bant, etiket çizgileri ve "yukarı" okları oyuk
        ('<rect x="3" y="9" width="94" height="25" rx="5"/><rect x="9" y="40" width="82" height="52" rx="6"/>',
         '<rect x="43" y="6" width="14" height="30"/><rect x="43" y="38" width="14" height="19"/>'
         + kes("M18 72 H34 M18 81 H29", 4.5)
         + kes("M72 84 V68 M65.5 74 L72 67.5 L78.5 74", 4.5)),
    ], [('<rect x="9" y="40" width="82" height="9"/><rect x="0" y="24" width="100" height="12"/>'
         '<rect x="78" y="40" width="20" height="60"/>', '')]),
    ("kalp", [
        (_KALP, kes("M19 37 C18 26 24 19 33 18", 6)),
    ], [golge(_KALP, 9, 8)]),
    ("yaprak", [
        ('<path d="M14 86 C4 40 40 6 94 6 C94 60 60 96 14 86 Z"/>' + ciz("M5 96 L22 78", 7),
         kes("M22 78 L72 28", 5.5) + kes("M38 62 V41 M52 48 H73 M53 47 V28 M38 62 H58", 4.5)),
    ], [('<path d="M14 86 L94 6 C94 60 60 96 14 86 Z"/>', '')]),
    ("pati", [
        (_PATI, ''),
    ], [golge(_PATI, 2, 8)]),
    ("hiz", [
        (yumusak('<polygon points="6,12 29,12 56,50 29,88 6,88 33,50"/><polygon points="44,12 67,12 94,50 67,88 44,88 71,50"/>', 4), ''),
    ], [(alt(50), '')]),
    ("pin", [
        # yerdeki halka + iğne; iğnenin gözü oyuk, içinde nokta
        ('<ellipse cx="50" cy="90" rx="33" ry="8" fill="none" stroke="#fff" stroke-width="5.5"/>',
         '<path d="M50 90 C50 90 18 58 18 34 C18 15 32 2 50 2 C68 2 82 15 82 34 C82 58 50 90 50 90 Z" stroke="#000" stroke-width="11"/>'),
        (_PIN, '<circle cx="50" cy="34" r="14"/>'),
        ('<circle cx="50" cy="34" r="5.5"/>', ''),
    ], [('<rect x="50" y="-20" width="70" height="103"/>', '')]),
    ("kanat", [
        # üst kenar kavisli, sağa doğru üç tüy ucu; tüy araları oyuk
        (_KANAT, kes("M27 29 L67 40 M24 49 L59 61", 5) + kes("M22 67 L43 73", 5)),
    ], [golge(_KANAT, 3, 10)]),
    ("alev", [
        (_ALEV, '<path d="M50 56 C55 67 65 72 65 82 C65 90 58 95 50 95 C42 95 35 90 35 82 C35 72 45 67 50 56 Z"/>'),
        ('<path d="M50 76 C53 81 56 83 56 87 C56 90 53 92 50 92 C47 92 44 90 44 87 C44 83 47 81 50 76 Z"/>', ''),
    ], [golge(_ALEV, 9, 2)]),
    ("kronometre", [
        # çerçeve halkası + kadran; akrep, yelkovan ve saat çentikleri oyuk
        ('<circle cx="50" cy="58" r="35.5" fill="none" stroke="#fff" stroke-width="8"/>'
         '<rect x="37" y="1" width="26" height="11" rx="4"/><rect x="45" y="9" width="10" height="12"/>'
         '<rect x="76" y="15" width="17" height="10" rx="4" transform="rotate(45 84 20)"/>'
         '<circle cx="50" cy="58" r="26.5"/>',
         kes("M50 39 V58 L63 66", 6.5)
         + kes("M50 34.5 v1 M73.5 58 h-1 M50 81.5 v-1 M26.5 58 h1", 4.5)),
    ], [(sag(50), '')]),
    ("kupa", [
        ('<path d="M11 40 H75 V68 Q75 88 55 88 H31 Q11 88 11 68 Z"/>'
         + ciz("M76 49 H81 Q92 49 92 59.5 Q92 70 81 70 H76", 7.5)
         + '<rect x="5" y="92" width="78" height="7.5" rx="3.75"/>'
         + ciz("M33 30 q-6.5 -7 0 -14 q6.5 -7 0 -14 M54 30 q-6.5 -7 0 -14 q6.5 -7 0 -14", 6.5),
         kes("M11 51 H75", 4.5) + kes("M22 62 V70 Q22 77 29 78", 5)),
    ], [('<path d="M52 40 H80 V90 H40 Q52 84 52 68 Z"/><rect x="0" y="91" width="100" height="10"/>', '')]),
    ("dunya", [
        ('<circle cx="50" cy="50" r="48"/>',
         '<g fill="none" stroke="#000" stroke-width="5.5"><ellipse cx="50" cy="50" rx="21" ry="48"/>'
         '<path d="M50 2 V98 M2 50 H98 M9 27 Q50 37 91 27 M9 73 Q50 63 91 73"/></g>'),
    ], [golge('<circle cx="50" cy="50" r="48"/>', 12, 12)]),
    ("kalkan", [
        (_KALKAN,
         '<path d="M50 14 L79 24 V46 C79 66 66 79 50 86 C34 79 21 66 21 46 V24 Z" fill="none" stroke="#000" stroke-width="4.5" '
         'stroke-linejoin="round"/>'
         + kes("M36 49 L46 59 L65 37", 8.5)),
    ], [(sag(50), '')]),
    ("canta", [
        # termal kurye çantası: gövde, sap, kapak, cep, yan kayışlar
        ('<rect x="11" y="20" width="78" height="76" rx="11"/>' + ciz("M35 20 V13 Q35 5 44 5 H56 Q65 5 65 13 V20", 7.5)
         + '<rect x="45" y="38" width="10" height="13" rx="3"/>',
         kes("M11 43 H40 M60 43 H89", 5)
         + '<rect x="29" y="59" width="42" height="24" rx="6" fill="none" stroke="#000" stroke-width="5"/>'
         + kes("M40 71 H60", 4.5)),
    ], [('<rect x="0" y="20" width="100" height="21"/><rect x="45" y="38" width="10" height="13" rx="3"/>'
         '<rect x="31.5" y="61.5" width="37" height="19" rx="4"/>', '')]),
    ("zil", [
        (_ZIL + '<path d="M37 88 a13 11 0 0 0 26 0 Z"/>'
         + ciz("M7 40 Q4 26 12 15 M93 40 Q96 26 88 15", 5.5),
         kes("M21 66 H79", 4.5) + kes("M33 50 C33 38 37 30 44 26", 5)),
    ], [('<rect x="52" y="0" width="34" height="100"/><rect x="0" y="69" width="100" height="14"/>', '')]),
    ("elmas", [
        (yumusak('<polygon points="26,10 74,10 97,38 50,94 3,38"/>', 4),
         '<g fill="none" stroke="#000" stroke-width="4.5" stroke-linejoin="round">'
         '<path d="M0 38 H100"/><path d="M26 8 L37 38 L50 96 L63 38 L74 8"/><path d="M37 38 L50 8 L63 38"/></g>'),
    ], [('<polygon points="63,38 100,38 50,98"/><polygon points="24,6 37,38 0,38"/><polygon points="50,6 63,38 37,38"/>', '')]),
    ("gunes", [
        ('<circle cx="50" cy="50" r="24"/>' + isinlar(8, 0, 20, 6.5), kes("M37 50 C37 43 43 37 50 37", 5)),
    ], [golge('<circle cx="50" cy="50" r="24"/>', 7, 7),
        (dondur('<polygon points="50,0 59,22 50,22"/>', 0) + "".join(dondur('<polygon points="50,0 59,22 50,22"/>', i * 45) for i in range(1, 8)), '')]),
    ("kagit_ucak", [
        (yumusak('<path d="M3 45 L97 6 L66 94 L45 62 Z"/><path d="M40 69 L38 91 L53 78 Z"/>', 3),
         kes("M45 62 L97 6", 5)),
        (ciz("M5 72 Q10 88 24 93", 5, ' stroke-dasharray="0.1 10"'), ''),
    ], [('<polygon points="45,62 100,3 66,98"/><polygon points="38,66 36,95 56,78"/>', '')]),
    ("catal_bicak", [
        ('<rect x="17" y="3" width="7.5" height="32" rx="3.75"/><rect x="30.2" y="3" width="7.5" height="32" rx="3.75"/>'
         '<rect x="43.5" y="3" width="7.5" height="32" rx="3.75"/>'
         '<path d="M17 28 H51 V38 Q51 49 41 52 V91 Q41 97 34 97 Q27 97 27 91 V52 Q17 49 17 38 Z"/>'
         '<path d="M62 3 Q85 10 85 46 V57 H76 V91 Q76 97 69 97 Q62 97 62 91 Z"/>',
         kes("M27 62 H41 M62 64 H76", 4.5)),
    ], [(alt(63), '')]),
    ("ev", [
        # çatı (baca ile) + gövde; kapı ve pencere oyuk
        (ciz("M5 51 L50 10 L95 51", 9.5) + '<rect x="68" y="6" width="12" height="24" rx="2.5"/>'
         + yumusak('<polygon points="18,58 50,29 82,58 82,93 18,93"/>', 4),
         '<path d="M29 96 V71 Q29 64 36.5 64 Q44 64 44 71 V96 Z"/><rect x="55" y="63" width="17" height="15" rx="3"/>'),
        ('<rect x="62.2" y="62" width="2.6" height="17"/>', ''),
    ], [('<polygon points="50,0 110,56 110,100 50,100"/>', '')]),

    # ---- sonradan eklenenler (sıra numarası 27'den başlar)
    ("motosiklet", [
        # gövde: depo, sele (arkaya uzanır), motor bloğu, gidon, far; tekerlek boşlukları oyuk. Çatal ve salıncak göbeklere iner
        ('<path d="M43 46 V32 Q43 26 50 26 H58 Q66 26 68 33 L72 46 Z"/>'
         '<path d="M9 39 Q9 35 13 35 H43 V46 H22 Q9 46 9 39 Z"/>'
         '<rect x="35" y="50" width="29" height="21" rx="6"/>'
         + ciz("M54 17 H69", 7.5) + '<circle cx="79" cy="35" r="7.5"/>',
         '<circle cx="19" cy="77" r="20"/><circle cx="81" cy="77" r="20"/>' + kes("M42 57.5 H57 M42 64.5 H57", 4.2)),
        ('<circle cx="19" cy="77" r="16"/><circle cx="81" cy="77" r="16"/>',
         '<circle cx="19" cy="77" r="9"/><circle cx="81" cy="77" r="9"/>'),
        ('<circle cx="19" cy="77" r="4"/><circle cx="81" cy="77" r="4"/>' + ciz("M66 19 L81 77", 7) + ciz("M19 77 L37 66", 6.5), ''),
    ], [('<circle cx="19" cy="77" r="17"/><circle cx="81" cy="77" r="17"/>'
         '<path d="M9 39 Q9 35 13 35 H43 V46 H22 Q9 46 9 39 Z"/><rect x="33" y="49" width="33" height="24"/>',
         ciz("M66 19 L81 77", 7).replace("#fff", "#000") + ciz("M19 77 L37 66", 6.5).replace("#fff", "#000")
         + '<circle cx="19" cy="77" r="4"/><circle cx="81" cy="77" r="4"/>')]),
    ("koli", [
        # izometrik koli: üst yüz (bantlı), sol ve sağ yüz
        (yumusak('<polygon points="50,7 90,26 50,45 10,26"/><polygon points="8,34 46,52 46,94 8,75"/>'
                 '<polygon points="54,52 92,34 92,75 54,94"/>', 4),
         '<polygon points="26,12.5 35,8 76,28 67,32.5"/>' + kes("M64 62 L82 53.5 M64 72 L75 67", 4.5)
         + kes("M27 69 V56 M21.5 59 L27 53.5 L32.5 59", 4.5)),
    ], [('<polygon points="52,50 96,30 96,80 52,98"/>', '')]),
    ("alisveris", [
        # alışveriş torbası: sap (gövdenin üstünde oyuk devam eder), yan kıvrım
        ('<path d="M17 33 H83 L90 89 Q91 96 84 96 H16 Q9 96 10 89 Z"/>' + ciz("M34 33 V24 Q34 6 50 6 Q66 6 66 24 V33", 6.5),
         kes("M34 36 V45 M66 36 V45", 6.5) + '<circle cx="34" cy="48" r="5.2"/><circle cx="66" cy="48" r="5.2"/>'
         + kes("M24 82 H52 M24 72 H40", 4.5)),
    ], [('<polygon points="68,30 100,30 100,100 76,100"/>', '')]),
    ("dondurma", [
        # külah (waffle çizgili) + top (etekleri dalgalı, parlama çizgili)
        (_TOP, kes("M32 27 C33 17 40 10 49 9", 5.5)),
        (yumusak('<path d="M29 68 H71 L52 98 Q50 100 48 98 Z"/>', 4),
         kes("M38 64 L58 94 M54 64 L66 82 M62 64 L42 94 M46 64 L34 82", 4.2)),
    ], [golge(_TOP, 9, 5), ('<polygon points="50,62 80,62 50,104"/>', '')]),
    ("bardak", [
        # al-götür bardağı: kapak, gövde, karton kuşak (ton), pipet deliği
        ('<rect x="27" y="4" width="46" height="11" rx="4.5"/><rect x="18" y="12" width="64" height="12" rx="5"/>'
         '<path d="M23 30 H77 L71 91 Q70.5 97 64 97 H36 Q29.5 97 29 91 Z"/>',
         kes("M20 46 H80 M22 72 H78", 4.5) + '<circle cx="50" cy="59" r="6"/>'),
    ], [('<rect x="10" y="46" width="80" height="26"/><rect x="10" y="17" width="80" height="9"/>', '')]),
    ("donut", [
        # halka; krema kenarı dalgalı oyuk çizgi, üstünde şekerlemeler
        ('<circle cx="50" cy="50" r="47"/>',
         '<circle cx="50" cy="50" r="13.5"/>'
         + '<path d="%s" fill="none" stroke="#000" stroke-width="4.5" stroke-linejoin="round"/>' % dalgali_halka(50, 50, 37, 3.2, 7)
         + "".join('<rect x="%.1f" y="%.1f" width="9.5" height="4.6" rx="2.3" transform="rotate(%d %.1f %.1f)"/>'
                   % (x - 4.75, y - 2.3, aci, x, y)
                   for x, y, aci in ((50, 24.5, 20), (71, 37, -50), (73, 61, 35), (53, 75.5, -15), (30, 66, 60), (28, 40, -30)))),
    ], [('<circle cx="50" cy="50" r="50"/>', '<path d="%s"/>' % dalgali_halka(50, 50, 37, 3.2, 7)),
        golge('<circle cx="50" cy="50" r="13.5" transform="translate(0 0)"/>', -4, -4)]),
    ("taco", [
        # arkada malzeme tümsekleri, önde kabuk; kabukta benekler
        (kaydir(_taco_ic(), 0, 0), '<circle cx="50" cy="80" r="49"/><rect x="-10" y="78" width="120" height="40"/>'),
        (_TACO, '<circle cx="34" cy="63" r="3.6"/><circle cx="55" cy="54" r="3.6"/><circle cx="68" cy="70" r="3.6"/>'
                '<circle cx="46" cy="74" r="3"/>'),
    ], [golge(_TACO, 10, 9)]),
    ("sushi", [
        # nigiri: üstte balık (çizgili), altta pirinç, ortada yosun kuşağı
        ('<path d="M7 45 C7 28 27 17 52 17 C77 17 95 29 95 46 C95 51 91 54 86 54 H16 C10 54 7 51 7 45 Z"/>'
         '<rect x="11" y="60" width="78" height="27" rx="12.5"/>',
         kes("M31 22 L24 54 M50 17 L45 54 M69 20 L66 54", 4.5) + kes("M30 73 h0.1 M70 73 h0.1 M50 78 h0.1", 4.8)),
    ], [('<rect x="0" y="10" width="100" height="45"/>', '')]),
    ("anahtar", [
        # baş (delikli halka) + gövde + dişler; çapraz durur
        (dondur('<g transform="translate(50 50) scale(1.2) translate(-50 -50)">'
                '<circle cx="24" cy="50" r="21"/><rect x="40" y="44.5" width="56" height="11" rx="3.5"/>'
                '<rect x="68" y="50" width="9" height="19" rx="2.5"/><rect x="83" y="50" width="9" height="15" rx="2.5"/></g>', -45),
         dondur('<g transform="translate(50 50) scale(1.2) translate(-50 -50)"><circle cx="19" cy="50" r="8"/></g>', -45)),
    ], [(dondur('<g transform="translate(50 50) scale(1.2) translate(-50 -50)"><rect x="-10" y="50" width="120" height="40"/></g>', -45), '')]),
    ("harita", [
        # üçe katlanmış harita: rota kesik çizgi, varış noktası
        (yumusak('<polygon points="5,23 31,13 31,79 5,89"/><polygon points="37,13 63,23 63,89 37,79"/>'
                 '<polygon points="69,23 95,13 95,79 69,89"/>', 4),
         kes("M14 68 L22 56 M43 52 L55 58 M75 52 L80 46", 5) + '<circle cx="84" cy="34" r="6.5"/>'),
        ('<circle cx="84" cy="34" r="2.4"/>', ''),
    ], [('<rect x="34" y="0" width="32" height="100"/>', '')]),
    ("pusula", [
        # halka + dört yön çentiği + çapraz ibre (yarısı ton)
        ('<circle cx="50" cy="50" r="42.5" fill="none" stroke="#fff" stroke-width="9"/>'
         '<rect x="46.5" y="13" width="7" height="9" rx="2"/><rect x="46.5" y="78" width="7" height="9" rx="2"/>'
         '<rect x="13" y="46.5" width="9" height="7" rx="2"/><rect x="78" y="46.5" width="9" height="7" rx="2"/>'
         + yumusak('<polygon points="73,27 58,58 27,73 42,42"/>', 3),
         '<circle cx="50" cy="50" r="5"/>'),
    ], [('<polygon points="24,76 40,40 60,60"/>', ''), golge('<circle cx="50" cy="50" r="47"/>', 5, 5)]),
    ("kask", [
        # motosiklet kaskı (sağa bakar): vizör oyuk, tepede şerit, çenede havalandırma
        (_KASK,
         '<path d="M52 37 H96 V60 H60 Q47 60 47 48 Q47 37 52 37 Z"/>' + kes("M26 30 Q38 18 56 18", 5)
         + kes("M68 74 H82", 4.5)),
        (ciz("M60 54 L72 43", 5), ''),
    ], [('<path d="M0 62 H50 Q54 66 62 66 H100 V100 H0 Z"/>', '')]),
    ("cam", [
        # üç katlı çam + gövde
        (yumusak('<polygon points="50,4 68,28 32,28"/><polygon points="39,35 61,35 77,57 23,57"/>'
                 '<polygon points="31,64 69,64 87,85 13,85"/>', 5)
         + '<rect x="43" y="91" width="14" height="9" rx="2.5"/>', ''),
    ], [(sag(50), '')]),
    ("dag", [
        # iki tepe + güneş; büyük tepenin karı zikzak oyuk çizgiyle ayrılır
        (yumusak('<polygon points="60,88 77,50 96,88"/>', 4), '<polygon points="2,96 40,10 80,96" stroke="#000" stroke-width="12"/>'),
        (yumusak('<polygon points="4,88 40,16 76,88"/>', 4) + '<circle cx="82" cy="22" r="10.5"/>',
         kes("M22 47 L32 56 L40 46 L48 56 L58 47", 5)),
    ], [('<polygon points="40,10 80,92 44,92 48,56 40,46"/><polygon points="77,44 100,92 76,92"/>', '')]),
    ("dalga", [
        # kıvrılan dalga: köpük damlaları, gövdede akış çizgisi
        (_DALGA + '<circle cx="90" cy="66" r="4.2"/>',
         kes("M17 92 C17 62 34 36 56 28", 5) + kes("M33 92 C33 76 38 64 45 56", 5)),
    ], [('<path d="M0 100 C0 70 30 60 40 75 C50 88 70 90 100 84 V100 Z"/>', ''), golge(_DALGA, -5, -7)]),
    ("kedi", [
        # kedi başı: gözler, burun ve bıyıklar oyuk
        (yumusak(_KEDI, 4),
         '<ellipse cx="33" cy="56" rx="6.5" ry="8.5"/><ellipse cx="67" cy="56" rx="6.5" ry="8.5"/>'
         '<path d="M44.5 70 H55.5 L50 77 Z" stroke="#000" stroke-width="2" stroke-linejoin="round"/>'
         + kes("M6 68 L22 70 M8 80 L23 77 M94 68 L78 70 M92 80 L77 77", 4.2)),
    ], [('<polygon points="18,16 31,26 20,34"/><polygon points="82,16 69,26 80,34"/>', ''), golge(_KEDI, 0, 11)]),
    ("tilki", [
        # tilki başı (köşeli): gözler oyuk; alın ve burun ton, yanaklar açık
        (yumusak(_TILKI, 4),
         '<polygon points="25,47 41,53 31,59"/><polygon points="75,47 59,53 69,59"/>'
         '<polygon points="17,18 31,28 19,35"/><polygon points="83,18 69,28 81,35"/>'),
    ], [('<polygon points="0,0 38,24 62,24 100,0 100,46 70,52 50,76 30,52 0,46"/><polygon points="42,86 58,86 50,100"/>', '')]),
    ("baykus", [
        # baykuş: göz halkaları ve gaga oyuk, göz bebekleri dolu; kanatlar ton
        (_BAYKUS,
         '<circle cx="33" cy="41" r="14.5"/><circle cx="67" cy="41" r="14.5"/><polygon points="50,48 56,57 50,67 44,57"/>'
         + kes("M38 76 q4 5 8 0 M54 76 q4 5 8 0 M46 86 q4 5 8 0", 4.2)),
        ('<circle cx="33" cy="41" r="7"/><circle cx="67" cy="41" r="7"/>', ''),
    ], [('<ellipse cx="13" cy="68" rx="13" ry="27"/><ellipse cx="87" cy="68" rx="13" ry="27"/>'
         '<polygon points="10,0 34,22 10,26"/><polygon points="90,0 66,22 90,26"/>', '')]),
    ("capa", [
        # çapa: halka, gövde, çapraz kol, oklu kollar
        ('<circle cx="50" cy="13" r="9.5" fill="none" stroke="#fff" stroke-width="7"/>'
         '<rect x="45.5" y="22" width="9" height="70" rx="2"/><rect x="29" y="31" width="42" height="9" rx="4.5"/>'
         + ciz("M14 62 C16 82 32 92 50 92 C68 92 84 82 86 62", 9)
         + yumusak('<polygon points="4,68 13,50 25,66"/><polygon points="96,68 87,50 75,66"/>', 3), ''),
    ], [(sag(50), '')]),
    ("gezegen", [
        # halkalı gezegen: halka önde geçerken gezegeni keser, arkada gizlenir; iki parıltı
        ('<circle cx="50" cy="50" r="28"/>',
         dondur('<path d="M0 50 A50 15 0 0 0 100 50" fill="none" stroke="#000" stroke-width="16"/>', -22)
         + dondur(kes("M30 36 Q50 30 66 33", 4.5), 0)),
        (dondur('<ellipse cx="50" cy="50" rx="48" ry="15" fill="none" stroke="#fff" stroke-width="6.5"/>', -22),
         dondur('<path d="M19 50 A31 31 0 0 1 81 50 Z"/>', -22)),
        (kivilcim(86, 16, 9) + kivilcim(14, 84, 7), ''),
    ], [golge('<circle cx="50" cy="50" r="28"/>', 8, 8),
        (dondur('<rect x="50" y="40" width="60" height="40"/>', -22), '<circle cx="50" cy="50" r="30"/>')]),
    ("simsek_kalkan", [
        # kalkan, ortasında oyuk şimşek
        (_KALKAN, '<polygon points="57,17 29,55 46,55 39,85 71,45 54,45 63,17" stroke="#000" stroke-width="3" stroke-linejoin="round"/>'),
    ], [(sag(50), '')]),
]


def _seritler(dikey):
    # 7 eşit bant; 2., 4. ve 6. bant boyalı (iki yanda ana renk kalır)
    b = BOY / 7.0
    return "".join(('<rect x="%.2f" y="0" width="%.2f" height="256"/>' if dikey else '<rect x="0" y="%.2f" width="256" height="%.2f"/>')
                   % (b * i, b) for i in (1, 3, 5))


def _dama(n=4):
    h = BOY // n
    return "".join('<rect x="%d" y="%d" width="%d" height="%d"/>' % (x * h, y * h, h, h)
                   for y in range(n) for x in range(n) if (x + y) % 2 == 1)


# kod -> SVG parçası (256 birimlik kare, beyaz). "duz" (0) resimsizdir: listede yok.
DESENLER = [
    ("dikey_yari", '<rect x="128" y="0" width="128" height="256"/>'),
    ("yatay_yari", '<rect x="0" y="128" width="256" height="128"/>'),
    ("capraz_yari", '<polygon points="256,0 256,256 0,256"/>'),
    ("capraz_bant", '<polygon points="170,0 256,0 256,86 86,256 0,256 0,170"/>'),
    ("dikey_serit", _seritler(True)),
    ("yatay_serit", _seritler(False)),
    ("dama", _dama()),
    ("halka", '<circle cx="128" cy="128" r="104" fill="none" stroke="#fff" stroke-width="20"/>'),
    ("daire", '<circle cx="128" cy="128" r="106"/>'),
    ("chevron", '<polygon points="0,118 128,190 256,118 256,184 128,256 0,184"/>'),
    ("cerceve", '<rect x="19" y="19" width="218" height="218" rx="34" fill="none" stroke="#fff" stroke-width="14"/>'),
]


def _katmanlar(katmanlar, kimlik):
    p = []
    for i, (dolu, oyuk) in enumerate(katmanlar):
        if oyuk:
            m = "m_%s_%d" % (kimlik, i)
            p.append('<mask id="%s" maskUnits="userSpaceOnUse" x="-20" y="-20" width="140" height="140">'
                     '<rect x="-20" y="-20" width="140" height="140" fill="#fff"/><g fill="#000">%s</g></mask>'
                     '<g mask="url(#%s)" fill="#fff">%s</g>' % (m, oyuk, m, dolu))
        else:
            p.append('<g fill="#fff">%s</g>' % dolu)
    return "".join(p)


def simge_ic(katmanlar, kimlik):
    """Simgenin 100 birimlik kutudaki çizimi (katmanlar maskeleriyle)."""
    return _katmanlar(katmanlar, kimlik)


def ton_ic(katmanlar, ton, kimlik):
    """Ton katmanının 100 birimlik kutudaki çizimi: ton bölgeleri, simgenin kendi alfasıyla kırpılmış (oyuklar tonda da oyuk)."""
    m = "t_%s" % kimlik
    return ('<mask id="%s" maskUnits="userSpaceOnUse" x="-20" y="-20" width="140" height="140">%s</mask>'
            '<g mask="url(#%s)">%s</g>' % (m, _katmanlar(katmanlar, kimlik + "_tm"), m, _katmanlar(ton, kimlik + "_t")))


def _kutuda(ic):
    kenar = BOY * (1 - KUTU) / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g></svg>' % (kenar, kenar, BOY * KUTU / 100.0, ic))


def simge_svg(kod, katmanlar):
    return _kutuda(simge_ic(katmanlar, kod))


def ton_svg(kod, katmanlar, ton):
    return _kutuda(ton_ic(katmanlar, ton, kod))


def desen_svg(parca):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            '<g fill="#fff">%s</g></svg>' % parca)


def png_yaz(svg, yol, boy=BOY):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as f:
        f.write(svg)
        gecici = f.name
    try:
        subprocess.run(["rsvg-convert", "-w", str(boy), "-h", str(boy), gecici, "-o", yol], check=True)
    finally:
        os.unlink(gecici)


def meta_yaz(yol):
    """.meta yoksa: var olan bir arayüz PNG'sinin ayarları, yeni GUID. Varsa dokunmaz (GUID değişmesin)."""
    meta = yol + ".meta"
    if os.path.exists(meta):
        return
    with open(META_ORNEK, encoding="utf-8") as f:
        satirlar = f.read().split("\n")
    for i, s in enumerate(satirlar):
        if s.startswith("guid: "):
            satirlar[i] = "guid: " + uuid.uuid4().hex
            break
    with open(meta, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(satirlar))


def klasor_meta_yaz(klasor):
    meta = klasor + ".meta"
    if os.path.exists(meta):
        return
    with open(meta, "w", encoding="utf-8", newline="\n") as f:
        f.write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n"
                "  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % uuid.uuid4().hex)


ONIZLEME_RENKLER = [   # (zemin, simge): oyundaki tipik eşleşmeler; koyu zemin + açık simge ve tersi
    ("#0a8fd6", "#ffffff"), ("#e23d3d", "#ffe08a"), ("#1f2a44", "#ffcf3f"), ("#f4ead6", "#c8372d"),
    ("#1fa06a", "#ffffff"), ("#ff8a1f", "#3a1d0a"), ("#6a3fc4", "#ffd6f2"),
]
TON_KATSAYI = 0.78   # UiArma.TonRengi ile aynı


def _koyu(renk, k=TON_KATSAYI):
    r, g, b = (int(renk[i:i + 2], 16) for i in (1, 3, 5))
    if 0.299 * r + 0.587 * g + 0.114 * b < 0.25 * 255:   # koyu simge renginde ton açılır (UiArma.TonRengi)
        return "#%02x%02x%02x" % tuple(int(round(c + (255 - c) * (1 - k))) for c in (r, g, b))
    return "#%02x%02x%02x" % tuple(int(round(c * k)) for c in (r, g, b))


def _hucre(x, y, h, sira, kod, katmanlar, ton, tonlu=True, buyutme=1.0):
    """Önizleme hücresi: renkli yuvarlak zemin, simge kendi rengiyle, üstünde koyu ton (oyundaki gibi iki katman)."""
    zemin, renk = ONIZLEME_RENKLER[sira % len(ONIZLEME_RENKLER)]
    k = "%s_%d_%d" % (kod, sira, h)
    ic = simge_ic(katmanlar, k)
    kenar, olcek = 256 * (1 - KUTU * buyutme) / 2, 256 * KUTU * buyutme / 100.0
    yer = '<g transform="translate(%.2f %.2f) scale(%.4f)">%%s</g>' % (kenar, kenar, olcek)
    p = ['<svg x="%d" y="%d" width="%d" height="%d" viewBox="0 0 256 256">' % (x, y, h, h),
         '<rect width="256" height="256" rx="46" fill="%s"/>' % zemin,
         '<mask id="os_%s" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256">%s</mask>' % (k, yer % ic),
         '<rect width="256" height="256" fill="%s" mask="url(#os_%s)"/>' % (renk, k)]
    if ton and tonlu:
        p.append('<mask id="ot_%s" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256">%s</mask>'
                 % (k, yer % ton_ic(katmanlar, ton, k + "_o")))
        p.append('<rect width="256" height="256" fill="%s" mask="url(#ot_%s)"/>' % (_koyu(renk), k))
    p.append("</svg>")
    return "".join(p)


def onizleme(yol):
    """
    Göz kontrolü (repo dışına yazılır): üstte bütün simgeler renkli zeminde, iki tonlu (oyundaki gibi); altında aynı simgeler
    kurulum ızgarasındaki boyda (32 px, simge 1,22 kat) ve en altta desenler.
    """
    h, sutun, ara = 112, 7, 8
    kucuk, kucuk_sutun = 32, 14
    satir = (len(SIMGELER) + sutun - 1) // sutun
    kucuk_satir = (len(SIMGELER) + kucuk_sutun - 1) // kucuk_sutun
    desen_satir = (len(DESENLER) + sutun - 1) // sutun
    en = sutun * (h + ara) + ara
    y1 = ara + satir * (h + ara) + ara
    y2 = y1 + kucuk_satir * (kucuk + ara) + ara
    boy = y2 + desen_satir * (h + ara)
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">' % (en, boy),
         '<rect width="100%" height="100%" fill="#222"/>']
    for i, (kod, katmanlar, ton) in enumerate(SIMGELER):
        p.append(_hucre(ara + (i % sutun) * (h + ara), ara + (i // sutun) * (h + ara), h, i, kod, katmanlar, ton))
        p.append(_hucre(ara + (i % kucuk_sutun) * (kucuk + ara), y1 + (i // kucuk_sutun) * (kucuk + ara), kucuk, i, kod,
                        katmanlar, ton, buyutme=1.22))
    for i, (kod, parca) in enumerate(DESENLER):
        x, y = ara + (i % sutun) * (h + ara), y2 + (i // sutun) * (h + ara)
        p.append('<svg x="%d" y="%d" width="%d" height="%d" viewBox="0 0 256 256"><rect width="256" height="256" rx="46" '
                 'fill="#0a8fd6"/><g fill="#fff">%s</g></svg>' % (x, y, h, h, parca))
    p.append("</svg>")
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as f:
        f.write("".join(p))
        gecici = f.name
    try:
        subprocess.run(["rsvg-convert", gecici, "-o", yol], check=True)
    finally:
        os.unlink(gecici)
    print("önizleme:", yol)


def main():
    os.makedirs(HEDEF, exist_ok=True)
    klasor_meta_yaz(HEDEF)
    tonlu = 0
    for kod, katmanlar, ton in SIMGELER:
        yol = os.path.join(HEDEF, "simge_%s.png" % kod)
        png_yaz(simge_svg(kod, katmanlar), yol)
        meta_yaz(yol)
        if ton:
            yol = os.path.join(HEDEF, "simge_%s_ton.png" % kod)
            png_yaz(ton_svg(kod, katmanlar, ton), yol)
            meta_yaz(yol)
            tonlu += 1
    for kod, parca in DESENLER:
        yol = os.path.join(HEDEF, "desen_%s.png" % kod)
        png_yaz(desen_svg(parca), yol)
        meta_yaz(yol)
    print("%d simge (%d ton katmanı), %d desen -> %s" % (len(SIMGELER), tonlu, len(DESENLER), HEDEF))
    if "--onizleme" in sys.argv:
        i = sys.argv.index("--onizleme")
        hedef = sys.argv[i + 1] if i + 1 < len(sys.argv) else os.path.join(tempfile.gettempdir(), "arma_onizleme.png")
        onizleme(hedef)


if __name__ == "__main__":
    main()
