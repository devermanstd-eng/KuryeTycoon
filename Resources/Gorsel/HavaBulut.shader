// Kurye Tycoon — toon bulut ve sis kümesi (Scripts/World/HavaVfx.cs). Üç malzemeyle çizilir, aynı köşe hesabıyla:
//  1) derinlik (_ColorMask 0, ZWrite 1): bulut saydamlaşınca iç yüzleri ve arkadaki bulut görünmesin,
//  2) renk: üç kademe ton, 3) kontur (_Kontur 1, Cull Front): normal yönünde şişmiş arka yüz.
// Sis (_Sis 1): derinlik yazmaz, kenarı ve yere değdiği yer yumuşak.
Shader "KuryeTycoon/HavaBulut"
{
    Properties
    {
        _Saydam("Saydamlık", Float) = 1
        _Kontur("Kontur", Float) = 0
        _Sis("Sis kümesi", Float) = 0
        [HideInInspector] _Cull("__cull", Float) = 2
        [HideInInspector] _ZYaz("__zw", Float) = 0
        [HideInInspector] _RenkMaske("__maske", Float) = 15
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Name "HavaBulut"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite [_ZYaz]
            ZTest LEqual
            Cull [_Cull]
            ColorMask [_RenkMaske]
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderVariablesFunctions.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float _Saydam, _Kontur, _Sis;
                float _Cull, _ZYaz, _RenkMaske;
            CBUFFER_END
            // HavaVfx.hlsl'deki tane koduna ait; bulutta kullanılmaz
            static const float _Tur = 0.0, _Miktar = 0.0, _Hiz = 0.0, _Yatik = 0.0, _Boy = 0.0, _PikselAz = 0.0, _PikselCok = 0.0, _Yalpa = 0.0;
            static const float4 _Renk = float4(0.0, 0.0, 0.0, 0.0), _Renk2 = float4(0.0, 0.0, 0.0, 0.0), _Cakma = float4(0.0, 0.0, 0.0, 0.0);
            float4 _HV_BulutAcik, _HV_BulutKoyu;

            #define HV_ORNEK_ZEMIN(uv) 0.0
            #define HV_ORNEK_CATI(uv) 0.0
            #define HV_ORNEK_GOLGE(uv) 0.0
            float HV_Piksel(float3 p) { return 2.0 * TransformWorldToHClip(p).w / max(abs(UNITY_MATRIX_P._m11) * _ScaledScreenParams.y, 1e-4); }
            float3 HV_Bakis(float3 p) { return GetWorldSpaceNormalizeViewDir(p); }
            #include "HavaVfx.hlsl"

            struct Attributes
            {
                float3 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 color : COLOR;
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
                HvKose g = (HvKose)0;
                g.os = v.positionOS; g.n = v.normalOS; g.renk = v.color;
                g.m0 = m[0]; g.m1 = m[1]; g.m2 = m[2];
                HvCikis c = HV_BulutKose(g, _Kontur);
                o.positionWS = c.ws;
                o.positionCS = TransformWorldToHClip(c.ws);
                o.normalWS = c.n;
                o.renk = c.renk;
                o.ek = c.ek;
                return o;
            }

            // Ham derinlikten göz uzaklığı (perspektif ve ortografik)
            float GozUzakligi(float ham)
            {
                if (unity_OrthoParams.w > 0.5)
                {
                    #if UNITY_REVERSED_Z
                        return lerp(_ProjectionParams.z, _ProjectionParams.y, ham);
                    #else
                        return lerp(_ProjectionParams.y, _ProjectionParams.z, ham);
                    #endif
                }
                return LinearEyeDepth(ham, _ZBufferParams);
            }

            half4 frag(Varyings i) : SV_Target
            {
                HvCikis c;
                c.ws = i.positionWS; c.n = i.normalWS; c.renk = i.renk; c.ek = i.ek;
                float3 bak = HV_Bakis(i.positionWS);
                if (_Sis > 0.5)
                {
                    float arka = GozUzakligi(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.positionCS)));
                    return half4(HV_SisBoya(c, bak, arka - GozUzakligi(i.positionCS.z)));
                }
                float3 gunes = normalize(_MainLightPosition.xyz);
                float fark = fwidth(dot(normalize(i.normalWS), gunes));
                return half4(HV_BulutBoya(c, bak, gunes, _Kontur, fark));
            }
            ENDHLSL
        }
    }
}
