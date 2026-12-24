// Kurye Tycoon — hedef şehir gölgelendiricisi (Scripts/World/HedefSehir.cs): Erman'ın onayladığı örnek şehrin boyaması
// (Tools/HedefSehir~/render.cpp). Desenler ve kademe tonları HedefToon.hlsl'de. Yüzey türü köşede (TEXCOORD1.x) ya da _Tur'da.
// Oyunun geri kalanıyla uyum: gece ışıkları (_EmissionColor, _BaseColor, _KoseGuc), kilitli semt (_Kilitli), hava (HedefHava.hlsl),
// mevsim (_KuryeMevsimW), gece kararması (_GT_Gece), GarajStil ölçümü (_GT_IsikGoster) GarajToon ile aynı adlarla.
Shader "KuryeTycoon/HedefToon"
{
    Properties
    {
        [MainColor] _BaseColor("Renk", Color) = (1, 1, 1, 1)
        [MainTexture] _BaseMap("Doku", 2D) = "white" {}
        [HDR] _EmissionColor("Işıma", Color) = (0, 0, 0, 1)
        _Tur("Yüzey türü (-1: köşeden)", Float) = -1
        [Toggle] _KoseRenk("Renk köşede (sRGB)", Float) = 1
        _KoseGuc("Köşe renginin gücü", Range(0, 1)) = 1
        [Toggle] _Kilitli("Kilitli semt", Float) = 0
        _Kir("Araç kiri (AracKiri.cs)", Range(0, 1)) = 0
        _CamIsik("Raylı taşıt: gece cam ve far ışığı (HedefRay.cs)", Range(0, 2)) = 0
        [HideInInspector] _Cull("__cull", Float) = 0
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

    CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST;
        half4 _BaseColor;
        half4 _EmissionColor;
        float _Tur;
        half _KoseRenk, _KoseGuc, _Kilitli;
        half _Cull;
        half _Kir, _CamIsik;
    CBUFFER_END

    float _GT_IsikGoster;
    float _GT_Gece;
    float4 _KuryeMevsimW;     // ilkbahar, yaz, kurak, sonbahar
    float _KuryeMevsimKis;
    #include "HedefToon.hlsl"
    #include "HedefDetay.hlsl"    // yakın plan katmanı
    #include "HedefKir.hlsl"
    #include "HedefHava.hlsl"     // hava izleri (yağmur, kar, kırağı, yaprak, sis ...)
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "UniversalMaterialType" = "Unlit" }
        LOD 300

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vert
            #pragma fragment frag

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _FORWARD_PLUS _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 uv : TEXCOORD0;
                float3 uv1 : TEXCOORD1;
                half4 color : COLOR;
                float4 uv2 : TEXCOORD2;      // araç (AracKiri.Olc): ön dingil, arka dingil, ön cam alt, üst; başka mesh'te yok (0)
                float4 uv3 : TEXCOORD3;      // araç: boy, parça türü (1 cam, 2 far, 3 stop), teker altı
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float2 uv : TEXCOORD2;
                float fogCoord : TEXCOORD3;
                half4 color : TEXCOORD4;
                nointerpolation float2 tur : TEXCOORD5;
                float4 aracYer : TEXCOORD6;  // araçtaki konum (m), normalin x'i
                nointerpolation float4 arac : TEXCOORD7;
                nointerpolation float2 aracB : TEXCOORD8;
                nointerpolation float3 taban : TEXCOORD9;   // malzeme rengi (sRGB): üs alma köşede bir kez
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionWS = HH_Salla(TransformObjectToWorld(v.positionOS.xyz), v.positionOS.xyz, v.uv1.x);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = v.uv.xy;
                o.fogCoord = ComputeFogFactor(o.positionCS.z);
                o.color = v.color;
                o.tur = v.uv1.xy;
                o.aracYer = float4(v.positionOS.x, v.positionOS.y - v.uv3.z, v.positionOS.z, v.normalOS.x);
                // Araç olmayan mesh'te uv2 / uv3 yok: Metal yerlerine uv1'i (yüzey türü, çeşit) verir; o zaman ikisi aynıdır. Araçta ön dingil
                // ile boy hiç eşit olmaz. Ayrılmazsa çeşidi 4 olan ağaç ve çim gece taksi tabelası gibi yanar, camda perde çizilmez.
                bool aracVar = any(abs(v.uv2.xy - v.uv3.xy) > 1e-4);
                o.arac = aracVar ? v.uv2 : float4(0.0, 0.0, 0.0, 0.0);
                o.taban = LinearToSRGB((float3)_BaseColor.rgb);
                o.aracB = aracVar ? v.uv3.xy : float2(0.0, 0.0);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                int t = _Tur > -0.5 ? (int)(_Tur + 0.5) : (int)(i.tur.x + 0.5);
                int sd = _Tur > -0.5 ? 0 : (int)(i.tur.y + 0.5);

                // dünya: 1 birim = 14 m, yukarı −Z → metre, y yukarı
                float3 p = float3(i.positionWS.x, -i.positionWS.z, i.positionWS.y) * 14.0;
                float mpp = max(length(ddx(p)), length(ddy(p))) * 0.7;
                float3 N = normalize(i.normalWS);
                float2 uv = _Tur > -0.5 ? p.xz : i.uv;

                // renk (sRGB)
                float3 kose = _KoseRenk > 0.5h ? lerp(float3(1.0, 1.0, 1.0), (float3)i.color.rgb, (float)_KoseGuc) : float3(1.0, 1.0, 1.0);
                float3 c = i.taban * kose;

                // mevsim: yaprak ve çim
                if ((t == HS_YAPRAK && sd != 250) || t == HS_CIM)   // 250: herdem yeşil (çam, ladin, çit)
                {
                    float top = _KuryeMevsimW.x + _KuryeMevsimW.y + _KuryeMevsimW.z + _KuryeMevsimW.w + _KuryeMevsimKis;
                    if (top > 0.01)
                    {
                        bool cim = t == HS_CIM;
                        int cesit = sd % 3;
                        float3 son = cesit == 0 ? float3(0.80, 0.50, 0.22) : (cesit == 1 ? float3(0.78, 0.62, 0.27) : float3(0.70, 0.38, 0.20));
                        float3 taze = lerp(c, float3(c.r * 0.92, min(1.0, c.g * 1.12), c.b * 0.9), 0.8);
                        float3 kurak = lerp(c, float3(0.74, 0.68, 0.40), cim ? 0.35 : 0.18);
                        float3 guz = cim ? lerp(c, float3(0.60, 0.54, 0.30), 0.4) : lerp(c, son, 0.8);
                        float3 kisR = lerp(c, float3(0.50, 0.44, 0.33), cim ? 0.4 : 0.6);
                        c = (taze * _KuryeMevsimW.x + c * _KuryeMevsimW.y + kurak * _KuryeMevsimW.z + guz * _KuryeMevsimW.w + kisR * _KuryeMevsimKis) / top;
                    }
                }

                float durt = 0.0;
                float3 Nm = float3(N.x, -N.z, N.y);
                c = HD_Yuzey(t, c, p, Nm, uv, sd, mpp, durt);
                int parca = (int)(i.aracB.y + 0.5);
                // yakında: camın ardı ve yansıması, boyalı / plastik / metal yüzeyin parlaklığı (metre düzeninde, y yukarı)
                float3 goz = GetWorldSpaceNormalizeViewDir(i.positionWS);
                float camIsik = 1.0;
                {
                    float3 Vm = float3(goz.x, -goz.z, goz.y);
                    float3 gok = _HH_Yaprak.w > 0.5 ? float3(_HH_Gok.x, _HH_Gok.y, _HH_Gok.z) : float3(0.62, 0.74, 0.90);
                    float3 ufuk = _HH_Yaprak.w > 0.5 ? float3(_HH_Ufuk.x, _HH_Ufuk.y, _HH_Ufuk.z) : float3(0.80, 0.83, 0.86);
                    if (t == HS_CAM && parca == 0) c = HD_Cam(c, p, uv, sd, Nm, Vm, mpp, gok, ufuk, camIsik);
                    else c = HD_Parla(t, c, Nm, Vm, mpp, gok);
                }
                if (_Kir > 0.01h)            // toz ve çamur: ıslaklık ve kardan önce, aracın kendi koordinatında
                    c = KR_Boya(c, i.aracYer.xyz, i.aracYer.w, (float)_Kir, mpp, parca == 5 ? 1 : parca, i.arac.x, i.arac.y, i.aracB.x, i.arac.z, i.arac.w);

                float yukari = saturate(-N.z);
                if (_Kilitli > 0.5h)
                {
                    float kg = dot(c, float3(0.3, 0.59, 0.11));
                    c = lerp(c, float3(kg, kg, kg), 0.22) * 0.94;   // u402: hafif solukluk, şehrin rengi kaybolmasın
                }

                float2 ekranUV = GetNormalizedScreenSpaceUV(i.positionCS);
                float aoI = 1.0;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    aoI = GetScreenSpaceAmbientOcclusion(ekranUV).indirectAmbientOcclusion;
                #endif

                // gölge: el çizimi titreyen kenar
                float2 tr = float2(0.0, 0.0);
                #if defined(_MAIN_LIGHT_SHADOWS) || defined(_MAIN_LIGHT_SHADOWS_CASCADE) || defined(_MAIN_LIGHT_SHADOWS_SCREEN)
                    // yakında kenar düzgün; uzakta titreme pikselden küçük, hesaplanmaz
                    float titre = saturate((0.34 - mpp) / 0.14);
                    HS_DAL if (titre > 0.0) tr = HS_Titre(p) * (t == HS_CAM || t == HS_SUS ? 0.5 : 1.0) * (1.0 - 0.65 * HD_Pay(mpp)) * titre;
                #endif
                float3 kay = float3(tr.x, tr.y, 0.0);
                kay -= N * dot(kay, N);
                // u405: uzaktan ve alçak güneşte gölge haritasının gözü büyür; yatay yüzeyler kendine benek benek gölge düşürmesin
                float kaldir = (t == HS_YAPRAK ? 0.25 : 0.07) + min(mpp * 2.2, 0.7) * smoothstep(0.55, 0.85, yukari);
                float3 pg = i.positionWS + (kay + N * kaldir) / 14.0;
                Light gunes = GetMainLight();
                float ndl = dot(N, (float3)gunes.direction);
                float lit = 0.0;
                #if !defined(_MAIN_LIGHT_SHADOWS_SCREEN)     // ekran gölgesi türevli okunur, zorunlu dal içinde derlenmez
                HS_DAL
                #endif
                if (ndl > (t == HS_YAPRAK ? -0.75 : -0.08))       // güneşe sırtını dönmüş yüz zaten gölge tonunda: harita okunmaz
                {
                    lit = MainLightRealtimeShadow(TransformWorldToShadowCoord(pg)) * gunes.distanceAttenuation;
                    lit = saturate(1.0 - (1.0 - lit) / max(_MainLightShadowParams.x, 0.05));   // gölge gücünden bağımsız (kapalı hava: HH_Ton)
                }

                // GarajStil ölçüm çizimi: GarajToon ile aynı ölçü
                if (_GT_IsikGoster > 0.5)
                {
                    float ol = saturate(ndl) * lit * 0.78 + saturate(dot(max((float3)SampleSH(N), 0.0), float3(0.2126, 0.7152, 0.0722))) * aoI * 0.6;
                    return half4(ol, ol, ol, 1.0);
                }

                // hava: ıslaklık, birikinti, kar, kırağı, yaprak (HedefHava.hlsl); kapalı havada gölgesiz ton, kayan bulut gölgesi
                float4 yans = float4(0.0, 0.0, 0.0, 0.0);
                float islakPay = 0.0;
                c = HH_Yuzey(t, sd, c, p, uv, yukari, saturate(-goz.z), lit, mpp, yans, islakPay);
                float3 ton = HH_Ton(t, HS_TonYakin(t, ndl + durt, lit, 1.0 - aoI, p, -N.z, mpp), yukari, ndl, lit, durt, 1.0 - aoI);
                float3 s = c * ton * HH_BulutGolge(p);

                // güneşin rengi hafifçe (sabah / ikindi)
                float gp = max(dot((float3)gunes.color, float3(0.2126, 0.7152, 0.0722)), 1e-3);
                s *= lerp(float3(1.0, 1.0, 1.0), clamp((float3)gunes.color / gp, 0.8, 1.2), 0.15 * saturate(lit));

                float3 dogru = SRGBToLinear(saturate(s));
                dogru *= HH_GeceCarp(_GT_Gece, lit);

                HS_DAL if (yans.a > 0.0) dogru = lerp(dogru, SRGBToLinear(saturate(yans.rgb)), saturate(yans.a));      // ıslak yerde göğün yansıması

                #if defined(_ADDITIONAL_LIGHTS)
                    float3 al = SRGBToLinear(saturate(c));
                    InputData inputData = (InputData)0;
                    inputData.positionWS = i.positionWS;
                    inputData.normalizedScreenSpaceUV = ekranUV;
                    float3 havuz = float3(0.0, 0.0, 0.0);
                    float3 izi = float3(0.0, 0.0, 0.0);
                    uint ekSay = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(ekSay)
                        Light ek = GetAdditionalLight(lightIndex, i.positionWS, half4(1, 1, 1, 1));
                        float e = saturate(dot(N, (float3)ek.direction)) * ek.distanceAttenuation * ek.shadowAttenuation;
                        havuz = max(havuz, (float3)ek.color * HH_LambaPay(e, p));      // toplanmaz: en yakın lambanın havuzu
                        izi = max(izi, (float3)ek.color * (HH_IslakIsik(islakPay, p, (float3)ek.direction, goz) * smoothstep(0.0, 0.6, ek.distanceAttenuation) * 2.4));
                    LIGHT_LOOP_END
                    dogru += al * havuz + izi;
                #endif

                dogru = HH_Isima(t, sd, dogru, (float3)_EmissionColor.rgb, yukari, UNITY_MATRIX_M._m03 * 14.0, UNITY_MATRIX_M._m13 * 14.0);
                if (t == HS_CAM && max(_EmissionColor.r, max(_EmissionColor.g, _EmissionColor.b)) > 0.02h) dogru *= camIsik;      // yanan pencerede perde ve lamba havuzu
                if (parca == 4) dogru = lerp(dogru, SRGBToLinear((float3)i.color.rgb) * 1.35, saturate(_GT_Gece));      // taksi tabelası gece yanar (u423)
                if (parca == 5)      // şehir otobüsünün içi gece: altta karanlık, tavan ışığına doğru yumuşakça ılınır (u424)
                {
                    float ic = saturate((i.aracYer.y - 0.45) / 1.95);
                    dogru += float3(1.00, 0.64, 0.32) * (0.018 + 0.105 * ic * ic + 0.055 * smoothstep(0.78, 1.0, ic)) * saturate(_GT_Gece);
                }
                if (_CamIsik > 0.001h && parca > 0 && parca < 4)
                {
                    float3 ci = parca == 1 ? float3(1.00, 0.76, 0.44) * 0.75 : (parca == 2 ? float3(1.00, 0.94, 0.80) * 2.2 : float3(1.00, 0.08, 0.05) * 1.2);
                    dogru += ci * (float)_CamIsik;
                }
                dogru = MixFog(dogru, i.fogCoord);
                return half4(dogru, 1.0);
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
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vertG
            #pragma fragment fragG
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; float3 uv1 : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VG { float4 positionCS : SV_POSITION; };

            VG vertG(A v)
            {
                VG o;
                UNITY_SETUP_INSTANCE_ID(v);
                float3 pw = HH_Salla(TransformObjectToWorld(v.positionOS.xyz), v.positionOS.xyz, v.uv1.x);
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
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vertD
            #pragma fragment fragD
            #pragma multi_compile_instancing

            struct A { float4 positionOS : POSITION; float3 uv1 : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VD { float4 positionCS : SV_POSITION; };

            VD vertD(A v)
            {
                VD o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(HH_Salla(TransformObjectToWorld(v.positionOS.xyz), v.positionOS.xyz, v.uv1.x));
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
            #pragma target 3.5
            #pragma editor_sync_compilation      // editörde ilk açılışta çeşit derlenene kadar çizim atlanıyordu
            #pragma vertex vertN
            #pragma fragment fragN
            #pragma multi_compile_instancing
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT

            struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; float3 uv1 : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct VN { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; };

            VN vertN(A v)
            {
                VN o;
                UNITY_SETUP_INSTANCE_ID(v);
                o.positionCS = TransformWorldToHClip(HH_Salla(TransformObjectToWorld(v.positionOS.xyz), v.positionOS.xyz, v.uv1.x));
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
    FallBack "Universal Render Pipeline/Unlit"
}
