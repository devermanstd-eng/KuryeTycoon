using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u143: yükleme ekranı. "Devam et", kayıttan yükleme ve "Şirketi Kur" önce bu perdeyi açar; perde bir iki kare çizildikten sonra
    /// asıl iş (GameBootstrap.LoadGame / StartGame: harita ve 3D şehrin yerleşimi, ~6 sn, tek parça) çalışır. Ardından perde,
    /// açılıştan sonraya kalan şehir işleri (geçici kutular, sokak donatıları: City3D.AcilisIlerleme) bitene kadar durur; bu sırada
    /// oyun saati durur ve şehir işleri karede çok daha fazla zaman alır (City3D.AcilisHizli). Perde kalkınca şehir dolu ve oyun akıcı.
    /// Binaların asıl modelleri (~70 sn) beklenmez: önceden olduğu gibi arka planda, ekrana yakın olanlardan başlayarak gelir.
    /// Ayrı bir UIDocument (en üstte); oyun arayüzü yeniden kurulsa da yaşar. Görünüm: Kurye.uss "yukleme-*"; u192: varsa ana menünün
    /// arka planı (karartılmış) ve 3D "Order Please" logosu (AnaMenuGorselleri, AnaMenu.uss "yukleme-arka / -karart / -logo-resim").
    /// Garaj arka planında şirketin renkleri, arması ve adı da görünür (GameUI.PerdeGaraj, UiYuklemeGaraj.cs): yeni oyunda az önce
    /// kurulan şirket, kayıt yüklenirken o kaydın şirketi (Baslat'a verilir); verilmediyse yükleme bitince CompanyProfile'dan.
    /// </summary>
    public class YuklemePerdesi : MonoBehaviour
    {
        static YuklemePerdesi I;

        /// <summary>Perde açık mı (yükleme sürüyor).</summary>
        /// <summary>Son yüklemenin süre dökümü (hız ölçümü raporuna da girer).</summary>
        public static string SonRapor = "";

        public static bool Acik => I != null && I.asama != Asama.Yok;

        enum Asama { Yok, Bekle, Doluyor }

        const float EnUzunDolmaSn = 150f;   // u144: ilk açılışta (önbellek boş) binalar hesaplanır   // şehir işleri takılırsa perde yine de kalkar

        Asama asama;
        Action is_;
        int bekleKare;
        float baslangic, dolmaBaslangic;
        bool saatDurdu, eskiDurgun;
        int kacanBas;
        int gcBasSayi;   // yükleme sırasındaki çöp toplama sayısı (Console)
        int dolmaKare;   // u156
        // u146: yükleme sırasında çöp toplamanın süresi ve ayrılan bellek (geliştirme derlemesi ve editör: ProfilerRecorder)
        Unity.Profiling.ProfilerRecorder gcSureKayit, gcAyrilanKayit;
        double gcSureMs, gcAyrilanMb;
        Camera kamera;
        int eskiMaske;        // perde açıkken şehir çizilmez (perde opak): kareler kısalır, şehir işleri daha çabuk biter
        bool maskeKapali;     // (-1 "her şey" demek: ayrı bayrak)

        PanelSettings panel;
        UIDocument doc;
        VisualElement kok, dolu;
        Label yazi;
        GameUI.PerdeGaraj garaj;     // garaj arka planı ve şirketin görünümü (garaj görselleri yoksa null)
        // Toon turu (deneme): perde kurulduğundaki garaj stili (AnaMenuGaraj.Surum) ve toon görünümü. Stil değişince perde bir
        // sonraki açılışta baştan kurulur (toon render + OyunToon.uss "yukleme-perde.toon" + Comic Relief + fırça filtresi).
        int garajSurum = -1;
        bool toon;
        int sirketSurum = -1;        // garaja en son yazılan CompanyProfile.Surum (-1: CompanyProfile'dan yazılmadı)

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { I = null; }

        /// <summary>
        /// Perdeyi açar; is (oyunu kuran iş) perde ekrana çizildikten sonra çalışır. sirket: garajda gösterilecek şirket (yeni
        /// oyunda ArmaVeri.Simdiki, kayıt yüklenirken GameUI.PerdeSirketi(kayıt)). Verilmezse: oyun sürüyorsa (şehri yeniden kurma)
        /// şimdiki şirket; değilse garaj boyasız açılır ve iş bitince (kayıt yüklendi) CompanyProfile'daki şirketle boyanır.
        /// </summary>
        public static void Baslat(Action is_, ArmaVeri? sirket = null)
        {
            if (I == null)
            {
                var go = new GameObject("Yükleme Perdesi (UI Toolkit)");
                DontDestroyOnLoad(go);
                I = go.AddComponent<YuklemePerdesi>();
            }
            I.Ac(is_, sirket);
        }

        void Ac(Action a, ArmaVeri? sirket)
        {
            is_ = a;
            asama = Asama.Bekle;
            AtolyeUretici.OnbellekIsitmayiDurdur();   // u146: menüdeki önbellek ısıtması yüklemeyle yarışmasın
            kacanBas = AtolyeOnbellek.Kacan;
            bekleKare = 3;   // panel kurulsun ve perde en az bir kez çizilsin
            baslangic = Time.realtimeSinceStartup;
            Kur();
            sirketSurum = -1;
            if (sirket == null && GameBootstrap.I != null && GameBootstrap.I.Started)
            {
                sirket = ArmaVeri.Simdiki;
                sirketSurum = CompanyProfile.Surum;
            }
            garaj?.Yaz(sirket);
            kok.style.display = DisplayStyle.Flex;
            Yaz(Dil.L("Şehir kuruluyor…"), 0.06f);
        }

        void Update()
        {
            if (asama != Asama.Yok)
            {
                garaj?.Canlandir();   // duvar saati
                if (toon && garaj != null) FircaFiltre.Uygula(garaj.FiltreKap, Time.unscaledTime);   // toon: sahne fırça kenarlı (kapalıysa kendi söker)
            }
            if (asama == Asama.Bekle)
            {
                if (--bekleKare > 0) return;
                var a = is_;
                is_ = null;
                try { a?.Invoke(); }
                catch (Exception e) { Debug.LogException(e); }
                if (GameBootstrap.I == null || !GameBootstrap.I.Started) { Kapat(); return; }   // yükleme olmadı: kurulum ekranı kalır
                asama = Asama.Doluyor;
                SirketYaz();   // oyun kuruldu / kayıt yüklendi: garaj artık kesin olarak bu oyunun şirketiyle
                dolmaBaslangic = Time.realtimeSinceStartup;
                if (GameClock.I != null) { eskiDurgun = GameClock.I.Paused; GameClock.I.Paused = true; saatDurdu = true; }
                City3D.AcilisHizli = true;
                kamera = Camera.main;
                if (kamera != null) { eskiMaske = kamera.cullingMask; kamera.cullingMask = 0; maskeKapali = true; }
                gcBasSayi = System.GC.CollectionCount(0);
                System.Array.Clear(City3D.AcilisOlcum, 0, City3D.AcilisOlcum.Length);   // u156
                System.Array.Clear(City3D.AcilisSayi, 0, City3D.AcilisSayi.Length);
                City3D.AcilisBosKare = 0; dolmaKare = 0;
                gcSureMs = 0; gcAyrilanMb = 0;
                try
                {
                    gcSureKayit = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "GC.Collect");
                    gcAyrilanKayit = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "GC Allocated In Frame");
                }
                catch (Exception) { }
                return;
            }
            if (asama == Asama.Doluyor)
            {
                dolmaKare++;
                SirketYaz();
                if (gcSureKayit.Valid) gcSureMs += gcSureKayit.LastValue / 1e6;           // ns → ms (önceki kare)
                if (gcAyrilanKayit.Valid) gcAyrilanMb += gcAyrilanKayit.LastValue / (1024.0 * 1024.0);
                float p = City3D.I != null ? City3D.I.AcilisIlerleme : 1f;
                // u146: önbellek boşsa (ilk açılış) bina modelleri hesaplanıyor: uzun sürer, oyuncu bilsin
                bool ilk = AtolyeOnbellek.Kacan - kacanBas > 30;
                Yaz(ilk ? Dil.L("İlk açılış: şehir modelleri hazırlanıyor… (yalnız bir kez, sonraki açılışlar kısa)") : Dil.L("Şehir dolduruluyor…"), 0.5f + 0.5f * p);
                if (p >= 1f || Time.realtimeSinceStartup - dolmaBaslangic > EnUzunDolmaSn) Kapat();
            }
        }

        void Kapat()
        {
            if (asama == Asama.Doluyor)
                Debug.Log($"Kurye Tycoon · yükleme ekranı: {Time.realtimeSinceStartup - baslangic:0.0} sn " +
                          Dil.F("(şehir dolması {0:0.0} sn; GC {1}", Time.realtimeSinceStartup - dolmaBaslangic, System.GC.CollectionCount(0) - gcBasSayi) +
                          (gcSureKayit.Valid ? Dil.F(", GC süresi {0:0} ms", gcSureMs) : "") +
                          (gcAyrilanKayit.Valid ? Dil.F(", ayrılan bellek {0:0} MB (bütün iş parçacıkları)", gcAyrilanMb) : "") + ")");
            if (asama == Asama.Doluyor)   // u156: şehir dolarken hangi iş ne kadar (ana iş parçacığı, ms)
            {
                var sb = new System.Text.StringBuilder(Dil.L("Kurye Tycoon · yükleme ekranı işleri: "));
                double top = 0;
                for (int i = 0; i < City3D.AcilisOlcum.Length; i++)
                {
                    top += City3D.AcilisOlcum[i];
                    sb.Append($"{City3D.AcilisOlcumAd[i]} {City3D.AcilisOlcum[i]:0}" + (City3D.AcilisSayi[i] > 0 ? Dil.F(" ({0} adet)", City3D.AcilisSayi[i]) : "") + ", ");
                }
                double dolma = (Time.realtimeSinceStartup - dolmaBaslangic) * 1000.0;
                sb.Append(Dil.F("toplam {0:0} ms; geri kalan (çizim, diğer betikler, GC) {1:0} ms; {2} kare, modelsiz bekleme {3} kare", top, dolma - top, dolmaKare, City3D.AcilisBosKare));
                sb.Append($"\n{City3D.SonKurulum}\nHedef şehir (ms): dosya bekleme {HedefSehir.SureDosya:0}, hazırlık {HedefSehir.SureHazirlik:0}, şablon kurma {HedefSehir.SureSablon:0}, " +
                          $"yakın model çözme {HedefSehir.SureCozum:0}, yakın mesh yükleme {HedefSehir.SureMesh:0}; perde açılışından dolmaya {(dolmaBaslangic - baslangic) * 1000f:0}");   // dil:yok
                SonRapor = sb.ToString();
                Debug.Log(SonRapor);
            }
            if (gcSureKayit.Valid) gcSureKayit.Dispose();
            if (gcAyrilanKayit.Valid) gcAyrilanKayit.Dispose();
            asama = Asama.Yok;
            City3D.AcilisHizli = false;
            City3D.KumeOnbellekBirak();   // u161
            if (kamera != null && maskeKapali) kamera.cullingMask = eskiMaske;
            kamera = null; maskeKapali = false;
            if (saatDurdu && GameClock.I != null) GameClock.I.Paused = eskiDurgun;
            saatDurdu = false;
            if (kok != null) kok.style.display = DisplayStyle.None;
            if (garaj != null) FircaFiltre.Kaldir(garaj.FiltreKap);
        }

        /// <summary>Garajı CompanyProfile'daki şirketle boyar (yalnız şirket değiştiyse: CompanyProfile.Surum).</summary>
        void SirketYaz()
        {
            if (garaj == null || sirketSurum == CompanyProfile.Surum) return;
            sirketSurum = CompanyProfile.Surum;
            garaj.Yaz(ArmaVeri.Simdiki);
        }

        void Yaz(string metin, float oran)
        {
            if (yazi != null && yazi.text != metin) yazi.text = metin;
            if (dolu != null) dolu.style.width = Length.Percent(Mathf.Clamp01(oran) * 100f);
        }

        void Kur()
        {
            if (doc != null && kok != null && garajSurum != AnaMenuGaraj.Surum)
            {
                // garaj stili (orijinal / toon) değişti: perdenin içeriği yeni stille baştan kurulur (belge ve panel kalır)
                if (garaj != null) FircaFiltre.Kaldir(garaj.FiltreKap);
                kok.RemoveFromHierarchy();
                kok = null; garaj = null; dolu = null; yazi = null;
            }
            if (doc != null && kok != null) return;
            garajSurum = AnaMenuGaraj.Surum;
            if (doc == null) BelgeKur();
            IcerikKur();
        }

        void BelgeKur()
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            panel.name = "Kurye Yükleme";
            panel.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panel.referenceResolution = new Vector2Int(1920, 1080);
            panel.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
            panel.match = 1f;
            panel.sortingOrder = 1000;   // kurulum ekranının (200) ve oyun arayüzünün (100) üstünde
            panel.clearColor = false;
            var tema = Resources.Load<ThemeStyleSheet>("UI/Arayuz/Tema");
            if (tema != null) panel.themeStyleSheet = tema;
            var go = new GameObject("Yükleme Perdesi Belgesi");
            go.SetActive(false);
            go.transform.SetParent(transform, false);
            doc = go.AddComponent<UIDocument>();
            doc.panelSettings = panel;
            go.SetActive(true);
        }

        void IcerikKur()
        {
            var kokEl = doc.rootVisualElement;
            var uss = Resources.Load<StyleSheet>("UI/Arayuz/Kurye");
            if (uss != null && !kokEl.styleSheets.Contains(uss)) kokEl.styleSheets.Add(uss);
            kok = new VisualElement();
            kok.AddToClassList("yukleme-perde");
            // toon turu (deneme): toon garaj seçiliyse perde de toon (düz lacivert çubuk, sarı dolgu, el yazısı)
            toon = GameUI.OyunToon;
            kok.EnableInClassList("toon", toon);
            kok.pickingMode = PickingMode.Position;   // perde açıkken tıklamalar alttaki ekrana gitmesin
            kokEl.Add(kok);
            // u192: "Order Please" görselleri (ana menüdekiyle aynı; yoksa eski düz perde ve yazı logo)
            var amStil = AnaMenuGorselleri.Stil;
            if (amStil != null && !kokEl.styleSheets.Contains(amStil)) kokEl.styleSheets.Add(amStil);
            GameUI.OyunToonStilleri(kokEl, toon);   // AnaMenu.uss'ten sonra (yukleme-karart'ı ezer); toon değilse çıkarır
            if (AnaMenuGorselleri.PerdeArka != null)   // garaj arka planı varsa o (UiAnaMenuGaraj.cs), yoksa sokak
            {
                // garaj: sahne + şirket rengi katmanları, armalar, ad, tabela (yalnız garaj.png değil: o resimde şirket yok)
                garaj = GameUI.PerdeGaraj.Kur(kok);
                if (garaj == null)
                {
                    var arka = new VisualElement { pickingMode = PickingMode.Ignore };
                    arka.AddToClassList("yukleme-arka");
                    arka.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.PerdeArka);
                    kok.Add(arka);
                }
                var karart = new VisualElement { pickingMode = PickingMode.Ignore };
                karart.AddToClassList("yukleme-karart");
                kok.Add(karart);
            }
            var orta = new VisualElement();
            orta.AddToClassList("yukleme-orta");
            kok.Add(orta);
            if (AnaMenuGorselleri.Logo != null)
            {
                var logoResim = new VisualElement { pickingMode = PickingMode.Ignore };
                logoResim.AddToClassList("yukleme-logo-resim");
                logoResim.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Logo);
                orta.Add(logoResim);
            }
            else
            {
                var ust = new Label("ORDER");     // dil:yok (oyunun adı)
                ust.AddToClassList("yukleme-logo-ust");
                orta.Add(ust);
                var logo = new Label("PLEASE!");  // dil:yok
                logo.AddToClassList("yukleme-logo");
                orta.Add(logo);
            }
            var cubuk = new VisualElement();
            cubuk.AddToClassList("yukleme-cubuk");
            orta.Add(cubuk);
            dolu = new VisualElement();
            dolu.AddToClassList("yukleme-dolu");
            cubuk.Add(dolu);
            yazi = new Label("");
            yazi.AddToClassList("yukleme-yazi");
            orta.Add(yazi);
            var toonYazi = toon ? AnaMenuGorselleri.ToonYazi : null;   // dil özel yazı tipi istiyorsa null: dokunulmaz
            if (toonYazi != null) kok.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(toonYazi));
        }
    }
}
