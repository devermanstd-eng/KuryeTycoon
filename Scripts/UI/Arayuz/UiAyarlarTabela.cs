using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) "← Ana menü" tuşu ve ayar defterindeki kontrollerin küçük kod işleri. Görünüm
    /// AyarlarSahne.uss (klasik) ve AyarlarToon.uss'te; görseller Resources/UI/AyarlarKontrol/ (Tools/ayarlar_kontrol_gorselleri.py).
    ///  • Tabela: "← Ana menü" duvardaki çiviye jüt iple asılı, elle kesilmiş küçük huş kontrplak levhadır (panoların ve tezgâhın
    ///    ahşabıyla aynı aile; yazı koyu boya; Kayıtlar'daki askıdaki anahtar etiketi ve ana menüdeki ipucu notu gibi sahnenin
    ///    kendi eşyası). Parçalar ayrı öğeler: duvara düşen gölge (tabela_golge), çividen levhanın iki deliğine inen ipler (ip;
    ///    levhanın arkasında, boyu ve açısı levhanın genişliğine göre koddan: AysTabelaIpYerlestir), levha (tabela; 9 dilim,
    ///    dil ne olursa olsun yazısına göre genişler; delikler ve ip düğümleri köşe dilimlerinde) ve çivi (civi; ipin ilmeğiyle).
    ///    Fare üstüne gelince girdiği yandan itilmiş gibi çivisinden sallanır (sönümlü sarkaç, ~1,4 Hz, en çok ~9°), duvardan
    ///    hafifçe kalkar (ölçek + gölge uzaklaşıp açılır), levha ışığa döner (USS: boya çarpanı) ve yazı hafifçe ısınır; levha
    ///    duvara yumuşakça vurur (AyarlarSesleri > alet_yumusak, kısık). Basınca duvara itilir (küçülür, gölge altına girer),
    ///    bırakınca ana menüye döner. Dönme noktası çivi (kabın üst ortası, AyarlarSahne.uss > transform-origin).
    ///  • Onay kutularının tiki: Yazici'nin çizdiği düz tik satır içi resim (U.OnayIsareti); defter sayfasında tükenmez kalemle
    ///    atılmış tik (AyarlarKontrol/tik) gösterilsin diye o satır içi resim kaldırılır (USS'teki resim geçer). Yazici öğeleri
    ///    sekme değiştikçe yeniden kurabildiği için ~8/sn bakılır; işlenen işaret "ays-isaret" sınıfını alır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Sallanan kap (gölge + ipler + levha + çivi); dönme noktası çivi.</summary>
        VisualElement aysTabelaKap, aysTabelaGolge, aysTabelaIpSol, aysTabelaIpSag;
        Button aysTabelaDugme;
        float aysTabelaAci, aysTabelaHiz, aysTabelaKalk, aysTabelaSesZamani = -10f;
        bool aysTabelaUstunde, aysTabelaBasili, aysTabelaYazildi;

        // sarkaç: doğal frekans ~1,4 Hz (k = (2π·1,4)²), sönüm; itiş derece/sn (genlik ≈ itiş / 8,9 ≈ 6,5°)
        const float AysTabelaYay = 78f, AysTabelaSonum = 1.7f, AysTabelaItis = 58f, AysTabelaEnCok = 9f;
        // yerleşim (px; AyarlarSahne.uss ve görsellerle aynı): çivinin kabın üstünden uzaklığı, ip deliğinin levhanın yan
        // kenarından ve üstünden uzaklığı (tabela.png'de 36 / 27, ölçek 0.4)
        const float AysTabelaCiviY = 4f, AysTabelaDelikX = 14.4f, AysTabelaDelikY = 10.8f;
        // gölge: dururken sol alta (ışık sağ üstte), kalkınca uzaklaşır ve açılır; ölçek kalkınca büyür, basınca küçülür
        const float AysTabelaGolgeX = -5f, AysTabelaGolgeY = 6f, AysTabelaGolgeKalkX = -4f, AysTabelaGolgeKalkY = 5f, AysTabelaKalkOlcek = 0.03f;

        /// <summary>Üst satıra (ays-ust) "← Ana menü" kontrplak tabelasını kurar; tıklanınca ana menü.</summary>
        Button AysTabelaKur(VisualElement ust)
        {
            aysTabelaAci = aysTabelaHiz = aysTabelaKalk = 0f;
            aysTabelaUstunde = aysTabelaBasili = aysTabelaYazildi = false;
            var kap = U.Gecirgen(ust, "ays-tabela-kap");
            aysTabelaKap = kap;
            // sıra = çizim sırası: gölge, ipler (levhanın arkasından deliklere), levha, çivi (iplerin birleştiği yerin üstünde)
            aysTabelaGolge = U.Gecirgen(kap, "ays-tabela-golge");
            aysTabelaIpSol = U.Gecirgen(kap, "ays-ip", "sol");
            aysTabelaIpSag = U.Gecirgen(kap, "ays-ip", "sag");
            var b = new Button(() => AnaEkranaGec(AnaEkran.Menu)) { text = Dil.L("← Ana menü") };
            b.AddToClassList("ays-tabela");
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            U.Kalinlastir(b);
            kap.Add(b);
            aysTabelaDugme = b;
            U.Gecirgen(kap, "ays-civi");
            b.RegisterCallback<GeometryChangedEvent>(_ => AysTabelaIpYerlestir());
            // girdiği yandan itilir: soldan girince alt ucu sağa gider (saat yönünün tersi: açı eksi)
            b.RegisterCallback<PointerEnterEvent>(e =>
            {
                aysTabelaUstunde = true;
                float yari = b.layout.width * 0.5f;
                float yon = e.localPosition.x < yari ? -1f : 1f;
                AysTabelaIt(yon * AysTabelaItis, 0.5f);
            });
            b.RegisterCallback<PointerLeaveEvent>(e =>
            {
                aysTabelaUstunde = false;
                aysTabelaBasili = false;
                // çıkarken el hafifçe sürter: küçük, sessiz bir itiş (salınım canlansın)
                float yari = b.layout.width * 0.5f;
                aysTabelaHiz += (e.localPosition.x < yari ? 1f : -1f) * AysTabelaItis * 0.3f;
            });
            b.RegisterCallback<PointerDownEvent>(e =>
            {
                if (e.button != 0) return;
                aysTabelaBasili = true;
                AysTabelaIt((aysTabelaAci >= 0f ? 1f : -1f) * AysTabelaItis * 0.35f, 0.35f);
            }, TrickleDown.TrickleDown);
            b.RegisterCallback<PointerUpEvent>(e => aysTabelaBasili = false, TrickleDown.TrickleDown);
            b.RegisterCallback<PointerCaptureOutEvent>(e => aysTabelaBasili = false);
            kap.schedule.Execute(AysTabelaAdim).Every(0);   // her ekran karesinde (durgunken hemen döner)
            return b;
        }

        /// <summary>İpleri çividen levhanın iki deliğine uzatır (levhanın genişliği dile göre değişir: boy ve açı buradan).
        /// Sol ip sağ ucundan (çivi), sağ ip sol ucundan döner (transform-origin USS'te): ikisi de baş aşağı çevrilmez.</summary>
        void AysTabelaIpYerlestir()
        {
            var b = aysTabelaDugme;
            if (b == null || aysTabelaIpSol == null || aysTabelaIpSag == null) return;
            var r = b.layout;
            if (float.IsNaN(r.width) || float.IsNaN(r.x) || r.width < 2f) return;
            float cx = r.x + r.width * 0.5f;
            float dx = Mathf.Max(1f, r.width * 0.5f - AysTabelaDelikX);
            float dy = Mathf.Max(1f, r.y + AysTabelaDelikY - AysTabelaCiviY);
            float boy = Mathf.Sqrt(dx * dx + dy * dy);
            float aci = Mathf.Atan2(dy, dx) * Mathf.Rad2Deg;
            aysTabelaIpSol.style.left = cx - boy;
            aysTabelaIpSol.style.width = boy;
            aysTabelaIpSol.style.rotate = new Rotate(new Angle(-aci, AngleUnit.Degree));
            aysTabelaIpSag.style.left = cx;
            aysTabelaIpSag.style.width = boy;
            aysTabelaIpSag.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
        }

        void AysTabelaIt(float hiz, float ses)
        {
            aysTabelaHiz += hiz;
            float simdi = Time.unscaledTime;
            if (simdi - aysTabelaSesZamani > 0.45f)   // art arda girip çıkınca ses üst üste binmesin
            {
                aysTabelaSesZamani = simdi;
                AyarlarSesleri.Cal("alet_yumusak", ses);   // ahşap levha duvara yumuşakça vurur
            }
        }

        /// <summary>Her ekran karesinde: sönümlü sarkaç + duvardan kalkma (fare üstünde 1, basılı −0,6, yoksa 0'a yumuşak
        /// gider); durunca (açı, hız ve kalkma yerinde) hiçbir şey yazmaz.</summary>
        void AysTabelaAdim()
        {
            if (aysTabelaKap == null) return;
            float hedef = aysTabelaBasili ? -0.6f : aysTabelaUstunde ? 1f : 0f;
            bool sarkacDurgun = Mathf.Abs(aysTabelaAci) < 0.02f && Mathf.Abs(aysTabelaHiz) < 0.05f;
            bool kalkDurgun = Mathf.Abs(aysTabelaKalk - hedef) < 0.004f;
            if (sarkacDurgun && kalkDurgun)
            {
                if (aysTabelaAci != 0f || aysTabelaHiz != 0f || aysTabelaKalk != hedef || !aysTabelaYazildi)
                {
                    aysTabelaAci = aysTabelaHiz = 0f;
                    aysTabelaKalk = hedef;
                    AysTabelaYaz();
                }
                return;
            }
            float dt = Mathf.Clamp(Time.unscaledDeltaTime, 0.001f, 0.05f);
            if (!sarkacDurgun)
            {
                // yarı örtük Euler (kararlı): önce hız, sonra açı
                aysTabelaHiz += (-AysTabelaYay * aysTabelaAci - AysTabelaSonum * aysTabelaHiz) * dt;
                aysTabelaAci = Mathf.Clamp(aysTabelaAci + aysTabelaHiz * dt, -AysTabelaEnCok, AysTabelaEnCok);
            }
            // kalkma: basınca hızlı (itilme), kalkarken / inerken yumuşak
            aysTabelaKalk = Mathf.Lerp(aysTabelaKalk, hedef, 1f - Mathf.Exp(-dt * (aysTabelaBasili ? 30f : 12f)));
            AysTabelaYaz();
        }

        /// <summary>Açı ve kalkmayı öğelere yazar: kap çivinin çevresinde döner ve ölçeklenir; gölge duvarda kalır (kabın dönüşü
        /// geri alınır: ışık dönmez), kalkınca sol alta uzaklaşır ve açılır, basınca levhanın altına girer.</summary>
        void AysTabelaYaz()
        {
            if (aysTabelaKap == null) return;
            aysTabelaYazildi = true;
            aysTabelaKap.style.rotate = new Rotate(new Angle(aysTabelaAci, AngleUnit.Degree));
            float olcek = 1f + AysTabelaKalkOlcek * aysTabelaKalk;
            aysTabelaKap.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
            if (aysTabelaGolge == null) return;
            float gx = AysTabelaGolgeX + AysTabelaGolgeKalkX * aysTabelaKalk, gy = AysTabelaGolgeY + AysTabelaGolgeKalkY * aysTabelaKalk;
            float a = aysTabelaAci * Mathf.Deg2Rad, c = Mathf.Cos(a), s = Mathf.Sin(a);
            aysTabelaGolge.style.translate = new Translate(gx * c + gy * s, -gx * s + gy * c);
            aysTabelaGolge.style.opacity = Mathf.Clamp01(1f - 0.24f * Mathf.Max(0f, aysTabelaKalk));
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
