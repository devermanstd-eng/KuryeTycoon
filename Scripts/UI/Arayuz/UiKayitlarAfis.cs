using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u293 (u294: yavaşladı, ipler düz): toon Kayıtlı oyunlar ekranındaki açıklama BEZ AFİŞİ gerçek kumaş gibi dalgalanır (u292'deki bütün afişi döndüren
    /// sallantı "yapay" bulundu). Afiş resmi (Resources/UI/ArayuzToon/bez_afis.png, 1280x230) arayüzde düz arka plan olarak
    /// değil, ızgara bir ağ (mesh) olarak çizilir ve her karede noktaları kaydırılır:
    ///  • İplerin üst ucu (resmin üst kenarı, duvardaki kablo kanalı) SABİT; ipler kuşgözüyle birlikte hafifçe salınır.
    ///  • Kumaşın üst kenarı iki köşeden bağlı: köşeler az, arası biraz daha oynar; aşağı indikçe oynama artar, alt kenar en
    ///    çok (esintiyle kalkıp iner; kalkınca altındaki kâğıtlar görünür).
    ///  • Rüzgâr: sağa ve sola giden iki dalga + yavaş değişen esinti şiddeti (bazen durgun, bazen bir "sert esinti").
    ///  • Kıvrımın eğimine göre nokta rengi hafifçe koyulaşır (ışığa dönük yüz açık, dönmeyen koyu): kıvrım gölgesi.
    ///  • Afişin yazısı kumaşın ortasıyla birlikte kayar (basılı yazı gibi).
    /// Yapı: kap (tuvalde, yüzdeli yer) > [kumaş ağı (arkada), yazı]. Görünüm: KayitlarToon.uss > .kys-ust-esya.gs-aciklama
    /// (yazının boyu, iç boşluğu); resmi bu dosya çizer.
    /// </summary>
    public partial class GameUI
    {
        const int KafNx = 40, KafNy = 10;
        // resimde (0–1): kumaşın üst kenarı, kuşgözlerinin yeri, kumaşın alt kenarı (kurulum_form.py > esya_bez_afis)
        const float KafKumasUst = 70f / 230f, KafKusgozY = 86f / 230f, KafKumasAlt = 196f / 230f;
        const float KafIpU = 58f / 1280f;   // iplerin (kuşgözlerinin) yatay yeri, soldan; sağdaki 1 - bu

        void KysAfisKumasKur(VisualElement yazi)
        {
            var kap = yazi.parent;
            if (kap == null) return;
            var doku = Resources.Load<Texture2D>("UI/ArayuzToon/bez_afis");
            if (doku == null) return;   // resim yoksa USS'teki düz arka plan kalır

            // yazının yerini (yüzdeli konum, ortalama) yeni bir kaba ver; yazı kabın içinde akışa girer, kabın boyunu o belirler
            var afis = new VisualElement { name = "kys-afis", pickingMode = PickingMode.Ignore };
            afis.AddToClassList("kys-afis");
            kap.Insert(kap.IndexOf(yazi), afis);
            afis.style.position = Position.Absolute;
            afis.style.left = yazi.style.left;
            afis.style.top = yazi.style.top;
            afis.style.translate = new Translate(Length.Percent(-50f), Length.Percent(-50f));
            afis.Add(yazi);
            yazi.style.position = Position.Relative;
            yazi.style.left = StyleKeyword.Null;
            yazi.style.top = StyleKeyword.Null;
            yazi.style.translate = new Translate(0f, 0f);
            yazi.style.backgroundImage = new StyleBackground(StyleKeyword.None);

            var kumas = new VisualElement { name = "kys-afis-kumas", pickingMode = PickingMode.Ignore };
            kumas.style.position = Position.Absolute;
            kumas.style.left = 0f; kumas.style.top = 0f; kumas.style.right = 0f; kumas.style.bottom = 0f;
            afis.Insert(0, kumas);

            int nv = (KafNx + 1) * (KafNy + 1);
            var noktalar = new Vertex[nv];
            var dizin = new ushort[KafNx * KafNy * 6];
            int k = 0;
            for (int j = 0; j < KafNy; j++)
                for (int i = 0; i < KafNx; i++)
                {
                    ushort a = (ushort)(j * (KafNx + 1) + i), b = (ushort)(a + 1), d = (ushort)(a + KafNx + 1), c = (ushort)(d + 1);
                    // ekran y aşağı: sol üst, sağ üst, sağ alt (saat yönü) + sol üst, sağ alt, sol alt
                    dizin[k++] = a; dizin[k++] = b; dizin[k++] = c;
                    dizin[k++] = a; dizin[k++] = c; dizin[k++] = d;
                }
            // satırlar: üst kenar, ipler, kumaşın üst kenarı ve kuşgözü çevresi sık; aşağısı eşit
            var vSat = new float[KafNy + 1];
            vSat[0] = 0f; vSat[1] = KafKumasUst * 0.5f; vSat[2] = KafKumasUst; vSat[3] = KafKusgozY;
            for (int j = 4; j <= KafNy; j++) vSat[j] = Mathf.Lerp(KafKusgozY, 1f, (j - 3f) / (KafNy - 3f));

            // u294: dalgalar ~2.5 kat yavaş (eskisi "çok hızlı" bulundu): dalga hızları 2.1 / 1.37 / 0.83 → 0.75 / 0.48 / 0.31
            float faz = Random.Range(0f, 50f);
            float t = 0f;
            Vector2 yaziKay = Vector2.zero;

            // u,v (0–1, resimde) → kayma (piksel; afişin o anki boyuna göre).
            // u294: ip bölgesi (kumaşın üstü) kumaş gibi bükülmez: her ip, üst ucu sabit DÜZ bir ip gibi kuşgözüyle birlikte
            // döner (kayma = kuşgözünün kayması × yükseklik oranı). Eskiden ip bölgesi de dalgaya göre eğilip bükülüyordu.
            Vector2 Kayma(float u, float v, float g, float h)
            {
                if (v < KafKumasUst)
                {
                    float ipU = u < 0.5f ? KafIpU : 1f - KafIpU;
                    return KumasKayma(ipU, KafKusgozY, g, h) * (v / KafKusgozY);
                }
                return KumasKayma(u, v, g, h);
            }

            Vector2 KumasKayma(float u, float v, float g, float h)
            {
                // esinti şiddeti: yavaş değişir, arada sert esinti
                float es = 0.55f + 0.30f * Mathf.Sin(t * 0.13f) * Mathf.Sin(t * 0.07f + 1.3f) + 0.25f * Mathf.Max(0f, Mathf.Sin(t * 0.09f + 0.7f)) * Mathf.Max(0f, Mathf.Sin(t * 0.42f));
                // kumaşta aşağı inildikçe serbestlik (üst kenar 0.15, alt kenar 1)
                float s = Mathf.Lerp(0.15f, 1f, Mathf.Clamp01((v - KafKumasUst) / (KafKumasAlt - KafKumasUst)));
                // köşelerde bağlı: üst kenarda iki uç neredeyse sabit, aşağıda uçlar da serbest
                float uc = Mathf.Sin(Mathf.Clamp01(u) * Mathf.PI);
                float bag = Mathf.Lerp(Mathf.Pow(uc, 0.6f), 0.55f + 0.45f * uc, Mathf.Clamp01((v - KafKusgozY) / (KafKumasAlt - KafKusgozY)));
                float x = u * g;
                // iki yöne giden dalgalar (piksel cinsinden dalga boyu; afiş ne kadar genişse o kadar dalga)
                float d1 = Mathf.Sin(x * 0.0165f - t * 0.75f + faz);
                float d2 = Mathf.Sin(x * 0.0290f + t * 0.48f + 0.8f * faz);
                float d3 = Mathf.Sin(x * 0.0071f - t * 0.31f + 2.1f);
                float dy = es * s * bag * (3.2f * d1 + 1.6f * d2 + 2.2f * d3);
                // sert esintide alt kenar kalkar (yukarı = eksi), altındakiler görünür
                dy -= es * es * s * s * bag * 3.5f * (0.5f + 0.5f * Mathf.Sin(t * 0.35f + x * 0.004f));
                float dx = es * s * 1.4f * Mathf.Sin(x * 0.011f - t * 0.6f + 1.7f + v * 2f);
                return new Vector2(dx, dy);
            }

            kumas.generateVisualContent += mgc =>
            {
                var r = kumas.contentRect;
                float g = r.width, h = r.height;
                if (g < 2f || h < 2f) return;
                var md = mgc.Allocate(nv, dizin.Length, doku);
                var uvb = md.uvRegion;
                for (int j = 0; j <= KafNy; j++)
                {
                    float v = vSat[j];
                    for (int i = 0; i <= KafNx; i++)
                    {
                        float u = i / (float)KafNx;
                        var kay = Kayma(u, v, g, h);
                        // kıvrım gölgesi: dalganın sağa eğimi (ışık sol üstten): eğim aşağıysa koyu
                        var kay2 = Kayma(u + 1f / KafNx, v, g, h);
                        float egim = (kay2.y - kay.y) / Mathf.Max(1f, g / KafNx);
                        float ton = Mathf.Clamp(1f - 0.9f * Mathf.Max(0f, egim) - 0.25f * Mathf.Max(0f, -egim), 0.82f, 1f);
                        if (v < KafKumasUst) ton = 1f;
                        byte tb = (byte)Mathf.RoundToInt(ton * 255f);
                        noktalar[j * (KafNx + 1) + i] = new Vertex
                        {
                            position = new Vector3(u * g + kay.x, v * h + kay.y, Vertex.nearZ),
                            tint = new Color32(tb, tb, tb, 255),
                            uv = new Vector2(uvb.xMin + u * uvb.width, uvb.yMin + (1f - v) * uvb.height)
                        };
                    }
                }
                md.SetAllVertices(noktalar);
                md.SetAllIndices(dizin);
                // basılı yazı kumaşın ortasıyla birlikte kayar
                yaziKay = Kayma(0.5f, (KafKusgozY + KafKumasAlt) * 0.5f, g, h);
            };

            afis.schedule.Execute(() =>
            {
                t = Time.realtimeSinceStartup;
                kumas.MarkDirtyRepaint();
                yazi.style.translate = new Translate(yaziKay.x, yaziKay.y);
            }).Every(16);
        }
    }
}
