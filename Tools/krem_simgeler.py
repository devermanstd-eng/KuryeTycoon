#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · krem arayüzün küçük düz simgeleri (KremBilesen.cs > K.Simge)

    python3 Tools/krem_simgeler.py [ad ...]     # rsvg-convert ve Pillow gerekir

Çıktı: Resources/UI/Ikonlar/Krem/k_<ad>.png (128 px) ve şirket / dükkân rengi alanlarda k_<ad>_renk.png (beyaz maske, oyunda
boyanır). 48×48 çizim alanı, mürekkep çizgi + düz renk. RENK ile boyanan alanlar maskeye gider; ana resimde yeri mürekkep rengidir,
bu yüzden iki katman üst üste gelince kenarda beyaz hat kalmaz. Yeni resme .meta (ic_ayar.png.meta ayarları, yeni GUID) yazılır.
"""
import os, re, subprocess, sys, uuid
from io import BytesIO
from PIL import Image, ImageChops

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEDEF = os.path.join(KOK, 'Resources', 'UI', 'Ikonlar', 'Krem')
INK = '#2b1d3a'

IK = {
    'yagmurluk': '<path d="M17 9Q24 3 31 9L42 20L36 27L34 24V43H14V24L12 27L6 20Z" fill="#ffc31f"/><path d="M17 9Q24 17 31 9M24 15V43" fill="none"/><path d="M28 30h4"/>',
    'mont': '<path d="M16 8H32L43 18L38 30L34 26V42H14V26L10 30L5 18Z" fill="#4e7fb5"/><path d="M16 8Q24 18 32 8" fill="#dfe8ef"/><path d="M24 15V42M14 25H34M14 33H34"/>',
    'tisort': '<path d="M16 8Q24 14 32 8L44 17L38 26L33 23V42H15V23L10 26L4 17Z" fill="RENK"/>',
    'canta': '<path d="M16 14V10Q16 5 24 5Q32 5 32 10V14" fill="none"/><rect x="7" y="14" width="34" height="29" rx="5" fill="RENK"/><path d="M7 24H41"/><rect x="19" y="20" width="10" height="9" rx="2" fill="#fffaf0"/>',
    'kask': '<path d="M5 31Q5 10 25 10Q43 11 43 31Z" fill="RENK"/><path d="M5 31H43Q44 37 38 37H30L26 31" fill="#fffaf0"/><path d="M17 13L21 24M27 11L29 23"/>',
    'pil': '<rect x="12" y="9" width="24" height="34" rx="5" fill="#4fa36c"/><rect x="19" y="4" width="10" height="5" fill="#fffaf0"/><path d="M26 16L19 27H25L22 36L30 24H24Z" fill="#ffc31f"/>',
    'telefon': '<rect x="12" y="4" width="24" height="40" rx="5" fill="#2b1d3a"/><rect x="15" y="9" width="18" height="27" fill="#8fcbe8"/><path d="M24 30Q17 22 24 17Q31 22 24 30Z" fill="#c8372d" stroke-width="2"/>',
    'kalp': '<path d="M24 42Q4 28 5 17Q7 7 16 8Q22 9 24 15Q26 9 32 8Q41 7 43 17Q44 28 24 42Z" fill="#e4483c"/>',
    'enerji': '<path d="M28 4L10 27H22L18 44L38 19H26Z" fill="#ffc31f"/>',
    'megafon': '<path d="M8 19H17L38 8V38L17 28H8Z" fill="RENK"/><path d="M12 28L15 41H22L19 29" fill="#fffaf0"/><path d="M42 17V29"/>',
    'bayrak': '<path d="M11 44V5"/><path d="M11 6H40L33 15L40 25H11Z" fill="RENK"/>',
    'kilit': '<path d="M15 22V15Q15 6 24 6Q33 6 33 15V22" fill="none"/><rect x="9" y="21" width="30" height="22" rx="5" fill="#cfc2a4"/><path d="M24 29V35"/>',
    'tik': '<circle cx="24" cy="24" r="19" fill="#4fa36c"/><path d="M14 25L21 32L34 17" stroke="#fffaf0" stroke-width="6" fill="none"/>',
    'uyari': '<path d="M24 5L45 42H3Z" fill="#ffc31f"/><path d="M24 18V29M24 35V36" stroke-width="5"/>',
    'kupa': '<path d="M13 7H35V20Q34 31 24 31Q14 31 13 20Z" fill="#ffc31f"/><path d="M13 11H5Q5 22 14 23M35 11H43Q43 22 34 23" fill="none"/><path d="M24 31V37M14 42H34V37H14Z" fill="#c98a1c"/>',
    'grafik': '<rect x="6" y="27" width="9" height="15" fill="#8fcbe8"/><rect x="19" y="18" width="9" height="24" fill="#4e7fb5"/><rect x="32" y="8" width="9" height="34" fill="#4fa36c"/>',
    'rota': '<path d="M12 38Q4 30 12 24Q20 30 12 38Z" fill="#c8372d"/><path d="M36 20Q27 10 36 4Q45 10 36 20Z" fill="#4fa36c"/><path d="M16 40H32Q42 38 36 30Q30 26 22 26Q18 20 26 16" fill="none" stroke-dasharray="5 4"/>',
    'kart': '<rect x="9" y="11" width="30" height="33" rx="5" fill="#fffaf0"/><rect x="18" y="4" width="12" height="9" rx="3" fill="RENK"/><circle cx="24" cy="24" r="5" fill="#e7b98f"/><path d="M15 38Q15 31 24 31Q33 31 33 38Z" fill="RENK"/>',
    'koli': '<path d="M6 15L24 6L42 15V35L24 44L6 35Z" fill="#d9a35c"/><path d="M6 15L24 24L42 15M24 24V44" fill="none"/><path d="M15 10L33 20V27" fill="none" stroke="#fffaf0" stroke-width="4"/>',
    'cicek': '<rect x="8" y="16" width="32" height="27" rx="4" fill="#8fcbe8"/><path d="M8 16L12 6H36L40 16Z" fill="#fffaf0"/><path d="M19 27H29M24 22V32" stroke="#c8372d" stroke-width="5"/>',
    'deney': '<path d="M18 5H30M20 5V18L8 38Q7 44 13 44H35Q41 44 40 38L28 18V5" fill="#fffaf0"/><path d="M13 31H35L39 39Q40 43 35 43H13Q8 43 9 39Z" fill="#8d6cc9"/>',
    'saat': '<circle cx="24" cy="24" r="19" fill="#fffaf0"/><path d="M24 12V25L32 30" fill="none"/>',
    'para': '<circle cx="24" cy="24" r="19" fill="#ffc31f"/><path d="M31 16Q20 11 18 24Q20 37 31 32M13 21H26M13 27H26" fill="none"/>',
    'fis': '<path d="M9 5H39V43L34 39L29 43L24 39L19 43L14 39L9 43Z" fill="#fffaf0"/><path d="M15 14H27" stroke="#c8372d" stroke-width="5"/><path d="M15 23H33M15 30H26" stroke="#8d8193"/>',
    'cark': '<path d="M24 5L28 11L35 9L37 16L44 19L41 25L44 31L37 33L35 40L28 38L24 44L20 38L13 40L11 33L4 31L7 25L4 19L11 16L13 9L20 11Z" fill="#cfc2a4"/><circle cx="24" cy="25" r="7" fill="#fffaf0"/>',
    'yagmur': '<path d="M11 27Q3 25 6 17Q9 11 15 13Q18 4 28 7Q34 9 34 15Q43 14 43 21Q43 27 37 27Z" fill="#c9cfdd"/><path d="M14 33L11 40M24 33L21 40M34 33L31 40" stroke="#4e7fb5" stroke-width="4"/>',
    'gunes': '<circle cx="24" cy="24" r="10" fill="#ffc31f"/><path d="M24 4V8M24 40V44M4 24H8M40 24H44M10 10L13 13M35 35L38 38M10 38L13 35M35 13L38 10" stroke-width="4"/>',
    'kar': '<path d="M24 5V43M8 14L40 34M8 34L40 14" stroke="#4e7fb5" stroke-width="5"/>',
    'ay': '<path d="M31 6Q14 9 15 25Q17 40 34 40Q24 46 14 38Q4 28 9 16Q16 4 31 6Z" fill="#ffc31f"/>',
    'kulak': '<path d="M8 29V22Q8 7 24 7Q40 7 40 22V29" fill="none"/><rect x="4" y="25" width="10" height="15" rx="4" fill="#4e7fb5"/><rect x="34" y="25" width="10" height="15" rx="4" fill="#4e7fb5"/><path d="M39 40Q36 45 27 44" fill="none"/>',
    'takvim': '<rect x="6" y="9" width="36" height="34" rx="5" fill="#fffaf0"/><path d="M6 19H42V14Q42 9 37 9H11Q6 9 6 14Z" fill="#c8372d"/><path d="M15 4V12M33 4V12"/><path d="M14 27H19M29 27H34M14 35H19" stroke="#8d8193"/>',
    'tas': '<path d="M10 42V8H31L38 16V42Z" fill="#8fcbe8"/><path d="M17 17H26M17 25H31M17 33H31"/>',
    'skuter': '<path d="M31 8H38M34 8L30 34"/><path d="M12 36H29Q31 26 38 25" fill="none" stroke-width="5"/><circle cx="11" cy="38" r="6" fill="#fffaf0"/><circle cx="38" cy="38" r="6" fill="#fffaf0"/><path d="M20 36L14 26"/>',
    'selfie': '<rect x="5" y="13" width="38" height="28" rx="6" fill="#cfc2a4"/><path d="M16 13L19 7H29L32 13" fill="#cfc2a4"/><circle cx="24" cy="27" r="8" fill="#8fcbe8"/>',
    'zil': '<path d="M9 35Q14 31 14 21Q14 9 24 9Q34 9 34 21Q34 31 39 35Z" fill="#ffc31f"/><path d="M20 39Q24 43 28 39" fill="none"/><path d="M24 9V5"/>',
    'filtre': '<path d="M5 8H43L28 25V41L20 36V25Z" fill="#fffaf0"/>',
    'el': '<path d="M4 18L14 11L24 15L34 11L44 18L39 31L25 41L9 31Z" fill="#e7b98f"/><path d="M24 15L17 23Q21 28 27 22L38 32M29 35L24 30M24 38L20 34"/>',
    # KremBilesen'in ek işaretleri
    'kapat': '<path d="M11 11L37 37M37 11L11 37" stroke="#fffaf0" stroke-width="8"/>',
    'ok': '<path d="M18 9L33 24L18 39" stroke-width="6" fill="none"/>',
    'asagi': '<path d="M10 17L24 32L38 17Z" fill="#2b1d3a"/>',
    'yukari': '<path d="M10 32L24 17L38 32Z" fill="#23683d" stroke="#23683d"/>',
    'dusus': '<path d="M10 17L24 32L38 17Z" fill="#b92c22" stroke="#b92c22"/>',
    'menu': '<g fill="#2b1d3a" stroke="none"><circle cx="9" cy="24" r="4.500"/><circle cx="24" cy="24" r="4.500"/><circle cx="39" cy="24" r="4.500"/></g>',
    'arti': '<path d="M24 9V39M9 24H39" stroke-width="6"/>',
    'eksi': '<path d="M9 24H39" stroke-width="6"/>',
    'mutlu': '<circle cx="24" cy="24" r="19" fill="#8fcf9d"/><path d="M15 28Q24 38 33 28" fill="none"/><g fill="#2b1d3a" stroke-width="1"><circle cx="17" cy="19" r="2.500"/><circle cx="31" cy="19" r="2.500"/></g>',
    'notr': '<circle cx="24" cy="24" r="19" fill="#ffc31f"/><path d="M16 31H32" fill="none"/><g fill="#2b1d3a" stroke-width="1"><circle cx="17" cy="19" r="2.500"/><circle cx="31" cy="19" r="2.500"/></g>',
    'uzgun': '<circle cx="24" cy="24" r="19" fill="#ec7a6e"/><path d="M15 34Q24 25 33 34" fill="none"/><g fill="#2b1d3a" stroke-width="1"><circle cx="17" cy="19" r="2.500"/><circle cx="31" cy="19" r="2.500"/></g>',
    'dukkan': '<g transform="scale(.857)"><path d="M8 26V50H48V26" fill="#f3e3bf"/><path d="M14 34h12v10H14z" fill="#8fcbe8"/><path d="M32 33h10v17H32z" fill="#6b4a3a"/><path d="M9 8H47L53 24H3Z" fill="RENK"/><path d="M21.700 8L18.500 24H28V8Z M34.300 8L37.500 24H45.300L40.600 8Z" fill="#fffaf0"/><path d="M3 24Q3 31 8 31Q12.700 31 13 24Q13.500 31 18 31Q22.700 31 23 24Q23.500 31 28 31Q32.700 31 33 24Q33.500 31 38 31Q42.700 31 43 24Q43.500 31 48 31Q53 31 53 24Z" fill="RENK"/></g>',
}


def ciz(ic, renk, boy=128):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 48 48" fill="none" stroke="%s" stroke-width="3" '
           'stroke-linejoin="round" stroke-linecap="round">%s</svg>') % (boy, boy, INK, ic.replace('RENK', renk))
    return Image.open(BytesIO(subprocess.run(['rsvg-convert'], input=svg.encode(), capture_output=True, check=True).stdout)).convert('RGBA')


def yaz(im, ad):
    yol = os.path.join(HEDEF, ad + '.png')
    im.save(yol)
    if not os.path.exists(yol + '.meta'):
        m = open(os.path.join(HEDEF, 'ic_ayar.png.meta'), encoding='utf-8').read()
        m = re.sub(r'guid: \w+', 'guid: ' + uuid.uuid4().hex, m, count=1)
        open(yol + '.meta', 'w', encoding='utf-8', newline='\n').write(m)


for ad, ic in IK.items():
    if len(sys.argv) > 1 and ad not in sys.argv[1:]:
        continue
    yaz(ciz(ic, INK), 'k_' + ad)
    if 'RENK' in ic:
        a, b = ciz(ic, '#000'), ciz(ic, '#fff')
        fark = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).split()[0]
        im = Image.new('RGBA', a.size, (255, 255, 255, 0))
        im.putalpha(fark)
        yaz(im, 'k_' + ad + '_renk')
