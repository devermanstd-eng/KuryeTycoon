using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kaçak çalışma (hesap paylaşımı): parası sıkışan ya da morali düşük bir kurye hesabını gizlice başka birine kullandırır;
    /// teslimatı kayıtsız ve sigortasız biri yapar. Oyuncu bunu doğrudan görmez, ipuçlarından fark eder.
    ///  • Başlama: ekipte en az 3 kurye ve 10. günden sonra, her gece kurye başına küçük ihtimal (moral ve hesap düşükse artar).
    ///    Kurucu ("Sen") hiç kaçak çalıştırmaz. Kiracı sahibinin çalışmadığı saatlerde de hesabı açar (10:00–23:00).
    ///  • İpuçları (kacakSuphe, 0–1; %40\'ta kartta "Şüpheli"): çalışma saatlerinden 3+ saat fazla çevrimiçi kalmak,
    ///    müşteri "fotoğraftakine benzemiyordu" şikayeti, bisiklet/scooter için fazla hızlı teslimat (kiracı %15 hızlı).
    ///  • Kimlik doğrulama (Kayıtlar > Hesap kuralları): Yok · Ara sıra (her gece %18 yakalar, moral −0,4 puan/gün) ·
    ///    Her vardiya (%65, moral −1,2 puan/gün). Kurye kartında şüpheliye tek seferlik "Selfie iste" (%90 yakalar; temizse
    ///    kurye alınır, moral −3).
    ///  • Başlama (u132): 60 kuryeden sonra kişi başı ihtimal 60/n ile azalır; kimlik doğrulama caydırır (Ara sıra ×0,6, Her vardiya ×0,25).
    ///  • Yakalanınca zor karar: hesabı kapat ya da uyar + ceza kes (itibar düşer). Uyarılmış kurye ikinci kez yakalanırsa hesap kapanır.
    ///  • Yakalanmazsa: ay sonu denetiminde %35 ihtimalle kaçak başına ceza (toplam en çok 2 günlük gelir), itibar düşer; kiracı kaza yaparsa (günde %1,2)
    ///    sigortasız kaza cezası ve büyük itibar kaybı.
    /// Durum kuryenin kendi alanlarında (kacak, kacakGun, kacakSuphe, kacakIpucu, kacakUyarildi, kacakSelfieGun) kayda girer.
    /// </summary>
    public static class KacakCalisma
    {
        static string[] _KontrolAdlari_d; static int _KontrolAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] KontrolAdlari => Dil.Kur(ref _KontrolAdlari_d, ref _KontrolAdlari_s, () => new string[] { Dil.L("Yok"), Dil.L("Ara sıra"), Dil.L("Her vardiya") });
        static readonly float[] YakalamaGunluk = { 0f, 0.18f, 0.65f };
        static readonly float[] MoralGunluk = { 0f, 0.004f, 0.012f };
        const int IlkGun = 10;
        const int EnAzKurye = 3;
        const int FiloEsigi = 60;                                         // u132
        static readonly float[] Caydirma = { 1f, 0.6f, 0.25f };          // u132: kimlik doğrulama kapalı / ara sıra / sık
        public const float SupheEsigi = 0.4f;
        const float DenetimIhtimali = 0.35f;
        const float KazaIhtimali = 0.012f;
        static string[] _Kiracilar_d; static int _Kiracilar_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] Kiracilar => Dil.Kur(ref _Kiracilar_d, ref _Kiracilar_s, () => new string[] { Dil.L("kuzeni"), Dil.L("ev arkadaşı"), Dil.L("bir tanıdığı"), Dil.L("kardeşi"), Dil.L("eski iş arkadaşı") });

        static string Ft(long v) => GameData.Ft(v);
        static int Kontrol => KayitSistemi.I != null ? Mathf.Clamp(KayitSistemi.I.kimlikKontrol, 0, 2) : 0;

        public static string KontrolAciklama(int k)
        {
            switch (k)
            {
                case 1: return Dil.L("Ara sıra selfie: hesabını başkasına kullandıranların yaklaşık yarısı birkaç günde yakalanır; kuryeler biraz sıkılır.");
                case 2: return Dil.L("Her vardiyada selfie: neredeyse hepsi hemen yakalanır; ama kuryeler sıkılır, morali her gün biraz düşer.");
                default: return Dil.L("Kontrol yok: bedava, ama hesabını kiralayan kurye ancak ipuçlarından ya da denetimde ortaya çıkar.");
            }
        }

        /// <summary>Kiracı, sahibinin çalışmadığı saatlerde de hesabı açar.</summary>
        public static float KiraciTercihi(int h) => (h >= 10 && h < 23) ? 0.75f : 0.05f;

        /// <summary>Kiracı genelde daha hızlı (motorlu ya da daha genç): hız uyumsuzluğu ipucu.</summary>
        public static float HizCarpani(Courier c) => c.kacak ? 1.15f : 1f;

        public static bool Supheli(Courier c) => c != null && !c.kurucu && c.kacakSuphe >= SupheEsigi;

        public static bool SelfieIstenebilir(Courier c) => GameClock.I != null && c.kacakSelfieGun != GameClock.I.Day;

        // ================================================================== gün sonu

        /// <summary>Gece yarısı, kuryenin günü sıfırlanmadan önce (CourierManager.OnNewDay).</summary>
        public static void GunSonu(Courier c, GameClock clock)
        {
            if (c == null || c.kurucu || clock == null) return;
            c.kacakSuphe = Mathf.Max(0f, c.kacakSuphe - 0.03f);   // ipuçları zamanla unutulur

            if (c.kacak)
            {
                c.kacakGun++;
                float saat = c.onlineMinutesToday / 60f;
                float beklenen = BeklenenSaat(c, clock);
                if (saat > beklenen + 3f)
                    Ipucu(c, 0.25f, Dil.F("dün {0:0} saat çevrimiçi kaldı, çalışma saatleri günde ~{1:0} saat", saat, beklenen));

                if (Random.value < YakalamaGunluk[Kontrol]) { Yakala(c, Dil.L("kimlik kontrolünde selfie tutmadı"), false); return; }
                if (c.deliveriesToday > 0 && Random.value < KazaIhtimali) { Yakala(c, Dil.L("hesabıyla teslimat yapan kişi kaza yaptı"), true); return; }
                if (Random.value < 0.04f) { c.kacak = false; c.kacakGun = 0; }   // kiracı kendisi bıraktı
            }
            else if (Baslar(c, clock))
            {
                c.kacak = true;
                c.kacakGun = 0;
                Telemetry.Add("Kaçak çalışma başladı");
            }

            if (MoralGunluk[Kontrol] > 0f) c.morale = Mathf.Clamp01(c.morale - MoralGunluk[Kontrol]);
        }

        static bool Baslar(Courier c, GameClock clock)
        {
            var cm = CourierManager.I;
            if (cm == null || cm.Couriers.Count < EnAzKurye || clock.CompanyDay < IlkGun) return false;
            if (c.State == CourierState.Izinli) return false;
            float p = 0.003f;
            if (c.morale < 0.4f) p += 0.006f;
            if (c.balance < 20000) p += 0.003f;
            if (c.kacakUyarildi) p *= 0.5f;
            // u132: büyük filoda kaçak sayısı kurye sayısıyla doğrusal artıyordu (426 kuryede günde ~1,3 yeni kaçak, yılda ~230 "yakalandı"
            // kartı). 60 kuryeden sonra kişi başı ihtimal 60/n ile azalır: şirket genelinde günde en çok ~0,2–0,5 yeni kaçak.
            // Kimlik doğrulama caydırır: Ara sıra ×0,6, Sık ×0,25 (selfie isteneceğini bilen hesabını kiraya vermez).
            int n = cm.Couriers.Count;
            if (n > FiloEsigi) p *= FiloEsigi / (float)n;
            p *= Caydirma[Kontrol];
            return Random.value < p;
        }

        /// <summary>Kuryenin dünkü çalışma saati: Courier.PreferenceAt'e göre kesin çalıştığı saatler.</summary>
        static float BeklenenSaat(Courier c, GameClock clock)
        {
            int dun = (clock.DayOfWeek + 6) % 7, n = 0;
            for (int h = 0; h < 24; h++)
                if (Courier.PreferenceAt(c.occupation, c.scheduleSeed, clock, dun, h) >= 0.5f) n++;
            return n;
        }

        static void Ipucu(Courier c, float miktar, string neden)
        {
            bool onceki = Supheli(c);
            c.kacakSuphe = Mathf.Min(1f, c.kacakSuphe + miktar);
            c.kacakIpucu = neden;
            if (!onceki && Supheli(c))
                EventManager.I.Notify(Dil.F("{0} şüpheli: {1}. Hesabını başkası mı kullanıyor? Ekip > Kuryeler > \"Selfie iste\".", c.ShortName, neden));
        }

        // ================================================================== teslimat

        /// <summary>Her teslimattan sonra (EventManager.RollDeliveryIncident).</summary>
        public static void Teslimat(Order o, Courier c)
        {
            if (o == null || c == null || !c.kacak) return;
            if (Random.value < 0.10f)
            {
                o.rating = Mathf.Max(1f, o.rating - 1f);
                Itibar.Olay(-0.01f);
                Ipucu(c, 0.2f, Dil.F("#{0} müşterisi: \"gelen kurye uygulamadaki fotoğrafa benzemiyordu\"", o.id));
            }
            else if ((c.vehicle == VehicleKind.Bisiklet || c.vehicle == VehicleKind.EScooter) && Random.value < 0.12f)
                Ipucu(c, 0.06f, Dil.F("#{0} teslimatı bir {1} için fazla hızlıydı", o.id, c.V.name.ToLowerInvariant()));
        }

        // ================================================================== selfie

        /// <summary>Kurye kartındaki "Selfie iste": şüpheli kuryeden kimlik doğrulaması (günde bir kez).</summary>
        public static void SelfieIste(Courier c)
        {
            if (c == null || GameClock.I == null || !SelfieIstenebilir(c)) return;
            c.kacakSelfieGun = GameClock.I.Day;
            if (c.kacak && Random.value < 0.9f) { Yakala(c, Dil.L("istediğin selfie tutmadı"), false); return; }
            c.kacakSuphe = 0f;
            c.kacakIpucu = "";
            c.morale = Mathf.Max(0f, c.morale - 0.03f);
            PlatformDuyurulari.KimlikDogrulandi(c);
            EventManager.I.Notify(Dil.F("{0} selfie gönderdi: hesabını kendisi kullanıyor. Şüphelenilmesine biraz alındı (moral −3).", c.ShortName));
        }

        // ================================================================== yakalanma

        static long CezaBirimi() => GameData.Round10(Mathf.Max(12000f, CrisisManager.AvgDailyIncome() * 0.5f));

        static void Yakala(Courier c, string neden, bool kaza)
        {
            c.kacak = false;
            c.kacakGun = 0;
            c.kacakSuphe = 0f;
            c.kacakIpucu = "";
            Telemetry.Add(kaza ? "Kaçak çalışma: kiracı kaza yaptı" : "Kaçak çalışma yakalandı");
            string kim = Kiracilar[Random.Range(0, Kiracilar.Length)];

            string kazaYazi = "";
            if (kaza)
            {
                long kazaCeza = GameData.Round10(Mathf.Max(32000f, CrisisManager.AvgDailyIncome() * 2f));
                EconomyManager.I.Spend(kazaCeza, Dil.F("Sigortasız kaza (hesap paylaşımı: {0})", c.courierName), ExpenseCategory.Kaza);
                Itibar.Olay(-0.2f);
                kazaYazi = Dil.F("\nKayıtsız ve sigortasız biri senin adına teslimat yaparken kaza yaptı; masraf ve ceza {0} senden kesildi, haber yerel basına düştü (itibar −0,2).", Ft(kazaCeza));
            }

            if (c.kacakUyarildi)
            {
                var cr = c;
                EventManager.I.Push(new GameEvent(Dil.L("Hesap paylaşımı: ikinci kez"),
                        Dil.F("{0} uyarılmasına rağmen hesabını yine başkasına ({1}) kullandırmış ({2}). Kural gereği hesabı kapanıyor.{3}", c.courierName, kim, neden, kazaYazi))
                    .Add(Dil.L("Hesabını kapat"), () => CourierManager.I.Fire(cr)));
                return;
            }

            long ceza = CezaBirimi();
            var k = c;
            EventManager.I.Push(new GameEvent(Dil.L("Hesap paylaşımı yakalandı"),
                    Dil.F("{0}'ın hesabıyla {1} teslimat yapıyormuş ({2}). {3} parasının yetmediğini söylüyor. ", c.courierName, kim, neden, c.ShortName) +
                    Dil.F("Kayıtsız biri senin adına teslimat yapıyordu: kimliği doğrulanmamış, sigortası yok.{0}", kazaYazi))
                .Add(Dil.L("Hesabını kapat (diğer kuryelerin morali biraz düşer)"), () =>
                {
                    if (CourierManager.I.Fire(k))
                        foreach (var o in CourierManager.I.Couriers) o.morale = Mathf.Max(0f, o.morale - 0.02f);
                })
                .Add(Dil.F("Uyar, {0} ceza kes ve devam et (itibar düşer; tekrar ederse hesap kapanır)", Ft(ceza)), () =>
                {
                    long alinan = System.Math.Min(k.balance, ceza);
                    k.balance -= alinan;   // şirketin kuryeye borcu azalır: ceza fiilen kuryeden çıkar
                    k.kacakUyarildi = true;
                    k.morale = Mathf.Max(0f, k.morale - 0.1f);
                    Itibar.Olay(-0.05f);
                    k.AddInbox(Dil.F("Hesap paylaşımı uyarısı: {0} ceza hesabından düşüldü. Tekrar edersen hesabın kapanır.", Ft(alinan)));
                }));
        }

        // ================================================================== ay sonu denetimi

        /// <summary>Ay sonu: platform denetimi hesabını kiralayan kuryeleri bulabilir (kaçak başına ceza, itibar düşer).</summary>
        public static void AyDenetimi()
        {
            var cm = CourierManager.I;
            if (cm == null) return;
            var kacaklar = new List<Courier>();
            foreach (var c in cm.Couriers) if (c.kacak && !c.kurucu) kacaklar.Add(c);
            if (kacaklar.Count == 0 || Random.value >= DenetimIhtimali) return;

            // u131: kaçak başına 1,5 günlük gelir, toplam en çok 2 günlük gelir (en az bir kaçaklık ceza). Eskiden tavan yoktu ve
            // ceza iki kez ölçekleniyordu (günlük gelir × kaçak sayısı, ikisi de şirketle büyür): 365 günlük bot testinde 215 kuryede
            // 9 kaçak 404 321 €, 12 kaçak 527 504 € (13–18 günlük gelir) kesildi ve kasa −568 000 €'ya düştü.
            long birim = CezaBirimi() * 3;
            long tavan = System.Math.Max(birim, CrisisManager.AvgDailyIncome() * 2L);
            long ceza = System.Math.Min(birim * kacaklar.Count, tavan);
            EconomyManager.I.Spend(ceza, Dil.L("Denetim cezası: hesap paylaşımı (kaçak çalışma)"), ExpenseCategory.Vergi);
            Itibar.Olay(-0.1f);
            var adlar = new List<string>();
            foreach (var c in kacaklar)
            {
                adlar.Add(c.ShortName);
                c.kacak = false; c.kacakGun = 0; c.kacakSuphe = 0f; c.kacakIpucu = "";
                c.kacakUyarildi = true;
                c.AddInbox(Dil.L("Denetimde hesabının başkası tarafından kullanıldığı ortaya çıktı. Tekrar edersen hesabın kapanır."));
            }
            Telemetry.Add("Kaçak çalışma: denetimde ortaya çıktı", kacaklar.Count);
            EventManager.I.Push(new GameEvent(Dil.L("Denetim: hesap paylaşımı"),
                Dil.F("Ay sonu denetiminde {0} kurye hesabının ({1}) başkaları tarafından kullanıldığı ortaya çıktı. ", kacaklar.Count, string.Join(", ", adlar)) +
                Dil.F("Ceza: {0}, itibar düştü. Ekip > Başvurular > Kurallar > Selfie kontrolü bunu önler.", Ft(ceza))));
        }
    }
}
