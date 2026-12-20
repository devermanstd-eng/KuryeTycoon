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
                bool aktif = panelOpen && GroupIndexOf(tab) == o.g;
                U.Sinif(o.kok, "aktif", aktif);
                if (HudV2)
                {
                    // v2: alttaki tepside yan yana yuvarlak düğmeler; boyut ve renkler HudV2.uss'te
                    if (o.kok.style.height.keyword != StyleKeyword.Null) o.kok.style.height = StyleKeyword.Null;
                    ZeminSil(o.kok);
                    if (U.Toon || !aktif)
                    {
                        // Kenar şirket rengi; toon'da seçili düğme sarı (dolgu OyunToon.uss'te)
                        RenkSil(o.yazi); ZeminSil(o.yazi); ZeminSil(o.disk);
                        // u312: kenar panelle ayrışan şirket rengi (beyaz / krem şirket renginde disk kenarı kaybolmasın)
                        V2Cerceve(o.disk, aktif ? V2AktifKenar : U.Toon ? (Color)UITheme.Accent : UITheme.AccentCizgi);
                    }
                    else
                    {
                        // u312: seçili düğme şirket renginde (eskiden sabit sarı / çivit): disk şirket renginin açık (karanlıkta koyu)
                        // tonu, kenarı şirket renginin koyusu, ad etiketi şirket rengi zeminde okunur yazı
                        Color acc = UITheme.Accent; acc.a = 1f;
                        Color disk = V2Karanlik ? (Color)new Color32(41, 45, 61, 255) : Color.white;
                        U.Zemin(o.disk, Color.Lerp(disk, acc, V2Karanlik ? 0.42f : 0.28f));
                        V2Cerceve(o.disk, Color.Lerp(acc, V2Karanlik ? Color.black : (Color)new Color32(43, 29, 58, 255), 0.3f));
                        U.Zemin(o.yazi, acc);
                        U.Renk(o.yazi, UITheme.AccentText);
                    }
                }
                else
                {
                ZeminSil(o.yazi);   // u312: v2'de seçili etiketin şirket rengi zemini klasiğe geçince kalmasın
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

        class SekmeOge
        {
            public Tab t;
            public string ad;
            public Label l;
            public VisualElement yeni;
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
            gosterilenSekme = null;
            gosterilenUst?.RemoveFromHierarchy();
            gosterilenUst = null;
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
        }

        void SekmeSeridiKur(int g)
        {
            sekmeSeritGrubu = g;
            sekmeSerit.Clear();
            sekmeOgeleri.Clear();
            var def = MenuGroups[g];
            for (int i = 0; i < def.tabs.Length; i++)
            {
                var so = new SekmeOge { t = def.tabs[i], ad = def.tabLabels[i] };
                var t = so.t;
                so.l = U.Kalin(sekmeSerit, so.ad, "sekme");
                U.Tikla(so.l, () => SelectSubTab(t));
                so.yeni = U.Gecirgen(so.l, "yeni-nokta");
                sekmeOgeleri.Add(so);
            }
        }

        void UiPencereYenile(bool agir)
        {
            // u284: Gelişim sekmesi tam ekran ağaç (UiAgac.cs): altındaki pencere hiç gösterilmez (ağaç belirirken arkada
            // parlamasın; ağaçtan Finans'a geçince pencere ağaç solarken altında hazır olur)
            bool acik = panelOpen && tab != Tab.Gelistirmeler;
            U.Goster(pencereKok, acik);
            if (!acik)
            {
                gosterilenSekme = null;
                gosterilenUst?.RemoveFromHierarchy();
                gosterilenUst = null;
                return;
            }
            if (pencereKok.style.width != panelWidth) pencereKok.style.width = panelWidth;

            int g = GroupIndexOf(tab);
            var def = MenuGroups[g];
            U.Zemin(pencereSimgeKutu, U.A(UITheme.Accent, 0.25f));   // elle çizilmiş renkli simge: zemin şirket renginin saydam tonu
            // u323: Mesajlar hiçbir menü grubunda değil (zarf düğmesi ve bildirimden açılır): pencere "Siparişler" başlığı ve
            // simgesiyle açılıyordu. Kendi başlığı (kurye mesajları kapalıysa yalnız yorumlar) ve zarf simgesi.
            bool mesajlar = tab == Tab.Mesajlar;
            U.SimgeAyarla(pencereSimge, mesajlar ? Icons.Kind.Phone : def.icon, UITheme.AccentText);
            U.Metin(pencereBaslik, !mesajlar ? def.title
                : CourierMessages.ShowCourierDecisions || CourierMessages.ShowCourierChatter ? Dil.L("Mesajlar") : Dil.L("Yorumlar"));
            if (HudV2)
            {
                // v2: başlık şeridi şirket renginde, yazı şirketin ikinci renginde, solda menünün 3B simgesi
                U.Zemin(pencereBaslikSatir, UITheme.Accent);
                U.Renk(pencereBaslik, UITheme.AccentText);
                V2Resim(pencere3d, mesajlar ? "mesaj" : V2MenuSimgesi(def.tabs[0]));
            }
            else { ZeminSil(pencereBaslikSatir); RenkSil(pencereBaslik); }

            if (g != sekmeSeritGrubu) SekmeSeridiKur(g);
            int acikSekme = 0;
            foreach (var so in sekmeOgeleri)
            {
                bool gor = TabOpen(so.t);
                U.Goster(so.l, gor);
                if (!gor) continue;
                acikSekme++;
                bool sec = so.t == tab;
                int rozet = BadgeOf(so.t);
                U.Metin(so.l, so.ad + (rozet > 0 ? $" ({rozet})" : ""));
                U.Sinif(so.l, "secili", sec);   // u174: oyunsu görünümde seçili sekme kabarık değil, basılı durur (HudV2.uss)
                if (sec) { U.Zemin(so.l, UITheme.Accent); U.Renk(so.l, UITheme.AccentText); }
                else { ZeminSil(so.l); RenkSil(so.l); }
                U.Goster(so.yeni, !sec && newTabs.Contains(so.t));
            }
            U.Goster(sekmeSerit, acikSekme > 1);
            // Rehber (Tutorial.cs) sekmeyi vurgulamak için IMGUI'deki sekme dikdörtgenlerini kullanır
            subTabRects.Clear();
            if (acikSekme > 1)
                foreach (var so in sekmeOgeleri)
                    if (U.Gorunur(so.l) && so.l.worldBound.width > 1f) subTabRects[so.t] = so.l.worldBound;

            bool uitk = uiSekmeler.TryGetValue(tab, out var s);
            U.Sinif(pencereGovde, "imgui", !uitk);
            pencereGovde.pickingMode = uitk ? PickingMode.Position : PickingMode.Ignore;
            U.Goster(pencereKaydir, uitk);
            if (!uitk)
            {
                gosterilenSekme = null;
                gosterilenUst?.RemoveFromHierarchy();
                gosterilenUst = null;
                return;
            }
            if (gosterilenSekme != tab)
            {
                gosterilenUst?.RemoveFromHierarchy();
                gosterilenUst = s.ust;
                if (gosterilenUst != null) pencereGovde.Insert(0, gosterilenUst);
                pencereKaydir.Clear();
                pencereKaydir.Add(s.kok);
                pencereKaydir.scrollOffset = Vector2.zero;
                gosterilenSekme = tab;
                s.Acildi();
                s.Yenile();
            }
            else if (agir) s.Yenile();
        }

        /// <summary>Test modu: UI Toolkit penceresini aşağı kaydırır. Dönüş: kaydırılabildi mi.</summary>
        bool UiPencereKaydir(float dy)
        {
            if (!UiAktif || pencereKaydir == null || !UiSekmeVar(tab)) return false;
            var once = pencereKaydir.scrollOffset;
            pencereKaydir.scrollOffset = once + new Vector2(0f, dy);
            return pencereKaydir.scrollOffset.y > once.y + 0.5f;
        }
    }
}
