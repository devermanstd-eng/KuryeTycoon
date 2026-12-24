using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Sol menü ve pencere çerçevesi (UI Toolkit). Menü grupları ve sekmeler MenuGroups.cs'teki tanımlardan gelir;
    /// açık sekme, rozetler ve "yeni" noktaları GameUI'nin durumundan okunur (panelOpen, tab, newTabs).
    /// Pencerenin gövdesi: sekme UI Toolkit'e taşındıysa kaydırılabilir alanda çizilir; taşınmadıysa gövde saydam kalır
    /// ve içeriği IMGUI (DrawPanel) aynı yere çizer.
    /// </summary>
    public partial class GameUI
    {
        VisualElement dockKok;

        class DockOge
        {
            public int g;
            public VisualElement kok, simge, yeni, disk, disk3d;   // disk: HUD v2'deki yuvarlak düğme ve 3B simgesi
            public Label yazi, rozet;
        }

        readonly List<DockOge> dockOgeleri = new List<DockOge>();

        void UiDockKur()
        {
            dockKok = U.El(katHud, "dock");
            for (int g = 0; g < MenuGroups.Length; g++)
            {
                if (IsSettingsGroup(g)) U.Gecirgen(dockKok, "bosluk");   // Ayarlar en altta
                int gg = g;
                var o = new DockOge { g = g };
                o.kok = U.Tikla(U.El(dockKok, "dock-oge"), () => OpenGroup(gg));
                V2DockDiski(o);   // HUD v2: beyaz yuvarlak düğme + 3B simge (klasikte gizli)
                o.simge = U.Simge(o.kok, MenuGroups[g].icon, U.Soluk, 0f, "dock-simge");
                o.yazi = U.Yazi(o.kok, MenuGroups[g].label, "dock-yazi");
                o.rozet = U.Kalin(o.kok, "", "rozet");
                o.yeni = U.Gecirgen(o.kok, "yeni-nokta");
                dockOgeleri.Add(o);
            }
        }

        void UiDockYenile(bool agir)
        {
            float sh = UiEkranYuksekligi;
            float step = GroupDockStep(sh);
            float boslukSol = MapLeftGui;
            if (boslukSol > DockW + 0.5f)
            {
                U.Goster(uiHaritaBosluk, true);
                uiHaritaBosluk.style.width = boslukSol - DockW;
            }
            else U.Goster(uiHaritaBosluk, false);

            foreach (var o in dockOgeleri)
            {
                bool gorunur = GroupVisible(o.g);
                U.Goster(o.kok, gorunur);
                if (!gorunur) continue;
                bool ayar = IsSettingsGroup(o.g);
                float h = ayar ? 62f : step - 6f;
                bool aktif = panelOpen && GroupIndexOf(tab) == o.g && !(U.Krem && tab == Tab.Mesajlar);
                U.Sinif(o.kok, "aktif", aktif);
                if (HudV2)
                {
                    // v2: alttaki tepside yan yana yuvarlak düğmeler; boyut ve renkler HudV2.uss'te
                    if (o.kok.style.height.keyword != StyleKeyword.Null) o.kok.style.height = StyleKeyword.Null;
                    ZeminSil(o.kok);
                    RenkSil(o.yazi);
                    // Kenar şirket rengi; seçili düğmede sarı (dolgu sarısı HudV2.uss'te)
                    if (!U.Krem) V2Cerceve(o.disk, aktif ? V2AktifKenar : UITheme.Accent);
                }
                else
                {
                if (o.kok.style.height != h) o.kok.style.height = h;
                if (aktif) U.Zemin(o.kok, UITheme.Accent); else ZeminSil(o.kok);
                float isz = Mathf.Clamp(h - 30f, 18f, 30f);
                if (o.simge.style.width != isz) { o.simge.style.width = isz; o.simge.style.height = isz; }
                U.SimgeAyarla(o.simge, MenuGroups[o.g].icon, aktif ? UITheme.AccentText : U.Soluk);
                if (aktif) U.Renk(o.yazi, UITheme.AccentText); else RenkSil(o.yazi);
                }
                if (!agir) continue;
                int rozet = GroupBadge(o.g);
                U.Goster(o.rozet, rozet > 0);
                if (rozet > 0) U.Metin(o.rozet, rozet > 99 ? "99+" : rozet.ToString());
                U.Goster(o.yeni, rozet == 0 && GroupHasNew(o.g));
            }
        }

        // ------------------------------------------------------------------ pencere çerçevesi

        VisualElement pencereKok, pencereSimgeKutu, pencereSimge, sekmeSerit, pencereGovde, pencereBaslikSatir, pencere3d, pencereKapatSimge, binaKapatSimge;
        Label pencereBaslik;
        ScrollView pencereKaydir;
        int sekmeSeritGrubu = -1;
        Tab? gosterilenSekme;
        VisualElement gosterilenUst;   // açık sekmenin kaymayan üst kısmı (UiSekme.ust)
        UiSekme gosterilen;            // açık sekme (krem: gövde, başlıktaki sağ alan ve alt sekmeler)
        VisualElement pencereSag;      // krem: başlıkta kapat düğmesinin solu (UiSekme.sag)

        class SekmeOge
        {
            public Tab t;
            public string ad;
            public Label l, rozet;
            public VisualElement yeni, kok;   // kok: krem görünümde yazı ve rozeti saran kutu, öbürlerinde yazının kendisi
        }

        readonly List<SekmeOge> sekmeOgeleri = new List<SekmeOge>();

        void UiPencereKur()
        {
            pencereKok = U.Gecirgen(katPencere, "pencere");
            var ust = U.El(pencereKok, "pencere-ust");
            var bs = U.El(ust, "pencere-baslik-satir");
            pencereBaslikSatir = bs;
            pencere3d = V2Simge(bs, "siparisler", "pencere-3d", "v2-yalniz");   // HUD v2: başlıkta menünün 3B simgesi
            pencereSimgeKutu = U.El(bs, "pencere-simge-kutu");
            pencereSimge = U.Simge(pencereSimgeKutu, Icons.Kind.Orders, Color.white, 18f);
            pencereBaslik = U.Kalin(bs, "", "pencere-baslik");
            var kapat = U.Tikla(U.El(bs, "simge-dugme"), () => panelOpen = false);
            pencereSag = U.Gecirgen(null, "k-bas-yer");
            bs.Insert(bs.IndexOf(kapat), pencereSag);
            U.Goster(pencereSag, false);
            pencereKapatSimge = U.Simge(kapat, Icons.Kind.Close, U.Soluk, 12f);
            Ipucu(kapat, Dil.L("Kapat"));
            sekmeSerit = U.El(ust, "sekmeler");
            U.El(ust, "pencere-cizgi");
            pencereGovde = U.El(pencereKok, "pencere-govde");
            pencereKaydir = new ScrollView(ScrollViewMode.Vertical);
            pencereKaydir.AddToClassList("kaydir");
            pencereKaydir.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            pencereGovde.Add(pencereKaydir);

            UiSekmeleriKur();
        }

        /// <summary>
        /// Pencere sekmelerini (yeniden) kurar. Arayüz görünümü değişince de çağrılır (UiHudV2.cs > HudV2Uygula): sekmelerin
        /// içindeki satır içi renkler U paletinden kurulurken okunur, yeni görünümle baştan kurulmaları gerekir.
        /// </summary>
        void UiSekmeleriKur()
        {
            GosterileniKaldir();
            K.Baslat(this);
            sekmeSeritGrubu = -1;   // görünüm değişince menülerin sekmeleri de değişir (MenuGroups.cs)
            pencereKaydir.Clear();
            uiSekmeler.Clear();
            // Bütün sekmeler UI Toolkit'te (eski IMGUI pencereleri 20.11'de silindi)
            UiSekmeEkle(Tab.Siparisler, new UiSiparisler());
            UiSekmeEkle(Tab.Kuryeler, new UiKuryeler());
            UiSekmeEkle(Tab.IseAlim, new UiKayitlar());
            UiSekmeEkle(Tab.Gelistirmeler, new UiGelisim());
            UiSekmeEkle(Tab.Hedefler, new UiHedefler());
            UiSekmeEkle(Tab.Ekipman, new UiEkipman());
            UiSekmeEkle(Tab.Dukkanlar, new UiDukkanlar());
            UiSekmeEkle(Tab.Finans, new UiFinans());
            UiSekmeEkle(Tab.Destek, new UiDestek());
            UiSekmeEkle(Tab.Kampanyalar, new UiKampanyalar());
            UiSekmeEkle(Tab.Market, new UiMarket());
            UiSekmeEkle(Tab.Mesajlar, new UiMesajlar());
            UiSekmeEkle(Tab.Istatistik, new UiIstatistik());
            UiSekmeEkle(Tab.Analitik, new UiAnalitik());
            UiSekmeEkle(Tab.Basarimlar, new UiBasarimlar());
            UiSekmeEkle(Tab.Mutfak, new UiMutfak());
            UiSekmeEkle(Tab.Bolgeler, new UiBolgeler());
            UiSekmeEkle(Tab.Efsaneler, new UiEfsaneler());
            UiSekmeEkle(Tab.Ayarlar, new UiAyarlar());
            KremSekmeleriKur();   // krem: hazır olan sade pencereler yukarıdakilerin yerine geçer (Krem/KremSekmeler.cs)
        }

        /// <summary>Açık sekmenin elemanlarını pencereden çıkarır (kendileri silinmez).</summary>
        void GosterileniKaldir()
        {
            gosterilenSekme = null;
            gosterilenUst?.RemoveFromHierarchy();
            gosterilenUst = null;
            if (gosterilen == null) return;
            if (gosterilen.sabit) gosterilen.kok.RemoveFromHierarchy();
            gosterilen.sag?.RemoveFromHierarchy();
            gosterilen.basSekme?.RemoveFromHierarchy();
            gosterilen = null;
            K.HepsiniKapat();
        }

        void SekmeSeridiKur(int g)
        {
            sekmeSeritGrubu = g;
            sekmeSerit.Clear();
            sekmeSerit.RemoveFromClassList("dar");
            sekmeOgeleri.Clear();
            var def = MenuGroups[g];
            for (int i = 0; i < def.tabs.Length; i++)
            {
                var so = new SekmeOge { t = def.tabs[i], ad = def.tabLabels[i] };
                var t = so.t;
                if (U.Krem)
                {
                    so.kok = U.Tikla(U.El(sekmeSerit, "k-sekme"), () => SelectSubTab(t));
                    so.l = K.Yazi(so.kok, so.ad, "k-orta");
                    so.rozet = K.Yazi(so.kok, "", "k-rozet");
                    so.yeni = U.Gecirgen(so.kok, "yeni-nokta");
                    sekmeOgeleri.Add(so);
                    continue;
                }
                so.l = U.Kalin(sekmeSerit, so.ad, "sekme");
                so.kok = so.l;
                U.Tikla(so.l, () => SelectSubTab(t));
                so.yeni = U.Gecirgen(so.l, "yeni-nokta");
                sekmeOgeleri.Add(so);
            }
        }

        void UiPencereYenile(bool agir)
        {
            bool acik = panelOpen;
            U.Goster(pencereKok, acik);
            if (!acik)
            {
                GosterileniKaldir();
                return;
            }
            float pw = U.Krem ? KremPencereEn : panelWidth;
            if (pencereKok.style.width != pw) pencereKok.style.width = pw;

            int g = GroupIndexOf(tab);
            var def = MenuGroups[g];
            U.Zemin(pencereSimgeKutu, U.A(UITheme.Accent, 0.25f));   // elle çizilmiş renkli simge: zemin şirket renginin saydam tonu
            U.SimgeAyarla(pencereSimge, def.icon, UITheme.AccentText);
            bool mesajlar = U.Krem && tab == Tab.Mesajlar;   // menüde grubu yok: kendi adı ve simgesi
            U.Metin(pencereBaslik, mesajlar ? BaseTabNames[(int)tab] : def.title);
            if (HudV2)
            {
                // v2: başlık şeridi şirket renginde, yazı şirketin ikinci renginde, solda menünün 3B simgesi
                if (U.Krem) { ZeminSil(pencereBaslikSatir); RenkSil(pencereBaslik); }   // krem: başlık kâğıt renginde (OyunKrem.uss)
                else { U.Zemin(pencereBaslikSatir, UITheme.Accent); U.Renk(pencereBaslik, UITheme.AccentText); }
                V2Resim(pencere3d, mesajlar ? "mesaj" : V2MenuSimgesi(def.tabs[0]));
            }
            else { ZeminSil(pencereBaslikSatir); RenkSil(pencereBaslik); }

            if (g != sekmeSeritGrubu) SekmeSeridiKur(g);
            int acikSekme = 0;
            foreach (var so in sekmeOgeleri)
            {
                bool gor = TabOpen(so.t) && SekmeHedefi(so.t) == so.t;   // krem: başka pencereye taşınan sekme şeritte görünmez
                U.Goster(so.kok, gor);
                if (!gor) continue;
                acikSekme++;
                bool sec = so.t == tab;
                int rozet = BadgeOf(so.t);
                if (so.rozet != null)
                {
                    U.Goster(so.rozet, rozet > 0);
                    if (rozet > 0) U.Metin(so.rozet, rozet > 99 ? "99+" : rozet.ToString());
                }
                else U.Metin(so.l, so.ad + (rozet > 0 ? $" ({rozet})" : ""));
                U.Sinif(so.kok, "secili", sec);   // u174: oyunsu görünümde seçili sekme kabarık değil, basılı durur (HudV2.uss)
                if (sec && !U.Krem) { U.Zemin(so.l, UITheme.Accent); U.Renk(so.l, UITheme.AccentText); }
                else { ZeminSil(so.l); RenkSil(so.l); }
                U.Goster(so.yeni, !sec && newTabs.Contains(so.t));
            }
            U.Goster(sekmeSerit, acikSekme > 1);
            // Rehber (Tutorial.cs) sekmeyi vurgulamak için IMGUI'deki sekme dikdörtgenlerini kullanır
            subTabRects.Clear();
            if (acikSekme > 1)
                foreach (var so in sekmeOgeleri)
                    if (U.Gorunur(so.kok) && so.kok.worldBound.width > 1f) subTabRects[so.t] = so.kok.worldBound;

            bool uitk = uiSekmeler.TryGetValue(tab, out var s);
            U.Sinif(pencereGovde, "imgui", !uitk);
            pencereGovde.pickingMode = uitk ? PickingMode.Position : PickingMode.Ignore;
            U.Goster(pencereKaydir, uitk && !s.sabit);
            if (!uitk)
            {
                GosterileniKaldir();
                return;
            }
            if (gosterilenSekme != tab)
            {
                GosterileniKaldir();
                gosterilen = s;
                gosterilenUst = s.ust;
                if (gosterilenUst != null) pencereGovde.Insert(0, gosterilenUst);
                pencereKaydir.Clear();
                if (s.sabit) pencereGovde.Add(s.kok); else pencereKaydir.Add(s.kok);
                U.Goster(pencereSag, s.sag != null);
                if (s.sag != null) pencereSag.Add(s.sag);
                if (s.basSekme != null) pencereBaslikSatir.Insert(pencereBaslikSatir.IndexOf(pencereSag), s.basSekme);
                pencereKaydir.scrollOffset = Vector2.zero;
                gosterilenSekme = tab;
                s.Acildi();
                s.Yenile();
            }
            else if (agir)
            {
                s.Yenile();
                K.KuralTik();
            }
            if (U.Krem && agir) KremBaslikSigdir(s.basSekme ?? sekmeSerit);
        }

        /// <summary>Uzun dillerde sekmeler başlığa sığmıyorsa bir boy küçülür ("dar").</summary>
        void KremBaslikSigdir(VisualElement serit)
        {
            float yer = serit.layout.width, gerek = 0f;
            if (!(yer > 1f)) return;
            foreach (var c in serit.Children()) if (U.Gorunur(c)) gerek = Mathf.Max(gerek, c.layout.xMax);
            if (gerek > yer + 1f) serit.AddToClassList("dar");
        }

        /// <summary>Test modu: UI Toolkit penceresini aşağı kaydırır. Dönüş: kaydırılabildi mi.</summary>
        bool UiPencereKaydir(float dy)
        {
            if (!UiAktif || pencereKaydir == null || !UiSekmeVar(tab)) return false;
            var k = AcikKaydir;
            if (k == null) return false;
            var once = k.scrollOffset;
            k.scrollOffset = once + new Vector2(0f, dy);
            return k.scrollOffset.y > once.y + 0.5f;
        }

        /// <summary>Açık sekmede kayan alan: krem pencerede sekmenin kendi listesi (yoksa null), öbürlerinde pencerenin gövdesi.</summary>
        ScrollView AcikKaydir
        {
            get
            {
                if (gosterilen != null && gosterilen.sabit) return gosterilen.AnaKaydir;
                return pencereKaydir;
            }
        }
    }
}
