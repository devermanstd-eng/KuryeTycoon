// Araç kiri (Scripts/World/AracKiri.cs): toz ve çamur lekeleri. HedefToon (trafik araçları) ve GarajToon (kuryenin arabası, bisikleti)
// ikisi de bunu çağırır. Koordinat ARACIN KENDİSİNDE, metre: x arkaya artı (burun eksi), y yukarı (teker altı 0), z yana.
// Böylece leke araçla birlikte gider, yolun üstünde kaymaz. Bütün renk hesabı sRGB'de. Özellik sıfırken hiç çağrılmaz.
#ifndef KURYE_HEDEF_KIR
#define KURYE_HEDEF_KIR

float KR_K(int x, int y, int s)
{
    uint h = (uint)x * 374761393u + (uint)y * 668265263u + (uint)s * 2246822519u;
    h = (h ^ (h >> 13)) * 1274126177u;
    h ^= h >> 16;
    return (float)(h & 0xFFFFFFu) / 16777216.0;
}

float KR_N(float x, float y, int s)
{
    int X = (int)floor(x);
    int Y = (int)floor(y);
    float a = x - (float)X;
    float b = y - (float)Y;
    a = a * a * (3.0 - 2.0 * a);
    b = b * b * (3.0 - 2.0 * b);
    return lerp(lerp(KR_K(X, Y, s), KR_K(X + 1, Y, s), a), lerp(KR_K(X, Y + 1, s), KR_K(X + 1, Y + 1, s), a), b);
}

// c: yüzeyin boyası (sRGB). q: araçta konum (m). nx: araçta normalin x'i (ön cam eksi). kir: 0-1. mpp: pikselin metresi
// tur: 0 gövde, 1 cam, 2 far, 3 stop, 4 ışıklı tabela. dF, dR: ön ve arka dingilin x'i; boy: araç boyu; camA, camU: ön camın alt ve üst yüksekliği (yoksa 0)
float3 KR_Boya(float3 c, float3 q, float nx, float kir, float mpp, int tur, float dF, float dR, float boy, float camA, float camU)
{
    float yari = boy * 0.5;
    float r = boy > 7.3 ? 0.50 : 0.33;                    // teker yarıçapı (yaklaşık)
    float buyuk = boy > 5.6 ? 1.35 : 1.0;                 // kamyon ve otobüste kuşak daha yüksek
    float u = q.x + q.z * 0.63;                           // yan, ön / arka ve üst yüzün hepsinde iki yönde değişen düzlem
    float v = q.y + q.z * 0.60;

    // leke deseni: iri ve ufak, hafif yatay uzun (yolda savrulur); uzakta ortalamaya söner
    float n = KR_N(u * 1.7, v * 3.1, 5) * 0.58 + KR_N(u * 4.9 + 3.0, v * 7.3, 6) * 0.42;
    float sonum = saturate((0.30 / max(mpp, 1e-5) - 1.2) / 2.5);
    n = lerp(0.5, n, sonum);

    // nereye ne kadar: alt gövde kuşağı, çamurluk çevresi ve arkasına savrulan iz, aracın arkası, biraz da burnun altı
    float alt = saturate(1.0 - (q.y - 0.18) / ((0.40 + 0.45 * kir) * buyuk));
    float2 on = float2(q.x - dF, q.y - r);
    float2 ar = float2(q.x - dR, q.y - r);
    float uz = max(on.x, 0.0);                            // tekerin arkasına doğru uzar
    float d1 = sqrt((on.x - uz * 0.45) * (on.x - uz * 0.45) + on.y * on.y);
    uz = max(ar.x, 0.0);
    float d2 = sqrt((ar.x - uz * 0.45) * (ar.x - uz * 0.45) + ar.y * ar.y);
    float camurluk = saturate(1.0 - (min(d1, d2) - r) / (0.34 * buyuk));
    float kuyruk = smoothstep(yari - 0.55, yari - 0.10, q.x) * saturate(1.0 - (q.y - 0.55) / (1.05 * buyuk));
    float burun = smoothstep(yari - 0.45, yari - 0.10, -q.x) * saturate(1.0 - (q.y - 0.30) / 0.45);
    float yer = max(max(alt * 0.85, camurluk), max(kuyruk * 0.95, burun * 0.6));

    float toz = kir * (0.42 + 0.95 * yer) + (n - 0.5) * 0.62;
    float camur = kir * 1.12 * yer + (n - 0.5) * 0.85;
    float kenar = 0.025 + saturate(mpp * 1.5) * 0.25;     // toon: keskin sınır, uzakta yumuşar
    float t1 = smoothstep(0.36 - kenar, 0.36 + kenar, toz);
    float t2 = smoothstep(0.74 - kenar, 0.74 + kenar, toz);
    float cm = smoothstep(0.60 - kenar, 0.60 + kenar, camur);
    float gir = saturate(kir * 6.0);                      // yeni yıkanmış araçta desen birden çıkmasın
    float3 tozR = float3(0.690, 0.625, 0.530);
    float3 camurR = float3(0.405, 0.335, 0.275);
    float3 camurR2 = float3(0.490, 0.415, 0.340);

    if (tur == 1)
    {
        // cam: ince toz tabakası; ön camda iki silecek yayının içi temiz
        float film = (0.30 * t1 + 0.22 * t2) * gir;
        if (nx < -0.25 && camU > camA + 0.05 && q.x < yari * 0.75)
        {
            // cam yatıksa yüzey boyu yükseklikten uzun: camın düzleminde ölçülür
            float s = (q.y - camA) / max(-nx, 0.35);
            float R = (camU - camA) / max(-nx, 0.35) * 0.90;
            float en = R * 0.62;
            float a1 = sqrt((q.z - en * 1.05) * (q.z - en * 1.05) + s * s);
            float a2 = sqrt((q.z + en * 0.45) * (q.z + en * 0.45) + s * s);
            float ic = max(1.0 - smoothstep(R - 0.03, R, a1), 1.0 - smoothstep(R - 0.03, R, a2)) * smoothstep(0.02, 0.05, s);
            float iz = smoothstep(R - 0.09, R - 0.05, min(a1, a2)) * ic;   // sileceğin ittiği ince kenar izi
            film = lerp(max(film, 0.46 * saturate((kir - 0.12) * 3.0)), 0.18 * iz * saturate(kir * 2.0), ic);
        }
        return lerp(c, tozR, saturate(film));
    }
    float kisik = tur >= 2 ? 0.45 : 1.0;                  // far ve stop: sürücü siler, ışık kaybolmasın
    c = lerp(c, tozR, saturate(0.36 * t1 + 0.24 * t2) * gir * kisik);
    float3 cr = n > 0.62 ? camurR2 : camurR;
    c = lerp(c, cr, cm * 0.86 * gir * kisik);
    return c;
}
#endif
