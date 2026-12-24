// Kurye Tycoon — trafik ışığı mercekleri (u411, HedefTrafik.cs). Bütün lambalar tek mesh: mercek başına bir dörtgen (yanan göz) ve bir
// dörtgen (hale). Durum köşe renginde: a = 0 sönük (köşeler tek noktaya çöker, çizilmez), 0,5 yanıp sönen, 1 yanık.
//  • POSITION: merceğin ortası (kare, dünya), NORMAL: baktığı yön, TEXCOORD0: köşe (-1..1),
//    TEXCOORD1: x yarıçap (kare), y şekil (0 yuvarlak, 1 duran adam, 2 yürüyen adam), z hale (0 / 1).
//  • Gündüz de seçilir (HDR, bloom); gece çevresinde hafif hale (_Gece). Yanıp sönme trafiğin saatinden (_Zaman): duraklatınca durur.
Shader "KuryeTycoon/HedefIsik"
{
    Properties
    {
        _Gece("Gece", Range(0, 1)) = 0
        _Zaman("Zaman (sn)", Float) = 0
        _Guc("Parlaklık", Range(0, 4)) = 1.45
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-40" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Unlit"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.0
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float _Gece;
                float _Zaman;
                float _Guc;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 renk : COLOR; float2 kose : TEXCOORD0; float3 bilgi : TEXCOORD1; };
            struct V { float4 positionCS : SV_POSITION; float4 renk : COLOR; float2 kose : TEXCOORD0; float2 bilgi : TEXCOORD1; float fogCoord : TEXCOORD2; };

            V vert(A v)
            {
                V o = (V)0;
                float3 orta = TransformObjectToWorld(v.positionOS.xyz);
                float3 n = normalize(TransformObjectToWorldDir(v.normalOS));
                float3 kamera = GetCameraPositionWS();
                float3 bak = unity_OrthoParams.w > 0.5 ? normalize(UNITY_MATRIX_V[2].xyz) : normalize(kamera - orta);
                float yanik = v.renk.a < 0.25 ? 0.0 : (v.renk.a < 0.75 ? step(frac(_Zaman), 0.5) : 1.0);
                float3 yukari = float3(0.0, 0.0, -1.0);           // dünyada yukarı -Z
                float r = v.bilgi.x;
                float3 p;
                if (v.bilgi.z > 0.5)
                {
                    // hale: kameraya dönük, merceğin biraz önünde; lambanın arkasından bakınca yok
                    float3 kx = normalize(UNITY_MATRIX_V[0].xyz);
                    float3 ky = normalize(UNITY_MATRIX_V[1].xyz);
                    yanik *= smoothstep(-0.05, 0.45, dot(n, bak)) * lerp(0.10, 0.62, _Gece);
                    float g = yanik > 0.001 ? r * 5.5 : 0.0;
                    p = orta + n * (r * 1.2) + bak * (r * 2.0) + (kx * v.kose.x + ky * v.kose.y) * g;
                }
                else
                {
                    float3 x = normalize(cross(n, yukari));
                    float g = yanik > 0.001 ? r : 0.0;
                    p = orta + (x * v.kose.x + yukari * v.kose.y) * g;
                }
                o.positionCS = TransformWorldToHClip(p);
                o.renk = float4(v.renk.rgb, yanik);
                o.kose = v.kose;
                o.bilgi = v.bilgi.yz;
                o.fogCoord = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            float Cubuk(float2 p, float2 a, float2 b)             // doğru parçasına uzaklık
            {
                float2 e = b - a;
                float t = saturate(dot(p - a, e) / max(dot(e, e), 1e-5));
                return length(p - a - e * t);
            }

            half4 frag(V i) : SV_Target
            {
                float2 q = i.kose;
                float r = length(q);
                float3 c = i.renk.rgb;
                float a;
                if (i.bilgi.y > 0.5)
                {
                    float h = saturate(1.0 - r);                   // hale: toplamalı
                    c = c * (h * h * h * i.renk.a);
                    a = 0.0;
                }
                else
                {
                    float kenar = max(fwidth(r), 0.02);
                    if (i.bilgi.x < 0.5)
                    {
                        a = 1.0 - smoothstep(1.0 - kenar * 2.0, 1.0, r);
                        c *= 1.12 - 0.30 * r * r;
                        c = lerp(c, float3(1.0, 1.0, 1.0), 0.35 * saturate(1.0 - length(q - float2(-0.2, 0.28)) * 1.8));
                    }
                    else
                    {
                        float d;                                   // adam: baş, gövde, kollar, bacaklar
                        d = length(q - float2(0.0, 0.66)) - 0.17;
                        if (i.bilgi.x < 1.5)
                        {
                            d = min(d, Cubuk(q, float2(0.0, 0.32), float2(0.0, -0.05)) - 0.19);
                            d = min(d, Cubuk(q, float2(-0.09, -0.1), float2(-0.09, -0.78)) - 0.085);
                            d = min(d, Cubuk(q, float2(0.09, -0.1), float2(0.09, -0.78)) - 0.085);
                            d = min(d, Cubuk(q, float2(-0.24, 0.36), float2(-0.27, -0.12)) - 0.06);
                            d = min(d, Cubuk(q, float2(0.24, 0.36), float2(0.27, -0.12)) - 0.06);
                        }
                        else
                        {
                            d = min(d, Cubuk(q, float2(0.03, 0.34), float2(-0.02, -0.05)) - 0.15);
                            d = min(d, Cubuk(q, float2(-0.02, -0.08), float2(0.30, -0.74)) - 0.085);
                            d = min(d, Cubuk(q, float2(-0.03, -0.08), float2(-0.16, -0.42)) - 0.085);
                            d = min(d, Cubuk(q, float2(-0.16, -0.42), float2(-0.42, -0.72)) - 0.075);
                            d = min(d, Cubuk(q, float2(0.05, 0.38), float2(0.36, 0.04)) - 0.055);
                            d = min(d, Cubuk(q, float2(0.0, 0.38), float2(-0.32, 0.06)) - 0.055);
                        }
                        float zemin = 1.0 - smoothstep(1.0 - kenar * 2.0, 1.0, r);
                        float adam = 1.0 - smoothstep(-0.02, max(0.03, kenar * 1.5), d);
                        // uzakta adam seçilmez: göz bütünüyle renkli görünür
                        adam = lerp(adam, 0.75, saturate(kenar * 4.0 - 0.6));
                        a = zemin;
                        c *= max(adam, 0.05);
                    }
                    c *= _Guc * a;
                }
                c = MixFogColor(c, unity_FogColor.rgb * a, i.fogCoord);
                return half4(c, a);
            }
            ENDHLSL
        }
    }
}
