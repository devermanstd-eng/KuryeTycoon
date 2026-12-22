using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Bir armanın çizilmesi için gereken her şey (şirketin o anki arması ya da bir kaydınki).</summary>
    public struct ArmaVeri
    {
        public int simge, desen;          // simge -1 = baş harf; desen 0 = düz
        public Color ana, ikincil, simgeRenk;
        public string ad;                 // şirket adı (harf ve marka adı için)

        /// <summary>Şirketin o anki arması (CompanyProfile). Kurulum ekranında seçim yapıldıkça güncellenir.</summary>
        public static ArmaVeri Simdiki => new ArmaVeri
        {
            simge = CompanyProfile.ArmaSimge, desen = CompanyProfile.ArmaDesen,
            ana = CompanyProfile.Primary, ikincil = CompanyProfile.Secondary, simgeRenk = CompanyProfile.ArmaRenk,
            ad = CompanyProfile.Name,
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
                if (d.armaRenk.a > 0.01f) v.simgeRenk = U.A(d.armaRenk, 1f);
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
            simge == o.simge && desen == o.desen && ana == o.ana && ikincil == o.ikincil && simgeRenk == o.simgeRenk && ad == o.ad;
    }

    /// <summary>
    /// Şirket arması (Manor Lords'un sancak düzenleyicisi gibi): ana renkte zemin, üstünde ikincil renkle boyanan desen, ortada
    /// seçilen simge ya da şirketin baş harfi (simgenin üstünde, varsa, biraz koyu boyanan ton maskesi: iki tonlu simge).
    /// Simge ve desen resimleri beyaz + alfa PNG'lerdir (Resources/UI/Arma,
    /// Tools/arma_simgeleri.py üretir); renk -unity-background-image-tint-color ile verilir.
    /// Kullanım: <c>var a = UiArma.Kur(ust, "sinif"); UiArma.Boya(a, ArmaVeri.Simdiki);</c> Boyut ve köşe yuvarlaklığı dışarıdan
    /// (USS sınıfı ya da style.width / height); varsayılan köşe Kurye.uss'teki ".arma" kuralında. Boya her kare çağrılabilir:
    /// veri değişmediyse dokunmaz.
    /// Kayıtlar simge ve desenin SIRA NUMARASINI saklar: listelerin sırasını değiştirme, yenisini sona ekle.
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
        };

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
        });

        public static int SimgeSayisi => Simgeler.Length;
        /// <summary>Düz (0) dahil desen sayısı: geçerli desen numaraları 0 .. DesenSayisi - 1.</summary>
        public static int DesenSayisi => Desenler.Length;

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

        // ------------------------------------------------------------------ resimler (önbellekli)

        static Texture2D[] simgeDoku, desenDoku, simgeTonDoku;
        static bool[] simgeArandi, desenArandi, simgeTonArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            simgeDoku = null; desenDoku = null; simgeArandi = null; desenArandi = null;
            simgeTonDoku = null; simgeTonArandi = null;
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

        // ------------------------------------------------------------------ kurulum

        /// <summary>Armanın katmanları ve son boyanan değerler (elemanın userData'sında durur).</summary>
        class Parcalar
        {
            public VisualElement desen, simge;
            public VisualElement simgeTon;   // simgenin içinde (onunla birlikte gizlenir, ölçeklenir): gölge tonu maskesi
            public Label harf;
            public bool boyandi;
            public ArmaVeri son;
            public Color sonRenk;
        }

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
            p.desen = Katman(e, "arma-desen");
            p.desen.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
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
            U.Zemin(arma, U.A(v.ana, 1f));
            if (p.desen != null)
            {
                var d = DesenDokusu(v.desen);
                U.Goster(p.desen, d != null);
                if (d != null)
                {
                    p.desen.style.backgroundImage = new StyleBackground(d);
                    p.desen.style.unityBackgroundImageTintColor = U.A(v.ikincil, 1f);
                }
            }
            SimgeBoya(p, v, U.A(v.simgeRenk, 1f));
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
