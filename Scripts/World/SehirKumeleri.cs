using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// (u75) Şehir kümeleri: uzaktaki binalar tek tek değil, kümeler hâlinde çizilir.
    ///
    /// Tam şehirde ~70 bin etkin renderer ve ~930 bin alt mesh vardı. Unity her karede, ekranda olsun olmasın, her renderer'ı
    /// görünürlük, LOD, sıralama ve çizim kuyruğu için tek tek işliyordu: karenin ~35 ms'si buydu (Profiler, 28.11).
    ///
    /// Şehir <see cref="KumeBoyu"/> × <see cref="KumeBoyu"/> karelik kümelere bölünür. Her kümenin bütün binalarının en uzak
    /// modelleri (LOD2: binada "_UzakBina", ağaç ve çalıda "_Uzak") tek bir mesh'te birleştirilir (aynı malzeme tek alt mesh).
    /// Kamera bir kümeden yeterince uzaksa (kümedeki her parça kendi LOD2'sine geçecek kadar) ya da küme ekran dışındaysa,
    /// parçaların kendi LOD'ları kapatılır, birleşik model çizilir. Yaklaşınca birleşik model kapanır, parçalar eskisi gibi
    /// kendi LOD'larıyla çizilir.
    ///  • Dükkân binaları (canlı içi, çatısı kalkan) ve kutu binalar kümeye girmez. Birleşik ağaçlar sallanmaz (o uzaklıkta
    ///    salınım zaten sönük: CevreAnimasyon.hlsl).
    ///  • Malzemeler binalardakilerle aynı (boyanmış, mevsim kopyası): mevsim rengi ve kar rengi kendiliğinden uyar. Boyama
    ///    değişince (bölge açıldı, sözleşme) <see cref="TintVersion"/> artar, kümeler birkaç karede yeniden kurulur.
    ///  • Gece: kümenin camları altı kovaya bölünür (her bina bir kovada); gece ışıkları her kovayı ayrı saatte yakar.
    ///  • Kar kabuğu: kar yağmışsa yeni kurulan kümeye de eklenir; küme kapalıyken kabuğu da çizilmez.
    ///  • Yükselme (kamera eğimi, Tilt01): küme kökü z'de ölçeklenir, binalar gibi.
    /// Karede en çok <see cref="KumeKareButcesiMs"/> ms kurulum ve <see cref="KumeGecisKare"/> küme geçişi.
    /// </summary>
    public partial class City3D
    {
        /// <summary>Küme kenarı (kare). 8 kare ≈ 80 m: kümede ~40–80 bina.</summary>
        const float KumeBoyu = 8f;
        const float KumeKareButcesiMs = 3f;
        const int KumeGecisKare = 6;
        const int CamKovaSayisi = 6;

        /// <summary>Kümeler açık mı (hata ayıklama için kapatılabilir).</summary>
        public static bool KumelerAcik = true;

        class KumeUye
        {
            public Transform holder;
            public GameObject[] lodlar;     // LOD0 / LOD1 / LOD2 / Golge çocukları: küme uzaktayken kapalı
            public Renderer[] uzak;         // birleşik modele giren LOD2 renderer'ları
            public int kova;                // cam kovası
            public float oran;              // boy / LOD2'ye geçiş ekran payı (büyük: daha uzakta LOD2'ye geçer)
            public bool agac;               // ağaç / çalı: birleşik modelde köşe animasyonu kapalı
        }

        class Kume
        {
            public Vector2Int anahtar;
            public readonly List<KumeUye> uyeler = new List<KumeUye>();
            public bool kirli = true;
            public GameObject go;
            public MeshRenderer mr;
            public Mesh mesh;
            public Bounds sinir;
            public float oran;              // üyelerin en büyük boy / geçiş oranı
            public bool uzakta;             // uygulanan durum
            public float rel;               // son hesaplanan ekran payı / geçiş payı (1'in altı: hepsi LOD2'de; sıralama için)
            public float sonUye = -99f;     // u138: son üyenin eklendiği an (şehir kurulurken küme sakinleşince kurulur)
        }

        readonly Dictionary<Vector2Int, Kume> kumeler = new Dictionary<Vector2Int, Kume>();
        readonly List<Kume> kumeListe = new List<Kume>();
        readonly List<Kume> yakinaGecen = new List<Kume>(), uzagaGecen = new List<Kume>();
        static readonly Plane[] kumePlanlar = new Plane[6];
        Transform kumeKoku;
        int kumeTint = int.MinValue;
        bool kumeKapaliUygulandi;
        float kumeSonLog = -99f;

        // birleştirme tamponları (tekrar kullanılır)
        static readonly List<Vector3> tV = new List<Vector3>(), tN = new List<Vector3>(), tU1 = new List<Vector3>();
        static readonly List<Color32> tC = new List<Color32>();
        static readonly List<Vector4> tU0 = new List<Vector4>();
        static readonly List<Vector3> kV = new List<Vector3>(), kN = new List<Vector3>(), kU1 = new List<Vector3>();
        static readonly List<Color32> kC = new List<Color32>();
        static readonly List<Vector4> kU0 = new List<Vector4>();
        static readonly List<Vector4> kU2 = new List<Vector4>();   // u138: yaprak kartının rengi (BoyaliYaprak _KoseRenk)
        static readonly Dictionary<(Shader, float, float, float, int), Material> kartKose = new Dictionary<(Shader, float, float, float, int), Material>();
        static readonly int KoseRenkId = Shader.PropertyToID("_KoseRenk"), DokumId = Shader.PropertyToID("_Dokum"),
                            SabitRenkId = Shader.PropertyToID("_SabitRenk"), BicimId = Shader.PropertyToID("_Bicim"), BaseColorId = Shader.PropertyToID("_BaseColor");

        /// <summary>
        /// u138: boyalı yaprak kartı malzemesinin kümedeki ortak kopyası (renk köşede, TEXCOORD2). Kümede ağaç türü başına ayrı
        /// kart malzemesi vardı (küme başına ~2,4 çizim çağrısı). Yalnız rengi farklı kartlar birleşir; dökülme, sabit renk ve ot
        /// biçimi ayrı kalır. Uygun değilse null.
        /// </summary>
        static Material KartKose(Material m)
        {
            if (m == null || !m.name.StartsWith(AtolyeKurucu.YaprakKartOnek) || !m.HasProperty(KoseRenkId)) return null;
            var anahtar = (m.shader, m.GetFloat(DokumId), m.GetFloat(SabitRenkId), m.GetFloat(BicimId), m.renderQueue);
            if (kartKose.TryGetValue(anahtar, out var k) && k != null) return k;
            k = new Material(m) { name = AtolyeKurucu.YaprakKartOnek + "Kose" };
            k.SetFloat(KoseRenkId, 1f);
            k.SetColor(BaseColorId, Color.white);
            kartKose[anahtar] = k;
            return k;
        }
        static readonly List<int> tI = new List<int>();
        static readonly Dictionary<Material, List<int>> kAlt = new Dictionary<Material, List<int>>();
        static readonly List<Material> kMalzeme = new List<Material>();
        static readonly Stack<List<int>> kListeHavuzu = new Stack<List<int>>();
        static readonly Dictionary<(Material, int), Material> camKovaMalzeme = new Dictionary<(Material, int), Material>();

        /// <summary>u138 (Performans Ölçümü): küme sayısı, uzakta çizilen, ortalama alt mesh ve en sık malzeme önekleri.</summary>
        public string KumeOzeti()
        {
            int kurulu = 0, uzakta = 0, alt = 0;
            var onek = new Dictionary<string, int>();
            foreach (var k in kumeListe)
            {
                if (k.mr == null) continue;
                kurulu++;
                if (k.uzakta) uzakta++;
                foreach (var m in k.mr.sharedMaterials)
                {
                    alt++;
                    if (m == null) continue;
                    var p = m.name.Split('_');
                    string et = p.Length > 1 ? p[0] + "_" + p[1] : m.name;
                    if (m.name.Contains("_Kose_")) et += "(köşe)";
                    onek.TryGetValue(et, out int c);
                    onek[et] = c + 1;
                }
            }
            var sb = new System.Text.StringBuilder();
            sb.Append($"{kumeListe.Count} küme, {kurulu} birleşik model ({uzakta} uzakta çiziliyor), ortalama {(kurulu > 0 ? alt / (float)kurulu : 0):0.0} alt mesh; en sık: ");
            var l = new List<KeyValuePair<string, int>>(onek);
            l.Sort((x, y) => y.Value.CompareTo(x.Value));
            for (int i = 0; i < l.Count && i < 16; i++) sb.Append(i > 0 ? ", " : "").Append(l[i].Key).Append(' ').Append(l[i].Value);
            return sb.ToString();
        }

        /// <summary>Kümeleri sıfırlar (şehir yeniden kurulurken; kökle birlikte birleşik modeller de silinir).</summary>
        void KumeleriSifirla()
        {
            foreach (var k in kumeListe) if (k.mesh != null) Destroy(k.mesh);
            kumeler.Clear();
            kumeListe.Clear();
            kumeKoku = null;
            kumeTint = int.MinValue;
            foreach (var m in camKovaMalzeme.Values) if (m != null) Destroy(m);
            camKovaMalzeme.Clear();
            foreach (var m in kartKose.Values) if (m != null) Destroy(m);   // u138
            kartKose.Clear();
        }

        /// <summary>
        /// Yeni parça kümeye aday mı: üç seviyeli LOD'u ve en uzak modeli olan (bina "_UzakBina", ağaç / çalı "_Uzak"), dükkân
        /// olmayan parça.
        /// </summary>
        void KumeAdayi(Transform holder, GameObject inst)
        {
            if (holder == null || inst == null) return;
            var lg = inst.GetComponent<LODGroup>();
            if (lg == null) return;
            var lods = lg.GetLODs();
            if (lods.Length != 3 || lods[2].renderers == null || lods[2].renderers.Length == 0) return;
            var uzak = new List<Renderer>();
            bool agac = false;
            foreach (var r in lods[2].renderers)
            {
                if (r == null) continue;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return;
                string mad = mf.sharedMesh.name;
                if (mad.EndsWith("_Uzak")) agac = true;
                else if (!mad.EndsWith("_UzakBina")) return;
                uzak.Add(r);
            }
            if (uzak.Count == 0) return;
            var lodlar = new List<GameObject>(3);
            foreach (Transform c in inst.transform)
                if (c.name == "LOD0" || c.name == "LOD1" || c.name == "LOD2" || c.name == "Golge") lodlar.Add(c.gameObject);
            if (lodlar.Count == 0) return;
            // bütün LOD renderer'ları bu çocukların altında olmalı (yoksa küme kapatınca bir parça açıkta kalır)
            foreach (var l in lods)
                foreach (var r in l.renderers)
                {
                    if (r == null) continue;
                    bool icinde = false;
                    foreach (var g in lodlar) if (r.transform == g.transform || r.transform.IsChildOf(g.transform)) { icinde = true; break; }
                    if (!icinde) return;
                }

            var p = holder.position;
            var anahtar = new Vector2Int(Mathf.FloorToInt(p.x / KumeBoyu), Mathf.FloorToInt(p.y / KumeBoyu));
            if (!kumeler.TryGetValue(anahtar, out var k))
            {
                k = new Kume { anahtar = anahtar };
                kumeler[anahtar] = k;
                kumeListe.Add(k);
            }
            int kova = (int)((uint)((Mathf.RoundToInt(p.x * 4f) + 101) * 73856093 ^ (Mathf.RoundToInt(p.y * 4f) + 37) * 19349663) % CamKovaSayisi);
            var ls = inst.transform.lossyScale;
            float boy = lg.size * Mathf.Max(Mathf.Abs(ls.x), Mathf.Abs(ls.y));
            float oran = boy / Mathf.Max(0.0005f, lods[1].screenRelativeTransitionHeight);
            k.uyeler.Add(new KumeUye { holder = holder, lodlar = lodlar.ToArray(), uzak = uzak.ToArray(), kova = kova, oran = oran, agac = agac });
            k.kirli = true;   // küme uzaktaysa yeni bina kendi LOD'larıyla görünür kalır; küme yeniden kurulunca birleşik modele girer
            k.sonUye = Time.unscaledTime;
        }

        /// <summary>Her karede (LateUpdate): kirli kümeleri kurar, kameraya göre küme / tek bina geçişlerini yapar.</summary>
        void KumeAdim()
        {
            if (root == null || kumeListe.Count == 0 || MapCamera.I == null) return;
            if (kumeKoku == null)
            {
                kumeKoku = new GameObject("Şehir kümeleri").transform;
                kumeKoku.SetParent(root, false);
            }
            float g = MapCamera.I.Tilt01;
            var olcek = new Vector3(1f, 1f, Mathf.Max(0.001f, g));
            if (kumeKoku.localScale != olcek) kumeKoku.localScale = olcek;
            bool goster = g > 0.01f;
            if (kumeKoku.gameObject.activeSelf != goster) kumeKoku.gameObject.SetActive(goster);

            if (!KumelerAcik)
            {
                if (!kumeKapaliUygulandi)
                {
                    kumeKapaliUygulandi = true;
                    foreach (var k in kumeListe) if (k.uzakta) KumeDurum(k, false);
                }
                return;
            }
            kumeKapaliUygulandi = false;

            // boyama değişti (bölge açıldı, sözleşme, mevsim kopyaları): bütün kümeler yeniden kurulur
            if (kumeTint != TintVersion)
            {
                kumeTint = TintVersion;
                foreach (var k in kumeListe) k.kirli = true;
            }

            // kurulum: karede birkaç ms. u138: şehir kurulurken de (eskiden ancak bütün modeller bitince): 4 sn yeni üye almamış
            // küme kurulur, bütçe yarı (arka plan kurulumu da karede ~6 ms alıyor). Eskiden ilk ~2 dakika bütün binalar tek tek
            // çiziliyordu (on binlerce renderer): kurulum boyunca kare ortalama ~68 ms.
            bool kuruluyor = bekleyenler.Count > 0;
            if (g > 0.05f)
            {
                var sw = System.Diagnostics.Stopwatch.StartNew();
                int kurulan = 0;
                float simdi = Time.unscaledTime;
                double butceMs = kuruluyor ? KumeKareButcesiMs * 0.5 : KumeKareButcesiMs;
                foreach (var k in kumeListe)
                {
                    if (sw.Elapsed.TotalMilliseconds >= butceMs) break;
                    if (!k.kirli) continue;
                    if (kuruluyor && simdi - k.sonUye < 4f) continue;
                    KumeKur(k, g);
                    kurulan++;
                }
                if (kurulan > 0 && !kuruluyor && Time.unscaledTime - kumeSonLog > 30f)
                {
                    bool hepsi = true;
                    foreach (var k in kumeListe) if (k.kirli) { hepsi = false; break; }
                    if (hepsi)
                    {
                        kumeSonLog = Time.unscaledTime;
                        int uye = 0;
                        foreach (var k in kumeListe) uye += k.uyeler.Count;
                        Debug.Log($"Kurye Tycoon · şehir kümeleri: {kumeListe.Count} küme, {uye} bina");
                    }
                }
            }

            // geçişler
            var cam = Camera.main;
            if (cam == null) return;
            GeometryUtility.CalculateFrustumPlanes(cam, kumePlanlar);
            var kamPos = cam.transform.position;
            float bias = Mathf.Max(0.01f, QualitySettings.lodBias);
            float tanCarpan = cam.orthographic ? 0f : 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            yakinaGecen.Clear();
            uzagaGecen.Clear();
            foreach (var k in kumeListe)
            {
                if (k.mr == null) { if (k.uzakta) yakinaGecen.Add(k); k.rel = 99f; continue; }   // birleşik model yok: hep tek tek
                var b = k.sinir;
                // yükselme oranı: küme kökü z'de ölçekli
                if (g < 0.999f) { var c = b.center; var e = b.extents; b = new Bounds(new Vector3(c.x, c.y, c.z * g), new Vector3(e.x, e.y, e.z * g)); }
                var genis = b;
                genis.Expand(KumeBoyu * 0.5f);
                bool gorunur = GeometryUtility.TestPlanesAABB(kumePlanlar, genis);
                // rel: en "büyük" üyenin ekran payının kendi LOD2 geçiş payına oranı (en yakın noktadan). 1'in altı: kümedeki her
                // parça zaten LOD2'de olurdu, birleşik model aynı görüntüyü verir
                float boy = k.oran * bias;
                float rel;
                if (cam.orthographic) rel = boy * 0.5f / Mathf.Max(0.01f, cam.orthographicSize);
                else rel = boy / (Mathf.Max(0.01f, Mathf.Sqrt(b.SqrDistance(kamPos))) * tanCarpan);
                k.rel = gorunur ? rel : -1f;
                bool uzak = !gorunur || (k.uzakta ? rel < 1f : rel < 0.85f);
                if (uzak == k.uzakta) continue;
                (uzak ? uzagaGecen : yakinaGecen).Add(k);
            }
            int butce = KumeGecisKare;
            if (yakinaGecen.Count > 1) yakinaGecen.Sort((a, c) => c.rel.CompareTo(a.rel));   // en büyük görünen önce
            foreach (var k in yakinaGecen) { if (butce-- <= 0) break; KumeDurum(k, false); }
            if (uzagaGecen.Count > 1) uzagaGecen.Sort((a, c) => a.rel.CompareTo(c.rel));     // en küçük / ekran dışı önce
            foreach (var k in uzagaGecen) { if (butce-- <= 0) break; KumeDurum(k, true); }
        }

        /// <summary>Kümeyi uzak (birleşik model) ya da yakın (binaların kendi LOD'ları) hâline getirir.</summary>
        static void KumeDurum(Kume k, bool uzak)
        {
            if (uzak && k.mr == null) uzak = false;
            k.uzakta = uzak;
            foreach (var u in k.uyeler)
            {
                if (u.holder == null) { k.kirli = true; continue; }
                KumeUyeDurum(u, uzak);
            }
            if (k.go != null)
                foreach (var r in k.go.GetComponentsInChildren<Renderer>(true))   // birleşik model ve kar kabukları
                    if (r.enabled != uzak) r.enabled = uzak;
        }

        static void KumeUyeDurum(KumeUye u, bool uzak)
        {
            foreach (var go in u.lodlar)
                if (go != null && go.activeSelf == uzak) go.SetActive(!uzak);
        }

        /// <summary>Kümenin üyelerinin en uzak modellerini tek mesh'te birleştirir (aynı malzeme tek alt mesh).</summary>
        void KumeKur(Kume k, float g)
        {
            k.kirli = false;
            k.uyeler.RemoveAll(u => u.holder == null);
            if (k.go != null) Destroy(k.go);
            if (k.mesh != null) Destroy(k.mesh);
            k.go = null; k.mr = null; k.mesh = null;
            if (k.uyeler.Count == 0) { if (k.uzakta) KumeDurum(k, false); return; }

            var merkez = new Vector3((k.anahtar.x + 0.5f) * KumeBoyu, (k.anahtar.y + 0.5f) * KumeBoyu, 0f);
            kV.Clear(); kN.Clear(); kC.Clear(); kU0.Clear(); kU1.Clear(); kU2.Clear();
            bool kartVar = false;
            foreach (var l in kAlt.Values) { l.Clear(); kListeHavuzu.Push(l); }
            kAlt.Clear();
            kMalzeme.Clear();
            var min = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue);
            var max = new Vector3(float.MinValue, float.MinValue, float.MinValue);
            float oran = 0f;
            float gTers = 1f / Mathf.Max(0.05f, g);

            foreach (var u in k.uyeler)
            {
                oran = Mathf.Max(oran, u.oran);
                // yükselme oranından bağımsız (g = 1) hâl: tutucunun z'sinden ölçek geri alınır, küme kökü z'de g ile ölçeklenir
                float hz = u.holder.position.z;
                var duzelt = Matrix4x4.Translate(new Vector3(-merkez.x, -merkez.y, hz)) * Matrix4x4.Scale(new Vector3(1f, 1f, gTers)) *
                             Matrix4x4.Translate(new Vector3(0f, 0f, -hz));
                foreach (var r in u.uzak)
                {
                    if (r == null) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    var m = mf != null ? mf.sharedMesh : null;
                    if (m == null || !m.isReadable) continue;
                    var M = duzelt * r.localToWorldMatrix;
                    var MN = M.inverse.transpose;
                    m.GetVertices(tV);
                    m.GetNormals(tN);
                    m.GetColors(tC);
                    m.GetUVs(0, tU0);
                    m.GetUVs(1, tU1);
                    int n = tV.Count, taban = kV.Count;
                    // u138: parçanın sonbahar çeşidi (City3D.SehirMevsimTak ile aynı formül): birleşik bitki malzemesi köşeden okur
                    var rp = r.transform.position;
                    float cesitW = 1f + Mathf.Abs(Mathf.RoundToInt(rp.x * 3.1f) * 7 + Mathf.RoundToInt(rp.y * 2.3f) * 13) % 3;
                    for (int i = 0; i < n; i++)
                    {
                        var v = M.MultiplyPoint3x4(tV[i]);
                        kV.Add(v);
                        min = Vector3.Min(min, v); max = Vector3.Max(max, v);
                        kN.Add(i < tN.Count ? MN.MultiplyVector(tN[i]).normalized : Vector3.back);
                        var renk = i < tC.Count ? tC[i] : new Color32(255, 255, 255, 255);
                        if (u.agac) renk.a = 255;   // köşe animasyonu kapalı (model uzayına göre; birleşik mesh'te uzay farklı)
                        kC.Add(renk);
                        var uv0 = i < tU0.Count ? tU0[i] : Vector4.zero;
                        if (renk.a == 255 && uv0.w == 0f) uv0.w = cesitW;   // animasyonsuz köşede w boş (Pastel.shader: PastelKoseMevsim)
                        kU0.Add(uv0);
                        // u79: ağaçta TEXCOORD1 yaprak kartının küme merkezi (model uzayı): birleşik mesh'te o da taşınır
                        var u1 = i < tU1.Count ? tU1[i] : tV[i];
                        kU1.Add(u.agac ? M.MultiplyPoint3x4(u1) : u1);
                        kU2.Add(Vector4.zero);
                    }
                    var mats = r.sharedMaterials;
                    for (int s = 0; s < m.subMeshCount && s < mats.Length; s++)
                    {
                        var mat = GeceIsiklari.Gunduz(mats[s]);
                        if (mat == null || m.GetTopology(s) != MeshTopology.Triangles) continue;
                        if (mat.name.StartsWith("Pastel_Cam_")) mat = CamKovasi(mat, u.kova);
                        var kk = KartKose(mat);
                        if (kk != null)
                        {
                            // kartın rengi köşeye (doğrusal: gölgelendiricideki _BaseColor gibi), malzeme ortak kopya
                            Color lc = mat.GetColor(BaseColorId).linear;
                            var c4 = new Vector4(lc.r, lc.g, lc.b, 1f);
                            m.GetTriangles(tI, s);
                            foreach (int t in tI) kU2[taban + t] = c4;
                            mat = kk;
                            kartVar = true;
                        }
                        if (!kAlt.TryGetValue(mat, out var liste))
                        {
                            liste = kListeHavuzu.Count > 0 ? kListeHavuzu.Pop() : new List<int>();
                            kAlt[mat] = liste;
                            kMalzeme.Add(mat);
                        }
                        m.GetTriangles(tI, s);
                        foreach (int t in tI) liste.Add(taban + t);
                    }
                }
            }
            if (kV.Count == 0 || kMalzeme.Count == 0) { if (k.uzakta) KumeDurum(k, false); return; }

            var mesh = new Mesh { name = $"Kume_{k.anahtar.x}_{k.anahtar.y}" };
            if (kV.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(kV);
            mesh.SetNormals(kN);
            mesh.SetColors(kC);
            mesh.SetUVs(0, kU0);
            mesh.SetUVs(1, kU1);
            if (kartVar) mesh.SetUVs(2, kU2);
            mesh.subMeshCount = kMalzeme.Count;
            for (int i = 0; i < kMalzeme.Count; i++) mesh.SetTriangles(kAlt[kMalzeme[i]], i, false);
            mesh.RecalculateBounds();

            var go = new GameObject($"Küme {k.anahtar.x},{k.anahtar.y}");
            go.transform.SetParent(kumeKoku, false);
            go.transform.localPosition = merkez;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterials = kMalzeme.ToArray();
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            mr.receiveShadows = true;
            mr.enabled = false;
            k.go = go; k.mr = mr; k.mesh = mesh;
            k.oran = Mathf.Max(oran, 0.1f);
            k.sinir = new Bounds();
            k.sinir.SetMinMax(min + merkez, max + merkez);   // g = 1 hâlinde dünya sınırı

            // kar yağmışsa birleşik modele de kabuk (binaların kabukları kendi LOD'larıyla kapanır)
            if (karKuruldu && karKuyruk == null)
            {
                int d0 = karDuz.Count, e0 = karEgik.Count;
                KarKabuguEkle(mr);
                for (int i = d0; i < karDuz.Count; i++) if (karDuz[i] != null) karDuz[i].SetActive(karDuzGorunur);
                for (int i = e0; i < karEgik.Count; i++) if (karEgik[i] != null) karEgik[i].SetActive(karEgikGorunur);
            }
            if (GeceIsiklari.I != null) GeceIsiklari.I.KumeEkle(mr);
            KumeDurum(k, k.uzakta);
        }

        /// <summary>Cam malzemesinin kova kopyası: gece ışıkları üç cam grubuna (Cam_, Cam2_, Cam3_) ve kova sırasına bakar.</summary>
        static Material CamKovasi(Material m, int kova)
        {
            if (camKovaMalzeme.TryGetValue((m, kova), out var c) && c != null) return c;
            string onek = (kova % 3) == 0 ? "Pastel_Cam_" : (kova % 3) == 1 ? "Pastel_Cam2_" : "Pastel_Cam3_";
            c = new Material(m) { name = onek + m.name.Substring("Pastel_Cam_".Length) };
            camKovaMalzeme[(m, kova)] = c;
            return c;
        }
    }
}
