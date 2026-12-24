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

        // ------------------------------------------------------------------ u171: kim soğuk götürüyor?
        // 120 günlük bot testinde sıcak siparişlerin %16,6'sı soğuk gitti, 857 iade ödendi; oyuncu hangi dükkanda ya da kuryede
        // olduğunu göremiyordu. Dükkan: son ~5 günün karnesi (her gün %20 unutulur). Kurye: son siparişlerin kayan ortalaması.

        public const float DukkanEsik = 0.25f, KuryeEsik = 0.30f;

        /// <summary>Sıcak yemek teslim edilince (OrderManager): dükkanın ve kuryenin soğuk karnesi.</summary>
        public static void Kaydet(Order o, Courier c, bool soguk, byte sebep)
        {
            var s = o.shop;
            if (s != null)
            {
                s.sicakSay += 1f;
                if (soguk)
                {
                    if (sebep == 2) s.sogukTezgah += 1f;
                    else if (sebep == 3) s.sogukHava += 1f;
                    else s.sogukYol += 1f;
                }
            }
            if (c != null)
            {
                c.sicakSayi++;
                c.sogukOrani = Mathf.Lerp(c.sogukOrani, soguk ? 1f : 0f, 0.06f);
            }
        }

        public static float DukkanOrani(Shop s)
        {
            if (s == null || s.sicakSay < 6f) return 0f;
            return (s.sogukYol + s.sogukTezgah + s.sogukHava) / s.sicakSay;
        }

        public static bool KuryeSoguk(Courier c) => c != null && c.sicakSayi >= 15 && c.sogukOrani >= KuryeEsik;

        /// <summary>Dükkanda soğumanın asıl sebebi ve ne yapılabileceği.</summary>
        public static string DukkanSebebi(Shop s)
        {
            if (s.sogukTezgah >= s.sogukYol && s.sogukTezgah >= s.sogukHava)
                return Dil.L("yemek hazır olunca kurye geç geliyor, tezgâhta soğuyor: bu bölgeye kurye ekle, dispatcher ya da daha hızlı atama");
            if (s.sogukHava >= s.sogukYol)
                return Dil.L("soğuk havada çabuk soğuyor: kuryelere termal çanta (Ekip > Ekipman)");
            return Dil.L("yolda çok uzun kalıyor (uzak müşteri, toplu sipariş): termal çanta (Ekip > Ekipman) ya da daha hızlı araç");
        }

        static string SebepKisa(Shop s) =>
            s.sogukTezgah >= s.sogukYol && s.sogukTezgah >= s.sogukHava ? Dil.L("kurye geç geliyor")
            : s.sogukHava >= s.sogukYol ? Dil.L("soğuk hava") : Dil.L("yol uzun");

        /// <summary>Dükkan kartı ve Dükkanlar penceresi için satır (sorun yoksa null).</summary>
        public static string DukkanSatiri(Shop s)
        {
            if (s == null || !s.def.hotFood || s.sicakSay < 6f) return null;
            float r = DukkanOrani(s);
            if (r < 0.10f) return Dil.F("Sıcak yemek: son günlerde %{0:0} soğuk gitti.", r * 100f);
            return Dil.F("Sıcak yemek: son günlerde %{0:0} soğuk gitti. Sebep: {1}.", r * 100f, DukkanSebebi(s));
        }

        /// <summary>Dikkat listesi için kısa metin.</summary>
        public static string DukkanUyarisi(Shop s) => Dil.F("{0}: sıcak yemek %{1:0} soğuk gidiyor ({2})", s.Name, DukkanOrani(s) * 100f, SebepKisa(s));

        /// <summary>Kurye kartının sorun listesi için (sorun yoksa null).</summary>
        public static string KuryeSatiri(Courier c)
        {
            if (!KuryeSoguk(c)) return null;
            bool termal = c.Has(EquipmentKind.TermalCanta);
            return Dil.F("Yemeği soğuk götürüyor (~%{0:0})", c.sogukOrani * 100f) + (termal ? "" : Dil.L(": termal çantası yok"));
        }

        public static string RaporSatiri()
        {
            int n = Telemetry.DayCold;
            var ek = new System.Collections.Generic.List<string>();
            if (Telemetry.DayColdTezgah > 0) ek.Add(Dil.F("{0}'i restoranda kurye beklerken", Telemetry.DayColdTezgah));
            if (Telemetry.DayColdHava > 0) ek.Add(Dil.F("{0}'i soğuk hava yüzünden", Telemetry.DayColdHava));
            string satir = Dil.F("{0} sıcak yemek soğuk gitti", n) + (ek.Count > 0 ? $" ({string.Join(", ", ek)})" : "");
            // u171: en çok soğuk giden dükkan ve termal çantasız soğuk götüren kuryeler
            Shop en = null;
            if (CityMap.I != null)
                foreach (var s in CityMap.I.Shops)
                    if (s.contracted && DukkanOrani(s) >= DukkanEsik && (en == null || DukkanOrani(s) > DukkanOrani(en))) en = s;
            if (en != null) satir += Dil.F(". En çok: {0} %{1:0} ({2})", en.Name, DukkanOrani(en) * 100f, SebepKisa(en));
            int cantasiz = 0;
            if (CourierManager.I != null)
                foreach (var c in CourierManager.I.Couriers) if (KuryeSoguk(c) && !c.Has(EquipmentKind.TermalCanta)) cantasiz++;
            if (cantasiz > 0) satir += Dil.F(". {0} kurye yemeği sık soğuk götürüyor ve termal çantası yok (Ekip > Ekipman)", cantasiz);
            return satir;
        }
    }
}
