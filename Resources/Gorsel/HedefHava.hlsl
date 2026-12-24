// Hedef şehirde havanın yerdeki ve binalardaki izi (Scripts/World/HedefHava.cs yazar; HedefToon.shader ve HedefCizgi.shader kullanır).
//  • Yüzey: ıslanma, su birikintisi, damla halkası, lekeli kuruma, gider akıntısı, kar örtüsü, tekerlek izi, kürünmüş kar, erime, kırağı,
//    dolu, yaprak ve çiçek yaprağı, çimde esinti, suda halka / dalga / kıyı buzu. Hepsi dünya konumundan ucuz gürültü, düz kademeli.
//  • Işık: kapalı havada gölgesiz ton, kayan bulut gölgesi, ıslak yerde lamba yansıması.
//  • Ekran (HedefCizgi): sis, günün tonu, şimşek, sıcak titremesi, güneş hüzmesi.
// Renkler sRGB; p: metre, y yukarı (HedefToon.hlsl ile aynı). HedefToon.hlsl'den SONRA eklenir. Bileşen kısaltması (.xz gibi) yok:
// aynı dosya önizleme çizerinde C++ olarak derlenir.
#ifndef KURYE_HEDEF_HAVA
#define KURYE_HEDEF_HAVA

float4 _HH_Su;        // ıslaklık, birikinti, yağmur, kuruma
float4 _HH_Kar;       // kar örtüsü, erime, kırağı, kıyı buzu
float4 _HH_Hava;      // rüzgâr, yer yaprağı, sis, gölgesizlik (kapalı gök)
float4 _HH_Zaman;     // görüntü saati (sn), yerdeki dolu, şimşek, kalite (0 düşük, 1 orta, 2 yüksek)
float4 _HH_Ruzgar;    // yön x, y, fırtına, sıcak
float4 _HH_Yaprak;    // çiçek yaprağı, tipi, kar yağışı, hava açık mı
float4 _HH_Gok;       // sRGB
float4 _HH_Ufuk;      // sRGB
float4 _HH_Bulut;     // gölgenin kayması (m), eşik, güç
float4 _HH_IzYer;     // iz dokusunun sol altı (m), 1 / boy, var mı
float4 _HH_Sis;       // sRGB
float4 _HH_Ton;       // ekran çarpanı (sRGB), gece 0-1
float4 _HH_Gece;      // gecenin çarpanı (doğrusal rgb), a: 1 geçerli
float4 _HH_Simsek;    // yeri (dünya x, y, yükseklik; m), parlama
float4 _HH_Huzme;     // güneş hüzmesi: ekranda yön x, y, güç, akış
float4 _HH_Kam;       // kameranın yeri (dünya, birim), odağa uzaklık (m)
float4 _HH_NehirYer;  // nehir dokusunun sol altı (m), 1 / en, 1 / boy

#ifndef HH_CPP
TEXTURE2D(_HH_Iz);
SAMPLER(sampler_HH_Iz);
TEXTURE2D(_HH_Nehir);
SAMPLER(sampler_HH_Nehir);

// İz dokusu (HedefHavaIz.cs): r tekerlek izi, g şeride yakınlık (1 ortası, 0 altı metre ötesi), b ağaç altı, a gidere yakınlık
float4 HH_IzOku(float x, float z)
{
    float2 k = float2((x - _HH_IzYer.x) * _HH_IzYer.z, (z - _HH_IzYer.y) * _HH_IzYer.z);
    if (_HH_IzYer.w < 0.5 || k.x < 0.0 || k.y < 0.0 || k.x > 1.0 || k.y > 1.0) return float4(0.0, 0.74, 0.0, 0.0);
    return SAMPLE_TEXTURE2D_LOD(_HH_Iz, sampler_HH_Iz, k, 0);
}

// Nehir dokusu: x kıyıya uzaklık (suda artı; m), y nehre yakınlık (0-1, geniş), z arazinin yüksekliği (m, kaba)
float3 HH_NehirOku(float x, float z)
{
    if (_HH_NehirYer.z <= 0.0) return float3(7.0, 0.0, 0.0);
    float4 d = SAMPLE_TEXTURE2D_LOD(_HH_Nehir, sampler_HH_Nehir, float2((x - _HH_NehirYer.x) * _HH_NehirYer.z, (z - _HH_NehirYer.y) * _HH_NehirYer.w), 0);
    return float3((d.x * 255.0 - 128.0) / 18.0, d.y, d.z * 51.0);
}

// Rüzgâr: ağaç tacı, çalı ve tente sallanır (bütün geçişlerde aynı; gölge ve kontur ayrılmasın). pw: dünya, po: yerel köşe.
// Şablonlar metredir (ölçek ~1/14, yukarı +Y): taç yükseldikçe çok sallanır. Birleşik çevrede yükseklik bilinmez: az sallanır.
float3 HH_Salla(float3 pw, float3 po, float tur)
{
    float r = _HH_Hava.x;
    bool yaprak = abs(tur - 11.0) < 0.5;
    if (r < 0.02 || (!yaprak && abs(tur - 13.0) > 0.5)) return pw;
    float4x4 m = UNITY_MATRIX_M;
    float olcek = length(float3(m._m00, m._m10, m._m20));
    float h = olcek < 0.5 ? po.y : 1.5;
    float guc = (yaprak ? 0.03 + 0.34 * saturate((h - 0.8) / 6.0) : 0.05) * r * r + 0.012 * r;      // metre
    float t = _HH_Zaman.x;
    float faz = dot(pw.xy, float2(1.9, 1.3));
    float yavas = sin(t * 1.7 + faz) * 0.6 + sin(t * 2.9 + faz * 1.7) * 0.4 + 0.55 * r;                 // rüzgâra yatık
    float titrek = sin(t * 7.3 + dot(pw, float3(31.0, 23.0, 37.0)));
    float2 kay = _HH_Ruzgar.xy * (guc * yavas) + float2(-_HH_Ruzgar.y, _HH_Ruzgar.x) * (guc * 0.22 * titrek);
    return pw + float3(kay, guc * 0.18 * titrek) / 14.0;
}
#endif

// Damla halkası: hücrede bir halka, büyüyüp söner. Dönen: çizginin gücü
float HH_Halka(float x, float z, float hucre, float hiz, int tohum, float mpp)
{
    float a = x / hucre;
    float b = z / hucre;
    int X = (int)floor(a);
    int Z = (int)floor(b);
    float faz = _HH_Zaman.x * hiz + HS_K(X, Z, tohum) * 7.0;
    int tur = (int)floor(faz);
    float t = faz - (float)tur;
    float ox = 0.26 + 0.48 * HS_K(X + tur * 31, Z, tohum + 1);
    float oz = 0.26 + 0.48 * HS_K(X, Z + tur * 17, tohum + 2);
    float dx = a - (float)X - ox;
    float dz = b - (float)Z - oz;
    float d = sqrt(dx * dx + dz * dz);
    float en = max(0.030, mpp / hucre * 0.8);
    float dis = saturate(1.0 - abs(d - t * 0.25) / en);
    float ic = saturate(1.0 - abs(d - t * 0.12) / en) * 0.6;
    return max(dis, ic) * (1.0 - t) * step(HS_K(X + tur, Z - tur, tohum + 3), 0.15 + _HH_Su.z * 0.50) * HS_Sonum(hucre * 0.22, mpp);
}

// Yaprak döküntüsü: hücrede bir yaprak (döndürülmüş elips, sapı koyu). Dönen: x kaplama, y tür (0-1), z sap / kenar koyuluğu
float3 HH_YaprakTane(float x, float z, float hucre, float oran, int tohum, float mpp)
{
    int X = (int)floor(x / hucre);
    int Z = (int)floor(z / hucre);
    float h = HS_K(X, Z, tohum);
    if (h > oran) return float3(0.0, 0.0, 0.0);
    float th = HS_K(X, Z, tohum + 1) * 6.283;
    float dx = x / hucre - (float)X - 0.5 + (HS_K(X, Z, tohum + 2) - 0.5) * 0.35;
    float dz = z / hucre - (float)Z - 0.5 + (HS_K(X, Z, tohum + 3) - 0.5) * 0.35;
    float a = dx * cos(th) + dz * sin(th);
    float b = dz * cos(th) - dx * sin(th);
    float r = 1.0 - (a * a * 11.0 + b * b * (34.0 + 26.0 * a));
    float k = smoothstep(0.0, 0.10 + mpp / hucre * 3.0, r);
    return float3(k, HS_K(X, Z, tohum + 4), max(1.0 - smoothstep(0.0, 0.035, abs(b)), 1.0 - smoothstep(0.10, 0.30, r)));
}

// Yüzeyin boyasına havanın izi. c: boya (sRGB), uv: yüzey metresi, N: normal (dünya, −Z yukarı), goz: kameraya yön (dünya),
// lit: gölge (0-1). yans: ıslak yüzeyde göğün rengi ve gücü (ışık tonundan sonra karışır). islakPay: ıslaklığın bu noktadaki gücü.
float3 HH_Yuzey(int t, int sd, float3 c, float3 p, float2 uv, float yukari, float gozYuk, float lit, float mpp, inout float4 yans, inout float islakPay)
{
    yans = float4(0.0, 0.0, 0.0, 0.0);
    islakPay = 0.0;
    if (_HH_Yaprak.w < 0.5 || t == HS_ISIK) return c;
    bool yol = t == HS_ASFALT;
    bool tas = t == HS_KALDIRIM || t == HS_PLAK || t == HS_PATIKA;
    bool zemin = yol || tas;
    bool cim = t == HS_CIM || t == HS_TARLA;
    bool cati = t == HS_ARDUVAZ || t == HS_KIREMIT || t == HS_DUZCATI;
    bool yer = zemin || cim;
    float kalite = _HH_Zaman.w;

    // ---------------------------------------------------------------- su yüzeyi
    if (t == HS_SU)
    {
        float3 nh = HH_NehirOku(p.x, p.z);
        if (nh.x < -2.0) nh.x = 1.2;            // nehir değil: çeşme, havuz, gölet
        // fırtınada rüzgârla koşan dalga sırtları ve beyaz köpük
        float dl = saturate(_HH_Hava.x * 1.3 - 0.35);
        if (dl > 0.01)
        {
            float a = p.x * _HH_Ruzgar.x + p.z * _HH_Ruzgar.y - _HH_Zaman.x * 1.6;
            float b = p.z * _HH_Ruzgar.x - p.x * _HH_Ruzgar.y;
            float s = HS_N(a * 0.55 + HS_N(b * 0.35, a * 0.12, 51) * 2.4, b * 0.13, 52);
            float g = HS_Sonum(0.9, mpp);
            if (s < 0.36) c *= lerp(1.0, 0.86, dl * g);
            float kop = smoothstep(0.80, 0.83, s) * smoothstep(0.50, 0.56, HS_N(a * 1.7, b * 1.1, 53)) * dl * g;
            c = lerp(c, float3(0.86, 0.90, 0.91), kop * 0.85);
        }
        c *= lerp(float3(1.0, 1.0, 1.0), float3(0.66, 0.72, 0.80), saturate(_HH_Kar.x * 1.5));       // karlı kıyılar arasında koyu, akan su
        float gk = (0.10 + 0.12 * _HH_Hava.w) * (1.0 - 0.6 * _HH_Kar.x);
        if (_HH_Su.z > 0.02 && kalite > 0.5)
        {
            float hk = HH_Halka(p.x, p.z, 1.9, 0.8, 61, mpp);
            if (kalite > 1.5) hk = max(hk, HH_Halka(p.x + 0.6, p.z + 0.4, 1.2, 1.1, 67, mpp));
            c = lerp(c, float3(0.80, 0.87, 0.90), hk * 0.75);
        }
        // kıyı buzu: kenarda büyüyen kırık levha, karla örtülür
        if (_HH_Kar.w > 0.02)
        {
            float k = _HH_Kar.w * 3.6 * (0.45 + HS_F(p.x * 0.22, p.z * 0.22, 71)) - nh.x;
            float buz = smoothstep(0.0, 0.12, k);
            float kir = smoothstep(0.06, 0.02, abs(HS_N(p.x * 0.7, p.z * 0.7, 73) - 0.5)) * HS_Sonum(0.3, mpp);
            float3 bz = lerp(float3(0.76, 0.85, 0.90), float3(0.93, 0.95, 0.98), saturate(_HH_Kar.x * 1.5 - 0.2));
            bz *= 1.0 - 0.14 * kir;
            if (k < 0.35) bz = float3(0.92, 0.96, 0.98);
            c = lerp(c, bz, buz * 0.94);
            gk *= 1.0 - buz;
        }
        yans = float4(lerp(_HH_Ufuk.x, _HH_Gok.x, gozYuk), lerp(_HH_Ufuk.y, _HH_Gok.y, gozYuk), lerp(_HH_Ufuk.z, _HH_Gok.z, gozYuk), gk);
        return c;
    }

    float ust = smoothstep(0.30, 0.45, yukari);
    bool yerli = yer || t == HS_YAPRAK;                // hareketli araçta ve duvarda desen yüzeyle gitsin
    float px = yerli ? p.x : uv.x + (float)sd * 1.7;
    float pz = yerli ? p.z + (yer ? 0.0 : p.y * 0.7) : uv.y;
    float4 iz = float4(0.0, 0.5, 0.0, 0.0);
    if (yer) iz = HH_IzOku(p.x, p.z);
    float surul = smoothstep(0.64, 0.80, iz.y);                     // araçların geçtiği şerit
    float dip = yol ? (1.0 - smoothstep(0.60, 0.68, iz.y)) * smoothstep(0.14, 0.28, iz.y) : 0.0;     // şerit ile bordür arası

    // ---------------------------------------------------------------- esinti (çim ve ekin): rüzgârla koşan açık bantlar
    if (cim)
    {
        float rz = saturate(_HH_Hava.x * 1.4 - 0.12);
        if (rz > 0.01)
        {
            float qx = p.x + _HH_Bulut.x * 3.0;
            float qz = p.z + _HH_Bulut.y * 3.0;
            float a = qx * _HH_Ruzgar.x + qz * _HH_Ruzgar.y;
            float b = qz * _HH_Ruzgar.x - qx * _HH_Ruzgar.y;
            float e = HS_N(a * 0.13 + HS_N(b * 0.09, a * 0.03, 81) * 1.5, b * 0.035, 82);
            c *= lerp(1.0, 1.09, smoothstep(0.62, 0.66, e) * rz);
            c *= lerp(1.0, 0.93, smoothstep(0.34, 0.30, e) * rz);
        }
        if (_HH_Ruzgar.w > 0.01 && t == HS_CIM)       // sıcak: kuruyan çim
        {
            float k = smoothstep(0.46, 0.50, HS_F(p.x * 0.09, p.z * 0.09, 84));
            c = lerp(c, float3(0.70, 0.66, 0.42), _HH_Ruzgar.w * (0.10 + 0.24 * k));
        }
    }

    // ---------------------------------------------------------------- yer yaprağı ve çiçek yaprağı
    if (yer && t != HS_TARLA && (_HH_Hava.y > 0.01 || _HH_Yaprak.x > 0.01) && ust > 0.5)
    {
        bool cicek = _HH_Yaprak.x > _HH_Hava.y;
        float bol = cicek ? _HH_Yaprak.x : _HH_Hava.y;
        float oran = bol * (iz.z * (cicek ? 0.95 : 1.15) + (cicek ? 0.0 : 0.05)) * (1.0 - 0.75 * iz.x);
        if (yol && !cicek) oran += bol * dip * 0.12;             // rüzgâr yaprağı bordür dibine yığar
        float yigin = HS_N(p.x * 0.55, p.z * 0.55, 90);
        oran *= 0.35 + 1.3 * yigin;
        float hc = cicek ? 0.22 : 0.36;
        float gor = HS_Sonum(hc * 0.5, mpp);
        float3 r0 = cicek ? float3(0.93, 0.72, 0.78) : float3(0.78, 0.47, 0.20);
        if (gor > 0.01 && kalite > 0.5)
        {
            for (int k = 0; k < 2; k++)
            {
                if (k == 1 && kalite < 1.5) break;
                float3 y = HH_YaprakTane(p.x + (float)k * 0.17, p.z + (float)k * 0.23, hc, oran, 91 + k * 9, mpp);
                float3 r = cicek ? (y.y < 0.5 ? r0 : float3(0.97, 0.86, 0.88))
                                 : (y.y < 0.35 ? r0 : (y.y < 0.62 ? float3(0.83, 0.62, 0.25) : (y.y < 0.85 ? float3(0.66, 0.34, 0.18) : float3(0.55, 0.44, 0.24))));
                c = lerp(c, r * (1.0 - 0.22 * y.z), y.x * gor);
            }
        }
        c = lerp(c, r0, saturate(oran) * 0.40 * (1.0 - gor));
    }

    // ---------------------------------------------------------------- ıslaklık
    float W = max(_HH_Su.x, _HH_Kar.y * saturate(_HH_Kar.x * 3.0) * 0.8);
    float su = 0.0;
    if (W > 0.004)
    {
        if (yer || cati || (yukari > 0.45 && t != HS_YAPRAK && t != HS_CAM))
        {
            // ıslanırken ince damla lekeleri, kururken geniş lekeler (kenarı koyu çizgili); tekerlek izi önce kurur
            float ince = HS_N(px * 3.1, pz * 3.1, 101) * 0.55 + HS_N(px * 0.9, pz * 0.9, 102) * 0.25;
            float genis = saturate((HS_F(px * 0.24, pz * 0.24, 103) - 0.24) / 0.52) * 0.86 + 0.04 + iz.x * 0.24 - dip * 0.30;
            float es = lerp(ince, genis, _HH_Su.w);
            float f = W - es;
            su = smoothstep(0.0, 0.035, f);
            float ara = smoothstep(-0.16, -0.12, f) * (1.0 - su) * _HH_Su.w;      // yarı nemli kademe
            float3 koyu = yol ? float3(0.66, 0.67, 0.75) : (tas ? float3(0.75, 0.74, 0.80) : (cim ? float3(0.87, 0.91, 0.89) : float3(0.80, 0.80, 0.86)));
            c *= lerp(float3(1.0, 1.0, 1.0), koyu, su);
            c *= lerp(1.0, 0.90, ara);
            float kenar = smoothstep(-0.030, -0.004, f) * (1.0 - smoothstep(0.010, 0.040, f)) * _HH_Su.w * HS_Sonum(0.4, mpp);
            c *= 1.0 - 0.10 * kenar;
        }
        else if (t == HS_TUGLA || t == HS_SIVA || t == HS_TAS || t == HS_AHSAP)
        {
            // duvar: eteğinde sıçrayan suyun koyuluğu, yukarıdan süzülen ince akıntı lekeleri
            float etek = 1.0 - smoothstep(0.0, 0.05, uv.y - 0.35 - 0.35 * HS_N(uv.x * 1.4, 2.0, sd));
            float akin = smoothstep(0.66, 0.70, HS_N(uv.x * 1.9 + (float)sd, uv.y * 0.16, 105));
            c *= lerp(float3(1.0, 1.0, 1.0), float3(0.84, 0.84, 0.90), W * saturate(etek + akin * 0.7));
        }
        else if (t == HS_YAPRAK) c *= lerp(float3(1.0, 1.0, 1.0), float3(0.90, 0.94, 0.94), W);

        // düz ıslak yüzeyde gök: birikinti dolu, çevresi hafif parlak
        bool duz = zemin || t == HS_DUZCATI;
        if (duz && yukari > 0.86)
        {
            float gokR = lerp(_HH_Ufuk.x, _HH_Gok.x, gozYuk);
            float gokG = lerp(_HH_Ufuk.y, _HH_Gok.y, gozYuk);
            float gokB = lerp(_HH_Ufuk.z, _HH_Gok.z, gozYuk);
            float h = HS_F(px * 0.25 + 3.0, pz * 0.25, 47);
            float esk = lerp(0.86, yol ? 0.655 : 0.690, _HH_Su.y) - dip * 0.060 + iz.x * 0.02;
            float g = h - esk;
            float gol = _HH_Su.y > 0.02 ? smoothstep(0.0, 0.006, g) : 0.0;
            float parla = su * (yol ? 0.13 : 0.08) * smoothstep(0.56, 0.59, HS_N(px * 0.55, pz * 0.22, 108)) * (1.0 - 0.6 * _HH_Su.w);
            float cz = (1.0 - smoothstep(0.004, 0.013, abs(g))) * HS_Sonum(0.25, mpp) * step(0.02, _HH_Su.y);
            c *= lerp(float3(1.0, 1.0, 1.0), float3(0.70, 0.69, 0.80), cz * 0.7);
            // yansımada bulut: açık ve koyu iki kademe
            float bl = HS_N(px * 0.42 - _HH_Bulut.x * 0.10, pz * 0.42 - _HH_Bulut.y * 0.10, 109);
            float ac = smoothstep(0.58, 0.61, bl);
            float ky = smoothstep(0.36, 0.33, bl);
            float yk = lerp(1.0, 1.13, ac) * lerp(1.0, 0.86, ky);
            float guc = max(parla, gol * 0.74);
            float hk = 0.0;
            if (_HH_Su.z > 0.02 && kalite > 0.5)
            {
                hk = HH_Halka(p.x, p.z, 0.62, 1.5, 111, mpp);
                if (kalite > 1.5) hk = max(hk, HH_Halka(p.x + 0.31, p.z + 0.27, 0.45, 1.9, 117, mpp));
                hk *= max(gol, su * 0.45);
            }
            yans = float4(gokR * yk + hk * 0.20, gokG * yk + hk * 0.19, gokB * yk + hk * 0.17, max(guc, hk * 0.62));
            islakPay = max(su * 0.55, gol);

            // gider: ızgaraya doğru akan ince su çizgileri
            if (yol && iz.w > 0.02)
            {
                // iz.w şerit boyunca ızgaraya doğru 0 → 1: çizgiler o yönde koşar
                float ak = frac(iz.w * 5.0 - _HH_Zaman.x * 0.8 + HS_N(p.x * 1.1, p.z * 1.1, 121) * 1.4);
                float cg = smoothstep(0.55, 0.62, ak) * (1.0 - smoothstep(0.84, 0.92, ak));
                float akis = saturate(_HH_Su.z * 2.0 + _HH_Kar.y * _HH_Kar.x) * HS_Sonum(0.2, mpp);
                yans = float4(yans.x + 0.10 * cg, yans.y + 0.10 * cg, yans.z + 0.10 * cg, max(yans.w, akis * lerp(0.22, 0.46, cg) * smoothstep(0.02, 0.10, iz.w)));
            }
        }
        else if (cati && yukari > 0.3) yans = float4(_HH_Ufuk.x, _HH_Ufuk.y, _HH_Ufuk.z, su * 0.10 * smoothstep(0.55, 0.60, HS_N(uv.x * 0.8, uv.y * 0.22, 113)));
    }

    // ---------------------------------------------------------------- kırağı: ince beyaz tül; güneş vuran yerde önce çözülür
    if (_HH_Kar.z > 0.01)
    {
        float tut = cim ? 1.0 : (cati ? 0.85 : (t == HS_YAPRAK ? 0.45 : (t == HS_CAM ? 0.9 : (yol ? 0.22 : 0.55))));
        float k = _HH_Kar.z * tut * lerp(1.0, 0.55 + 0.45 * _HH_Kar.z, saturate(lit));
        float n = HS_N(px * 0.8, pz * 0.8, 131) * 0.6 + HS_N(px * 6.0, pz * 6.0, 132) * 0.4;
        // yakında leke leke değil: ot uçlarında ve pürüzde ince kristal
        float yakin = HD_Pay(mpp);
        float gecis = lerp(0.10, 0.42, yakin);
        HS_DAL if (yakin > 0.0) n = lerp(n, 0.30 * HS_N(px * 0.8, pz * 0.8, 131) + 0.70 * HS_N(px * 23.0, pz * (cim ? 9.0 : 23.0), 133), yakin);
        float yuk = t == HS_CAM ? smoothstep(0.12, 0.25, yukari) : ust;
        float a = smoothstep(0.0, gecis, k - n * 0.75) * yuk;
        float b = smoothstep(0.0, gecis, k - 0.22 - n * 0.75) * yuk;
        c = lerp(c, float3(0.84, 0.89, 0.96), a * 0.34 + b * 0.24);
        yans.w *= 1.0 - a * 0.7;
    }

    // ---------------------------------------------------------------- yerde dolu taneleri
    if (_HH_Zaman.y > 0.01 && (yer || cati) && ust > 0.5)
    {
        float hc = 0.17;
        int X = (int)floor(px / hc);
        int Z = (int)floor(pz / hc);
        float dx = px / hc - (float)X - 0.5 + (HS_K(X, Z, 141) - 0.5) * 0.72;
        float dz = pz / hc - (float)Z - 0.5 + (HS_K(X, Z, 142) - 0.5) * 0.72;
        float gor = HS_Sonum(0.10, mpp);
        float tn = step(HS_K(X, Z, 143), _HH_Zaman.y * (0.30 + 0.35 * dip) * smoothstep(0.25, 0.75, HS_N(px * 0.9, pz * 0.9, 145)))
                 * (1.0 - smoothstep(0.10, 0.16, sqrt(dx * dx + dz * dz) - 0.05 * HS_K(X, Z, 144)));
        c = lerp(c, float3(0.93, 0.95, 0.98), max(tn * gor, _HH_Zaman.y * 0.13 * (1.0 - gor)));
    }

    // ---------------------------------------------------------------- kar
    if (_HH_Kar.x > 0.004)
    {
        float tut = yol ? 0.80 : (tas ? 0.90 : (t == HS_YAPRAK ? 0.78 : (t == HS_CAM ? 0.42 : (t == HS_DUZ || t == HS_SUS ? 0.88 : 1.0))));
        float n = HS_F(px * (yer ? 0.42 : 0.55), pz * (yer ? 0.42 : 0.55), 151);
        float ek = 0.0;
        if (yol)
        {
            // sürülen şerit: tekerlek izi asfalta iner, izlerin arası sulu kar, bordür dibi kürünmüş yığın
            tut = lerp(tut, 0.52, surul);
            tut -= iz.x * (1.30 - 0.20 * _HH_Yaprak.z);
            ek = dip * 0.45;
        }
        float a = _HH_Kar.x * 1.70 - (1.0 - tut) * 0.95 - (n - 0.20) * 1.70 + ek * _HH_Kar.x;     // az karda benek benek, tam karda bütün
        float yk = t == HS_YAPRAK ? smoothstep(0.30, 0.42, yukari + (n - 0.5) * 0.5) : smoothstep(0.38 - _HH_Kar.x * 0.10, 0.46 - _HH_Kar.x * 0.10, yukari);
        // uzakta benekler piksel altına iner: yerini ortalama örtüye bırakır
        float yakin = HS_Sonum(1.3, mpp);
        float ort = lerp(saturate(0.5 + (a + (n - 0.5) * 1.70) * 1.9), smoothstep(0.0, 0.05, a), yakin) * yk;
        float cz = smoothstep(-0.09, -0.02, a) * (1.0 - ort) * yk * HS_Sonum(0.25, mpp);
        float3 kr = float3(0.955, 0.962, 0.985);
        float d2 = HS_N(px * 0.75 + 9.0, pz * 0.75, 154);
        if (d2 > 0.60) kr = float3(0.900, 0.922, 0.972);
        if (a < 0.10 && yakin > 0.5) kr = float3(0.865, 0.892, 0.955);                       // örtünün ince kenarı
        if (yol)
        {
            // sürülen yol: gri-kahve sulu kar, iki kademe lekeli; yoğun yağışta biraz açılır ama yol hep seçilir
            float lk = smoothstep(0.50, 0.55, lerp(0.50, HS_N(p.x * 0.55, p.z * 0.55, 155), HS_Sonum(0.9, mpp)));
            float3 cvk = lerp(float3(0.550, 0.515, 0.500), float3(0.665, 0.635, 0.625), lk);
            cvk = lerp(cvk, float3(0.740, 0.735, 0.765), _HH_Yaprak.z * 0.45);
            kr = lerp(kr, cvk, surul);
            if (dip > 0.15)
            {
                // kürünmüş yığın: iri topaklar, altı mor gölgeli, yer yer yol çamuru
                float eg = HS_N(p.x * 0.85, p.z * 0.85, 156) - HS_N(p.x * 0.85 + 0.30, p.z * 0.85 + 0.26, 156);
                float3 yg = eg > 0.07 ? float3(0.985, 0.985, 0.99) : (eg < -0.08 ? float3(0.790, 0.812, 0.900) : float3(0.915, 0.930, 0.970));
                if (HS_N(p.x * 0.6, p.z * 0.6, 158) > 0.74) yg *= float3(0.93, 0.91, 0.90);
                float sinir = dip + (eg - 0.02) * 0.6;
                yg = lerp(float3(0.74, 0.76, 0.86), yg, smoothstep(0.30, 0.36, sinir));        // yığının eteğindeki gölge çizgisi
                kr = lerp(kr, yg, smoothstep(0.20, 0.24, sinir) * HS_Sonum(0.6, mpp));
            }
        }
        else if (tas)                                    // kaldırım: yürünen yer basılmış, bahçe ve çatıdan bir kademe koyu
            kr = lerp(kr * float3(0.945, 0.945, 0.955), float3(0.795, 0.790, 0.810), smoothstep(0.56, 0.60, HS_N(p.x * 0.42, p.z * 0.42, 159)) * 0.75);
        kr = lerp(kr, float3(0.80, 0.83, 0.89), _HH_Kar.y * 0.40 * (1.0 - smoothstep(0.05, 0.30, a)));     // erirken kenarı cıvık
        kr *= lerp(float3(1.0, 1.0, 1.0), float3(0.895, 0.935, 1.02), saturate(lit) * (1.0 - _HH_Hava.w));       // güneşte sararıp yanmasın
        c = lerp(c, c * float3(0.72, 0.72, 0.86), cz * 0.65);
        c = lerp(c, kr, ort);
        yans.w *= 1.0 - ort;
        islakPay *= 1.0 - ort;
    }
    return c;
}

// Kapalı havada ton: keskin güneş gölgesi yerine yumuşak, soğuk gök ışığı. ton: HS_Ton sonucu
float3 HH_Ton(int t, float3 ton, float yukari, float ndl, float lit, float durt, float kuytu)
{
    float o = _HH_Hava.w;
    if (o < 0.01 || t == HS_ISIK || t == HS_LAMBA) return ton;
    float g = saturate((lit - 0.5) / 0.12 + 0.5);
    float3 k;
    if (t == HS_YAPRAK)
    {
        float u = yukari * 0.9 + ndl * 0.25 + durt * 0.55;
        k = lerp(lerp(float3(0.66, 0.64, 0.74), float3(0.84, 0.83, 0.87), smoothstep(-0.12, -0.08, u)), float3(1.02, 1.00, 0.98), smoothstep(0.38, 0.42, u));
    }
    else
    {
        float3 yan = lerp(float3(0.78, 0.76, 0.84), float3(0.90, 0.885, 0.92), smoothstep(-0.02, 0.02, ndl));
        k = lerp(yan, float3(1.02, 1.00, 0.985), smoothstep(0.42, 0.50, yukari));
        k *= lerp(1.0, 0.93, (1.0 - g) * smoothstep(0.42, 0.50, yukari));             // çok hafif gök gölgesi
        k *= lerp(float3(1.0, 1.0, 1.0), float3(0.84, 0.81, 0.90), smoothstep(0.42, 0.48, kuytu));
    }
    if (t == HS_CAM) k = lerp(k, float3(0.95, 0.95, 0.98), 0.45);
    return lerp(ton, k, o);
}

// Gündüzün ve gecenin çarpanı (doğrusal); gece: mor-lacivert, az doygun; duvarın, çatının, çimin kendi rengi okunur kalır
float3 HH_GeceCarp(float gece, float lit)
{
    float3 g = _HH_Gece.w > 0.5 ? float3(_HH_Gece.x, _HH_Gece.y, _HH_Gece.z) : float3(0.30, 0.34, 0.50);
    g *= lerp(float3(1.0, 1.0, 1.0), float3(0.80, 0.87, 1.12), saturate(lit) * (1.0 - _HH_Hava.w));      // ay ışığı güneş gibi sarı değil
    // gündüz güneş vuran yüz: toon kademesinin sarısı biraz geri alınır, beyaz duvar beyaza yakın kalır (gölge mor kalır)
    float3 gun = lerp(float3(1.0, 1.0, 1.0), float3(0.955, 0.985, 1.16), saturate(lit) * (1.0 - _HH_Hava.w));
    return lerp(gun, g, saturate(gece));
}

// Işıyan yüzey (pencere, vitrin, lamba). GeceIsiklari'nın ışıma rengi yalnız rengin türünü söyler; parlaklık burada sınırlı tutulur
// (1'i aşınca ton eşleme sıcak sarıyı beyaza çeviriyordu). Pencere pencere değişir: bir kısmı kapalı, kalanı kehribar ile saman
// sarısı arasında. d: ışıksız renk (doğrusal), e: ışıma (doğrusal), kokX, kokZ: nesnenin yeri (m). Dönen: doğrusal renk.
float3 HH_Isima(int t, int sd, float3 d, float3 e, float yukari, float kokX, float kokZ)
{
    float m = max(e.x, max(e.y, e.z));
    if (m < 0.02) return d;
    float3 r = e / m;
    if (t == HS_CAM)
    {
        float3 sonuk = float3(0.0115, 0.0110, 0.0250);                       // ışığı kapalı cam
        if (yukari > 0.30) return sonuk;                                      // çatı penceresi, güneş paneli
        int k = sd * 31 + (int)floor(kokX * 1.7);
        int q = (int)floor(kokZ * 1.7);
        float h = HS_K(k, q, 211);
        float h2 = HS_K(k, q, 212);
        if (r.z >= r.x)                                                       // televizyon (mavi) ya da ofis (beyaz)
        {
            if (r.x < 0.7) return float3(0.16, 0.24, 0.48) * min(m, 1.0);
            return h < 0.40 ? sonuk : lerp(float3(0.80, 0.62, 0.36), float3(0.72, 0.68, 0.56), h2) * (0.55 + 0.30 * h);
        }
        if (r.y > 0.88) return float3(1.02, 0.70, 0.36) * (0.80 + 0.22 * h2) * min(m, 1.0);     // vitrin
        if (h < 0.36) return sonuk;
        float3 kehribar = float3(1.00, 0.44, 0.105);
        float3 saman = float3(1.00, 0.64, 0.235);
        return lerp(kehribar, saman, h2) * (0.50 + 0.52 * HS_K(k, q, 213)) * min(m, 1.0);
    }
    if (t == HS_LAMBA || t == HS_ISIK) return lerp(r, float3(1.00, 0.68, 0.34), 0.6) * min(m, 1.5);
    return d + r * (min(m, 1.2) * 0.55);
}

// Kayan bulut gölgesi (çarpan)
float3 HH_BulutGolge(float3 p)
{
    if (_HH_Bulut.w < 0.01) return float3(1.0, 1.0, 1.0);
    float n = HS_FEsik((p.x + _HH_Bulut.x) * 0.0085 + 5.0, (p.z + _HH_Bulut.y) * 0.0085 + 9.0, 21, _HH_Bulut.z, _HH_Bulut.z + 0.012);
    return lerp(float3(1.0, 1.0, 1.0), float3(0.80, 0.775, 0.87), smoothstep(_HH_Bulut.z, _HH_Bulut.z + 0.012, n) * _HH_Bulut.w);
}

// Sokak lambasının havuzu: dipte sıcak, dışarı doğru yumuşakça söner (kenar çizgisi yok). e: ışığın geliş açısı × uzaklık payı.
// Çağıran, lambaların payını toplamaz, en büyüğünü alır: iki havuz üst üste binince leke olmaz.
float HH_LambaPay(float e, float3 p)
{
    float k = e * (1.0 + (HS_N(p.x * 0.8, p.z * 0.8, 177) - 0.5) * 0.10);
    return smoothstep(0.0, 1.9, k) * 1.9 + smoothstep(1.6, 4.5, k) * 1.2;
}

// Islak yerde lambanın yansıması: kameraya uzayan, kademeli, kırık ışık. L, V: ışığa ve kameraya yön (dünya, −Z yukarı)
float HH_IslakIsik(float islakPay, float3 p, float3 L, float3 V)
{
    if (islakPay < 0.02) return 0.0;
    float l = max(sqrt(L.x * L.x + L.y * L.y), 1e-3);
    float v = max(sqrt(V.x * V.x + V.y * V.y), 1e-3);
    float a = -(L.x * V.x + L.y * V.y) / (l * v);                                   // ışık kameranın karşısında mı
    float e = abs(L.z - V.z);                                                          // yükseklik uyumu: gevşek (uzayan iz)
    float kir = (HS_N(p.x * 2.2, p.z * 2.2, 171) - 0.5) * 0.16;
    float k = smoothstep(0.955, 0.970, a + kir * 0.35) * smoothstep(0.62, 0.50, e + kir);
    float cek = smoothstep(0.988, 0.993, a + kir * 0.10) * smoothstep(0.44, 0.32, e + kir);
    return (k * 0.35 + cek * 0.65) * islakPay;
}

// ---------------------------------------------------------------------------------------------------------------- ekran (HedefCizgi)

// Sis: yere yakın tabaka (çatılar üstünde kalır), nehirde ve çukurda yoğun, uzağa doğru artan pus. Dört yumuşak kademe.
float HH_SisPayi(float3 p, float uzak)
{
    float m = _HH_Hava.z;
    if (m < 0.01) return 0.0;
    float3 nh = HH_NehirOku(p.x, p.z);
    float h = max(p.y - nh.z, 0.0);
    float n = HS_F((p.x + _HH_Bulut.x) * 0.010, (p.z + _HH_Bulut.y) * 0.010 + h * 0.03, 181);
    float alcak = saturate(1.0 - h / (7.0 + 9.0 * m)) * saturate((n - 0.32) * 2.8 + nh.y * 0.30 + (m - 0.5) * 0.4);
    float f = m * (0.10 + 0.60 * alcak + 0.14 * nh.y * saturate(1.0 - h / 14.0)) + saturate(uzak - 0.80) * (0.75 * m + 0.35 * _HH_Yaprak.y);
    float k = saturate(f) * 5.0;
    float i = floor(k);
    return min((i + smoothstep(0.30, 0.70, k - i)) / 5.0, 0.76);
}

// s: ekran rengi (sRGB), p: noktanın yeri (m, y yukarı), uzak: kameraya uzaklık / odağa uzaklık, u, v: ekran (0-1, sol alt)
float3 HH_Ekran(float3 s, float3 p, float uzak, float u, float v)
{
    // gece ışıyan yer (pencere, lamba, far) ekran tonundan etkilenmez: karanlıkta parlak kalan yalnız onlar
    float isik = _HH_Ton.w * smoothstep(0.62, 0.86, max(s.x, max(s.y, s.z)));
    s *= lerp(float3(_HH_Ton.x, _HH_Ton.y, _HH_Ton.z), float3(1.0, 1.0, 1.0), isik);
    float f = HH_SisPayi(p, uzak);
    // tipi: savrulan karın süpürdüğü beyaz bantlar
    if (_HH_Yaprak.y > 0.01)
    {
        float a = p.x * _HH_Ruzgar.x + p.z * _HH_Ruzgar.y + (_HH_Bulut.x * _HH_Ruzgar.x + _HH_Bulut.y * _HH_Ruzgar.y) * 3.0;
        float b = p.z * _HH_Ruzgar.x - p.x * _HH_Ruzgar.y;
        float sv = HS_N(a * 0.030 + HS_N(b * 0.05, a * 0.01, 191), b * 0.085, 192);
        f = max(f, _HH_Yaprak.y * (0.16 + 0.26 * smoothstep(0.55, 0.62, sv)));
    }
    s = lerp(s, float3(_HH_Sis.x, _HH_Sis.y, _HH_Sis.z), f * (1.0 - 0.55 * isik));
    if (_HH_Huzme.z > 0.004)
    {
        // güneşten gelen geniş, yumuşak hüzmeler: ekranın güneş yanında güçlü, karşıya doğru söner
        float a = (u - 0.5) * _HH_Huzme.x + (v - 0.5) * _HH_Huzme.y;
        float b = (u - 0.5) * _HH_Huzme.y - (v - 0.5) * _HH_Huzme.x;
        float acik = b / (1.35 - a);
        float h = smoothstep(0.50, 0.56, HS_N(acik * 5.0 + _HH_Huzme.w, 3.0, 195)) * 0.6 + smoothstep(0.52, 0.60, HS_N(acik * 11.0 - _HH_Huzme.w * 1.6, 7.0, 196)) * 0.4;
        s += float3(1.0, 0.86, 0.62) * (h * _HH_Huzme.z * saturate(a * 1.3 + 0.55));
    }
    if (_HH_Simsek.w > 0.004)
    {
        float dx = p.x - _HH_Simsek.x;
        float dz = p.z - _HH_Simsek.y;
        float y = 0.55 + 0.45 / (1.0 + (dx * dx + dz * dz) / 14400.0);
        s = lerp(s, saturate(s * float3(1.52, 1.55, 1.60) + float3(0.08, 0.09, 0.12)), saturate(_HH_Simsek.w * y));
    }
    return s;
}

// Sıcak havada asfaltın üstündeki titreme: okuma noktasının kayması (piksel). yolda: iz dokusunun g kanalı
float HH_Titreme(float px, float py, float yolda)
{
    float a = HS_N(px * 0.035, py * 0.16 - _HH_Zaman.x * 2.6, 201) - 0.5;
    return a * 3.4 * _HH_Ruzgar.w * smoothstep(0.64, 0.80, yolda);
}
#endif
