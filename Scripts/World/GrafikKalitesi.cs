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
            uygulandi = false;
            lodAlindi = false;
            tiltCache = ssaoCache = -2;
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

        /// <summary>Şu an geçerli seviye. u253 (deneme): yeni görünüm açıkken her zaman Yüksek (otomatik mod indiremez).</summary>
        public static int Seviye => UstKalite ? Yuksek : Ayar == Otomatik ? OtoSonuc : Ayar;

        /// <summary>
        /// u253 (deneme, yeni görünüm): yeni görünüm açıkken üst kalite profili (<see cref="Ust"/>) uygulanır; seviye hep Yüksek.
        /// </summary>
        public static bool UstKalite => YeniGorunum.Acik;

        /// <summary>u255: üst kalitede kenar yumuşatma yolu.</summary>
        public enum KenarYolu { MsaaSmaa, Taa, Stp }

        /// <summary>u255: üst kalite profili. Performans Ölçümü profilleri sırayla dener; oyunda <see cref="Ust"/> geçerli.</summary>
        public sealed class UstProfil
        {
            public string ad;
            public float olcekRetina = 1f, olcek = 1f;     // çözünürlük ölçeği (Retina ekranda / ötekinde)
            public int msaa = 1;
            public KenarYolu kenar = KenarYolu.Taa;
            public int kademe = 2;                          // gölge kademesi
            public float golgeUst = 140f, golgeCarpani = 2.2f, golgeEnAz = 15f;   // gölge mesafesi: kamera uzaklığı × çarpan
            public float lodBias = 1.25f;
            public bool ssaoYuksek = true;
        }

        /// <summary>
        /// u253: süper örnekleme (Retina 1,25), MSAA 4x + SMAA, 4 kademe, uzun gölge, LOD 3. Güzel ama M2'de uzakta 10 FPS:
        /// LOD 3'te şehir kümeleri (SehirKumeleri) hiç devreye girmiyor, her bina tek tek çiziliyordu.
        /// </summary>
        public static readonly UstProfil ProfilU254 = new UstProfil
        {
            ad = "u254", olcekRetina = 1.25f, olcek = 1.5f, msaa = 4, kenar = KenarYolu.MsaaSmaa, kademe = 4,
            golgeUst = 200f, golgeCarpani = 3.5f, golgeEnAz = 40f, lodBias = 3f, ssaoYuksek = true,
        };

        /// <summary>
        /// u255 (varsayılan): tam çözünürlük, zamansal kenar yumuşatma (TAA: kamera neredeyse hep durgun, birkaç karede süper
        /// örnekleme kadar temiz kenar; MSAA 4x'ten çok ucuz), 2 kademe, LOD 1,25 (kümeler uzakta yine çalışır).
        /// </summary>
        public static readonly UstProfil ProfilTaa = new UstProfil
        {
            ad = "u255_taa", olcekRetina = 1f, olcek = 1f, msaa = 1, kenar = KenarYolu.Taa, kademe = 2,
            golgeUst = 140f, golgeCarpani = 2.2f, golgeEnAz = 15f, lodBias = 1.25f, ssaoYuksek = true,
        };

        /// <summary>
        /// u255: STP (Unity 6 zamansal ölçekleyici): %77 çözünürlükte çizer, tam çözünürlüğe zamansal olarak tamamlar.
        /// u257: varsayılan. Görsel Profil Ölçümü (15.12, M2, Game 2940×1734): TAA'dan hızlı (orta 43,6 / 41,1 FPS) ve daha
        /// keskin (Laplace varyansı 3 807 / 3 086; eski SMAA 3 961). Ekran kartı darboğazı çözünürlükte değil, üçgende.
        /// </summary>
        public static readonly UstProfil ProfilStp = new UstProfil
        {
            ad = "u255_stp", olcekRetina = 0.77f, olcek = 0.87f, msaa = 1, kenar = KenarYolu.Stp, kademe = 2,
            // u258: gölge üst sınırı 140 → 110: uzak açıda gölge 9,3 ms'ydi (2 958 gölge düşüren); ekranın üstü zaten tilt-shift
            // u261: LOD çarpanı 1,25 → 0,8. Ölçüm (15.12): orta 47,7 → 61,6 FPS, gece 48,3 → 62,6; ekran görüntüsünde fark
            // seçilmiyor (yakındaki binalar yine tam model; Laplace 5 036 → 4 763, eski görünüm 3 787)
            golgeUst = 110f, golgeCarpani = 2.2f, golgeEnAz = 15f, lodBias = 0.8f, ssaoYuksek = true,
        };

        /// <summary>u261 (ölçüm): STP + LOD çarpanı 1,25 (u260'a kadarki varsayılan, karşılaştırma için).</summary>
        public static readonly UstProfil ProfilStpLod125 = new UstProfil
        {
            ad = "stp_lod125", olcekRetina = 0.77f, olcek = 0.87f, msaa = 1, kenar = KenarYolu.Stp, kademe = 2,
            golgeUst = 110f, golgeCarpani = 2.2f, golgeEnAz = 15f, lodBias = 1.25f, ssaoYuksek = true,
        };

        /// <summary>Geçerli üst kalite profili (u257: STP).</summary>
        public static UstProfil Ust = ProfilStp;

        /// <summary>u255: ana kameranın kenar yumuşatması (üst kalitede profile göre; ötekinde <see cref="KenarYumusatma"/>).</summary>
        public static AntialiasingMode KameraKenarYumusatma =>
            !UstKalite ? KenarYumusatma
          : Ust.kenar == KenarYolu.Taa ? AntialiasingMode.TemporalAntiAliasing
          : Ust.kenar == KenarYolu.Stp ? AntialiasingMode.None
          : AntialiasingMode.SubpixelMorphologicalAntiAliasing;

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
        public static float LodBiasDegeri => UstKalite ? Ust.lodBias : Seviye == Yuksek ? 1.25f : Seviye == Orta ? 1.1f : 0.8f;   // Yüksek 1,5 → 1,25 (yakın zoomda 3 700 bina hafif modelde, 78 M üçgen)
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

        /// <summary>Ortam gölgesi açık mı? Kaliteye göre: yalnız Yüksek'te.</summary>
        public static bool OrtamGolgesi
        {
            get
            {
                int s = OrtamGolgesiSecimi;
                return s == SecimAcik || (s == SecimKaliteyeGore && Seviye == Yuksek);
            }
        }

        // ---------------------------------------------------------------- render ayarı

        const string RendererPath = "Gorsel/KuryeURP_Renderer";

        static bool orijinalAlindi, uygulandi;
        static float oShadowDistance, oRenderScale;
        static int oCascades, oShadowRes, oMsaa;
        static bool oHdr, oSsao;
        static UpscalingFilterSelection oUpscale;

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
                    oCascades = a.shadowCascadeCount;
                    oMsaa = a.msaaSampleCount;
                    oHdr = a.supportsHDR;
                    oUpscale = a.upscalingFilter;
                    oShadowRes = Oku(a, "mainLightShadowmapResolution", 4096);
                    var s0 = Ssao();
                    oSsao = s0 != null && s0.isActive;
                    Application.quitting += GeriAl;
                }
                int sv = Seviye;
                bool retina = Screen.dpi > 150f || Screen.height > 1500;
                if (sv == Yuksek)
                {
                    a.shadowDistance = golgeUst = oShadowDistance;
                    // u74: en çok 2 kademe (4'tü). Gölge mesafesi artık kameraya göre kısalıyor, 2 kademe yetiyor; 4 kademede her bina
                    // gölge için 4 kez daha çiziliyordu (yakın zoom, Yüksek: 262 bin çizim, 18 FPS; Orta 113 bin, 31 FPS)
                    a.shadowCascadeCount = Mathf.Min(oCascades, 2);
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", oShadowRes);
                    // Retina'da MSAA yok: kenar yumuşatma zaten SMAA (KenarYumusatma). İkisi birden ~4,3 milyon pikselde M2 Air'i
                    // boğuyordu (25.11: Yüksek, efektler kapalı 22 FPS; Orta 44 FPS). Retina'da piksel küçük, SMAA yeter.
                    a.msaaSampleCount = retina ? 1 : oMsaa;
                    a.renderScale = oRenderScale;
                    a.supportsHDR = oHdr;
                }
                else if (sv == Orta)
                {
                    a.shadowDistance = golgeUst = Mathf.Min(oShadowDistance, 110f);
                    a.shadowCascadeCount = Mathf.Min(oCascades, 2);
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", Mathf.Min(oShadowRes, 2048));
                    a.msaaSampleCount = 1;
                    a.renderScale = retina ? 0.85f : 1f;
                    a.supportsHDR = oHdr;
                }
                else
                {
                    a.shadowDistance = golgeUst = Mathf.Min(oShadowDistance, 70f);
                    a.shadowCascadeCount = 1;
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", Mathf.Min(oShadowRes, 1024));
                    a.msaaSampleCount = 1;
                    a.renderScale = 0.7f;
                    a.supportsHDR = false;
                }
                a.upscalingFilter = oUpscale;
                if (UstKalite)
                {
                    var u = Ust;
                    a.shadowDistance = golgeUst = u.golgeUst;
                    a.shadowCascadeCount = u.kademe;
                    Yaz(a, "mainLightShadowmapResolution", "m_MainLightShadowmapResolution", 4096);
                    a.msaaSampleCount = u.kenar == KenarYolu.MsaaSmaa ? u.msaa : 1;   // TAA / STP MSAA ile çalışmaz
                    a.renderScale = retina ? u.olcekRetina : u.olcek;
                    if (u.kenar == KenarYolu.Stp) a.upscalingFilter = UpscalingFilterSelection.STP;
                    a.supportsHDR = true;
                    QualitySettings.anisotropicFiltering = AnisotropicFiltering.ForceEnable;
                    QualitySettings.globalTextureMipmapLimit = 0;
                }
                var ssao = Ssao();
                if (ssao != null) ssao.SetActive(OrtamGolgesi);
                SsaoKalitesi(ssao, UstKalite && Ust.ssaoYuksek);
                uygulandi = true;
            }
            if (Gorsel3D.I != null) Gorsel3D.I.KaliteyeUy();
            if (City3D.I != null) City3D.I.ApplyQuality();
            if (!lodAlindi) { lodAlindi = true; oLodBias = QualitySettings.lodBias; Application.quitting += () => QualitySettings.lodBias = oLodBias; }
            QualitySettings.lodBias = LodBiasDegeri;
        }

        static bool lodAlindi;
        static float oLodBias = 1f;

        // u253: SSAO örnek sayısı ve bulanıklık kalitesi (renderer dosyasında Orta / düşük). Ayar sınıfı URP'nin iç türü: alan adları
        // yansımayla, bulunamazsa sessizce geçer. Eski değerler saklanır, oyundan çıkınca geri yazılır (dosya değişmiş görünmesin).
        static object ssaoAyarEski;

        static void SsaoKalitesi(ScriptableRendererFeature f, bool ust)
        {
            if (f == null) return;
            try
            {
                var alan = f.GetType().GetField("m_Settings", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
                var ayar = alan?.GetValue(f);
                if (ayar == null) return;
                var tur = ayar.GetType();
                if (ssaoAyarEski == null)
                {
                    var kopya = System.Activator.CreateInstance(tur);
                    foreach (var fi in tur.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)) fi.SetValue(kopya, fi.GetValue(ayar));
                    ssaoAyarEski = kopya;
                }
                var kaynak = ssaoAyarEski;
                foreach (var fi in tur.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)) fi.SetValue(ayar, fi.GetValue(kaynak));
                if (ust)
                {
                    // u265: alanlar iç (internal) olabilir: NonPublic ile ara (eskiden yalnız public arıyordu, Samples hiç değişmemiş olabilir)
                    const BindingFlags bf = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                    void Sec(string ad, int deger) { var fi = tur.GetField(ad, bf); if (fi != null && fi.FieldType.IsEnum) fi.SetValue(ayar, System.Enum.ToObject(fi.FieldType, deger)); }
                    void Say(string ad, float deger) { var fi = tur.GetField(ad, bf); if (fi != null && fi.FieldType == typeof(float)) fi.SetValue(ayar, deger); }
                    Sec("Samples", 0);       // AOSampleOption.High
                    Sec("BlurQuality", 0);   // AOBlurQualityOptions.High
                    var ds = tur.GetField("Downsample", bf); if (ds != null && ds.FieldType == typeof(bool)) ds.SetValue(ayar, false);
                    // u265 (pişmiş gölge): yarıçap 0,09 → 0,4, güç 2,1 → 2,4, doğrudan ışığa etkisi 0,22 → 0,35. Son renge katılması
                    // Pastel.shader _KuryeAoGuc ile (YeniGorunum). u266: yarıçap 0,4 → 0,15. Birim kare (14 m), metre değil: 0,4 = 5,6 m;
                    // yakın çekimde bank, ağaç, çeşme çevresinde zemine kocaman kara hâleler düşüyordu. 0,15 ≈ 2 m.
                    Say("Radius", 0.15f);
                    Say("Intensity", 2.4f);
                    Say("DirectLightingStrength", 0.35f);
                }
                alan.SetValue(f, ayar);   // yapı (struct) çıkarsa da yazılsın
                f.Create();
            }
            catch (System.Exception e) { Debug.LogWarning("[GrafikKalitesi] SSAO kalitesi ayarlanamadı: " + e.Message); }
        }

        /// <summary>Seçili seviyenin LOD uzaklık çarpanı (Uygula hiç çalışmadıysa NaN).</summary>
        public static float HedefLodBias => lodAlindi ? LodBiasDegeri : float.NaN;

        // ---------------------------------------------------------------- gölge mesafesi kameraya göre (u74)
        // Gölge mesafesi 70–140 birimdi: şehrin tamamı (144 birim). Her bina 1–4 gölge kademesinde yeniden çiziliyordu
        // (28.11: yakın görünümde karede 950 bin çizim). Artık kameranın baktığı yere uzaklığının ~2,2 katı (en az 15), en çok
        // kalitenin sınırı: yakındayken gölge yalnız ekrandaki bölgede, uzaktayken eskisi gibi.
        static float golgeUst = 140f;

        /// <summary>Gölge mesafesini kameranın uzaklığına uydurur (GrafikOlcer her karede çağırır).</summary>
        public static void GolgeMesafesiniUyarla(Camera cam)
        {
            if (!uygulandi || cam == null || MapCamera.I == null) return;
            var a = Asset;
            if (a == null) return;
            if (!MapCamera.I.GroundPoint(cam, new Vector2(Screen.width * 0.5f, Screen.height * 0.5f), out var p)) return;
            float d = Vector3.Distance(cam.transform.position, new Vector3(p.x, p.y, 0f));
            float hedef = UstKalite ? Mathf.Clamp(d * Ust.golgeCarpani, Ust.golgeEnAz, golgeUst) : Mathf.Clamp(d * 2.2f, 15f, golgeUst);
            if (Mathf.Abs(a.shadowDistance - hedef) > hedef * 0.1f) a.shadowDistance = hedef;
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
                a.supportsHDR = oHdr;
                a.upscalingFilter = oUpscale;
            }
            var ssao = Ssao();
            if (ssao != null) { SsaoKalitesi(ssao, false); ssao.SetActive(oSsao); }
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
