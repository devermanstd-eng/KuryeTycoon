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
    ///  • Hız (24.12, hedef şehir): kümenin uzağa geçişi en büyük üyesine bağlı olduğu için içinde tek bir büyük yapı (hastane, okul, AVM;
    ///    <see cref="TekBoy"/>) olan küme bütün şehir görünümünde bile yakın sayılıyor, ~3.800 bina ve eşya tek tek çiziliyordu (16.900
    ///    çağrı). Büyük yapı artık kendi başına bir küme (Kume.tek): yalnız kendisi ayrıntılı kalır, komşuları birleşik çizilir.
    ///  • Hedef şehirde gündüz bütün yüzeyler aynı malzeme (tür köşede): hiç ışık yanmıyorken küme tek alt mesh'li düz modeliyle çizilir
    ///    (Kume.duz; aynı model gölgeyi de düşürür). Işık yanınca cam kovalı modele geçer; geometri aynı, görüntü değişmez.
    ///  • Köşe hesabı iş parçacıklarında (KumeIs.Hesapla); ana iş parçacığı yalnız kaynakları toplar ve mesh'i yükler.
    /// Karede en çok <see cref="KumeKareButcesiMs"/> ms kurulum ve <see cref="KumeGecisKare"/> küme geçişi.
    /// </summary>
    public partial class City3D
    {
        /// <summary>Küme kenarı (kare). 8 kare ≈ 80 m: kümede ~40–80 bina.</summary>
        const float KumeBoyu = 8f;
        const float KumeKareButcesiMs = 3f;
        const int KumeGecisKare = 6;
        const int CamKovaSayisi = 6;
        /// <summary>Hedef şehirde bu boydan (kare; 2 ≈ 28 m) büyük yapı kendi başına küme olur.</summary>
        const float TekBoy = 2f;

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
            public bool tek;                // tek büyük yapı: kumeler dizininde yok, yalnız listede
            public Vector3 merkez;          // birleşik modelin kökü (z = 0)
            public MeshRenderer duz;        // hedef şehir: gölge ve gündüz modeli (tek alt mesh; kilitli bina varsa iki)
            public Material[] duzTam, duzUzak;  // düz modelin malzemeleri: tamamı / yalnız kalın üçgenler (alt mesh sırasıyla)
            public bool ince;               // çok uzakta: ince üçgenler çizilmiyor
            public bool duzVar;             // düz model görüntü için de kullanılabilir (bütün malzemeler hedef şehrin)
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

        // KaynakAl okuma tamponları
        static readonly List<Vector3> tV = new List<Vector3>(), tN = new List<Vector3>(), tU1 = new List<Vector3>();
        static readonly List<Color32> tC = new List<Color32>();
        static readonly List<Vector4> tU0 = new List<Vector4>();
        static readonly List<int> tI = new List<int>();

        /// <summary>
        /// u161: kümeye giren kaynak mesh'in köşe verisi (bir kez okunur). Aynı şablonun uzak modeli yüzlerce kümede, yüzlerce üyede
        /// kullanılıyor; eskiden her üye için GetVertices / GetNormals / GetColors / GetUVs / GetTriangles yeniden kopyalanıyordu
        /// (yüklemede kümeler ~1–2 sn). Yükleme ekranı kapanınca (KumeOnbellekBirak) ve oyun sırasında yenilenecek küme kalmayınca
        /// bırakılır.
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
            kaynakOnbellek[m] = k;
            return k;
        }

        /// <summary>Yükleme ekranı kapanınca: kümelerin kaynak mesh önbelleği ve hesap tamponları bırakılır (bellek).</summary>
        public static void KumeOnbellekBirak() { kaynakOnbellek.Clear(); isHavuzu.Clear(); HedefSehir.TamponlariBirak(); }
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
            foreach (var m in hedefKova.Values) if (m != null) Destroy(m);
            hedefKova.Clear();
            malzemeBilgi.Clear();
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
            KumeyeEkle(holder, new KumeUye { holder = holder, lodlar = lodlar.ToArray(), uzak = uzak.ToArray(), oran = oran, agac = agac, boyCarpani = boyCarpani }, boy);
        }

        /// <summary>u159: atölye parkı mı (Bolge_park_..._atolye_...; kopyanın adı "(Clone)" ile biter).</summary>
        static bool ParkMi(string ad) => ad != null && ad.StartsWith("Bolge_park") && AtolyeAyari.AtolyeMi(ad);

        /// <summary>Üyeyi tutucusunun kümesine ekler (cam kovası tutucunun yerinden). boy: en büyük ölçüsü (kare).</summary>
        void KumeyeEkle(Transform holder, KumeUye uye, float boy)
        {
            var p = holder.position;
            if (HedefSehir.Acik && boy >= TekBoy)
            {
                var t = new Kume { tek = true, anahtar = new Vector2Int(Mathf.FloorToInt(p.x), Mathf.FloorToInt(p.y)), merkez = new Vector3(p.x, p.y, 0f), sonUye = Time.unscaledTime };
                uye.kova = -1;      // camları kendi üç grubunda kalır: gece yakın ve uzak modelin pencereleri aynı saatte yanar
                t.uyeler.Add(uye);
                kumeListe.Add(t);
                return;
            }
            var anahtar = new Vector2Int(Mathf.FloorToInt(p.x / KumeBoyu), Mathf.FloorToInt(p.y / KumeBoyu));
            if (!kumeler.TryGetValue(anahtar, out var k))
            {
                k = new Kume { anahtar = anahtar, merkez = new Vector3((anahtar.x + 0.5f) * KumeBoyu, (anahtar.y + 0.5f) * KumeBoyu, 0f) };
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
            foreach (var t in kumeListe) if (t.tek && Mathf.Abs(t.merkez.x - p.x) < 0.01f && Mathf.Abs(t.merkez.y - p.y) < 0.01f) t.kirli = true;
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
                // yükleme ekranında 48'lik demetler: kaynaklar burada toplanır, köşe hesabı bütün çekirdeklerde, mesh'ler yine burada
                int demet = AcilisHizli ? 48 : 1;
                kurulacak.Clear();
                foreach (var k in kumeListe)
                {
                    if (sw.Elapsed.TotalMilliseconds >= butceMs) break;
                    if (!k.kirli) continue;
                    if (kuruluyor && !AcilisHizli && k.mr != null && simdi - k.sonUye < 4f) continue;
                    kurulacak.Add(k);
                    if (kurulacak.Count >= demet) { KumeleriKur(kurulacak); kurulacak.Clear(); }
                    kurulan++;
                }
                if (kurulacak.Count > 0) { KumeleriKur(kurulacak); kurulacak.Clear(); }
                if (kurulan == 0 && !AcilisHizli && kaynakOnbellek.Count > 0) KumeOnbellekBirak();      // yenilenecek küme kalmadı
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

            // hiç ışık yanmıyorsa düz modeller (GeceIsiklari)
            bool duz = GeceIsiklari.HepsiGunduz;
            if (duz != kumeDuz)
            {
                kumeDuz = duz;
                foreach (var k in kumeListe) if (k.duzVar && k.uzakta) KumeGorunum(k);
            }

            // geçişler
            var cam = Camera.main;
            if (cam == null) return;
            GeometryUtility.CalculateFrustumPlanes(cam, kumePlanlar);
            var kamPos = cam.transform.position;
            float bias = Mathf.Max(0.01f, QualitySettings.lodBias);
            float tanCarpan = cam.orthographic ? 0f : 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            float pikselBirim = HedefCevre.PikselMetre(cam, 1f);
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
                if (k.duzUzak != null)
                {
                    float pm = cam.orthographic ? pikselBirim : pikselBirim * Mathf.Sqrt(b.SqrDistance(kamPos));
                    bool ince = pm > (k.ince ? HedefSehir.IncePiksel * 0.92f : HedefSehir.IncePiksel);
                    if (ince != k.ince) { k.ince = ince; k.duz.sharedMaterials = ince ? k.duzUzak : k.duzTam; }
                }
                bool uzak = !gorunur || (k.uzakta ? rel < 1f : rel < 0.85f);
                if (uzak == k.uzakta) continue;
                (uzak ? uzagaGecen : yakinaGecen).Add(k);
            }
            int butce = AcilisHizli ? int.MaxValue : KumeGecisKare * 5;     // tek büyük yapı beşte bir sayılır
            if (yakinaGecen.Count > 1) yakinaGecen.Sort(BuyukOnce);   // en büyük görünen önce
            foreach (var k in yakinaGecen)
            {
                if (butce <= 0) break;
                butce -= k.tek ? 1 : 5;
                // u150: sanal binası olan küme önce binalarını kurar (bu arada uzak modeliyle görünür), sonra yakına geçer
                if (SanalKalan(k) > 0) { if (g > 0.05f) SomutKuyrugaEkle(k); continue; }
                KumeDurum(k, false);
            }
            if (uzagaGecen.Count > 1) uzagaGecen.Sort(KucukOnce);     // en küçük / ekran dışı önce
            foreach (var k in uzagaGecen) { if (butce <= 0) break; butce -= k.tek ? 1 : 5; KumeDurum(k, true); }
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
            KumeGorunum(k);
        }

        static bool kumeDuz;
        static readonly List<Renderer> gorunumR = new List<Renderer>();
        static readonly List<Kume> kurulacak = new List<Kume>();
        static readonly System.Comparison<Kume> BuyukOnce = (a, c) => c.rel.CompareTo(a.rel), KucukOnce = (a, c) => a.rel.CompareTo(c.rel);

        /// <summary>Kümenin modellerini durumuna göre açar: birleşik model (kar kabuklarıyla) ya da hiç ışık yanmıyorken düz model.</summary>
        static void KumeGorunum(Kume k)
        {
            if (k.go == null) return;
            bool uzak = k.uzakta, duzle = uzak && k.duzVar && kumeDuz;
            k.go.GetComponentsInChildren(true, gorunumR);
            foreach (var r in gorunumR)
            {
                bool ac = r == k.duz ? uzak : uzak && !duzle;
                if (r.enabled != ac) r.enabled = ac;
            }
            gorunumR.Clear();
            if (k.duz == null) return;
            var golge = duzle ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            if (k.duz.shadowCastingMode != golge) k.duz.shadowCastingMode = golge;
        }

        static void KumeUyeDurum(KumeUye u, bool uzak)
        {
            if (u.lodlar == null) return;   // u150: kurulmamış sanal bina
            foreach (var go in u.lodlar)
                if (go != null && go.activeSelf == uzak) go.SetActive(!uzak);
        }

        // ---------------------------------------------------------------- kurulum

        /// <summary>Kümeye giren malzemenin bilgisi (ad her üye için yeniden okunmasın: her okuma çöp ayırır).</summary>
        struct MalzemeBilgi { public int cam; public bool hedef, kilitli; }      // cam: 0 cam değil, 1–3 Pastel_Cam_ / Cam2_ / Cam3_
        static readonly Dictionary<Material, MalzemeBilgi> malzemeBilgi = new Dictionary<Material, MalzemeBilgi>();
        static readonly Dictionary<(bool kilitli, int kova), Material> hedefKova = new Dictionary<(bool, int), Material>();

        static MalzemeBilgi Bilgi(Material m)
        {
            if (malzemeBilgi.TryGetValue(m, out var b)) return b;
            string ad = m.name;
            b.cam = ad.StartsWith("Pastel_Cam_", System.StringComparison.Ordinal) ? 1 : ad.StartsWith("Pastel_Cam2_", System.StringComparison.Ordinal) ? 2
                  : ad.StartsWith("Pastel_Cam3_", System.StringComparison.Ordinal) ? 3 : 0;
            b.hedef = HedefSehir.MalzemeMi(m);
            b.kilitli = m.HasProperty(KilitliId) && m.GetFloat(KilitliId) > 0.5f;
            malzemeBilgi[m] = b;
            return b;
        }

        sealed class KumeGrup { public Material mat; public MalzemeBilgi b; public int say, bas; }

        struct KumeParca
        {
            public KaynakMesh km; public Matrix4x4 M; public bool agac; public float cesit; public int kose;
            public int altBas, altSay;      // KumeIs.altlar'da
        }

        /// <summary>
        /// Bir kümenin birleştirme işi: önce ana iş parçacığında parçalar ve malzeme grupları toplanır, sonra <see cref="Hesapla"/> (herhangi
        /// bir iş parçacığı) köşeleri ve indeksleri yazar. Diziler büyüyerek yeniden kullanılır.
        /// </summary>
        sealed class KumeIs
        {
            public Kume k;
            public readonly List<KumeParca> parcalar = new List<KumeParca>();
            public readonly List<(int[] ucgen, int grup)> altlar = new List<(int[], int)>();
            public readonly List<KumeGrup> gruplar = new List<KumeGrup>();
            public readonly List<KumeGrup> sirali = new List<KumeGrup>();
            public int nV, nI;
            public float oran;
            public bool hedef;
            public Vector3[] v = new Vector3[0], n = new Vector3[0], u1;
            public Color32[] c = new Color32[0];
            public Vector4[] u0;
            public Vector2[] h0, h1;        // hedef şehir: iki sayı yeter
            public int[] t = new int[0];
            int[] yaz = new int[0];
            public int[] duzT = new int[0];                     // düz modelin üçgenleri: kalın açık, kalın kilitli, ince açık, ince kilitli
            public readonly int[] duzSay = new int[4];
            public Vector3 min, max;

            public void Temizle()
            {
                k = null; parcalar.Clear(); altlar.Clear(); gruplar.Clear(); sirali.Clear();
                nV = nI = 0; oran = 0f; hedef = true;
            }

            static void Buyut<T>(ref T[] d, int n) { if (d == null || d.Length < n) d = new T[Mathf.Max(n, d == null ? 0 : d.Length * 3 / 2)]; }

            public void Hesapla()
            {
                Buyut(ref v, nV); Buyut(ref n, nV); Buyut(ref c, nV); Buyut(ref t, nI); Buyut(ref yaz, gruplar.Count);
                if (hedef) { Buyut(ref h0, nV); Buyut(ref h1, nV); } else { Buyut(ref u0, nV); Buyut(ref u1, nV); }
                // gruplar sırayla: önce açık semtin hedef malzemeleri, sonra kilitlininkiler, sonra başkaları (düz model ardışık aralık kullansın)
                for (int s = 0; s < 3; s++)
                    foreach (var g in gruplar) if ((g.b.hedef ? g.b.kilitli ? 1 : 0 : 2) == s) sirali.Add(g);
                int bas = 0;
                foreach (var g in sirali) { g.bas = bas; bas += g.say; }
                for (int i = 0; i < gruplar.Count; i++) yaz[i] = gruplar[i].bas;

                min = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue);
                max = new Vector3(float.MinValue, float.MinValue, float.MinValue);
                foreach (var p in parcalar)
                {
                    var km = p.km; var M = p.M;
                    var MN = M.inverse.transpose;
                    Vector3[] sV = km.v, sN = km.n, sU1 = km.u1; var sC = km.c; var sU0 = km.u0;
                    for (int i = 0, o = p.kose; i < sV.Length; i++, o++)
                    {
                        var q = M.MultiplyPoint3x4(sV[i]);
                        v[o] = q;
                        if (q.x < min.x) min.x = q.x; if (q.x > max.x) max.x = q.x;
                        if (q.y < min.y) min.y = q.y; if (q.y > max.y) max.y = q.y;
                        if (q.z < min.z) min.z = q.z; if (q.z > max.z) max.z = q.z;
                        n[o] = i < sN.Length ? MN.MultiplyVector(sN[i]).normalized : Vector3.back;
                        var renk = i < sC.Length ? sC[i] : new Color32(255, 255, 255, 255);
                        if (p.agac) renk.a = 255;   // köşe animasyonu kapalı (model uzayına göre; birleşik mesh'te uzay farklı)
                        c[o] = renk;
                        var uv0 = i < sU0.Length ? sU0[i] : Vector4.zero;
                        // u79: ağaçta TEXCOORD1 yaprak kartının küme merkezi (model uzayı): birleşik mesh'te o da taşınır
                        var w1 = i < sU1.Length ? sU1[i] : sV[i];
                        if (p.agac) w1 = M.MultiplyPoint3x4(w1);
                        if (hedef) { h0[o] = new Vector2(uv0.x, uv0.y); h1[o] = new Vector2(w1.x, w1.y); }
                        else
                        {
                            if (renk.a == 255 && uv0.w == 0f) uv0.w = p.cesit;   // animasyonsuz köşede w boş (Pastel.shader: PastelKoseMevsim)
                            u0[o] = uv0; u1[o] = w1;
                        }
                    }
                    for (int a = p.altBas; a < p.altBas + p.altSay; a++)
                    {
                        var (ucg, grup) = altlar[a];
                        int o = yaz[grup];
                        for (int i = 0; i < ucg.Length; i++) t[o + i] = p.kose + ucg[i];
                        yaz[grup] = o + ucg.Length;
                    }
                }
                if (hedef) DuzUcgenler();
            }

            /// <summary>Bütün malzemeleri hedef şehrin olan kümede düz modelin dört dilimi (yarım pikselden ince üçgenler sonda).</summary>
            void DuzUcgenler()
            {
                Buyut(ref duzT, nI);
                int acik = 0, o = 0;
                foreach (var g in sirali) if (!g.b.kilitli) acik += g.say;
                for (int d = 0; d < 4; d++)
                {
                    int bas = (d & 1) == 0 ? 0 : acik, son = (d & 1) == 0 ? acik : nI, ilk = o;
                    for (int i = bas; i + 2 < son; i += 3)
                    {
                        int a = t[i], b = t[i + 1], c = t[i + 2];
                        if (HedefSehir.InceMi(v[a], v[b], v[c]) != (d >= 2)) continue;
                        duzT[o++] = a; duzT[o++] = b; duzT[o++] = c;
                    }
                    duzSay[d] = o - ilk;
                }
            }
        }

        static readonly List<KumeIs> isHavuzu = new List<KumeIs>();

        /// <summary>Kümeleri kurar: toplama ve yükleme burada, köşe hesabı birden çok kümede iş parçacıklarında.</summary>
        void KumeleriKur(List<Kume> liste)
        {
            int say = 0;
            foreach (var k in liste)
            {
                if (isHavuzu.Count <= say) isHavuzu.Add(new KumeIs());
                var ki = isHavuzu[say];
                ki.Temizle();
                if (KumeTopla(k, ki)) say++;
            }
            if (say == 0) return;
            if (say == 1) isHavuzu[0].Hesapla();
            else System.Threading.Tasks.Parallel.For(0, say, i => isHavuzu[i].Hesapla());
            for (int i = 0; i < say; i++) { KumeYukle(isHavuzu[i]); isHavuzu[i].Temizle(); }
        }

        /// <summary>Kümenin eski modelini siler, üyelerinin en uzak modellerini ve malzeme gruplarını toplar. Çizilecek bir şey yoksa false.</summary>
        bool KumeTopla(Kume k, KumeIs ki)
        {
            k.kirli = false;
            k.uyeler.RemoveAll(u => u.holder == null);
            if (k.go != null) Destroy(k.go);
            if (k.mesh != null) Destroy(k.mesh);
            if (k.golge != null) Destroy(k.golge);
            k.go = null; k.mr = null; k.mesh = null; k.golge = null; k.duz = null; k.duzVar = false; k.duzTam = k.duzUzak = null; k.ince = false;
            ki.k = k;
            var kaydir = Matrix4x4.Translate(new Vector3(-k.merkez.x, -k.merkez.y, 0f));

            // u150: kümenin modeli yükselme oranından bağımsız (g = 1) kurulur: tutucunun z ölçeği boy çarpanına alınır, küme kökü z'de
            // g ile ölçeklenir. Eskiden tutucunun o anki ölçeği g'ye bölünüyordu (2D haritada kurulamıyordu).
            void Parca(Mesh m, Matrix4x4 W, Material[] mats, bool mevsim, int kova, bool agac)
            {
                var km = KaynakAl(m);   // u161: köşe verisi mesh başına bir kez
                if (km.v.Length == 0) return;
                // u138: parçanın sonbahar çeşidi (City3D.SehirMevsimTak ile aynı formül): birleşik bitki malzemesi köşeden okur
                int cesit = Mathf.Abs(Mathf.RoundToInt(W.m03 * 3.1f) * 7 + Mathf.RoundToInt(W.m13 * 2.3f) * 13) % 3;
                var p = new KumeParca { km = km, M = kaydir * W, agac = agac, cesit = 1f + cesit, kose = ki.nV, altBas = ki.altlar.Count };
                for (int s = 0; s < km.ucgen.Length && s < mats.Length; s++)
                {
                    var mat = GeceIsiklari.Gunduz(mats[s]);
                    if (mat == null || km.ucgen[s] == null) continue;
                    if (mevsim) mat = SehirMalzemesi(mat, cesit);
                    var b = Bilgi(mat);
                    if (kova >= 0)
                    {
                        // hedef şehrin üç camı aynı malzeme: üçü de kovalara dağılır (bina başına yine üç ayrı kova)
                        if (b.hedef && b.cam > 0) { mat = HedefKovasi(mat, b.kilitli, (kova + (b.cam - 1) * 2) % CamKovaSayisi); b = Bilgi(mat); }
                        else if (b.cam == 1) { mat = CamKovasi(mat, kova); b = Bilgi(mat); }
                    }
                    int g = -1;
                    for (int i = 0; i < ki.gruplar.Count; i++) if (ReferenceEquals(ki.gruplar[i].mat, mat)) { g = i; break; }
                    if (g < 0) { g = ki.gruplar.Count; ki.gruplar.Add(new KumeGrup { mat = mat, b = b }); if (!b.hedef) ki.hedef = false; }
                    ki.gruplar[g].say += km.ucgen[s].Length;
                    ki.nI += km.ucgen[s].Length;
                    ki.altlar.Add((km.ucgen[s], g));
                    p.altSay++;
                }
                ki.nV += km.v.Length;
                ki.parcalar.Add(p);
            }

            var map = CityMap.I;
            foreach (var u in k.uyeler)
            {
                ki.oran = Mathf.Max(ki.oran, u.oran);
                var hs = u.holder.localScale;
                var tutucu = u.holder.parent.localToWorldMatrix *
                             Matrix4x4.TRS(u.holder.localPosition, u.holder.localRotation, new Vector3(hs.x, hs.y, u.boyCarpani));
                if (u.sanal != null)
                {
                    var sv = u.sanal;
                    var W0 = tutucu * Matrix4x4.TRS(sv.yerelPoz, sv.yerelRot, Vector3.one * sv.olcek);
                    bool karanlik = map != null && !map.IsUnlocked(sv.tile);
                    foreach (var (um, rel, orig) in sv.bilgi.uzak)
                        Parca(um, W0 * rel, BoyaDizisi(orig, karanlik, sv.seed), true, u.kova, sv.bilgi.agac);   // u157: ağaç da sanal
                    continue;
                }
                var tersH = u.holder.worldToLocalMatrix;
                foreach (var r in u.uzak)
                {
                    if (r == null) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    var m = mf != null ? mf.sharedMesh : null;
                    if (m == null || !m.isReadable) continue;
                    Parca(m, tutucu * tersH * r.localToWorldMatrix, r.sharedMaterials, false, u.kova, u.agac);
                }
            }
            if (ki.nV > 0 && ki.nI > 0) return true;
            if (k.uzakta) KumeDurum(k, false);
            return false;
        }

        static Mesh KumeMeshi(string ad, KumeIs ki)
        {
            var m = new Mesh { name = ad };
            if (ki.nV > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(ki.v, 0, ki.nV);
            m.SetNormals(ki.n, 0, ki.nV);
            return m;
        }

        static void KumeRenkleri(Mesh m, KumeIs ki)
        {
            m.SetColors(ki.c, 0, ki.nV);
            if (ki.hedef) { m.SetUVs(0, ki.h0, 0, ki.nV); m.SetUVs(1, ki.h1, 0, ki.nV); }
            else { m.SetUVs(0, ki.u0, 0, ki.nV); m.SetUVs(1, ki.u1, 0, ki.nV); }
        }

        /// <summary>Hesabı biten kümenin mesh'lerini ve nesnesini kurar.</summary>
        void KumeYukle(KumeIs ki)
        {
            var k = ki.k;
            var mesh = KumeMeshi($"Kume_{k.anahtar.x}_{k.anahtar.y}", ki);
            KumeRenkleri(mesh, ki);
            mesh.subMeshCount = ki.sirali.Count;
            var mats = new Material[ki.sirali.Count];
            for (int i = 0; i < mats.Length; i++) { var g = ki.sirali[i]; mats[i] = g.mat; mesh.SetTriangles(ki.t, g.bas, g.say, i, false); }
            mesh.RecalculateBounds();

            // ad "Küme" ile başlar: gece ışıkları kümeyi ayrı sayar; tek büyük yapı bina gibi yanar (GeceIsiklari.Kaydet)
            var go = new GameObject(k.tek ? "Büyük yapı" : $"Küme {k.anahtar.x},{k.anahtar.y}");
            go.transform.SetParent(kumeKoku, false);
            go.transform.localPosition = k.merkez;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterials = mats;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            mr.receiveShadows = true;
            mr.enabled = false;
            k.go = go; k.mr = mr; k.mesh = mesh;
            if (HedefSehir.Acik) KumeDuzModeli(k, ki, go.transform);
            float zt = 0f; bool ilk = true;
            foreach (var u in k.uyeler)
                if (u.holder != null) { float z = u.holder.position.z; if (ilk || z < zt) { zt = z; ilk = false; } }
            k.zTaban = zt;
            KumeBas(k);
            k.oran = Mathf.Max(ki.oran, 0.1f);
            k.sinir = new Bounds();
            k.sinir.SetMinMax(ki.min + k.merkez, ki.max + k.merkez);   // g = 1 hâlinde dünya sınırı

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

        /// <summary>
        /// u404: hedef şehirde küme ~11 malzemeli; gölge geçişi her katmanda malzeme başına bir çağrı yapıyordu. Gölgeyi bütün üçgenleri
        /// tek alt mesh'te toplayan kopya düşürür. Bütün malzemeler hedef şehrinse aynı kopya, hiç ışık yanmıyorken kümenin görüntüsü de
        /// olur (KumeGorunum): çağrı sayısı ~10'da bire iner. İşlemcideki kopyası bırakılır.
        /// </summary>
        void KumeDuzModeli(Kume k, KumeIs ki, Transform ust)
        {
            Material yapi = HedefSehir.YapiMalzemesi, kilitli = null;
            bool duzVar = ki.hedef && yapi != null && (ki.duzSay[1] + ki.duzSay[3] == 0 || KoseKilitli(yapi, out kilitli));
            var m = KumeMeshi("Kume_Duz", ki);
            Material[] mats;
            if (duzVar)
            {
                KumeRenkleri(m, ki);
                int say = 0, kalin = 0;
                for (int d = 0; d < 4; d++) if (ki.duzSay[d] > 0) { say++; if (d < 2) kalin++; }
                m.subMeshCount = say;
                mats = new Material[say];
                for (int d = 0, i = 0, bas = 0; d < 4; bas += ki.duzSay[d++])
                {
                    if (ki.duzSay[d] == 0) continue;
                    m.SetTriangles(ki.duzT, bas, ki.duzSay[d], i, false);
                    mats[i++] = (d & 1) == 0 ? yapi : kilitli;
                }
                if (kalin > 0 && kalin < say)
                {
                    k.duzTam = mats;
                    k.duzUzak = new Material[kalin];
                    System.Array.Copy(mats, k.duzUzak, kalin);
                }
            }
            else
            {
                m.SetTriangles(ki.t, 0, ki.nI, 0, false);
                mats = new[] { yapi != null ? yapi : ki.sirali[0].mat };
            }
            m.RecalculateBounds();
            m.UploadMeshData(true);
            var go = new GameObject("Golge");
            go.transform.SetParent(ust, false);
            go.AddComponent<MeshFilter>().sharedMesh = m;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterials = mats;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            r.receiveShadows = true;
            r.enabled = false;
            k.mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            k.golge = m; k.duz = r; k.duzVar = duzVar;
        }

        /// <summary>Hedef şehir camının kova malzemesi: bütün hedef camlar aynı değerlerde, kilitli semt ayrı.</summary>
        static Material HedefKovasi(Material m, bool kilitli, int kova)
        {
            if (hedefKova.TryGetValue((kilitli, kova), out var c) && c != null) return c;
            c = new Material(m) { name = ((kova % 3) == 0 ? "Pastel_Cam_" : (kova % 3) == 1 ? "Pastel_Cam2_" : "Pastel_Cam3_") + "Kose_Hedef" };
            hedefKova[(kilitli, kova)] = c;
            return c;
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
