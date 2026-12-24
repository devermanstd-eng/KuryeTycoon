// Hedef şehir: yerdeki hava izlerinin haritası (Scripts/World/HedefHavaIz.cs). Kameranın gördüğü alan yukarıdan bir dokuya çizilir;
// HedefToon asfalt, kaldırım ve çimde okur (HedefHava.hlsl > HH_IzOku). Kanallar (en büyüğü kalır):
//   r tekerlek izi, g şeride yakınlık (1 şeridin ortası, 0 altı metre ötesi), b ağaç altı, a gidere yakınlık.
// Köşe: POSITION dünya xy (kare), TEXCOORD0: x yana metre, y boyuna (şeritte izin gücü), z tür (0 şerit, 1 ağaç altı, 2 gider).
Shader "KuryeTycoon/HedefIz"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Iz"
            Blend One One
            BlendOp Max
            ZWrite Off
            ZTest Always
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            float4 _HH_IzCiz;      // alanın sol altı (kare), 1 / boy (kare), pikselin metresi

            struct A { float4 positionOS : POSITION; float3 uv : TEXCOORD0; };
            struct V { float4 positionCS : SV_POSITION; float3 uv : TEXCOORD0; };

            V vert(A v)
            {
                V o;
                float2 k = (v.positionOS.xy - _HH_IzCiz.xy) * _HH_IzCiz.z * 2.0 - 1.0;
                #if UNITY_UV_STARTS_AT_TOP
                    k.y = -k.y;            // dokuda v = 0 güney ucu olsun
                #endif
                o.positionCS = float4(k, 0.5, 1.0);
                o.uv = v.uv;
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                if (i.uv.z < 0.5)
                {
                    float d = abs(i.uv.x);
                    float s = max(0.05, _HH_IzCiz.w) * 1.6;
                    return half4(i.uv.y * (1.0 - smoothstep(0.13, 0.13 + s, abs(d - 0.80))), saturate(1.0 - d / 6.0), 0.0, 0.0);
                }
                if (i.uv.z < 1.5) return half4(0.0, 0.0, smoothstep(0.0, 0.6, saturate(1.0 - length(i.uv.xy))), 0.0);
                return half4(0.0, 0.0, 0.0, saturate(1.0 - abs(i.uv.y)));
            }
            ENDHLSL
        }
    }
}
