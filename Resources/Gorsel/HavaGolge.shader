// Kurye Tycoon — bulut gölgesi ve çatı yüksekliği haritası (Scripts/World/HavaVfx.cs).
//  0) GolgeHarita: bulutları güneş yönünde yere düşürüp küçük bir dokuya basar (yalnız CommandBuffer ile, URP çizmez),
//  1) CatiHarita: binaların yüksekliğini bir kez dokuya basar (en yüksek kalır),
//  2) Ekran: derinlikten dünya yeri bulunur, gölge dokusu okunur, ekran mor tonla çarpılır. Her uzaklıkta çalışır (gölge haritası
//     mesafesinden bağımsız), binaların üstünden de doğru geçer.
Shader "KuryeTycoon/HavaGolge"
{
    Properties
    {
        _Guc("Gölge gücü", Float) = 1
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderVariablesFunctions.hlsl"

    CBUFFER_START(UnityPerMaterial)
        float _Guc;
    CBUFFER_END
    static const float _Saydam = 1.0, _Tur = 0.0, _Miktar = 0.0, _Hiz = 0.0, _Yatik = 0.0, _Boy = 0.0, _PikselAz = 0.0, _PikselCok = 0.0, _Yalpa = 0.0;
    static const float4 _Renk = float4(0.0, 0.0, 0.0, 0.0), _Renk2 = float4(0.0, 0.0, 0.0, 0.0), _Cakma = float4(0.0, 0.0, 0.0, 0.0);
    static const float4 _HV_BulutAcik = float4(1.0, 1.0, 1.0, 1.0), _HV_BulutKoyu = float4(1.0, 1.0, 1.0, 1.0);
    TEXTURE2D(_HV_GolgeDoku); SAMPLER(sampler_HV_GolgeDoku);
    float4 _HV_Gunes;      // C#'tan: gölge haritası kare dışında çizilirken ana ışık henüz kurulmamış olabilir

    #define HV_ORNEK_ZEMIN(uv) 0.0
    #define HV_ORNEK_CATI(uv) 0.0
    #define HV_ORNEK_GOLGE(uv) SAMPLE_TEXTURE2D_LOD(_HV_GolgeDoku, sampler_HV_GolgeDoku, uv, 0).r
    float HV_Piksel(float3 p) { return 0.0; }
    float3 HV_Bakis(float3 p) { return float3(0.0, 0.0, -1.0); }
    #include "HavaVfx.hlsl"

    // Haritadaki yerin kırpma uzayı: matris kullanılmaz, yönü platforma göre burada çevrilir
    float4 HaritaCS(float2 xy)
    {
        float2 p = HV_AlanUV(xy) * 2.0 - 1.0;
        #if UNITY_UV_STARTS_AT_TOP
            p.y = -p.y;
        #endif
        return float4(p, 0.5, 1.0);
    }

    struct A { float3 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct V { float4 positionCS : SV_POSITION; float yuk : TEXCOORD0; };
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Name "GolgeHarita"
            Tags { "LightMode" = "HavaGolgeHarita" }
            ZWrite Off ZTest Always Cull Off
            Blend One One
            BlendOp Max

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing

            V vert(A v)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(v);
                float4x4 m = UNITY_MATRIX_M;
                HvKose g = (HvKose)0;
                g.os = v.positionOS; g.n = v.normalOS;
                g.m0 = m[0]; g.m1 = m[1]; g.m2 = m[2];
                HvCikis c = HV_BulutKose(g, 0.0);
                o.positionCS = HaritaCS(HV_GolgeIzi(c.ws, _HV_Gunes.xyz));
                o.yuk = 1.0;
                return o;
            }

            half4 frag(V i) : SV_Target { return half4(1.0, 1.0, 1.0, 1.0); }
            ENDHLSL
        }

        Pass
        {
            Name "CatiHarita"
            Tags { "LightMode" = "HavaCatiHarita" }
            ZWrite Off ZTest Always Cull Off
            Blend One One
            BlendOp Max

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing

            V vert(A v)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(v);
                float3 w = TransformObjectToWorld(v.positionOS);
                o.positionCS = HaritaCS(w.xy);
                o.yuk = -w.z;
                return o;
            }

            float4 frag(V i) : SV_Target { return float4(i.yuk, 0.0, 0.0, 1.0); }
            ENDHLSL
        }

        Pass
        {
            Name "Ekran"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite Off ZTest Always Cull Off
            Blend DstColor Zero, Zero One

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

            struct AE { float3 positionOS : POSITION; };

            float4 vert(AE v) : SV_POSITION
            {
                return float4(v.positionOS.xy, UNITY_NEAR_CLIP_VALUE, 1.0);      // köşeler zaten ekranda (−1..1)
            }

            half4 frag(float4 cs : SV_POSITION) : SV_Target
            {
                float2 uv = GetNormalizedScreenSpaceUV(cs);
                float ham = SampleSceneDepth(uv);
                #if UNITY_REVERSED_Z
                    if (ham < 1e-6) return half4(1.0, 1.0, 1.0, 1.0);
                #else
                    if (ham > 0.999999) return half4(1.0, 1.0, 1.0, 1.0);
                    ham = lerp(UNITY_NEAR_CLIP_VALUE, 1.0, ham);
                #endif
                float3 p = ComputeWorldSpacePosition(uv, ham, UNITY_MATRIX_I_VP);
                return half4(HV_GolgeBoya(p, _HV_Gunes.xyz, _Guc), 1.0);
            }
            ENDHLSL
        }
    }
}
