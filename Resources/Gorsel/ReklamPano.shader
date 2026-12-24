// Kurye Tycoon — reklam panosu yüzü (Scripts/World/ReklamPanolari.cs): bütün afişler tek atlasta (ReklamAtlasi.cs), kopya başına
// hangi afiş, hangi biçim ve kayma türü gelir. Boyama HedefToon ile aynı kademelerde; sabit afiş gece hafif aydınlatmalı, kayan ekran
// gece de parlak. Ekranın kayması burada hesaplanır: _ReklamZaman (gösterim sayısı) oyun durunca durur.
Shader "KuryeTycoon/ReklamPano"
{
    Properties
    {
        [NoScaleOffset] _ReklamAtlas("Afiş atlası", 2D) = "white" {}
        _ReklamZaman("Zaman (gösterim)", Float) = 0
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

    CBUFFER_START(UnityPerMaterial)
        float4 _ReklamAtlas_TexelSize;
        float _ReklamZaman;
    CBUFFER_END

    // Atlas düzeni: ReklamAtlasi.cs'teki Boy, Pay, GozEn, GozBoy, Satirda, IlkY ile aynı olmalı. u422: eskiden malzemeye bir kez yazılan
    // bir diziden okunuyordu; malzeme yeniden kurulursa dizi silinir ve bütün panolar atlasın boş köşesini gösterir.
    #define ATLAS_BOY 2048.0
    #define ATLAS_PAY 2.5

    float4 Dilim(float bicim, float goz)    // u0, v0, en, boy (v aşağıdan yukarı)
    {
        uint g = (uint)(goz + 0.5);
        float2 olcu = bicim < 0.5 ? float2(256.0, 128.0) : bicim < 1.5 ? float2(170.0, 256.0) : float2(512.0, 64.0);
        uint satirda = bicim < 0.5 ? 8u : bicim < 1.5 ? 12u : 4u;
        float ilk = bicim < 0.5 ? 0.0 : bicim < 1.5 ? 512.0 : 1280.0;
        float x = (float)(g % satirda) * olcu.x, y = ilk + (float)(g / satirda) * olcu.y;
        return float4(x + ATLAS_PAY, ATLAS_BOY - (y + olcu.y - ATLAS_PAY), olcu - 2.0 * ATLAS_PAY) / ATLAS_BOY;
    }

    UNITY_INSTANCING_BUFFER_START(PanoKopya)
        UNITY_DEFINE_INSTANCED_PROP(float4, _PanoIcerik)    // sıradaki dört reklamın gözü
        UNITY_DEFINE_INSTANCED_PROP(float4, _PanoBilgi)     // biçim, kip (0 sabit, 1 yana, 2 yukarı kayan), kilitli semt, faz
        UNITY_DEFINE_INSTANCED_PROP(float4, _PanoOlcu)      // en / boy, gece ışığı
    UNITY_INSTANCING_BUFFER_END(PanoKopya)
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "UniversalMaterialType" = "Unlit" }

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite On
            Cull Back
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "HedefToon.hlsl"

            TEXTURE2D(_ReklamAtlas);
            SAMPLER(sampler_ReklamAtlas);
            float _GT_IsikGoster;
            float _GT_Gece;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float3 uvFog : TEXCOORD2;
                nointerpolation float4 dilim : TEXCOORD3;       // görünen afiş
                nointerpolation float4 sonraki : TEXCOORD4;     // kayarak gelen afiş
                nointerpolation float4 hal : TEXCOORD5;         // kayma (0-1), kip, kilitli, gece ışığı
                nointerpolation float oran : TEXCOORD6;         // panonun en / boyu
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float4 icerik = UNITY_ACCESS_INSTANCED_PROP(PanoKopya, _PanoIcerik);
                float4 bilgi = UNITY_ACCESS_INSTANCED_PROP(PanoKopya, _PanoBilgi);
                float4 olcu = UNITY_ACCESS_INSTANCED_PROP(PanoKopya, _PanoOlcu);
                o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uvFog = float3(v.uv, ComputeFogFactor(o.positionCS.z));
                int k = 0;
                float kayma = 0.0;
                if (bilgi.y > 0.5)
                {
                    float z = _ReklamZaman + bilgi.w;
                    k = (int)floor(z);
                    kayma = smoothstep(0.90, 1.0, z - (float)k);        // sürenin son onda biri
                    k = (int)((uint)k % 4u);
                }
                int s = (int)((uint)(k + 1) % 4u);
                float4 sec = float4(k == 0, k == 1, k == 2, k == 3);
                float4 secS = float4(s == 0, s == 1, s == 2, s == 3);
                o.dilim = Dilim(bilgi.x, dot(icerik, sec));
                o.sonraki = Dilim(bilgi.x, dot(icerik, secS));
                o.hal = float4(kayma, bilgi.y, bilgi.z, olcu.y);
                o.oran = olcu.x;
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float2 uv = i.uvFog.xy;
                float3 N = normalize(i.normalWS);

                // kayma: yana (yeni afiş sağdan) ya da yukarı (yeni afiş alttan)
                float2 q = uv;
                float dikis = 1.0;
                bool yeni = false;
                if (i.hal.y > 1.5) { q.y -= i.hal.x; yeni = q.y < 0.0; dikis = abs(q.y); q.y += yeni ? 1.0 : 0.0; }
                else if (i.hal.y > 0.5) { q.x += i.hal.x; yeni = q.x > 1.0; dikis = abs(q.x - 1.0) * i.oran; q.x -= yeni ? 1.0 : 0.0; }
                float4 d = yeni ? i.sonraki : i.dilim;

                // afiş panoya sığdırılır; artan yer afişin kenar rengiyle dolar (afişlerin kenarı düz renk ya da bant)
                float k = i.oran / (d.z / d.w);
                float2 buyut = k > 1.0 ? float2(k, 1.0) : float2(1.0, 1.0 / k);
                float2 ic = saturate((q - 0.5) * buyut + 0.5);

                // türev kaymadan önceki uv'den (dikişte sıçramasın); büyük adım komşu afişe taşmasın diye sınırlı, uzakta afişin orta tonuna söner
                float2 dx = ddx(uv) * buyut * d.zw;
                float2 dy = ddy(uv) * buyut * d.zw;
                float adim = max(length(dx), length(dy)) * _ReklamAtlas_TexelSize.z;
                float kis = min(1.0, 6.0 / max(adim, 1e-4));
                float3 c = SAMPLE_TEXTURE2D_GRAD(_ReklamAtlas, sampler_ReklamAtlas, d.xy + ic * d.zw, dx * kis, dy * kis).rgb;
                float uzak = smoothstep(8.0, 20.0, adim);
                if (uzak > 0.0) c = lerp(c, SAMPLE_TEXTURE2D_LOD(_ReklamAtlas, sampler_ReklamAtlas, d.xy + 0.5 * d.zw, 4.5).rgb, uzak * 0.7);
                c = LinearToSRGB(c);
                if (i.hal.y > 0.5 && i.hal.x > 0.0 && i.hal.x < 1.0) c *= lerp(0.45, 1.0, smoothstep(0.008, 0.02, dikis));

                if (i.hal.z > 0.5)      // kilitli semt: HedefToon ile aynı solukluk, ekran da sönük
                {
                    float kg = dot(c, float3(0.3, 0.59, 0.11));
                    c = lerp(c, float3(kg, kg, kg), 0.45) * 0.80;
                }

                float3 p = float3(i.positionWS.x, -i.positionWS.z, i.positionWS.y) * 14.0;
                float2 tr = HS_Titre(p) * 0.5;
                float3 kay = float3(tr.x, tr.y, 0.0);
                kay -= N * dot(kay, N);
                Light gunes = GetMainLight(TransformWorldToShadowCoord(i.positionWS + (kay + N * 0.07) / 14.0));
                float lit = gunes.shadowAttenuation * gunes.distanceAttenuation;
                float ndl = dot(N, (float3)gunes.direction);
                if (_GT_IsikGoster > 0.5)       // GarajStil ölçüm çizimi (HedefToon ile aynı ölçü)
                {
                    float ol = saturate(ndl) * lit * 0.78 + saturate(dot(max((float3)SampleSH(N), 0.0), float3(0.2126, 0.7152, 0.0722))) * 0.6;
                    return half4(ol, ol, ol, 1.0);
                }

                bool ekran = i.hal.y > 0.5;
                float3 ton = HS_Ton(HS_DUZ, ndl, lit, 0.0, p);
                if (ekran) ton = lerp(ton, float3(1.0, 1.0, 1.0), 0.75);     // ekran kendi ışığıyla görünür
                float3 dogru = SRGBToLinear(saturate(c * ton));

                float gece = saturate(_GT_Gece);
                float3 karanlik = float3(0.30, 0.34, 0.50);
                float guc = i.hal.z > 0.5 ? 0.35 : i.hal.w;                  // kilitli semtte ışık kısık
                float3 isikli = ekran ? guc.xxx : lerp(karanlik, float3(1.0, 0.93, 0.80), guc * lerp(0.55, 1.0, uv.y));   // sabit pano: üstten lamba
                dogru *= lerp(float3(1.0, 1.0, 1.0), isikli, gece);

                dogru = MixFog(dogru, i.uvFog.z);
                return half4(dogru, 1.0);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            Cull Back
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vertD
            #pragma fragment fragD
            #pragma multi_compile_instancing

            struct A { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VD { float4 positionCS : SV_POSITION; };

            VD vertD(A v)
            {
                VD o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(TransformObjectToWorld(v.positionOS.xyz));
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
            Cull Back
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vertN
            #pragma fragment fragN
            #pragma multi_compile_instancing
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VN { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; };

            VN vertN(A v)
            {
                VN o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(TransformObjectToWorld(v.positionOS.xyz));
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                return o;
            }

            half4 fragN(VN i) : SV_Target
            {
                float3 n = normalize(i.normalWS);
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
    FallBack Off
}
