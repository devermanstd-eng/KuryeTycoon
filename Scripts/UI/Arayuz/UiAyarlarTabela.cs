using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) "← Ana menü" düğmesi ve ayar defterindeki kontrollerin küçük kod işleri. Görünüm
    /// AyarlarSahne.uss (klasik) ve AyarlarToon.uss'te.
    ///  • "← Ana menü": Milki Delivery'nin (Blibloop & Doot) düğme dilinde hap düğme (u376): düz dolgu, kalın koyu kahve
    ///    kontur, içte ince açık çizgi, altta koyu "kalınlık". Katmanlar ayrı öğeler (alt: kalınlık; yüz: kontur + dolgu, içinde
    ///    iç çizgi, ok görseli ve yazı); fare üstünde yüz 2 px kalkar ve aydınlanır, basınca 2 px iner ve kalınlık kaybolur.
    ///    Bunların hepsi USS'te (:hover / :active + transition); kodda canlandırma yok, yazı rengi hiç değişmez. Kıpırdayan
    ///    yalnız iç katmanlar: Button'ın kendisi yerinde durur (fare kenardayken üstünde / değil diye titremesin).
    ///    Genişlik yazıya göre (uzun dillerde uzar, başlık sağa kayar). Yazı iki görünümde de Comic Relief Bold.
    ///    Kendi sesi yok: düğmelerin ortak üstüne gelme / tıklama sesi (GameSounds.ButonSesiBagla; Button olduğu için) yeter.
    ///    (Dosya, alan ve yöntem adlarındaki "tabela" eski asılı tabelalardan kaldı; UiAyarlarSahne.cs bu adlarla çağırır.)
    ///  • Onay kutularının tiki: Yazici'nin çizdiği düz tik satır içi resim (U.OnayIsareti); defter sayfasında tükenmez kalemle
    ///    atılmış tik (AyarlarKontrol/tik) gösterilsin diye o satır içi resim kaldırılır (USS'teki resim geçer). Yazici öğeleri
    ///    sekme değiştikçe yeniden kurabildiği için ~8/sn bakılır; işlenen işaret "ays-isaret" sınıfını alır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>"← Ana menü" düğmesinin kabı (üst satırda başlık bloğunun solundaki yer).</summary>
        VisualElement aysTabelaKap;

        /// <summary>"← Ana menü" düğmesinin türü: false → krem dolgu + koyu kahve yazı (varsayılan; koyu duvarda en iyi
        /// okunan), true → Milki'nin "Upgrade" düğmesi gibi koyu kahve dolgu + krem yazı ("ays-geri-koyu").</summary>
        const bool AysGeriKoyu = false;

        /// <summary>Ayarlar ekranının RENK TEMASI: "← Ana menü" düğmesi + bölüm başlığı bandı + seçili seçenek (fosforlu kalem
        /// dolgusu, tükenmez halka) birlikte değişir. 0 → şimdiki (krem düğme, sarı bant, sarı seçili: USS'in asıl kuralları);
        /// 1–6 → köke "ays-tema-N" sınıfı eklenir, renkler AyarlarSahne.uss / AyarlarToon.uss'teki ".ays-tema-N" kurallarından:
        /// 1 A mürekkep laciverti · 2 B kiremit · 3 C adaçayı yeşili · 4 D mühür kırmızısı · 5 E kraft kahve · 6 F mint / teal.
        /// Renk tablosu ve önizleme: Tools/ayarlar_renk_temalari.py (USS blokları oradan üretilir).</summary>
        static readonly int AysRenkTema = 1;
        /// <summary>Tanımlı tema sayısı (USS'teki ".ays-tema-1" … ".ays-tema-6"); dışındaki değer şimdiki renklerde kalır.</summary>
        const int AysRenkTemaSayisi = 6;

        /// <summary>Üst satıra (ays-ust) Milki dilindeki "← Ana menü" hap düğmesini kurar; tıklanınca ana menü.</summary>
        Button AysTabelaKur(VisualElement ust)
        {
            var kap = U.Gecirgen(ust, "ays-geri-kap");
            aysTabelaKap = kap;
            // renk teması: kök her kuruluşta yeniden yaratılır (AysKur), sınıf burada eklenir
            if (aysKok != null && AysRenkTema >= 1 && AysRenkTema <= AysRenkTemaSayisi) aysKok.AddToClassList("ays-tema-" + AysRenkTema);   // dil:yok
            var b = new Button(() => AnaEkranaGec(AnaEkran.Menu)) { text = "" };
            b.AddToClassList("ays-geri");
            if (AysGeriKoyu) b.AddToClassList("ays-geri-koyu");
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            // Çeviri "← …" diye başlar: ok yazı yerine görsel (yazıyla aynı kalınlıkta, yuvarlak uçlu). Ok başta değilse yalnız yazı.
            string metin = (Dil.L("← Ana menü") ?? "").Trim();
            bool ok = metin.Length > 0 && metin[0] == '←';
            if (ok) metin = metin.Substring(1).TrimStart();
            U.Gecirgen(b, "ays-geri-alt");                 // alttaki kalınlık (yüzün arkasında)
            var yuz = U.Gecirgen(b, "ays-geri-yuz");       // yüz: kontur + dolgu
            U.Gecirgen(yuz, "ays-geri-ic");                // konturun içindeki ince açık çizgi
            if (ok) U.Gecirgen(yuz, "ays-geri-ok");
            var yazi = U.Kalin(yuz, metin, "ays-geri-yazi");
            // Milki'nin tıknaz yuvarlak yazısı: klasik görünümde de Comic Relief Bold (yalnız Latin / Kiril; yoksa U.Kalin'inki kalır)
            var elYazisi = AnaMenuGorselleri.ToonYaziKalin;
            if (elYazisi != null) yazi.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(elYazisi));
            kap.Add(b);
            return b;
        }

        /// <summary>~8/sn (Ayarlar açıkken): onay işaretlerinin satır içi tik resmini kaldırır (defterde tükenmez tik USS'ten).</summary>
        void AysKontrolHazirla()
        {
            if (aysKok == null || anaEkran != AnaEkran.Ayarlar || amAyarKaydir == null) return;
            amAyarKaydir.Query<VisualElement>(className: "onay-isaret").ForEach(e =>
            {
                if (e.ClassListContains("ays-isaret")) return;
                e.AddToClassList("ays-isaret");
                e.style.backgroundImage = StyleKeyword.Null;
                e.style.unityBackgroundImageTintColor = StyleKeyword.Null;
            });
        }
    }
}
