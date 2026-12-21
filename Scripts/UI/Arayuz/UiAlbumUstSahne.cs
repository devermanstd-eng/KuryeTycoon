using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u382: ödül duvarının üst kısmının SAHNEDEKİ nesnelerinin yerleri (Tools/Blender/odul_duvari.py > ustk_canli;
    /// canli.json > canli > ust). Hepsi sahne.png'de 0–1: yama ust*.png yamalarının dikdörtgeni; levha / levhaYazi onur
    /// levhasının pirinç yüzü ve kazınan yazının alanı; geri / geriYazi zincirle sarkan Geri plakası ve yazı alanı (kazınmış
    /// okun sağı); soru kancaya asılı "?" etiketi; kart / kartYazi iri açıklama etiketinin (ust_kart.png) render'daki
    /// dikdörtgeni ve içindeki yazı alanı (yalnız oranları kullanılır); lamba ust_isik.png'yi açan sayfa lambası (-1: yok).
    /// </summary>
    [Serializable]
    public class OdcUstYer
    {
        public ScKesit yama, levha, levhaYazi, geri, geriYazi, geriIsik, soru, kart, kartYazi;
        public int lamba = -1;
        public bool Gecerli => yama != null && yama.Gecerli && levha != null && levha.Gecerli && levhaYazi != null && levhaYazi.Gecerli
            && geri != null && geri.Gecerli;
        /// <summary>u384: Geri madalyasında yazı yok (kabartma ok); geriYazi yalnız yazılı bir Geri nesnesinde (u382 / u383) gelir.</summary>
        public bool GeriYazili => geriYazi != null && geriYazi.Gecerli;
        /// <summary>u385: Geri nesnesi içi aydınlatmalı acil çıkış tabelası (geriIsik: ışıklı yüzün dikdörtgeni). Yüz oda karanlıkken de
        /// yanık kalır, ara sıra kırpışır; "Geri" yazısı yüzün sağ yarısına beyaz ve ışıklı yazılır (geriYazi).</summary>
        public bool GeriIsikli => geriIsik != null && geriIsik.Gecerli;
    }

    [Serializable]
    public class OdcUstKok
    {
        public OdcUstYerler canli;
    }

    [Serializable]
    public class OdcUstYerler
    {
        public OdcUstYer ust;
    }

    /// <summary>
    /// Ödül duvarının üst kısmı, "sahnenin parçası" (OdUstStil = 3). Önceki denemelerin hepsi (u368 pirinç tabela, u370 yeşil
    /// tabelalar, u371 ahşap tabela + kraft etiket + bantlı not, u381 ödül kurdelesi) render edilmiş 3B sahnenin üstüne
    /// yapıştırılmış düz 2B arayüz resimleriydi: "ucuz, sahneyle uyumsuz". Burada üst kısım Blender'da sahneye eklenmiş GERÇEK
    /// nesneler (aynı ışık, aynı malzeme, aynı toon geçişi; Tools/Blender/odul_duvari.py > "ust kisim"). u382: ceviz + pirinç
    /// levha ve zincirli plaka (donuk); u383: hepsi kargo etiketi (net, ama "ödülle alakalı değil"). u384: sahnedeki ÖDÜL ailesi:
    ///  • Başlık: en soldaki panonun solunda duvara asılı ÇERÇEVELİ BELGE (panodaki belgelerin yatay eşi: ceviz çerçeve, krem
    ///    paspartu ve kâğıt, sağında altın folyo + kırmızı mum mühür). Yazı alanı render'da boş; "Ödül duvarı" ve altındaki
    ///    "3. yuva · 9 / 11 kart açıldı" düz koyu MÜREKKEPLE yazılır; gerçek yazı tipiyle ölçülüp alana sığdırılır (SigOlc /
    ///    SigSatir). (Kazıma için kurulan üç kopyadan "golge" ve "isik" USS'te gizli.)
    ///  • Geri: belgenin altında çiviye asılı küçük ALTIN MADALYA (panodaki madalyanın yeşil-sarı kurdelesiyle); yüzünde
    ///    kabartma sola ok. Yazısı YOK (canli.json'da geriYazi gelmez: yazı öğeleri kurulmaz; ipucu "Geri dön (Esc)").
    ///    Tıklanan alan madalyanın ekrandaki kutusu. Üstüne gelince madalyaya spot vurmuş hali (ust_parlak.png) belirir.
    ///  • Açıklama: çiviye asılı "?" kargo etiketi (u383'teki gibi); üstüne gelince / tıklayınca AYNI etiket öne gelir
    ///    (ust_kart.png: küçük etiketin altından büyüyerek çıkar), yazısı üstüne yazılır.
    /// u385: Geri = duvara monte, içi aydınlatmalı küçük yeşil ACİL ÇIKIŞ TABELASI (garajlarda gerçekten bulunur; ana menüdeki
    ///    "Çıkış" simgesinin koşan adamı): render'da sola ok + kapı + koşan adam, sağ yarısı boş; "Geri" oraya beyaz, hafif yeşil
    ///    ışıltılı yazılır (canli.json > geriYazi; filtresiz kendi tuvalinde, karartmanın üstünde). Acil çıkış tabelası hep yanar:
    ///    ışıklı yüzün kopyası (ust.png'nin geriIsik kırpıntısı) ve yeşil hale ÜST tuvalde durur, ışık anahtarı kapalıyken de
    ///    parlar. 6–14 sn'de bir arızalı tabela gibi kısaca kırpışır (2–4 hızlı sönme, 0,3–0,8 sn): sönük hali ust_sonuk.png
    ///    (ust.png'den farkı), aralarında saydamlıkla geçilir; yazının ışıltısı da söner. Fare üstündeyken kırpışmaz, daha
    ///    parlak yanar (ust_parlak.png). canli.json'da geriIsik yoksa (u384 madalya) bunların hiçbiri kurulmaz.
    /// Nesneler sahne.png'de YOK: sahnenin küçük bir dikdörtgeninin yamaları (ust.png lambalar sönük, ust_isik.png en yakın
    /// lamba yanarken; alt tuvalde, karartmanın altında: ışık anahtarı kapanınca sahneyle birlikte kararır). Yerler
    /// canli.json > ust'tan (sabit piksel yok). Toon'da toon klasörünün kendi canli.json'u ve yamaları aranır. Başlığın
    /// üstüne binen örümcek ağı çizilmez (OdUstAglar).
    /// YEDEK: dosyalar yoksa (Blender henüz çalıştırılmadı), sahne yoksa ya da pencere başlığı kırpacak kadar darsa (≈ 16:10'dan
    /// dar: sahne "cover" serilince sol kenar dışarıda kalır) u381 kurdelesi görünür (o da kurulu durur, gizlidir).
    /// Çeviri: yeni metin yok.
    /// </summary>
    public partial class GameUI
    {
        OdcUstYer odUstYer;
        VisualElement odUstKap;
        VisualElement odsYama, odsIsik, odsLevhaKutu, odsGeriKutu, odsGeriTik, odsSoruTik;
        VisualElement odsGeriParlakKirp, odsGeriParlak, odsSoruParlakKirp, odsSoruParlak;
        VisualElement odsSonuk, odsCikisKirp, odsCikis, odsHale, odsHaleGenis, odsCikisTuval;   // u385: acil çıkış tabelası
        bool odsCikisVar, odsGeriUstunde;
        float odsKirpBas = -1f, odsKirpSonraki, odsKirpSure, odsKirpTohum, odsCikisYazilan = -1f;
        int odsKirpSayi;
        static readonly Color odsCikisYesil = new Color(0.30f, 1f, 0.58f);
        VisualElement odsKart;
        Label odsKartYazi;
        readonly Label[] odsBaslik = new Label[3], odsAlt = new Label[3], odsGeri = new Label[3];   // 0 gölge (üst), 1 ışık (alt), 2 asıl
        readonly VisualElement[] odsCizgi = new VisualElement[3];
        bool odsAktif, odsGorunur, odsKartAcik;
        string odsKararAnahtar, odsSigAnahtar, odsKartSigAnahtar;

        /// <summary>Sahnedeki üst kısım şu an görünüyor mu (OdFareSeridi: levha şeridin içinde kalsın).</summary>
        bool OdUstSahnede => odsAktif && odsGorunur && odUstYer != null;

        static string OdUstKlasor => OdToon.Acik ? "UI/OdulDuvariToon/" : "UI/OdulDuvari/";   // dil:yok

        /// <summary>Üst kısmın yaması: toon açıkken YALNIZ toon klasöründen (klasik yama toon sahnenin üstüne konmaz).</summary>
        static Texture2D OdUstDoku(string ad) => Resources.Load<Texture2D>(OdUstKlasor + ad);

        static OdcUstYer OdUstYerYukle()
        {
            var ta = Resources.Load<TextAsset>(OdUstKlasor + "canli");   // dil:yok
            if (ta == null) return null;
            try
            {
                var kok = JsonUtility.FromJson<OdcUstKok>(ta.text);
                var u = kok != null && kok.canli != null ? kok.canli.ust : null;
                return u != null && u.Gecerli ? u : null;
            }
            catch (Exception) { return null; }
        }

        /// <summary>OdPerdeKur'dan (OdUstStil == 3), kurdele kurulduktan sonra: yerleri okur. Kurdele (ust) yedek olarak kalır;
        /// sahnedeki nesneler kurulup göründüğünde gizlenir (OdUstSahneYerles).</summary>
        void OdUstSahneHazirla(VisualElement ust)
        {
            odUstKap = ust;
            odsKart = null;
            odsKartYazi = null;
            odsKartAcik = false;
            odsGorunur = false;
            odsKararAnahtar = odsKartSigAnahtar = null;
            odUstYer = OdUstDoku("ust") != null ? OdUstYerYukle() : null;
        }

        /// <summary>OdPerdeKur'dan, duvardan sonra (ödüllerin üstünde, odağın altında): iri açıklama etiketi. Fareyi tutmaz;
        /// kapalıyken saydam (USS: .acik ile belirir). Altında aynı dokunun koyu kopyası: sert, kaymış gölge.</summary>
        void OdUstKartKur()
        {
            if (odUstYer == null || odPerde == null) return;
            if (odUstYer.kart == null || !odUstYer.kart.Gecerli || odUstYer.kartYazi == null || !odUstYer.kartYazi.Gecerli) return;
            var doku = OdUstDoku("ust_kart");
            if (doku == null) return;
            odsKart = U.Gecirgen(odPerde, "ods-kart");
            OdResim(U.Gecirgen(odsKart, "ods-kart-doku", "ods-kart-golge"), doku);
            OdResim(U.Gecirgen(odsKart, "ods-kart-doku"), doku);
            odsKartYazi = U.Yazi(odsKart, "", "ods-kart-yazi");
            OdElYazisi(odsKartYazi);   // klasikte de el yazısı (kargo etiketine elle yazılmış not); toon'da perde zaten çevirir
        }

        /// <summary>OdcSifirla'dan: tuvallerdeki öğeler tuvallerle birlikte gitti. Yerler, kurdele kabı ve iri etiket perdenin:
        /// onlar OdUstSahneHazirla'da yenilenir. Sahnedeki üst kısım yokken kurdele görünür olmalı.</summary>
        void OdUstSahneSifirla()
        {
            odsYama = odsIsik = odsLevhaKutu = odsGeriKutu = odsGeriTik = odsSoruTik = null;
            odsGeriParlakKirp = odsGeriParlak = odsSoruParlakKirp = odsSoruParlak = null;
            odsCikisTuval?.RemoveFromHierarchy();   // sahnenin kardeşi (odcYazi gibi): tuvallerle birlikte gitmez
            odsSonuk = odsCikisKirp = odsCikis = odsHale = odsHaleGenis = odsCikisTuval = null;
            odsCikisVar = odsGeriUstunde = false;
            odsKirpBas = -1f;
            odsKirpSonraki = 0f;
            odsCikisYazilan = -1f;
            for (int i = 0; i < 3; i++) { odsBaslik[i] = odsAlt[i] = odsGeri[i] = null; odsCizgi[i] = null; }
            odsAktif = false;
            odsSigAnahtar = null;
            odsKararAnahtar = null;
            if (odUstKap != null) U.Sinif(odUstKap, "od-ust-gizli", false);
            OdUstKartGoster(false);
        }

        /// <summary>
        /// OdcKur'dan (tuvaller kurulduktan hemen sonra: yamalar alt tuvalin İLK çocukları, örümcek ağlarının, örümceğin ve
        /// farenin altında): yamalar, kazınan yazılar ve tıklanan alanlar. Yerler ya da ust.png yoksa hiçbir şey kurmaz
        /// (kurdele kalır).
        /// </summary>
        void OdUstSahneKur()
        {
            if (OdUstStil != 3 || odUstYer == null || odUstKap == null || odcAlt == null || odcUst == null) return;
            var u = odUstYer;
            var doku = OdUstDoku("ust");
            if (doku == null) return;
            odsYama = U.Gecirgen(odcAlt, "odc-yama");
            OdResim(odsYama, doku);
            var isik = u.lamba >= 0 ? OdUstDoku("ust_isik") : null;
            if (isik != null)
            {
                odsIsik = U.Gecirgen(odcAlt, "odc-yama", "odc-sonuk");
                OdResim(odsIsik, isik);
            }
            // u385: acil çıkış tabelası. Sönük hali (fark katmanı) alt tuvalde, yamaların üstünde; yanık yüzün kopyası ve hale üst
            // tuvalde (karartmanın üstünde: oda karanlıkken de yanar). Üstüne gelince parlayan fark da üst tuvalde, kopyanın üstünde.
            bool cikis = u.GeriIsikli;
            if (cikis)
            {
                var sonuk = OdUstDoku("ust_sonuk");
                if (sonuk != null)
                {
                    odsSonuk = U.Gecirgen(odcAlt, "odc-yama", "odc-sonuk");
                    OdResim(odsSonuk, sonuk);
                }
                var pus = OdToon.Leke(AnaMenuGaraj.Pus);
                odsHaleGenis = ScLeke(odcUst, "odc-leke", pus, odsCikisYesil);
                odsHale = ScLeke(odcUst, "odc-leke", pus, odsCikisYesil);
                odsCikisKirp = U.Gecirgen(odcUst, "ods-parlak-kirp");
                odsCikis = U.Gecirgen(odsCikisKirp, "odc-yama");
                OdResim(odsCikis, doku);
                odsCikisVar = true;
            }
            var parlak = OdUstDoku("ust_parlak");
            if (parlak != null)
            {
                odsGeriParlakKirp = U.Gecirgen(cikis ? odcUst : odcAlt, "ods-parlak-kirp");
                odsGeriParlak = U.Gecirgen(odsGeriParlakKirp, "ods-parlak");
                OdResim(odsGeriParlak, parlak);
                if (u.soru != null && u.soru.Gecerli)
                {
                    odsSoruParlakKirp = U.Gecirgen(odcAlt, "ods-parlak-kirp");
                    odsSoruParlak = U.Gecirgen(odsSoruParlakKirp, "ods-parlak");
                    OdResim(odsSoruParlak, parlak);
                }
            }

            // kazınan yazılar: toon'da filtresiz tuvalde (harfler dişlenmesin; karartmayla birlikte söner), klasikte alt tuvalde
            var kap = odcYazi ?? odcAlt;
            string[] ek = { "golge", "isik", "asil" };   // dil:yok
            odsLevhaKutu = U.Gecirgen(kap, "ods-kutu");
            bool geriYazili = u.GeriYazili;
            if (cikis && geriYazili)
            {
                // tabelanın yazısı: filtresiz (harfler dişlenmesin) ve karartmanın üstünde (hep yanar) kendi tuvalinde
                if (odSahne != null && odSahne.parent != null)
                {
                    odsCikisTuval = U.Gecirgen(odSahne.parent, "odc-tuval");
                    odsCikisTuval.PlaceInFront(odcYazi ?? odSahne);
                }
                odsGeriKutu = U.Gecirgen(odsCikisTuval ?? odcUst, "ods-kutu", "ods-cikis");
            }
            else odsGeriKutu = geriYazili ? U.Gecirgen(kap, "ods-kutu") : null;
            for (int i = 0; i < 3; i++)
            {
                var kat = U.Gecirgen(odsLevhaKutu, "ods-kat", ek[i]);
                odsBaslik[i] = U.Kalin(kat, "", "ods-yazi", "ods-baslik");
                odsCizgi[i] = U.Gecirgen(kat, "ods-cizgi");
                odsAlt[i] = U.Yazi(kat, "", "ods-yazi", "ods-alt");
                // kenar kopyalarının kayması: gölge 1 px yukarı (oyuğun üst iç kenarı), ışık 1 px aşağı (alt pah)
                if (i == 0) kat.style.translate = new Translate(0f, -1f);
                else if (i == 1) kat.style.translate = new Translate(0.4f, 1f);
                if (!geriYazili) continue;
                var gkat = U.Gecirgen(odsGeriKutu, "ods-kat", ek[i]);
                odsGeri[i] = U.Kalin(gkat, "", "ods-yazi", "ods-geri");
                if (i == 0) gkat.style.translate = new Translate(0f, -1f);
                else if (i == 1) gkat.style.translate = new Translate(0.4f, 1f);
            }
            if (OdToon.Acik) { AmToonYaziUygula(odsLevhaKutu); if (odsGeriKutu != null) AmToonYaziUygula(odsGeriKutu); }
            odsBaslik[2].RegisterCallback<GeometryChangedEvent>(_ => OdUstSahneSigdir());
            odsAlt[2].RegisterCallback<GeometryChangedEvent>(_ => OdUstSahneSigdir());
            if (odsGeri[2] != null) odsGeri[2].RegisterCallback<GeometryChangedEvent>(_ => OdUstSahneSigdir());

            // tıklanan alanlar: üst tuvalde (sahnenin geri kalanı tıklamayı geçirir)
            var imlec = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            odsGeriTik = U.El(odcUst, "ods-tik");
            odsGeriTik.style.cursor = imlec;
            odsGeriTik.tooltip = Dil.L("Geri dön (Esc)");
            if (odsGeriParlak == null) U.Gecirgen(odsGeriTik, "odc-anahtar-vurgu");   // parlak yama yoksa hafif arayüz vurgusu
            odsGeriTik.RegisterCallback<PointerEnterEvent>(_ => { odsGeriUstunde = true; OdUstParlat(odsGeriTik, odsGeriParlak, true); GameSounds.Play(Sfx.Ustunde); });
            odsGeriTik.RegisterCallback<PointerLeaveEvent>(_ => { odsGeriUstunde = false; OdUstParlat(odsGeriTik, odsGeriParlak, false); odsGeriParlak?.RemoveFromClassList("bas"); });
            odsGeriTik.RegisterCallback<PointerDownEvent>(_ => odsGeriParlak?.AddToClassList("bas"));
            odsGeriTik.RegisterCallback<PointerUpEvent>(_ => odsGeriParlak?.RemoveFromClassList("bas"));
            odsGeriTik.RegisterCallback<ClickEvent>(ev =>
            {
                if (ev.button != 0) return;
                ev.StopPropagation();
                OdulDuvariKapat();
            });
            if (odsKart != null && u.soru != null && u.soru.Gecerli)
            {
                odsSoruTik = U.El(odcUst, "ods-tik");
                odsSoruTik.style.cursor = imlec;
                if (odsSoruParlak == null) U.Gecirgen(odsSoruTik, "odc-anahtar-vurgu");
                odsSoruTik.RegisterCallback<PointerEnterEvent>(_ => { OdUstParlat(odsSoruTik, odsSoruParlak, true); OdUstKartGoster(true); });
                odsSoruTik.RegisterCallback<PointerLeaveEvent>(_ => { OdUstParlat(odsSoruTik, odsSoruParlak, false); OdUstKartGoster(false); });
                odsSoruTik.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    ev.StopPropagation();
                    OdUstKartGoster(true);   // fare üstündeyken zaten açık; dokunmatikte tıklama açar
                });
            }
            odsAktif = true;
            OdUstSahneGorunumYaz();
            OdUstSahneYaz();
        }

        /// <summary>OdcAgKur'dan: sahnedeki üst kısım kuruluysa, köşesi ya da kolları onur levhasının / Geri plakasının üstüne
        /// düşen örümcek ağları atılır (boruyla inen borunun arasındaki ağ başlığın üstüne biniyordu). Kurulu değilse aynen.</summary>
        OdcAg[] OdUstAglar(OdcAg[] aglar)
        {
            if (aglar == null) return new OdcAg[0];
            if (!odsAktif || odUstYer == null) return aglar;
            var u = odUstYer;
            const float Pay = 0.012f;
            float lx0 = Mathf.Min(u.levha.x0, u.geri.x0) - Pay, lx1 = Mathf.Max(u.levha.x1, u.geri.x1) + Pay;
            float ly0 = u.levha.y0 - Pay, ly1 = u.geri.y1 + Pay;
            var kalan = new System.Collections.Generic.List<OdcAg>();
            foreach (var a in aglar)
            {
                if (a == null || !a.Gecerli) continue;
                float x0 = Mathf.Min(a.x, Mathf.Min(a.x + a.ax, a.x + a.bx)), x1 = Mathf.Max(a.x, Mathf.Max(a.x + a.ax, a.x + a.bx));
                float y0 = Mathf.Min(a.y, Mathf.Min(a.y + a.ay, a.y + a.by)), y1 = Mathf.Max(a.y, Mathf.Max(a.y + a.ay, a.y + a.by));
                bool biner = x0 < lx1 && x1 > lx0 && y0 < ly1 && y1 > ly0;
                if (!biner) kalan.Add(a);
            }
            return kalan.ToArray();
        }

        static void OdUstParlat(VisualElement tik, VisualElement parlak, bool ustunde)
        {
            if (tik != null) U.Sinif(tik, "ust", ustunde);
            if (parlak != null) U.Sinif(parlak, "ust", ustunde);
        }

        void OdUstKartGoster(bool goster)
        {
            if (odsKart == null) { odsKartAcik = false; return; }
            goster = goster && odsAktif && odsGorunur;
            if (goster == odsKartAcik) return;
            odsKartAcik = goster;
            U.Sinif(odsKart, "acik", goster);
        }

        /// <summary>OdYenile'den (kurdelenin ve açıklamanın metinleri yazıldıktan sonra) ve kurulunca: aynı metinler levhaya,
        /// Geri plakasına ve iri etikete. Geri'nin oku render'da (kazınmış): yazının başındaki "← " atılır.</summary>
        void OdUstSahneYaz()
        {
            if (!odsAktif) return;
            string baslik = odBaslik != null ? odBaslik.text : Dil.L("Ödül duvarı");
            string alt = odAltBaslik != null ? odAltBaslik.text : "";
            string geri = Dil.L("← Geri").TrimStart('\u2190', ' ').Trim();
            for (int i = 0; i < 3; i++)
            {
                if (odsBaslik[i] != null && odsBaslik[i].text != baslik) odsBaslik[i].text = baslik;
                if (odsAlt[i] != null && odsAlt[i].text != alt) odsAlt[i].text = alt;
                if (odsGeri[i] != null && odsGeri[i].text != geri) odsGeri[i].text = geri;
            }
            if (odsKartYazi != null && odYardim != null && odsKartYazi.text != odYardim.text) odsKartYazi.text = odYardim.text;
            OdUstSahneSigdir();
            OdUstKartSigdir();
        }

        /// <summary>Parlak yamayı nesnenin kutusuna (pay kadar geniş) kırpar: içteki resim yamanın bütün dikdörtgenine oturur.</summary>
        void OdUstParlakKoy(VisualElement kirp, VisualElement resim, ScKesit k, float pay)
        {
            if (kirp == null || resim == null || k == null) return;
            var y = odUstYer.yama;
            float sol = k.x0 * odcDg - pay, tepe = k.y0 * odcDy - pay;
            kirp.style.left = sol;
            kirp.style.top = tepe;
            kirp.style.width = (k.x1 - k.x0) * odcDg + 2f * pay;
            kirp.style.height = (k.y1 - k.y0) * odcDy + 2f * pay;
            resim.style.left = y.x0 * odcDg - sol;
            resim.style.top = y.y0 * odcDy - tepe;
            resim.style.width = (y.x1 - y.x0) * odcDg;
            resim.style.height = (y.y1 - y.y0) * odcDy;
        }

        /// <summary>
        /// OdcOlcekle'den (tuvaller yerleştikten sonra; ox, oy: sahnenin perdedeki sol üst köşesi, dg × dy: boyu): yamalar,
        /// yazı kutuları, tıklanan alanlar ve iri etiket yerine; sahnedeki üst kısım mı, kurdele mi görünecek kararı.
        /// Karar yalnız perdenin boyuna bağlı (kurdelenin gizlenmesi alanı büyütür: gidip gelmesin): sahne "cover" serilince
        /// levhanın sol kenarı ekranda mı ve yazı okunacak boyda mı.
        /// </summary>
        void OdUstSahneYerles(float ox, float oy, float dg, float dy)
        {
            if (!odsAktif || odUstYer == null || odPerde == null || dg < 2f || dy < 2f) return;
            var u = odUstYer;
            OdcKutuKoy(odsYama, u.yama);
            OdcKutuKoy(odsIsik, u.yama);
            float pm = dg / 2048f;
            OdUstParlakKoy(odsGeriParlakKirp, odsGeriParlak, u.geri, 12f * pm);
            OdUstParlakKoy(odsSoruParlakKirp, odsSoruParlak, u.soru, 10f * pm);
            OdcKutuKoy(odsLevhaKutu, u.levhaYazi);
            if (odsGeriKutu != null) OdcKutuKoy(odsGeriKutu, u.geriYazi);
            if (odsCikisVar)
            {
                OdcKutuKoy(odsSonuk, u.yama);
                OdUstParlakKoy(odsCikisKirp, odsCikis, u.geriIsik, 0f);
                // hale: kasanın çevresinde, yalnız yakınında (dar olan belirgin, geniş olan çok hafif)
                float hx = (u.geri.x0 + u.geri.x1) * 0.5f * dg, hy = (u.geri.y0 + u.geri.y1) * 0.5f * dy;
                float hw = (u.geri.x1 - u.geri.x0) * dg, hh = (u.geri.y1 - u.geri.y0) * dy;
                ScKoy(odsHale, hx, hy, hw * 1.30f, hh * 2.3f);
                ScKoy(odsHaleGenis, hx, hy, hw * 1.75f, hh * 4.0f);
                if (odsCikisTuval != null)
                {
                    odsCikisTuval.style.left = ox;
                    odsCikisTuval.style.top = oy;
                    odsCikisTuval.style.width = dg;
                    odsCikisTuval.style.height = dy;
                }
                odsCikisYazilan = -1f;
            }
            // tıklanan alanlar nesneden biraz geniş (küçük pencerede de rahat tıklansın)
            OdcKutuKoy(odsGeriTik, u.geri, Mathf.Max(4f, (34f - (u.geri.x1 - u.geri.x0) * dg) * 0.5f));
            if (odsSoruTik != null) OdcKutuKoy(odsSoruTik, u.soru, Mathf.Max(5f, (30f - (u.soru.x1 - u.soru.x0) * dg) * 0.5f));

            float pw = odPerde.layout.width, ph = odPerde.layout.height;
            if (!float.IsNaN(pw) && !float.IsNaN(ph) && pw > 10f && ph > 10f)
            {
                string anahtar = pw.ToString("F0") + "|" + ph.ToString("F0");   // dil:yok
                if (anahtar != odsKararAnahtar)
                {
                    odsKararAnahtar = anahtar;
                    float sg = OdulDuvariYerlesim.SahneG, sy = OdulDuvariYerlesim.SahneY;
                    float s = Mathf.Max(pw / sg, ph / sy);   // "cover" ölçeği (gerçek ölçek bundan büyük olmaz)
                    float tasma = Mathf.Max(0f, sg * s - pw) * 0.5f;
                    bool icinde = (u.levha.x0 - 0.008f) * sg * s - tasma >= 2f;
                    bool okunur = (u.levhaYazi.y1 - u.levhaYazi.y0) * sy * s >= 24f;
                    odsGorunur = icinde && okunur;
                    OdUstSahneGorunumYaz();
                }
            }

            if (odsKart != null)
            {
                // öne gelmiş "?" etiketi (u383): küçük etiketin hemen altında, onunla aynı hizada; ondan büyüyerek çıkar (USS:
                // transform-origin üst orta, scale geçişi). Dik ve dar (200–290 px): sağ kenarı en soldaki panonun çıtasını ancak
                // ~%2 geçer (Faturalar panosunu örtmez); perdeden taşmaz.
                float oran = ((u.kart.x1 - u.kart.x0) * OdulDuvariYerlesim.SahneG) / Mathf.Max(1f, (u.kart.y1 - u.kart.y0) * OdulDuvariYerlesim.SahneY);
                float sagSinir = ox + (OdulDuvariYerlesim.SahneX0 + 0.037f) * dg;   // pano çıtasının başı (duvarın %1,7'si) + %2
                float en = Mathf.Clamp(dg * 0.155f, 200f, 290f);
                if (!float.IsNaN(pw) && pw > 60f) en = Mathf.Min(en, pw - 24f);
                float boy = en / Mathf.Max(0.2f, oran);
                float sol = ox + (u.soru.x0 + u.soru.x1) * 0.5f * dg - en * 0.5f, tepe = oy + u.soru.y1 * dy + 4f;
                sol = Mathf.Max(8f, Mathf.Min(sol, sagSinir - en));
                if (!float.IsNaN(pw) && pw > 60f) sol = Mathf.Clamp(sol, 8f, Mathf.Max(8f, pw - en - 12f));
                if (!float.IsNaN(ph) && ph > 60f) tepe = Mathf.Min(tepe, Mathf.Max(12f, ph - boy - 12f));
                odsKart.style.left = sol;
                odsKart.style.top = tepe;
                odsKart.style.width = en;
                odsKart.style.height = boy;
                float kg = u.kart.x1 - u.kart.x0, kb = u.kart.y1 - u.kart.y0;
                odsKartYazi.style.left = (u.kartYazi.x0 - u.kart.x0) / kg * en;
                odsKartYazi.style.top = (u.kartYazi.y0 - u.kart.y0) / kb * boy;
                odsKartYazi.style.width = (u.kartYazi.x1 - u.kartYazi.x0) / kg * en;
                odsKartYazi.style.height = (u.kartYazi.y1 - u.kartYazi.y0) / kb * boy;
                OdUstKartSigdir();
            }
            OdUstSahneSigdir();
        }

        /// <summary>Kararı uygular: sahnedeki üst kısım görünürken kurdele gizli (yer de tutmaz), değilken tersi. Yamalar her
        /// durumda görünür (sahnenin parçası; pencere darsa boş levha olarak kalır).</summary>
        void OdUstSahneGorunumYaz()
        {
            bool g = odsAktif && odsGorunur;
            if (odUstKap != null) U.Sinif(odUstKap, "od-ust-gizli", g);
            var d = g ? DisplayStyle.Flex : DisplayStyle.None;
            if (odsLevhaKutu != null) odsLevhaKutu.style.display = d;
            if (odsGeriKutu != null) odsGeriKutu.style.display = d;
            if (odsGeriTik != null) odsGeriTik.style.display = d;
            if (odsSoruTik != null) odsSoruTik.style.display = d;
            if (!g) OdUstKartGoster(false);
        }

        /// <summary>
        /// Kazınan yazıları kutularına sığdırır (panel px; gerçek yazı tipiyle ölçülür). Levha: başlık tek satır, olabildiğince
        /// büyük; alt satır tek satır, başlığın en çok ~%64'ü; alt satır okunmayacak kadar küçülüyorsa gizlenir, başlık büyür.
        /// Geri: tek satır. Metin, kutu ya da yazı tipi değişmedikçe yeniden ölçülmez.
        /// </summary>
        void OdUstSahneSigdir()
        {
            if (!odsAktif || !odsGorunur || odUstYer == null || odcDg < 2f) return;
            Label lb = odsBaslik[2], la = odsAlt[2], lg = odsGeri[2];
            if (lb == null || la == null || lb.panel == null) return;
            var u = odUstYer;
            float bw = (u.levhaYazi.x1 - u.levhaYazi.x0) * odcDg, bh = (u.levhaYazi.y1 - u.levhaYazi.y0) * odcDy;
            float gw = lg != null ? (u.geriYazi.x1 - u.geriYazi.x0) * odcDg : 0f, gh = lg != null ? (u.geriYazi.y1 - u.geriYazi.y0) * odcDy : 0f;
            if (bw < 8f || bh < 6f) return;
            var fd = lb.resolvedStyle.unityFontDefinition;
            string yaziTipi = (fd.fontAsset != null ? fd.fontAsset.name : "") + "/" + (fd.font != null ? fd.font.name : "");
            string anahtar = lb.text + "|" + la.text + "|" + (lg != null ? lg.text : "") + "|" + bw.ToString("F1") + "|" + bh.ToString("F1") + "|" + gw.ToString("F1") + "|" + yaziTipi;
            if (anahtar == odsSigAnahtar) return;
            var ob = SigOlc(lb);
            if (ob == null) return;   // henüz yerleşmedi: sonraki yerleşim olayında
            bool altVar = !string.IsNullOrEmpty(la.text);
            var oa = altVar ? SigOlc(la) : null;
            if (altVar && oa == null) return;
            var og = lg != null ? SigOlc(lg) : null;
            if (lg != null && og == null) return;
            odsSigAnahtar = anahtar;

            const float EnAz = 6f, AltEnAz = 6.5f;
            float en = bw * 0.97f;
            float oranB = ob.satirY / ob.f0, oranA = oa != null ? oa.satirY / oa.f0 : 1.25f;
            float fb = 0f, fa = 0f;
            float Tek(SigOlcu o, float enCok, float genislik)
            {
                for (float f = enCok; f >= EnAz - 0.01f; f -= 0.25f)
                    if (SigSatir(o, f, genislik) == 1) return f;
                return 0f;
            }
            if (oa != null)
            {
                // iki satır: başlık + ince çizgi + alt satır birlikte kutuya sığar (satır kutularının iç boşluğu biraz taşabilir)
                for (float tavan = bh * 0.52f; tavan >= EnAz; tavan -= 0.5f)
                {
                    float b = Tek(ob, tavan, en);
                    if (b <= 0f) break;
                    float a = Tek(oa, b * 0.64f, en);
                    if (a < AltEnAz) { fa = 0f; break; }
                    if (b * oranB * 0.86f + a * oranA * 0.92f + 3f <= bh * 1.04f) { fb = b; fa = a; break; }
                }
            }
            if (fa <= 0f) fb = Tek(ob, bh * 0.66f / Mathf.Max(0.9f, oranB * 0.8f), en);   // yalnız başlık
            if (fb <= 0f) fb = EnAz;
            float fg = og != null && gw > 6f && gh > 5f ? Tek(og, gh * 0.80f / Mathf.Max(0.9f, (og.satirY / og.f0) * 0.8f), gw * 0.96f) : 0f;
            if (fg <= 0f) fg = EnAz;
            for (int i = 0; i < 3; i++)
            {
                if (odsBaslik[i] != null) odsBaslik[i].style.fontSize = fb;
                if (odsAlt[i] != null)
                {
                    odsAlt[i].style.display = fa > 0f ? DisplayStyle.Flex : DisplayStyle.None;
                    if (fa > 0f) odsAlt[i].style.fontSize = fa;
                }
                if (odsCizgi[i] != null)
                {
                    odsCizgi[i].style.display = fa > 0f ? DisplayStyle.Flex : DisplayStyle.None;
                    odsCizgi[i].style.width = bw * 0.56f;
                }
                if (odsGeri[i] != null) odsGeri[i].style.fontSize = fg;
            }
        }

        /// <summary>İri etiketin yazısı: boyu etiketin eniyle (10,5–15 px); uzun dillerde alanına sığana kadar küçülür.</summary>
        void OdUstKartSigdir()
        {
            var l = odsKartYazi;
            if (l == null || odsKart == null || l.panel == null || string.IsNullOrEmpty(l.text)) return;
            float en = l.resolvedStyle.width, boy = l.resolvedStyle.height, kartEn = odsKart.resolvedStyle.width;
            if (float.IsNaN(en) || float.IsNaN(boy) || float.IsNaN(kartEn) || en < 20f || boy < 12f) return;
            var fd = l.resolvedStyle.unityFontDefinition;
            string anahtar = l.text + "|" + en.ToString("F0") + "|" + boy.ToString("F0") + "|" + (fd.font != null ? fd.font.name : "") + (fd.fontAsset != null ? fd.fontAsset.name : "");
            if (anahtar == odsKartSigAnahtar) return;
            var o = SigOlc(l);
            if (o == null) return;
            odsKartSigAnahtar = anahtar;
            float oran = o.satirY / o.f0;
            float sec = 8f;
            for (float f = Mathf.Clamp(kartEn * 0.052f, 10.5f, 15f); f >= 8f; f -= 0.25f)
            {
                int n = SigSatir(o, f, en * 0.98f);
                if (n >= 1 && n * oran * f <= boy) { sec = f; break; }
            }
            l.style.fontSize = sec;
        }

        /// <summary>OdcCanlandir'dan her kare: yanan lambanın yaması lambanın seviyesiyle (aynı kırpışma); acil çıkış tabelasının
        /// ışığı (u385). Yalnız değişince yazar.</summary>
        void OdUstSahneCanli()
        {
            if (!odsAktif || odUstYer == null) return;
            if (odsIsik != null) ScOpak(odsIsik, Mathf.Clamp01(OdSayfaSeviye(odUstYer.lamba)));
            if (odsCikisVar) OdUstCikisCanli(Time.unscaledTime);
        }

        /// <summary>
        /// Acil çıkış tabelasının o anki ışığı (1 yanık, ~0 sönük). Arada hep yanık; 6–14 sn'de bir (ekran açılınca ilki 3–7 sn
        /// sonra) arızalı tabela gibi kısa bir kırpışma dizisi: 2–4 hızlı sönme-yanma, toplam 0,3–0,8 sn; ara yanmalar tam
        /// parlak değil. Fare üstündeyken kırpışmaz (süren dizi kesilir, sıradaki en az 2 sn ertelenir). Sönük katman
        /// (ust_sonuk.png) üretilmemişse hiç kırpışmaz.
        /// </summary>
        float OdUstCikisSeviye(float simdi)
        {
            if (odsSonuk == null) return 1f;
            if (odsKirpSonraki <= 0f) odsKirpSonraki = simdi + 3f + (float)odRastgele.NextDouble() * 4f;
            if (odsGeriUstunde)
            {
                odsKirpBas = -1f;
                if (odsKirpSonraki < simdi + 2f) odsKirpSonraki = simdi + 2f + (float)odRastgele.NextDouble() * 4f;
                return 1f;
            }
            if (odsKirpBas < 0f)
            {
                if (simdi < odsKirpSonraki) return 1f;
                odsKirpBas = simdi;
                odsKirpSayi = 2 + odRastgele.Next(3);                                  // 2–4 sönme
                odsKirpSure = Mathf.Clamp(0.13f * odsKirpSayi + (float)odRastgele.NextDouble() * 0.28f, 0.30f, 0.80f);
                odsKirpTohum = (float)odRastgele.NextDouble() * 10f;
            }
            float t = (simdi - odsKirpBas) / Mathf.Max(0.05f, odsKirpSure);
            if (t >= 1f)
            {
                odsKirpBas = -1f;
                odsKirpSonraki = simdi + 6f + (float)odRastgele.NextDouble() * 8f;      // 6–14 sn
                return 1f;
            }
            float a = t * odsKirpSayi;
            int i = Mathf.Min(odsKirpSayi - 1, (int)a);
            float f = a - i;
            float kapali = 0.34f + 0.30f * Mathf.Abs(Mathf.Sin((i + 1) * 12.9898f + odsKirpTohum));   // her sönmenin süresi farklı
            if (f < kapali) return 0.04f;
            return i < odsKirpSayi - 1 ? 0.80f : 1f;
        }

        /// <summary>Tabelanın ışığını katmanlara yazar: sönük fark katmanı (alt tuval), yanık yüzün kopyası ve hale (üst tuval:
        /// karanlıkta da görünür; hale oda karanlıkken daha belirgin), yazının parlaklığı ve ışıltısı (USS: .ods-cikis.sonuk).</summary>
        void OdUstCikisCanli(float simdi)
        {
            float s = OdUstCikisSeviye(simdi);
            float k = Mathf.Clamp01(odcKaranlikYazilan);
            float anahtar = s + k * 10f;
            if (Mathf.Abs(anahtar - odsCikisYazilan) < 0.004f) return;
            odsCikisYazilan = anahtar;
            ScOpak(odsSonuk, 1f - s);
            ScOpak(odsCikis, s);
            ScOpak(odsHale, s * (OdToon.Acik ? 0.09f : 0.13f) * (0.45f + 0.55f * k));
            ScOpak(odsHaleGenis, s * (OdToon.Acik ? 0.04f : 0.06f) * (0.35f + 0.65f * k));
            if (odsGeriKutu != null)
            {
                odsGeriKutu.style.opacity = Mathf.Lerp(0.55f, 1f, s);
                U.Sinif(odsGeriKutu, "sonuk", s < 0.5f);
            }
        }
    }
}
