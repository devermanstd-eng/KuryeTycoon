using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u319: kalite turu. Arayüzün her ekranının görüntüsünü tek seferde alır (görsel işleri görüntüyle denetlemek için).
    /// Oyun başlamadıysa önce ana menü çekilir, sonra kayıt yüklenir (şimdiki yuva; boşsa en ilerideki; hiç kayıt yoksa yeni
    /// oyun). Seçilen her görünümde (v2 açık, v2 karanlık, toon) TestPencereGoruntuleri çalışır: ana ekran, her pencere ve
    /// sayfası (kaydırarak), kurye telefonu, büyük kurye kartı, bina kartı; ayrıca Esc menüsü. Çıktı klasörünü çağıran verir
    /// (Editor/KaliteTuru.cs: &lt;proje&gt;/KaliteTuru/&lt;tarih&gt;/). Sonunda notlar.txt yazılır (son satırı "bitti"): kod sürümü,
    /// ekran boyu, yüklenen kayıt, görünüm ayarları, kilitli pencereler.
    ///  • Oyuncunun kayıtlarına dokunmaz: otomatik kayıt kapanır; tur yapılan oturumda elle kayıt da kapalıdır
    ///    (<see cref="KaliteTuruYapildi"/> → SaveSystem.Save); kayıt yuvası ayarı değiştiyse Play'den çıkınca eski hâline döner.
    ///  • Tur boyunca saat durur, bütün menüler açık sayılır, rehber balonları kapanır; görünüm ayarları sonunda eski hâline döner.
    ///  • Unity arkadayken de çalışsın diye Application.runInBackground açılır (Play'den çıkınca proje ayarına döner).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Bu oturumda kalite turu yapıldı: bu oturumdaki oyun oyuncunun yuvasına yazılmaz (SaveSystem.Save bakar).</summary>
        public static bool KaliteTuruYapildi { get; private set; }

        /// <summary>Tur şu an sürüyor (Editor/KaliteTuru.cs bekler).</summary>
        public bool KaliteTuruSuruyor { get; private set; }

        static int ktEskiYuva = -1;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void KaliteTuruSifirla() { KaliteTuruYapildi = false; ktEskiYuva = -1; }

        /// <summary>Tur kayıt yuvası ayarını değiştirdiyse geri alır (Play'den çıkarken; iki kez çağrılabilir).</summary>
        public static void KaliteTuruYuvaGeriAl()
        {
            Application.quitting -= KaliteTuruYuvaGeriAl;
            if (ktEskiYuva < 0) return;
            SaveSystem.Slot = ktEskiYuva;
            ktEskiYuva = -1;
        }

        struct KtGorunum
        {
            public string ad;
            public bool karanlik;
            public int stil;
        }

        /// <summary>
        /// Kalite turunu çalıştırır. butunGorunumler: şimdiki görünümden sonra öbür ikisi de (açık / karanlık / toon).
        /// botGun: kayıt yoksa otomatik test botu yeni oyunu bu kadar gün oynar (128×; dolu bir oyun görünsün), 0: boş yeni oyun.
        /// </summary>
        public IEnumerator KaliteTuruCek(string klasor, bool butunGorunumler, int botGun = 0)
        {
            if (KaliteTuruSuruyor) yield break;
            KaliteTuruSuruyor = true;
            KaliteTuruYapildi = true;
            Application.runInBackground = true;
            Directory.CreateDirectory(klasor);
            var notlar = new List<string>
            {
                "kod: " + DebugReport.CodeVersion,
                $"ekran: {Screen.width} x {Screen.height}",
            };
            bool eskiMenuler = Guide.AllMenusSetting;
            bool eskiKaranlik = KaranlikMod;
            int eskiStil = AnaMenuGaraj.Stil;

            // 1) Oyun başlamadıysa: ana menü görüntüsü, sonra kayıt (ya da yeni oyun)
            var gb = GameBootstrap.I;
            if (gb != null && !gb.Started)
            {
                yield return new WaitForSecondsRealtime(5f);   // ana menünün açılışı otursun
                yield return StartCoroutine(TestCek(Path.Combine(klasor, "000_ana_menu.jpg")));
                int simdiki = SaveSystem.Slot, secilen = -1;
                float enCok = -1f;
                for (int i = 0; i < SaveSystem.SlotCount; i++)
                {
                    var d = SaveSystem.ReadSave(i);
                    if (d == null || SaveSystem.IsOld(d)) continue;
                    notlar.Add($"yuva {i + 1}: {d.companyName}, {d.companyDay}. gün");
                    if (i == simdiki) { secilen = i; enCok = float.MaxValue; }
                    else if (d.totalMinutes > enCok) { secilen = i; enCok = d.totalMinutes; }
                }
                bool yuklendi = false;
                if (secilen >= 0)
                {
                    if (secilen != simdiki)
                    {
                        ktEskiYuva = simdiki;
                        Application.quitting += KaliteTuruYuvaGeriAl;
                        SaveSystem.Slot = secilen;
                    }
                    yuklendi = gb.LoadGame();
                    notlar.Add(yuklendi ? $"yüklendi: yuva {secilen + 1}" : "kayıt yüklenemedi: " + GameBootstrap.LastLoadError);
                }
                if (!yuklendi && !gb.Started)
                {
                    KurulumProfilEsitle();   // ad, renkler, arma: kurulum ekranındaki (varsayılan) seçim
                    if (botGun > 0)
                    {
                        TestModu.HedefGun = botGun;
                        TestModu.Hiz = 128f;
                        TestModu.Ekransiz = true;   // bot kendi görüntülerini almasın, klasör açmasın
                        TestModu.Baslat();
                        notlar.Add($"kayıt yok: bot {botGun} gün oynadı (128×)");
                        float botSon = Time.realtimeSinceStartup + 1200f;
                        while (TestModu.I != null && !TestModu.I.RaporHazir && Time.realtimeSinceStartup < botSon) yield return null;
                        Application.runInBackground = true;
                    }
                    else
                    {
                        gb.StartGame();
                        notlar.Add("kayıt yok ya da yüklenemedi: yeni oyun");
                    }
                }
            }

            // 2) Şehir ve arayüz otursun
            float bitis = Time.realtimeSinceStartup + 30f;
            while ((!uiHazir || YuklemePerdesi.Acik) && Time.realtimeSinceStartup < bitis) yield return null;
            yield return new WaitForSecondsRealtime(6f);

            if (SaveSystem.I != null) SaveSystem.I.autoSave = false;
            if (Guide.I != null) Guide.I.FinishTutorial();
            // Açık ve sırada bekleyen kartlar (hoş geldin, olaylar) pencereleri kapatmasın: ilk seçenekle geçilir (kayıt kapalı)
            for (int i = 0; i < 200 && EventManager.I != null && !EventManager.I.Idle; i++)
            {
                if (EventManager.I.Current != null)
                {
                    try { EventManager.I.Choose(0); }
                    catch (System.Exception ex) { Debug.LogWarning("Kalite turu: kart geçilemedi: " + ex.Message); break; }
                }
                yield return null;
            }
            yield return new WaitForSecondsRealtime(1f);
            int eskiBuyutme = TestCekBuyutme;
            TestCekBuyutme = 2;   // retina editörde tam çözünürlük
            Guide.AllMenusSetting = true;
            var clk = GameClock.I;
            bool eskiDuraklama = clk != null && clk.Paused;
            if (clk != null) clk.Paused = true;
            notlar.Add($"görünüm: v2 {HudV2}, karanlık {KaranlikMod}, toon {OyunToon}, üst çubuk {UstCubukDuzen}, ikon stili {U.IkonStili}");

            // 3) Görünümler: önce şimdiki
            string simdikiAd = OyunToon ? "toon" : KaranlikMod ? "karanlik" : "acik";
            var hepsi = new List<KtGorunum>
            {
                new KtGorunum { ad = "acik", karanlik = false, stil = 0 },
                new KtGorunum { ad = "karanlik", karanlik = true, stil = 0 },
                new KtGorunum { ad = "toon", karanlik = eskiKaranlik, stil = 1 },
            };
            hepsi.Sort((a, b) => (a.ad == simdikiAd ? 0 : 1).CompareTo(b.ad == simdikiAd ? 0 : 1));
            int adet = butunGorunumler ? hepsi.Count : 1;
            for (int gi = 0; gi < adet; gi++)
            {
                var g = hepsi[gi];
                if (g.stil == 1 && !AnaMenuGaraj.ToonVar)
                {
                    notlar.Add("toon render'ı yok: toon görünümü atlandı");
                    continue;
                }
                KaranlikMod = g.karanlik;
                AnaMenuGaraj.Stil = g.stil;
                yield return new WaitForSecondsRealtime(1.5f);   // görünüm baştan kurulsun
                string alt = Path.Combine(klasor, g.ad);
                var kilitli = new List<string>();
                yield return StartCoroutine(TestPencereGoruntuleri(alt, kilitli));
                foreach (var k in kilitli) notlar.Add(g.ad + " · " + k);

                pauseMenuOpen = true;
                yield return new WaitForSecondsRealtime(0.6f);
                yield return StartCoroutine(TestCek(Path.Combine(alt, "esc_menusu.jpg")));
                pauseMenuOpen = false;
                yield return null;
            }

            // 4) Ayarlar eski hâline
            TestCekBuyutme = eskiBuyutme;
            KaranlikMod = eskiKaranlik;
            AnaMenuGaraj.Stil = eskiStil;
            Guide.AllMenusSetting = eskiMenuler;
            if (clk != null) clk.Paused = eskiDuraklama;
            yield return new WaitForSecondsRealtime(1f);

            notlar.Add("bitti");
            try { File.WriteAllLines(Path.Combine(klasor, "notlar.txt"), notlar); }
            catch (System.Exception ex) { Debug.LogWarning("Kalite turu: notlar yazılamadı: " + ex.Message); }
            KaliteTuruSuruyor = false;
            Debug.Log("Kurye Tycoon · kalite turu bitti → " + klasor);
        }
    }
}
