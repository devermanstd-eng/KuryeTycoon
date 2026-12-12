// Kurye Tycoon — ekran tabanlı tilt-shift (minyatür maket bulanıklığı), u240 deneme
//  • Bulanıklık derinliğe değil ekrandaki yüksekliğe göre artar: ortadaki yatay bant net, üst ve alt kenara doğru güçlenir.
//    Mobil oyunlardaki tilt-shift; alan derinliğinden (Bokeh) çok ucuz: derinlik okumaz, net bantta tek örnek alır.
//  • İki geçiş (yatay + dikey), geçiş başına 9 örnek Gauss. TiltShiftEkran.cs ekran efektlerinden sonra çizer.
//  • _TsBant: x net bandın ortası (uv.y), y net yarı genişlik, z geçiş genişliği (uv), w alt kenarın gücü (1 = üstle aynı).
Shader "KuryeTycoon/TiltShiftEkran"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off
        ZTest Always
        Cull Off
        Blend Off

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

        float4 _TsTexel;
        float4 _TsBant;
        float _TsPiksel;

        float Yaricap(float y)
        {
            float d = y - _TsBant.x;
            float t = saturate((abs(d) - _TsBant.y) / max(1e-3, _TsBant.z));
            t = t * t * (3.0 - 2.0 * t);
            float taraf = d < 0.0 ? _TsBant.w : 1.0;
            return t * _TsPiksel * taraf;
        }

        half4 Bulanik(float2 uv, float2 yon)
        {
            half4 merkez = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv);
            float r = Yaricap(uv.y);
            if (r < 0.35) return merkez;
            float2 adim = yon * _TsTexel.xy * (r * 0.25);
            half4 c = merkez;
            float toplam = 1.0;
            UNITY_UNROLL
            for (int k = 1; k <= 4; k++)
            {
                float w = exp(-(float)(k * k) / 8.0);
                c += (SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv + adim * k) +
                      SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv - adim * k)) * w;
                toplam += 2.0 * w;
            }
            return c / toplam;
        }
        ENDHLSL

        Pass
        {
            Name "TiltShiftYatay"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment FragYatay
            half4 FragYatay(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                return Bulanik(i.texcoord, float2(1, 0));
            }
            ENDHLSL
        }

        Pass
        {
            Name "TiltShiftDikey"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment FragDikey
            half4 FragDikey(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                return Bulanik(i.texcoord, float2(0, 1));
            }
            ENDHLSL
        }
    }
}
