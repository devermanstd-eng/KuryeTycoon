using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ödül duvarındaki örümcek (UiAlbumCanli.cs'in parçası; "Odc"). Yatay borunun altından ipek ipiyle inen, bir süre asılı
    /// kalıp geri tırmanan küçük bir ev örümceği. Render yok: gövde, sekiz eklemli bacak ve ip her adımda vektör olarak çizilir
    /// (OdcOrumcekCizim; Painter2D). Alt tuvalde durur (karartma katmanının altında): ışık kapalıyken sahneyle birlikte kararır,
    /// ipin ışık yakalayan parıltısı da söner.
    ///  • Gövde: baş-göğüs (sefalotoraks) ve ondan iri karın; karında açık renk desen ve ışıkta küçük bir parlaklık.
    ///  • Bacaklar: her biri üç parça (uyluk, baldır, ayak), dizden kırık; uçların durduğu yerler ve boylar bacaktan bacağa
    ///    biraz farklı (simetrik değil). Diz, kalça ile uç arasına iki kemikli ters kinematikle oturtulur: uç oynayınca bacak
    ///    doğal bükülür.
    ///  • İp: ince, yarı saydam; üstünde yavaşça yanıp sönen birkaç kısa parlak parça (ışığı yakalayan ipek).
    ///  • Hareket: borunun ARKASINDAN çıkar (kırpan kutunun üst kenarı borunun altı: saydamlıkla belirmez), baş aşağı,
    ///    duraklaya duraklaya iner (arka bacaklarından biri ipi salar); dipte bacaklarını toplayıp asılı kalır, ara sıra bir
    ///    bacağını oynatır; sonra olduğu yerde dönüp baş yukarı, ön bacaklarıyla ipi sırayla tutarak tırmanır (yolda bir iki kez
    ///    durur) ve yine borunun arkasına girer.
    ///  • Sallanma gerçek bir sarkaç: açı ve açısal hız her karede hesaplanır (ipin boyuna göre periyot: 34 cm ipte ~1,2 sn,
    ///    kısa ipte daha hızlı; ip uzarken salınım küçülür). Durup kalkması ve bacak oynatması ipi dürter (hız değişir, açı
    ///    sürekli kalır: eskiden genlik bir anda büyüdüğü için gövde sıçrıyor / titriyordu), sonra söner; çok hafif hava akımı.
    ///  • Duvara düşen soluk gölgesi (ışık sağdan: gölge solda ve biraz aşağıda), ışık kapalıyken yok.
    /// İnerken / çıkarken her karede çizilir (akıcı). Boyu ~2 cm (boru 2,2 cm: eskisi boruya göre iriydi).
    /// Seyrek (35–80 sn'de bir; ekran açıldıktan 12–26 sn sonra ilki). Grafik kalitesi Düşük'ken kurulmaz.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Örümceğin indiği ip boyu (m), gövde uzunluğu (m), iniş ve tırmanış hızı (ip boyu / sn).</summary>
        const float OdcOrumcekInis = 0.34f, OdcOrumcekBoy = 0.021f, OdcOrumcekInisHiz = 0.17f, OdcOrumcekCikisHiz = 0.115f;
        /// <summary>Borunun arkasında tamamen gizlenmesi için ipin bağlandığı noktanın borunun altından yukarıda kalacağı uzaklık (gövde boyu).</summary>
        const float OdcOrumcekGizliBoy = 2.7f;
        const int OdcOrumcekAdimSayisi = 6;

        OdcOrumcekCizim odcOrumcek;
        VisualElement odcOrumcekKirp;
        readonly float[] odcOrHedef = new float[OdcOrumcekAdimSayisi], odcOrBekle = new float[OdcOrumcekAdimSayisi];
        int odcOrAdim = OdcOrumcekAdimSayisi, odcOrSegBacak;
        float odcOrumcekSonraki, odcOrSon, odcOrDerinlik, odcOrHiz, odcOrBekleBitis, odcOrBekleSure;
        float odcOrFaz, odcOrAci, odcOrAciHiz, odcOrDonus, odcOrKivrim, odcOrSegBas = -99f, odcOrSegSonraki;

        /// <summary>Gizli (borunun arkasında) dururkenki derinlik: eksi (ip boyu cinsinden).</summary>
        float OdcOrumcekGizli()
        {
            if (odcOrumcek == null || odcYer == null) return -0.2f;
            float pm = odcYer.orumcek.m * odcDg;
            return -Mathf.Min(0.6f, OdcOrumcekGizliBoy * odcOrumcek.boy / Mathf.Max(1f, OdcOrumcekInis * pm));
        }

        /// <summary>İpi dürter: salınımın tepe açısı yaklaşık 'tepe' radyan olacak kadar açısal hız ekler (rastgele yöne).</summary>
        void OdcOrumcekDurt(float tepe)
        {
            float ip = Mathf.Max(0.035f, OdcOrumcekInis * Mathf.Max(0f, odcOrDerinlik));
            odcOrAciHiz += (odRastgele.Next(2) == 0 ? -1f : 1f) * tepe * Mathf.Sqrt(9.81f / ip);
        }

        /// <summary>Yeni bir iniş: duraklarıyla birlikte yolun programı (derinlik 0 = boru, 1 = ipin en uzun hali).</summary>
        void OdcOrumcekBaslat(float simdi)
        {
            float R() => (float)odRastgele.NextDouble();
            odcOrHedef[0] = 0.30f + 0.15f * R(); odcOrBekle[0] = 0.5f + 0.6f * R();    // iner, durur
            odcOrHedef[1] = 0.62f + 0.18f * R(); odcOrBekle[1] = 0.4f + 0.5f * R();    // biraz daha
            odcOrHedef[2] = 1f; odcOrBekle[2] = 2.8f + 1.6f * R();                     // dipte uzun uzun asılı kalır
            odcOrHedef[3] = 0.84f + 0.08f * R(); odcOrBekle[3] = 0.8f + 0.9f * R();    // biraz çıkar, yine durur
            odcOrHedef[4] = 0.42f + 0.16f * R(); odcOrBekle[4] = 0.5f + 0.7f * R();
            odcOrHedef[5] = OdcOrumcekGizli(); odcOrBekle[5] = 0f;                     // borunun arkasına döner
            odcOrAdim = 0;
            odcOrDerinlik = odcOrHedef[5];                                             // borunun arkasından başlar
            odcOrHiz = 0f;
            odcOrBekleBitis = simdi;
            odcOrBekleSure = 0f;
            odcOrFaz = R() * 6.28f;
            odcOrAci = 0f;
            odcOrAciHiz = 0f;
            odcOrDonus = 0f;
            odcOrKivrim = 0.8f;                                                        // toplanmış çıkar, inerken açılır
            odcOrSegBas = -99f;
            odcOrSegSonraki = simdi + 1f;
            odcOrSon = simdi;
        }

        /// <summary>İnerken / çıkarken her kare, beklerken seyrek adımda: programı ilerletir, duruşunu çizime yazar. Bitince gizler.</summary>
        void OdcOrumcekYaz(float simdi, float karanlik)
        {
            if (odcOrumcek == null || odcYer == null || odcDg < 2f) return;
            if (simdi >= odcOrumcekSonraki)
            {
                odcOrumcekSonraki = simdi + 35f + (float)odRastgele.NextDouble() * 45f;
                OdcOrumcekBaslat(simdi);
            }
            if (odcOrAdim >= OdcOrumcekAdimSayisi)
            {
                AmcGizle(odcOrumcek);
                return;
            }
            float dt = Mathf.Clamp(simdi - odcOrSon, 0f, 0.1f);
            odcOrSon = simdi;

            // yol: sıradaki hedefe yürür, varınca bekler
            float hedef = odcOrHedef[odcOrAdim];
            bool bekliyor = simdi < odcOrBekleBitis;
            bool yukari = hedef < odcOrDerinlik - 0.0005f;
            float azami = yukari ? OdcOrumcekCikisHiz : OdcOrumcekInisHiz;
            float uzaklik = Mathf.Abs(hedef - odcOrDerinlik);
            float istenen = bekliyor ? 0f : azami * Mathf.Clamp(uzaklik / 0.07f, 0.10f, 1f);   // hedefe yaklaşırken yavaşlar
            odcOrHiz = Mathf.MoveTowards(odcOrHiz, istenen, dt * (bekliyor ? 1.2f : 0.45f));
            float oncekiDerinlik = odcOrDerinlik;
            if (!bekliyor)
            {
                odcOrDerinlik = Mathf.MoveTowards(odcOrDerinlik, hedef, odcOrHiz * dt);
                if (Mathf.Abs(hedef - odcOrDerinlik) < 0.0005f)
                {
                    odcOrDerinlik = hedef;
                    odcOrBekleSure = odcOrBekle[odcOrAdim];
                    odcOrBekleBitis = simdi + odcOrBekleSure;
                    odcOrAdim++;
                    odcOrHiz = 0f;
                    OdcOrumcekDurt(0.022f);   // durunca ip biraz sallanır (hız dürtüsü: açı sıçramaz)
                    odcOrSegSonraki = simdi + 0.35f + 0.5f * (float)odRastgele.NextDouble();
                    if (odcOrAdim >= OdcOrumcekAdimSayisi)
                    {
                        AmcGizle(odcOrumcek);
                        return;
                    }
                    hedef = odcOrHedef[odcOrAdim];
                    bekliyor = true;
                    yukari = hedef < odcOrDerinlik - 0.0005f;
                }
            }
            float oran = azami > 0f ? Mathf.Clamp01(odcOrHiz / azami) : 0f;

            // baş aşağı iner; tırmanmadan önce (beklemenin sonunda) olduğu yerde döner, baş yukarı çıkar
            bool donmeli = yukari && (!bekliyor || odcOrBekleBitis - simdi < 0.85f);
            odcOrDonus = Mathf.MoveTowards(odcOrDonus, donmeli ? 1f : 0f, dt / 0.7f);
            // dururken bacaklarını toplar (uzun beklemede daha çok), yürürken açar
            float kivrimHedef = bekliyor ? (odcOrBekleSure > 2f ? 0.85f : 0.45f) : 0.12f;
            odcOrKivrim = Mathf.MoveTowards(odcOrKivrim, kivrimHedef, dt * 1.1f);
            odcOrFaz += dt * oran * (odcOrDonus > 0.5f ? 9.5f : 5.5f);

            // ara sıra bir bacağını oynatır (yalnız dururken)
            if (bekliyor && simdi >= odcOrSegSonraki)
            {
                odcOrSegBas = simdi;
                odcOrSegBacak = odRastgele.Next(8);
                odcOrSegSonraki = simdi + 0.45f + 1.3f * (float)odRastgele.NextDouble();
                OdcOrumcekDurt(0.005f);
            }
            float seg = Mathf.Sin(Mathf.PI * Mathf.Clamp01((simdi - odcOrSegBas) / 0.34f));

            // sarkaç (açı radyan): θ'' = −(g / L)·θ − (2·L' / L + sönüm)·θ' + hava. L ipin boyu (m), L' uzama hızı: ip uzarken
            // salınım küçülür (açısal momentum), kısalırken büyümesi sınırlı tutulur. Hava: dengeyi çok yavaş gezdiren zayıf kuvvet.
            var n = odcYer.orumcek;
            float pm = n.m * odcDg;
            float ipMetre = Mathf.Max(0.035f, OdcOrumcekInis * Mathf.Max(0f, odcOrDerinlik));
            float ipHiz = dt > 1e-5f ? OdcOrumcekInis * (odcOrDerinlik - oncekiDerinlik) / dt : 0f;
            float w2 = 9.81f / ipMetre;
            float surtunme = Mathf.Max(-0.5f, 2f * ipHiz / ipMetre) + 0.55f;
            float havaDenge = 0.011f * (Mathf.PerlinNoise(simdi * 0.45f, 3.7f) - 0.5f) * 2f;
            int altAdim = Mathf.Clamp(Mathf.CeilToInt(dt / 0.008f), 1, 13);
            float h = dt / altAdim;
            for (int i = 0; i < altAdim; i++)
            {
                odcOrAciHiz += (-w2 * (odcOrAci - havaDenge) - surtunme * odcOrAciHiz) * h;
                odcOrAci += odcOrAciHiz * h;
            }
            odcOrAci = Mathf.Clamp(odcOrAci, -0.10f, 0.10f);
            float aci = odcOrAci * Mathf.Clamp01(odcOrDerinlik * 6f);   // borunun dibinde ip yok: sallanmaz

            var c = odcOrumcek;
            c.ip = OdcOrumcekInis * pm * odcOrDerinlik;
            c.aci = aci;
            c.donus = Mathf.SmoothStep(0f, 1f, odcOrDonus);
            c.kivrim = odcOrKivrim;
            c.yuru = oran;
            c.faz = odcOrFaz;
            c.seg = seg;
            c.segBacak = odcOrSegBacak;
            c.isik = 1f - karanlik;
            c.zaman = simdi;
            c.MarkDirtyRepaint();
            ScOpak(c, 1f);   // borunun arkasından çıkar / oraya girer: kırpan kutu gizler (saydamlık yok)
        }

        /// <summary>Örümceğin tuvaldeki yeri ve boyu (OdcOlcekle'den): öğe tutunma noktasının altında, ipin en uzun haline göre.</summary>
        void OdcOrumcekYerles(float dg, float dy)
        {
            if (odcOrumcek == null || odcYer == null) return;
            float pm = odcYer.orumcek.m * dg;
            float govde = Mathf.Clamp(OdcOrumcekBoy * pm, 6f, 15f);
            float en = govde * 9f + OdcOrumcekInis * pm * 0.25f, boy = OdcOrumcekInis * pm + govde * 4f;
            odcOrumcek.boy = govde;
            // kırpan kutu: üst kenarı tutunma noktası (borunun altı); çizim onun içinde, aynı boyda
            var kutu = odcOrumcekKirp ?? (VisualElement)odcOrumcek;
            kutu.style.left = Mathf.Round(odcYer.orumcek.x * dg - en * 0.5f);
            kutu.style.top = Mathf.Round(odcYer.orumcek.y * dy);
            kutu.style.width = en;
            kutu.style.height = boy;
            if (odcOrumcekKirp != null)
            {
                odcOrumcek.style.left = 0f;
                odcOrumcek.style.top = 0f;
                odcOrumcek.style.width = en;
                odcOrumcek.style.height = boy;
            }
        }

        /// <summary>
        /// Örümceğin ve ipinin çizimi (Painter2D). Durumu GameUI yazar (OdcOrumcekYaz), sonra MarkDirtyRepaint. Tutunma noktası
        /// öğenin üst kenarının ortası. Gövdenin kendi eksenleri: "ileri" başın baktığı yön, "yan" ona dik; ölçü birimi gövde
        /// uzunluğu (boy). Bacaklar sağ yan için tanımlı, sol yan aynalanır (duruş farkları OdcOrumcekCizim.Sapma'da).
        /// </summary>
        class OdcOrumcekCizim : VisualElement
        {
            /// <summary>İpin boyu (piksel), sarkaç açısı (radyan), gövde uzunluğu (piksel).</summary>
            public float ip, aci, boy = 8f;
            /// <summary>0 baş aşağı (iniş) … 1 baş yukarı (tırmanış); 0 bacaklar açık … 1 toplanmış; yürüme gücü 0–1 ve fazı.</summary>
            public float donus, kivrim, yuru, faz;
            /// <summary>Tek bacağın oynaması 0–1 ve hangi bacak (0–7); 1 aydınlık … 0 karanlık; zaman (sn).</summary>
            public float seg, isik = 1f, zaman;
            public int segBacak;

            // Sağ yanın dört bacağı (önden arkaya): kalça, ucun durduğu yer, parça boyları (uyluk, baldır, ayak), dizin yönü
            static readonly Vector2[] Kalca = { new Vector2(0.15f, 0.40f), new Vector2(0.18f, 0.31f), new Vector2(0.18f, 0.21f), new Vector2(0.15f, 0.12f) };
            static readonly Vector2[] Uc = { new Vector2(0.50f, 1.38f), new Vector2(1.10f, 0.80f), new Vector2(1.05f, -0.22f), new Vector2(0.62f, -1.08f) };
            static readonly float[] Uyluk = { 0.62f, 0.56f, 0.46f, 0.60f }, Baldir = { 0.60f, 0.52f, 0.42f, 0.56f }, Ayak = { 0.42f, 0.38f, 0.32f, 0.42f };
            static readonly float[] DizYon = { -1f, -1f, 1f, 1f };
            // Bacaktan bacağa fark (0–3 sağ, 4–7 sol): ucun kayması ve boy çarpanı (simetrik durmasın)
            static readonly Vector2[] Sapma =
            {
                new Vector2(0.06f, -0.05f), new Vector2(-0.07f, 0.09f), new Vector2(0.05f, 0.06f), new Vector2(-0.04f, -0.08f),
                new Vector2(-0.08f, 0.07f), new Vector2(0.09f, -0.06f), new Vector2(-0.05f, -0.09f), new Vector2(0.07f, 0.05f),
            };
            static readonly float[] BoyCarpan = { 1.03f, 0.96f, 1.05f, 0.98f, 0.97f, 1.04f, 0.95f, 1.02f };

            static readonly Color IpRenk = new Color(0.90f, 0.92f, 0.94f), IpParlak = new Color(1f, 1f, 0.98f);
            static readonly Color BacakRenk = new Color(0.135f, 0.10f, 0.08f), EklemRenk = new Color(0.36f, 0.27f, 0.19f);
            static readonly Color KarinRenk = new Color(0.165f, 0.12f, 0.095f), GogusRenk = new Color(0.24f, 0.175f, 0.13f);
            static readonly Color DesenRenk = new Color(0.50f, 0.38f, 0.26f, 0.62f), IsiltiRenk = new Color(1f, 0.95f, 0.86f);

            public OdcOrumcekCizim()
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("odc-orumcek");
                generateVisualContent += Ciz;
            }

            /// <summary>İki kemikli ters kinematik: kalça h, istenen uç t, kemik boyları a ve b. Dizin yeri döner; uc: erişilebilen uç.</summary>
            static Vector2 Diz(Vector2 h, Vector2 t, float a, float b, float yon, out Vector2 uc)
            {
                Vector2 d = t - h;
                float m = d.magnitude;
                Vector2 n = m > 1e-4f ? d / m : Vector2.up;
                float mm = Mathf.Clamp(m, Mathf.Abs(a - b) + 0.02f, a + b - 0.02f);
                uc = h + n * mm;
                float x = (a * a - b * b + mm * mm) / (2f * mm);
                float y = Mathf.Sqrt(Mathf.Max(0f, a * a - x * x));
                return h + n * x + new Vector2(-n.y, n.x) * (y * yon);
            }

            static void Elips(Painter2D p, Vector2 m, Vector2 a, Vector2 b, Color renk)
            {
                const int N = 16;
                p.fillColor = renk;
                p.BeginPath();
                for (int i = 0; i < N; i++)
                {
                    float q = i * (2f * Mathf.PI / N);
                    Vector2 v = m + a * Mathf.Cos(q) + b * Mathf.Sin(q);
                    if (i == 0) p.MoveTo(v); else p.LineTo(v);
                }
                p.ClosePath();
                p.Fill();
            }

            static void Cizgi(Painter2D p, Vector2 a, Vector2 b, float kalinlik, Color renk)
            {
                p.strokeColor = renk;
                p.lineWidth = kalinlik;
                p.BeginPath();
                p.MoveTo(a);
                p.LineTo(b);
                p.Stroke();
            }

            void Ciz(MeshGenerationContext mgc)
            {
                var r = contentRect;
                if (!(r.width > 4f) || !(r.height > 4f) || boy < 1f) return;
                var p = mgc.painter2D;
                p.lineCap = LineCap.Round;
                p.lineJoin = LineJoin.Round;
                float L = boy;
                // toon denemesi (UiAlbumToon.cs): gövde düz, doygun renkler; gölge lacivert; parlaklık sert benek. Kapalıyken aynen.
                Color bacakR = OdToon.Duz(BacakRenk), eklemR = OdToon.Duz(EklemRenk), karinR = OdToon.Duz(KarinRenk);
                Color gogusR = OdToon.Duz(GogusRenk), desenR = OdToon.Duz(DesenRenk);

                // ip: tutunma noktasından aşağı, sarkaç açısıyla
                Vector2 o = new Vector2(r.xMin + r.width * 0.5f, r.yMin);
                Vector2 yon = new Vector2(Mathf.Sin(aci), Mathf.Cos(aci));
                Vector2 bag = o + yon * ip;   // ipin gövdeye bağlandığı yer

                // gövdenin eksenleri: baş aşağıyken "ileri" ipin yönü; dönerken 180° çevrilir (hafif yalpa ile)
                float cev = donus * Mathf.PI + 0.07f * Mathf.Sin(zaman * 0.83f) * (0.4f + 0.6f * kivrim);
                float cs = Mathf.Cos(cev), sn = Mathf.Sin(cev);
                Vector2 ileri = new Vector2(yon.x * cs - yon.y * sn, yon.x * sn + yon.y * cs);
                Vector2 yan = new Vector2(-ileri.y, ileri.x);
                // ip baş aşağıyken karnın ucundaki ağ memesine, baş yukarıyken göğsün önüne bağlı
                float bagY = Mathf.Lerp(-0.72f, 0.50f, donus);
                Vector2 merkez = bag - ileri * (bagY * L);
                Vector2 Y(Vector2 v) => merkez + yan * (v.x * L) + ileri * (v.y * L);

                // ip ve ışığı yakalayan parçaları
                if (ip > 0.5f)
                {
                    Cizgi(p, o, bag, 1f, new Color(IpRenk.r, IpRenk.g, IpRenk.b, 0.16f + 0.12f * isik));
                    for (int j = 0; j < 3; j++)
                    {
                        float yer = Mathf.Repeat(0.17f + 0.31f * j + 0.021f * zaman, 1f);
                        float s = Mathf.Sin(zaman * (0.8f + 0.17f * j) + j * 2.1f);
                        float a = isik * 0.55f * Mathf.Max(0f, s) * Mathf.Max(0f, s) * Mathf.Sin(yer * Mathf.PI);
                        if (a < 0.02f) continue;
                        float yari = Mathf.Max(1.5f, 0.045f * ip);
                        float u0 = Mathf.Max(0f, yer * ip - yari), u1 = Mathf.Min(ip, yer * ip + yari);
                        Cizgi(p, o + yon * u0, o + yon * u1, 1f, new Color(IpParlak.r, IpParlak.g, IpParlak.b, a));
                    }
                }

                // duvardaki gölge (örümcek duvardan ~3 cm önde; ışık sağdan ve yukarıdan): gövdenin soluk, kaymış kopyası
                if (isik > 0.05f)
                {
                    Vector2 kay = new Vector2(-0.62f * L, 0.34f * L);
                    Color gr = OdToon.Golge(0.11f * isik);
                    Elips(p, Y(new Vector2(0f, -0.30f)) + kay, yan * (0.36f * L), ileri * (0.47f * L), gr);
                    Elips(p, Y(new Vector2(0f, 0.27f)) + kay, yan * (0.26f * L), ileri * (0.31f * L), gr);
                    Elips(p, Y(new Vector2(0f, 0f)) + kay, yan * (0.85f * L), ileri * (0.95f * L), OdToon.Golge(0.035f * isik));
                }

                // bacaklar (gövdenin altında kalsın diye önce)
                float inis = 1f - donus;
                for (int k = 0; k < 8; k++)
                {
                    int i = k & 3;
                    float taraf = k < 4 ? 1f : -1f;
                    float carpan = BoyCarpan[k];
                    float a = Uyluk[i] * carpan, b = (Baldir[i] + Ayak[i] * 0.92f) * carpan;
                    Vector2 h = Kalca[i];
                    Vector2 t = Uc[i] + Sapma[k];
                    // dururken bacaklarını gövdeye çeker
                    t = h + (t - h) * (1f - 0.30f * kivrim);
                    // yürüme: karşılıklı bacaklar sırayla (uç ileri geri, hafif yana)
                    float bf = faz + ((i & 1) == 0 ? 0f : Mathf.PI) + (taraf > 0f ? 0f : Mathf.PI);
                    t += new Vector2(0.05f * Mathf.Cos(bf), 0.17f * Mathf.Sin(bf)) * yuru;
                    // hiç kıpırdamayan canlı olmaz: çok küçük oynama
                    t += new Vector2(Mathf.Sin(zaman * 1.3f + k * 1.9f), Mathf.Cos(zaman * 1.1f + k * 2.3f)) * 0.018f;
                    if (k == segBacak) t += new Vector2(0.10f, i < 2 ? 0.24f : -0.24f) * seg;
                    // inerken sağ arka bacak ipi salar; tırmanırken ön bacaklar ipi sırayla tutar
                    if (k == 3)
                        t = Vector2.Lerp(t, new Vector2(0.03f, -1.22f + 0.09f * Mathf.Sin(faz * 2f)), inis * (0.55f + 0.45f * yuru));
                    if (i == 0)
                        t = Vector2.Lerp(t, new Vector2(0.04f, 1.02f + 0.30f * Mathf.Sin(faz + (taraf > 0f ? 0f : Mathf.PI))), donus * (0.35f + 0.65f * yuru));
                    Vector2 diz = Diz(h, t, a, b, DizYon[i], out Vector2 uc);
                    // baldır ile ayak arasındaki bilek: dizle aynı yana hafif kırık
                    Vector2 alt = uc - diz;
                    float am = alt.magnitude;
                    Vector2 an = am > 1e-4f ? alt / am : Vector2.up;
                    Vector2 bilek = diz + alt * (Baldir[i] / (Baldir[i] + Ayak[i] * 0.92f)) + new Vector2(-an.y, an.x) * (0.10f * am * DizYon[i]);
                    if (taraf < 0f)
                    {
                        h.x = -h.x; diz.x = -diz.x; bilek.x = -bilek.x; uc.x = -uc.x;
                    }
                    Vector2 ph = Y(h), pd = Y(diz), pb = Y(bilek), pu = Y(uc);
                    Cizgi(p, ph, pd, Mathf.Max(1f, 0.15f * L), bacakR);
                    Cizgi(p, pd, pb, Mathf.Max(0.9f, 0.11f * L), bacakR);
                    Cizgi(p, pb, pu, Mathf.Max(0.8f, 0.075f * L), bacakR);
                    if (L >= 8f)
                    {
                        // eklemlerde açık renk halka (iri çizimde)
                        Elips(p, pd, yan * (0.075f * L), ileri * (0.075f * L), eklemR);
                    }
                }

                // çeneler (pedipalp): başın önünde iki kısa çıkıntı
                for (int s = -1; s <= 1; s += 2)
                    Cizgi(p, Y(new Vector2(0.07f * s, 0.50f)), Y(new Vector2(0.10f * s, 0.66f + 0.03f * Mathf.Sin(zaman * 2.3f + s))), Mathf.Max(0.9f, 0.09f * L), bacakR);

                // karın (iri, arkada) ve baş-göğüs (küçük, önde)
                Elips(p, Y(new Vector2(0f, -0.30f)), yan * (0.31f * L), ileri * (0.42f * L), karinR);
                Elips(p, Y(new Vector2(0f, 0.27f)), yan * (0.215f * L), ileri * (0.265f * L), gogusR);
                // karındaki desen: ortada açık renk uzun leke ve iki benek
                Elips(p, Y(new Vector2(0f, -0.26f)), yan * (0.075f * L), ileri * (0.24f * L), desenR);
                if (L >= 8f)
                {
                    Elips(p, Y(new Vector2(0.14f, -0.40f)), yan * (0.05f * L), ileri * (0.07f * L), desenR);
                    Elips(p, Y(new Vector2(-0.14f, -0.40f)), yan * (0.05f * L), ileri * (0.07f * L), desenR);
                }
                // ışıkta karnın üstünde küçük, yumuşak parlaklık (ekranda hep sol üstte: ışık yukarıdan)
                if (isik > 0.05f)
                {
                    Vector2 km = Y(new Vector2(0f, -0.30f)) + new Vector2(-0.10f * L, -0.13f * L);
                    Elips(p, km, new Vector2(0.11f * L, 0f), new Vector2(0f, 0.08f * L), new Color(IsiltiRenk.r, IsiltiRenk.g, IsiltiRenk.b, (OdToon.Acik ? 0.62f : 0.20f) * isik));
                }
            }
        }
    }
}
