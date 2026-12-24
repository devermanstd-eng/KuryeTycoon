using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// C3 (YENI_SEHIR.md, Erman: "karman çorman, ütopik renk yok; gerçekçi"): Bina Atölyesi malzemelerinin garaj stilindeki hali.
    ///  • Renk: malzeme adındaki renk (Pastel_&lt;etiket&gt;_rrggbb) gerçek bir yapı malzemesinin rengine çekilir. Duvar: sarı Londra stok
    ///    tuğlası, kırmızı tuğla, krem / beyaz sıva, Portland taşı; çatı: arduvaz ya da kil kiremit; vurgu (kapı, dükkân cephesi,
    ///    panjur): lacivert, koyu yeşil, bordo, siyah, kirli beyaz; taş / silme: Portland ve Bath taşı; cam: koyu (iç karanlık).
    ///    Pembe, mint, lila, açık mavi gibi tonlar en yakın gerçek malzemeye gider; aynı ad hep aynı renge (kararlı).
    ///    Birleşik malzemelerde (köşe rengi, "_Kose_") de aynı dönüşüm: AtolyeKurucu.AddanRenk bu sınıftan geçer.
    ///  • Örgü (GarajToon _Orgu): tuğla duvar, arduvaz / kiremit çatı, taş silme / kaide; nesne uzayı metre.
    ///  • Açık / kapalı: GarajStil.Etkin (ana iş parçacığında okunur, burada önbellek: iş parçacıklarından da çağrılır).
    ///  • u358 (C2-a): zemin etiketleri (Cim, Asfalt, Kaldirim, Meydan, Toprak / Patika, Su, Serit, Bordur, Cicek) menü sahnelerinin
    ///    paletine ve desenine; kaldırım plağı, küp taş, asfalt agregası, toon su (GarajToon _Doseme, _Agrega, _Su). YENI_SEHIR.md > C2-a.
    ///  • u359 (C2-b): tarla etiketleri: Tarla (sürülmüş toprak, karık, sırt) ve Ekin (buğday, başak, yeşil ekin) menü tarlasının
    ///    renklerinde (kurulum_form.py doğa örneği: surulmus, cizgi, bugday, saman, yesil_ekin). YENI_SEHIR.md > C2-b.
    ///  • u364 (C4-3 yeni şehir, Erman: "banliyö evlerinin hepsi krem-beyaz + gri çatı"): yeni şehir açıkken (<see cref="Yeni"/>)
    ///    duvarın açık / pastel tonları da tuğlaya dağıtılır (sarı stok ve kırmızı tuğla ağırlıklı, sıva ve taş azınlık), örgüsüz
    ///    çatıların bir kısmı kil kiremit; tuğla duvarlar birleşik malzemede kendi grubunda ("Pastel_Tugla_Kose_", AtolyeKurucu.BirlesikAd)
    ///    kalır ki örgü sıvalı duvara bulaşmasın ve kaybolmasın (eskiden bütün duvarlar "Duz" grubuna girip örgüsüz kalıyordu).
    ///    Yeni şehir kapalıyken eskisinin aynısı. Atölye disk önbelleği bu ayarı imzasına katar (<see cref="OnbellekEki"/>).
    /// Unity'de derlenmeden yazıldı (u338, u358, u359, u364).
    /// </summary>
    public static class GercekciMalzeme
    {
        static bool acik;
        static bool okundu;

        /// <summary>Ayarı ana iş parçacığında okur (AtolyeKurucu.Malzeme ve oyun başı).</summary>
        public static void Yenile()
        {
            acik = GarajStil.Etkin;
            // u364: yeni şehir paleti. YeniSehir.Yenile City3D.Build'de LoadPack'ten sonra çağrılır: ayar da okunur (aynı oturumda ilk kurulum)
            yeni = acik && (YeniSehir.Acik || YeniSehir.AyarAcik);
            okundu = true;
        }
        public static bool Acik => okundu && acik;
        static bool yeni;
        /// <summary>u364: yeni şehrin (C4-3) tuğla ağırlıklı paleti ve ayrı tuğla grubu açık mı.</summary>
        public static bool Yeni => Acik && yeni;
        /// <summary>u364: Atölye disk önbelleği imzasına eklenir (köşe renkleri ve birleşik gruplar bu ayara bağlı). Eski şehirde boş.</summary>
        public static string OnbellekEki => Yeni ? YeniOnbellekEki : "";
        public const string YeniOnbellekEki = "|gm-yeni2";   // palet ya da gruplama değişirse artır

        /// <summary>u364: 0–9 arası kararlı seçim (Sec'ten bağımsız bitler).</summary>
        static int Onda(Color c) => ((Karma(c) >> 7) & 0x7fffffff) % 10;

        /// <summary>u364: renk tuğla mı (Uygula'daki örgü koşulu ile aynı).</summary>
        static bool TuglaRengi(Color renk)
        {
            Color.RGBToHSV(renk, out _, out float s, out float v);
            return s > 0.18f && v < 0.8f;
        }

        /// <summary>u364: yeni şehirde bu duvar malzemesi birleşik "Pastel_Tugla_Kose_" grubuna mı girer (AtolyeKurucu.BirlesikAd).</summary>
        public static bool BirlesikTugla(string ad, Color ham)
        {
            if (!Yeni) return false;
            string e = Etiket(ad);
            if (e != "Duvar" && e != "Tugla") return false;
            return TuglaRengi(Renk(ad, ham));
        }

        /// <summary>u342: binanın kendi parçası sayılan süsler (garaj stilinde yalnız bunlar kalır).</summary>
        // u350: müstakil ticari yapıların parçaları da binanın parçası (akaryakıt kanopisi ve pompaları, drive-thru penceresi).
        // pastel_parcalar.py: BINA_SUSLERI ile aynı.
        public static bool BinaSusu(string ad) => ad == "tas_baca" || ad == "akaryakit_kanopi" || ad == "akaryakit_pompa" || ad == "drive_thru_penceresi" || ad == "cikma_tabela";

        public static string Etiket(string ad)
        {
            if (!ad.StartsWith("Pastel_")) return "";
            int b = 7, s = ad.IndexOf('_', b);
            if (s < 0) return ad.Substring(b);
            string e = ad.Substring(b, s - b);
            // Cam1_, Cam2_ ... → Cam
            if (e.StartsWith("Cam")) return "Cam";
            return e;
        }

        // ---- palet (sRGB)
        static readonly Color[] TuglaSari = { H("#B8986A"), H("#AE8E62"), H("#C2A476") };
        static readonly Color[] TuglaKirmizi = { H("#9A5440"), H("#8E4C3A"), H("#A65E48") };
        static readonly Color[] Siva = { H("#E9E4D8"), H("#E6DCC6"), H("#DDD6C8"), H("#EFEBE2") };
        static readonly Color[] TasPortland = { H("#D6CFC0"), H("#CFC6B4"), H("#DCD5C6") };
        static readonly Color[] Arduvaz = { H("#4A4F58"), H("#535860"), H("#454A52") };
        static readonly Color[] Kiremit = { H("#8E4A35"), H("#9A5540"), H("#7F4330") };
        static readonly Color[] Vurgu = { H("#1F2A44"), H("#1F3A2E"), H("#1B1C1E"), H("#4A1C22"), H("#2E3B33") };
        static readonly Color CamKoyu = H("#2B3440");

        // ---- u358 (C2-a) zemin paleti (sRGB). Referans: menü sahneleri (kurulum_form.py _dg_desenle, ana_menu_garaj.py kaldirim /
        // asfalt); yol ve kaldırım Londra: koyu gri asfalt, beyaz şerit, granit bordür, gri beton plak, gri-kahve küp taş.
        // Saf C# çözümleme (Z): Renk iş parçacıklarından da çağrılır (RenkBirlestir arka planda).
        static readonly Color CimTaban = Z("#7F9459"), CimB = Z("#8A9C62"), CimC = Z("#71874F"), CimBenek = Z("#9AA86E");
        static readonly Color CimAcik = Z("#869A5E"), CimKoyu = Z("#788D53");
        static readonly Color AsfaltTaban = Z("#3C3C3F"), AsfaltYama = Z("#333336"), AsfaltAgrega = Z("#6C6A67");
        static readonly Color[] KaldirimPlak = { Z("#A6A39C"), Z("#A09D96") };
        static readonly Color[] KupTas = { Z("#8C8378"), Z("#837A70"), Z("#958C80"), Z("#7C746A") };
        static readonly Color ToprakTaban = Z("#B49A76"), ToprakB = Z("#A38968"), ToprakC = Z("#C2A984"), ToprakBenek = Z("#857260");
        static readonly Color ToprakKoyu = Z("#6E5644");
        static readonly Color SuTaban = Z("#4D6B66"), SuAcik = Z("#5E7F78"), SuKoyu = Z("#3F5A56"), SuParilti = Z("#B9CCC4");
        static readonly Color SeritBeyaz = Z("#EEEDE8"), SeritSari = Z("#E2BC3A");
        static readonly Color[] Granit = { Z("#8E8D89"), Z("#979591"), Z("#86857F") };
        static readonly Color[] Cicekler = { Z("#D25A6E"), Z("#EBC844"), Z("#F2EEE4"), Z("#A985C4") };
        // u359 (C2-b) tarla: menü tarlası (kurulum_form.py doğa örneği)
        static readonly Color TarlaTaban = Z("#8E6440"), TarlaKoyu = Z("#6E4A2E"), TarlaSirt = Z("#9C7350");
        static readonly Color Bugday = Z("#E2BE52"), BugdayUst = Z("#E8C766"), BugdayKoyu = Z("#CDA846");
        static readonly Color Yesil = Z("#5E9A3C"), YesilAcik = Z("#79AD4A");

        static Color H(string h) => ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.magenta;

        /// <summary>"#rrggbb" → renk; Unity API'si kullanmaz (iş parçacığı güvenli).</summary>
        static Color Z(string h)
        {
            if (h == null) return Color.magenta;
            if (h.StartsWith("#")) h = h.Substring(1);
            if (h.Length < 6 || !int.TryParse(h.Substring(0, 6), System.Globalization.NumberStyles.HexNumber,
                    System.Globalization.CultureInfo.InvariantCulture, out int v)) return Color.magenta;
            return new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1f);
        }

        /// <summary>
        /// u358: zemin etiketleri birleşik malzemede kendi gruplarında kalmalı (AtolyeKurucu.BirlesikAd: "Pastel_&lt;etiket&gt;_Kose_ffffff"):
        /// kanonik gruba (Duz, Tas ...) karışırlarsa malzeme ayarı (döşeme, agrega, su) etikete göre seçilemez.
        /// </summary>
        public static bool KendiGrubu(string etiket) =>
            etiket == "Asfalt" || etiket == "Kaldirim" || etiket == "Meydan" || etiket == "Toprak" || etiket == "Patika" ||
            etiket == "Su" || etiket == "Serit" || etiket == "Bordur" || etiket == "Tarla" || etiket == "Ekin";

        /// <summary>Göreli desen tonu: b / a (sRGB; malzemede doğrusala çevrilince yaklaşık doğrusal oran kalır).</summary>
        static Color Oran(Color a, Color b) => new Color(b.r / Mathf.Max(a.r, 1e-3f), b.g / Mathf.Max(a.g, 1e-3f), b.b / Mathf.Max(a.b, 1e-3f), 1f);

        static int Karma(Color c) => ((int)(c.r * 255f) * 73856093) ^ ((int)(c.g * 255f) * 19349663) ^ ((int)(c.b * 255f) * 83492791);
        static Color Sec(Color[] p, Color c) => p[(Karma(c) & 0x7fffffff) % p.Length];

        /// <summary>Etiketin ve ham rengin gerçek malzeme rengi (sRGB).</summary>
        public static Color Renk(string ad, Color ham)
        {
            string e = Etiket(ad);
            Color.RGBToHSV(ham, out float h, out float s, out float v);
            float hd = h * 360f;
            switch (e)
            {
                case "Duvar":
                case "Tugla":
                    if (s > 0.22f && v < 0.85f && (hd < 22f || hd > 340f)) return Sec(TuglaKirmizi, ham);
                    if (s > 0.22f && v < 0.85f && hd >= 22f && hd < 55f) return Sec(TuglaSari, ham);
                    if (Yeni)
                    {
                        // u364: Londra banliyösü ve sıra evleri çoğunlukla tuğla; beyaz / krem ve pastel tonlar paylaşılır
                        int k = Onda(ham);
                        bool beyaz = v > 0.8f && s < 0.25f;
                        if (e == "Tugla") return k < 6 ? Sec(TuglaSari, ham) : Sec(TuglaKirmizi, ham);
                        if (beyaz) return k < 5 ? Sec(Siva, ham) : (k < 8 ? Sec(TuglaSari, ham) : Sec(TuglaKirmizi, ham));
                        return k < 4 ? Sec(TuglaSari, ham) : (k < 7 ? Sec(TuglaKirmizi, ham) : (k < 9 ? Sec(Siva, ham) : Sec(TasPortland, ham)));
                    }
                    if (v > 0.8f && s < 0.25f) return Sec(Siva, ham);
                    // pastel / ütopik tonlar (pembe, mint, lila, mavi): sıva ya da taş
                    return (Karma(ham) & 1) == 0 ? Sec(Siva, ham) : Sec(TasPortland, ham);
                case "Siva": return Sec(Siva, ham);
                case "Tas":
                case "Silme":
                    return Sec(TasPortland, ham);
                case "Cati":
                    if ((hd < 40f || hd > 340f) && s > 0.3f) return Sec(Kiremit, ham);
                    // u364: yeni şehirde gri çatıların ~%40'ı kil kiremit (banliyö)
                    return Yeni && Onda(ham) < 4 ? Sec(Kiremit, ham) : Sec(Arduvaz, ham);
                case "Kursun": return H("#7C8286");
                case "Vurgu":
                case "Kepenk":
                case "Panel":
                    return Sec(Vurgu, ham);
                case "Cam":
                case "Vitrin":
                    return CamKoyu;
                // ---- u358 zemin (ham tonların açıklık sırası korunur: leke / tutam / yama ayrı tonda kalır)
                case "Cim":
                    if (v > 0.895f) return CimAcik;
                    if (v > 0.85f) return CimTaban;
                    if (v > 0.805f) return CimKoyu;
                    return CimC;
                case "Asfalt": return v > 0.59f ? AsfaltTaban : AsfaltYama;
                case "Kaldirim": return v > 0.875f ? KaldirimPlak[0] : KaldirimPlak[1];
                case "Meydan": return Sec(KupTas, ham);
                case "Toprak":
                case "Patika":
                    if (v > 0.81f) return ToprakTaban;
                    if (v > 0.65f) return ToprakB;
                    return ToprakKoyu;                                     // tarh toprağı
                case "Su": return SuTaban;
                case "Serit": return s > 0.35f && hd > 30f && hd < 70f ? SeritSari : SeritBeyaz;
                case "Bordur": return Sec(Granit, ham);
                case "Tarla":                                          // u359: sırt üstü / sürülmüş toprak / karık
                    if (v > 0.59f) return TarlaSirt;
                    if (v > 0.5f) return TarlaTaban;
                    return TarlaKoyu;
                case "Ekin":                                           // u359: buğday (başak üstü açık) ya da yeşil ekin
                    if (hd < 70f) return v > 0.895f ? BugdayUst : Bugday;
                    return v > 0.65f ? YesilAcik : Yesil;
                case "Cicek":
                    if (s < 0.15f) return Cicekler[2];
                    if (hd >= 30f && hd < 75f) return Cicekler[1];
                    if (hd >= 240f && hd < 320f) return Cicekler[3];
                    return Cicekler[0];
                default: return ham;
            }
        }

        /// <summary>GarajToon malzemesini adına göre ayarlar (renk, köşe rengi, örgü, ışıma).</summary>
        public static void Uygula(Material m, string ad, Color ham)
        {
            string e = Etiket(ad);
            bool kose = ad.Contains("_Kose_");
            // birleşik malzemede renk köşede (zaten paletten geçmiş): taban beyaz
            var renk = kose ? Color.white : Renk(ad, ham);
            m.SetColor("_BaseColor", renk);
            m.SetFloat("_KoseRenk", kose ? 1f : 0f);
            // örgü: tuğla duvar / arduvaz çatı / taş
            if ((e == "Duvar" || e == "Tugla") && kose && Yeni)
            {
                // u364: birleşik tuğla grubu (renk köşede). İkinci ton tabanın (köşe renginin) çarpanı, harç mutlak açık renk
                // (eskiden _OrguRenk2 mutlak 0.9 gri idi: tuğlaların yarısı griye çekilirdi).
                m.SetFloat("_Orgu", 1f);
                m.SetVector("_OrguBoyut", new Vector4(0.215f, 0.075f, 0f, 0f));
                m.SetFloat("_OrguGoreli", 1f);
                m.SetFloat("_OrguHarcMutlak", 1f);
                m.SetColor("_OrguHarc", H("#B8AE9E"));   // u365: harç koyulaştı (açık harç uzaktan beyaz benek gibiydi)
                m.SetColor("_OrguRenk2", new Color(0.86f, 0.86f, 0.86f));
            }
            else if (e == "Duvar" || e == "Tugla")
            {
                Color.RGBToHSV(renk, out _, out float s2, out float v2);
                if (kose || (s2 > 0.18f && v2 < 0.8f))
                {
                    m.SetFloat("_Orgu", 1f);
                    m.SetVector("_OrguBoyut", new Vector4(0.215f, 0.075f, 0f, 0f));
                    m.SetColor("_OrguHarc", H("#D8CFBF"));
                    m.SetColor("_OrguRenk2", kose ? new Color(0.9f, 0.9f, 0.9f) : renk * 0.9f);
                    if (kose) m.SetColor("_OrguHarc", new Color(1.1f, 1.08f, 1.04f));   // köşe rengiyle çarpılır: harç açık
                }
            }
            else if (e == "Cati")
            {
                m.SetFloat("_Orgu", 2f);
                m.SetVector("_OrguBoyut", new Vector4(0.3f, 0.12f, 0f, 0f));
                // Harç ve ikinci ton tabanın çarpanı (Tas / Silme gibi): birleşik "_Kose_" malzemede taban beyaz olduğundan mutlak renkler
                // çatıyı beyaza çekiyordu (dükkânların düz beyaz çatısı).
                m.SetFloat("_OrguGoreli", 1f);
                m.SetColor("_OrguHarc", new Color(0.7f, 0.7f, 0.7f));
                m.SetColor("_OrguRenk2", new Color(1.08f, 1.08f, 1.08f));
            }
            else if (e == "Tas" || e == "Silme")
            {
                // u358: harç ve ikinci ton tabanın çarpanı (_OrguGoreli). Tek renkli malzemede eskisiyle aynı (taban = renk);
                // birleşik "_Kose_" malzemede (taban beyaz, renk köşede) eskiden taşların yarısı beyaza çekiliyordu.
                m.SetFloat("_Orgu", 3f);
                m.SetVector("_OrguBoyut", new Vector4(0.6f, 0.3f, 0f, 0f));
                m.SetFloat("_OrguGoreli", 1f);
                m.SetColor("_OrguHarc", new Color(0.86f, 0.86f, 0.86f));
                m.SetColor("_OrguRenk2", new Color(0.96f, 0.96f, 0.96f));
            }
            else ZeminAyarla(m, e);
            // gece ışık verenler (GeceIsiklari adları tanır): gündüz ışıma siyah
            bool cam = e == "Cam" || e == "Vitrin";
            if (cam || e == "Isik" || e == "Yazi") m.SetColor("_EmissionColor", Color.black);
        }

        /// <summary>
        /// u358 (C2-a): zemin etiketlerinin GarajToon ayarları. Renkler Renk()'te (tek renkli malzemede taban, birleşik malzemede köşe
        /// rengi); burada desen tonları tabanın ÇARPANI (_DesenGoreli 1: her yüzey kendi tonunda lekelenir) ve desenler nesne uzayı
        /// metresinde (_DesenNesne 1, _OrguOlcek 1: Atölye mesh'i metre). Döşeme / agrega / su yalnız yukarı bakan yüzde anlamlı.
        /// </summary>
        static void ZeminAyarla(Material m, string e)
        {
            switch (e)
            {
                case "Cim":
                    // menü çayırı (cayir): üç ton, 0.09/m leke, 1.6/m benek
                    Desen(m, CimTaban, CimB, CimC, 0.09f, 0.5f, 0.03f);
                    Benek(m, CimTaban, CimBenek, 1.6f, 0.68f);
                    break;
                case "Toprak":
                case "Patika":
                    // menü patikası: 0.5/m leke, 9/m çakıl beneği
                    Desen(m, ToprakTaban, ToprakB, ToprakC, 0.5f, 0.5f, 0.03f);
                    Benek(m, ToprakTaban, ToprakBenek, 9f, 0.70f);
                    break;
                case "Asfalt":
                    // menü asfaltı: iki ölçekte hafif ton (yıpranmış açık, onarım koyu) + ince açık agrega
                    Desen(m, AsfaltTaban, AsfaltTaban * 1.07f, AsfaltTaban * 0.9f, 0.15f, 0.55f, 0.02f);
                    m.SetFloat("_Agrega", 1f);
                    m.SetColor("_AgregaRenk", AsfaltAgrega);
                    m.SetFloat("_AgregaOlcek", 30f);
                    break;
                case "Kaldirim":
                    // Londra kaldırımı: 0.7 m kare beton plak (hücre 2.8 m = 4 plak; parçanın dama karolarıyla hizalı), ince derz
                    Doseme(m, 1f, new Vector4(0.7f, 0.7f, 0.012f, 0.06f), 0.55f);
                    break;
                case "Meydan":
                    // küp taş (sett): 18 × 10 cm, yarım kaydırmalı sıralar, ara sıra koyu taş
                    Doseme(m, 2f, new Vector4(0.18f, 0.10f, 0.014f, 0.12f), 0.5f);
                    break;
                case "Su":
                    m.SetFloat("_Su", 1f);
                    m.SetColor("_SuAcik", SuAcik);
                    m.SetColor("_SuKoyu", SuKoyu);
                    m.SetColor("_SuParilti", SuParilti);
                    m.SetFloat("_SuOlcek", 0.8f);
                    m.SetFloat("_SuHiz", 0.25f);
                    m.SetVector("_SuYon", new Vector4(1f, 0.35f, 0f, 0f));
                    break;
                case "Bordur":
                    // granit bordür: yan yüzde 0.9 m'lik bloklar (ince derz)
                    m.SetFloat("_Orgu", 3f);
                    m.SetVector("_OrguBoyut", new Vector4(0.9f, 0.3f, 0f, 0f));
                    m.SetFloat("_OrguGoreli", 1f);
                    m.SetColor("_OrguHarc", new Color(0.8f, 0.8f, 0.8f));
                    m.SetColor("_OrguRenk2", new Color(0.95f, 0.95f, 0.95f));
                    break;
                case "Tarla":
                    // u359: sürülmüş toprak: 0.5/m leke (sırt / karık tonu), 7/m kesek beneği
                    Desen(m, TarlaTaban, TarlaSirt, TarlaKoyu, 0.5f, 0.5f, 0.03f);
                    Benek(m, TarlaTaban, TarlaKoyu, 7f, 0.72f);
                    break;
                case "Ekin":
                    // u359: ekin sırası: hafif iki ton (0.35/m); göreli, buğdayda da yeşil ekinde de kendi tonunda
                    Desen(m, Bugday, BugdayUst, BugdayKoyu, 0.35f, 0.55f, 0.03f);
                    break;
                // Serit (yol boyası), Cicek: yalnız renk (Renk)
            }
        }

        static void Desen(Material m, Color taban, Color b, Color c, float olcek, float esik, float kes)
        {
            m.SetFloat("_Desen", 1f);
            m.SetFloat("_DesenGoreli", 1f);
            m.SetFloat("_DesenNesne", 1f);
            m.SetColor("_DesenB", Oran(taban, b));
            m.SetColor("_DesenC", Oran(taban, c));
            m.SetFloat("_DesenOlcek", olcek);
            m.SetFloat("_DesenEsik", esik);
            m.SetFloat("_DesenKes", kes);
        }

        static void Benek(Material m, Color taban, Color renk, float olcek, float esik)
        {
            m.SetFloat("_Benek", 1f);
            m.SetColor("_BenekRenk", Oran(taban, renk));
            m.SetFloat("_BenekOlcek", olcek);
            m.SetFloat("_BenekEsik", esik);
        }

        static void Doseme(Material m, float tur, Vector4 boyut, float derz)
        {
            m.SetFloat("_Doseme", tur);
            m.SetVector("_DosemeBoyut", boyut);
            m.SetFloat("_DosemeDerz", derz);
        }
    }
}
