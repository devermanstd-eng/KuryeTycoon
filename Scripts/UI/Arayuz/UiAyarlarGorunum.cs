using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar > Grafik > "Görünüm" (ana menüdeki Ayarlar; UiAnaMenu.cs > AyarBolumu 4): oyuncunun seçtiği çizim tarzı ve fırça
    /// efekti. Bu bilgisayarın ayarlarıdır (PlayerPrefs), kayda girmez.
    ///  • Çizim tarzı: Klasik / Çizgi film (deneme) → <see cref="AnaMenuGaraj.Stil"/> (0 / 1). Çizgi film: önceden çizilmiş
    ///    sahnelerin düz renkli, sert ışık kademeli hali ve düz, el yazılı arayüz. Değişince AnaMenuGaraj.Surum artar; açık menü
    ///    ekranları bir sonraki karede yeni tarzla baştan kurulur (GameUI.KurulumGuncelle; hangi ekranda olunduğu ve seçili ayar
    ///    bölümü korunur). Çizgi film görselleri üretilmemişse klasik gösterilir (not yazılır).
    ///  • Fırça efekti: açık / kapalı → <see cref="FircaFiltre.Acik"/>; şiddeti Hafif / Orta / Güçlü → <see cref="FircaFiltre.Siddet"/>.
    ///    Filtre her kaynama adımında ayarı yeniden okur: değişiklik yeniden kurmadan, hemen görünür.
    /// Editördeki Kurye Tycoon > Deneme: Fırça efekti menüsü aynı ayarları değiştirir.
    /// </summary>
    public partial class GameUI
    {
        static string[] _CizimTarziAdlari_d; static int _CizimTarziAdlari_s;   // dil metni: Dil.Kur (dil değişince yeniden kurulur)
        static string[] CizimTarziAdlari => Dil.Kur(ref _CizimTarziAdlari_d, ref _CizimTarziAdlari_s, () => new string[] { Dil.L("Klasik"), Dil.L("Çizgi film (deneme)") });
        static string[] _FircaSiddetAdlari_d; static int _FircaSiddetAdlari_s;
        static string[] FircaSiddetAdlari => Dil.Kur(ref _FircaSiddetAdlari_d, ref _FircaSiddetAdlari_s, () => new string[] { Dil.L("Hafif"), Dil.L("Orta"), Dil.L("Güçlü") });

        static readonly string[] OlcekAdlari = System.Array.ConvertAll(GrafikKalitesi.Olcekler, o => "%" + o);   // yüzde işaretinin yeri: Dil.Yuzde

        /// <summary>Çözünürlük ölçeği (%100 / %90 / %80): ana menüdeki ve oyun içindeki Ayarlar > Grafik bölümlerinde aynı satır.</summary>
        static void OlcekAyari(Yazici y)
        {
            y.Kucuk(Dil.L("Çözünürlük ölçeği: şehir bu oranda çizilip keskinleştirilerek büyütülür. Küçük ölçek ekran kartını rahatlatır; arayüz ve yazılar hep tam çözünürlükte kalır."));
            y.Secim(OlcekAdlari, System.Array.IndexOf(GrafikKalitesi.Olcekler, GrafikKalitesi.CozunurlukOlcegi), v => GrafikKalitesi.CozunurlukOlcegi = GrafikKalitesi.Olcekler[v]);
            int gecerli = GrafikKalitesi.GecerliOlcek;
            if (gecerli < GrafikKalitesi.CozunurlukOlcegi) y.Not(Dil.F("Seçili grafik kalitesi şehri en çok %{0} ölçekte çizer.", gecerli));
        }

        /// <summary>Ayarlar ekranının Grafik bölümünün sonunda: "Görünüm" başlığı altında çizim tarzı ve fırça efekti.</summary>
        static void GorunumAyari(Yazici y)
        {
            y.Bolum(Dil.L("Görünüm"), Dil.L("Çizgi film: menü sahneleri düz renkli, sert gölgeli çizilir; yazılar el yazısı olur. Deneme aşamasında. ") +
                                      Dil.L("Fırça efekti sahnelere elle boyanmış gibi kıpırdayan kenarlar ve ince gren ekler."));
            y.Kucuk(Dil.L("Çizim tarzı"));
            y.Secim(CizimTarziAdlari, AnaMenuGaraj.Stil, v => AnaMenuGaraj.Stil = v);
            if (AnaMenuGaraj.Stil == 1 && !AnaMenuGaraj.ToonEtkin)
                y.Not(Dil.L("Çizgi film görselleri bu sürümde hazır değil: klasik görünüm gösteriliyor."));
            y.Onay(Dil.L("Fırça efekti"), FircaFiltre.Acik, v => FircaFiltre.Acik = v);
            if (FircaFiltre.Acik)
            {
                y.Kucuk(Dil.L("Fırça şiddeti"));
                y.Secim(FircaSiddetAdlari, FircaFiltre.Siddet, v => FircaFiltre.Siddet = v);
            }
        }
    }
}
