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
        // u259: 1 → 0,65 (yakın çekim yumuşak ve soluk kalıyordu). u323: → 0,5 (yakın çekimde dallar, banklar, gölge kenarları
        // eriyip leke gibi görünüyordu: kalite turu görüntüsü harita_03_gunduz_yakin)
        [Range(0f, 1f)] public float boyaGucu = 0.5f;
        [Tooltip("Uzakta (bütün şehir) fırçanın gücü. u255: 0,3 → 0: uzakta fırça ayrıntıyı bulamaç yapıyordu; 0'da fırça geçişi hiç çizilmez")]
        [Range(0f, 1f)] public float uzakBoyaGucu = 0f;
        [Tooltip("Fırçanın başladığı ve tam güce ulaştığı yakınlık (0 uzak, 1 yakın)")]
        [Range(0f, 1f)] public float boyaBaslangic = 0.6f, boyaTam = 0.95f;   // u257: 0,3 / 0,85 → 0,6 / 0,95 (orta uzaklıkta fırça görüntüyü bulandırıyordu)
        [Tooltip("Fırça örnek aralığı, 1080p'de piksel (yakın ve uzak çarpanıyla)")]
        [Range(0.5f, 3f)] public float fircaBoyu = 1.25f;
        [Range(0.3f, 2f)] public float uzakCarpani = 0.5f;
        [Range(0.3f, 2.5f)] public float yakinCarpani = 1.1f;   // u323: 1,35 → 1,1 (fırça izi küçüldü: ayrıntı kalsın)
        [Tooltip("7×7 fırça (49 örnek). Kapalıyken hep 5×5 (25 örnek)")]
        public bool hepYuksekKalite = false;

        [Header("Mürekkep kenarı")]
        [Range(0f, 1f)] public float murekkep = 0.3f;
        [Tooltip("Uzakta mürekkebin payı (küçük binaların kenarı uzakta gürültü olur)")]
        [Range(0f, 1f)] public float uzakMurekkep = 0.3f;
        public Color murekkepRengi = new Color(0.22f, 0.18f, 0.36f);
        [Range(0.5f, 3f)] public float murekkepKalinligi = 1.1f;

        [Header("Renk")]
        // u315: 1,06 → 1,12 (harita soluk). u324: → 1 (o ayar kış sonu ışığında ve yarım kurulmuş şehirde yapılmıştı; ilkbaharda,
        // şehir tam kuruluyken ekranın ortalama doygunluğu 0,50'ye çıkıp binalar sarı-turuncu bir duvara dönüyordu)
        [Range(0.5f, 1.8f)] public float doygunluk = 1f;
        public Color golgeRengi = new Color(0.36f, 0.33f, 0.62f);
        [Range(0f, 1f)] public float golgeGucu = 0.03f;       // u315: 0,06 → 0,03 (gölgelerdeki mor tül)
        public Color parlakRengi = new Color(1f, 0.86f, 0.62f);
        [Range(0f, 1f)] public float parlakGucu = 0.06f;

        [Header("Palet")]
        [Tooltip("Renk tonlarını on renklik uyumlu palete çekme gücü (0 kapalı)")]
        [Range(0f, 1f)] public float paletUyumu = 0f;
        [Tooltip("Palete çekilen renklerin en düşük doygunluğu")]
        [Range(0f, 1f)] public float paletDoygunluk = 0.35f;
        [Tooltip("Bunun üstündeki doygunluk yumuşakça bastırılır (akşamın turuncusu)")]
        [Range(0.3f, 1f)] public float doygunlukTavani = 1f;   // u257: 0,68 → 1 (kapalı): canlı renkleri de bastırıyordu
        [Tooltip("Koyu griyi (asfalt) gece mavisine çekme. u269: yalnız yakında (uzakta yollar haritayı lacivert ağ gibi bölüyordu)")]
        [Range(0f, 1f)] public float yolLacivert = 0.25f;

        [Header("Hava perspektifi (u255)")]
        [Tooltip("Uzakta ekranın üst kısmının gök rengine solma gücü. u269: 0,05 → 0 (yerine derinliğe göre sis)")]
        [Range(0f, 1f)] public float uzakSis = 0f;
        [Range(0f, 1f)] public float yakinSis = 0f;
        [Tooltip("Gök rengi ortam ışığından alınır; bu çarpanla açılır")]
        [Range(0.5f, 2f)] public float sisParlaklik = 1.3f;

        [Header("Derinliğe göre hava perspektifi (u269)")]
        [Tooltip("Kameradan uzaklaştıkça renk soğuk, açık bir pusa döner ve doygunluğu azalır (en çok bu kadar)")]
        [Range(0f, 1f)] public float derinlikSis = 0.14f;   // u270: 0,42 → 0,28; u315: → 0,14 (uzak görünüm hâlâ buğulu ve soluktu)
        [Tooltip("Yakın çekimde derinlik sisinin payı (uzakta tam)")]
        [Range(0f, 1f)] public float yakinDerinlikPayi = 0.06f;   // u270: 0,35 → 0,15; u315: → 0,06 (yakında pus yok denecek kadar)
        [Tooltip("Sisin başladığı uzaklık: kameranın baktığı noktaya uzaklığın katı")]
        [Range(0f, 2f)] public float sisBaslangic = 1f;     // u270: 0,8 → 1 (odak noktasının önü net)
        [Tooltip("Sisin %63'e ulaştığı ek uzaklık (odak uzaklığının katı)")]
        [Range(0.2f, 4f)] public float sisUzunluk = 1.4f;
        [Tooltip("Tam siste renk ne kadar grileşir")]
        [Range(0f, 1f)] public float sisSoluklastirma = 0.12f;   // u270: 0,45 → 0,3; u315: → 0,12 (uzakta renk griye dönüyordu)
        [Tooltip("Pusun rengi (gök rengiyle yarı yarıya karışır)")]
        public Color pusRengi = new Color(0.72f, 0.80f, 0.93f);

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
        static readonly int DerinSisId = Shader.PropertyToID("_YgDerinSis");
        static readonly int DerinRenkId = Shader.PropertyToID("_YgDerinRenk");
        static readonly int DerinlikId = Shader.PropertyToID("_YgDerinlik");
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
            go.AddComponent<BulutGolgesi>();      // u269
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
            mat.SetVector(PaletId, new Vector4(paletUyumu, yolLacivert * Mathf.Lerp(0f, 1f, z), paletDoygunluk, doygunlukTavani));   // u269: uzakta 0 (0,25'ti)
            Color gok = (RenderSettings.ambientSkyColor + RenderSettings.ambientEquatorColor) * 0.5f * sisParlaklik;
            mat.SetVector(SisId, new Vector4(Mathf.Clamp01(gok.r), Mathf.Clamp01(gok.g), Mathf.Clamp01(gok.b), Mathf.Lerp(uzakSis, yakinSis, z)));
            // u269: derinliğe göre hava perspektifi. Odak: kameranın baktığı yer düzlemi noktası (yakınlaşınca sis de yaklaşır)
            var tr = cam.transform;
            float odak = tr.forward.y < -0.05f ? Mathf.Clamp(-tr.position.y / tr.forward.y, 5f, 2000f) : 80f;
            Color pus = Color.Lerp(new Color(Mathf.Clamp01(gok.r), Mathf.Clamp01(gok.g), Mathf.Clamp01(gok.b)), pusRengi, 0.5f);
            float gece = 1f - Mathf.Clamp01(RenderSettings.sun != null ? RenderSettings.sun.intensity : 1f);
            pus = Color.Lerp(pus, pus * 0.45f, gece);   // gece pus koyulaşır (geceyi beyaza boyamasın)
            float sisGucu = derinlikSis * Mathf.Lerp(1f, yakinDerinlikPayi, z);
            mat.SetVector(DerinSisId, new Vector4(odak * sisBaslangic, 1f / Mathf.Max(1f, odak * sisUzunluk), sisGucu, sisSoluklastirma));
            mat.SetVector(DerinRenkId, new Vector4(pus.r, pus.g, pus.b, 1f));
            veri.scriptableRenderer.EnqueuePass(gecis);
        }

        /// <summary>Fırça aralığı (1080p piksel): uzakta ince, yakında kalın.</summary>
        float FircaAdimi()
        {
            float z = MapCamera.I != null ? MapCamera.I.Zoom : 0.5f;
            return fircaBoyu * Mathf.Lerp(uzakCarpani, yakinCarpani, Mathf.SmoothStep(0f, 1f, z));
        }

        /// <summary>
        /// u323: 7×7 fırça yalnız elle açılırsa (hepYuksekKalite). Eskiden yakın çekimde hep 7×7'ydi: yeni görünümde kalite hep
        /// Yüksek sayıldığından (GrafikKalitesi.UstKalite) her Mac'te piksel başına 49 örnek, üstelik ekranın tam çözünürlüğünde
        /// (M2 denetimi, 20.12: en pahalı ekran geçişi). 5×5 yarı maliyet ve iz küçük olduğundan görüntü daha net.
        /// </summary>
        bool YuksekKalite => hepYuksekKalite;

        /// <summary>Ekran efektlerinden sonra: fırça (Kuwahara) → bitiriş (renk, mürekkep, kâğıt, vinyet).</summary>
        class Gecis : ScriptableRenderPass
        {
            readonly YeniGorunum yg;

            public Gecis(YeniGorunum y)
            {
                yg = y;
                renderPassEvent = RenderPassEvent.AfterRenderingPostProcessing;
                ConfigureInput(ScriptableRenderPassInput.Depth);      // u269: derinlik sisi kamera derinlik dokusunu okur
            }

            class BitirVeri
            {
                public TextureHandle kaynak, derinlik;
                public Material mat;
            }

            /// <summary>u269: bitiriş kendi geçişinde: kamera derinlik dokusunu okuyabilsin (AddBlitPass ek doku bildiremiyor).</summary>
            static void Bitir(RenderGraph rg, TextureHandle girdi, TextureHandle cikti, TextureHandle derinlik, Material m)
            {
                using (var b = rg.AddRasterRenderPass<BitirVeri>("Yeni görünüm: bitiriş", out var v))
                {
                    v.kaynak = girdi;
                    v.derinlik = derinlik;
                    v.mat = m;
                    b.UseTexture(girdi, AccessFlags.Read);
                    if (derinlik.IsValid()) b.UseTexture(derinlik, AccessFlags.Read);
                    b.SetRenderAttachment(cikti, 0, AccessFlags.Write);
                    b.SetRenderFunc((BitirVeri d, RasterGraphContext ctx) =>
                    {
                        if (d.derinlik.IsValid())
                        {
                            RTHandle dr = d.derinlik;
                            Texture dt = dr.rt != null ? (Texture)dr.rt : dr.externalTexture;
                            if (dt != null) d.mat.SetTexture(DerinlikId, dt);
                        }
                        Blitter.BlitTexture(ctx.cmd, d.kaynak, new Vector4(1f, 1f, 0f, 0f), d.mat, 2);
                    });
                }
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

                // u269: derinlik dokusu yoksa derinlik sisi kapalı (siyah doku okunup her şey sise gömülmesin)
                TextureHandle derinlik = kaynak.cameraDepthTexture;
                if (!derinlik.IsValid()) m.SetVector(DerinSisId, new Vector4(0f, 1f, 0f, 0f));

                tanim.clearBuffer = false;
                tanim.name = "Yeni görünüm";
                TextureHandle son = rg.CreateTexture(tanim);
                if (yg.boyaSon > 0.02f)
                {
                    tanim.name = "Yeni görünüm fırça";
                    TextureHandle boya = rg.CreateTexture(tanim);
                    rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(src, boya, m, yg.YuksekKalite ? 0 : 1), "Yeni görünüm: fırça");
                    Bitir(rg, boya, son, derinlik, m);
                }
                else Bitir(rg, src, son, derinlik, m);   // uzakta fırça yok
                kaynak.cameraColor = son;
            }
        }
    }
}
