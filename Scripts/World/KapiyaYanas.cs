using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kapıda teslim (u402): kurye, rakip kurye ve robot GÖRÜNTÜSÜNÜ hedefe yaklaşırken yolun ortasından binanın önüne
    /// kaydırır; uzaklaşırken yeniden yola döner. Mantık konumu, yol, süre ve ücret hiç değişmez: yalnız transform'a yazılan
    /// nokta kayar (YolOturt gibi). Bir şey bekletmez: kayma yalnız kapı karesine uzaklığa bağlıdır.
    /// Binanın önündeki nokta: <see cref="CityMap.KapiNoktasi"/>.
    /// </summary>
    public struct KapiyaYanas
    {
        const float Menzil = 1.2f;        // kare: kapı karesine bu kadar kala binaya doğru kaymaya başlar
        const float Yumusatma = 12f;      // 1/sn, gerçek zaman
        /// <summary>Araba binanın dibine girmez, yol kenarına yanaşır.</summary>
        public const float ArabaOrani = 0.4f;

        bool var;
        bool dukkan;
        Vector2Int bina, kapi;
        Vector2 nokta, kayma;

        /// <summary>
        /// konum: mantık konumu · ekran: kaymadan önce çizilecek nokta (yol ya da sürüş şeridi) · hedefVar: bir binaya gidiyor
        /// ya da binanın önünde · oran: 1 tam binanın önü. Çizilecek noktayı döndürür.
        /// </summary>
        public Vector2 Guncelle(Vector2 konum, Vector2 ekran, bool hedefVar, bool yeniDukkan, Vector2Int yeniBina, Vector2Int yeniKapi, float oran, float dt)
        {
            if (hedefVar && (!var || yeniBina != bina || yeniKapi != kapi || yeniDukkan != dukkan))
            {
                // Az önceki kapıdan ayrılmadan yenisine atlamaz: önce yola çıkar
                float eski = var ? Vector2.Distance(konum, kapi) : float.MaxValue;
                if (eski >= Menzil || Vector2.Distance(konum, yeniKapi) <= eski)
                {
                    var = true;
                    bina = yeniBina;
                    kapi = yeniKapi;
                    dukkan = yeniDukkan;
                    nokta = CityMap.KapiNoktasi(bina, kapi, dukkan);
                }
            }
            Vector2 hedefKayma = Vector2.zero;
            if (var)
            {
                float t = Mathf.Clamp01(1f - Vector2.Distance(konum, kapi) / Menzil);
                hedefKayma = (nokta - ekran) * (t * t * (3f - 2f * t) * oran);
            }
            kayma = Vector2.Lerp(kayma, hedefKayma, 1f - Mathf.Exp(-Yumusatma * Mathf.Max(0f, dt)));
            return ekran + kayma;
        }
    }
}
