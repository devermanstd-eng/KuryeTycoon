using System;
using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Araç kiri ve oto yıkama. YALNIZ GÖRÜNTÜ: para, süre, itibar, sipariş ve denge etkisi yok.
    ///  • Her trafik aracı ve her kuryenin aracı 0–1 kir taşır. Kir gidilen yolla birikir; ıslak yolda, yağmurda ve karda daha hızlı.
    ///  • Çizim: Resources/Gorsel/HedefKir.hlsl (HedefToon ve GarajToon'da _Kir): alt gövdede, çamurluk çevresinde ve arkada toz ve
    ///    çamur lekeleri, ön camda silecek yayının içi temiz. Leke aracın kendi koordinatında, ölçüleri mesh'e bir kez yazılır (Olc).
    ///  • Çizim çağrısı: trafik araçları ortak malzemenin <see cref="Kademe"/> basamaklı ortak kopyalarını kullanır (MaterialPropertyBlock
    ///    yok: SRP Batcher bozulmaz). Kurye arabasının malzemeleri zaten kendine ait: değer doğrudan yazılır.
    ///  • Temizlik: trafik aracı yıkama yerinde (Resources/YeniSehir/hedef_yikama.bytes; HedefTrafik.Yikama.cs). Kurye mesaisi bitince
    ///    gece temizler (titiz kurye daha sık) ya da boştayken yıkamanın yakınındaysa uğramış sayılır. Yıkama dosyası yoksa yalnız gece.
    ///
    /// Kayıt: kuryenin kiri Courier.aracKiri'de (JsonUtility ile kendiliğinden kaydolur; eski kayıtta alan yok, 0 = temiz). Trafik kaydolmaz.
    /// İleride ücretli yıkama: <see cref="EnYakinYikama"/> ile yeri bul, ücreti kes, <see cref="Yika"/> çağır; itibar etkisi için
    /// <see cref="Kir"/> okunur, <see cref="Yikandi"/> dinlenir.
    ///
    /// hedef_yikama.bytes: int32 'YIK1', int32 n, n × {float x, z (metre), float yaw (radyan, atan2(z, x)), int32 tx, ty (kare)}.
    /// </summary>
    public class AracKiri : MonoBehaviour
    {
        /// <summary>Trafikte kirin görünür basamak sayısı (basamak başına bir ortak malzeme).</summary>
        public const int Kademe = 10;
        /// <summary>Trafik aracının yıkamada temizlenme süresi (sn).</summary>
        public const float YikamaSuresi = 9f;

        const float TrafikYolu = 14000f;      // kuru havada bu kadar metrede tam kir
        const float KuryeKm = 420f;           // kuru havada bu kadar km'de tam kir (kurye arabası günde ~100 km yapar)

        public struct Yikama { public Vector2 p; public float yaw; public Vector2Int kare; }

        static List<Yikama> yikamalar;
        /// <summary>Yıkama yerleri (kare konumu). Dosya yoksa ya da bozuksa boş.</summary>
        public static List<Yikama> Yikamalar { get { if (yikamalar == null) yikamalar = YikamaOku(); return yikamalar; } }

        /// <summary>Kurye aracı temizlendi (kurye, önceki kir). İleride ses, bildirim, ücret bağlamak için; şimdilik dinleyeni yok.</summary>
        public static event Action<Courier, float> Yikandi;

        static readonly int KirId = Shader.PropertyToID("_Kir");
        static readonly Dictionary<(Material, int), Material> kirliMat = new Dictionary<(Material, int), Material>();
        static readonly Dictionary<Transform, Trafik> trafik = new Dictionary<Transform, Trafik>();
        static readonly List<Trafik> liste = new List<Trafik>();
        static readonly HashSet<int> olculen = new HashSet<int>();

        class Trafik
        {
            public Transform t;
            public Renderer[] r;
            public Material[][] temiz;
            public float kir;
            public int seviye, uye;             // uye: yakınında olduğu yıkamada karar verildi mi
            public uint tohum;
            public Vector2 son;
            public bool disarida;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            yikamalar = null; Yikandi = null;
            kirliMat.Clear(); trafik.Clear(); liste.Clear(); olculen.Clear();
            arabaMesh = null; bisikletMesh.Clear();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            var go = new GameObject("Araç kiri");
            DontDestroyOnLoad(go);
            go.AddComponent<AracKiri>();
        }

        // ---------------------------------------------------------------- yıkama yerleri

        static List<Yikama> YikamaOku()
        {
            var l = new List<Yikama>();
            try
            {
                var b = HedefVeri.Oku("hedef_yikama", "YIK1");
                if (b == null) return l;
                int n = BitConverter.ToInt32(b, 4);
                if (n < 0 || b.Length != 8 + (long)n * 20) throw new Exception("boy");
                for (int i = 0, q = 8; i < n; i++, q += 20)
                {
                    float x = BitConverter.ToSingle(b, q), z = BitConverter.ToSingle(b, q + 4), yaw = BitConverter.ToSingle(b, q + 8);
                    if (!HedefVeri.Sonlu(x) || !HedefVeri.Sonlu(z) || !HedefVeri.Sonlu(yaw)) throw new Exception("sayı");
                    l.Add(new Yikama { p = new Vector2(x, z) / 14f, yaw = yaw, kare = new Vector2Int(BitConverter.ToInt32(b, q + 12), BitConverter.ToInt32(b, q + 16)) });
                }
            }
            catch (Exception e)
            {
                l.Clear();
                Debug.Log("Kurye Tycoon · oto yıkama kapalı: hedef_yikama.bytes okunamadı (" + e.Message + ")");
            }
            return l;
        }

        /// <summary>Noktaya (kare) en yakın yıkama. Yıkama yoksa false.</summary>
        public static bool EnYakinYikama(Vector2 p, out Yikama y, out float uzaklik)
        {
            y = default; uzaklik = float.MaxValue;
            foreach (var k in Yikamalar)
            {
                float d = (k.p - p).magnitude;
                if (d < uzaklik) { uzaklik = d; y = k; }
            }
            return uzaklik < float.MaxValue;
        }

        // ---------------------------------------------------------------- kurye: açık metotlar

        /// <summary>Kuryenin aracının kiri (0 tertemiz, 1 çamur içinde).</summary>
        public static float Kir(Courier c) => c != null ? Mathf.Clamp01(c.aracKiri) : 0f;

        /// <summary>
        /// Kuryenin aracını yıkar; önceki kiri döndürür. Ücret, süre ve itibar burada YOK: ileride ücretli yıkama bunu, parayı
        /// kestikten sonra çağırır (denge değişikliği olur: KATKI.md > Denge doğrulama).
        /// </summary>
        public static float Yika(Courier c)
        {
            if (c == null) return 0f;
            float onceki = Kir(c);
            c.aracKiri = 0f;
            if (onceki > 0f) Yikandi?.Invoke(c, onceki);
            return onceki;
        }

        // ---------------------------------------------------------------- trafik

        static uint Karma(uint h) { unchecked { h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 0x27d4eb2du; return h ^ (h >> 16); } }
        static float R01(uint tohum, uint k) => (Karma(tohum * 31u + k * 7919u + 17u) & 0xFFFFu) / 65535f;

        /// <summary>Yeni trafik aracı (HedefTrafik.Yeni): kök nesnesi ve şablon numarası.</summary>
        public static void TrafikEkle(Transform t, int sablon)
        {
            if (t == null || trafik.ContainsKey(t)) return;
            Olc(sablon);
            var a = new Trafik { t = t, r = t.GetComponentsInChildren<Renderer>(true), tohum = Karma((uint)liste.Count * 2654435761u + (uint)sablon), uye = -1, son = t.position };
            a.temiz = new Material[a.r.Length][];
            for (int i = 0; i < a.r.Length; i++) a.temiz[i] = a.r[i].sharedMaterials;
            // başlangıç: çoğu az tozlu, bir kısmı kirli
            float z = R01(a.tohum, 1);
            a.kir = z < 0.35f ? z * 0.4f : 0.14f + (z - 0.35f) * (z - 0.35f) * 1.7f;
            trafik[t] = a;
            liste.Add(a);
            Uygula(a);
        }

        /// <summary>Trafik aracının kiri; tanınmayan araçta 0.</summary>
        public static float TrafikKiri(Transform t) => t != null && trafik.TryGetValue(t, out var a) ? a.kir : 0f;

        static Material Kirli(Material m, int seviye)
        {
            if (seviye <= 0 || m == null || !m.HasProperty(KirId)) return m;
            if (kirliMat.TryGetValue((m, seviye), out var k) && k != null) return k;
            k = new Material(m) { name = m.name + " (kir " + seviye + ")" };
            k.SetFloat(KirId, seviye / (float)Kademe);
            kirliMat[(m, seviye)] = k;
            return k;
        }

        static void Uygula(Trafik a)
        {
            int s = Mathf.RoundToInt(Mathf.Clamp01(a.kir) * Kademe);
            if (s == a.seviye) return;
            a.seviye = s;
            for (int i = 0; i < a.r.Length; i++) if (a.r[i] != null) Giydir(a.r[i], a.temiz[i], s);
        }

        static void Giydir(Renderer r, Material[] temiz, int seviye)
        {
            var ms = new Material[temiz.Length];
            for (int k = 0; k < ms.Length; k++) ms[k] = Kirli(temiz[k], seviye);
            r.sharedMaterials = ms;
        }

        /// <summary>Kirlenme hızı: kuru 1, ıslak yolda ~3,5, yağarken ve karda daha çok.</summary>
        static float HavaCarpani()
        {
            float k = 1f;
            var map = CityMap.I;
            if (map != null) k += 2.5f * Mathf.Clamp01(map.Islaklik) + 3f * Mathf.Clamp01(map.KarOrtusu / 0.5f);
            if (WeatherSystem.I != null)
            {
                var h = WeatherSystem.I.Current;
                if (h == WeatherKind.Yagmurlu || h == WeatherKind.Karli) k += 1f;
                else if (h == WeatherKind.Firtina) k += 1.5f;
            }
            return k;
        }

        // Kir arttıkça yavaşlar: çoğu araç arada bir yerde kalır
        static float Artir(float kir, float artis) => Mathf.Min(1f, kir + artis * (1f - 0.65f * kir));

        static bool Gorunuyor(Trafik a)
        {
            foreach (var r in a.r) if (r != null && r.isVisible) return true;
            return false;
        }

        void TrafikAdim(Trafik a, float hava, float sure)
        {
            if (!a.t.gameObject.activeInHierarchy) { a.disarida = true; return; }
            Vector2 p = a.t.position;
            if (a.disarida)
            {
                // haritanın dışından döndü: üçte biri orada yıkanmış
                a.disarida = false; a.son = p; a.uye = -1;
                a.tohum = Karma(a.tohum + 1u);
                if (R01(a.tohum, 2) < 0.33f) a.kir = R01(a.tohum, 3) * 0.1f;
                Uygula(a);
                return;
            }
            float yol = (p - a.son).magnitude * 14f;
            a.son = p;
            if (yol > 0.05f && yol < 200f) a.kir = Artir(a.kir, yol / TrafikYolu * hava);
            if (yikamalar != null && yikamalar.Count > 0)
            {
                int yer = -1;
                for (int i = 0; i < yikamalar.Count; i++) if ((yikamalar[i].p - p).sqrMagnitude < 2.2f * 2.2f) { yer = i; break; }
                if (yer < 0) a.uye = -1;
                else if (yol < 0.05f && (yikamalar[yer].p - p).sqrMagnitude < 0.25f && a.t.name == "Park")
                    a.kir = Mathf.Max(0f, a.kir - sure / YikamaSuresi);                       // yıkama cebinde duruyor: göz önünde temizlenir
                else if (a.uye != yer && a.kir > 0.4f)
                {
                    // önünden geçen kirli araçların bir kısmı uğramış sayılır; yalnız görüntü dışındayken (gözün önünde birden temizlenmesin)
                    if (R01(a.tohum + (uint)Time.frameCount, 4) < 0.35f && !Gorunuyor(a)) a.kir = 0.02f;
                    a.uye = yer;
                }
            }
            Uygula(a);
        }

        // ---------------------------------------------------------------- kuryeler

        class Kurye
        {
            public GameObject model;
            public float ilk;                                       // modelin ilk görüldüğü an
            public bool bagli;
            public readonly List<Material> kendi = new List<Material>();        // araba: kendine ait malzemeler
            public readonly List<(Renderer r, Material[] temiz)> ortak = new List<(Renderer, Material[])>();   // bisiklet: ortak malzemeler
            public int seviye = -1;
            public float km = -1f;
        }

        readonly Dictionary<Courier, Kurye> kuryeler = new Dictionary<Courier, Kurye>();
        readonly List<Courier> silinecek = new List<Courier>();
        static readonly List<Material> gecici = new List<Material>();

        void KuryeAdim(Courier c, float hava)
        {
            if (!kuryeler.TryGetValue(c, out var k)) kuryeler[c] = k = new Kurye { km = c.kmMonth };
            // yol: aylık km sayacından (ay dönünce sıfırlanır; büyük sıçrama kayıt yüklemesidir)
            float km = c.kmMonth - k.km;
            if (km < 0f) km = c.kmMonth;
            k.km = c.kmMonth;
            if (!HedefVeri.Sonlu(c.aracKiri)) c.aracKiri = 0f;
            if (km > 0f && km < 150f) c.aracKiri = Artir(Kir(c), km / KuryeKm * hava);

            var saat = GameClock.I;
            bool gorunur = c.Model != null && c.Model.activeInHierarchy;
            if (!gorunur && saat != null && c.aracKiri > 0.05f)
            {
                // mesai dışında, gece: titiz kurye az kirde de temizler
                bool gece = saat.Hour >= 22 || saat.Hour < 6;
                if (!c.IsOnline && gece && c.aracKiri > 0.30f + 0.35f * (1f - Mathf.Clamp01(c.tidiness))) Yika(c);
                // boştayken (uzaktan bakılırken) yıkamanın yanındaysa uğramış sayılır: süre ve para etkisi yok
                else if (c.State == CourierState.Bosta && c.aracKiri > 0.45f && EnYakinYikama(c.Position, out _, out float uz) && uz < 2.5f) Yika(c);
            }
            if (gorunur) KuryeCiz(c, k);
        }

        void KuryeCiz(Courier c, Kurye k)
        {
            if (k.model != c.Model) { k.model = c.Model; k.ilk = Time.unscaledTime; k.bagli = false; k.seviye = -1; k.kendi.Clear(); k.ortak.Clear(); }
            // model yeni: AracAnimasyon malzemelerini kopyalasın, GarajStil gölgelendiriciyi çevirsin
            if (!k.bagli) { if (Time.unscaledTime - k.ilk < 1.5f) return; if (!Bagla(c, k)) { k.ilk = Time.unscaledTime + 3f; return; } k.bagli = true; }
            int s = Mathf.RoundToInt(Kir(c) * (k.ortak.Count > 0 ? Kademe : 40));
            if (s == k.seviye) return;
            k.seviye = s;
            foreach (var m in k.kendi) if (m != null) m.SetFloat(KirId, s / 40f);
            foreach (var o in k.ortak) if (o.r != null) Giydir(o.r, o.temiz, s);
        }

        /// <summary>Kuryenin arabasına / bisikletine kir koordinatlarını işler ve malzemelerini toplar. Gölgelendirici henüz çevrilmediyse false.</summary>
        static bool Bagla(Courier c, Kurye k)
        {
            var model = c.Model;
            if (c.ArabaModeli)
            {
                if (arabaMesh == null) arabaMesh = ArabaIsle();
                foreach (var mf in model.GetComponentsInChildren<MeshFilter>(true))
                {
                    if (mf.sharedMesh == null || !arabaMesh.TryGetValue(mf.sharedMesh, out var yeni)) continue;
                    var r = mf.GetComponent<Renderer>();
                    if (r == null) continue;
                    r.GetSharedMaterials(gecici);
                    int once = k.kendi.Count;
                    foreach (var m in gecici) if (m != null && m.HasProperty(KirId)) k.kendi.Add(m);
                    if (k.kendi.Count > once) mf.sharedMesh = yeni;
                }
                return k.kendi.Count > 0;
            }
            if (c.vehicle != VehicleKind.Bisiklet) return true;       // scooter ve motosikletin ayrı araç modeli yok: kir yalnız sayı
            var bis = model.transform.Find("Bisiklet");
            if (bis == null) return true;
            foreach (var mf in bis.GetComponentsInChildren<MeshFilter>(true))
            {
                var r = mf.GetComponent<Renderer>();
                if (r == null || mf.sharedMesh == null) continue;
                var ms = r.sharedMaterials;
                bool kirlenir = false;
                foreach (var m in ms) kirlenir |= m != null && m.HasProperty(KirId);
                if (!kirlenir) continue;
                k.ortak.Add((r, ms));
            }
            if (k.ortak.Count == 0) return false;
            BisikletIsle(bis);
            return true;
        }

        // ---------------------------------------------------------------- mesh'e araç ölçülerini yazma
        // TEXCOORD2: ön dingil x, arka dingil x, ön cam alt ve üst yükseklik (cam yoksa 0, 0)
        // TEXCOORD3: boy, parça türü (0 gövde, 1 cam, 2 far, 3 stop, 4 gece yanan tabela, 5 otobüs camı), teker altı y
        // TEXCOORD4 (yalnız GarajToon): araçtaki konum (x arkaya artı, y yukarı, z yana; metre), normalin x'i

        static bool Yakin(Color32 c, byte r, byte g, byte b) => Mathf.Abs(c.r - r) < 5 && Mathf.Abs(c.g - g) < 5 && Mathf.Abs(c.b - b) < 5;

        // Taşıt şablonlarında cam ve lamba malzeme değil renktir (Tools/HedefSehir~/arac.h: AR_CAM, AR_CAM2, yansıma bandı AR_CAMY / AR_CAM2Y, tavan camı, AR_FAR, AR_STOP);
        // cam türü (HedefToon.hlsl HS_CAM 6, HS_ISIK 14) olarak bırakılmış olabilir
        static byte ParcaTuru(Color32 c, float tur) =>
            tur == 6f || Yakin(c, 0x3d, 0x48, 0x56) || Yakin(c, 0x4a, 0x57, 0x67) || Yakin(c, 0x36, 0x3c, 0x48) || Yakin(c, 0x44, 0x50, 0x5f) || Yakin(c, 0x55, 0x64, 0x75) ? (byte)1
            : Yakin(c, 0xff, 0xf3, 0xd4) || Yakin(c, 0xf2, 0xea, 0xd2) ? (byte)2
            : Yakin(c, 0xc8, 0x1f, 0x2a) || Yakin(c, 0xb5, 0x34, 0x2f) || Yakin(c, 0x74, 0x1c, 0x22) ? (byte)3
            : Yakin(c, 0xff, 0xe6, 0xa0) || Yakin(c, 0x8f, 0xe6, 0xd2) || Yakin(c, 0xff, 0xb0, 0x2e) ? (byte)4      // taksi tabelası, uygulama imi, otobüsün hat göstergesi
            : Yakin(c, 0x35, 0x50, 0x5e) ? (byte)5 : (byte)0;                                                          // otobüsün yan camı (arac_otobus.h)

        /// <summary>Hedef şehir taşıt şablonunun mesh'lerine ölçülerini yazar (bir kez). HedefRay de çağırır (gece cam ışığı).</summary>
        public static void Olc(int sablon)
        {
            var s = HedefSehir.SablonBilgisi(sablon);
            if (s == null || s.yakin == null || s.yakin.vertexCount == 0 || !s.yakin.isReadable || !olculen.Add(sablon)) return;
            var v = s.yakin.vertices; var n = s.yakin.normals;
            var tur = Turler(s.yakin);
            var nx = new float[n.Length];
            for (int i = 0; i < nx.Length; i++) nx[i] = n[i].x;
            float boy = Mathf.Max(s.en, s.derin);
            var olcu = Olcu(v, nx, tur, boy, out float alt);
            Yaz(s.yakin, tur, olcu, boy, alt);
            if (s.orta != null && s.orta.vertexCount > 0) Yaz(s.orta, Turler(s.orta), olcu, boy, alt);
            if (s.uzak != null && s.uzak.isReadable) Yaz(s.uzak, Turler(s.uzak), olcu, boy, alt);
        }

        /// <summary>
        /// Olc'un toplu yüklemedeki hâli (HedefSehir.TopluDoldur; iş parçacığından): ölçüler çözülmüş veriye yazılır, mesh'e köşelerle
        /// birlikte bir kez yüklenir.
        /// </summary>
        internal static void Isaretle(HedefSehir.MeshVeri yakin, HedefSehir.MeshVeri orta, HedefSehir.MeshVeri uzak, float boy)
        {
            float alt = float.MaxValue;
            for (int i = 0; i < yakin.n; i++) alt = Mathf.Min(alt, yakin.v[i].y);
            float on = 0f, ar = 0f, a = float.MaxValue, u = 0f; int no = 0, na = 0;
            for (int i = 0; i < yakin.n; i++)
            {
                var p = yakin.v[i];
                float y = p.y - alt;
                if (y < 0.05f) { if (p.x < 0f) { on += p.x; no++; } else { ar += p.x; na++; } }
                if (yakin.nr[i].x < -0.3f && y > 0.6f && ParcaTuru(yakin.c[i], yakin.u1[i].x) == 1) { a = Mathf.Min(a, y); u = Mathf.Max(u, y); }
            }
            if (boy < 2.6f || u <= a) a = u = 0f;           // iki tekerli, kapalı kasa
            var olcu = new Vector4(no > 0 ? on / no : -boy * 0.31f, na > 0 ? ar / na : boy * 0.31f, a, u);
            Yaz(yakin, olcu, boy, alt); Yaz(orta, olcu, boy, alt); Yaz(uzak, olcu, boy, alt);
        }

        static void Yaz(HedefSehir.MeshVeri m, Vector4 olcu, float boy, float alt)
        {
            HedefSehir.MeshVeri.Buyut(ref m.u2, m.n); HedefSehir.MeshVeri.Buyut(ref m.u3, m.n);
            for (int i = 0; i < m.n; i++) { m.u2[i] = olcu; m.u3[i] = new Vector4(boy, ParcaTuru(m.c[i], m.u1[i].x), alt, 0f); }
            m.arac = true;
        }

        /// <summary>Şablonun ölçüleri yazıldı (Olc yeniden yazmaz).</summary>
        internal static void Olculdu(int sablon) => olculen.Add(sablon);

        static byte[] Turler(Mesh m)
        {
            var c = m.colors32; var u = m.uv2;
            var t = new byte[m.vertexCount];
            for (int i = 0; i < t.Length; i++) t[i] = ParcaTuru(i < c.Length ? c[i] : new Color32(255, 255, 255, 255), i < u.Length ? u[i].x : 0f);
            return t;
        }

        /// <summary>Dingillerin yeri (yere değen köşeler) ve ön camın alt / üst yüksekliği.</summary>
        static Vector4 Olcu(Vector3[] v, float[] nx, byte[] tur, float boy, out float alt)
        {
            alt = float.MaxValue;
            foreach (var p in v) alt = Mathf.Min(alt, p.y);
            float on = 0f, ar = 0f, a = float.MaxValue, u = 0f; int no = 0, na = 0;
            for (int i = 0; i < v.Length; i++)
            {
                float y = v[i].y - alt;
                if (y < 0.05f) { if (v[i].x < 0f) { on += v[i].x; no++; } else { ar += v[i].x; na++; } }
                if (tur[i] == 1 && nx[i] < -0.3f && y > 0.6f) { a = Mathf.Min(a, y); u = Mathf.Max(u, y); }
            }
            if (boy < 2.6f || u <= a) a = u = 0f;           // iki tekerli, kapalı kasa
            return new Vector4(no > 0 ? on / no : -boy * 0.31f, na > 0 ? ar / na : boy * 0.31f, a, u);
        }

        static void Yaz(Mesh m, byte[] tur, Vector4 olcu, float boy, float alt)
        {
            var a = new List<Vector4>(tur.Length); var b = new List<Vector4>(tur.Length);
            for (int i = 0; i < tur.Length; i++) { a.Add(olcu); b.Add(new Vector4(boy, tur[i], alt, 0f)); }
            m.SetUVs(2, a);
            m.SetUVs(3, b);
        }

        static Dictionary<Mesh, Mesh> arabaMesh;
        static readonly Dictionary<Mesh, Mesh> bisikletMesh = new Dictionary<Mesh, Mesh>();

        static Transform Ara(Transform k, string ad)
        {
            if (k.name == ad || k.name.StartsWith(ad + ".")) return k;
            foreach (Transform c in k) { var r = Ara(c, ad); if (r != null) return r; }
            return null;
        }

        static Matrix4x4 Cerceve(Vector3 orta, Vector3 arkaya, Vector3 yukari, Vector3 yana, float olcek, float yOrta)
        {
            var m = Matrix4x4.identity;
            m.SetRow(0, new Vector4(arkaya.x, arkaya.y, arkaya.z, -Vector3.Dot(arkaya, orta)) * olcek);
            m.SetRow(1, new Vector4(yukari.x, yukari.y, yukari.z, -Vector3.Dot(yukari, orta)) * olcek + new Vector4(0f, 0f, 0f, yOrta));
            m.SetRow(2, new Vector4(yana.x, yana.y, yana.z, -Vector3.Dot(yana, orta)) * olcek);
            return m;
        }

        /// <summary>
        /// Kurye arabasının (VW Polo; CharacterVisuals.SpawnCar'ın seçtiği prefab) parçaları: kapı, bagaj, teker ayrı nesne olduğu için
        /// konum prefab'ın durgun hâlinden aracın eksenlerine çevrilip yeni mesh'e yazılır (kapı açılınca leke kapıyla gider).
        /// </summary>
        static Dictionary<Mesh, Mesh> ArabaIsle()
        {
            var d = new Dictionary<Mesh, Mesh>();
            var hepsi = Resources.LoadAll<GameObject>(CharacterVisuals.CarFolder);
            if (hepsi.Length == 0) return d;
            var pf = hepsi[0];
            foreach (var g in hepsi) if (g.name.EndsWith("_kurye")) { pf = g; break; }
            var kok = pf.transform;
            Transform oSol = Ara(kok, "Teker_OnSol"), oSag = Ara(kok, "Teker_OnSag"), aSol = Ara(kok, "Teker_ArkaSol"), aSag = Ara(kok, "Teker_ArkaSag"), bagaj = Ara(kok, "Bagaj");
            if (oSol == null || oSag == null || aSol == null || aSag == null) return d;
            Vector3 orta = (oSol.position + oSag.position + aSol.position + aSag.position) * 0.25f;
            Vector3 ileri = (oSol.position + oSag.position - aSol.position - aSag.position).normalized;
            Vector3 sol = (oSol.position - oSag.position).normalized;
            Vector3 yukari = Vector3.Cross(ileri, sol).normalized;
            if (Vector3.Dot(yukari, (bagaj != null ? bagaj.position : kok.TransformPoint(Vector3.up)) - orta) < 0f) yukari = -yukari;
            float dingil = Vector3.Distance(oSol.position, aSol.position);
            if (dingil < 1e-5f) return d;
            const float Dingil = 2.44f, Boy = 3.75f, Teker = 0.29f;       // Polo 6N2 (AracAnimasyon ile aynı ölçüler)
            var cerceve = Cerceve(orta, -ileri, yukari, sol, Dingil / dingil, Teker);
            Isle(kok, cerceve, Boy, new Vector2(-Dingil * 0.5f, Dingil * 0.5f), d);
            return d;
        }

        /// <summary>Stilize bisiklet: ölçü sınırlarından (yukarı +Y, ön +Z), boyu 1,75 m sayılır.</summary>
        static void BisikletIsle(Transform bis)
        {
            bool yeni = false;
            var filtreler = bis.GetComponentsInChildren<MeshFilter>(true);
            foreach (var mf in filtreler) yeni |= mf.sharedMesh != null && !bisikletMesh.ContainsKey(mf.sharedMesh) && !bisikletMesh.ContainsValue(mf.sharedMesh);
            if (yeni)
            {
                var b = new Bounds(); bool ilk = true;
                foreach (var mf in filtreler)
                {
                    if (mf.sharedMesh == null) continue;
                    var m = bis.worldToLocalMatrix * mf.transform.localToWorldMatrix;
                    var k = mf.sharedMesh.bounds;
                    for (int i = 0; i < 8; i++)
                    {
                        var p = m.MultiplyPoint3x4(k.center + Vector3.Scale(k.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1)));
                        if (ilk) { b = new Bounds(p, Vector3.zero); ilk = false; } else b.Encapsulate(p);
                    }
                }
                float boy = Mathf.Max(b.size.x, b.size.z);
                if (boy < 1e-5f) return;
                var ileri = b.size.z >= b.size.x ? Vector3.forward : Vector3.right;
                var orta = new Vector3(b.center.x, b.min.y, b.center.z);
                var c = Cerceve(orta, -ileri, Vector3.up, Vector3.Cross(Vector3.up, ileri), 1.75f / boy, 0f) * bis.worldToLocalMatrix;
                Isle(bis, c, 1.75f, new Vector2(-0.53f, 0.53f), bisikletMesh);
            }
            foreach (var mf in filtreler) if (mf.sharedMesh != null && bisikletMesh.TryGetValue(mf.sharedMesh, out var m2)) mf.sharedMesh = m2;
        }

        /// <summary>Kökün altındaki okunabilir mesh'lerin kir koordinatlı kopyaları. cerceve: dünya → araç (metre).</summary>
        static void Isle(Transform kok, Matrix4x4 cerceve, float boy, Vector2 dingil, Dictionary<Mesh, Mesh> sonuc)
        {
            var parcalar = new List<(Mesh kaynak, List<Vector4> yer, byte[] tur)>();
            float camA = float.MaxValue, camU = 0f;
            foreach (var mf in kok.GetComponentsInChildren<MeshFilter>(true))
            {
                var kaynak = mf.sharedMesh;
                var r = mf.GetComponent<Renderer>();
                if (kaynak == null || r == null || !kaynak.isReadable || sonuc.ContainsKey(kaynak)) continue;
                var m = cerceve * mf.transform.localToWorldMatrix;
                var v = kaynak.vertices; var n = kaynak.normals;
                var ms = r.sharedMaterials;
                var tur = new byte[v.Length];
                for (int s = 0; s < kaynak.subMeshCount && s < ms.Length; s++)
                {
                    if (ms[s] == null) continue;
                    string ad = ms[s].name;
                    byte t = ad.StartsWith("AracCam") ? (byte)1 : ad.StartsWith("AracFar") ? (byte)2 : ad.StartsWith("AracStop") ? (byte)3 : (byte)0;
                    if (t > 0) foreach (int i in kaynak.GetIndices(s)) tur[i] = t;
                }
                var yer = new List<Vector4>(v.Length);
                for (int i = 0; i < v.Length; i++)
                {
                    var p = m.MultiplyPoint3x4(v[i]);
                    float nx = i < n.Length ? m.MultiplyVector(n[i]).normalized.x : 0f;
                    yer.Add(new Vector4(p.x, p.y, p.z, nx));
                    if (tur[i] == 1 && nx < -0.3f && p.y > 0.6f) { camA = Mathf.Min(camA, p.y); camU = Mathf.Max(camU, p.y); }
                }
                parcalar.Add((kaynak, yer, tur));
                sonuc[kaynak] = null;
            }
            if (boy < 2.6f || camU <= camA) camA = camU = 0f;
            var olcu = new Vector4(dingil.x, dingil.y, camA, camU);
            foreach (var p in parcalar)
            {
                var y = Instantiate(p.kaynak);
                y.name = p.kaynak.name;
                Yaz(y, p.tur, olcu, boy, 0f);
                y.SetUVs(4, p.yer);
                sonuc[p.kaynak] = y;
            }
        }

        // ---------------------------------------------------------------- her kare

        const float Tur = 0.5f;           // herkes bu sürede bir güncellenir (sn)
        float trafikPay, kuryePay;
        int trafikSira, kuryeSira;

        void Update()
        {
            var saat = GameClock.I;
            if (saat == null || saat.Paused || saat.EventPause) return;
            float hava = HavaCarpani();
            float hiz = Mathf.Clamp(Mathf.Sqrt(saat.SpeedMultiplier), 1f, 3f);      // trafiğin hızı (HedefTrafik)

            if (liste.Count > 0)
            {
                trafikPay += liste.Count * Mathf.Min(Time.deltaTime, 0.1f) / Tur;
                for (; trafikPay >= 1f && liste.Count > 0; trafikPay -= 1f)
                {
                    if (trafikSira >= liste.Count) trafikSira = 0;
                    var a = liste[trafikSira];
                    if (a.t == null)          // trafik yeniden kuruldu
                    {
                        liste[trafikSira] = liste[liste.Count - 1];
                        liste.RemoveAt(liste.Count - 1);
                        trafik.Remove(a.t);
                        continue;
                    }
                    TrafikAdim(a, hava, Tur * hiz);
                    trafikSira++;
                }
            }

            var cm = CourierManager.I;
            if (cm == null || cm.Couriers.Count == 0) return;
            kuryePay += cm.Couriers.Count * Mathf.Min(Time.deltaTime, 0.1f) / Tur;
            for (; kuryePay >= 1f; kuryePay -= 1f)
            {
                if (kuryeSira >= cm.Couriers.Count) kuryeSira = 0;
                var c = cm.Couriers[kuryeSira++];
                if (c != null) KuryeAdim(c, hava);
            }
            if (kuryeler.Count > cm.Couriers.Count + 8)
            {
                silinecek.Clear();
                foreach (var k in kuryeler.Keys) if (k == null || !cm.Couriers.Contains(k)) silinecek.Add(k);
                foreach (var k in silinecek) kuryeler.Remove(k);
            }
        }

        void OnDestroy()
        {
            foreach (var m in kirliMat.Values) if (m != null) Destroy(m);
            kirliMat.Clear();
        }
    }
}
