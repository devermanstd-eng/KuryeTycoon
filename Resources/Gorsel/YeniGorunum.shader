// Kurye Tycoon — yeni görünüm (u245 deneme): boyalı (fırça) resim efekti, bütün şehre
//  • Geçiş 0/1: Kuwahara filtresi (genelleştirilmiş, dört çeyrek). Her pikselin çevresi dört çeyreğe bölünür; rengi en az
//    değişen çeyreklerin ortalaması alınır. Düz yüzeyler fırça lekesi gibi birleşir, kenarlar keskin kalır (yağlı boya / guaj).
//    Geçiş 0 yüksek kalite (7×7), geçiş 1 hızlı (5×5).
//  • Geçiş 2: bitiriş. Renk (doygunluk, gölgeye mor-lacivert, parlağa sıcak ton), mürekkep kenarı (parlaklık farkından),
//    kâğıt / tuval dokusu, hafif vinyet.
//  • Ekran efektlerinden sonra YeniGorunum.cs çizer; arayüz (UI Toolkit) etkilenmez.
Shader "KuryeTycoon/YeniGorunum"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off
        ZTest Always
        Cull Off
        Blend Off

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

        float4 _YgTexel;        // x 1/genişlik, y 1/yükseklik, z genişlik, w yükseklik
        float _YgAdim;          // fırça örnek aralığı (piksel)
        float _YgGuc;           // boyanın gücü (0 kapalı, 1 tam)
        float4 _YgGolge;        // rgb gölge tonu, a güç
        float4 _YgParlak;       // rgb parlak tonu, a güç
        float4 _YgMurekkep;     // rgb mürekkep rengi, a güç
        float4 _YgDiger;        // x doygunluk, y kâğıt dokusu, z vinyet, w mürekkep kalınlığı (piksel)
        float4 _YgPalet;        // x palet uyumu, y koyu griyi laciverte çekme (yollar), z palet doygunluk tabanı, w doygunluk tavanı
        float4 _YgSis;          // rgb hava perspektifi rengi (gök), a gücü (uzakta güçlü)
        float4 _YgDerinSis;     // u269: x başlangıç (göz uzaklığı), y 1 / uzunluk, z en çok güç, w grileşme
        float4 _YgDerinRenk;    // u269: rgb pus rengi
        TEXTURE2D_X_FLOAT(_YgDerinlik);   // u269: kamera derinlik dokusu (YeniGorunum.cs bağlar)

        half3 Ornek(float2 uv) { return SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv).rgb; }

        float Parlaklik(half3 c) { return dot(c, half3(0.299, 0.587, 0.114)); }

        // Genelleştirilmiş Kuwahara: dört çeyreğin ortalaması, çeyreğin değişkenliğiyle ters ağırlıklı
        half4 Kuwahara(float2 uv, int R)
        {
            float3 m[4] = { float3(0,0,0), float3(0,0,0), float3(0,0,0), float3(0,0,0) };
            float3 s[4] = { float3(0,0,0), float3(0,0,0), float3(0,0,0), float3(0,0,0) };
            float n[4] = { 0, 0, 0, 0 };
            float2 adim = _YgTexel.xy * _YgAdim;
            [loop] for (int j = -R; j <= R; j++)
            {
                [loop] for (int i = -R; i <= R; i++)
                {
                    float3 c = Ornek(uv + float2(i, j) * adim);
                    float3 c2 = c * c;
                    if (i <= 0 && j <= 0) { m[0] += c; s[0] += c2; n[0] += 1; }
                    if (i >= 0 && j <= 0) { m[1] += c; s[1] += c2; n[1] += 1; }
                    if (i <= 0 && j >= 0) { m[2] += c; s[2] += c2; n[2] += 1; }
                    if (i >= 0 && j >= 0) { m[3] += c; s[3] += c2; n[3] += 1; }
                }
            }
            float3 toplam = 0;
            float agirlik = 0;
            [unroll] for (int k = 0; k < 4; k++)
            {
                float3 ort = m[k] / n[k];
                float3 deg = abs(s[k] / n[k] - ort * ort);
                float sigma = deg.r + deg.g + deg.b;
                float w = 1.0 / (1.0 + pow(sigma * 400.0, 2.0));
                toplam += ort * w;
                agirlik += w;
            }
            half3 boya = toplam / max(agirlik, 1e-5);
            half3 asil = Ornek(uv);
            return half4(lerp(asil, boya, _YgGuc), 1);
        }

        float Hash(float2 p)
        {
            p = frac(p * float2(123.34, 456.21));
            p += dot(p, p + 45.32);
            return frac(p.x * p.y);
        }

        float Gurultu(float2 p)
        {
            float2 i = floor(p), f = frac(p);
            float a = Hash(i), b = Hash(i + float2(1, 0)), c = Hash(i + float2(0, 1)), d = Hash(i + float2(1, 1));
            float2 u = f * f * (3.0 - 2.0 * f);
            return lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
        }

        float3 RgbHsv(float3 c)
        {
            float4 K = float4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
            float4 p = lerp(float4(c.bg, K.wz), float4(c.gb, K.xy), step(c.b, c.g));
            float4 q = lerp(float4(p.xyw, c.r), float4(c.r, p.yzx), step(p.x, c.r));
            float d = q.x - min(q.w, q.y);
            return float3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-5)), d / (q.x + 1e-5), q.x);
        }

        float3 HsvRgb(float3 c)
        {
            float3 p = abs(frac(c.xxx + float3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0);
            return c.z * lerp(float3(1, 1, 1), saturate(p - 1.0), c.y);
        }

        // Paletin tonları (0–1): sarı, turuncu, mercan, pembe, mor, gece mavisi, gök mavisi, turkuaz, nane, çimen
        static const float PaletTon[10] = { 0.125, 0.075, 0.02, 0.94, 0.74, 0.64, 0.57, 0.49, 0.42, 0.30 };

        float3 PaleteCek(float3 c)
        {
            float3 h = RgbHsv(c);
            float renkli = smoothstep(0.12, 0.35, h.y);              // griye dokunma
            float enYakin = h.x, enAz = 1.0;
            [unroll] for (int k = 0; k < 10; k++)
            {
                float d = abs(h.x - PaletTon[k]);
                d = min(d, 1.0 - d);
                if (d < enAz) { enAz = d; enYakin = PaletTon[k]; }
            }
            float hedef = enYakin;
            if (abs(hedef - h.x) > 0.5) hedef += hedef < h.x ? 1.0 : -1.0;   // tonun çember üstündeki kısa yolu
            float g = _YgPalet.x * renkli;
            h.x = frac(lerp(h.x, hedef, g));
            h.y = lerp(h.y, max(h.y, _YgPalet.z), g);
            float3 r = HsvRgb(h);
            // Koyu ve renksiz (asfalt, gölgedeki duvar): gece mavisine
            float koyuGri = (1.0 - smoothstep(0.08, 0.25, h.y)) * (1.0 - smoothstep(0.15, 0.5, h.z));
            r = lerp(r, r * float3(0.62, 0.66, 1.25) + float3(0.0, 0.0, 0.02), koyuGri * _YgPalet.y);
            return r;
        }

        half4 Bitir(float2 uv)
        {
            half3 c = Ornek(uv);

            // Mürekkep kenarı: parlaklık farkı (Sobel)
            float2 t = _YgTexel.xy * _YgDiger.w;
            float tl = Parlaklik(Ornek(uv + float2(-t.x,  t.y))), tc = Parlaklik(Ornek(uv + float2(0,  t.y))), tr = Parlaklik(Ornek(uv + float2(t.x,  t.y)));
            float ml = Parlaklik(Ornek(uv + float2(-t.x, 0))),                                                   mr = Parlaklik(Ornek(uv + float2(t.x, 0)));
            float bl = Parlaklik(Ornek(uv + float2(-t.x, -t.y))), bc = Parlaklik(Ornek(uv + float2(0, -t.y))), br = Parlaklik(Ornek(uv + float2(t.x, -t.y)));
            float gx = (tr + 2 * mr + br) - (tl + 2 * ml + bl);
            float gy = (tl + 2 * tc + tr) - (bl + 2 * bc + br);
            float kenar = smoothstep(0.08, 0.35, sqrt(gx * gx + gy * gy));
            c = lerp(c, c * _YgMurekkep.rgb, kenar * _YgMurekkep.a);

            // Palet: tonlar on renklik palete çekilir (Christmas XP / menüdeki gibi uyumlu renkler), asfalt gece mavisine
            c = PaleteCek(c);

            // Renk: doygunluk, gölgeye serin ton, parlağa sıcak ton (çarpma / ekran karışımı)
            float l = Parlaklik(c);
            c = lerp(l.xxx, c, _YgDiger.x);
            float golge = 1.0 - smoothstep(0.0, 0.45, l);
            c = lerp(c, c * (_YgGolge.rgb * 2.0), golge * _YgGolge.a);
            float parlak = smoothstep(0.55, 1.0, l);
            c = lerp(c, 1.0 - (1.0 - c) * (1.0 - _YgParlak.rgb * 0.5), parlak * _YgParlak.a);

            // Doygunluk tavanı: akşam ışığında her şeyin turuncuya boğulmasını önler (yumuşak sınır)
            float3 hsv = RgbHsv(saturate(c));
            float tavan = _YgPalet.w;
            hsv.y = hsv.y < tavan ? hsv.y : tavan + (1.0 - tavan) * (1.0 - exp(-(hsv.y - tavan) * 3.0)) * 0.35;
            c = HsvRgb(hsv);

            // u269: derinliğe göre hava perspektifi. Kameradan uzaklaştıkça renk grileşir ve soğuk, açık bir pusa döner:
            // uzak mahalleler geri çekilir, yakındaki ve ortadaki ayrıntı öne çıkar (uzaktan bakınca derinlik ve ölçek duygusu).
            if (_YgDerinSis.z > 0.001)
            {
                float ham = SAMPLE_TEXTURE2D_X_LOD(_YgDerinlik, sampler_PointClamp, uv, 0).r;
                float goz = LinearEyeDepth(ham, _ZBufferParams);
                float ds = (1.0 - exp(-max(goz - _YgDerinSis.x, 0.0) * _YgDerinSis.y)) * _YgDerinSis.z;
                float lg = Parlaklik(c);
                c = lerp(c, lerp(c, lg.xxx, _YgDerinSis.w), saturate(ds * 1.6));
                c = lerp(c, _YgDerinRenk.rgb, ds);
            }

            // u255: hava perspektifi: ekranın üstü (kameradan uzak taraf) gök rengine doğru hafifçe solar. Uzaktan bakınca
            // şehre derinlik verir; bütün harita aynı sertlikte olunca ayrıntı gürültü gibi okunuyordu.
            float sis = smoothstep(0.30, 1.05, uv.y) * _YgSis.a;
            c = lerp(c, _YgSis.rgb, sis);

            // Kâğıt / tuval dokusu: ince tane + geniş leke (ekran uzayında sabit, titreşmez)
            float2 px = uv * _YgTexel.zw;
            float tane = Hash(floor(px)) - 0.5;
            float leke = Gurultu(px / 90.0) * 0.6 + Gurultu(px / 23.0) * 0.4 - 0.5;
            c *= 1.0 + (tane * 0.5 + leke) * _YgDiger.y;

            // Vinyet
            float2 v = uv - 0.5;
            c *= 1.0 - dot(v, v) * _YgDiger.z * 1.6;
            return half4(saturate(c), 1);
        }
        ENDHLSL

        Pass
        {
            Name "BoyaYuksek"
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            half4 Frag(Varyings i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return Kuwahara(i.texcoord, 3); }
            ENDHLSL
        }

        Pass
        {
            Name "BoyaHizli"
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            half4 Frag(Varyings i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return Kuwahara(i.texcoord, 2); }
            ENDHLSL
        }

        Pass
        {
            Name "Bitiris"
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            half4 Frag(Varyings i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return Bitir(i.texcoord); }
            ENDHLSL
        }
    }
}
