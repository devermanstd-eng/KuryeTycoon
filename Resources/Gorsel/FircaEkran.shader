// Fırça filtresinin tam ekran hali (B1, GarajStil.cs): ana menü garajının UI Toolkit filtresinin (FircaFiltre.shader) şehir kamerası için
// URP kopyası. Aynı adımlar ve ana menünün toon değerleri (UiAnaMenuFirca.cs: GucToon, GrenToon, GeceToon, düzleştirme yok, sabit tohum):
//   1) kenar kaydırma: yatayda uzun / dikeyde ince bantlı gürültüye göre birkaç piksel öteden okuma (renk sınırları fırça gibi dişli),
//      okuma piksel merkezine çekilir (düz alanlar keskin kalır)
//   2) gren: piksel başına çok ince, sabit parlaklık gürültüsü
//   3) gece tonu: koyu bölgeler hafifçe laciverte
// Hedef şehirde bu geçiş çalışmaz: aynı desen (FircaDesen.hlsl) kontur geçişinde uygulanır (HedefCizgi.shader, _Firca).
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

            #include "FircaDesen.hlsl"

            half4 frag (Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 boy = _ScreenParams.xy;                 // desen hep ekran pikselinde: çözünürlük ölçeğiyle büyüyüp küçülmez
                float2 boyDoku = _ScaledScreenParams.xy;       // okunan doku ölçek küçükken ekrandan küçük
                float2 t = 1.0 / boyDoku;
                float2 px = i.texcoord * boy;

                float2 d = FD_Kay(px, _Tohum, _Guc);
                // 24.12: desen birkaç pikselde bir döner ve okuma pikseller arasında kayar: kenar dalgalanır ama basamaklanmaz. Kesir
                // sertleştirilir: düz alan ve kenar bulanıklaşmaz
                float2 q = (px + d) * (boyDoku / boy) - 0.5;
                float2 kes = smoothstep(0.2, 0.8, frac(q));
                float2 uv = clamp((floor(q) + 0.5 + kes) * t, 0.5 * t, 1.0 - 0.5 * t);

                half4 merkez = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv);
                float3 renk = FD_Renk(LinearToSRGB(merkez.rgb), px, _Gren, _GeceTon);
                return half4(SRGBToLinear(saturate(renk)), merkez.a);
            }
            ENDHLSL
        }
    }
}
