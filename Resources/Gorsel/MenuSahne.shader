// Kurye Tycoon — ana menünün 3D sahnesindeki (AnaMenuKosu.cs) ışıksız yardımcı yüzeyler (u199)
//  • Gökyüzü (köşe renkleriyle dikey geçiş), uzak pus perdeleri, lamba ve far ışıltıları, yerdeki ışık havuzları.
//  • Renk = _Renk × köşe rengi. _Yumusak = 1 ise uv'nin ortasından kenara yumuşak sönüm (yuvarlak ışıltı).
//  • Karışım koddan (_Src / _Dst): pus ve gök için alfa, ışıltılar için toplamalı. Derinlik yazmaz, sisten etkilenmez
//    (RenderSettings sisi kullanılmıyor: derlemede sis varyantları ayıklanabiliyor; pus bu perdelerle verilir).
Shader "KuryeTycoon/MenuSahne"
{
    Properties
    {
        _Renk("Renk", Color) = (1, 1, 1, 1)
        _Yumusak("Yuvarlak sönüm", Float) = 0
        [Enum(UnityEngine.Rendering.BlendMode)] _Src("Kaynak karışım", Float) = 5
        [Enum(UnityEngine.Rendering.BlendMode)] _Dst("Hedef karışım", Float) = 10
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Unlit"
            Tags { "LightMode" = "UniversalForward" }
            Blend [_Src] [_Dst]
            ZWrite Off
            ZTest LEqual
            Cull Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Renk;
                half _Yumusak;
                half _Src;
                half _Dst;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_OUTPUT_STEREO };

            V vert(A v)
            {
                V o = (V)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.uv = v.uv;
                o.color = v.color;
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                half4 c = _Renk * i.color;
                float d = saturate(1.0 - length(i.uv - 0.5) * 2.0);
                float yuvarlak = d * d * (3.0 - 2.0 * d);
                c.a *= lerp(1.0, yuvarlak, saturate(_Yumusak));
                return c;
            }
            ENDHLSL
        }
    }
}
