using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Kurulum kredisinin bir taksiti.</summary>
    [System.Serializable]
    public class Installment
    {
        public int month;      // 1–12
        public int day;        // ayın son günü
        public long amount;    // ödenmesi gereken (kaçırılan taksitler eklenir)
        public long paid;
        public bool closed;    // ödendi ya da kaçırıldı (kalan bir sonrakine aktarıldı)

        public long Remaining => System.Math.Max(0L, amount - paid);
        public int DueDay => GameClock.AbsoluteDay(1, month, day);
        public string DueText => $"{day} {GameClock.MonthNameOf(month)}";
    }

    /// <summary>
    /// Hikaye: Yıllarca TurboDrop'ta kuryelik yaptın. Platformun her ay biraz daha düşen paket ücretinden bıkıp
    /// kendi kurye şirketini kurmaya karar verdin ve Northern Bank'tan 1 000 000 Ft girişimci kredisi aldın.
    /// Kredi faiziyle birlikte Mart–Temmuz arası 5 taksitle geri ödenir (süre baskısı).
    /// Taksit kaçırırsan kredi notun düşer; not biterse banka krediyi geri çağırır ve şirket kapanır.
    /// Erken veya kısmi ödeme yapılabilir. Kredi ödemesi gider değildir, vergiden düşülmez.
    /// (Sınıfın adı eski kayıtlar ve diğer scriptler bozulmasın diye FamilyLoan olarak kaldı.)
    /// </summary>
    public class FamilyLoan : MonoBehaviour
    {
        public static FamilyLoan I { get; private set; }

        public const string Banka = "Northern Bank";
        public const string Temsilci = "Emily Carter";
        public const string EskiSirket = "TurboDrop";
        public const string EskiArkadas = "Ben";

        [Header("Kredi")]
        public long principal = 1000000;          // çekilen kredi (başlangıç kasası)
        [Tooltip("Kredinin toplam faizi (5 aylık vade için)")]
        public float faizOrani = 0.08f;
        // Mart–Temmuz sonu (5 taksit).
        public int[] dueMonths = { 3, 4, 5, 6, 7 };
        public int maxTrust = 3;

        public readonly List<Installment> Schedule = new List<Installment>();
        public int Trust { get; private set; }
        public long TotalPaid { get; private set; }
        public bool Finished { get; private set; }
        public bool Failed { get; private set; }

        /// <summary>Faiz dahil geri ödenecek toplam (eski kayıtlarda faizsiz: anapara).</summary>
        public long Toplam { get; private set; }
        public long Faiz => System.Math.Max(0L, Toplam - principal);

        int deliveriesMilestone;
        bool ready;

        static string Ft(long v) => GameData.Ft(v);

        public long Remaining => Finished ? 0 : System.Math.Max(0L, Toplam - TotalPaid);

        void Awake() { I = this; }

        // ---------- Kayıt ----------

        public LoanSave CaptureSave()
        {
            var s = new LoanSave
            {
                principal = principal, toplam = Toplam, totalPaid = TotalPaid, trust = Trust, deliveriesMilestone = deliveriesMilestone,
                finished = Finished, failed = Failed
            };
            s.schedule.AddRange(Schedule);
            return s;
        }

        /// <summary>Kayıttan yüklerken Init yerine çağrılır: taksitleri geri koyar, başlangıç hikayesini tekrar göstermez.</summary>
        public void InitRestored(LoanSave s)
        {
            // u83: kredisiz başlanmış oyun (serbest mod, sıfırdan başlangıç): taksit planı boş ve bitmiş kaydedilir; yeniden kredi açılmaz
            if (s != null && s.finished && (s.schedule == null || s.schedule.Count == 0)) { BorcsuzBasla(); return; }
            if (s == null || s.schedule == null || s.schedule.Count == 0) { Init(); return; }
            Schedule.Clear();
            Schedule.AddRange(s.schedule);
            Trust = s.trust;
            TotalPaid = s.totalPaid;
            Finished = s.finished;
            Failed = s.failed;
            deliveriesMilestone = s.deliveriesMilestone;
            Toplam = s.toplam > 0 ? s.toplam : principal;   // eski kayıt (aile borcu): faiz yok
            GameClock.I.OnNewDay += OnNewDay;
            ready = true;
        }

        /// <summary>Serbest mod: borç yok (taksit, hikâye kartı ve üst çubuk hapı çıkmaz).</summary>
        public void BorcsuzBasla()
        {
            Schedule.Clear();
            principal = 0;
            Toplam = 0;
            TotalPaid = 0;
            Trust = maxTrust;
            Finished = true;
            ready = true;
        }

        public void Init()
        {
            Trust = maxTrust;
            Toplam = (long)Mathf.Round(principal * (1f + faizOrani) / 1000f) * 1000;
            long each = (Toplam / dueMonths.Length) / 1000 * 1000;
            for (int i = 0; i < dueMonths.Length; i++)
            {
                int m = dueMonths[i];
                long amount = i == dueMonths.Length - 1 ? Toplam - each * (dueMonths.Length - 1) : each;
                Schedule.Add(new Installment { month = m, day = GameClock.MonthLength(m), amount = amount });
            }
            GameClock.I.OnNewDay += OnNewDay;
            ready = true;

            var first = Schedule[0];
            EventManager.I.Push(new GameEvent(Dil.L("Bir hayalin başlangıcı"),
                Dil.F("Üç yıl boyunca {0} mor çantasını taşıdın. Yağmurda, karda, gece yarısı...\n", TurkceEk.In(EskiSirket)) +
                Dil.L("Her ay paket başı ücret biraz daha düştü, uygulama her ay biraz daha çok şey istedi. ") +
                Dil.F("Bir gece vardiya arkadaşın {0} durakta söylendi: \"Bu işi bizden iyi bilen yok, ama parayı hep başkası kazanıyor.\"\n\n", EskiArkadas) +
                Dil.F("Ertesi sabah {0} şubesindeydin. Temsilci {1} iş planını okudu, gözlüğünü çıkardı:\n", TurkceEk.In(Banka), Temsilci) +
                Dil.F("\"{0} girişimci kredisi verebiliriz. Faiziyle {1}, Temmuz sonuna kadar beş taksit. ", Ft(principal), Ft(Toplam)) +
                Dil.L("Taksiti aksatırsanız notunuz düşer; üçüncüsünde krediyi geri çağırırız.\"\n\n") +
                (principal > EconomyManager.I.money
                    ? Dil.F("Ofisin depozitosu, ilk iki kuryenin ekipmanı ve uygulamanın kurulumu {0} tuttu; kasada {1} kaldı.\n\n", Ft(principal - EconomyManager.I.money), Ft(EconomyManager.I.money))
                    : "") +
                Dil.F("Taksitler: her ayın sonunda {0} ({1}, ...). Erken ödeyebilirsin. ", Ft(each), first.DueText) +
                Dil.F("{0} taksit kaçırırsan banka krediyi geri çağırır ve şirket kapanır.\n\n", maxTrust) +
                Dil.F("Eski patronun {0} artık rakibin. Şehirde onlardan başka platformlar da var.\n\n", EskiSirket) +
                Dil.F("{0} ve durağın birkaç eski kuryesi seninle gelmek istiyor: belgeleri hazır, hesapları bugün açılacak.", EskiArkadas))
                .Add(Dil.L("İmzala. Bu sefer kendi şirketim için çalışacağım."), null));
        }

        public Installment NextDue
        {
            get
            {
                foreach (var t in Schedule) if (!t.closed && t.Remaining > 0) return t;
                return null;
            }
        }

        public int DaysUntil(Installment t) => t.DueDay - GameClock.I.Day;

        void OnNewDay()
        {
            if (!ready || Finished || Failed) return;
            var clock = GameClock.I;

            // Vadesi geçen taksit
            var due = NextDue;
            if (due != null && clock.Day > due.DueDay)
            {
                MissInstallment(due);
                return;
            }

            // Hatırlatmalar
            if (due != null)
            {
                int left = DaysUntil(due);
                if (left == 7)
                    EventManager.I.Notify(Dil.F("{0} SMS: \"Kredi taksitinizin ({1}) vadesine 7 gün kaldı: {2}.\"", Banka, Ft(due.Remaining), due.DueText));
                else if (left == 1)
                    EventManager.I.Push(new GameEvent(Dil.L("Yarın taksit günü"),
                        Dil.F("{0} ({1}) e-posta attı: \"Yarın {2}, {3} tutarındaki taksitinizin son günü. ", Temsilci, Banka, due.DueText, Ft(due.Remaining)) +
                        Dil.L("Hesabınızda bakiye bulundurmanızı rica ederiz.\"\n\n") +
                        Dil.F("Kasanda {0} var.", Ft(EconomyManager.I.money)))
                        .Add(Dil.F("Şimdi öde ({0})", Ft(due.Remaining)), () => Pay(due.Remaining))
                        .Add(Dil.L("Yarına kadar biraz daha kazanırım"), null));
            }

            StoryBeats();
        }

        void StoryBeats()
        {
            int total = 0;
            foreach (var c in CourierManager.I.Couriers) total += c.deliveries;
            int[] marks = { 100, 500, 1000, 2500 };
            foreach (int m in marks)
            {
                if (deliveriesMilestone < m && total >= m)
                {
                    deliveriesMilestone = m;
                    string msg = m == 100 ? Dil.F("{0} yazdı: \"Senin kuryeleri gördüm abi! 100 teslimat olmuş, {1}'te herkes seni konuşuyor.\"", EskiArkadas, EskiSirket)
                               : m == 500 ? Dil.F("{0}: \"500 teslimat ha? {1}'te bölge müdürü adını sordu, tedirgin olmuşlar.\"", EskiArkadas, EskiSirket)
                               : m == 1000 ? Dil.F("{0}: \"Bin teslimat! Bizim duraktaki yarı kuryeler sana geçmek istiyor.\"", EskiArkadas)
                               : Dil.F("{0} ({1}): \"Şubede sizin şirketi örnek gösteriyoruz. Büyüme kredisi düşünürseniz kapımız açık.\"", Temsilci, Banka);
                    EventManager.I.Notify(msg);
                }
            }
        }

        /// <summary>Krediye ödeme (erken, kısmi veya tamamı). Önce en eski taksit kapanır.</summary>
        public bool Pay(long amount)
        {
            if (Finished || Failed || amount <= 0) return false;
            amount = System.Math.Min(amount, Remaining);
            if (EconomyManager.I.money < amount)
            {
                EventManager.I.Notify(Dil.F("Kasada yeterli para yok ({0} gerekiyor).", Ft(amount)));
                return false;
            }

            EconomyManager.I.PayLoan(amount, Dil.F("{0} kredi taksiti", Banka));
            TotalPaid += amount;
            if (Faturalar.I != null) Faturalar.I.BankaOdemesi(amount);   // u80: banka taksiti de tecrübe puanı sayılır

            long left = amount;
            foreach (var t in Schedule)
            {
                if (t.closed || left <= 0) continue;
                long take = System.Math.Min(left, t.Remaining);
                t.paid += take;
                left -= take;
                if (t.Remaining == 0)
                {
                    t.closed = true;
                    EventManager.I.Notify(Dil.F("{0} kredi taksiti ödendi. {1}: \"Ödemeniz için teşekkür ederiz.\"", t.DueText, Banka));
                }
            }
            // Erken ödenen fazlalık sonraki taksitlerden düşülmüş olur
            if (Remaining <= 0) Finish();
            return true;
        }

        void MissInstallment(Installment t)
        {
            long unpaid = t.Remaining;
            t.closed = true;
            Trust--;
            CompanyProfile.AddReputation(-0.1f);

            Installment next = null;
            foreach (var s in Schedule) if (!s.closed) { next = s; break; }

            if (Trust <= 0)
            {
                Fail(Dil.F("{0} taksitini de ödeyemedin. {1} krediyi geri çağırdı.", t.DueText, Banka));
                return;
            }

            if (next == null)
            {
                // Son taksit kaçtı: banka 30 gün daha süre verir
                int gm = Mathf.Min(12, t.month + 1);
                next = new Installment { month = gm, day = GameClock.MonthLength(gm), amount = 0 };
                Schedule.Add(next);
            }
            next.amount += unpaid;

            string mood = Trust == 2
                ? Dil.F("{0} aradı, sesi nazik ama kesindi:\n\"Bu sefer gecikme notu düştük. Bir sonraki taksitte sorun çıkmasın lütfen.\"", Temsilci)
                : Dil.F("{0}'tan imzalı bir mektup geldi:\n\"Son uyarıdır. Bir taksit daha ödenmezse kredi sözleşmesi feshedilir ve şirket varlıklarına haciz başlatılır.\"", Banka);

            EventManager.I.Push(new GameEvent(Dil.L("Taksit kaçtı!"),
                Dil.F("{0} taksitinden {1} ödenemedi.\n\n{2}\n\n", t.DueText, Ft(unpaid), mood) +
                Dil.F("Ödenmeyen tutar {0} taksitine eklendi (yeni taksit {1}). ", next.DueText, Ft(next.Remaining)) +
                Dil.F("Kredi notu: {0}/{1}", Trust, maxTrust))
                .Add(Dil.L("Telafi edeceğim."), null));
        }

        void Finish()
        {
            Finished = true;
            foreach (var t in Schedule) t.closed = true;
            CompanyProfile.AddReputation(0.3f);
            foreach (var c in CourierManager.I.Couriers) c.morale = Mathf.Min(1f, c.morale + 0.1f);

            string ending = Trust == maxTrust
                ? Dil.L("Tek bir taksit bile kaçırmadın.")
                : Dil.L("Kolay olmadı, birkaç kez sendeledin ama sonunda başardın.");
            EventManager.I.Push(new GameEvent(Dil.L("Kredi bitti!"),
                Dil.F("Son taksiti yatırdığın akşam {0} seni eski durağa çağırdı, kuryeler sana kahve ısmarladı. {1}\n\n", EskiArkadas, ending) +
                Dil.F("\"Bizden biri patron oldu ve {0}'e kafa tutuyor,\" dedi {1}. \"Unutma nereden geldiğini.\"\n\n", EskiSirket, EskiArkadas) +
                Dil.F("{0} kredisi kapandı. Bundan sonrası tamamen senin: şirketini istediğin kadar büyüt.", Banka))
                .Add(Dil.L("Devam et (serbest mod)"), null));
        }

        void Fail(string reason)
        {
            Failed = true;
            EventManager.I.Push(new GameEvent(Dil.L("Son: Şirket kapandı"),
                reason + Dil.L("\n\nKuryelere veda ettin, dükkanlarla sözleşmeleri bitirdin. Belki bir gün yeniden denersin... ") +
                Dil.F("{0} kapıyı açık bıraktı: \"İstersen yine kuryelik yapabilirsin.\"\n\n", EskiSirket) +
                Dil.F("Ödenen: {0} / {1}", Ft(TotalPaid), Ft(Toplam)))
                .Add(Dil.L("Yeniden başla"), () => GameBootstrap.Restart())
                .Add(Dil.L("Devam et (sadece test için)"), null));
        }

        public string TopBarText
        {
            get
            {
                if (!ready) return "";
                if (Finished) return Dil.L("Kredi: ödendi");
                if (Failed) return Dil.L("Kredi: ödenemedi");
                var n = NextDue;
                if (n == null) return Dil.F("Kredi: {0}", Ft(Remaining));
                return Dil.F("Kredi: {0} · Taksit {1} → {2} ({3} gün) · Not {4}/{5}", Ft(Remaining), Ft(n.Remaining), n.DueText, DaysUntil(n), Trust, maxTrust);
            }
        }
    }
}
