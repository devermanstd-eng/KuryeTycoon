using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) "← Ana menü" düğmesi ve ayar defterindeki kontrollerin küçük kod işleri. Görünüm
    /// AyarlarSahne.uss (klasik) ve AyarlarToon.uss'te.
    ///  • "← Ana menü": SADE, metin ağırlıklı geri düğmesi (u374; önceki tabela / plaka denemelerinin hepsi kaldırıldı: görsel,
    ///    doku, gölge, nesne taklidi yok). Başlık bloğunun diliyle aynı: krem yazı (başlıkla aynı kalın yazı tipi), arkasında çok
    ///    hafif yarı saydam koyu hap, ince 1 px açık kenar. Ok ve yazı ayrı etiketler: fare üstünde ikisi de sekme sarısına
    ///    döner, ok 3 px sola kayar, zemin biraz koyulaşır (120 ms); basınca düğme 1 px aşağı iner. Bunların hepsi USS'te
    ///    (:hover / :active + transition); kodda canlandırma yok. Genişlik yazıya göre (uzun dillerde uzar, başlık sağa kayar).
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

        /// <summary>Üst satıra (ays-ust) sade "← Ana menü" düğmesini kurar; tıklanınca ana menü.</summary>
        Button AysTabelaKur(VisualElement ust)
        {
            var kap = U.Gecirgen(ust, "ays-geri-kap");
            aysTabelaKap = kap;
            var b = new Button(() => AnaEkranaGec(AnaEkran.Menu)) { text = "" };
            b.AddToClassList("ays-geri");
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            // Çeviri "← …" diye başlar: ok ayrı etiket (fare üstünde yalnız o kayar). Ok başta değilse yazı bütün kalır.
            string metin = (Dil.L("← Ana menü") ?? "").Trim();
            string ok = "";
            if (metin.Length > 0 && metin[0] == '←')
            {
                ok = "←";
                metin = metin.Substring(1).TrimStart();
            }
            if (ok.Length > 0) U.Kalin(b, ok, "ays-geri-ok");
            U.Kalin(b, metin, "ays-geri-yazi");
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
