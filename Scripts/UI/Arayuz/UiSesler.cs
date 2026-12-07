namespace KuryeTycoon
{
    /// <summary>
    /// u163: arayüz durum sesleri (The Sims gibi). Her karede pencerelerin durumuna bakılır, değişince ses çalar:
    ///  • Pencere açıldı / başka sekmeye geçildi → Ac · pencere kapandı → Kapat
    ///  • Bina kartı, büyük kurye kartı, Esc menüsü, onay kutusu, gelişim ağacı açıldı → Ac; kapandı → Kapat
    ///  • Karar kartı (olay) belirdi → Kart
    /// Tıklama ve üstüne gelme sesleri ayrı: GameSounds.ButonSesiBagla (UI Toolkit kökünde). Durum izlendiği için hangi yoldan
    /// açılırsa açılsın (simge, kısayol, rehber, uyarı listesi) aynı ses çalar.
    /// </summary>
    public partial class GameUI
    {
        bool sesIlk = true, sesPanel, sesBilgi, sesKart, sesMenu, sesOnay, sesAgac;
        Tab sesSekme;
        GameEvent sesOlay;

        void SesDurumIzle()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) { sesIlk = true; return; }
            var olay = EventManager.I != null ? EventManager.I.Current : null;
            bool panel = panelOpen, bilgi = InfoOpen, kart = BigCardOpen, menu = pauseMenuOpen, onay = ConfirmOpen, agac = AgacGorunur;
            if (!sesIlk)
            {
                bool acildi = (panel && !sesPanel) || (panel && sesPanel && tab != sesSekme) || (bilgi && !sesBilgi) || (kart && !sesKart)
                              || (menu && !sesMenu) || (onay && !sesOnay) || (agac && !sesAgac);
                bool kapandi = (!panel && sesPanel) || (!bilgi && sesBilgi) || (!kart && sesKart) || (!menu && sesMenu) || (!onay && sesOnay)
                               || (!agac && sesAgac);
                if (olay != null && olay != sesOlay) GameSounds.Play(Sfx.Kart);
                else if (acildi) GameSounds.Play(Sfx.Ac);
                else if (kapandi) GameSounds.Play(Sfx.Kapat);
            }
            sesIlk = false;
            sesPanel = panel; sesBilgi = bilgi; sesKart = kart; sesMenu = menu; sesOnay = onay; sesAgac = agac;
            sesSekme = tab; sesOlay = olay;
        }
    }
}
