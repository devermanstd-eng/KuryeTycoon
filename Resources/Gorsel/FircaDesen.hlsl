// Fırça efektinin deseni: kenar dalgası ve gren. FircaEkran.shader (kendi geçişi) ve HedefCizgi.shader (hedef şehirde kontur geçişinin
// içinde, ayrı tam ekran geçiş olmadan) kullanır. px: ekran pikseli.
#ifndef KURYE_FIRCA_DESEN
#define KURYE_FIRCA_DESEN

float FD_Karma(float2 p)
{
    p = frac(p * float2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return frac(p.x * p.y);
}

float FD_Gurultu(float2 p)
{
    float2 i = floor(p);
    float2 f = frac(p);
    float2 u = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(FD_Karma(i), FD_Karma(i + float2(1, 0)), u.x),
                lerp(FD_Karma(i + float2(0, 1)), FD_Karma(i + float2(1, 1)), u.x), u.y);
}

// Okuma noktasının kayması (ekran pikseli)
float2 FD_Kay(float2 px, float tohum, float guc)
{
    float2 s = float2(tohum * 17.13, tohum * 7.77);
    float nx = FD_Gurultu(px * float2(1.0 / 34.0, 1.0 / 7.0) + s)
             + 0.5 * FD_Gurultu(px * float2(1.0 / 13.0, 1.0 / 4.0) + s * 1.7 + 3.1);
    float ny = FD_Gurultu(px * float2(1.0 / 7.0, 1.0 / 34.0) + s + 31.7)
             + 0.5 * FD_Gurultu(px * float2(1.0 / 4.0, 1.0 / 13.0) + s * 1.3 + 11.1);
    return (float2(nx, ny) / 1.5 - 0.5) * 2.0 * guc * float2(1.0, 0.45);
}

// Gren ve gece tonu (sRGB renk)
float3 FD_Renk(float3 renk, float2 px, float gren, float geceTon)
{
    renk *= 1.0 + (FD_Karma(floor(px) + float2(17.3, 5.9)) - 0.5) * gren * 2.0;
    float l = dot(renk, float3(0.2126, 0.7152, 0.0722));
    return lerp(renk, renk * float3(0.80, 0.84, 1.18), geceTon * saturate(1.0 - l * 3.0));
}
#endif
