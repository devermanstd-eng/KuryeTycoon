using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menünün (garaj) ışığı ve havası. İnternet / konum YOK (u227'deki IP ve Open-Meteo sorgusu kaldırıldı):
    ///  • Gün dönemi (sabah, öğle, ikindi, akşam, gece) oyuncunun bilgisayar saatinden. Dönem sınırları günün uzunluğuna göre
    ///    (yaklaşık gün doğumu / batımı: yılın günü ve SABİT enlem, 47,5° K): gece (doğumdan 0,5 sa önceye kadar ve batımdan 1 sa
    ///    sonra), akşam (batımdan 15 dk önce – 1 sa sonra, mavi saat), ikindi (batımdan 2,5 sa önce), öğle (gün ortasının 2 sa
    ///    öncesinden), sabah (geri kalan).
    ///  • Hava RASTGELE ve oyunun kendi hava türlerinden (<see cref="WeatherKind"/>): gerçek ayın mevsimine göre oyunun hava
    ///    tablosundan çekilir (WeatherSystem.MevsimdenCek: kar yalnız kışın, sıcak yalnız yazın...). Kayıt varsa menü ilk açıldığında
    ///    son kaydın havası gösterilir (oyundan menüye dönünce de). 10–20 dakikada bir yeniden çekilir (arayüz yumuşakça geçer).
    ///  • Görünüm (<see cref="Coz"/>): her hava türünün yaması (Tools/Blender/ana_menu_garaj.py > VARYANT; garaj_isik_&lt;kod&gt;.png:
    ///    sabah, ogle, ikindi, aksam, gece, yagmur, yagmur_gece, kar, kar_gece) ve arayüz efektleri (yağmur, kar, rüzgâr, pus,
    ///    şimşek); UiAnaMenuGaraj.cs çizer.
    ///  • Deneme: Kurye Tycoon > Deneme: Ana menü ışığı (Editor/AnaMenuIsikDeneme.cs) dönemi ve havayı zorlar.
    /// </summary>
    public static class AnaMenuIsik
    {
        public enum Donem { Sabah, Ogle, Ikindi, Aksam, Gece }

        /// <summary>Bir (dönem, hava) çiftinin ana menüdeki görünümü. Güçler 0–1.</summary>
        public struct Gorunum
        {
            /// <summary>Yama kodu (garaj_isik_&lt;kod&gt;.png) ve o dosya yoksa (henüz render edilmedi) kullanılacak kod.</summary>
            public string yama, yedek;
            /// <summary>Kepenk aralığındaki yağmur çizgileri (0 yok, 0,6 yağmur, 1 fırtına) ve kar taneleri.</summary>
            public float yagmur, kar;
            /// <summary>Rüzgâr (oyundaki WeatherFx ile aynı değerler): savrulan yaprak / kâğıt, tozun yana kayması, yağışın eğimi, ses.</summary>
            public float ruzgar;
            /// <summary>Aralığın üstündeki pus (bulut, soğuk, kar, sıcak) ve rengi.</summary>
            public float sis;
            public Color sisRenk;
            /// <summary>Fırtına: arada şimşek çakar.</summary>
            public bool simsek;
            /// <summary>Kapı parıltısının rengine karışan ton (oran: tonOran), parıltının ve hüzmedeki tozun çarpanı.</summary>
            public Color ton;
            public float tonOran, kapiCarpan, tozCarpan;
        }

        /// <summary>Gün uzunluğu hesabındaki sabit enlem (Orta Avrupa); konum sorulmaz.</summary>
        const float Enlem = 47.5f;
        /// <summary>Havanın yeniden çekilme aralığı (sn, gerçek zaman).</summary>
        const float CekilisEnAz = 10f * 60f, CekilisEnCok = 20f * 60f;

        /// <summary>Deneme (Editor menüsü): −1 otomatik, yoksa (int)Donem.</summary>
        public static int ZorlaDonem = -1;
        /// <summary>Deneme: −1 otomatik (rastgele / son kayıt), yoksa (int)WeatherKind.</summary>
        public static int ZorlaHava = -1;

        static bool cekildi;
        static WeatherKind hava = WeatherKind.Gunesli;
        /// <summary>Bir sonraki çekilişin zamanı (Time.realtimeSinceStartupAsDouble).</summary>
        static double sonraki;
        static System.Random rastgele;
        /// <summary>Havası en son gösterilen kaydın anahtarı (kaydedilme zamanı): kayıt değişince (oyundan dönüş) yeniden uygulanır.</summary>
        static string kayitAnahtar;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            cekildi = false; hava = WeatherKind.Gunesli; sonraki = 0; rastgele = null; kayitAnahtar = null;
        }

        static System.Random Rastgele => rastgele ?? (rastgele = new System.Random(unchecked((int)DateTime.Now.Ticks) ^ Environment.TickCount));

        static double SonrakiCekilis() =>
            Time.realtimeSinceStartupAsDouble + CekilisEnAz + Rastgele.NextDouble() * (CekilisEnCok - CekilisEnAz);

        /// <summary>Gerçek ayın mevsimi (oyun takvimiyle aynı ayrım: GameClock.Season; kuzey yarımküre).</summary>
        public static Season GercekMevsim()
        {
            int m = DateTime.Now.Month;
            if (m == 12 || m <= 2) return Season.Kis;
            if (m <= 5) return Season.Ilkbahar;
            if (m <= 8) return Season.Yaz;
            return Season.Sonbahar;
        }

        /// <summary>
        /// Arayüz bildirir (ana menü kurulurken ve kayıt listesi yenilenince): en yeni kaydın anahtarı (kaydedilme zamanı; kayıt yoksa
        /// null) ve havası. Yeni bir kayıt görülünce menü onun havasıyla açılır; sonraki çekilişler yine rastgele.
        /// </summary>
        public static void KayitHavasi(string anahtar, int kayitHava)
        {
            anahtar = anahtar ?? "";
            if (anahtar == kayitAnahtar) return;
            kayitAnahtar = anahtar;
            if (anahtar.Length == 0 || kayitHava < 0 || kayitHava > (int)WeatherKind.Firtina) return;
            hava = (WeatherKind)kayitHava;
            cekildi = true;
            sonraki = SonrakiCekilis();
        }

        /// <summary>Şu anki hava (zorlanmışsa o). Süresi dolduysa yeniden çeker (her kare çağrılabilir).</summary>
        public static WeatherKind SimdikiHava()
        {
            if (ZorlaHava >= 0 && ZorlaHava <= (int)WeatherKind.Firtina) return (WeatherKind)ZorlaHava;
            if (!cekildi)
            {
                cekildi = true;
                hava = WeatherSystem.MevsimdenCek(GercekMevsim(), Rastgele);
                sonraki = SonrakiCekilis();
            }
            else if (Time.realtimeSinceStartupAsDouble >= sonraki)
            {
                // yeniden çekiliş: değişiklik görülsün diye aynısı gelirse birkaç kez daha dener (tablo ağırlıkları yine geçerli)
                var onceki = hava;
                for (int i = 0; i < 4 && hava == onceki; i++) hava = WeatherSystem.MevsimdenCek(GercekMevsim(), Rastgele);
                sonraki = SonrakiCekilis();
            }
            return hava;
        }

        /// <summary>Deneme: havayı şimdi yeniden çeker (zorlamayı kaldırır).</summary>
        public static void YenidenCek()
        {
            ZorlaHava = -1;
            hava = WeatherSystem.MevsimdenCek(GercekMevsim(), Rastgele);
            cekildi = true;
            sonraki = SonrakiCekilis();
        }

        /// <summary>Şu anki gün dönemi (bilgisayar saati; zorlanmışsa o).</summary>
        public static Donem SimdikiDonem()
        {
            if (ZorlaDonem >= 0 && ZorlaDonem <= (int)Donem.Gece) return (Donem)ZorlaDonem;
            var t = DateTime.Now;
            float saat = t.Hour + t.Minute / 60f;
            // yaklaşık gün doğumu / batımı: deklinasyon ve saat açısı (sabit enlem); gün ortası 12:00, yaz saatinde 13:00
            float dek = 23.44f * Mathf.Sin(2f * Mathf.PI * (284 + t.DayOfYear) / 365f) * Mathf.Deg2Rad;
            float en = Enlem * Mathf.Deg2Rad;
            float cosH = Mathf.Clamp(-Mathf.Tan(en) * Mathf.Tan(dek), -1f, 1f);
            float yariGun = Mathf.Acos(cosH) * Mathf.Rad2Deg / 15f;
            float ogle = 12f + (TimeZoneInfo.Local.IsDaylightSavingTime(t) ? 1f : 0f);
            float dogum = ogle - yariGun, batim = ogle + yariGun;
            if (saat < dogum - 0.5f || saat >= batim + 1f) return Donem.Gece;
            if (saat >= batim - 0.25f) return Donem.Aksam;
            if (saat >= batim - 2.5f) return Donem.Ikindi;
            if (saat >= ogle - 2f) return Donem.Ogle;
            return Donem.Sabah;
        }

        /// <summary>Açık havadaki yama kodu (yalnız gün dönemi).</summary>
        public static string Kod(Donem d)
        {
            switch (d)
            {
                case Donem.Sabah: return "sabah";    // dil:yok
                case Donem.Ogle: return "ogle";      // dil:yok
                case Donem.Ikindi: return "ikindi";  // dil:yok
                case Donem.Aksam: return "aksam";    // dil:yok
                default: return "gece";              // dil:yok
            }
        }

        /// <summary>
        /// Oyunun her hava türünün ana menüdeki karşılığı (rüzgâr değerleri WeatherFx.Targets ile aynı):
        ///  Güneşli: gün döneminin yaması, başka bir şey yok.          Sıcak: aynı yama, daha güçlü sıcak ışık ve toz, sarı pus.
        ///  Bulutlu: gündüz güneşsiz (sabah) yama, gri pus, hafif rüzgâr.  Soğuk: gün döneminin yaması, soğuk mavi pus, esinti.
        ///  Yağmurlu: yagmur / yagmur_gece, çizgiler ve damlalar.       Karlı: kar / kar_gece, kar taneleri, beyaz pus.
        ///  Fırtına: yagmur / yagmur_gece, yoğun ve eğik yağmur, koyu pus, şimşek, güçlü rüzgâr.
        /// </summary>
        public static Gorunum Coz(Donem d, WeatherKind h)
        {
            bool karanlik = d == Donem.Aksam || d == Donem.Gece;
            float gunduz = karanlik ? 0.5f : 1f;   // pus karanlıkta daha az seçilir
            var g = new Gorunum { yama = Kod(d), yedek = null, sisRenk = Color.white, ton = Color.white, kapiCarpan = 1f, tozCarpan = 1f };
            switch (h)
            {
                case WeatherKind.Sicak:
                    g.ruzgar = 0.05f;
                    g.sis = karanlik ? 0f : 0.12f; g.sisRenk = new Color(1f, 0.86f, 0.56f);
                    g.kapiCarpan = 1.2f; g.tozCarpan = 1.3f;
                    break;
                case WeatherKind.Bulutlu:
                    if (!karanlik) g.yama = "sabah";   // dil:yok  güneş kepenge vurmaz
                    g.ruzgar = 0.35f;
                    g.sis = 0.30f * gunduz; g.sisRenk = karanlik ? new Color(0.36f, 0.39f, 0.46f) : new Color(0.72f, 0.75f, 0.80f);
                    g.ton = new Color(0.78f, 0.80f, 0.84f); g.tonOran = karanlik ? 0.2f : 0.6f;
                    g.kapiCarpan = 0.8f; g.tozCarpan = 0.4f;
                    break;
                case WeatherKind.Yagmurlu:
                    g.yama = karanlik ? "yagmur_gece" : "yagmur";   // dil:yok
                    g.yedek = Kod(d);
                    g.yagmur = 0.6f; g.ruzgar = 0.3f;
                    g.sis = 0.15f * gunduz; g.sisRenk = new Color(0.70f, 0.74f, 0.80f);
                    break;
                case WeatherKind.Soguk:
                    g.ruzgar = 0.45f;
                    g.sis = 0.22f * gunduz; g.sisRenk = new Color(0.80f, 0.88f, 1f);
                    g.ton = new Color(0.72f, 0.84f, 1f); g.tonOran = 0.35f;
                    g.tozCarpan = 0.6f;
                    break;
                case WeatherKind.Karli:
                    g.yama = karanlik ? "kar_gece" : "kar";   // dil:yok
                    g.yedek = karanlik ? Kod(d) : "sabah";    // dil:yok
                    g.kar = 1f; g.ruzgar = 0.3f;
                    g.sis = 0.25f * gunduz; g.sisRenk = new Color(0.92f, 0.95f, 1f);
                    break;
                case WeatherKind.Firtina:
                    g.yama = karanlik ? "yagmur_gece" : "yagmur";   // dil:yok
                    g.yedek = Kod(d);
                    g.yagmur = 1f; g.ruzgar = 1f; g.simsek = true;
                    g.sis = karanlik ? 0.2f : 0.35f; g.sisRenk = new Color(0.20f, 0.23f, 0.29f);
                    g.kapiCarpan = 0.6f;
                    break;
                default:   // Güneşli
                    g.ruzgar = 0.1f;
                    break;
            }
            return g;
        }

        public static Gorunum SimdikiGorunum() => Coz(SimdikiDonem(), SimdikiHava());

        /// <summary>Deneme çıktısı için: şu anki dönem, hava ve yama kodu.</summary>
        public static string Ozet()
        {
            var d = SimdikiDonem();
            var h = SimdikiHava();
            return d + " · " + h + " → garaj_isik_" + Coz(d, h).yama;   // dil:yok
        }
    }
}
