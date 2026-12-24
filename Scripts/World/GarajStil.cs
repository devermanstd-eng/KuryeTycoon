using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.RenderGraphModule.Util;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// Yeni şehir B1 (YENI_SEHIR.md): şehir ve üstündeki her şey menü sahnelerinin toon diliyle (Resources/Gorsel/GarajToon.shader)
    /// çizilir.
    ///  • Dönüştürme YERİNDE yapılır: malzemenin shader'ı GarajToon olur, malzeme nesnesi aynı kalır. Gece ışıkları, ıslaklık, kar,
    ///    kilitli semt tonu gibi malzemeye renk / ışıma yazan kodlar değişmeden çalışır (GarajToon URP/Lit ile aynı özellik adlarını
    ///    kullanır: _BaseColor, _BaseMap, _EmissionColor, _Cull, _Salinim).
    ///  • Dönüşen shader'lar: KuryeTycoon/Pastel, KuryeTycoon/AnimeToon, URP Lit / Simple Lit (opak ve kırpmasız olanlar).
    ///    Konturlar (PastelCizgi, CizgiSalinim, MurekkepCizgi) kaldırılır: menü sahnelerinde kontur yok.
    ///    Ağaç yaprakları, çimen ve su (BoyaliYaprak, Cim, CimKart, Su) şimdilik DOKUNULMAZ: biçimleri shader'da (kırpma, rüzgâr,
    ///    dalga) üretiliyor; B2'de doğa örneğinin modelleriyle yeniden yapılacaklar.
    ///  • Kademe sınırları Blender'daki gibi her karenin ışık dağılımından bulunur (garaj toon_yuzde 20 / 42 / 66): birkaç saniyede bir
    ///    küçük (320 × 180) bir ölçüm çizimi (bütün GarajToon'lar ışık ölçüsünü gri yazar), yüzdelikler, yumuşak geçişle global
    ///    _GT_Esik. Gece / gündüz ve yakın / uzak kamera kendiliğinden ayarlanır.
    ///  • Fırça filtresi (ana menüdeki FircaFiltre'nin tam ekran kopyası, Resources/Gorsel/FircaEkran.shader) şehir kamerasının
    ///    görüntüsüne, ana menünün toon değerleriyle (şiddet ve açık / kapalı: FircaFiltre ayarı) uygulanır. Maket bulanıklığı
    ///    (tilt-shift) bu stilde kapalı (Diorama.TiltShift): menü sahnelerinde yok.
    ///  • Yeni doğan nesneler (kuryeler, araçlar, dükkânlar) için tarama 1,5 sn'de bir; işlenmiş malzemeler atlanır. Şehrin on binlerce
    ///    parçası bu sürenin karelerine bölünür (SehirTara): hepsini tek karede dizi olarak toplamak hem takılma hem ~0,5 MB çöptü.
    ///  • Açık / kapalı: PlayerPrefs "KuryeTycoon.GarajStil" (ayar, kayıt değil; varsayılan açık). Kapanınca bir sonraki açılışta eski
    ///    görünüm (dönüşen malzemeler oturum boyunca GarajToon kalır).
    ///  • u364 (C4-3): yeni şehirde gece kararması (global _GT_Gece = DayNight.Night01; eski şehirde 0) ve oyun başında bir kez tanı
    ///    satırı (Console: "GarajStil tanı"): stil, fırça geçişi, gerçekçi palet, son eşikler, Atölye renderer'larının shader / renk dağılımı.
    /// Unity'de derlenmeden yazıldı (u330, u364).
    /// </summary>
    public class GarajStil : MonoBehaviour
    {
        public const string Anahtar = "KuryeTycoon.GarajStil";
        public static bool Etkin
        {
            get => PlayerPrefs.GetInt(Anahtar, 1) == 1;
            set { PlayerPrefs.SetInt(Anahtar, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        static readonly HashSet<string> Donusen = new HashSet<string>
        {
            "KuryeTycoon/Pastel", "KuryeTycoon/AnimeToon", "Universal Render Pipeline/Lit", "Universal Render Pipeline/Simple Lit"
        };
        static readonly HashSet<string> Kontur = new HashSet<string>
        {
            "KuryeTycoon/PastelCizgi", "KuryeTycoon/CizgiSalinim", "KuryeTycoon/MurekkepCizgi"
        };

        static readonly int GtEsik = Shader.PropertyToID("_GT_Esik");
        static readonly int GtIsikGoster = Shader.PropertyToID("_GT_IsikGoster");
        static readonly int GtGece = Shader.PropertyToID("_GT_Gece");

        static GarajStil ben;
        Shader garaj;
        readonly HashSet<Material> islenmis = new HashSet<Material>();   // dönüşen ya da dokunulmayan malzemeler
        float taramaSayac, olcumSayac;
        Camera olcumKam;
        RenderTexture olcumRt;
        bool olcumBekliyor;
        Vector3 esik = new Vector3(0.04f, 0.056f, 0.084f);
        bool esikVar;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Kur()
        {
            if (!Etkin || ben != null) return;
            var go = new GameObject("GarajStil");
            DontDestroyOnLoad(go);
            ben = go.AddComponent<GarajStil>();
        }

        // ---- fırça filtresi (tam ekran)
        // UiAnaMenuFirca.cs > FircaFiltre: toon değerleri (şiddet 0 hafif, 1 orta, 2 güçlü)
        static readonly float[] FircaGuc = { 0.5f, 0.8f, 1.1f };
        static readonly float[] FircaGren = { 0.015f, 0.025f, 0.035f };
        static readonly float[] FircaGece = { 0.08f, 0.12f, 0.16f };
        Material fircaMat;
        FircaGecisi firca;

        sealed class FircaGecisi : ScriptableRenderPass
        {
            readonly Material mat;
            public FircaGecisi(Material m)
            {
                mat = m;
                renderPassEvent = RenderPassEvent.AfterRenderingPostProcessing;
                requiresIntermediateTexture = true;
            }

            public static int Kaydedilen, ArkaTampon;   // u364 tanı: kaydedilen geçiş / arka tampon yüzünden atlanan
            public override void RecordRenderGraph(RenderGraph rg, ContextContainer frameData)
            {
                var res = frameData.Get<UniversalResourceData>();
                if (res.isActiveTargetBackBuffer) { ArkaTampon++; return; }
                Kaydedilen++;
                var kaynak = res.activeColorTexture;
                var tanim = rg.GetTextureDesc(kaynak);
                tanim.name = "GarajStil_Firca";
                tanim.clearBuffer = false;
                var hedef = rg.CreateTexture(tanim);
                rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(kaynak, hedef, mat, 0), "GarajStil fırça");
                res.cameraColor = hedef;
            }
        }

        // u401: hedef şehirde ince kontur (Resources/Gorsel/HedefCizgi.shader): derinlikten, son işlemden ve fırçadan önce
        Material cizgiMat;
        CizgiGecisi cizgi;

        sealed class CizgiGecisi : ScriptableRenderPass
        {
            readonly Material mat;
            public CizgiGecisi(Material m)
            {
                mat = m;
                renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing;
                requiresIntermediateTexture = true;
                ConfigureInput(ScriptableRenderPassInput.Depth);
            }

            public override void RecordRenderGraph(RenderGraph rg, ContextContainer frameData)
            {
                var res = frameData.Get<UniversalResourceData>();
                if (res.isActiveTargetBackBuffer) return;
                var kaynak = res.activeColorTexture;
                var tanim = rg.GetTextureDesc(kaynak);
                tanim.name = "HedefSehir_Cizgi";
                tanim.clearBuffer = false;
                tanim.msaaSamples = MSAASamples.None;
                var hedef = rg.CreateTexture(tanim);
                rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(kaynak, hedef, mat, 0), "Hedef şehir çizgi");
                res.cameraColor = hedef;
            }
        }

        void CizgiEkle(Camera cam)
        {
            if (!HedefSehir.Acik) return;
            if (cizgi == null)
            {
                if (cizgiDenendi) return;
                cizgiDenendi = true;
                var sh = Shader.Find("KuryeTycoon/HedefCizgi");
                if (sh == null || !sh.isSupported) { Debug.LogWarning("GarajStil: KuryeTycoon/HedefCizgi bulunamadı; hedef şehirde kontur yok."); return; }
                cizgiMat = new Material(sh) { hideFlags = HideFlags.HideAndDontSave };
                cizgi = new CizgiGecisi(cizgiMat);
            }
            var veri = cam.GetUniversalAdditionalCameraData();
            if (veri?.scriptableRenderer != null) veri.scriptableRenderer.EnqueuePass(cizgi);
        }
        bool cizgiDenendi;

        static readonly int FircaId = Shader.PropertyToID("_Firca");

        /// <summary>Yalnız ölçüm (Editor/HizOlcum.cs): geçişi geçici olarak atlar, GPU süresindeki farkı görmek için. Kayda girmez.</summary>
        public static bool OlcumCizgisiz, OlcumFircasiz;

        void KameraBasliyor(ScriptableRenderContext ctx, Camera cam)
        {
            // u364: ölçü yazımı ölçüm kamerasının kendi çiziminde açılır (istek ertelenip başka kamerayla karışmasın)
            if (cam != null && cam == olcumKam) { Shader.SetGlobalFloat(GtIsikGoster, 1f); return; }
            if (cam == null || cam.cameraType != CameraType.Game) return;
            if (cam.GetComponent<MapCamera>() == null && cam != Camera.main) return;
            HedefHava.KameraYaz(cam);
            if (!OlcumCizgisiz) CizgiEkle(cam);   // u401
            int s = FircaFiltre.Siddet;
            bool fircaVar = FircaFiltre.Acik && !OlcumFircasiz;
            // hedef şehirde fırça kontur geçişinin içinde: bir tam ekran geçiş eksik (HedefCizgi.shader > _Firca)
            bool birlikte = HedefSehir.Acik && cizgi != null && !OlcumCizgisiz;
            if (birlikte) cizgiMat.SetVector(FircaId, fircaVar ? new Vector4(FircaGuc[s], FircaGren[s], FircaGece[s], FircaFiltre.SabitTohum) : Vector4.zero);
            if (firca == null || !fircaVar || birlikte) return;
            fircaMat.SetFloat("_Guc", FircaGuc[s]);
            fircaMat.SetFloat("_Gren", FircaGren[s]);
            fircaMat.SetFloat("_GeceTon", FircaGece[s]);
            fircaMat.SetFloat("_Tohum", FircaFiltre.SabitTohum);
            var veri = cam.GetUniversalAdditionalCameraData();
            if (veri?.scriptableRenderer != null) { veri.scriptableRenderer.EnqueuePass(firca); fircaKuyruk++; }
        }

        void KameraBitti(ScriptableRenderContext ctx, Camera cam)
        {
            if (cam != null && cam == olcumKam) Shader.SetGlobalFloat(GtIsikGoster, 0f);
        }

        void OnEnable() { RenderPipelineManager.beginCameraRendering += KameraBasliyor; RenderPipelineManager.endCameraRendering += KameraBitti; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= KameraBasliyor; RenderPipelineManager.endCameraRendering -= KameraBitti; }

        void Awake()
        {
            garaj = Shader.Find("KuryeTycoon/GarajToon");
            if (garaj == null) { Debug.LogWarning("GarajStil: KuryeTycoon/GarajToon bulunamadı; stil kapalı."); enabled = false; return; }
            var fsh = Shader.Find("KuryeTycoon/FircaEkran");
            if (fsh != null && fsh.isSupported)
            {
                fircaMat = new Material(fsh) { hideFlags = HideFlags.HideAndDontSave };
                firca = new FircaGecisi(fircaMat);
            }
            else Debug.LogWarning("GarajStil: KuryeTycoon/FircaEkran bulunamadı; fırça filtresi yok.");
            Shader.SetGlobalVector(GtEsik, new Vector4(esik.x, esik.y, esik.z, 1f));
            Shader.SetGlobalFloat(GtIsikGoster, 0f);
        }

        void OnDestroy()
        {
            Shader.SetGlobalVector(GtEsik, Vector4.zero);
            Shader.SetGlobalFloat(GtIsikGoster, 0f);
            Shader.SetGlobalFloat(GtGece, 0f);
            if (olcumRt != null) olcumRt.Release();
            if (olcumKam != null) Destroy(olcumKam.gameObject);
        }

        void Update()
        {
            taramaSayac -= Time.unscaledDeltaTime;
            if (taramaSayac <= 0f) { taramaSayac = TamBos ? 0.25f : TaramaSuresi; Tara(); }
            SehirTara();
            olcumSayac -= Time.unscaledDeltaTime;
            if (olcumSayac <= 0f && !olcumBekliyor) { olcumSayac = HedefSehir.Acik ? 12f : 3f; Olc(); }      // ölçüm bütün şehri bir kez daha çizer; hedef şehirde eşikleri yalnız insanlar okur
            // u364: yeni şehirde gece kararması (eski şehirde 0: eskisiyle aynı)
            Shader.SetGlobalFloat(GtGece, YeniSehir.Acik && DayNight.Enabled ? DayNight.Night01 : 0f);
            TaniBak();
        }

        // ---- u364 tanı: şehir kurulduktan ~15 sn sonra bir kez
        int fircaKuyruk, olcumSayisi, sonPiksel = -1;
        float sehirSure = -1f;
        bool taniYazildi;

        void TaniBak()
        {
            if (taniYazildi) return;
            if (CityMap.I == null || City3D.I == null) { sehirSure = -1f; return; }
            if (sehirSure < 0f) sehirSure = Time.unscaledTime;
            // u364: yükleme sırasında ölçüm anlamsız (tanı yükleme perdesindeyken yazılmıştı): ilk geçerli ölçüm ya da 45 sn
            if (!(esikVar && Time.unscaledTime - sehirSure > 15f) && Time.unscaledTime - sehirSure < 45f) return;
            taniYazildi = true;
            var sb = new System.Text.StringBuilder("GarajStil tanı · ");
            sb.Append("stil etkin ").Append(Etkin).Append(", bileşen açık ").Append(enabled);
            sb.Append(" · yeni şehir ").Append(YeniSehir.Acik).Append(" (ayar ").Append(YeniSehir.AyarAcik).Append(')');
            sb.Append(" · FircaEkran ").Append(fircaMat != null ? "bulundu" : "YOK").Append(", FircaFiltre.Acik ").Append(FircaFiltre.Acik)
              .Append(", kuyruğa eklenen ").Append(fircaKuyruk).Append(", kaydedilen ").Append(FircaGecisi.Kaydedilen)
              .Append(", arka tampon yüzünden atlanan ").Append(FircaGecisi.ArkaTampon);
            sb.Append(" · GercekciMalzeme.Acik ").Append(GercekciMalzeme.Acik).Append(", Yeni ").Append(GercekciMalzeme.Yeni);
            sb.Append(" · ölçüm ").Append(olcumSayisi).Append(" kez (").Append(olcumYolu).Append("), son piksel ").Append(sonPiksel)
              .Append(" (siyah ").Append(sonSiyah).Append(", renkli ").Append(sonRenkli).Append("), neden: ").Append(olcumNeden)
              .Append(esikVar ? "" : " (eşik HİÇ ölçülmedi)").Append(yedekte ? " [YEDEK eşik: ortam ışığından]" : "").Append(", _GT_Esik ").Append(Shader.GetGlobalVector(GtEsik).ToString("F4"))
              .Append(", gece ").Append(Shader.GetGlobalFloat(GtGece).ToString("F2"));
            // Atölye binalarının renderer'ları (malzeme adı Pastel_*): shader dağılımı, farklı _BaseColor, örgülü, köşe renkli
            var shaderSay = new Dictionary<string, int>();
            var renkler = new HashSet<Color>();
            var adlar = new HashSet<string>();
            int rSay = 0, orgulu = 0, kose = 0, tugla = 0;
            var gorulen = new HashSet<Material>();
            foreach (var r in FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                var ms = r.sharedMaterials;
                bool atolye = false;
                foreach (var m in ms) if (m != null && m.name.StartsWith("Pastel_")) { atolye = true; break; }
                if (!atolye) continue;
                rSay++;
                foreach (var m in ms)
                {
                    if (m == null) continue;
                    string sh = m.shader != null ? m.shader.name : "(yok)";
                    shaderSay.TryGetValue(sh, out int n);
                    shaderSay[sh] = n + 1;
                    if (!gorulen.Add(m)) continue;
                    adlar.Add(m.name);
                    if (m.HasProperty("_BaseColor")) renkler.Add(m.GetColor("_BaseColor"));
                    if (m.HasProperty("_Orgu") && m.GetFloat("_Orgu") > 0.5f) orgulu++;
                    if (m.name.Contains("_Kose_")) kose++;
                    if (m.name.StartsWith("Pastel_Tugla_Kose")) tugla++;
                }
            }
            sb.Append(" · Atölye renderer ").Append(rSay).Append(", malzeme ").Append(gorulen.Count).Append(" (farklı ad ").Append(adlar.Count)
              .Append("), farklı _BaseColor ").Append(renkler.Count).Append(", örgülü ").Append(orgulu).Append(", köşe renkli ").Append(kose)
              .Append(", tuğla grubu ").Append(tugla).Append(" · shader:");
            foreach (var kv in shaderSay) sb.Append(' ').Append(kv.Key).Append('=').Append(kv.Value);
            Debug.Log(sb.ToString());
        }

        // ---- u336 deneme (Erman): "tamamen boş": şehirdeki her şey (yollar, nehir, kır, kuryeler, araçlar) gizlenir; yalnız düz,
        // nötr toprak bir zemin kalır. Oyunun mantığı çalışmaya devam eder (yalnız görüntü). PlayerPrefs "KuryeTycoon.TamBos".
        public static bool TamBos => PlayerPrefs.GetInt("KuryeTycoon.TamBos", 0) == 1;
        GameObject bosZemin;

        void BosZeminKur()
        {
            if (bosZemin != null || CityMap.I == null) return;
            bosZemin = GameObject.CreatePrimitive(PrimitiveType.Quad);
            bosZemin.name = "GarajStil_BosZemin";
            Destroy(bosZemin.GetComponent<Collider>());
            float w = CityMap.Width, h = CityMap.Height;
            // harita XY düzleminde, yukarı −Z; quad'ın ön yüzü −Z'ye bakar (kamera yukarıda)
            bosZemin.transform.position = new Vector3(w * 0.5f, h * 0.5f, 0.01f);
            bosZemin.transform.localScale = new Vector3(w + 600f, h + 600f, 1f);
            var m = new Material(garaj) { name = "GarajStil_BosZemin" };
            m.SetColor("_BaseColor", City3D.YesilsizToprak);
            bosZemin.GetComponent<Renderer>().sharedMaterial = m;
        }

        // ---- dönüştürme
        const float TaramaSuresi = 1.5f;
        readonly List<GameObject> kokler = new List<GameObject>();
        readonly List<Renderer> taramaR = new List<Renderer>();
        readonly List<Material> yeniMs = new List<Material>();
        Transform sehirTaranan;
        int sehirSira;
        float sehirPay;

        void Tara()
        {
            if (TamBos && CityMap.I != null)
            {
                var rs = FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
                BosZeminKur();
                foreach (var r in rs)
                    if (r.enabled && r.gameObject != bosZemin) r.enabled = false;
                return;
            }
            // sahnelerin kökleri (bu nesnenin sahnesi: DontDestroyOnLoad); 3D şehrin kökü atlanır, onu SehirTara gezer
            var sehir = City3D.I != null ? City3D.I.Root : null;
            KokleriTara(gameObject.scene, sehir);
            for (int i = 0; i < UnityEngine.SceneManagement.SceneManager.sceneCount; i++)
            {
                var sahne = UnityEngine.SceneManagement.SceneManager.GetSceneAt(i);
                if (sahne != gameObject.scene) KokleriTara(sahne, sehir);
            }
        }

        void KokleriTara(UnityEngine.SceneManagement.Scene sahne, Transform sehir)
        {
            if (!sahne.isLoaded) return;
            sahne.GetRootGameObjects(kokler);
            foreach (var go in kokler) if (go != null) DalTara(go.transform, sehir);
        }

        void DalTara(Transform t, Transform sehir)
        {
            if (t == sehir || !t.gameObject.activeInHierarchy) return;
            if (sehir == null || !sehir.IsChildOf(t)) { t.GetComponentsInChildren(false, taramaR); Isle(); return; }
            t.GetComponents(taramaR);
            Isle();
            for (int i = 0; i < t.childCount; i++) DalTara(t.GetChild(i), sehir);
        }

        /// <summary>3D şehrin çocukları: her karede bir dilim, bütünü TaramaSuresi'nde bir kez.</summary>
        void SehirTara()
        {
            var sehir = City3D.I != null ? City3D.I.Root : null;
            if (sehir != sehirTaranan) { sehirTaranan = sehir; sehirSira = 0; sehirPay = 0f; }
            if (sehir == null || TamBos || !sehir.gameObject.activeInHierarchy) return;
            int say = sehir.childCount;
            if (say == 0) return;
            sehirPay = Mathf.Min(say, sehirPay + say * Time.unscaledDeltaTime / TaramaSuresi);
            for (; sehirPay >= 1f; sehirPay -= 1f)
            {
                if (sehirSira >= say) sehirSira = 0;
                var c = sehir.GetChild(sehirSira++);
                if (c.childCount == 0 && !c.TryGetComponent<Renderer>(out _)) continue;      // nesnesi kurulmamış bina (boş tutucu)
                if (!c.gameObject.activeSelf) continue;
                c.GetComponentsInChildren(false, taramaR);
                Isle();
            }
        }

        /// <summary>taramaR'deki parçaların yeni malzemelerini çevirir, konturları çıkarır.</summary>
        void Isle()
        {
            foreach (var r in taramaR)
            {
                if (r == null) continue;
                if (r is ParticleSystemRenderer || r is TrailRenderer || r is LineRenderer) continue;
                // on binlerce parça 1,5 sn'de bir taranır: dizi ve gölgelendirici adı her seferinde yeniden ayrılmasın
                r.GetSharedMaterials(taramaMs);
                bool konturVar = false;
                for (int i = 0; i < taramaMs.Count; i++)
                {
                    var m = taramaMs[i];
                    if (m == null || islenmis.Contains(m)) continue;
                    if (KonturMu(m)) { konturVar = true; continue; }
                    islenmis.Add(m);
                    Donustur(m);
                }
                if (!konturVar) continue;
                // kontur yuvalarını çıkar; yalnız konturdan oluşan renderer kapanır
                yeniMs.Clear();
                foreach (var m in taramaMs) if (m == null || !KonturMu(m)) yeniMs.Add(m);
                if (yeniMs.Count == 0) r.enabled = false;
                else r.SetSharedMaterials(yeniMs);
            }
            taramaR.Clear();
        }

        readonly List<Material> taramaMs = new List<Material>(16);
        readonly HashSet<Material> konturMs = new HashSet<Material>();

        bool KonturMu(Material m)
        {
            if (konturMs.Contains(m)) return true;
            if (m.shader == null || !Kontur.Contains(m.shader.name)) return false;
            konturMs.Add(m);
            return true;
        }

        void Donustur(Material m)
        {
            if (m.shader == null || !Donusen.Contains(m.shader.name)) return;
            if (m.shader.name.StartsWith("Universal Render Pipeline/"))
            {
                // saydam ya da kırpmalı (yaprak kartı, cam, tabela) URP malzemeleri: GarajToon'da kırpma / saydamlık yok
                if (m.HasProperty("_Surface") && m.GetFloat("_Surface") > 0.5f) return;
                if (m.HasProperty("_AlphaClip") && m.GetFloat("_AlphaClip") > 0.5f) return;
            }
            var renk = m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : (m.HasProperty("_Color") ? m.GetColor("_Color") : Color.white);
            var doku = m.HasProperty("_BaseMap") ? m.GetTexture("_BaseMap") : (m.HasProperty("_MainTex") ? m.GetTexture("_MainTex") : null);
            var isima = m.HasProperty("_EmissionColor") ? m.GetColor("_EmissionColor") : Color.black;
            bool isimaAcik = m.IsKeywordEnabled("_EMISSION") || m.globalIlluminationFlags == MaterialGlobalIlluminationFlags.RealtimeEmissive
                             || isima.maxColorComponent > 0.001f;
            int kuyruk = m.renderQueue;
            m.shader = garaj;
            m.SetColor("_BaseColor", renk);
            if (doku != null) m.SetTexture("_BaseMap", doku);
            m.SetColor("_EmissionColor", isimaAcik ? isima : Color.black);
            m.renderQueue = kuyruk <= 2500 ? -1 : kuyruk;
            DogaMalzemesi(m);
        }

        // u333: gerçekçi ağaç kitinin (Agac_gercek_*, Blender kurulum_form.py > agac_kiti) malzemeleri Dg_*: yaprak ve iğne kartları
        // iki yüzlü, renkler Blender'daki yapısal desenle (_dg_desenle ile aynı üç ton; ölçek şehirde 1 birim = 10 m)
        static readonly Dictionary<string, string[]> DogaDesen = new Dictionary<string, string[]>
        {
            { "Dg_yaprak", new[] { "#5B7444", "#68824C", "#4C6339" } }, { "Dg_mese", new[] { "#55703F", "#617C46", "#475F35" } },
            { "Dg_yaprak2", new[] { "#6F8A4E", "#7B9656", "#627C45" } }, { "Dg_yaprak_koyu", new[] { "#465D37", "#506840", "#3D5230" } },
            { "Dg_yaprak_acik", new[] { "#849D5C", "#91A865", "#778F52" } }, { "Dg_kavak", new[] { "#7F9752", "#8BA25B", "#728949" } },
            { "Dg_sogut", new[] { "#8A9E5E", "#96A967", "#7D9154" } }, { "Dg_sogut_koyu", new[] { "#6C8249", "#778C51", "#617541" } },
            { "Dg_kozalak", new[] { "#3E5A47", "#47634F", "#35503E" } }, { "Dg_kozalak_acik", new[] { "#4D6A52", "#57745B", "#445F49" } },
            { "Dg_govde", new[] { "#5C4C3E", "#4F4135", "#6A5949" } }, { "Dg_hus", new[] { "#E0DCD2", "#D2CEC4", "#3E3A36" } },
        };

        static void DogaMalzemesi(Material m)
        {
            string ad = m.name;
            int bosluk = ad.IndexOf(' ');
            if (bosluk > 0) ad = ad.Substring(0, bosluk);                       // "(Instance)" eki
            if (!ad.StartsWith("Dg_")) return;
            if (ad != "Dg_govde" && ad != "Dg_hus") m.SetFloat("_Cull", 0f);
            if (!DogaDesen.TryGetValue(ad, out var r)) return;
            Color Hex(string h) => ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.magenta;
            m.SetColor("_BaseColor", Hex(r[0]));
            m.SetFloat("_Desen", 1f);
            m.SetColor("_DesenB", Hex(r[1]));
            m.SetColor("_DesenC", Hex(r[2]));
            m.SetFloat("_DesenOlcek", 13f);
            m.SetFloat("_DesenEsik", 0.5f);
            m.SetFloat("_DesenKes", 0.03f);
        }

        // ---- u364: ölçüm yoksa yedek eşikler: shader'ın ışık ölçüsü (l = güneş N·L × 0.78 + ortam × 0.6) sahnenin ortam ışığından
        // tahmin edilir. Gölgedeki yüzey ~ortam; güneşteki ~ortam + 0.78 × N·L. Yüzdelik payları kabaca: koyu | ara ortamın %55'i,
        // ara | orta ortamın %95'i, orta | aydınlık ortam + güneşin %35'i.
        string olcumYolu = "-", olcumNeden = "henüz ölçülmedi";
        int basarisiz, sonSiyah, sonRenkli;
        bool yedekte;
        static readonly Vector3[] OrtamYon = { Vector3.up, Vector3.forward, Vector3.right, Vector3.back, Vector3.left };
        readonly Color[] ortamRenk = new Color[5];

        void YedekEsik()
        {
            RenderSettings.ambientProbe.Evaluate(OrtamYon, ortamRenk);
            float o = 0f;
            for (int i = 0; i < ortamRenk.Length; i++)
                o += Mathf.Clamp01(0.2126f * ortamRenk[i].r + 0.7152f * ortamRenk[i].g + 0.0722f * ortamRenk[i].b);
            o = o / ortamRenk.Length * 0.6f;
            var gunes = RenderSettings.sun;
            float g = gunes != null && gunes.isActiveAndEnabled && gunes.intensity > 0.01f ? 0.78f : 0f;
            var yeni = new Vector3(o * 0.55f, o * 0.95f, o + g * 0.35f);
            yeni.x = Mathf.Max(yeni.x, 0.01f);
            yeni.y = Mathf.Max(yeni.y, yeni.x + 0.015f);
            yeni.z = Mathf.Max(yeni.z, yeni.y + 0.015f);
            esik = yedekte ? Vector3.Lerp(esik, yeni, 0.5f) : yeni;
            yedekte = true;
            Shader.SetGlobalVector(GtEsik, new Vector4(esik.x, esik.y, esik.z, 1f));
        }

        // ---- kademe sınırları: ölçüm çizimi ve yüzdelikler
        void Olc()
        {
            var ana = Camera.main;
            if (ana == null || !ana.isActiveAndEnabled) return;
            if (olcumKam == null)
            {
                var go = new GameObject("GarajStil_Olcum") { hideFlags = HideFlags.HideAndDontSave };
                olcumKam = go.AddComponent<Camera>();
                olcumKam.enabled = false;
                olcumRt = new RenderTexture(320, 180, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear);
            }
            olcumKam.CopyFrom(ana);
            olcumKam.enabled = false;
            olcumKam.targetTexture = olcumRt;
            olcumKam.clearFlags = CameraClearFlags.SolidColor;
            olcumKam.backgroundColor = Color.black;
            olcumKam.allowMSAA = false;
            Shader.SetGlobalFloat(GtIsikGoster, 1f);
            // u364: URP'de (RenderGraph) Camera.Render ölçüm RT'sine hiçbir şey yazmıyordu (tanı: geçerli piksel 0, RT siyah):
            // tek kamera isteği (UniversalRenderPipeline.SingleCameraRequest) hedef RT'ye çizer; desteklenmezse eski yol
            try
            {
                var istek = new UniversalRenderPipeline.SingleCameraRequest { destination = olcumRt };
                if (RenderPipeline.SupportsRenderRequest(olcumKam, istek)) { RenderPipeline.SubmitRenderRequest(olcumKam, istek); olcumYolu = "SingleCameraRequest"; }
                else { olcumKam.Render(); olcumYolu = "Camera.Render"; }
            }
            catch (System.Exception e) { Debug.LogWarning("GarajStil ölçüm: " + e.Message); olcumYolu = "hata: " + e.Message; }
            Shader.SetGlobalFloat(GtIsikGoster, 0f);
            olcumBekliyor = true;
            AsyncGPUReadback.Request(olcumRt, 0, TextureFormat.RGBA32, okundu ??= Okundu);
        }

        System.Action<AsyncGPUReadbackRequest> okundu;
        readonly int[] tonSay = new int[256];      // ölçü zaten 8 bit: sıralama yerine kutu sayımı, sonuç birebir aynı

        void Okundu(AsyncGPUReadbackRequest istek)
        {
            olcumBekliyor = false;
            if (this == null || istek.hasError) return;
            var veri = istek.GetData<Color32>();
            System.Array.Clear(tonSay, 0, tonSay.Length);
            int gecerli = 0;
            int siyah = 0, renkli = 0;
            for (int i = 0; i < veri.Length; i++)
            {
                var c = veri[i];
                if (c.r == 0) { siyah++; continue; }                       // arka plan
                if (Mathf.Abs(c.r - c.g) > 2 || Mathf.Abs(c.g - c.b) > 2) { renkli++; continue; }   // GarajToon dışı (renkli) pikseller
                tonSay[c.r]++; gecerli++;
            }
            olcumSayisi++;
            sonPiksel = gecerli;
            sonSiyah = siyah; sonRenkli = renkli;
            if (gecerli < 500)
            {
                // şehir görünmüyor (menü, yükleme) ya da ölçüm çizimi boş: ardışık başarısızlıkta yedek eşikler (sabit 0.04–0.084
                // gündüz ışığında her yüzeyi "aydınlık" kademeye atıyordu: düz render görünümü)
                basarisiz++;
                olcumNeden = siyah == veri.Length ? "ölçüm RT'si tamamen siyah (çizim yazılmadı)"
                    : renkli > siyah ? "pikseller renkli (GarajToon ölçü yazmadı: _GT_IsikGoster okunmuyor ya da başka shader)"
                    : "geçerli piksel az (şehir görünmüyor?)";
                if (basarisiz >= 2) YedekEsik();
                return;
            }
            basarisiz = 0;
            yedekte = false;
            olcumNeden = "tamam";
            float Y(float y)
            {
                int sira = Mathf.Clamp((int)(gecerli * y / 100f), 0, gecerli - 1), ton = 0;
                for (int top = tonSay[0]; top <= sira && ton < 255; top += tonSay[++ton]) { }
                return ton / 255f;
            }
            var yeni = new Vector3(Y(20f), Y(42f), Y(66f));
            // sınırlar birbirine çakışmasın (tek düz ışıkta bile dört kademe ayrı kalsın)
            yeni.y = Mathf.Max(yeni.y, yeni.x + 0.004f);
            yeni.z = Mathf.Max(yeni.z, yeni.y + 0.004f);
            esik = esikVar ? Vector3.Lerp(esik, yeni, 0.5f) : yeni;
            esikVar = true;
            Shader.SetGlobalVector(GtEsik, new Vector4(esik.x, esik.y, esik.z, 1f));
        }
    }
}
