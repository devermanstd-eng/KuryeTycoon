using System.Reflection;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// Grafik kalitesi (Ayarlar > Harita): Otomatik · Düşük · Orta · Yüksek.
    ///  • Yüksek: 3D ışık ayarı olduğu gibi (4096 gölge haritası, 4 kademe, yumuşak gölge, MSAA 4x (Retina'da yok, SMAA), SSAO, ışıma,
    ///    gece 72 lamba ışığı).
    ///  • Orta: 2048 gölge, 2 kademe, SSAO ve MSAA yok (FXAA), Retina ekranda %85 çözünürlük, gece 32 lamba ışığı, yağmur %60.
    ///  • Düşük: 1024 sert gölge, tek kademe, kısa gölge mesafesi, ışıma ve HDR yok, %70 çözünürlük, gece 12 lamba ışığı, yağmur %30.
    ///  • Otomatik (varsayılan): Orta'dan başlar; oyun başladıktan sonra kare hızı düşükse bir kademe iner, iyiyse çıkar.
    ///    Sonuç kaydedilir, bir sonraki açılışta oradan başlar.
    ///  • Maket bulanıklığı (tilt-shift) ve ortam gölgesi (SSAO) ayrıca açılıp kapatılabilir; varsayılanı kaliteye göre
    ///    (Yüksek: ikisi de, Orta: yalnız tilt-shift, Düşük: hiçbiri). Tilt-shift her kalitede hızlı Gaussian.
    /// Render ayarı dosyaları (Resources/Gorsel) diskte değişmez: değerler oyun sırasında bellekte değişir, oyundan
    /// çıkınca (editörde Play durunca) eski hâline döner. Böylece git'te değişmiş dosya görünmez.
    /// </summary>
    public static class GrafikKalitesi
    {
        public const int Dusuk = 0, Orta = 1, Yuksek = 2, Otomatik = -1;
        static string[] _Adlar_d; static int _Adlar_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] Adlar => Dil.Kur(ref _Adlar_d, ref _Adlar_s, () => new string[] { Dil.L("Düşük"), Dil.L("Orta"), Dil.L("Yüksek") });

        const string AyarKey = "KuryeTycoon.GrafikKalitesi";
        const string OtoKey = "KuryeTycoon.GrafikOtomatikSonuc";
        static int ayarCache = -2, otoCache = -2;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            ayarCache = -2;
            otoCache = -2;
            orijinalAlindi = false;
            baskaKamera = -99f;
            uygulandi = false;
            lodAlindi = false;
            tiltCache = ssaoCache = -2;
            olcekCache = -1;
        }

        /// <summary>Oyuncunun seçimi: −1 otomatik, 0–2 sabit.</summary>
        public static int Ayar
        {
            get
            {
                if (ayarCache == -2) ayarCache = Mathf.Clamp(PlayerPrefs.GetInt(AyarKey, Otomatik), Otomatik, Yuksek);
                return ayarCache;
            }
            set
            {
                ayarCache = Mathf.Clamp(value, Otomatik, Yuksek);
                PlayerPrefs.SetInt(AyarKey, ayarCache);
                PlayerPrefs.Save();
                Uygula();
            }
        }

        /// <summary>Otomatik modun bulduğu seviye (kayıtlı).</summary>
        public static int OtoSonuc
        {
            get
            {
                if (otoCache == -2) otoCache = Mathf.Clamp(PlayerPrefs.GetInt(OtoKey, Orta), Dusuk, Yuksek);
                return otoCache;
            }
            set
            {
                otoCache = Mathf.Clamp(value, Dusuk, Yuksek);
                PlayerPrefs.SetInt(OtoKey, otoCache);
                PlayerPrefs.Save();
                if (Ayar == Otomatik) Uygula();
            }
        }

        /// <summary>Şu an geçerli seviye.</summary>
        public static int Seviye => Ayar == Otomatik ? OtoSonuc : Ayar;

        // ---------------------------------------------------------------- diğer sistemlerin okuduğu değerler

        /// <summary>Gece aynı anda gerçek ışık alan sokak lambası sayısı.</summary>
        public static int LambaIsigi => Seviye == Yuksek ? 72 : Seviye == Orta ? 32 : 12;

        /// <summary>Yağmur, kar ve sıçrama yoğunluğu çarpanı.</summary>
        public static float HavaCarpani => Seviye == Yuksek ? 1f : Seviye == Orta ? 0.6f : 0.3f;

        public static AntialiasingMode KenarYumusatma =>
            Seviye == Yuksek ? AntialiasingMode.SubpixelMorphologicalAntiAliasing
          : Seviye == Orta ? AntialiasingMode.FastApproximateAntialiasing
          : AntialiasingMode.None;

        public static bool YumusakGolge => Seviye >= Orta;

        /// <summary>Yol, kaldırım ve park zeminleri gölge düşürsün mü (üstlerindeki lamba ve ağaçlar dahil).</summary>
        public static bool ZeminGolgesi => Seviye >= Orta;

        /// <summary>Uzak binalarda hafif modele geçiş: düşük kalitede daha erken.</summary>
        public static float LodCarpani => Seviye == Yuksek ? 1f : Seviye == Orta ? 0.8f : 0.55f;

        /// <summary>
        /// (u74) LOD uzaklık çarpanı (QualitySettings.lodBias), sabit: Yüksek 1,25 · Orta 1,1 · Düşük 0,8. Eskiden açılıştaki değerin
        /// LodCarpani katıydı; editörde o değer oturumdan oturuma kayıyordu (28.11: Düşük'te bir oturumda 1,1, ötekinde 2,0).
        /// </summary>
        public static float LodBiasDegeri => Seviye == Yuksek ? 1.25f : Seviye == Orta ? 1.1f : 0.8f;   // Yüksek 1,5 → 1,25 (yakın zoomda 3 700 bina hafif modelde, 78 M üçgen)
        public static bool Isima => Seviye >= Orta;

        // ---------------------------------------------------------------- maket bulanıklığı ve ortam gölgesi (Ayarlar > Harita)
        // Her biri: −1 kaliteye göre (varsayılan), 1 açık, 0 kapalı. Steam Deck ve eski dizüstünde ayrı ayrı kapatılabilsin.

        public const int SecimKaliteyeGore = -1, SecimKapali = 0, SecimAcik = 1;
        const string TiltKey = "KuryeTycoon.TiltShift", SsaoKey = "KuryeTycoon.OrtamGolgesi";
        static int tiltCache = -2, ssaoCache = -2;

        static int SecimOku(string key, ref int cache)
        {
            if (cache == -2) cache = Mathf.Clamp(PlayerPrefs.GetInt(key, SecimKaliteyeGore), SecimKaliteyeGore, SecimAcik);
            return cache;
        }

        static void SecimYaz(string key, ref int cache, int v)
        {
            cache = Mathf.Clamp(v, SecimKaliteyeGore, SecimAcik);
            PlayerPrefs.SetInt(key, cache);
            PlayerPrefs.Save();
            Uygula();
        }

        /// <summary>Tilt-shift (minyatür maket bulanıklığı) seçimi: −1 kaliteye göre, 1 açık, 0 kapalı.</summary>
        public static int TiltShiftSecimi
        {
            get => SecimOku(TiltKey, ref tiltCache);
            set => SecimYaz(TiltKey, ref tiltCache, value);
        }

        /// <summary>Ortam gölgesi (SSAO) seçimi: −1 kaliteye göre, 1 açık, 0 kapalı.</summary>
        public static int OrtamGolgesiSecimi
        {
            get => SecimOku(SsaoKey, ref ssaoCache);
            set => SecimYaz(SsaoKey, ref ssaoCache, value);
        }

        /// <summary>
        /// Tilt-shift: 0 kapalı, 1 hızlı (Gaussian, yalnız uzak taraf), 2 Bokeh (üst ve alt kenar).
        /// Kaliteye göre: Yüksek ve Orta hızlı, Düşük kapalı. Açık: her kalitede hızlı.
        /// Bokeh yalnız Diorama ayarında açıkça istenirse ve Yüksek'te (DioramaAyari.bokehTiltShift): 25.11 ölçümünde M2 Air'de
        /// Yüksek kalitede kare hızını yarıya indirdi (tilt-shift kapalı 24 FPS, Bokeh açık 12 FPS).
        /// </summary>
        public static int TiltShiftModu
        {
            get
            {
                int s = TiltShiftSecimi;
                if (s == SecimKapali) return 0;
                if (s == SecimKaliteyeGore && Seviye == Dusuk) return 0;
                return Seviye == Yuksek && DioramaAyari.Gecerli.bokehTiltShift ? 2 : 1;
            }
        }

        /// <summary>Ortam gölgesi açık mı? Kaliteye göre: Yüksek'te; hedef şehirde (ucuz temas gölgesi) Orta'da da.</summary>
        public static bool OrtamGolgesi
        {
            get
            {
                int s = OrtamGolgesiSecimi;
                return s == SecimAcik || (s == SecimKaliteyeGore && (Seviye == Yuksek || (HedefSehir.Acik && Seviye >= Orta)));
            }
        }

        // ---------------------------------------------------------------- çözünürlük ölçeği (Ayarlar > Grafik)
        // 3B şehir bu oranda çizilir, URP'nin keskin büyütme süzgeciyle (FSR 1) ekran boyuna getirilir. Arayüz ve harita yazıları (UI
        // Toolkit) ekrana ayrıca, tam çözünürlükte çizilir. STP kullanılmaz: zamansal kenar yumuşatma ister, trafikte iz bırakır.

        const string OlcekKey = "KuryeTycoon.CozunurlukOlcegi";
        /// <summary>Seçilebilen ölçekler (yüzde), arayüzdeki sırayla.</summary>
        public static readonly int[] Olcekler = { 100, 90, 75 };
        static int olcekCache = -1;

        /// <summary>
        /// Çok piksel çizilen ekran (2560×1440 ve üstü). 24.12: ekranın dpi'ına değil çizilen piksele bakar: Retina'da 1920×1080 Game
        /// penceresi de çok pikselli sayılıyor, MSAA kapanıyor, şehir %90 ölçekte çiziliyor ve kenarlar basamak basamak kalıyordu.
        /// </summary>
        static bool CokPiksel => (long)Screen.width * Screen.height > 3000000L;

        /// <summary>Çözünürlük ölçeği (100, 90, 75). Seçilmediyse çok pikselli ekranda 75, ötekilerde 100 (24.12: M1 ölçümü, yük pikselde).</summary>
        public static int CozunurlukOlcegi
        {
            get
            {
                if (olcekCache < 0) olcekCache = PlayerPrefs.GetInt(OlcekKey, 0);
                return System.Array.IndexOf(Olcekler, olcekCache) >= 0 ? olcekCache : CokPiksel ? 75 : 100;
            }
            set
            {
                olcekCache = value;
                PlayerPrefs.SetInt(OlcekKey, value);
                PlayerPrefs.Save();
                Uygula();
            }
        }

        /// <summary>Şehrin şu an çizildiği oran (yüzde): seçilen ölçek ile kalitenin kendi sınırının küçüğü.</summary>
        public static int GecerliOlcek => Mathf.RoundToInt(CizimOlcegi(CokPiksel) * 100f);

        static float CizimOlcegi(bool retina)
        {
            float kalite = Seviye == Yuksek ? (orijinalAlindi ? oRenderScale : 1f) : Seviye == Orta ? (retina ? 0.85f : 1f) : 0.7f;
            return Mathf.Min(kalite, CozunurlukOlcegi / 100f);
        }

        // ---------------------------------------------------------------- render ayarı

        const string RendererPath = "Gorsel/KuryeURP_Renderer";

        static bool orijinalAlindi, uygulandi;
        static float oShadowDistance, oRenderScale;
        static int oCascades, oShadowRes, oMsaa;
        static bool oHdr, oSsao, oSsaoYarim;
        static UpscalingFilterSelection oSuzgec;

        static UniversalRenderPipelineAsset Asset =>
            (QualitySettings.renderPipeline ?? GraphicsSettings.defaultRenderPipeline) as UniversalRenderPipelineAsset;

        static ScriptableRendererFeature Ssao()
        {
            var data = Resources.Load<ScriptableRendererData>(RendererPath);
            if (data == null) return null;
            foreach (var f in data.rendererFeatures)
                if (f != null && f.GetType().Name.Contains("AmbientOcclusion")) return f;
            return null;
        }

        // Ortam gölgesinin yarım çözünürlüğü: ayar nesnesi URP'de dışarı kapalı (m_Settings.Downsample), yansımayla yazılır. Alan
        // bulunamazsa bir şey değişmez.
        static FieldInfo SsaoAlani(ScriptableRendererFeature f, out object ayar)
        {
            const BindingFlags B = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            ayar = f != null ? f.GetType().GetField("m_Settings", B)?.GetValue(f) : null;
            var alan = ayar?.GetType().GetField("Downsample", B);
            return alan != null && alan.FieldType == typeof(bool) ? alan : null;
        }

        static bool SsaoYarimMi(ScriptableRendererFeature f)
        {
            var alan = SsaoAlani(f, out var ayar);
            return alan != null && (bool)alan.GetValue(ayar);
        }

        /// <summary>
        /// SSAO yarım çözünürlükte hesaplanır, kaliteli (çift yönlü) yayma ile büyütülür: çok pikselli ekranda dörtte bir piksel. Ayar
        /// nesnesi sınıf olduğu için doğrudan ona yazılır; oyundan çıkınca geri alınır.
        /// </summary>
        static void SsaoYarim(ScriptableRendererFeature f, bool yarim)
        {
            var alan = SsaoAlani(f, out var ayar);
            if (alan != null && !ayar.GetType().IsValueType) alan.SetValue(ayar, yarim);
        }

        /// <summary>Seçili seviyeyi uygular (render ayarı, güneş gölgesi, ışıma, kamera). Gorsel3D açılışta ve ayar değişince çağırır.</summary>
        public static void Uygula()
        {
            var a = Asset;
            if (a != null && Gorsel3D.Active)
            {
                if (!orijinalAlindi)
                {
                    orijinalAlindi = true;
                    oShadowDistance = a.shadowDistance;
                    oRenderScale = a.renderScale;
                    oSuzgec = a.upscalingFilter;
                    oCascades = a.shadowCascadeCount;
                    oMsaa = a.msaaSampleCount;
                    oHdr = a.supportsHDR;
                    oShadowRes = Oku(a, "mainLightShadowmapResolution", 4096);
                    var s0 = Ssao();
                    oSsao = s0 != null && s0.isActive;
                    oSsaoYarim = SsaoYarimMi(s0);
                    Application.quitting += GeriAl;
                }
                int sv = Seviye;
                bool retina = CokPiksel;
                if (sv == Yuksek)
                {
                    a.shadowDistance = golgeUst = oShadowDistance;
                    // u74: en çok 2 kademe (4'tü). Gölge mesafesi artık kameraya göre kısalıyor, 2 kademe yetiyor; 4 kademede her bina
                    // gölge için 4 kez daha çiziliyordu (yakın zoom, Yüksek: 262 bin çizim, 18 FPS; Orta 113 bin, 31 FPS)
                    a.shadowCascadeCount = Mathf.Min(oCascades, 2);
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", oShadowRes);
                    // Retina'da MSAA yok: kenar yumuşatma zaten SMAA (KenarYumusatma). İkisi birden ~4,3 milyon pikselde M2 Air'i
                    // boğuyordu (25.11: Yüksek, efektler kapalı 22 FPS; Orta 44 FPS). Retina'da piksel küçük, SMAA yeter.
                    a.msaaSampleCount = retina ? 1 : Mathf.Min(oMsaa, Screen.height > 900 ? 2 : 4);      // 1080p: 2x + SMAA, 4x'e yakın
                    a.supportsHDR = oHdr;
                }
                else if (sv == Orta)
                {
                    a.shadowDistance = golgeUst = Mathf.Min(oShadowDistance, 110f);
                    a.shadowCascadeCount = Mathf.Min(oCascades, 2);
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", Mathf.Min(oShadowRes, 2048));
                    a.msaaSampleCount = retina ? 1 : Mathf.Min(oMsaa, 2);
                    a.supportsHDR = oHdr;
                }
                else
                {
                    a.shadowDistance = golgeUst = Mathf.Min(oShadowDistance, 70f);
                    a.shadowCascadeCount = 1;
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", Mathf.Min(oShadowRes, 1024));
                    a.msaaSampleCount = 1;
                    a.supportsHDR = false;
                }
                a.renderScale = CizimOlcegi(retina);
                // küçük çizilen görüntü keskin büyütülür; tam boyda süzgeç hiç çalışmaz
                a.upscalingFilter = a.renderScale < 0.999f ? UpscalingFilterSelection.FSR : oSuzgec;
                var ssao = Ssao();
                if (ssao != null) { ssao.SetActive(OrtamGolgesi && !HedefSehir.Acik); SsaoYarim(ssao, retina); }
                uygulandi = true;
            }
            YakinPlanUygula();
            if (Gorsel3D.I != null) Gorsel3D.I.KaliteyeUy();
            if (City3D.I != null) City3D.I.ApplyQuality();
            if (!lodAlindi) { lodAlindi = true; oLodBias = QualitySettings.lodBias; Application.quitting += () => QualitySettings.lodBias = oLodBias; }
            QualitySettings.lodBias = LodBiasDegeri;
        }

        // ---------------------------------------------------------------- hedef şehrin yakın planı (HedefDetay.hlsl)
        static readonly int AyrintiId = Shader.PropertyToID("_HD_Ayrinti"), TemasId = Shader.PropertyToID("_HD_Temas");
        static bool ssaoHedef;

        /// <summary>
        /// Hedef şehirde temas gölgesini kontur geçişi çizer (HedefCizgi.shader > HD_Temas); URP'nin SSAO'su kapalıdır: opaktan sonra siyahla
        /// çarptığı için duvar diplerinde benekli kara haleler bırakıyordu. Seçim aynı ayar (OrtamGolgesi). Yakın plan malzeme katmanı Düşük'te kapalı.
        /// </summary>
        public static void YakinPlanUygula()
        {
            ssaoHedef = HedefSehir.Acik;
            Shader.SetGlobalFloat(AyrintiId, Seviye >= Orta ? 1f : 0f);
            Shader.SetGlobalFloat(TemasId, OrtamGolgesi ? 1f : 0f);
        }

        static bool lodAlindi;
        static float oLodBias = 1f;

        /// <summary>Seçili seviyenin LOD uzaklık çarpanı (Uygula hiç çalışmadıysa NaN).</summary>
        public static float HedefLodBias => lodAlindi ? LodBiasDegeri : float.NaN;

        // ---------------------------------------------------------------- gölge mesafesi kameraya göre (u74)
        // Gölge mesafesi 70–140 birimdi: şehrin tamamı (144 birim). Her bina 1–4 gölge kademesinde yeniden çiziliyordu
        // (28.11: yakın görünümde karede 950 bin çizim). Artık kameranın baktığı yere uzaklığının ~1,65 katı (en az 6), en çok
        // kalitenin sınırı: yakındayken gölge yalnız ekrandaki bölgede, uzaktayken eskisi gibi. 24.12: 2,2 → 1,65 kat (en az 6).
        static float golgeUst = 140f;

        /// <summary>Gölge mesafesini kameranın uzaklığına uydurur (GrafikOlcer her karede çağırır).</summary>
        public static void GolgeMesafesiniUyarla(Camera cam)
        {
            if (!uygulandi || cam == null || MapCamera.I == null) return;
            var a = Asset;
            if (a == null) return;
            if (ssaoHedef != HedefSehir.Acik) Uygula();      // şehir türü ayar uygulandıktan sonra belli oldu: SSAO ya da temas gölgesi
            if (!MapCamera.I.GroundPoint(cam, new Vector2(Screen.width * 0.5f, Screen.height * 0.5f), out var p)) return;
            float d = Vector3.Distance(cam.transform.position, new Vector3(p.x, p.y, 0f));
            // Bütün ekran gölgenin eriştiği yerin ötesindeyse gölge geçişi hiç çalışmaz. Başka kamera da
            // çiziyorsa (dükkân kartının pencere görüntüsü) mesafe olduğu gibi kalır.
            if (Camera.allCamerasCount > 1) baskaKamera = Time.unscaledTime;
            if (Time.unscaledTime - baskaKamera > 1f && EnYakinGorunen(cam) >= golgeUst * GolgeErisimi(cam))
            {
                if (a.shadowDistance > 0f) a.shadowDistance = 0f;
                return;
            }
            // Ekranın en uzak köşesi (50° eğimde ~1,68 d) kademe küresinin içinde kalan en kısa mesafe ~1,47 d; ötesi hiç görünmüyordu
            // ama atlası ve üçgen işini paylaşıyordu. %10'luk eşik aşağı kaysa da köşe içeride kalsın diye 1,65.
            float hedef = Mathf.Clamp(d * 1.65f, 6f, golgeUst);
            if (Mathf.Abs(a.shadowDistance - hedef) > hedef * 0.1f) a.shadowDistance = hedef;
        }

        static float baskaKamera = -99f;

        /// <summary>
        /// Gölge, gölge mesafesinden uzağa da erişir: URP son kademeyi görüş kesitini çevreleyen küreyle sınırlar (Conservative Enclosing
        /// Sphere) ve hedef şehrin gölgelendiricisi sınırda söndürmez. Kürenin görüş ekseninde ulaştığı yer: mesafe × (1 + tan²); 30° ve
        /// 16:9'da ~1,31.
        /// </summary>
        static float GolgeErisimi(Camera cam)
        {
            float t = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            return 1f + t * t * (1f + cam.aspect * cam.aspect);
        }

        /// <summary>Ekranda görünebilecek en yakın noktanın kameraya uzaklığı: alt kenarın ortasından, en yüksek çatı ve tepelerin üstünden geçen düzleme.</summary>
        static float EnYakinGorunen(Camera cam)
        {
            const float Tepe = 8f;       // kare: tepe + en yüksek yapı (−Z yukarı)
            var kam = cam.transform.position;
            if (cam.orthographic || -kam.z <= Tepe) return 0f;
            var yon = cam.ViewportPointToRay(new Vector3(0.5f, 0f, 0f)).direction;
            return yon.z > 1e-3f ? (-Tepe - kam.z) / yon.z : 0f;
        }

        // ---------------------------------------------------------------- kare sınırı (Ayarlar > Harita)
        // u75: sınır ayarlanabilir. Eskiden sabit 60'tı: 144 / 165 Hz ekranda oyun ne kadar hızlı olursa olsun 60'ı geçmiyordu.
        // Varsayılan ekranın yenileme hızı (fazlası ekranda görünmez, ekran kartı boşuna ısınır).

        const string KareKey = "KuryeTycoon.KareSiniri";
        public const int KareEkran = 0, KareSinirsiz = -1;

        /// <summary>Kare sınırı seçimi: 0 ekranın yenileme hızı (varsayılan), −1 sınırsız, ötekiler saniyede en çok o kadar kare.</summary>
        public static int KareSiniriSecimi
        {
            get => PlayerPrefs.GetInt(KareKey, KareEkran);
            set { PlayerPrefs.SetInt(KareKey, value); PlayerPrefs.Save(); KareSiniriUygula(); }
        }

        /// <summary>Ekranın yenileme hızı (Hz; okunamazsa 60).</summary>
        public static int EkranHz
        {
            get
            {
                double hz = Screen.currentResolution.refreshRateRatio.value;
                return hz > 20.0 ? Mathf.RoundToInt((float)hz) : 60;
            }
        }

        public static void KareSiniriUygula()
        {
            QualitySettings.vSyncCount = 0;
            int s = KareSiniriSecimi;
            Application.targetFrameRate = s == KareSinirsiz ? -1 : s == KareEkran ? EkranHz : Mathf.Max(15, s);
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void KareSiniri() => KareSiniriUygula();

        /// <summary>Oyundan çıkarken render ayarını diskteki hâline döndür (editörde dosya değişmiş görünmesin).</summary>
        static void GeriAl()
        {
            if (!uygulandi) return;
            var a = Asset;
            if (a != null)
            {
                a.shadowDistance = oShadowDistance;
                a.shadowCascadeCount = oCascades;
                Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", oShadowRes);
                a.msaaSampleCount = oMsaa;
                a.renderScale = oRenderScale;
                a.upscalingFilter = oSuzgec;
                a.supportsHDR = oHdr;
            }
            var ssao = Ssao();
            if (ssao != null) { ssao.SetActive(oSsao); SsaoYarim(ssao, oSsaoYarim); }
            uygulandi = false;
        }

        // URP sürümüne göre özellik ya da alan adı değişebiliyor: ikisini de dener, bulamazsa sessizce geçer
        static int Oku(object o, string prop, int varsayilan)
        {
            try
            {
                var p = o.GetType().GetProperty(prop, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (p != null) return (int)p.GetValue(o);
            }
            catch { }
            return varsayilan;
        }

        static void Yaz(object o, string prop, string field, int deger)
        {
            try
            {
                var p = o.GetType().GetProperty(prop, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (p != null && p.CanWrite && p.PropertyType == typeof(int)) { p.SetValue(o, deger); return; }
                var f = o.GetType().GetField(field, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
                if (f != null) f.SetValue(o, f.FieldType.IsEnum ? System.Enum.ToObject(f.FieldType, deger) : (object)deger);
            }
            catch { }
        }
    }

    /// <summary>
    /// Kare hızını ölçer (Ayarlar'da gösterilir) ve Otomatik modda kaliteyi ayarlar: oyun başladıktan sonra
    /// ortalama 30 FPS'in altındaysa bir kademe iner, Orta'da 55'in üstündeyse Yüksek'i dener. En fazla birkaç deneme.
    /// </summary>
    public class GrafikOlcer : MonoBehaviour
    {
        public static GrafikOlcer I { get; private set; }

        /// <summary>Son birkaç saniyenin ortalama kare hızı.</summary>
        public float Fps { get; private set; }

        float toplam, bekle = 6f;
        int kare, deneme;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("Grafik ölçer");
            DontDestroyOnLoad(go);
            I = go.AddComponent<GrafikOlcer>();
        }

        void OnDestroy() { if (I == this) I = null; }

        float denetim = 3f;

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            AyarDenetle(dt);
            if (Gorsel3D.Active) GrafikKalitesi.GolgeMesafesiniUyarla(Camera.main);
            toplam += dt;
            kare++;
            if (toplam < 4f) return;
            Fps = kare / toplam;
            toplam = 0f;
            kare = 0;
            Karar();
        }

        /// <summary>
        /// (u73) Seçili kalite gerçekten uygulanmış mı: oyun başladıktan sonra birkaç saniyede bir bakar. 28.11 ölçümünde ayar
        /// "Düşük" görünürken oyun Yüksek'in LOD çarpanıyla (lodBias 2) çiziliyordu: ayar ancak Ayarlar'dan yeniden seçilince
        /// uygulanıyordu (aynı şehirde 8 → 21 FPS). Sapma görülürse ayar yeniden uygulanır ve Console'a yazılır.
        /// </summary>
        void AyarDenetle(float dt)
        {
            denetim -= dt;
            if (denetim > 0f) return;
            denetim = 3f;
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || !Gorsel3D.Active) return;
            float hedef = GrafikKalitesi.HedefLodBias;
            if (!float.IsNaN(hedef) && Mathf.Abs(QualitySettings.lodBias - hedef) < 0.01f) return;
            float once = QualitySettings.lodBias;
            GrafikKalitesi.Uygula();
            Debug.Log($"Kurye Tycoon · grafik: {GrafikKalitesi.Adlar[GrafikKalitesi.Seviye]} yeniden uygulandı " +
                      Dil.F("(LOD çarpanı {0:0.00} → {1:0.00}).", once, QualitySettings.lodBias));
        }

        void Karar()
        {
            if (GrafikKalitesi.Ayar != GrafikKalitesi.Otomatik || deneme >= 3) return;
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || !Gorsel3D.Active) return;
            if (bekle > 0f) { bekle -= 4f; return; }      // şehir kurulurken yaşanan takılmalar sayılmasın
            int sv = GrafikKalitesi.OtoSonuc;
            if (Fps < 30f && sv > GrafikKalitesi.Dusuk)
            {
                deneme++;
                GrafikKalitesi.OtoSonuc = sv - 1;
                Bildir(Dil.F("Oyun kasıyordu (~{0:0} FPS): grafik kalitesi {1} yapıldı. Ayarlar > Harita'dan değiştirebilirsin.", Fps, GrafikKalitesi.Adlar[sv - 1]));
                bekle = 4f;
            }
            else if (Fps > 55f && sv == GrafikKalitesi.Orta && deneme == 0)
            {
                deneme++;
                GrafikKalitesi.OtoSonuc = GrafikKalitesi.Yuksek;   // kaldırırsa kalır, kaldırmazsa sonraki ölçümde geri iner
                bekle = 4f;
            }
            else deneme = 3;   // karar verildi
        }

        static void Bildir(string s)
        {
            if (EventManager.I != null) EventManager.I.Notify(s);
        }
    }
}
