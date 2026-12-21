using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Garaj ana menüsünün düzeni (UiAnaMenu.cs > AnaMenuKur, yalnız amGaraj iken; görünüm AnaMenu.uss > "ag-" sınıfları).
    /// Eski koyu kutu panel yerine kutusuz, ince bir sütun: logonun altında iki yanında pirinç çizgili slogan; sütunun arkasında
    /// kutu değil, sahneye yumuşakça karışan koyu bir gölge (parıltı dokusu koyu boyanır). Kepengin düz yüzeyi sütunun zemini olur,
    /// raflar, bisiklet ve mont açıkta kalır.
    ///  • "Devam et": sıcak altın ana düğme; solda son oyunun arması (UiArma), yanında
    ///    "şirket · gün · yuva", sağda ok. Arkasında yavaşça nefes alan sıcak ışık.
    ///  • Gruplar ince çizgilerle ayrılır: oyna (Kayıtlar / Yeni oyun) · koleksiyon (Tecrübe, Ödül duvarı) · sistem (Ayarlar, Çıkış).
    ///    Satırlar yazı düğmesi: simge, ad, sağda soluk ayrıntı (tecrübe puanı ve yuvası) ya da "yeni" sayısı rozeti. Üstüne
    ///    gelince sıcak zemin, solda altın çizgi uzar, ad ve simge hafif kayar, sağda ok belirir. Çıkış küçük ve soluk; üstüne
    ///    gelince kırmızımsı. Kayıt yoksa "Devam et" gizlenir ve "Kayıtlar / Yeni oyun" birincil görünür.
    ///  • İpucu: sol altta duvara bantlanmış yapışkan not kâğıdı (hafif eğik; üstüne gelince düzelir). Dar ekranda sütunun altına iner.
    ///  • Son oyun: sağ altta cam kart; üstte şirket renginde şerit, ad, gün ve oyun tarihi, kasa (eksideyse kırmızı).
    ///  • Açılışta öğeler sırayla, yumuşakça aşağıdan belirir (ag-gizli sınıfı sırayla kalkar; geçişler USS'te).
    ///  • Klavye: ↑ / ↓ (W / S) satırlar arasında gezer, Enter / Boşluk seçer (GameUI.OnGUI → AnaMenuTus). Fare oynayınca
    ///    klavye vurgusu kalkar; fare bir satıra gelince klavye oradan devam eder.
    /// Düğmelerin işleri, metinleri ve sırası eski menüyle aynı; sesler GameSounds.ButonSesiBagla'dan (Button oldukları için).
    /// </summary>
    public partial class GameUI
    {
        VisualElement agOrta, agDevamKap, agDevamIsik, agDevamCip;
        Label agTecrubeDetay, agOdulRozet, agSonGun, agSonKasa;
        Button agKayitlar;
        readonly List<Button> agSira = new List<Button>();
        readonly List<System.Action> agIsler = new List<System.Action>();
        readonly List<VisualElement> agGirisler = new List<VisualElement>();
        int agOdak = -1;
        bool agKlavye, agDar;

        /// <summary>Altın düğme ve rozet için varsayılan renkler (kayıt yoksa ya da renk okunamazsa).</summary>
        static readonly Color AgVarsayilanAna = new Color(0.94f, 0.48f, 0.10f), AgVarsayilanIkinci = new Color(1f, 0.95f, 0.85f);

        /// <summary>
        /// AnaMenuKur'dan (amGaraj iken; garaj katmanları kurulduktan sonra): logo, slogan, sütun, ipucu notu, sürüm ve son oyun
        /// kartı. İlk açılış ısıtması yazısını döndürür (zamanlaması AnaMenuKur'da, iki görünümde ortak).
        /// </summary>
        Label AgMenuKur(Texture2D logoDoku)
        {
            agToonSimgeler = amMenu != null && amMenu.ClassListContains("am-toon");   // dil:yok
            agSira.Clear();
            agIsler.Clear();
            agGirisler.Clear();
            agOdak = -1;
            agKlavye = false;
            agDar = false;

            agOrta = U.Gecirgen(amMenu, "anamenu-orta", "ag-orta");
            // Gövde: en altta yumuşak koyu gölge (kutu yok; logonun da altında kalsın diye ilk eleman), logo, slogan, hata, sütun
            var govde = U.Gecirgen(agOrta, "ag-govde");
            var golge = U.Gecirgen(govde, "ag-golge");
            golge.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            golge.AddToClassList("ag-gir");
            agGirisler.Add(golge);   // ilk belirir: menü koyu zeminin üstüne gelir
            // Logo (görseli yoksa yazı logo)
            amLogoKap = amLogoResim = amLogoParilti = null;
            if (logoDoku != null)
            {
                amLogoKap = U.Gecirgen(govde, "am-logo-kap", "ag-gir");
                amLogoParilti = U.Gecirgen(amLogoKap, "am-logo-parilti");
                amLogoParilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
                amLogoResim = U.Gecirgen(amLogoKap, "am-logo");
                amLogoResim.style.backgroundImage = new StyleBackground(logoDoku);
                agGirisler.Add(amLogoKap);
            }
            else
            {
                var yaziLogo = U.Gecirgen(govde, "ag-yazi-logo", "ag-gir");
                U.Kalin(yaziLogo, "ORDER", "anamenu-logo-ust");     // dil:yok (oyunun adı)
                U.Kalin(yaziLogo, "PLEASE!", "anamenu-logo");       // dil:yok
                agGirisler.Add(yaziLogo);
            }

            var slogan = U.Gecirgen(govde, "ag-slogan", "ag-gir");
            U.Gecirgen(slogan, "ag-slogan-cizgi");
            U.Yazi(slogan, Dil.L("Kendi kurye şirketini kur, faturaları öde, şehrin en büyüğü ol."), "ag-slogan-yazi");
            U.Gecirgen(slogan, "ag-slogan-cizgi");
            agGirisler.Add(slogan);
            amHata = U.Yazi(govde, "", "kurulum-hata", "anamenu-hata", "ag-hata");

            var sutun = U.Gecirgen(govde, "ag-sutun");
            amDevamSerit = null;
            amDevam = AgDevamKur(sutun);
            agGirisler.Add(agDevamKap);

            // 1) oyna
            var oyna = U.Gecirgen(sutun, "ag-grup", "ag-gir");
            agKayitlar = AgSatir(oyna, Icons.Kind.Save, Dil.L("Kayıtlar / Yeni oyun"), () => { if (MasaTikSerbest()) AnaEkranaGec(AnaEkran.Kayitlar); }, out _);
            agGirisler.Add(oyna);
            // 2) koleksiyon: tecrübe (rozet panosu, en son oynanan yuvanınki) ve ödül duvarı (u189)
            var koleksiyon = U.Gecirgen(sutun, "ag-grup", "ag-gir");
            U.Gecirgen(koleksiyon, "ag-ayrac");
            amTecrube = AgSatir(koleksiyon, Icons.Kind.Star, Dil.L("Tecrübe"), () =>
            {
                if (!MasaTikSerbest()) return;
                panoAcik = true;
                panoSifirlaOnay = false;
            }, out agTecrubeDetay);
            amOdul = AgSatir(koleksiyon, Icons.Kind.Flag, Dil.L("Ödül duvarı"), () => { if (MasaTikSerbest()) OdulDuvariAc(); }, out _);
            agOdulRozet = U.Kalin(null, "", "ag-rozet");
            amOdul.Insert(amOdul.IndexOf(amOdul.Q(className: "ag-satir-ok")), agOdulRozet);   // okun soluna
            U.Goster(agOdulRozet, false);
            agGirisler.Add(koleksiyon);
            // 3) sistem
            var sistem = U.Gecirgen(sutun, "ag-grup", "ag-gir");
            U.Gecirgen(sistem, "ag-ayrac");
            AgSatir(sistem, Icons.Kind.Settings, Dil.L("Ayarlar"), () => { if (MasaTikSerbest()) AnaEkranaGec(AnaEkran.Ayarlar); }, out _);
            AgSatir(sistem, Icons.Kind.Close, Dil.L("Çıkış"), () => { if (MasaTikSerbest()) OyundanCik(); }, out _, "ag-sessiz");
            agGirisler.Add(sistem);

            // u146: ilk açılışta (önbellek boş) bina modelleri hazırlanırken ilerleme sütunun altında
            var isitYazi = U.Yazi(agOrta, "", "anamenu-isitma");

            // İpucu: sol altta yapışkan not (gölge, kâğıt, bant; sonra eski ipucu kartının içeriği). 21.12: kâğıt ve bant sahnenin
            // kâğıtlarıyla aynı dokuda, yazı el yazısı, akşam / gece sahneyle kararır (UiAnaMenuIpucuNot.cs)
            amIpucu = U.El(amMenu, "am-ipucu", "ag-not", "ag-gir");
            U.Gecirgen(amIpucu, "ag-not-golge");
            var notKagit = U.Gecirgen(amIpucu, "ag-not-kagit");
            var notBant = U.Gecirgen(amIpucu, "ag-not-bant");
            AmIpucuIcerikKur();
            AgNotKur(notKagit, notBant);
            agGirisler.Add(amIpucu);

            // Sol altta kısa sürüm, sağ altta son oyun
            agGirisler.Add(U.Yazi(amMenu, "Order Please · " + KisaSurum(DebugReport.CodeVersion), "anamenu-surum", "ag-gir"));   // dil:yok
            amSon = U.Gecirgen(amMenu, "am-son", "ag-son", "ag-gir");
            amSonSerit = U.Gecirgen(amSon, "am-son-serit");
            var sonYazilar = U.Gecirgen(amSon, "am-son-yazilar");
            U.Kalin(sonYazilar, Dil.L("SON OYUN"), "am-son-etiket");
            amSonAd = U.Kalin(sonYazilar, "", "am-son-ad");
            amSonAlt = null;
            agSonGun = AgSonBilgi(sonYazilar, Icons.Kind.Calendar);
            agSonKasa = AgSonBilgi(sonYazilar, Icons.Kind.Coins);
            U.Kalinlastir(agSonKasa);
            amSonImza = null;
            U.Goster(amSon, false);
            agGirisler.Add(amSon);

            // Klavye vurgusu: fare oynayınca kalkar
            amMenu.RegisterCallback<PointerMoveEvent>(_ => { if (agKlavye) AgKlavyeKip(false); });

            // Açılış: öğeler sırayla belirir
            for (int i = 0; i < agGirisler.Count; i++)
            {
                var e = agGirisler[i];
                e.AddToClassList("ag-gizli");
                e.schedule.Execute(() => e.RemoveFromClassList("ag-gizli")).StartingIn(90 + i * 70);
            }
            return isitYazi;
        }

        /// <summary>Kutusuz düğme (Button.ag-dg): odak almaz, tıklama üst elemana geçmez; "dg" / "gs-dg" sınıfı yok.</summary>
        static Button AgDugme(VisualElement ust, System.Action tik, params string[] siniflar)
        {
            var b = new Button(tik) { text = "" };
            b.AddToClassList("ag-dg");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) b.AddToClassList(s);
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            ust?.Add(b);
            return b;
        }

        /// <summary>Menü satırı: solda altın çizgi (üstüne gelince uzar), simge, ad, esnek boşluk, soluk ayrıntı, ok.</summary>
        Button AgSatir(VisualElement ust, Icons.Kind simge, string ad, System.Action tik, out Label detay, params string[] ek)
        {
            var b = AgDugme(ust, tik, ek);
            b.AddToClassList("ag-satir");
            U.Gecirgen(b, "ag-satir-cizgi");
            AgToonSimge(U.Simge(b, simge, Color.white, 0f, "ag-satir-simge"), simge);
            U.Kalin(b, ad, "ag-satir-ad");
            U.Gecirgen(b, "ag-esnek");
            detay = U.Yazi(b, "", "ag-satir-detay");
            U.Gecirgen(b, "ag-satir-ok");
            AgSiraEkle(b, tik);
            return b;
        }

        /// <summary>"Devam et": altın ana düğme (şirket rozeti, yazılar, ok); arkasında nefes alan sıcak ışık.</summary>
        KurVurgu AgDevamKur(VisualElement ust)
        {
            agDevamKap = U.Gecirgen(ust, "ag-devam-kap", "ag-gir");
            agDevamIsik = U.Gecirgen(agDevamKap, "ag-devam-isik");
            agDevamIsik.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            var b = AgDugme(agDevamKap, AnaMenuDevam, "ag-devam");
            // u245 toon menüde düz sarı (altın geçiş dokusu yok; AnaMenuToon.uss rengi verir)
            if (!(amGaraj && AnaMenuGaraj.ToonEtkin && AnaMenuGorselleri.ToonStil != null)) b.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.AltinGecis);
            agDevamCip = UiArma.Kur(b, "ag-cip");   // son oyunun arması (AgMenuYaz boyar)
            agDevamCip.pickingMode = PickingMode.Ignore;
            var yazilar = U.Gecirgen(b, "ag-devam-yazilar");
            var v = new KurVurgu { d = b };
            v.yazi = U.Kalin(yazilar, Dil.L("Devam et"), "ag-devam-yazi");
            v.alt = U.Yazi(yazilar, "", "ag-devam-alt");
            U.Gecirgen(b, "ag-ok");
            AgSiraEkle(b, AnaMenuDevam);
            return v;
        }

        static Label AgSonBilgi(VisualElement ust, Icons.Kind simge)
        {
            var s = U.Gecirgen(ust, "ag-son-bilgi");
            AgToonSimge(U.Simge(s, simge, Color.white, 0f, "ag-son-simge"), simge);
            return U.Yazi(s, "", "ag-son-yazi");
        }

        /// <summary>u259: toon garajda menünün simgeleri logodaki gibi oyuncak görünümlü renkli resimler
        /// (Resources/UI/AnaMenuToon/Simgeler/&lt;ad&gt;.png; Tools/menu_simgeleri.py çizer). Resmi yoksa eski simge kalır.
        /// u262: Ödül duvarı kupa, Çıkış acil çıkıştaki koşan adam.</summary>
        static bool agToonSimgeler;
        static readonly Dictionary<Icons.Kind, string> AgToonSimgeAd = new Dictionary<Icons.Kind, string>
        {
            { Icons.Kind.Save, "kayit" }, { Icons.Kind.Star, "yildiz" }, { Icons.Kind.Flag, "kupa" },   // dil:yok
            { Icons.Kind.Settings, "ayar" }, { Icons.Kind.Close, "kos" }, { Icons.Kind.Calendar, "takvim" },   // dil:yok
            { Icons.Kind.Coins, "para" },   // dil:yok
        };

        static void AgToonSimge(VisualElement e, Icons.Kind k)
        {
            if (!agToonSimgeler || e == null || !AgToonSimgeAd.TryGetValue(k, out var ad)) return;
            var t = Resources.Load<Texture2D>("UI/AnaMenuToon/Simgeler/" + ad);   // dil:yok
            if (t == null) return;
            e.style.backgroundImage = new StyleBackground(t);
            e.style.unityBackgroundImageTintColor = Color.white;
            e.AddToClassList("ag-toon-simge");
        }

        void AgSiraEkle(Button b, System.Action tik)
        {
            int i = agSira.Count;
            agSira.Add(b);
            agIsler.Add(tik);
            b.RegisterCallback<PointerEnterEvent>(_ => AgOdakYap(i));   // klavye fareyle gelinen satırdan devam etsin
        }

        // ------------------------------------------------------------------ her kare (AnaMenuYaz / SonOyunYaz / AmBoyutla / AnaMenuCanlandir)

        /// <summary>AnaMenuYaz'dan: Devam et'in şirket rozeti, birincil satır (kayıt yoksa), tecrübe ayrıntısı, ödül duvarı rozeti.</summary>
        void AgMenuYaz(int slot)
        {
            var sd = slot >= 0 ? slotSaves[slot] : null;
            if (sd != null && agDevamCip != null)
            {
                // Kaydın kendi arması; rengi yazılmamış çok eski kayıtta menünün sıcak turuncusu (değişmediyse Boya dokunmaz)
                UiArma.Boya(agDevamCip, ArmaVeri.Kayittan(sd, AgVarsayilanAna, AgVarsayilanIkinci));
            }
            agKayitlar?.EnableInClassList("ag-birincil", sd == null);

            long puan = Tecrube.Veri.puan;
            if (agTecrubeDetay != null)
                U.Metin(agTecrubeDetay, puan > 0 ? Dil.F("{0} puan", puan) + " · " + Dil.F("{0}. yuva", Tecrube.Yuva + 1)   // dil:yok (ayraç)
                                                 : Dil.F("{0}. yuva", Tecrube.Yuva + 1));
            if (agOdulRozet != null)
            {
                int yeni = UstalikAlbumu.YeniSayisi;
                U.Goster(agOdulRozet, yeni > 0);
                if (yeni > 0) U.Metin(agOdulRozet, yeni.ToString());   // dil:yok
            }
        }

        /// <summary>SonOyunYaz'dan (imza değişince): gün ve oyun tarihi, kasa (eksideyse kırmızı).</summary>
        void AgSonYaz(SaveData sd)
        {
            if (agSonGun == null || sd == null) return;
            U.Metin(agSonGun, Dil.F("{0}. gün", sd.companyDay) + " · " + KayitTarihi(sd));   // dil:yok (ayraç)
            bool ekside = sd.economy != null && sd.economy.money < 0;
            U.Metin(agSonKasa, sd.economy != null ? Ft(sd.economy.money) : "?");   // dil:yok
            agSonKasa.EnableInClassList("eksi", ekside);
            agSonKasa.EnableInClassList("altin", !ekside);
        }

        /// <summary>
        /// AmBoyutla'dan: dar ekranda (sütun ile sol alttaki not çakışır) not sütunun altına iner. Logonun yüksekliği için
        /// sütunun ve notun kapladığı yeri döndürür.
        /// </summary>
        float AgBoyutla(float w)
        {
            bool dar = w < 1180f;
            if (amIpucu != null && agOrta != null && dar != agDar)
            {
                agDar = dar;
                if (dar) agOrta.Add(amIpucu);
                else amMenu.Insert(amMenu.IndexOf(agOrta) + 1, amIpucu);
                amIpucu.EnableInClassList("ag-not-dar", dar);
            }
            return agDar ? 640f : 500f;
        }

        /// <summary>AnaMenuCanlandir'dan: Devam et'in arkasındaki sıcak ışık yavaşça nefes alır.</summary>
        void AgCanlandir(float t)
        {
            if (agDevamIsik != null)
                agDevamIsik.style.opacity = 0.13f + 0.06f * Mathf.Sin(t * (2f * Mathf.PI / 3.6f));   // parlama yarıya indi (0,26 ± 0,12 idi)
        }

        // ------------------------------------------------------------------ klavye (GameUI.OnGUI'den; yalnız garaj ana menüsünde)

        /// <summary>↑ / ↓ (W / S) gezinir, Enter / Boşluk seçer. Kullanıldıysa true (olay tüketilir).</summary>
        bool AnaMenuTus(KeyCode k)
        {
            if (amMenu == null || !amGaraj || anaEkran != AnaEkran.Menu || panoAcik || odulDuvariAcik || agSira.Count == 0) return false;
            int yon = k == KeyCode.UpArrow || k == KeyCode.W ? -1 : k == KeyCode.DownArrow || k == KeyCode.S ? 1 : 0;
            if (yon != 0)
            {
                int i = agKlavye && agOdak >= 0 ? agOdak : (yon > 0 ? -1 : agSira.Count);
                for (int n = 0; n < agSira.Count; n++)
                {
                    i = (i + yon + agSira.Count) % agSira.Count;
                    if (AgGorunur(agSira[i])) break;
                }
                AgOdakYap(i);
                AgKlavyeKip(true);
                return true;
            }
            if (k == KeyCode.Return || k == KeyCode.KeypadEnter || k == KeyCode.Space)
            {
                if (!agKlavye || agOdak < 0 || agOdak >= agSira.Count || !AgGorunur(agSira[agOdak])) return false;
                agSira[agOdak].AddToClassList("basildi");   // kısa basılma görüntüsü
                var b = agSira[agOdak];
                b.schedule.Execute(() => b.RemoveFromClassList("basildi")).StartingIn(140);
                GameSounds.Play(Sfx.Tik);
                agIsler[agOdak]?.Invoke();
                return true;
            }
            return false;
        }

        void AgOdakYap(int i)
        {
            agOdak = i;
            for (int n = 0; n < agSira.Count; n++) agSira[n].EnableInClassList("odak", n == i);
        }

        void AgKlavyeKip(bool acik)
        {
            if (agKlavye == acik || amMenu == null) return;
            agKlavye = acik;
            amMenu.EnableInClassList("ag-klavye", acik);
        }

        /// <summary>Eleman ve ana menüye kadar üstleri görünür mü (gizli "Devam et" atlanır).</summary>
        bool AgGorunur(VisualElement e)
        {
            for (var v = e; v != null && v != amMenu; v = v.parent)
                if (!U.Gorunur(v)) return false;
            return e != null;
        }

        /// <summary>AnaMenuKaldir'dan.</summary>
        void AgSifirla()
        {
            agOrta = agDevamKap = agDevamIsik = agDevamCip = null;
            agTecrubeDetay = agOdulRozet = agSonGun = agSonKasa = null;
            agKayitlar = null;
            agSira.Clear();
            agIsler.Clear();
            agGirisler.Clear();
            agOdak = -1;
            agKlavye = agDar = false;
        }
    }
}
