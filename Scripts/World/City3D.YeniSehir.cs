using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u362 (C4-3, C4_PLAN.md): yeni şehrin binaları. Ayar açıkken (<see cref="YeniSehir.Acik"/>) eski döngü bina koymaz (yalnız park ve
    /// meydan); her arsaya (Resources/YeniSehir/oyun.json, kaynağı arsalar.json) türüne uygun Atölye binası arsanın ön yönüne bakarak,
    /// ön yüzü bina çizgisinden "geri" kadar içeride kurulur. Dükkân ve merkez ofis karenin kapı arsasına (GetDoor'un yolu) kurulur.
    ///
    /// u364: önce ELLE TASARLANMIŞ örnek binalar (Resources/Atolye/Tasarimlar/atolye_*.json; <see cref="ElEsleme"/>), sığan yoksa
    /// aşağıdaki genel havuzlar (yedek). u362'de havuzların hepsi sehir_paketi.json'un üretilmiş tasarımlarıydı (Tools/Blender/
    /// sehir_tasarimlari.py: eski kurallar, 1 005 tasarım); elle tasarımlar yalnız havuzun ad sırasıyla eşit aralıklı 24'üne düşerse
    /// giriyordu (teras / çarşı şeritlerinde hiç yoktu). Sıra ev / çarşı arsalarında art arda 1–3 arsa (aynı cephe hattı, bitişik)
    /// tek elle tasarıma birleşir: tasarımın eni bu arsaların toplam enine 0,85–1,12 ölçekle sığmalı (şerit kuralı).
    ///
    /// Genel (yedek) eşleme (arsa türü → Atölye havuzu; Resources/YeniSehir/OKU.md > Binalar):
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
    /// Şablonlar yalın sürüm (AtolyeUretici.YalinSurumu: arsa süsleri ve arsa zemini yok, u364: bina süsleri — baca, çıkma tabela,
    /// kanopi — var); genel havuzların her birinden en çok <see cref="HavuzSiniri"/> tasarım
    /// (ilk açılışta arka planda kurulan şablon sayısı sınırlı kalsın; sonra Atölye disk önbelleğinden).
    /// Kat sayısı: adresli arsada Addresses.Floors(kare)'ye ±1 kat yakın tasarımlar yeğlenir. UnityEngine.Random kullanılmaz.
    /// </summary>
    public partial class City3D
    {
        const int HavuzSiniri = 24;

        /// <summary>
        /// u364: arsa türü (havuz anahtarı) → elle tasarlanmış Atölye örnek binaları (tasarım adı = atolye_&lt;ad&gt;.json). Zincir dükkânların
        /// binaları (corner_shop, burger_queen ...) ve kamu yapıları yok: gerçek dükkân / kamu binası sanılmasın (dükkânlar kapı arsasında
        /// kendi binasıyla). Bulunamayan ad atlanır (Console'a bir uyarı). OKU.md > Binalar ile aynı tutulmalı.
        /// </summary>
        static readonly Dictionary<string, string[]> ElEsleme = new Dictionary<string, string[]>
        {
            { "teras", new[] { "terrace_houses", "kaideli_ev", "kemerli_gecit", "dutch_gable", "fachwerk_ev", "tas_kule" } },
            { "park_teras", new[] { "kaideli_ev", "terrace_houses", "tas_kule", "dutch_gable", "mansion_block" } },
            { "mews", new[] { "kemerli_gecit", "fachwerk_ev", "kucuk_ev" } },
            { "carsi", new[] { "old_pub", "books", "butcher", "bakery", "flowers", "kose_apartmani", "pastel_kuleler", "ince_kule", "konut_blogu", "mansion_block" } },
            { "ikiz", new[] { "kucuk_ev", "villa", "fachwerk_ev", "koy_tudor", "koy_beyaz", "koy_kulubesi", "odunluklu_ev", "yari_ahsap_kir_evi" } },
            { "villa", new[] { "villa", "georgian_kosk", "victoria_kosku", "cam_villa", "edwardian_malikane", "hampstead_evi", "bahceli_ev" } },
            { "ucra", new[] { "ciftlik_evi", "odunluklu_ev", "tas_kulube", "yari_ahsap_kir_evi", "koy_tas_ev", "koy_tudor", "koy_ikiz", "ciftlik_evi_beyaz", "ciftlik_evi_tas", "ciftlik_evi_tugla", "bahceli_ev" } },
            { "kule", new[] { "cam_kule", "ikiz_kule", "basamakli_kule", "ince_kule", "tas_kule", "grand_hotel", "kose_blok", "konut_blogu" } },
            { "sanayi", new[] { "factory", "depot", "garage", "greenhouse" } },
            { "avm", new[] { "galleria", "mall_otopark", "retail_park", "department_store", "swan_centre" } },
            { "apartman", new[] { "mansion_block", "kose_blok", "avlulu_blok", "konut_blogu", "kaideli_ev" } },
            // kampus: elle tasarlanmış kampüs binası yok (yalnız genel Bolge_kampus)
        };

        class YeniAday
        {
            public GameObject s;
            public RectInt h;        // blok sınırı (hücre)
            public int kat;
            public bool el;          // u364: elle tasarlanmış örnek bina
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
            ElHavuzKur();
        }

        /// <summary>u364: elle tasarlanmış örnek binaların havuzları ("el_&lt;anahtar&gt;"; sınırsız, ElEsleme sırasıyla), yalın sürümleriyle.</summary>
        void ElHavuzKur()
        {
            var eksik = new List<string>();
            var hazir = new Dictionary<GameObject, YeniAday>();
            foreach (var kv in ElEsleme)
            {
                var l = new List<YeniAday>();
                foreach (var ad in kv.Value)
                {
                    var p = AtolyeUretici.ElTasarimi(ad);
                    if (p == null) { if (!eksik.Contains(ad)) eksik.Add(ad); continue; }
                    if (!hazir.TryGetValue(p, out var d))
                    {
                        var y = AtolyeUretici.YalinSurumu(p);
                        d = y != null && AtolyeUretici.BlokSiniri(y, out var h, out int k) ? new YeniAday { s = y, h = h, kat = k, el = true } : null;
                        hazir[p] = d;
                    }
                    if (d != null) l.Add(d);
                }
                yeniHavuz["el_" + kv.Key] = l;
            }
            if (eksik.Count > 0)
                Debug.LogWarning("Kurye Tycoon · yeni şehir: elle tasarlanmış Atölye binası bulunamadı (atlandı): " + string.Join(", ", eksik));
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
            int i = rng.Next(h.Count);
            // u364: aynı tasarım art arda gelmez (başka aday varsa öbürlerinden biri)
            if (h[i] == onceki && h.Count > 1) i = (i + 1 + rng.Next(h.Count - 1)) % h.Count;
            return h[i];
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
            bool hedef = HedefSehir.Acik;      // u401: arsa binaları hazır yerleşimden, Atölye havuzları gerekmez
            if (!hedef) YeniHavuzKur();
            Bolum(Dil.L("yeni şehir havuzları"));
            var rng = new System.Random(20261221);
            int nA = v.arsalar.Length;
            var dolu = new bool[nA];            // dükkân / merkez ofis satırına ayrılan arsalar
            int dukkan = 0, bos = 0, kurulan = 0;
            hedefDolu = null; hedefDukkanKutu.Clear();

            // 1) merkez ofis ve dükkânlar: karenin kapı arsası (aynı cephe hattındaki satır arsalarının ön yüzü)
            if (map.HQTile.x >= 0 && YeniMerkezOfisKoy(map, dolu)) dukkan++;
            foreach (var s in map.Shops)
                if (s != null && s.def != null && YeniDukkanKoy(map, s, dolu)) dukkan++;

            if (hedef)
            {
                HedefYerlestir(dolu);
                Bolum(Dil.L("hedef şehir binaları"));
                return;
            }

            // 2) arsalar
            var secim = new YeniAday[nA];
            var sonHat = new Dictionary<long, YeniAday>();
            var sayim = new Dictionary<string, Vector2Int>();   // u364 tani: tür → (elle tasarım, genel) bina sayısı
            for (int i = 0; i < nA; i++)
            {
                if (dolu[i]) continue;
                var a = v.arsalar[i];
                if (SeritTuru(a.tur))
                {
                    // u364: aynı cephe hattında bitişik sıra ev / çarşı arsaları birlikte (elle tasarım 1–3 arsaya yayılır)
                    int son = SeritSonu(v, i, dolu);
                    SeritKur(v, i, son, secim, sonHat, rng, sayim, ref kurulan, ref bos);
                    i = son - 1;
                    continue;
                }
                float enM = a.en * 14f, binaM = Mathf.Max(a.bina * 14f, 2.8f);
                var on = a.On - a.Yon * a.geri;
                var kare = a.Kare;
                int kat = a.adres == 1 ? Addresses.Floors(kare) : -1;
                long hat = HatAnahtari(a);
                sonHat.TryGetValue(hat, out var onceki);
                System.Predicate<YeniAday> derinUyar = d => d.Derin <= binaM + 1.5f;
                System.Predicate<YeniAday> katUyar = d => kat < 0 || Mathf.Abs(d.kat - kat) <= 1;
                YeniAday sec = null;
                switch (a.tur)
                {
                    case "ikiz":
                    {
                        // çiftin ikinci yarısı birincinin tasarımını alır (simetrik ikiz ev)
                        if (a.es >= 0 && a.es < i && secim[a.es] != null) sec = secim[a.es];
                        else
                        {
                            // u364: önce elle tasarım (yarının enine 0,8–1,05 ölçekle sığan), yoksa genel havuz
                            System.Predicate<YeniAday> sigar = d => enM / d.En >= 0.8f && enM / d.En <= 1.05f;
                            sec = ElSec("ikiz", rng, d => sigar(d) && katUyar(d) && derinUyar(d), onceki)
                               ?? ElSec("ikiz", rng, d => sigar(d) && derinUyar(d), onceki);
                            var l = Havuz("ikiz");
                            sec = sec ?? AdaySec(l, rng, d => katUyar(d) && derinUyar(d), onceki) ?? AdaySec(l, rng, null, onceki);
                        }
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
                        Say(sayim, a.tur, sec);
                        kurulan++;
                        break;
                    }
                    case "villa":
                    case "park_villa":
                    case "ucra":
                    {
                        string anahtar = a.tur == "ucra" ? "ucra" : "villa";
                        // u364: önce elle tasarım (iki yanda ≥ 1 m kalacak kadar dar)
                        sec = ElSec(anahtar, rng, d => d.En * 0.8f <= enM - 2f && derinUyar(d), onceki);
                        var l = Havuz(anahtar) ?? Havuz("ucra");
                        sec = sec ?? AdaySec(l, rng, d => d.En <= enM - 2f && derinUyar(d), onceki) ?? AdaySec(l, rng, null, onceki);
                        if (sec == null) break;
                        YeniBinaKoy(sec, on, a.aci, Mathf.Clamp((enM - 2f) / sec.En, 0.8f, 1f), kare, null);
                        Say(sayim, a.tur, sec);
                        kurulan++;
                        break;
                    }
                    case "kule":
                    case "kampus":
                    case "sanayi":
                    case "avm":
                    case "park_apartman":
                    {
                        string anahtar = a.tur == "park_apartman" ? "apartman" : a.tur;
                        var l = Havuz(anahtar);
                        if (l == null && Havuz("el_" + anahtar) == null) break;
                        // geniş arsada yan yana 1–3 bina, her biri kendi payının ortasında
                        int n = Mathf.Clamp(Mathf.RoundToInt(enM / 15f), 1, 3);
                        float pay = enM / n;
                        var yon = new Vector2(-a.Yon.y, a.Yon.x);           // ön yüz boyunca
                        for (int j = 0; j < n; j++)
                        {
                            // u364: önce elle tasarım (payına 0,8 ölçekle sığan), yoksa genel havuz
                            var bina = ElSec(anahtar, rng, x => derinUyar(x) && x.En * 0.8f <= pay - 0.8f, sec ?? onceki)
                                    ?? AdaySec(l, rng, x => derinUyar(x), sec ?? onceki) ?? AdaySec(l, rng, null, sec ?? onceki);
                            if (bina == null) break;
                            float u = (j - (n - 1) * 0.5f) * pay / 14f;
                            YeniBinaKoy(bina, on + yon * u, a.aci, Mathf.Clamp(pay / (bina.En + 1f), 0.8f, 1f), kare, null);
                            Say(sayim, a.tur, bina);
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
            int havuzToplam = 0, elToplam = 0;
            foreach (var kv in yeniHavuz)
            {
                if (kv.Key.StartsWith("el_")) elToplam += kv.Value.Count;
                else havuzToplam += kv.Value.Count;
            }
            int elBina = 0, genelBina = 0;
            var tani = new System.Text.StringBuilder();
            foreach (var kv in sayim)
            {
                elBina += kv.Value.x; genelBina += kv.Value.y;
                tani.Append(kv.Key).Append(' ').Append(kv.Value.x).Append('/').Append(kv.Value.y).Append("; ");
            }
            bolumYazi.Append(Dil.F(", [yeni şehir: {0} arsa, {1} bina ({5} elle tasarım), {2} dükkân / merkez, {3} boş, {4} tasarım]", nA, kurulan, dukkan, bos, havuzToplam + elToplam, elBina));
            // u364 tani (bir kez, şehir kurulunca): elle tasarlanmış örnek bina / genel (üretilmiş) bina, tür başına
            Debug.Log("Kurye Tycoon · yeni şehir binaları: " + elBina + " elle tasarım (" + elToplam + " havuz girdisi), " + genelBina +
                      " genel modül (" + havuzToplam + " tasarım); tür elle/genel: " + tani);
            Bolum(Dil.L("yeni şehir binaları"));
        }

        // ---------------------------------------------------------------- u364: sıra ev / çarşı şeritleri

        static bool SeritTuru(string tur) => tur == "carsi" || tur == "teras" || tur == "park_teras" || tur == "mews";

        static long HatAnahtari(YeniSehir.Arsa a) => (long)a.k * 4 + (a.yan + 1);

        /// <summary>
        /// i'den başlayan bitişik şerit arsalarının sonu (dahil değil): aynı tür, aynı kenar ve yan, ön yüzleri uç uca (s1 = sonrakinin
        /// s0'ı) ve ön yönleri 4°'den az farklı; dükkân / merkez ofis satırına ayrılan arsa diziyi keser.
        /// </summary>
        static int SeritSonu(YeniSehir.Veri v, int i, bool[] dolu)
        {
            int j = i + 1;
            while (j < v.arsalar.Length && !dolu[j])
            {
                var p = v.arsalar[j - 1];
                var a = v.arsalar[j];
                if (a.tur != p.tur || a.k != p.k || a.yan != p.yan || Mathf.Abs(a.s0 - p.s1) > 0.05f
                    || Mathf.Abs(Mathf.DeltaAngle(a.aci, p.aci)) > 4f) break;
                j++;
            }
            return j;
        }

        /// <summary>Elle tasarlanmış örnek binalardan seç ("el_&lt;anahtar&gt;" havuzu); uyan yoksa null (çağıran genel havuza düşer).</summary>
        YeniAday ElSec(string anahtar, System.Random rng, System.Predicate<YeniAday> uygun, YeniAday onceki)
        {
            var l = Havuz("el_" + anahtar);
            if (l == null) return null;
            var d = AdaySec(l, rng, uygun, onceki);
            return d != null && (uygun == null || uygun(d)) ? d : null;   // AdaySec uyan yoksa hepsinden seçer: burada istenmez
        }

        static void Say(Dictionary<string, Vector2Int> sayim, string tur, YeniAday d)
        {
            if (d == null) return;
            sayim.TryGetValue(tur, out var c);
            sayim[tur] = d.el ? new Vector2Int(c.x + 1, c.y) : new Vector2Int(c.x, c.y + 1);
        }

        /// <summary>
        /// Bitişik şerit arsalarını [bas, son) doldurur. Her adımda önce elle tasarım: art arda 1–3 arsanın toplam enine 0,85–1,12
        /// ölçekle sığan (derinliği arsaların en sığ bina payını 1,5 m'den çok aşmayan; mews en çok 2, parka bakan sıra ev en az 3 kat;
        /// adresli arsada Addresses.Floors'a ±1 kat yakın olan yeğlenir); bina bu arsaların ortak ön yüzünün ortasına kurulur. Sığan
        /// yoksa tek arsaya genel şerit modülü (u362 kuralı).
        /// </summary>
        void SeritKur(YeniSehir.Veri v, int bas, int son, YeniAday[] secim, Dictionary<long, YeniAday> sonHat, System.Random rng,
                      Dictionary<string, Vector2Int> sayim, ref int kurulan, ref int bos)
        {
            var ilk = v.arsalar[bas];
            string tur = ilk.tur;
            long hat = HatAnahtari(ilk);
            System.Predicate<YeniAday> turUyar = null;
            if (tur == "mews") turUyar = d => d.kat <= 2;
            else if (tur == "park_teras") turUyar = d => d.kat >= 3;
            var el = Havuz("el_" + tur);
            var secenek = new List<(int n, YeniAday d)>();
            var katli = new List<(int n, YeniAday d)>();
            var tasarimlar = new List<YeniAday>();
            int p = bas;
            while (p < son)
            {
                sonHat.TryGetValue(hat, out var onceki);
                // 1) elle tasarım: 1–3 arsalık seçenekler
                secenek.Clear(); katli.Clear();
                if (el != null)
                {
                    float enM = 0f, binaM = float.MaxValue;
                    int kat = -1;
                    for (int n = 1; n <= 3 && p + n <= son; n++)
                    {
                        var a = v.arsalar[p + n - 1];
                        enM += a.en * 14f;
                        binaM = Mathf.Min(binaM, Mathf.Max(a.bina * 14f, 2.8f));
                        if (kat < 0 && a.adres == 1) kat = Addresses.Floors(a.Kare);
                        foreach (var d in el)
                        {
                            float o = enM / d.En;
                            if (o < 0.85f || o > 1.12f || d.Derin > binaM + 1.5f || (turUyar != null && !turUyar(d))) continue;
                            secenek.Add((n, d));
                            if (kat < 0 || Mathf.Abs(d.kat - kat) <= 1) katli.Add((n, d));
                        }
                    }
                }
                // aynı tasarım art arda gelmez: komşusununkiyle aynı seçenekler atılır (yalnız o kaldıysa bu arsaya genel modül)
                katli.RemoveAll(x => x.d == onceki);
                secenek.RemoveAll(x => x.d == onceki);
                var h = katli.Count > 0 ? katli : secenek;
                if (h.Count > 0)
                {
                    // önce tasarım (eşit olasılık), sonra o tasarımın sığdığı arsa sayısı: tek arsalık dar tasarım şeridi kaplamasın
                    tasarimlar.Clear();
                    foreach (var x in h) if (!tasarimlar.Contains(x.d)) tasarimlar.Add(x.d);
                    var d = tasarimlar[rng.Next(tasarimlar.Count)];
                    var nler = h.FindAll(x => x.d == d);
                    int n = nler[rng.Next(nler.Count)].n;
                    var f = v.arsalar[p];
                    var l = v.arsalar[p + n - 1];
                    float toplam = 0f, geri = 0f;
                    for (int j = p; j < p + n; j++) { toplam += v.arsalar[j].en; geri += v.arsalar[j].geri; }
                    geri /= n;
                    // ortak ön yüzün ortası: ilk arsanın başı ile son arsanın sonu arası (uç uca, aynı yön)
                    var orta = f.On;
                    var u = l.On - f.On;
                    if (n > 1 && u.sqrMagnitude > 1e-8f)
                    {
                        u.Normalize();
                        orta = ((f.On - u * (f.en * 0.5f)) + (l.On + u * (l.en * 0.5f))) * 0.5f;
                    }
                    var on = orta - f.Yon * geri;
                    var kare = v.arsalar[p + (n - 1) / 2].Kare;
                    YeniBinaKoy(d, on, f.aci, Mathf.Clamp(toplam * 14f / d.En, 0.85f, 1.12f), kare, null);
                    for (int j = p; j < p + n; j++) secim[j] = d;
                    sonHat[hat] = d;
                    Say(sayim, tur, d);
                    kurulan++;
                    p += n;
                    continue;
                }
                // 2) genel şerit modülü (u362): tek arsa
                var a0 = v.arsalar[p];
                float en0 = a0.en * 14f, bina0 = Mathf.Max(a0.bina * 14f, 2.8f);
                int kat0 = a0.adres == 1 ? Addresses.Floors(a0.Kare) : -1;
                System.Predicate<YeniAday> derinUyar = d => d.Derin <= bina0 + 1.5f;
                System.Predicate<YeniAday> katUyar = d => kat0 < 0 || Mathf.Abs(d.kat - kat0) <= 1;
                int w = Mathf.Clamp(Mathf.RoundToInt(en0 / AtolyeKurucu.Hucre), 1, 3);
                string bolge = tur == "carsi" ? "karma" : "eski";
                var gl = Havuz(bolge + w) ?? Havuz(bolge + 2);
                var sec = AdaySec(gl, rng, d => (turUyar == null || turUyar(d)) && katUyar(d) && derinUyar(d), onceki)
                       ?? AdaySec(gl, rng, d => (turUyar == null || turUyar(d)) && derinUyar(d), onceki)
                       ?? AdaySec(gl, rng, turUyar, onceki);
                if (sec != null)
                {
                    YeniBinaKoy(sec, a0.On - a0.Yon * a0.geri, a0.aci, Mathf.Clamp(en0 / sec.En, 0.85f, 1.12f), a0.Kare, null);
                    sonHat[hat] = sec;
                    Say(sayim, tur, sec);
                    kurulan++;
                }
                else bos++;
                secim[p] = sec;
                p++;
            }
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
            if (dolu != null) hedefDolu = dolu;
            YeniSatiraKoy(v, r, yalin, h, tile, shop);
            return true;
        }

        /// <summary>Merkez ofis (şirket adı tabelalı): karenin kapı arsasına, dükkân gibi.</summary>
        bool YeniMerkezOfisKoy(CityMap map, bool[] dolu)
        {
            var v = YeniSehir.V;
            var tile = map.HQTile;
            garajYeri = null;
            if (HedefSehir.Acik && HedefSehir.GarajVar) return true;      // u411: şirketin garajı hazır yerleşimde (HedefYerlestir)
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
            // u428: dükkân modeli dar arsada komşu yapının içine giriyordu
            if (HedefSehir.Acik) HedefSigdir(v, r, tile, h.width * AtolyeKurucu.Hucre, h.height * AtolyeKurucu.Hucre, aci, ref on, ref olcek);
            YeniBinaKoy(sablon, h, on, aci, olcek, tile, shop);
        }
    }
}
