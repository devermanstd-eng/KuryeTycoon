using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehrin kır ağaçları (u402; <see cref="HedefSehir.KirAgaclari"/>): korular, çit boyu, yol ve nehir kenarı. Binlerce ağaca
    /// nesne kurulmaz: 16 karelik parçalara ayrılır, görünen parçalar Graphics.RenderMeshInstanced ile çizilir. Parça kameraya yakınsa
    /// ayrıntılı, uzaksa en basit model. u404: bütünü uzakta olan 64 karelik bölge tek seferde çizilir (en uzak görünümde ~15.700 çağrı
    /// yerine ~1.000). u408: bahçe ve avlu eşyası (şablon adı "b_" ile başlar: tarh, masa, kulübe, çöp kutusu, çayır öbeği) de bu listededir;
    /// yalnız yakında çizilir. 24.12: yakın parçada görüş ve ayrıntı düzeyi kopya kopya seçilir (<see cref="CizYakin"/>; ekranın bir ucundaki tek
    /// ağaç 224 m'lik parçanın bütün eşyasını en ayrıntılı modelle çizdiriyordu: yakın karede 2,5-4,5 milyon üçgen). Bütün bölgeler uzaktayken ve çoğu ekrandayken hepsi tek parça çizilir (~400 çağrı yerine ~60). Süs: kilit, mevsim nesnesi, tıklama yok (mevsim rengi gölgelendiricide).
    /// </summary>
    public class HedefOrman : MonoBehaviour
    {
        const float ParcaBoyu = 16f;     // kare
        const float BolgeBoyu = 64f;     // kare; ParcaBoyu'nun katı
        const int EnCok = 500;           // tek çizimde kopya sınırı

        class Grup
        {
            public HedefSehir.Sablon sablon;
            public readonly List<Matrix4x4> liste = new List<Matrix4x4>();
            public Matrix4x4[][] parca;
            public float boy;            // en büyük ölçüsü (kare)
            public bool sus;             // bahçe / avlu eşyası: yalnız yakında
            public bool agac, uzakBos;
            public bool yatik;           // yoldaki kapak: gölge düşürmez
        }

        class Parca
        {
            public Bounds sinir;
            public readonly Dictionary<int, Grup> gruplar = new Dictionary<int, Grup>();
            public readonly List<Parca> alt = new List<Parca>();   // yalnız bölgede: içindeki küçük parçalar
        }

        readonly List<Parca> bolgeler = new List<Parca>();
        readonly List<Parca> gorunen = new List<Parca>();
        Parca hepsi;                 // bütün ağaçlar (süs hariç)
        readonly Plane[] duzlemler = new Plane[6];

        public static void Kur(Transform ust)
        {
            var agaclar = HedefSehir.KirAgaclari;
            if (!HedefSehir.Acik || agaclar == null || agaclar.Length == 0) return;
            var go = new GameObject("Hedef kır ağaçları");
            go.transform.SetParent(ust, false);
            go.AddComponent<HedefOrman>().Hazirla(agaclar);
        }

        void Hazirla(HedefSehir.Agac[] agaclar)
        {
            var dizin = new Dictionary<Vector2Int, Parca>();
            var bolgeDizin = new Dictionary<Vector2Int, Parca>();
            var kullanilan = new HashSet<int>();
            foreach (var a in agaclar) kullanilan.Add(SehirLevhasi(a.sablon));
            HedefSehir.TopluDoldur(kullanilan);      // yakın modeller birlikte, iş parçacıklarında
            var ilk = agaclar[0];
            hepsi = new Parca { sinir = new Bounds(new Vector3(ilk.x, ilk.y, Arazi.Z(ilk.x, ilk.y)), Vector3.zero) };
            foreach (var a in agaclar)
            {
                int sablon = SehirLevhasi(a.sablon);
                var sablonGo = HedefSehir.Al(sablon);
                if (sablonGo == null) continue;
                HedefSehir.Doldur(sablonGo);
                var yer = new Vector3(a.x, a.y, Arazi.Z(a.x, a.y));   // u404: tepelere oturur
                // şablon metre, yukarı +Y → dünya: 14 m = 1 kare, yukarı −Z
                var don = Quaternion.Euler(0f, 0f, a.aci) * Quaternion.Euler(-90f, 0f, 0f);
                if (Yatik(sablon)) don = HedefSehir.Egim(a.x, a.y) * don;      // u411: yoldaki kapak zemine yatar
                var m = Matrix4x4.TRS(yer, don, Vector3.one * (a.olcek / 14f));
                var b = Bul(bolgeDizin, a, BolgeBoyu, yer, out bool yeniBolge);
                if (yeniBolge) bolgeler.Add(b);
                var p = Bul(dizin, a, ParcaBoyu, yer, out bool yeniParca);
                if (yeniParca) b.alt.Add(p);
                if (Sus(sablon)) b.sinir.Encapsulate(yer); else { Ekle(b, sablon, yer, m); Ekle(hepsi, sablon, yer, m); }
                Ekle(p, sablon, yer, m);
            }
            Bitir(hepsi);
            foreach (var b in bolgeler)
            {
                Bitir(b);
                foreach (var p in b.alt) Bitir(p);
            }
        }

        static Parca Bul(Dictionary<Vector2Int, Parca> dizin, HedefSehir.Agac a, float boy, Vector3 yer, out bool yeni)
        {
            var k = new Vector2Int(Mathf.FloorToInt(a.x / boy), Mathf.FloorToInt(a.y / boy));
            yeni = !dizin.TryGetValue(k, out var p);
            if (yeni) dizin[k] = p = new Parca { sinir = new Bounds(yer, Vector3.zero) };
            return p;
        }

        /// <summary>u417: giriş / çıkış levhasında oynanan şehrin adı yazar. Çeşitler (_00 … _06) Marka.Sehirler sırasında ve art arda.</summary>
        static int SehirLevhasi(int sablon)
        {
            string ad = HedefSehir.SablonBilgisi(sablon)?.ad;
            if (ad == null || !ad.StartsWith("g_lv_sehir", System.StringComparison.Ordinal)) return sablon;
            int cizgi = ad.LastIndexOf('_');
            if (cizgi < 0 || !int.TryParse(ad.Substring(cizgi + 1), out int no)) return sablon;
            int yeni = sablon - no + Mathf.Clamp(Marka.AktifSehir, 0, Marka.Sehirler.Length - 1);
            var s = HedefSehir.SablonBilgisi(yeni);
            return s != null && s.ad.StartsWith(ad.Substring(0, cizgi + 1), System.StringComparison.Ordinal) ? yeni : sablon;
        }

        static float Boy(int sablon) { var s = HedefSehir.SablonBilgisi(sablon); return Mathf.Max(s.boy, Mathf.Max(s.en, s.derin)) / 14f; }

        static bool Sus(int sablon) => HedefSehir.SablonBilgisi(sablon).ad.StartsWith("b_", System.StringComparison.Ordinal);

        /// <summary>u411: yolda / kaldırımda düz duran kapak, ızgara, hissedilir taş.</summary>
        static bool Yatik(int sablon) => HedefSehir.SablonBilgisi(sablon).ad.StartsWith("b_yer", System.StringComparison.Ordinal);

        static void Ekle(Parca p, int sablon, Vector3 yer, Matrix4x4 m)
        {
            p.sinir.Encapsulate(yer);
            if (!p.gruplar.TryGetValue(sablon, out var g)) p.gruplar[sablon] = g = new Grup { sablon = HedefSehir.SablonBilgisi(sablon), sus = Sus(sablon), yatik = Yatik(sablon), boy = Boy(sablon), agac = HedefSehir.SablonBilgisi(sablon).ad.StartsWith("agac", System.StringComparison.Ordinal) };
            g.liste.Add(m);
        }

        static void Bitir(Parca p)
        {
            p.sinir.Expand(2f);      // taç ve boy payı
            var rng = new System.Random(7);
            foreach (var g in p.gruplar.Values)
            {
                // u405: karışık sıra: en uzak görünümde dizinin ilk yarısı çizilince seyrelme eşit dağılır
                for (int i = g.liste.Count - 1; i > 0; i--) { int j = rng.Next(i + 1); (g.liste[i], g.liste[j]) = (g.liste[j], g.liste[i]); }
                int n = (g.liste.Count + EnCok - 1) / EnCok;
                g.parca = new Matrix4x4[n][];
                for (int i = 0; i < n; i++) g.parca[i] = g.liste.GetRange(i * EnCok, Mathf.Min(EnCok, g.liste.Count - i * EnCok)).ToArray();
                g.liste.Clear();
                g.liste.TrimExcess();
            }
        }

        void LateUpdate()
        {
            var cam = Camera.main;
            if (cam == null || bolgeler.Count == 0) return;
            GeometryUtility.CalculateFrustumPlanes(cam, duzlemler);
            for (int k = 0; k < 6; k++) { var n = duzlemler[k].normal; duzlemV[k] = new Vector4(n.x, n.y, n.z, duzlemler[k].distance); }
            var kam = cam.transform.position;
            float tan = 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            gorunen.Clear();
            foreach (var b in bolgeler) if (GeometryUtility.TestPlanesAABB(duzlemler, b.sinir)) gorunen.Add(b);
            if (gorunen.Count * 5 >= bolgeler.Count * 3)
            {
                float ho = Oran(cam, kam, tan, hepsi.sinir);
                if (ho < GolgeOran) { Ciz(hepsi, 2, ho); return; }      // gölgesiz uzaklık: bölge bölge çizimle aynı görüntü
            }
            foreach (var b in gorunen)
            {
                float bo = Oran(cam, kam, tan, b.sinir);
                if (bo <= UzakOran) { Ciz(b, 2, bo); continue; }      // en yakın ucu bile uzak: hepsi tek seferde
                foreach (var p in b.alt)
                {
                    if (!GeometryUtility.TestPlanesAABB(duzlemler, p.sinir)) continue;
                    float oran = Oran(cam, kam, tan, p.sinir);
                    CizYakin(p, oran, kam, cam.orthographic ? 0f : tan, cam.orthographic ? 0.6f / oran : 0f);
                }
            }
        }

        const float UzakOran = 0.035f;
        const float GolgeOran = 0.012f;  // ağaç bundan uzakta gölge düşürmez
        const float SusOran = 0.045f;    // u408: bahçe eşyası bundan uzakta birkaç piksel

        /// <summary>Ağacın (~8 m) ekran boyuna oranı.</summary>
        static float Oran(Camera cam, Vector3 kam, float tan, Bounds s) =>
            0.6f / (cam.orthographic ? cam.orthographicSize * 2f : Mathf.Max(0.05f, Mathf.Sqrt(s.SqrDistance(kam)) * tan));

        // Kopya kopya seçim: ekran boyuna oranı bundan büyükse ayrıntılı / orta model (bahçe eşyası ve levha küçük: eşiği kendi boyuna göre)
        const float YakinPay = 0.030f, OrtaPay = 0.010f;      // 1080 satırda ~32 ve ~11 piksel
        const float AgacYakin = 0.13f;      // ağacın kendi boyu ekranın bu kadarını geçince ayrıntılı model: 1080 satırda ~140 piksel
        readonly Matrix4x4[][] tampon = { new Matrix4x4[EnCok], new Matrix4x4[EnCok], new Matrix4x4[EnCok] };
        readonly int[] tamponSay = new int[3];
        readonly Vector4[] duzlemV = new Vector4[6];

        /// <summary>
        /// Yakın parça: görünmeyen kopya atlanır, her kopya kendi uzaklığına göre üç modelden biriyle çizilir. Gölgesi ekrana düşebilecek
        /// kopya (boyunun birkaç katı dışarıda) atlanmaz. tan 0: ortografik, ekran yüksekliği boyOrto.
        /// </summary>
        void CizYakin(Parca p, float parcaOran, Vector3 kam, float tan, float boyOrto)
        {
            foreach (var g in p.gruplar.Values)
            {
                if (g.sus && parcaOran < SusOran) continue;
                bool golge = !g.yatik && parcaOran > (g.sus ? SusOran * 2f : GolgeOran);
                float pay = golge ? g.boy * 3.5f + 0.1f : g.boy + 0.05f;
                g.uzakBos = g.sablon.uzak == null || g.sablon.uzak.vertexCount == 0;      // uzak modeli olmayan küçük eşya
                tamponSay[0] = tamponSay[1] = tamponSay[2] = 0;
                foreach (var dizi in g.parca)
                    for (int i = 0; i < dizi.Length; i++)
                    {
                        float x = dizi[i].m03, y = dizi[i].m13, z = dizi[i].m23;
                        bool ic = true;
                        for (int k = 0; k < 6; k++)
                        {
                            var n = duzlemV[k];
                            if (n.x * x + n.y * y + n.z * z + n.w < -pay) { ic = false; break; }
                        }
                        if (!ic) continue;
                        float dx = x - kam.x, dy = y - kam.y, dz = z - kam.z;
                        float ekran = tan > 0f ? Mathf.Max(0.05f, Mathf.Sqrt(dx * dx + dy * dy + dz * dz)) * tan : boyOrto;
                        float agacOran = 0.6f / ekran;
                        if (g.sus && agacOran < SusOran) continue;
                        float kendi = g.boy / ekran;
                        int lod = !g.agac ? (kendi > YakinPay ? 0 : kendi > OrtaPay || g.uzakBos ? 1 : 2) : kendi > AgacYakin ? 0 : agacOran > UzakOran ? 1 : 2;
                        var t = tampon[lod];
                        t[tamponSay[lod]++] = dizi[i];
                        if (tamponSay[lod] == EnCok) { Gonder(p, g, lod, golge); tamponSay[lod] = 0; }
                    }
                for (int lod = 0; lod < 3; lod++) if (tamponSay[lod] > 0) Gonder(p, g, lod, golge);
            }
        }

        void Gonder(Parca p, Grup g, int lod, bool golge)
        {
            var s = g.sablon;
            var mesh = lod == 0 ? s.yakin : lod == 1 ? s.orta : s.uzak;
            var ms = lod == 0 ? s.yakinMat : lod == 1 ? s.ortaMat : s.uzakMat;
            if (mesh == null) return;
            for (int alt = 0; alt < ms.Length && alt < mesh.subMeshCount; alt++)
            {
                var rp = new RenderParams(ms[alt])
                {
                    worldBounds = p.sinir,
                    shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off,
                    receiveShadows = true,
                    layer = gameObject.layer
                };
                Graphics.RenderMeshInstanced(rp, mesh, alt, tampon[lod], tamponSay[lod]);
            }
        }

        void Ciz(Parca p, int lod, float oran)
        {
            foreach (var g in p.gruplar.Values)
            {
                if (g.sus && oran < SusOran) continue;
                var s = g.sablon;
                var mesh = lod == 0 ? s.yakin : lod == 1 ? s.orta : s.uzak;
                var ms = lod == 0 ? s.yakinMat : lod == 1 ? s.ortaMat : s.uzakMat;
                if (mesh == null) continue;
                for (int alt = 0; alt < ms.Length && alt < mesh.subMeshCount; alt++)
                {
                    var rp = new RenderParams(ms[alt])
                    {
                        worldBounds = p.sinir,
                        shadowCastingMode = !g.yatik && oran > (g.sus ? SusOran * 2f : GolgeOran) ? ShadowCastingMode.On : ShadowCastingMode.Off,
                        receiveShadows = true,
                        layer = gameObject.layer
                    };
                    foreach (var dizi in g.parca) Graphics.RenderMeshInstanced(rp, mesh, alt, dizi, oran < 0.0065f ? (dizi.Length + 1) / 2 : dizi.Length);
                }
            }
        }
    }
}
