using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>Panonun şehirdeki yeri. Numaralar hedef_reklam.bytes'taki tür alanıyla aynı (sırası değişmez, yenisi sona eklenir).</summary>
    public enum ReklamTuru { BinaDuvari, CatiUstu, YolKenari, DurakEkrani, KaldirimRaketi, MeydanEkrani, KopruPankarti, StadyumKenari }

    /// <summary>Yok: sahipsiz pano (uydurma genel reklam ya da "bu pano kiralık"). Sen: oyuncunun şirketi.</summary>
    public enum ReklamSahibi { Yok, Sen, Dukkan, Rakip }

    /// <summary>Panonun bir gösterim sırası: kimin reklamı.</summary>
    public struct ReklamIcerik
    {
        public ReklamSahibi sahip;
        /// <summary>Rakip: RivalCompany.Rakipler sırası. Dükkân: atlastaki dükkân gözü (<see cref="dukkan"/> boşsa). Yok: genel reklam, −1 kiralık.</summary>
        public int no;
        public Shop dukkan;
    }

    /// <summary>
    /// Şehrin reklam panoları: bina yan duvarı, çatı, yol kenarı, durak ekranı, kaldırım raketi, meydan ekranı, köprü pankartı, stadyum.
    /// Yalnız görüntü: para, denge ve kayıt etkisi yok.
    ///  • Yerler Resources/YeniSehir/hedef_reklam.bytes'tan (biçim: <see cref="Oku"/>). Dosya yoksa ya da bozuksa sessizce kapalı kalır.
    ///    Çerçeve ve ayak şehir modelinde; burası yalnız yüzü çizer.
    ///  • Afişler tek dokuda (<see cref="ReklamAtlasi"/>); bütün panolar tek malzemeyle, 64 karelik bölge başına bir RenderMeshInstanced
    ///    çağrısıyla çizilir. Hangi afişin görüneceği kopya başına değerle gider; kayma ReklamPano.shader'da (işlemciye karede iş yok).
    ///  • Durak, meydan ve stadyum ekranları dört reklamı sırayla kaydırır, gece parlar, oyun duraklayınca durur.
    ///  • Sahiplik şimdilik tohumla dağıtılır (<see cref="Dagit"/>). İleride geliştirme buraya bağlanır: <see cref="Panolar"/>,
    ///    <see cref="SahipAta"/>, <see cref="Bosalt"/>, <see cref="Pano.ilgi"/>. O zaman atamalar kayda da girmeli (anahtar: Pano.no).
    /// Unity'de derlenmeden yazıldı.
    /// </summary>
    public class ReklamPanolari : MonoBehaviour
    {
        const string Kaynak = "YeniSehir/hedef_reklam", GolgelendiriciAdi = "KuryeTycoon/ReklamPano";
        const float M = 14f;                 // metre / kare
        const float BolgeBoyu = 64f;         // kare
        const int EnCok = 200;               // tek çizimde kopya sınırı
        const int KayitBoyu = 36, TurSayisi = 8;
        /// <summary>
        /// Verideki yaw'a eklenen derece. 0: City3D.AddPrefab ve HedefOrman düzeni (0 kuzey / +y, 90 batı, 180 güney, 270 doğu).
        /// Üretici açıyı atan2(z, x) ile yazarsa (0 doğu, 90 kuzey) −90 olmalı.
        /// </summary>
        const float YawSapma = 0f;
        const float OnePay = 0.02f;          // yüz çerçevenin 2 cm önünde (metre)
        /// <summary>Ekranda bir reklamın süresi (sn; son %10'u kayma) ve sıradaki reklam sayısı. Gölgelendiriciyle aynı olmalı.</summary>
        public const float Sure = 7f;
        public const int SiraSayisi = 4;

        /// <summary>Bir pano. İçeriği <see cref="SahipAta"/> ile değiştir.</summary>
        public class Pano
        {
            public int no;                   // verideki sıra: aynı veri dosyasında kalıcı kimlik
            public ReklamTuru tur;
            public Vector3 yer;              // yüzün alt ortası (dünya)
            public float aci, en, boy;       // derece, metre
            public Vector2Int kare;
            public int semt;                 // CityMap.RegionOf (1–5)
            /// <summary>Görünürlük (0–1): yüz alanı ve yer türünden. Şimdilik hiçbir hesaba girmez.</summary>
            public float ilgi;
            /// <summary>Sabit panoda 1, kayan ekranda <see cref="SiraSayisi"/> reklam.</summary>
            public ReklamIcerik[] icerik;
            /// <summary>Binası kurulmayan (yerine dükkân ya da merkez ofis gelen) duvar ve çatı panosu gizlidir.</summary>
            public bool gizli;
            public bool Kayan => icerik.Length > 1;
            internal Dizi dizi;
            internal int sira;
        }

        struct Ham { public float x, z, y, yaw, en, boy; public int tur, tx, ty; }

        /// <summary>Tek çizim çağrısı: büyük yüzler başta, uzakta yalnız onlar çizilir.</summary>
        internal class Dizi
        {
            public Pano[] pano;
            public int buyuk;
            public Matrix4x4[] matris;
            public Vector4[] icerik, bilgi, olcu;
            public MaterialPropertyBlock deger;
            public bool kirli = true;
        }

        class Bolge
        {
            public Bounds sinir;
            public readonly List<Pano> panolar = new List<Pano>();
            public readonly List<Dizi> diziler = new List<Dizi>();
        }

        static readonly int IcerikId = Shader.PropertyToID("_PanoIcerik"), BilgiId = Shader.PropertyToID("_PanoBilgi"), OlcuId = Shader.PropertyToID("_PanoOlcu"),
                            ZamanId = Shader.PropertyToID("_ReklamZaman"), AtlasId = Shader.PropertyToID("_ReklamAtlas");

        // tür başına ilgi katsayısı (sıra: ReklamTuru)
        static readonly float[] IlgiKat = { 0.8f, 0.9f, 1f, 1.6f, 1.4f, 1.5f, 0.9f, 1.1f };
        static readonly Pano[] BosListe = new Pano[0];

        static ReklamPanolari ben;
        static Ham[] ham;
        static bool okundu;

        Pano[] panolar = BosListe;
        readonly List<Bolge> bolgeler = new List<Bolge>();
        readonly Plane[] duzlemler = new Plane[6];
        readonly Shop[] dukkanlar = new Shop[ReklamAtlasi.DukkanGozu];
        ReklamAtlasi atlas;
        Material malzeme;
        Mesh yuz;
        float zaman, denetim;
        int afisImza, dagitimImza, yazilanSurum;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { ben = null; ham = null; okundu = false; }

        // ---------------------------------------------------------------- dışarıya açık

        /// <summary>Şehirdeki bütün panolar; sistem kapalıysa boş.</summary>
        public static IReadOnlyList<Pano> Panolar => ben != null ? ben.panolar : BosListe;

        /// <summary>
        /// Panoya reklam veren atar. no: Rakip için Rakipler sırası; dukkan: Dükkân için. sira: kayan ekranda gösterim sırası
        /// (0–3), −1 hepsi. Yalnız görüntü; ücret, süre ve kayıt çağıranın işi. Şehir yeniden kurulunca atamalar sıfırlanır.
        /// </summary>
        public static void SahipAta(Pano p, ReklamSahibi sahip, int no = 0, Shop dukkan = null, int sira = -1)
        {
            if (p == null || (sahip == ReklamSahibi.Dukkan && dukkan == null)) return;
            var ic = new ReklamIcerik { sahip = sahip, no = no, dukkan = sahip == ReklamSahibi.Dukkan ? dukkan : null };
            for (int i = 0; i < p.icerik.Length; i++) if (sira < 0 || i == sira) p.icerik[i] = ic;
            if (ben != null && ic.dukkan != null) ben.DukkanGozuAc(ic.dukkan);
            if (p.dizi != null) p.dizi.kirli = true;
        }

        /// <summary>Panoyu boşaltır: "bu pano kiralık" afişi.</summary>
        public static void Bosalt(Pano p) => SahipAta(p, ReklamSahibi.Yok, -1);

        // ---------------------------------------------------------------- kurulum

        public static void Kur(Transform ust)
        {
            if (!HedefSehir.Acik || CityMap.I == null || SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null) return;
            if (!okundu)
            {
                okundu = true;
                var ta = Resources.Load<TextAsset>(Kaynak);
                if (ta != null)
                {
                    try { ham = Oku(ta.bytes); }
                    catch (Exception) { ham = null; }
                    Resources.UnloadAsset(ta);
                }
            }
            if (ham == null || ham.Length == 0)
            {
                Debug.LogWarning("Kurye Tycoon · reklam panoları kapalı: hedef_reklam.bytes yok ya da bozuk; pano yüzleri boş kalır.");
                return;
            }
            var sh = Shader.Find(GolgelendiriciAdi);
            if (sh == null || !sh.isSupported)
            {
                Debug.LogWarning("Kurye Tycoon · reklam panoları kapalı: " + GolgelendiriciAdi + (sh == null ? " bulunamadı" : " bu ekran kartında derlenmedi") + "; pano yüzleri boş kalır.");
                return;
            }
            var go = new GameObject("Reklam panoları");
            go.transform.SetParent(ust, false);
            go.AddComponent<ReklamPanolari>().Hazirla(sh);
        }

        /// <summary>
        /// Biçim (küçük uçlu): int32 imza 'RKL1', int32 n, n × { float x, z, y (metre; yüzün alt ortası, y zeminden), float yaw,
        /// float en, float boy (metre), int32 tür, int32 tx, int32 ty }. Bozuksa null. Örnek üretici: Tools/reklam_baca_ornek.py.
        /// </summary>
        static Ham[] Oku(byte[] b)
        {
            if (!ImzaTamam(b, 'R', 'K', 'L', '1')) return null;
            int n = BitConverter.ToInt32(b, 4), p = 8;
            if (n < 0 || (long)n * KayitBoyu + 8 != b.Length) return null;
            float F() { float v = BitConverter.ToSingle(b, p); p += 4; return v; }
            int I() { int v = BitConverter.ToInt32(b, p); p += 4; return v; }
            var r = new Ham[n];
            for (int i = 0; i < n; i++)
            {
                Ham h;
                h.x = F(); h.z = F(); h.y = F(); h.yaw = F(); h.en = F(); h.boy = F();
                h.tur = I(); h.tx = I(); h.ty = I();
                float top = h.x + h.z + h.y + h.yaw + h.en + h.boy;
                if (float.IsNaN(top) || float.IsInfinity(top) || h.en <= 0f || h.boy <= 0f || h.tur < 0 || h.tur >= TurSayisi) return null;
                r[i] = h;
            }
            return r;
        }

        /// <summary>İmza: baytlar "RKL1" sırasında ya da C'deki 'RKL1' sabiti gibi ters.</summary>
        internal static bool ImzaTamam(byte[] b, char c0, char c1, char c2, char c3)
        {
            if (b == null || b.Length < 8) return false;
            return (b[0] == c0 && b[1] == c1 && b[2] == c2 && b[3] == c3) || (b[0] == c3 && b[1] == c2 && b[2] == c1 && b[3] == c0);
        }

        static bool KayanTur(ReklamTuru t) => t == ReklamTuru.DurakEkrani || t == ReklamTuru.MeydanEkrani || t == ReklamTuru.StadyumKenari;

        void Hazirla(Shader sh)
        {
            ben = this;
            // Malzeme dosyası, toplu çizim çeşidinin oyun paketinden atılmaması için (Resources/Gorsel/ReklamPano_derleme.mat)
            var kalip = Resources.Load<Material>("Gorsel/ReklamPano_derleme");   // dil:yok
            malzeme = kalip != null && kalip.shader == sh ? new Material(kalip) : new Material(sh);
            malzeme.name = "Reklam panosu";   // dil:yok
            malzeme.enableInstancing = true;
            YuzKur();
            DukkanlariSec();
            var map = CityMap.I;
            var dizin = new Dictionary<Vector2Int, Bolge>();
            panolar = new Pano[ham.Length];
            for (int i = 0; i < ham.Length; i++)
            {
                var h = ham[i];
                float x = h.x / M, y = h.z / M, aci = h.yaw + YawSapma, r = aci * Mathf.Deg2Rad;
                // zemin: çevre mesh'i gibi (nehir yatağına çökmez: köprü pankartı); yükseklik −Z
                var yer = new Vector3(x - Mathf.Sin(r) * OnePay / M, y + Mathf.Cos(r) * OnePay / M, Mathf.Min(0f, Arazi.Z(x, y)) - h.y / M);
                var p = new Pano
                {
                    no = i, tur = (ReklamTuru)h.tur, yer = yer, aci = aci, en = h.en, boy = h.boy,
                    kare = h.tx < 0 || h.ty < 0 ? map.HQTile : new Vector2Int(h.tx, h.ty)     // −1: kırda, merkez ofisin semtinde sayılır
                };
                p.semt = CityMap.RegionOf(p.kare);
                p.ilgi = Mathf.Clamp01(Mathf.Sqrt(p.en * p.boy) / 10f * IlgiKat[h.tur]);
                p.gizli = (p.tur == ReklamTuru.BinaDuvari || p.tur == ReklamTuru.CatiUstu) && GovdeYok(x, y);
                Dagit(p);
                panolar[i] = p;
                if (p.gizli) continue;
                var k = new Vector2Int(Mathf.FloorToInt(x / BolgeBoyu), Mathf.FloorToInt(y / BolgeBoyu));
                if (!dizin.TryGetValue(k, out var b))
                {
                    dizin[k] = b = new Bolge { sinir = new Bounds(yer, Vector3.zero) };
                    bolgeler.Add(b);
                }
                float yari = p.en * 0.5f / M;
                b.sinir.Encapsulate(new Bounds(yer - new Vector3(0f, 0f, p.boy * 0.5f / M), new Vector3(yari * 2f, yari * 2f, p.boy / M)));
                b.panolar.Add(p);
            }
            foreach (var b in bolgeler) Bitir(b);
            atlas = gameObject.AddComponent<ReklamAtlasi>();
        }

        /// <summary>
        /// Panonun gövdesi binasıyla birlikte konmadı (yerine dükkân ya da merkez ofis geldi). u422: eskiden yakındaki herhangi bir dükkân
        /// yüzü gizliyordu; gövde yerinde durduğu için pano boş görünüyordu.
        /// </summary>
        static bool GovdeYok(float x, float y)
        {
            foreach (var k in City3D.KonmayanPanolar) if ((k - new Vector2(x, y)).sqrMagnitude < 0.12f * 0.12f) return true;
            return false;
        }

        /// <summary>
        /// Şimdilik görüntü amaçlı dağıtım (tohumlu, her oyunda aynı): %47 uydurma genel marka, %30 dükkân, %16 rakip, %7 kiralık.
        /// Oyuncunun reklamı hiçbir yerde kendiliğinden çıkmaz (<see cref="SahipAta"/>).
        /// </summary>
        static void Dagit(Pano p)
        {
            var rng = new System.Random(p.no * 7919 + 4711);
            p.icerik = new ReklamIcerik[KayanTur(p.tur) ? SiraSayisi : 1];
            int genel = rng.Next(ReklamAtlasi.GenelGozu), dukkan = rng.Next(ReklamAtlasi.DukkanGozu), rakip = rng.Next(3);
            for (int i = 0; i < p.icerik.Length; i++)
            {
                double z = rng.NextDouble();
                ReklamIcerik ic = default;
                if (z < 0.47) ic.no = (genel + i * 3) % ReklamAtlasi.GenelGozu;      // aynı ekranda aynı reklam art arda gelmesin
                else if (z < 0.77) { ic.sahip = ReklamSahibi.Dukkan; ic.no = (dukkan + i * 5) % ReklamAtlasi.DukkanGozu; }
                else if (z < 0.93) { ic.sahip = ReklamSahibi.Rakip; ic.no = (rakip + i) % 3; }
                else ic.no = -1;
                p.icerik[i] = ic;
            }
        }

        static bool Kucuk(Pano p) => p.en * p.boy < 6f;

        static void Bitir(Bolge b)
        {
            b.sinir.Expand(0.1f);
            for (int bas = 0; bas < b.panolar.Count; bas += EnCok)
            {
                var l = b.panolar.GetRange(bas, Mathf.Min(EnCok, b.panolar.Count - bas));
                var sirali = new List<Pano>(l.Count);
                foreach (var p in l) if (!Kucuk(p)) sirali.Add(p);
                int buyuk = sirali.Count;
                foreach (var p in l) if (Kucuk(p)) sirali.Add(p);
                int n = sirali.Count;
                var d = new Dizi
                {
                    pano = sirali.ToArray(), buyuk = buyuk, matris = new Matrix4x4[n],
                    icerik = new Vector4[n], bilgi = new Vector4[n], olcu = new Vector4[n], deger = new MaterialPropertyBlock()
                };
                for (int i = 0; i < n; i++)
                {
                    var p = d.pano[i];
                    p.dizi = d; p.sira = i;
                    // yerel: x en, y yukarı, +Z bakılan yön → dünya (HedefOrman düzeni)
                    d.matris[i] = Matrix4x4.TRS(p.yer, Quaternion.Euler(0f, 0f, p.aci) * Quaternion.Euler(-90f, 0f, 0f), new Vector3(p.en / M, p.boy / M, 1f / M));
                }
                b.diziler.Add(d);
            }
        }

        /// <summary>Birim yüz: x −0,5…0,5, y 0…1, +Z'ye bakar. Karşıdan bakanın sağı −X olduğu için u ters.</summary>
        void YuzKur()
        {
            yuz = new Mesh { name = "Reklam yüzü" };   // dil:yok
            yuz.vertices = new[] { new Vector3(0.5f, 0f, 0f), new Vector3(0.5f, 1f, 0f), new Vector3(-0.5f, 1f, 0f), new Vector3(-0.5f, 0f, 0f) };
            yuz.normals = new[] { Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward };
            yuz.uv = new[] { new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(1f, 1f), new Vector2(1f, 0f) };
            yuz.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            yuz.RecalculateBounds();
        }

        void OnDestroy()
        {
            if (ben == this) ben = null;
            if (malzeme != null) Destroy(malzeme);
            if (yuz != null) Destroy(yuz);
        }

        // ---------------------------------------------------------------- reklam verenler

        static bool Uygun(Shop s) => s != null && s.def != null && !s.own && !s.kargo && !s.isletme && !s.mutfak;

        /// <summary>Atlasa girecek dükkânlar: tohumlu seçim, bütün şehirden.</summary>
        void DukkanlariSec()
        {
            var l = new List<Shop>();
            foreach (var s in CityMap.I.Shops) if (Uygun(s)) l.Add(s);
            var rng = new System.Random(24);
            for (int i = l.Count - 1; i > 0; i--) { int j = rng.Next(i + 1); (l[i], l[j]) = (l[j], l[i]); }
            for (int i = 0; i < dukkanlar.Length; i++) dukkanlar[i] = i < l.Count ? l[i] : null;
        }

        /// <summary>Atanan dükkânın atlasta yeri yoksa, atanmış başka bir dükkânın kullanmadığı bir göz ona verilir.</summary>
        void DukkanGozuAc(Shop s)
        {
            if (Array.IndexOf(dukkanlar, s) >= 0) return;
            var dolu = new HashSet<Shop>();
            foreach (var p in panolar) foreach (var ic in p.icerik) if (ic.dukkan != null) dolu.Add(ic.dukkan);
            int goz = -1;
            for (int i = 0; i < dukkanlar.Length && goz < 0; i++) if (dukkanlar[i] == null || !dolu.Contains(dukkanlar[i])) goz = i;
            if (goz < 0) return;      // bütün gözler atanmış dükkânlarda: pano genel reklama döner
            dukkanlar[goz] = s;
            denetim = 0f;
        }

        static bool RakipVar(int i)
        {
            var r = RivalCompany.I != null && i < ReklamAtlasi.RakipGozu ? RivalCompany.I.RakipAt(i) : null;
            return r != null && !r.satinAlindi;
        }

        /// <summary>İçeriğin atlas gözü. Reklam veren artık yoksa (satın alınan rakip, kapanan dükkân) genel reklam.</summary>
        int Goz(ReklamIcerik ic, int yedek)
        {
            switch (ic.sahip)
            {
                case ReklamSahibi.Sen: return ReklamAtlasi.SenIlk;
                case ReklamSahibi.Rakip:
                    if (RakipVar(ic.no)) return ReklamAtlasi.RakipIlk + ic.no;
                    break;
                case ReklamSahibi.Dukkan:
                    int g = ic.dukkan != null ? Array.IndexOf(dukkanlar, ic.dukkan) : ic.no;
                    if (g >= 0 && g < dukkanlar.Length && dukkanlar[g] != null && !DukkanSagligi.Kapali(dukkanlar[g])) return ReklamAtlasi.DukkanIlk + g;
                    break;
                default:
                    if (ic.no < 0) return ReklamAtlasi.Kiralik;
                    yedek = ic.no;
                    break;
            }
            return ReklamAtlasi.GenelIlk + yedek % ReklamAtlasi.GenelGozu;
        }

        /// <summary>Saniyede bir: şirket, dil, dükkân ya da rakip değiştiyse afişler; semt açıldıysa ya da reklam veren gittiyse dağıtım yenilenir.</summary>
        void Denetle()
        {
            var map = CityMap.I;
            if (map == null) return;
            foreach (var s in dukkanlar) if (s != null && !map.Shops.Contains(s)) { DukkanlariSec(); break; }   // kayıt yüklendi
            int a, d;
            unchecked
            {
                a = CompanyProfile.Surum * 31 + (CompanyProfile.Name ?? "").GetHashCode();
                a = a * 31 + CompanyProfile.Primary.GetHashCode();
                a = a * 31 + CompanyProfile.Secondary.GetHashCode();
                a = a * 31 + CompanyProfile.ArmaSimge * 64 + CompanyProfile.ArmaDesen;
                a = a * 31 + CompanyProfile.ArmaRenk.GetHashCode();
                a = a * 31 + (int)Dil.Aktif;
                d = map.UnlockLevel;
                foreach (var s in dukkanlar)
                {
                    a = a * 31 + (s != null ? s.Name.GetHashCode() : 0);
                    d = d * 31 + (s == null ? 2 : DukkanSagligi.Kapali(s) ? 1 : 0);
                }
                for (int i = 0; i < ReklamAtlasi.RakipGozu; i++)
                {
                    var r = RivalCompany.I != null ? RivalCompany.I.RakipAt(i) : null;
                    a = a * 31 + (r != null ? (r.ad ?? "").GetHashCode() ^ r.renk.GetHashCode() : 0);
                    d = d * 31 + (RakipVar(i) ? 1 : 0);
                }
            }
            atlas.Yokla();
            if (a != afisImza || atlas.YenilemeGerek)
            {
                afisImza = a;
                atlas.Ciz(dukkanlar);
            }
            else if (d == dagitimImza) return;
            dagitimImza = d;
            HepsiKirli();                // afiş yenilendiyse dükkân gözleri de değişmiş olabilir
        }

        /// <summary>Atlas her yayınlandığında bir satır: kaç yüz var, kaçının bütün afişleri çizili, kaçı boş. Boş 0 olmalı.</summary>
        void DolulukYaz()
        {
            int gizli = 0, dolu = 0, bos = 0, kiralik = 0;
            foreach (var p in panolar)
            {
                if (p.gizli) { gizli++; continue; }
                int bicim = (int)ReklamAtlasi.BicimSec(p.en / p.boy);
                bool tam = p.dizi != null;
                for (int k = 0; k < p.icerik.Length; k++)
                {
                    int g = Goz(p.icerik[k], p.no + k);
                    if (!atlas.Dolu(bicim, g)) tam = false;
                    if (k == 0 && g == ReklamAtlasi.Kiralik) kiralik++;
                }
                if (tam) dolu++; else bos++;
            }
            string s = $"Kurye Tycoon · reklam panoları: {panolar.Length} yüz, dolu {dolu}, boş {bos}, binası kurulmayan {gizli}; kiralık afişi gösteren {kiralik}, yedek çizilen afiş {atlas.YedekSay}, deneme {atlas.Deneme}";
            if (bos > 0) Debug.LogWarning(s); else Debug.Log(s);
        }

        void HepsiKirli()
        {
            foreach (var b in bolgeler) foreach (var x in b.diziler) x.kirli = true;
        }

        void Doldur(Dizi d)
        {
            d.kirli = false;
            var map = CityMap.I;
            for (int i = 0; i < d.pano.Length; i++)
            {
                var p = d.pano[i];
                Vector4 ic = default;
                for (int k = 0; k < SiraSayisi; k++) ic[k] = Goz(p.icerik[k % p.icerik.Length], p.no + k);
                d.icerik[i] = ic;
                float oran = p.en / p.boy;
                bool acik = map == null || map.IsUnlocked(p.kare);
                int kip = !p.Kayan ? 0 : p.tur == ReklamTuru.DurakEkrani ? 2 : 1;     // durakta afiş yukarı kayar, meydan ve stadyumda yana
                d.bilgi[i] = new Vector4((int)ReklamAtlasi.BicimSec(oran), kip, acik ? 0f : 1f, p.no * 0.618034f % 1f);
                d.olcu[i] = new Vector4(oran, p.Kayan ? 1.15f : 0.72f, 0f, 0f);
            }
            d.deger.SetVectorArray(IcerikId, d.icerik);
            d.deger.SetVectorArray(BilgiId, d.bilgi);
            d.deger.SetVectorArray(OlcuId, d.olcu);
        }

        // ---------------------------------------------------------------- çizim

        void LateUpdate()
        {
            if (atlas == null) return;
            denetim -= Time.unscaledDeltaTime;
            if (denetim <= 0f) { denetim = 1f; Denetle(); }
            if (!atlas.Hazir) return;                            // ilk çizim birkaç kare sürer
            if (yazilanSurum != atlas.Surum) { yazilanSurum = atlas.Surum; HepsiKirli(); DolulukYaz(); }
            var saat = GameClock.I;
            if (saat != null && !saat.Paused && !saat.EventPause)
                zaman = Mathf.Repeat(zaman + Mathf.Min(Time.deltaTime, 0.1f), Sure * SiraSayisi * 64f);   // tam tur: başa dönerken sıçramaz
            var cam = Camera.main;
            if (cam == null) return;
            malzeme.SetFloat(ZamanId, zaman / Sure);
            malzeme.SetTexture(AtlasId, atlas.Doku);
            GeometryUtility.CalculateFrustumPlanes(cam, duzlemler);
            var kam = cam.transform.position;
            float tan = 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            foreach (var b in bolgeler)
            {
                if (!GeometryUtility.TestPlanesAABB(duzlemler, b.sinir)) continue;
                // 4 metrelik yüzün ekran boyuna oranı (bölgenin en yakın ucunda)
                float oran = 4f / M / (cam.orthographic ? cam.orthographicSize * 2f : Mathf.Max(0.05f, Mathf.Sqrt(b.sinir.SqrDistance(kam)) * tan));
                if (oran < 0.002f) continue;
                foreach (var d in b.diziler)
                {
                    int n = oran < 0.007f ? d.buyuk : d.pano.Length;
                    if (n == 0) continue;
                    if (d.kirli) Doldur(d);
                    var rp = new RenderParams(malzeme)
                    {
                        worldBounds = b.sinir,
                        matProps = d.deger,
                        shadowCastingMode = ShadowCastingMode.Off,      // gölge şehir modelindeki gövdeden
                        receiveShadows = true,
                        layer = gameObject.layer
                    };
                    Graphics.RenderMeshInstanced(rp, yuz, 0, d.matris, n);
                }
            }
        }
    }
}
