// Kurye Tycoon — boyalı manzara ortakları (u105): kayan bulut gölgeleri.
//  • _KuryeBulut (global, BoyaliManzara.cs her kare yazar): x = ölçek (1 / dünya birimi; 1 birim = 1 kare = 10 m),
//    y = gölge gücü (0 kapalı .. 1; hava bulutluysa artar), zw = rüzgârla kayma (dünya birimi).
//  • KM_BulutGolgesi(pw): 1 = güneşte, küçük = bulutun gölgesinde. Yumuşak kenarlı, büyük lekeler (referanstaki gibi
//    yüzlerce metrelik). Güneş ışığının doğrudan payı bununla çarpılır; ortam ışığı etkilenmez.
//  • Global hiç yazılmamışsa (0) etkisiz: eski sahneler ve Bina Atölyesi değişmeden çalışır.
#ifndef KURYE_MANZARA_INCLUDED
#define KURYE_MANZARA_INCLUDED

float4 _KuryeBulut;

float KM_Hash(float2 p)
{
    float3 p3 = frac(float3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return frac((p3.x + p3.y) * p3.z);
}

float KM_Gurultu(float2 x)
{
    float2 i = floor(x);
    float2 f = frac(x);
    f = f * f * (3.0 - 2.0 * f);
    float a = KM_Hash(i);
    float b = KM_Hash(i + float2(1.0, 0.0));
    float c = KM_Hash(i + float2(0.0, 1.0));
    float d = KM_Hash(i + float2(1.0, 1.0));
    return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
}

half KM_BulutGolgesi(float3 pw)
{
    if (_KuryeBulut.y <= 0.001) return 1.0h;
    float2 q = (pw.xy + _KuryeBulut.zw) * _KuryeBulut.x;
    float n = KM_Gurultu(q) * 0.55 + KM_Gurultu(q * 2.13 + 17.3) * 0.30 + KM_Gurultu(q * 4.7 + 41.9) * 0.15;
    half bulut = smoothstep(0.50, 0.72, n);
    return 1.0h - bulut * (half)_KuryeBulut.y;
}

#endif
