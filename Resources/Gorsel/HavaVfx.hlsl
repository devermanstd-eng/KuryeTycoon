// Hava efektlerinin bütün hareketi ve boyası (HavaVfx.shader, HavaBulut.shader, HavaGolge.shader; C#: Scripts/World/HavaVfx.cs).
// Taneler (damla, kar, dolu, yaprak...) tek mesh'te yüzlerce kopyadır (HavaModelleri.Cogalt); burada kameranın baktığı yerin çevresinde
// sarılan bir kutuya dağıtılır: kopyanın yeri dünyada sabittir, kamera kayınca taneler onunla birlikte kaymaz. Her çizim kopyası
// (instance) bir derinlik katmanıdır: kutu boyu 2'nin katı, katmanlar yakınlık değiştikçe yumuşakça devreye girer.
// Dünya: 1 birim = 14 m, yukarı −Z. Renk hesabı sRGB'de (HedefToon gibi), en sonda doğrusala çevrilir.
// Kural: örtük int -> float dönüşümü, (float3) dönüşümü ve _m03 yazımı yok; aynı dosya önizlemede GLSL olarak da derlenir.
#ifndef KURYE_HAVA_VFX
#define KURYE_HAVA_VFX

#define HV_YAGMUR 0
#define HV_DAMLA 1
#define HV_TAC 2
#define HV_HALKA 3
#define HV_SACAK 4
#define HV_KAR 5
#define HV_DOLU 7
#define HV_YAPRAK 8
#define HV_RUZGAR 9
#define HV_KUSAK 11
#define HV_SIMSEK 12
#define HV_SICAK 13

float4 _HV_Odak;      // xyz: bakılan yer (z: zemin), w: görüş yarıçapı
float4 _HV_Kay;       // xy: rüzgârla alınan yol, z: hava zamanı (sn), w: yağmurun düşüş zamanı
float4 _HV_Ruzgar;    // xy: rüzgâr hızı (kare/sn), z: gücü 0-1
float4 _HV_Bak;       // xy: 1 birim yükseklikte kameraya doğru kayma, z: kamera yüksekliği
float4 _HV_Alan;      // yükseklik haritaları: x0, y0, 1/en, 1/boy
float4 _HV_Isik;      // x: gece 0-1, y: şimşek parlaması 0-1
float4 _HV_SimsekYer; // xyz: çakmanın yeri, w: gücü

struct HvKose
{
    float3 os;
    float3 n;
    float4 renk;
    float4 u0;
    float4 u1;
    float3 k1;
    float3 k2;
    float3 k3;
    float4 m0;        // kopya matrisinin satırları
    float4 m1;
    float4 m2;
};

struct HvCikis
{
    float3 ws;
    float3 n;
    float4 renk;      // rgb sRGB, a saydamlık
    float2 ek;        // x: 1 = tonlanır (hacimli tane), y: 1 = ışık gibi eklenir
};

// ---------------------------------------------------------------- yardımcılar

float HV_K(float2 p)
{
    float3 q = frac(float3(p.x, p.y, p.x) * 0.1031);
    q += dot(q, float3(q.y, q.z, q.x) + 33.33);
    return frac((q.x + q.y) * q.z);
}

float HV_N(float2 p)
{
    float2 i = floor(p);
    float2 f = p - i;
    f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(HV_K(i), HV_K(i + float2(1.0, 0.0)), f.x), lerp(HV_K(i + float2(0.0, 1.0)), HV_K(i + float2(1.0, 1.0)), f.x), f.y);
}

float3 HV_Dogrusal(float3 c)
{
    c = max(c, float3(0.0, 0.0, 0.0));
    return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

float2 HV_AlanUV(float2 xy) { return (xy - _HV_Alan.xy) * _HV_Alan.zw; }

// Arazinin dünyadaki z'si
float HV_Zemin(float2 xy) { return -HV_ORNEK_ZEMIN(HV_AlanUV(xy)); }

// Arazinin ya da çatının dünyadaki z'si
float HV_Yer(float2 xy)
{
    float2 uv = HV_AlanUV(xy);
    return -max(HV_ORNEK_ZEMIN(uv), HV_ORNEK_CATI(uv));
}

// Kopyanın kutudaki yeri: odak çevresinde sarılır, dünyada sabit kalır
float2 HV_Sar(float2 r, float kutu, float2 kay, float yukseklik)
{
    float2 c = _HV_Odak.xy + _HV_Bak.xy * yukseklik;
    return c + (frac(r + (kay - c) / kutu) - 0.5) * kutu;
}

// Kutunun kenarında sönme
float HV_Kenar(float2 xy, float kutu, float yukseklik)
{
    float2 d = abs(xy - _HV_Odak.xy - _HV_Bak.xy * yukseklik) / kutu;
    return 1.0 - smoothstep(0.40, 0.49, max(d.x, d.y));
}

float3 HV_Dik(float3 a, float3 b)
{
    float3 c = cross(a, b);
    return c / max(length(c), 1e-5);
}

float3 HV_Don(float3 p, float3 eksen, float aci)
{
    float s = sin(aci);
    float c = cos(aci);
    return p * c + cross(eksen, p) * s + eksen * dot(eksen, p) * (1.0 - c);
}

HvCikis HV_Yok()
{
    HvCikis o;
    o.ws = float3(0.0, 0.0, 1e5);      // bütün köşeler aynı yerde: üçgen kapanır
    o.n = float3(0.0, 0.0, -1.0);
    o.renk = float4(0.0, 0.0, 0.0, 0.0);
    o.ek = float2(0.0, 0.0);
    return o;
}

// ---------------------------------------------------------------- tanelerin yeri

HvCikis HV_TaneKose(HvKose g)
{
    int tur = int(_Tur + 0.5);
    float T = _HV_Kay.z;
    HvCikis o = HV_Yok();

    // ---- dünyadaki tek nesneler
    if (tur == HV_KUSAK)
    {
        o.ws = float3(dot(g.m0, float4(g.os, 1.0)), dot(g.m1, float4(g.os, 1.0)), dot(g.m2, float4(g.os, 1.0)));
        float dip = smoothstep(0.02, 0.30, sin(g.u1.z * 3.14159));
        o.renk = float4(g.renk.rgb, g.renk.a * dip * _Saydam);
        return o;
    }
    if (tur == HV_SIMSEK)
    {
        float3 p = float3(dot(g.m0, float4(g.os, 1.0)), dot(g.m1, float4(g.os, 1.0)), dot(g.m2, float4(g.os, 1.0)));
        float parlak = _Cakma.y;
        bool yildiz = g.renk.b > 0.5;
        if (yildiz)
        {
            float3 merkez = float3(g.m0.w, g.m1.w, g.m2.w);
            p = merkez + (p - merkez) * parlak * 1.3;
        }
        else
        {
            float3 yon = normalize(float3(dot(g.m0.xyz, g.n), dot(g.m1.xyz, g.n), dot(g.m2.xyz, g.n)));
            float3 yan = HV_Dik(yon, HV_Bakis(p));
            float dal = g.renk.g;                                    // 0 ana, 0.5 dal, 1 ince dal
            float en = abs(g.u1.w) * abs(g.m2.z);
            float px = HV_Piksel(p);
            bool parilti = g.renk.r < 0.25;
            en = max(en, px * (parilti ? 5.0 : (g.renk.r < 0.75 ? 1.7 : 0.9)) * (1.0 - 0.45 * dal) * step(1e-5, en));
            en = min(en, px * (parilti ? 34.0 : (g.renk.r < 0.75 ? 7.0 : 3.8)));       // sokakta duvar gibi kalınlaşmasın
            en *= lerp(0.40, 1.0, parlak) * saturate(1.0 - dal * (1.0 - parlak) * _Cakma.z);
            p += yan * en * sign(g.u1.w);
        }
        o.ws = p;
        bool pr = g.renk.r < 0.25;
        float3 c = pr ? float3(0.52, 0.44, 1.0) : (g.renk.r < 0.75 ? float3(0.74, 0.68, 1.0) : float3(1.0, 1.0, 1.0));
        float a = pr ? (yildiz ? 0.55 * (1.0 - g.u1.w) + 0.10 : 0.30 * (1.0 - abs(g.u0.x))) * (0.35 + 0.65 * parlak) : 1.0;
        // parıltı şeridinin ortası dolu, kenarı saydam olsun diye kenar köşelerinde pay düşer
        if (pr && !yildiz) a = 0.20 * (0.35 + 0.65 * parlak);
        o.renk = float4(c, a * saturate(max(parlak, _Cakma.w) * 1.6));
        o.ek = float2(0.0, pr ? 1.0 : 0.0);
        o.n = float3(g.u0.x, g.u1.z - _Cakma.x, pr && !yildiz ? 1.0 : 0.0);         // x, z: parıltı kesitte yumuşak söner; y > 0: öncü daha inmedi
        return o;
    }

    // ---- sarılan katmanlar: m0.w = kutu boyu, m1.w = katmanın ağırlığı, m2.w = kopya no
    float kutu = g.m0.w;
    float agirlik = g.m1.w;
    float kopya = g.m2.w;
    if (g.u1.y > _Miktar * agirlik) return o;                        // sıra payı: katman seyrelerek söner, saydamlaşmaz
    float4 r = frac(g.u0 + kopya * float4(0.3719, 0.7131, 0.1373, 0.5591));
    float s = sqrt(kutu * 0.125);
    float tavan = min(kutu * 0.75, 11.0);

    if (tur == HV_YAGMUR || tur == HV_DAMLA)
    {
        float hiz = _Hiz * s * (0.85 + 0.3 * r.z);
        float f = frac(r.w + _HV_Kay.w * hiz / tavan);
        float h = tavan * (1.03 - 1.06 * f);
        float2 xy = HV_Sar(r.xy, kutu, _HV_Kay.xy * _Yatik * (0.9 + 0.2 * r.z), tavan * 0.5);
        float3 yon = normalize(float3(_HV_Ruzgar.xy * _Yatik, hiz));
        float3 p = float3(xy, _HV_Odak.z - h);
        float px = HV_Piksel(p);
        float3 bak = HV_Bakis(p);
        float a = HV_Kenar(xy, kutu, tavan * 0.5) * smoothstep(0.0, 0.10, f);
        if (tur == HV_YAGMUR)
        {
            float boy = min(kutu * _Boy * (0.65 + 0.7 * r.z), px * 120.0);
            float en = clamp(kutu * 0.0010, px * _PikselAz, px * _PikselCok) * (0.75 + 0.5 * r.x);
            p += HV_Dik(yon, bak) * g.os.x * en - yon * g.os.y * boy;
            float3 kc = lerp(_Renk2.rgb, _Renk.rgb, g.renk.r);
            o.renk = float4(kc, g.renk.a * lerp(_Renk2.a, _Renk.a, g.renk.r) * a * _Saydam);
        }
        else
        {
            float boy = clamp(kutu * _Boy * (0.7 + 0.6 * r.x), px * _PikselAz, px * _PikselCok);
            float3 x = HV_Dik(yon, bak);
            float3 y = cross(yon, x);
            p += (x * g.os.x + y * g.os.z - yon * (g.os.y - 1.0) * 1.15) * boy;
            o.n = normalize(x * g.n.x + y * g.n.z - yon * g.n.y);
            o.renk = float4(_Renk.rgb, _Renk.a * a * _Saydam);
            o.ek.x = 1.0;
        }
        o.ws = p;
        return o;
    }

    if (tur == HV_TAC || tur == HV_HALKA)
    {
        float sure = 0.42 + 0.30 * r.z;
        float dev = T / sure + r.w * 7.0;
        float no = floor(dev);
        float t = dev - no;
        float2 xy = HV_Sar(frac(r.xy + no * float2(0.6180, 0.7549)), kutu, float2(0.0, 0.0), 0.0);
        float z = HV_Yer(xy);
        float3 p = float3(xy, z);
        float px = HV_Piksel(p);
        float boy = clamp(kutu * _Boy, px * _PikselAz, px * _PikselCok) * (0.65 + 0.7 * r.z);
        float a = HV_Kenar(xy, kutu, 0.0);
        if (tur == HV_TAC)
        {
            float f = t * 3.0;                                        // dört kare arası
            float3 q = f < 1.0 ? lerp(g.os, g.k1, f) : (f < 2.0 ? lerp(g.k1, g.k2, f - 1.0) : lerp(g.k2, g.k3, f - 2.0));
            float kucul = 1.0 - smoothstep(0.80, 1.0, t);
            p += float3(q.x, q.y, q.z * kucul) * boy;
            p.z -= 0.004;
            o.renk = float4(lerp(_Renk2.rgb, _Renk.rgb, g.renk.r), lerp(_Renk2.a, _Renk.a, g.renk.r) * a * kucul * _Saydam);
        }
        else
        {
            // eğik çatıda halka gömülür: yalnız düz yerde
            float e = boy;
            float fark = max(abs(HV_Yer(xy + float2(e, 0.0)) - z), abs(HV_Yer(xy + float2(0.0, e)) - z));
            if (fark > 0.02) return o;
            float cap = 0.25 + 1.25 * sqrt(t);
            float kal = 0.20 * (1.0 - t) * g.u1.w;
            p.xy += g.os.xy * (cap + g.u1.z * kal) * boy;
            p.z -= 0.006;
            o.renk = float4(lerp(_Renk2.rgb, _Renk.rgb, g.renk.r), _Renk.a * a * (1.0 - t * t) * _Saydam);
        }
        o.ws = p;
        return o;
    }

    if (tur == HV_SACAK)
    {
        // çatı kenarını yükseklik haritasında arar: yüksekten alçağa ilk büyük düşüş saçaktır; damla hep aynı yerden iner
        float dev = T / 9.0 + r.z;
        float no = floor(dev);
        float2 bas = HV_Sar(frac(r.xy + no * float2(0.6180, 0.7549)), kutu, float2(0.0, 0.0), 0.0);
        float aci = 6.2831853 * frac(r.w * 7.13 + no * 0.37);
        float2 adim = float2(cos(aci), sin(aci)) * 0.07;
        float onceki = HV_Yer(bas);
        float ust = 0.0;
        float alt = 0.0;
        float2 yer = bas;
        for (int i = 1; i < 11; i++)
        {
            float2 q = bas + adim * float(i);
            float z = HV_Yer(q);
            if (ust == 0.0 && z - onceki > 0.12) { ust = onceki; alt = z; yer = q; }
            onceki = z;
        }
        if (ust == 0.0) return o;
        float c = T * (0.75 + 0.5 * r.y) + r.w * 5.0;
        float t = c - floor(c);
        float sus = 0.45;                                            // saçakta büyüyen damla
        float dus = max(0.0, t - sus) * 2.4;
        float z = ust + 0.012 + dus * dus * 1.6;
        if (z > alt || dev - no > 0.93) return o;
        float3 p = float3(yer, z);
        float px = HV_Piksel(p);
        float boy = clamp(kutu * _Boy, px * _PikselAz, px * _PikselCok) * smoothstep(0.0, sus, t) * (0.8 + 0.4 * r.y);
        float3 bak = HV_Bakis(p);
        float3 yon = float3(0.0, 0.0, 1.0);
        float3 x = HV_Dik(yon, bak);
        float3 y = cross(yon, x);
        o.ws = p + (x * g.os.x + y * g.os.z - yon * (g.os.y - 1.0) * (1.0 + dus * 1.6)) * boy;
        o.n = normalize(x * g.n.x + y * g.n.z - yon * g.n.y);
        o.renk = float4(_Renk.rgb, _Renk.a * HV_Kenar(yer, kutu, 0.0) * _Saydam);
        o.ek.x = 1.0;
        return o;
    }

    if (tur == HV_KAR)
    {
        float hiz = _Hiz * s * (0.7 + 0.6 * r.z);
        float f = frac(r.w + T * hiz / tavan);
        float h = tavan * (1.02 - 1.04 * f);
        float2 xy = HV_Sar(r.xy, kutu, _HV_Kay.xy * _Yatik * (0.8 + 0.4 * r.z), tavan * 0.5);
        float faz = r.x * 40.0 + r.y * 23.0;
        xy += float2(sin(T * (0.7 + r.z) + faz), cos(T * (0.6 + 0.8 * r.y) + faz * 1.7)) * kutu * 0.014;
        float3 p = float3(xy, _HV_Odak.z - h);
        float px = HV_Piksel(p);
        float3 bak = HV_Bakis(p);
        float3 x = HV_Dik(float3(0.0, 0.0, 1.0), bak);
        float3 y = cross(bak, x);
        float iri = frac(r.z * 5.7 + r.w * 3.1);
        float boy = clamp(kutu * _Boy * (0.55 + 0.9 * iri * iri), px * _PikselAz * (0.75 + 0.5 * iri), px * _PikselCok * (0.55 + 0.45 * iri));
        // düzlemde döner, bir eksende yalpalar (yassı görünüp açılır)
        float don = T * (r.z - 0.5) * 1.8 + faz;
        float2 q = float2(g.os.x * cos(don) - g.os.y * sin(don), g.os.x * sin(don) + g.os.y * cos(don));
        float yalpa = _Yalpa * sin(T * (0.9 + r.x) + faz * 0.7);
        q.y *= cos(yalpa);
        o.ws = p + (x * q.x + y * q.y + bak * q.y * sin(yalpa)) * boy;
        o.renk = float4(g.renk.rgb, HV_Kenar(xy, kutu, tavan * 0.5) * smoothstep(0.0, 0.08, f) * _Saydam);
        return o;
    }

    if (tur == HV_DOLU)
    {
        float sure = 0.95 + 0.35 * r.z;
        float dev = T / sure + r.w * 5.0;
        float no = floor(dev);
        float t = dev - no;
        float2 xy = HV_Sar(frac(r.xy + no * float2(0.6180, 0.7549)), kutu, float2(0.0, 0.0), 0.0);
        float a = HV_Kenar(xy, kutu, 0.0);
        float z = HV_Yer(xy);
        float px = HV_Piksel(float3(xy, z));
        float boy = clamp(kutu * _Boy, px * _PikselAz, px * _PikselCok) * (0.7 + 0.6 * r.y);
        float h = 0.0;
        float yol = 0.0;
        if (t < 0.40)
        {
            h = (1.0 - t / 0.40) * tavan * 0.8;                       // iniş
            xy -= _HV_Ruzgar.xy * 0.06 * h;
        }
        else if (t < 0.68) { float u = (t - 0.40) / 0.28; h = 4.0 * u * (1.0 - u) * boy * 11.0; yol = u; }
        else if (t < 0.86) { float u = (t - 0.68) / 0.18; h = 4.0 * u * (1.0 - u) * boy * 3.6; yol = 1.0 + u * 0.45; }
        else yol = 1.45 + (t - 0.86);
        float aci = 6.2831853 * frac(r.x * 9.7 + no * 0.618);
        xy += float2(cos(aci), sin(aci)) * yol * boy * 5.0;
        float3 eksen = normalize(float3(sin(aci), -cos(aci), 0.35));
        float don = t * 22.0 + r.x * 6.0;
        float kucul = 1.0 - smoothstep(0.93, 1.0, t);
        float3 nr = HV_Don(g.n, eksen, don);
        float3 q = HV_Don(g.os, eksen, don);
        if (t < 0.40) q.z *= 1.7;                                     // düşerken uzar
        o.ws = float3(xy, z - h - boy * 0.8) + q * boy * kucul;
        o.n = nr;
        o.renk = float4(_Renk.rgb, a * _Saydam);
        o.ek.x = 1.0;
        return o;
    }

    if (tur == HV_YAPRAK)
    {
        float kat = min(kutu * 0.42, 3.2);
        float sure = (5.0 + 4.0 * r.z) * s;
        float dev = T * _Hiz / sure + r.w * 11.0;
        float no = floor(dev);
        float f = dev - no;
        float2 xy = HV_Sar(frac(r.xy + no * float2(0.6180, 0.7549)), kutu, _HV_Kay.xy * _Yatik * (0.75 + 0.5 * r.z), kat * 0.5);
        float faz = r.x * 31.0 + r.y * 17.0;
        float sal = T * (1.1 + r.z) + faz;
        xy += float2(sin(sal), cos(sal * 0.83)) * kutu * 0.022;
        // inerken esintiyle yeniden yükselir
        float h = kat * (1.0 - f) + kat * 0.16 * sin(sal * 1.3) * (1.0 + _HV_Ruzgar.z * 1.5);
        float zemin = HV_Zemin(xy);
        float3 p = float3(xy, zemin - max(h, 0.02));
        float px = HV_Piksel(p);
        float boy = clamp(kutu * _Boy, px * _PikselAz, px * _PikselCok) * (0.7 + 0.6 * r.y);
        float3 e1 = normalize(float3(sin(faz), cos(faz), 0.6));
        float3 e2 = float3(0.0, 0.0, 1.0);
        float3 q = HV_Don(g.os, e1, sin(sal * 1.1) * 1.1 + 0.5);
        q = HV_Don(q, e2, sal * 0.9 + faz);
        float3 nr = HV_Don(HV_Don(g.n, e1, sin(sal * 1.1) * 1.1 + 0.5), e2, sal * 0.9 + faz);
        o.ws = p + q * boy;
        o.n = nr;
        o.renk = float4(g.renk.rgb, HV_Kenar(xy, kutu, kat * 0.5) * smoothstep(0.0, 0.08, f) * (1.0 - smoothstep(0.93, 1.0, f)) * _Saydam);
        o.ek.x = 0.5;                                                 // yarı ton: gölgede hafif koyu
        return o;
    }

    if (tur == HV_RUZGAR)
    {
        float dev = T * _Hiz * (0.8 + 0.4 * r.z) + r.w * 9.0;
        float no = floor(dev);
        float t = dev - no;
        float2 xy = HV_Sar(frac(r.xy + no * float2(0.6180, 0.7549)), kutu, _HV_Kay.xy * 0.7, 0.0);
        float hizi = max(length(_HV_Ruzgar.xy), 1e-4);
        float3 a = float3(_HV_Ruzgar.xy / hizi, 0.0);
        float3 b = float3(0.0, 0.0, -1.0);
        float boy = kutu * _Boy * (0.7 + 0.6 * r.y);
        float h = (0.25 + 1.6 * r.z) * s + 0.25;
        float3 p = float3(xy, HV_Zemin(xy) - h) + a * (g.os.x - 0.5) * boy + b * g.os.y * boy;
        float px = HV_Piksel(p);
        float u = g.u1.z;
        float bas = t * 1.75;                                         // çizginin önü ilerler, kuyruğu toplanır
        float gor = saturate((bas - u) / 0.10) * saturate((u - bas + 0.75) / 0.55);
        float en = clamp(boy * 0.006, px * _PikselAz, px * _PikselCok) * gor * (0.35 + 0.65 * sin(3.14159 * saturate(u * 0.9 + 0.08)));
        // pikselden ince uç noktalı görünür: inceltmek yerine soldur
        float ince = saturate(en / (px * 0.55));
        en = max(en, px * 0.55);
        o.ws = p + (a * g.n.x + b * g.n.y) * g.u1.w * en;
        o.renk = float4(_Renk.rgb, _Renk.a * ince * HV_Kenar(xy, kutu, 0.0) * _Saydam);
        return o;
    }

    if (tur == HV_SICAK)
    {
        float dev = T * _Hiz * (0.7 + 0.6 * r.z) + r.w * 9.0;
        float no = floor(dev);
        float t = dev - no;
        float2 xy = HV_Sar(frac(r.xy + no * float2(0.6180, 0.7549)), kutu, float2(0.0, 0.0), 0.0);
        float z = HV_Yer(xy);
        float boy = kutu * _Boy * (0.7 + 0.6 * r.y);
        float3 p = float3(xy, z - 0.02 - (g.os.y + t * 0.9) * boy);
        float3 bak = HV_Bakis(p);
        float3 x = HV_Dik(float3(0.0, 0.0, 1.0), bak);
        float px = HV_Piksel(p);
        float dalga = sin(g.os.y * 8.5 - T * 2.2 + r.x * 6.28) * 0.085 * boy * (0.35 + g.os.y);
        float en = clamp(boy * 0.020, px * _PikselAz, px * _PikselCok) * sin(3.14159 * g.os.y);
        o.ws = p + x * (dalga + g.u1.w * en);
        o.renk = float4(_Renk.rgb, _Renk.a * sin(3.14159 * t) * HV_Kenar(xy, kutu, 0.0) * _Saydam);
        return o;
    }
    return o;
}

// ---------------------------------------------------------------- tanelerin boyası (dönen: doğrusal, önden çarpılmış)

float4 HV_TaneBoya(HvCikis i, float3 bak, float3 gunes)
{
    int tur = int(_Tur + 0.5);
    float3 c = i.renk.rgb;
    float a = i.renk.a;
    if (tur == HV_SIMSEK)
    {
        if (i.n.y > 0.0) return float4(0.0, 0.0, 0.0, 0.0);
        if (i.n.z > 0.5) { float k = saturate(1.0 - abs(i.n.x)); a *= k * k * 2.2; }
        float3 d = HV_Dogrusal(c) * (i.ek.y > 0.5 ? 1.3 : 1.9);
        return float4(d * a, i.ek.y > 0.5 ? 0.0 : a);
    }
    if (tur == HV_DAMLA || tur == HV_SACAK || tur == HV_DOLU)
    {
        float3 N = normalize(i.n);
        float ndl = dot(N, gunes);
        float kiyi = 1.0 - saturate(dot(N, bak));
        if (tur == HV_DOLU) c = ndl > 0.30 ? float3(1.0, 1.0, 1.0) : (ndl > -0.15 ? float3(0.80, 0.87, 0.97) : float3(0.62, 0.68, 0.86));
        else c = ndl > 0.55 ? float3(0.93, 0.98, 1.0) : (ndl > 0.0 ? c : c * float3(0.84, 0.87, 0.95));
        if (kiyi > 0.66) c = tur == HV_DOLU ? float3(0.42, 0.44, 0.66) : c * float3(0.58, 0.62, 0.80);
        float3 yari = normalize(gunes + bak);
        if (dot(N, yari) > 0.93) c = float3(1.0, 1.0, 1.0);
    }
    else if (tur == HV_YAPRAK)
    {
        float ndl = abs(dot(normalize(i.n), gunes));
        c *= ndl > 0.35 ? float3(1.04, 1.02, 0.98) : float3(0.84, 0.80, 0.90);
    }
    // gece: şehir kadar kararmaz, tane seçilsin
    c *= lerp(float3(1.0, 1.0, 1.0), float3(0.74, 0.73, 0.88), _HV_Isik.x);
    c = lerp(c, float3(0.95, 0.95, 1.0), saturate(_HV_Isik.y) * 0.45);
    return float4(HV_Dogrusal(c) * a, a);
}

// ---------------------------------------------------------------- bulut
// Kopya matrisi: T·Rz·S. Boş gözlerde veri: m2.x saydamlık, m2.y koyuluk (0 beyaz, 1 fırtına), m0.z tohum.

float HV_Dalga(float3 p, float t)
{
    return sin(p.x * 9.0 + t) * sin(p.y * 8.0 - t * 0.8 + 1.7) + 0.6 * sin(p.z * 14.0 + p.x * 6.0 - t * 1.3) + 0.45 * sin(p.y * 17.0 + p.x * 12.0 + t * 0.7);
}

HvCikis HV_BulutKose(HvKose g, float kontur)
{
    HvCikis o;
    float3 p = g.os;
    float tohum = g.m0.z;
    // biçim yavaşça değişir; taban düz kalır
    float ust = smoothstep(0.0, 0.10, -p.z);
    p += g.n * HV_Dalga(p + tohum, _HV_Kay.z * 0.16 + tohum * 7.0) * 0.011 * ust;
    float en = max(length(float2(g.m0.x, g.m1.x)), 1e-4);
    float3 w = float3(g.m0.x * p.x + g.m0.y * p.y + g.m0.w, g.m1.x * p.x + g.m1.y * p.y + g.m1.w, g.m2.z * p.z + g.m2.w);
    float3 n = normalize(float3((g.m0.x * g.n.x + g.m0.y * g.n.y) / en, (g.m1.x * g.n.x + g.m1.y * g.n.y) / en, g.n.z * en / max(g.m2.z, 1e-4)));
    if (kontur > 0.5) w += n * clamp(HV_Piksel(w) * 1.5, 0.0, en * 0.02);
    o.ws = w;
    o.n = n;
    o.renk = g.renk;
    o.renk.b = saturate(1.0 - length(g.os.xy * float2(2.0, 3.0)));      // ortada 1, kenarda 0 (sis kenarı)
    o.ek = float2(g.m2.x, g.m2.y);
    return o;
}

float4 HV_BulutBoya(HvCikis i, float3 bak, float3 gunes, float kontur, float fark)
{
    float3 N = normalize(i.n);
    float a = saturate(i.ek.x) * _Saydam;
    float koyu = saturate(i.ek.y);
    if (kontur < -0.5)                                              // tül: kenara doğru iki kademe incelir
    {
        float k = saturate(dot(N, bak)) + (HV_N(i.ws.xy * float2(0.9, 2.6)) - 0.5) * 0.5;
        a *= 0.30 + 0.34 * smoothstep(0.42, 0.46, k) + 0.36 * smoothstep(0.74, 0.78, k);
    }
    float3 acikR = lerp(_HV_BulutAcik.rgb, _HV_BulutAcik.rgb * float3(0.80, 0.82, 0.88), koyu);
    float3 koyuR = lerp(_HV_BulutKoyu.rgb, _HV_BulutKoyu.rgb * float3(0.66, 0.67, 0.76), koyu);
    float3 ortaR = lerp(koyuR, acikR, 0.50);
    acikR *= float3(0.965, 0.960, 0.985);
    float3 c;
    if (kontur > 0.5) c = koyuR * float3(0.62, 0.56, 0.74);
    else
    {
        float ndl = dot(N, gunes);
        float e = ndl * 0.80 + (i.renk.r - 0.78) * 0.95 + (i.renk.g - 0.5) * 0.22 + (HV_N(i.ws.xy * 1.7 + i.ws.z) - 0.5) * 0.06;
        float yum = clamp(fark, 0.006, 0.12);
        c = lerp(koyuR, ortaR, smoothstep(-0.05 - yum, -0.05 + yum, e));
        c = lerp(c, acikR, smoothstep(0.36 - yum, 0.36 + yum, e));
        // en parlak tepe ve alttan bakınca gölgeli taban
        c = lerp(c, min(acikR * 1.05, float3(1.0, 1.0, 1.0)), smoothstep(0.70 - yum, 0.70 + yum, e) * 0.7);
        c = lerp(c, koyuR * 0.94, smoothstep(0.35, 0.55, N.z));
    }
    c *= lerp(float3(1.0, 1.0, 1.0), float3(0.40, 0.39, 0.56), _HV_Isik.x);
    // şimşek bulutun içinden aydınlatır (iki kademe)
    float2 d = (i.ws.xy - _HV_SimsekYer.xy) / 9.0;
    float ic = _HV_SimsekYer.w * exp(-dot(d, d));
    c = lerp(c, float3(0.86, 0.84, 1.0), step(0.16, ic) * 0.35 + step(0.42, ic) * 0.45);
    return float4(HV_Dogrusal(c) * a, a);
}

// Sis kümesi: kenarı ve yere değdiği yer yumuşak. derin: arkadaki yüzeye göz uzaklığı farkı
float4 HV_SisBoya(HvCikis i, float3 bak, float derin)
{
    float k = saturate(dot(normalize(i.n), bak));
    float a = saturate(i.ek.x) * _Saydam * smoothstep(0.05, 0.60, k) * smoothstep(0.0, 0.70, i.renk.b) * smoothstep(0.0, 0.22, derin);
    float3 c = lerp(float3(0.80, 0.82, 0.90), float3(0.95, 0.95, 0.97), smoothstep(0.45, 0.50, k + (i.renk.g - 0.5) * 0.4));
    c *= lerp(float3(1.0, 1.0, 1.0), float3(0.46, 0.45, 0.62), _HV_Isik.x);
    return float4(HV_Dogrusal(c) * a, a);
}

// ---------------------------------------------------------------- bulut gölgesi

// Noktanın güneş yönünde z = 0 düzlemine izi: bulut da zemin de aynı ize düşer
float2 HV_GolgeIzi(float3 p, float3 gunes) { return p.xy - gunes.xy * (p.z / min(gunes.z, -0.30)); }

// Ekranın çarpanı (doğrusal): el çizimi kenarlı mor gölge
float3 HV_GolgeBoya(float3 p, float3 gunes, float guc)
{
    float2 iz = HV_GolgeIzi(p, gunes);
    float2 tit = float2(HV_N(p.xy * 3.1) - 0.5, HV_N(p.xy * 3.1 + 17.0) - 0.5) * 0.30;
    float g = HV_ORNEK_GOLGE(HV_AlanUV(iz + tit));
    g = smoothstep(0.10, 0.80, g) * guc;       // bulutun kenarı ince: gölgesi de yumuşar
    return HV_Dogrusal(lerp(float3(1.0, 1.0, 1.0), float3(0.80, 0.755, 0.86), g));
}
#endif
