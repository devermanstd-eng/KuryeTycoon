using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Bir armanın çizilmesi için gereken her şey (şirketin o anki arması ya da bir kaydınki).</summary>
    public struct ArmaVeri
    {
        public int simge, desen;          // simge -1 = baş harf; desen 0 = düz
        public int sekil;                 // armanın şekli: 0 = yuvarlak köşeli kare (varsayılan; eski kayıtlar), 1.. = UiArma.Sekiller
        public Color ana, ikincil, simgeRenk;
        /// <summary>
        /// Armanın zemin rengi (şirketin ana renginden bağımsız) ve desenin rengi (ikincil renkten bağımsız). Alfa 0 = OTOMATİK:
        /// zemin = ana renk, desen = ikincil renk (bu alanlardan önceki davranış). Çizerken UiArma.ZeminRengi / DesenRengi kullan.
        /// </summary>
        public Color zeminRenk, desenRenk;
        public string ad;                 // şirket adı (harf ve marka adı için)

        /// <summary>Şirketin o anki arması (CompanyProfile). Kurulum ekranında seçim yapıldıkça güncellenir.</summary>
        public static ArmaVeri Simdiki => new ArmaVeri
        {
            simge = CompanyProfile.ArmaSimge, desen = CompanyProfile.ArmaDesen, sekil = CompanyProfile.ArmaSekil,
            ana = CompanyProfile.Primary, ikincil = CompanyProfile.Secondary, simgeRenk = CompanyProfile.ArmaRenk,
            zeminRenk = CompanyProfile.ArmaZeminRenk, desenRenk = CompanyProfile.ArmaDesenRenk, ad = CompanyProfile.Name,
        };

        /// <summary>
        /// Bir kaydın arması (kayıt kartları, "Devam et" rozeti, kayıt yükleme). Arma eklenmeden önceki kayıtlarda alanlar yok:
        /// baş harf, düz zemin, ikincil renk. Rengi hiç yazılmamış (alfa 0) çok eski kayıtta <paramref name="varsayilanAna"/> /
        /// <paramref name="varsayilanIkincil"/> kullanılır (verilmezse şirketin varsayılan mavisi ve beyaz).
        /// </summary>
        public static ArmaVeri Kayittan(SaveData d, Color? varsayilanAna = null, Color? varsayilanIkincil = null)
        {
            var v = new ArmaVeri { simge = -1, desen = 0, ad = d != null ? d.companyName : null };
            bool renkVar = d != null && d.primary.a > 0.01f;
            v.ana = renkVar ? U.A(d.primary, 1f) : varsayilanAna ?? new Color(0.0f, 0.62f, 0.87f);
            v.ikincil = renkVar ? U.A(d.secondary, 1f) : varsayilanIkincil ?? Color.white;
            v.simgeRenk = v.ikincil;
            if (d != null && d.armaVar)
            {
                v.simge = d.armaSimge >= 0 && d.armaSimge < UiArma.SimgeSayisi ? d.armaSimge : -1;
                v.desen = d.armaDesen > 0 && d.armaDesen < UiArma.DesenSayisi ? d.armaDesen : 0;
                v.sekil = d.armaSekil > 0 && d.armaSekil < UiArma.SekilSayisi ? d.armaSekil : 0;   // şekilden önceki kayıtta alan yok: 0 = kare
                if (d.armaRenk.a > 0.01f) v.simgeRenk = U.A(d.armaRenk, 1f);
                // zemin / desen renginden önceki kayıtta alanlar yok (alfa 0): otomatik (ana / ikincil renk)
                if (d.armaZeminRenk.a > 0.01f) v.zeminRenk = U.A(d.armaZeminRenk, 1f);
                if (d.armaDesenRenk.a > 0.01f) v.desenRenk = U.A(d.armaDesenRenk, 1f);
            }
            return v;
        }

        /// <summary>Adın ilk harfi, büyük (ad boşsa "K").</summary>
        public string Harf
        {
            get
            {
                string a = (ad ?? "").Trim();
                if (a.Length == 0) return "K";
                string h = a.Substring(0, 1);
                return Dil.Turkce ? h.Replace('i', 'İ').Replace('ı', 'I').ToUpperInvariant() : h.ToUpper(Dil.Kultur);
            }
        }

        public bool Ayni(ArmaVeri o) =>
            simge == o.simge && desen == o.desen && sekil == o.sekil && ana == o.ana && ikincil == o.ikincil && simgeRenk == o.simgeRenk &&
            zeminRenk == o.zeminRenk && desenRenk == o.desenRenk && ad == o.ad;

        /// <summary>Zemin rengi elle mi seçilmiş (alfa > 0)? Değilse otomatik: ana renk.</summary>
        public bool ZeminSecili => zeminRenk.a > 0.01f;
        /// <summary>Desen rengi elle mi seçilmiş (alfa > 0)? Değilse otomatik: ikincil renk.</summary>
        public bool DesenSecili => desenRenk.a > 0.01f;
    }

    /// <summary>
    /// Şirket arması (Manor Lords'un sancak düzenleyicisi gibi): ana renkte zemin, üstünde ikincil renkle boyanan desen (ikisi de
    /// ayrıca seçilebilir: ArmaVeri.zeminRenk / desenRenk; mont, çanta ve araçlar şirket renklerinde kalır), ortada
    /// seçilen simge ya da şirketin baş harfi (simgenin üstünde, varsa, biraz koyu boyanan ton maskesi: iki tonlu simge).
    /// Simge ve desen resimleri beyaz + alfa PNG'lerdir (Resources/UI/Arma,
    /// Tools/arma_simgeleri.py üretir); renk -unity-background-image-tint-color ile verilir.
    /// Kullanım: <c>var a = UiArma.Kur(ust, "sinif"); UiArma.Boya(a, ArmaVeri.Simdiki);</c> Boyut ve köşe yuvarlaklığı dışarıdan
    /// (USS sınıfı ya da style.width / height); varsayılan köşe Kurye.uss'teki ".arma" kuralında. Boya her kare çağrılabilir:
    /// veri değişmediyse dokunmaz.
    /// Şekil (ArmaVeri.sekil; 0 = bugünkü yuvarlak köşeli kare): armanın TAMAMI (zemin + desen) seçilen şeklin maskesine kırpılır
    /// (kalkan, rozet, altıgen...). UI Toolkit'te resim maskesi olmadığı için zemin şeklin maskesiyle, desen de maskeyle önceden
    /// çarpılmış bir dokuyla çizilir (ŞekilDokusu; önbellekli), üstüne ana rengin koyusunda ince kontur; simge / harf şeklin
    /// daralan yerine taşmasın diye biraz küçültülür (SekilYerlesim). Şekilli armada elemanın kendi zemini, çerçevesi ve köşe
    /// yuvarlaklığı (USS'ten gelenler dahil) satır içi stille kapatılır.
    /// Kayıtlar simge, desen ve şeklin SIRA NUMARASINI saklar: listelerin sırasını değiştirme, yenisini sona ekle.
    /// </summary>
    public static class UiArma
    {
        /// <summary>Simgelerin kod adları (dosya: Resources/UI/Arma/simge_&lt;kod&gt;.png). Sıra kayıtlarda saklanır.</summary>
        public static readonly string[] Simgeler =
        {
            "scooter", "bisiklet", "simsek", "roket", "yildiz", "tac", "burger", "pizza", "kutu", "kalp", "yaprak", "pati", "hiz", "pin",
            "kanat", "alev", "kronometre", "kupa", "dunya", "kalkan", "canta", "zil", "elmas", "gunes", "kagit_ucak", "catal_bicak", "ev",
            // sonradan eklenenler (27'den başlar)
            "motosiklet", "koli", "alisveris", "dondurma", "bardak", "donut", "taco", "sushi", "anahtar", "harita", "pusula", "kask",
            "cam", "dag", "dalga", "kedi", "tilki", "baykus", "capa", "gezegen", "simsek_kalkan",
        };

        /// <summary>Desenlerin kod adları; 0 ("duz") resimsizdir (dosya: Resources/UI/Arma/desen_&lt;kod&gt;.png). Sıra kayıtlarda saklanır.</summary>
        public static readonly string[] Desenler =
        {
            "duz", "dikey_yari", "yatay_yari", "capraz_yari", "capraz_bant", "dikey_serit", "yatay_serit", "dama", "halka", "daire",
            "chevron", "cerceve",
            // u396: yeni desenler (sona)
            "ceyrek", "yarim_daire", "testere", "arti", "carpi", "puantiye", "cift_serit", "kose_bandi", "dalga", "isinlar", "ucgen",
            "eskenar", "izgara", "ust_bant", "capraz_serit", "orta_kusak",
        };

        /// <summary>
        /// Arma şekillerinin kod adları; 0 ("kare") resimsizdir: bugünkü yuvarlak köşeli kare (dosyalar: Resources/UI/Arma/
        /// sekil_&lt;kod&gt;.png maske, sekil_&lt;kod&gt;_kontur.png kenar çizgisi, sekil_&lt;kod&gt;_cerceve.png şekle uyan çerçeve deseni).
        /// Sıra kayıtlarda saklanır.
        /// </summary>
        public static readonly string[] Sekiller = { "kare", "kalkan", "daire", "altigen", "flama", "tepeli_kalkan", "pul" };

        /// <summary>
        /// Şekilli armada simgenin / harfin ölçeği (x) ve aşağı kayması (y; armanın boyuna oranla, eksi = yukarı): şeklin daralan
        /// yerinde (kalkanın ucu, flamanın çatalı) kenara taşmasın. Tools/arma_simgeleri.py > SEKILLER ile AYNI. [0] = kare.
        /// </summary>
        static readonly Vector2[] SekilYerlesim =
        {
            new Vector2(1f, 0f), new Vector2(0.84f, -0.045f), new Vector2(0.90f, 0f), new Vector2(0.86f, 0f), new Vector2(0.80f, -0.075f),
            new Vector2(0.80f, 0f), new Vector2(0.86f, 0f),
        };

        /// <summary>Şekilli armanın kontur rengi: zemin renginin (seçilmediyse ana renk) bu kadar siyaha çekilmişi.</summary>
        const float KonturKoyuluk = 0.5f;
        /// <summary>"cerceve" deseninin sırası (Desenler): şekilli armada kare çerçeve yerine şekle uyan çerçeve çizilir.</summary>
        const int DesenCerceve = 11;

        static string[] _simgeAd; static int _simgeAdS;   // dil metni: oyun başında kurulur (Dil.Kur)
        static string[] SimgeAdlari => Dil.Kur(ref _simgeAd, ref _simgeAdS, () => new string[] {
            Dil.L("Scooter"), Dil.L("Bisiklet"), Dil.L("Şimşek"), Dil.L("Roket"), Dil.L("Yıldız"), Dil.L("Taç"), Dil.L("Burger"),
            Dil.L("Pizza dilimi"), Dil.L("Paket"), Dil.L("Kalp"), Dil.L("Yeşil yaprak"), Dil.L("Pati"), Dil.L("Hız okları"), Dil.L("Konum pini"),
            Dil.L("Kanat"), Dil.L("Alev"), Dil.L("Kronometre"), Dil.L("Kahve fincanı"), Dil.L("Dünya"), Dil.L("Kalkan"),
            Dil.L("Kurye çantası"), Dil.L("Zil"), Dil.L("Elmas"), Dil.L("Parlak güneş"), Dil.L("Kâğıt uçak"), Dil.L("Çatal bıçak"), Dil.L("Ev"),
            Dil.L("Motosiklet"), Dil.L("Koli"), Dil.L("Alışveriş torbası"), Dil.L("Dondurma"), Dil.L("Karton bardak"), Dil.L("Donut"),
            Dil.L("Taco"), Dil.L("Suşi"), Dil.L("Anahtar"), Dil.L("Harita"), Dil.L("Pusula"), Dil.L("Kask"), Dil.L("Çam ağacı"),
            Dil.L("Dağ"), Dil.L("Dalga"), Dil.L("Kedi"), Dil.L("Tilki"), Dil.L("Baykuş"), Dil.L("Çapa"), Dil.L("Gezegen"),
            Dil.L("Şimşekli kalkan"),
        });

        static string[] _desenAd; static int _desenAdS;
        static string[] DesenAdlari => Dil.Kur(ref _desenAd, ref _desenAdS, () => new string[] {
            Dil.L("Düz"), Dil.L("Dikey ikiye bölünmüş"), Dil.L("Yatay ikiye bölünmüş"), Dil.L("Çapraz bölünmüş"), Dil.L("Çapraz bant"),
            Dil.L("Dikey şeritler"), Dil.L("Yatay şeritler"), Dil.L("Dama"), Dil.L("Halka"), Dil.L("Dolu daire"), Dil.L("Ok bandı"),
            Dil.L("Çerçeve"),
            Dil.L("Çeyrekli"), Dil.L("Alt yarım daire"), Dil.L("Testere kenar"), Dil.L("Artı bandı"), Dil.L("Çarpı bandı"), Dil.L("Puantiye"),
            Dil.L("İnce çift şerit"), Dil.L("Köşe bandı"), Dil.L("Dalga bandı"), Dil.L("Güneş ışınları"), Dil.L("Üçgen"),
            Dil.L("Eşkenar dörtgen"), Dil.L("Kareli ızgara"), Dil.L("Üst bant"), Dil.L("Çapraz şeritler"), Dil.L("Orta kuşak"),
        });

        static string[] _sekilAd; static int _sekilAdS;
        static string[] SekilAdlari => Dil.Kur(ref _sekilAd, ref _sekilAdS, () => new string[] {
            Dil.L("Köşeli kare"), Dil.L("Kalkan"), Dil.L("Yuvarlak rozet"), Dil.L("Altıgen"), Dil.L("Flama"), Dil.L("Tepeli kalkan"),
            Dil.L("Pul"),
        });

        public static int SimgeSayisi => Simgeler.Length;
        /// <summary>Düz (0) dahil desen sayısı: geçerli desen numaraları 0 .. DesenSayisi - 1.</summary>
        public static int DesenSayisi => Desenler.Length;
        /// <summary>Kare (0) dahil şekil sayısı: geçerli şekil numaraları 0 .. SekilSayisi - 1.</summary>
        public static int SekilSayisi => Sekiller.Length;

        /// <summary>Simgenin etkin dildeki adı; -1 (ya da geçersiz) = "Baş harf".</summary>
        public static string SimgeAdi(int i)
        {
            var adlar = SimgeAdlari;
            return i >= 0 && i < adlar.Length ? adlar[i] : Dil.L("Baş harf");
        }

        public static string DesenAdi(int i)
        {
            var adlar = DesenAdlari;
            return adlar[i > 0 && i < adlar.Length ? i : 0];
        }

        public static string SekilAdi(int i)
        {
            var adlar = SekilAdlari;
            return adlar[i > 0 && i < adlar.Length ? i : 0];
        }

        /// <summary>
        /// Bu arma şekilli mi çizilir (şekil 1.. ve maskesi yüklenebiliyor)? Armayı kare bir çerçeveye oturtan yerler (tabela
        /// logosu) şekilli armada çerçeveyi gizlemek için sorar.
        /// </summary>
        public static bool Sekilli(ArmaVeri v) => SekilMaskesi(v.sekil) != null;

        // ------------------------------------------------------------------ resimler (önbellekli)

        static Texture2D[] simgeDoku, desenDoku, simgeTonDoku;
        static bool[] simgeArandi, desenArandi, simgeTonArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            simgeDoku = null; desenDoku = null; simgeArandi = null; desenArandi = null;
            simgeTonDoku = null; simgeTonArandi = null;
            SekilOnbellekSil();
        }

        /// <summary>Simgenin beyaz + alfa resmi (256 px; simge ortadaki %70'te). -1, geçersiz numara ya da eksik dosya: null.</summary>
        public static Texture2D SimgeDokusu(int i)
        {
            if (i < 0 || i >= Simgeler.Length) return null;
            if (simgeDoku == null) { simgeDoku = new Texture2D[Simgeler.Length]; simgeArandi = new bool[Simgeler.Length]; }
            if (!simgeArandi[i])
            {
                simgeArandi[i] = true;
                simgeDoku[i] = Resources.Load<Texture2D>("UI/Arma/simge_" + Simgeler[i]);
                if (simgeDoku[i] == null) Debug.LogWarning("Arma simgesi bulunamadı: Resources/UI/Arma/simge_" + Simgeler[i] + ".png");
            }
            return simgeDoku[i];
        }

        /// <summary>
        /// Simgenin isteğe bağlı ton maskesi (simge_&lt;kod&gt;_ton.png; simgeyle aynı kutuda, simgenin gölgede kalan bölgeleri):
        /// simgenin üstüne <see cref="TonRengi"/> ile boyanır, simge iki tonlu görünür. Dosya yoksa null (uyarı yazmaz).
        /// </summary>
        public static Texture2D SimgeTonDokusu(int i)
        {
            if (i < 0 || i >= Simgeler.Length) return null;
            if (simgeTonDoku == null) { simgeTonDoku = new Texture2D[Simgeler.Length]; simgeTonArandi = new bool[Simgeler.Length]; }
            if (!simgeTonArandi[i])
            {
                simgeTonArandi[i] = true;
                simgeTonDoku[i] = Resources.Load<Texture2D>("UI/Arma/simge_" + Simgeler[i] + "_ton");
            }
            return simgeTonDoku[i];
        }

        /// <summary>Ton katmanının çarpanı: simge renginin bu kadarı (Tools/arma_simgeleri.py > TON_KATSAYI ile aynı).</summary>
        const float TonKatsayi = 0.78f;

        /// <summary>
        /// Simgenin gölge tonu: simge renginin biraz koyusu (alfa aynı). Simge rengi zaten çok koyuysa koyultmak görünmez;
        /// o zaman aynı oranda açılır.
        /// </summary>
        public static Color TonRengi(Color renk)
        {
            float parlaklik = 0.299f * renk.r + 0.587f * renk.g + 0.114f * renk.b;
            Color ton = parlaklik < 0.25f ? Color.Lerp(renk, Color.white, 1f - TonKatsayi) : renk * TonKatsayi;
            ton.a = renk.a;
            return ton;
        }

        /// <summary>Desenin beyaz + alfa maskesi (256 px kare). 0 (düz), geçersiz numara ya da eksik dosya: null.</summary>
        public static Texture2D DesenDokusu(int i)
        {
            if (i <= 0 || i >= Desenler.Length) return null;
            if (desenDoku == null) { desenDoku = new Texture2D[Desenler.Length]; desenArandi = new bool[Desenler.Length]; }
            if (!desenArandi[i])
            {
                desenArandi[i] = true;
                desenDoku[i] = Resources.Load<Texture2D>("UI/Arma/desen_" + Desenler[i]);
                if (desenDoku[i] == null) Debug.LogWarning("Arma deseni bulunamadı: Resources/UI/Arma/desen_" + Desenler[i] + ".png");
            }
            return desenDoku[i];
        }

        // ------------------------------------------------------------------ şekil dokuları (önbellekli)

        /// <summary>Şekil resimlerinin boyu (px): maske, kontur ve çarpılmış desen dokuları bu boyda üretilir.</summary>
        const int SekilBoy = 256;
        const int TurZemin = 0, TurKontur = 1, TurDesen = 2;   // SekilDokusu'nun katmanı

        static Texture2D[] sekilMaske;   // kaynak PNG'ler (Resources)
        static bool[] sekilArandi;
        static byte[][] sekilAlfa;       // maskenin alfası (desenle çarpmak için bir kez okunur)
        /// <summary>Üretilen dokular: anahtar = katman * 10000 + şekil * 100 + desen.</summary>
        static readonly System.Collections.Generic.Dictionary<int, Texture2D> sekilOnbellek = new System.Collections.Generic.Dictionary<int, Texture2D>();

        static void SekilOnbellekSil()
        {
            foreach (var d in sekilOnbellek.Values)
            {
                if (d == null) continue;
                if (Application.isPlaying) Object.Destroy(d); else Object.DestroyImmediate(d);
            }
            sekilOnbellek.Clear();
            sekilMaske = null; sekilArandi = null; sekilAlfa = null;
        }

        /// <summary>Şeklin beyaz + alfa maskesi (kaynak PNG). 0 (kare), geçersiz numara ya da eksik dosya: null (arma kare çizilir).</summary>
        static Texture2D SekilMaskesi(int i)
        {
            if (i <= 0 || i >= Sekiller.Length) return null;
            if (sekilMaske == null) { sekilMaske = new Texture2D[Sekiller.Length]; sekilArandi = new bool[Sekiller.Length]; sekilAlfa = new byte[Sekiller.Length][]; }
            if (!sekilArandi[i])
            {
                sekilArandi[i] = true;
                sekilMaske[i] = Resources.Load<Texture2D>("UI/Arma/sekil_" + Sekiller[i]);
                if (sekilMaske[i] == null) Debug.LogWarning("Arma şekli bulunamadı: Resources/UI/Arma/sekil_" + Sekiller[i] + ".png");
            }
            return sekilMaske[i];
        }

        /// <summary>
        /// Bir resmin alfa kanalı, SekilBoy × SekilBoy (satırlar alttan üste). Resim "okunabilir" içe aktarılmamış olabilir
        /// (isReadable kapalı): ekran kartında geçici bir dokuya çizilip oradan okunur. Okunamazsa null.
        /// </summary>
        static byte[] AlfaOku(Texture kaynak)
        {
            if (kaynak == null) return null;
            var once = RenderTexture.active;
            var rt = RenderTexture.GetTemporary(SekilBoy, SekilBoy, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear);
            Texture2D oku = null;
            try
            {
                Graphics.Blit(kaynak, rt);
                RenderTexture.active = rt;
                oku = new Texture2D(SekilBoy, SekilBoy, TextureFormat.RGBA32, false, true);
                oku.ReadPixels(new Rect(0, 0, SekilBoy, SekilBoy), 0, 0, false);
                var pik = oku.GetPixels32();
                var alfa = new byte[pik.Length];
                for (int i = 0; i < pik.Length; i++) alfa[i] = pik[i].a;
                return alfa;
            }
            catch (System.Exception ex)
            {
                Debug.LogWarning("Arma şekli: resim okunamadı (" + kaynak.name + "): " + ex.Message);
                return null;
            }
            finally
            {
                RenderTexture.active = once;
                RenderTexture.ReleaseTemporary(rt);
                if (oku != null) Object.Destroy(oku);
            }
        }

        /// <summary>
        /// Şekilli armanın bir katmanı (beyaz + alfa, mip'li: küçük armada da kenar temiz): TurZemin = şeklin maskesi, TurKontur =
        /// kenar çizgisi, TurDesen = desenin şekle kırpılmışı (desen alfası × maske alfası; "cerceve" deseni şekle uyan hazır
        /// çerçeve resminden). Bir kez üretilir, önbellekte durur. Kaynak eksikse null.
        /// </summary>
        static Texture2D SekilDokusu(int tur, int sekil, int desen)
        {
            if (SekilMaskesi(sekil) == null) return null;
            if (tur != TurDesen) desen = 0;
            int anahtar = tur * 10000 + sekil * 100 + desen;
            if (sekilOnbellek.TryGetValue(anahtar, out var hazir) && hazir != null) return hazir;

            byte[] alfa;
            if (tur == TurZemin)
            {
                if (sekilAlfa[sekil] == null) sekilAlfa[sekil] = AlfaOku(sekilMaske[sekil]);
                alfa = sekilAlfa[sekil];
            }
            else if (tur == TurKontur) alfa = AlfaOku(Resources.Load<Texture2D>("UI/Arma/sekil_" + Sekiller[sekil] + "_kontur"));
            else if (desen == DesenCerceve) alfa = AlfaOku(Resources.Load<Texture2D>("UI/Arma/sekil_" + Sekiller[sekil] + "_cerceve"));
            else
            {
                if (sekilAlfa[sekil] == null) sekilAlfa[sekil] = AlfaOku(sekilMaske[sekil]);
                var m = sekilAlfa[sekil];
                var d = AlfaOku(DesenDokusu(desen));
                alfa = null;
                if (m != null && d != null && m.Length == d.Length)
                {
                    alfa = new byte[m.Length];
                    for (int i = 0; i < m.Length; i++) alfa[i] = (byte)((m[i] * d[i] + 127) / 255);
                }
            }
            if (alfa == null || alfa.Length != SekilBoy * SekilBoy) return null;

            var pik = new Color32[alfa.Length];
            for (int i = 0; i < pik.Length; i++) pik[i] = new Color32(255, 255, 255, alfa[i]);
            var doku = new Texture2D(SekilBoy, SekilBoy, TextureFormat.RGBA32, true)
            {
                name = "arma_" + Sekiller[sekil] + "_" + tur + "_" + desen,
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Trilinear,
                hideFlags = HideFlags.HideAndDontSave,
            };
            doku.SetPixels32(pik);
            doku.Apply(true, true);
            sekilOnbellek[anahtar] = doku;
            return doku;
        }

        // ------------------------------------------------------------------ kurulum

        /// <summary>Armanın katmanları ve son boyanan değerler (elemanın userData'sında durur).</summary>
        class Parcalar
        {
            public VisualElement desen, simge;
            public VisualElement simgeTon;   // simgenin içinde (onunla birlikte gizlenir, ölçeklenir): gölge tonu maskesi
            public VisualElement sekilZemin, kontur;   // yalnız şekilli armada görünür (Kur ile kurulanlarda; KurSimge'de yok)
            public bool sekilliydi;                    // son boyamada şekilliydi: kareye dönünce satır içi stiller geri alınır
            public Label harf;
            public bool boyandi;
            public ArmaVeri son;
            public Color sonRenk;
        }

        /// <summary>Armanın zemin rengi (alfa 1): seçilmişse ArmaVeri.zeminRenk, değilse (otomatik) ana renk.</summary>
        public static Color ZeminRengi(ArmaVeri v) => U.A(v.ZeminSecili ? v.zeminRenk : v.ana, 1f);

        /// <summary>Desenin rengi (alfa 1): seçilmişse ArmaVeri.desenRenk, değilse (otomatik) ikincil renk.</summary>
        public static Color DesenRengi(ArmaVeri v) => U.A(v.DesenSecili ? v.desenRenk : v.ikincil, 1f);

        /// <summary>Harfin boyu armanın (ya da simge kutusunun) yüksekliğine oranla.</summary>
        const float HarfOrani = 0.54f;

        /// <summary>
        /// Kare arma kurar (boyutu dışarıdan: style width / height ya da USS). Katmanlar: zemin (ana renk, yuvarlak köşe),
        /// desen (ikincil renkle boyanmış beyaz maske), simge (simgeRenk ile boyanmış beyaz simge) ya da harf (Label).
        /// Harf boyutu armanın boyuna göre kendiliğinden ayarlanır (GeometryChangedEvent). Eleman "arma" sınıfını ve
        /// <paramref name="sinif"/> verilmişse onu alır; kendisi fareyi tutar (U.Tikla ile tıklanabilir), katmanları tutmaz.
        /// </summary>
        public static VisualElement Kur(VisualElement ust, string sinif = null)
        {
            var e = U.El(ust, "arma", sinif);
            e.style.overflow = Overflow.Hidden;   // desen yuvarlak köşeye kırpılır
            e.style.flexShrink = 0;
            var p = new Parcalar();
            // şekilli armanın zemini (şeklin maskesi, ana renkle boyanır) en altta; kontur desenin üstünde, simgenin altında
            p.sekilZemin = Katman(e, "arma-sekil-zemin");
            p.sekilZemin.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
            p.sekilZemin.style.display = DisplayStyle.None;
            p.desen = Katman(e, "arma-desen");
            p.desen.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
            p.kontur = Katman(e, "arma-kontur");
            p.kontur.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
            p.kontur.style.display = DisplayStyle.None;
            Ortak(e, p);
            return e;
        }

        /// <summary>
        /// Yalnız simge / harf (zeminsiz, desensiz): çantadaki basılı arma gibi, zemini sahnede olan yerler için. Eleman
        /// "arma-yalniz-simge" sınıfını ve <paramref name="sinif"/> verilmişse onu alır; BoyaSimge ile boyanır.
        /// </summary>
        public static VisualElement KurSimge(VisualElement ust, string sinif = null)
        {
            var e = U.Gecirgen(ust, "arma-yalniz-simge", sinif);
            Ortak(e, new Parcalar());
            return e;
        }

        static void Ortak(VisualElement e, Parcalar p)
        {
            p.simge = Katman(e, "arma-simge");
            p.simge.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
            // Ton katmanı simge katmanının çocuğu: aynı kutu, aynı sığdırma; simgeye verilen ölçek / gizleme ona da geçer
            p.simgeTon = Katman(p.simge, "arma-simge-ton");
            p.simgeTon.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
            p.simgeTon.style.display = DisplayStyle.None;
            p.harf = U.Kalin(e, "", "arma-harf");
            Doldur(p.harf);
            p.harf.style.marginLeft = p.harf.style.marginRight = p.harf.style.marginTop = p.harf.style.marginBottom = 0f;
            p.harf.style.paddingLeft = p.harf.style.paddingRight = p.harf.style.paddingTop = p.harf.style.paddingBottom = 0f;
            p.harf.style.unityTextAlign = TextAnchor.MiddleCenter;
            p.harf.style.whiteSpace = WhiteSpace.NoWrap;
            p.harf.style.display = DisplayStyle.None;
            p.simge.style.display = DisplayStyle.None;
            e.userData = p;
            var harf = p.harf;
            e.RegisterCallback<GeometryChangedEvent>(ev =>
            {
                float boy = Mathf.Min(ev.newRect.width, ev.newRect.height);
                if (boy > 0f && !float.IsNaN(boy)) harf.style.fontSize = Mathf.Max(6f, boy * HarfOrani);
            });
        }

        static VisualElement Katman(VisualElement ust, string sinif)
        {
            var k = U.Gecirgen(ust, sinif);
            Doldur(k);
            return k;
        }

        static void Doldur(VisualElement k)
        {
            k.style.position = Position.Absolute;
            k.style.left = 0f; k.style.top = 0f; k.style.right = 0f; k.style.bottom = 0f;
        }

        // ------------------------------------------------------------------ boyama

        /// <summary>Kur ile kurulmuş armayı boyar. Veri bir öncekiyle aynıysa dokunmaz (her kare çağrılabilir).</summary>
        public static void Boya(VisualElement arma, ArmaVeri v)
        {
            if (arma == null || !(arma.userData is Parcalar p)) return;
            if (p.boyandi && p.son.Ayni(v)) return;
            p.boyandi = true;
            p.son = v;
            // şekil: maskesi (ve katmanları) hazırsa şekilli; değilse (kare, eksik dosya, KurSimge elemanı) bugünkü kare
            int sekil = p.sekilZemin != null && Sekilli(v) ? v.sekil : 0;
            Texture2D zemin = sekil > 0 ? SekilDokusu(TurZemin, sekil, 0) : null;
            if (zemin == null) sekil = 0;
            SekilStili(arma, p, sekil);
            Color zeminRenk = ZeminRengi(v);   // seçilmediyse ana renk
            if (sekil > 0)
            {
                arma.style.backgroundColor = Color.clear;   // zemin şeklin maskesinden; elemanın kendi (kare) zemini kapalı
                p.sekilZemin.style.backgroundImage = new StyleBackground(zemin);
                p.sekilZemin.style.unityBackgroundImageTintColor = zeminRenk;
                var kontur = SekilDokusu(TurKontur, sekil, 0);
                U.Goster(p.kontur, kontur != null);
                if (kontur != null)
                {
                    p.kontur.style.backgroundImage = new StyleBackground(kontur);
                    p.kontur.style.unityBackgroundImageTintColor = U.A(Color.Lerp(zeminRenk, Color.black, KonturKoyuluk), 1f);
                }
            }
            else U.Zemin(arma, zeminRenk);
            if (p.desen != null)
            {
                var d = sekil > 0 ? (v.desen > 0 && v.desen < Desenler.Length ? SekilDokusu(TurDesen, sekil, v.desen) : null) : DesenDokusu(v.desen);
                U.Goster(p.desen, d != null);
                if (d != null)
                {
                    p.desen.style.backgroundImage = new StyleBackground(d);
                    p.desen.style.unityBackgroundImageTintColor = DesenRengi(v);   // seçilmediyse ikincil renk
                }
            }
            SimgeBoya(p, v, U.A(v.simgeRenk, 1f));
        }

        /// <summary>
        /// Şekilli / kare arasında geçiş: şekilli armada elemanın çerçevesi ve köşe yuvarlaklığı satır içi stille kapatılır (USS'teki
        /// çerçeveler kare armaya göre), şekil katmanları açılır; simge, harf ve armaya sonradan eklenen öbür katmanlar (simge tonu
        /// gibi: şekil katmanları ve desen dışındaki bütün çocuklar) şeklin içine sığacak kadar küçültülüp kaydırılır. Kareye
        /// dönünce hepsi geri alınır (USS yeniden geçerli olur).
        /// </summary>
        static void SekilStili(VisualElement arma, Parcalar p, int sekil)
        {
            bool sekilli = sekil > 0;
            if (!sekilli && !p.sekilliydi) return;   // hiç şekilli olmadı: stillere dokunma
            p.sekilliydi = sekilli;
            U.Goster(p.sekilZemin, sekilli);
            if (!sekilli) U.Goster(p.kontur, false);
            StyleFloat kalinlik = sekilli ? new StyleFloat(0f) : new StyleFloat(StyleKeyword.Null);
            StyleLength yay = sekilli ? new StyleLength(0f) : new StyleLength(StyleKeyword.Null);
            arma.style.borderLeftWidth = kalinlik; arma.style.borderRightWidth = kalinlik;
            arma.style.borderTopWidth = kalinlik; arma.style.borderBottomWidth = kalinlik;
            arma.style.borderTopLeftRadius = yay; arma.style.borderTopRightRadius = yay;
            arma.style.borderBottomLeftRadius = yay; arma.style.borderBottomRightRadius = yay;
            Vector2 yer = sekilli && sekil < SekilYerlesim.Length ? SekilYerlesim[sekil] : new Vector2(1f, 0f);
            StyleScale olcek = sekilli ? new StyleScale(new Scale(new Vector3(yer.x, yer.x, 1f))) : new StyleScale(StyleKeyword.Null);
            StyleTranslate kayma = sekilli ? new StyleTranslate(new Translate(new Length(0f), Length.Percent(yer.y * 100f)))
                                           : new StyleTranslate(StyleKeyword.Null);
            for (int i = 0; i < arma.childCount; i++)
            {
                var k = arma[i];
                if (k == p.sekilZemin || k == p.desen || k == p.kontur) continue;
                k.style.scale = olcek;
                k.style.translate = kayma;
            }
        }

        /// <summary>KurSimge ile kurulmuş elemanı boyar: verinin simgesi (ya da baş harfi), verilen renkle.</summary>
        public static void BoyaSimge(VisualElement el, ArmaVeri v, Color renk)
        {
            if (el == null || !(el.userData is Parcalar p)) return;
            if (p.boyandi && p.son.Ayni(v) && p.sonRenk == renk) return;
            p.boyandi = true;
            p.son = v;
            p.sonRenk = renk;
            SimgeBoya(p, v, renk);
        }

        static void SimgeBoya(Parcalar p, ArmaVeri v, Color renk)
        {
            var s = SimgeDokusu(v.simge);   // -1 ya da eksik resim: baş harf
            U.Goster(p.simge, s != null);
            U.Goster(p.harf, s == null);
            if (s != null)
            {
                p.simge.style.backgroundImage = new StyleBackground(s);
                p.simge.style.unityBackgroundImageTintColor = renk;
                var t = SimgeTonDokusu(v.simge);   // yoksa simge tek renk kalır
                U.Goster(p.simgeTon, t != null);
                if (t != null)
                {
                    p.simgeTon.style.backgroundImage = new StyleBackground(t);
                    p.simgeTon.style.unityBackgroundImageTintColor = TonRengi(renk);
                }
            }
            else
            {
                U.Metin(p.harf, v.Harf);
                U.Renk(p.harf, renk);
            }
        }
    }
}
