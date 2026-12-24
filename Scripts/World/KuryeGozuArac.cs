using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurye gözünde (KuryeGozuKamera) kuryenin aracının sürücü gözünden görünen kısmı (u398):
    ///  • Bisiklet: gidon, zil, telefon, eller ve kollar, ön teker. • E-scooter: gidon, ekran, dikey direk, ön teker.
    ///  • Motosiklet: geniş gidon, gösterge, aynalar, ön siper, depo. • Araba: direksiyon, gösterge paneli, kaput, direkler, dikiz aynası.
    /// Hepsi basit şekillerden koddan kurulur (model dosyası yok). Ölçüler metre; kök ölçeği kurye modeline göre
    /// (1,8 m = 0,36 kare). Eksenler: x sağ, y yukarı, z ileri; başlangıç noktası göz. Gidon ve direksiyon dönüşle birlikte
    /// döner, ibre harekete göre kalkar, tekerler döner. Araba sağdan direksiyonlu (Londra tipi şehir, soldan akış).
    /// </summary>
    public class KuryeGozuArac
    {
        const float Metre = 0.2f;   // 1 m = 0,2 kare (kurye modeli ölçeği)

        readonly GameObject kok;
        readonly Transform gidon;                 // yönle dönen parça
        readonly Vector3 gidonEkseni;
        readonly Quaternion gidonDurus;
        readonly float gidonCarpan;
        readonly List<Transform> ibreler = new List<Transform>();
        readonly List<Transform> tekerler = new List<Transform>();
        readonly List<Object> kaynaklar = new List<Object>();   // kapanınca yok edilecek malzeme ve meshler
        readonly Dictionary<Color, Material> malzemeler = new Dictionary<Color, Material>();
        float ibre;
        Material camMalzeme;
        int camSayisi;

        public readonly VehicleKind tur;

        static readonly Color Siyah = new Color(0.07f, 0.07f, 0.08f), Koyu = new Color(0.16f, 0.16f, 0.18f),
                              Metal = new Color(0.62f, 0.64f, 0.67f), Ayna = new Color(0.55f, 0.68f, 0.78f),
                              Kadran = new Color(0.93f, 0.93f, 0.90f), Kirmizi = new Color(0.85f, 0.15f, 0.10f),
                              Kumas = new Color(0.70f, 0.61f, 0.48f), Tavan = new Color(0.76f, 0.74f, 0.70f);

        public KuryeGozuArac(Courier kurye, Transform ebeveyn)
        {
            tur = kurye.vehicle;
            kok = new GameObject("Kurye gözü aracı");
            kok.transform.SetParent(ebeveyn, false);
            kok.transform.localScale = Vector3.one * Metre;

            gidon = new GameObject("Gidon").transform;
            gidon.SetParent(kok.transform, false);
            gidonEkseni = Vector3.up;
            gidonCarpan = 1f;
            switch (tur)
            {
                case VehicleKind.Araba:
                    // direksiyon simidi kendi düzleminde döner (z ekseni), sürücüye doğru yatık
                    gidon.localPosition = new Vector3(0f, -0.36f, 0.52f);
                    gidon.localRotation = Quaternion.Euler(22f, 0f, 0f);
                    gidonEkseni = Vector3.back;
                    gidonCarpan = 3f;
                    Araba(AracRenkleri.Icin(kurye.courierName));
                    break;
                case VehicleKind.Motosiklet:
                    gidon.localPosition = new Vector3(0f, -0.42f, 0.64f);
                    Motosiklet();
                    break;
                case VehicleKind.EScooter:
                    gidon.localPosition = new Vector3(0f, -0.42f, 0.62f);
                    Scooter();
                    break;
                default:
                    gidon.localPosition = new Vector3(0f, -0.42f, 0.68f);
                    Bisiklet();
                    break;
            }
            gidonDurus = gidon.localRotation;
        }

        /// <summary>Her karede: goz = sallanmasız göz noktası, ileri = gidiş yönü, donus = sağa dönüş açısı (derece),
        /// hareketli = 0..1, hiz = karede gidilen yol (kare).</summary>
        public void Guncelle(Vector3 goz, Vector3 ileri, float donus, float hareketli, float yol, bool gorunur)
        {
            if (kok.activeSelf != gorunur) kok.SetActive(gorunur);
            if (!gorunur) return;
            kok.transform.SetPositionAndRotation(goz, Quaternion.LookRotation(ileri, Vector3.back));
            gidon.localRotation = gidonDurus * Quaternion.AngleAxis(donus * gidonCarpan, gidonEkseni);
            ibre = Mathf.Lerp(ibre, hareketli, 1f - Mathf.Exp(-3f * Time.unscaledDeltaTime));
            foreach (var t in ibreler) t.localRotation = Quaternion.Euler(0f, 0f, Mathf.Lerp(120f, -60f, ibre));
            foreach (var t in tekerler) t.Rotate(Mathf.Min(40f, yol * 600f), 0f, 0f, Space.Self);
        }

        public void YokEt()
        {
            if (kok != null) Object.Destroy(kok);
            foreach (var k in kaynaklar) if (k != null) Object.Destroy(k);
            kaynaklar.Clear();
            malzemeler.Clear();
        }

        // ---------------------------------------------------------------- araçlar

        void Bisiklet()
        {
            Color sirket = CompanyProfile.Primary;
            Boru(gidon, new Vector3(-0.29f, 0f, 0f), new Vector3(0.29f, 0f, 0f), 0.013f, Metal);
            Boru(gidon, new Vector3(0f, 0f, 0f), new Vector3(0f, -0.16f, -0.03f), 0.018f, Koyu);
            // çatal ve ön teker
            foreach (float x in new[] { -0.05f, 0.05f })
                Boru(gidon, new Vector3(x, -0.18f, 0f), new Vector3(x, -0.70f, 0.26f), 0.012f, sirket);
            Teker(gidon, new Vector3(0f, -0.70f, 0.26f), 0.33f, 0.022f, true);
            Boru(kok.transform, new Vector3(0f, -0.60f, 0.64f), new Vector3(0f, -0.72f, 0.05f), 0.02f, sirket);
            Zil(new Vector3(-0.13f, 0.03f, 0f));
            Telefon(new Vector3(0f, 0.05f, 0.03f));
            Kollar(0.24f, 0.017f);
        }

        void Scooter()
        {
            Boru(gidon, new Vector3(-0.26f, 0f, 0f), new Vector3(0.26f, 0f, 0f), 0.016f, Koyu);
            Boru(gidon, Vector3.zero, new Vector3(0f, -0.95f, 0.14f), 0.026f, Koyu);
            Teker(gidon, new Vector3(0f, -1.05f, 0.18f), 0.11f, 0.03f, false);
            Kutu(kok.transform, new Vector3(0f, -1.10f, 0.25f), new Vector3(0.18f, 0.05f, 0.75f), Siyah);
            Kutu(gidon, new Vector3(0f, 0.025f, 0f), new Vector3(0.11f, 0.03f, 0.07f), Siyah, new Vector3(-25f, 0f, 0f));
            Kutu(gidon, new Vector3(0f, 0.043f, -0.008f), new Vector3(0.08f, 0.004f, 0.045f), CompanyProfile.Primary, new Vector3(-25f, 0f, 0f), true);
            Zil(new Vector3(-0.12f, 0.03f, 0f));
            Kollar(0.21f, 0.02f);
        }

        void Motosiklet()
        {
            Color sirket = CompanyProfile.Primary;
            Boru(gidon, new Vector3(-0.36f, 0f, -0.04f), new Vector3(-0.12f, 0.01f, 0.03f), 0.016f, Koyu);
            Boru(gidon, new Vector3(0.36f, 0f, -0.04f), new Vector3(0.12f, 0.01f, 0.03f), 0.016f, Koyu);
            Boru(gidon, new Vector3(-0.12f, 0.01f, 0.03f), new Vector3(0.12f, 0.01f, 0.03f), 0.018f, Koyu);
            // gösterge
            Kutu(gidon, new Vector3(0f, 0.05f, 0.09f), new Vector3(0.27f, 0.13f, 0.05f), Siyah, new Vector3(35f, 0f, 0f));
            Gosterge(gidon, new Vector3(-0.065f, 0.066f, 0.061f), 0.05f, 35f);
            Gosterge(gidon, new Vector3(0.065f, 0.066f, 0.061f), 0.05f, 35f);
            // gövde: ön siper ve far yuvası (gidonla döner), depo, yan paneller, sele ucu
            Kure(gidon, new Vector3(0f, -0.09f, 0.21f), new Vector3(0.50f, 0.32f, 0.30f), sirket);
            Kure(kok.transform, new Vector3(0f, -0.70f, 0.50f), new Vector3(0.36f, 0.34f, 0.62f), sirket);
            Boru(kok.transform, new Vector3(0f, -0.535f, 0.46f), new Vector3(0f, -0.518f, 0.465f), 0.045f, Metal);   // depo kapağı
            foreach (float x in new[] { -0.21f, 0.21f })
                Kure(kok.transform, new Vector3(x, -0.74f, 0.66f), new Vector3(0.16f, 0.34f, 0.60f), Koyu);
            Kure(kok.transform, new Vector3(0f, -0.80f, 0.10f), new Vector3(0.30f, 0.16f, 0.50f), Siyah);
            // aynalar
            foreach (float x in new[] { -1f, 1f })
            {
                Boru(gidon, new Vector3(x * 0.24f, 0.01f, 0f), new Vector3(x * 0.35f, 0.17f, 0.05f), 0.008f, Siyah);
                Kure(gidon, new Vector3(x * 0.37f, 0.20f, 0.055f), new Vector3(0.17f, 0.10f, 0.04f), Siyah);
                Kure(gidon, new Vector3(x * 0.37f, 0.20f, 0.042f), new Vector3(0.145f, 0.08f, 0.03f), Ayna);
            }
            Kollar(0.31f, 0.021f);
        }

        void Araba(Color govde)
        {
            var k = kok.transform;
            const float orta = -0.37f;   // sürücü sağda: aracın ortası solunda
            Kutu(k, new Vector3(orta, -0.44f, 0.86f), new Vector3(1.60f, 0.24f, 0.42f), Koyu);              // ön panel
            Kutu(k, new Vector3(orta, -0.45f, 0.64f), new Vector3(0.26f, 0.20f, 0.05f), Siyah);              // orta konsol
            Kutu(k, new Vector3(orta, -0.41f, 0.612f), new Vector3(0.19f, 0.09f, 0.006f), CompanyProfile.Primary, default, true);   // ekran
            Kutu(k, new Vector3(0f, -0.29f, 0.76f), new Vector3(0.38f, 0.12f, 0.12f), Siyah);                // gösterge yuvası
            Gosterge(k, new Vector3(-0.085f, -0.285f, 0.697f), 0.05f, 0f);
            Gosterge(k, new Vector3(0.085f, -0.285f, 0.697f), 0.05f, 0f);
            Kutu(k, new Vector3(orta, -0.44f, 1.62f), new Vector3(1.42f, 0.08f, 1.05f), govde, new Vector3(3f, 0f, 0f));   // kaput
            // ön panel döşemesi: yumuşak kenar, metal şerit, kumaş kaplama, alt panel, torpido
            Boru(k, new Vector3(orta - 0.79f, -0.335f, 0.665f), new Vector3(orta + 0.79f, -0.335f, 0.665f), 0.028f, Koyu);
            Kutu(k, new Vector3(orta, -0.418f, 0.646f), new Vector3(1.58f, 0.010f, 0.012f), Metal);
            Kutu(k, new Vector3(orta, -0.470f, 0.646f), new Vector3(1.58f, 0.090f, 0.012f), Kumas);
            Kutu(k, new Vector3(orta, -0.63f, 0.80f), new Vector3(1.58f, 0.20f, 0.34f), Koyu);
            Kutu(k, new Vector3(-0.84f, -0.470f, 0.638f), new Vector3(0.10f, 0.014f, 0.012f), Metal);
            // havalandırma ızgaraları
            foreach (float x in new[] { 0.31f, -0.62f, -1.04f })
            {
                Kutu(k, new Vector3(x, -0.385f, 0.640f), new Vector3(0.15f, 0.052f, 0.012f), Siyah);
                Kutu(k, new Vector3(x, -0.373f, 0.633f), new Vector3(0.14f, 0.005f, 0.006f), Metal);
                Kutu(k, new Vector3(x, -0.385f, 0.633f), new Vector3(0.14f, 0.005f, 0.006f), Metal);
                Kutu(k, new Vector3(x, -0.397f, 0.633f), new Vector3(0.14f, 0.005f, 0.006f), Metal);
            }
            // ön cam direkleri ve kapılar: üst fitil, kumaş kaplama, kolçak, kapı kolu
            foreach (float x in new[] { 0.44f, -1.18f })
            {
                float ic = -Mathf.Sign(x);   // aracın içine doğru
                Boru(k, new Vector3(x, -0.32f, 1.05f), new Vector3(x + ic * 0.05f, 0.36f, 0.56f), 0.032f, Tavan);
                Kutu(k, new Vector3(x, -0.50f, 0.35f), new Vector3(0.07f, 0.36f, 1.4f), Koyu);
                Boru(k, new Vector3(x, -0.32f, -0.30f), new Vector3(x, -0.32f, 1.05f), 0.036f, Koyu);
                Kutu(k, new Vector3(x + ic * 0.037f, -0.43f, 0.32f), new Vector3(0.012f, 0.13f, 0.62f), Kumas);
                Kutu(k, new Vector3(x + ic * 0.06f, -0.52f, 0.32f), new Vector3(0.09f, 0.05f, 0.60f), Koyu);
                Kutu(k, new Vector3(x + ic * 0.050f, -0.385f, 0.54f), new Vector3(0.015f, 0.022f, 0.10f), Metal);
            }
            // tavan döşemesi ve güneşlikler
            Kutu(k, new Vector3(orta, 0.37f, 0.36f), new Vector3(1.60f, 0.06f, 0.50f), Tavan);
            foreach (float x in new[] { 0.02f, -0.76f })
                Kutu(k, new Vector3(x, 0.310f, 0.53f), new Vector3(0.40f, 0.075f, 0.016f), Kumas, new Vector3(-20f, 0f, 0f));
            Camlar(new Vector3(-1.18f, -0.31f, 1.045f), new Vector3(0.44f, -0.31f, 1.045f), new Vector3(0.39f, 0.36f, 0.56f), new Vector3(-1.13f, 0.36f, 0.56f), true);
            Camlar(new Vector3(0.44f, -0.29f, 1.02f), new Vector3(0.44f, -0.29f, -0.30f), new Vector3(0.39f, 0.36f, -0.30f), new Vector3(0.39f, 0.36f, 0.55f), false);
            Camlar(new Vector3(-1.18f, -0.29f, -0.30f), new Vector3(-1.18f, -0.29f, 1.02f), new Vector3(-1.13f, 0.36f, 0.55f), new Vector3(-1.13f, 0.36f, -0.30f), false);
            // ön camın alt fitili ve silecekler
            Boru(k, new Vector3(-1.18f, -0.315f, 1.05f), new Vector3(0.44f, -0.315f, 1.05f), 0.012f, Siyah);
            Boru(k, new Vector3(0.24f, -0.300f, 1.055f), new Vector3(-0.38f, -0.225f, 1.000f), 0.007f, Siyah);
            Boru(k, new Vector3(-0.50f, -0.300f, 1.055f), new Vector3(-1.08f, -0.225f, 1.000f), 0.007f, Siyah);
            // dikiz aynası ve yan aynalar
            Kutu(k, new Vector3(orta, 0.20f, 0.62f), new Vector3(0.25f, 0.075f, 0.03f), Siyah);
            Kutu(k, new Vector3(orta, 0.20f, 0.602f), new Vector3(0.23f, 0.058f, 0.005f), Ayna);
            Boru(k, new Vector3(orta, 0.23f, 0.62f), new Vector3(orta, 0.34f, 0.58f), 0.008f, Siyah);
            foreach (float x in new[] { 0.58f, -1.32f })
            {
                Kutu(k, new Vector3(x, -0.24f, 0.86f), new Vector3(0.20f, 0.14f, 0.08f), govde);
                Kutu(k, new Vector3(x, -0.24f, 0.817f), new Vector3(0.17f, 0.11f, 0.006f), Ayna);
            }
            // direksiyon
            Halka(gidon, Vector3.zero, 0.185f, 0.015f, Siyah, Quaternion.identity);
            Kure(gidon, Vector3.zero, new Vector3(0.12f, 0.10f, 0.04f), Koyu);
            Boru(gidon, new Vector3(-0.18f, 0f, 0f), new Vector3(0.18f, 0f, 0f), 0.012f, Koyu);
            Boru(gidon, Vector3.zero, new Vector3(0f, -0.18f, 0f), 0.012f, Koyu);
            foreach (float x in new[] { -1f, 1f })
            {
                Kure(gidon, new Vector3(x * 0.185f, 0.01f, -0.01f), new Vector3(0.075f, 0.10f, 0.08f), Siyah);
                Boru(gidon, new Vector3(x * 0.19f, -0.02f, -0.03f), new Vector3(x * 0.27f, -0.22f, -0.30f), 0.042f, CompanyProfile.Primary);
            }
        }

        // ---------------------------------------------------------------- ortak parçalar

        /// <summary>Gidon tutamakları, fren kolları, eldivenli eller ve şirket renginde kollar.</summary>
        void Kollar(float x, float tutamak)
        {
            foreach (float s in new[] { -1f, 1f })
            {
                Boru(gidon, new Vector3(s * (x - 0.05f), 0f, -0.005f), new Vector3(s * (x + 0.07f), 0f, -0.02f), tutamak, Siyah);
                Boru(gidon, new Vector3(s * (x - 0.07f), -0.005f, 0.02f), new Vector3(s * (x + 0.05f), -0.01f, 0.05f), 0.006f, Metal);
                Kure(gidon, new Vector3(s * x, 0.012f, -0.012f), new Vector3(0.095f, 0.065f, 0.085f), Koyu);
                Boru(gidon, new Vector3(s * x, 0f, -0.04f), new Vector3(s * (x + 0.07f), -0.20f, -0.36f), 0.043f, CompanyProfile.Primary);
            }
        }

        void Zil(Vector3 yer)
        {
            Kure(gidon, yer, new Vector3(0.05f, 0.035f, 0.05f), Metal);
        }

        void Telefon(Vector3 yer)
        {
            var egim = new Vector3(40f, 0f, 0f);
            Kutu(gidon, yer, new Vector3(0.078f, 0.15f, 0.010f), Siyah, egim);
            Kutu(gidon, yer + Quaternion.Euler(egim) * new Vector3(0f, 0f, -0.007f), new Vector3(0.068f, 0.135f, 0.003f), CompanyProfile.Primary, egim, true);
        }

        /// <summary>Sürücüye bakan yuvarlak kadran ve ibresi (yatiklik: üst kenarı ileri yatırır, derece).</summary>
        void Gosterge(Transform ust, Vector3 yer, float yaricap, float yatiklik)
        {
            var g = new GameObject("Gösterge").transform;
            g.SetParent(ust, false);
            g.localPosition = yer;
            g.localRotation = Quaternion.Euler(yatiklik, 0f, 0f);
            Boru(g, new Vector3(0f, 0f, 0.002f), new Vector3(0f, 0f, -0.002f), yaricap, Kadran);
            var i = new GameObject("İbre").transform;
            i.SetParent(g, false);
            i.localPosition = new Vector3(0f, 0f, -0.005f);
            Kutu(i, new Vector3(0f, yaricap * 0.4f, 0f), new Vector3(0.005f, yaricap * 0.8f, 0.002f), Kirmizi);
            ibreler.Add(i);
        }

        /// <summary>Ön teker: lastik, göbek ve (bisiklette) teller. Yerel x ekseninde döner.</summary>
        void Teker(Transform ust, Vector3 yer, float yaricap, float kalinlik, bool telli)
        {
            var t = new GameObject("Teker").transform;
            t.SetParent(ust, false);
            t.localPosition = yer;
            Halka(t, Vector3.zero, yaricap, kalinlik, Siyah, Quaternion.Euler(0f, 90f, 0f));
            Boru(t, new Vector3(-0.04f, 0f, 0f), new Vector3(0.04f, 0f, 0f), telli ? 0.02f : yaricap * 0.7f, Metal);
            if (telli)
                for (int i = 0; i < 6; i++)
                {
                    float a = i * Mathf.PI / 6f;
                    var u = new Vector3(0f, Mathf.Cos(a), Mathf.Sin(a)) * yaricap;
                    Boru(t, -u, u, 0.003f, Metal);
                }
            tekerler.Add(t);
        }

        // ---------------------------------------------------------------- şekiller

        void Kutu(Transform ust, Vector3 yer, Vector3 boy, Color renk, Vector3 egim = default, bool isikli = false)
        {
            var t = Sekil(PrimitiveType.Cube, ust, renk, isikli);
            t.localPosition = yer;
            t.localRotation = Quaternion.Euler(egim);
            t.localScale = boy;
        }

        void Kure(Transform ust, Vector3 yer, Vector3 boy, Color renk)
        {
            var t = Sekil(PrimitiveType.Sphere, ust, renk, false);
            t.localPosition = yer;
            t.localScale = boy;
        }

        /// <summary>İki nokta arasında silindir.</summary>
        void Boru(Transform ust, Vector3 a, Vector3 b, float yaricap, Color renk)
        {
            var t = Sekil(PrimitiveType.Cylinder, ust, renk, false);
            Vector3 d = b - a;
            t.localPosition = (a + b) * 0.5f;
            t.localRotation = Quaternion.FromToRotation(Vector3.up, d.normalized);
            t.localScale = new Vector3(yaricap * 2f, d.magnitude * 0.5f, yaricap * 2f);   // Unity silindiri 2 birim boyunda
        }

        Transform Sekil(PrimitiveType tip, Transform ust, Color renk, bool isikli)
        {
            var go = GameObject.CreatePrimitive(tip);
            var col = go.GetComponent<Collider>();
            if (col != null) Object.Destroy(col);
            go.transform.SetParent(ust, false);
            Hazirla(go.GetComponent<MeshRenderer>(), renk, isikli);
            return go.transform;
        }

        /// <summary>
        /// Cam yüzeyi (köşeler: sol alt, sağ alt, sağ üst, sol üst): hafif mavi-yeşil ton, iki eğik ışık yansıması;
        /// ön camda (on) üstte koyu güneş bandı ve altta ön panelin solgun yansıması.
        /// </summary>
        void Camlar(Vector3 solAlt, Vector3 sagAlt, Vector3 sagUst, Vector3 solUst, bool on)
        {
            Vector3 N(float u, float v) => Vector3.Lerp(Vector3.Lerp(solAlt, sagAlt, u), Vector3.Lerp(solUst, sagUst, u), v);
            void Parca(float u0, float u1, float v0, float v1, float kayma, Color alt, Color ust) =>
                CamParca(N(u0, v0), N(u1, v0), N(u1 + kayma, v1), N(u0 + kayma, v1), alt, ust);

            var ton = new Color(0.62f, 0.84f, 0.88f, on ? 0.13f : 0.20f);
            Parca(0f, 1f, 0f, 1f, 0f, ton, ton);
            var isikAlt = new Color(1f, 1f, 1f, 0.04f);
            var isikUst = new Color(1f, 1f, 1f, 0.22f);
            Parca(on ? 0.60f : 0.30f, on ? 0.68f : 0.42f, 0f, 1f, 0.16f, isikAlt, isikUst);
            Parca(on ? 0.70f : 0.45f, on ? 0.725f : 0.49f, 0f, 1f, 0.16f, isikAlt, isikUst);
            if (!on) return;
            Parca(0.14f, 0.24f, 0f, 1f, 0.16f, isikAlt, isikUst);
            Parca(0f, 1f, 0.76f, 1f, 0f, new Color(0.10f, 0.30f, 0.36f, 0f), new Color(0.10f, 0.30f, 0.36f, 0.55f));
            Parca(0f, 1f, 0f, 0.30f, 0f, new Color(0.85f, 0.82f, 0.76f, 0.22f), new Color(0.85f, 0.82f, 0.76f, 0f));
        }

        /// <summary>Saydam dörtgen; saydamlık köşe renginde (Sprites/Default: iki yüzlü, derinliğe yazmaz).</summary>
        void CamParca(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color alt, Color ust)
        {
            var mesh = new Mesh
            {
                name = "Kurye gözü cam",
                vertices = new[] { a, b, c, d },
                colors = new[] { alt, alt, ust, ust },
                uv = new[] { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(0f, 1f) },
                triangles = new[] { 0, 2, 1, 0, 3, 2 }
            };
            mesh.RecalculateBounds();
            kaynaklar.Add(mesh);
            if (camMalzeme == null)
            {
                var sh = Shader.Find("Sprites/Default");
                if (sh == null) return;
                camMalzeme = new Material(sh) { name = "Kurye gözü cam" };
                kaynaklar.Add(camMalzeme);
            }
            var go = new GameObject("Cam");
            go.transform.SetParent(kok.transform, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = camMalzeme;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.sortingOrder = 100 + camSayisi++;   // dünyadaki saydam şeylerin (su, halkalar) üstünde, ekleniş sırasıyla
        }

        /// <summary>Halka (lastik, direksiyon): xy düzleminde.</summary>
        void Halka(Transform ust, Vector3 yer, float yaricap, float kalinlik, Color renk, Quaternion donus)
        {
            const int N = 36, M = 10;
            var v = new Vector3[N * M];
            var n = new Vector3[N * M];
            var ucgen = new int[N * M * 6];
            int q = 0;
            for (int i = 0; i < N; i++)
            {
                float a = i * 2f * Mathf.PI / N;
                var dis = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f);
                for (int j = 0; j < M; j++)
                {
                    float b = j * 2f * Mathf.PI / M;
                    var no = dis * Mathf.Cos(b) + Vector3.forward * Mathf.Sin(b);
                    v[i * M + j] = dis * yaricap + no * kalinlik;
                    n[i * M + j] = no;
                    int i2 = (i + 1) % N, j2 = (j + 1) % M;
                    int p0 = i * M + j, p1 = i2 * M + j, p2 = i2 * M + j2, p3 = i * M + j2;
                    ucgen[q++] = p0; ucgen[q++] = p1; ucgen[q++] = p2;
                    ucgen[q++] = p0; ucgen[q++] = p2; ucgen[q++] = p3;
                }
            }
            var mesh = new Mesh { name = "Kurye gözü halka", vertices = v, normals = n, triangles = ucgen };
            mesh.RecalculateBounds();
            kaynaklar.Add(mesh);
            var go = new GameObject("Halka");
            go.transform.SetParent(ust, false);
            go.transform.localPosition = yer;
            go.transform.localRotation = donus;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            Hazirla(go.AddComponent<MeshRenderer>(), renk, false);
        }

        void Hazirla(MeshRenderer r, Color renk, bool isikli)
        {
            r.sharedMaterial = isikli ? IsikliMalzeme(renk) : Malzeme(renk);
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
        }

        Material Malzeme(Color renk)
        {
            if (malzemeler.TryGetValue(renk, out var m)) return m;
            m = Yeni("Universal Render Pipeline/Lit", renk);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.25f);
            malzemeler[renk] = m;
            return m;
        }

        /// <summary>Ekranlar geceleri de okunur: ışıktan etkilenmez.</summary>
        Material IsikliMalzeme(Color renk) => Yeni("Universal Render Pipeline/Unlit", renk);

        Material Yeni(string golgelendirici, Color renk)
        {
            var sh = Shader.Find(golgelendirici);
            if (sh == null) sh = Shader.Find("Standard");
            var m = new Material(sh) { name = "Kurye gözü", color = renk };
            kaynaklar.Add(m);
            return m;
        }
    }
}
