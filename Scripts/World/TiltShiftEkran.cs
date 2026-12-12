using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.RenderGraphModule.Util;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// u240 (deneme): ekran tabanlı tilt-shift. Bulanıklık derinliğe göre değil, ekrandaki yüksekliğe göre artar: ortadaki yatay
    /// bant net, üst ve alt kenar güçlü bulanık (minyatür maket fotoğrafı). Eski tilt-shift alan derinliği kullanıyordu: hızlı
    /// Gaussian yalnız uzak tarafı hafifçe bulanıklaştırır, iki kenarlı Bokeh M2 Air'de kare hızını yarıya indirmişti (24 → 12 FPS).
    /// Bu geçiş derinlik okumaz, net bantta tek örnek alır; iki kenarlı ve güçlü olduğu hâlde ucuz.
    ///  • Ayarlar > Harita > "Ekran tabanlı tilt-shift (deneme)". Açıkken ve tilt-shift seçimi açıkken (TiltShiftModu > 0) eski alan
    ///    derinliği kapanır (Diorama.TiltShift). Düz haritada ve ana menüde çizilmez.
    ///  • Güç ve bant DioramaAyari'nda (ekranTilt*), oyun açıkken Inspector'dan ayarlanır.
    ///  • Renderer'a özellik eklemez (asset değişmez): her karede ana kameranın renderer'ına geçiş eklenir (beginCameraRendering).
    /// </summary>
    public class TiltShiftEkran : MonoBehaviour
    {
        public static TiltShiftEkran I { get; private set; }

        const string Anahtar = "KuryeTycoon.TiltShiftEkran";
        static int acikCache = -1;

        /// <summary>Ayar: ekran tabanlı tilt-shift (varsayılan açık; kapalıyken eski alan derinliği tilt-shift'i).</summary>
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

        /// <summary>Bu karede çiziliyor mu? (Diorama buna bakıp alan derinliği tilt-shift'ini kapatır.)</summary>
        public static bool Etkin
        {
            get
            {
                if (!Acik || I == null || I.mat == null || !Gorsel3D.Active) return false;
                if (GrafikKalitesi.TiltShiftModu == 0) return false;
                var mc = MapCamera.I;
                if (mc == null || mc.FlatMode) return false;
                var cam = Camera.main;
                return cam != null && !cam.orthographic && DioramaAyari.Gecerli.ekranTiltPiksel > 0.01f;
            }
        }

        static readonly int TexelId = Shader.PropertyToID("_TsTexel");
        static readonly int BantId = Shader.PropertyToID("_TsBant");
        static readonly int PikselId = Shader.PropertyToID("_TsPiksel");

        Material mat;
        Gecis gecis;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            I = null;
            acikCache = -1;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("Tilt-shift (ekran)");
            DontDestroyOnLoad(go);
            go.AddComponent<TiltShiftEkran>();
        }

        void Awake()
        {
            I = this;
            var sh = Shader.Find("KuryeTycoon/TiltShiftEkran");
            if (sh == null)
            {
                Debug.LogWarning("Kurye Tycoon: TiltShiftEkran gölgelendiricisi bulunamadı (Resources/Gorsel/TiltShiftEkran.shader); ekran tilt-shift'i kapalı.");
                enabled = false;
                return;
            }
            mat = CoreUtils.CreateEngineMaterial(sh);
            gecis = new Gecis(mat);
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
            var a = DioramaAyari.Gecerli;
            mat.SetVector(BantId, new Vector4(a.ekranTiltMerkez, a.ekranTiltNet, a.ekranTiltGecis, a.ekranTiltAlt));
            veri.scriptableRenderer.EnqueuePass(gecis);
        }

        /// <summary>Ekran efektlerinden sonra kameranın rengini iki geçişte (yatay, dikey) bulanıklaştırır.</summary>
        class Gecis : ScriptableRenderPass
        {
            readonly Material mat;

            public Gecis(Material m)
            {
                mat = m;
                renderPassEvent = RenderPassEvent.AfterRenderingPostProcessing;
            }

            public override void RecordRenderGraph(RenderGraph rg, ContextContainer frameData)
            {
                var kaynak = frameData.Get<UniversalResourceData>();
                if (kaynak.isActiveTargetBackBuffer) return;     // ara doku yok (ekran efektleri kapalı): çizme
                TextureHandle src = kaynak.activeColorTexture;
                if (!src.IsValid()) return;
                // Boyut kameranın hedefinden (çözünürlük ölçeği dahil); yarıçap 1080p'deki pikselden bu yüksekliğe ölçeklenir
                var hedef = frameData.Get<UniversalCameraData>().cameraTargetDescriptor;
                int w = Mathf.Max(1, hedef.width), h = Mathf.Max(1, hedef.height);
                var tanim = rg.GetTextureDesc(src);
                tanim.name = "Tilt-shift yatay";
                tanim.clearBuffer = false;
                TextureHandle ara = rg.CreateTexture(tanim);
                tanim.name = "Tilt-shift dikey";
                TextureHandle son = rg.CreateTexture(tanim);
                mat.SetVector(TexelId, new Vector4(1f / w, 1f / h, w, h));
                mat.SetFloat(PikselId, DioramaAyari.Gecerli.ekranTiltPiksel * h / 1080f);
                rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(src, ara, mat, 0), "Tilt-shift yatay");
                rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(ara, son, mat, 1), "Tilt-shift dikey");
                kaynak.cameraColor = son;
            }
        }
    }
}
