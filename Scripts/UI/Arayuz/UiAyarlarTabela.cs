using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) "← Ana menü" tuşu ve ayar defterindeki kontrollerin küçük kod işleri. Görünüm
    /// AyarlarSahne.uss (klasik) ve AyarlarToon.uss'te; görseller Resources/UI/AyarlarKontrol/ (Tools/ayarlar_kontrol_gorselleri.py).
    ///  • Plaka: "← Ana menü" duvara dört vidayla tutturulmuş, işlemeli eski pirinç isim plakasıdır (tezgâh makinelerinin /
    ///    kasaların üstündeki plakalar gibi: kabartma çift çerçeve, uçlarda kıvrım süslemesi, yarıklı vidalar, yazı alanında
    ///    gravür taraması; yazı kazınmış gibi koyu dolgu + altında ışık yakalayan pah). Sabit durur (ip / zincir yok,
    ///    sallanmaz). Parçalar ayrı öğeler: duvara düşen gölge (tabela_golge), plaka (tabela; 9 dilim, dil ne olursa olsun
    ///    yazısına göre uzar; vidalar ve süslemeler uç dilimlerinde) ve plakanın yüzüne kırpılmış ışık süzmesi (tabela_parlama).
    ///    Fare üstüne gelince: ışık süzmesi plakanın üzerinden soldan sağa bir kez geçer (~0,6 sn), plaka çok hafif kalkar
    ///    (1,5 px yukarı), gölgesi uzar ve koyulaşır, metal aydınlanır (USS: boya çarpanı). Basınca içe basılır (1 px aşağı,
    ///    hafif küçülür, gölge altına girer, metal kararır); bırakınca ana menüye döner. Kendi sesi yok: sabit plaka,
    ///    düğmelerin ortak üstüne gelme / tıklama sesi (GameSounds.ButonSesiBagla) yeter.
    ///    (Sınıf ve dosya adlarındaki "tabela" eski asılı tabelalardan kaldı.)
    ///  • Onay kutularının tiki: Yazici'nin çizdiği düz tik satır içi resim (U.OnayIsareti); defter sayfasında tükenmez kalemle
    ///    atılmış tik (AyarlarKontrol/tik) gösterilsin diye o satır içi resim kaldırılır (USS'teki resim geçer). Yazici öğeleri
    ///    sekme değiştikçe yeniden kurabildiği için ~8/sn bakılır; işlenen işaret "ays-isaret" sınıfını alır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Plakanın kabı (gölge + plaka + ışık süzmesi): kalkma / basılma bunun translate ve scale'i.</summary>
        VisualElement aysTabelaKap, aysTabelaGolge, aysTabelaParlama;
        Button aysTabelaDugme;
        /// <summary>Kalkma: 0 duruyor, 1 fare üstünde (kalkık), −1 basılı. Süzme: ışığın yolu (0 → 1; 1 = bitti, görünmez).</summary>
        float aysTabelaKalk, aysTabelaSuzme = 1f;
        bool aysTabelaUstunde, aysTabelaBasili, aysTabelaYazildi;

        // yerleşim (px; AyarlarSahne.uss ve görsellerle aynı): kalkınca yukarı, basınca aşağı kayma; basınca küçülme
        const float AysTabelaKalkY = 1.5f, AysTabelaBasY = 1f, AysTabelaBasOlcek = 0.015f;
        // gölge (duvarda kalır; ışık üstte, çok az sağda): dururken biraz sol alta, kalkınca uzar ve koyulaşır, basınca altına girer
        const float AysTabelaGolgeX = -1.5f, AysTabelaGolgeY = 4f, AysTabelaGolgeKalkX = -1f, AysTabelaGolgeKalkY = 2.5f;
        const float AysTabelaGolgeOpak = 0.80f, AysTabelaGolgeKalkOpak = 0.20f;
        // ışık süzmesi: süre (sn), görselin USS genişliği (.ays-tabela-parlama), kırpma kabının plakadan içerideliği
        const float AysTabelaSuzmeSure = 0.62f, AysTabelaParlamaEn = 64f, AysTabelaParlamaPay = 1f;

        /// <summary>Üst satıra (ays-ust) "← Ana menü" pirinç plakasını kurar; tıklanınca ana menü.</summary>
        Button AysTabelaKur(VisualElement ust)
        {
            aysTabelaKalk = 0f;
            aysTabelaSuzme = 1f;
            aysTabelaUstunde = aysTabelaBasili = aysTabelaYazildi = false;
            var kap = U.Gecirgen(ust, "ays-tabela-kap");
            aysTabelaKap = kap;
            // sıra = çizim sırası: gölge, plaka (yazısıyla), ışık süzmesi (plakanın yüzüne kırpılmış kabın içinde)
            aysTabelaGolge = U.Gecirgen(kap, "ays-tabela-golge");
            var b = new Button(() => AnaEkranaGec(AnaEkran.Menu)) { text = Dil.L("← Ana menü") };
            b.AddToClassList("ays-tabela");
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            U.Kalinlastir(b);
            kap.Add(b);
            aysTabelaDugme = b;
            var kirp = U.Gecirgen(kap, "ays-tabela-parlama-kap");
            aysTabelaParlama = U.Gecirgen(kirp, "ays-tabela-parlama");
            b.RegisterCallback<PointerEnterEvent>(e =>
            {
                aysTabelaUstunde = true;
                aysTabelaSuzme = 0f;   // ışık her girişte baştan geçer
            });
            b.RegisterCallback<PointerLeaveEvent>(e =>
            {
                aysTabelaUstunde = false;
                aysTabelaBasili = false;
            });
            b.RegisterCallback<PointerDownEvent>(e =>
            {
                if (e.button != 0) return;
                aysTabelaBasili = true;
            }, TrickleDown.TrickleDown);
            b.RegisterCallback<PointerUpEvent>(e => aysTabelaBasili = false, TrickleDown.TrickleDown);
            b.RegisterCallback<PointerCaptureOutEvent>(e => aysTabelaBasili = false);
            kap.schedule.Execute(AysTabelaAdim).Every(0);   // her ekran karesinde (durgunken hemen döner)
            return b;
        }

        /// <summary>Her ekran karesinde: kalkma hedefine yumuşak gider (fare üstünde 1, basılı −1, yoksa 0), ışık süzmesi
        /// yolunu tamamlar; ikisi de yerindeyse hiçbir şey yazmaz.</summary>
        void AysTabelaAdim()
        {
            if (aysTabelaKap == null) return;
            float hedef = aysTabelaBasili ? -1f : aysTabelaUstunde ? 1f : 0f;
            bool kalkDurgun = Mathf.Abs(aysTabelaKalk - hedef) < 0.004f;
            bool suzmeDurgun = aysTabelaSuzme >= 1f;
            if (kalkDurgun && suzmeDurgun)
            {
                if (aysTabelaKalk != hedef || !aysTabelaYazildi)
                {
                    aysTabelaKalk = hedef;
                    AysTabelaYaz();
                }
                return;
            }
            float dt = Mathf.Clamp(Time.unscaledDeltaTime, 0.001f, 0.05f);
            // kalkma: basınca hızlı (parmak), kalkarken / inerken yumuşak
            aysTabelaKalk = Mathf.Lerp(aysTabelaKalk, hedef, 1f - Mathf.Exp(-dt * (aysTabelaBasili ? 32f : 13f)));
            if (!suzmeDurgun) aysTabelaSuzme = Mathf.Min(1f, aysTabelaSuzme + dt / AysTabelaSuzmeSure);
            AysTabelaYaz();
        }

        /// <summary>Kalkmayı ve ışık süzmesini öğelere yazar: kap kalkınca yukarı, basınca aşağı kayar ve hafif küçülür; gölge
        /// duvarda kalır (kabın kayması geri alınır), kalkınca sol alta uzar ve koyulaşır, basınca plakanın altına girer; ışık
        /// bandı plakanın solundan sağına kayar, başta ve sonda söner.</summary>
        void AysTabelaYaz()
        {
            if (aysTabelaKap == null) return;
            aysTabelaYazildi = true;
            float k = aysTabelaKalk;
            float kapY = k > 0f ? -AysTabelaKalkY * k : -AysTabelaBasY * k;
            float olcek = k < 0f ? 1f + AysTabelaBasOlcek * k : 1f;
            aysTabelaKap.style.translate = new Translate(0f, kapY);
            aysTabelaKap.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
            if (aysTabelaGolge != null)
            {
                aysTabelaGolge.style.translate = new Translate(AysTabelaGolgeX + AysTabelaGolgeKalkX * k, AysTabelaGolgeY + AysTabelaGolgeKalkY * k - kapY);
                aysTabelaGolge.style.opacity = Mathf.Clamp01(AysTabelaGolgeOpak + AysTabelaGolgeKalkOpak * k);
            }
            if (aysTabelaParlama == null) return;
            float p = aysTabelaSuzme;
            if (p >= 1f)
            {
                aysTabelaParlama.style.opacity = 0f;
                return;
            }
            float en = aysTabelaDugme != null ? aysTabelaDugme.layout.width : float.NaN;
            if (float.IsNaN(en) || en < 2f) en = 176f;
            en -= 2f * AysTabelaParlamaPay;                       // kırpma kabının genişliği
            float yol = p * p * (3f - 2f * p);                    // yavaş başlar, yavaş biter
            aysTabelaParlama.style.translate = new Translate(Mathf.Lerp(-AysTabelaParlamaEn, en, yol), 0f);
            aysTabelaParlama.style.opacity = Mathf.Pow(Mathf.Sin(Mathf.PI * p), 0.6f);
        }

        /// <summary>~8/sn (Ayarlar açıkken): onay işaretlerinin satır içi tik resmini kaldırır (defterde tükenmez tik USS'ten).</summary>
        void AysKontrolHazirla()
        {
            if (aysKok == null || anaEkran != AnaEkran.Ayarlar || amAyarKaydir == null) return;
            amAyarKaydir.Query<VisualElement>(className: "onay-isaret").ForEach(e =>
            {
                if (e.ClassListContains("ays-isaret")) return;
                e.AddToClassList("ays-isaret");
                e.style.backgroundImage = StyleKeyword.Null;
                e.style.unityBackgroundImageTintColor = StyleKeyword.Null;
            });
        }
    }
}
