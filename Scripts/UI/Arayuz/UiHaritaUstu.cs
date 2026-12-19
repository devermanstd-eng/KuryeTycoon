using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Haritanın üstündeki UI Toolkit parçaları:
    ///  • Alt sol araç çubuğu: yakınlaş/uzaklaş, döndür, tüm harita, lejant, 3D/düz, harita katmanı menüsü ve açıklaması.
    ///  • Sağ alt "Olaylar" kartı: üstte tıklanabilir Dikkat listesi (UyariListesi.cs), altında son olaylar (eski akış). Tek yerde.
    ///  • Sol üst haftalık hedef kutusu (pencere kapalıyken).
    /// </summary>
    public partial class GameUI
    {
        // ------------------------------------------------------------------ harita araç çubuğu

        VisualElement aracKok, katmanMenu, katmanDugme;
        Label katmanDugmeYazi, lejantYazi, gorunumYazi, katmanNot;
        readonly List<(VisualElement kok, Label ad, HeatMode m)> katmanOgeleri = new List<(VisualElement, Label, HeatMode)>();

        static string[] _KatmanAciklamalari_d; static int _KatmanAciklamalari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] KatmanAciklamalari => Dil.Kur(ref _KatmanAciklamalari_d, ref _KatmanAciklamalari_s, () => new string[] {
            Dil.L("Sadece şehir"), Dil.L("Son 7 gün: nereden sipariş geliyor"), Dil.L("İptal, pahalı bulan, yoğunlukta kaçan"),
            Dil.L("Hangi mahalleye geç gidiliyor"), Dil.L("Şu an müsait kuryeye uzaklık"), Dil.L("Dükkan başına günlük kâr"),
        });

        VisualElement AracEkle(VisualElement grup, string yazi, System.Action tik, string ipucu, Icons.Kind? simge = null)
        {
            var a = U.Tikla(U.El(grup, "arac"), tik);
            if (simge.HasValue) U.Simge(a, simge.Value, Color.white, 0f, "arac-simge");
            if (!string.IsNullOrEmpty(yazi))
            {
                var l = U.Kalin(a, yazi, "arac-yazi");
                if (simge.HasValue) l.AddToClassList("simgeli");
            }
            if (!string.IsNullOrEmpty(ipucu)) Ipucu(a, ipucu);
            return a;
        }

        void UiHaritaKur()
        {
            aracKok = U.Gecirgen(katHud, "harita-arac");
            aracKok.style.left = DockW + 10f;

            var g1 = U.El(aracKok, "arac-grup");
            AracEkle(g1, "+", () => MapCamera.I?.ZoomStep(1.5f), Dil.L("Yakınlaş (tekerlek)"));
            AracEkle(g1, "−", () => MapCamera.I?.ZoomStep(-1.5f), Dil.L("Uzaklaş (tekerlek)"));
            AracEkle(g1, "↺", () => MapCamera.I?.Rotate(-45f), Dil.L("Sola döndür (Q)"));
            AracEkle(g1, "↻", () => MapCamera.I?.Rotate(45f), Dil.L("Sağa döndür (E)"));
            AracEkle(g1, Dil.L("Tümü"), () => MapCamera.I?.ResetView(), Dil.L("Bütün haritayı göster (0)"));

            var g2 = U.El(aracKok, "arac-grup");
            var lej = AracEkle(g2, Dil.L("Lejant"), () => legendOpen = !legendOpen, Dil.L("Haritadaki renk ve simgelerin anlamı"));
            lejantYazi = lej.Q<Label>();
            var gor = AracEkle(g2, Dil.L("Düz harita"), () => MapCamera.I?.ToggleFlatMode(), Dil.L("Düz harita / 3D görünüm (M)"));
            gorunumYazi = gor.Q<Label>();

            var g3 = U.El(aracKok, "arac-grup");
            katmanDugme = AracEkle(g3, Dil.L("Harita katmanı ▲"), () => heatMenuOpen = !heatMenuOpen,
                Dil.L("Harita katmanları: sipariş yoğunluğu, kaçan siparişler, teslimat süresi, kurye kapsaması, dükkan kârlılığı (H: sırayla)"));
            katmanDugmeYazi = katmanDugme.Q<Label>();
            katmanMenu = U.El(g3, "katman-menu");
            katmanMenu.style.left = 0;
            for (int i = 0; i < HeatModeCount; i++)
            {
                var m = (HeatMode)i;
                var oge = U.Tikla(U.El(katmanMenu, "katman-oge"), () => SetHeat(m));
                var ad = U.Kalin(oge, HeatName(m), "katman-ad");
                U.Yazi(oge, KatmanAciklamalari[i], "katman-aciklama");
                katmanOgeleri.Add((oge, ad, m));
            }
            U.Goster(katmanMenu, false);

            var yardim = U.El(aracKok, "arac-grup");
            var soru = AracEkle(yardim, "?", null, null);
            Ipucu(soru, Dil.L("Harita kısayolları\nTekerlek: yakınlaş · sol sürükle: kaydır · sağ sürükle ya da Q/E: döndür\n") +
                        Dil.L("N: kuzey · M: düz harita · 0: tüm harita · H: harita katmanları\n") +
                        Dil.L("Boşluk: duraklat · 1–8: hız · Esc: menü · F10: fotoğraf modu"));

            katmanNot = U.Yazi(aracKok, "", "katman-not");
            U.Goster(katmanNot, false);
        }

        void UiHaritaYenile(bool agir)
        {
            var mc = MapCamera.I;
            U.Goster(katmanMenu, heatMenuOpen);
            if (heatMenuOpen)
                foreach (var (kok, ad, m) in katmanOgeleri)
                {
                    bool sec = m == heatMode;
                    if (sec) U.Zemin(kok, U.A(UITheme.Accent, 0.3f)); else ZeminSil(kok);
                }
            U.Metin(katmanDugmeYazi, HeatButtonText);
            if (heatMode != HeatMode.Kapali) U.Zemin(katmanDugme, U.A(UITheme.Accent, 0.35f)); else ZeminSil(katmanDugme);
            U.Metin(lejantYazi, legendOpen ? Dil.L("Lejant ✓") : Dil.L("Lejant"));
            if (mc != null) U.Metin(gorunumYazi, mc.FlatMode ? Dil.L("3D görünüm") : Dil.L("Düz harita"));
            bool not = heatMode != HeatMode.Kapali;
            U.Goster(katmanNot, not);
            if (not && agir) U.Metin(katmanNot, HeatCaption);
        }

        /// <summary>
        /// Haritanın üstündeki UI Toolkit kutularının dikdörtgenleri (GUI koordinatı = panel birimi). Harita etiketleri yerleşirken
        /// bunları dolu sayar ve yanlarına kaymayı dener (UiHaritaEtiketleri). Etiketler kutuların altında çizilir: eskiden IMGUI
        /// kutuların üstüne çizdiği için kesişen etiket hiç çizilmiyordu (16.11).
        /// </summary>
        readonly List<Rect> uiHaritaDolu = new List<Rect>();

        void UiHaritaUstuDolu(List<Rect> hedef)
        {
            uiHaritaDolu.Clear();
            void Ekle(VisualElement e)
            {
                if (e == null || !U.Gorunur(e)) return;
                var r = e.worldBound;
                if (r.width > 1f && r.height > 1f && !float.IsNaN(r.x)) uiHaritaDolu.Add(new Rect(r.x - 4f, r.y - 4f, r.width + 8f, r.height + 8f));
            }
            Ekle(hedefKok);
            Ekle(olayKok);
            Ekle(aracKok);
            Ekle(durumKok);
            if (HudV2) { Ekle(v2Durum); Ekle(dockKok); Ekle(ustMarka); Ekle(v2Mesaj); }
            if (heatMenuOpen) Ekle(katmanMenu);
            Ekle(telKok);        // kurye telefonu (kayarken de)
            Ekle(binaKok);       // bina kartı
            Ekle(rehberKart);
            if (bildirimKok != null && U.Gorunur(bildirimKok))
                foreach (var b in bildirimKok.Children()) Ekle(b);   // bildirimler tek tek (aralarındaki harita boş)
            hedef?.AddRange(uiHaritaDolu);
        }

        // ------------------------------------------------------------------ olaylar kartı (Dikkat + son olaylar)

        VisualElement olayKok, olayDikkat, olayAyrac, olayAkis, olayBaslikSimge, olayKenar;
        Label olayBaslik, olayOk;
        readonly List<(VisualElement kok, VisualElement nokta, Label yazi)> dikkatSatirlari = new List<(VisualElement, VisualElement, Label)>();
        readonly List<(VisualElement kok, VisualElement nokta, Label yazi)> akisSatirlari = new List<(VisualElement, VisualElement, Label)>();
        float uyariToplamaAni;
        const int OlayDikkatMax = 4, OlayAkisMax = 4;
        const string OlaylarKucukKey = "KuryeTycoon.OlaylarKucuk";

        static bool OlaylarKucuk
        {
            get { return PlayerPrefs.GetInt(OlaylarKucukKey, 0) == 1; }
            set { PlayerPrefs.SetInt(OlaylarKucukKey, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        void UiOlaylarKur()
        {
            olayKok = U.El(katHud, "olaylar");
            olayKenar = V2Zemin(olayKok, V2YayKart).kenar;   // HUD v2: krem zemin; uyarı varken kenar kırmızı
            var bas = U.Tikla(U.El(olayKok, "olaylar-baslik"), () => OlaylarKucuk = !OlaylarKucuk);
            olayBaslikSimge = U.Simge(bas, Icons.Kind.Warning, U.Uyari, 14f);
            olayBaslik = U.Kalin(bas, "", "kucuk", "olaylar-baslik-yazi");
            olayBaslik.style.marginLeft = 8;
            U.Gecirgen(bas, "bosluk");
            olayOk = U.Yazi(bas, "▼", "kucuk", "soluk");
            Ipucu(bas, Dil.L("Tıkla: küçült / aç"));

            olayDikkat = U.Gecirgen(olayKok, "kolon");
            for (int i = 0; i < OlayDikkatMax; i++)
            {
                int k = i;
                var kok = U.Tikla(U.El(olayDikkat, "olay-oge", "tiklanir"), () => { if (k < uyarilar.Count) UyariyaGit(uyarilar[k]); });
                var nokta = U.Gecirgen(kok, "olay-nokta");
                var yazi = U.Yazi(kok, "", "olay-yazi", "tek-satir");
                U.Simge(kok, Icons.Kind.Flag, Color.white, 0f, "olay-git");
                dikkatSatirlari.Add((kok, nokta, yazi));
            }
            olayAyrac = U.Gecirgen(olayKok, "olaylar-ayrac");
            olayAkis = U.Gecirgen(olayKok, "kolon");
            for (int i = 0; i < OlayAkisMax; i++)
            {
                int k = i;
                var kok = U.Tikla(U.El(olayAkis, "olay-oge"), () => AkisSatirinaTikla(k));
                var nokta = U.Gecirgen(kok, "olay-nokta");
                var yazi = U.Yazi(kok, "", "olay-yazi", "tek-satir");
                Ipucu(kok, () => EventManager.I != null && k < EventManager.I.Feed.Count ? EventManager.I.Feed[k] : "");
                akisSatirlari.Add((kok, nokta, yazi));
            }
        }

        /// <summary>u171: "Gün sonu raporu hazır" satırı tıklanınca son rapor kartı açılır.</summary>
        static bool RaporSatiri(string satir) =>
            satir != null && EconomyManager.I != null && EconomyManager.I.SonRaporKarti != null && satir.Contains(EconomyManager.I.RaporSatiriBasi);

        void AkisSatirinaTikla(int k)
        {
            var em = EventManager.I;
            if (em == null || k >= em.Feed.Count || !RaporSatiri(em.Feed[k])) return;
            if (em.Current != EconomyManager.I.SonRaporKarti) em.Push(EconomyManager.I.SonRaporKarti);
        }

        void UiOlaylarYenile(bool agir)
        {
            bool gor = popupCourier == null && !InfoOpen && EventManager.I != null;
            U.Goster(olayKok, gor);
            if (!gor || !agir) return;

            if (Time.unscaledTime >= uyariToplamaAni)
            {
                uyariToplamaAni = Time.unscaledTime + 1f;
                UyarilariTopla();
            }
            var feed = EventManager.I.Feed;
            bool kucuk = OlaylarKucuk;
            int nUyari = uyarilar.Count;
            U.Metin(olayOk, kucuk ? "▲" : "▼");
            U.SimgeAyarla(olayBaslikSimge, nUyari > 0 ? Icons.Kind.Warning : Icons.Kind.Clock, nUyari > 0 ? U.Uyari : U.Soluk);
            if (HudV2) U.Zemin(olayKenar, nUyari > 0 ? V2Kirmizi : UITheme.AccentCizgi);
            U.Metin(olayBaslik, nUyari > 0 ? Dil.F("Dikkat ({0})", nUyari) : Dil.L("Son olaylar"));

            U.Goster(olayDikkat, !kucuk && nUyari > 0);
            U.Goster(olayAkis, !kucuk && feed.Count > 0);
            U.Goster(olayAyrac, !kucuk && nUyari > 0 && feed.Count > 0);
            if (kucuk) return;

            for (int i = 0; i < dikkatSatirlari.Count; i++)
            {
                var (kok, nokta, yazi) = dikkatSatirlari[i];
                bool vr = i < nUyari;
                U.Goster(kok, vr);
                if (!vr) continue;
                var u = uyarilar[i];
                U.Zemin(nokta, u.renk);
                U.Metin(yazi, i == OlayDikkatMax - 1 && nUyari > OlayDikkatMax ? Dil.F("{0} (+{1} daha)", u.metin, nUyari - OlayDikkatMax) : u.metin);
            }
            for (int i = 0; i < akisSatirlari.Count; i++)
            {
                var (kok, nokta, yazi) = akisSatirlari[i];
                bool vr = i < feed.Count;
                U.Goster(kok, vr);
                if (!vr) continue;
                U.Zemin(nokta, i == 0 ? UITheme.AccentCizgi : U.A(U.Soluk, 0.5f));
                U.Renk(yazi, i == 0 ? HudYazi : HudSoluk);
                U.Metin(yazi, feed[i]);
                kok.EnableInClassList("tiklanir", RaporSatiri(feed[i]));
            }
        }

        // ------------------------------------------------------------------ haftalık hedef kutusu

        VisualElement hedefKok;
        Label hedefKalan, hedefEk, hedefSenaryo;
        readonly List<(VisualElement kok, VisualElement daire, Label ad, Label sayi, U.Cubuk cubuk)> hedefSatirlari =
            new List<(VisualElement, VisualElement, Label, Label, U.Cubuk)>();

        void UiHedefKur()
        {
            hedefKok = U.Tikla(U.El(katHud, "hedef-kutu"), () => OpenTab(Tab.Hedefler));
            hedefKok.style.left = DockW + 10f;
            // u273: üst çubuk düzeninde kart küçük (tek hedef); üstüne gelince bütün hedefler açılır
            hedefKok.RegisterCallback<PointerEnterEvent>(_ => { hedefUzerinde = true; if (Ucd) UiHedefYenile(true); });
            hedefKok.RegisterCallback<PointerLeaveEvent>(_ => { hedefUzerinde = false; if (Ucd) UiHedefYenile(true); });
            V2SirketKenari(V2Zemin(hedefKok, V2YayKart).kenar);   // HUD v2: krem zemin, şirket rengi kenar
            hedefSenaryo = U.Kalin(hedefKok, "", "kucuk");   // senaryo ilerlemesi (Senaryo.cs)
            hedefSenaryo.style.marginBottom = 6;
            hedefSenaryo.style.whiteSpace = WhiteSpace.Normal;
            var bas = U.Gecirgen(hedefKok, "satir", "hedef-bas");
            U.Simge(bas, Icons.Kind.Flag, UITheme.AccentCizgi, 14f, "hedef-bayrak");   // klasik; v2'de gizli
            V2Resim(U.Gecirgen(bas, "hedef-3d", "v2-yalniz"), "hedefler");       // v2: başlığın solunda 3B hedef tahtası
            var t = U.Kalin(bas, Dil.L("Haftalık hedefler"), "kucuk", "hedef-baslik");
            t.style.marginLeft = 8;
            U.Gecirgen(bas, "bosluk");
            hedefKalan = U.Yazi(bas, "", "kucuk", "soluk", "hedef-kalan");
            for (int i = 0; i < TrackerMax; i++)
            {
                var kok = U.Gecirgen(hedefKok, "kolon");
                kok.style.marginTop = 6;
                var sat = U.Gecirgen(kok, "satir");
                var daire = U.Gecirgen(sat, "hedef-daire");
                var ad = U.Yazi(sat, "", "hedef-ad", "tek-satir");
                var sayi = U.Yazi(sat, "", "hedef-sayi");
                var cb = U.CubukEkle(kok, 0f, UITheme.AccentCizgi);
                cb.kok.AddToClassList("hedef-cubuk");   // ölçüler Kurye.uss'te (v2'de HudV2.uss kalınlaştırır)
                hedefSatirlari.Add((kok, daire, ad, sayi, cb));
            }
            hedefEk = U.Yazi(hedefKok, "", "minik", "soluk", "hedef-ek");
        }

        bool hedefUzerinde;

        void UiHedefYenile(bool agir)
        {
            bool gor = TrackerVisible;
            U.Goster(hedefKok, gor);
            if (!gor || !agir) return;
            var gm = GoalManager.I;
            bool senaryo = Senaryo.HedefVar;
            U.Goster(hedefSenaryo, senaryo);
            if (senaryo)
            {
                U.Metin(hedefSenaryo, Senaryo.IlerlemeYazisi);
                U.Renk(hedefSenaryo, HudV2 ? (Senaryo.Durum == 1 ? V2Yesil : Senaryo.Durum == 2 ? V2Kirmizi : V2Murekkep)
                                           : Senaryo.Durum == 1 ? U.Iyi : Senaryo.Durum == 2 ? U.Kotu : U.Okunur(ItibarRengi));
            }
            U.Metin(hedefKalan, Dil.F("{0} gün kaldı", gm.DaysLeft));
            var hedefler = TrackerGoals();
            int gosterilen = Ucd && !hedefUzerinde ? 1 : hedefSatirlari.Count;   // u273: küçük kartta tek hedef
            for (int i = 0; i < hedefSatirlari.Count; i++)
            {
                var (kok, daire, ad, sayi, cb) = hedefSatirlari[i];
                bool vr = i < hedefler.Count && i < gosterilen;
                U.Goster(kok, vr);
                if (!vr) continue;
                var g = hedefler[i];
                if (g.done) U.Zemin(daire, U.Iyi); else ZeminSil(daire);
                var kenar = g.done ? U.Iyi : HudV2 ? U.A(V2Soluk, 0.6f) : U.Ton(0.45f);
                daire.style.borderTopColor = daire.style.borderBottomColor = daire.style.borderLeftColor = daire.style.borderRightColor = kenar;
                U.Metin(ad, g.Title);
                U.Renk(ad, g.done ? HudSoluk : HudYazi);
                U.Metin(sayi, g.done ? "✓" : g.ProgressText);
                U.Renk(sayi, g.done ? (HudV2 ? V2Yesil : U.Iyi) : HudV2 ? V2Murekkep : U.Soluk);
                cb.Ayarla(g.Progress01, HudV2 ? V2CubukYesil : g.done ? U.Iyi : UITheme.AccentCizgi);
            }
            int ek = TrackerExtra + Mathf.Max(0, Mathf.Min(hedefler.Count, hedefSatirlari.Count) - gosterilen);
            U.Goster(hedefEk, ek > 0);
            if (ek > 0)
            {
                int done = 0;
                foreach (var g in gm.Goals) if (g.done) done++;
                U.Metin(hedefEk, Dil.F("+{0} hedef daha · {1}/{2} bitti · tıkla", ek, done, gm.Goals.Count));
            }
        }
    }
}
