// Kurye Tycoon — Boyalı yaprak ve ot (fırça darbeli, el boyaması görünüm): ağaç taçları ve uzun ot öbekleri için (u76).
//  • Taç, küme küme dizilmiş küçük kartlardan oluşur (AtolyeKurucu.YaprakKartla ağacın kendi yaprak kümelerinin yerine dizer).
//    Kartın biçimi (yırtık kenarlı yaprak lekesi) gölgelendiricide gürültüyle kesilir: doku dosyası yok.
//  • Işık kartın kendi normaliyle değil kümenin küresel normaliyle (köşe − küme merkezi) hesaplanır: taç yumuşak, hacimli bir
//    kütle gibi aydınlanır. Üç ton (koyu, orta, parlak), sınırları fırça izi gibi bozuk; küme içi koyu; gölge tarafı
//    karartılmaz, mor-kahveye (yeşilde mavi-griye) döner.
//  • Renk mevsimden (City3D: _KuryeMevsimW = ilkbahar, yaz, kurak, sonbahar ağırlıkları; _KuryeMevsimKis; SehirMevsim.Mevsim
//    ile aynı formül: yakın kartlı ağaç ile uzak model aynı renkte). Sonbaharda ağaç başına turuncu, sarı ya da kızıl
//    (City3D.SehirMevsimTak'ın "cesit" formülü, nesnenin dünya konumundan). Ayarlanmamışsa (önizleme) yaz: taban rengi.
//  • _Dokum = 1 (yaprak döken): kış ağırlığı arttıkça kartlar tek tek dökülür, tam kışta (_PastelKis) hiç kalmaz.
//    Her dem yeşilde kar örtüsü (_KuryeKarOrtu) kümelerin üst yüzünü beyazlatır.
//  • _Bicim = 1: ot öbeği. Kart birkaç ince, uca doğru incelen sapa bölünür; dipte koyu, uçta parlak.
//  Köşe verisi: COLOR.rgb kart renk çeşitlemesi (~0,8–1), COLOR.a kart tohumu; TEXCOORD0.xy kart uv'si, TEXCOORD0.z küme
//  yarıçapı (ot: boy); TEXCOORD1.xyz küme merkezi (model uzayı, Y yukarı).
Shader "KuryeTycoon/BoyaliYaprak"
{
    Properties
    {
        [MainColor] _BaseColor("Yaprak rengi (yaz)", Color) = (0.56, 0.75, 0.48, 1)
        _OrtamGuc("Ortam ışığı payı", Range(0, 1)) = 0.35
        _Kirp("Kenar kırpma", Range(0.2, 0.95)) = 0.62
        _FircaOlcek("Fırça izi ölçeği", Float) = 3.0
        [Toggle] _Bicim("Ot öbeği (0 yaprak, 1 ot)", Float) = 0
        _SapSayisi("Ot: kartta sap sayısı", Float) = 7
        _Ruzgar("Rüzgâr", Range(0, 0.2)) = 0.04
        _Dokum("Yaprak döken (1) / her dem yeşil (0)", Float) = 0
        [Toggle] _SabitRenk("Renk koddan (mevsim formülü yok; Cim her mevsim kendisi verir)", Float) = 0
        [HDR] _EmissionColor("Işıma", Color) = (0, 0, 0, 1)
        [Toggle] _KoseRenk("Renk köşede (TEXCOORD2, doğrusal; şehir kümesi, u138)", Float) = 0
        [HideInInspector] _Color("Renk (eski)", Color) = (1, 1, 1, 1)
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

    CBUFFER_START(UnityPerMaterial)
        half4 _BaseColor;
        half _OrtamGuc;
        half _Kirp;
        float _FircaOlcek;
        half _Bicim;
        float _SapSayisi;
        half _Ruzgar;
        half _Dokum;
        half _SabitRenk;
        half4 _EmissionColor;
        half4 _Color;
        half _KoseRenk;
    CBUFFER_END

    float4 _KuryeMevsimW;     // ilkbahar (taze), yaz, kurak, sonbahar
    float _KuryeMevsimKis;
    float _KuryeKarOrtu;
    float4 _KuryeYukari;      // u79: dünyada yukarı (oyun: 0,0,−1; ayarlanmamışsa model uzayının Y'si)
    float _PastelKis;

    float BY_Hash(float3 p)
    {
        p = frac(p * 0.3183099 + 0.1);
        p *= 17.0;
        return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
    }

    float BY_Gurultu(float3 x)
    {
        float3 i = floor(x);
        float3 f = frac(x);
        f = f * f * (3.0 - 2.0 * f);
        return lerp(lerp(lerp(BY_Hash(i + float3(0, 0, 0)), BY_Hash(i + float3(1, 0, 0)), f.x),
                         lerp(BY_Hash(i + float3(0, 1, 0)), BY_Hash(i + float3(1, 1, 0)), f.x), f.y),
                    lerp(lerp(BY_Hash(i + float3(0, 0, 1)), BY_Hash(i + float3(1, 0, 1)), f.x),
                         lerp(BY_Hash(i + float3(0, 1, 1)), BY_Hash(i + float3(1, 1, 1)), f.x), f.y), f.z);
    }

    // Kartın biçimi: 1 içeride, 0 dışarıda (kırpılır). tohum: kart başına farklı leke
    float BY_Bicim(float2 uv, float tohum)
    {
        if (_Bicim > 0.5)
        {
            float n = max(1.0, _SapSayisi);
            float y = uv.y;
            float kay = (BY_Hash(float3(floor(uv.x * n), tohum * 31.0, 2.0)) - 0.5) * 0.6 * y * y;
            float x = uv.x * n + kay;
            float sap = floor(x);
            float boy = 0.55 + 0.45 * BY_Hash(float3(sap, tohum * 17.0, 5.0));
            float u = frac(x) - 0.5;
            float genislik = 0.42 * saturate(1.0 - y / boy);
            return (abs(u) < genislik && y < boy) ? 1.0 : 0.0;
        }
        float2 p = uv * 2.0 - 1.0;
        float d = length(p);
        float kaba = BY_Gurultu(float3(uv * 3.2, tohum * 13.0)) - 0.5;
        float ince = BY_Gurultu(float3(uv * 11.0, tohum * 7.0 + 3.0)) - 0.5;
        float kenar = d + kaba * 0.75 + ince * 0.35;
        return kenar < _Kirp ? 1.0 : 0.0;
    }

    // Yaprak döken ağacın kartı mevsime göre dökülmüş mü (1: dökülmüş)
    float BY_Dokuldu(float tohum)
    {
        if (_Dokum < 0.5 || _Bicim > 0.5) return 0.0;
        if (_PastelKis > 0.5) return 1.0;
        float dokulen = saturate(_KuryeMevsimKis * 1.6);
        return BY_Hash(float3(tohum * 97.0, 3.1, 7.7)) < dokulen ? 1.0 : 0.0;
    }

    void BY_Kirp(float2 uv, float tohum)
    {
        clip(BY_Bicim(uv, tohum) - 0.5);
        clip(0.5 - BY_Dokuldu(tohum));
    }

    // Rüzgâr: kümenin merkezine göre fazlı, yukarı doğru artan hafif salınım (model uzayı, Y yukarı)
    float3 BY_Ruzgar(float3 po, float3 merkez)
    {
        float faz = dot(merkez, float3(1.7, 0.3, 2.3));
        // çoğaltılmış çizimde (Cim) her öbek aynı mesh: faz nesnenin dünya konumundan da gelsin
        faz += dot(float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23), float3(5.3, 3.7, 4.1));
        float t = _Time.y;
        float s = sin(t * 1.3 + faz) * 0.6 + sin(t * 2.9 + faz * 1.7) * 0.4;
        float pay = saturate(po.y * 0.35);
        return po + float3(s, 0.0, s * 0.6) * _Ruzgar * pay;
    }
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "TransparentCutout" "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "UniversalMaterialType" = "Unlit" }
        LOD 300
        Cull Off

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _FORWARD_PLUS _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 uv : TEXCOORD0;
                float3 kume : TEXCOORD1;
                float4 renk2 : TEXCOORD2;       // u138: şehir kümesinde kartın rengi (_KoseRenk; doğrusal)
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 kureWS : TEXCOORD1;
                float2 uv : TEXCOORD2;
                half4 color : TEXCOORD3;
                float4 ic : TEXCOORD4;          // x: küme içinde derinlik (0 merkez, 1 dış), y: küre normalinin yukarı payı (model)
                float fogCoord : TEXCOORD5;
                nointerpolation half3 mevsim : TEXCOORD6;   // ağacın bu mevsimdeki orta tonu
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            // SehirMevsim.Mevsim (KirMevsim.cs) ile aynı: asil rengin mevsimdeki hâli; k: ağacın sonbahar çeşidi (0 turuncu, 1 sarı, 2 kızıl)
            half3 BY_Mevsim(half3 asil, int k)
            {
                float4 w = _KuryeMevsimW;
                float kis = _KuryeMevsimKis;
                float top = w.x + w.y + w.z + w.w + kis;
                if (top < 0.01) return asil;
                half3 taze = lerp(asil, half3(asil.r * 0.92h, min(1.0h, asil.g * 1.12h), asil.b * 0.9h), 0.8h);
                half3 kurak = lerp(asil, half3(0.74h, 0.68h, 0.40h), 0.22h);
                // u78: örnek dioramanın renkleri (turuncu, altın, koyu turuncu)
                half3 son = k == 0 ? half3(0.93h, 0.50h, 0.13h) : k == 1 ? half3(0.90h, 0.68h, 0.20h) : half3(0.86h, 0.40h, 0.12h);
                half3 sonbahar = lerp(asil, son, 0.92h);
                half3 kisR = lerp(asil, half3(0.50h, 0.44h, 0.33h), 0.62h);
                return (taze * w.x + asil * w.y + kurak * w.z + sonbahar * w.w + kisR * kis) / top;
            }

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                float3 merkez = v.kume;
                float3 po = BY_Ruzgar(v.positionOS.xyz, merkez);
                VertexPositionInputs p = GetVertexPositionInputs(po);
                o.positionCS = p.positionCS;
                o.positionWS = p.positionWS;
                float3 kure = v.positionOS.xyz - merkez;
                if (_Bicim > 0.5) kure = float3(kure.x * 0.35, 1.0, kure.z * 0.35);
                float3 kn = normalize(kure + 1e-4);
                o.kureWS = TransformObjectToWorldNormal(kn);
                o.uv = v.uv.xy;
                o.color = v.color;
                float r = max(v.uv.z, 1e-3);
                float ustYuz = dot(_KuryeYukari.xyz, _KuryeYukari.xyz) > 0.5 ? dot(o.kureWS, _KuryeYukari.xyz) : kn.y;
                o.ic = float4(saturate(length(v.positionOS.xyz - merkez) / r), ustYuz, 0, 0);
                o.fogCoord = ComputeFogFactor(p.positionCS.z);
                // ağacın sonbahar çeşidi: City3D.SehirMevsimTak ile aynı formül (renderer'ın dünya konumundan)
                float3 nk = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23);
                int cesit = abs((int)round(nk.x * 3.1) * 7 + (int)round(nk.y * 2.3) * 13) % 3;
                // u79: birçok ağacı tek mesh'te taşıyan kır ormanı ağaç başına çeşidi köşede verir (TEXCOORD0.w = 1 + çeşit)
                if (v.uv.w > 0.5) cesit = (int)(v.uv.w - 0.5) % 3;
                // u138: şehir kümesinde renkleri farklı kartlar tek malzemede: renk köşede (SehirKumeleri.KumeKur)
                half3 asil = _KoseRenk > 0.5 ? (half3)v.renk2.rgb : _BaseColor.rgb;
                o.mevsim = _SabitRenk > 0.5 ? asil : BY_Mevsim(asil, cesit);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                BY_Kirp(i.uv, i.color.a);

                float3 N = SafeNormalize(i.kureWS);
                float4 golgeKoord = TransformWorldToShadowCoord(i.positionWS);
                Light gunes = GetMainLight(golgeKoord);
                float2 ekranUV = GetNormalizedScreenSpaceUV(i.positionCS);

                float firca = BY_Gurultu(i.positionWS * _FircaOlcek) - 0.5;
                half nl = dot(N, gunes.direction) * 0.5h + 0.5h;
                half isik = saturate(nl + firca * 0.35h) * lerp(0.35h, 1.0h, gunes.shadowAttenuation);

                // tonlar: orta = mevsim rengi; koyu ve parlak ondan (sıcak renkte koyu ton kızıl-kahveye, soğukta maviye kayar)
                half3 orta = i.mevsim;
                half sicak = saturate((orta.r - orta.g) * 4.0h + 0.5h);
                half3 koyu = orta * lerp(half3(0.55h, 0.66h, 0.70h), half3(0.70h, 0.45h, 0.36h), sicak);
                half3 parlak = lerp(orta, half3(1.0h, 0.93h, 0.66h), 0.42h);
                half3 golgeRengi = lerp(half3(0.22h, 0.28h, 0.32h), half3(0.36h, 0.22h, 0.28h), sicak);

                half3 ton;
                if (_Bicim > 0.5)
                {
                    half h = saturate(i.uv.y);
                    // u78: ot dibi çok koyuydu (oyunda öbekler kara diken gibi görünüyordu): dip yarı yarıya orta tona
                    ton = lerp(lerp(koyu, orta, 0.5h), orta, smoothstep(0.0h, 0.45h, h));
                    ton = lerp(ton, parlak, smoothstep(0.55h, 1.0h, h) * isik);
                    // kar: otun üst yarısı beyazlar, dibi kahve-yeşil kalır
                    ton = lerp(ton, half3(0.93h, 0.95h, 0.98h), saturate(_KuryeKarOrtu) * smoothstep(0.25h, 0.9h, h) * 0.85h);
                }
                else
                {
                    half a = smoothstep(0.30h, 0.42h, isik);
                    half b = smoothstep(0.66h, 0.78h, isik);
                    ton = lerp(lerp(koyu, orta, a), parlak, b);
                    ton *= lerp(0.62h, 1.0h, smoothstep(0.2h, 0.9h, i.ic.x));
                    // kar: kümenin üst yüzü beyazlar (her dem yeşil; yaprak döken zaten dökülmüş olur)
                    half kar = saturate(_KuryeKarOrtu) * smoothstep(0.15h, 0.65h, i.ic.y);
                    ton = lerp(ton, half3(0.93h, 0.95h, 0.98h), kar);
                }
                ton *= i.color.rgb * 1.12h;

                half golgeMiktar = (1.0h - smoothstep(0.25h, 0.55h, isik)) * (_Bicim > 0.5 ? 0.6h : 1.0h);
                half3 renk = lerp(ton * gunes.color, ton * golgeRengi * 1.6h, golgeMiktar * 0.75h);

                half3 ortam = max(SampleSH(N), 0.0h);
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor ao = GetScreenSpaceAmbientOcclusion(ekranUV);
                    ortam *= ao.indirectAmbientOcclusion;
                #endif
                renk += ton * ortam * _OrtamGuc;

                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0;
                    inputData.positionWS = i.positionWS;
                    inputData.normalizedScreenSpaceUV = ekranUV;
                    uint ekSay = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(ekSay)
                        Light ek = GetAdditionalLight(lightIndex, i.positionWS, half4(1, 1, 1, 1));
                        half e = saturate(dot(N, ek.direction) * 0.5h + 0.5h) * ek.distanceAttenuation * ek.shadowAttenuation;
                        renk += ton * ek.color * e;
                    LIGHT_LOOP_END
                #endif

                renk += _EmissionColor.rgb;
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

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertG
            #pragma fragment fragG
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 uv : TEXCOORD0; float3 kume : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VG { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float tohum : TEXCOORD1; };

            VG vertG(A v)
            {
                VG o;
                UNITY_SETUP_INSTANCE_ID(v);
                float3 po = BY_Ruzgar(v.positionOS.xyz, v.kume);
                float3 pw = TransformObjectToWorld(po);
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
                o.uv = v.uv.xy;
                o.tohum = v.color.a;
                return o;
            }

            half4 fragG(VG i) : SV_Target { BY_Kirp(i.uv, i.tohum); return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vertD
            #pragma fragment fragD
            #pragma multi_compile_instancing

            struct A { float4 positionOS : POSITION; float4 uv : TEXCOORD0; float3 kume : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VD { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float tohum : TEXCOORD1; };

            VD vertD(A v)
            {
                VD o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformObjectToHClip(BY_Ruzgar(v.positionOS.xyz, v.kume));
                o.uv = v.uv.xy;
                o.tohum = v.color.a;
                return o;
            }

            half fragD(VD i) : SV_Target { BY_Kirp(i.uv, i.tohum); return i.positionCS.z; }
            ENDHLSL
        }
    }
    FallBack Off
}
