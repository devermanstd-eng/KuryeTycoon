// Fırça filtresi (UI Toolkit özel filtresi; deneme, u245): ana menü garajının tuvaline uygulanır (UiAnaMenuFirca.cs).
// Referans görünüm: düz renkler, kenarları fırça gibi pürüzlü ve "kaynayan" (her adımda değişen), yüzeyde ince gren,
// gölgelerde lacivert ton. Dört adım, tek geçiş:
//   1) Kaydırma: piksel, yatayda uzun / dikeyde ince bantlı gürültüye göre birkaç piksel öteden okunur. Düz yüzeyin
//      ortasında renk aynı kaldığı için görünmez; yalnız renk sınırlarında kenar dişli, fırça gibi olur.
//      _Tohum adım adım (saniyede birkaç kez) değişir: kenarlar elle çizilmiş animasyondaki gibi kaynar.
//   2) Düzleştirme: Kuwahara (4 çeyrek x 3x3 örnek; en az değişkenli çeyreğin ortalaması). Render'ın yumuşak
//      geçişlerini düz boya lekelerine çevirir, kenarları keskin bırakır.
//   3) Gren: piksel başına çok ince, SABİT parlaklık gürültüsü (kâğıt / pastel dokusu).
//   4) Gece tonu: koyu bölgeler hafifçe laciverte çekilir.
// Girdi UI Toolkit'in ara dokusudur (önceden alfa ile çarpılmış); okumalar kaynak alanın dışına taşmaz (kıskaç).
Shader "KuryeTycoon/UI/FircaFiltre"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Guc ("Kenar kaydırma (px)", Float) = 3
        _Gren ("Gren", Float) = 0.05
        _Tohum ("Tohum", Float) = 0
        _Duzlestir ("Düzleştirme adımı (px)", Float) = 1.5
        _GeceTon ("Gece tonu", Float) = 0.3
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        Blend One Zero
        ZWrite Off
        ZTest Always
        Cull Off

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #pragma multi_compile _ _UIE_OUTPUT_LINEAR

            #include "UnityCG.cginc"
            #include "UnityUIEFilter.cginc"

            struct v2f
            {
                float4 vertex : SV_POSITION;
                float2 uv : TEXCOORD0;
                uint rectIndex : TEXCOORD1;
            };

            sampler2D _MainTex;
            float4 _MainTex_ST;
            float4 _MainTex_TexelSize;
            float _Guc, _Gren, _Tohum, _Duzlestir, _GeceTon;

            v2f vert (FilterVertexInput v)
            {
                v2f o;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.rectIndex = GetFilterRectIndex(v);
                return o;
            }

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

            static const float2 Ceyrek[4] = { float2(-1, -1), float2(1, -1), float2(-1, 1), float2(1, 1) };

            half4 frag (v2f i) : SV_Target
            {
                float4 alan = GetFilterUVRect(i.rectIndex);
                float2 t = _MainTex_TexelSize.xy;
                float2 alt = alan.xy + 0.5 * t;
                float2 ust = alan.xy + alan.zw - 0.5 * t;
                float2 px = (i.uv - alan.xy) / t;   // öğe içinde piksel konumu (kaydırma, gren bu uzayda)

                // 1) fırça kenarı: yatay bantlı (x kaydırma) ve dikey bantlı (y kaydırma) iki katmanlı gürültü
                float2 s = float2(_Tohum * 17.13, _Tohum * 7.77);
                float nx = Gurultu(px * float2(1.0 / 30.0, 1.0 / 2.2) + s)
                         + 0.5 * Gurultu(px * float2(1.0 / 11.0, 1.0 / 1.1) + s * 1.7 + 3.1);
                float ny = Gurultu(px * float2(1.0 / 2.2, 1.0 / 30.0) + s + 31.7)
                         + 0.5 * Gurultu(px * float2(1.0 / 1.1, 1.0 / 11.0) + s * 1.3 + 11.1);
                float2 d = (float2(nx, ny) / 1.5 - 0.5) * 2.0 * _Guc * float2(1.0, 0.45);   // ince yatay çizgili, fırça darbesi gibi dişler
                // kaydırılan okuma tam piksel merkezine oturur: kesirli kaydırma çift doğrusal örneklemeyle bütün resmi
                // yumuşatıyordu ("net değil"); böylece düz alanlar keskin kalır, yalnız renk sınırları dişlenir
                float2 uv = clamp(alan.xy + (floor(px + d) + 0.5) * t, alt, ust);

                half4 merkez = tex2D(_MainTex, uv);
                float3 renk = merkez.rgb;

                // 2) düzleştirme (Kuwahara)
                if (_Duzlestir > 0.01)
                {
                    float enAz = 1e9;
                    float3 secilen = renk;
                    [unroll] for (int q = 0; q < 4; q++)
                    {
                        float3 top = 0, top2 = 0;
                        [unroll] for (int y = 0; y < 3; y++)
                        {
                            [unroll] for (int x = 0; x < 3; x++)
                            {
                                float2 o = float2(x, y) * Ceyrek[q] * _Duzlestir * t;
                                float3 c = tex2D(_MainTex, clamp(uv + o, alt, ust)).rgb;
                                top += c;
                                top2 += c * c;
                            }
                        }
                        float3 ort = top / 9.0;
                        float3 v = top2 / 9.0 - ort * ort;
                        float vs = v.r + v.g + v.b;
                        if (vs < enAz) { enAz = vs; secilen = ort; }
                    }
                    renk = secilen;
                }

                // 3) gren (her kaynamada değişir)
                float g = Karma(floor(px) + float2(17.3, 5.9)) - 0.5;   // gren sabit (kaynamayla değişmez: titreşim yapıyordu)
                renk *= 1.0 + g * _Gren * 2.0;

                // 4) gece tonu: koyu bölgeler laciverte
                float l = dot(renk, float3(0.2126, 0.7152, 0.0722));
                renk = lerp(renk, renk * float3(0.80, 0.84, 1.18), _GeceTon * saturate(1.0 - l * 3.0));

                half4 col = half4(renk, merkez.a);
                #if UIE_OUTPUT_LINEAR
                col.rgb = GammaToLinearSpace(col.rgb);
                #endif
                return col;
            }
            ENDCG
        }
    }
}
