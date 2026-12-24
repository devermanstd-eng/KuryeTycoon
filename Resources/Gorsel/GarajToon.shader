// Kurye Tycoon — "Garaj toon": ana menü garajının (Tools/Blender/ana_menu_garaj.py > toon_birlestir, AYAR_TOON) gerçek zamanlı hali.
// Yeni şehir (u326–) bu görünümle çizilir; Blender'daki küçük doğa örneği (YeniSehirOnizleme/doga_kucuk.png) hedef görüntüdür.
//  • Işık DÖRT sert kademe: koyu gölge / ara / orta / aydınlık. Sonuç = boya rengi × kademe rengi (Blender'daki gibi; ışığın
//    şiddeti renge doğrudan girmez, yalnız hangi kademede olduğunu belirler). Gölge kademeleri siyah değil hafif mor.
//  • Kademe ölçüsü (0-1): güneş (N·L × gölge) ve ortam ışığı (gök SH × ekran ortam gölgesi) karışımı. Blender'da eşikler resmin
//    ışık dağılımının yüzdelikleriyle (20 / 42 / 66) bulunur; burada sabit eşikler (_Esik1-3), aynı payları verecek şekilde ayarlı.
//  • Aydınlık kademe güneşin rengini hafifçe alır (toon_isik_renk 0.2: sıcak ikindi güneşi).
//  • Boya rengi doygunluğu artırılır (toon_doygunluk 1.42); açık ve nötr yüzeylerde gölge tonu nötre çekilir (toon_beyaz_notr 0.6).
//  • Yapısal desen (Blender'daki _dg_desen'in aynısı): dünya uzayında geniş lekeler, keskin sınırlı iki ton + ikinci ton lekeleri
//    + istenirse benekler (çakıl, çiçek). Yumuşak gürültü yok: toon'da korunan desen bu.
//  • En koyu renk siyah değil koyu mor-gri (toon_taban): s = s + (1 − s) × taban.
//  • Ek ışıklar (sokak lambası, far) kendi renginde sert bir kademe ekler. Işıma (_EmissionColor) her zaman eklenir.
//  • Rüzgârda salınım AnimeToon ile aynı (_Salinim; ağaçlarda 1). Gölge, derinlik ve normal geçişleri de aynı kaymayı yapar.
//  • Ağaç taçları: modeldeki özel normaller (taç merkezinden dışarı) aynen kullanılır; taç tek hacim gibi ışık alır.
// Unity'de derlenmeden yazıldı (u326): ilk açılışta Console'a bakılmalı.
//  • u358 (C2-a, zemin): _Doseme (kaldırım plağı, küp taş, büyük plak), _Agrega (asfalt tanesi), _Su (toon su), _DesenGoreli ve
//    _OrguGoreli (tonlar tabanın çarpanı: birleşik "_Kose_" malzemede taban köşe renginden), _DesenNesne (desen nesne metresinde).
//    Hepsi 0 iken eski davranış. Unity'de derlenmeden yazıldı.
Shader "KuryeTycoon/GarajToon"
{
    Properties
    {
        [MainColor] _BaseColor("Renk", Color) = (1, 1, 1, 1)
        [MainTexture] _BaseMap("Doku", 2D) = "white" {}
        [HDR] _EmissionColor("Işıma", Color) = (0, 0, 0, 1)

        [Header(Kademeler garaj AYAR_TOON)]
        _Golge("Koyu gölge", Color) = (0.36, 0.33, 0.44, 1)
        _Ara("Ara", Color) = (0.56, 0.53, 0.62, 1)
        _Orta("Orta", Color) = (0.80, 0.78, 0.82, 1)
        _Acik("Aydınlık", Color) = (1.08, 1.05, 1.02, 1)
        _Taban("En koyu (taban)", Color) = (0.040, 0.034, 0.050, 1)
        _Esik1("Eşik: koyu | ara", Range(0, 1)) = 0.04
        _Esik2("Eşik: ara | orta", Range(0, 1)) = 0.056
        _Esik3("Eşik: orta | aydınlık", Range(0, 1)) = 0.084
        _Gecis("Kademe sınırı yumuşaklığı", Range(0.001, 0.1)) = 0.008
        _GunesPay("Güneşin payı", Range(0, 1)) = 0.78
        _OrtamPay("Ortamın payı", Range(0, 2)) = 0.6
        _IsikRenk("Aydınlıkta güneş rengi payı", Range(0, 1)) = 0.2
        _Doygunluk("Boya doygunluğu", Range(0, 2.5)) = 1.42
        _BeyazNotr("Açık nötr yüzeyde gölgeyi nötre çek", Range(0, 1)) = 0.6

        [Header(Yapisal desen)]
        _Desen("Desen", Range(0, 1)) = 0
        _DesenB("İkinci ton", Color) = (1, 1, 1, 1)
        _DesenC("Üçüncü ton (lekeler)", Color) = (1, 1, 1, 1)
        _DesenOlcek("Leke ölçeği (1/m)", Float) = 0.1
        _DesenEsik("Leke eşiği", Range(0, 1)) = 0.5
        _DesenKes("Leke sınırı genişliği", Range(0.001, 0.2)) = 0.03
        _Benek("Benek", Range(0, 1)) = 0
        _BenekRenk("Benek rengi", Color) = (0.5, 0.45, 0.4, 1)
        _BenekOlcek("Benek ölçeği (1/m)", Float) = 8
        _BenekEsik("Benek eşiği", Range(0, 1)) = 0.7
        _DesenGoreli("Desen tonları tabana göre çarpan (0 mutlak renk, 1 çarpan)", Float) = 0
        _DesenNesne("Desen nesne uzayında (0 dünya, 1 nesne metresi)", Float) = 0

        [Header(Orgu tugla arduvaz tas)]
        _Orgu("Örgü (0 yok, 1 tuğla, 2 arduvaz / kiremit sırası, 3 taş blok)", Float) = 0
        _OrguBoyut("Örgü birimi (m: en, boy)", Vector) = (0.215, 0.075, 0, 0)
        _OrguHarc("Harç / derz rengi", Color) = (0.85, 0.81, 0.75, 1)
        _OrguRenk2("İkinci tuğla / taş tonu", Color) = (1, 1, 1, 1)
        _OrguOlcek("Mesh biriminin metresi", Float) = 1
        _OrguGoreli("Harç ve ikinci ton tabana göre çarpan (0 mutlak, 1 çarpan)", Float) = 0
        _OrguHarcMutlak("u364: _OrguGoreli 1 iken de harç mutlak renk", Float) = 0

        [Header(Zemin doseme asfalt su u358)]
        _Doseme("Döşeme yatay yüzde (0 yok, 1 kare plak, 2 küp taş, 3 büyük taş plak)", Float) = 0
        _DosemeBoyut("Döşeme birimi (m: en, boy, derz, w ton çeşitliliği)", Vector) = (0.7, 0.7, 0.012, 0.06)
        _DosemeDerz("Derz koyuluğu (taban × bu)", Range(0, 1)) = 0.55
        _Agrega("Asfalt agregası", Range(0, 1)) = 0
        _AgregaRenk("Agrega açık tane rengi", Color) = (0.42, 0.41, 0.40, 1)
        _AgregaOlcek("Agrega ölçeği (1/m)", Float) = 30
        _Su("Su (0 yok, 1 toon su)", Float) = 0
        _SuAcik("Su açık bant", Color) = (0.37, 0.50, 0.47, 1)
        _SuKoyu("Su koyu bant", Color) = (0.25, 0.35, 0.34, 1)
        _SuParilti("Su parıltısı", Color) = (0.73, 0.80, 0.77, 1)
        _SuOlcek("Dalga ölçeği (1/m)", Float) = 0.8
        _SuHiz("Akış hızı (m/sn)", Float) = 0.25
        _SuYon("Akış yönü (nesne x, z)", Vector) = (1, 0.35, 0, 0)

        [Header(Pastel uyumu Atolye binalari)]
        [Toggle] _KoseRenk("Renk köşede (sRGB)", Float) = 0
        _KoseGuc("Köşe renginin gücü", Range(0, 1)) = 1
        [Toggle] _Kilitli("Kilitli semt", Float) = 0
        _KarRenk("Kar rengi", Color) = (0.93, 0.95, 1, 1)
        _KarKarisim("Kar karışımı", Range(0, 1)) = 0

        _Kir("Araç kiri (AracKiri.cs)", Range(0, 1)) = 0

        [HideInInspector] _IsikGoster("Kademe ölçüsünü göster (ayar aracı)", Float) = 0

        [Header(Ruzgar)]
        _Salinim("Rüzgârda salınım (ağaç)", Range(0, 1)) = 0

        // URP/Lit uyumu (oyun kodu bu adları kullanıyor)
        [HideInInspector] _Smoothness("Smoothness", Range(0, 1)) = 0.1
        [HideInInspector] _Metallic("Metallic", Range(0, 1)) = 0
        [HideInInspector] _Surface("__surface", Float) = 0
        [HideInInspector] _Blend("__blend", Float) = 0
        [HideInInspector] _SrcBlend("__src", Float) = 1
        [HideInInspector] _DstBlend("__dst", Float) = 0
        [HideInInspector] _SrcBlendAlpha("__srcA", Float) = 1
        [HideInInspector] _DstBlendAlpha("__dstA", Float) = 0
        [HideInInspector] _ZWrite("__zw", Float) = 1
        [HideInInspector] _Cull("__cull", Float) = 2
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

    CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST;
        half4 _BaseColor;
        half4 _EmissionColor;
        half4 _Golge, _Ara, _Orta, _Acik, _Taban;
        half _Esik1, _Esik2, _Esik3, _Gecis;
        half _GunesPay, _OrtamPay, _IsikRenk, _Doygunluk, _BeyazNotr;
        half _Desen;
        half4 _DesenB, _DesenC;
        float _DesenOlcek;
        half _DesenEsik, _DesenKes;
        half _Benek;
        half4 _BenekRenk;
        float _BenekOlcek;
        half _BenekEsik;
        half _Salinim;
        half _IsikGoster;
        half _KoseRenk, _KoseGuc, _Kilitli, _KarKarisim;
        half _Orgu;
        float4 _OrguBoyut;
        half4 _OrguHarc, _OrguRenk2;
        float _OrguOlcek;
        half _OrguGoreli;
        half _OrguHarcMutlak;
        half _DesenGoreli, _DesenNesne;
        half _Doseme;
        float4 _DosemeBoyut;
        half _DosemeDerz;
        half _Agrega;
        half4 _AgregaRenk;
        float _AgregaOlcek;
        half _Su;
        half4 _SuAcik, _SuKoyu, _SuParilti;
        float _SuOlcek, _SuHiz;
        float4 _SuYon;
        half4 _KarRenk;
        half _Smoothness;
        half _Metallic;
        half _Surface;
        half _Kir;
    CBUFFER_END

    #include "HedefKir.hlsl"

    float _KuryeSalinim;
    float4 _KuryeRuzgarYon;
    // B1 (GarajStil.cs): oyunda kademe sınırları ekranın ışık dağılımından (Blender gibi yüzdelik) bulunur ve global verilir.
    // w > 0.5 ise malzemedeki _Esik1-3 yerine bunlar kullanılır. _GT_IsikGoster: ölçüm çizimi (bütün GarajToon'lar gri ölçü yazar).
    float4 _GT_Esik;
    float _GT_IsikGoster;
    // u364 (C4-3): gece kararması (0 gündüz, 1 tam gece). Kademeler yüzdelikten bulunduğu için gece de yüzeylerin üçte biri "aydınlık"
    // kademede kalıyor, binalar beyazımsı görünüyordu. GarajStil yalnız yeni şehirde yazar; yazılmazsa 0 (eski davranış).
    float _GT_Gece;
    float4 _HH_Gece;          // hedef şehirde gecenin çarpanı (HedefHava.cs), a: 1 geçerli

    // AnimeToon.shader > AT_Salinim ile aynı (yukarı dünya −Z; eski şehrin düzeni). Yeni şehir Y-yukarı olursa iki yerde birlikte değişmeli.
    float3 GT_Salinim(float3 pw)
    {
        float guc = _Salinim * _KuryeSalinim;
        float3 kok = TransformObjectToWorld(float3(0.0, 0.0, 0.0));
        float h = saturate((kok.z - pw.z) * 2.0);
        float faz = dot(kok.xy, float2(1.7, 2.3));
        float t = _Time.y;
        float dalga = sin(t * 1.3 + faz) * 0.65 + sin(t * 2.9 + faz * 1.9) * 0.35;
        pw.xy += _KuryeRuzgarYon.xy * (guc * h * h * (dalga * 0.6 + 0.4));
        return pw;
    }

    TEXTURE2D(_BaseMap);
    SAMPLER(sampler_BaseMap);

    float GT_Hash(float3 p)
    {
        p = frac(p * 0.3183099 + 0.1);
        p *= 17.0;
        return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
    }

    float GT_Gurultu(float3 x)
    {
        float3 i = floor(x);
        float3 f = frac(x);
        f = f * f * (3.0 - 2.0 * f);
        return lerp(lerp(lerp(GT_Hash(i + float3(0, 0, 0)), GT_Hash(i + float3(1, 0, 0)), f.x),
                         lerp(GT_Hash(i + float3(0, 1, 0)), GT_Hash(i + float3(1, 1, 0)), f.x), f.y),
                    lerp(lerp(GT_Hash(i + float3(0, 0, 1)), GT_Hash(i + float3(1, 0, 1)), f.x),
                         lerp(GT_Hash(i + float3(0, 1, 1)), GT_Hash(i + float3(1, 1, 1)), f.x), f.y), f.z);
    }

    // Blender Noise Texture (Detail 3, Roughness 0.55) yaklaşığı: dört oktav, 0-1
    float GT_Fbm(float3 x)
    {
        float t = 0.0, a = 1.0, top = 0.0;
        [unroll] for (int k = 0; k < 4; k++)
        {
            t += GT_Gurultu(x) * a;
            top += a;
            a *= 0.55;
            x = x * 2.0 + 17.3;
        }
        return t / top;
    }

    // Yapısal desen: _dg_desen ile aynı kurgu (A/B geniş leke, C ikinci leke, benek)
    // u358: _DesenGoreli = 1 ise B, C ve benek rengi tabanın çarpanıdır (birleşik "_Kose_" malzemede taban köşe renginden gelir:
    // her yüzey kendi tonunda lekelenir). pw: dünya ya da nesne metresi (frag seçer, _DesenNesne).
    half3 GT_Desen(half3 a, float3 pw)
    {
        if (_Desen < 0.001) return a;
        half3 dB = _DesenGoreli > 0.5h ? a * _DesenB.rgb : _DesenB.rgb;
        half3 dC = _DesenGoreli > 0.5h ? a * _DesenC.rgb : _DesenC.rgb;
        half3 dK = _DesenGoreli > 0.5h ? a * _BenekRenk.rgb : _BenekRenk.rgb;
        float g1 = GT_Fbm(pw * _DesenOlcek);
        half3 r = lerp(a, dB, smoothstep(_DesenEsik - _DesenKes, _DesenEsik + _DesenKes, g1));
        float g2 = GT_Fbm(pw * _DesenOlcek * 2.7 + 31.7);
        r = lerp(r, dC, smoothstep(0.60, 0.62, g2));
        if (_Benek > 0.001)
        {
            float g3 = GT_Gurultu(pw * _BenekOlcek + 5.1);
            r = lerp(r, dK, smoothstep(_BenekEsik, _BenekEsik + 0.02, g3) * _Benek);
        }
        return lerp(a, r, _Desen);
    }

    float GT_Karma2(float2 p)
    {
        p = frac(p * float2(123.34, 456.21));
        p += dot(p, p + 45.32);
        return frac(p.x * p.y);
    }

    // Örgü (B: nesne uzayı metre; yukarı nesnenin +Y'si): yatay koordinat u = x + z (her duvar yüzünde yatay), v = y.
    // 1 tuğla: yarım kaydırmalı sıra, iki ton + harç; 2 arduvaz / kiremit: daha büyük birim, alt kenarda koyu gölge çizgisi;
    // 3 taş blok: büyük, kaydırmalı, ince derz. Yatay yüzeyde (çatı değilse) örgü yok. Ekranda birim birkaç pikselden küçülünce
    // (uzak kamera) örgü ortalama renge söner: titreşmez.
    half3 GT_Orgu(half3 a, float3 po, float3 no)
    {
        if (_Orgu < 0.5) return a;
        float3 p = po * _OrguOlcek;
        float u = p.x + p.z, v = p.y;
        if (_Orgu > 1.5 && _Orgu < 2.5)
        {
            // çatı: eğimli yüzeyde sıra yönü yüzeyin eğim doğrultusu (yaklaşık: yükseklik + yatay mesafe)
            float3 n = normalize(no);
            float2 yat = normalize(n.xz + 1e-4);
            v = p.y / max(0.2, length(n.xz));
            u = dot(p.xz, float2(-yat.y, yat.x));
        }
        // u365: yeni şehir tuğla grubunda (harç mutlak) yalnız dikey duvar: dik çatılar da bu gruba düşünce tuğla örgüsü alıyordu
        else if (abs(normalize(no).y) > (_OrguHarcMutlak > 0.5h ? 0.3 : 0.7)) return a;
        float2 b = max(_OrguBoyut.xy, 0.01);
        float sira = floor(v / b.y);
        float uu = u / b.x + (fmod(abs(sira), 2.0) > 0.5 ? 0.5 : 0.0);
        float2 h = float2(frac(uu), frac(v / b.y));
        float tas = floor(uu);
        // u358: _OrguGoreli = 1 ise harç ve ikinci ton tabanın çarpanı (birleşik malzemede taban köşe rengi: granit bordür koyu kalır)
        half3 oR2 = _OrguGoreli > 0.5h ? a * _OrguRenk2.rgb : _OrguRenk2.rgb;
        half3 oH = _OrguGoreli > 0.5h && _OrguHarcMutlak < 0.5h ? a * _OrguHarc.rgb : _OrguHarc.rgb;
        half3 tasRenk = lerp(a, oR2, step(0.55, GT_Karma2(float2(tas, sira))) * 0.85);
        float harcK = _Orgu > 2.5 ? 0.035 : (_Orgu > 1.5 ? 0.06 : 0.09);   // derz payı (birimin oranı)
        float harc = max(step(1.0 - harcK * b.y / b.x * 2.2, h.x), step(1.0 - harcK * 1.6, h.y));
        half3 r = lerp(tasRenk, oH, harc);
        if (_Orgu > 1.5 && _Orgu < 2.5) r = lerp(r, r * 0.72h, step(h.y, 0.12));   // arduvaz alt kenar gölgesi
        // ekranda birim boyu (piksel): küçükse ortalama renge sön
        float pik = b.y / max(fwidth(v), 1e-5);
        half orta = 1.0h - saturate((pik - 2.5) / 3.0);
        half3 ort = lerp(lerp(a, oR2, 0.45h), oH, harcK * 2.0h);
        return lerp(r, ort, orta);
    }

    // ---- u358 (C2-a) zemin: döşeme, asfalt agregası, toon su. Hepsi nesne uzayı metre (pm = konum × _OrguOlcek), yatay düzlem
    // nesnenin x-z'si (yukarı +Y; GT_Orgu ile aynı). Özellik 0 iken hiçbir şey yapmaz. Yönlü erken dönüşler yalnız malzeme
    // sabitine bağlı (tek biçimli); yüze bağlı seçim çarpanla yapılır (fwidth dallanmada kalmasın).

    // Döşeme (yalnız yukarı bakan yüz): 1 kare plak (Londra kaldırımı: sıra kaymasız beton plak), 2 küp taş (küçük dikdörtgen,
    // yarım kaydırmalı sıralar, ara sıra koyu taş), 3 büyük taş plak (her sıra rastgele kaymalı). Derz ekranda ~1 piksel
    // kenarlı; derz 1 pikselden incelince payı kadar ortalamaya, birim birkaç piksele inince ortalama renge söner.
    half3 GT_Doseme(half3 a, float3 pm, float3 no)
    {
        if (_Doseme < 0.5) return a;
        float2 p = pm.xz;
        float2 fw = max(fwidth(p), 1e-5);
        float mpp = max(fw.x, fw.y);                                       // pikselin metresi
        float2 b = max(_DosemeBoyut.xy, 0.02);
        float dz = clamp(_DosemeBoyut.z, 0.001, min(b.x, b.y) * 0.4) * 0.5; // derzin yarısı (m)
        float sira = floor(p.y / b.y);
        float kay = 0.0;
        if (_Doseme > 2.5) kay = GT_Karma2(float2(sira, 17.3));
        else if (_Doseme > 1.5) kay = fmod(abs(sira), 2.0) > 0.5 ? 0.5 : 0.0;
        float uu = p.x / b.x + kay;
        float birim = floor(uu);
        float2 f = float2(frac(uu), frac(p.y / b.y));
        float2 kenar = min(f, 1.0 - f) * b;                                // en yakın derze uzaklık (m)
        float2 d2 = saturate((dz - kenar) / fw + 0.5);
        float derz = max(d2.x, d2.y);
        float pay = saturate(1.0 - (1.0 - 2.0 * dz / b.x) * (1.0 - 2.0 * dz / b.y));   // derzin alan payı
        derz = lerp(pay, derz, saturate(2.0 * dz / mpp - 0.5));
        // birimin tonu: hafif açık / koyu (karma); küp taşta ara sıra belirgin koyu taş
        float hk = GT_Karma2(float2(birim, sira) + _Doseme * 7.31);
        half ton = (half)(1.0 + (hk - 0.5) * 2.0 * _DosemeBoyut.w);
        if (_Doseme > 1.5 && _Doseme < 2.5) ton *= GT_Karma2(float2(sira, birim) + 3.7) > 0.86 ? 0.84h : 1.0h;
        half3 r = lerp(a * ton, a * _DosemeDerz, (half)derz);
        half orta = 1.0h - (half)saturate((min(b.x, b.y) / mpp - 2.5) / 3.0);
        half3 ort = a * lerp(1.0h, _DosemeDerz, (half)pay);
        r = lerp(r, ort, orta);
        half ust = (half)step(0.7, normalize(no).y);
        return lerp(a, r, ust);
    }

    // Asfalt agregası: ince açık taneler + biraz koyu tane (menü asfaltı: ince ölçekte parlak agrega). Tane birkaç pikselden
    // küçülünce ortalama tona söner (titreşmez).
    half3 GT_Agrega(half3 a, float3 pm)
    {
        if (_Agrega < 0.001) return a;
        float olc = max(_AgregaOlcek, 1e-3);
        float3 q = pm * olc;
        float mpp = max(length(fwidth(pm)), 1e-5);
        float pik = 1.0 / (olc * mpp);                                     // tanenin piksel boyu
        half acik = (half)step(0.72, GT_Gurultu(q + 3.7));
        half koyu = (half)step(0.74, GT_Gurultu(q * 1.7 + 11.3));
        half3 r = lerp(a, _AgregaRenk.rgb, acik * _Agrega);
        r = lerp(r, a * 0.72h, koyu * _Agrega * 0.7h);
        half3 ort = lerp(lerp(a, _AgregaRenk.rgb, 0.05h * _Agrega), a * 0.72h, 0.04h * _Agrega);
        return lerp(ort, r, (half)saturate((pik - 1.5) / 2.5));
    }

    // Toon su: akış boyunca uzun, enine dar dalga bantları (keskin sınırlı üç ton: taban, _SuAcik, _SuKoyu), akışla kayan seyrek
    // ince parıltılar (_SuParilti). Saydamlık yok. Uzakta bantlar ortalamaya, parıltılar sıfıra söner.
    half3 GT_Su(half3 a, float3 pm)
    {
        if (_Su < 0.5) return a;
        float2 d = normalize(_SuYon.xy + float2(1e-4, 0.0));
        float olc = max(_SuOlcek, 1e-3);
        float2 q = float2(dot(pm.xz, d), dot(pm.xz, float2(-d.y, d.x))) * olc;
        float t = _Time.y * _SuHiz * olc;
        float mpp = max(length(fwidth(pm.xz)) * olc, 1e-5);               // pikselin dalga birimi
        float k = clamp(mpp * 1.5, 0.006, 0.05);
        float g = GT_Fbm(float3(q.x * 0.45 - t, q.y * 2.2, t * 0.12));
        half3 r = lerp(a, _SuAcik.rgb, (half)smoothstep(0.58 - k, 0.58 + k, g));
        r = lerp(r, _SuKoyu.rgb, (half)(1.0 - smoothstep(0.40 - k, 0.40 + k, g)));
        half3 ort = a * 0.6h + _SuAcik.rgb * 0.2h + _SuKoyu.rgb * 0.2h;
        r = lerp(ort, r, (half)saturate((1.0 / (2.2 * mpp) - 3.0) / 3.0));
        float gp = GT_Gurultu(float3(q.x * 1.3 - t * 1.6, q.y * 7.0, t * 0.6));
        half par = (half)(step(0.80, gp) * saturate((1.0 / (7.0 * mpp) - 1.0) / 2.0));
        return lerp(r, _SuParilti.rgb, par);
    }
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "UniversalMaterialType" = "Unlit" }
        LOD 300

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            Blend [_SrcBlend] [_DstBlend], [_SrcBlendAlpha] [_DstBlendAlpha]
            ZWrite [_ZWrite]
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _FORWARD_PLUS _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                half4 color : COLOR;
                float4 uv2 : TEXCOORD2;      // kurye aracı (AracKiri.cs): ön dingil, arka dingil, ön cam alt, üst; başka mesh'te yok (0)
                float4 uv3 : TEXCOORD3;      // boy, parça türü (1 cam, 2 far, 3 stop)
                float4 uv4 : TEXCOORD4;      // araçtaki konum (m), normalin x'i
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float2 uv : TEXCOORD2;
                float fogCoord : TEXCOORD3;
                half4 color : TEXCOORD4;
                float3 positionOS : TEXCOORD5;
                float3 normalOS : TEXCOORD6;
                float4 aracYer : TEXCOORD7;
                nointerpolation float4 arac : TEXCOORD8;
                nointerpolation float2 aracB : TEXCOORD9;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 pw = GT_Salinim(TransformObjectToWorld(v.positionOS.xyz));
                o.positionWS = pw;
                o.positionCS = TransformWorldToHClip(pw);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.fogCoord = ComputeFogFactor(o.positionCS.z);
                o.color = v.color;
                o.positionOS = v.positionOS.xyz;
                o.normalOS = v.normalOS;
                o.aracYer = v.uv4;
                o.arac = v.uv2;
                o.aracB = v.uv3.xy;
                return o;
            }

            half GT_Parlaklik(half3 c) { return dot(c, half3(0.2126h, 0.7152h, 0.0722h)); }

            // kademe ağırlığı: l eşiği geçtikçe 0 -> 1 (Blender'daki smoothstep, yarı genişlik _Gecis)
            half GT_Adim(half l, half e)
            {
                half x = saturate((l - (e - _Gecis)) / (2.0h * _Gecis));
                return x * x * (3.0h - 2.0h * x);
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                half3 a = tex.rgb * _BaseColor.rgb * i.color.rgb;
                half alfa = tex.a * _BaseColor.a;
                // Pastel.shader ile aynı: birleşik bina malzemesinde renk köşede (sRGB), kilitli semt soluk, kar karışımı
                #if !defined(UNITY_COLORSPACE_GAMMA)
                if (_KoseRenk > 0.5h) a = tex.rgb * _BaseColor.rgb * lerp(half3(1.0h, 1.0h, 1.0h), SRGBToLinear(i.color.rgb), _KoseGuc);
                #endif
                if (_Kilitli > 0.5h)
                {
                    half kg = dot(a, half3(0.3h, 0.59h, 0.11h));
                    a = lerp(a, kg.xxx, 0.5h) * 0.84h;
                }
                a = lerp(a, _KarRenk.rgb, _KarKarisim);
                float3 pm = i.positionOS * _OrguOlcek;                    // u358: nesne uzayı metre (zemin desenleri)
                a = GT_Desen(a, _DesenNesne > 0.5h ? pm : i.positionWS);
                a = GT_Agrega(a, pm);
                a = GT_Doseme(a, pm, i.normalOS);
                a = GT_Su(a, pm);
                a = GT_Orgu(a, i.positionOS, i.normalOS);

                // doygunluk (toon_doygunluk)
                half gri = (a.r + a.g + a.b) / 3.0h;
                a = saturate(gri + (a - gri) * _Doygunluk);
                if (_Kir > 0.01h && i.aracB.x > 0.1)      // araç kiri: aracın kendi koordinatında (boy 0: mesh işlenmemiş)
                {
                    float3 kq = i.aracYer.xyz;
                    float kmpp = max(length(ddx(kq)), length(ddy(kq))) * 0.7;
                    a = (half3)SRGBToLinear(KR_Boya(LinearToSRGB((float3)a), kq, i.aracYer.w, (float)_Kir, kmpp, (int)(i.aracB.y + 0.5),
                                                    i.arac.x, i.arac.y, i.aracB.x, i.arac.z, i.arac.w));
                }
                gri = (a.r + a.g + a.b) / 3.0h;

                float3 N = normalize(i.normalWS);
                float2 ekranUV = GetNormalizedScreenSpaceUV(i.positionCS);

                // kademe ölçüsü: güneş + ortam (ikisi de ekran ortam gölgesiyle; Blender'da AO ışık çizimini karartır)
                half aoD = 1.0h, aoI = 1.0h;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor ao = GetScreenSpaceAmbientOcclusion(ekranUV);
                    aoD = ao.directAmbientOcclusion;
                    aoI = ao.indirectAmbientOcclusion;
                #endif
                float4 golgeKoord = TransformWorldToShadowCoord(i.positionWS);
                Light gunes = GetMainLight(golgeKoord);
                half gunesL = saturate(dot(N, gunes.direction)) * gunes.shadowAttenuation * gunes.distanceAttenuation;
                half ortamL = saturate(GT_Parlaklik(max(SampleSH(N), 0.0h))) * aoI;
                // u329: ortam ayrı payla (Blender'da gölgedeki yüzeyler gökten ve sekmeden ışık alır: yukarı bakan açık, aşağı / içeri
                // bakan koyu); ortam üç renkli (gök / ufuk / yer) olunca gölgede de kademe çeşitliliği oluşur
                half l = gunesL * _GunesPay * aoD + ortamL * _OrtamPay;

                // ayar aracı (Editor/YeniSehirA0.cs): kademe ölçüsünü gri olarak yaz; eşikler Blender gibi yüzdeliklerden bulunur
                if (_IsikGoster > 0.5h || _GT_IsikGoster > 0.5) return half4(l, l, l, 1.0h);
                half3 esik = _GT_Esik.w > 0.5 ? (half3)_GT_Esik.xyz : half3(_Esik1, _Esik2, _Esik3);
                // u332: gölgedeki geniş düz yüzeyler (zemin, cephe) aynı ışığı alır; yüzdelikler bu yığına çakışınca hepsi en koyu
                // kademeye düşüyordu (Blender'da sekme ışığı onları dağıtıyor). Yığın "ara" kademede kalsın: koyu sınırı ara sınırının
                // en çok %70'i, sınırlar arası en az 0.015. Koyu kademe yalnız köşe, alt ve içeride kalan yerlerde.
                esik.x = min(esik.x, esik.y * 0.7h);
                esik.y = max(esik.y, esik.x + 0.015h);
                esik.z = max(esik.z, esik.y + 0.015h);

                // dört kademe
                half w1 = GT_Adim(l, esik.x);
                half w2 = min(w1, GT_Adim(l, esik.y));
                half w3 = min(w2, GT_Adim(l, esik.z));
                half3 acik = _Acik.rgb;
                if (_IsikRenk > 0.001h)
                {
                    half3 gr = gunes.color / max(GT_Parlaklik(gunes.color), 1e-3h);
                    acik *= 1.0h + _IsikRenk * (clamp(gr, 0.75h, 1.25h) - 1.0h);
                }
                // açık ve nötr yüzeylerde (beyaz, krem, gri) gölge kademelerinin mor tonu nötre çekilir
                half la = GT_Parlaklik(a);
                half dy = max(a.r, max(a.g, a.b)) - min(a.r, min(a.g, a.b));
                half mw = saturate((la - 0.5h) / 0.3h) * (1.0h - saturate((dy - 0.08h) / 0.17h)) * _BeyazNotr;
                half3 golge = lerp(_Golge.rgb, (half3)dot(_Golge.rgb, 1.0h / 3.0h), mw);
                half3 ara = lerp(_Ara.rgb, (half3)dot(_Ara.rgb, 1.0h / 3.0h), mw);
                half3 orta = lerp(_Orta.rgb, (half3)dot(_Orta.rgb, 1.0h / 3.0h), mw);
                half3 s = a * (golge * (1.0h - w1) + ara * (w1 - w2) + orta * (w2 - w3) + acik * w3);
                s = saturate(s);
                // u364: gece kararması (ek ışıklar ve ışıma etkilenmez): ay ışığı serinliği
                s *= lerp(half3(1.0h, 1.0h, 1.0h), _HH_Gece.w > 0.5 ? (half3)_HH_Gece.rgb : half3(0.30h, 0.34h, 0.50h), (half)saturate(_GT_Gece));

                // ek ışıklar: kendi renginde sert bir kademe
                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0;
                    inputData.positionWS = i.positionWS;
                    inputData.normalizedScreenSpaceUV = ekranUV;
                    uint ekSay = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(ekSay)
                        Light ek = GetAdditionalLight(lightIndex, i.positionWS, half4(1, 1, 1, 1));
                        half e = saturate(dot(N, ek.direction)) * ek.distanceAttenuation * ek.shadowAttenuation;
                        s += a * ek.color * (_HH_Gece.w > 0.5 ? smoothstep(0.0h, 1.9h, e) * 1.9h : GT_Adim(e, 0.12h));     // hedef şehirde yumuşak
                    LIGHT_LOOP_END
                #endif

                s = s + (1.0h - s) * _Taban.rgb;
                half3 isima = _EmissionColor.rgb;
                if (_HH_Gece.w > 0.5)      // hedef şehir: ışık beyaza patlamasın, rengi sıcak kalsın
                {
                    half im = max(isima.r, max(isima.g, isima.b));
                    if (im > 0.01h) { half3 ir = isima / im; isima = ir * ir * min(im, 1.05h); }
                }
                s += isima;
                s = MixFog(s, i.fogCoord);
                return half4(s, alfa);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertG
            #pragma fragment fragG
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VG { float4 positionCS : SV_POSITION; };

            VG vertG(A v)
            {
                VG o;
                UNITY_SETUP_INSTANCE_ID(v);
                float3 pw = GT_Salinim(TransformObjectToWorld(v.positionOS.xyz));
                float3 nw = TransformObjectToWorldNormal(v.normalOS);
                #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                    float3 ld = normalize(_LightPosition - pw);
                #else
                    float3 ld = _LightDirection;
                #endif
                float4 cs = TransformWorldToHClip(ApplyShadowBias(pw, nw, ld));
                #if UNITY_REVERSED_Z
                    cs.z = min(cs.z, UNITY_NEAR_CLIP_VALUE);
                #else
                    cs.z = max(cs.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                o.positionCS = cs;
                return o;
            }

            half4 fragG(VG i) : SV_Target { return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertD
            #pragma fragment fragD
            #pragma multi_compile_instancing

            struct A { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VD { float4 positionCS : SV_POSITION; };

            VD vertD(A v)
            {
                VD o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(GT_Salinim(TransformObjectToWorld(v.positionOS.xyz)));
                return o;
            }

            half fragD(VD i) : SV_Target { return i.positionCS.z; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            ZWrite On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertN
            #pragma fragment fragN
            #pragma multi_compile_instancing
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VN { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; };

            VN vertN(A v)
            {
                VN o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(GT_Salinim(TransformObjectToWorld(v.positionOS.xyz)));
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                return o;
            }

            half4 fragN(VN i) : SV_Target
            {
                float3 n = normalize(i.normalWS);
                #if defined(_GBUFFER_NORMALS_OCT)
                    float2 oct = PackNormalOctQuadEncode(n);
                    float2 r = saturate(oct * 0.5 + 0.5);
                    return half4(PackFloat2To888(r), 0.0);
                #else
                    return half4(n, 0.0);
                #endif
            }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Unlit"
}
