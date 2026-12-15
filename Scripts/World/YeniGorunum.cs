using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.RenderGraphModule.Util;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// u245 (deneme): yeni görünüm. Yeni ana menüdeki boyalı resim havası bütün şehre: her kare ekran efektlerinden sonra
    /// Kuwahara fırça filtresi (düz yüzeyler fırça lekesi gibi birleşir, kenarlar keskin), mürekkep kenarı, gölgeye mor-lacivert
    /// ve parlağa sıcak ton, kâğıt dokusu ve hafif vinyet. Arayüz (UI Toolkit) etkilenmez.
    ///  • Ayarlar > Harita > Grafik > "Yeni görünüm (deneme)". Varsayılan açık (yalnız bu deneme dalında).
    ///  • Ayarlar bu bileşenin alanlarında: oyun açıkken Hierarchy'de "Yeni görünüm" nesnesini seçip Inspector'dan canlı ayarlanır.
    ///  • Fırça boyu yakınlığa göre değişir (uzakta ince, yakında kalın). Düşük ve Orta kalitede hızlı (5×5), Yüksek'te 7×7.
    ///  • Renderer asset'ine özellik eklenmez: her karede ana kameranın renderer'ına geçiş eklenir.
    /// </summary>
    public class YeniGorunum : MonoBehaviour
    {
        public static YeniGorunum I { get; private set; }

        const string Anahtar = "KuryeTycoon.YeniGorunum";
        static int acikCache = -1;

        public static bool Acik
        {
            get
            {
                if (acikCache < 0) acikCache = PlayerPrefs.GetInt(Anahtar, 1) != 0 ? 1 : 0;
                return acikCache == 1;
            }
            set
            {
                acikCache = value ? 1 : 0;
                PlayerPrefs.SetInt(Anahtar, acikCache);
                PlayerPrefs.Save();
            }
        }

        [Header("Fırça (Kuwahara)")]
        [Range(0f, 1f)] public float boyaGucu = 0.65f;   // u259: 1 → 0,65 (yakın çekim yumuşak ve soluk kalıyordu)
        [Tooltip("Uzakta (bütün şehir) fırçanın gücü. u255: 0,3 → 0: uzakta fırça ayrıntıyı bulamaç yapıyordu; 0'da fırça geçişi hiç çizilmez")]
        [Range(0f, 1f)] public float uzakBoyaGucu = 0f;
        [Tooltip("Fırçanın başladığı ve tam güce ulaştığı yakınlık (0 uzak, 1 yakın)")]
        [Range(0f, 1f)] public float boyaBaslangic = 0.6f, boyaTam = 0.95f;   // u257: 0,3 / 0,85 → 0,6 / 0,95 (orta uzaklıkta fırça görüntüyü bulandırıyordu)
        [Tooltip("Fırça örnek aralığı, 1080p'de piksel (yakın ve uzak çarpanıyla)")]
        [Range(0.5f, 3f)] public float fircaBoyu = 1.25f;
        [Range(0.3f, 2f)] public float uzakCarpani = 0.5f;
        [Range(0.3f, 2.5f)] public float yakinCarpani = 1.35f;
        [Tooltip("Boş bırakılırsa kaliteye göre: yalnız Yüksek'te 7×7")]
        public bool hepYuksekKalite = false;

        [Header("Mürekkep kenarı")]
        [Range(0f, 1f)] public float murekkep = 0.3f;
        [Tooltip("Uzakta mürekkebin payı (küçük binaların kenarı uzakta gürültü olur)")]
        [Range(0f, 1f)] public float uzakMurekkep = 0.3f;
        public Color murekkepRengi = new Color(0.22f, 0.18f, 0.36f);
        [Range(0.5f, 3f)] public float murekkepKalinligi = 1.1f;

        [Header("Renk")]
        [Range(0.5f, 1.8f)] public float doygunluk = 1.06f;
        public Color golgeRengi = new Color(0.36f, 0.33f, 0.62f);
        [Range(0f, 1f)] public float golgeGucu = 0.06f;
        public Color parlakRengi = new Color(1f, 0.86f, 0.62f);
        [Range(0f, 1f)] public float parlakGucu = 0.06f;

        [Header("Palet")]
        [Tooltip("Renk tonlarını on renklik uyumlu palete çekme gücü (0 kapalı)")]
        [Range(0f, 1f)] public float paletUyumu = 0f;
        [Tooltip("Palete çekilen renklerin en düşük doygunluğu")]
        [Range(0f, 1f)] public float paletDoygunluk = 0.35f;
        [Tooltip("Bunun üstündeki doygunluk yumuşakça bastırılır (akşamın turuncusu)")]
        [Range(0.3f, 1f)] public float doygunlukTavani = 1f;   // u257: 0,68 → 1 (kapalı): canlı renkleri de bastırıyordu
        [Tooltip("Koyu griyi (asfalt) gece mavisine çekme")]
        [Range(0f, 1f)] public float yolLacivert = 0.25f;

        [Header("Hava perspektifi (u255)")]
        [Tooltip("Uzakta ekranın üst kısmının gök rengine solma gücü")]
        [Range(0f, 1f)] public float uzakSis = 0.05f;
        [Range(0f, 1f)] public float yakinSis = 0f;
        [Tooltip("Gök rengi ortam ışığından alınır; bu çarpanla açılır")]
        [Range(0.5f, 2f)] public float sisParlaklik = 1.3f;

        [Header("Pişmiş gölge ve yıpranma (u265)")]
        [Tooltip("Ekran ortam gölgesinin son renge katılma payı (saçak altı, köşe, zemin dibi koyulaşır)")]
        [Range(0f, 1f)] public float pismisGolge = 0.5f;   // u266: 0,7 → 0,5
        [Tooltip("Duvar dibinde sıcak kir ve duvarda geniş leke")]
        [Range(0f, 1f)] public float yipranma = 0.6f;

        [Header("Kâğıt ve çerçeve")]
        [Tooltip("u255: 0,045 → 0,03; uzakta üçte birine iner (piksel tanesi uzakta gürültü gibi)")]
        [Range(0f, 0.25f)] public float kagitDokusu = 0.015f;
        [Range(0f, 1f)] public float vinyet = 0.12f;

        public static bool Etkin
        {
            get
            {
                if (!Acik || I == null || I.mat == null || !Gorsel3D.Active) return false;
                if (GameBootstrap.I == null || !GameBootstrap.I.Started) return false;
                var mc = MapCamera.I;
                return mc != null && !mc.FlatMode && Camera.main != null;
            }
        }

        static readonly int TexelId = Shader.PropertyToID("_YgTexel");
        static readonly int AdimId = Shader.PropertyToID("_YgAdim");
        static readonly int GucId = Shader.PropertyToID("_YgGuc");
        static readonly int GolgeId = Shader.PropertyToID("_YgGolge");
        static readonly int ParlakId = Shader.PropertyToID("_YgParlak");
        static readonly int MurekkepId = Shader.PropertyToID("_YgMurekkep");
        static readonly int DigerId = Shader.PropertyToID("_YgDiger");
        static readonly int PaletId = Shader.PropertyToID("_YgPalet");
        static readonly int SisId = Shader.PropertyToID("_YgSis");
        static readonly int AoGucId = Shader.PropertyToID("_KuryeAoGuc");
        static readonly int YipranmaId = Shader.PropertyToID("_KuryeYipranma");

        /// <summary>u265: Pastel gölgelendiricisinin globalleri: açıkken yazılır, kapalıyken 0 (eski görünüm aynı kalsın).</summary>
        void LateUpdate()
        {
            bool acik = Acik && Gorsel3D.Active;
            Shader.SetGlobalFloat(AoGucId, acik ? pismisGolge : 0f);
            Shader.SetGlobalFloat(YipranmaId, acik ? yipranma : 0f);
        }

        /// <summary>u255: yakınlık (0 uzak, 1 yakın), fırça / mürekkep / kâğıt bunun üstünden. Karede bir kez hesaplanır.</summary>
        float yakinlik = 1f, boyaSon = 1f;

        /// <summary>u255: ölçüm için fırça geçişi tamamen kapatılabilir (Performans Ölçümü).</summary>
        public static bool FircaKapali;

        Material mat;
        Gecis gecis;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            I = null;
            acikCache = -1;
        }

        /// <summary>u249: bina ve zemin paleti şehir kurulmadan önce, ana iş parçacığında (kurulum arka planda Acik'i okuyamaz).</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void PaletiHazirla() => AtolyeKurucu.YeniPaletAyarla(Acik);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("Yeni görünüm");
            DontDestroyOnLoad(go);
            go.AddComponent<YeniGorunum>();
        }

        void Awake()
        {
            I = this;
            var sh = Shader.Find("KuryeTycoon/YeniGorunum");
            if (sh == null)
            {
                Debug.LogWarning("Kurye Tycoon: YeniGorunum gölgelendiricisi bulunamadı (Resources/Gorsel/YeniGorunum.shader); yeni görünüm kapalı.");
                enabled = false;
                return;
            }
            mat = CoreUtils.CreateEngineMaterial(sh);
            gecis = new Gecis(this);
        }

        void OnEnable() => RenderPipelineManager.beginCameraRendering += KameraBasliyor;
        void OnDisable() => RenderPipelineManager.beginCameraRendering -= KameraBasliyor;

        void OnDestroy()
        {
            if (I == this) I = null;
            if (mat != null) CoreUtils.Destroy(mat);
        }

        void KameraBasliyor(ScriptableRenderContext ctx, Camera cam)
        {
            if (cam == null || cam.cameraType != CameraType.Game || cam != Camera.main || !Etkin) return;
            var veri = cam.GetUniversalAdditionalCameraData();
            if (veri == null || veri.scriptableRenderer == null) return;
            float zoom = MapCamera.I != null ? MapCamera.I.Zoom : 1f;
            float z = Mathf.SmoothStep(0f, 1f, zoom);
            // u255: fırça yalnız yakında (uzakta bulamaç yapıyordu ve en pahalı geçiş); mürekkep, asfalt laciverti ve kâğıt tanesi
            // uzakta azalır, yerine hava perspektifi
            yakinlik = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(boyaBaslangic, boyaTam, zoom));
            boyaSon = FircaKapali ? 0f : boyaGucu * Mathf.Lerp(uzakBoyaGucu, 1f, yakinlik);
            mat.SetFloat(GucId, boyaSon);
            mat.SetVector(GolgeId, new Vector4(golgeRengi.r, golgeRengi.g, golgeRengi.b, golgeGucu));
            mat.SetVector(ParlakId, new Vector4(parlakRengi.r, parlakRengi.g, parlakRengi.b, parlakGucu));
            mat.SetVector(MurekkepId, new Vector4(murekkepRengi.r, murekkepRengi.g, murekkepRengi.b, murekkep * Mathf.Lerp(uzakMurekkep, 1f, z)));
            mat.SetVector(PaletId, new Vector4(paletUyumu, yolLacivert * Mathf.Lerp(0.25f, 1f, z), paletDoygunluk, doygunlukTavani));
            Color gok = (RenderSettings.ambientSkyColor + RenderSettings.ambientEquatorColor) * 0.5f * sisParlaklik;
            mat.SetVector(SisId, new Vector4(Mathf.Clamp01(gok.r), Mathf.Clamp01(gok.g), Mathf.Clamp01(gok.b), Mathf.Lerp(uzakSis, yakinSis, z)));
            veri.scriptableRenderer.EnqueuePass(gecis);
        }

        /// <summary>Fırça aralığı (1080p piksel): uzakta ince, yakında kalın.</summary>
        float FircaAdimi()
        {
            float z = MapCamera.I != null ? MapCamera.I.Zoom : 0.5f;
            return fircaBoyu * Mathf.Lerp(uzakCarpani, yakinCarpani, Mathf.SmoothStep(0f, 1f, z));
        }

        /// <summary>7×7 fırça yalnız yakında (u255); orta uzaklıkta 5×5 yeter, yarı maliyet.</summary>
        bool YuksekKalite => hepYuksekKalite || (GrafikKalitesi.Seviye == GrafikKalitesi.Yuksek && yakinlik > 0.6f);

        /// <summary>Ekran efektlerinden sonra: fırça (Kuwahara) → bitiriş (renk, mürekkep, kâğıt, vinyet).</summary>
        class Gecis : ScriptableRenderPass
        {
            readonly YeniGorunum yg;

            public Gecis(YeniGorunum y)
            {
                yg = y;
                renderPassEvent = RenderPassEvent.AfterRenderingPostProcessing;
            }

            public override void RecordRenderGraph(RenderGraph rg, ContextContainer frameData)
            {
                var kaynak = frameData.Get<UniversalResourceData>();
                if (kaynak.isActiveTargetBackBuffer) return;
                TextureHandle src = kaynak.activeColorTexture;
                if (!src.IsValid()) return;
                var tanim = rg.GetTextureDesc(src);
                // u255: piksel boyu kaynağın kendisinden (ölçekli çizim / üst örnekleme varken kamera tanımı farklı olabilir)
                var hedef = frameData.Get<UniversalCameraData>().cameraTargetDescriptor;
                int w = tanim.width > 0 ? tanim.width : Mathf.Max(1, hedef.width), h = tanim.height > 0 ? tanim.height : Mathf.Max(1, hedef.height);
                float olcek = h / 1080f;
                var m = yg.mat;
                m.SetVector(TexelId, new Vector4(1f / w, 1f / h, w, h));
                m.SetFloat(AdimId, Mathf.Max(0.5f, yg.FircaAdimi() * olcek));
                m.SetVector(DigerId, new Vector4(yg.doygunluk, yg.kagitDokusu * Mathf.Lerp(0.33f, 1f, yg.yakinlik), yg.vinyet, Mathf.Max(0.5f, yg.murekkepKalinligi * olcek)));

                tanim.clearBuffer = false;
                tanim.name = "Yeni görünüm";
                TextureHandle son = rg.CreateTexture(tanim);
                if (yg.boyaSon > 0.02f)
                {
                    tanim.name = "Yeni görünüm fırça";
                    TextureHandle boya = rg.CreateTexture(tanim);
                    rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(src, boya, m, yg.YuksekKalite ? 0 : 1), "Yeni görünüm: fırça");
                    rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(boya, son, m, 2), "Yeni görünüm: bitiriş");
                }
                else rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(src, son, m, 2), "Yeni görünüm: bitiriş");   // uzakta fırça yok
                kaynak.cameraColor = son;
            }
        }
    }
}
