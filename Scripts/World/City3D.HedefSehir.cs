using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehir (u401, <see cref="HedefSehir"/>): hazır yerleşimi (bina, ağaç, park etmiş araç, lamba) şehre koyar. Dükkânların ve
    /// merkez ofisin satırına ayrılan arsalardaki binalar atlanır (oraya kendi binaları kurulmuştur).
    /// </summary>
    public partial class City3D
    {
        /// <summary>u411: şirketin garajının binası (etiket buraya oturur); yoksa HQTile.</summary>
        public Vector2 MerkezYeri => garajYeri ?? (CityMap.I != null ? (Vector2)CityMap.I.HQTile : Vector2.zero);
        Vector2? garajYeri;
        GameObject garajTabela;
        Material garajTabelaMat;
        Mesh garajTabelaMesh;

        // garajın ölçüleri (m, arsa ekseninde: u sağa, v içeri): Tools/HedefSehir~/garaj.h ile aynı
        const float GarajEn = 20f, TabelaU = 6.3f, TabelaV = 8.8f - 0.175f, TabelaY = 4.78f, TabelaEn = 5.6f, TabelaBoy = 1.4f, GarajOrtaU = 8.4f, GarajOrtaV = 14.3f;

        /// <summary>
        /// Tabelanın yüzü: şirketin arması ve adı (MarkaDokusu.Ad, 4:1; ad, renk ya da arma değişince doku kendiliğinden yenilenir).
        /// Çerçevesi ve lambaları şablonda.
        /// </summary>
        void GarajTabelasi(HedefSehir.Yer y)
        {
            float a = y.aci * Mathf.Deg2Rad, k = y.olcek / 14f;
            var disa = new Vector2(Mathf.Cos(a), Mathf.Sin(a));      // ön yön: arsadan yola
            var iceri = -disa;
            var sag = new Vector2(iceri.y, -iceri.x);                // şablonun u ekseni
            var on = new Vector2(y.x, y.y);
            Vector2 P(float u, float v) => on + sag * ((u - GarajEn * 0.5f) * k) + iceri * (v * k);
            garajYeri = P(GarajOrtaU, GarajOrtaV);
            if (CityMap.I != null) heightByTile[CityMap.I.HQTile] = 6.6f * k;
            if (garajTabela != null) Destroy(garajTabela);
            if (garajTabelaMat != null) Destroy(garajTabelaMat);
            if (garajTabelaMesh != null) Destroy(garajTabelaMesh);
            var sh = Shader.Find("KuryeTycoon/GarajToon");
            if (sh == null) sh = Shader.Find("Universal Render Pipeline/Unlit");
            if (sh == null) return;
            garajTabelaMat = new Material(sh) { name = MarkaDokusu.AdMalzemesi };
            if (garajTabelaMat.HasProperty("_Cull")) garajTabelaMat.SetFloat("_Cull", 0f);
            MarkaDokusu.Bagla(garajTabelaMat);
            float taban = Arazi.Z(on.x, on.y) - y.ek;                // −Z yukarı; şablon ön yüzünün ortasına göre oturur
            Vector3 N(float u, float yuk) { var q = P(u, TabelaV); return new Vector3(q.x, q.y, taban - yuk * k); }
            float u0 = TabelaU - TabelaEn * 0.5f, u1 = TabelaU + TabelaEn * 0.5f, y0 = TabelaY - TabelaBoy * 0.5f, y1 = TabelaY + TabelaBoy * 0.5f;
            var n = new Vector3(disa.x, disa.y, 0f);
            garajTabelaMesh = new Mesh { name = "Garaj tabelası" };
            garajTabelaMesh.vertices = new[] { N(u0, y0), N(u1, y0), N(u1, y1), N(u0, y1) };
            garajTabelaMesh.normals = new[] { n, n, n, n };
            garajTabelaMesh.uv = new[] { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(0f, 1f) };
            garajTabelaMesh.colors32 = new[] { (Color32)Color.white, (Color32)Color.white, (Color32)Color.white, (Color32)Color.white };
            garajTabelaMesh.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            garajTabelaMesh.RecalculateBounds();
            garajTabela = new GameObject("Garaj tabelası");
            garajTabela.transform.SetParent(root, false);
            garajTabela.AddComponent<MeshFilter>().sharedMesh = garajTabelaMesh;
            var mr = garajTabela.AddComponent<MeshRenderer>();
            mr.sharedMaterial = garajTabelaMat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        /// <summary>Kurulan hedef yapının zeminden ek yüksekliği (kare); AddPrefabIc okur.</summary>
        float hedefEk;

        /// <summary>Binasıyla birlikte konmayan duvar ve çatı panoları (kare; ReklamPanolari yüzünü de çizmez).</summary>
        internal static readonly List<Vector2> KonmayanPanolar = new List<Vector2>();

        /// <summary>Dükkânlara ayrılan arsalar (son kurulum): dükkân binası sonradan yenilenince komşu hesabında yine boş sayılır.</summary>
        bool[] hedefDolu;

        /// <summary>Plan dikdörtgeni (kare biriminde): merkez, enine ve içeri yön, yarı en, yarı boy.</summary>
        struct PlanKutu
        {
            public Vector2 c, u, v;
            public float a, b;
            public PlanKutu(Vector2 on, float aci, float en, float derin)      // on: ön yüzün ortası; aci: dışa yön (derece)
            {
                float r = aci * Mathf.Deg2Rad;
                v = new Vector2(-Mathf.Cos(r), -Mathf.Sin(r));
                u = new Vector2(v.y, -v.x);
                a = en * 0.5f; b = derin * 0.5f;
                c = on + v * b;
            }
            static bool Ayrik(in PlanKutu p, in PlanKutu q, Vector2 e, float pay)
            {
                float rp = p.a * Mathf.Abs(Vector2.Dot(p.u, e)) + p.b * Mathf.Abs(Vector2.Dot(p.v, e));
                float rq = q.a * Mathf.Abs(Vector2.Dot(q.u, e)) + q.b * Mathf.Abs(Vector2.Dot(q.v, e));
                return Mathf.Abs(Vector2.Dot(p.c - q.c, e)) >= rp + rq - pay;
            }
            /// <summary>İki dikdörtgen pay'dan çok iç içe mi.</summary>
            public static bool Kesisir(in PlanKutu p, in PlanKutu q, float pay) =>
                !Ayrik(p, q, p.u, pay) && !Ayrik(p, q, p.v, pay) && !Ayrik(p, q, q.u, pay) && !Ayrik(p, q, q.v, pay);
        }

        const float GirmePayi = 0.15f / 14f;
        /// <summary>Dükkân modelinin komşuya sığmak için inebileceği en küçük ölçek.</summary>
        const float EnKucukOlcek = 0.8f;
        readonly Dictionary<Vector2Int, PlanKutu> hedefDukkanKutu = new Dictionary<Vector2Int, PlanKutu>();

        static bool HedefYapiMi(string ad) =>
            !(ad.StartsWith("e_", System.StringComparison.Ordinal) || ad.StartsWith("agac", System.StringComparison.Ordinal) ||
              ad.StartsWith("araba", System.StringComparison.Ordinal) || ad.StartsWith("ticari", System.StringComparison.Ordinal) ||
              ad.StartsWith("kamyon", System.StringComparison.Ordinal) || ad.StartsWith("otobus", System.StringComparison.Ordinal) ||
              ad.StartsWith("motor", System.StringComparison.Ordinal) || ad.StartsWith("bisiklet", System.StringComparison.Ordinal) ||
              ad.StartsWith("lamba", System.StringComparison.Ordinal) || ad.StartsWith("isik", System.StringComparison.Ordinal) ||
              ad.StartsWith("is_", System.StringComparison.Ordinal) || ad.StartsWith("gecit", System.StringComparison.Ordinal) ||
              ad.StartsWith("meydan", System.StringComparison.Ordinal) || ad.StartsWith("ul_", System.StringComparison.Ordinal));

        static PlanKutu YerKutusu(in HedefSehir.Yer y, HedefSehir.Sablon s) =>
            new PlanKutu(new Vector2(y.x, y.y), y.aci, s.en * y.olcek / 14f, s.derin * y.olcek / 14f);

        /// <summary>
        /// Dükkân (ya da merkez ofis) modelini hedef şehrin yapıları arasına sığdırır: cephe, yerine geçtiği yapının cephesine iner;
        /// model komşuya girmeyene dek önce yana ve geriye kayar, sonra küçülür (en çok <see cref="EnKucukOlcek"/>'e: daha küçüğü
        /// yanındaki evlerin yanında kulübe gibi duruyordu). Yola doğru hiç kaymaz. Yine sığmazsa en az yapıya değen yerde kalır;
        /// değdiği komşu yapı konmaz (<see cref="HedefYerlestir"/>, hedefDukkanKutu'ya bakar).
        /// </summary>
        void HedefSigdir(YeniSehir.Veri v, int r, Vector2Int kare, float enM, float derinM, float aci, ref Vector2 on, ref float olcek)
        {
            float ar = aci * Mathf.Deg2Rad;
            var disa = new Vector2(Mathf.Cos(ar), Mathf.Sin(ar));
            var yan = new Vector2(-disa.y, disa.x);
            int kapi = v.adres_kapi[r];
            var benim = new HashSet<int>();
            for (int j = v.adres_bas[r]; j < v.adres_bas[r + 1]; j++) benim.Add(v.adres_arsa[j]);
            var komsu = new List<PlanKutu>();
            bool yenileme = hedefDukkanKutu.TryGetValue(kare, out var eskiKutu);      // dükkân binası sonradan yenileniyor
            var bedel = new List<float>();      // sığmazsa: komşuyu kaldırmanın bedeli (plan alanı; kaldırılamayan çok pahalı)
            const float Kaldirilamaz = 1000f;
            foreach (var y in HedefSehir.Yerler)
            {
                if (Mathf.Abs(y.x - on.x) > 6f || Mathf.Abs(y.y - on.y) > 6f) continue;
                var s = HedefSehir.SablonBilgisi(y.sablon);
                if (s == null || !HedefYapiMi(s.ad)) continue;
                bool bos = false;
                for (int j = y.arsa0; j >= 0 && j <= y.arsa1; j++)
                    if (benim.Contains(j) || (hedefDolu != null && j < hedefDolu.Length && hedefDolu[j])) { bos = true; break; }
                if (y.arsa0 >= 0 && kapi >= y.arsa0 && kapi <= y.arsa1)
                {
                    // yapı üreticide yoldan geri çekilmişse dükkân da o hatta durur
                    float ileri = Vector2.Dot(new Vector2(y.x, y.y) - on, disa);
                    if (ileri < 0f && ileri > -0.4f) on += disa * ileri;
                }
                if (bos) continue;
                var kutu = YerKutusu(y, s);
                bool garaj = s.ad.StartsWith("sirket_garaj", System.StringComparison.Ordinal);
                if (yenileme && !garaj && PlanKutu.Kesisir(eskiKutu, kutu, GirmePayi)) continue;      // bu dükkâna girdiği için zaten konmamış
                komsu.Add(kutu);
                bedel.Add(garaj ? Kaldirilamaz : kutu.a * kutu.b * 4f);
            }
            foreach (var k in hedefDukkanKutu) if (k.Key != kare) { komsu.Add(k.Value); bedel.Add(Kaldirilamaz); }
            float o0 = Mathf.Max(olcek, EnKucukOlcek);
            Vector2 on0 = on;
            // o yerde kaldırılması gereken komşuların bedeli; 0: kimseye girmiyor
            float Bedel(Vector2 p, float o, float enCok)
            {
                var k = new PlanKutu(p, aci, enM * o / 14f, derinM * o / 14f);
                float t = 0f;
                for (int i = 0; i < komsu.Count && t < enCok; i++) if (PlanKutu.Kesisir(k, komsu[i], GirmePayi)) t += bedel[i];
                return t;
            }
            float enAz = float.MaxValue;
            for (int b = 0; enAz > 0f; b++)
            {
                float o = Mathf.Max(o0 - b * 0.05f, EnKucukOlcek);
                for (int g = 0; g < 6 && enAz > 0f; g++)          // geriye en çok 3,5 m
                    for (int i = 0; i <= 12 && enAz > 0f; i++)    // yana en çok ± 3,8 m
                    {
                        float kay = (i + 1) / 2 * 0.045f * ((i & 1) == 0 ? 1f : -1f);
                        var p = on0 + yan * kay - disa * (g * 0.05f);
                        float t = Bedel(p, o, enAz);
                        if (t >= enAz) continue;
                        enAz = t; on = p; olcek = o;
                    }
                if (o <= EnKucukOlcek) break;
            }
            hedefDukkanKutu[kare] = new PlanKutu(on, aci, enM * olcek / 14f, derinM * olcek / 14f);
        }

        void HedefYerlestir(bool[] dolu)
        {
            int konan = 0, atlanan = 0, giren = 0;
            KonmayanPanolar.Clear();
            var kalkan = new List<PlanKutu>();      // dükkâna girdiği için konmayan komşu yapılar
            var numaralar = new List<int>(HedefSehir.Yerler.Length);
            foreach (var y in HedefSehir.Yerler) numaralar.Add(y.sablon);
            HedefSehir.TopluHazirla(numaralar);      // çözüm ve gölge modelleri bütün çekirdeklerde
            foreach (var y in HedefSehir.Yerler)
            {
                bool dukkan = false;
                if (y.arsa0 >= 0)
                    for (int j = y.arsa0; j <= y.arsa1 && j < dolu.Length; j++) if (dolu[j]) { dukkan = true; break; }
                if (dukkan)
                {
                    atlanan++;
                    if (HedefSehir.SablonBilgisi(y.sablon).ad.StartsWith("e_rk_", System.StringComparison.Ordinal)) KonmayanPanolar.Add(new Vector2(y.x, y.y));
                    continue;
                }
                var bilgi = HedefSehir.SablonBilgisi(y.sablon);
                if (bilgi != null && hedefDukkanKutu.Count > 0)
                {
                    // dükkâna giren yapı konmaz; dükkânın içinde kalan ağaç, araç ve eşya da
                    bool yapi = HedefYapiMi(bilgi.ad), gir = false;
                    var kutu = yapi ? YerKutusu(y, bilgi) : new PlanKutu(new Vector2(y.x, y.y), y.aci, 0.02f, 0.02f);
                    foreach (var k in hedefDukkanKutu.Values)
                        if (Vector2.SqrMagnitude(k.c - kutu.c) < 36f && PlanKutu.Kesisir(k, kutu, yapi ? GirmePayi : 0f)) { gir = true; break; }
                    if (gir && !bilgi.ad.StartsWith("sirket_garaj", System.StringComparison.Ordinal))
                    {
                        giren++;
                        if (yapi) kalkan.Add(kutu);
                        if (bilgi.ad.StartsWith("e_rk_", System.StringComparison.Ordinal)) KonmayanPanolar.Add(new Vector2(y.x, y.y));
                        continue;
                    }
                    // konmayan komşunun duvar ve çatı panosu havada kalmasın (üreticide pano yapıdan sonra gelir)
                    if (kalkan.Count > 0 && bilgi.ad.StartsWith("e_rk_", System.StringComparison.Ordinal))
                    {
                        bool havada = false;
                        foreach (var k in kalkan)
                            if (Vector2.SqrMagnitude(k.c - kutu.c) < 36f && PlanKutu.Kesisir(k, kutu, -GirmePayi)) { havada = true; break; }
                        if (havada) { atlanan++; KonmayanPanolar.Add(new Vector2(y.x, y.y)); continue; }
                    }
                }
                var s = HedefSehir.Al(y.sablon);
                if (s == null) continue;
                // tx −1: kırdaki yapı (köy, çiftlik), merkez ofisin karesine bağlı (kilitli semt gibi solmaz)
                var kare = y.tx < 0 ? CityMap.I.MerkezKare : new Vector2Int(y.tx, y.ty);
                // ön yüzün ortası (x, y); yeniOlcu: ölçek 1 = 14 m kare, yüz açısı aci − 90
                bool bina = y.arsa0 >= 0;
                hedefEk = y.ek;          // u406: yamaçta yapının tabanı (gömülmesin)
                AddPrefab(s, kare, y.olcek, y.aci - 90f, null, new Vector2(y.x - kare.x, y.y - kare.y), 0f, bina, true, true);
                hedefEk = 0f;
                konan++;
                if (HedefSehir.SablonBilgisi(y.sablon).ad.StartsWith("sirket_garaj", System.StringComparison.Ordinal)) GarajTabelasi(y);
            }
            Debug.Log($"Kurye Tycoon · hedef şehir: {konan} nesne kondu, {atlanan} bina dükkân / merkez ofis arsasında olduğu için, {giren} nesne dükkâna girdiği için atlandı");
        }
    }
}
