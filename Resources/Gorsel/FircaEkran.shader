// Fırça filtresinin tam ekran hali (B1, GarajStil.cs): ana menü garajının UI Toolkit filtresinin (FircaFiltre.shader) şehir kamerası için
// URP kopyası. Aynı adımlar ve ana menünün toon değerleri (UiAnaMenuFirca.cs: GucToon, GrenToon, GeceToon, düzleştirme yok, sabit tohum):
//   1) kenar kaydırma: yatayda uzun / dikeyde ince bantlı gürültüye göre birkaç piksel öteden okuma (renk sınırları fırça gibi dişli),
//      okuma piksel merkezine çekilir (düz alanlar keskin kalır)
//   2) gren: piksel başına çok ince, sabit parlaklık gürültüsü
//   3) gece tonu: koyu bölgeler hafifçe laciverte
// UI filtresi gama uzayında çalışır; burada kamera dokusu doğrusal: renk gamaya çevrilip işlenir ve geri çevrilir (aynı sonuç).
Shader "KuryeTycoon/FircaEkran"
{
    Properties
    {
        _Guc ("Kenar kaydırma (px)", Float) = 0.8
        _Gren ("Gren", Float) = 0.025
        _Tohum ("Tohum", Float) = 7
        _GeceTon ("Gece tonu", Float) = 0.12
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off

        Pass
        {
            Name "Firca"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            float _Guc, _Gren, _Tohum, _GeceTon;

            float Karma(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            float Gurultu(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                float2 u = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(Karma(i), Karma(i + float2(1, 0)), u.x),
                            lerp(Karma(i + float2(0, 1)), Karma(i + float2(1, 1)), u.x), u.y);
            }

            half4 frag (Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 boy = _ScreenParams.xy;                 // desen hep ekran pikselinde: çözünürlük ölçeğiyle büyüyüp küçülmez
                float2 boyDoku = _ScaledScreenParams.xy;       // okunan doku ölçek küçükken ekrandan küçük
                float2 t = 1.0 / boyDoku;
                float2 px = i.texcoord * boy;

                float2 s = float2(_Tohum * 17.13, _Tohum * 7.77);
                float nx = Gurultu(px * float2(1.0 / 34.0, 1.0 / 7.0) + s)
                         + 0.5 * Gurultu(px * float2(1.0 / 13.0, 1.0 / 4.0) + s * 1.7 + 3.1);
                float ny = Gurultu(px * float2(1.0 / 7.0, 1.0 / 34.0) + s + 31.7)
                         + 0.5 * Gurultu(px * float2(1.0 / 4.0, 1.0 / 13.0) + s * 1.3 + 11.1);
                float2 d = (float2(nx, ny) / 1.5 - 0.5) * 2.0 * _Guc * float2(1.0, 0.45);
                // 24.12: desen birkaç pikselde bir döner ve okuma pikseller arasında kayar: kenar dalgalanır ama basamaklanmaz. Kesir
                // sertleştirilir: düz alan ve kenar bulanıklaşmaz
                float2 q = (px + d) * (boyDoku / boy) - 0.5;
                float2 kes = smoothstep(0.2, 0.8, frac(q));
                float2 uv = clamp((floor(q) + 0.5 + kes) * t, 0.5 * t, 1.0 - 0.5 * t);

                half4 merkez = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv);
                float3 renk = LinearToSRGB(merkez.rgb);

                float g = Karma(floor(px) + float2(17.3, 5.9)) - 0.5;
                renk *= 1.0 + g * _Gren * 2.0;

                float l = dot(renk, float3(0.2126, 0.7152, 0.0722));
                renk = lerp(renk, renk * float3(0.80, 0.84, 1.18), _GeceTon * saturate(1.0 - l * 3.0));

                return half4(SRGBToLinear(saturate(renk)), merkez.a);
            }
            ENDHLSL
        }
    }
}
