// Hedef şehrin yakın plan katmanı: yalnız piksel birkaç santimetreyken hesaplanan malzeme ayrıntısı (HD_Yuzey, HD_Cam, HD_Parla) ve
// ekran geçişinin temas gölgesi ile pahı (HD_Temas; HedefCizgi.shader). Uzakta HS_Boya'nın sonucu aynen kalır.
// Önizleme (Tools/HedefSehir~/render.cpp) bu dosyayı C++ olarak derler: swizzle yok, vektörler float2/3 kurucusuyla.
#ifndef KURYE_HEDEF_DETAY
#define KURYE_HEDEF_DETAY

// Yakın planda ayrıca işlenen türler (core.h > Mat): uzakta düz renk
#define HS_METAL 22
#define HS_PLASTIK 23
#define HS_BOYALI 24
#define HS_TOPRAK 25
#define HS_KUMAS 26

#ifdef UNITY_COMMON_INCLUDED
float _HD_Ayrinti;      // GrafikKalitesi: 1 açık (Orta, Yüksek), 0 kapalı (Düşük)
#endif

// Katmanın payı: piksel 6,2 cm'den büyükken 0, 3,7 cm'den küçükken 1
float HD_Pay(float mpp)
{
    return _HD_Ayrinti * saturate((0.062 - mpp) / 0.025);
}

// x çevresindeki pikselin (eni w) [a, b] aralığına düşen payı: kenarı yumuşak ince çizgi
float HD_Bant(float x, float a, float b, float w)
{
    return saturate((min(x + w * 0.5, b) - max(x - w * 0.5, a)) / w);
}

// L aralıklı, yarı eni j olan derz
float HD_Derz(float x, float L, float j, float w)
{
    float f = x - floor(x / L) * L;
    return saturate(HD_Bant(f, -j, j, w) + HD_Bant(f, L - j, L + j, w));
}

// En yakında ince pürüz: 1,8 cm tane, piksel büyüyünce söner
float HD_Tane(float x, float y, int s, float guc, float mpp)
{
    float k = HS_Sonum(0.034, mpp);
    HS_DAL if (k <= 0.0) return 1.0;
    return 1.0 + guc * k * (HS_N(x * 55.0, y * 55.0, s) - 0.5);
}

// Şaşırtmalı karo / taş: derz, ışık alan ve almayan pah, karo başına ton, ince pürüz
float3 HD_Karo(float3 c, float x, float y, float en, float boy, float derz, float pah, float ton, int s, float mpp)
{
    float r = floor(y / boy);
    float xx = x + (float)((int)r & 1) * en * 0.5;
    float k = floor(xx / en);
    float fx = xx - k * en;
    float fy = y - r * boy;
    float h = HS_K((int)k, (int)r, s + 7);
    float3 kc = c * 1.045 * (1.0 - ton * 0.5 + ton * h);
    kc *= (0.965 + 0.07 * HS_N(x * 19.0, y * 19.0, s + 3)) * HD_Tane(x, y, s + 5, 0.10, mpp);
    float acik = max(HD_Bant(fy, boy - derz - pah, boy - derz, mpp), HD_Bant(fx, derz, derz + pah, mpp));
    float koyu = max(HD_Bant(fy, derz, derz + pah, mpp), HD_Bant(fx, en - derz - pah, en - derz, mpp));
    kc *= 1.0 + 0.09 * acik - 0.09 * koyu;
    float d = max(HD_Derz(y, boy, derz, mpp), HD_Derz(xx, en, derz, mpp));
    return lerp(kc, c * float3(0.66, 0.63, 0.70), d);
}

// Yaprak dokusu: her hücrede eğik bir yaprak; koyu dip, açık uç, ince orta damar. x, y: yüzeye yatık metre, L: hücre.
// İkinci kat birinciye göre 37° dönüktür ve yapraklar hücre içinde iki yönde kayar: küçük yapraklı taçta örgü / halı gibi yinelenmez.
float HD_Yaprak(float x, float y, float L, int s, float mpp)
{
    float k = 0.86;                                         // yaprakların arasındaki koyu boşluk
    float w = max(mpp / L, 0.02);
    for (int i = 0; i < 2; i++)
    {
        float xx = (i == 0 ? x : x * 0.799 + y * 0.602) / L + (float)i * 0.5;
        float yy = (i == 0 ? y : y * 0.799 - x * 0.602) / L + (float)i * 0.37;
        float X = floor(xx);
        float Y = floor(yy);
        float h = HS_K((int)X, (int)Y, s + i * 7);
        float a = h * 6.2832;
        float dx = xx - X - 0.5 + (HS_K((int)X, (int)Y, s + 20 + i) - 0.5) * 0.34;
        float dy = yy - Y - 0.5 + (HS_K((int)Y, (int)X, s + 30 + i) - 0.5) * 0.34;
        float u = dx * cos(a) + dy * sin(a);
        float v = dy * cos(a) - dx * sin(a);
        float en = 0.24 * saturate(1.0 - u * u * 4.6);      // iki ucu sivri
        float m = smoothstep(-w, w, en - abs(v)) * step(0.03, en);
        float ton = 0.93 + 0.14 * HS_K((int)Y, (int)X, s + 40 + i) + 0.16 * u - 0.05 * smoothstep(w * 1.5, 0.0, abs(v));
        k = lerp(k, ton, m);
    }
    return k;
}

// Yakın plan boyası. Ortalama ton HS_Boya ile aynı tutulur ki geçiş görünmesin.
float3 HD_Boya(int t, float3 c, float3 p, float2 uv, int sd, float mpp)
{
    float u = uv.x;
    float v = uv.y;
    float sf = (float)sd;
    if (t == HS_TUGLA)
    {
        const float L = 0.12;
        const float B = 0.26;
        float r = floor(v / L);
        float uu = u + (float)((int)r & 1) * B * 0.5;
        float k = floor(uu / B);
        float fv = v - r * L;
        float h = HS_K((int)k, (int)r, sd + 7);
        float h2 = HS_K((int)k, (int)r, sd + 8);
        float ton = 0.93 + 0.13 * h;
        if (h2 < 0.10) ton *= 0.87;
        else if (h2 > 0.93) ton *= 1.09;
        float3 kc = c * ton * lerp(float3(0.98, 1.0, 1.03), float3(1.03, 0.99, 0.95), h2);
        kc *= 0.955 + 0.09 * HS_N(u * 21.0, v * 21.0, sd + 3);
        kc *= 1.0 + 0.10 * HD_Bant(fv, L - 0.028, L - 0.007, mpp) - 0.12 * HD_Bant(fv, 0.007, 0.028, mpp);
        float d = max(HD_Derz(v, L, 0.007, mpp), HD_Derz(uu, B, 0.007, mpp));
        c = lerp(kc, c * 0.70 + float3(0.085, 0.080, 0.088), d);
        c *= lerp(float3(1.0, 1.0, 1.0), float3(0.93, 0.92, 0.95), smoothstep(0.55, 0.65, HS_F(u * 0.5 + sf, v * 0.22, 0)));
        c *= lerp(0.87, 1.0, smoothstep(0.1, 1.0, v + 0.4 * HS_N(u * 1.6, 3.0, sd)));
    }
    else if (t == HS_SIVA)
    {
        float st = HS_N(u * 1.3 + sf * 5.0, v * 0.25, 0) * 0.6 + HS_N(u * 4.0 + sf, v * 0.6, 0) * 0.4;
        c *= lerp(float3(1.0, 1.0, 1.0), float3(0.94, 0.93, 0.94), smoothstep(0.60, 0.72, st));
        c *= 0.965 + 0.07 * (HS_N(u * 17.0, v * 17.0, sd + 3) * 0.6 + HS_N(u * 5.0, v * 8.0, sd + 4) * 0.4);
        c *= HD_Tane(u, v, sd + 5, 0.08, mpp);      // mala izi ve pürüz
        c *= lerp(float3(0.87, 0.86, 0.89), float3(1.0, 1.0, 1.0), smoothstep(0.15, 0.85, v + 0.35 * (0.5 - HS_N(u * 1.4, 3.0, sd))));
    }
    else if (t == HS_ARDUVAZ || t == HS_KIREMIT)
    {
        bool ki = t == HS_KIREMIT;
        float L = ki ? 0.30 : 0.21;
        float B = ki ? 0.22 : 0.26;
        float r = floor(v / L);
        float uu = u + (ki ? 0.0 : (float)((int)r & 1) * B * 0.5 + HS_K((int)r, 1, 0) * 0.04);
        float k = floor(uu / B);
        float fv = v - r * L;
        float fu = uu - k * B;
        float h = HS_K((int)k, (int)r, sd + 7);
        float ton = 0.88 + 0.17 * h;
        if (h > 0.93) ton *= 1.08;
        c *= ton * (0.96 + 0.08 * HS_N(u * 18.0, v * 18.0, sd + 3));
        if (ki) c *= lerp(1.0, 0.86 + 0.26 * smoothstep(0.0, 0.45, fu / B) * smoothstep(1.02, 0.60, fu / B), HS_Sonum(0.09, mpp));       // oluklu sırt
        c *= 1.0 + 0.13 * HD_Bant(fv, 0.0, 0.026, mpp);                      // alt dudak ışık alır
        c *= 1.0 - 0.36 * HD_Bant(fv, L - 0.034, L, mpp);                    // üstteki sıranın gölgesi
        c *= 1.0 - 0.26 * HD_Derz(uu, B, 0.007, mpp);
        float st = HS_F(u * 0.45 + sf * 2.0, v * 0.3, 5);
        c = lerp(c, float3(0.45, 0.47, 0.38), 0.20 * smoothstep(0.56, 0.66, st));
        c *= 1.0 + 0.06 * smoothstep(0.37, 0.29, st);
    }
    else if (t == HS_DUZCATI)
    {
        float st = HS_F(u * 0.4 + sf, v * 0.4, 3);
        c *= lerp(float3(1.04, 1.04, 1.04), float3(0.92, 0.91, 0.94), smoothstep(0.34, 0.60, st));
        c *= 0.94 + 0.12 * HS_N(u * 24.0, v * 24.0, 5);
        c *= 1.0 - 0.18 * HD_Derz(u + 100.0, 3.1, 0.02, mpp) + 0.08 * HD_Derz(u + 100.045, 3.1, 0.015, mpp);
    }
    else if (t == HS_CIM)
    {
        c *= float3(0.93, 1.04, 0.88);      // HS_Boya ile aynı: taze ton, yarı kontrast, iki kat ölçek
        c *= lerp(float3(1.035, 1.025, 0.985), float3(0.96, 0.975, 0.98), smoothstep(0.34, 0.60, HS_F(p.x * 0.2, p.z * 0.2, 9)));
        float genis = HS_FEsik(p.x * 0.012, p.z * 0.012, 33, 0.40, 0.57);
        if (genis > 0.57) c *= float3(1.025, 1.01, 0.95);
        else if (genis < 0.40) c *= float3(0.965, 0.98, 0.985);
        // ot tutamları: öbek öbek, ince uzun fırça darbeleri; dipleri koyu, uçları açık
        float ob = HS_N(p.x * 2.7, p.z * 2.7, 41);
        float ot = HS_N(p.x * 17.0 + ob * 3.0, p.z * 6.0, 42) * 0.55 + HS_N(p.x * 31.0 - ob * 4.0, p.z * 11.0, 43) * 0.45;
        c *= 0.97 + 0.06 * ob;
        c *= lerp(float3(1.0, 1.0, 1.0), float3(0.83, 0.86, 0.88), smoothstep(0.44, 0.26, ot));
        c *= lerp(float3(1.0, 1.0, 1.0), float3(1.13, 1.11, 0.98), smoothstep(0.58, 0.76, ot));
    }
    else if (t == HS_PLAK) c = HD_Karo(c, u, v, 0.8, 0.8, 0.010, 0.026, 0.09, sd, mpp);
    else if (t == HS_KALDIRIM)
    {
        c = HD_Karo(c, p.x, p.z, 1.0 / 0.9, 1.0 / 0.9, 0.012, 0.028, 0.08, 5, mpp);
        c *= lerp(float3(1.0, 1.0, 1.0), float3(0.94, 0.93, 0.95), smoothstep(0.54, 0.66, HS_F(p.x * 0.5, p.z * 0.5, 31)));
    }
    else if (t == HS_TAS) c = HD_Karo(c, u, v, 0.55, 0.25, 0.009, 0.026, 0.15, sd, mpp);
    else if (t == HS_AHSAP)
    {
        float k = floor(u / 0.11);
        float fu = u - k * 0.11;
        float h = HS_K((int)k, 0, sd);
        c *= 0.90 + 0.17 * h;
        float dam = HS_N(u * 38.0 + h * 9.0, v * 1.7 + h * 31.0, sd + 3) * 0.6 + HS_N(u * 16.0 + HS_N(u * 3.0, v * 2.2, sd) * 2.0, v * 0.8 + h * 7.0, sd + 4) * 0.4;
        c *= lerp(float3(0.92, 0.91, 0.92), float3(1.05, 1.045, 1.03), smoothstep(0.18, 0.80, dam));
        c *= 1.0 + 0.09 * HD_Bant(fu, 0.006, 0.026, mpp) - 0.40 * HD_Derz(u, 0.11, 0.006, mpp) - 0.28 * HD_Derz(v + h * 2.1, 2.1, 0.006, mpp);
    }
    else if (t == HS_TENTE || t == HS_KUMAS)
    {
        float f = u - floor(u / 0.84) * 0.84;
        if (t == HS_TENTE) c = lerp(c, float3(0.937, 0.902, 0.824), 0.88 * HD_Bant(f, 0.42, 0.84, mpp));
        float sark = cos((u / 0.84 - 0.25) * 6.2832);                       // dikişler arasında hafif sarkma
        c *= 0.985 + 0.035 * sark;
        c *= 0.955 + 0.09 * HS_N(u * 1.7 + sf, v * 5.0, sd + 5);             // kırışık
        c *= 0.98 + 0.04 * HS_N(u * 27.0, v * 27.0, 6);                      // dokuma
        c *= 1.0 - 0.15 * HD_Derz(u, 0.42, 0.008, mpp);
        float dik = frac(v / 0.09) < 0.55 ? 1.0 : 0.3;
        c *= 1.0 - 0.13 * dik * HD_Derz(u + 0.035, 0.42, 0.005, mpp);
    }
    else if (t == HS_ASFALT)
    {
        c = HS_Asfalt(c, p);
        c *= 0.925 + 0.15 * (HS_N(p.x * 24.0, p.z * 24.0, 44) * 0.7 + HS_N(p.x * 7.0, p.z * 7.0, 45) * 0.3) * HD_Tane(p.x, p.z, 52, 0.24, mpp);
        float kr = abs(HS_N(p.x * 0.6 + HS_N(p.x * 2.6, p.z * 2.6, 46) * 0.5, p.z * 0.6, 47) - 0.5);
        c *= 1.0 - 0.16 * smoothstep(0.020, 0.006, kr) * smoothstep(0.58, 0.66, HS_N(p.x * 0.13, p.z * 0.13, 48));
    }
    else if (t == HS_PATIKA || t == HS_TOPRAK)
    {
        float ks = HS_N(p.x * 13.0, p.z * 13.0, 49);
        c *= (0.90 + 0.18 * ks) * HD_Tane(p.x, p.z, 53, 0.24, mpp);
        c *= lerp(float3(1.0, 1.0, 1.0), float3(1.14, 1.12, 1.10), smoothstep(0.76, 0.86, HS_N(p.x * 9.0 + 5.0, p.z * 9.0, 50)));       // çakıl
        c *= lerp(1.0, 0.94, smoothstep(0.50, 0.64, HS_F(p.x * 0.7, p.z * 0.7, 12)));
    }
    else if (t == HS_BOYALI)
    {
        float g = HS_N((p.x + p.z) * 30.0, p.y * 1.8, sd + 3);             // boya altında silik damar
        c *= 0.965 + 0.07 * g;
    }
    else if (t == HS_DUZ || t == HS_SUS || t == HS_METAL || t == HS_PLASTIK)
    {
        c *= 0.975 + 0.05 * HS_N((p.x + p.z) * 7.0, p.y * 7.0 + p.z * 5.0, 51);
    }
    float leke = HS_Leke(p, sf);
    return c * (0.965 + 0.07 * leke);
}

// N: metre düzeninde (y yukarı) normal. Yüzeyin boyası, uzaklığa göre: HS_Boya, yakın plan boyası ya da ikisinin karışımı
float3 HD_Yuzey(int t, float3 c, float3 p, float3 N, float2 uv, int sd, float mpp, inout float durt)
{
    float pay = HD_Pay(mpp);
    float uz = saturate((mpp - 0.32) / 0.13);
    HS_DAL if (uz >= 1.0) return HS_BoyaUzak(t, c, p, uv, sd, mpp, durt);
    HS_DAL if (uz > 0.0)
    {
        float du = 0.0;
        float3 cu = HS_BoyaUzak(t, c, p, uv, sd, mpp, du);
        c = lerp(HS_Boya(t, c, p, uv, sd, mpp, durt), cu, uz);
        durt = lerp(durt, du, uz);
        return c;
    }
    HS_DAL if (pay <= 0.0) return HS_Boya(t, c, p, uv, sd, mpp, durt);
    if (t == HS_YAPRAK || t == HS_SU || t == HS_TARLA || t == HS_CAM || t == HS_ISIK || t == HS_LAMBA)
    {
        c = HS_Boya(t, c, p, uv, sd, mpp, durt);
        if (t == HS_YAPRAK)
        {
            float3 an = float3(abs(N.x), abs(N.y), abs(N.z));
            float a = an.x > max(an.y, an.z) ? p.z : p.x;
            float b = an.y > max(an.x, an.z) ? p.z : p.y;
            float y1 = 0.90 + 0.20 * HS_N3(p * 6.5);
            float yk = saturate((0.048 - mpp) / 0.016);
            HS_DAL if (yk > 0.0) y1 *= lerp(1.0, HD_Yaprak(a, b, 0.17, 61, mpp) * 1.04, yk);
            c *= lerp(1.0, y1, pay);
        }
        return c;
    }
    float3 y = HD_Boya(t, c, p, uv, sd, mpp);
    HS_DAL if (pay >= 1.0) return y;
    return lerp(HS_Boya(t, c, p, uv, sd, mpp, durt), y, pay);
}

// Pencere camı: arkasında sahte derinlikli oda (perde, eşya, lamba), önünde gök yansıması ve eğik parlaklık bandı.
// N, V: metre düzeninde (y yukarı) normal ve göze yön. isik: ışığı yanan camda ışımanın çarpanı (ortalaması ~1).
// uv: pencerenin içindeki yer (Tools/HedefSehir~/pencere.h kn_camyer): x = 2·(en / 10 cm) + 0..1, y = 2·(4·(boy / 20 cm) + perde türü) + 0..1.
// 0 ise yer yok (uzak model, kapı camı, vitrin): perde çizilmez. sd: yapının tohumu
float3 HD_Cam(float3 c, float3 p, float2 uv, int sd, float3 N, float3 V, float mpp, float3 gok, float3 ufuk, inout float isik)
{
    isik = 1.0;
    float pay = HD_Pay(mpp);
    HS_DAL if (pay <= 0.0) return c;
    float vn = max(N.x * V.x + N.y * V.y + N.z * V.z, 0.12);
    float yan = max(sqrt(N.x * N.x + N.z * N.z), 0.001);
    float tx = N.z / yan;
    float tz = -N.x / yan;
    float s = p.x * tx + p.z * tz;
    float vs = V.x * tx + V.z * tz;
    float sicak = smoothstep(0.03, 0.20, c.x - c.z);           // ışığı yanan pencere
    float isyeri = smoothstep(0.020, 0.027, c.y - 0.5 * (c.x + c.z)) * (1.0 - sicak);   // yeşile çalan cam (vitrin.h vt_iscam): iş yeri, ev perdesi yok
    float3 ic = c;
    HS_DAL if (N.y < 0.4)
    {
        // arkada eşya: ışın odaya 1,4 m girer
        float g = min(1.4 / vn, 2.6);
        float yer = step(1.5, uv.x);
        float kw = floor(uv.x * 0.5);
        float kh = floor(uv.y * 0.5);
        float tur = kh - floor(kh * 0.25) * 4.0;
        float en = max(kw * 0.1, 0.3);                          // pencerenin eni ve boyu (m)
        float boy = max(floor(kh * 0.25) * 0.2, 0.3);
        float px = (uv.x - kw * 2.0 - 0.5) * en;                // pencerenin ortasından
        float py = (uv.y - kh * 2.0) * boy;                     // denizlikten yukarı
        float sb = lerp(s, px, yer) - vs * g;
        float hb = p.y - V.y * g;
        float eb = lerp(hb, py - V.y * g + 0.55, yer);          // eşya denizliğin 55 cm altındaki zeminde durur
        int tk = (int)yer * (sd * 13 + (int)kw * 5 + (int)kh);
        float kx = floor(sb / 0.95 + 0.5 * yer);
        float ky = floor(eb / 1.15) * (1.0 - yer);
        float h = HS_K((int)kx, (int)ky + tk, 301);
        float h2 = HS_K((int)kx, (int)ky + tk, 302);
        float yumusak = mpp + 0.05;
        float es = HD_Bant(sb + 0.475 * yer - kx * 0.95, 0.10 + 0.2 * h2, 0.55 + 0.35 * h2, yumusak) * HD_Bant(eb - ky * 1.15, -0.1, 0.35 + 0.6 * h2 + 0.45 * yer, yumusak) * step(0.42, h);
        // lamba: pencerenin ortasında (yeri yoksa 2,3 metrede bir) bir ışık havuzu
        float lx = sb / 2.3;
        float l = lerp(lx - floor(lx) - 0.5, 1.2 * saturate(sb / max(en * 1.92, 2.4) + 0.5) - 0.6, yer);
        float ly = lerp(HS_N(floor(lx) * 3.7, hb * 0.55, 303) - 0.5, (py - V.y * g) / boy - 0.75, yer);
        float havuz = 1.0 - smoothstep(0.02, 0.32, l * l + ly * ly * 0.9);
        float parlak = 0.74 + 0.50 * havuz;
        isik = parlak * (1.0 - 0.34 * es);
        ic = lerp(c * (0.70 - 0.14 * es + 0.06 * havuz), c * isik * lerp(float3(1.0, 0.90, 0.78), float3(1.06, 1.05, 1.02), havuz), sicak);
        // iş yeri: katta bir tavan armatürü sırası, dipte koyulaşan salon
        float kt = hb / 3.6;
        kt = kt - floor(kt);
        float am = HD_Bant(kt * 3.6, 3.02, 3.14, mpp + 0.02) * HD_Bant(sb / 1.5 - floor(sb / 1.5), 0.14, 0.80, mpp + 0.02);
        ic = lerp(ic, c * (0.66 + 0.26 * kt - 0.10 * es) + float3(0.20, 0.20, 0.17) * am, isyeri);
        // perde: camın 12 cm arkasında, pencerenin iki yanında simetrik; ortadan hafif toplanmış. Tül bütün pencereyi örter
        float sc = px - vs / vn * 0.12;
        float ke = tur > 1.5 ? 0.13 : 0.20;
        float bel = (py / boy - 0.40) * 2.6;
        float pe = en * ke * (1.0 - 0.30 * saturate(1.0 - bel * bel)) + 0.02;
        float yan2 = 1.0 - HD_Bant(sc, pe - en * 0.5, en * 0.5 - pe, mpp + 0.01);
        float tul = step(2.5, tur);
        float perde = lerp(yan2, 0.62, tul) * step(0.5, tur) * yer * (1.0 - isyeri);
        float kiv = 1.0 + 0.13 * sin(abs(sc) * 52.0) * HS_Sonum(0.10, mpp);
        ic = lerp(ic, lerp(float3(0.60, 0.58, 0.62), c * float3(1.05, 1.0, 0.92), sicak) * kiv, perde * 0.85);
        isik = lerp(isik, 0.86 * kiv, perde);
    }
    float fr = 1.0 - vn;
    float yansi = 0.08 + 0.50 * fr * fr * fr;
    float3 gr = lerp(ufuk, gok, saturate(0.25 + 0.9 * HS_N(s * 0.22 + vs * 2.0, p.y * 0.45, 305)));
    float d = s * 0.78 + p.y * 0.62 - vs * 1.4;
    float df = d - floor(d / 2.7) * 2.7;
    float bant = HD_Bant(df, 0.30, 0.74, mpp) + 0.6 * HD_Bant(df, 0.88, 1.00, mpp);
    float3 son = lerp(ic, gr, saturate(yansi + 0.10 * isyeri + 0.15 * bant) * (1.0 - 0.6 * sicak));
    isik = lerp(1.0, isik, pay);
    return lerp(c, son, pay);
}

// Boyalı, plastik ve metal yüzeyde yumuşak parlaklık (yakında): yukarı yansıyan ışın göğü görür
float3 HD_Parla(int t, float3 c, float3 N, float3 V, float mpp, float3 gok)
{
    float g = t == HS_METAL ? 0.34 : (t == HS_PLASTIK ? 0.17 : (t == HS_BOYALI || t == HS_SUS ? 0.09 : (t == HS_DUZ ? 0.06 : 0.0)));
    HS_DAL if (g <= 0.0 || HD_Pay(mpp) <= 0.0) return c;
    float vn = saturate(N.x * V.x + N.y * V.y + N.z * V.z);
    float ry = 2.0 * vn * N.y - V.y;
    float fr = 1.0 - vn;
    float k = g * (0.35 * smoothstep(0.0, 0.7, ry) + 0.45 * smoothstep(0.80, 0.97, ry) + fr * fr * fr) * HD_Pay(mpp);
    if (t == HS_METAL) c *= lerp(1.0, 0.80 + 0.30 * smoothstep(-0.5, 0.4, ry), HD_Pay(mpp));
    return lerp(c, gok, saturate(k));
}

// ---------------------------------------------------------------- ekran geçişi (HedefCizgi.shader)
// HD_DERIN(x, y): x, y piksel ötenin derinliği (metre). Düz bir yüzeyde 1 / derinlik ekranda doğrusaldır: komşulardan yüzeyin eğimi
// çıkar, yüzeyin üstüne çıkan her örnek köşe demektir. Gürültü ve bulanıklaştırma gerekmez.
#ifdef HD_DERIN
#define HD_TEMAS_SAY 12
// x: temas gölgesi (0-1), y: dışbükey kenarda açık çizgi (0-1)
float2 HD_Temas(float c, float sol, float sag, float alt, float ust, float mpp)
{
    float ic = 1.0 / c;
    float a = 1.0 / sag - ic;
    float b = ic - 1.0 / sol;
    float gx = abs(a) < abs(b) ? a : b;
    a = 1.0 / ust - ic;
    b = ic - 1.0 / alt;
    float gy = abs(a) < abs(b) ? a : b;
    float odak = c / mpp;
    float egim = ic / sqrt(ic * ic + (gx * gx + gy * gy) * odak * odak);
    // dışbükey kenar: iki komşu da yüzeyin arkasına düşer; siluette (kontur çizilir) söner
    float ex = (2.0 * ic - 1.0 / sag - 1.0 / sol) * c * c / mpp;
    float ey = (2.0 * ic - 1.0 / ust - 1.0 / alt) * c * c / mpp;
    float e = max(ex, ey);
    float pah = smoothstep(0.45, 1.1, e) * (1.0 - smoothstep(3.0, 6.0, e)) * saturate((0.062 - mpp) / 0.025);

    float R = min(0.42 / mpp, 30.0);
    float ao = 0.0;
    HS_DAL if (R > 2.5)
    {
        // sıra karışık: ilk 5 örnek her uzaklıktan; hepsi yüzeyin üstündeyse (ekranın çoğu düz) kalan 7 okunmaz
        for (int i = 0; i < HD_TEMAS_SAY; i++)
        {
            if (i == 5 && ao <= 0.0) break;
            int k = (i * 5 + 2) % HD_TEMAS_SAY;
            float w = (float)k * 2.39996;
            float rr = sqrt(((float)k + 0.8) / (float)HD_TEMAS_SAY) * R;
            float ox = floor(cos(w) * rr + 0.5);
            float oy = floor(sin(w) * rr + 0.5);
            float ip = ic + gx * ox + gy * oy;
            if (ip < ic * 0.3) continue;
            float h = (1.0 / ip - HD_DERIN(ox, oy)) * egim;            // örneğin yüzeyden yüksekliği (metre)
            float q = saturate((h - 0.02) / (rr * mpp * 0.9 + 0.03));
            ao += q * (1.0 - smoothstep(0.7, 1.6, h)) * (1.25 - 0.75 * rr / R);
        }
        // tek örneğin çarptığı ince parça (direk, sandalye ayağı) yanında kopya gölge bırakmasın: köşe birkaç örneğe birden çarpar
        ao = saturate(max(ao - 0.8, 0.0) / (float)HD_TEMAS_SAY * 1.6) * saturate((R - 2.5) / 3.0);
    }
    return float2(ao, pah);
}

// Konturun gücü, öndeki yüzeyin arkasındaki boşluğa göre (metre). Eşikler yumuşak: çizgi kare kare yanıp sönmesin, basamak olmasın
// Yakında iç köşelerde ince ve silik (yüzey renginin koyusu), dış siluette daha belirgin ama uzaktakinden hafif
float HD_Kontur(float bosluk, float mpp)
{
    float uzak = 0.30 * smoothstep(0.08, 0.16, bosluk) + 0.20 * smoothstep(0.32, 0.48, bosluk);
    float yakin = 0.07 * smoothstep(0.05, 0.16, bosluk) + 0.09 * smoothstep(0.25, 0.70, bosluk) + 0.12 * smoothstep(0.80, 2.50, bosluk);
    return lerp(uzak, yakin, saturate((0.075 - mpp) / 0.035));
}

// Temas gölgesi ve pahın rengi (sRGB): siyah değil, mor-lacivert
float3 HD_TemasRenk(float3 s, float2 k)
{
    s *= lerp(float3(1.0, 1.0, 1.0), float3(0.60, 0.55, 0.72), k.x);
    return s * (1.0 + 0.08 * k.y);
}
#endif
#endif
