using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>Hedef şehrin küçük ikili dosyaları (hedef_ray, hedef_yikama): imzayı denetler; dosya yoksa null (sessiz).</summary>
    public static class HedefVeri
    {
        /// <summary>Resources/YeniSehir/ad.bytes. Gövde 4. bayttan başlar. gzip'li dosya da, ters yazılmış int32 imza ('RAY1') da kabul.</summary>
        public static byte[] Oku(string ad, string imza)
        {
            var ta = Resources.Load<TextAsset>("YeniSehir/" + ad);
            if (ta == null) return null;
            var b = ta.bytes;
            Resources.UnloadAsset(ta);
            if (b.Length > 2 && b[0] == 0x1f && b[1] == 0x8b)
            {
                using (var giris = new MemoryStream(b))
                using (var ac = new GZipStream(giris, CompressionMode.Decompress))
                using (var cikis = new MemoryStream())
                {
                    ac.CopyTo(cikis);
                    b = cikis.ToArray();
                }
            }
            if (b.Length < 8) throw new Exception("boş");
            bool duz = true, ters = true;
            for (int i = 0; i < 4; i++) { duz &= b[i] == imza[i]; ters &= b[i] == imza[3 - i]; }
            if (!duz && !ters) throw new Exception("imza");
            return b;
        }

        public static bool Sonlu(float f) => !float.IsNaN(f) && !float.IsInfinity(f);
    }

    /// <summary>
    /// Raylı taşıtlar (yalnız görüntü: kurye, sipariş, denge ve kayıt bilmez): hızlı tren, banliyö, yük treni ve tramvay.
    ///
    /// Veri: Resources/YeniSehir/hedef_ray.bytes; yoksa ya da bozuksa sistem kapalı kalır. Küçük uçlu, sıkıştırılmamış (gzip de olur):
    ///   int32 'RAY1', int32 hat sayısı; her hat: int32 tur (0 ana demiryolu, 1 tramvay), int32 kapalı döngü mü,
    ///   int32 n, n × {float x, z, y metre} (~4 m arayla; y ray üstü), int32 m, m × {float s, float bekleme sn, int32 tur},
    ///   int32 g, g × {float s, int32 düğüm} (yolu kestiği yerler; düğüm = trafik ağının düğüm numarası, HedefTrafik Yol.dug).
    ///   s: hattın başından metre; durakta trenin ORTASI s'ye gelir. Durak turu 1: hızlı tren de durur (hatta hiç 1 yoksa hepsinde durur).
    ///   y zeminden yükseklik (hedef çevre ve trafik gibi) ya da mutlak olabilir: hangisi araziye daha yakın duruyorsa o kabul edilir.
    /// Şablonlar hedef_sehir.bytes'tan adla (ul_hizli_burun, ul_hizli_ara, ul_banliyo, ul_yuk, ul_tramvay_on, ul_tramvay_ara; sonunda
    /// "_00" gibi çeşit numarası olabilir). Bulunmayan dizi hiç sefer yapmaz.
    ///
    /// Sefer: kapalı döngüde trenler aynı yönde, aralarında boşlukla döner. Açık hatta aynı anda tek tren vardır (tek hat, çakışma yok):
    /// ucunda durak olan uçta döner, olmayan uçtan haritayı terk eder; bir süre sonra herhangi bir açık uçtan yenisi girer.
    /// Geçit: tren yaklaşırken <see cref="GecitKapali"/> doğru olur (HedefTrafik araçları durdurur). Tramvay kavşakta araç varsa bekler.
    /// </summary>
    public class HedefRay : MonoBehaviour
    {
        const float M = 14f;                 // 1 kare = 14 m; bu dosyadaki uzunluk ve hızlar METRE
        const float Ara = 0.55f;             // vagonlar arası boşluk (m)
        const float AnaOnSure = 13f, AnaOnYol = 45f;             // ana hat geçidi trenden bu kadar önce kapanır (sn, m)
        const float TramvayOnSure = 4.5f, TramvayOnYol = 14f;
        const float GecitPay = 7f;           // geçidin s'sinden iki yana, trenin temizlemesi gereken yol (m)

        // ---------------------------------------------------------------- veri

        struct Durak { public float s, bekleme; public int tur; }
        struct Gecit { public float s; public int dugum; }

        class Hat
        {
            public bool tramvay, kapali;
            public Vector3[] ham;            // x, y (kare), z: verideki yükseklik (m)
            public Vector3[] p;              // dünya
            public float[] a, vk;            // yay uzunluğu (m), kurbun izin verdiği hız (m/sn)
            public float L;
            public Durak[] durak;
            public Gecit[] gecit;
            public bool basUc, sonUc;        // açık hatta uçta durak var: tren orada döner
            public bool ozelDurak;           // tur 1 durak var: hızlı tren yalnız onlarda durur
            public float bekle;              // boş açık hatta yeni sefere kalan (sn)
            public readonly List<Tren> trenler = new List<Tren>();
        }

        enum Tur { Hizli, Banliyo, Yuk, Tramvay }

        class Vagon { public Transform t; public float ofs, boji; public bool ters; }

        class Tren
        {
            public Tur tur;
            public Transform kok;
            public readonly List<Vagon> vagonlar = new List<Vagon>();
            public float yari, c, v, yon = 1f;       // yarı boy (m), ortasının s'si, hız, gidiş yönü (±1)
            public float bekle;                       // durakta kalan (sn)
            public int sonDurak = -1;
            public float gecitBekle;                  // tramvay kavşakta araç bekliyor (sn)
            public bool gorunur = true;
            public Transform huzme;
            public readonly List<Renderer> cizer = new List<Renderer>();
            public readonly List<Material[]> gunduz = new List<Material[]>();
            public bool gece;
        }

        static readonly float[] Hiz = { 38f, 23f, 16f, 11.5f };          // m/sn
        static readonly float[] Ivme = { 0.55f, 0.85f, 0.25f, 1.05f };
        static readonly float[] Fren = { 0.70f, 0.95f, 0.40f, 1.25f };

        static HedefRay ornek;
        static readonly HashSet<int> kapali = new HashSet<int>();

        /// <summary>Raylı taşıtlar kurulu mu.</summary>
        public static bool Var => ornek != null && ornek.hatlar != null;

        /// <summary>
        /// Trafik ağının bu düğümünden tren ya da tramvay geçiyor (ya da geçmek üzere): araç kavşağa / geçide girmemeli.
        /// Veri yoksa hep false. HedefTrafik kavşağa girmeden önce sorar.
        /// </summary>
        public static bool GecitKapali(int dugum) => kapali.Count > 0 && kapali.Contains(dugum);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { ornek = null; kapali.Clear(); }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (ornek != null) return;
            var go = new GameObject("Raylı taşıtlar");
            DontDestroyOnLoad(go);
            go.AddComponent<HedefRay>();
        }

        Hat[] hatlar;
        Transform kok;
        System.Random rng;
        readonly Plane[] duzlemler = new Plane[6];
        Material huzmeMat;
        Mesh huzmeMesh;

        void Awake() { ornek = this; City3D.Built += Kur; }

        void Start()
        {
            if (City3D.I != null && City3D.I.Root != null && City3D.I.Root.childCount > 0) Kur();     // şehir bizden önce kurulduysa
        }

        void OnDestroy()
        {
            City3D.Built -= Kur;
            Kaldir();
            if (huzmeMat != null) Destroy(huzmeMat);
            if (huzmeMesh != null) Destroy(huzmeMesh);
            foreach (var m in geceMat.Values) if (m != null) Destroy(m);
            geceMat.Clear();
            if (ornek == this) ornek = null;
        }

        void Kaldir()
        {
            if (kok != null) Destroy(kok.gameObject);
            kok = null; hatlar = null; kuruluSehir = null;
            kapali.Clear();
        }

        Transform kuruluSehir;

        /// <summary>Şehir kurulunca (City3D.Built her küme değişiminde de gelir: aynı şehirde bir şey yapmaz).</summary>
        void Kur()
        {
            var sehir = City3D.I != null ? City3D.I.Root : null;
            if (sehir != null && sehir == kuruluSehir && HedefSehir.Acik) return;
            Kaldir();
            kuruluSehir = sehir;
            if (sehir == null || !HedefSehir.Acik) return;
            Hat[] h;
            try { h = Oku(); }
            catch (Exception e) { Debug.Log("Kurye Tycoon · raylı taşıtlar kapalı: hedef_ray.bytes okunamadı (" + e.Message + ")"); return; }
            if (h == null || h.Length == 0) return;
            rng = new System.Random(4711);
            kok = new GameObject("Trenler ve tramvaylar").transform;
            kok.SetParent(transform, false);
            hatlar = h;
            Yukseklik();
            SablonBul();
            int n = 0;
            foreach (var hat in hatlar)
            {
                HatHazirla(hat);
                n += IlkSeferler(hat);
            }
            Debug.Log($"Kurye Tycoon · raylı taşıtlar: {hatlar.Length} hat, {n} tren / tramvay");
        }

        static Hat[] Oku()
        {
            var b = HedefVeri.Oku("hedef_ray", "RAY1");
            if (b == null) return null;
            int q = 4;
            int I() { int v = BitConverter.ToInt32(b, q); q += 4; return v; }
            float F()
            {
                float v = BitConverter.ToSingle(b, q); q += 4;
                if (!HedefVeri.Sonlu(v)) throw new Exception("sayı");
                return v;
            }
            int Say(int boy)
            {
                int n = I();
                if (n < 0 || (long)n * boy > b.Length - q) throw new Exception("adet");
                return n;
            }
            var l = new List<Hat>();
            int hs = Say(20);
            for (int i = 0; i < hs; i++)
            {
                var h = new Hat { tramvay = I() == 1, kapali = I() != 0 };
                h.ham = new Vector3[Say(12)];
                for (int k = 0; k < h.ham.Length; k++) { float x = F() / M, z = F() / M; h.ham[k] = new Vector3(x, z, F()); }
                h.durak = new Durak[Say(12)];
                for (int k = 0; k < h.durak.Length; k++) { h.durak[k].s = F(); h.durak[k].bekleme = Mathf.Clamp(F(), 0f, 600f); h.durak[k].tur = I(); }
                h.gecit = new Gecit[Say(8)];
                for (int k = 0; k < h.gecit.Length; k++) { h.gecit[k].s = F(); h.gecit[k].dugum = I(); }
                if (h.ham.Length >= 2) l.Add(h);
            }
            if (q != b.Length) throw new Exception("boy");
            return l.ToArray();
        }

        /// <summary>Verideki y zeminden mi mutlak mı: iki yorumdan rayı araziye yakın tutan seçilir (düz arazide ikisi aynıdır).</summary>
        void Yukseklik()
        {
            double goreli = 0, mutlak = 0;
            foreach (var h in hatlar)
                foreach (var p in h.ham)
                {
                    float zemin = Mathf.Max(0f, -Arazi.Z(p.x, p.y)) * M;
                    goreli += Mathf.Abs(p.z);
                    mutlak += Mathf.Abs(p.z - zemin);
                }
            bool mut = mutlak < goreli;
            foreach (var h in hatlar)
            {
                // kapalı döngüde son nokta ilkin aynısı değilse halka kapatılır
                int n = h.ham.Length;
                bool ekle = h.kapali && ((Vector2)h.ham[0] - (Vector2)h.ham[n - 1]).magnitude * M > 0.05f;
                h.p = new Vector3[ekle ? n + 1 : n];
                for (int i = 0; i < h.p.Length; i++)
                {
                    var p = h.ham[i % n];
                    float z = mut ? 0f : Mathf.Min(0f, Arazi.Z(p.x, p.y));      // nehir yatağına çökmez (HedefSehir.MeshOku ile aynı)
                    h.p[i] = new Vector3(p.x, p.y, z - p.z / M);
                }
                h.ham = null;
            }
        }

        static float Mod(float s, float L) { s %= L; return s < 0f ? s + L : s; }

        static void HatHazirla(Hat h)
        {
            int n = h.p.Length;
            h.a = new float[n];
            for (int i = 1; i < n; i++) h.a[i] = h.a[i - 1] + (h.p[i] - h.p[i - 1]).magnitude * M;
            h.L = Mathf.Max(0.1f, h.a[n - 1]);
            // kurp: ~12 m aralıklı üç noktanın çemberi
            h.vk = new float[n];
            float ay = h.tramvay ? 0.95f : 1.15f;       // yanal ivme (m/sn²)
            for (int i = 0; i < n; i++)
            {
                Vector2 a = Nokta(h, h.a[i] - 12f), b = h.p[i], c = Nokta(h, h.a[i] + 12f);
                float alan = Mathf.Abs((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)) * 2f;
                float r = alan < 1e-7f ? 1e6f : (b - a).magnitude * (c - b).magnitude * (c - a).magnitude / alan * M;
                h.vk[i] = Mathf.Clamp(Mathf.Sqrt(ay * r), h.tramvay ? 3.5f : 8f, 99f);
            }
            for (int i = 0; i < h.durak.Length; i++)
            {
                h.durak[i].s = h.kapali ? Mod(h.durak[i].s, h.L) : Mathf.Clamp(h.durak[i].s, 0f, h.L);
                if (h.durak[i].tur == 1) h.ozelDurak = true;
            }
            Array.Sort(h.durak, (x, y) => x.s.CompareTo(y.s));
            for (int i = 0; i < h.gecit.Length; i++) if (h.kapali) h.gecit[i].s = Mod(h.gecit[i].s, h.L);
        }

        /// <summary>s'deki nokta (dünya). Açık hattın ucundan ötesi son yönde uzar.</summary>
        static Vector3 Nokta(Hat h, float s)
        {
            var a = h.a; int n = a.Length;
            if (h.kapali) s = Mod(s, h.L);
            int lo = 1, hi = n - 1;
            while (lo < hi) { int o = (lo + hi) >> 1; if (a[o] < s) lo = o + 1; else hi = o; }
            float l = a[lo] - a[lo - 1];
            return Vector3.LerpUnclamped(h.p[lo - 1], h.p[lo], l > 1e-5f ? (s - a[lo - 1]) / l : 0f);
        }

        static float KurpHizi(Hat h, float s)
        {
            if (h.kapali) s = Mod(s, h.L);
            int k = Array.BinarySearch(h.a, s);
            if (k < 0) k = ~k;
            return h.vk[Mathf.Clamp(k, 0, h.vk.Length - 1)];
        }

        // ---------------------------------------------------------------- diziler

        readonly Dictionary<string, List<int>> sablon = new Dictionary<string, List<int>>();

        void SablonBul()
        {
            sablon.Clear();
            for (int i = 0; ; i++)
            {
                var s = HedefSehir.SablonBilgisi(i);
                if (s == null) break;
                if (!s.ad.StartsWith("ul_", StringComparison.Ordinal)) continue;
                string ad = s.ad;
                int k = ad.Length;
                while (k > 0 && char.IsDigit(ad[k - 1])) k--;
                if (k < ad.Length && k > 1 && ad[k - 1] == '_') ad = ad.Substring(0, k - 1);      // "_00" çeşit numarası
                if (!sablon.TryGetValue(ad, out var l)) sablon[ad] = l = new List<int>();
                l.Add(i);
            }
        }

        List<int> Bul(string ad) => sablon.TryGetValue(ad, out var l) ? l : null;
        bool Olur(Tur t) => t == Tur.Hizli ? Bul("ul_hizli_burun") != null : t == Tur.Banliyo ? Bul("ul_banliyo") != null
                          : t == Tur.Yuk ? Bul("ul_yuk") != null || Bul("ul_yuk_lok") != null : Bul("ul_tramvay_on") != null;

        /// <summary>Dizinin şablonları önden arkaya; ters: burnu geriye bakar.</summary>
        List<(int sablon, bool ters)> Dizi(Tur t)
        {
            var d = new List<(int, bool)>();
            int Sec(List<int> l) => l[rng.Next(l.Count)];
            if (t == Tur.Hizli || t == Tur.Tramvay)
            {
                var on = Bul(t == Tur.Hizli ? "ul_hizli_burun" : "ul_tramvay_on");
                var ara = Bul(t == Tur.Hizli ? "ul_hizli_ara" : "ul_tramvay_ara");
                int k = rng.Next(on.Count);                 // aynı boya şeması: burun ve ara aynı çeşit
                d.Add((on[k], false));
                if (ara != null) for (int i = 0; i < (t == Tur.Hizli ? 6 : 3); i++) d.Add((ara[k % ara.Count], false));
                d.Add((on[k], true));
            }
            else if (t == Tur.Banliyo)
            {
                int k = Sec(Bul("ul_banliyo"));
                d.Add((k, false)); d.Add((k, false)); d.Add((k, true));
            }
            else
            {
                // lokomotif: "ul_yuk_lok" varsa o, yoksa ul_yuk'un ilk çeşidi; vagonlar kalan çeşitlerden
                var lok = Bul("ul_yuk_lok"); var yuk = Bul("ul_yuk");
                d.Add((lok != null ? lok[0] : yuk[0], false));
                int bas = lok == null && yuk.Count > 1 ? 1 : 0;
                if (yuk != null) for (int i = 0; i < 10; i++) d.Add((yuk[bas + rng.Next(yuk.Count - bas)], false));
            }
            return d;
        }

        static float Boy(int s) { var b = HedefSehir.SablonBilgisi(s); return Mathf.Max(b.en, b.derin); }

        Tren Yeni(Hat h, Tur t, float yon)
        {
            var dizi = Dizi(t);
            var r = new Tren { tur = t, yon = yon };
            r.kok = new GameObject(t == Tur.Tramvay ? "Tramvay" : t == Tur.Hizli ? "Hızlı tren" : t == Tur.Yuk ? "Yük treni" : "Banliyö treni").transform;
            r.kok.SetParent(kok, false);
            float top = 0f;
            foreach (var d in dizi) top += Boy(d.sablon) + Ara;
            top -= Ara;
            r.yari = top * 0.5f;
            float u = r.yari;                               // önden arkaya; ofs + yönünde
            foreach (var d in dizi)
            {
                float b = Boy(d.sablon);
                var go = new GameObject("Vagon");
                go.transform.SetParent(r.kok, false);
                if (!HedefSehir.TrafikAraci(d.sablon, go.transform)) { Destroy(go); u -= b + Ara; continue; }
                AracKiri.Olc(d.sablon);                     // cam ve far köşeleri işaretlenir (gece ışığı)
                r.vagonlar.Add(new Vagon { t = go.transform, ofs = (u - b * 0.5f) * yon, boji = b * 0.34f, ters = d.ters ^ (yon < 0f) });
                u -= b + Ara;
            }
            r.kok.GetComponentsInChildren(true, r.cizer);
            foreach (var c in r.cizer) r.gunduz.Add(c.sharedMaterials);
            h.trenler.Add(r);
            return r;
        }

        void Sil(Hat h, Tren t)
        {
            h.trenler.Remove(t);
            if (t.kok != null) Destroy(t.kok.gameObject);
            if (t.huzme != null) Destroy(t.huzme.gameObject);
        }

        Tur AnaTur(bool don)
        {
            // dönülen hatta yük treni yok (lokomotif arkada kalırdı)
            float z = (float)rng.NextDouble();
            var sira = z < 0.40f ? new[] { Tur.Hizli, Tur.Banliyo, Tur.Yuk } : z < 0.75f || don ? new[] { Tur.Banliyo, Tur.Hizli, Tur.Yuk } : new[] { Tur.Yuk, Tur.Banliyo, Tur.Hizli };
            foreach (var t in sira) if (Olur(t) && !(don && t == Tur.Yuk)) return t;
            return Tur.Tramvay;       // hiçbiri yok
        }

        int IlkSeferler(Hat h)
        {
            if (h.tramvay ? !Olur(Tur.Tramvay) : AnaTur(false) == Tur.Tramvay) { h.bekle = float.PositiveInfinity; return 0; }
            if (h.kapali)
            {
                int n = Mathf.Clamp(Mathf.RoundToInt(h.L / (h.tramvay ? 750f : 1900f)), 1, h.tramvay ? 6 : 3);
                for (int i = 0; i < n; i++)
                {
                    var t = Yeni(h, h.tramvay ? Tur.Tramvay : Olur((Tur)(i % 3)) ? (Tur)(i % 3) : AnaTur(false), 1f);
                    t.c = h.L * i / n;
                    // döngü dizilere kısa geliyorsa sığmayan sefer yapılmaz
                    float dolu = 0f;
                    foreach (var o in h.trenler) dolu += o.yari * 2f + 60f;
                    if (dolu > h.L) { Sil(h, t); break; }
                }
                return h.trenler.Count;
            }
            UcBul(h);
            if ((h.basUc || h.sonUc) && !h.tramvay && AnaTur(true) == Tur.Tramvay) { h.bekle = float.PositiveInfinity; return 0; }
            if (h.basUc && h.sonUc)
            {
                var t = Yeni(h, h.tramvay ? Tur.Tramvay : AnaTur(true), 1f);
                if (t.yari * 2f > h.L) { Sil(h, t); h.bekle = float.PositiveInfinity; return 0; }
                t.c = Mathf.Clamp(h.durak[0].s, t.yari, h.L - t.yari);
                t.bekle = h.durak[0].bekleme;
                t.sonDurak = 0;
                return 1;
            }
            h.bekle = 3f + (float)rng.NextDouble() * 15f;
            return 0;
        }

        static void UcBul(Hat h)
        {
            float yakin = h.tramvay ? 60f : 190f;
            h.basUc = h.durak.Length > 0 && h.durak[0].s < Mathf.Min(yakin, h.L * 0.4f);
            h.sonUc = h.durak.Length > 0 && h.L - h.durak[h.durak.Length - 1].s < Mathf.Min(yakin, h.L * 0.4f);
        }

        void YeniSefer(Hat h)
        {
            bool don = h.basUc || h.sonUc;
            float yon = h.basUc ? -1f : h.sonUc ? 1f : rng.Next(2) == 0 ? 1f : -1f;      // açık uçtan girer
            var t = Yeni(h, h.tramvay ? Tur.Tramvay : AnaTur(don), yon);
            t.c = yon > 0f ? -t.yari : h.L + t.yari;
            t.v = Mathf.Min(Hiz[(int)t.tur], KurpHizi(h, yon > 0f ? 0f : h.L)) * 0.9f;
        }

        // ---------------------------------------------------------------- benzetim (metre, saniye)

        /// <summary>Trenin burnundan s'ye gidiş yönünde uzaklık (döngüde 0..L; açık hatta arkadaysa eksi).</summary>
        static float Ileri(Hat h, Tren t, float s)
        {
            float d = (s - (t.c + t.yon * t.yari)) * t.yon;
            return h.kapali ? Mod(d, h.L) : d;
        }

        static float OrtaUzak(Hat h, Tren t, float s)
        {
            float d = (s - t.c) * t.yon;
            return h.kapali ? Mod(d, h.L) : d;
        }

        bool Durur(Hat h, Tren t, int d) => t.tur != Tur.Yuk && (t.tur != Tur.Hizli || !h.ozelDurak || h.durak[d].tur == 1);

        float DurakYeri(Hat h, Tren t, int d)
        {
            float s = h.durak[d].s;
            // uçta dönen tren hattın içinde kalır
            if (!h.kapali && ((d == 0 && h.basUc) || (d == h.durak.Length - 1 && h.sonUc))) s = Mathf.Clamp(s, Mathf.Min(t.yari, h.L * 0.5f), Mathf.Max(h.L - t.yari, h.L * 0.5f));
            return s;
        }

        void Adim(Hat h, float dt)
        {
            if (!h.kapali && h.trenler.Count == 0)
            {
                h.bekle -= dt;
                if (h.bekle <= 0f) { h.bekle = 1f; YeniSefer(h); }
            }
            for (int i = h.trenler.Count - 1; i >= 0; i--)
            {
                var t = h.trenler[i];
                if (t.bekle > 0f)
                {
                    t.v = 0f;
                    t.bekle -= dt;
                    if (t.bekle > 0f) continue;
                    // uç durakta geri döner
                    if (!h.kapali && ((t.sonDurak == 0 && h.basUc && t.yon < 0f) || (t.sonDurak == h.durak.Length - 1 && h.sonUc && t.yon > 0f))) t.yon = -t.yon;
                }
                float vm = Hiz[(int)t.tur], fr = Fren[(int)t.tur];
                float fy = t.v * t.v / (2f * fr) + 6f;

                // kurplar: önündeki fren yolunda ve bütün gövdenin altında
                for (float d = -t.yari * 2f; d < fy + 8f; d += 8f)
                {
                    float vk = KurpHizi(h, t.c + t.yon * (t.yari + d));
                    if (vk < vm) vm = Mathf.Min(vm, d <= 0f ? vk : Mathf.Sqrt(vk * vk + 2f * fr * d));
                }

                // sıradaki durak: trenin ortası levhaya gelir
                float hedef = 1e9f; int durak = -1;
                for (int k = 0; k < h.durak.Length; k++)
                {
                    if (!Durur(h, t, k)) continue;
                    float d = OrtaUzak(h, t, DurakYeri(h, t, k));
                    if (k == t.sonDurak && (d < 5f || d > h.L - 5f)) continue;      // az önce kalktığı durak
                    if (d >= -0.5f && d < hedef) { hedef = Mathf.Max(0f, d); durak = k; }
                }
                float dur = hedef;

                // öndeki tren (döngü): kuyruğundan 35 m geride dur
                foreach (var o in h.trenler)
                {
                    if (o == t) continue;
                    float d = Ileri(h, t, o.c - t.yon * o.yari) - (h.tramvay ? 12f : 35f);
                    dur = Mathf.Min(dur, Mathf.Max(0f, d));
                }

                // tramvay kavşakta duran / dönen aracı bekler (en çok 15 sn: kilit kalmasın)
                bool bekliyor = false;
                if (h.tramvay)
                    foreach (var g in h.gecit)
                    {
                        float d = Ileri(h, t, g.s) - GecitPay;
                        if (d < 0f || d > fy + 4f || t.v * t.v / (2f * fr) > d + 1.5f) continue;     // geçti, uzak ya da duramaz
                        if (HedefTrafik.DugumBos(g.dugum)) continue;
                        if (t.gecitBekle > 15f) continue;
                        dur = Mathf.Min(dur, d);
                        bekliyor = true;
                    }
                if (bekliyor) { if (t.v < 0.3f) t.gecitBekle += dt; }
                else if (t.v > 3f) t.gecitBekle = 0f;

                vm = Mathf.Min(vm, Mathf.Sqrt(2f * fr * dur));
                t.v = t.v < vm ? Mathf.Min(vm, t.v + Ivme[(int)t.tur] * dt) : Mathf.Max(vm, t.v - fr * 1.6f * dt);
                float ds = Mathf.Min(t.v * dt, dur);
                t.c += t.yon * ds;
                if (h.kapali) t.c = Mod(t.c, h.L);
                if (durak >= 0 && hedef - ds < 0.12f) { t.v = 0f; t.sonDurak = durak; t.bekle = Mathf.Max(0.1f, h.durak[durak].bekleme); }
                else if (t.sonDurak >= 0 && durak >= 0 && durak != t.sonDurak && hedef < 40f) t.sonDurak = -1;

                // açık uçtan çıktı
                if (!h.kapali && (t.yon > 0f ? t.c - t.yari > h.L : t.c + t.yari < 0f))
                {
                    Sil(h, t);
                    h.bekle = (h.tramvay ? 12f : 25f) + (float)rng.NextDouble() * (h.tramvay ? 20f : 55f);
                }
            }
        }

        void Gecitler()
        {
            kapali.Clear();
            foreach (var h in hatlar)
                foreach (var g in h.gecit)
                    foreach (var t in h.trenler)
                    {
                        float d = Ileri(h, t, g.s) - GecitPay;                       // burnun geçide uzaklığı
                        float boy = t.yari * 2f + GecitPay * 2f;
                        if (h.kapali ? d < 0f || d > h.L - boy : d < 0f && d > -boy) { kapali.Add(g.dugum); break; }      // üstünde
                        if (d < 0f) continue;
                        float on = h.tramvay ? Mathf.Max(TramvayOnYol, t.v * TramvayOnSure) : Mathf.Max(AnaOnYol, t.v * AnaOnSure);
                        if (d > on) continue;
                        if (t.bekle > (h.tramvay ? TramvayOnSure : AnaOnSure)) continue;                        // durakta bekliyor
                        // geçitten önce daha duracağı durak var
                        bool once = false;
                        if (t.bekle <= 0f)
                            for (int k = 0; k < h.durak.Length && !once; k++)
                            {
                                if (k == t.sonDurak || !Durur(h, t, k)) continue;
                                float u = OrtaUzak(h, t, DurakYeri(h, t, k));
                                once = u >= 0f && u < d;
                            }
                        if (once) continue;
                        kapali.Add(g.dugum);
                        break;
                    }
        }

        // ---------------------------------------------------------------- görüntü

        void Yerlestir(Hat h, Tren t, float gece)
        {
            foreach (var w in t.vagonlar)
            {
                float s = t.c + w.ofs;
                bool ac = h.kapali || (s > 0f && s < h.L);
                if (w.t.gameObject.activeSelf != ac) w.t.gameObject.SetActive(ac);
                if (!ac) continue;
                // iki boji ray eğrisinin üstünde: vagon kirişte durur, kurpta ucu dışarı taşar (gerçekteki gibi)
                Vector3 a = Nokta(h, s + w.boji), b = Nokta(h, s - w.boji);
                var ileri = w.ters ? b - a : a - b;
                if (ileri.sqrMagnitude < 1e-9f) continue;
                ileri.Normalize();
                var yukari = Vector3.ProjectOnPlane(Vector3.back, ileri).normalized;
                w.t.localPosition = (a + b) * 0.5f;
                w.t.localRotation = Quaternion.LookRotation(-yukari, Vector3.Cross(-yukari, ileri));      // yerel +X ileri, −Z yukarı
            }
            // önündeki raya düşen ışık
            bool isik = gece > 0.02f && (h.kapali || (t.c + t.yon * t.yari > 0f && t.c + t.yon * t.yari < h.L));
            if (isik && t.huzme == null) t.huzme = HuzmeYap();
            if (t.huzme == null) return;
            if (t.huzme.gameObject.activeSelf != isik) t.huzme.gameObject.SetActive(isik);
            if (!isik) return;
            float boy = t.tur == Tur.Tramvay ? 11f : 24f;
            Vector3 p0 = Nokta(h, t.c + t.yon * (t.yari - 0.3f)), p1 = Nokta(h, t.c + t.yon * (t.yari + boy));
            var yon = p1 - p0;
            var yk = Vector3.ProjectOnPlane(Vector3.back, yon.normalized).normalized;
            t.huzme.position = p0 + yk * 0.012f;
            t.huzme.rotation = Quaternion.LookRotation(-yk, Vector3.Cross(-yk, yon.normalized));
            t.huzme.localScale = new Vector3(yon.magnitude, (t.tur == Tur.Tramvay ? 5f : 7f) / M, 1f);
        }

        Transform HuzmeYap()
        {
            if (huzmeMat == null)
            {
                var sh = Shader.Find("KuryeTycoon/YerIsigi");
                if (sh == null) return null;
                huzmeMat = new Material(sh) { name = "Tren far huzmesi", enableInstancing = true };
                huzmeMesh = new Mesh { name = "Tren far huzmesi" };      // x boyuna 0..1, y enine (FarHuzmeleri ile aynı)
                huzmeMesh.SetVertices(new List<Vector3> { new Vector3(0f, -0.5f, 0f), new Vector3(1f, -0.5f, 0f), new Vector3(1f, 0.5f, 0f), new Vector3(0f, 0.5f, 0f) });
                huzmeMesh.SetUVs(0, new List<Vector2> { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(0f, 1f) });
                huzmeMesh.SetTriangles(new[] { 0, 2, 1, 0, 3, 2 }, 0);
                huzmeMesh.SetNormals(new List<Vector3> { Vector3.back, Vector3.back, Vector3.back, Vector3.back });
                huzmeMesh.RecalculateBounds();
            }
            var go = new GameObject("Tren huzmesi");
            go.transform.SetParent(kok, false);
            go.AddComponent<MeshFilter>().sharedMesh = huzmeMesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = huzmeMat;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            return go.transform;
        }

        // Gece malzemesi: camlar ve farlar yanar. Taşıtta cam ya köşe işaretlidir (_CamIsik) ya da kendi malzeme grubundadır (Cam / Vitrin / Isik).
        readonly Dictionary<Material, Material> geceMat = new Dictionary<Material, Material>();
        static readonly int CamIsikId = Shader.PropertyToID("_CamIsik"), EmisyonId = Shader.PropertyToID("_EmissionColor"),
                            KoseGucId = Shader.PropertyToID("_KoseGuc"), RenkId = Shader.PropertyToID("_Renk"), GucId = Shader.PropertyToID("_Guc");

        Material Gece(Material m)
        {
            if (m == null) return null;
            if (geceMat.TryGetValue(m, out var g) && g != null) return g;
            g = new Material(m) { name = m.name + " (ray gece)" };
            string ad = m.name;
            if (ad.StartsWith("Pastel_Cam", StringComparison.Ordinal) || ad.StartsWith("Pastel_Vitrin", StringComparison.Ordinal))
            {
                if (g.HasProperty(KoseGucId)) g.SetFloat(KoseGucId, 0.15f);
                g.SetColor(EmisyonId, new Color(1f, 0.80f, 0.50f) * 1.1f);
            }
            else if (ad.StartsWith("Pastel_Isik", StringComparison.Ordinal)) g.SetColor(EmisyonId, new Color(1f, 0.94f, 0.80f) * 2.4f);
            else if (g.HasProperty(CamIsikId)) g.SetFloat(CamIsikId, 1f);
            geceMat[m] = g;
            return g;
        }

        void Isikla(Tren t, bool gece)
        {
            if (t.gece == gece) return;
            t.gece = gece;
            for (int i = 0; i < t.cizer.Count; i++)
            {
                if (t.cizer[i] == null) continue;
                var ms = t.gunduz[i];
                if (gece)
                {
                    ms = new Material[ms.Length];
                    for (int k = 0; k < ms.Length; k++) ms[k] = Gece(t.gunduz[i][k]);
                }
                t.cizer[i].sharedMaterials = ms;
            }
        }

        bool Gorunur(Hat h, Tren t)
        {
            var b = new Bounds(Nokta(h, t.c), Vector3.zero);
            b.Encapsulate(Nokta(h, t.c + t.yari)); b.Encapsulate(Nokta(h, t.c - t.yari));
            b.Encapsulate(Nokta(h, t.c + t.yari * 0.5f)); b.Encapsulate(Nokta(h, t.c - t.yari * 0.5f));
            b.Expand(4f);                                    // gövde, gölge ve huzme payı (kare)
            return GeometryUtility.TestPlanesAABB(duzlemler, b);
        }

        void Update()
        {
            if (hatlar == null || kok == null) return;
            if (kuruluSehir == null) { Kaldir(); return; }   // şehir silindi (ana menüye dönüş)
            bool acik = Traffic.Enabled;                     // Ayarlar > trafik kapalıysa raylı taşıtlar da yok
            if (kok.gameObject.activeSelf != acik) kok.gameObject.SetActive(acik);
            if (!acik) { kapali.Clear(); return; }

            var saat = GameClock.I;
            if (saat != null && !saat.Paused && !saat.EventPause)
            {
                // trafiğin saatiyle aynı hız (HedefTrafik.Update): geçitte ikisi uyumlu kalsın
                float dt = Mathf.Min(Time.deltaTime, 0.1f) * Mathf.Clamp(Mathf.Sqrt(saat.SpeedMultiplier), 1f, 3f);
                int n = Mathf.Max(1, Mathf.CeilToInt(dt / 0.1f));
                for (int k = 0; k < n; k++) foreach (var h in hatlar) Adim(h, dt / n);
                Gecitler();
            }

            var cam = Camera.main;
            if (cam == null) return;
            GeometryUtility.CalculateFrustumPlanes(cam, duzlemler);
            float karanlik = DayNight.Enabled ? DayNight.Night01 : 0f;
            float guc = Mathf.InverseLerp(0.2f, 0.7f, karanlik);
            if (huzmeMat != null)
            {
                var a = DioramaAyari.Gecerli;
                huzmeMat.SetColor(RenkId, a.farRengi);
                huzmeMat.SetFloat(GucId, guc * a.farGucu * 1.2f);
            }
            foreach (var h in hatlar)
                foreach (var t in h.trenler)
                {
                    // görüş dışında yalnız s ilerler: nesneler kapalı durur, dönüş ve konum hesaplanmaz
                    bool g = Gorunur(h, t);
                    if (g != t.gorunur)
                    {
                        t.gorunur = g;
                        t.kok.gameObject.SetActive(g);
                        if (!g && t.huzme != null) t.huzme.gameObject.SetActive(false);
                    }
                    if (!g) continue;
                    Isikla(t, t.gece ? karanlik > 0.18f : karanlik > 0.25f);
                    Yerlestir(h, t, guc);
                }
        }
    }
}
