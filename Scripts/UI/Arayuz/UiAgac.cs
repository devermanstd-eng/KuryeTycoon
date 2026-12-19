using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Gelişim ağacı ekranı (UI Toolkit, tam ekran, pencere katmanının üstünde kendi katmanı). Gelişim sekmesi = bu ekran; üstte aynı
    /// menünün sekmeleri (Finans, Grafik), solda şirket değeri ve satış. Ortadan dışa yayılan ağaç (GelisimAgaci): sürükle = kaydır, tekerlek = yakınlaştır, üstüne gel = bilgi
    /// kutusu, tıkla = yükselt. Efektler:
    ///  • alınabilir düğüm yavaşça nabız gibi atar · en üst seviye yeşil hale ile parlar
    ///  • satın alınca düğüm büyüyüp söner, halka yayılır, parçacıklar saçılır, merkezden düğüme ışık akar, ses çalar
    ///  • "?" düğüm açılınca soru işareti dönerek kaybolur, ikon büyüyerek belirir
    ///  • para yetmezse ya da kilitliyse düğüm sallanır, fiyat çubuğu kırmızı yanıp söner
    ///  • bilgi kutusu yumuşakça açılır
    /// Çizgiler Painter2D ile tek bir elemanda çizilir.
    /// Ar-Ge (u71): eskiden ayrı sekmeydi; artık ağacın en altındaki mor dal. Laboratuvar düğümü araştırılan projeyi gösterir,
    /// proje düğümüne tıklayınca araştırma başlar (bir proje sürerken tıklanan sıraya girer, bedeli sırası gelince ödenir).
    /// </summary>
    public partial class GameUI
    {
        bool agacAcik;
        VisualElement agacPerde, agacTuval, agacCizgi, agacEfekt, agacBilgi, agacBar, agacBarDolgu;
        Label agacDeger, agacEngel, agacBekleyen;
        Button agacSat;
        Label agacKasa, agacKar, agacCarpan, agacMarka, agacBilgiAd, agacBilgiDeger, agacBilgiAcik, agacBilgiSeviye, agacBarYazi, agacBilgiAlt;
        float agacZoom = 0.85f;
        Vector2 agacKay;
        // u284: açılış / kapanış geçişi ve yumuşak yakınlaştırma
        float agacGor;                         // 0 kapalı … 1 açık (geçişin ilerlemesi)
        float agacIkonZoom = -1f;              // u313: ikon boyları en son hangi yakınlaştırmada seçildi
        const float AgacAcilisSn = 0.30f, AgacKapanisSn = 0.22f;
        float agacZoomHedef = -1f;
        Tab? agacDonus, agacSonPencereSekmesi;  // u285: ağaç kapanınca dönülecek pencere sekmesi (aynı menüden açıldıysa)
        bool agacOncekiGoster;             // tekerlekle istenen yakınlık (-1: animasyon yok)
        Vector2 agacZoomCapa, agacZoomNokta;   // yakınlaşırken imlecin altındaki ekran noktası ve ağaçtaki karşılığı
        bool agacKayHazir, agacBasildi, agacSurukluyor, agacIlkYenileme = true;
        Vector2 agacBasPos, agacBasKay;
        float agacAgirZaman, agacBilgiAcilis, agacBarFlas = -10f;
        AgacGorsel agacSecili, agacUstunde;
        readonly List<AgacGorsel> agacGorseller = new List<AgacGorsel>();
        readonly Dictionary<string, AgacGorsel> agacSozluk = new Dictionary<string, AgacGorsel>();
        readonly List<AgacParcacik> agacParcaciklar = new List<AgacParcacik>();
        readonly List<Vector2> agacAkisYolu = new List<Vector2>();
        float agacAkisBas = -10f;

        const float AgacOrtaX = 720f, AgacOrtaY = 470f, AgacTuvalW = 1440f, AgacTuvalH = 1260f;   // u71: Ar-Ge dalı için aşağı uzadı
        // u106: açık temada (HUD v2) ağacın adlandırılmış renkleri açıkça verilir: orta tonda mavi-gri zemin, beyaz düğüm
        // kartları, koyu çerçeve ve çizgi, siyaha yakın yazı (u104'teki soluk krem görünüm okunmuyordu).
        static Color AgYesil => U.Acik ? (Color)new Color32(26, 140, 62, 255) : new Color32(155, 227, 107, 255);
        static Color AgBeyaz => U.Acik ? (Color)new Color32(30, 28, 48, 255) : new Color32(242, 245, 247, 255);
        static Color AgKirmizi => U.Acik ? (Color)new Color32(208, 48, 40, 255) : new Color32(239, 90, 95, 255);
        static Color AgGri => U.Toon ? (Color)new Color32(104, 102, 178, 255) : U.Acik ? (Color)new Color32(72, 78, 108, 255) : new Color32(61, 69, 80, 255);   // u89: ağacın kendi soğuk gri tonları geri geldi (u88'de kahveye dönmüştü)
        // Toon turu (deneme): toon açıkken (U.Toon; U.Acik kapalıdır) ağaç düz lacivert: koyu zemin, lacivert düğüm, lavanta çerçeve ve çizgi
        static Color AgZemin => U.Toon ? (Color)new Color32(42, 40, 92, 255) : U.Acik ? (Color)new Color32(255, 255, 255, 255) : new Color32(50, 57, 68, 255);
        static Color AgGizliZemin => U.Toon ? (Color)new Color32(26, 24, 58, 255) : U.Acik ? (Color)new Color32(198, 204, 220, 255) : new Color32(42, 47, 55, 255);
        static Color AgSolukCizgi => U.Toon ? (Color)new Color32(104, 102, 178, 255) : U.Acik ? (Color)new Color32(52, 60, 96, 255) : new Color32(75, 102, 112, 255);
        static Color AgPerde => U.Toon ? (Color)new Color32(16, 14, 40, 255) : U.Acik ? (Color)new Color32(142, 158, 196, 255) : new Color32(24, 28, 35, 255);

        /// <summary>Ağaç ekranda (OnGUI haritayı ve IMGUI çizimlerini atlar). u284: kapanış geçişinde (solarken) artık görünür sayılmaz.</summary>
        bool AgacGorunur => agacAcik && agacPerde != null && U.Gorunur(agacPerde);

        enum AgDurum { Merkez, Gizli, Max, Kilit, Alinir, Pahali, Surer }   // Surer: Ar-Ge projesi araştırılıyor ya da sırada

        class AgacGorsel
        {
            public AgacDugum d;
            public VisualElement halo, kok, ikon;
            public Label soru, seviye;
            public AgDurum durum;
            public bool goruldu;            // açık hali en az bir kez gösterildi (açılma efekti için)
            public float acilma = -10f, patlama = -10f, sallanma = -10f;
            public float boy;
        }

        class AgacParcacik
        {
            public VisualElement e;
            public Vector2 p, v;
            public float bas, omur;
            public bool halka;
        }

        /// <summary>Color32 → Color (stil alanları Color32 kabul etmiyor).</summary>
        static Color AgRenk(byte r, byte g, byte b, byte a)
        {
            Color c = new Color32(r, g, b, a);
            return U.Acik ? AgAcik(c) : c;
        }

        /// <summary>
        /// u104: ağacın koyu "gece" paletinin açık tema karşılığı (HUD v2). Renksiz tonların açıklığı ters çevrilir (koyu zemin →
        /// krem, açık yazı → koyu mürekkep); koyu doygun zeminler pastele açılır; açık doygun renkler krem üstünde okunacak
        /// kadar koyulaşır. Ağaç her açılışta değil bir kez kurulduğu için görünüm değişince baştan kurulur (AgacSifirla).
        /// </summary>
        static Color AgAcik(Color c)
        {
            float mx = Mathf.Max(c.r, Mathf.Max(c.g, c.b)), mn = Mathf.Min(c.r, Mathf.Min(c.g, c.b));
            float l = 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;
            float doy = mx > 0.001f ? (mx - mn) / mx : 0f;
            Color r;
            if (doy < 0.38f)
            {
                // Renksiz tonlar: koyu olanlar zemin / kutu (→ krem-beyaz kart), açık olanlar yazı (→ siyaha yakın)
                if (l < 0.5f) r = Color.Lerp(new Color(1f, 0.98f, 0.93f), new Color(0.90f, 0.87f, 0.80f), l * 2f);
                else r = l > 0.6f ? new Color(0.118f, 0.110f, 0.188f) : new Color(0.20f, 0.20f, 0.30f);
            }
            else if (l < 0.32f) r = Color.Lerp(c, Color.white, 0.68f);
            else if (l > 0.55f) r = Color.Lerp(c, new Color(0.10f, 0.08f, 0.18f), 0.28f);
            else r = c;
            r.a = c.a;
            return r;
        }

        /// <summary>Görünüm değişti: ağaç bir sonraki açılışta yeni paletle baştan kurulur.</summary>
        void AgacSifirla()
        {
            if (agacPerde == null) return;
            agacPerde.RemoveFromHierarchy();
            agacPerde = null;
            agacGorseller.Clear();
            agacSozluk.Clear();
            agacParcaciklar.Clear();
            agacSecili = null;
        }

        static Vector2 AgacYer(Vector2 konum) => new Vector2(konum.x + AgacOrtaX, konum.y + AgacOrtaY);

        /// <summary>u192: açık temada (HUD v2) çerçeve kalınlıkları; klasik koyu görünüm çağrıdaki değerleri kullanır.</summary>
        const float AgAcikInceCerceve = 1.5f;   // ince kutu çerçevesi (eski 2,5)
        const float AgAcikDugumCerceve = 2.5f;  // düğüm kenarı (eski 4; klasikte 3)

        static void Cerceve(VisualElement e, float w, Color c, float r)
        {
            // Açık temada ince kutu çerçeveleri krem kartta kayboluyordu: koyu (u192: 2,5 → 1,5 px, renk koyu kaldı)
            if (U.Acik && w > 0f && w < 2f) { w = AgAcikInceCerceve; c = new Color32(72, 78, 108, 255); }
            e.style.borderTopWidth = w; e.style.borderBottomWidth = w; e.style.borderLeftWidth = w; e.style.borderRightWidth = w;
            e.style.borderTopColor = c; e.style.borderBottomColor = c; e.style.borderLeftColor = c; e.style.borderRightColor = c;
            e.style.borderTopLeftRadius = r; e.style.borderTopRightRadius = r; e.style.borderBottomLeftRadius = r; e.style.borderBottomRightRadius = r;
        }

        static void CerceveRengi(VisualElement e, Color c)
        {
            if (e.style.borderTopColor == c) return;
            e.style.borderTopColor = c; e.style.borderBottomColor = c; e.style.borderLeftColor = c; e.style.borderRightColor = c;
        }

        static void Mutlak(VisualElement e, float x, float y, float w, float h)
        {
            e.style.position = Position.Absolute;
            e.style.left = x; e.style.top = y;
            if (w > 0) e.style.width = w;
            if (h > 0) e.style.height = h;
        }

        // ------------------------------------------------------------------ kurulum

        void UiAgacKur()
        {
            // Kendi katmanı: pencere katmanının hemen üstü, üst katmanın (olay kartı, onay) altı. Pencere katmanı onay açıkken
            // soluklaşıyor (SetEnabled); ağaç ondan etkilenmesin, arkası hiç görünmesin.
            agacPerde = new VisualElement();
            uiKok.Insert(uiKok.IndexOf(katTel) + 1, agacPerde);
            agacPerde.EnableInClassList("hud-v2", HudV2);   // .hud-v2 katmanlara verilir (UiHudV2.cs > HudV2Uygula)
            agacPerde.name = "gelisim-agaci";
            EventManager.Beklet = () => AgacGorunur;   // ağaç açıkken kartlar (gün sonu raporu, olaylar) sırada bekler
            Mutlak(agacPerde, 0, 0, -1, -1);
            agacPerde.style.right = 0; agacPerde.style.bottom = 0;
            agacPerde.style.backgroundColor = AgPerde;
            agacPerde.style.overflow = Overflow.Hidden;
            agacPerde.pickingMode = PickingMode.Position;

            // Yıldızlar (süs)
            var rnd = new System.Random(7);
            for (int i = 0; i < 90; i++)
            {
                var y = U.Gecirgen(agacPerde);
                float s = rnd.Next(2, 5);
                y.style.position = Position.Absolute;
                y.style.left = Length.Percent((float)rnd.NextDouble() * 100f);
                y.style.top = Length.Percent((float)rnd.NextDouble() * 100f);
                y.style.width = s; y.style.height = s;
                Cerceve(y, 0, Color.clear, s);
                y.style.backgroundColor = U.Acik ? new Color(1f, 1f, 1f, 0.12f + (float)rnd.NextDouble() * 0.2f)
                                                 : new Color(0.55f, 0.78f, 0.74f, 0.15f + (float)rnd.NextDouble() * 0.3f);
            }

            agacTuval = U.Gecirgen(agacPerde);
            Mutlak(agacTuval, 0, 0, AgacTuvalW, AgacTuvalH);
            agacTuval.style.transformOrigin = new TransformOrigin(0, 0);

            agacCizgi = U.Gecirgen(agacTuval);
            Mutlak(agacCizgi, 0, 0, AgacTuvalW, AgacTuvalH);
            agacCizgi.generateVisualContent += AgacCizgileriCiz;

            foreach (var d in GelisimAgaci.Dugumler) AgacDugumKur(d);

            agacEfekt = U.Gecirgen(agacTuval);
            Mutlak(agacEfekt, 0, 0, AgacTuvalW, AgacTuvalH);

            // Sol üst: kaynaklar
            var kay = U.Gecirgen(agacPerde);
            Mutlak(kay, 28, 24, -1, -1);
            kay.style.flexDirection = FlexDirection.Column;
            agacKasa = AgacKaynak(kay, Icons.Kind.Wallet);
            agacKar = AgacKaynak(kay, Icons.Kind.Chart);
            agacCarpan = AgacKaynak(kay, Icons.Kind.Bolt);
            agacMarka = AgacKaynak(kay, Icons.Kind.Star);

            // Şirket değeri ve satış (prestij)
            var deg = U.El(kay);
            deg.style.marginTop = 8;
            deg.style.width = 300;
            deg.style.paddingLeft = 14; deg.style.paddingRight = 14; deg.style.paddingTop = 10; deg.style.paddingBottom = 12;
            deg.style.backgroundColor = AgRenk(34, 27, 43, 235);
            Cerceve(deg, 1, AgRenk(74, 58, 92, 255), 12);
            agacDeger = U.Yazi(deg, "", "kucuk");
            agacDeger.style.color = AgBeyaz; agacDeger.style.whiteSpace = WhiteSpace.Normal;
            agacEngel = U.Yazi(deg, "", "minik");
            agacEngel.style.color = U.Uyari; agacEngel.style.whiteSpace = WhiteSpace.Normal; agacEngel.style.marginTop = 4;
            agacSat = U.Dugme(deg, "", AgacSatisSor, "ilk");
            agacSat.style.marginTop = 8;

            // Sağ üst: başlık, liste, kapat
            var ust = U.Gecirgen(agacPerde);
            ust.style.position = Position.Absolute;
            ust.style.right = 28; ust.style.top = 24;
            ust.style.flexDirection = FlexDirection.Row;
            ust.style.alignItems = Align.Center;
            var baslik = U.Kalin(ust, Dil.L("Gelişim"));
            baslik.style.fontSize = 28;
            baslik.style.color = AgRenk(28, 32, 40, 255);
            baslik.style.backgroundColor = AgRenk(233, 237, 240, 255);
            Cerceve(baslik, 0, Color.clear, 28);
            baslik.style.paddingLeft = 28; baslik.style.paddingRight = 28; baslik.style.paddingTop = 8; baslik.style.paddingBottom = 8;
            baslik.style.marginRight = 12;
            // Bekleyen kartlar: ağaçtan çıkınca açılır
            agacBekleyen = U.Kalin(ust, "");
            agacBekleyen.style.fontSize = 13;
            agacBekleyen.style.color = AgRenk(28, 32, 40, 255);
            agacBekleyen.style.backgroundColor = AgRenk(255, 180, 84, 255);
            Cerceve(agacBekleyen, 0, Color.clear, 14);
            agacBekleyen.style.paddingLeft = 12; agacBekleyen.style.paddingRight = 12; agacBekleyen.style.paddingTop = 5; agacBekleyen.style.paddingBottom = 5;
            agacBekleyen.style.marginRight = 12;
            Ipucu(agacBekleyen, Dil.L("Gün sonu raporu ve olay kartları ağaç açıkken bekler; ağaçtan çıkınca sırayla açılır."));

            // u285: sağ üstte yalnız "Kapat". Faturalar / Finans / Grafik / Analitik düğmeleri kaldırıldı: faturadan dönünce
            // ağaç değil harita geliyordu, Şirket menüsü sonra yine ağaçla açılıyordu. Kapat (ve Esc) ağaç hangi pencere
            // sekmesinden açıldıysa oraya döner (AgacKapat), haritadan açıldıysa kapatır.
            var kapat = U.Dugme(ust, Dil.L("Kapat"), AgacKapat, "kucuk-dg");
            Ipucu(kapat, Dil.L("Gelişimi kapat"));

            // Sol alt: gösterim
            var gos = U.Gecirgen(agacPerde);
            gos.style.position = Position.Absolute;
            gos.style.left = 28; gos.style.bottom = 24;
            AgacGosterim(gos, AgYesil, Dil.L("En üst seviye"));
            AgacGosterim(gos, AgBeyaz, Dil.L("Alınabilir"));
            AgacGosterim(gos, AgKirmizi, Dil.L("Para yetmiyor"));
            AgacGosterim(gos, AgGri, Dil.L("Kilitli · \"?\" komşusunu alınca açılır"));
            AgacGosterim(gos, GelisimAgaci.DalRenkleri[4], Dil.L("Ar-Ge: araştırılıyor ya da sırada"));
            var nasil = U.Yazi(gos, Dil.L("Sürükle: kaydır · Tekerlek: yakınlaştır · Tıkla: yükselt"), "minik");
            nasil.style.color = AgRenk(169, 179, 188, 255);
            nasil.style.marginTop = 6;

            // Sağ alt: bilgi kutusu
            agacBilgi = U.Gecirgen(agacPerde);
            agacBilgi.style.position = Position.Absolute;
            agacBilgi.style.right = 28; agacBilgi.style.bottom = 24;
            agacBilgi.style.width = 320;
            agacBilgi.style.backgroundColor = AgRenk(22, 26, 33, 245);
            Cerceve(agacBilgi, 1, AgRenk(47, 55, 66, 255), 16);
            agacBilgi.style.paddingLeft = 20; agacBilgi.style.paddingRight = 20; agacBilgi.style.paddingTop = 16; agacBilgi.style.paddingBottom = 16;
            agacBilgi.style.alignItems = Align.Center;
            agacBilgiAd = U.Kalin(agacBilgi, "");
            agacBilgiAd.style.fontSize = 16; agacBilgiAd.style.color = AgBeyaz;
            agacBilgiAd.style.unityTextAlign = TextAnchor.MiddleCenter; agacBilgiAd.style.whiteSpace = WhiteSpace.Normal;
            agacBilgiDeger = U.Kalin(agacBilgi, "");
            agacBilgiDeger.style.fontSize = 15; agacBilgiDeger.style.marginTop = 6;
            agacBilgiDeger.style.unityTextAlign = TextAnchor.MiddleCenter; agacBilgiDeger.style.whiteSpace = WhiteSpace.Normal;
            AgacAyrac(agacBilgi);
            agacBilgiAcik = U.Yazi(agacBilgi, "", "kucuk");
            agacBilgiAcik.style.color = AgRenk(213, 219, 224, 255);
            agacBilgiAcik.style.unityTextAlign = TextAnchor.MiddleCenter; agacBilgiAcik.style.whiteSpace = WhiteSpace.Normal;
            AgacAyrac(agacBilgi);
            agacBilgiSeviye = U.Kalin(agacBilgi, "");
            agacBilgiSeviye.style.fontSize = 14; agacBilgiSeviye.style.color = AgBeyaz;
            agacBar = U.Gecirgen(agacBilgi);
            agacBar.style.marginTop = 10;
            agacBar.style.width = Length.Percent(100); agacBar.style.height = 36;
            agacBar.style.backgroundColor = AgRenk(40, 46, 56, 255);
            Cerceve(agacBar, 0, Color.clear, 8);
            agacBar.style.overflow = Overflow.Hidden;
            agacBarDolgu = U.Gecirgen(agacBar);
            Mutlak(agacBarDolgu, 0, 0, -1, -1);
            agacBarDolgu.style.bottom = 0;
            agacBarYazi = U.Kalin(agacBar, "");
            Mutlak(agacBarYazi, 0, 0, -1, -1);
            agacBarYazi.style.right = 0; agacBarYazi.style.bottom = 0;
            agacBarYazi.style.unityTextAlign = TextAnchor.MiddleCenter;
            agacBarYazi.style.color = AgBeyaz; agacBarYazi.style.fontSize = 15;
            agacBilgiAlt = U.Yazi(agacBilgi, "", "minik");
            agacBilgiAlt.style.color = AgRenk(169, 179, 188, 255);
            agacBilgiAlt.style.marginTop = 6;
            agacBilgiAlt.style.unityTextAlign = TextAnchor.MiddleCenter; agacBilgiAlt.style.whiteSpace = WhiteSpace.Normal;

            // Kaydırma ve yakınlaştırma
            agacPerde.RegisterCallback<PointerDownEvent>(e =>
            {
                if (e.button != 0 && e.button != 1 && e.button != 2) return;
                agacBasildi = true; agacSurukluyor = false;
                agacBasPos = e.localPosition; agacBasKay = agacKay;
            }, TrickleDown.TrickleDown);
            agacPerde.RegisterCallback<PointerMoveEvent>(e =>
            {
                if (!agacBasildi) return;
                if (e.pressedButtons == 0) { AgacSuruklemeBitir(); return; }   // u285: bırakma kaçtıysa ağaç fareyi izlemesin
                Vector2 fark = (Vector2)e.localPosition - agacBasPos;
                if (!agacSurukluyor && fark.magnitude > 6f) { agacSurukluyor = true; agacZoomHedef = -1f; agacPerde.CapturePointer(e.pointerId); }
                if (agacSurukluyor) agacKay = agacBasKay + fark;
            });
            agacPerde.RegisterCallback<PointerUpEvent>(e =>
            {
                agacBasildi = false;
                if (agacPerde.HasPointerCapture(e.pointerId)) agacPerde.ReleasePointer(e.pointerId);
            });
            agacPerde.RegisterCallback<WheelEvent>(e =>
            {
                // u284: anında sıçramak yerine hedefe yumuşakça yaklaşır (UiAgacYenile); imlecin altındaki nokta yerinde kalır
                float baz = agacZoomHedef > 0f ? agacZoomHedef : agacZoom;
                agacZoomHedef = Mathf.Clamp(baz * (e.delta.y > 0 ? 0.9f : 1.1f), 0.45f, 1.6f);
                agacZoomCapa = e.localMousePosition;
                agacZoomNokta = (agacZoomCapa - agacKay) / agacZoom;
                e.StopPropagation();
            });
        }

        /// <summary>u285: sürükleme durumunu sıfırlar (ağaç kapanırken ya da bırakma olayı kaçtığında).</summary>
        void AgacSuruklemeBitir()
        {
            agacBasildi = false;
            agacSurukluyor = false;
            if (agacPerde == null) return;
            for (int id = 0; id < 8; id++) if (agacPerde.HasPointerCapture(id)) agacPerde.ReleasePointer(id);
        }

        /// <summary>u285: Kapat / Esc: ağaç bir pencere sekmesinden (Finans, Grafik, Analitik) açıldıysa oraya döner, yoksa kapanır.</summary>
        void AgacKapat()
        {
            AgacSuruklemeBitir();
            if (agacDonus.HasValue && TabOpen(agacDonus.Value) && agacDonus.Value != Tab.Gelistirmeler) SelectSubTab(agacDonus.Value);
            else panelOpen = false;
            agacDonus = null;
        }

        void AgacSatisSor()
        {
            if (!agacAcik) return;   // u284: kapanış geçişinde
            long deger = Marka.SirketDegeri;
            long p = Marka.SatisTecrubesi;
            string sonraki = Marka.Sehirler[Mathf.Min(Marka.Veri.satilan + 1, Marka.Sehirler.Length - 1)];
            AskConfirm(Dil.L("Şirketi sat"),
                Dil.F("{0} {1} değerle satılacak. Karşılığında {2} tecrübe puanı kazanırsın (satış + bu döngüde ödenen faturalar). ", CompanyProfile.Name, Ft(deger), p) +
                Dil.F("Bu oyun biter ve kaydı silinir; {0} şehrinde yeni bir şirketle baştan başlarsın. Tecrübe puanlarını kurulum ekranında ", sonraki) +
                Dil.L("rozetlere ve kalıcı geliştirmelere harcarsın. Ayrıca her satılan şirket komisyon gelirini kalıcı olarak %5 artırır."),
                Dil.L("Evet, sat ve yeni şehre geç"), () =>
                {
                    int alinan = Marka.Sat();
                    if (alinan > 0) deferred = () => GameBootstrap.Restart();
                });
        }

        /// <summary>
        /// u141: gelişim ağacı düğümünün simgesi. HUD v2'de Blender'da çizilmiş 3D simge (Resources/UI/Ikonlar/Hud3D: HUD'da
        /// olanlar olduğu gibi, yenileri ic_ag_*; Tools/Blender/gelisim_simgeler.py); yoksa ya da klasik görünümde eski düz simge.
        /// </summary>
        VisualElement AgacSimgesi(VisualElement ust, Icons.Kind k, float boyDuz, float boy3d)
        {
            string ad = HudV2 ? AgacSimge3D(k) : null;
            var t = ad != null ? V2Doku(ad) : null;
            if (t == null) return U.Simge(ust, k, Color.white, boyDuz);
            var e = U.El(ust);
            e.pickingMode = PickingMode.Ignore;
            e.style.width = boy3d; e.style.height = boy3d; e.style.flexShrink = 0;
            e.style.backgroundImage = new StyleBackground(t);
#if UNITY_2022_2_OR_NEWER
            e.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
#endif
            U.IkonBoyunuIzle(e);   // u313: yerleşince ekrandaki boyuna uygun sürüm (yakınlaştırmada UiAgacYenile yeniden seçer)
            return e;
        }

        static string AgacSimge3D(Icons.Kind k) => U.Simge3DAdi(k, Color.white);

        Label AgacKaynak(VisualElement ust, Icons.Kind k)
        {
            var s = U.Gecirgen(ust);
            s.style.flexDirection = FlexDirection.Row;
            s.style.alignItems = Align.Center;
            s.style.marginBottom = 8;
            AgacSimgesi(s, k, 26f, 34f).style.marginRight = 10;
            var l = U.Kalin(s, "");
            l.style.fontSize = 22; l.style.color = AgBeyaz;
            return l;
        }

        void AgacGosterim(VisualElement ust, Color c, string metin)
        {
            var s = U.Gecirgen(ust);
            s.style.flexDirection = FlexDirection.Row;
            s.style.alignItems = Align.Center;
            s.style.marginTop = 4;
            var k = U.Gecirgen(s);
            k.style.width = 16; k.style.height = 16; k.style.marginRight = 10;
            Cerceve(k, 2, c, 5);
            var l = U.Yazi(s, metin, "kucuk");
            l.style.color = AgRenk(201, 209, 216, 255);
        }

        static void AgacAyrac(VisualElement ust)
        {
            var a = U.Gecirgen(ust);
            a.style.width = Length.Percent(100); a.style.height = 1;
            a.style.backgroundColor = AgRenk(47, 55, 66, 255);
            a.style.marginTop = 10; a.style.marginBottom = 10;
        }

        void AgacDugumKur(AgacDugum d)
        {
            var g = new AgacGorsel { d = d, boy = d.id == GelisimAgaci.Merkez ? 72f : d.argeMerkez ? 64f : (d.buyuk || d.arge != null ? 56f : 46f) };
            Vector2 p = AgacYer(d.konum);
            g.halo = U.Gecirgen(agacTuval);
            float hb = g.boy + 22f;
            Mutlak(g.halo, p.x - hb / 2f, p.y - hb / 2f, hb, hb);
            Cerceve(g.halo, 0, Color.clear, d.buyuk || d.ArGeDugumu ? 22f : 30f);
            g.halo.style.backgroundColor = U.A(AgYesil, 0.35f);

            g.kok = U.El(agacTuval);
            Mutlak(g.kok, p.x - g.boy / 2f, p.y - g.boy / 2f, g.boy, g.boy);
            g.kok.style.alignItems = Align.Center;
            g.kok.style.justifyContent = Justify.Center;
            g.kok.style.transformOrigin = new TransformOrigin(Length.Percent(50), Length.Percent(50));
            Cerceve(g.kok, U.Acik ? AgAcikDugumCerceve : 3f, AgGri, d.buyuk || d.ArGeDugumu ? 14f : 23f);
            g.kok.style.backgroundColor = AgZemin;
            g.kok.pickingMode = PickingMode.Position;
            g.ikon = AgacSimgesi(g.kok, d.simge, g.boy * (U.Acik ? 0.68f : 0.55f), g.boy * 0.86f);
            g.ikon.style.transformOrigin = new TransformOrigin(Length.Percent(50), Length.Percent(50));
            g.soru = U.Kalin(g.kok, "?");
            Mutlak(g.soru, 0, 0, -1, -1);
            g.soru.style.right = 0; g.soru.style.bottom = 0;
            g.soru.style.unityTextAlign = TextAnchor.MiddleCenter;
            g.soru.style.fontSize = 26; g.soru.style.color = U.Acik ? (Color)new Color32(44, 48, 80, 255) : AgRenk(108, 118, 130, 255);
            g.soru.style.transformOrigin = new TransformOrigin(Length.Percent(50), Length.Percent(50));

            g.seviye = U.Kalin(agacTuval, "");
            Mutlak(g.seviye, p.x - 40f, p.y + g.boy / 2f + 4f, 80f, 16f);
            g.seviye.style.unityTextAlign = TextAnchor.MiddleCenter;
            g.seviye.style.fontSize = U.Acik ? 13 : 11; g.seviye.style.color = AgRenk(201, 209, 216, 255);

            g.kok.RegisterCallback<PointerEnterEvent>(_ => { agacUstunde = g; AgacSec(g); });
            g.kok.RegisterCallback<PointerLeaveEvent>(_ => { if (agacUstunde == g) agacUstunde = null; });
            g.kok.RegisterCallback<ClickEvent>(e =>
            {
                if (e.button != 0 || agacSurukluyor || !agacAcik) return;   // u284: kapanış geçişinde tıklanmaz
                AgacTikla(g);
                e.StopPropagation();
            });
            agacGorseller.Add(g);
            agacSozluk[d.id] = g;
        }

        void AgacSec(AgacGorsel g)
        {
            if (agacSecili == g) return;
            agacSecili = g;
            agacBilgiAcilis = Time.unscaledTime;
            AgacBilgiYaz();
        }

        // ------------------------------------------------------------------ durum

        AgDurum AgacDurumu(AgacGorsel g)
        {
            var d = g.d;
            var up = UpgradeManager.I;
            var e = EconomyManager.I;
            if (!GelisimAgaci.Acik(d)) return AgDurum.Gizli;
            if (d.argeMerkez) return AgDurum.Merkez;
            if (d.arge != null)
            {
                var a = ArGe.I;
                var p = ArGe.Bul(d.arge);
                if (a == null || p == null) return AgDurum.Kilit;
                if (a.Tamam(p.id)) return AgDurum.Max;
                if (a.aktif == p.id || a.Sira.Contains(p.id)) return AgDurum.Surer;
                if (a.Engel(p).Length > 0) return AgDurum.Kilit;
                // Bir proje sürerken yeni proje sıraya girer, bedeli sırası gelince ödenir: para şimdi gerekmez
                return !string.IsNullOrEmpty(a.aktif) || e.FreeCash >= p.bedel ? AgDurum.Alinir : AgDurum.Pahali;
            }
            if (d.buyuk)
            {
                int lv = up.Level(d.kind), mx = UpgradeManager.Def(d.kind).MaxLevel;
                if (lv >= mx) return d.id == GelisimAgaci.Merkez ? AgDurum.Merkez : AgDurum.Max;
                if (up.IsLocked(d.kind)) return d.id == GelisimAgaci.Merkez ? AgDurum.Merkez : AgDurum.Kilit;
                if (d.id == GelisimAgaci.Merkez) return AgDurum.Merkez;
                return e.FreeCash >= up.NextCost(d.kind) ? AgDurum.Alinir : AgDurum.Pahali;
            }
            if (GelisimAgaci.Sahip(d.id)) return AgDurum.Max;
            return e.FreeCash >= d.bedel ? AgDurum.Alinir : AgDurum.Pahali;
        }

        int AgacSeviye(AgacDugum d, out int mx)
        {
            if (d.buyuk) { mx = UpgradeManager.Def(d.kind).MaxLevel; return UpgradeManager.I.Level(d.kind); }
            if (d.argeMerkez) { mx = ArGe.Projeler.Count; return ArGe.I != null ? ArGe.I.TamamSayisi : 0; }
            mx = 1;
            return GelisimAgaci.Sahip(d.id) ? 1 : 0;
        }

        long AgacBedel(AgacDugum d)
        {
            if (d.buyuk) return UpgradeManager.I.NextCost(d.kind);
            if (d.argeMerkez) return -1;
            if (d.arge != null) return GelisimAgaci.Sahip(d.id) ? -1 : (ArGe.Bul(d.arge)?.bedel ?? -1);
            return GelisimAgaci.Sahip(d.id) ? -1 : d.bedel;
        }

        void AgacDurumYenile()
        {
            float t = Time.unscaledTime;
            foreach (var g in agacGorseller)
            {
                var yeni = AgacDurumu(g);
                bool acikti = g.goruldu;
                g.durum = yeni;
                bool gizli = yeni == AgDurum.Gizli;
                if (!gizli && !acikti)
                {
                    g.goruldu = true;
                    if (!agacIlkYenileme) g.acilma = t;   // ilk açılışta efekt yok, sonradan açılanda var
                }
                Color c = yeni == AgDurum.Max ? AgYesil : yeni == AgDurum.Alinir ? AgBeyaz : yeni == AgDurum.Pahali ? AgKirmizi
                        : yeni == AgDurum.Surer ? GelisimAgaci.DalRenkleri[4]
                        : yeni == AgDurum.Merkez ? (g.d.argeMerkez ? GelisimAgaci.DalRenkleri[4] : (Color)UITheme.Accent) : AgGri;
                CerceveRengi(g.kok, c);
                // Açık temada düğümün zemini de duruma göre: alınmış yeşil, alınabilir sarı, pahalı pembe, kilitli gri, gizli koyu gri
                U.Zemin(g.kok, gizli ? AgGizliZemin : !U.Acik ? AgZemin
                             : yeni == AgDurum.Max ? (Color)new Color32(206, 240, 208, 255)
                             : yeni == AgDurum.Alinir ? (Color)new Color32(255, 240, 180, 255)
                             : yeni == AgDurum.Pahali ? (Color)new Color32(255, 224, 220, 255)
                             : yeni == AgDurum.Kilit ? (Color)new Color32(222, 226, 236, 255) : AgZemin);
                int lv = AgacSeviye(g.d, out int mx);
                string sv = gizli ? "" : g.d.ArGeDugumu ? ArGeEtiketi(g.d, lv, mx)
                          : g.d.buyuk && lv > 0 ? $"{lv}/{mx}" : (!g.d.buyuk && lv > 0 ? Dil.L("alındı") : "");
                U.Metin(g.seviye, sv);
            }
            agacIlkYenileme = false;
            agacCizgi.MarkDirtyRepaint();
        }

        /// <summary>Ar-Ge düğümünün altındaki küçük yazı: laboratuvarda tamamlanan sayısı, projede yüzde / sırada / tamam.</summary>
        static string ArGeEtiketi(AgacDugum d, int lv, int mx)
        {
            var a = ArGe.I;
            if (a == null) return "";
            if (d.argeMerkez) return a.Aktif != null ? $"%{a.Oran * 100f:0} · {lv}/{mx}" : $"{lv}/{mx}";
            if (lv > 0) return "tamam";
            if (a.aktif == d.arge) return $"%{a.Oran * 100f:0}";
            if (a.Sira.Contains(d.arge)) return Dil.L("sırada");
            return "";
        }

        // ------------------------------------------------------------------ bilgi kutusu

        void AgacBilgiYaz()
        {
            var g = agacSecili;
            if (g == null)
            {
                U.Metin(agacBilgiAd, Dil.L("GELİŞİM AĞACI"));
                U.Metin(agacBilgiDeger, Dil.L("Bir düğümün üstüne gel"));
                U.Renk(agacBilgiDeger, U.Acik ? U.Okunur(GelisimAgaci.DalRenkleri[0]) : GelisimAgaci.DalRenkleri[0]);
                U.Metin(agacBilgiAcik, Dil.L("Merkezden dışa doğru büyü. Her düğüm yanındakileri açar; küçük düğümler ucuz, kalıcı bonuslar."));
                U.Metin(agacBilgiSeviye, "");
                U.Goster(agacBar, false);
                U.Metin(agacBilgiAlt, "");
                return;
            }
            var d = g.d;
            var up = UpgradeManager.I;
            Color dalRengi = d.dal >= 0 ? GelisimAgaci.DalRenkleri[d.dal] : UITheme.Accent;
            U.Renk(agacBilgiDeger, U.Acik ? U.Okunur(dalRengi) : dalRengi);
            if (g.durum == AgDurum.Gizli)
            {
                U.Metin(agacBilgiAd, "?");
                U.Metin(agacBilgiDeger, Dil.L("Bilinmiyor"));
                U.Metin(agacBilgiAcik, Dil.F("Önce \"{0}\" al; sonra ne olduğu görünür.", GelisimAgaci.Bul(d.ust).Ad));
                U.Metin(agacBilgiSeviye, d.dal >= 0 ? GelisimAgaci.DalAdlari[d.dal].ToUpper() : "");
                U.Goster(agacBar, false);
                U.Metin(agacBilgiAlt, "");
                return;
            }
            U.Goster(agacBar, true);
            int lv = AgacSeviye(d, out int mx);
            if (d.ArGeDugumu)
            {
                ArGeBilgiYaz(d, lv, mx);
                AgacBarYaz();
                return;
            }
            if (d.buyuk)
            {
                var def = UpgradeManager.Def(d.kind);
                U.Metin(agacBilgiAd, def.name.ToUpper());
                U.Metin(agacBilgiDeger, lv < mx ? $"{def.levelNames[lv]}  ›  {def.levelNames[lv + 1]}" : Dil.F("{0} (en üst)", def.levelNames[lv]));
                U.Metin(agacBilgiAcik, lv < mx ? Dil.F("Sonraki: {0}", def.effect(lv + 1)) + (lv > 0 ? Dil.F("\nŞimdi: {0}", def.effect(lv)) : "") : Dil.F("Şimdi: {0}", def.effect(lv)));
                U.Metin(agacBilgiSeviye, Dil.F("SEVİYE: {0} / {1}", lv, mx));
                int gNow = up.DailyCost(d.kind), gNext = lv < mx ? def.DailyAt(lv + 1) : gNow;
                string kilit = lv < mx ? up.LockReason(d.kind) : "";
                U.Metin(agacBilgiAlt, kilit.Length > 0 ? $"Kilitli: {kilit}"
                                     : lv < mx ? Dil.F("Günlük gider {0} → {1} · tıkla: yükselt", Ft(gNow), Ft(gNext)) : Dil.L("Bu dal tamam"));
                U.Renk(agacBilgiAlt, kilit.Length > 0 ? U.Uyari : AgRenk(169, 179, 188, 255));
            }
            else
            {
                U.Metin(agacBilgiAd, d.ad.ToUpper());
                U.Metin(agacBilgiDeger, AgacBonusMetni(d));
                U.Metin(agacBilgiAcik, Dil.F("{0} dalında küçük, kalıcı bonus. Günlük gideri yok.", GelisimAgaci.DalAdlari[d.dal]));
                U.Metin(agacBilgiSeviye, lv > 0 ? Dil.L("ALINDI") : Dil.L("TEK SEFERLİK"));
                U.Metin(agacBilgiAlt, lv > 0 ? Dil.L("Bu düğüm tamam") : Dil.L("Tıkla: al"));
                U.Renk(agacBilgiAlt, AgRenk(169, 179, 188, 255));
            }
            AgacBarYaz();
        }

        void ArGeBilgiYaz(AgacDugum d, int lv, int mx)
        {
            var a = ArGe.I;
            var gri = AgRenk(169, 179, 188, 255);
            U.Renk(agacBilgiAlt, gri);
            if (a == null) return;
            if (d.argeMerkez)
            {
                var ak = a.Aktif;
                U.Metin(agacBilgiAd, Dil.L("AR-GE LABORATUVARI"));
                U.Metin(agacBilgiDeger, ak != null ? $"{ak.ad}: %{a.Oran * 100f:0}" : Dil.L("Araştırma yok"));
                U.Metin(agacBilgiAcik, Dil.L("Araştırma projeleri: bedeli peşin, oyun günleriyle ilerler, bitince kalıcı etki. Oyun kapalıyken de ilerler ") +
                                       Dil.F("(gerçek her saat {0:0.#} oyun günü). Aynı anda bir proje; {1} proje sıraya konabilir.", ArGe.CevrimdisiGunSaatBasi, ArGe.SiraSiniri) +
                                       (a.Sira.Count > 0 ? Dil.F("\nSırada: {0}", string.Join(", ", a.Sira.ConvertAll(x => ArGe.Bul(x)?.ad ?? x))) : ""));
                U.Metin(agacBilgiSeviye, Dil.F("TAMAMLANAN: {0} / {1} · harcanan {2}", lv, mx, Ft(a.harcanan)));
                U.Metin(agacBilgiAlt, ak != null ? Dil.F("{0:0.#} gün kaldı", a.KalanGun) : Dil.L("Aşağıdaki projelerden birine tıkla"));
                return;
            }
            var p = ArGe.Bul(d.arge);
            if (p == null) return;
            U.Metin(agacBilgiAd, p.ad.ToUpper());
            U.Metin(agacBilgiDeger, p.etki);
            string once = "";
            if (p.onKosul.Length > 0)
            {
                var adlar = new List<string>();
                foreach (var k in p.onKosul) adlar.Add((a.Tamam(k) ? "✓ " : "") + ArGe.Bul(k).ad);
                once = Dil.F("\nÖnce: {0}", string.Join(", ", adlar));
            }
            U.Metin(agacBilgiAcik, p.aciklama + once);
            bool tamam = a.Tamam(p.id), aktif = a.aktif == p.id, sirada = a.Sira.Contains(p.id);
            U.Metin(agacBilgiSeviye, tamam ? Dil.L("TAMAMLANDI") : aktif ? Dil.L("ARAŞTIRILIYOR") : sirada ? Dil.L("SIRADA") : Dil.F("{0:0} OYUN GÜNÜ", p.gun));
            string engel = tamam || aktif || sirada ? "" : a.Engel(p);
            U.Metin(agacBilgiAlt, tamam ? Dil.L("Kalıcı etki açık")
                               : aktif ? Dil.F("{0:0.#} gün kaldı", a.KalanGun)
                               : sirada ? Dil.L("Bedeli sırası gelince ödenir · tıkla: sıradan çıkar")
                               : engel.Length > 0 ? Dil.F("Kilitli: {0}", engel)
                               : !string.IsNullOrEmpty(a.aktif) ? Dil.L("Tıkla: sıraya ekle (bedeli sırası gelince)") : Dil.L("Tıkla: araştırmayı başlat"));
            if (engel.Length > 0) U.Renk(agacBilgiAlt, U.Uyari);
        }

        static string AgacBonusMetni(AgacDugum d)
        {
            float simdi = GelisimAgaci.Bonus(d.tip);
            bool alindi = GelisimAgaci.Sahip(d.id);
            float once = alindi ? simdi - d.miktar : simdi, sonra = alindi ? simdi : simdi + d.miktar;
            if (d.tip == BonusTip.SenYokken) return Dil.F("Sen yokken +{0:0} saat  ›  +{1:0} saat", once, sonra);
            if (d.tip == BonusTip.Moral) return Dil.F("Moral +{0:0}  ›  +{1:0} puan", once * 100f, sonra * 100f);
            string ad = d.tip == BonusTip.Komisyon ? Dil.L("Komisyon") : d.tip == BonusTip.Siparis ? Dil.L("Sipariş") : d.tip == BonusTip.Hiz ? Dil.L("Kurye hızı") : Dil.L("Başvuru");
            return $"{ad} +%{once * 100f:0}  ›  +%{sonra * 100f:0}";
        }

        void AgacBarYaz()
        {
            var g = agacSecili;
            if (g == null || g.durum == AgDurum.Gizli) return;
            long bedel = AgacBedel(g.d);
            long serbest = EconomyManager.I.FreeCash;
            float dol; string yazi; Color renk;
            var ag = ArGe.I;
            bool argeSurer = ag != null && (g.d.argeMerkez ? ag.Aktif != null : g.d.arge != null && ag.aktif == g.d.arge);
            bool argeSirada = ag != null && g.d.arge != null && ag.Sira.Contains(g.d.arge);
            if (argeSurer) { dol = ag.Oran; yazi = Dil.F("Araştırılıyor %{0:0} · {1:0.#} gün", ag.Oran * 100f, ag.KalanGun); renk = U.A(GelisimAgaci.DalRenkleri[4], 0.55f); }
            else if (argeSirada) { dol = 0f; yazi = Dil.F("Sırada · {0} sırası gelince", Ft(bedel)); renk = AgGri; }
            else if (g.d.argeMerkez) { dol = 0f; yazi = Dil.L("Araştırma yok"); renk = AgGri; }
            else if (bedel < 0) { dol = 1f; yazi = g.d.arge != null ? Dil.L("Tamamlandı") : Dil.L("En üst seviye"); renk = AgRenk(47, 90, 51, 255); }
            else if (g.durum == AgDurum.Kilit) { dol = 0f; yazi = Dil.F("Kilitli · {0}", Ft(bedel)); renk = AgGri; }
            else
            {
                dol = Mathf.Clamp01(bedel > 0 ? serbest / (float)bedel : 1f);
                yazi = $"{Ft(System.Math.Max(0, serbest))} / {Ft(bedel)}";
                renk = serbest >= bedel ? AgRenk(47, 90, 51, 255) : AgRenk(110, 40, 44, 255);
            }
            float flas = Time.unscaledTime - agacBarFlas;
            if (flas < 0.6f) renk = Color.Lerp(AgKirmizi, renk, flas / 0.6f);
            agacBarDolgu.style.width = Length.Percent(dol * 100f);
            U.Zemin(agacBarDolgu, renk);
            U.Metin(agacBarYazi, yazi);
        }

        // ------------------------------------------------------------------ tıklama

        void AgacTikla(AgacGorsel g)
        {
            AgacSec(g);
            AgacDurumYenile();
            AgacBilgiYaz();
            var d = g.d;
            float t = Time.unscaledTime;
            if (d.argeMerkez) return;   // laboratuvar: yalnız bilgi
            switch (g.durum)
            {
                case AgDurum.Gizli:
                case AgDurum.Kilit:
                    g.sallanma = t;
                    return;
                case AgDurum.Pahali:
                    g.sallanma = t;
                    agacBarFlas = t;
                    GameSounds.Play(Sfx.Kotu);
                    return;
                case AgDurum.Max:
                    return;
                case AgDurum.Surer:
                    // Sıradaki projeye tıklamak onu sıradan çıkarır; araştırılan proje durdurulamaz
                    if (d.arge != null && ArGe.I != null && ArGe.I.Sira.Contains(d.arge)) { ArGe.I.SiradanCikar(d.arge); AgacDurumYenile(); AgacBilgiYaz(); }
                    else g.sallanma = t;
                    return;
            }
            if (d.arge != null)
            {
                var a = ArGe.I;
                var p = ArGe.Bul(d.arge);
                if (a == null || p == null || a.Engel(p).Length > 0) { g.sallanma = t; return; }
                bool siraya = !string.IsNullOrEmpty(a.aktif);
                if (siraya)
                {
                    if (a.Baslat(p)) AgacSatinAlindi(g); else g.sallanma = t;
                    return;
                }
                ConfirmIfExpensive(p.bedel, "Ar-Ge",
                    Dil.F("{0}: {1:0} oyun günü sürer, bitince {2}. Bedel {3} peşin. Serbest kasan {4}.", p.ad, p.gun, p.etki, Ft(p.bedel), Ft(EconomyManager.I.FreeCash)),
                    () => { if (a.Baslat(p)) AgacSatinAlindi(g); else { g.sallanma = Time.unscaledTime; agacBarFlas = Time.unscaledTime; } });
                return;
            }
            if (d.buyuk)
            {
                var up = UpgradeManager.I;
                int lv = up.Level(d.kind);
                int cost = up.NextCost(d.kind);
                if (cost < 0 || up.IsLocked(d.kind)) { g.sallanma = t; return; }
                var def = UpgradeManager.Def(d.kind);
                ConfirmIfExpensive(cost, Dil.L("Geliştirme"),
                    Dil.F("{0}: {1}. Kurulum {2}, sonra günlük {3} gider. ", def.name, def.LevelText(lv + 1), Ft(cost), Ft(def.DailyAt(lv + 1))) +
                    Dil.F("Serbest kasan {0}. Kurulum bedeli geri gelmez.", Ft(EconomyManager.I.FreeCash)),
                    () => { if (up.Buy(d.kind)) AgacSatinAlindi(g); else { g.sallanma = Time.unscaledTime; agacBarFlas = Time.unscaledTime; } });
            }
            else if (GelisimAgaci.KucukAl(d)) AgacSatinAlindi(g);
            else { g.sallanma = t; agacBarFlas = t; GameSounds.Play(Sfx.Kotu); }
        }

        void AgacSatinAlindi(AgacGorsel g)
        {
            float t = Time.unscaledTime;
            g.patlama = t;
            int lv = AgacSeviye(g.d, out int mx);
            GameSounds.Play(lv >= mx ? Sfx.Buyuk : Sfx.Iyi);
            Vector2 p = AgacYer(g.d.konum);
            Color c = g.d.dal >= 0 ? GelisimAgaci.DalRenkleri[g.d.dal] : UITheme.Accent;
            // Halka
            var halka = U.Gecirgen(agacEfekt);
            Cerceve(halka, 3, AgBeyaz, 60f);
            agacParcaciklar.Add(new AgacParcacik { e = halka, p = p, bas = t, omur = 0.55f, halka = true });
            // Parçacıklar
            for (int i = 0; i < 14; i++)
            {
                float a = i / 14f * Mathf.PI * 2f + Random.Range(-0.2f, 0.2f);
                float hiz = Random.Range(90f, 170f);
                var e = U.Gecirgen(agacEfekt);
                float s = Random.Range(4f, 8f);
                e.style.position = Position.Absolute;
                e.style.width = s; e.style.height = s;
                Cerceve(e, 0, Color.clear, s);
                e.style.backgroundColor = i % 3 == 0 ? AgBeyaz : c;
                agacParcaciklar.Add(new AgacParcacik { e = e, p = p, v = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * hiz, bas = t, omur = Random.Range(0.5f, 0.8f) });
            }
            // Merkezden düğüme ışık akışı
            agacAkisYolu.Clear();
            foreach (var k in GelisimAgaci.Yol(g.d)) agacAkisYolu.Add(AgacYer(k));
            agacAkisBas = t;
            AgacDurumYenile();
            AgacBilgiYaz();
        }

        // ------------------------------------------------------------------ çizgiler (Painter2D)

        void AgacCizgileriCiz(MeshGenerationContext ctx)
        {
            var p = ctx.painter2D;
            p.lineCap = LineCap.Round;
            // Önce sönük, sonra parlak (alınmış) bağlar
            for (int gecis = 0; gecis < 2; gecis++)
                foreach (var d in GelisimAgaci.Dugumler)
                {
                    if (d.id == GelisimAgaci.Merkez) continue;
                    var ust = d.ust != null ? GelisimAgaci.Bul(d.ust) : GelisimAgaci.Bul(GelisimAgaci.Merkez);
                    if (ust == null) continue;
                    bool parlak = GelisimAgaci.Sahip(d.id) && GelisimAgaci.Sahip(ust.id);
                    if ((gecis == 1) != parlak) continue;
                    Vector2 a = AgacYer(ust.konum), b = AgacYer(d.konum);
                    if (parlak)
                    {
                        p.strokeColor = U.Acik ? U.A(UITheme.Accent, 0.28f) : new Color(1f, 1f, 1f, 0.18f);
                        p.lineWidth = 9f;
                        p.BeginPath(); p.MoveTo(a); p.LineTo(b); p.Stroke();
                        p.strokeColor = U.Acik ? (Color)UITheme.Accent : AgBeyaz;
                        p.lineWidth = U.Acik ? 5f : 3f;
                    }
                    else
                    {
                        p.strokeColor = GelisimAgaci.Acik(d) ? AgSolukCizgi : U.A(AgSolukCizgi, U.Acik ? 0.7f : 0.45f);
                        p.lineWidth = U.Acik ? 3.5f : 2f;
                    }
                    p.BeginPath(); p.MoveTo(a); p.LineTo(b); p.Stroke();
                }

            // Satın alma ışığı: yol boyunca akan parlak nokta ve iz
            float k = (Time.unscaledTime - agacAkisBas) / 0.7f;
            if (k >= 0f && k < 1f && agacAkisYolu.Count >= 2)
            {
                float toplam = 0f;
                for (int i = 1; i < agacAkisYolu.Count; i++) toplam += Vector2.Distance(agacAkisYolu[i - 1], agacAkisYolu[i]);
                Vector2 bas = YolNoktasi(Mathf.Max(0f, k - 0.25f) * toplam), son = YolNoktasi(k * toplam);
                p.strokeColor = U.Acik ? new Color(1f, 0.76f, 0.12f, 0.75f) : new Color(1f, 1f, 1f, 0.55f);
                p.lineWidth = 7f;
                p.BeginPath(); p.MoveTo(bas); p.LineTo(son); p.Stroke();
                p.fillColor = U.Acik ? new Color(1f, 0.76f, 0.12f) : Color.white;
                p.BeginPath(); p.Arc(son, 7f, 0f, 360f); p.Fill();
            }
        }

        Vector2 YolNoktasi(float uzaklik)
        {
            for (int i = 1; i < agacAkisYolu.Count; i++)
            {
                float l = Vector2.Distance(agacAkisYolu[i - 1], agacAkisYolu[i]);
                if (uzaklik <= l || i == agacAkisYolu.Count - 1)
                    return Vector2.Lerp(agacAkisYolu[i - 1], agacAkisYolu[i], l > 0f ? Mathf.Clamp01(uzaklik / l) : 1f);
                uzaklik -= l;
            }
            return agacAkisYolu[agacAkisYolu.Count - 1];
        }

        // ------------------------------------------------------------------ her kare

        /// <summary>
        /// u284: tuvalin yeri ve ölçeği. gecis (açılış / kapanış geçişinin ek ölçeği) ekranın ortası çevresinde uygulanır:
        /// ağaç köşeden değil ortadan büyür.
        /// </summary>
        void AgacTuvalYerlestir(float gecis)
        {
            float pw = agacPerde.resolvedStyle.width, ph = agacPerde.resolvedStyle.height;
            Vector2 c = new Vector2(pw * 0.5f, ph * 0.5f);
            Vector2 p = c + (agacKay - c) * gecis;
            float z = agacZoom * gecis;
            agacTuval.style.left = p.x;
            agacTuval.style.top = p.y;
            agacTuval.style.scale = new Scale(new Vector3(z, z, 1f));
        }

        void UiAgacYenile()
        {
            bool basladi = GameBootstrap.I != null && GameBootstrap.I.Started;
            // u284: Gelişim sekmesi = ağaç. Eskiden sekme penceresi bir kare görünüp UiGelisim.Acildi'de açılıyordu (pencere
            // bir an parlıyordu); artık sekme seçilince hemen. Pencere bu sekmede hiç gösterilmez (UiPencereYenile).
            bool goster = panelOpen && tab == Tab.Gelistirmeler && basladi;
            agacAcik = goster;
            // u285: ağaç açılmadan önce pencerede aynı menünün hangi sekmesi açıktı (Kapat oraya döner)
            if (!panelOpen) agacSonPencereSekmesi = null;
            else if (tab != Tab.Gelistirmeler) agacSonPencereSekmesi = tab;
            if (goster && !agacOncekiGoster)
            {
                agacDonus = agacSonPencereSekmesi.HasValue && GroupIndexOf(agacSonPencereSekmesi.Value) == GroupIndexOf(Tab.Gelistirmeler)
                            ? agacSonPencereSekmesi : null;
                AgacSuruklemeBitir();
            }
            if (!goster && agacOncekiGoster) AgacSuruklemeBitir();
            agacOncekiGoster = goster;
            if (agacPerde == null)
            {
                if (!basladi || UpgradeManager.I == null) return;
                // u284: ağaç ilk açılışta değil oyun başında kurulur (yükleme perdesinin altında): ilk açılıştaki takılma yok
                UiAgacKur();
                U.Goster(agacPerde, false);
                if (!goster) return;
            }

            // u284: geçiş. Açılış: harita üstünde saydamdan belirir, ağaç %92'den büyüyerek yerine oturur. Kapanış: hafifçe
            // büyüyerek söner, altındaki harita / pencere görünür. İlk açılışta yerleşim hesaplanmadan (genişlik 0) başlamaz:
            // ağaç önce köşede çizilip sonra ortaya zıplıyordu.
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            if (goster)
            {
                if (!U.Gorunur(agacPerde)) { agacGor = 0f; agacPerde.style.opacity = 0f; U.Goster(agacPerde, true); }
                if (agacKayHazir) agacGor = Mathf.Min(1f, agacGor + dt / AgacAcilisSn);
            }
            else
            {
                if (!U.Gorunur(agacPerde)) { agacGor = 0f; return; }
                agacGor = Mathf.Max(0f, agacGor - dt / AgacKapanisSn);
                if (agacGor <= 0f) { U.Goster(agacPerde, false); agacZoomHedef = -1f; return; }
            }
            float yumusak = agacGor * agacGor * (3f - 2f * agacGor);
            agacPerde.style.opacity = yumusak;
            float gecisOlcek = goster ? Mathf.Lerp(0.92f, 1f, yumusak) : Mathf.Lerp(1.04f, 1f, yumusak);
            if (!goster)
            {
                agacPerde.pickingMode = PickingMode.Ignore;
                AgacTuvalYerlestir(gecisOlcek);
                return;   // kapanırken ağaç donuk: yalnız solar
            }

            // Ortada bir kutu (onay, olay kartı) açıkken ağaç tıklanmaz ama soluklaşmaz
            agacPerde.pickingMode = UiSerbest && agacGor > 0.5f ? PickingMode.Position : PickingMode.Ignore;
            float t = Time.unscaledTime;

            // İlk açılışta ağacı ortala
            float pw = agacPerde.resolvedStyle.width, ph = agacPerde.resolvedStyle.height;
            if (!agacKayHazir && pw > 10f && ph > 10f)
            {
                agacKayHazir = true;
                agacZoom = Mathf.Clamp(Mathf.Min(pw / 1300f, ph / 1050f), 0.5f, 1.2f);
                agacKay = new Vector2(pw / 2f - AgacOrtaX * agacZoom, ph / 2f - (AgacOrtaY + 110f) * agacZoom);   // Ar-Ge dalı da görünsün
            }
            // u284: tekerlekle yakınlaştırma hedefe yumuşakça (imlecin altındaki nokta sabit)
            if (agacZoomHedef > 0f)
            {
                agacZoom = Mathf.Lerp(agacZoom, agacZoomHedef, 1f - Mathf.Exp(-dt * 14f));
                if (Mathf.Abs(agacZoom - agacZoomHedef) < 0.002f) { agacZoom = agacZoomHedef; agacZoomHedef = -1f; }
                agacKay = agacZoomCapa - agacZoomNokta * agacZoom;
            }
            AgacTuvalYerlestir(gecisOlcek);

            if (t >= agacAgirZaman)
            {
                agacAgirZaman = t + 0.125f;
                // u313: yakınlaştırma yerleşimi değiştirmez (ölçek): ağaç tam açık ve durgunken %15'ten çok değiştiyse ikonların
                // ekrandaki boyuna uygun sürümü yeniden seçilir
                if (agacGor >= 0.999f && agacZoomHedef < 0f && (agacIkonZoom < 0f || Mathf.Abs(agacZoom - agacIkonZoom) > agacIkonZoom * 0.15f))
                {
                    agacIkonZoom = agacZoom;
                    U.IkonlariYenidenSec(agacTuval);
                }
                AgacDurumYenile();
                AgacBilgiYaz();
                var e = EconomyManager.I;
                U.Metin(agacKasa, Ft(e.FreeCash));
                long ort = Buyume.OrtalamaNet(7);
                U.Metin(agacKar, (ort >= 0 ? "+" : "−") + Ft(System.Math.Abs(ort)) + Dil.L("/gün"));
                U.Metin(agacCarpan, $"×{Buyume.KomisyonCarpani:0.00}");
                U.Metin(agacMarka, Dil.F("{0} tecrübe", Tecrube.Veri.puan));
                int bekleyen = EventManager.I != null ? EventManager.I.Bekleyen : 0;
                U.Goster(agacBekleyen, bekleyen > 0);
                if (bekleyen > 0) U.Metin(agacBekleyen, Dil.F("{0} kart bekliyor · çıkınca açılır", bekleyen));
                long deger = Marka.SirketDegeri;
                int puan = Marka.PuanFor((long)(deger * Marka.Pay));
                U.Metin(agacDeger, Dil.F("Şirketin değeri {0}", Ft(deger)) + (Marka.Pay < 0.999f ? Dil.F(" (payın %{0:0})", Marka.Pay * 100f) : "") + Dil.F(" · satarsan {0} tecrübe puanı", Marka.SatisTecrubesi));
                string engel = Marka.SatisEngeli;
                U.Goster(agacEngel, engel.Length > 0);
                if (engel.Length > 0) U.Metin(agacEngel, Dil.F("Satış için: {0}.", engel));
                U.Goster(agacSat, engel.Length == 0);
                if (engel.Length == 0) U.Metin(agacSat, Dil.F("Şirketi sat ve yeni şehre geç — {0} tecrübe", Marka.SatisTecrubesi));
            }
            else AgacBarYaz();

            // Düğüm efektleri
            foreach (var g in agacGorseller)
            {
                float s = 1f, dx = 0f;
                // Alınabilir: nabız
                if (g.durum == AgDurum.Alinir) s *= 1f + 0.05f * (0.5f + 0.5f * Mathf.Sin(t * 4f + g.d.konum.x * 0.01f));
                // Satın alma: büyüyüp sönme
                float pk = (t - g.patlama) / 0.4f;
                if (pk >= 0f && pk < 1f) s *= 1f + 0.35f * (1f - pk) * (1f - pk);
                // Sallanma
                float sk = (t - g.sallanma) / 0.35f;
                if (sk >= 0f && sk < 1f) dx = Mathf.Sin(sk * 30f) * 6f * (1f - sk);
                g.kok.style.scale = new Scale(new Vector3(s, s, 1f));
                g.kok.style.translate = new Translate(dx, 0f);
                // Hale: en üst seviye yeşil, merkez şirket renginde
                bool halo = g.durum == AgDurum.Max || g.durum == AgDurum.Merkez;
                U.Goster(g.halo, halo);
                if (halo)
                {
                    g.halo.style.opacity = 0.35f + 0.25f * Mathf.Sin(t * 2f + g.d.konum.y * 0.01f);
                    U.Zemin(g.halo, U.A(g.durum == AgDurum.Merkez ? (Color)UITheme.Accent : AgYesil, 0.45f));
                }
                // "?" açılması: soru dönerek kaybolur, ikon büyüyerek gelir
                bool gizli = g.durum == AgDurum.Gizli;
                float ak = (t - g.acilma) / 0.5f;
                if (gizli)
                {
                    U.Goster(g.soru, true); g.soru.style.opacity = 1f; g.soru.style.rotate = new Rotate(new Angle(0f, AngleUnit.Degree));
                    U.Goster(g.ikon, false);
                }
                else if (ak >= 0f && ak < 1f)
                {
                    U.Goster(g.soru, true);
                    g.soru.style.opacity = 1f - ak;
                    g.soru.style.rotate = new Rotate(new Angle(ak * 540f, AngleUnit.Degree));
                    U.Goster(g.ikon, true);
                    g.ikon.style.opacity = ak;
                    float isc = 0.4f + 0.6f * ak;
                    g.ikon.style.scale = new Scale(new Vector3(isc, isc, 1f));
                }
                else
                {
                    U.Goster(g.soru, false);
                    U.Goster(g.ikon, true);
                    g.ikon.style.opacity = g.durum == AgDurum.Kilit ? (U.Acik ? 0.8f : 0.4f) : 1f;
                    g.ikon.style.scale = new Scale(Vector3.one);
                }
            }

            // Parçacıklar ve halka
            for (int i = agacParcaciklar.Count - 1; i >= 0; i--)
            {
                var pc = agacParcaciklar[i];
                float k = (t - pc.bas) / pc.omur;
                if (k >= 1f) { pc.e.RemoveFromHierarchy(); agacParcaciklar.RemoveAt(i); continue; }
                if (pc.halka)
                {
                    float r = Mathf.Lerp(30f, 90f, k);
                    Mutlak(pc.e, pc.p.x - r, pc.p.y - r, r * 2f, r * 2f);
                    Cerceve(pc.e, 3f * (1f - k) + 1f, AgBeyaz, r);   // daire kalsın
                    pc.e.style.opacity = 1f - k;
                }
                else
                {
                    Vector2 q = pc.p + pc.v * (t - pc.bas) * (1f - 0.5f * k);
                    pc.e.style.left = q.x; pc.e.style.top = q.y;
                    pc.e.style.opacity = 1f - k;
                }
            }

            // Bilgi kutusu yumuşak açılış
            float bk = Mathf.Clamp01((t - agacBilgiAcilis) / 0.18f);
            agacBilgi.style.opacity = 0.35f + 0.65f * bk;
            agacBilgi.style.translate = new Translate(0f, (1f - bk) * 10f);

            if (t - agacAkisBas < 0.75f) agacCizgi.MarkDirtyRepaint();
        }
    }
}
