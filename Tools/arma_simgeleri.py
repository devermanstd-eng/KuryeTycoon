#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · şirket armasının simge, desen ve şekil resimleri

Resources/UI/Arma/simge_<kod>.png, desen_<kod>.png ve sekil_<kod>.png (+ _kontur, _cerceve) dosyalarını üretir: beyaz + alfa, 256 × 256 px. Oyunda
-unity-background-image-tint-color ile boyanır (Scripts/UI/Arayuz/UiArma.cs). Repo kökünden (Assets/KuryeTycoon):

    python3 Tools/arma_simgeleri.py              # bütün PNG'leri yeniden üretir; .meta'sı olmayana yeni GUID'li .meta yazar
    python3 Tools/arma_simgeleri.py --onizleme [klasör]   # ayrıca göz kontrolü resimleri (verilmezse geçici klasöre): arma_onizleme.png
                                                          # (hepsi), desenler_onizleme.png, sekiller_onizleme.png (oyundaki gibi birleşik)
    python3 Tools/arma_simgeleri.py --yalniz-desen        # simgelere dokunmaz: yalnız desen ve şekil resimleri

Gerekli: rsvg-convert (macOS: brew install librsvg). Başka bağımlılık yok.

Simgeler 100 × 100 birimlik bir kutuda çizilir; kutu resmin ortadaki %70'ine yerleşir (kenarda %15 boşluk), böylece arma
küçükken de simge kenara yapışmaz. Bir simge katmanlardan oluşur: her katmanın "dolu" (beyaz) ve "oyuk" (dolunun içinden
kesilen) parçaları vardır. Desenler bütün kareyi kaplar (256 birim); armanın yuvarlak köşesi oyunda kırpılır.

Şekiller (kalkan, rozet, altıgen...) armanın tamamının kırpıldığı maskelerdir: sekil_<kod>.png (dolu maske), sekil_<kod>_kontur.png
(kenar çizgisi, ana rengin koyusuyla boyanır) ve sekil_<kod>_cerceve.png ("cerceve" deseninin o şekle uyan hali). Oyun zemini
ve deseni bu maskeyle çarpar (UiArma.cs > şekil dokuları); "kare" (0) resimsizdir. Simgenin şekle göre ölçeği / kayması
SEKILLER'de ve UiArma.SekilYerlesim'de AYNI olmalı.

DİKKAT: yeni simge / desen / şekil eklerken UiArma.cs'teki listenin SONUNA ekle; kayıtlar sıra numarasını saklar, sıra değişmemeli.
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


def yildiz(mx, my, dis, ic, n=5):
    nok = []
    for i in range(n * 2):
        r = dis if i % 2 == 0 else ic
        a = -math.pi / 2 + i * math.pi / n
        nok.append("%.1f,%.1f" % (mx + r * math.cos(a), my + r * math.sin(a)))
    return '<polygon points="%s"/>' % " ".join(nok)


def isinlar(n=8):
    return "".join('<rect x="44.5" y="1" width="11" height="19" rx="5.5" transform="rotate(%d 50 50)"/>' % (i * 360 // n)
                   for i in range(n))


# kod -> katman listesi; katman = (dolu, oyuk). Çizgiler için stroke="#fff" (dolu) / stroke="#000" (oyuk) elle yazılır.
SIMGELER = [
    ("scooter", [
        # gövde: arka kaporta, basamak, ön siperlik, sele, gidon, arkada teslimat kutusu; tekerlek boşlukları oyuk
        ('<path d="M4 74 V62 Q4 51 16 51 H46 Q50 51 50 55 V74 Z"/>'
         '<rect x="40" y="63" width="30" height="11" rx="3"/>'
         '<polygon points="61,74 70,24 80,24 90,66 82,74"/>'
         '<rect x="12" y="42" width="38" height="10" rx="5"/>'
         '<rect x="60" y="16" width="24" height="9" rx="4.5"/>'
         '<rect x="3" y="12" width="30" height="27" rx="5"/>',
         '<circle cx="20" cy="80" r="16.5"/><circle cx="80" cy="80" r="16.5"/>'),
        ('<circle cx="20" cy="80" r="12.5"/><circle cx="80" cy="80" r="12.5"/>',
         '<circle cx="20" cy="80" r="4.5"/><circle cx="80" cy="80" r="4.5"/>'),
    ]),
    ("bisiklet", [
        ('<g fill="none" stroke="#fff" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">'
         '<circle cx="21" cy="66" r="17"/><circle cx="79" cy="66" r="17"/>'
         '<path d="M21 66 L37 36 H66 L47 66 Z"/><path d="M47 66 L35 30"/><path d="M79 66 L64 22"/>'
         '<path d="M27 28 H43"/><path d="M56 20 H72"/></g>', ''),
    ]),
    ("simsek", [('<polygon points="60,0 18,56 44,56 34,100 84,40 56,40 70,0"/>', '')]),
    ("roket", [
        ('<g transform="rotate(45 50 50)">'
         '<path d="M50 0 C70 16 74 44 67 68 H33 C26 44 30 16 50 0 Z"/>'
         '<path d="M32 46 L12 70 V86 L36 72 Z"/><path d="M68 46 L88 70 V86 L64 72 Z"/>'
         '<path d="M40 74 H60 L50 100 Z"/></g>',
         '<g transform="rotate(45 50 50)"><circle cx="50" cy="34" r="9"/></g>'),
    ]),
    ("yildiz", [(yildiz(50, 53, 52, 22), '')]),
    ("tac", [
        ('<path d="M10 74 L8 32 L30 52 L50 16 L70 52 L92 32 L90 74 Z" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'
         '<rect x="10" y="81" width="80" height="12" rx="4"/>'
         '<circle cx="8" cy="29" r="7"/><circle cx="50" cy="13" r="7"/><circle cx="92" cy="29" r="7"/>', ''),
    ]),
    ("burger", [
        ('<path d="M7 44 Q7 10 50 10 Q93 10 93 44 Q93 47 90 47 H10 Q7 47 7 44 Z"/>'
         '<rect x="4" y="53" width="92" height="14" rx="7"/>'
         '<path d="M8 73 H92 V78 Q92 92 78 92 H22 Q8 92 8 78 Z"/>',
         '<ellipse cx="34" cy="29" rx="4.5" ry="3" transform="rotate(-25 34 29)"/><ellipse cx="52" cy="22" rx="4.5" ry="3"/>'
         '<ellipse cx="68" cy="31" rx="4.5" ry="3" transform="rotate(25 68 31)"/>'),
    ]),
    ("pizza", [
        ('<path d="M4 24 Q50 -2 96 24 L91 36 Q50 14 9 36 Z"/>'
         '<path d="M13 43 Q50 24 87 43 L50 100 Z"/>',
         '<circle cx="38" cy="47" r="7"/><circle cx="62" cy="50" r="6.5"/><circle cx="50" cy="71" r="6.5"/>'),
    ]),
    ("kutu", [
        ('<rect x="3" y="10" width="94" height="24" rx="5"/><rect x="9" y="39" width="82" height="53" rx="6"/>',
         '<rect x="43" y="10" width="14" height="24"/><rect x="43" y="39" width="14" height="22"/>'),
    ]),
    ("kalp", [
        ('<path d="M50 94 C20 72 3 54 3 33 C3 17 15 6 29 6 C39 6 46 11 50 19 C54 11 61 6 71 6 C85 6 97 17 97 33 '
         'C97 54 80 72 50 94 Z"/>', ''),
    ]),
    ("yaprak", [
        ('<path d="M14 86 C4 40 40 6 94 6 C94 60 60 96 14 86 Z"/>'
         '<path d="M5 96 L22 78" stroke="#fff" stroke-width="7" stroke-linecap="round"/>',
         '<path d="M22 78 L70 30" stroke="#000" stroke-width="5.5" stroke-linecap="round" fill="none"/>'
         '<path d="M40 60 L40 40 M52 48 L72 48" stroke="#000" stroke-width="4.5" stroke-linecap="round" fill="none"/>'),
    ]),
    ("pati", [
        ('<path d="M50 48 C67 48 84 66 84 81 C84 93 71 95 63 91 C56 88 44 88 37 91 C29 95 16 93 16 81 C16 66 33 48 50 48 Z"/>'
         '<ellipse cx="15" cy="44" rx="10" ry="13" transform="rotate(-18 15 44)"/>'
         '<ellipse cx="36" cy="21" rx="11" ry="14" transform="rotate(-6 36 21)"/>'
         '<ellipse cx="64" cy="21" rx="11" ry="14" transform="rotate(6 64 21)"/>'
         '<ellipse cx="85" cy="44" rx="10" ry="13" transform="rotate(18 85 44)"/>', ''),
    ]),
    ("hiz", [
        ('<polygon points="4,10 30,10 58,50 30,90 4,90 32,50"/><polygon points="42,10 68,10 96,50 68,90 42,90 70,50"/>', ''),
    ]),
    ("pin", [
        ('<path d="M50 100 C50 100 14 62 14 37 C14 16 30 1 50 1 C70 1 86 16 86 37 C86 62 50 100 50 100 Z"/>',
         '<circle cx="50" cy="37" r="14"/>'),
    ]),
    ("kanat", [
        # üst kenar kavisli, sağa doğru üç tüy ucu
        ('<path d="M3 30 C3 15 15 7 30 9 L98 18 C94 32 83 39 67 40 L90 45 C85 57 74 62 59 61 L77 68 C70 79 57 83 43 80 '
         'C24 77 3 60 3 30 Z"/>',
         '<path d="M30 30 L67 40 M26 50 L59 61" stroke="#000" stroke-width="5" stroke-linecap="round" fill="none"/>'),
    ]),
    ("alev", [
        ('<path d="M52 0 C56 22 82 36 82 64 C82 84 68 100 50 100 C32 100 18 84 18 64 C18 51 24 41 31 34 '
         'C33 45 37 50 42 50 C39 32 43 14 52 0 Z"/>',
         '<path d="M50 60 C55 69 63 73 63 82 C63 90 57 94 50 94 C43 94 37 90 37 82 C37 73 45 69 50 60 Z"/>'),
    ]),
    ("kronometre", [
        ('<circle cx="50" cy="59" r="39"/><rect x="38" y="2" width="24" height="11" rx="4"/>'
         '<rect x="45" y="10" width="10" height="12"/>'
         '<rect x="76" y="16" width="16" height="10" rx="4" transform="rotate(45 84 21)"/>',
         '<path d="M50 34 V59 L66 69" stroke="#000" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'),
    ]),
    ("kupa", [
        ('<path d="M12 40 H74 V68 Q74 88 54 88 H32 Q12 88 12 68 Z"/>'
         '<path d="M74 48 H80 Q92 48 92 59 Q92 70 80 70 H74" fill="none" stroke="#fff" stroke-width="8"/>'
         '<rect x="6" y="92" width="76" height="7" rx="3.5"/>'
         '<g fill="none" stroke="#fff" stroke-width="6.5" stroke-linecap="round">'
         '<path d="M27 31 q-6 -7 0 -14 q6 -7 0 -14"/><path d="M43 31 q-6 -7 0 -14 q6 -7 0 -14"/>'
         '<path d="M59 31 q-6 -7 0 -14 q6 -7 0 -14"/></g>', ''),
    ]),
    ("dunya", [
        ('<circle cx="50" cy="50" r="48"/>',
         '<g fill="none" stroke="#000" stroke-width="5.5"><ellipse cx="50" cy="50" rx="21" ry="48"/>'
         '<path d="M50 2 V98 M2 50 H98 M10 27 H90 M10 73 H90"/></g>'),
    ]),
    ("kalkan", [
        ('<path d="M50 1 L91 15 V46 C91 73 73 91 50 99 C27 91 9 73 9 46 V15 Z"/>',
         '<path d="M31 50 L45 64 L70 35" stroke="#000" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'),
    ]),
    ("canta", [
        ('<rect x="12" y="20" width="76" height="76" rx="11"/>'
         '<path d="M35 20 V13 Q35 4 44 4 H56 Q65 4 65 13 V20" fill="none" stroke="#fff" stroke-width="7.5"/>',
         '<rect x="12" y="42" width="76" height="5.5"/><rect x="31" y="59" width="38" height="23" rx="5"/>'),
    ]),
    ("zil", [
        ('<path d="M50 2 a8 8 0 0 1 8 8 v2 C72 17 81 31 81 49 V63 L92 76 V82 H8 V76 L19 63 V49 C19 31 28 17 42 12 V10 '
         'a8 8 0 0 1 8 -8 Z"/><path d="M37 87 a13 11 0 0 0 26 0 Z"/>', ''),
    ]),
    ("elmas", [
        ('<polygon points="25,9 75,9 98,38 50,95 2,38"/>',
         '<g fill="none" stroke="#000" stroke-width="4.5" stroke-linejoin="round">'
         '<path d="M2 38 H98"/><path d="M25 9 L37 38 L50 95 L63 38 L75 9"/><path d="M37 38 L50 9 L63 38"/></g>'),
    ]),
    ("gunes", [('<circle cx="50" cy="50" r="23"/>' + isinlar(), '')]),
    ("kagit_ucak", [
        ('<path d="M2 45 L98 5 L66 96 L45 62 Z"/><path d="M41 67 L38 92 L55 78 Z"/>',
         '<path d="M45 62 L98 5" stroke="#000" stroke-width="5" stroke-linecap="round" fill="none"/>'),
    ]),
    ("catal_bicak", [
        ('<rect x="18" y="3" width="7" height="32" rx="3.5"/><rect x="30.5" y="3" width="7" height="32" rx="3.5"/>'
         '<rect x="43" y="3" width="7" height="32" rx="3.5"/>'
         '<path d="M18 29 H50 V39 Q50 50 40 52 V91 Q40 97 34 97 Q28 97 28 91 V52 Q18 50 18 39 Z"/>'
         '<path d="M63 3 Q84 10 84 46 V58 H75 V91 Q75 97 69 97 Q63 97 63 91 Z"/>', ''),
    ]),
    ("ev", [
        ('<path d="M50 5 L99 50 H85 V94 H15 V50 H1 Z" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>',
         '<rect x="40" y="60" width="20" height="36" rx="3"/>'),
    ]),
]


def _bantlar(dikey, n=5):
    # n eşit bant (tek sayı); çift sıradakiler boyalı: iki yanda ve ortada ana renk kalır, simge ana renkte durur
    b = BOY / float(n)
    return "".join(('<rect x="%.2f" y="0" width="%.2f" height="256"/>' if dikey else '<rect x="0" y="%.2f" width="256" height="%.2f"/>')
                   % (b * i, b) for i in range(1, n, 2))


def _dama(n=4):
    h = BOY // n
    return "".join('<rect x="%d" y="%d" width="%d" height="%d"/>' % (x * h, y * h, h, h)
                   for y in range(n) for x in range(n) if (x + y) % 2 == 1)


def _testere(dis=6, tepe=126, cukur=168):
    # alt yarı, üst kenarı testere dişli
    g = BOY / float(dis)
    nok = ["0,256", "0,%d" % cukur]
    for i in range(dis):
        nok.append("%.2f,%d" % (g * (i + 0.5), tepe))
        nok.append("%.2f,%d" % (g * (i + 1), cukur))
    nok.append("256,256")
    return '<polygon points="%s"/>' % " ".join(nok)


def _puantiye(adim=51.2, r=12.5):
    # şaşırtmalı nokta dizisi; kenardakiler yarım kalır (kumaş deseni gibi sürer)
    p = []
    for j in range(5):
        tek = j % 2 == 1
        for i in range(6 if tek else 5):
            p.append('<circle cx="%.2f" cy="%.2f" r="%.1f"/>' % (adim * i + (0 if tek else adim / 2), adim * (j + 0.5), r))
    return "".join(p)


def _dalga(y, kalin=30, genlik=26, yarim=64):
    # sinüs gibi kıvrılan yatay bant: üst ve alt kenar koşut
    ust = "M0 %d Q%d %d %d %d" % (y, yarim // 2, y - genlik, yarim, y) + "".join(" T%d %d" % (x, y) for x in range(2 * yarim, 257, yarim))
    a = y + kalin
    alt = " V%d Q%d %d %d %d" % (a, 256 - yarim // 2, a + genlik, 256 - yarim, a) + "".join(" T%d %d" % (x, a) for x in range(256 - 2 * yarim, -1, -yarim))
    return '<path d="%s%s Z"/>' % (ust, alt)


def _isinlar(n=9, mx=128.0, my=268.0, r=420.0):
    # alt ortadan yukarı açılan yelpaze: n eşit dilim, tek sıradakiler boyalı (iki yanda ana renk kalır; ortada disk yok)
    p = []
    for i in range(1, n, 2):
        a0, a1 = math.pi + math.pi * i / n, math.pi + math.pi * (i + 1) / n
        p.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>'
                 % (mx, my, mx + r * math.cos(a0), my + r * math.sin(a0), mx + r * math.cos(a1), my + r * math.sin(a1)))
    return "".join(p)


def _izgara(adim=51.2, kalin=7.0):
    p = []
    for i in range(1, 5):
        p.append('<rect x="%.2f" y="0" width="%.1f" height="256"/>' % (adim * i - kalin / 2, kalin))
        p.append('<rect x="0" y="%.2f" width="256" height="%.1f"/>' % (adim * i - kalin / 2, kalin))
    return "".join(p)


def _capraz_seritler(kalin=30, adim=60):
    # 45 derece şeritler; ortadan ana renk geçer
    return ('<g transform="rotate(45 128 128)">%s</g>'
            % "".join('<rect x="%d" y="-80" width="%d" height="416"/>' % (128 + (adim - kalin) // 2 + adim * k, kalin) for k in range(-4, 4)))


# kod -> SVG parçası (256 birimlik kare, beyaz). "duz" (0) resimsizdir: listede yok.
# SIRA UiArma.Desenler ile aynı (kayıtlar sıra numarasını saklar): yenisi SONA.
DESENLER = [
    ("dikey_yari", '<rect x="128" y="0" width="128" height="256"/>'),
    ("yatay_yari", '<rect x="0" y="128" width="256" height="128"/>'),
    ("capraz_yari", '<polygon points="256,0 256,256 0,256"/>'),
    ("capraz_bant", '<polygon points="178,0 256,0 256,78 78,256 0,256 0,178"/>'),
    ("dikey_serit", _bantlar(True)),
    ("yatay_serit", _bantlar(False)),
    ("dama", _dama()),
    ("halka", '<circle cx="128" cy="128" r="96" fill="none" stroke="#fff" stroke-width="18"/>'),
    ("daire", '<circle cx="128" cy="128" r="100"/>'),
    ("chevron", '<polygon points="0,116 128,186 256,116 256,180 128,250 0,180"/>'),
    ("cerceve", '<rect x="20" y="20" width="216" height="216" rx="32" fill="none" stroke="#fff" stroke-width="13"/>'),
    # --- u396: yeni desenler
    ("ceyrek", '<rect x="0" y="0" width="128" height="128"/><rect x="128" y="128" width="128" height="128"/>'),
    ("yarim_daire", '<circle cx="128" cy="262" r="146"/>'),
    ("testere", _testere()),
    ("arti", '<rect x="99" y="0" width="58" height="256"/><rect x="0" y="99" width="256" height="58"/>'),
    ("carpi", '<path d="M-20 -20 L276 276 M276 -20 L-20 276" fill="none" stroke="#fff" stroke-width="44"/>'),
    ("puantiye", _puantiye()),
    ("cift_serit", '<rect x="88" y="0" width="22" height="256"/><rect x="146" y="0" width="22" height="256"/>'),
    ("kose_bandi", '<polygon points="0,92 92,0 164,0 0,164"/>'),
    ("dalga", _dalga(134) + _dalga(194)),
    ("isinlar", _isinlar()),
    ("ucgen", '<polygon points="0,256 128,92 256,256"/>'),
    ("eskenar", '<polygon points="128,14 226,128 128,242 30,128"/>'),
    ("izgara", _izgara()),
    ("ust_bant", '<rect x="0" y="0" width="256" height="86"/>'),
    ("capraz_serit", _capraz_seritler()),
    ("orta_kusak", '<rect x="0" y="94" width="256" height="68"/>'),
]


def _pul(k0=14.0, k1=242.0, dis=6, r=11.5):
    # kare, kenarları pul gibi yarım daire oyuklu (saat yönünde dolaşılır; oyuklar içe bakar)
    ara = ((k1 - k0) - dis * 2 * r) / (dis + 1)
    p = ["M%.2f %.2f" % (k0, k0)]
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for _ in range(dis):
            p.append("l%.2f %.2f a%.1f %.1f 0 0 0 %.2f %.2f" % (dx * ara, dy * ara, r, r, dx * 2 * r, dy * 2 * r))
        p.append("l%.2f %.2f" % (dx * ara, dy * ara))
    return '<path d="%s Z" {a}/>' % " ".join(p)


# Arma şekilleri: kod -> (çizim, pay, simge ölçeği, simge kayması). "kare" (0) resimsizdir (bugünkü yuvarlak köşeli kare, oyunda
# border-radius ile): listede yok. Çizim {a} yerine dolgu / çizgi özelliklerini alır; şeklin dış kenarı çizimin "pay" birim
# dışındadır (yuvarlak birleşimli çizgiyle şişirilir: köşeler yumuşar, içe doğru kontur ve çerçeve aynı çizimden türetilir).
# Simge ölçeği / kayması UiArma.SekilYerlesim ile AYNI olmalı (şeklin daralan yerinde simge kenara taşmasın).
# SIRA UiArma.Sekiller ile aynı (kayıtlar sıra numarasını saklar): yenisi SONA.
SEKILLER = [
    ("kalkan", '<path d="M24 18 H232 V116 C232 184 188 222 128 242 C68 222 24 184 24 116 Z" {a}/>', 8.0, 0.84, -0.045),
    ("daire", '<circle cx="128" cy="128" r="114" {a}/>', 8.0, 0.90, 0.0),
    ("altigen", '<polygon points="128,16 225,72 225,184 128,240 31,184 31,72" {a}/>', 10.0, 0.86, 0.0),
    ("flama", '<path d="M32 16 H224 V236 L128 188 L32 236 Z" {a}/>', 8.0, 0.80, -0.075),
    ("tepeli_kalkan", '<path d="M26 16 Q78 50 128 16 Q178 50 230 16 V120 C230 186 188 222 128 242 C68 222 26 186 26 120 Z" {a}/>',
     7.0, 0.80, 0.0),
    ("pul", _pul(), 3.0, 0.86, 0.0),
]
KONTUR_KOYULUK = 0.5    # kontur rengi = ana rengin bu kadar siyaha çekilmişi (UiArma.KonturKoyuluk ile aynı)
KONTUR = 9.0            # şeklin kenarındaki kontur çizgisinin kalınlığı (birim)
SEKIL_CERCEVE = (19.0, 31.0)   # "cerceve" deseninin şekle uyan hali: dış kenardan bu kadar içeride başlar / biter


class SekilSvg:
    """Bir şeklin bölgelerini (kendisi, içe çekilmişi, iki içe çekilmiş arasındaki halka) tek SVG'de çizer; maskeleri toplar."""

    def __init__(self, onek="s"):
        self.maskeler = []
        self.onek = onek

    def _maske(self, ic):
        kimlik = "%s%d" % (self.onek, len(self.maskeler))
        self.maskeler.append('<mask id="%s" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256">%s</mask>' % (kimlik, ic))
        return kimlik

    def bolge(self, sekil, ice=0.0, renk="#fff"):
        """Şeklin dış kenarından `ice` birim içeri çekilmiş hali, verilen renkte."""
        cizim, pay = sekil
        if ice <= pay:
            return cizim.format(a='fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"' % (renk, renk, 2 * (pay - ice)))
        m = self._maske(cizim.format(a='fill="#fff" stroke="#000" stroke-width="%.2f" stroke-linejoin="round"' % (2 * (ice - pay))))
        return '<rect width="256" height="256" fill="%s" mask="url(#%s)"/>' % (renk, m)

    def halka(self, sekil, dis, ic, renk="#fff"):
        """İki içe çekilmiş kenar arasındaki halka (kontur, çerçeve)."""
        m = self._maske(self.bolge(sekil, dis, "#fff") + self.bolge(sekil, ic, "#000"))
        return '<rect width="256" height="256" fill="%s" mask="url(#%s)"/>' % (renk, m)

    def kirp(self, sekil, ic):
        """`ic` çizimi şeklin içine kırpılmış."""
        m = self._maske(self.bolge(sekil, 0.0, "#fff"))
        return '<g mask="url(#%s)">%s</g>' % (m, ic)

    def belge(self, govde, en=256, boy=256):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>'
                % (en, boy, en, boy, "".join(self.maskeler), govde))


def sekil_svgleri(kod):
    """Bir şeklin üç resmi: (dosya eki, svg). '' = maske, '_kontur' = kenar çizgisi, '_cerceve' = şekle uyan çerçeve deseni."""
    _, cizim, pay, _, _ = next(s for s in SEKILLER if s[0] == kod)
    sekil = (cizim, pay)
    s = SekilSvg()
    yield "", s.belge(s.bolge(sekil))
    s = SekilSvg()
    yield "_kontur", s.belge(s.halka(sekil, 0.0, KONTUR))
    s = SekilSvg()
    yield "_cerceve", s.belge(s.halka(sekil, SEKIL_CERCEVE[0], SEKIL_CERCEVE[1]))


def simge_ic(katmanlar, kimlik):
    """Simgenin 100 birimlik kutudaki çizimi (katmanlar maskeleriyle)."""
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


def simge_svg(kod, katmanlar):
    kenar = BOY * (1 - KUTU) / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g></svg>'
            % (kenar, kenar, BOY * KUTU / 100.0, simge_ic(katmanlar, kod)))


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


def onizleme(yol):
    """Göz kontrolü: mavi zeminde bütün simgeler ve desenler (repo dışına yazılır)."""
    h, sutun = 96, 7
    ogeler = []
    for kod, katmanlar in SIMGELER:
        ogeler.append('<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g>'
                      % (h * 0.15, h * 0.15, h * 0.7 / 100.0, simge_ic(katmanlar, kod)))
    for kod, parca in DESENLER:
        ogeler.append('<g transform="scale(%.4f)" fill="#fff">%s</g>' % (h / 256.0, parca))
    satir = (len(ogeler) + sutun - 1) // sutun
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">' % (sutun * (h + 8) + 8, satir * (h + 8) + 8),
         '<rect width="100%" height="100%" fill="#222"/>']
    for i, o in enumerate(ogeler):
        x, y = 8 + (i % sutun) * (h + 8), 8 + (i // sutun) * (h + 8)
        p.append('<svg x="%d" y="%d" width="%d" height="%d"><rect width="%d" height="%d" rx="14" fill="#0a8fd6"/>%s</svg>'
                 % (x, y, h, h, h, h, o))
    p.append("</svg>")
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as f:
        f.write("".join(p))
        gecici = f.name
    try:
        subprocess.run(["rsvg-convert", gecici, "-o", yol], check=True)
    finally:
        os.unlink(gecici)
    print("önizleme:", yol)


def _karisim(a, b, t):
    """İki '#rrggbb' rengin karışımı (t = 0 → a)."""
    x, y = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(x[i] + (y[i] - x[i]) * t)) for i in range(3))


KARE = ('<rect x="0" y="0" width="256" height="256" rx="46" {a}/>', 0.0)   # şekil 0: oyunda border-radius %18


def arma_cizim(s, sekil_kod, desen_kod, simge_kod, ana, ikincil, simge_renk, kimlik):
    """Oyundaki gibi birleşik arma (256 birim): şekle kırpılmış zemin + desen, kontur, küçültülmüş simge. Yalnız önizleme için."""
    if sekil_kod:
        _, cizim, pay, olcek, kayma = next(x for x in SEKILLER if x[0] == sekil_kod)
        sekil = (cizim, pay)
    else:
        sekil, olcek, kayma = KARE, 1.0, 0.0
    ic = ['<rect width="256" height="256" fill="%s"/>' % ana]
    if desen_kod == "cerceve" and sekil_kod:
        ic.append(s.halka(sekil, SEKIL_CERCEVE[0], SEKIL_CERCEVE[1], ikincil))
    elif desen_kod:
        ic.append('<g fill="%s" stroke="none">%s</g>' % (ikincil, dict(DESENLER)[desen_kod].replace("#fff", ikincil)))
    p = [s.kirp(sekil, "".join(ic))]
    if sekil_kod:
        p.append(s.halka(sekil, 0.0, KONTUR, _karisim(ana, "#000000", KONTUR_KOYULUK)))
    if simge_kod:
        kenar = BOY * (1 - KUTU) / 2
        m = s._maske('<g transform="translate(128 %.2f) scale(%.3f) translate(-128 -128) translate(%.2f %.2f) scale(%.4f)">%s</g>'
                     % (128 + kayma * 256, olcek, kenar, kenar, BOY * KUTU / 100.0, simge_ic(dict(SIMGELER)[simge_kod], kimlik)))
        p.append('<rect width="256" height="256" fill="%s" mask="url(#%s)"/>' % (simge_renk, m))
    return "".join(p)


def _svg_png(svg, yol):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as f:
        f.write(svg)
        gecici = f.name
    try:
        subprocess.run(["rsvg-convert", gecici, "-o", yol], check=True)
    finally:
        os.unlink(gecici)
    print("önizleme:", yol)


RENKLER = [("#0a9ede", "#ffffff", "#ffffff"), ("#e8442e", "#ffd23c", "#2a1c3c"), ("#1f7a4a", "#f4ecd6", "#ffb020"),
           ("#2a2340", "#ff5a8a", "#ffffff"), ("#f6c21c", "#22201e", "#ffffff")]


def desen_onizleme(yol):
    """Bütün desenler (düz dahil) oyundaki ızgara gibi 7'li sıralarda; üç renk takımı, sonuncusu simgeyle."""
    h, ara, sutun = 100, 10, 7
    kodlar = [None] + [k for k, _ in DESENLER]
    satir = (len(kodlar) + sutun - 1) // sutun
    s = SekilSvg("d")
    p = []
    en = sutun * (h + ara) + ara
    blok = satir * (h + ara) + ara * 2
    for b, (ana, ikincil, sr) in enumerate(RENKLER[:3]):
        for i, kod in enumerate(kodlar):
            x, y = ara + (i % sutun) * (h + ara), ara + b * blok + (i // sutun) * (h + ara)
            cizim = arma_cizim(s, None, kod, "yildiz" if b == 2 else None, ana, ikincil, sr, "d%d_%d" % (b, i))
            p.append('<g transform="translate(%d %d) scale(%.4f)">%s</g>' % (x, y, h / 256.0, cizim))
    _svg_png(s.belge('<rect width="100%%" height="100%%" fill="#2b2b33"/>%s' % "".join(p), en, 3 * blok), yol)


def sekil_onizleme(yol):
    """Her şekil (kare dahil) bir sırada: farklı desen + simge + renk takımlarıyla; altta küçük boyda (üst çubuktaki gibi) aynıları."""
    h, ara, kucuk = 120, 12, 34
    takimlar = [(None, "yildiz", 0), ("dikey_yari", "simsek", 1), ("cerceve", "scooter", 2), ("isinlar", None, 1), ("dama", "tac", 3),
                ("capraz_bant", "kutu", 4), ("dalga", "roket", 0), ("puantiye", "kalp", 3), ("testere", "burger", 2), ("arti", None, 4)]
    kodlar = [None] + [x[0] for x in SEKILLER]
    s = SekilSvg("k")
    p = []
    en = len(takimlar) * (h + ara) + ara
    ust = len(kodlar) * (h + ara) + ara
    for r, sekil in enumerate(kodlar):
        for c, (desen, simge, renk) in enumerate(takimlar):
            ana, ikincil, sr = RENKLER[renk]
            cizim = arma_cizim(s, sekil, desen, simge, ana, ikincil, sr, "k%d_%d" % (r, c))
            p.append('<g transform="translate(%d %d) scale(%.4f)">%s</g>' % (ara + c * (h + ara), ara + r * (h + ara), h / 256.0, cizim))
            # küçük boy: şekiller sütun, takımlar sıra olacak kadar yer yok; ilk 5 takım yan yana
            if c < 5:
                p.append('<g transform="translate(%d %d) scale(%.4f)">%s</g>'
                         % (ara + (r * 5 + c) * (kucuk + 4), ust + ara, kucuk / 256.0,
                            arma_cizim(s, sekil, desen, simge, ana, ikincil, sr, "m%d_%d" % (r, c))))
    _svg_png(s.belge('<rect width="100%%" height="100%%" fill="#2b2b33"/>%s' % "".join(p), en, ust + kucuk + 3 * ara), yol)


def main():
    os.makedirs(HEDEF, exist_ok=True)
    klasor_meta_yaz(HEDEF)
    if "--yalniz-desen" not in sys.argv:
        for kod, katmanlar in SIMGELER:
            yol = os.path.join(HEDEF, "simge_%s.png" % kod)
            png_yaz(simge_svg(kod, katmanlar), yol)
            meta_yaz(yol)
    for kod, parca in DESENLER:
        yol = os.path.join(HEDEF, "desen_%s.png" % kod)
        png_yaz(desen_svg(parca), yol)
        meta_yaz(yol)
    for sekil in SEKILLER:
        for ek, svg in sekil_svgleri(sekil[0]):
            yol = os.path.join(HEDEF, "sekil_%s%s.png" % (sekil[0], ek))
            png_yaz(svg, yol)
            meta_yaz(yol)
    print("%d simge, %d desen, %d şekil -> %s" % (len(SIMGELER), len(DESENLER), len(SEKILLER), HEDEF))
    if "--onizleme" in sys.argv:
        i = sys.argv.index("--onizleme")
        klasor = sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith("--") else tempfile.gettempdir()
        os.makedirs(klasor, exist_ok=True)
        onizleme(os.path.join(klasor, "arma_onizleme.png"))
        desen_onizleme(os.path.join(klasor, "desenler_onizleme.png"))
        sekil_onizleme(os.path.join(klasor, "sekiller_onizleme.png"))


if __name__ == "__main__":
    main()
