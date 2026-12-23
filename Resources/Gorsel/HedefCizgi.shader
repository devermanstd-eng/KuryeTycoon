// Hedef şehir konturu (Scripts/World/GarajStil.cs, HedefSehir açıkken): derinlik sıçramasında ince mor-lacivert kalem çizgisi
// (Tools/HedefSehir~/render.cpp > outline). 1 / derinlik düz bir yüzeyde ekranda doğrusaldır: ikinci fark yalnız gerçek kenarda büyür,
// eğik zemin ve çatılar çizilmez. Çizgi yalnız öndeki nesnenin kenarına düşer (bir piksel); uzakta söner.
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
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            float _Guc;

            // Metre cinsinden göz derinliği (1 birim = 14 m)
            float Derin(float2 uv)
            {
                float h = SampleSceneDepth(uv);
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
                half4 renk = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_PointClamp, uv);
                float2 t = 1.0 / _ScreenParams.xy;
                float c = Derin(uv);
                float g = max(Bosluk(c, Derin(uv + float2(t.x, 0.0)), Derin(uv - float2(t.x, 0.0))),
                              Bosluk(c, Derin(uv + float2(0.0, t.y)), Derin(uv - float2(0.0, t.y))));
                float ol = g > 0.40 ? 0.50 : (g > 0.12 ? 0.30 : 0.0);
                // pikselin metresi büyüdükçe söner
                float mpp = unity_OrthoParams.w > 0.5 ? unity_OrthoParams.y * 2.0 * 14.0 * t.y : c * 2.0 * t.y / max(abs(UNITY_MATRIX_P._m11), 1e-4);
                ol *= saturate((0.60 - mpp) / 0.35) * _Guc;
                float3 s = LinearToSRGB(saturate(renk.rgb));
                s = lerp(s, s * float3(0.32, 0.28, 0.42), saturate(ol));
                return half4(ol > 0.001 ? SRGBToLinear(s) : (float3)renk.rgb, renk.a);
            }
            ENDHLSL
        }
    }
}
