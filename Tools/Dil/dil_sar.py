#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · dil sarıcı (u165)

Oyuncuya görünen Türkçe metinleri Dil.L("…") / Dil.F("… {0} …", x) ile sarar ve bütün kalıpları listeler.
Repo kökünden (Assets/KuryeTycoon):

    python3 Tools/Dil/dil_sar.py            # sarar (yerinde) ve Tools/Dil/kaliplar.txt'yi yazar
    python3 Tools/Dil/dil_sar.py --kuru     # hiçbir dosyayı değiştirmez, yalnız ne sarılacağını sayar
    python3 Tools/Dil/dil_eksik.py          # en.txt'de karşılığı olmayan kalıplar

Yeni kod yazarken metni doğrudan Dil.L / Dil.F ile yazmak yeterli; sarıcıyı tekrar çalıştırmak da güvenli (sarılı olanı atlar).

Neyi sarmaz (bağlama bakar): Debug.Log*, Telemetry, dosya / kaynak yolları, PlayerPrefs anahtarları, USS sınıfları, GameObject ve
malzeme adları, Find / Contains / StartsWith / Split gibi karşılaştırmalar, case etiketleri, const ve öznitelik ([Header(…)]) içindekiler,
== / != karşılaştırmaları, harf içermeyen ya da tanımlayıcıya benzeyen metinler. Satırda "// dil:yok" yorumu varsa o satıra dokunmaz. Geliştirici dosyaları (TestModu*, TopluTest*,
DebugReport, SimOlcum, Editor/, Atolye/ kurucu araçları) hiç dokunulmaz.
"""
import os, re, sys

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HARIC_DOSYA = re.compile(r'(TestModu|TopluTest|DebugReport|SimOlcum|Dil\.cs$|Data/Menus\.cs|World/Atolye|AtolyeAyari|DioramaAyari|AtmosferAyari|/Editor/|Atolye/Atolye(Kurucu|Uretici|Onbellek)|PerformansOlcumu|SesSentez)')

# Literalden hemen önce gelen metinde bunlar varsa sarılmaz (aynı satır, literalin solu)
HARIC_ONCE = re.compile(
    r'(Debug\.Log\w*\s*\(|SpriteFactory\.Create\(|\bDeco\(|MakeSystem\(|\bOlc\(|\bBul\(|Hazirla\(|Dondur\(|LogWarning\(|LogError\(|LogException\(|Telemetry\.\w+\(|new\s+GameObject\s*\(|\bFind\w*\s*\(|'
    r'Shader\.\w+\(|PropertyToID\(|Resources\.Load\w*(<[^>]*>)?\s*\(|PlayerPrefs\.\w+\(|ClassList\w*\(|AddToClassList\(|'
    r'RemoveFromClassList\(|EnableInClassList\(|ClassListContains\(|\.name\s*==\s*$|\.name\s*!=\s*$|\.name\s*=\s*$|CompareTag\(|'
    r'(Set|Get|Has)(Float|Color|Texture|Int|Vector|Matrix|Keyword|Property|Buffer)\w*\(|(Enable|Disable|IsKeyword)\w*Keyword\w*\(|'
    r'IndexOf\(|LastIndexOf\(|\.Replace\(|\.Split\(|Regex\.\w+\(|new\s+Regex\(|'
    r'\bcase\s+$|\bconst\s+string\b|Path\.\w+\(|File\.\w+\(|Directory\.\w+\(|OpenURL\(|ProfilerRecorder\.\w+\(|'
    r'nameof\(|Animator\.\w+\(|\.Play\(|CrossFade\(|LayerMask\.\w+\(|SystemInfo|GetComponent\w*<|Process\.Start\(|'
    r'\[\s*"$|\btypeof\(|Sprite\.Create\(|Texture2D\(|AudioClip\.Create\(|Klip\(|SetOverrideTag\(|Uzuv\(|Parcacik\(|Holder\(|TextAsset|\.text\s*==\s*$|\bthrow\s+new\s+\w+\($)'
)
# Literal öznitelik içindeyse: satırdaki son '[' ile literal arasında ']' yok ve '[' bir tanımlayıcıyla '(' başlıyor
OZNITELIK = re.compile(r'\[\s*[A-Z]\w*(\s*\(|\s*,)[^\]]*$')
# Literalden hemen sonra: switch ifadesi kolu
HARIC_SONRA = re.compile(r'^\s*(=>|:\s*$)')
# Karşılaştırma bağlamı: metin oyun içinde üretilen (sarılı) bir metinle karşılaştırılıyorsa o da sarılmalı ki iki taraf aynı dile çevrilsin.
# Yalnız belirgin doğal dil (Türkçe harf ya da boşluk) ve nesne / malzeme adı içermeyen satırlarda.
KARSILASTIRMA_ONCE = re.compile(r'(StartsWith\(|EndsWith\(|\.Contains\(|\.Equals\(|==\s*|!=\s*)$')
KARSILASTIRMA_SONRA = re.compile(r'^\s*(==|!=)')
NESNE_ADI = re.compile(r'\.name\b|material|Material|shader|Shader|\.tag\b|clip|Clip|prefab|Prefab|\bgo\.|transform|Transform')

TR_HARF = re.compile(r'[çğıöşüÇĞİÖŞÜâîû]')
HARF = re.compile(r'[A-Za-zçğıöşüÇĞİÖŞÜ]{2,}')
TANIMLAYICI = re.compile(r'^[A-Za-z0-9_./\\#:\-<>\[\]=]+$')


def ceviri_mi(metin):
    """Literalin metin kısımları oyuncuya görünen doğal dil mi?"""
    if not HARF.search(metin):
        return False
    if TR_HARF.search(metin):
        return True
    if ' ' in metin.strip():
        return True
    w = metin.strip()
    # Tek kelime: Büyük harfle başlayan, küçük harflerle devam eden kelime ("Kasa", "Kuryeler")
    if TANIMLAYICI.match(w):
        return bool(re.fullmatch(r"[A-ZÇĞİÖŞÜ][a-zçğıöşü]+[.!?:…]?", w))
    return True


def uss_siniflari():
    """Resources altındaki .uss / .tss dosyalarındaki ve koddaki AddToClassList("…") sınıf adları."""
    siniflar = set()
    for kok, _, dosyalar in os.walk(os.path.join(KOK, 'Resources')):
        for d in dosyalar:
            if d.endswith(('.uss', '.tss')):
                siniflar |= set(re.findall(r'\.([A-Za-z_][\w\-]*)', open(os.path.join(kok, d), encoding='utf-8').read()))
    for kok, _, dosyalar in os.walk(os.path.join(KOK, 'Scripts')):
        for d in dosyalar:
            if d.endswith('.cs'):
                siniflar |= set(re.findall(r'ClassList\w*\("([\w\-]+)"', open(os.path.join(kok, d), encoding='utf-8').read()))
    return siniflar


USS = None


def sinif_listesi_mi(metin):
    """u165: "kucuk soluk", "genis tel-dg-kucuk" gibi USS sınıf listeleri çevrilmez."""
    global USS
    if USS is None:
        USS = uss_siniflari()
    t = metin.split()
    return bool(t) and all(x in USS for x in t)


def tek_kelime_birim(parcalar):
    """u165: $"{n} teslimat" gibi: delik(ler) + boşlukla ayrılmış tek küçük harfli Türkçe kelime (dosya adı / anahtar değil)."""
    metinler = [p[1] for p in parcalar if p[0] == 'metin']
    if not any(p[0] == 'delik' for p in parcalar):
        return False
    kelimeler = [m.strip() for m in metinler if m.strip()]
    if len(kelimeler) != 1:
        return False
    w = kelimeler[0]
    if not re.fullmatch(r'[a-zçğıöşü]{3,}[.!?:…]?', w):
        return False
    # kelime bir deliğe bitişikse (ör. "kutu{x}", "{a}px") anahtar / birim kısaltmasıdır
    for i, p in enumerate(parcalar):
        if p[0] == 'metin' and p[1].strip() == w:
            if (i > 0 and not p[1].startswith(' ')) or (i + 1 < len(parcalar) and not p[1].endswith(' ')):
                return False
    return True


class Lexer:
    """C# kaynak metninde string literallerini bulur (yorumları ve char literallerini atlar)."""

    def __init__(self, s):
        self.s = s

    def literaller(self, bas=0, son=None):
        s = self.s
        son = len(s) if son is None else son
        i = bas
        while i < son:
            c = s[i]
            if c == '/' and i + 1 < son and s[i + 1] == '/':
                j = s.find('\n', i)
                i = son if j < 0 else j
                continue
            if c == '/' and i + 1 < son and s[i + 1] == '*':
                j = s.find('*/', i + 2)
                i = son if j < 0 else j + 2
                continue
            if c == "'":
                j = i + 1
                while j < son and s[j] != "'":
                    j += 2 if s[j] == '\\' else 1
                i = j + 1
                continue
            if c == '"' or (c in '$@' and i + 1 < son and s[i + 1] in '"$@'):
                j = i
                on = ''
                while s[j] in '$@':
                    on += s[j]
                    j += 1
                if s[j] != '"':
                    i += 1
                    continue
                k = self.literal_sonu(j, '$' in on, '@' in on)
                yield (i, k, on)
                i = k
                continue
            i += 1

    def literal_sonu(self, j, interp, verbatim):
        """j: açılış tırnağı. Döner: kapanıştan sonraki indeks."""
        s = self.s
        i = j + 1
        while i < len(s):
            c = s[i]
            if verbatim:
                if c == '"':
                    if i + 1 < len(s) and s[i + 1] == '"':
                        i += 2
                        continue
                    return i + 1
            else:
                if c == '\\':
                    i += 2
                    continue
                if c == '"':
                    return i + 1
            if interp and c == '{':
                if i + 1 < len(s) and s[i + 1] == '{':
                    i += 2
                    continue
                i = self.delik_sonu(i) + 1
                continue
            i += 1
        raise ValueError('kapanmayan literal @%d' % j)

    def delik_sonu(self, i):
        """i: '{'. Döner: eşleşen '}' indeksi (iç içe parantez, string ve char literallerini atlar)."""
        s = self.s
        derin = 0
        k = i
        while k < len(s):
            c = s[k]
            if c in '{([':
                derin += 1
            elif c in '})]':
                derin -= 1
                if derin == 0:
                    return k
            elif c == "'":
                k += 1
                while s[k] != "'":
                    k += 2 if s[k] == '\\' else 1
            elif c == '"' or (c in '$@' and s[k + 1] in '"$@'):
                j = k
                on = ''
                while s[j] in '$@':
                    on += s[j]
                    j += 1
                if s[j] == '"':
                    k = self.literal_sonu(j, '$' in on, '@' in on)
                    continue
            k += 1
        raise ValueError('kapanmayan delik @%d' % i)


def parcala_interp(govde_kaynak):
    """$"…" gövdesini (tırnaksız kaynak metni) parçalara ayırır: [('metin', kaynak), ('delik', ifade, hizalama, bicim)]"""
    lx = Lexer(govde_kaynak)
    parcalar = []
    i = 0
    buf = ''
    s = govde_kaynak
    while i < len(s):
        c = s[i]
        if c == '\\':
            buf += s[i:i + 2]
            i += 2
            continue
        if c == '{':
            if i + 1 < len(s) and s[i + 1] == '{':
                buf += '{{'
                i += 2
                continue
            k = lx.delik_sonu(i)
            ic = s[i + 1:k]
            ifade, hiza, bicim = delik_bol(ic)
            if buf:
                parcalar.append(('metin', buf))
                buf = ''
            parcalar.append(('delik', ifade, hiza, bicim))
            i = k + 1
            continue
        if c == '}' and i + 1 < len(s) and s[i + 1] == '}':
            buf += '}}'
            i += 2
            continue
        buf += c
        i += 1
    if buf:
        parcalar.append(('metin', buf))
    return parcalar


def delik_bol(ic):
    """'ifade,hiza:bicim' → (ifade, hiza, bicim); yalnız üst düzey , ve : sayılır (? : üçlüsü parantez içinde olmalı)."""
    derin = 0
    i = 0
    virgul = iki = -1
    lx = Lexer(ic)
    while i < len(ic):
        c = ic[i]
        if c in '([{<':
            derin += 1 if c != '<' else 0
        elif c in ')]}':
            derin -= 1
        elif c == '"' or c == "'" or (c in '$@' and i + 1 < len(ic) and ic[i + 1] in '"$@'):
            if c == "'":
                j = i + 1
                while ic[j] != "'":
                    j += 2 if ic[j] == '\\' else 1
                i = j + 1
                continue
            j = i
            on = ''
            while ic[j] in '$@':
                on += ic[j]
                j += 1
            i = lx.literal_sonu(j, '$' in on, '@' in on)
            continue
        elif derin == 0 and c == '?' :
            # üçlü ya da ?. / ?? : üst düzeyde ':' artık biçim ayırıcı olmayabilir; C# zaten parantez ister
            pass
        elif derin == 0 and c == ',' and virgul < 0 and iki < 0:
            virgul = i
        elif derin == 0 and c == ':' and iki < 0:
            # "::" (global::) değil
            if not (i + 1 < len(ic) and ic[i + 1] == ':') and not (i > 0 and ic[i - 1] == ':'):
                iki = i
        i += 1
    son = len(ic)
    bicim = ''
    if iki >= 0:
        bicim = ic[iki:]
        son = iki
    hiza = ''
    if virgul >= 0 and virgul < son:
        hiza = ic[virgul:son]
        son = virgul
    return ic[:son], hiza, bicim


def degisken_mi_cikti(s, bas):
    """Literalden önceki satır parçası (bağlam)."""
    satir_bas = s.rfind('\n', 0, bas) + 1
    return s[satir_bas:bas]


class Sarici:
    def __init__(self, yol):
        self.yol = yol
        self.kaliplar = []
        self.sayac = 0

    def isle(self, s):
        """Kaynağı döner; içteki literaller de (deliklerin içi) işlenir."""
        lx = Lexer(s)
        cikti = []
        son = 0
        for (b, k, on) in lx.literaller():
            cikti.append(s[son:b])
            cikti.append(self.literal(s, b, k, on))
            son = k
        cikti.append(s[son:])
        return ''.join(cikti)

    def literal(self, s, b, k, on):
        kaynak = s[b:k]
        if '@' in on:
            return kaynak  # verbatim: dokunma
        once = degisken_mi_cikti(s, b)
        sonra = s[k:k + 40]
        satir_son = s.find('\n', k)
        if 'dil:yok' in s[b:satir_son if satir_son > 0 else len(s)] or 'dil:yok' in once:
            return kaynak  # satırda "dil:yok" işareti: dokunma
        # Zaten sarılı
        if re.search(r'Dil\.(L|F)\(\s*$', once):
            if '$' not in on and sinif_listesi_mi(kaynak[len(on) + 1:-1]):
                return kaynak
            if '$' not in on:
                self.kaliplar.append(kaynak[len(on) + 1:-1])   # zaten sarılı: listeye yine girer
                return kaynak
            return self.interp_ic(kaynak)
        govde = kaynak[len(on) + 1:-1]
        if govde.startswith('§') and '$' not in on:
            self.kaliplar.append(govde)   # u165: anahtar sözcük listesi (Dil.Sozcukler) sarılmaz ama tabloda olmalı
            return kaynak
        interp = '$' in on
        if interp:
            parcalar = parcala_interp(govde)
            metin = ''.join(p[1] for p in parcalar if p[0] == 'metin')
        else:
            metin = govde
        haric = bool(HARIC_ONCE.search(once)) or bool(OZNITELIK.search(once)) or bool(HARIC_SONRA.match(sonra)) \
            or re.match(r'^\s*(\[|#)', once) is not None
        if not haric and (KARSILASTIRMA_ONCE.search(once) or KARSILASTIRMA_SONRA.match(sonra)):
            satir = once + s[k:s.find('\n', k) if s.find('\n', k) > 0 else len(s)]
            haric = NESNE_ADI.search(satir) is not None or not (TR_HARF.search(metin) or ' ' in metin.strip())
        if not haric and interp and not ceviri_mi(metin.replace('\\n', ' ')) and tek_kelime_birim(parcalar):
            pass   # "{n} teslimat", "gider {x}": deliğin yanında boşlukla duran tek küçük harfli kelime de metindir
        elif haric or not ceviri_mi(metin.replace('\\n', ' ')) or (not interp and sinif_listesi_mi(metin)):
            return self.interp_ic(kaynak) if interp else kaynak
        self.sayac += 1
        if not interp:
            self.kaliplar.append(govde)
            return 'Dil.L(%s)' % kaynak
        delikler = [p for p in parcalar if p[0] == 'delik']
        if not delikler:
            self.kaliplar.append(govde)
            return 'Dil.L("%s")' % govde
        kalip = ''
        argumanlar = []
        n = 0
        for p in parcalar:
            if p[0] == 'metin':
                kalip += p[1]
            else:
                ifade, hiza, bicim = p[1], p[2], p[3]
                kalip += '{%d%s%s}' % (n, hiza, bicim)
                argumanlar.append(self.isle(ifade).strip())
                n += 1
        self.kaliplar.append(kalip)
        return 'Dil.F("%s", %s)' % (kalip, ', '.join(argumanlar))

    def interp_ic(self, kaynak):
        """Sarılmayan $"…" içindeki deliklerde de oyuncu metni olabilir (ör. {(a ? "Açık" : "Kapalı")})."""
        if not kaynak.startswith('$'):
            return kaynak
        on = re.match(r'[$@]+', kaynak).group(0)
        if '@' in on:
            return kaynak
        govde = kaynak[len(on) + 1:-1]
        parcalar = parcala_interp(govde)
        yeni = ''
        for p in parcalar:
            if p[0] == 'metin':
                yeni += p[1]
            else:
                yeni += '{' + self.isle(p[1]) + p[2] + p[3] + '}'
        return on + '"' + yeni + '"'


def coz_csharp(s):
    """C# literal gövdesindeki kaçışları çözer (tabloda çalışma anı değeri anahtar)."""
    out = ''
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            n = s[i + 1]
            if n == 'u':
                out += chr(int(s[i + 2:i + 6], 16))
                i += 6
                continue
            out += {'n': '\n', 't': '\t', 'r': '\r', '0': '\0', '\\': '\\', '"': '"', "'": "'"}.get(n, n)
            i += 2
            continue
        out += c
        i += 1
    return out


def tablo_kacis(s):
    return s.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n').replace('\r', '\\r')


def main():
    kuru = '--kuru' in sys.argv
    tum = []
    toplam = 0
    for kok, _, dosyalar in os.walk(os.path.join(KOK, 'Scripts')):
        for d in sorted(dosyalar):
            if not d.endswith('.cs'):
                continue
            yol = os.path.join(kok, d)
            goreli = os.path.relpath(yol, KOK).replace('\\', '/')
            if HARIC_DOSYA.search('/' + goreli):
                continue
            s = open(yol, encoding='utf-8-sig').read()
            sr = Sarici(goreli)
            yeni = sr.isle(s)
            # u165: yanlışlıkla sarılmış USS sınıf listelerini aç
            yeni = re.sub(r'Dil\.L\(("([^"\\]*)")\)', lambda m: m.group(1) if sinif_listesi_mi(m.group(2)) else m.group(0), yeni)
            toplam += sr.sayac
            for k in sr.kaliplar:
                tum.append((goreli, coz_csharp(k)))
            if not kuru and yeni != s:
                bom = open(yol, 'rb').read(3) == b'\xef\xbb\xbf'
                with open(yol, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='') as f:
                    f.write(yeni)
    goruldu = set()
    satirlar = []
    for g, k in tum:
        if k in goruldu:
            continue
        goruldu.add(k)
        satirlar.append('%s\t%s' % (g, tablo_kacis(k)))
    if not kuru:
        with open(os.path.join(KOK, 'Tools', 'Dil', 'kaliplar.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('# dosya<TAB>kalıp (dil_sar.py yazar; elle düzenleme)\n')
            f.write('\n'.join(satirlar) + '\n')
    print('sarılan literal: %d · benzersiz kalıp: %d' % (toplam, len(satirlar)))


if __name__ == '__main__':
    main()
