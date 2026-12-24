// Kurye Tycoon — baca dumanı (Scripts/World/BacaDumani.cs): kameraya dönük yumuşak toon bulut topakları. Topağın bütün ömrü (ağızdan
// çıkma, büyüme, yükselme, rüzgârla sürüklenme, sönme) burada _DumanZaman'dan hesaplanır; işlemciden yalnız bacanın yeri gelir.
Shader "KuryeTycoon/BacaDumani"
{
    Properties
    {
        _Buyut("Topak boyu çarpanı (seyrek çizimde büyür)", Float) = 1
        _DumanZaman("Zaman (sn)", Float) = 0
        _DumanRuzgar("Rüzgâr (m/sn, dünya x y)", Vector) = (1, 0.4, 0, 0)
        _DumanEtkin("Yanan ev bacalarının oranı", Range(0, 1.2)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Unlit"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _DumanRuzgar;
                float _Buyut, _DumanZaman, _DumanEtkin;
            CBUFFER_END

            UNITY_INSTANCING_BUFFER_START(BacaKopya)
                UNITY_DEFINE_INSTANCED_PROP(float4, _Baca)      // faz, tohum (0-1), tür (0 gri duman, 1 buhar, 2 egzoz), ağız çapı (m)
            UNITY_INSTANCING_BUFFER_END(BacaKopya)

            float _GT_Gece;

            struct A { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V
            {
                float4 positionCS : SV_POSITION;
                float4 pYasFog : TEXCOORD0;                     // topak içi yer (-1…1), yaş, sis
                nointerpolation float4 hal : TEXCOORD1;         // opaklık, tür, dönüş, tohum
                nointerpolation float2 isik : TEXCOORD2;        // güneşin ekrandaki yönü
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Rast(float a) { return frac(sin(a * 91.345 + 4.17) * 4758.5453); }

            V vert(A v)
            {
                V o = (V)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float4 b = UNITY_ACCESS_INSTANCED_PROP(BacaKopya, _Baca);
                bool buhar = b.z > 0.5 && b.z < 1.5;
                bool egzoz = b.z >= 1.5;
                float omur = egzoz ? 3.0 : (buhar ? 6.0 : 9.0);         // sn; BacaDumani.Tur bunların ortak katının katı
                float z = _DumanZaman / omur + b.x;
                float tur = floor(z);
                float yas = z - tur;
                float r1 = Rast(b.y * 17.0 + fmod(tur, 16.0));          // her çıkışta başka topak
                float r2 = Rast(r1 * 13.0 + b.y);
                float kat = clamp(sqrt(max(b.w, 0.05)), 0.5, 2.2);      // iri baca iri duman

                float ruz = length(_DumanRuzgar.xy);
                float yaricap = b.w * 0.55 + (egzoz ? 1.1 : (buhar ? 2.8 : 2.7)) * kat * pow(yas, 0.75) * (0.8 + 0.4 * r1);
                float yuksel = (egzoz ? 2.4 : (buhar ? 9.0 : 7.5)) * kat * (1.0 - (1.0 - yas) * (1.0 - yas)) / (1.0 + 0.22 * ruz);
                float2 suruk = _DumanRuzgar.xy * omur * yas * (0.25 + 0.55 * yas);
                float2 yan = float2(-_DumanRuzgar.y, _DumanRuzgar.x) / max(ruz, 0.01);
                suruk += yan * (sin(yas * 5.0 + r1 * 6.28) * 0.5 + (r2 - 0.5) * 1.6) * yas * kat;

                // ev bacası (ince, gri) havaya göre yanar; fabrika, buhar ve egzoz hep çalışır
                float etkin = b.z < 0.5 && b.w < 0.9 ? saturate((_DumanEtkin - b.y) * 10.0) : 1.0;
                yaricap *= etkin * _Buyut;

                float3 ws = TransformObjectToWorld(float3(0.0, 0.0, 0.0));
                ws += float3(suruk, -(yuksel + b.w * 0.2)) / 14.0;      // 1 birim = 14 m, yukarı −Z
                float3 sag = UNITY_MATRIX_V[0].xyz;
                float3 ust = UNITY_MATRIX_V[1].xyz;
                float2 p = v.positionOS.xy * 2.0;
                ws += (sag * p.x + ust * p.y) * (yaricap * 1.15 / 14.0);
                o.positionCS = TransformWorldToHClip(ws);

                float opak = smoothstep(0.0, 0.07, yas) * (1.0 - smoothstep(0.40, 1.0, yas)) * (egzoz ? 0.40 : (buhar ? 0.82 : 0.72));
                opak *= saturate((distance(ws, GetCameraPositionWS()) - 0.25) * 1.5);     // kamera dumanın içinden geçerken ekranı kapamasın
                opak *= etkin;
                o.pYasFog = float4(p * 1.15, yas, ComputeFogFactor(o.positionCS.z));
                o.hal = float4(opak, b.z, r1 * 6.2832 + yas * (r2 - 0.5) * 1.5, r2);
                float3 L = (float3)GetMainLight().direction;
                float2 li = float2(dot(L, sag), dot(L, ust));
                o.isik = li / max(length(li), 0.05);
                return o;
            }

            // Bulut: ortada bir, çevresinde beş daire; sınıra uzaklık (eksi içeride)
            float Bulut(float2 p, float aci, float tohum)
            {
                float d = length(p) - 0.60;
                for (int k = 0; k < 5; k++)
                {
                    float a = aci + (float)k * 1.2566;
                    float r = 0.28 + 0.24 * Rast(tohum * 31.0 + (float)k);
                    d = min(d, length(p - float2(cos(a), sin(a)) * 0.44) - r);
                }
                return d;
            }

            half4 frag(V i) : SV_Target
            {
                float2 p = i.pYasFog.xy;
                float yas = i.pYasFog.z;
                float d = Bulut(p, i.hal.z, i.hal.w) + yas * 0.10;
                float kenar = lerp(0.07, 0.30, yas) + fwidth(p.x);          // yaşlandıkça yumuşar
                float a = i.hal.x * (1.0 - smoothstep(-kenar, 0.0, d));
                clip(a - 0.004);

                // iki kademe: güneşe bakan yan açık, öbür yan mor-gri gölge (HedefToon tonları)
                float3 acik = float3(0.80, 0.77, 0.75);
                float3 golge = float3(0.60, 0.56, 0.62);
                if (i.hal.y > 1.5) { acik = float3(0.72, 0.70, 0.70); golge = float3(0.60, 0.57, 0.61); }
                else if (i.hal.y > 0.5) { acik = float3(0.99, 0.975, 0.94); golge = float3(0.82, 0.80, 0.87); }
                float s = dot(p, i.isik) + (Bulut(p + i.isik * 0.30, i.hal.z, i.hal.w) - Bulut(p, i.hal.z, i.hal.w)) * 0.9;
                float3 c = lerp(golge, acik, smoothstep(-0.10, 0.10, s));

                float3 dogru = SRGBToLinear(c);
                float3 gunesR = max((float3)GetMainLight().color, 0.001);
                float gp = max(dot(gunesR, float3(0.2126, 0.7152, 0.0722)), 1e-3);
                dogru *= lerp(float3(1.0, 1.0, 1.0), clamp(gunesR / gp, 0.8, 1.2), 0.35);           // sabah ve ikindi rengi
                dogru *= lerp(float3(1.0, 1.0, 1.0), float3(0.26, 0.29, 0.42), saturate(_GT_Gece));
                dogru = MixFog(dogru, i.pYasFog.w);
                return half4(dogru, a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
