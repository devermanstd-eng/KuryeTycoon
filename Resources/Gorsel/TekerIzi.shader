// Kurye Tycoon — karda tekerlek izi (u240 deneme)
//  • TekerIzleri.cs her kuryenin arkasında zemine yatık ince şeritler kurar; köşe rengindeki alfa izin yaşı (yeniyken koyu, sonra söner).
//  • Enine yumuşak kenar: uv.y 0..1 şeridin bir kenarından öbürüne (ortası en koyu). Işıksız, derinlik yazmaz, sise karışır.
Shader "KuryeTycoon/TekerIzi"
{
    Properties
    {
        _Renk("Renk", Color) = (0.38, 0.42, 0.50, 1)
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Unlit"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Renk;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; float fogCoord : TEXCOORD1; };

            V vert(A v)
            {
                V o = (V)0;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.uv = v.uv;
                o.color = v.color;
                o.fogCoord = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float k = abs(i.uv.y - 0.5) * 2.0;          // 0 ortada, 1 kenarda
                float a = saturate(1.0 - k * k) * i.color.a;
                float3 c = MixFog((float3)_Renk.rgb, i.fogCoord);
                return half4(c, a);
            }
            ENDHLSL
        }
    }
}
