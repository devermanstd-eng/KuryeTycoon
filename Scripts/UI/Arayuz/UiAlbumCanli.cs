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
    /// (anahtar_kapali.png) dikdörtgeni, anahtarın kapağındaki gösterge penceresi, floresan tüpler (sayfa sırasıyla), raftaki
    /// kupanın dudağında ışığın vurduğu nokta, kupa yamalarının (kupa_isik.png, kupa_karanlik.png) dikdörtgeni ve ışık katmanı
    /// kupayı kapsayan sayfalar, yatay borunun altında örümceğin indiği nokta, süpürgeliğin dibinde farenin koştuğu çizginin iki
    /// ucu (açık zeminin iki ucu: kovanın sağı, rafın solu), farenin önündeki eşyaların örtme yamasının (fare_on.png) şeridi,
    /// duvar takviminde günün yaprağının yazı alanı (dört köşe). ScKesit burada yalnız dikdörtgen (px, py yok).
    /// </summary>
    [Serializable]
    public class OdcYerler
    {
        public ScKesit anahtar, tus, yama, gosterge, kupaYama, fareOn;
        public OdcTakvimYer takvim;   // yırtmalı takvimde günün yaprağı (UiAlbumTakvim.cs)
        public ScKesit[] tupler;
        public int[] kupaLamba;
        public OdcAg[] aglar;   // örümcek ağlarının köşeleri (UiAlbumAg.cs)
        public OdcFareYer fare;  // fare.png atlasının düzeni (UiAlbumFare.cs)
        public OdcKediYer kedi;  // kedi.png atlasının düzeni, kedinin zemini ve ölçeği (UiAlbumKedi.cs)
        public OdcOrumcekYer[] orumcekYerler;   // örümceğin çıkıp girebildiği yerler (UiAlbumOrumcek.cs)
        public ScKesit[] orumcekBolgeler;       // örümceğin yürüyebildiği boş duvar bölgeleri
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
    ///    değişir (anahtar_kapali.png yaması; yoksa tuşun yarısına gölge), "tık" sesi, fare üstündeyken el imleci ve hafif vurgu.
    ///    Kapağındaki oval gösterge penceresi iki renkli: ışık AÇIKKEN yeşil, KAPALIYKEN turuncu yanar (Kayıtlar sahnesindeki
    ///    anahtarla aynı mantık). Pencerenin içinde parlak çekirdek, çevresinde yumuşak hale, kapağa ve duvara çok hafif sızan
    ///    ışık (üçü de arayüzde, karartmanın üstünde; nabız yok); yeşil daha küçük ve sakin, turuncu karanlıkta daha belirgin.
    ///    Renk geçişi floresanın kırpışmasını izler. Durum oturum boyunca hatırlanır (odcIsikKapali).
    ///  • Panolara düşen ışık nefes alır, tüpler vızıldar (tüpün üstünde hafif oynayan parıltı).
    ///  • Asılı ödüllerde ara sıra kayan parıltı: ödülün yakın çekimi için üretilmiş parlama_&lt;id&gt;_&lt;k&gt;.png kareleri duvardaki
    ///    ödülün üstünde sırayla yanıp söner (metalde / camda ışık süzülür). Karanlıkta daha sık ve daha belirgin.
    ///  • Madalyalar (ve çok az, çerçeveli belgeler) dokunulunca gerçek bir sarkaç gibi sallanıp durulur (UiAlbumSarkac.cs: fare
    ///    değince, ödül yerine asılınca, anahtarın tıkında, ara sıra hava akımında; ödülün bütün katmanı gölgesiyle çivinin
    ///    çevresinde döner). Kilitli boş yuvaların izi yavaşça nefes alır.
    ///  • Raftaki kupa ışığa gerçek bir metal gibi uyar (yıldız parıltısı yok): floresanların kupadaki yansıması render'dan gelir
    ///    (en sağdaki sayfanın ışık katmanında; o lamba sönükken öteki lambalar için kupa_isik.png) ve lambayla aynı anda
    ///    kırpışarak yanar / söner; dudağında lambanın vızıltısını izleyen küçük, yumuşak bir ışık noktası. Işık kapanınca
    ///    kupa_karanlik.png (karartmanın altında): yansıma söner, kupa koyu-sıcak tona düşer, sol kenarında anahtarın
    ///    göstergesinden gelen çok zayıf turuncu ışık kalır.
    ///  • Borudan ipiyle inip çıkan örümcek (UiAlbumOrumcek.cs) ve köşelere kurduğu ağlar (UiAlbumAg.cs); süpürgeliğin dibinden ara
    ///    sıra koşan ev faresi (UiAlbumFare.cs; ikisi de seyrek) ve çok seyrek, onu kovalayan kedinin kenardan görünen kuyruğu
    ///    (UiAlbumKedi.cs); duvardaki yırtmalı takvimde bugünün tarihi (UiAlbumTakvim.cs);
    ///    günün saatine göre ince renk tonu (AnaMenuIsik; öteki sahnelerle aynı). Akşam / gece: parçalı koyu haritalar
    ///    (odcIc*): yanan floresanın havuzu açık kalır, lambası sönük pano ve köşeler koyulaşır.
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
        const float OdcParlamaSure = 1.3f;
        const int OdcParlamaKare = 3;

        OdcYerler odcYer;
        VisualElement odcAlt, odcUst, odcKaranlik, odcTon, odcYama, odcTusGolge, odcAnahtar;
        /// <summary>
        /// 22.12 / 23.12 (kullanıcı: "tüm sahnelerin ışıklarını olması gerektiği hale getir"): akşam / gece karartması. Eskiden
        /// odcTon bütün sahnenin üstüne tek düz mor-mavi seriyordu (ScDonemTonu): yanan floresanın aydınlattığı pano da uzak köşe
        /// de aynı oranda soluyordu. Burada her sayfanın lambası ayrı yanar, bu yüzden koyu harita PARÇALI
        /// (Tools/sahne_isik_haritalari.py --sahne odul; beyaz + alfa, aynı koyu renkle üst üste):
        ///  • ic_koyu.png: bütün lambalar yanıkken karanlık kalan yerler (hep görünür);
        ///  • ic_koyu_&lt;sayfa&gt;.png: o sayfanın lambasının aydınlattığı yer; lamba SÖNÜKKEN görünür (1 − OdSayfaSeviye).
        /// Hepsi sönükken toplam düz bir karartma; lamba yanınca kendi havuzu açılır. Katmanlar odcTon'un yerinde: sahnenin,
        /// lamba katmanlarının VE alt tuvaldeki yamaların (kupa, anahtar, farenin önündeki eşyalar, üst kısım) ÜSTÜNDE: hepsi
        /// aynı tonu alır, yamaların kenarında iz kalmaz (ilk denemede ton lamba katmanlarının altındaydı: yamalar açık kalırdı).
        /// Haritalar yoksa (orijinal render) null: eski düz ton sürer.
        /// </summary>
        VisualElement odcIcKap, odcIcTaban;
        readonly List<VisualElement> odcIcLamba = new List<VisualElement>();
        readonly List<int> odcIcSayfa = new List<int>();
        float odcIcSev, odcIcHedef;
        bool odcIcIlk;
        static readonly Color OdcIcAksamRenk = new Color(0.10f, 0.09f, 0.22f), OdcIcGeceRenk = new Color(0.03f, 0.04f, 0.11f);
        /// <summary>Koyu haritaların gücü (dosyadaki en yüksek alfa 0,85 ile çarpılır: akşam ~0,34, gece ~0,64).</summary>
        const float OdcIcAksam = 0.40f, OdcIcGece = 0.75f;

        /// <summary>OdcKur'dan: koyu harita katmanları (odcTon'un hemen üstünde; yeri OdcOlcekle'den, sahneyle aynı).</summary>
        void OdcIcKoyuKur()
        {
            odcIcKap = odcIcTaban = null;
            odcIcLamba.Clear();
            odcIcSayfa.Clear();
            odcIcSev = odcIcHedef = 0f;
            odcIcIlk = true;
            var taban = Resources.Load<Texture2D>("UI/OdulDuvariToon/ic_koyu");   // dil:yok
            if (!OdToon.Acik || taban == null || odcTon == null) return;
            odcIcKap = U.Gecirgen(null, "odc-tuval");
            odSahne.Insert(odSahne.IndexOf(odcTon) + 1, odcIcKap);
            odcIcTaban = U.Gecirgen(odcIcKap, "odc-ic-koyu");
            odcIcTaban.style.backgroundImage = new StyleBackground(taban);
            foreach (var i in odIsiklar)
            {
                var d = Resources.Load<Texture2D>("UI/OdulDuvariToon/ic_koyu_" + i.s.ToString(CultureInfo.InvariantCulture));   // dil:yok
                if (d == null) continue;
                var e = U.Gecirgen(odcIcKap, "odc-ic-koyu");
                e.style.backgroundImage = new StyleBackground(d);
                odcIcLamba.Add(e);
                odcIcSayfa.Add(i.s);
            }
        }

        /// <summary>Her adımda: dönemin gücü 1,6 sn'de geçer (ilk karede hemen); lamba parçaları lambanın o anki parlaklığıyla.</summary>
        void OdcIcKoyuYaz(float dt)
        {
            if (odcIcKap == null) return;
            odcIcSev = odcIcIlk ? odcIcHedef : Mathf.MoveTowards(odcIcSev, odcIcHedef, dt / 1.6f);
            odcIcIlk = false;
            ScOpak(odcIcTaban, odcIcSev);
            for (int n = 0; n < odcIcLamba.Count; n++)
                ScOpak(odcIcLamba[n], odcIcSev * (1f - Mathf.Clamp01(OdSayfaSeviye(odcIcSayfa[n]))));
        }

        /// <summary>Toon: okunması gereken yazıların (duvar takvimi) FİLTRESİZ tuvali: odSahne'nin (fırça filtreli) hemen üstünde
        /// kardeş, odcAlt / odcUst ile aynı yer ve boyda (OdcOlcekle). Karartmanın altında kalamadığı için ışık kapanınca
        /// saydamlığı karartmayla birlikte düşer (koyu mürekkep kararmış kâğıtta kaybolur). Klasikte null (takvim odcAlt'ta).</summary>
        VisualElement odcYazi;
        VisualElement odcGostergeSizma, odcGostergeHale, odcGosterge, odcAnahtarVurgu;
        VisualElement odcKupaIsik, odcKupaYansima, odcKupaKaranlik, odcFare;
        readonly List<VisualElement> odcTupler = new List<VisualElement>();
        readonly VisualElement[] odcParlama = new VisualElement[OdcParlamaKare];
        OdKart odcParlamaKart;
        bool odcParlamaAsilma;         // süren parıltı asılma anınınki (UiAlbum.cs > OdAnimKare)
        int odcParlamaSayisi;
        float odcDg, odcDy, odcSon, odcKontrol;
        float odcGecisBas = -99f;            // anahtara en son basıldığı an
        float odcKaranlikYazilan = -1f, odcKaranlikTazele;
        float odcParlamaBas, odcParlamaSonraki;
        float odcFareBas = -99f, odcFareSonraki, odcFareYon = 1f;
        float odcGostergeYazilan = -1f;
        /// <summary>Göstergenin renkleri: ışık açıkken yeşil, kapalıyken turuncu (çekirdek, çekirdeğin ortası, hale).</summary>
        static readonly Color odcGostergeYesil = new Color(0.27f, 0.86f, 0.43f), odcGostergeYesilIc = new Color(0.78f, 1f, 0.84f),
            odcGostergeTuruncu = new Color(1f, 0.50f, 0.14f), odcGostergeTuruncuIc = new Color(1f, 0.84f, 0.59f);
        bool odcAtla, odcBasladi;

        /// <summary>OdPerdeKur'dan: önceki perdenin öğeleri perdeyle birlikte gitti.</summary>
        void OdcSifirla()
        {
            odcYer = null;
            odcAlt = odcUst = odcKaranlik = odcTon = odcYama = odcTusGolge = odcAnahtar = odcYazi = null;
            odcIcKap = odcIcTaban = null;
            odcIcLamba.Clear();
            odcIcSayfa.Clear();
            odcGostergeSizma = odcGostergeHale = odcGosterge = odcAnahtarVurgu = null;
            odcGostergeYazilan = -1f;
            odcAglar = null;
            odcKupaIsik = odcKupaYansima = odcKupaKaranlik = odcFare = null;
            odcFareKare = odcFareResim = odcFareOn = null;
            odcFareOnIsiklar.Clear();
            odcFareAktif = false;
            OdcKediSifirla();
            OdcOrumcekSifirla();
            odcTakvim = null;
            odcTupler.Clear();
            for (int i = 0; i < odcParlama.Length; i++) odcParlama[i] = null;
            odcParlamaKart = null;
            odcParlamaSayisi = 0;
            odcDg = odcDy = odcSon = odcKontrol = 0f;
            odcKaranlikYazilan = -1f;
            odcBasladi = false;
            OdUstSahneSifirla();   // u382: sahnedeki üst kısım (UiAlbumUstSahne.cs)
        }

        /// <summary>
        /// OdDuvarKur'dan (ışık katmanları kurulduktan sonra): sahneye bağlı katmanlar. Çizim sırası (odSahne'nin çocukları, ışık
        /// katmanlarının üstünde; ödüllerin ve yazıların altında): alt tuval (anahtarın kapalı yaması, kupa yamaları, örümcek,
        /// fare: karanlıkta onlar da kararır), karartma, günün tonu, üst tuval (tüp parıltıları, kupanın dudağındaki ışık noktası,
        /// anahtarın göstergesi ve tıklanan alanı). Sahne yoksa (düz duvar) hiçbiri kurulmaz; parıltı, sallanma ve iz nefesi yine çalışır.
        /// </summary>
        void OdcKur()
        {
            odcAlt?.RemoveFromHierarchy();
            odcUst?.RemoveFromHierarchy();
            odcKaranlik?.RemoveFromHierarchy();
            odcTon?.RemoveFromHierarchy();
            odcIcKap?.RemoveFromHierarchy();
            odcYazi?.RemoveFromHierarchy();
            OdcSifirla();
            if (!odSahneli || odSahne == null) return;
            var y = odcYer = OdcDosya.Yukle();
            var pus = OdToon.Leke(AnaMenuGaraj.Pus);   // toon denemesinde yumuşak leke yerine sert halkalı disk (UiAlbumToon.cs)

            odcAlt = U.Gecirgen(odSahne, "odc-tuval");
            odcKaranlik = U.Gecirgen(odSahne, "odc-karanlik");
            odcTon = U.Gecirgen(odSahne, "odc-ton");
            OdcIcKoyuKur();   // akşam / gece koyu haritaları: tonun hemen üstünde (yamaların da üstünde), üst tuvalin altında
            odcUst = U.Gecirgen(odSahne, "odc-tuval");
            if (odToonKurulan && odSahne.parent != null)
            {
                // toon: fırça filtresi odSahne'ye takılı; takvimin rakamları dişlenmesin diye filtresiz kardeş tuvalde
                odcYazi = U.Gecirgen(odSahne.parent, "odc-tuval");
                odcYazi.PlaceInFront(odSahne);
            }
            // u382: üst kısmın sahnedeki nesneleri (onur levhası, Geri plakası, "?" etiketi): yamaları alt tuvalin ilk çocukları
            // (ağların, örümceğin, farenin altında). Yerlerini kendi okur (toon'da toon klasörünün canli.json'u).
            OdUstSahneKur();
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
            if (y.kupaYama != null && y.kupaYama.Gecerli)
            {
                // kupa yamaları (render; henüz üretilmemişse yok): lambalar yanarken yansıma, ışık kapalıyken koyu hali
                var yansima = OdulDuvariYerlesim.Doku("kupa_isik");
                if (yansima != null)
                {
                    odcKupaYansima = U.Gecirgen(odcAlt, "odc-yama", "odc-sonuk");
                    OdResim(odcKupaYansima, yansima);
                }
                var koyu = OdulDuvariYerlesim.Doku("kupa_karanlik");
                if (koyu != null)
                {
                    odcKupaKaranlik = U.Gecirgen(odcAlt, "odc-yama", "odc-sonuk");
                    OdResim(odcKupaKaranlik, koyu);
                }
            }
            OdcTakvimKur(y);   // duvar takviminde bugünün tarihi (karartmanın altında: ışık kapanınca kâğıtla birlikte kararır)
            OdcAgKur(y);   // örümcek ağları (ağlar örümcekten ve fareden önce: onların altında)
            if (!ScDusuk)
            {
                // örümcek: her gelişinde başka bir yerden, başka bir davranışla (UiAlbumOrumcek.cs); kırpan kutu onu çıktığı
                // kenarın arkasında gizler (saydamlıkla belirmez)
                OdcOrumcekKur(y);
                if (y.fareSol != null && y.fareSol.Gecerli && y.fareSag != null && y.fareSag.Gecerli && !OdcFareKur(y))
                {
                    // fare.png henüz üretilmemiş: eski basit gölge
                    odcFare = U.Gecirgen(odcAlt, "odc-fare");
                    U.Gecirgen(odcFare, "odc-fare-kuyruk");
                }
                OdcKediKur();   // fareyi kovalayan kedinin kuyruğu / patisi / gözleri (UiAlbumKedi.cs; yalnız gerçek fare varsa)
            }
            if (y.tupler != null)
                foreach (var t in y.tupler)
                    odcTupler.Add(t != null && t.Gecerli ? ScLeke(odcUst, "odc-leke", pus, new Color(0.86f, 0.93f, 1f)) : null);
            if (y.kupa != null && y.kupa.Gecerli)
                odcKupaIsik = ScLeke(odcUst, "odc-leke", pus, new Color(1f, 0.95f, 0.82f));   // dudaktaki küçük ışık noktası
            if (anahtarVar)
            {
                // gösterge: duvara / kapağa sızan geniş ve çok hafif ışık, pencerenin çevresindeki hale, pencerenin kendisi
                odcGostergeSizma = ScLeke(odcUst, "odc-leke", pus, odcGostergeYesil);
                odcGostergeHale = ScLeke(odcUst, "odc-leke", pus, odcGostergeYesil);
                odcGosterge = U.Gecirgen(odcUst, "odc-gosterge");
                U.Gecirgen(odcGosterge, "odc-gosterge-ic");
                odcAnahtar = U.El(odcUst, "odc-anahtar");   // tıklanır (sahnenin geri kalanı tıklamayı geçirir)
                odcAnahtarVurgu = U.Gecirgen(odcAnahtar, "odc-anahtar-vurgu");
                odcAnahtar.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
                odcAnahtar.RegisterCallback<PointerEnterEvent>(_ => { odcAnahtar?.AddToClassList("ust"); GameSounds.Play(Sfx.Ustunde); });
                odcAnahtar.RegisterCallback<PointerLeaveEvent>(_ => odcAnahtar?.RemoveFromClassList("ust"));
                odcAnahtar.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
#if UNITY_EDITOR
                    // deneme (yalnız editörde): Alt + tık ışığı değiştirmez; fare hemen geçer, ardından kedi kesin gelir
                    if (ev.altKey) { OdcKediDene(); ev.StopPropagation(); return; }
                    if (ev.shiftKey) { OdcOrumcekDene(); ev.StopPropagation(); return; }
#endif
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
            odcOx = ox;
            odcOy = oy;
            foreach (var t in new[] { odcAlt, odcUst, odcYazi, odcIcKap })
            {
                if (t == null) continue;
                t.style.left = ox;
                t.style.top = oy;
                t.style.width = dg;
                t.style.height = dy;
            }
            OdUstSahneYerles(ox, oy, dg, dy);   // u382: sahnedeki üst kısım (UiAlbumUstSahne.cs)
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
                // gösterge penceresi (canli.json > gosterge; eski dosyada yoksa kapağın alt kısmında, tuşun altında)
                float gx = (y.anahtar.x0 + y.anahtar.x1) * 0.5f * dg, gy = Mathf.Lerp(y.anahtar.y0, y.anahtar.y1, 0.85f) * dy;
                float gen = 0.017f * pm, gboy = 0.0076f * pm;
                if (y.gosterge != null && y.gosterge.Gecerli)
                {
                    gx = (y.gosterge.x0 + y.gosterge.x1) * 0.5f * dg;
                    gy = (y.gosterge.y0 + y.gosterge.y1) * 0.5f * dy;
                    gen = (y.gosterge.x1 - y.gosterge.x0) * dg;
                    gboy = (y.gosterge.y1 - y.gosterge.y0) * dy;
                }
                gen = Mathf.Max(5f, gen);
                gboy = Mathf.Max(2.5f, gboy);
                ScKoy(odcGosterge, gx, gy, gen, gboy);
                odcGosterge.style.borderTopLeftRadius = odcGosterge.style.borderTopRightRadius =
                    odcGosterge.style.borderBottomLeftRadius = odcGosterge.style.borderBottomRightRadius = gboy * 0.5f;
                ScKoy(odcGostergeHale, gx, gy, Mathf.Max(13f, 0.046f * pm), Mathf.Max(10f, 0.034f * pm));
                ScKoy(odcGostergeSizma, gx, gy + 0.004f * pm, Mathf.Max(30f, 0.12f * pm), Mathf.Max(26f, 0.10f * pm));
            }
            OdcKutuKoy(odcKupaYansima, y.kupaYama);
            OdcKutuKoy(odcKupaKaranlik, y.kupaYama);
            for (int i = 0; i < odcTupler.Count; i++)
            {
                if (odcTupler[i] == null) continue;
                var t = y.tupler[i];
                ScKoy(odcTupler[i], (t.x0 + t.x1) * 0.5f * dg, (t.y0 + t.y1) * 0.5f * dy, (t.x1 - t.x0) * dg * 1.12f, Mathf.Max(18f, (t.y1 - t.y0) * dy * 9f));
            }
            if (odcKupaIsik != null)
            {
                float pm = y.kupa.m * dg;
                ScKoy(odcKupaIsik, y.kupa.x * dg, y.kupa.y * dy, Mathf.Max(7f, 0.040f * pm), Mathf.Max(5f, 0.026f * pm));
            }
            OdcOrumcekYerles(dg, dy);
            OdcFareYerles(dg);
            OdcKediYerles(dg);
            OdcKutuKoy(odcFareOn, y.fareOn);
            OdcTakvimYerles(dg, dy);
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
            // Fare tıkladıktan sonra anahtarın üstünde kalır: "üstünde" vurgusu (sıcak çerçeve + dolgu) karanlık odada plakanın
            // çevresinde ışıklı bir kutu gibi duruyordu. Tıklayınca vurgu kalkar; fare çıkıp yeniden gelince geri gelir.
            odcAnahtar?.RemoveFromClassList("ust");
            float simdi = Time.unscaledTime;
            odcGecisBas = simdi;
            GameSounds.Play(Sfx.Tik);
            OdcTikTitret();   // duvardaki "tık": asılı ödüller çok hafif titrer (UiAlbumSarkac.cs)
            OdcOrumcekUrkut();   // örümcek o an ortadaysa ürker, kaçar (UiAlbumOrumcek.cs)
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
                odcEsintiSonraki = simdi + 1.1f;   // ekran açıldı: kapıdan gelen hava (UiAlbumSarkac.cs)
                odcOrumcekSonraki = simdi + 12f + (float)odRastgele.NextDouble() * 14f;
                odcFareSonraki = simdi + 25f + (float)odRastgele.NextDouble() * 30f;
                odcFareBas = -99f;
                odcFareAktif = false;
                odcOrAktif = false;
            }
            float karanlik = 1f - Mathf.Clamp01(oda);
            OdcKaranlikYaz(simdi, karanlik);
            // kupa ve gösterge her kare: floresanın kırpışmasıyla aynı anda yanıp sönsünler
            OdcKupaYaz(karanlik);
            OdcGostergeYaz(karanlik);
            OdUstSahneCanli();   // u382: levhanın yanan lamba yaması (lambanın kırpışmasıyla)
            // hareket edenler her kare (akıcı): sarkaçlar; fare ve örümcek yalnız sahnedeyken (beklerken aşağıdaki seyrek adımda)
            OdcSarkacAdim(simdi);
            bool fareKosuyor = odcFareAktif, orumcekIniyor = odcOrAktif;
            if (fareKosuyor) OdcFareYaz(simdi);
            if (orumcekIniyor) OdcOrumcekYaz(simdi, karanlik);
            if (odcKediAktif) OdcKediYaz(simdi, karanlik);   // seyrek sürpriz: fareyi kovalayan kedi (UiAlbumKedi.cs)

            if (simdi - odcSon < ScAdimMs * 0.001f) return;
            odcSon = simdi;
            odcAtla = !odcAtla;
            bool dusuk = ScDusuk;
            if (dusuk && odcAtla) return;

            if (simdi >= odcKontrol && odcTon != null)
            {
                odcKontrol = simdi + 1f;
                // akşam / gece: haritalar varsa düz ton yok (bütün sahneyi aynı oranda solduruyordu); koyu haritalar boyar
                var donem = AnaMenuIsik.SimdikiDonem();
                bool harita = odcIcKap != null && ScIcIsikDonemi(donem);
                odcTon.style.backgroundColor = harita ? new Color(1f, 1f, 1f, 0f) : ScDonemTonu(donem);
                odcIcHedef = !harita ? 0f : donem == AnaMenuIsik.Donem.Gece ? OdcIcGece : OdcIcAksam;
                if (harita)
                {
                    var renk = donem == AnaMenuIsik.Donem.Gece ? OdcIcGeceRenk : OdcIcAksamRenk;
                    odcIcTaban.style.unityBackgroundImageTintColor = renk;
                    foreach (var e in odcIcLamba) e.style.unityBackgroundImageTintColor = renk;
                }
            }
            OdcIcKoyuYaz(ScAdimMs * 0.001f * (dusuk ? 2f : 1f));
            OdcTupYaz(simdi, dusuk);
            OdcOdulYaz(simdi);
            OdcParlamaAdim(simdi, karanlik, dusuk);
            OdcAgYaz(simdi, karanlik, dusuk);
            if (!orumcekIniyor) OdcOrumcekYaz(simdi, karanlik);
            if (!fareKosuyor) OdcFareYaz(simdi);
            OdcTakvimYaz(simdi);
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
            ScOpak(odcYazi, 1f - k * OdcKaranlikGuc);   // toon: filtresiz takvim karartmayla birlikte söner
            if (odPerde != null) U.Sinif(odPerde, "od-karanlik", k > 0.5f);
            foreach (var o in odKartlar)
            {
                if (o.asili != null) OdcBoya(o.asili, Color.white, odcKaranlikOdul, k);
                if (o.belge != null)   // belgenin yazıları da loşlaşır (resim boyanıyor, yazı ayrı öğe)
                {
                    if (k <= 0f) o.belge.dis.style.opacity = StyleKeyword.Null;
                    else o.belge.dis.style.opacity = 1f - 0.55f * k;
                }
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

        /// <summary>Kilitli boş yuvaların izi yavaşça nefes alır. (Asılı ödüllerin sallanması: UiAlbumSarkac.cs > OdcSarkacAdim.)</summary>
        void OdcOdulYaz(float simdi)
        {
            for (int n = 0; n < odKartlar.Count; n++)
            {
                var o = odKartlar[n];
                if (o.asili == null || o.iz == null || UstalikAlbumu.AcikMi(o.k.id)) continue;
                // izin gölgesi USS'teki 0,8'in çevresinde
                float iz = 0.80f + 0.075f * Mathf.Sin(simdi * 0.55f + n * 1.7f);
                if (Mathf.Abs(iz - o.izYazilan) > 0.012f) { o.izYazilan = iz; o.iz.style.opacity = iz; }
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
                // asılma anının parıltısı (odcParlamaAsilma): ödül henüz "animasyonda" sayılır; yalnız odak görünümü keser
                bool gecerli = odcParlamaAsilma ? odcParlamaKart.asili != null && odcParlamaKart != odOdak : OdcParlamaOlur(odcParlamaKart);
                bool bitti = p >= 1f || !gecerli;
                float guc = Mathf.Lerp(odcParlamaAsilma ? 0.70f : 0.55f, 0.85f, karanlik);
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
            OdcParlamaBaslat(secilen, simdi, false);
        }

        /// <summary>
        /// Ödülün üstünden bir kez parıltı kaydırır ('bas' anında başlar; ileride bir an olabilir). asilma: yeni ödül çiviye
        /// oturdu (UiAlbum.cs > OdAnimKare): sırası gelmiş başka bir parıltı varsa onun yerini alır ve seyrek parıltının sayacı
        /// ötelenir (hemen ardından ikincisi gelmesin). Ödülün parlama kareleri üretilmemişse hiçbir şey yapmaz.
        /// </summary>
        void OdcParlamaBaslat(OdKart o, float bas, bool asilma)
        {
            if (o == null || o.asili == null) return;
            int sayi = 0;
            for (int i = 0; i < OdcParlamaKare; i++)
            {
                var doku = OdulDuvariYerlesim.Doku("parlama_" + o.k.id + "_" + i.ToString(CultureInfo.InvariantCulture));
                if (doku == null) break;
                if (odcParlama[i] == null) odcParlama[i] = U.Gecirgen(null, "od-katman", "odc-parlama");
                if (odcParlama[i].parent != o.asili) o.asili.Add(odcParlama[i]);
                OdResim(odcParlama[i], doku);
                odcParlama[i].style.opacity = 0f;
                sayi++;
            }
            // önceki ödülün kullanılmayan kareleri görünür kalmasın (kare sayısı ödülden ödüle değişebilir)
            for (int i = sayi; i < OdcParlamaKare; i++)
                if (odcParlama[i] != null) odcParlama[i].style.opacity = 0f;
            if (sayi == 0) { if (odcParlamaKart == o) odcParlamaKart = null; return; }   // bu ödülün parlama kareleri üretilmemiş
            odcParlamaSayisi = sayi;
            odcParlamaKart = o;
            odcParlamaBas = bas;
            odcParlamaAsilma = asilma;
            if (asilma) odcParlamaSonraki = Mathf.Max(odcParlamaSonraki, bas + OdcParlamaSure + 2.5f);
        }

        /// <summary>
        /// Anahtarın göstergesi (her kare; yalnız değişince yazar): ışık açıkken yeşil, kapalıyken turuncu. k = karanlık (0–1):
        /// renk yeşilden turuncuya geçer; yeşilin halesi küçük ve soluk (aydınlık odada LED çok parlamaz), turuncununki geniş.
        /// </summary>
        void OdcGostergeYaz(float k)
        {
            if (odcGosterge == null || Mathf.Abs(k - odcGostergeYazilan) < 0.004f) return;
            odcGostergeYazilan = k;
            Color renk = Color.Lerp(odcGostergeYesil, odcGostergeTuruncu, k);
            odcGosterge.style.backgroundColor = renk;
            odcGosterge.style.borderTopColor = odcGosterge.style.borderBottomColor = odcGosterge.style.borderLeftColor =
                odcGosterge.style.borderRightColor = new Color(renk.r * 0.55f, renk.g * 0.55f, renk.b * 0.45f, 0.85f);
            if (odcGosterge.childCount > 0)
                odcGosterge[0].style.backgroundColor = Color.Lerp(odcGostergeYesilIc, odcGostergeTuruncuIc, k) * new Color(1f, 1f, 1f, 0.85f);
            odcGostergeHale.style.unityBackgroundImageTintColor = renk;
            odcGostergeSizma.style.unityBackgroundImageTintColor = renk;
            ScOpak(odcGosterge, 1f);
            // karanlıkta yalnız LED çekirdeği ve dar, hafif halesi kalır; plakaya / duvara sızan ışık çok zayıf (geniş leke
            // plakanın bütününü turuncu bir kutu gibi gösteriyordu)
            ScOpak(odcGostergeHale, Mathf.Lerp(0.34f, 0.42f, k));
            ScOpak(odcGostergeSizma, Mathf.Lerp(0.035f, 0.045f, k));
            // karanlıkta "üstünde" vurgusu da çok soluk (karartmanın üstünde çizildiği için aydınlıktaki gücüyle parlar)
            if (odcAnahtarVurgu != null) odcAnahtarVurgu.style.opacity = Mathf.Lerp(1f, 0.16f, k);
        }

        /// <summary>
        /// Raftaki kupa ve ışık (her kare). Floresanların kupadaki yansıması render'dan: kupayı kapsayan sayfanın (canli.json >
        /// kupaLamba) kendi ışık katmanında zaten var; o lamba sönükken öteki lambaların yansıması kupa_isik.png (seviyesi en
        /// parlak öteki lambanınki: aynı kırpışma). Dudaktaki küçük ışık noktası en parlak lambayı izler (vızıltısı ve
        /// kırpışmasıyla). Işık kapalıyken kupa_karanlik.png (karartmanın altında): yansıma sönmüş, sol kenarda çok zayıf turuncu.
        /// </summary>
        void OdcKupaYaz(float karanlik)
        {
            if (odcKupaIsik == null && odcKupaYansima == null && odcKupaKaranlik == null) return;
            float kapsayan = 0f, diger = 0f;
            var kl = odcYer != null ? odcYer.kupaLamba : null;
            foreach (var i in odIsiklar)
            {
                bool kapsar = false;
                if (kl != null)
                    for (int n = 0; n < kl.Length; n++)
                        if (kl[n] == i.s) { kapsar = true; break; }
                if (kapsar) kapsayan = Mathf.Max(kapsayan, i.seviye);
                else diger = Mathf.Max(diger, i.seviye);
            }
            ScOpak(odcKupaYansima, diger * (1f - Mathf.Clamp01(kapsayan)));
            ScOpak(odcKupaKaranlik, karanlik);
            float isik = Mathf.Clamp01(Mathf.Max(kapsayan, diger));
            ScOpak(odcKupaIsik, 0.30f * isik * isik);
        }

        /// <summary>Fare: fare.png varsa kare kare gerçek fare (UiAlbumFare.cs); yoksa eski basit gölge (1–2,5 dk'da bir koşar, ortada bir an durur).</summary>
        void OdcFareYaz(float simdi)
        {
            if (odcFareKare != null) { OdcFareKareliYaz(simdi); return; }   // kare kare gerçek fare (UiAlbumFare.cs)
            if (odcFare == null || odcYer == null) return;
            if (simdi >= odcFareSonraki)
            {
                odcFareSonraki = simdi + 60f + (float)odRastgele.NextDouble() * 90f;
                odcFareBas = simdi;
                odcFareYon = odRastgele.Next(2) == 0 ? 1f : -1f;
                odcFareAktif = true;
            }
            const float Sure = 3.4f;
            float t = simdi - odcFareBas;
            if (t < 0f || t >= Sure) { odcFareAktif = false; AmcGizle(odcFare); return; }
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
