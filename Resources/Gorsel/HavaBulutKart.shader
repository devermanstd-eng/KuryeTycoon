// Kurye Tycoon — hacimli bulut kartı (Scripts/World/HavaVfx.cs). Bulutun yoğunluğu ve altı yönden aldığı ışık önceden hesaplanıp iki
// dokuya yazılmıştır (Tools/HavaBulut~/pisir.c); burada güneşin yönüne göre karıştırılır. Kart kameraya döner, aynı hücre her bulutta
// başka biçimde bükülür. Geçişler: 0) ekrana bulut, 1) bulut gölgesi haritası,
// 2) bina çizgilerini örten ekran maskesi (son ikisi yalnız CommandBuffer ile).
//  _HV_KartIsik : R sağdan, G soldan, B üstten, A alttan ışık      _HV_KartYogun : R arkadan, G önden ışık, A yoğunluk
Shader "KuryeTycoon/HavaBulutKart"
{
    Properties
    {
        [NoScaleOffset] _HV_KartIsik("Işık", 2D) = "white" {}
        [NoScaleOffset] _HV_KartYogun("Yoğunluk", 2D) = "black" {}
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderVariablesFunctions.hlsl"

    CBUFFER_START(UnityPerMaterial)
        float _Bos;
    CBUFFER_END
    static const float _Saydam = 1.0, _Tur = 0.0, _Miktar = 0.0, _Hiz = 0.0, _Yatik = 0.0, _Boy = 0.0, _PikselAz = 0.0, _PikselCok = 0.0, _Yalpa = 0.0;
    static const float4 _Renk = float4(0.0, 0.0, 0.0, 0.0), _Renk2 = float4(0.0, 0.0, 0.0, 0.0), _Cakma = float4(0.0, 0.0, 0.0, 0.0);
    TEXTURE2D(_HV_KartIsik); SAMPLER(sampler_HV_KartIsik);
    TEXTURE2D(_HV_KartYogun); SAMPLER(sampler_HV_KartYogun);
    float4 _HV_BulutAcik, _HV_BulutKoyu, _HV_Gunes;

    #define HV_ORNEK_ZEMIN(uv) 0.0
    #define HV_ORNEK_CATI(uv) 0.0
    #define HV_ORNEK_GOLGE(uv) 0.0
    float HV_Piksel(float3 p) { return 0.0; }
    float3 HV_Bakis(float3 p) { return float3(0.0, 0.0, -1.0); }
    #include "HavaVfx.hlsl"

    #define KART_KENAR 6.0      // atlas 6 x 6

    struct A { float3 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct V
    {
        float4 positionCS : SV_POSITION;
        float2 k : TEXCOORD0;                       // −1..1 kart içi
        nointerpolation float4 h : TEXCOORD1;       // hücre, tohum, yansı, büyüme
        nointerpolation float4 s : TEXCOORD2;       // saydamlık, koyuluk, kosinüs, sinüs
        float2 ws : TEXCOORD3;
    };

    // Kart içi yerden atlas yerine; her bulut kendi tohumuyla bükülür, bükülme yavaşça sürer
    float2 KartUV(float2 k, float4 h, out float2 kk)
    {
        float2 o = float2(h.y * 13.7, h.y * 7.3);
        float t = _HV_Kay.z * 0.010;
        float2 iri = float2(HV_N(k * 1.35 + o + t), HV_N(k * 1.35 + o.yx + 31.0 - t)) - 0.5;
        float2 ince = float2(HV_N(k * 5.5 + o.yx - t * 3.0), HV_N(k * 5.5 + o + 57.0 + t * 3.0)) - 0.5;
        float kenar = saturate(1.0 - max(abs(k.x), abs(k.y)));
        kk = k + (iri * 0.34 + ince * 0.045) * smoothstep(0.0, 0.35, kenar);
        kk = clamp(kk, -0.985, 0.985);
        kk.x *= h.z;
        float2 huc = float2(fmod(h.x, KART_KENAR), KART_KENAR - 1.0 - floor(h.x / KART_KENAR));
        return (huc + kk * 0.5 + 0.5) / KART_KENAR;
    }

    // Doğarken ve dağılırken ince yerinden başlayarak erir; kenarı tel tel
    float KartYogun(float d, float2 k, float4 h)
    {
        float n = HV_N(k * 11.0 + h.y * 5.0) * 0.6 + HV_N(k * 24.0 + h.y * 9.0) * 0.4;
        d = saturate(d - (1.0 - d) * d * 1.1 * n);
        float e = (1.0 - h.w) * 0.96;
        return saturate((d - e * (0.6 + 0.4 * n)) / max(1.0 - e, 0.04));
    }
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Name "HavaBulutKart"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite Off ZTest LEqual Cull Off
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing

            V vert(A v)
            {
                V o = (V)0;
                UNITY_SETUP_INSTANCE_ID(v);
                float4x4 m = UNITY_MATRIX_M;
                float3 c = float3(m[0].w, m[1].w, m[2].w);
                float3 sag = UNITY_MATRIX_V[0].xyz, ust = UNITY_MATRIX_V[1].xyz;
                float2 k = v.positionOS.xy;
                float cs = cos(m[1].z), sn = sin(m[1].z);
                float2 q = float2(k.x, k.y * 0.75 * m[2].z) * m[0].x;
                q = float2(q.x * cs - q.y * sn, q.x * sn + q.y * cs);
                float3 w = c + sag * q.x + ust * q.y;
                o.positionCS = TransformWorldToHClip(w);
                float4 orta = TransformWorldToHClip(c);         // derinlik tek: kart yan yatmış gibi binaları kesmez
                o.positionCS.z = orta.z / orta.w * o.positionCS.w;
                o.k = k;
                o.h = float4(m[0].y, m[0].z, m[1].x, m[1].y);
                o.s = float4(m[2].x, m[2].y, cs, sn);
                o.ws = w.xy;
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float2 kk;
                float2 uv = KartUV(i.k, i.h, kk);
                float2 dx = ddx(i.k) * 0.5 / KART_KENAR, dy = ddy(i.k) * 0.5 / KART_KENAR;
                float4 y = SAMPLE_TEXTURE2D_GRAD(_HV_KartYogun, sampler_HV_KartYogun, uv, dx, dy);
                float a = KartYogun(y.a, i.k, i.h) * saturate(i.s.x);
                if (a < 0.003) discard;
                float4 l = SAMPLE_TEXTURE2D_GRAD(_HV_KartIsik, sampler_HV_KartIsik, uv, dx, dy);

                // güneş kartın kendi eksenlerinde
                float3 g = normalize(_HV_Gunes.xyz);
                float3 b = float3(dot(g, UNITY_MATRIX_V[0].xyz), dot(g, UNITY_MATRIX_V[1].xyz), dot(g, UNITY_MATRIX_V[2].xyz));
                b.xy = float2(b.x * i.s.z + b.y * i.s.w, -b.x * i.s.w + b.y * i.s.z);
                b.x *= i.h.z;
                // ışık hep biraz yandan ve üstten: güneş kameranın arkasındayken hacim düzleşmesin
                b = normalize(b * float3(1.0, 1.0, 0.42) + float3(b.x >= 0.0 ? 0.30 : -0.30, 0.42, 0.0));
                float3 b2 = b * b;
                float isik = b2.x * (b.x > 0.0 ? l.r : l.g) + b2.y * (b.y > 0.0 ? l.b : l.a) + b2.z * (b.z > 0.0 ? y.g : y.r);
                float oyuk = y.g * 0.55 + l.b * 0.45;               // iki topak arasındaki çukur koyu kalır
                float t = saturate((isik - 0.16) / 0.62);
                t = lerp(t, t * t * (3.0 - 2.0 * t), 0.60) * (0.45 + 0.55 * saturate(oyuk * 1.5));

                // sahnenin pozlaması bire yakın renkleri düz beyaza çeker: ışıklı yüz 0,9'da kalır
                float koyu = saturate(i.s.y);
                float3 acikR = _HV_BulutAcik.rgb * lerp(float3(0.90, 0.90, 0.905), float3(1.02, 0.97, 0.90), koyu);
                float3 koyuR = _HV_BulutKoyu.rgb * lerp(float3(0.80, 0.86, 0.84), float3(0.62, 0.60, 0.55), koyu);
                float3 c = koyuR * (0.55 + 0.75 * oyuk) * (1.0 - t) + acikR * t;
                float gok = oyuk;
                c *= lerp(float3(1.0, 1.0, 1.0), float3(0.40, 0.39, 0.56), _HV_Isik.x);
                // şimşek bulutun içinden aydınlatır; kalın yerde az
                float2 d = (i.ws - _HV_SimsekYer.xy) / 9.0;
                float ic = saturate(_HV_SimsekYer.w * exp(-dot(d, d)));
                c = lerp(c, float3(0.88, 0.87, 1.0), ic * (0.35 + 0.55 * (1.0 - gok)));
                return half4(HV_Dogrusal(saturate(c)) * a, a);
            }
            ENDHLSL
        }

        Pass
        {
            Name "GolgeHarita"
            Tags { "LightMode" = "HavaGolgeHarita" }
            ZWrite Off ZTest Always Cull Off
            Blend One One
            BlendOp Max

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing

            V vert(A v)
            {
                V o = (V)0;
                UNITY_SETUP_INSTANCE_ID(v);
                float4x4 m = UNITY_MATRIX_M;
                float3 c = float3(m[0].w, m[1].w, m[2].w);
                float2 k = v.positionOS.xy;
                float3 w = c + float3(k.x, k.y * 0.80, 0.0) * m[0].x;
                float2 p = HV_AlanUV(HV_GolgeIzi(w, _HV_Gunes.xyz)) * 2.0 - 1.0;
                #if UNITY_UV_STARTS_AT_TOP
                    p.y = -p.y;
                #endif
                o.positionCS = float4(p, 0.5, 1.0);
                o.k = k;
                o.h = float4(m[0].y, m[0].z, m[1].x, m[1].y);
                o.s = float4(m[2].x, m[2].y, 1.0, 0.0);
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float2 kk;
                float2 uv = KartUV(i.k, i.h, kk);
                float a = SAMPLE_TEXTURE2D_LOD(_HV_KartYogun, sampler_HV_KartYogun, uv, 3.0).a;
                a = KartYogun(a, i.k, i.h) * saturate(i.s.x);
                return half4(a, a, a, a);
            }
            ENDHLSL
        }

        Pass
        {
            // Ekran maskesi: bina çizgileri ve temas gölgesi bulutun üstüne çıkmasın (HedefCizgi.shader okur)
            Name "Maske"
            Tags { "LightMode" = "HavaBulutMaske" }
            ZWrite Off ZTest Always Cull Off
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            float4x4 _HV_MaskeVP;
            float4 _HV_MaskeSag, _HV_MaskeUst;

            V vert(A v)
            {
                V o = (V)0;
                UNITY_SETUP_INSTANCE_ID(v);
                float4x4 m = UNITY_MATRIX_M;
                float2 k = v.positionOS.xy;
                float cs = cos(m[1].z), sn = sin(m[1].z);
                float2 q = float2(k.x, k.y * 0.75 * m[2].z) * m[0].x;
                q = float2(q.x * cs - q.y * sn, q.x * sn + q.y * cs);
                float3 w = float3(m[0].w, m[1].w, m[2].w) + _HV_MaskeSag.xyz * q.x + _HV_MaskeUst.xyz * q.y;
                o.positionCS = mul(_HV_MaskeVP, float4(w, 1.0));
                o.k = k;
                o.h = float4(m[0].y, m[0].z, m[1].x, m[1].y);
                o.s = float4(m[2].x, m[2].y, cs, sn);
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float2 kk;
                float2 uv = KartUV(i.k, i.h, kk);
                float a = SAMPLE_TEXTURE2D_LOD(_HV_KartYogun, sampler_HV_KartYogun, uv, 2.0).a;
                a = KartYogun(a, i.k, i.h) * saturate(i.s.x);
                return half4(a, a, a, a);
            }
            ENDHLSL
        }
    }
}
