using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Organik şehrin sokak donatıları (Blender: Tools/Blender/bolge_modelleri.py → Donati_*, Resources/SehirPaketi/Donatilar).
    ///  • Yol boyunca lambalar: eski şehirde, meydanda ve parkta döküm klasik lamba; diğer yerlerde modern lamba (caddede iki yanda).
    ///  • Lambaların arasında bölgeye göre: bank, çöp kutusu, ilan sütunu, saksı, posta kutusu, yangın musluğu, bisiklet parkı,
    ///    şarj istasyonu, trafo, reklam panosu, büfe ...
    ///  • Caddelerde aralıklı otobüs durakları; sokak uçlarında (kavşakta) DUR / yol ver levhası, cadde kavşaklarında trafik lambası.
    ///  • Kır yollarında ahşap elektrik direkleri, tarlalarda saman balyaları.
    /// Bütün donatılar malzeme başına tek mesh'te birleşir (binlerce parça tek tek çizilmesin). Lamba başları (YIsik_)
    /// GeceIsiklari tarafından bulunur ve geceleri yanar.
    /// Atölye donatıları (Pastel_ malzemeli) AtolyeBirlestirici ile birleşir: kalem çizgisi şeritlerinin öbür ucu ve çevre
    /// animasyonunun sabitleri de taşınır (asılı sepetler titreşir, flamalar ve bayraklar dalgalanır, çeşme suyu akar).
    /// Meydan ve parklarda ayrıca bayrak direği, güvercinler, içme çeşmesi; ana cadde lambalarının bir kısmı flamalı.
    /// Dünyada yukarı −Z; kare = 10 m. Donatılar metre ölçüsünde, Olcek ile küçültülür.
    /// </summary>
    public static class SokakDonatilari
    {
        const string Klasor = "SehirPaketi/Donatilar";
        const float Olcek = 0.1f;                    // 1 m → kare (biraz abartılı: üstten bakınca seçilsin)
        // Asfalt ve kaldırım genişliği yolun sınıfına göre: OrganikSehir3D.Asfalt / KaldirimGenisligi
        const float ZKaldirim = -0.003f;
        /// <summary>u138: donatı bölgesinin kenarı (kare) ve küçük donatıların gizlendiği ekran payı.</summary>
        const float Bolge = 24f;
        const float UzakPay = 0.3f;     // LOD çarpanı 1,25 ile: bütün şehir görünümünde (yere ~205) gizli, ~185'ten yakında görünür

        /// <summary>
        /// u258 (deneme, yeni görünüm): 0,3 → 0,55: donatılar yere ~105'ten uzakta gizli. Darboğaz ölçümü (15.12, M2, uzak açı,
        /// yere 125): ekrandaki donatılar 4,3 M üçgen ve 6 ms'ydi; o uzaklıkta bank ve çöp kutusu birer pikselden küçük.
        /// </summary>
        static float UzakPayDeger => GrafikKalitesi.UstKalite ? 0.55f : UzakPay;

        /// <summary>Gece yanan lamba başı malzemesi (GeceIsiklari tanır): uzaktan da çizilir.</summary>
        static bool IsikMalzemesi(Material m)
        {
            string n = m != null ? m.name : "";
            return n.StartsWith("YIsik") || n.StartsWith("PIsik") || n.StartsWith("Isik_") || n.StartsWith("Pastel_Isik") || n.StartsWith("TSari_isik");
        }

        class Tur
        {
            public readonly List<(Mesh mesh, int sub, Material mat, Matrix4x4 m)> parcalar = new List<(Mesh, int, Material, Matrix4x4)>();
            public float taban;      // döndürülmüş modelin en alt noktası (dünya z, ölçek 1)
        }

        static Dictionary<string, List<Tur>> turler;

        /// <summary>Yeni Play'de (alan yeniden yüklenmese de) donatı listesi yeniden kurulur: atölye donatıları Play bitince yok olur.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasiSifirla() { turler = null; }

        static void Yukle()
        {
            if (turler != null) return;
            turler = new Dictionary<string, List<Tur>>();
            var atolyeTur = new HashSet<string>();
            var duz = Quaternion.Euler(-90f, 0f, 0f);
            // Bina Atölyesi donatıları (Donati_bank_atolye_1) dosya değil: oyun çalışırken kurulan şablonlar (AtolyeUretici).
            // Klasörde eski kaydedilmiş atölye prefabı kaldıysa kullanılmaz.
            var adaylar = new List<GameObject>();
            // yalnız atölye şehrinde eski donatılar hiç kullanılmaz (her türün atölye modeli var)
            if (!(AtolyeAyari.YalnizAtolye && AtolyeAyari.Cevre))
                foreach (var eski in Resources.LoadAll<GameObject>(Klasor))
                    if (eski != null && !AtolyeAyari.AtolyeMi(eski.name)) adaylar.Add(eski);
            if (AtolyeAyari.Cevre) adaylar.AddRange(AtolyeUretici.Donatilar());
            foreach (var p in adaylar)
            {
                if (p == null || !p.name.StartsWith("Donati_")) continue;
                bool atolye = AtolyeAyari.AtolyeMi(p.name);
                // Donati_bank_2 → "bank"; Donati_bank_atolye_1 → "bank"
                string ad = p.name.Substring(7);
                int son = ad.LastIndexOf('_');
                if (son > 0 && int.TryParse(ad.Substring(son + 1), out _)) ad = ad.Substring(0, son);
                if (ad.EndsWith("_atolye")) ad = ad.Substring(0, ad.Length - 7);
                var t = new Tur();
                float enAlt = float.NegativeInfinity;
                var kok = p.transform.worldToLocalMatrix;
                foreach (var mf in p.GetComponentsInChildren<MeshFilter>(true))
                {
                    if (mf.sharedMesh == null) continue;
                    if (mf.transform.parent != null && mf.transform.parent.name == "LOD1") continue;
                    if (mf.name == "LOD1") continue;
                    var r = mf.GetComponent<MeshRenderer>();
                    if (r == null) continue;
                    var m = kok * mf.transform.localToWorldMatrix;
                    var mats = r.sharedMaterials;
                    for (int i = 0; i < mf.sharedMesh.subMeshCount && i < mats.Length; i++)
                        if (mats[i] != null) t.parcalar.Add((mf.sharedMesh, i, mats[i], m));
                    if (mf.sharedMesh.isReadable)
                    {
                        var dm = Matrix4x4.Rotate(duz) * m;
                        foreach (var v in mf.sharedMesh.vertices) enAlt = Mathf.Max(enAlt, dm.MultiplyPoint3x4(v).z);
                    }
                    else enAlt = Mathf.Max(enAlt, (Matrix4x4.Rotate(duz) * m).MultiplyPoint3x4(mf.sharedMesh.bounds.min).z);
                }
                if (t.parcalar.Count == 0) continue;
                t.taban = float.IsInfinity(enAlt) ? 0f : enAlt;
                if (!turler.TryGetValue(ad, out var l)) turler[ad] = l = new List<Tur>();
                // bir türün atölye modeli varsa o türde yalnız atölye modelleri kalır
                if (atolye && !atolyeTur.Contains(ad)) { l.Clear(); atolyeTur.Add(ad); }
                if (!atolye && atolyeTur.Contains(ad)) continue;
                l.Add(t);
            }
        }

        public static bool Var { get { Yukle(); return turler.Count > 0; } }

        // ------------------------------------------------------------------ yerleşim

        class Toplayici
        {
            public readonly Dictionary<Material, List<CombineInstance>> malzeme = new Dictionary<Material, List<CombineInstance>>();
            // u150: yerleşim arka planda; Unity nesnesine dokunan işler (CombineInstance.mesh, malzeme anahtarı) sonra ana iş parçacığında
            public readonly List<(Mesh mesh, int sub, Material mat, Matrix4x4 m)> kayit = new List<(Mesh, int, Material, Matrix4x4)>();
            public readonly Dictionary<Vector2Int, List<Vector3>> dolu = new Dictionary<Vector2Int, List<Vector3>>();   // (x, y, boşluk)
            public int adet;
        }

        static float R01(int a, int b, int c)
        {
            unchecked
            {
                uint h = (uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791);
                h ^= h >> 13; h *= 0x5bd1e995; h ^= h >> 15;
                return (h & 0xFFFF) / 65535f;
            }
        }

        /// <summary>Donatıyı koyar: p dünya noktası (x, y), bak: önünün baktığı yön (yol tarafı).</summary>
        static bool Koy(Toplayici top, string ad, Vector2 p, Vector2 bak, System.Random rng, float bosluk = 0.06f)
        {
            if (!turler.TryGetValue(ad, out var l) || l.Count == 0) return false;
            // Başka donatının dibine konmasın
            int hx = Mathf.FloorToInt(p.x * 2f), hy = Mathf.FloorToInt(p.y * 2f);
            for (int ix = hx - 1; ix <= hx + 1; ix++)
                for (int iy = hy - 1; iy <= hy + 1; iy++)
                    if (top.dolu.TryGetValue(new Vector2Int(ix, iy), out var ql))
                        foreach (var q in ql)
                            if ((new Vector2(q.x, q.y) - p).sqrMagnitude < (bosluk + q.z) * (bosluk + q.z)) return false;
            var t = l[rng.Next(l.Count)];
            float aci = Mathf.Atan2(-bak.x, bak.y) * Mathf.Rad2Deg;
            var rot = Quaternion.Euler(0f, 0f, aci) * Quaternion.Euler(-90f, 0f, 0f);
            var poz = new Vector3(p.x, p.y, ZKaldirim - t.taban * Olcek + Arazi.Z(p));
            var dunya = Matrix4x4.TRS(poz, rot, Vector3.one * Olcek);
            foreach (var (mesh, sub, mat, m) in t.parcalar) top.kayit.Add((mesh, sub, mat, dunya * m));
            var hk = new Vector2Int(hx, hy);
            if (!top.dolu.TryGetValue(hk, out var hl)) top.dolu[hk] = hl = new List<Vector3>();
            hl.Add(new Vector3(p.x, p.y, bosluk));
            top.adet++;
            return true;
        }

        // Yol çizgilerinin ızgara dizini: bir noktanın asfalt üstünde olup olmadığını hızlı bulmak için
        static Dictionary<Vector2Int, List<(Vector2 a, Vector2 b, float r)>> izgara;

        static void IzgaraKur()
        {
            izgara = new Dictionary<Vector2Int, List<(Vector2, Vector2, float)>>();
            foreach (var c in SehirPlani.Yollar)
            {
                if (c == null) continue;
                float r = OrganikSehir3D.Asfalt(c.Sinif) * 0.5f;
                for (int k = 0; k + 1 < c.Sayi; k++)
                {
                    Vector2 a = c[k], b = c[k + 1];
                    int x0 = Mathf.FloorToInt(Mathf.Min(a.x, b.x) - 1), x1 = Mathf.CeilToInt(Mathf.Max(a.x, b.x) + 1);
                    int y0 = Mathf.FloorToInt(Mathf.Min(a.y, b.y) - 1), y1 = Mathf.CeilToInt(Mathf.Max(a.y, b.y) + 1);
                    for (int x = x0; x <= x1; x++)
                        for (int y = y0; y <= y1; y++)
                        {
                            var key = new Vector2Int(x, y);
                            if (!izgara.TryGetValue(key, out var l)) izgara[key] = l = new List<(Vector2, Vector2, float)>();
                            l.Add((a, b, r));
                        }
                }
            }
        }

        /// <summary>Nokta herhangi bir yolun asfaltında (ya da paydan yakın) mı?</summary>
        static bool Asfaltta(Vector2 p, float pay)
        {
            if (!izgara.TryGetValue(new Vector2Int(Mathf.FloorToInt(p.x), Mathf.FloorToInt(p.y)), out var l)) return false;
            foreach (var (a, b, r) in l)
            {
                var d = b - a;
                float t = d.sqrMagnitude > 1e-8f ? Mathf.Clamp01(Vector2.Dot(p - a, d) / d.sqrMagnitude) : 0f;
                if ((a + d * t - p).sqrMagnitude < (r + pay) * (r + pay)) return true;
            }
            return false;
        }

        static Zone BolgeAt(Vector2 p) => CityMap.ZoneOf(new Vector2Int(Mathf.RoundToInt(p.x), Mathf.RoundToInt(p.y)));

        /// <summary>Kaldırımdaki nokta donatı alır mı: suda/köprüde değil, başka yolun asfaltında değil, bina arsasında değil.</summary>
        static bool Uygun(Vector2 p)
        {
            var t = new Vector2Int(Mathf.RoundToInt(p.x), Mathf.RoundToInt(p.y));
            if (CityMap.WaterAt(t.x, t.y) || CityMap.BridgeAt(t.x, t.y)) return false;
            if (Asfaltta(p, 0.025f)) return false;
            var z = CityMap.ZoneOf(t);
            // Bina karesine taşmasın: yol karesi, park, meydan, nehir kıyısı ya da kır
            return CityMap.RoadAt(t.x, t.y) || z == Zone.Park || z == Zone.Plaza || z == Zone.River || z == Zone.Country;
        }

        static string Lamba(Zone z, bool genis)
        {
            if (z == Zone.OldTown || z == Zone.Plaza || z == Zone.Park) return "lamba_klasik";
            return "lamba_modern";
        }

        /// <summary>Bölgeye göre lambalar arasına konacak donatı (null: boş).</summary>
        static string AraDonati(Zone z, float r)
        {
            (string, float)[] tablo;
            switch (z)
            {
                case Zone.OldTown:
                    tablo = new[] { ("bank", .13f), ("cop_kutusu", .14f), ("saksi", .13f), ("ilan_sutunu", .05f), ("posta_kutusu", .04f),
                                    ("bisiklet_park", .04f), ("yangin_musluk", .03f), ("bufe", .02f), ("cesme", .02f), ("baba", .04f), ("guvercin", .02f) }; break;
                case Zone.Mixed:
                    tablo = new[] { ("cop_kutusu", .17f), ("bank", .09f), ("bisiklet_park", .07f), ("posta_kutusu", .05f), ("yangin_musluk", .05f),
                                    ("saksi", .08f), ("sarj", .03f), ("ilan_sutunu", .03f), ("reklam_panosu", .02f), ("trafo", .03f), ("geri_donusum", .03f), ("bufe", .02f) }; break;
                case Zone.HighRise:
                    tablo = new[] { ("cop_kutusu", .15f), ("bank", .08f), ("bisiklet_park", .08f), ("sarj", .05f), ("saksi", .1f),
                                    ("reklam_panosu", .03f), ("trafo", .03f), ("geri_donusum", .03f) }; break;
                case Zone.Houses:
                    tablo = new[] { ("cop_kutusu", .05f), ("yangin_musluk", .05f), ("posta_kutusu", .03f), ("trafo", .03f), ("geri_donusum", .03f) }; break;
                case Zone.Campus:
                    tablo = new[] { ("bisiklet_park", .2f), ("bank", .14f), ("cop_kutusu", .12f), ("ilan_sutunu", .04f) }; break;
                case Zone.Warehouse:
                    tablo = new[] { ("trafo", .08f), ("yangin_musluk", .06f), ("reklam_panosu", .05f), ("geri_donusum", .03f) }; break;
                case Zone.Mall:
                    tablo = new[] { ("cop_kutusu", .1f), ("sarj", .1f), ("reklam_panosu", .06f), ("bisiklet_park", .05f), ("saksi", .05f) }; break;
                case Zone.Park:
                case Zone.River:
                    tablo = new[] { ("bank", .25f), ("cop_kutusu", .12f), ("cesme", .04f), ("bufe", .02f), ("saksi", .06f), ("guvercin", .04f), ("bayrak_diregi", .015f) }; break;
                case Zone.Plaza:
                    tablo = new[] { ("bank", .18f), ("saksi", .2f), ("baba", .1f), ("ilan_sutunu", .06f), ("bufe", .05f), ("guvercin", .06f), ("bayrak_diregi", .04f) }; break;
                default:
                    return null;
            }
            float t = 0f;
            foreach (var (ad, o) in tablo)
            {
                t += o;
                if (r < t) return ad;
            }
            return null;
        }

        // u142: donatılar açılışta tek seferde değil, oyun başladıktan sonra karede en çok ~AdimButceMs kurulur (yalnız süs;
        // açılış donmasının ~3 sn'si buydu). City3D.LateUpdate her karede Adim() çağırır; şehir yeniden kurulunca eskisi biter.
        static IEnumerator<bool> kurulum;
        const double AdimButceMs = 4.0;
        /// <summary>u143: kurulumun ilerlemesi 0–1 (yükleme ekranı). Kurulum yoksa 1.</summary>
        public static float Ilerleme => kurulum == null ? 1f : ilerleme;
        static float ilerleme;
        static readonly System.Diagnostics.Stopwatch toplamSw = new System.Diagnostics.Stopwatch();
        static int kurulumKare;

        /// <summary>Organik şehir donatılarını kurmaya başlar (parent: City3D kökü); asıl iş sonraki karelerde Adim() ile.</summary>
        public static void Kur(Transform parent, int tohum)
        {
            kurulum = null;
            kurulum = Kurulum(parent, tohum);
            ilerleme = 0f;
            toplamSw.Reset();
            kurulumKare = 0;
        }

        /// <summary>Bekleyen donatı kurulumunu sürdürür: karede en çok ~AdimButceMs.</summary>
        public static void Adim()
        {
            if (kurulum == null) return;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            toplamSw.Start();
            kurulumKare++;
            try
            {
                double butce = City3D.AcilisHizli ? City3D.AcilisButcesiMs : AdimButceMs;   // u143: yükleme ekranı açıkken karede daha çok (u152: 250)
                while (sw.Elapsed.TotalMilliseconds < butce)
                {
                    if (!kurulum.MoveNext()) { kurulum = null; break; }
                    if (!kurulum.Current) break;   // u143: arka plan hesabını bekliyor: bu karede sürdürme
                }
            }
            catch (System.Exception e)
            {
                kurulum = null;
                Debug.LogException(e);
            }
            toplamSw.Stop();
        }

        /// <summary>Kurulum sürüyor mu (Performans Ölçümü bekler).</summary>
        public static bool Kuruluyor => kurulum != null;

        static IEnumerator<bool> Kurulum(Transform parent, int tohum)
        {
            var sonuc = new List<GameObject>();
            Yukle();
            if (turler.Count == 0 || !SehirPlani.Aktif) yield break;
            IzgaraKur();
            yield return true;
            // u148: yerleşim yalnız hesap (plan, arazi, rastgele seçim; Unity nesnesine dokunmaz): arka plan iş parçacığında. Eskiden
            // ana iş parçacığında ~1,7 sn (yükleme ekranında). Sonuç aynı (tohumlu rastgele, aynı sıra).
            var top = new Toplayici();
            int w = CityMap.Width, h = CityMap.Height;
            // u150: tembel kurulan ortak önbellekler ve ayar burada (ana iş parçacığında) ısınır: arka planda Unity nesnesine
            // (ayar dosyası, nesne kimliği) dokunulursa editör "yalnız ana iş parçacığından" hatası veriyordu (u148, donatılar kurulmuyordu)
            CityMap.KenteUzaklik(Vector2.zero); CityMap.KirNehirYakin(Vector2.zero, 0.5f); CityMap.KirYoluYakin(Vector2.zero, 0.5f);
            Arazi.Z(0f, 0f);
            _ = AtolyeAyari.SehirYukseltisi;
            void Yerlestir()
            {
                var rng = new System.Random(tohum * 31 + 7);
    
                int yolNo = 0, yolSayi = Mathf.Max(1, SehirPlani.Yollar.Count);
                foreach (var c in SehirPlani.Yollar)
                {
                    ilerleme = 0.5f * (yolNo++ / (float)yolSayi);   // u143: yollar ilk yarı, birleştirme ikinci yarı
                    if (c == null || c.Sayi < 2) continue;
                    int sinif = c.Sinif;
                    bool araSokak = sinif == SehirPlani.AraSokak;
                    float yari = OrganikSehir3D.Asfalt(sinif) * 0.5f;
                    float ofs = yari + OrganikSehir3D.KaldirimGenisligi(sinif) * 0.55f;
                    // Ara sokakta (mews, geçit) yalnız seyrek lamba: dar kaldırıma bank, çöp kutusu, levha sığmaz
                    float lambaAra = c.genis ? 1.9f : araSokak ? 3.2f : 2.4f;
                    float durakSonra = 4f + (float)rng.NextDouble() * 6f;
                    float yol = 0f, sonrakiLamba = 0.8f + (float)rng.NextDouble(), sonrakiAra = 0.4f + (float)rng.NextDouble();
                    int lambaNo = 0;
                    for (int k = 0; k + 1 < c.Sayi; k++)
                    {
                        Vector2 a = c[k], b = c[k + 1];
                        float L = Vector2.Distance(a, b);
                        if (L < 1e-4f) continue;
                        var yon = (b - a) / L;
                        var sol = new Vector2(-yon.y, yon.x);
                        for (float d = 0f; d < L; d += 0.1f)
                        {
                            float s = yol + d;
                            var m = a + yon * d;
                            if (s >= sonrakiLamba)
                            {
                                sonrakiLamba = s + lambaAra;
                                lambaNo++;
                                // Sokakta lambalar bir sağda bir solda; caddede iki yanda karşılıklı
                                for (int taraf = -1; taraf <= 1; taraf += 2)
                                {
                                    if (!c.genis && (lambaNo % 2 == 0) != (taraf > 0)) continue;
                                    var p = m + sol * (ofs * taraf);
                                    if (!Uygun(p)) continue;
                                    Koy(top, Lamba(BolgeAt(p), c.genis), p, -sol * taraf, rng, 0.08f);
                                }
                            }
                            if (s >= sonrakiAra && !araSokak)
                            {
                                sonrakiAra = s + 0.38f + (float)rng.NextDouble() * 0.35f;
                                int taraf = rng.Next(2) == 0 ? -1 : 1;
                                var p = m + sol * (ofs * taraf);
                                if (!Uygun(p)) continue;
                                if (c.genis && s >= durakSonra)
                                {
                                    if (Koy(top, "durak", p, -sol * taraf, rng, 0.16f)) durakSonra = s + 9f + (float)rng.NextDouble() * 6f;
                                    continue;
                                }
                                var ad = AraDonati(BolgeAt(p), (float)rng.NextDouble() * 0.7f);
                                if (ad != null) Koy(top, ad, p, -sol * taraf, rng, ad == "bufe" || ad == "reklam_panosu" ? 0.14f : 0.07f);
                            }
                        }
                        yol += L;
                    }

                    // Sokak uçları: kavşağa yaklaşırken sağda levha; caddede trafik lambası
                    for (int uc = 0; uc < 2 && !araSokak; uc++)
                    {
                        Vector2 p0 = uc == 0 ? c[0] : c[c.Sayi - 1];
                        Vector2 p1 = uc == 0 ? c[1] : c[c.Sayi - 2];
                        var d = p1 - p0;
                        if (d.sqrMagnitude < 1e-6f) continue;
                        d.Normalize();
                        // uca doğru giden araç için sağ taraf
                        var gelis = -d;
                        var sag = new Vector2(gelis.y, -gelis.x);
                        var p = p0 + d * (yari + 0.35f) + sag * ofs;
                        if (!Uygun(p)) continue;
                        float r = (float)rng.NextDouble();
                        string ad = c.genis ? (r < 0.35f ? "trafik_lambasi" : r < 0.55f ? "isaret_yaya" : null)
                                            : (r < 0.3f ? "isaret_yol_ver" : r < 0.45f ? "isaret_dur" : r < 0.52f ? "isaret_park" : null);
                        if (ad != null) Koy(top, ad, p, gelis, rng, 0.06f);
                    }
                }

                // Kır yolları: elektrik direkleri (bir yanda), tarlalarda saman balyaları
                // Plan kırsalı veriyorsa yollar eğri çizgiler: ana ve ikincil yollar boyunca (köy yollarında yok) aralıklı direkler
                foreach (var c in SehirPlani.KirYollari)
                {
                    if (c == null || c.Sayi < 2 || c.Sinif >= SehirPlani.Sokak) continue;
                    float yari = OrganikSehir3D.KirAsfalt(c.Sinif) * 0.5f;
                    float yol = 0f, sonraki = 0.7f;
                    for (int k = 0; k + 1 < c.Sayi; k++)
                    {
                        Vector2 a = c[k], b = c[k + 1];
                        float L = Vector2.Distance(a, b);
                        if (L < 1e-4f) continue;
                        var yon = (b - a) / L;
                        var yan = new Vector2(-yon.y, yon.x);
                        while (sonraki <= yol + L)
                        {
                            var m = a + yon * (sonraki - yol);
                            sonraki += 2.2f;
                            var p = m + yan * (yari + 0.14f);
                            if (CityMap.KenteUzaklik(p) < 0.8f || CityMap.KirNehirYakin(p, 0.3f)) continue;
                            Koy(top, "elektrik_diregi", p, -yan, rng, 0.1f);
                            if (rng.NextDouble() < 0.12)
                            {
                                var q = m - yan * (0.9f + (float)rng.NextDouble() * 1.6f) + yon * (float)(rng.NextDouble() - 0.5);
                                if (!CityMap.KirYoluYakin(q, 0.5f) && CityMap.KenteUzaklik(q) > 1.5f)
                                    Koy(top, "saman_balyasi", q, new Vector2((float)rng.NextDouble() - 0.5f, 1f).normalized, rng, 0.25f);
                            }
                        }
                        yol += L;
                    }
                }
                if (!CityMap.KirPlanli)
                foreach (var r in CityMap.CountryRoads)
                {
                    var d = r.b - r.a;
                    float L = d.magnitude;
                    if (L < 0.5f) continue;
                    var yon = d / L;
                    var yan = new Vector2(-yon.y, yon.x);
                    for (float s = 0.7f; s < L; s += 2.2f)
                    {
                        var m = r.a + yon * s;
                        bool icerde = m.x > -0.5f && m.y > -0.5f && m.x < w - 0.5f && m.y < h - 0.5f;
                        // şehrin içi (plan kırsalı veriyorsa: dikdörtgenin içindeki kır kareleri şehir sayılmaz, direk dikilir)
                        if (icerde && CityMap.InCity(Mathf.RoundToInt(m.x), Mathf.RoundToInt(m.y))) continue;
                        var p = m + yan * 0.42f;
                        if (Asfaltta(p, 0.05f)) continue;
                        Koy(top, "elektrik_diregi", p, -yan, rng, 0.1f);
                        if (rng.NextDouble() < 0.12)
                        {
                            var q = m - yan * (0.9f + (float)rng.NextDouble() * 1.6f) + yon * (float)(rng.NextDouble() - 0.5);
                            if (!CityMap.KirYoluYakin(q, 0.5f)) Koy(top, "saman_balyasi", q, new Vector2((float)rng.NextDouble() - 0.5f, 1f).normalized, rng, 0.25f);
                        }
                    }
                }

            }
            var yerlesim = System.Threading.Tasks.Task.Run(Yerlestir);
            while (!yerlesim.IsCompleted) yield return false;   // arka planı bekle (karede iş yok)
            if (yerlesim.IsFaulted) throw yerlesim.Exception.InnerException ?? yerlesim.Exception;
            if (parent == null) yield break;
            foreach (var (mesh, sub, mat, m) in top.kayit)
            {
                if (!top.malzeme.TryGetValue(mat, out var ci)) top.malzeme[mat] = ci = new List<CombineInstance>();
                ci.Add(new CombineInstance { mesh = mesh, subMeshIndex = sub, transform = m });
            }
            top.kayit.Clear();
            ilerleme = 0.5f;

            // u138: bölgelere ayır (Bolge × Bolge kare): eskiden her malzeme bütün şehri kaplayan tek mesh'ti, kamera yakındayken
            // de ~3 milyon üçgenin hepsi çiziliyordu (ekran kartında ~1,5 ms). Bölge mesh'i ekran dışındaysa çizilmez; uzaktan
            // (bölge ekranın %UzakPay'ından küçükken) küçük donatılar gizlenir, lamba başları (gece ışıkları) hep kalır.
            var bolgeler = new Dictionary<(Material, Vector2Int), List<CombineInstance>>();
            foreach (var kv in top.malzeme)
                foreach (var kopya in kv.Value)
                {
                    Vector3 yer = kopya.transform.GetColumn(3);
                    var b = new Vector2Int(Mathf.FloorToInt(yer.x / Bolge), Mathf.FloorToInt(yer.y / Bolge));
                    if (!bolgeler.TryGetValue((kv.Key, b), out var l)) bolgeler[(kv.Key, b)] = l = new List<CombineInstance>();
                    l.Add(kopya);
                }
            var bolgeKok = new Dictionary<Vector2Int, Transform>();
            var bolgeUzak = new Dictionary<Vector2Int, List<Renderer>>();
            Transform BolgeKoku(Vector2Int b)
            {
                if (bolgeKok.TryGetValue(b, out var t)) return t;
                t = new GameObject($"Donatılar · bölge {b.x},{b.y}").transform;
                t.SetParent(parent, false);
                bolgeKok[b] = t;
                bolgeUzak[b] = new List<Renderer>();
                return t;
            }

            // Birleştir: bölge ve malzeme başına tek mesh (65 bin köşeyi aşarsa parçalara böl)
            double yerlesimMs = toplamSw.Elapsed.TotalMilliseconds;   // u143: yerleşim / birleştirme payı (Console)
            // u143: atölye donatılarının birleştirme hesabı bütün çekirdeklerde (AtolyeBirlestirici.Hesapla); ana iş parçacığında
            // yalnız kaynak mesh'lerin okunması (önce) ve Mesh / nesne kurulumu (sonra). Eskiden ~3,9 sn ana iş parçacığındaydı.
            var hazirliklar = new Dictionary<(Material, Vector2Int), AtolyeBirlestirici.Hazirlik>();
            foreach (var kv in bolgeler)
            {
                var malz = kv.Key.Item1;
                if (!malz.name.StartsWith("Pastel_")) continue;
                var ornekler = new List<AtolyeBirlestirici.Ornek>(kv.Value.Count);
                foreach (var kopya in kv.Value)
                {
                    Vector3 yer = kopya.transform.GetColumn(3);
                    ornekler.Add(new AtolyeBirlestirici.Ornek { mesh = kopya.mesh, sub = kopya.subMeshIndex, m = kopya.transform,
                        faz = R01(Mathf.RoundToInt(yer.x * 53f), Mathf.RoundToInt(yer.y * 53f), 5) * 6.2832f });
                }
                hazirliklar[kv.Key] = AtolyeBirlestirici.Hazirla(malz, ornekler, Olcek);
                yield return true;
            }
            var anahtarlar = new List<(Material, Vector2Int)>(hazirliklar.Keys);
            var sonuclar = new AtolyeBirlestirici.Sonuc[anahtarlar.Count];
            var gorev = System.Threading.Tasks.Task.Run(() =>
                System.Threading.Tasks.Parallel.For(0, anahtarlar.Count, i => { sonuclar[i] = AtolyeBirlestirici.Hesapla(hazirliklar[anahtarlar[i]]); }));
            while (!gorev.IsCompleted) yield return false;   // bekle (Adim bu karede durur)
            if (gorev.IsFaulted) Debug.LogException(gorev.Exception);
            var hesaplar = new Dictionary<(Material, Vector2Int), AtolyeBirlestirici.Sonuc>();
            for (int i = 0; i < anahtarlar.Count; i++) hesaplar[anahtarlar[i]] = sonuclar[i];
            int bolgeNo = 0;
            foreach (var kv in bolgeler)
            {
                ilerleme = 0.5f + 0.5f * (bolgeNo++ / (float)Mathf.Max(1, bolgeler.Count));
                yield return true;
                if (parent == null) yield break;
                var liste = kv.Value;
                var malz = kv.Key.Item1;
                var bk = BolgeKoku(kv.Key.Item2);
                int sonuc0 = sonuc.Count;
                if (malz.name.StartsWith("Pastel_"))
                {
                    // Atölye donatıları: kalem çizgisinin öbür ucu ve animasyon sabitleri de taşınmalı (AtolyeBirlestirici)
                    if (hesaplar.TryGetValue(kv.Key, out var hesap) && hesap != null)
                        sonuc.AddRange(AtolyeBirlestirici.Kur(bk, Dil.L("Donatılar · ") + malz.name, malz, hesap, Olcek, true));
                }
                else
                {
                int bas = 0;
                while (bas < liste.Count)
                {
                    int kose = 0, son = bas;
                    while (son < liste.Count && kose < 400000)
                    {
                        kose += liste[son].mesh.vertexCount;
                        son++;
                    }
                    var parca = liste.GetRange(bas, son - bas).ToArray();
                    var mesh = new Mesh { name = "Donatilar_" + malz.name, indexFormat = IndexFormat.UInt32 };
                    mesh.CombineMeshes(parca, true, true);
                    mesh.RecalculateBounds();
                    var go = new GameObject("Donatılar · " + malz.name);
                    go.transform.SetParent(bk, false);
                    go.AddComponent<MeshFilter>().sharedMesh = mesh;
                    var mr = go.AddComponent<MeshRenderer>();
                    mr.sharedMaterial = malz;
                    mr.shadowCastingMode = ShadowCastingMode.On;
                    mr.receiveShadows = true;
                    sonuc.Add(go);
                    bas = son;
                }
                }
                // u142: kurulum oyun başladıktan sonra bittiği için gece ışıkları yeni parçaları ayrıca öğrenir
                if (GeceIsiklari.I != null)
                    for (int i = sonuc0; i < sonuc.Count; i++)
                        if (sonuc[i] != null)
                            foreach (var r in sonuc[i].GetComponentsInChildren<Renderer>(true)) GeceIsiklari.I.KumeEkle(r);
                // lamba başları (gece ışıkları) uzakta da görünür; gerisi uzaktan gizlenir
                if (!IsikMalzemesi(malz))
                    for (int i = sonuc0; i < sonuc.Count; i++)
                        if (sonuc[i] != null) bolgeUzak[kv.Key.Item2].AddRange(sonuc[i].GetComponentsInChildren<Renderer>(true));
            }
            foreach (var kv in bolgeUzak)
            {
                if (kv.Value.Count == 0) continue;
                var lg = bolgeKok[kv.Key].gameObject.AddComponent<LODGroup>();
                lg.SetLODs(new[] { new LOD(UzakPayDeger, kv.Value.ToArray()) });
                lg.RecalculateBounds();
            }
            AtolyeBirlestirici.Bosalt();
            Debug.Log($"Kurye Tycoon · sokak donatıları: {top.adet} parça, {sonuc.Count} birleşik mesh " +
                      Dil.F("(u142: {0} karede, toplam {1:0} ms; yerleşim {2:0} ms)", kurulumKare, toplamSw.Elapsed.TotalMilliseconds, yerlesimMs));
        }
    }
}
