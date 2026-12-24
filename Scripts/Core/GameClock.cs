using UnityEngine;

namespace KuryeTycoon
{
    public enum Season { Kis, Ilkbahar, Yaz, Sonbahar }

    /// <summary>
    /// Gerçek takvim: 365 gün, gerçek ay uzunlukları.
    /// Şirket 1 Mart'ta, Pazartesi kurulur. Vergi yılı 1 Ocak–31 Aralık.
    /// </summary>
    public class GameClock : MonoBehaviour
    {
        static GameClock instance;
        /// <summary>Statik referans bir şekilde boşalırsa (Unity'de domain reload kapalıyken olabiliyor) sahneden bulunur.</summary>
        public static GameClock I
        {
            get { if (instance == null) instance = FindAnyObjectByType<GameClock>(); return instance; }
            private set { instance = value; }
        }

        static string[] _DayNames_d; static int _DayNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        internal static string[] DayNames => Dil.Kur(ref _DayNames_d, ref _DayNames_s, () => new string[] { Dil.L("Pazartesi"), Dil.L("Salı"), Dil.L("Çarşamba"), Dil.L("Perşembe"), Dil.L("Cuma"), Dil.L("Cumartesi"), Dil.L("Pazar") });
        static string[] _MonthNames_d; static int _MonthNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        internal static string[] MonthNames => Dil.Kur(ref _MonthNames_d, ref _MonthNames_s, () => new string[] { Dil.L("Ocak"), Dil.L("Şubat"), Dil.L("Mart"), Dil.L("Nisan"), Dil.L("Mayıs"), Dil.L("Haziran"), Dil.L("Temmuz"), Dil.L("Ağustos"), Dil.L("Eylül"), Dil.L("Ekim"), Dil.L("Kasım"), Dil.L("Aralık") });
        static readonly int[] MonthDays = { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };

        public const int DaysPerYear = 365;

        [Tooltip("1x hızda gerçek 1 saniyede geçen oyun dakikası")]
        public float minutesPerSecond = 2f;
        [Tooltip("Şirketin kurulduğu ay (1 = Ocak)")]
        public int startMonth = 3;
        public int startHour = 8;

        public float TotalMinutes { get; private set; }
        public float DeltaMinutes { get; private set; }
        /// <summary>Bir karede ilerleyebilecek en fazla oyun dakikası (60 FPS'te 128× ≈ 4,3 dk).</summary>
        public const float MaxKareDakika = 4f;
        /// <summary>Hızı bu sınıra takılan kare sayısı (test raporu için).</summary>
        public int SinirliKare { get; set; }
        public float SpeedMultiplier { get; set; } = 1f;
        public bool Paused { get; set; }
        /// <summary>Bir olay kartı açıkken oyun otomatik durur.</summary>
        public bool EventPause { get; set; }

        /// <summary>Takvimdeki mutlak gün (1. yılın 1 Ocak'ı = 1).</summary>
        public int Day => (int)(TotalMinutes / 1440f) + 1;
        /// <summary>Şirketin kaçıncı günü (kuruluş günü = 1).</summary>
        public int CompanyDay => Day - startDay + 1;
        public int Year => (Day - 1) / DaysPerYear + 1;
        public int DayOfYear => (Day - 1) % DaysPerYear + 1;

        /// <summary>1 = Ocak ... 12 = Aralık</summary>
        public int Month
        {
            get
            {
                int d = DayOfYear;
                for (int m = 0; m < 12; m++)
                {
                    if (d <= MonthDays[m]) return m + 1;
                    d -= MonthDays[m];
                }
                return 12;
            }
        }

        public int DayOfMonth
        {
            get
            {
                int d = DayOfYear;
                for (int m = 0; m < 12; m++)
                {
                    if (d <= MonthDays[m]) return d;
                    d -= MonthDays[m];
                }
                return d;
            }
        }

        public int DaysInMonth => MonthDays[Month - 1];

        public static int MonthLength(int month) => MonthDays[Mathf.Clamp(month, 1, 12) - 1];
        public static string MonthNameOf(int month) => MonthNames[Mathf.Clamp(month, 1, 12) - 1];

        /// <summary>Verilen yıl/ay/günün mutlak gün numarası (Day ile karşılaştırılabilir).</summary>
        public static int AbsoluteDay(int year, int month, int day)
        {
            int d = (year - 1) * DaysPerYear;
            for (int m = 1; m < Mathf.Clamp(month, 1, 12); m++) d += MonthDays[m - 1];
            return d + day;
        }
        public int WeekOfMonth => (DayOfMonth - 1) / 7 + 1;
        /// <summary>0 = Pazartesi ... 6 = Pazar (kuruluş günü Pazartesi)</summary>
        public int DayOfWeek => ((Day - startDay) % 7 + 7) % 7;
        public bool IsWeekend => DayOfWeek >= 5;
        public string DayName => DayNames[DayOfWeek];
        public string MonthName => MonthNames[Month - 1];
        public int Hour => (int)(TotalMinutes % 1440f) / 60;
        public int Minute => (int)(TotalMinutes % 60f);

        public Season Season
        {
            get
            {
                int m = Month;
                if (m == 12 || m <= 2) return Season.Kis;
                if (m <= 5) return Season.Ilkbahar;
                if (m <= 8) return Season.Yaz;
                return Season.Sonbahar;
            }
        }

        public event System.Action OnNewDay;
        public event System.Action OnNewMonth;
        public event System.Action<int> OnNewYear; // parametre: biten yıl

        int startDay;
        int lastDay;
        int lastMonth;
        int lastYear;

        /// <summary>Kuruluş gününün mutlak gün numarası (kayıt için).</summary>
        public int StartDay => startDay;

        /// <summary>Kayıttan yüklerken zamanı geri koyar; gün/ay/yıl olayları yeniden tetiklenmez.</summary>
        public void RestoreTime(float totalMinutes, int savedStartDay)
        {
            TotalMinutes = totalMinutes;
            if (savedStartDay > 0) startDay = savedStartDay;
            DeltaMinutes = 0f;
            lastDay = Day;
            lastMonth = Month;
            lastYear = Year;
        }

        void Awake()
        {
            I = this;
            int firstDayOfMonth = 1;
            for (int m = 0; m < Mathf.Clamp(startMonth, 1, 12) - 1; m++) firstDayOfMonth += MonthDays[m];
            TotalMinutes = (firstDayOfMonth - 1) * 1440f + startHour * 60f;
            startDay = Day;
            lastDay = Day;
            lastMonth = Month;
            lastYear = Year;
        }

        // ---------- Gece hızlı geçsin: 00:00–05:00 arası zaman kendiliğinden daha hızlı akar ----------
        public const float NightSpeed = 4f;
        const string NightKey = "KuryeTycoon.GeceHizli";
        static int nightCache = -1;
        public static bool NightFast
        {
            get { if (nightCache < 0) nightCache = PlayerPrefs.GetInt(NightKey, 1); return nightCache == 1; }
            set { nightCache = value ? 1 : 0; PlayerPrefs.SetInt(NightKey, nightCache); PlayerPrefs.Save(); }
        }
        public bool NightFastActive => NightFast && Hour < 5;

        /// <summary>Şehrin canlı kısmının (trafik, tren, tramvay, bulut, duman, nehir, yaya, dükkân önü) hızı: saatin gerçekte aktığı hız
        /// (gece hızı ve kare başına dakika sınırı dahil), şehrin kaldırabileceği üst sınırla. Duraklayınca 0.</summary>
        public static float DunyaHizi(float ust)
        {
            var c = I;
            if (c == null) return 1f;
            if (c.Paused || c.EventPause) return 0f;
            return Mathf.Clamp(c.gercekHiz, 1f, ust);
        }

        /// <summary>Trafik ve raylı araçların üst sınırı: üstünde araçlar birbirinin içinden geçer gibi görünür, adım sayısı da artar.</summary>
        public const float AracHizSiniri = 8f;
        /// <summary>Bulut, rüzgâr, duman, su ve yaya / dükkân önü hareketinin üst sınırı.</summary>
        public const float CanliHizSiniri = 16f;
        float gercekHiz = 1f;

        /// <summary>Gerçekte uygulanan hız: gece 4 katı (en fazla 64×; zaten 64× ve üstündeyse aynı kalır).</summary>
        public float EffectiveSpeed => NightFastActive ? Mathf.Max(SpeedMultiplier, Mathf.Min(SpeedMultiplier * NightSpeed, 64f)) : SpeedMultiplier;

        void Update()
        {
            DeltaMinutes = (Paused || EventPause) ? 0f : Time.deltaTime * minutesPerSecond * EffectiveSpeed;
            // Bir karede en fazla birkaç oyun dakikası: yavaş bilgisayarda yüksek hızda (ör. 14 FPS'te 128× = karede ~18 dk)
            // her durum geçişi (dükkana vardı, paketi aldı, kapıya geldi…) yarım kare ≈ 9 dk boşa gidiyordu; teslimatlar
            // ~60 dk sürüyor, %90'ı geç kalıyor, dükkanlar memnuniyetsizlikten gidiyordu (14.11 Mac testi). Sınırla
            // simülasyon her bilgisayarda aynı sonucu verir; yavaş bilgisayarda yüksek hız sadece daha yavaş akar.
            if (DeltaMinutes > MaxKareDakika) { DeltaMinutes = MaxKareDakika; SinirliKare++; }
            TotalMinutes += DeltaMinutes;
            if (Time.deltaTime > 1e-5f && DeltaMinutes > 0f) gercekHiz = DeltaMinutes / (Time.deltaTime * minutesPerSecond);
            else if (!(Paused || EventPause)) gercekHiz = EffectiveSpeed;

            if (Day != lastDay)
            {
                lastDay = Day;
                OnNewDay?.Invoke();
            }
            if (Month != lastMonth)
            {
                lastMonth = Month;
                OnNewMonth?.Invoke();
            }
            if (Year != lastYear)
            {
                int ended = lastYear;
                lastYear = Year;
                OnNewYear?.Invoke(ended);
            }
        }

        public string SeasonName
        {
            get
            {
                switch (Season)
                {
                    case Season.Kis: return Dil.L("Kış");
                    case Season.Ilkbahar: return Dil.L("İlkbahar");
                    case Season.Yaz: return Dil.L("Yaz");
                    default: return Dil.L("Sonbahar");
                }
            }
        }

        public string DateText => Dil.F("{0} {1}, Yıl {2}", DayOfMonth, MonthName, Year);

        /// <summary>u167: kayıttaki dakikadan tarih yazısı, o anki dilde (kayıt listesi; kayda yazılan metin kaydedildiği dilde kalırdı).</summary>
        public static string DateTextOf(float totalMinutes)
        {
            int gun = (int)(totalMinutes / 1440f) + 1;
            int yil = (gun - 1) / DaysPerYear + 1;
            int d = (gun - 1) % DaysPerYear + 1, m = 0;
            while (m < 11 && d > MonthDays[m]) { d -= MonthDays[m]; m++; }
            return Dil.F("{0} {1}, Yıl {2}", d, MonthNames[m], yil);
        }

        public int DayOfMonthOf(int absDay)
        {
            int d = (absDay - 1) % DaysPerYear + 1;
            int m = 0;
            while (m < 11 && d > MonthDays[m]) { d -= MonthDays[m]; m++; }
            return d;
        }

        public bool IsLastDayOfMonth(int absDay)
        {
            int d = (absDay - 1) % DaysPerYear + 1;
            int m = 0;
            while (m < 11 && d > MonthDays[m]) { d -= MonthDays[m]; m++; }
            return d == MonthDays[m];
        }

        /// <summary>0 = Pazartesi ... 6 = Pazar</summary>
        public int DayOfWeekOf(int absDay) => ((absDay - startDay) % 7 + 7) % 7;

        /// <summary>Hafta sonlarını atlayarak n iş günü sonrası.</summary>
        public int AddBusinessDays(int absDay, int n)
        {
            int d = absDay;
            while (n > 0)
            {
                d++;
                if (DayOfWeekOf(d) < 5) n--;
            }
            return d;
        }

        /// <summary>Mutlak gün numarasının tarihi ve gün adı (ör. "3 Mart, Salı").</summary>
        public string DateOf(int absDay)
        {
            int d = (absDay - 1) % DaysPerYear + 1;
            int m = 0;
            while (m < 11 && d > MonthDays[m]) { d -= MonthDays[m]; m++; }
            return $"{d} {MonthNames[m]}, {DayNames[((absDay - startDay) % 7 + 7) % 7]}";
        }
        public string TimeText => Dil.F("{0} · {1} {2:00}:{3:00} · {4}. gün", DateText, DayName, Hour, Minute, CompanyDay);
    }
}
