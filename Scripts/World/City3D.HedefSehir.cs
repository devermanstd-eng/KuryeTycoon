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

        void HedefYerlestir(bool[] dolu)
        {
            int konan = 0, atlanan = 0;
            KonmayanPanolar.Clear();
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
            Debug.Log($"Kurye Tycoon · hedef şehir: {konan} nesne kondu, {atlanan} bina dükkân / merkez ofis arsasında olduğu için atlandı");
        }
    }
}
