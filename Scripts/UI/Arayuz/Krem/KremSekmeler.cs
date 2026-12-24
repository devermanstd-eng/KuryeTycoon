using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem (sade) pencerelerin kaydı: hangi sekmenin krem sınıfı var, taşınan sekmeler nereye açılır, hangi stil dosyaları yüklenir.
    ///  • Her pencerenin dosyası kendi kurucusunu verir (ör. SiparislerKremKur). null dönerse o sekmede eski sınıf kalır.
    ///  • Taşınan sekmeler: eski adıyla açan çağrılar (bildirim, rehber, bina kartı, test botu) <see cref="tab"/> atamasında yeni yerine
    ///    gider. Hedef pencere, hangi bölümün istendiğini <see cref="KremIstekAl"/> ile öğrenir (ör. Analitik → İstatistik › Kaçanlar).
    ///  • KremIstenen = false iken hiçbiri devrede değildir.
    /// </summary>
    public partial class GameUI
    {
        static readonly HashSet<Tab> kremHazir = new HashSet<Tab>();
        Tab? kremIstek;

        /// <summary>Krem pencerelerin stil dosyaları (Resources/UI/Arayuz/); olmayan atlanır.</summary>
        static readonly string[] KremStilleri =
        {
            "KremOrtak", "Krem/SiparislerKrem", "Krem/KuryelerKrem", "Krem/KuryeKartiKrem", "Krem/BasvurularKrem", "Krem/EkipmanKrem",
            "Krem/DestekKrem", "Krem/HedeflerKrem", "Krem/HudKrem", "Krem/GelisimKrem", "Krem/ParaKrem", "Krem/DukkanlarKrem", "Krem/RakiplerKrem",
            "Krem/KampanyaKrem", "Krem/IstatistikKrem", "Krem/KendiIslerKrem", "Krem/OlayKartiKrem", "Krem/MasaKrem"
        };

        /// <summary>Krem stillerini köke ekler ya da çıkarır (OyunKrem.uss'ten sonra).</summary>
        static void KremStilleriUygula(VisualElement kok, bool krem)
        {
            foreach (var ad in KremStilleri)
            {
                var s = Resources.Load<StyleSheet>("UI/Arayuz/" + ad);
                if (s == null) continue;
                if (kok.styleSheets.Contains(s)) kok.styleSheets.Remove(s);
                if (krem) kok.styleSheets.Add(s);
            }
        }

        void KremSekmeleriKur()
        {
            kremHazir.Clear();
            kremIstek = null;
            if (!U.Krem) return;
            KremSekmeEkle(Tab.Siparisler, SiparislerKremKur());
            KremSekmeEkle(Tab.Kuryeler, KuryelerKremKur());
            KremSekmeEkle(Tab.IseAlim, BasvurularKremKur());
            KremSekmeEkle(Tab.Ekipman, EkipmanKremKur());
            KremSekmeEkle(Tab.Destek, DestekKremKur());
            KremSekmeEkle(Tab.Hedefler, HaftalikKremKur());
            KremSekmeEkle(Tab.BuyukHedefler, BuyukHedeflerKremKur());
            KremSekmeEkle(Tab.Basarimlar, BasarimlarKremKur());
            KremSekmeEkle(Tab.Efsaneler, KoleksiyonKremKur());
            KremSekmeEkle(Tab.Gelistirmeler, GelisimKremKur());
            KremSekmeEkle(Tab.Finans, ParaKremKur());
            KremSekmeEkle(Tab.Dukkanlar, DukkanlarKremKur());
            KremSekmeEkle(Tab.Rakipler, RakiplerKremKur());
            KremSekmeEkle(Tab.Kampanyalar, KampanyaKremKur());
            KremSekmeEkle(Tab.Istatistik, IstatistikKremKur());
            KremSekmeEkle(Tab.KendiIsler, KendiIslerKremKur());
        }

        void KremSekmeEkle(Tab t, UiSekme s)
        {
            if (s == null) return;
            UiSekmeEkle(t, s);
            kremHazir.Add(t);
        }

        /// <summary>Sekmenin açılacağı yer: krem pencere hazırsa taşındığı sekme, değilse kendisi (krem'e özgü sekme eski yerine).</summary>
        static Tab SekmeHedefi(Tab t)
        {
            switch (t)
            {
                case Tab.Bolgeler: return kremHazir.Contains(Tab.Dukkanlar) ? Tab.Dukkanlar : t;
                case Tab.Market: case Tab.Mutfak: return kremHazir.Contains(Tab.KendiIsler) ? Tab.KendiIsler : t;
                case Tab.Analitik: return kremHazir.Contains(Tab.Istatistik) ? Tab.Istatistik : t;
                case Tab.Rakipler: return kremHazir.Contains(t) ? t : Tab.Dukkanlar;
                case Tab.BuyukHedefler: return kremHazir.Contains(t) ? t : Tab.Finans;
                case Tab.KendiIsler: return kremHazir.Contains(t) ? t : Tab.Market;
                default: return t;
            }
        }

        /// <summary>Son açılış bu eski sekme için mi istendi? (Bir kez true döner; hedef pencere Acildi / Yenile'de sorar.)</summary>
        bool KremIstekAl(Tab eski)
        {
            if (kremIstek != eski) return false;
            kremIstek = null;
            return true;
        }

        /// <summary>Krem pencerenin eni (birim). Dar ekranda sağdaki saatin altına girmez, çok darda bütün ekranı kaplar.</summary>
        float KremPencereEn
        {
            get
            {
                float sw = UiEkranGenisligi;
                return Mathf.Round(Mathf.Min(1167f, Mathf.Max(Mathf.Min(960f, sw - 24f), sw - 252f)));
            }
        }
    }
}
