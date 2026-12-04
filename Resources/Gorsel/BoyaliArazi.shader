// Kurye Tycoon — Boyalı arazi (u105): kır zemini fırçayla boyanmış gibi.
//  • Taban: City3D.KirDokusu (çayır ve tarla renkleri, mevsimli). Dokunun ALFA kanalı fırça darbesinin yönüdür (0..1 → 0..180°):
//    tarlada tarlanın uzun kenarına paralel, çayırda yamaca göre yavaş dönen yön.
//  • Fırça darbeleri dünya uzayında (1 birim = 1 kare = 10 m): uzun-ince iki ölçek (~6–20 m × 0,5–1,5 m) + büyük sulu leke;
//    açık-koyu ve hafif sıcak-soğuk sapma. Uzaklaşınca (piksel başına çok darbe) sönerek kıpırtı yapmaz.
//  • Işık yumuşak: güneşe bakan yamaç sıcak aydınlık, öbürü serin gölge (gölge mavi-mora kayar, kararmaz); tepelerin ve
//    ağaçların gölgesini alır. Kayan bulut gölgeleri KuryeManzara.hlsl'den. Sis (MixFog) URP'nin.
//  • _BaseColor ıslaklıkta koyulaşır (City3D.KirGuncelle), doku mevsimde değişir (KirDokuAta): eski URP/Lit adları korunur.
Shader "KuryeTycoon/BoyaliArazi"
{
    Properties
    {
        [MainColor] _BaseColor("Renk", Color) = (1, 1, 1, 1)
        [MainTexture] _BaseMap("Kır dokusu (alfa: darbe yönü)", 2D) = "white" {}
        _DarbeGuc("Fırça darbesi gücü", Range(0, 0.6)) = 0.24
        _DarbeBoy("Darbe boyu (birim; 1 = 10 m)", Float) = 1.2
        _DarbeEn("Darbe eni (birim)", Float) = 0.08
        _LekeGuc("Büyük leke", Range(0, 0.5)) = 0.14
        _GolgeRengi("Gölge tarafı (aydınlığın katı)", Color) = (0.62, 0.68, 0.80, 1)
        _IsikRengi("Güneşli taraf (çarpan)", Color) = (1.06, 1.00, 0.88, 1)
        _Yumusak("Işık yumuşaklığı", Range(0.05, 1)) = 0.55
        _Ortam("Ortam ışığı payı", Range(0, 2)) = 0.85

        [HideInInspector] _Smoothness("Smoothness", Range(0, 1)) = 0.04
        [HideInInspector] _Metallic("Metallic", Range(0, 1)) = 0
        [HideInInspector] _Cull("__cull", Float) = 0
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

    CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST;
        half4 _BaseColor;
        half _DarbeGuc;
        float _DarbeBoy;
        float _DarbeEn;
        half _LekeGuc;
        half4 _GolgeRengi;
        half4 _IsikRengi;
        half _Yumusak;
        half _Ortam;
        half _Smoothness;
        half _Metallic;
        half _Cull;
    CBUFFER_END

    TEXTURE2D(_BaseMap);
    SAMPLER(sampler_BaseMap);
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "UniversalMaterialType" = "Unlit" }
        LOD 300

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "KuryeManzara.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float2 uv : TEXCOORD2;
                float fogCoord : TEXCOORD3;
            };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                VertexPositionInputs p = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = p.positionCS;
                o.positionWS = p.positionWS;
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.fogCoord = ComputeFogFactor(p.positionCS.z);
                return o;
            }

            // değer gürültüsü (doku gerektirmez)
            float BA_Hash(float3 p)
            {
                p = frac(p * 0.3183099 + 0.1);
                p *= 17.0;
                return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
            }

            float BA_Gurultu(float3 x)
            {
                float3 i = floor(x);
                float3 f = frac(x);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(lerp(BA_Hash(i + float3(0, 0, 0)), BA_Hash(i + float3(1, 0, 0)), f.x),
                                 lerp(BA_Hash(i + float3(0, 1, 0)), BA_Hash(i + float3(1, 1, 0)), f.x), f.y),
                            lerp(lerp(BA_Hash(i + float3(0, 0, 1)), BA_Hash(i + float3(1, 0, 1)), f.x),
                                 lerp(BA_Hash(i + float3(0, 1, 1)), BA_Hash(i + float3(1, 1, 1)), f.x), f.y), f.z);
            }

            half4 frag(Varyings i) : SV_Target
            {
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                half3 taban = tex.rgb * _BaseColor.rgb;
                float3 pw = i.positionWS;

                // ---- fırça darbeleri: dokunun alfası yön (0..1 → 0..π)
                float aci = tex.a * PI;
                float2 d = float2(cos(aci), sin(aci));
                float2 dn = float2(-d.y, d.x);
                float2 q = float2(dot(pw.xy, d), dot(pw.xy, dn));
                float2 q1 = float2(q.x / _DarbeBoy, q.y / _DarbeEn);
                float2 q2 = float2(q.x / (_DarbeBoy * 0.45), q.y / (_DarbeEn * 0.55));
                half s1 = BA_Gurultu(float3(q1, 1.3));
                half s2 = BA_Gurultu(float3(q2 + 37.0, 7.1));
                half leke = BA_Gurultu(float3(pw.xy * 0.22, 3.3)) * 0.6h + BA_Gurultu(float3(pw.xy * 0.61, 9.7)) * 0.4h;
                // uzakta (piksel başına birden çok darbe) sönsün: kıpırtı olmasın
                half gorunur = saturate(1.6h - fwidth(q1.y) * 0.9h);
                half darbe = ((s1 - 0.5h) * 0.65h + (s2 - 0.5h) * 0.35h) * 2.0h;
                taban *= 1.0h + darbe * _DarbeGuc * gorunur + (leke - 0.5h) * 2.0h * _LekeGuc;
                // sıcak-soğuk sapma: açık darbe biraz sarıya, koyu darbe biraz maviye
                taban += darbe * _DarbeGuc * gorunur * 0.18h * half3(0.35h, 0.18h, -0.25h);
                taban = max(taban, 0.0h);

                // ---- ışık
                float3 N = SafeNormalize(i.normalWS);
                half3 ortam = max(SampleSH(N), 0.0h) * _Ortam;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor ao = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.positionCS));
                    ortam *= ao.indirectAmbientOcclusion;
                #endif
                Light gunes = GetMainLight(TransformWorldToShadowCoord(pw));
                half nl = dot(N, gunes.direction);
                half dogrudan = smoothstep(-_Yumusak * 0.5h, _Yumusak, nl + (s1 - 0.5h) * 0.08h);
                half isik = dogrudan * gunes.shadowAttenuation * gunes.distanceAttenuation * KM_BulutGolgesi(pw);
                half3 aydinlik = taban * _IsikRengi.rgb * (gunes.color * 0.85h + ortam * 0.45h);
                half3 golge = taban * (ortam * 0.9h + gunes.color * 0.12h) * _GolgeRengi.rgb;
                half3 renk = lerp(golge, aydinlik, isik);

                renk = MixFog(renk, i.fogCoord);
                return half4(renk, 1.0h);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertG
            #pragma fragment fragG
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; };
            struct VG { float4 positionCS : SV_POSITION; };

            VG vertG(A v)
            {
                VG o;
                float3 pw = TransformObjectToWorld(v.positionOS.xyz);
                float3 nw = TransformObjectToWorldNormal(v.normalOS);
                #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                    float3 ld = normalize(_LightPosition - pw);
                #else
                    float3 ld = _LightDirection;
                #endif
                float4 cs = TransformWorldToHClip(ApplyShadowBias(pw, nw, ld));
                #if UNITY_REVERSED_Z
                    cs.z = min(cs.z, UNITY_NEAR_CLIP_VALUE);
                #else
                    cs.z = max(cs.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                o.positionCS = cs;
                return o;
            }

            half4 fragG(VG i) : SV_Target { return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertD
            #pragma fragment fragD

            struct A { float4 positionOS : POSITION; };
            struct VD { float4 positionCS : SV_POSITION; };

            VD vertD(A v)
            {
                VD o;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                return o;
            }

            half fragD(VD i) : SV_Target { return i.positionCS.z; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            ZWrite On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertN
            #pragma fragment fragN
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; };
            struct VN { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; };

            VN vertN(A v)
            {
                VN o;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                return o;
            }

            half4 fragN(VN i) : SV_Target
            {
                float3 n = SafeNormalize(i.normalWS);
                #if defined(_GBUFFER_NORMALS_OCT)
                    float2 oct = PackNormalOctQuadEncode(n);
                    float2 r = saturate(oct * 0.5 + 0.5);
                    return half4(PackFloat2To888(r), 0.0);
                #else
                    return half4(n, 0.0);
                #endif
            }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Unlit"
}
