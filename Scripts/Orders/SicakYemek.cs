using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Sıcak yemeğin soğuması (kuryeyle teslimat):
    ///  • Çantada: çantasız 15 dk, termal çantayla 30 dk (+ Ar-Ge yeni nesil çanta 8 dk) sıcak kalır.
    ///  • Hava: soğukta bu süre %15, karda ve fırtınada %25 kısalır (termal çanta bu kaybın yarısını önler).
    ///  • Tezgâhta: yemek hazır olduktan sonra kurye geç gelirse restoranda da soğur. İlk 5 dk ısıtıcı altında tutulur,
    ///    sonrası açıkta 15 dk'da soğur gibi sayılır (hava etkilemez, içeride).
    ///  Soğuma payı = tezgâh / 15 + yol / çanta süresi; 1'i geçerse soğuk gider (puan −0,8, dükkân memnuniyeti düşer,
    ///  müşteri bazen iade ister: Dolandiricilik.Teslimat).
    /// </summary>
    public static class SicakYemek
    {
        public const float TezgahPayi = 5f;
        const float Acik = 15f;

        public static float HavaCarpani
        {
            get
            {
                var w = WeatherSystem.I;
                if (w == null) return 1f;
                switch (w.Current)
                {
                    case WeatherKind.Soguk: return 0.85f;
                    case WeatherKind.Karli:
                    case WeatherKind.Firtina: return 0.75f;
                    default: return 1f;
                }
            }
        }

        static float CantaSuresi(Courier c, bool hava)
        {
            bool termal = c != null && c.Has(EquipmentKind.TermalCanta);
            float baz = (termal ? 30f : Acik) + ArGe.TermalEk;
            if (!hava) return baz;
            float h = HavaCarpani;
            if (termal) h = 1f - (1f - h) * 0.5f;
            return baz * h;
        }

        public static float Tezgah(Order o) => Mathf.Max(0f, o.pickedAt - o.readyAt - TezgahPayi);

        /// <summary>Teslimatta: soğuk mu? sebep 1 yol uzun, 2 restoranda bekledi, 3 hava.</summary>
        public static bool Soguk(Order o, Courier c, float now, out byte sebep)
        {
            sebep = 0;
            float yol = now - o.pickedAt, tez = Tezgah(o);
            float pay = tez / Acik + yol / CantaSuresi(c, true);
            if (pay <= 1f) return false;
            if (yol / CantaSuresi(c, true) <= 1f && tez > 0f) sebep = 2;                 // yol tek başına yeterdi: tezgâhta soğudu
            else if (tez / Acik + yol / CantaSuresi(c, false) <= 1f) sebep = 3;          // normal havada yetişirdi
            else sebep = 1;
            if (sebep == 2) Telemetry.DayColdTezgah++;
            if (sebep == 3) Telemetry.DayColdHava++;
            return true;
        }

        public static string Etiket(Order o) =>
            o.sogukSebep == 2 ? Dil.L("soğuk (restoranda bekledi)") : o.sogukSebep == 3 ? Dil.L("soğuk (hava)") : Dil.L("soğuk");

        public static string Aciklama(Order o)
        {
            switch (o.sogukSebep)
            {
                case 2: return Dil.F("Yemek soğuk teslim edildi: hazır olduktan sonra restoranda {0:0} dk kurye bekledi.", o.pickedAt - o.readyAt);
                case 3: return Dil.L("Yemek soğuk teslim edildi: soğuk havada çabuk soğudu (termal çanta yardımcı olur).");
                default: return Dil.L("Yemek soğuk teslim edildi: yolda çok uzun kaldı.");
            }
        }

        public static string RaporSatiri()
        {
            int n = Telemetry.DayCold;
            var ek = new System.Collections.Generic.List<string>();
            if (Telemetry.DayColdTezgah > 0) ek.Add(Dil.F("{0}'i restoranda kurye beklerken", Telemetry.DayColdTezgah));
            if (Telemetry.DayColdHava > 0) ek.Add(Dil.F("{0}'i soğuk hava yüzünden", Telemetry.DayColdHava));
            return Dil.F("{0} sıcak yemek soğuk gitti", n) + (ek.Count > 0 ? $" ({string.Join(", ", ek)})" : "");
        }
    }
}
