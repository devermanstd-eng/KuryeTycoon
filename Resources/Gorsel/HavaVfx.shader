// Kurye Tycoon — hava taneleri (Scripts/World/HavaVfx.cs): yağmur, damla, sıçrama tacı, halka, saçak damlası, kar, tipi, dolu, yaprak,
// çiçek yaprağı, kâğıt, rüzgâr çizgisi, sıcak hava, gökkuşağı, şimşek. Tür _Tur'da; hareket ve boya HavaVfx.hlsl'de. Saydam sırada
// çizilir, derinlik yazmaz (HedefCizgi konturuna girmez; kontur modelin kendisinde).
Shader "KuryeTycoon/HavaVfx"
{
    Properties
    {
        _Tur("Tür", Float) = 0
        _Miktar("Miktar 0-1", Float) = 1
        _Saydam("Saydamlık", Float) = 1
        _Hiz("Hız", Float) = 1
        _Yatik("Rüzgâr payı", Float) = 1
        _Boy("Boy (kutunun payı)", Float) = 0.01
        _PikselAz("En az piksel", Float) = 1
        _PikselCok("En çok piksel", Float) = 20
        _Yalpa("Yalpalama", Float) = 0
        _Renk("Renk (sRGB)", Vector) = (1, 1, 1, 1)
        _Renk2("Kenar rengi (sRGB)", Vector) = (0.4, 0.5, 0.75, 0.5)
        [HideInInspector] _Cull("__cull", Float) = 0
        _Cakma("Şimşek: ulaşma, parlaklık, dal sönmesi, en az", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Name "HavaTane"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite Off
            ZTest LEqual
            Cull [_Cull]
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderVariablesFunctions.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float _Tur, _Miktar, _Saydam, _Hiz, _Yatik, _Boy, _PikselAz, _PikselCok, _Yalpa, _Cull;
                float4 _Renk, _Renk2, _Cakma;
            CBUFFER_END

            TEXTURE2D(_HV_ZeminDoku); SAMPLER(sampler_HV_ZeminDoku);
            TEXTURE2D(_HV_CatiDoku); SAMPLER(sampler_HV_CatiDoku);
            float4 _HV_BulutAcik, _HV_BulutKoyu;

            #define HV_ORNEK_ZEMIN(uv) SAMPLE_TEXTURE2D_LOD(_HV_ZeminDoku, sampler_HV_ZeminDoku, uv, 0).r
            #define HV_ORNEK_CATI(uv) SAMPLE_TEXTURE2D_LOD(_HV_CatiDoku, sampler_HV_CatiDoku, uv, 0).r
            #define HV_ORNEK_GOLGE(uv) 0.0
            // p'de bir pikselin dünya boyu (perspektif ve ortografik)
            float HV_Piksel(float3 p) { return 2.0 * TransformWorldToHClip(p).w / max(abs(UNITY_MATRIX_P._m11) * _ScaledScreenParams.y, 1e-4); }
            float3 HV_Bakis(float3 p) { return GetWorldSpaceNormalizeViewDir(p); }
            #include "HavaVfx.hlsl"

            struct Attributes
            {
                float3 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 color : COLOR;
                float4 uv0 : TEXCOORD0;
                float4 uv1 : TEXCOORD1;
                float3 uv2 : TEXCOORD2;
                float3 uv3 : TEXCOORD3;
                float3 uv4 : TEXCOORD4;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float4 renk : TEXCOORD2;
                float2 ek : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float4x4 m = UNITY_MATRIX_M;
                HvKose g;
                g.os = v.positionOS; g.n = v.normalOS; g.renk = v.color;
                g.u0 = v.uv0; g.u1 = v.uv1; g.k1 = v.uv2; g.k2 = v.uv3; g.k3 = v.uv4;
                g.m0 = m[0]; g.m1 = m[1]; g.m2 = m[2];
                HvCikis c = HV_TaneKose(g);
                o.positionWS = c.ws;
                o.positionCS = TransformWorldToHClip(c.ws);
                o.normalWS = c.n;
                o.renk = c.renk;
                o.ek = c.ek;
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                HvCikis c;
                c.ws = i.positionWS; c.n = i.normalWS; c.renk = i.renk; c.ek = i.ek;
                return half4(HV_TaneBoya(c, HV_Bakis(i.positionWS), normalize(_MainLightPosition.xyz)));
            }
            ENDHLSL
        }
    }
}
