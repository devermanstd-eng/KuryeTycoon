using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// UI Toolkit kökü. Oyun içindeki bütün ekranlar ve haritanın üstündeki yazılar (etiketler, uçan yazılar, şehir etkinliği:
    /// UiHaritaEtiketleri.cs) UI Toolkit'te; OnGUI'de yalnız klavye/fare girişi kaldı. Kurulum ekranı ayrı belgede (UiKurulum.cs).
    ///  • UIDocument ve PanelSettings çalışma anında kurulur (sahneye bir şey eklemek gerekmez).
    ///  • Ölçek IMGUI ile aynı (GameUI.uiScale): iki sistemin koordinatları birebir aynı, dikdörtgenler karşılaştırılabilir.
    ///  • Katmanlar: (uiKok'un altında) harita efektleri: hava, gece/gündüz, harita katmanı (UiHaritaKatmani.cs) ·
    ///    hud (en altta harita yazıları; üst çubuk, sol menü, harita araçları, olaylar, durum kartları, lejant) · pencere (pencere, kurye telefonu,
    ///    bina kartı) · üst (bildirimler, rehber, büyük kurye kartı, en üstte olay kartı / Esc menüsü / onay) · ipucu.
    ///  • Harita farenin UI Toolkit elemanının üstünde olup olmadığını <see cref="UiUzerinde"/> ile sorar.
    ///  • Değerler 8 Hz'de yenilenir (hız düğmeleri her karede); ağaç bir kez kurulur.
    /// Kural: yeni arayüz UI Toolkit ile yazılır; OnGUI'ye yeni çizim eklenmez (bkz. KURULUM.md).
    /// </summary>
    public partial class GameUI
    {
        UIDocument uiDoc;
        PanelSettings uiPanel;
        VisualElement uiKok, katHud, katPencere, katTel, katUst, katIpucu, uiHaritaBosluk;
        Label uiIpucu;
        bool uiHazir;
        float uiTikZamani;

        /// <summary>UI Toolkit'e taşınan pencere sekmeleri. Burada olmayan sekmenin içi hâlâ IMGUI ile çizilir.</summary>
        readonly Dictionary<Tab, UiSekme> uiSekmeler = new Dictionary<Tab, UiSekme>();

        /// <summary>Bir pencere sekmesinin UI Toolkit hali: ağacı bir kez kurar, açıkken yenilenir.</summary>
        abstract class UiSekme
        {
            protected GameUI ui;
            public VisualElement kok;
            public void Baslat(GameUI g)
            {
                ui = g;
                kok = new VisualElement();
                kok.AddToClassList("sekme-icerik");
                if (sabit) kok.AddToClassList("k-govde");
                Kur();
            }
            protected abstract void Kur();
            /// <summary>Sekmenin kaymayan üst kısmı (filtreler, sıralama): pencerede kaydırılan alanın üstünde durur. Yoksa null.</summary>
            public VisualElement ust;
            protected VisualElement Ust()
            {
                if (ust == null) { ust = new VisualElement(); ust.AddToClassList("sekme-ust"); }
                return ust;
            }
            /// <summary>Krem (Krem/KremBilesen.cs): sekme pencerenin gövdesini doldurur, dıştaki kaydırma alanına konmaz.</summary>
            public bool sabit;
            /// <summary>Krem: başlıkta kapat düğmesinin solundaki alan ve sekme şeridinin yerindeki alt sekmeler. Yoksa null.</summary>
            public VisualElement sag, basSekme;
            /// <summary>Krem: sekmenin kayan listesi (test botu kaydırır). Yoksa null.</summary>
            public virtual ScrollView AnaKaydir => null;
            /// <summary>Sekme açıkken 8 Hz'de çağrılır.</summary>
            public abstract void Yenile();
            /// <summary>Sekme her açıldığında.</summary>
            public virtual void Acildi() { }
        }

        /// <summary>Arayüz ölçeği: ekran yüksekliği 900'e göre × oyuncunun seçtiği boyut (OnGUI ile ortak).</summary>
        float UiOlcek() => Mathf.Clamp(Mathf.Clamp(Screen.height / 900f, 0.8f, 2f) * UiSizeFactor, 0.7f, 2.4f);

        /// <summary>Arayüz (UI Toolkit) kuruldu. Eski IMGUI arayüzü (F8) kaldırıldı; kurulamazsa OnGUI nedenini yazar.</summary>
        bool UiAktif => uiHazir;

        bool UiSerbest =>
            (EventManager.I == null || EventManager.I.Current == null) && !pauseMenuOpen && !ConfirmOpen && !BigCardOpen && !faturaKagidiAcik;

        /// <summary>Update'ten: kurulum, ölçek, görünürlük ve yenileme.</summary>
        void UiGuncelle()
        {
            bool basladi = GameBootstrap.I != null && GameBootstrap.I.Started;
            // Palet (U.*) HUD v2 açıkken açık temaya bakar: oyun içinde de, ana menü / kurulum ekranında da (u104)
            U.Krem = basladi && OyunKrem;   // krem görünüm (UiOyunKrem.cs): açık palet, lacivert toon yerine
            U.Toon = basladi && OyunToon && !U.Krem;   // toon turu (deneme): oyun içi arayüz toon paletle (UiOyunToon.cs)
            U.Acik = HudV2 && !U.Toon;
            if (!uiHazir)
            {
                if (!basladi || uiKurulamadi) return;
                try { UiKur(); }
                catch (Exception ex)
                {
                    // Kurulamadıysa OnGUI nedenini ekrana yazar (eski IMGUI arayüzü artık yok)
                    uiKurulamadi = true;
                    Debug.LogException(ex);
                    if (uiDoc != null) uiDoc.gameObject.SetActive(false);
                    return;
                }
                if (!uiHazir) return;
            }

            UiYaziTuraGuncelle();
            UiEfektGuncelle();
            float s = UiOlcek();
            uiScale = s;
            if (Mathf.Abs(uiPanel.scale - s) > 0.0005f) uiPanel.scale = s;

            bool goster = basladi && !fotoModu;
            U.Goster(uiKok, goster);
            if (!goster) { U.Goster(uiIpucu, false); return; }
            // Ortadaki kutu açıkken alttaki çubuklar ve pencere tıklanmaz; üst katman (kutular, bildirimler, rehber) açık kalır
            bool serbest = UiSerbest;
            if (katHud.enabledSelf != serbest) { katHud.SetEnabled(serbest); katPencere.SetEnabled(serbest); katTel.SetEnabled(serbest); }
            if (!serbest && !(BigCardOpen && UiAcikModal == UiModalTur.Yok)) U.Goster(uiIpucu, false);

            float t = Time.unscaledTime;
            bool agir = t >= uiTikZamani;
            if (agir) { uiTikZamani = t + 0.125f; IpucuDenetle(); }
            try
            {
                if (hudV2Uygulanan != HudV2) HudV2Uygula();   // Ayarlar > Arayüz görünümü değişti (UiHudV2.cs)
                OyunToonYenile();   // toon stili açıldı / kapandı (UiOyunToon.cs)
                UiUstYenile(agir);
                UiDockYenile(agir);
                UiHudV2Yenile(agir);
                UiPencereYenile(agir);
                UiAgacYenile();
                UiHaritaYenile(agir);
                UiOlaylarYenile(agir);
                UiHedefYenile(agir);
                UiBildirimYenile();
                UiRehberYenile();
            }
            catch (Exception ex) { UiHata(Dil.L("çubuklar ve pencere"), ex); }
            // Haritaya bağlı kartlar ayrı ayrı: birinde hata olursa o kart kapanır, olay kartı ve Esc menüsü çalışmaya devam eder
            try { UiTelefonYenile(agir); }   // kayma ve harita her karede
            catch (Exception ex) { UiHata(Dil.L("kurye telefonu"), ex); popupCourier = null; if (telKok != null) U.Goster(telKok, false); }
            try { UiBinaKartiYenile(agir); }
            catch (Exception ex) { UiHata(Dil.L("bina kartı"), ex); CloseInfo(); if (binaKok != null) U.Goster(binaKok, false); }
            try { UiBuyukKartYenile(agir); }
            catch (Exception ex) { UiHata(Dil.L("büyük kurye kartı"), ex); CloseBigCard(); if (bkPerde != null) U.Goster(bkPerde, false); }
            try { UiModalYenile(agir); }
            catch (Exception ex) { UiHata(Dil.L("olay kartı / menü / onay"), ex); }
            try { OdulDuvariYenile(uiKok); }   // u189: ödül duvarı (açıksa her şeyin üstünde; Arayuz/UiAlbum.cs)
            catch (Exception ex) { UiHata(Dil.L("ödül duvarı"), ex); odulDuvariAcik = false; }
        }

        bool uiKurulamadi;
        readonly HashSet<string> uiHatalari = new HashSet<string>();

        /// <summary>Arayüzde bir hata oyunu durdurmasın: her yer için bir kez, yeriyle birlikte yazılır (test raporuna düşer).</summary>
        void UiHata(string yer, Exception ex)
        {
            if (!uiHatalari.Add(yer)) return;
            Debug.LogError($"Arayüz hatası ({yer}): {ex.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
        }

        void UiKur()
        {
            if (uiDoc == null)
            {
                uiPanel = ScriptableObject.CreateInstance<PanelSettings>();
                uiPanel.name = "Kurye Arayüzü";
                uiPanel.scaleMode = PanelScaleMode.ConstantPixelSize;
                uiPanel.scale = UiOlcek();
                uiPanel.sortingOrder = 100;
                uiPanel.clearColor = false;
                var tema = Resources.Load<ThemeStyleSheet>("UI/Arayuz/Tema");
                if (tema != null) uiPanel.themeStyleSheet = tema;
                else Debug.LogWarning("Arayüz teması bulunamadı: Resources/UI/Arayuz/Tema.tss");

                var go = new GameObject("Arayüz (UI Toolkit)");
                go.SetActive(false);
                go.transform.SetParent(transform, false);
                uiDoc = go.AddComponent<UIDocument>();
                uiDoc.panelSettings = uiPanel;
                go.SetActive(true);
            }
            var root = uiDoc.rootVisualElement;
            if (root == null) return;   // panel bir sonraki karede hazır olur
            GameSounds.ButonSesiBagla(root);   // u162: düğme tıklama sesi

            var stil = Resources.Load<StyleSheet>("UI/Arayuz/Kurye");
            if (stil != null) root.styleSheets.Add(stil);
            else Debug.LogError("Arayüz stili bulunamadı: Resources/UI/Arayuz/Kurye.uss");
            // HUD v2 kuralları ayrı dosyada; hepsi .hud-v2 sınıfının altında (klasik görünümü etkilemez)
            var stilV2 = Resources.Load<StyleSheet>("UI/Arayuz/HudV2");
            if (stilV2 != null) root.styleSheets.Add(stilV2);
            else Debug.LogWarning("HUD v2 stili bulunamadı: Resources/UI/Arayuz/HudV2.uss");
            root.pickingMode = PickingMode.Ignore;
            root.style.position = Position.Absolute;
            root.style.left = 0; root.style.top = 0; root.style.right = 0; root.style.bottom = 0;
            var font = UITheme.UIFont;
            if (font != null) root.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(font));

            uiKok = U.Gecirgen(root, "kok");
            UiHaritaKatmaniKur(root);   // hava, gece/gündüz, harita katmanı: uiKok'un altında (Arayuz/UiHaritaKatmani.cs)
            katHud = U.Gecirgen(uiKok, "katman");
            katPencere = U.Gecirgen(uiKok, "katman");
            katTel = U.Gecirgen(uiKok, "katman");   // kurye telefonu: pencerenin üstünde, açık temanın dışında (UiTelefon.cs)
            katUst = U.Gecirgen(uiKok, "katman");
            katIpucu = U.Gecirgen(uiKok, "katman");
            uiIpucu = U.Yazi(katIpucu, "", "ipucu");
            U.Goster(uiIpucu, false);
            uiIpucu.RegisterCallback<GeometryChangedEvent>(_ => { if (U.Gorunur(uiIpucu)) IpucuKonum(ipucuYer); });
            // Herhangi bir tıklama ipucunu kapatır
            uiKok.RegisterCallback<PointerDownEvent>(_ => U.Goster(uiIpucu, false), TrickleDown.TrickleDown);

            // Pencere haritayı sağa ittiğinde sol menü ile harita arasındaki şerit (pencerenin arkası)
            uiHaritaBosluk = U.Gecirgen(katHud);
            uiHaritaBosluk.style.position = Position.Absolute;
            uiHaritaBosluk.style.left = DockW;
            uiHaritaBosluk.style.top = 0;   // harita üst çubuğun altına da çizilir (yüzen kapsüller): şerit en üste kadar
            uiHaritaBosluk.style.bottom = 0;
            uiHaritaBosluk.style.backgroundColor = U.SeritRengi;
            uiHaritaBosluk.style.borderRightWidth = 2;
            uiHaritaBosluk.style.borderRightColor = U.Cerceve;

            UiUstKur();
            UiDockKur();
            dockKok.SendToBack();   // sol menü şeridi en üste kadar uzanır; üst çubuğun logo kapsülü üstünde kalsın
            UiHaritaKur();
            UiOlaylarKur();
            UiHedefKur();
            UiPencereKur();
            { bool acik = U.Acik; U.Acik = false; try { UiTelefonKur(); } finally { U.Acik = acik; } }   // kendi katmanında, hep klasik koyu palet
            UiBinaKartiKur();
            UiBildirimKur();
            UiRehberKur();
            UiBuyukKartKur();    // üst katmanda, bildirim ve rehberin üstünde
            UiModalKur();   // en son: perde her şeyin üstünde
            UiHaritaEtiketKur(root);   // harita yazıları hud'ın en altında, lejant hud'da, foto ipucu kökte (UiHaritaEtiketleri.cs)
            UiHudV2Kur();        // HUD v2: durum paneli, mesaj düğmesi, krem zemin katmanları (UiHudV2.cs)
            HudV2Uygula();
            UiYaziTuraKur(root); // u172: çift ya da hiç yazı turası, her şeyin üstünde (UiYaziTura.cs)
            UiEfektKur();        // u175: kasa sayacı, uçan paralar, fatura damgası ve şeridi, kutlamalar (UiEfektler.cs)
            OyunToonUygula(false);   // toon turu (deneme): "toon" sınıfı, OyunToon.uss, Comic Relief (UiOyunToon.cs)
            uiHazir = true;
        }

        // ------------------------------------------------------------------ ipucu

        /// <summary>Elemanın üstüne gelince küçük açıklama kutusu (metin her seferinde yeniden sorulur).</summary>
        void Ipucu(VisualElement e, Func<string> metin)
        {
            if (e.pickingMode == PickingMode.Ignore) e.pickingMode = PickingMode.Position;
            e.RegisterCallback<PointerEnterEvent>(ev => { ipucuSahibi = e; IpucuGoster(metin(), ev.position); });
            e.RegisterCallback<PointerMoveEvent>(ev => { if (U.Gorunur(uiIpucu)) IpucuKonum(ev.position); });
            e.RegisterCallback<PointerLeaveEvent>(_ => U.Goster(uiIpucu, false));
        }

        void Ipucu(VisualElement e, string metin) => Ipucu(e, () => metin);

        VisualElement ipucuSahibi;   // ipucunu açan öğe
        Vector2 ipucuYer;            // farenin son bilinen yeri
        bool ipucuPanel;
        Tab ipucuSekme;

        /// <summary>
        /// 8 Hz: pencere ya da sekme değiştiyse, ipucunun öğesi yok olduysa ya da artık farenin altında değilse ipucu kapanır
        /// (öğe farenin altından kalkınca UI Toolkit her zaman PointerLeave göndermez, balon ekranda asılı kalıyordu).
        /// </summary>
        void IpucuDenetle()
        {
            bool degisti = ipucuPanel != panelOpen || ipucuSekme != tab;
            ipucuPanel = panelOpen; ipucuSekme = tab;
            if (!U.Gorunur(uiIpucu)) return;
            bool kalsin = !degisti && ipucuSahibi != null && ipucuSahibi.panel != null;
            if (kalsin)
            {
                var alt = ipucuSahibi.panel.Pick(ipucuYer);
                kalsin = alt != null && (alt == ipucuSahibi || ipucuSahibi.Contains(alt));
            }
            if (!kalsin) U.Goster(uiIpucu, false);
        }

        /// <summary>Krem balon: ilk satır ya da "Ad: açıklama"nın adı kalın ve bir boy büyük.</summary>
        static string IpucuBaslikli(string m)
        {
            int n = m.IndexOf('\n'), i = m.IndexOf(": ", StringComparison.Ordinal), atla = 1;
            if (n > 0 && n <= 44 && !(i > 1 && i < n)) i = n;
            else if (i > 1 && i <= 36 && (n < 0 || i < n)) atla = 2;
            else return m;
            return "<b><size=18.5>" + m.Substring(0, i) + "</size></b>\n" + m.Substring(i + atla);
        }

        void IpucuGoster(string m, Vector2 p)
        {
            // Ortada bir kutu açıkken arkadakilerin ipucu çıkmaz; büyük kurye kartının kendi ipuçları (yıldızlar, rozet) çıkar
            bool serbest = UiSerbest || (BigCardOpen && UiAcikModal == UiModalTur.Yok);
            if (string.IsNullOrEmpty(m) || !serbest) { U.Goster(uiIpucu, false); return; }
            U.Metin(uiIpucu, U.Krem ? IpucuBaslikli(m) : m);
            U.Goster(uiIpucu, true);
            IpucuKonum(p);
        }

        void IpucuKonum(Vector2 p)
        {
            float w = uiKok.layout.width, h = uiKok.layout.height;
            float x = p.x + 16f, y = p.y + 18f;
            ipucuYer = p;
            // gerçek boyu biliniyorsa ona göre: ekranın kenarında farenin öbür yanına geçer
            float en = uiIpucu.layout.width > 1f ? uiIpucu.layout.width : 330f, boy = uiIpucu.layout.height > 1f ? uiIpucu.layout.height : 90f;
            if (x + en + 4f > w) x = Mathf.Max(4f, p.x - en - 8f);
            if (y + boy + 4f > h) y = Mathf.Max(4f, p.y - boy - 8f);
            uiIpucu.style.left = x;
            uiIpucu.style.top = y;
        }

        // ------------------------------------------------------------------ IMGUI ile birlikte çalışma

        /// <summary>Fare (GUI koordinatı) bir UI Toolkit elemanının üstünde mi? Haritayı kaydırma/yakınlaştırma buna bakar.</summary>
        bool UiUzerinde(Vector2 guiPos)
        {
            if (!UiAktif || uiKok == null || uiKok.panel == null || !U.Gorunur(uiKok)) return false;
            var e = uiKok.panel.Pick(guiPos);
            return e != null && e != uiKok && uiKok.Contains(e);
        }

        /// <summary>Bir yazı kutusu odakta mı? (Klavye kısayolları o sırada çalışmaz.)</summary>
        bool UiYaziOdakta
        {
            get
            {
                if (!uiHazir || uiKok == null || uiKok.panel == null) return false;
                var fe = uiKok.panel.focusController?.focusedElement as VisualElement;
                return fe != null && (fe is TextField || fe.GetFirstAncestorOfType<TextField>() != null);
            }
        }

        /// <summary>Sekme UI Toolkit'e taşındı mı (o zaman IMGUI içeriği çizilmez).</summary>
        bool UiSekmeVar(Tab t) => UiAktif && uiSekmeler.ContainsKey(t);

        void UiSekmeEkle(Tab t, UiSekme s)
        {
            s.Baslat(this);
            uiSekmeler[t] = s;
        }

        /// <summary>Elemanın satır içi arka plan rengini kaldırır (USS'teki :hover yeniden çalışsın).</summary>
        static void ZeminSil(VisualElement e)
        {
            if (e.style.backgroundColor.keyword != StyleKeyword.Null) e.style.backgroundColor = StyleKeyword.Null;
        }

        static void RenkSil(VisualElement e)
        {
            if (e.style.color.keyword != StyleKeyword.Null) e.style.color = StyleKeyword.Null;
        }

        /// <summary>
        /// İçerik kadar uzayan kartlar (bina kartı, büyük kurye kartı): kaydırma alanına açık yükseklik verir, en fazla enFazla.
        /// Yükseklik verilmeyip kart en fazla yükseklikle sınırlanınca UI Toolkit içeriği sıkıştırıyor, satırlar üst üste biniyordu
        /// (16.11 testi, bina kartı). İçeriğin boyu son çocuğun alt kenarından okunur (içerik kabı görünür alan kadar uzayabilir).
        /// </summary>
        static void KaydirmaYuksekligi(ScrollView k, float dolgu, float enFazla)
        {
            var cc = k.contentContainer;
            if (cc.childCount == 0) return;
            var son = cc[cc.childCount - 1];
            float icerik = son.layout.yMax + son.resolvedStyle.marginBottom;
            if (!(icerik > 1f) || !(enFazla > 1f)) return;   // ilk karede düzen henüz yok (NaN)
            float h = Mathf.Clamp(icerik + dolgu, 40f, Mathf.Max(40f, enFazla));
            if (Mathf.Abs(k.resolvedStyle.height - h) > 0.5f) k.style.height = h;
        }

        float UiEkranGenisligi => uiKok != null && uiKok.layout.width > 1f ? uiKok.layout.width : Screen.width / Mathf.Max(0.01f, uiScale);

        float UiEkranYuksekligi => uiKok != null && uiKok.layout.height > 1f ? uiKok.layout.height : Screen.height / Mathf.Max(0.01f, uiScale);
    }
}
