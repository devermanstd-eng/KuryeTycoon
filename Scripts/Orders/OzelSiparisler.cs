using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Özel sipariş türleri (Bills Must Be Paid'in kumbara türleri gibi): fatura ödedikçe yeni türler açılır; her biri daha
    /// kazançlı ama kendi derdiyle gelir. Ek ücret müşterinin teslimat ücretine eklenir (gelir normal teslimatla gelir);
    /// sözü tutamazsan (geç teslim) ek ücret müşteriye iade edilir ve VIP / ünlü müşteride itibar düşer.
    ///  1 Acil (1. fatura): süre %30 kısa, ek ücret %70.
    ///  2 VIP (2.): ek ücret %120; zamanında: itibar biraz artar.
    ///  3 Toplu ofis siparişi (3.): sepet ve komisyon ×3, ek ücret %50.
    ///  4 Kırılgan pasta (4.): ek ücret %90; geç ya da soğuk → iade.
    ///  5 Ünlü müşteri (6.): ek ücret %300; zamanında itibar +0,03, geç −0,1. Günde en çok 2 (u170).
    ///  6 Altın sipariş (8.): nadir (binde 3, günde en çok 1), teslimat ücretinin 25 katı ikramiye (Altın dokunuş rozetiyle 50).
    /// Sadece fatura döngüsü açıkken (Klasik oyun, test dışı). Siparişin notunun başına türü yazılır, haritada altın işaretlenir.
    /// </summary>
    public static class OzelSiparisler
    {
        static string[] _Adlar_d; static int _Adlar_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] Adlar => Dil.Kur(ref _Adlar_d, ref _Adlar_s, () => new string[] { Dil.L("Acil"), "VIP", Dil.L("Toplu ofis siparişi"), Dil.L("Kırılgan pasta"), Dil.L("Ünlü müşteri"), Dil.L("Altın sipariş") });
        static readonly int[] AcilisFaturasi = { 1, 2, 3, 3, 4, 5 };   // u126: faturalar haftalık (önce 1, 2, 3, 4, 6, 8: 3 günde bir)
        static readonly float[] Siklik = { 0.030f, 0.020f, 0.012f, 0.012f, 0.006f, 0.003f };
        static readonly float[] EkOran = { 0.70f, 1.20f, 0.50f, 0.90f, 3.00f, 25f };
        static readonly Color Altin = new Color(1f, 0.8f, 0.2f);

        static int acikTur;   // açılan tür sayısı (ödenen faturaya göre)
        public static int BugunGelen, BugunGec;
        // u170: ünlü müşteri ve altın sipariş günde en çok 2 / 1. Olasılık siparişe bağlı olduğu için büyük şirkette günde 4–5 ünlü
        // geliyordu (120 günlük botta 220 ünlü; itibar ±0,03 / −0,1 ile itibarın asıl belirleyicisi olmuştu, bildirim akışı doluyordu).
        static readonly int[] GunlukSinir = { 0, 0, 0, 0, 2, 1 };
        static readonly int[] bugunTur = new int[6];

        public static int AcikTur => Faturalar.Etkin ? acikTur : 0;

        /// <summary>Faturalar ödenen fatura sayısını bildirir; yeni tür açılınca haber verir.</summary>
        public static void FaturaOdendi(int odenenSayi, bool bildir = true)
        {
            int n = 0;
            for (int i = 0; i < AcilisFaturasi.Length; i++) if (odenenSayi >= AcilisFaturasi[i]) n = i + 1;
            if (n > acikTur && bildir && EventManager.I != null)
                for (int i = acikTur; i < n; i++)
                    EventManager.I.Push(new GameEvent(Dil.F("Yeni sipariş türü: {0}", Adlar[i]), Aciklama(i))
                        .Ozet(Dil.L("Ek ücret"), i == 5 ? "×25" : $"+%{EkOran[i] * 100f:0}", 1).Add(Dil.L("Güzel"), null));
            acikTur = n;
        }

        public static string Aciklama(int i)
        {
            switch (i)
            {
                case 0: return Dil.L("Müşteri acele ediyor: söz verilen süre %30 kısa, karşılığında teslimat ücreti %70 fazla. Geç kalırsan ek ücreti iade edersin.");
                case 1: return Dil.L("VIP müşteri: teslimat ücreti %120 fazla. Zamanında gelirse itibarın biraz artar, geç kalırsan ek ücret iade ve itibar düşer.");
                case 2: return Dil.L("Ofis toplu sipariş veriyor: sepet ve komisyon üç katı, teslimat ücreti %50 fazla.");
                case 3: return Dil.L("Kırılgan pasta: teslimat ücreti %90 fazla. Geç ya da ezik (soğumuş) giderse ek ücret iade.");
                case 4: return Dil.L("Ünlü bir müşteri: teslimat ücreti dört katı. Zamanında gelirse itibar artar, geç kalırsan herkes duyar (itibar −0,1).");
                default: return Dil.L("Altın sipariş: binde birkaç siparişte bir gelir, teslimat ücretinin 25 katı ikramiye taşır.");
            }
        }

        /// <summary>Sipariş oluşunca (OrderManager.SpawnOrder): olasılıkla bir özel tür atanır.</summary>
        public static void Uygula(Order o)
        {
            int n = AcikTur;
            if (n == 0 || o == null || o.catering || o.kargo || o.eczane || o.planli || o.ekspres) return;
            float carpan = Tecrube.Var(Rozet.VipAgi) ? 1.5f : 1f;
            float r = Random.value;
            float top = 0f;
            int tur = -1;
            // nadir olandan sık olana: altın önce denensin
            for (int i = n - 1; i >= 0; i--)
            {
                top += Siklik[i] * carpan;
                if (r < top) { tur = i; break; }
            }
            if (tur < 0) return;
            if (GunlukSinir[tur] > 0 && bugunTur[tur] >= GunlukSinir[tur]) return;
            bugunTur[tur]++;
            o.ozelTur = tur;
            float now = GameClock.I.TotalMinutes;
            if (tur == 2)
            {
                o.basket *= 3;
                o.commissionIncome *= 3;
            }
            float oran = EkOran[tur];
            if (tur == 5 && Tecrube.Var(Rozet.AltinDokunus)) oran *= 2f;
            int ek = Mathf.Max(400, Mathf.RoundToInt(o.deliveryFee * oran / 100f) * 100);
            o.ozelEk = ek;
            o.deliveryFee += ek;
            o.feeExtra += ek;
            if (tur == 0) o.deadlineAt = now + (o.deadlineAt - now) * 0.7f;
            o.customerNote = $"★ {Adlar[tur]}. " + o.customerNote;
            if (!string.IsNullOrEmpty(o.noteTranslation)) o.noteTranslation = $"★ {Adlar[tur]}. " + o.noteTranslation;
            BugunGelen++;
            Telemetry.Add($"Özel sipariş: {Adlar[tur]}");
            if (tur >= 4)
                EventManager.I.Notify(tur == 5
                    ? Dil.F("Altın sipariş! #{0} {1}: {2} ikramiye. Zamanında götür!", o.id, o.shop.Name, GameData.Ft(ek))
                    : Dil.F("Ünlü müşteri #{0} ({1}) sipariş verdi. Geç kalma!", o.id, o.shop.Name));
        }

        public static Color Renk => Altin;

        /// <summary>Teslimde (EconomyManager.RegisterDelivery): geç kaldıysa ek ücret iade, itibar etkisi.</summary>
        public static void Teslim(Order o)
        {
            if (o == null || o.ozelTur < 0 || o.ozelEk <= 0) return;
            float late = o.deliveredAt - o.deadlineAt;
            bool gec = late > 0f && !o.customerFault;
            if (o.ozelTur == 3 && o.deliveredCold) gec = true;
            if (gec)
            {
                BugunGec++;
                EconomyManager.I.Spend(o.ozelEk, Dil.F("#{0} {1} iadesi (geç)", o.id, Adlar[o.ozelTur]), ExpenseCategory.Iade);
                if (o.ozelTur == 1) CompanyProfile.AddReputation(-0.03f);
                if (o.ozelTur == 4) { CompanyProfile.AddReputation(-0.1f); EventManager.I.Notify(Dil.F("Ünlü müşteri #{0} geç kalan siparişini paylaştı. İtibar düştü.", o.id)); }
                return;
            }
            if (o.ozelTur == 1) CompanyProfile.AddReputation(0.01f);
            if (o.ozelTur == 4) { CompanyProfile.AddReputation(0.03f); EventManager.I.Notify(Dil.F("Ünlü müşteri #{0} siparişini zamanında aldı ve paylaştı!", o.id)); }
            if (o.ozelTur == 5) EventManager.I.Notify(Dil.F("Altın sipariş #{0} teslim edildi: +{1} ikramiye!", o.id, GameData.Ft(o.ozelEk)));
        }

        public static void YeniGun() { BugunGelen = 0; BugunGec = 0; System.Array.Clear(bugunTur, 0, bugunTur.Length); }
    }
}
