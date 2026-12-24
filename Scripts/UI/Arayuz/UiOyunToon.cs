using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Toon turu (deneme): oyun içi arayüzün toon görünümü. Render'lı menü sahnelerinin (ana menü, kurulum, kayıtlar, ödül duvarı,
    /// ayarlar, rozet / tecrübe) DIŞINDAKİ her şey: HUD (plaket, durum paneli, hız düğmeleri, menü tepsisi, harita araçları,
    /// haftalık hedefler, olay kartları, bildirimler, rehber), pencereler ve sekmeleri (UiYazici ile yazılanlar dahil), bina kartı,
    /// kurye telefonu, büyük kurye kartı, masa ekranları (fatura, vardiya raporu), olay kartı / Esc menüsü / onay, ipuçları,
    /// gelişim ağacı, harita etiketleri, efektler (kutlama kartı, fatura şeridi).
    ///  • Tek anahtar: <see cref="AnaMenuGaraj.ToonEtkin"/> (ana menüdeki toon garajla aynı). Yeni ayar yok.
    ///  • Görünüm: Resources/UI/Arayuz/OyunToonTaban.uss (ÜRETİLİR: Tools/oyun_toon_uss.py; Kurye.uss ve HudV2.uss'teki bütün renk
    ///    kurallarının ".toon" altındaki karşılığı) + OyunToon.uss (elle: değişkenler, düğmeler, istisnalar). İkisi de yalnız toon
    ///    açıkken belgeye eklenir ve bütün kuralları ".toon" sınıfının altındadır; Kurye.uss ve HudV2.uss'e dokunulmaz.
    ///  • "toon" sınıfı köke değil katmanlara verilir (hud-v2 gibi): kökteki başka ekranlar (ödül duvarı) etkilenmez.
    ///  • Satır içi renkler: U paleti toon açıkken toon tonlarını verir (<see cref="U.Toon"/>; U.Acik kapalı tutulur: lacivert zemin
    ///    "koyu tema" sayılır). HUD v2'nin kendi sabitleri (V2Murekkep...) ve telefonun paleti de U.Toon'a bakar.
    ///  • Yazı tipi: Comic Relief (AnaMenuGorselleri.ToonYazi / ToonYaziKalin); dil özel yazı tipi istiyorsa (Japonca, Çince,
    ///    Korece, Arapça) dokunulmaz. Kalın yazılar U.Kalinlastir'dan Comic Relief Bold alır.
    ///  • Stil oyun sürerken değişirse (editör menüsü): sınıf ve stil dosyaları açılır / kapanır, kurulurken satır içi renk / yazı tipi
    ///    alan parçalar HUD görünümü değişmiş gibi baştan kurulur (HudV2Uygula(zorla)). Toon kapalıyken hiçbir şey değişmez.
    /// </summary>
    public partial class GameUI
    {
        static StyleSheet oyunToonTaban, oyunToonStil;
        static bool oyunToonArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunToonSifirla() { oyunToonArandi = false; oyunToonTaban = null; oyunToonStil = null; }

        static void OyunToonAra()
        {
            if (oyunToonArandi) return;
            oyunToonArandi = true;
            oyunToonTaban = Resources.Load<StyleSheet>("UI/Arayuz/OyunToonTaban");
            oyunToonStil = Resources.Load<StyleSheet>("UI/Arayuz/OyunToon");
            if (oyunToonTaban == null || oyunToonStil == null)
                Debug.LogWarning("Toon oyun arayüzü stili bulunamadı: Resources/UI/Arayuz/OyunToonTaban.uss / OyunToon.uss (orijinal görünüm kullanılır)");
        }

        /// <summary>Oyun içi arayüz toon görünümde mi: toon garaj seçili ve render'ı var (AnaMenuGaraj.ToonEtkin), stil dosyaları yerinde.</summary>
        internal static bool OyunToon
        {
            get
            {
                if (!AnaMenuGaraj.ToonEtkin) return false;
                OyunToonAra();
                return oyunToonTaban != null && oyunToonStil != null;
            }
        }

        /// <summary>
        /// Bir belgeye / köke toon stil dosyalarını ekler ya da çıkarır (oyun arayüzü ve yükleme perdesi). Sıra önemli: önce taban
        /// (üretilen), sonra elle yazılan; ikisi de Kurye.uss ve HudV2.uss'ten sonra.
        /// </summary>
        internal static void OyunToonStilleri(VisualElement kok, bool toon)
        {
            if (kok == null) return;
            OyunToonAra();
            if (oyunToonTaban != null && kok.styleSheets.Contains(oyunToonTaban)) kok.styleSheets.Remove(oyunToonTaban);
            if (oyunToonStil != null && kok.styleSheets.Contains(oyunToonStil)) kok.styleSheets.Remove(oyunToonStil);
            if (!toon || oyunToonTaban == null || oyunToonStil == null) return;
            kok.styleSheets.Add(oyunToonTaban);
            kok.styleSheets.Add(oyunToonStil);
        }

        /// <summary>0 = kapalı, 1 = lacivert toon, 2 = krem (UiOyunKrem.cs).</summary>
        static int OyunStili => !OyunToon ? 0 : OyunKrem ? 2 : 1;
        int oyunToonUygulanan;
        readonly List<VisualElement> oyunToonKatmanlar = new List<VisualElement>();

        /// <summary>
        /// Toon görünümünü şimdiki ayara göre uygular. UiKur'un sonunda (yenidenKur = false: ağaç zaten doğru paletle kuruldu)
        /// ve ayar oyun sürerken değişince (yenidenKur = true) çağrılır.
        /// </summary>
        void OyunToonUygula(bool yenidenKur)
        {
            if (uiDoc == null || uiKok == null) return;
            bool krem = OyunKrem;
            bool toon = OyunToon && !krem;
            oyunToonUygulanan = OyunStili;
            U.Toon = toon;
            U.Krem = krem;
            U.Acik = HudV2 && !toon;
            OyunToonStilleri(uiDoc.rootVisualElement, toon);
            if (oyunKremStil != null)
            {
                var stiller = uiDoc.rootVisualElement.styleSheets;
                if (stiller.Contains(oyunKremStil)) stiller.Remove(oyunKremStil);
                if (krem) stiller.Add(oyunKremStil);
                KremStilleriUygula(uiDoc.rootVisualElement, krem);
            }

            // "toon" sınıfı ve yazı tipi katmanlara: hud, pencere, telefon, üst (bildirim, rehber, kutular), ipucu, efektler, yazı tura
            oyunToonKatmanlar.Clear();
            oyunToonKatmanlar.Add(katHud); oyunToonKatmanlar.Add(katPencere); oyunToonKatmanlar.Add(katTel);
            oyunToonKatmanlar.Add(katUst); oyunToonKatmanlar.Add(katIpucu); oyunToonKatmanlar.Add(efKat); oyunToonKatmanlar.Add(ytPerde);
            var normal = toon || krem ? AnaMenuGorselleri.ToonYazi : null;   // dil özel yazı tipi istiyorsa null: yazı tipine dokunulmaz
            foreach (var k in oyunToonKatmanlar)
            {
                if (k == null) continue;
                k.EnableInClassList("toon", toon);
                k.EnableInClassList("krem", krem);
                if (normal != null) k.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(normal));
                else if (k.style.unityFontDefinition.keyword != StyleKeyword.Null) k.style.unityFontDefinition = StyleKeyword.Null;   // kökteki Inter'i devralır
            }
            if (!yenidenKur) return;

            // Stil oyun sürerken değişti: kurulurken satır içi Inter SemiBold / Comic Relief Bold alan yazılar öbürüne çevrilir,
            // satır içi renkli parçalar (sekmeler, ağaç, telefon, bina kartı, büyük kart) yeni paletle baştan kurulur
            OyunToonYaziCevir(toon || krem);
            HudV2Uygula(true);
        }

        /// <summary>Her karede (UiGuncelle): ayar değiştiyse görünümü yeniden uygular.</summary>
        void OyunToonYenile()
        {
            if (oyunToonUygulanan != OyunStili) OyunToonUygula(true);
        }

        /// <summary>
        /// Katmanlardaki satır içi kalın yazı tipini çevirir: toon açılırken Inter SemiBold → Comic Relief Bold, kapanırken tersi.
        /// Başka yazı tipi verilmiş yazılara (dil adları, takvim el yazısı) dokunmaz. Yeni kurulan yazılar zaten U.Kalinlastir'dan
        /// doğru yazı tipini alır.
        /// </summary>
        void OyunToonYaziCevir(bool toon)
        {
            var inter = UITheme.UIFontBold;
            OyunToonAra();
            var comic = AnaMenuGorselleri.ToonYaziKalin;
            if (inter == null || comic == null) return;   // dil özel yazı tipi istiyor: kalınlık Unity'nin stilinden, çevrilecek bir şey yok
            Font eski = toon ? inter : comic, yeni = toon ? comic : inter;
            var tanim = new StyleFontDefinition(FontDefinition.FromFont(yeni));
            foreach (var k in oyunToonKatmanlar)
            {
                if (k == null) continue;
                k.Query<TextElement>().ForEach(t =>
                {
                    if (t.style.unityFontDefinition.keyword == StyleKeyword.Null) return;   // devralıyor
                    if (t.style.unityFontDefinition.value.font == eski) t.style.unityFontDefinition = tanim;
                });
            }
        }
    }
}
