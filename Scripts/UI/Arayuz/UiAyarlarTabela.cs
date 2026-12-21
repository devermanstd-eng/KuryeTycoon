using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) "← Ana menü" tuşu ve ayar defterindeki kontrollerin küçük kod işleri. Görünüm
    /// AyarlarSahne.uss (klasik) ve AyarlarToon.uss'te; görseller Resources/UI/AyarlarKontrol/ (Tools/ayarlar_kontrol_gorselleri.py).
    ///  • Tabela: "← Ana menü" atölyenin tavanından iki kısa pirinç zincirle sarkan emaye tabeladır (çekmece etiketleri gibi
    ///    koyu antrasit, pirinç kenar, krem iç çerçeve ve yazı; fare üstünde iç çerçeve ve yazı seçili sekme sarısına ısınır;
    ///    Kayıtlar'daki askıdaki anahtar etiketi ve Kurulum'daki "← Kayıtlar" damgası gibi sahnenin kendi eşyası). Zincirler
    ///    ekranın üst kenarından iner; tabela üst satırda eskisiyle aynı yerde (başlığın solunda), dil ne olursa olsun yazısına
    ///    göre genişler (9 dilim). Fare üstüne gelince girdiği yandan itilmiş gibi zincirlerinden hafifçe sallanır (sönümlü
    ///    sarkaç, ~1,3 Hz, en çok birkaç derece), zincirler hafifçe şıngırdar (AyarlarSesleri > alet_metal, kısık); basınca
    ///    aşağı çekilir (USS :active), bırakınca ana menüye döner. Dönme noktası zincirlerin tepesi (kabın üst ortası).
    ///  • Onay kutularının tiki: Yazici'nin çizdiği düz tik satır içi resim (U.OnayIsareti); defter sayfasında tükenmez kalemle
    ///    atılmış tik (AyarlarKontrol/tik) gösterilsin diye o satır içi resim kaldırılır (USS'teki resim geçer). Yazici öğeleri
    ///    sekme değiştikçe yeniden kurabildiği için ~8/sn bakılır; işlenen işaret "ays-isaret" sınıfını alır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Sallanan kap (zincirler + tabela); dönme noktası üst ortası.</summary>
        VisualElement aysTabelaKap;
        float aysTabelaAci, aysTabelaHiz, aysTabelaSesZamani = -10f;

        // sarkaç: doğal frekans ~1,3 Hz (k = (2π·1,3)²), sönüm; itiş derece/sn
        const float AysTabelaYay = 66f, AysTabelaSonum = 2.4f, AysTabelaItis = 46f, AysTabelaEnCok = 8f;

        /// <summary>Üst satıra (ays-ust) "← Ana menü" emaye tabelasını kurar; tıklanınca ana menü.</summary>
        Button AysTabelaKur(VisualElement ust)
        {
            aysTabelaAci = aysTabelaHiz = 0f;
            var kap = U.Gecirgen(ust, "ays-tabela-kap");
            aysTabelaKap = kap;
            var b = new Button(() => AnaEkranaGec(AnaEkran.Menu)) { text = Dil.L("← Ana menü") };
            b.AddToClassList("ays-tabela");
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            U.Kalinlastir(b);
            kap.Add(b);
            // zincirler tabelanın önünde: alttaki halka tabelanın deliğine girer (yer ve boy USS'te)
            U.Gecirgen(kap, "ays-zincir", "sol");
            U.Gecirgen(kap, "ays-zincir", "sag");
            // girdiği yandan itilir: soldan girince alt ucu sağa gider (saat yönünün tersi: açı eksi)
            b.RegisterCallback<PointerEnterEvent>(e =>
            {
                float yari = b.layout.width * 0.5f;
                float yon = e.localPosition.x < yari ? -1f : 1f;
                AysTabelaIt(yon * AysTabelaItis, 0.42f);
            });
            b.RegisterCallback<PointerDownEvent>(e =>
            {
                if (e.button != 0) return;
                AysTabelaIt((aysTabelaAci >= 0f ? 1f : -1f) * AysTabelaItis * 0.5f, 0.30f);
            }, TrickleDown.TrickleDown);
            kap.schedule.Execute(AysTabelaAdim).Every(16);
            return b;
        }

        void AysTabelaIt(float hiz, float ses)
        {
            aysTabelaHiz += hiz;
            float simdi = Time.unscaledTime;
            if (simdi - aysTabelaSesZamani > 0.45f)   // art arda girip çıkınca ses üst üste binmesin
            {
                aysTabelaSesZamani = simdi;
                AyarlarSesleri.Cal("alet_metal", ses);
            }
        }

        /// <summary>~60/sn: sönümlü sarkaç; durunca (açı ve hız ~0) hiçbir şey yazmaz.</summary>
        void AysTabelaAdim()
        {
            if (aysTabelaKap == null) return;
            if (Mathf.Abs(aysTabelaAci) < 0.02f && Mathf.Abs(aysTabelaHiz) < 0.05f)
            {
                if (aysTabelaAci != 0f || aysTabelaHiz != 0f)
                {
                    aysTabelaAci = aysTabelaHiz = 0f;
                    aysTabelaKap.style.rotate = new Rotate(new Angle(0f, AngleUnit.Degree));
                }
                return;
            }
            float dt = Mathf.Clamp(Time.unscaledDeltaTime, 0.001f, 0.05f);
            // yarı örtük Euler (kararlı): önce hız, sonra açı
            aysTabelaHiz += (-AysTabelaYay * aysTabelaAci - AysTabelaSonum * aysTabelaHiz) * dt;
            aysTabelaAci = Mathf.Clamp(aysTabelaAci + aysTabelaHiz * dt, -AysTabelaEnCok, AysTabelaEnCok);
            aysTabelaKap.style.rotate = new Rotate(new Angle(aysTabelaAci, AngleUnit.Degree));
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
