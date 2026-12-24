// Hedef şehir boyaması: Tools/HedefSehir~/render.cpp > shade() ile aynı kurallar (Erman'ın onayladığı örnek görüntü).
// Bütün renk hesabı sRGB'de (örnek öyle çizildi); sonuç en sonda doğrusala çevrilir. p: metre, y yukarı (x, yükseklik, z).
#ifndef KURYE_HEDEF_TOON
#define KURYE_HEDEF_TOON

// Tür numaraları core.h > Mat ile aynı (köşede TEXCOORD1.x)
#define HS_DUZ 0
#define HS_TUGLA 1
#define HS_SIVA 2
#define HS_ARDUVAZ 3
#define HS_KIREMIT 4
#define HS_DUZCATI 5
#define HS_CAM 6
#define HS_CIM 7
#define HS_PLAK 8
#define HS_SU 10
#define HS_YAPRAK 11
#define HS_AHSAP 12
#define HS_TENTE 13
#define HS_ISIK 14
#define HS_TAS 15
#define HS_SUS 16
#define HS_ASFALT 17
#define HS_KALDIRIM 18
#define HS_PATIKA 19
#define HS_LAMBA 20
#define HS_TARLA 21

// Aynı dosya önizlemede C++ olarak derlenir: dallanma isteği yalnız oyunda
#ifdef UNITY_COMMON_INCLUDED
#define HS_DAL [branch]
#else
#define HS_DAL
#endif

float HS_K(int x, int y, int s)
{
    uint h = (uint)x * 374761393u + (uint)y * 668265263u + (uint)s * 2246822519u;
    h = (h ^ (h >> 13)) * 1274126177u;
    h ^= h >> 16;
    return (float)(h & 0xFFFFFFu) / 16777216.0;
}

float HS_KarmaSonu(uint h)
{
    h = (h ^ (h >> 13)) * 1274126177u;
    h ^= h >> 16;
    return (float)(h & 0xFFFFFFu) / 16777216.0;
}

// Değer gürültüsü. Dört köşenin karması HS_K ile birebir aynı; ortak çarpımlar bir kez yapılır (12 yerine 6 tam sayı çarpımı)
float HS_N(float x, float y, int s)
{
    int X = (int)floor(x);
    int Y = (int)floor(y);
    float a = x - (float)X;
    float b = y - (float)Y;
    a = a * a * (3.0 - 2.0 * a);
    b = b * b * (3.0 - 2.0 * b);
    uint x0 = (uint)X * 374761393u + (uint)s * 2246822519u;
    uint x1 = x0 + 374761393u;
    uint y0 = (uint)Y * 668265263u;
    uint y1 = y0 + 668265263u;
    return lerp(lerp(HS_KarmaSonu(x0 + y0), HS_KarmaSonu(x1 + y0), a), lerp(HS_KarmaSonu(x0 + y1), HS_KarmaSonu(x1 + y1), a), b);
}

float HS_F(float x, float y, int s)
{
    return HS_N(x, y, s) * 0.55 + HS_N(x * 2.1 + 3.0, y * 2.1, s + 1) * 0.28 + HS_N(x * 4.3, y * 4.3 + 7.0, s + 2) * 0.17;
}

// HS_F'nin yalnız eşikle karşılaştırılan hâli: sonuç (< alt, arada, > ust) kesinleşince ince katmanlar hesaplanmaz. Karşılaştırmalar
// HS_F ile aynı çıkar; dönen sayının kendisi kullanılmaz. Tek eşikte alt = -1.
float HS_FEsik(float x, float y, int s, float alt, float ust)
{
    float a = HS_N(x, y, s) * 0.55;
    HS_DAL if (a > ust + 0.0001 || a + 0.4501 < alt || (a > alt + 0.0001 && a + 0.4501 < ust)) return a;
    a += HS_N(x * 2.1 + 3.0, y * 2.1, s + 1) * 0.28;
    HS_DAL if (a > ust + 0.0001 || a + 0.1701 < alt || (a > alt + 0.0001 && a + 0.1701 < ust)) return a;
    return a + HS_N(x * 4.3, y * 4.3 + 7.0, s + 2) * 0.17;
}

float HS_N3(float3 p)
{
    float z = floor(p.z);
    float c = p.z - z;
    c = c * c * (3.0 - 2.0 * c);
    int k = (int)z;
    return lerp(HS_N(p.x, p.y, k), HS_N(p.x, p.y, k + 1), c);
}

// Desen birimi ekranda birkaç pikselden küçülünce ortalamaya söner (uzakta titremesin). birim, piksel: metre
float HS_Sonum(float birim, float piksel)
{
    return saturate((birim / max(piksel, 1e-5) - 1.6) / 2.4);
}

// Boya lekesi: HS_F'nin ilk iki katmanı; üçüncünün payı en çok 1,5 / 255, ortalamasıyla yazılır
float HS_Leke(float3 p, float sf)
{
    float x = (p.x + p.y * 0.7) * 0.35 + sf * 3.1;
    float y = (p.z + p.y * 0.9) * 0.35;
    return HS_N(x, y, 0) * 0.55 + HS_N(x * 2.1 + 3.0, y * 2.1, 1) * 0.28 + 0.085;
}

// Asfalt: geniş ton değişimi ve onarım yaması
float3 HS_Asfalt(float3 c, float3 p)
{
    float s = HS_FEsik(p.x * 0.11, p.z * 0.11, 17, 0.38, 0.57);
    if (s > 0.57) c *= 0.93;
    else if (s < 0.38) c *= 1.06;
    int gx = (int)floor(p.x / 7.0);
    int gz = (int)floor(p.z / 9.0);
    if (HS_K(gx, gz, 8) > 0.86)   // onarım yaması
    {
        float a = p.x - (float)gx * 7.0 - 3.5;
        float b = p.z - (float)gz * 9.0 - 4.5;
        float th = HS_K(gx, gz, 9) * 0.8;
        if (abs(a * cos(th) + b * sin(th)) < 1.3 && abs(b * cos(th) - a * sin(th)) < 2.2) c *= 0.87;
    }
    return c;
}

// Yüzeyin boyası (sRGB). uv: duvar / çatı metresi, sd: nesne tohumu, mpp: pikselin metresi, durt: yaprakta ışık oynaması
float3 HS_Boya(int t, float3 c, float3 p, float2 uv, int sd, float mpp, inout float durt)
{
    float u = uv.x;
    float v = uv.y;
    float sf = (float)sd;
    if (t == HS_TUGLA)
    {
        float r = floor(v / 0.24);
        float uu = u / 0.52 + (float)((int)r & 1) * 0.5;
        float h = HS_K((int)floor(uu), (int)r, sd);
        float m = h < 0.16 ? 0.87 : (h > 0.88 ? 1.10 : 1.0);
        if (v / 0.24 - r < 0.2) m *= 0.95;
        c *= lerp(0.988, m, HS_Sonum(0.24, mpp));
        if (HS_FEsik(u * 0.5 + sf, v * 0.22, 0, -1.0, 0.6) > 0.6) c *= float3(0.93, 0.92, 0.95);
        if (v < 0.7) c *= 0.9;
    }
    else if (t == HS_SIVA)
    {
        float st = HS_N(u * 1.3 + sf * 5.0, v * 0.25, 0) * 0.6 + HS_N(u * 4.0 + sf, v * 0.6, 0) * 0.4;
        if (st > 0.66) c *= float3(0.94, 0.93, 0.94);
        if (v < 0.5 + 0.3 * HS_N(u, 3.0, sd)) c *= float3(0.88, 0.87, 0.9);
    }
    else if (t == HS_ARDUVAZ || t == HS_KIREMIT)
    {
        float rh = t == HS_ARDUVAZ ? 0.42 : 0.36;
        float r = floor(v / rh);
        float uu = u / 0.5 + (float)((int)r & 1) * 0.5 + HS_K((int)r, 1, 0) * 0.2;
        float h = HS_K((int)floor(uu), (int)r, sd);
        float m = h < 0.2 ? 0.9 : (h > 0.86 ? 1.12 : 1.0);
        if (v / rh - r < 0.22) m *= 0.86;
        c *= lerp(0.965, m, HS_Sonum(rh, mpp));
        float st = HS_FEsik(u * 0.45 + sf * 2.0, v * 0.3, 5, 0.33, 0.6);
        if (st > 0.6) c = lerp(c, float3(0.45, 0.47, 0.38), 0.22);
        if (st < 0.33) c *= 1.07;
    }
    else if (t == HS_DUZCATI)
    {
        float st = HS_FEsik(u * 0.4 + sf, v * 0.4, 3, 0.36, 0.58);
        if (st > 0.58) c *= float3(0.9, 0.89, 0.92);
        if (st < 0.36) c *= 1.05;
        if (frac((u + 100.0) / 3.1) < 0.023) c *= lerp(1.0, 0.88, HS_Sonum(0.07, mpp * 0.5));
    }
    else if (t == HS_CIM)
    {
        // leke deseni kamuflaj gibi duruyordu: kontrast yarıya indi, ölçek iki katına çıktı; ton zeytinden taze yeşile çekildi
        c *= float3(0.93, 1.04, 0.88);
        float st = HS_FEsik(p.x * 0.2, p.z * 0.2, 9, 0.38, 0.56);
        if (st > 0.56) c *= float3(0.95, 0.965, 0.975);
        else if (st < 0.38) c *= float3(1.045, 1.03, 0.98);
        float genis = HS_FEsik(p.x * 0.012, p.z * 0.012, 33, 0.40, 0.57);   // kırda geniş ton değişimi
        if (genis > 0.57) c *= float3(1.025, 1.01, 0.95);
        else if (genis < 0.40) c *= float3(0.965, 0.98, 0.985);
        if (HS_K((int)floor(p.x * 5.0), (int)floor(p.z * 3.5), 0) > 0.95) c *= lerp(1.0, 0.88, HS_Sonum(0.2, mpp));
    }
    else if (t == HS_PLAK)
    {
        float r = floor(v / 0.8);
        float m = HS_K((int)floor(u / 0.8 + (float)((int)r & 1) * 0.5), (int)r, sd) < 0.2 ? 0.94 : 1.0;
        if (v / 0.8 - r < 0.1) m *= 0.92;
        c *= lerp(0.98, m, HS_Sonum(0.4, mpp));
    }
    else if (t == HS_TAS)
    {
        float r = floor(v / 0.5);
        float uu = u / 1.1 + (float)((int)r & 1) * 0.5;
        float k = floor(uu);
        float m = 0.94 + 0.1 * HS_K((int)k, (int)r, sd);
        if (v / 0.5 - r < 0.14 || uu - k < 0.06) m *= 0.86;
        c *= lerp(0.96, m, HS_Sonum(0.3, mpp));
    }
    else if (t == HS_AHSAP)
    {
        c *= lerp(0.99, 0.92 + 0.14 * HS_K((int)floor(u / 0.22), 0, sd), HS_Sonum(0.22, mpp));
    }
    else if (t == HS_TENTE)
    {
        float s = (float)((int)floor(u / 0.42) & 1);
        c = lerp(c, float3(0.937, 0.902, 0.824), 0.88 * lerp(0.5, s, HS_Sonum(0.42, mpp)));
    }
    else if (t == HS_YAPRAK)
    {
        durt = (HS_N3(p * 1.5) - 0.5) * 0.75 + (HS_N3(p * 3.7) - 0.5) * 0.55 * HS_Sonum(0.27, mpp);
        float g = HS_N3(p * 0.8 + float3((float)(sd % 97), 0.0, 0.0));
        if (g > 0.62) c *= float3(1.07, 1.05, 0.92);
        else if (g < 0.36) c *= float3(0.92, 0.95, 1.0);
    }
    else if (t == HS_SU)
    {
        float a = p.x * 0.75 + p.z * 0.66 - _Time.y * 0.35;
        float b = -p.x * 0.66 + p.z * 0.75;
        float r = HS_N(a * 0.35 + HS_N(a * 0.1, b * 0.2, 0) * 3.0, b * 1.5, 4) * 0.6 + HS_N(a * 0.8, b * 3.1, 8) * 0.4;
        float3 m = r > 0.66 ? float3(1.18, 1.15, 1.12) : (r < 0.35 ? float3(0.88, 0.9, 0.94) : float3(1.0, 1.0, 1.0));
        c *= lerp(float3(1.0, 1.0, 1.0), m, HS_Sonum(0.5, mpp));
        if (HS_FEsik(p.x * 0.06, p.z * 0.06, 0, -1.0, 0.52) > 0.52) c *= float3(0.94, 0.95, 0.97);
    }
    else if (t == HS_ASFALT)
    {
        c = HS_Asfalt(c, p);
    }
    else if (t == HS_KALDIRIM)
    {
        float b = p.z * 0.9;
        float r = floor(b);
        float m = 0.95 + 0.09 * HS_K((int)floor(p.x * 0.9 + (float)((int)r & 1) * 0.5), (int)r, 5);
        float a = p.x * 0.9 + (float)((int)r & 1) * 0.5;
        if (b - r < 0.07 || a - floor(a) < 0.07) m *= 0.94;   // iki yönde derz: taş karo, tahta değil
        c *= lerp(0.985, m, HS_Sonum(0.5, mpp));
        if (HS_FEsik(p.x * 0.5, p.z * 0.5, 31, -1.0, 0.6) > 0.6) c *= float3(0.94, 0.93, 0.95);
    }
    else if (t == HS_TARLA)
    {
        // ekin / karık sırası, traktör izi, geniş ton şeritleri (u: sıralara dik metre). Sıra aralığı ve belirginlik tarladan tarlaya değişir
        float aralik = 1.3 + 2.4 * HS_K(sd, 5, 9);
        float guc = HS_K(sd, 7, 9);
        guc = guc < 0.25 ? 0.15 : guc;                       // bazı tarlalar düz
        float uu = u + (HS_N(u * 0.05, v * 0.03, sd) - 0.5) * (1.6 + 5.0 * step(0.7, HS_K(sd, 9, 9)));
        c *= lerp(1.0 - 0.055 * guc, frac(uu / aralik) < 0.42 ? 1.0 - 0.19 * guc : 1.0 + 0.04 * guc, HS_Sonum(aralik * 0.5, mpp));
        c *= 0.95 + 0.10 * HS_K((int)floor(uu / (6.0 + 9.0 * HS_K(sd, 2, 9))), 3, sd);
        if (HS_K(sd, 4, 9) > 0.45 && frac(uu / 28.5) < 0.05) c *= lerp(1.0, 0.86, HS_Sonum(1.4, mpp));
        float st = HS_FEsik(p.x * 0.03, p.z * 0.03, 27, 0.38, 0.58);
        if (st > 0.58) c *= float3(0.93, 0.93, 0.95);
        else if (st < 0.38) c *= float3(1.05, 1.03, 0.98);
    }
    else if (t == HS_PATIKA)
    {
        if (HS_FEsik(p.x * 0.7, p.z * 0.7, 12, -1.0, 0.57) > 0.57) c *= 0.95;
    }
    // bütün yüzeylerde çok hafif boya lekesi
    float leke = HS_Leke(p, sf);
    return c * (0.965 + 0.07 * leke);
}

// Bütün şehir görünümü: tuğla, kiremit, derz piksele sığmaz, HS_Boya'nın ortalaması kalır (çarpanlar ölçüldü). Geniş tonlar tek katman.
// Orada her piksel birkaç üçgenle boyanır: gölgelendiricinin maliyeti katlanır.
float3 HS_BoyaUzak(int t, float3 c, float3 p, float2 uv, int sd, float mpp, inout float durt)
{
    if (t == HS_SU || t == HS_TARLA) return HS_Boya(t, c, p, uv, sd, mpp, durt);
    if (t == HS_CIM)
    {
        c *= lerp(float3(1.09, 1.06, 0.95), float3(0.90, 0.93, 0.93), smoothstep(0.32, 0.62, HS_N(p.x * 0.4, p.z * 0.4, 9)));
        return c * lerp(float3(0.93, 0.96, 0.97), float3(1.05, 1.02, 0.90), smoothstep(0.36, 0.60, HS_N(p.x * 0.012, p.z * 0.012, 33)));
    }
    if (t == HS_ASFALT) return c * lerp(1.05, 0.93, smoothstep(0.32, 0.64, HS_N(p.x * 0.11, p.z * 0.11, 17)));
    if (t == HS_YAPRAK)
    {
        float n = HS_N(p.x * 1.1 + p.y * 0.8, p.z * 1.1 - p.y * 0.6, 1);
        durt = (n - 0.5) * 0.80;
        return c * lerp(float3(0.94, 0.965, 0.99), float3(1.06, 1.04, 0.955), smoothstep(0.30, 0.70, n));
    }
    if (t == HS_TENTE) return lerp(c, float3(0.937, 0.902, 0.824), 0.44);
    if (t == HS_TUGLA) c *= float3(0.964, 0.962, 0.968);
    else if (t == HS_SIVA) c *= float3(0.981, 0.979, 0.983);
    else if (t == HS_ARDUVAZ || t == HS_KIREMIT) c *= float3(0.970, 0.972, 0.963);
    else if (t == HS_DUZCATI) c *= float3(0.976, 0.973, 0.982);
    else if (t == HS_KALDIRIM || t == HS_PATIKA) c *= float3(0.972, 0.970, 0.975);
    else if (t == HS_PLAK || t == HS_AHSAP) c *= 0.985;
    else if (t == HS_TAS) c *= 0.96;
    return c * (0.965 + 0.07 * HS_N((p.x + p.y * 0.7) * 0.35 + (float)sd * 3.1, (p.z + p.y * 0.9) * 0.35, 0));
}

// Gölge kenarının el çizimi titremesi: gölge okuma noktasının kayması (metre)
float2 HS_Titre(float3 p)
{
    float a = (HS_N(p.x * 0.9 + p.y, p.z * 0.9 - p.y, 0) - 0.5) * 0.34 + (HS_N(p.x * 2.6 + p.y * 2.0, p.z * 2.6, 2) - 0.5) * 0.18;
    float b = (HS_N(p.x * 0.8 + 40.0, p.z * 0.8 + p.y, 3) - 0.5) * 0.4;
    return float2(a, b);
}

// Kademe tonu: aydınlık / orta / gölge / derin. ndl: güneş açısı, lit: gölge haritası (0-1), kuytu: ortam kapanması (0 açık, 1 kapalı)
float3 HS_Ton(int t, float ndl, float lit, float kuytu, float3 p)
{
    float3 T0 = float3(1.13, 1.075, 0.95);
    float3 T1 = float3(0.885, 0.815, 0.825);
    float3 T2 = float3(0.615, 0.565, 0.69);
    float3 T3 = float3(0.505, 0.46, 0.595);
    float g = saturate((lit - 0.5) / 0.12 + 0.5);
    float3 k;
    if (t == HS_YAPRAK)
    {
        float s1 = smoothstep(0.50, 0.54, ndl);
        float s2 = smoothstep(0.08, 0.12, ndl);
        float s3 = smoothstep(-0.37, -0.33, ndl);
        k = lerp(lerp(T3, T2, s3), lerp(T1, T0, s1), s2 * g);
    }
    else
    {
        // iki gürültü de yalnız eşiğin yakınında sonucu değiştirebilir (e: ±0,025, d: ±0,1)
        float e = 0.0;
        HS_DAL if (ndl > 0.294 && ndl < 0.366) e = (HS_N(p.x * 1.1, p.z * 1.1 + p.y, 6) - 0.5) * 0.05;
        float s1 = smoothstep(0.32, 0.34, ndl - e);
        float s2 = smoothstep(0.01, 0.03, ndl) * g;
        float d = 0.0;
        HS_DAL if (kuytu > 0.419) d = smoothstep(0.52, 0.56, kuytu + (HS_N(p.x * 0.5, p.z * 0.5 + p.y * 0.5, 11) - 0.5) * 0.2);
        k = lerp(lerp(T2, T3, d), lerp(T1, T0, s1), s2);
    }
    if (t == HS_CAM) k = lerp(k, float3(0.95, 0.93, 0.95), 0.45);
    if (t == HS_ISIK || t == HS_LAMBA) k = float3(1.0, 1.0, 1.0);
    return k;
}

// HS_Ton'un yakın hâli: ışık-gölge eşiği bıçak gibi kesilmez, yumuşak normalli eğri yüzey ve pah hacim olarak görünür. Eşiklerin ortası
// HS_Ton ile aynı (0,33 ve ~0,04): yüzeylerin ortalama tonu değişmez. Piksel 11 cm'den büyükken HS_Ton aynen; 5 cm'den küçükken tam yumuşak.
// ny: normalin yukarı bileşeni (gölgede de üst yüz biraz açık, alt yüz biraz koyu)
float3 HS_TonYakin(int t, float ndl, float lit, float kuytu, float3 p, float ny, float mpp)
{
    float pay = saturate((0.11 - mpp) / 0.06);
    HS_DAL if (pay <= 0.0 || t == HS_ISIK || t == HS_LAMBA) return HS_Ton(t, ndl, lit, kuytu, p);
    float3 T0 = float3(1.13, 1.075, 0.95);
    float3 T1 = float3(0.885, 0.815, 0.825);
    float3 T2 = float3(0.615, 0.565, 0.69);
    float g = smoothstep(0.12, 0.88, lit);
    float s1 = t == HS_YAPRAK ? smoothstep(0.34, 0.68, ndl) : smoothstep(0.16, 0.50, ndl);
    float s2 = t == HS_YAPRAK ? smoothstep(-0.08, 0.26, ndl) : smoothstep(-0.07, 0.15, ndl);
    float3 k = lerp(T2 * (0.955 + 0.075 * ny), lerp(T1, T0, s1) * (0.97 + 0.05 * saturate(ndl)), s2 * g);
    if (t == HS_CAM) k = lerp(k, float3(0.95, 0.93, 0.95), 0.45);
    HS_DAL if (pay >= 1.0) return k;
    return lerp(HS_Ton(t, ndl, lit, kuytu, p), k, pay);
}
#endif
