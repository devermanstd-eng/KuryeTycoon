// Hedef şehir konturu (Scripts/World/GarajStil.cs, HedefSehir açıkken): derinlik sıçramasında ince mor-lacivert kalem çizgisi
// (Tools/HedefSehir~/render.cpp > outline). 1 / derinlik düz bir yüzeyde ekranda doğrusaldır: ikinci fark yalnız gerçek kenarda büyür,
// eğik zemin ve çatılar çizilmez. Çizgi yalnız öndeki nesnenin kenarına düşer (bir piksel); uzakta söner.
// Aynı geçişte temas gölgesi ve dışbükey kenarların açık pahı (HedefDetay.hlsl > HD_Temas; URP'nin SSAO'su yerine): gürültüsüz, mor-lacivert.
// Aynı geçişte havanın ekran etkisi (HedefHava.hlsl > HH_Ekran): saatin ve havanın ışık tonu, sis, tipi, güneş hüzmesi, şimşek, sıcak titremesi.
// Noktanın dünyadaki yeri derinlikten ve HedefHava.KameraYaz'ın verdiği ışınlardan bulunur (yalnız şehir kamerasında).
Shader "KuryeTycoon/HedefCizgi"
{
    Properties
    {
        _Guc ("Çizgi gücü", Range(0, 2)) = 1
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off

        Pass
        {
            Name "HedefCizgi"
            HLSLPROGRAM
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            float _Guc;
            float4 _Firca;                              // fırça efekti (GarajStil): kenar kayması px, gren, gece tonu, tohum; 0 kapalı
            #include "FircaDesen.hlsl"
            float _HD_Temas;                            // GrafikKalitesi: temas gölgesi 1 açık, 0 kapalı

            // Metre cinsinden göz derinliği (1 birim = 14 m)
            float DerinHam(float h)
            {
                float d;
                if (unity_OrthoParams.w > 0.5)
                {
                    #if UNITY_REVERSED_Z
                        d = lerp(_ProjectionParams.z, _ProjectionParams.y, h);
                    #else
                        d = lerp(_ProjectionParams.y, _ProjectionParams.z, h);
                    #endif
                }
                else d = LinearEyeDepth(h, _ZBufferParams);
                return d * 14.0;
            }

            float Derin(float2 uv) { return DerinHam(SampleSceneDepth(uv)); }

            // HD_Temas'ın okuduğu komşu: piksel numarasıyla (türev istemez, dal ve döngü içinde okunabilir)
            static int2 dPiksel, dSon;
            float DerinKomsu(float x, float y)
            {
                return DerinHam(LoadSceneDepth((uint2)clamp(dPiksel + int2((int)x, (int)y), int2(0, 0), dSon)));
            }
            #define HD_DERIN(x, y) DerinKomsu(x, y)
            #include "HedefToon.hlsl"
            #include "HedefDetay.hlsl"
            #include "HedefHava.hlsl"
            TEXTURE2D(_HV_BulutMaske); SAMPLER(sampler_HV_BulutMaske);     // bulutun örttüğü yer (HavaVfx.cs)
            float4 _HH_Isin0, _HH_IsinX, _HH_IsinY;     // sol alt köşenin ışını, ekran boyunca sağa ve yukarı (HedefHava.KameraYaz)

            // Öndeki pikselin arkasındaki boşluk (metre): iki komşunun ortalamasından ne kadar önde
            float Bosluk(float c, float a, float b)
            {
                if (unity_OrthoParams.w > 0.5) return (a + b) * 0.5 - c;
                return (1.0 / c - 0.5 / a - 0.5 / b) * c * c;
            }

            half4 frag (Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 uv = i.texcoord;
                float2 t = 1.0 / _ScaledScreenParams.xy;      // çizilen doku (çözünürlük ölçeği küçükken ekrandan küçük)
                // fırça: kenar dalgası. Renk pikseller arasından, derinlik en yakın pikselden okunur
                float2 px = uv * _ScreenParams.xy;
                float2 renkUV = uv;
                if (_Firca.x > 0.0)
                {
                    float2 q = (px + FD_Kay(px, _Firca.w, _Firca.x)) * (_ScaledScreenParams.xy / _ScreenParams.xy) - 0.5;
                    renkUV = clamp((floor(q) + 0.5 + smoothstep(0.2, 0.8, frac(q))) * t, 0.5 * t, 1.0 - 0.5 * t);
                    uv = clamp((floor(q + 0.5) + 0.5) * t, 0.5 * t, 1.0 - 0.5 * t);
                }
                float c = Derin(uv);
                float bulut = saturate(SAMPLE_TEXTURE2D_LOD(_HV_BulutMaske, sampler_HV_BulutMaske, renkUV, 0).r), acikYer = 1.0 - bulut;
                float cHava = c;                // sis ve ışık bulutun kendi yüksekliğinde hesaplanır: altındaki binanın izi çıkmaz
                // dünyadaki yer (metre, y yukarı): perspektifte ışın derinlikle, ortografikte ekranla açılır
                bool hava = _HH_Yaprak.w > 0.5 && _HH_Kam.w > 0.0;
                float3 dn = float3(0.0, 0.0, 0.0);
                if (hava)
                {
                    float3 isin = _HH_Isin0.xyz + _HH_IsinX.xyz * uv.x + _HH_IsinY.xyz * uv.y;
                    if (bulut > 0.0 && unity_OrthoParams.w < 0.5 && isin.z > 0.01)
                        cHava = lerp(c, min(c, max(0.0, -11.0 - _HH_Kam.z) / isin.z * 14.0), smoothstep(0.05, 0.6, bulut));
                    float d = cHava / 14.0;
                    float yay = unity_OrthoParams.w > 0.5 ? 1.0 : d;
                    float3 w = _HH_Kam.xyz + _HH_Isin0.xyz * d + (_HH_IsinX.xyz * uv.x + _HH_IsinY.xyz * uv.y) * yay;
                    dn = float3(w.x, -w.z, w.y) * 14.0;
                }
                float2 okuma = renkUV;
                if (hava && _HH_Ruzgar.w > 0.01 && _HH_Zaman.w > 0.5)
                    okuma.x = clamp(renkUV.x + HH_Titreme(uv.x / t.x, uv.y / t.y, HH_IzOku(dn.x, dn.z).g) * t.x, 0.5 * t.x, 1.0 - 0.5 * t.x);
                half4 renk = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, okuma);
                float dSag = Derin(uv + float2(t.x, 0.0));
                float dSol = Derin(uv - float2(t.x, 0.0));
                float dUst = Derin(uv + float2(0.0, t.y));
                float dAlt = Derin(uv - float2(0.0, t.y));
                // pikselin metresi büyüdükçe söner
                float mpp = unity_OrthoParams.w > 0.5 ? unity_OrthoParams.y * 2.0 * 14.0 * t.y : c * 2.0 * t.y / max(abs(UNITY_MATRIX_P._m11), 1e-4);
                float ol = HD_Kontur(max(Bosluk(c, dSag, dSol), Bosluk(c, dUst, dAlt)), mpp);
                ol *= saturate((0.60 - mpp) / 0.35) * _Guc * acikYer;
                float3 s = LinearToSRGB(saturate(renk.rgb));
                float3 fazla = max((float3)renk.rgb - 1.0, 0.0);           // lamba ve pencere parlaklığı (ışıma) korunur
                if (_HD_Temas > 0.5 && unity_OrthoParams.w < 0.5)
                {
                    dSon = (int2)_ScaledScreenParams.xy - 1;
                    dPiksel = (int2)(uv * _ScaledScreenParams.xy);
                    s = lerp(s, HD_TemasRenk(s, HD_Temas(c, dSol, dSag, dAlt, dUst, mpp)), acikYer);
                }
                s = lerp(s, s * float3(0.32, 0.28, 0.42), saturate(ol));
                if (hava)
                {
                    s = HH_Ekran(s, dn, cHava / _HH_Kam.w, uv.x, uv.y);
                    if (_Firca.y > 0.0) s = FD_Renk(s, px, _Firca.y, _Firca.z);
                    return half4(SRGBToLinear(max(s, 0.0)) + fazla * (1.0 - 0.6 * _HH_Hava.z), renk.a);
                }
                if (_Firca.y > 0.0) s = FD_Renk(s, px, _Firca.y, _Firca.z);
                return half4(SRGBToLinear(max(s, 0.0)) + fazla, renk.a);
            }
            ENDHLSL
        }
    }
}
