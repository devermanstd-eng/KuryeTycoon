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
            public float boyCarpani = 1f;   // u150: tutucunun z ölçeği = boyCarpani × yükselme oranı (ParcaBuyut)
            public SanalBina sanal;         // u150: nesnesi henüz kurulmamış bina (SanalBinalar.cs); lodlar ve uzak boş
        }

        class Kume
        {
            public Vector2Int anahtar;
            public readonly List<KumeUye> uyeler = new List<KumeUye>();
            public bool kirli = true;
            public GameObject go;
            public MeshRenderer mr;
            public Mesh golge;          // u404: hedef şehirde tek alt mesh'li gölge kopyası
            public Mesh mesh;
            public Bounds sinir;
            public float oran;              // üyelerin en büyük boy / geçiş oranı
            public bool uzakta;             // uygulanan durum
            public float rel;               // son hesaplanan ekran payı / geçiş payı (1'in altı: hepsi LOD2'de; sıralama için)
            public float sonUye = -99f;     // u138: son üyenin eklendiği an (şehir kurulurken küme sakinleşince kurulur)
            public bool somutBekliyor;      // u150: sanal binaları kurulma kuyruğunda
            public float zTaban;            // u188: üyelerin en yüksekteki tabanı (−Z yukarı: en küçük z); basılırken buna göre
        }

        readonly Dictionary<Vector2Int, Kume> kumeler = new Dictionary<Vector2Int, Kume>();
        readonly List<Kume> kumeListe = new List<Kume>();
        readonly List<Kume> yakinaGecen = new List<Kume>(), uzagaGecen = new List<Kume>();
        static readonly Plane[] kumePlanlar = new Plane[6];
        Transform kumeKoku;
        int kumeTint = int.MinValue;
        bool kumeKapaliUygulandi;
        float kumeSonLog = -99f;
        float kumeSonOlcek = 1f;

        /// <summary>u188: kümeyi yükselme oranına göre z'de basar, ölçeğin merkezi kümenin en yüksek tabanı.</summary>
        void KumeBas(Kume k)
        {
            if (k.go == null) return;
            float s = kumeSonOlcek;
            var t = k.go.transform;
            var p = t.localPosition;
            p.z = k.zTaban * (1f - s);
            t.localPosition = p;
            t.localScale = new Vector3(1f, 1f, s);
        }

        // birleştirme tamponları (tekrar kullanılır)
        static readonly List<Vector3> tV = new List<Vector3>(), tN = new List<Vector3>(), tU1 = new List<Vector3>();
        static readonly List<Color32> tC = new List<Color32>();
        static readonly List<Vector4> tU0 = new List<Vector4>();
        static readonly List<Vector3> kV = new List<Vector3>(), kN = new List<Vector3>(), kU1 = new List<Vector3>();
        static readonly List<Color32> kC = new List<Color32>();
        static readonly List<Vector4> kU0 = new List<Vector4>();
        static readonly List<int> tI = new List<int>();

        /// <summary>
        /// u161: kümeye giren kaynak mesh'in köşe verisi (bir kez okunur). Aynı şablonun uzak modeli yüzlerce kümede, yüzlerce üyede
        /// kullanılıyor; eskiden her üye için GetVertices / GetNormals / GetColors / GetUVs / GetTriangles yeniden kopyalanıyordu
        /// (yüklemede kümeler ~1–2 sn). Yükleme ekranı kapanınca bırakılır (KumeOnbellekBirak); oyun sırasında gelen tek tük
        /// küme yenilemesi için tutulmaz.
        /// </summary>
        sealed class KaynakMesh
        {
            public Vector3[] v, n, u1; public Color32[] c; public Vector4[] u0;
            public int[][] ucgen;   // alt mesh başına (üçgen değilse null)
        }
        static readonly Dictionary<Mesh, KaynakMesh> kaynakOnbellek = new Dictionary<Mesh, KaynakMesh>();

        static KaynakMesh KaynakAl(Mesh m)
        {
            if (kaynakOnbellek.TryGetValue(m, out var k)) return k;
            k = new KaynakMesh();
            m.GetVertices(tV); k.v = tV.ToArray();
            m.GetNormals(tN); k.n = tN.ToArray();
            m.GetColors(tC); k.c = tC.ToArray();
            m.GetUVs(0, tU0); k.u0 = tU0.ToArray();
            m.GetUVs(1, tU1); k.u1 = tU1.ToArray();
            k.ucgen = new int[m.subMeshCount][];
            for (int s = 0; s < m.subMeshCount; s++)
                if (m.GetTopology(s) == MeshTopology.Triangles) { m.GetTriangles(tI, s); k.ucgen[s] = tI.ToArray(); }
            if (AcilisHizli) kaynakOnbellek[m] = k;
            return k;
        }

        /// <summary>Yükleme ekranı kapanınca: kümelerin kaynak mesh önbelleği bırakılır (bellek).</summary>
        public static void KumeOnbellekBirak() => kaynakOnbellek.Clear();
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
                    if (m.name.Contains("_Kose_")) et += Dil.L("(köşe)");
                    onek.TryGetValue(et, out int c);
                    onek[et] = c + 1;
                }
            }
            var sb = new System.Text.StringBuilder();
            sb.Append(Dil.F("{0} küme, {1} birleşik model ({2} uzakta çiziliyor), ortalama {3:0.0} alt mesh; en sık: ", kumeListe.Count, kurulu, uzakta, (kurulu > 0 ? alt / (float)kurulu : 0)));
            var l = new List<KeyValuePair<string, int>>(onek);
            l.Sort((x, y) => y.Value.CompareTo(x.Value));
            for (int i = 0; i < l.Count && i < 16; i++) sb.Append(i > 0 ? ", " : "").Append(l[i].Key).Append(' ').Append(l[i].Value);
            return sb.ToString();
        }

        /// <summary>Kümeleri sıfırlar (şehir yeniden kurulurken; kökle birlikte birleşik modeller de silinir).</summary>
        void KumeleriSifirla()
        {
            foreach (var k in kumeListe) { if (k.mesh != null) Destroy(k.mesh); if (k.golge != null) Destroy(k.golge); }
            kumeler.Clear();
            kumeListe.Clear();
            kumeKoku = null;
            kumeTint = int.MinValue;
            foreach (var m in camKovaMalzeme.Values) if (m != null) Destroy(m);
            camKovaMalzeme.Clear();
            somutKuyruk.Clear();    // u150
            kumeGecisYapildi = false;
        }

        /// <summary>
        /// Yeni parça kümeye aday mı: üç seviyeli LOD'u ve en uzak modeli olan (bina "_UzakBina", ağaç / çalı "_Uzak"), dükkân
        /// olmayan parça.
        /// </summary>
        void KumeAdayi(Transform holder, GameObject inst, float boyCarpani = 1f)
        {
            if (holder == null || inst == null) return;
            var lg = inst.GetComponent<LODGroup>();
            if (lg == null) return;
            var lods = lg.GetLODs();
            // u159: park (Bolge_park_*, iki düzey: LOD0 + LOD1 "_Hafif", uzak modeli yok): kümeye hafif modeliyle girer. Şehirde ~100
            // park, her biri 10–12 alt mesh: uzaktan ~1000 ayrı çizim çağrısıydı. Kümede köşe animasyonu kapalı (ağaç gibi).
            bool park = lods.Length == 2 && ParkMi(inst.name);
            int uzakDuzey = park ? 1 : 2;
            if ((!park && lods.Length != 3) || lods[uzakDuzey].renderers == null || lods[uzakDuzey].renderers.Length == 0) return;
            var uzak = new List<Renderer>();
            bool agac = park;
            foreach (var r in lods[uzakDuzey].renderers)
            {
                if (r == null) continue;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return;
                string mad = mf.sharedMesh.name;
                if (park) { if (!mad.EndsWith("_Hafif")) return; }
                else if (mad.EndsWith("_Uzak")) agac = true;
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

            var ls = inst.transform.lossyScale;
            float boy = lg.size * Mathf.Max(Mathf.Abs(ls.x), Mathf.Abs(ls.y));
            // kümenin uzak modeline geçiş: binada LOD1 → LOD2, parkta LOD0 → LOD1 (kümedeki model parkın hafif modeli)
            float oran = boy / Mathf.Max(0.0005f, lods[park ? 0 : 1].screenRelativeTransitionHeight);
            KumeyeEkle(holder, new KumeUye { holder = holder, lodlar = lodlar.ToArray(), uzak = uzak.ToArray(), oran = oran, agac = agac, boyCarpani = boyCarpani });
        }

        /// <summary>u159: atölye parkı mı (Bolge_park_..._atolye_...; kopyanın adı "(Clone)" ile biter).</summary>
        static bool ParkMi(string ad) => ad != null && ad.StartsWith("Bolge_park") && AtolyeAyari.AtolyeMi(ad);

        /// <summary>Üyeyi tutucusunun kümesine ekler (cam kovası tutucunun yerinden).</summary>
        void KumeyeEkle(Transform holder, KumeUye uye)
        {
            var p = holder.position;
            var anahtar = new Vector2Int(Mathf.FloorToInt(p.x / KumeBoyu), Mathf.FloorToInt(p.y / KumeBoyu));
            if (!kumeler.TryGetValue(anahtar, out var k))
            {
                k = new Kume { anahtar = anahtar };
                kumeler[anahtar] = k;
                kumeListe.Add(k);
            }
            uye.kova = (int)((uint)((Mathf.RoundToInt(p.x * 4f) + 101) * 73856093 ^ (Mathf.RoundToInt(p.y * 4f) + 37) * 19349663) % CamKovaSayisi);
            k.uyeler.Add(uye);
            k.kirli = true;   // küme uzaktaysa yeni bina kendi LOD'larıyla görünür kalır; küme yeniden kurulunca birleşik modele girer
            k.sonUye = Time.unscaledTime;
        }

        /// <summary>u152: dünya noktasının kümesi yeniden kurulsun (üyesi silindi ya da değişti).</summary>
        void KumeKirlet(Vector3 p)
        {
            var anahtar = new Vector2Int(Mathf.FloorToInt(p.x / KumeBoyu), Mathf.FloorToInt(p.y / KumeBoyu));
            if (kumeler.TryGetValue(anahtar, out var k)) k.kirli = true;
        }

        // u150: yükleme ekranı bütün kümelerin kurulmasını ve yakındaki sanal binaların kurulmasını bekler (sanal binanın kümesi
        // kurulmadan görüntüsü yok)
        bool kumeGecisYapildi;

        /// <summary>u150: kümeler hazır mı (kurulmamış küme yok, en az bir geçiş turu yapıldı, kurulacak sanal bina kalmadı).</summary>
        bool KumelerHazir
        {
            get
            {
                if (!SanalBinalarAcik || !KumelerAcik) return true;
                if (kumeListe.Count == 0) return true;      // u334: hiç küme yok (boş şehir): geçiş turu da hiç olmaz, bekleme
                foreach (var k in kumeListe) if (k.kirli && k.uyeler.Count > 0) return false;
                return kumeGecisYapildi && somutKuyruk.Count == 0;
            }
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
            // u188: düz haritada alçak, gizli değil. Kök değil her küme kendi en yüksek tabanına göre basılır: kök z = 0'a göre
            // basılınca tepedeki binalar tabanlarıyla birlikte aşağı iniyor, tepeli zeminin altına gömülüyordu.
            if (kumeKoku.localScale != Vector3.one) kumeKoku.localScale = Vector3.one;
            if (!kumeKoku.gameObject.activeSelf) kumeKoku.gameObject.SetActive(true);
            float kumeS = Yukselme(g);
            if (Mathf.Abs(kumeS - kumeSonOlcek) > 0.0005f)
            {
                kumeSonOlcek = kumeS;
                foreach (var k in kumeListe) KumeBas(k);
            }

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
            // u150: kümeler yükselme oranından bağımsız kurulur (2D haritada da): sanal binaların başka görüntüsü yok.
            // Yükleme ekranında modeller bitince hepsi birden (büyük bütçe); modeller gelirken kurulmaz (tekrar tekrar kurulmasın).
            bool kurulmamisSanal = false;
            if (SanalBinalarAcik) foreach (var k in kumeListe) if (k.mr == null && k.kirli && k.uyeler.Count > 0) { kurulmamisSanal = true; break; }
            if (!(AcilisHizli && kuruluyor))
            {
                var sw = System.Diagnostics.Stopwatch.StartNew();
                int kurulan = 0;
                float simdi = Time.unscaledTime;
                double butceMs = AcilisHizli ? AcilisButcesiMs : kurulmamisSanal ? 20.0 : kuruluyor ? KumeKareButcesiMs * 0.5 : KumeKareButcesiMs;
                foreach (var k in kumeListe)
                {
                    if (sw.Elapsed.TotalMilliseconds >= butceMs) break;
                    if (!k.kirli) continue;
                    if (kuruluyor && !AcilisHizli && k.mr != null && simdi - k.sonUye < 4f) continue;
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
            int butce = AcilisHizli ? int.MaxValue : KumeGecisKare;
            if (yakinaGecen.Count > 1) yakinaGecen.Sort((a, c) => c.rel.CompareTo(a.rel));   // en büyük görünen önce
            foreach (var k in yakinaGecen)
            {
                if (butce-- <= 0) break;
                // u150: sanal binası olan küme önce binalarını kurar (bu arada uzak modeliyle görünür), sonra yakına geçer
                if (SanalKalan(k) > 0) { if (g > 0.05f) SomutKuyrugaEkle(k); continue; }
                KumeDurum(k, false);
            }
            if (uzagaGecen.Count > 1) uzagaGecen.Sort((a, c) => a.rel.CompareTo(c.rel));     // en küçük / ekran dışı önce
            foreach (var k in uzagaGecen) { if (butce-- <= 0) break; KumeDurum(k, true); }
            bool hepsiKurulu = true;
            foreach (var k in kumeListe) if (k.kirli && k.uyeler.Count > 0) { hepsiKurulu = false; break; }
            if (hepsiKurulu) kumeGecisYapildi = true;
            AcOlc(5);
            SomutAdim();   // u150
            AcOlc(6);
        }

        /// <summary>Kümeyi uzak (birleşik model) ya da yakın (binaların kendi LOD'ları) hâline getirir.</summary>
        static void KumeDurum(Kume k, bool uzak)
        {
            if (uzak && k.mr == null) uzak = false;
            if (!uzak && k.mr != null && SanalKalan(k) > 0) uzak = true;   // u150: kurulmamış sanal binanın tek görüntüsü küme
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
            if (u.lodlar == null) return;   // u150: kurulmamış sanal bina
            foreach (var go in u.lodlar)
                if (go != null && go.activeSelf == uzak) go.SetActive(!uzak);
        }

        /// <summary>
        /// u404: hedef şehirde küme ~11 malzemeli; gölge geçişi her katmanda malzeme başına bir çağrı yapıyordu.
        /// Gölgeyi bütün üçgenleri tek alt mesh'te toplayan kopya düşürür, görüntü aynı kalır.
        /// </summary>
        static void KumeGolgesi(Kume k, Transform ust)
        {
            var hepsi = new List<int>();
            foreach (var m in kMalzeme) hepsi.AddRange(kAlt[m]);
            var g = new Mesh { name = k.mesh.name + "_Golge" };
            if (kV.Count > 65000) g.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            g.SetVertices(kV);
            g.SetNormals(kN);
            g.SetTriangles(hepsi, 0, false);
            g.RecalculateBounds();
            var go = new GameObject("Golge");
            go.transform.SetParent(ust, false);
            go.AddComponent<MeshFilter>().sharedMesh = g;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = kMalzeme[0];
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            r.enabled = false;
            k.mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            k.golge = g;
        }

        /// <summary>Kümenin üyelerinin en uzak modellerini tek mesh'te birleştirir (aynı malzeme tek alt mesh).</summary>
        void KumeKur(Kume k, float g)
        {
            k.kirli = false;
            k.uyeler.RemoveAll(u => u.holder == null);
            if (k.go != null) Destroy(k.go);
            if (k.mesh != null) Destroy(k.mesh);
            if (k.golge != null) Destroy(k.golge);
            k.go = null; k.mr = null; k.mesh = null; k.golge = null;
            if (k.uyeler.Count == 0) { if (k.uzakta) KumeDurum(k, false); return; }

            var merkez = new Vector3((k.anahtar.x + 0.5f) * KumeBoyu, (k.anahtar.y + 0.5f) * KumeBoyu, 0f);
            kV.Clear(); kN.Clear(); kC.Clear(); kU0.Clear(); kU1.Clear();
            foreach (var l in kAlt.Values) { l.Clear(); kListeHavuzu.Push(l); }
            kAlt.Clear();
            kMalzeme.Clear();
            var min = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue);
            var max = new Vector3(float.MinValue, float.MinValue, float.MinValue);
            float oran = 0f;

            // u150: kümenin modeli yükselme oranından bağımsız (g = 1) kurulur: tutucunun z ölçeği boy çarpanına alınır, küme kökü z'de
            // g ile ölçeklenir. Eskiden tutucunun o anki ölçeği g'ye bölünüyordu (2D haritada kurulamıyordu).
            void ParcaEkle(Mesh m, Matrix4x4 W, Material[] mats, int kova, bool agac)
            {
                var M = Matrix4x4.Translate(new Vector3(-merkez.x, -merkez.y, 0f)) * W;
                var MN = M.inverse.transpose;
                var km = KaynakAl(m);   // u161: köşe verisi mesh başına bir kez
                var sV = km.v; var sN = km.n; var sC = km.c; var sU0 = km.u0; var sU1 = km.u1;
                int n = sV.Length, taban = kV.Count;
                // u138: parçanın sonbahar çeşidi (City3D.SehirMevsimTak ile aynı formül): birleşik bitki malzemesi köşeden okur
                Vector3 rp = W.GetColumn(3);
                float cesitW = 1f + Mathf.Abs(Mathf.RoundToInt(rp.x * 3.1f) * 7 + Mathf.RoundToInt(rp.y * 2.3f) * 13) % 3;
                for (int i = 0; i < n; i++)
                {
                    var v = M.MultiplyPoint3x4(sV[i]);
                    kV.Add(v);
                    min = Vector3.Min(min, v); max = Vector3.Max(max, v);
                    kN.Add(i < sN.Length ? MN.MultiplyVector(sN[i]).normalized : Vector3.back);
                    var renk = i < sC.Length ? sC[i] : new Color32(255, 255, 255, 255);
                    if (agac) renk.a = 255;   // köşe animasyonu kapalı (model uzayına göre; birleşik mesh'te uzay farklı)
                    kC.Add(renk);
                    var uv0 = i < sU0.Length ? sU0[i] : Vector4.zero;
                    if (renk.a == 255 && uv0.w == 0f) uv0.w = cesitW;   // animasyonsuz köşede w boş (Pastel.shader: PastelKoseMevsim)
                    kU0.Add(uv0);
                    // u79: ağaçta TEXCOORD1 yaprak kartının küme merkezi (model uzayı): birleşik mesh'te o da taşınır
                    var u1 = i < sU1.Length ? sU1[i] : sV[i];
                    kU1.Add(agac ? M.MultiplyPoint3x4(u1) : u1);
                }
                for (int s = 0; s < km.ucgen.Length && s < mats.Length; s++)
                {
                    var mat = GeceIsiklari.Gunduz(mats[s]);
                    if (mat == null || km.ucgen[s] == null) continue;
                    if (mat.name.StartsWith("Pastel_Cam_")) mat = CamKovasi(mat, kova);
                    if (!kAlt.TryGetValue(mat, out var liste))
                    {
                        liste = kListeHavuzu.Count > 0 ? kListeHavuzu.Pop() : new List<int>();
                        kAlt[mat] = liste;
                        kMalzeme.Add(mat);
                    }
                    var ucg = km.ucgen[s];
                    for (int t = 0; t < ucg.Length; t++) liste.Add(taban + ucg[t]);
                }
            }

            var map = CityMap.I;
            foreach (var u in k.uyeler)
            {
                oran = Mathf.Max(oran, u.oran);
                var hs = u.holder.localScale;
                var tutucu = u.holder.parent.localToWorldMatrix *
                             Matrix4x4.TRS(u.holder.localPosition, u.holder.localRotation, new Vector3(hs.x, hs.y, u.boyCarpani));
                if (u.sanal != null)
                {
                    var sv = u.sanal;
                    var W0 = tutucu * Matrix4x4.TRS(sv.yerelPoz, sv.yerelRot, Vector3.one * sv.olcek);
                    bool karanlik = map != null && !map.IsUnlocked(sv.tile);
                    foreach (var (um, rel, orig) in sv.bilgi.uzak)
                    {
                        var W = W0 * rel;
                        var mats = (Material[])BoyaDizisi(orig, karanlik, sv.seed).Clone();
                        MevsimDizisi(mats, W.GetColumn(3));
                        ParcaEkle(um, W, mats, u.kova, sv.bilgi.agac);   // u157: ağaç da sanal
                    }
                    continue;
                }
                var tersH = u.holder.worldToLocalMatrix;
                foreach (var r in u.uzak)
                {
                    if (r == null) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    var m = mf != null ? mf.sharedMesh : null;
                    if (m == null || !m.isReadable) continue;
                    ParcaEkle(m, tutucu * tersH * r.localToWorldMatrix, r.sharedMaterials, u.kova, u.agac);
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
            if (HedefSehir.Acik) KumeGolgesi(k, go.transform);
            float zt = 0f; bool ilk = true;
            foreach (var u in k.uyeler)
                if (u.holder != null) { float z = u.holder.position.z; if (ilk || z < zt) { zt = z; ilk = false; } }
            k.zTaban = zt;
            KumeBas(k);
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
