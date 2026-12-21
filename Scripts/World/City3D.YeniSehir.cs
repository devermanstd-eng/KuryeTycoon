using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u362 (C4-3, C4_PLAN.md): yeni şehrin binaları. Ayar açıkken (<see cref="YeniSehir.Acik"/>) eski döngü bina koymaz (yalnız park ve
    /// meydan); her arsaya (Resources/YeniSehir/oyun.json, kaynağı arsalar.json) türüne uygun Atölye binası arsanın ön yönüne bakarak,
    /// ön yüzü bina çizgisinden "geri" kadar içeride kurulur. Dükkân ve merkez ofis karenin kapı arsasına (GetDoor'un yolu) kurulur.
    ///
    /// Eşleme (arsa türü → Atölye havuzu; Resources/YeniSehir/OKU.md > Binalar):
    ///   carsi            Bolge_karma şeritleri (zemin katı dükkân: kasap, pub, kitapçı, çiçekçi, fırın, dükkân; üstü konut)
    ///   teras            Bolge_eski şeritleri (Londra sıra evi)
    ///   park_teras       Bolge_eski şeritleri, 3+ kat (parka bakan büyük sıra ev)
    ///   mews             Bolge_eski şeritleri, en çok 2 kat
    ///   ikiz             Bolge_ev + Bolge_banliyo, en çok 3 hücre geniş; art arda iki ikiz arsası aynı tasarım, ortak duvarda birleşik
    ///   villa, park_villa Bolge_villa + 4–5 hücrelik Bolge_ev
    ///   ucra             Bolge_ucra + Bolge_banliyo + Bolge_ev
    ///   kule             Bolge_kule (geniş arsada yan yana 2–3)
    ///   kampus           Bolge_kampus
    ///   sanayi           Bolge_sanayi + Sanayi_depo / fabrika / garaj
    ///   avm              Bolge_avm
    ///   park_apartman    Bolge_eski / Bolge_karma tam arsalı bloklar (mansion block)
    /// Şerit (sıra ev) eni arsanın cephe enine göre 1–3 hücre (2,8 m); bina arsaya sığsın diye 0,85–1,12 ölçeklenir (sıra kesintisiz).
    /// Şablonlar yalın sürüm (AtolyeUretici.YalinSurumu: süs ve arsa zemini yok); her havuzdan en çok <see cref="HavuzSiniri"/> tasarım
    /// (ilk açılışta arka planda kurulan şablon sayısı sınırlı kalsın; sonra Atölye disk önbelleğinden).
    /// Kat sayısı: adresli arsada Addresses.Floors(kare)'ye ±1 kat yakın tasarımlar yeğlenir. UnityEngine.Random kullanılmaz.
    /// </summary>
    public partial class City3D
    {
        const int HavuzSiniri = 24;

        class YeniAday
        {
            public GameObject s;
            public RectInt h;        // blok sınırı (hücre)
            public int kat;
            public float En => h.width * AtolyeKurucu.Hucre;      // m
            public float Derin => h.height * AtolyeKurucu.Hucre;  // m
        }

        Dictionary<string, List<YeniAday>> yeniHavuz;

        /// <summary>Havuz anahtarı → adaylar. Şerit havuzları "eski1/2/3", "karma1/2/3" (hücre eni).</summary>
        void YeniHavuzKur()
        {
            yeniHavuz = new Dictionary<string, List<YeniAday>>();
            foreach (var bolge in new[] { "eski", "karma" })
            {
                if (modulHavuz == null || !modulHavuz.TryGetValue(bolge, out var yuvalar)) continue;
                var gen = new Dictionary<int, List<GameObject>>();
                foreach (var kv in yuvalar)
                {
                    if (!gen.TryGetValue(kv.Key.y, out var l)) gen[kv.Key.y] = l = new List<GameObject>();
                    l.AddRange(kv.Value);
                }
                foreach (var kv in gen) HavuzaEkle(bolge + kv.Key, kv.Value, null);
            }
            GameObject[] B(string a) => BolgeHavuzu(a) ?? new GameObject[0];
            HavuzaEkle("ikiz", Birles(B("ev"), B("banliyo")), d => d.h.width <= 3);
            HavuzaEkle("villa", Birles(B("villa"), B("ev")), d => d.h.width >= 4 || d.s.name.StartsWith("Bolge_villa"));
            HavuzaEkle("ucra", Birles(B("ucra"), B("banliyo"), B("ev")), null);
            HavuzaEkle("kule", B("kule"), null);
            HavuzaEkle("kampus", B("kampus"), null);
            HavuzaEkle("sanayi", Birles(B("sanayi"), ownIndustry ?? new GameObject[0]), null);
            HavuzaEkle("avm", B("avm"), null);
            HavuzaEkle("apartman", Birles(B("eski"), B("karma")), d => d.h.width >= 4 && d.kat >= 4);
        }

        static List<GameObject> Birles(params GameObject[][] l)
        {
            var r = new List<GameObject>();
            foreach (var a in l) if (a != null) r.AddRange(a);
            return r;
        }

        /// <summary>Kaynaktan ad sırasıyla eşit aralıklı en çok HavuzSiniri tasarım; yalın sürümü ve blok sınırı olanlar.</summary>
        void HavuzaEkle(string anahtar, IEnumerable<GameObject> kaynak, System.Predicate<YeniAday> uygun)
        {
            var aday = new List<YeniAday>();
            var gorulen = new HashSet<GameObject>();
            foreach (var p in kaynak)
            {
                if (p == null || !gorulen.Add(p) || p.name.Contains("_kilise_")) continue;
                if (!AtolyeUretici.BlokSiniri(p, out var h0, out int k0)) continue;     // atölye tasarımı değil ya da bloksuz
                var d = new YeniAday { s = p, h = h0, kat = k0 };
                if (uygun != null && !uygun(d)) continue;
                aday.Add(d);
            }
            aday.Sort((a, b) => string.CompareOrdinal(a.s.name, b.s.name));
            var secilen = new List<YeniAday>();
            if (aday.Count > 0)
            {
                float adim = Mathf.Max(1f, aday.Count / (float)HavuzSiniri);
                for (float f = 0f; f < aday.Count && secilen.Count < HavuzSiniri; f += adim)
                {
                    var d = aday[(int)f];
                    var y = AtolyeUretici.YalinSurumu(d.s);
                    if (y == null || !AtolyeUretici.BlokSiniri(y, out var h, out int k)) continue;
                    secilen.Add(new YeniAday { s = y, h = h, kat = k });
                }
            }
            if (!yeniHavuz.TryGetValue(anahtar, out var l)) yeniHavuz[anahtar] = l = new List<YeniAday>();
            l.AddRange(secilen);
        }

        List<YeniAday> Havuz(string anahtar) =>
            yeniHavuz != null && yeniHavuz.TryGetValue(anahtar, out var l) && l.Count > 0 ? l : null;

        /// <summary>Adaylardan seç: koşulu (kat, derinlik) sağlayanlar yeğlenir; aynı tasarım art arda gelmesin.</summary>
        static YeniAday AdaySec(List<YeniAday> l, System.Random rng, System.Predicate<YeniAday> tercih, YeniAday onceki)
        {
            if (l == null || l.Count == 0) return null;
            List<YeniAday> uygun = null;
            if (tercih != null)
            {
                uygun = l.FindAll(tercih);
                if (uygun.Count == 0) uygun = null;
            }
            var h = uygun ?? l;
            var d = h[rng.Next(h.Count)];
            if (d == onceki && h.Count > 1) d = h[rng.Next(h.Count)];
            return d;
        }

        /// <summary>
        /// Binayı arsaya koyar: tasarımın blok sınırının ön yüzü ortası <paramref name="on"/>'a gelir (bina çizgisinden geri çekilmiş
        /// nokta), ön yönü <paramref name="aci"/> (derece, +x'ten saat yönünün tersine; City3D yüz açısı aci − 90). Ölçek: 1 = 14 m arsa.
        /// </summary>
        void YeniBinaKoy(YeniAday d, Vector2 on, float aci, float olcek, Vector2Int kare, Shop shop)
        {
            YeniBinaKoy(d.s, d.h, on, aci, olcek, kare, shop);
        }

        void YeniBinaKoy(GameObject sablon, RectInt h, Vector2 on, float aci, float olcek, Vector2Int kare, Shop shop)
        {
            float hucre = AtolyeKurucu.Hucre, orta = (AtolyeKurucu.Izgara - 1) * 0.5f;
            // model ekseni (metre; ön −Y, arsa ortası 0): blok sınırının ön yüzü ortası
            float xc = ((h.xMin + h.xMax - 1) * 0.5f - orta) * hucre;
            float yf = (h.yMin - 0.5f - orta) * hucre;
            float face = aci - 90f;                     // City3D: 0° kuzeye (+y), 90° batıya
            float s = olcek / 14f;                      // AddPrefabIc (yeniOlcu): kare / metre
            // model noktası m → tutucuya göre dünya (XY): R(face) · (−m.x, −m.y) · s  (AtolyePlani.Yerel + AddPrefabIc dönüşü)
            float r = face * Mathf.Deg2Rad, c = Mathf.Cos(r), sn = Mathf.Sin(r);
            var yerel = new Vector2(-xc, -yf) * s;
            var don = new Vector2(c * yerel.x - sn * yerel.y, sn * yerel.x + c * yerel.y);
            var tutucu = on - don;
            AddPrefab(sablon, kare, olcek, face, shop, tutucu - new Vector2(kare.x, kare.y), 0f, true, true, true);
        }

        /// <summary>Yeni şehrin bütün binaları (Build, eski bina döngüsünden sonra; hazirErtele açık: modeller arka planda kurulur).</summary>
        void YeniSehirBinalari(CityMap map, Dictionary<Vector2Int, Shop> shopTiles)
        {
            var v = YeniSehir.V;
            if (v == null) return;
            if (!UsePack || !AtolyeAyari.Binalar)
            {
                Debug.LogWarning("Kurye Tycoon · yeni şehir: Bina Atölyesi binaları kapalı (ayar): arsalara bina kurulmadı, yalnız yollar.");
                return;
            }
            YeniHavuzKur();
            Bolum(Dil.L("yeni şehir havuzları"));
            var rng = new System.Random(20261221);
            int nA = v.arsalar.Length;
            var dolu = new bool[nA];            // dükkân / merkez ofis satırına ayrılan arsalar
            int dukkan = 0, bos = 0, kurulan = 0;

            // 1) merkez ofis ve dükkânlar: karenin kapı arsası (aynı cephe hattındaki satır arsalarının ön yüzü)
            if (map.HQTile.x >= 0 && YeniMerkezOfisKoy(map, dolu)) dukkan++;
            foreach (var s in map.Shops)
                if (s != null && s.def != null && YeniDukkanKoy(map, s, dolu)) dukkan++;

            // 2) arsalar
            var secim = new YeniAday[nA];
            var sonHat = new Dictionary<long, YeniAday>();
            for (int i = 0; i < nA; i++)
            {
                if (dolu[i]) continue;
                var a = v.arsalar[i];
                float enM = a.en * 14f, binaM = Mathf.Max(a.bina * 14f, 2.8f);
                var on = a.On - a.Yon * a.geri;
                var kare = a.Kare;
                int kat = a.adres == 1 ? Addresses.Floors(kare) : -1;
                long hat = (long)a.k * 4 + (a.yan + 1);
                sonHat.TryGetValue(hat, out var onceki);
                System.Predicate<YeniAday> derinUyar = d => d.Derin <= binaM + 1.5f;
                System.Predicate<YeniAday> katUyar = d => kat < 0 || Mathf.Abs(d.kat - kat) <= 1;
                YeniAday sec = null;
                switch (a.tur)
                {
                    case "carsi":
                    case "teras":
                    case "park_teras":
                    case "mews":
                    {
                        int w = Mathf.Clamp(Mathf.RoundToInt(enM / AtolyeKurucu.Hucre), 1, 3);
                        var l = Havuz((a.tur == "carsi" ? "karma" : "eski") + w) ?? Havuz((a.tur == "carsi" ? "karma" : "eski") + 2);
                        System.Predicate<YeniAday> tur = null;
                        if (a.tur == "mews") tur = d => d.kat <= 2;
                        else if (a.tur == "park_teras") tur = d => d.kat >= 3;
                        sec = AdaySec(l, rng, d => (tur == null || tur(d)) && katUyar(d) && derinUyar(d), onceki)
                           ?? AdaySec(l, rng, d => (tur == null || tur(d)) && derinUyar(d), onceki)
                           ?? AdaySec(l, rng, tur, onceki);
                        if (sec == null) break;
                        YeniBinaKoy(sec, on, a.aci, Mathf.Clamp(enM / sec.En, 0.85f, 1.12f), kare, null);
                        kurulan++;
                        break;
                    }
                    case "ikiz":
                    {
                        var l = Havuz("ikiz");
                        // çiftin ikinci yarısı birincinin tasarımını alır (simetrik ikiz ev)
                        if (a.es >= 0 && a.es < i && secim[a.es] != null) sec = secim[a.es];
                        else sec = AdaySec(l, rng, d => katUyar(d) && derinUyar(d), onceki) ?? AdaySec(l, rng, null, onceki);
                        if (sec == null) break;
                        float olcek = Mathf.Clamp(enM / sec.En, 0.8f, 1.05f);
                        var orta = on;
                        if (a.es >= 0)
                        {
                            // ortak duvar: eşle ortak sınıra yaslan
                            var sinir = new Vector2(a.ex, a.ey) - a.Yon * a.geri;
                            var yan = a.On - new Vector2(a.ex, a.ey);
                            if (yan.sqrMagnitude > 1e-6f) orta = sinir + yan.normalized * (sec.En * olcek / 14f * 0.5f);
                        }
                        YeniBinaKoy(sec, orta, a.aci, olcek, kare, null);
                        kurulan++;
                        break;
                    }
                    case "villa":
                    case "park_villa":
                    case "ucra":
                    {
                        var l = Havuz(a.tur == "ucra" ? "ucra" : "villa") ?? Havuz("ucra");
                        sec = AdaySec(l, rng, d => d.En <= enM - 2f && derinUyar(d), onceki) ?? AdaySec(l, rng, null, onceki);
                        if (sec == null) break;
                        YeniBinaKoy(sec, on, a.aci, Mathf.Clamp((enM - 2f) / sec.En, 0.8f, 1f), kare, null);
                        kurulan++;
                        break;
                    }
                    case "kule":
                    case "kampus":
                    case "sanayi":
                    case "avm":
                    case "park_apartman":
                    {
                        var l = Havuz(a.tur == "park_apartman" ? "apartman" : a.tur);
                        if (l == null) break;
                        // geniş arsada yan yana 1–3 bina, her biri kendi payının ortasında
                        int n = Mathf.Clamp(Mathf.RoundToInt(enM / 15f), 1, 3);
                        float pay = enM / n;
                        var yon = new Vector2(-a.Yon.y, a.Yon.x);           // ön yüz boyunca
                        for (int j = 0; j < n; j++)
                        {
                            var bina = AdaySec(l, rng, x => derinUyar(x), sec ?? onceki) ?? AdaySec(l, rng, null, sec ?? onceki);
                            if (bina == null) break;
                            float u = (j - (n - 1) * 0.5f) * pay / 14f;
                            YeniBinaKoy(bina, on + yon * u, a.aci, Mathf.Clamp(pay / (bina.En + 1f), 0.8f, 1f), kare, null);
                            sec = bina;
                            kurulan++;
                        }
                        break;
                    }
                }
                if (sec == null) bos++;
                secim[i] = sec;
                if (sec != null) sonHat[hat] = sec;
            }
            int havuzToplam = 0;
            foreach (var l in yeniHavuz.Values) havuzToplam += l.Count;
            bolumYazi.Append(Dil.F(", [yeni şehir: {0} arsa, {1} bina, {2} dükkân / merkez, {3} boş, {4} tasarım]", nA, kurulan, dukkan, bos, havuzToplam));
            Bolum(Dil.L("yeni şehir binaları"));
        }

        /// <summary>
        /// Dükkân binası karenin kapı arsasına: aynı cephe hattındaki satır arsalarının ön yüzü ortasına, onlara bakarak (satırın öbür
        /// arsaları boş kalır: <paramref name="dolu"/>). AVM'deki dükkânın ayrı binası yok. Kare adres değilse eski yerleşim.
        /// </summary>
        bool YeniDukkanKoy(CityMap map, Shop shop, bool[] dolu)
        {
            var v = YeniSehir.V;
            if (v == null || shop == null) return false;
            var tile = shop.tile;
            var zone = CityMap.ZoneOf(tile);
            if (CityMap.Organik) zone = BinaBolgesi(tile, zone);
            if (zone == Zone.Mall) return false;   // AVM'deki dükkânlar AVM binasının içinde (eski Build ile aynı)
            bool own = UsePack && ownAll != null && ownAll.Length > 0;
            var rng = new System.Random(tile.x * 7919 + tile.y * 104729);
            var ownShop = own ? OwnForShop(shop.def.name, rng) : null;
            if (ownShop == null) return false;
            var yalin = AtolyeUretici.YalinSurumu(ownShop);
            int r = YeniSehir.AdresSatiri(tile);
            if (r < 0 || yalin == null || !AtolyeUretici.BlokSiniri(yalin, out var h, out _))
            {
                // arsası bilinmeyen kare ya da atölye dışı model: eski yerleşim (karenin ortası, yola bakan yüz)
                AddPrefab(ownShop, tile, OwnFootprint(ownShop, 0.92f), FaceAngle(map, tile), shop, default, 0f, true, true);
                return true;
            }
            SatiriAyir(v, r, dolu);
            YeniSatiraKoy(v, r, yalin, h, tile, shop);
            return true;
        }

        /// <summary>Merkez ofis (şirket adı tabelalı): karenin kapı arsasına, dükkân gibi.</summary>
        bool YeniMerkezOfisKoy(CityMap map, bool[] dolu)
        {
            var v = YeniSehir.V;
            var tile = map.HQTile;
            var hq = AtolyeAyari.YalnizAtolye ? MerkezOfisModeli() : null;
            int r = YeniSehir.AdresSatiri(tile);
            if (hq == null || r < 0)
            {
                // eski yerleşim (Build'deki gibi): model ya da şirket renginde kutu
                if (hq != null) AddPrefab(hq, tile, 0.97f, FaceAngle(map, tile), null, default, 0f, true, true);
                else AddBox(tile, 0.84f, 1.9f, CompanyProfile.Primary, null, true);
                return true;
            }
            SatiriAyir(v, r, dolu);
            // MerkezOfisModeli: 5 × 3 hücre taban (x 0–4, y 0–2), ortada 3 hücrelik kule
            YeniSatiraKoy(v, r, hq, new RectInt(0, 0, 5, 3), tile, null);
            return true;
        }

        static void SatiriAyir(YeniSehir.Veri v, int r, bool[] dolu)
        {
            if (dolu == null) return;
            for (int j = v.adres_bas[r]; j < v.adres_bas[r + 1]; j++) dolu[v.adres_arsa[j]] = true;
        }

        void YeniSatiraKoy(YeniSehir.Veri v, int r, GameObject sablon, RectInt h, Vector2Int tile, Shop shop)
        {
            var a = v.arsalar[v.adres_kapi[r]];
            float aci = v.adres_kaci[r];
            var yon = new Vector2(Mathf.Cos(aci * Mathf.Deg2Rad), Mathf.Sin(aci * Mathf.Deg2Rad));
            var on = new Vector2(v.adres_kx[r], v.adres_ky[r]) - yon * a.geri;
            float enM = Mathf.Max(v.adres_ken[r] * 14f, 4f);
            float olcek = Mathf.Clamp(enM / (h.width * AtolyeKurucu.Hucre), 0.8f, 1f);
            YeniBinaKoy(sablon, h, on, aci, olcek, tile, shop);
        }
    }
}
