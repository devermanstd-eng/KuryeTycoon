using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ödül duvarı sahnesinde hareketli katmanların tutunduğu yerler (Tools/Blender/odul_duvari.py > canli_yaz;
    /// Resources/UI/OdulDuvari/canli.json). Hepsi sahne.png'de 0–1: ışık anahtarının gövdesi ve tuşu, anahtarın "kapalı" yamasının
    /// (anahtar_kapali.png) dikdörtgeni, floresan tüpler (sayfa sırasıyla), raftaki kupada parlayan nokta, yatay borunun altında
    /// örümceğin indiği nokta, süpürgeliğin dibinde farenin koştuğu çizginin iki ucu. ScKesit burada yalnız dikdörtgen (px, py yok).
    /// </summary>
    [Serializable]
    public class OdcYerler
    {
        public ScKesit anahtar, tus, yama;
        public ScKesit[] tupler;
        public ScNokta kupa, orumcek, fareSol, fareSag;
    }

    /// <summary>canli.json'un kökü.</summary>
    [Serializable]
    public class OdcDosya
    {
        public OdcYerler canli;

        /// <summary>Okur; dosya yoksa ya da bozuksa null (ekran çalışır; sahneye bağlı katmanlar kurulmaz).</summary>
        public static OdcYerler Yukle()
        {
            var ta = Resources.Load<TextAsset>("UI/OdulDuvari/canli");
            if (ta == null) return null;
            try { return JsonUtility.FromJson<OdcDosya>(ta.text)?.canli; }
            catch (Exception) { return null; }
        }
    }

    /// <summary>
    /// Ödül duvarının "canlılığı" ve çalışan ışık anahtarı (UiAlbum.cs çağırır: OdcSifirla, OdcKur, OdcOlcekle, OdcIsikAdim,
    /// OdcCanlandir, OdcDurt). Floresanların yanması, toz ve altın pırıltı UiAlbum.cs > OdCanlandir'da; buradakiler onlara ek.
    /// Öteki sahnelerdeki dil (UiAnaMenuCanli.cs, UiAyarlarCanli.cs; ortak parçalar UiSahneCanli.cs): yeni render yok, hepsi arayüz
    /// öğesi; öğeler bir kez kurulur, her adımda yalnız kaydırma / ölçek / dönme / saydamlık / boya rengi yazılır.
    ///  • Işık anahtarı (solda, duvarda): tıklanınca oda ışıkları söner (floresanlar kısa kırpışıp söner, sahne kararır, ödüller ve
    ///    izler loş-serin bir tona boyanır; yazılar okunur kalır), yeniden tıklanınca floresan gibi kırpışarak yanar. Tuşun konumu
    ///    değişir (anahtar_kapali.png yaması; yoksa tuşun yarısına gölge), "tık" sesi, fare üstündeyken el imleci ve hafif vurgu;
    ///    karanlıkta anahtarın altında küçük turuncu bir gece ışığı yanar. Durum oturum boyunca hatırlanır (odcIsikKapali).
    ///  • Panolara düşen ışık nefes alır, tüpler vızıldar (tüpün üstünde hafif oynayan parıltı).
    ///  • Asılı ödüllerde ara sıra kayan parıltı: ödülün yakın çekimi için üretilmiş parlama_&lt;id&gt;_&lt;k&gt;.png kareleri duvardaki
    ///    ödülün üstünde sırayla yanıp söner (metalde / camda ışık süzülür). Karanlıkta daha sık ve daha belirgin.
    ///  • Madalyalar (ve çok az, çerçeveli belgeler) ara sıra ve fare üstüne gelince çivinin çevresinde sönerek sallanır (ödülün
    ///    bütün katmanı gölgesiyle döner: kesim yok). Kilitli boş yuvaların izi yavaşça nefes alır.
    ///  • Raftaki kupada ara sıra yıldız parıltısı; borudan ipiyle inip çıkan küçük bir örümcek; süpürgeliğin dibinden ara sıra
    ///    koşan bir fare gölgesi (ikisi de seyrek); günün saatine göre ince renk tonu (AnaMenuIsik; öteki sahnelerle aynı).
    /// Ekran kapalıyken hiçbir şey çalışmaz (OdCanlandir çağrılmaz). Grafik kalitesi Düşük'ken adımların yarısı atlanır; örümcek,
    /// fare ve tüp vızıltısı yoktur, parıltılar seyrekleşir. canli.json yoksa yalnız sahneye bağlı olmayanlar (parıltı, sallanma,
    /// iz nefesi, ton) çalışır. Görünüm: Resources/UI/Arayuz/OdulDuvari.uss ("odc-").
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Oda ışıkları anahtardan kapatıldı (oturum boyunca hatırlanır; kayda girmez: oyun durumu değil).</summary>
        static bool odcIsikKapali;

        /// <summary>Karanlıkta sahnenin üstüne serilen koyu katmanın en yüksek saydamlığı ve ödüllerin / izlerin boyandığı ton.</summary>
        const float OdcKaranlikGuc = 0.66f;
        static readonly Color odcKaranlikOdul = new Color(0.36f, 0.39f, 0.49f), odcKaranlikIz = new Color(0.30f, 0.33f, 0.43f);
        /// <summary>Lambası sönük sayfadaki izin USS'teki boyası (.od-iz.sonuk); karanlık tonu bununla çarpılır.</summary>
        static readonly Color odcSonukIz = new Color(138f / 255f, 150f / 255f, 168f / 255f);
        const float OdcParlamaSure = 1.3f, OdcYildizSure = 0.9f;
        const int OdcParlamaKare = 3;

        OdcYerler odcYer;
        VisualElement odcAlt, odcUst, odcKaranlik, odcTon, odcYama, odcTusGolge, odcAnahtar, odcAnahtarIsik;
        VisualElement odcKupaIsik, odcKupaYildiz, odcIp, odcOrumcek, odcFare;
        readonly List<VisualElement> odcTupler = new List<VisualElement>();
        readonly VisualElement[] odcParlama = new VisualElement[OdcParlamaKare];
        OdKart odcParlamaKart;
        int odcParlamaSayisi;
        float odcDg, odcDy, odcSon, odcKontrol;
        float odcGecisBas = -99f;            // anahtara en son basıldığı an
        float odcKaranlikYazilan = -1f, odcKaranlikTazele;
        float odcParlamaBas, odcParlamaSonraki, odcDurtSonraki, odcYildizBas = -99f, odcYildizSonraki;
        float odcOrumcekBas = -99f, odcOrumcekSonraki, odcFareBas = -99f, odcFareSonraki, odcFareYon = 1f;
        bool odcAtla, odcBasladi;

        /// <summary>OdPerdeKur'dan: önceki perdenin öğeleri perdeyle birlikte gitti.</summary>
        void OdcSifirla()
        {
            odcYer = null;
            odcAlt = odcUst = odcKaranlik = odcTon = odcYama = odcTusGolge = odcAnahtar = odcAnahtarIsik = null;
            odcKupaIsik = odcKupaYildiz = odcIp = odcOrumcek = odcFare = null;
            odcTupler.Clear();
            for (int i = 0; i < odcParlama.Length; i++) odcParlama[i] = null;
            odcParlamaKart = null;
            odcParlamaSayisi = 0;
            odcDg = odcDy = odcSon = odcKontrol = 0f;
            odcKaranlikYazilan = -1f;
            odcBasladi = false;
        }

        /// <summary>
        /// OdDuvarKur'dan (ışık katmanları kurulduktan sonra): sahneye bağlı katmanlar. Çizim sırası (odSahne'nin çocukları, ışık
        /// katmanlarının üstünde; ödüllerin ve yazıların altında): alt tuval (anahtarın kapalı yaması, örümcek, fare: karanlıkta
        /// onlar da kararır), karartma, günün tonu, üst tuval (tüp parıltıları, kupanın yıldızı, anahtarın gece ışığı ve tıklanan
        /// alanı). Sahne yoksa (düz duvar) hiçbiri kurulmaz; parıltı, sallanma ve iz nefesi yine çalışır.
        /// </summary>
        void OdcKur()
        {
            odcAlt?.RemoveFromHierarchy();
            odcUst?.RemoveFromHierarchy();
            odcKaranlik?.RemoveFromHierarchy();
            odcTon?.RemoveFromHierarchy();
            OdcSifirla();
            if (!odSahneli || odSahne == null) return;
            var y = odcYer = OdcDosya.Yukle();
            var pus = AnaMenuGaraj.Pus;

            odcAlt = U.Gecirgen(odSahne, "odc-tuval");
            odcKaranlik = U.Gecirgen(odSahne, "odc-karanlik");
            odcTon = U.Gecirgen(odSahne, "odc-ton");
            odcUst = U.Gecirgen(odSahne, "odc-tuval");
            if (y == null) return;

            bool anahtarVar = y.anahtar != null && y.anahtar.Gecerli;
            if (anahtarVar)
            {
                var yamaDoku = y.yama != null && y.yama.Gecerli ? OdulDuvariYerlesim.Doku("anahtar_kapali") : null;
                if (yamaDoku != null)
                {
                    odcYama = U.Gecirgen(odcAlt, "odc-yama");
                    OdResim(odcYama, yamaDoku);
                }
                else if (y.tus != null && y.tus.Gecerli) odcTusGolge = U.Gecirgen(odcAlt, "odc-tus-golge");   // yama henüz üretilmemiş
            }
            if (!ScDusuk)
            {
                if (y.orumcek != null && y.orumcek.Gecerli)
                {
                    odcIp = U.Gecirgen(odcAlt, "odc-ip");
                    odcOrumcek = U.Gecirgen(odcAlt, "odc-orumcek");
                    U.Gecirgen(odcOrumcek, "odc-orumcek-bacak");
                    U.Gecirgen(odcOrumcek, "odc-orumcek-bacak", "ters");
                }
                if (y.fareSol != null && y.fareSol.Gecerli && y.fareSag != null && y.fareSag.Gecerli)
                {
                    odcFare = U.Gecirgen(odcAlt, "odc-fare");
                    U.Gecirgen(odcFare, "odc-fare-kuyruk");
                }
            }
            if (y.tupler != null)
                foreach (var t in y.tupler)
                    odcTupler.Add(t != null && t.Gecerli ? ScLeke(odcUst, "odc-leke", pus, new Color(0.86f, 0.93f, 1f)) : null);
            if (y.kupa != null && y.kupa.Gecerli)
            {
                odcKupaIsik = ScLeke(odcUst, "odc-leke", AnaMenuGorselleri.Parilti, Color.white);
                odcKupaYildiz = U.Gecirgen(odcUst, "odc-yildiz");
                U.Gecirgen(odcKupaYildiz, "odc-yildiz-kol");
                U.Gecirgen(odcKupaYildiz, "odc-yildiz-kol", "dik");
            }
            if (anahtarVar)
            {
                odcAnahtarIsik = ScLeke(odcUst, "odc-leke", pus, new Color(1f, 0.56f, 0.20f));
                odcAnahtar = U.El(odcUst, "odc-anahtar");   // tıklanır (sahnenin geri kalanı tıklamayı geçirir)
                U.Gecirgen(odcAnahtar, "odc-anahtar-vurgu");
                odcAnahtar.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
                odcAnahtar.RegisterCallback<PointerEnterEvent>(_ => { odcAnahtar?.AddToClassList("ust"); GameSounds.Play(Sfx.Ustunde); });
                odcAnahtar.RegisterCallback<PointerLeaveEvent>(_ => odcAnahtar?.RemoveFromClassList("ust"));
                odcAnahtar.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    OdcAnahtarTikla();
                    ev.StopPropagation();
                });
            }
            OdcAnahtarGorunum();
        }

        /// <summary>Sahnedeki dikdörtgeni (0–1) tuvalde piksele oturtur (pay: her yana eklenen piksel).</summary>
        void OdcKutuKoy(VisualElement e, ScKesit k, float pay = 0f)
        {
            if (e == null || k == null) return;
            e.style.left = k.x0 * odcDg - pay;
            e.style.top = k.y0 * odcDy - pay;
            e.style.width = (k.x1 - k.x0) * odcDg + 2f * pay;
            e.style.height = (k.y1 - k.y0) * odcDy + 2f * pay;
        }

        /// <summary>OdOlcekle'den (ekran boyu değişince): tuvaller sahnenin ekrandaki yerine (ox, oy; boyu dg × dy), yeri sabit öğeler yerine.</summary>
        void OdcOlcekle(float ox, float oy, float dg, float dy)
        {
            if (odcAlt == null || odcUst == null || dg < 2f || dy < 2f) return;
            odcDg = dg;
            odcDy = dy;
            foreach (var t in new[] { odcAlt, odcUst })
            {
                t.style.left = ox;
                t.style.top = oy;
                t.style.width = dg;
                t.style.height = dy;
            }
            var y = odcYer;
            if (y == null) return;
            OdcKutuKoy(odcYama, y.yama);
            OdcTusGolgeKoy();
            if (odcAnahtar != null)
            {
                // tıklanan alan gövdeden biraz geniş (küçük ekranda da rahat tıklansın)
                float en = (y.anahtar.x1 - y.anahtar.x0) * dg;
                OdcKutuKoy(odcAnahtar, y.anahtar, Mathf.Max(5f, (30f - en) * 0.5f));
                float pm = (y.anahtar.x1 - y.anahtar.x0) * dg / 0.10f;   // gövde 10 cm
                ScKoy(odcAnahtarIsik, (y.anahtar.x0 + y.anahtar.x1) * 0.5f * dg, y.anahtar.y1 * dy - 0.012f * pm, Mathf.Max(8f, 0.07f * pm), Mathf.Max(8f, 0.07f * pm));
            }
            for (int i = 0; i < odcTupler.Count; i++)
            {
                if (odcTupler[i] == null) continue;
                var t = y.tupler[i];
                ScKoy(odcTupler[i], (t.x0 + t.x1) * 0.5f * dg, (t.y0 + t.y1) * 0.5f * dy, (t.x1 - t.x0) * dg * 1.12f, Mathf.Max(18f, (t.y1 - t.y0) * dy * 9f));
            }
            if (odcKupaIsik != null)
            {
                float pm = y.kupa.m * dg;
                ScKoy(odcKupaIsik, y.kupa.x * dg, y.kupa.y * dy, Mathf.Max(14f, 0.20f * pm), Mathf.Max(14f, 0.20f * pm));
                ScKoy(odcKupaYildiz, y.kupa.x * dg, y.kupa.y * dy, Mathf.Max(12f, 0.13f * pm), Mathf.Max(12f, 0.13f * pm));
            }
            if (odcIp != null)
            {
                float pm = y.orumcek.m * dg;
                odcIp.style.left = y.orumcek.x * dg;
                odcIp.style.top = y.orumcek.y * dy;
                odcIp.style.height = Mathf.Max(8f, OdcOrumcekInis * pm);
                float boy = Mathf.Clamp(0.016f * pm, 3f, 9f);
                odcOrumcek.style.width = boy;
                odcOrumcek.style.height = boy;
            }
            if (odcFare != null)
            {
                float pm = y.fareSol.m * dg;
                odcFare.style.width = Mathf.Max(7f, 0.075f * pm);
                odcFare.style.height = Mathf.Max(3f, 0.030f * pm);
            }
        }

        /// <summary>Yama yokken tuşun konumu: basılı (içeri gömülü) yarıya gölge. Açıkken üst yarı, kapalıyken alt yarı basılı.</summary>
        void OdcTusGolgeKoy()
        {
            if (odcTusGolge == null || odcYer == null || odcDg < 2f) return;
            var t = odcYer.tus;
            float orta = (t.y0 + t.y1) * 0.5f;
            odcTusGolge.style.left = t.x0 * odcDg;
            odcTusGolge.style.width = (t.x1 - t.x0) * odcDg;
            odcTusGolge.style.top = (odcIsikKapali ? orta : t.y0) * odcDy;
            odcTusGolge.style.height = (t.y1 - t.y0) * 0.5f * odcDy;
        }

        /// <summary>Anahtarın duruma bağlı görünümü: kapalı yaması, tuş gölgesi, ipucu yazısı.</summary>
        void OdcAnahtarGorunum()
        {
            if (odcYama != null) U.Goster(odcYama, odcIsikKapali);
            OdcTusGolgeKoy();
            if (odcAnahtar != null) odcAnahtar.tooltip = odcIsikKapali ? Dil.L("Işığı yak") : Dil.L("Işığı kapat");
        }

        /// <summary>Anahtara tıklandı: ışıklar söner ya da (floresan gibi, sayfalar sırayla kırpışarak) yeniden yanar.</summary>
        void OdcAnahtarTikla()
        {
            odcIsikKapali = !odcIsikKapali;
            float simdi = Time.unscaledTime;
            odcGecisBas = simdi;
            GameSounds.Play(Sfx.Tik);
            if (!odcIsikKapali)
            {
                int sira = 0;
                foreach (var i in odIsiklar)
                {
                    if (!i.yanik) continue;
                    i.yanmaBas = simdi + 0.12f + 0.24f * sira++;
                    i.tik = false;
                }
                odDipIsik = null;
            }
            OdcAnahtarGorunum();
        }

        /// <summary>Işık kapatılınca: floresan iki kez kırpışıp söner (çarpan; t anahtara basıldığından beri geçen süre).</summary>
        static float OdcSonme(float t)
        {
            if (t < 0f) return 1f;
            if (t < 0.05f) return 0.35f;
            if (t < 0.11f) return 0.90f;
            if (t < 0.16f) return 0.20f;
            if (t < 0.24f) return 0.55f;
            return t < 0.42f ? Mathf.Lerp(0.30f, 0f, (t - 0.24f) / 0.18f) : 0f;
        }

        /// <summary>
        /// OdCanlandir'ın başında, her kare: odanın aydınlığı (1 = ışıklar açık, 0 = kapalı; geçişte floresan gibi kırpışır).
        /// lamba: sayfa lambalarının katmanlarına uygulanacak çarpan (kapatılırken birlikte söner; açılırken 1: her lamba kendi
        /// kırpışmasıyla yanar, OdcAnahtarTikla yanma anlarını yeniden kurdu).
        /// </summary>
        float OdcIsikAdim(float simdi, out float lamba)
        {
            float t = simdi - odcGecisBas;
            if (odcIsikKapali)
            {
                lamba = OdcSonme(t);
                return lamba;
            }
            lamba = 1f;
            return OdFloresanYanma(t - 0.10f, 0);
        }

        /// <summary>Panoya düşen ışığın nefesi ve tüpün vızıltısı (ışık katmanının çarpanı; 0,94–1). Düşük kalitede yalnız yavaş nefes.</summary>
        static float OdcNefes(float simdi, int sayfa)
        {
            float n = 1f - 0.035f * (0.5f + 0.5f * Mathf.Sin(simdi * 0.5f + sayfa * 2.1f));
            return ScDusuk ? n : n - 0.022f * Mathf.PerlinNoise(simdi * 9f, sayfa * 3.3f + 0.4f);
        }

        /// <summary>Asılı ödülü dürter (fare üstüne geldi ya da kendiliğinden): çivinin çevresinde sönerek sallanır. Plaket vidalı: sallanmaz.</summary>
        void OdcDurt(OdKart o, float guc)
        {
            if (o == null || o.asili == null || o.yuva == null || o.yuva.tur == "plaket" || o.anim != null || o == odOdak) return;
            if (!UstalikAlbumu.AcikMi(o.k.id)) return;
            float simdi = Time.unscaledTime;
            if (simdi - o.salinimBas < 1.4f) return;   // zaten sallanıyor: baştan başlatma (sıçramasın)
            o.salinimBas = simdi;
            o.salinimGuc = guc * (odRastgele.Next(2) == 0 ? -1f : 1f);
        }

        /// <summary>
        /// OdCanlandir'dan, her kare (ekran açıkken): oda = odanın aydınlığı (OdcIsikAdim). Karartma her kare (kırpışma keskin
        /// kalsın); gerisi ~33 ms'de bir (Düşük kalitede ~66 ms).
        /// </summary>
        void OdcCanlandir(float simdi, float oda)
        {
            if (!odcBasladi)
            {
                // ekran (ya da perde) yeni kuruldu: seyrek olayların ilk zamanları
                odcBasladi = true;
                odcParlamaSonraki = simdi + 2.5f + (float)odRastgele.NextDouble() * 3f;
                odcDurtSonraki = simdi + 5f + (float)odRastgele.NextDouble() * 5f;
                odcYildizSonraki = simdi + 3f + (float)odRastgele.NextDouble() * 5f;
                odcOrumcekSonraki = simdi + 14f + (float)odRastgele.NextDouble() * 16f;
                odcFareSonraki = simdi + 25f + (float)odRastgele.NextDouble() * 30f;
                odcOrumcekBas = odcFareBas = odcYildizBas = -99f;
            }
            float karanlik = 1f - Mathf.Clamp01(oda);
            OdcKaranlikYaz(simdi, karanlik);

            if (simdi - odcSon < ScAdimMs * 0.001f) return;
            odcSon = simdi;
            odcAtla = !odcAtla;
            bool dusuk = ScDusuk;
            if (dusuk && odcAtla) return;

            if (simdi >= odcKontrol && odcTon != null)
            {
                odcKontrol = simdi + 1f;
                odcTon.style.backgroundColor = ScDonemTonu(AnaMenuIsik.SimdikiDonem());
            }
            OdcTupYaz(simdi, dusuk);
            OdcOdulYaz(simdi);
            OdcParlamaAdim(simdi, karanlik, dusuk);
            OdcKupaYaz(simdi, karanlik, dusuk);
            OdcOrumcekYaz(simdi);
            OdcFareYaz(simdi);
            // karanlıkta anahtarın gece ışığı: yavaşça nefes alır
            ScOpak(odcAnahtarIsik, karanlik * (0.55f + 0.12f * Mathf.Sin(simdi * 1.6f)));
        }

        /// <summary>
        /// Karanlık (0–1): sahnenin üstündeki koyu katman, asılı ödüllerin, izlerin ve levhaların boyası (render'da ışıkta
        /// çizildiler: karanlıkta parlak kalmasınlar), yazıların loşluğu (USS: .od-karanlik). Yalnız değişince yazar; karanlıkken
        /// saniyede bir tazeler (sayfanın "sönük" durumu değişmiş olabilir).
        /// </summary>
        void OdcKaranlikYaz(float simdi, float k)
        {
            bool tazele = k > 0f && simdi >= odcKaranlikTazele;
            if (!tazele && Mathf.Abs(k - odcKaranlikYazilan) < 0.004f && !(k == 0f && odcKaranlikYazilan != 0f)) return;
            odcKaranlikYazilan = k;
            odcKaranlikTazele = simdi + 1f;
            ScOpak(odcKaranlik, k * OdcKaranlikGuc);
            if (odPerde != null) U.Sinif(odPerde, "od-karanlik", k > 0.5f);
            foreach (var o in odKartlar)
            {
                if (o.asili != null) OdcBoya(o.asili, Color.white, odcKaranlikOdul, k);
                if (o.iz != null) OdcBoya(o.iz, OdSayfaSonuk(o.k.sayfa) ? odcSonukIz : Color.white, odcKaranlikIz, k);
            }
            foreach (var sg in odSayfalar)
            {
                if (sg.levha != null) OdcBoya(sg.levha, Color.white, odcKaranlikOdul, k);
                if (sg.levhaIz != null) OdcBoya(sg.levhaIz, OdSayfaSonuk(sg.s) ? odcSonukIz : Color.white, odcKaranlikIz, k);
            }
        }

        /// <summary>Resmin boyasını karanlığa göre yazar: taban × (beyazdan koyu tona). k = 0: satır içi boya kaldırılır (USS'teki geçerli).</summary>
        static void OdcBoya(VisualElement e, Color taban, Color koyu, float k)
        {
            if (k <= 0f) { e.style.unityBackgroundImageTintColor = StyleKeyword.Null; return; }
            e.style.unityBackgroundImageTintColor = taban * Color.Lerp(Color.white, koyu, k);
        }

        /// <summary>Tüplerin üstündeki parıltı: lambanın parlaklığını izler, hafifçe vızıldar.</summary>
        void OdcTupYaz(float simdi, bool dusuk)
        {
            for (int i = 0; i < odcTupler.Count; i++)
            {
                if (odcTupler[i] == null) continue;
                float sev = OdSayfaSeviye(i);
                float vizilti = dusuk ? 0.13f : 0.11f + 0.06f * Mathf.PerlinNoise(simdi * 13f, i * 5.7f);
                ScOpak(odcTupler[i], sev * vizilti);
            }
        }

        /// <summary>Asılı ödüllerin sallanması (çivinin çevresinde, sönerek), ara sıra kendiliğinden dürtme, boş izlerin nefesi.</summary>
        void OdcOdulYaz(float simdi)
        {
            if (simdi >= odcDurtSonraki && odKartlar.Count > 0)
            {
                odcDurtSonraki = simdi + 6f + (float)odRastgele.NextDouble() * 8f;
                OdcDurt(odKartlar[odRastgele.Next(odKartlar.Count)], 0.55f + 0.45f * (float)odRastgele.NextDouble());
            }
            for (int n = 0; n < odKartlar.Count; n++)
            {
                var o = odKartlar[n];
                if (o.asili == null || o.iz == null) continue;
                bool acik = UstalikAlbumu.AcikMi(o.k.id);
                if (!acik)
                {
                    // kilitli yuva: izin gölgesi yavaşça nefes alır (USS'teki 0,8'in çevresinde)
                    float iz = 0.80f + 0.075f * Mathf.Sin(simdi * 0.55f + n * 1.7f);
                    if (Mathf.Abs(iz - o.izYazilan) > 0.012f) { o.izYazilan = iz; o.iz.style.opacity = iz; }
                    continue;
                }
                if (o.anim != null) { o.aciYazilan = 0f; continue; }   // asılma animasyonu: dönmeyi o yazar, bitince kaldırır
                if (o == odOdak)
                {
                    // odakta (duvardaki kopya gizli): yarım kalmış sallanma dönünce eğri durmasın
                    if (o.aciYazilan != 0f) { o.aciYazilan = 0f; o.asili.style.rotate = StyleKeyword.Null; }
                    continue;
                }
                bool madalya = o.yuva.tur == "madalya";
                float aci = o.yuva.tur == "plaket" ? 0f
                    : ScSalinim(simdi - o.salinimBas, o.salinimGuc * (madalya ? 2.4f : 0.7f), madalya ? 0.85f : 0.6f, madalya ? 1.5f : 1.1f, madalya ? 5.5f : 4f);
                if (Mathf.Abs(aci - o.aciYazilan) < 0.02f && !(aci == 0f && o.aciYazilan != 0f)) continue;
                o.aciYazilan = aci;
                if (aci == 0f) o.asili.style.rotate = StyleKeyword.Null;
                else o.asili.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            }
        }

        /// <summary>Kayan parıltı alabilir: ödül asılı, görülmüş, asılma animasyonu bitmiş, odakta değil.</summary>
        bool OdcParlamaOlur(OdKart o) =>
            o.asili != null && o.anim == null && o != odOdak && UstalikAlbumu.AcikMi(o.k.id) && UstalikAlbumu.Gorulmus(o.k.id);

        /// <summary>
        /// Ara sıra asılı ödüllerden birinin üstünden parıltı kayar: yakın çekimin parlama kareleri (parlama_&lt;id&gt;_&lt;k&gt;.png;
        /// kadrajı yuvanın dikdörtgeni) ödülün katmanının içinde sırayla yanıp söner (ödülle birlikte sallanır). Üç öğelik tek
        /// havuz sıradaki ödüle taşınır. Karanlıkta daha sık ve belirgin (metal karanlıkta öne çıkar).
        /// </summary>
        void OdcParlamaAdim(float simdi, float karanlik, bool dusuk)
        {
            if (odcParlamaKart != null)
            {
                float p = (simdi - odcParlamaBas) / OdcParlamaSure;
                bool bitti = p >= 1f || !OdcParlamaOlur(odcParlamaKart);
                float guc = Mathf.Lerp(0.55f, 0.85f, karanlik);
                for (int i = 0; i < odcParlamaSayisi; i++)
                    ScOpak(odcParlama[i], bitti ? 0f : guc * Mathf.Clamp01(1f - Mathf.Abs(p * (odcParlamaSayisi + 1) - (i + 1))));
                if (bitti) odcParlamaKart = null;
                return;
            }
            if (simdi < odcParlamaSonraki) return;
            float ara = Mathf.Lerp(5f, 2.5f, karanlik) * (dusuk ? 2f : 1f);
            odcParlamaSonraki = simdi + ara + (float)odRastgele.NextDouble() * ara;
            int n = 0;
            foreach (var o in odKartlar) if (OdcParlamaOlur(o)) n++;
            if (n == 0) return;
            int sec = odRastgele.Next(n);
            OdKart secilen = null;
            foreach (var o in odKartlar)
            {
                if (!OdcParlamaOlur(o)) continue;
                if (sec-- == 0) { secilen = o; break; }
            }
            if (secilen == null) return;
            int sayi = 0;
            for (int i = 0; i < OdcParlamaKare; i++)
            {
                var doku = OdulDuvariYerlesim.Doku("parlama_" + secilen.k.id + "_" + i.ToString(CultureInfo.InvariantCulture));
                if (doku == null) break;
                if (odcParlama[i] == null) odcParlama[i] = U.Gecirgen(null, "od-katman", "odc-parlama");
                if (odcParlama[i].parent != secilen.asili) secilen.asili.Add(odcParlama[i]);
                OdResim(odcParlama[i], doku);
                odcParlama[i].style.opacity = 0f;
                sayi++;
            }
            if (sayi == 0) return;   // bu ödülün parlama kareleri üretilmemiş
            odcParlamaSayisi = sayi;
            odcParlamaKart = secilen;
            odcParlamaBas = simdi;
        }

        /// <summary>Raftaki kupada ara sıra yıldız parıltısı: sıcak hale ve dönerek büyüyüp sönen dört kollu yıldız.</summary>
        void OdcKupaYaz(float simdi, float karanlik, bool dusuk)
        {
            if (odcKupaYildiz == null) return;
            if (simdi >= odcYildizSonraki)
            {
                float ara = dusuk ? 16f : 7f;
                odcYildizSonraki = simdi + ara + (float)odRastgele.NextDouble() * ara;
                odcYildizBas = simdi;
            }
            float u = (simdi - odcYildizBas) / OdcYildizSure;
            if (u < 0f || u >= 1f)
            {
                AmcGizle(odcKupaYildiz);
                AmcGizle(odcKupaIsik);
                return;
            }
            float e = Mathf.Sin(u * Mathf.PI);
            float olcek = 0.35f + 0.75f * e;
            odcKupaYildiz.style.opacity = e * Mathf.Lerp(0.9f, 0.75f, karanlik);
            odcKupaYildiz.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
            odcKupaYildiz.style.rotate = new Rotate(new Angle(18f + 40f * u, AngleUnit.Degree));
            odcKupaIsik.style.opacity = 0.45f * e;
        }

        /// <summary>Örümceğin indiği ip boyu (m) ve bir inişin süreleri (sn): iniş, bekleme, çıkış.</summary>
        const float OdcOrumcekInis = 0.34f, OdcOrumcekIn = 3.6f, OdcOrumcekBekle = 3.0f, OdcOrumcekCik = 2.8f;

        /// <summary>Seyrek (45–100 sn'de bir): küçük bir örümcek borudan ipiyle iner, biraz sallanır, geri tırmanır.</summary>
        void OdcOrumcekYaz(float simdi)
        {
            if (odcIp == null || odcYer == null) return;
            if (simdi >= odcOrumcekSonraki)
            {
                odcOrumcekSonraki = simdi + 45f + (float)odRastgele.NextDouble() * 55f;
                odcOrumcekBas = simdi;
            }
            float t = simdi - odcOrumcekBas;
            float toplam = OdcOrumcekIn + OdcOrumcekBekle + OdcOrumcekCik;
            if (t < 0f || t >= toplam)
            {
                AmcGizle(odcIp);
                AmcGizle(odcOrumcek);
                return;
            }
            float boy;   // ipin boyu (0–1)
            if (t < OdcOrumcekIn) boy = Mathf.SmoothStep(0f, 1f, t / OdcOrumcekIn) * (0.94f + 0.06f * Mathf.Sin(t * 5f));   // duraklaya duraklaya iner
            else if (t < OdcOrumcekIn + OdcOrumcekBekle) boy = 1f;
            else boy = 1f - Mathf.SmoothStep(0f, 1f, (t - OdcOrumcekIn - OdcOrumcekBekle) / OdcOrumcekCik);
            boy = Mathf.Clamp01(boy);
            var n = odcYer.orumcek;
            float pm = n.m * odcDg;
            float uzun = OdcOrumcekInis * pm * boy;
            float sal = 1.2f * boy * Mathf.Sin(simdi * 1.7f);   // ipin ucunda hafifçe sallanır (piksel)
            float govde = odcOrumcek.resolvedStyle.width;
            if (float.IsNaN(govde) || govde < 1f) govde = 4f;
            odcIp.style.scale = new Scale(new Vector3(1f, Mathf.Max(0.001f, boy), 1f));
            odcIp.style.opacity = 0.38f;
            odcOrumcek.style.translate = new Translate(n.x * odcDg + sal - govde * 0.5f, n.y * odcDy + uzun - govde * 0.3f);
            odcOrumcek.style.opacity = Mathf.Clamp01(boy * 12f);
        }

        /// <summary>Çok seyrek (1–2,5 dk'da bir): süpürgeliğin dibinden bir fare gölgesi koşar; yolun ortasında bir an durup devam eder.</summary>
        void OdcFareYaz(float simdi)
        {
            if (odcFare == null || odcYer == null) return;
            if (simdi >= odcFareSonraki)
            {
                odcFareSonraki = simdi + 60f + (float)odRastgele.NextDouble() * 90f;
                odcFareBas = simdi;
                odcFareYon = odRastgele.Next(2) == 0 ? 1f : -1f;
            }
            const float Sure = 3.4f;
            float t = simdi - odcFareBas;
            if (t < 0f || t >= Sure) { AmcGizle(odcFare); return; }
            // yol: hızlı koşu, ortada 0,5 sn duraklama, yine koşu
            float u = t < 1.3f ? 0.46f * Mathf.SmoothStep(0f, 1f, t / 1.3f)
                : t < 1.8f ? 0.46f
                : 0.46f + 0.54f * Mathf.SmoothStep(0f, 1f, (t - 1.8f) / (Sure - 1.8f));
            if (odcFareYon < 0f) u = 1f - u;
            var a = odcYer.fareSol;
            var b = odcYer.fareSag;
            float en = odcFare.resolvedStyle.width, boy = odcFare.resolvedStyle.height;
            if (float.IsNaN(en) || en < 1f) return;
            bool duruyor = t >= 1.3f && t < 1.8f;
            float zipla = duruyor ? 0f : Mathf.Abs(Mathf.Sin(simdi * 26f)) * boy * 0.18f;   // koşarken hafif hoplar
            odcFare.style.translate = new Translate(Mathf.Lerp(a.x, b.x, u) * odcDg - en * 0.5f, Mathf.Lerp(a.y, b.y, u) * odcDy - boy - zipla);
            odcFare.style.scale = new Scale(new Vector3(odcFareYon, 1f, 1f));   // kuyruk arkada kalsın
            odcFare.style.opacity = 0.62f * Mathf.Clamp01(t * 6f) * Mathf.Clamp01((Sure - t) * 6f);
        }
    }
}
