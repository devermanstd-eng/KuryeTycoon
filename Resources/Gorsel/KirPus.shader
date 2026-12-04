// Kurye Tycoon — Kır pusu (u119)
//  • Tam ekran üçgen: her pikselin dünyadaki yeri derinlik dokusundan bulunur (_CameraDepthTexture; KuryeURP'de açık).
//  • Pusun gücü kameraya değil şehre olan uzaklığa göre: şehir dikdörtgeninin (köşeleri yuvarlatılmış) dışında başlar,
//    _Pus.y karede tam örtü olur. Şehir hep net; uzak tarlalar, kenar tepeleri, ağaçlar ve zeminin ötesi aynı renge söner.
//  • Hiçbir şey çizilmeyen yer (zeminin ötesi) uzak düzlemde sayılır: tam pus. Kamera arka plan rengi de aynı renk (KirPus.cs).
//  • Yalnız ana kamera çizer (KirPus.Ciz → Graphics.DrawMesh, kamera verilerek): dükkân pencere kameralarına girmez.
Shader "KuryeTycoon/KirPus"
{
    Properties
    {
        _Renk("Pus rengi", Color) = (0.82, 0.8, 0.74, 1)
        _Sehir("Şehir (merkez xy, yarı boy zw)", Vector) = (0, 0, 50, 50)
        _Pus("Pus (başlangıç, tam, köşe, güç)", Vector) = (6, 38, 12, 1)
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+400" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "KirPus"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest Always
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Renk;
                float4 _Sehir;
                float4 _Pus;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; };
            struct V { float4 positionCS : SV_POSITION; };

            V vert(A v)
            {
                V o;
                // Mesh zaten kırpma uzayında tam ekran üçgen: (−1,−1), (3,−1), (−1,3). Kamera matrisi kullanılmaz.
                o.positionCS = float4(v.positionOS.xy, 0.5, 1.0);
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float2 uv = GetNormalizedScreenSpaceUV(i.positionCS);
                #if UNITY_REVERSED_Z
                    float d = SampleSceneDepth(uv);
                #else
                    float d = lerp(UNITY_NEAR_CLIP_VALUE, 1, SampleSceneDepth(uv));
                #endif
                float3 wp = ComputeWorldSpacePosition(uv, d, UNITY_MATRIX_I_VP);
                // Şehir dikdörtgenine uzaklık (köşeleri yuvarlatılmış): içeride ≤ 0
                float r = _Pus.z;
                float2 q = abs(wp.xy - _Sehir.xy) - (_Sehir.zw - r);
                float u = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
                float a = smoothstep(_Pus.x, _Pus.y, u) * _Pus.w;
                return half4(_Renk.rgb, a);
            }
            ENDHLSL
        }
    }
}
