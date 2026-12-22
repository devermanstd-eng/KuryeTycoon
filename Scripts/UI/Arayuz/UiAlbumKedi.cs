using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// kedi.png atlasının düzeni (Tools/Blender/odul_duvari.py > render_kedi, kedi_canli; model Tools/Blender/odul_kedi.py;
    /// canli.json > kedi). Kareler sırayla: 'kuyruk' (kedi dışarı bakar, kabarık kuyruğu sallanır), 'pati' (çömelmiş, ön patisini
    /// uzatır / kaldırır / vurur / bastırır), 'bakis' (başı kameraya dönük / göz kırpar / kulak oynatır / ileri bakar), 'zipla'
    /// (hazırlanır / fırlar / havada / iner / konar), 'donus' (olduğu yerde döner); 'sutun' × 'satir' kare. en: karenin sahnedeki
    /// eni (m), oran: boy / en. taban: karede zemin çizgisi (üstten kesir), orta: gövdenin yatay yeri (soldan kesir; kedi sağa
    /// bakar, kuyruk karelerinde sola). zemin: kedinin sahnede bastığı çizgi (0–1, üstten), m: o derinlikteki ölçek.
    /// goz*: "bakis" karesinde iki gözün karedeki yeri (karanlıkta arayüz buraya parıltı koyar).
    /// </summary>
    [Serializable]
    public class OdcKediYer
    {
        public int kuyruk, pati, bakis, zipla, donus, sutun, satir;
        public float en, oran, taban, orta, zemin, m, gozX0, gozY0, gozX1, gozY1;
        public bool Gecerli => kuyruk > 0 && sutun > 0 && satir > 0 && en > 0.01f && oran > 0.01f && m > 0f && zemin > 0f;
        public bool GozVar => gozX1 > 0f && gozY1 > 0f;
        public int PatiBas => kuyruk;
        public int BakisBas => kuyruk + pati;
        public int ZiplaBas => kuyruk + pati + bakis;
        public int DonusBas => kuyruk + pati + bakis + zipla;
    }

    /// <summary>
    /// GERÇEK KEDİ (kedi.png varsa): uzun tüylü, kabarık sarman yavru; Blender'da gerçek model olarak kurulup pozlarına göre
    /// karelere çizilir (fare gibi). Fare gittikten sonra farenin girdiği kenardan şu sahnelerden biri oynar (aynısı üst üste
    /// gelmez; OdcKediKareliYaz):
    ///  • Kuyruk: kedi vazgeçmiş, dışarı dönmüş; sağrısı ve dik, kabarık kuyruğu kenardan içeri girer, sallanır, çıkar.
    ///  • Pati + kuyruk: çömelmiş kedinin burnu ve ön patisi kenardan uzanır; iki kez yoklar, çekilir; sonra kuyruk.
    ///  • Bakış + kuyruk: başı ve göğsü kenardan içeri süzülür; kameraya bakar, göz kırpar, kulağını oynatır; çekilir; kuyruk.
    ///  • Zıplama: kenarda büzülür, içeri sıçrar (havada ön patileri açık), konar, etrafına bakar, dönüp geri sıçrar.
    ///  • Işık kapalıyken: baş içeri süzülür (karanlıkta belli belirsiz), gözleri parlar ve kırpar; sonra kuyruk.
    /// kedi.png ya da canli.json > kedi yoksa aşağıdaki ESKİ vektör çizim (kuyruk / pati) kullanılır.
    ///
    /// Ödül duvarının gizli sürprizi: fareyi kovalayan kedi (UiAlbumCanli.cs'in parçası; "Odc"). Kedinin kendisi HİÇ görünmez;
    /// çok seyrek (fare geçişlerinin ~1/12'sinde, rastgele) fare koşup gittikten kısa süre sonra, farenin GİRDİĞİ kenardan
    /// (kedi onun peşinden geliyordu, ekranın hemen dışında durdu) yalnız bir parçası görünür:
    ///  • Kuyruk (her seferinde): kenardan içeri uzanır, ucu soru işareti gibi kıvrılır, iki kez seğirir, geri çekilir (~3,3 sn).
    ///    Kedi vazgeçip dönerken kuyruğu sahneye girmiş gibi.
    ///  • Pati (ışık açıkken, üç seferde bir; kuyruktan önce): zemin hizasında içeri uzanır, fareye yetişmek ister gibi iki kez
    ///    yoklar, geri çekilir.
    ///  • Işık kapalıyken pati yok: önce kenarın dibinde, alçakta bir çift göz parlar (yalnız yansıma: yeşil-sarı iki küçük
    ///    disk; bir kez kırpar, farenin gittiği yöne bakar, söner), sonra kuyruk karanlıkta belli belirsiz geçer.
    /// Render yok: tekir kuyruk (koyu halkalar, koyu uç, üstünde ışığın vurduğu açık şerit, zeminde soluk gölge) ve pati her
    /// karede vektör olarak çizilir (OdcKediCizim; Painter2D). Kedi fareden önde, açık zeminde durur (kolilerin ve rafın
    /// önünde): duvar dibindeki fareden biraz iri ölçekte (OdcKediOlcek) ve her şeyin üstünde çizilir. Kuyruk ve pati alt
    /// tuvalde (karartmanın altında: ışık kapanınca sahneyle birlikte kararır, lambaların parlaklığına göre de boyanır);
    /// gözler üst tuvalde (karartmanın üstünde) ve yalnız karanlıkta. "Kenar" sahnenin ekranda GÖRÜNEN kenarıdır (sahne
    /// ekrandan genişse ekranın kenarı, darsa sahnenin kenarı).
    /// Saydamlıkla belirmez / kaybolmaz: kenarın dışından kayarak girer ve çıkar. Ses yok. Grafik kalitesi Düşük'ken yok.
    /// Deneme (yalnız Unity editöründe): ışık anahtarına Alt tuşuyla tıklanınca fare hemen geçer ve kedi kesin gelir.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Kedi kaç fare geçişinde bir gelir (ortalama) ve ışık açıkken kaç gelişte bir patisini de uzatır.</summary>
        const int OdcKediSans = 12, OdcKediPatiSans = 3;
        /// <summary>
        /// Kedinin durduğu derinlikteki ölçek (duvar dibindeki farenin ölçeğinin katı) ve zemine bastığı çizgi (sahnede 0–1,
        /// üstten): süpürgelik 0,824'te; kedi ondan önde, açık zeminde.
        /// </summary>
        const float OdcKediOlcek = 1.3f, OdcKediZemin = 0.905f;
        /// <summary>Süreler (sn): pati, gözler, kuyruğun uzaması / kıvrık kalması / geri çekilmesi.</summary>
        const float OdcKediPatiSure = 1.5f, OdcKediGozSure = 1.9f, OdcKediUza = 0.7f, OdcKediKal = 1.8f, OdcKediCekil = 0.8f;

        /// <summary>Kareli (gerçek) kedinin sahneleri.</summary>
        const int OdcKediSKuyruk = 0, OdcKediSPati = 1, OdcKediSBakis = 2, OdcKediSZipla = 3, OdcKediSGoz = 4;
        /// <summary>Kareli kedide süreler (sn) ve kenarın tamamen dışında dururkenki uzaklık (m; gövdenin yeri kenara göre).</summary>
        const float OdcKediKPati = 1.6f, OdcKediKBakis = 2.5f, OdcKediKZipla = 2.6f, OdcKediKAra = 0.3f, OdcKediDisari = -0.42f;

        VisualElement odcKediKare, odcKediResim;
        int odcKediSenaryo, odcKediSonSenaryo = -1, odcKediYazilanKare = -1;
        float odcKediKareG, odcKediKareY, odcKediYazilanYon, odcKediYazilanTon = -1f;

        OdcKediCizim odcKedi;
        OdcKediGozCizim odcKediGoz;
        bool odcKediAktif, odcKediSirada, odcKediZorla, odcKediPati, odcKediGozlu;
        float odcKediBas = -99f, odcKediKenar = -1f, odcKediBoy = 1f;
        float odcOx, odcOy;

        /// <summary>OdcSifirla'dan: öğeler perdeyle birlikte gitti.</summary>
        void OdcKediSifirla()
        {
            odcKedi = null;
            odcKediGoz = null;
            odcKediKare = odcKediResim = null;
            odcKediYazilanKare = -1;
            odcKediYazilanYon = 0f;
            odcKediYazilanTon = -1f;
            odcKediAktif = odcKediSirada = false;
        }

        /// <summary>
        /// OdcKur'dan (fare kurulduktan sonra; yalnız gerçek fare varsa ve kalite Düşük değilse): kuyruk / pati alt tuvalin en
        /// üstünde (farenin ve önündeki eşyaların üstünde), gözler üst tuvalde. İkisi de sahnenin içine kırpılır.
        /// </summary>
        void OdcKediKur()
        {
            OdcKediSifirla();
            if (odcAlt == null || odcUst == null || odcFareKare == null) return;
            var kirp = U.Gecirgen(odcAlt, "odc-kedi-kirp");
            // gerçek kedi: atlas ve düzeni varsa kare oynatıcı (kırpan kutu + içinde bütün atlas; fareninkiyle aynı sınıflar)
            var k = odcYer != null ? odcYer.kedi : null;
            var doku = k != null && k.Gecerli ? OdulDuvariYerlesim.Doku("kedi") : null;
            if (doku != null)
            {
                odcKediKare = U.Gecirgen(kirp, "odc-fare-kare");
                odcKediResim = U.Gecirgen(odcKediKare, "odc-fare-resim");
                OdResim(odcKediResim, doku);
            }
            odcKedi = new OdcKediCizim();
            kirp.Add(odcKedi);
            var gozKirp = U.Gecirgen(odcUst, "odc-kedi-kirp");
            odcKediGoz = new OdcKediGozCizim();
            gozKirp.Add(odcKediGoz);
        }

        /// <summary>Fare yeni bir geçişe başladı (UiAlbumFare.cs): bu geçişin ardından kedi gelecek mi (zar burada atılır).</summary>
        void OdcKediZarAt()
        {
            odcKediSirada = odcKedi != null && !odcKediAktif && (odcKediZorla || odRastgele.Next(OdcKediSans) == 0);
            odcKediZorla = false;
        }

        /// <summary>
        /// Fare geçişini bitirdi (UiAlbumFare.cs; fareYon: +1 sağa koştu): zar tuttuysa kedi 0,5–1 sn sonra farenin girdiği
        /// kenarda belirir. Ne göstereceği o anki ışığa göre: karanlıkta gözler + kuyruk; aydınlıkta kuyruk, arada pati de.
        /// </summary>
        void OdcKediFareGecti(float simdi, float fareYon)
        {
            if (!odcKediSirada || odcKedi == null) return;
            odcKediSirada = false;
            odcKediKenar = fareYon > 0f ? -1f : 1f;
            odcKediGozlu = odcIsikKapali;
            odcKediPati = !odcKediGozlu && odRastgele.Next(OdcKediPatiSans) == 0;
            odcKediBoy = 0.78f + 0.22f * (float)odRastgele.NextDouble();   // kuyruğun ne kadarı içeri girer
            if (odcKediKare != null)
            {
                // gerçek kedi: sahne seçimi (aynısı üst üste gelmez). Karanlıkta çoğunlukla gözler; arada yalnız kuyruk.
                int sec;
                if (odcKediGozlu) sec = odcKediSonSenaryo == OdcKediSGoz || odRastgele.Next(4) == 0 ? OdcKediSKuyruk : OdcKediSGoz;
                else
                {
                    do sec = odRastgele.Next(4);   // kuyruk, pati, bakış, zıplama
                    while (sec == odcKediSonSenaryo);
                }
                odcKediSenaryo = odcKediSonSenaryo = sec;
                odcKediBoy = 1.6f + 1.2f * (float)odRastgele.NextDouble();   // kuyruğun içeride sallandığı süre (sn)
            }
            odcKediBas = simdi + 0.5f + 0.5f * (float)odRastgele.NextDouble();
            odcKediAktif = true;
        }

        /// <summary>Kedi bitti (ya da ekran yeniden kuruldu): çizimler gizlenir.</summary>
        void OdcKediBitir()
        {
            odcKediAktif = false;
            if (odcKediKare != null) AmcGizle(odcKediKare);
            if (odcKedi != null) AmcGizle(odcKedi);
            if (odcKediGoz != null) AmcGizle(odcKediGoz);
        }

        /// <summary>Yalnız Unity editöründe (anahtara Alt + tık): fare hemen geçer, ardından kedi kesin gelir.</summary>
        void OdcKediDene()
        {
            odcKediZorla = true;
            if (!odcFareAktif) odcFareSonraki = Time.unscaledTime;
        }

        static float OdcYumusak(float u)
        {
            u = Mathf.Clamp01(u);
            return u * u * (3f - 2f * u);
        }

        /// <summary>OdcCanlandir'dan, kedi sahnedeyken her kare: zaman çizelgesi; duruşu çizimlere yazar. Bitince gizler.</summary>
        void OdcKediYaz(float simdi, float karanlik)
        {
            if (odcKedi == null || odcYer == null || odcYer.fareSol == null || odcDg < 2f || odPerde == null) { OdcKediBitir(); return; }
            if (odcKediKare != null) { OdcKediKareliYaz(simdi, karanlik); return; }   // gerçek kedi (kedi.png)
            float t = simdi - odcKediBas;
            if (t < 0f) return;   // fare gitti; kedi henüz gelmedi
            float onSure = odcKediPati ? OdcKediPatiSure : odcKediGozlu ? OdcKediGozSure : 0f;
            float kuyrukBas = Mathf.Max(0f, onSure - 0.25f);
            float kuyrukSure = OdcKediUza + OdcKediKal + OdcKediCekil;
            if (t >= kuyrukBas + kuyrukSure) { OdcKediBitir(); return; }

            // sahnenin ekranda görünen kenarı ve alt sınırı (tuval pikseli)
            float ekranG = odPerde.layout.width, ekranY = odPerde.layout.height;
            if (float.IsNaN(ekranG) || ekranG < 10f) ekranG = odcOx + odcDg;
            if (float.IsNaN(ekranY) || ekranY < 10f) ekranY = odcOy + odcDy;
            float kenarX = odcKediKenar < 0f ? Mathf.Max(0f, -odcOx) : Mathf.Min(odcDg, ekranG - odcOx);
            float pm = Mathf.Max(1f, odcYer.fareSol.m * odcDg * OdcKediOlcek);
            float zemin = Mathf.Min(OdcKediZemin * odcDy, Mathf.Min(odcDy, ekranY - odcOy) - 0.02f * pm);
            float yon = -odcKediKenar;   // içeri doğru: sol kenarda +1 (sağa), sağ kenarda −1

            // ortamın aydınlığı: en parlak sayfa lambası (karartma katmanı ayrıca üstüne biner)
            float isik = 0f;
            foreach (var i in odIsiklar) isik = Mathf.Max(isik, i.seviye);

            var c = odcKedi;
            c.kenar = new Vector2(kenarX, zemin);
            c.yon = yon;
            c.pm = pm;
            c.isik = Mathf.Clamp01(isik);

            // pati: uzanır (0,28 sn), iki kez yoklar, geri çekilir (0,24 sn)
            c.pati = 0f;
            c.patiVur = 0f;
            if (odcKediPati && t < OdcKediPatiSure)
            {
                float cik = OdcKediPatiSure - 0.24f;
                c.pati = t < 0.28f ? 1f - Mathf.Pow(1f - t / 0.28f, 3f) : t < cik ? 1f : 1f - OdcYumusak((t - cik) / 0.24f);
                // yoklama: 0,40 ve 0,82 sn'de başlayan iki kısa vuruş (0,26 sn; pati kalkar, ileri uzanır, iner)
                float v1 = (t - 0.40f) / 0.26f, v2 = (t - 0.82f) / 0.26f;
                if (v1 > 0f && v1 < 1f) c.patiVur = Mathf.Sin(v1 * Mathf.PI);
                else if (v2 > 0f && v2 < 1f) c.patiVur = 0.8f * Mathf.Sin(v2 * Mathf.PI);
            }

            // kuyruk: kenarın dışından kayarak girer, kıvrılır, iki kez seğirir, geri çekilir
            float tk = t - kuyrukBas;
            if (tk < 0f) c.uzama = 0f;
            else if (tk < OdcKediUza) c.uzama = odcKediBoy * (1f - Mathf.Pow(1f - tk / OdcKediUza, 3f));
            else if (tk < OdcKediUza + OdcKediKal) c.uzama = odcKediBoy;
            else
            {
                float u = Mathf.Clamp01((tk - OdcKediUza - OdcKediKal) / OdcKediCekil);
                c.uzama = odcKediBoy * (1f - u * u * u);
            }
            c.zaman = Mathf.Max(0f, tk);
            // uç kıvrılır (uzadıktan az sonra), çekilirken yeniden açılır
            c.kivrim = Mathf.Lerp(0.5f, 2.3f, OdcYumusak((tk - 0.30f) / 0.9f)) * Mathf.Lerp(1f, 0.45f, OdcYumusak((tk - OdcKediUza - OdcKediKal + 0.15f) / OdcKediCekil));
            float s1 = (tk - 1.35f) / 0.16f, s2 = (tk - 1.90f) / 0.14f;
            c.seg = Mathf.Exp(-s1 * s1) + 0.7f * Mathf.Exp(-s2 * s2);
            ScOpak(c, 1f);
            c.MarkDirtyRepaint();

            // gözler: yalnız karanlıkta; belirir (0,3 sn), bir kez kırpar, farenin gittiği yöne kayar, söner (0,25 sn)
            var g = odcKediGoz;
            if (g == null) return;
            float guc = 0f;
            if (odcKediGozlu && t < OdcKediGozSure)
                guc = Mathf.Clamp01(t / 0.3f) * Mathf.Clamp01((OdcKediGozSure - t) / 0.25f) * Mathf.Clamp01((karanlik - 0.35f) / 0.4f);
            if (guc <= 0.004f) { AmcGizle(g); return; }
            g.ozel = false;
            g.kenar = new Vector2(kenarX, zemin);
            g.yon = yon;
            g.pm = pm;
            g.guc = guc;
            float kirp = Mathf.Abs(t - 0.95f) / 0.075f;                   // 0,95 sn'de göz kapağı iner, kalkar (~0,15 sn)
            g.acik = kirp < 1f ? Mathf.Lerp(0.08f, 1f, kirp * kirp) : 1f;
            g.bakis = OdcYumusak((t - 0.45f) / 0.5f);
            ScOpak(g, 1f);
            g.MarkDirtyRepaint();
        }

        /// <summary>OdcOlcekle'den: kedi karesinin ekrandaki boyu (karenin eni metre × kedinin derinliğindeki ölçek; çift sayı).</summary>
        void OdcKediYerles(float dg)
        {
            if (odcKediKare == null || odcYer == null || odcYer.kedi == null) return;
            var k = odcYer.kedi;
            float pm = k.m * dg;
            odcKediKareG = Mathf.Max(48f, 2f * Mathf.Round(k.en * pm * 0.5f));
            odcKediKareY = Mathf.Round(odcKediKareG * k.oran);
            odcKediKare.style.width = odcKediKareG;
            odcKediKare.style.height = odcKediKareY;
            odcKediResim.style.width = odcKediKareG * k.sutun;
            odcKediResim.style.height = odcKediKareY * k.satir;
            odcKediYazilanKare = -1;
        }

        /// <summary>
        /// Atlasın k. karesini gösterir (yalnız değişince yazar). yon &lt; 0: atlasın bütünü yatayda aynalanır (kırpan kutu değil);
        /// aynalanmış atlasta c. sütun sağdan c. sırada durur (UiAlbumFare.cs > OdcFareKareYaz ile aynı yöntem).
        /// </summary>
        void OdcKediKareYaz(int kare, float yon)
        {
            if (kare == odcKediYazilanKare && yon == odcKediYazilanYon) return;
            var k = odcYer.kedi;
            if (yon != odcKediYazilanYon) odcKediResim.style.scale = new Scale(new Vector3(yon < 0f ? -1f : 1f, 1f, 1f));
            odcKediYazilanKare = kare;
            odcKediYazilanYon = yon;
            int sutun = kare % k.sutun;
            if (yon < 0f) sutun = k.sutun - 1 - sutun;
            odcKediResim.style.left = -sutun * odcKediKareG;
            odcKediResim.style.top = -(kare / k.sutun) * odcKediKareY;
        }

        /// <summary>Kuyruk sahnesi (kedi dışarı bakar): kare ve gövdenin kenara göre yeri (m; + içeri). Bitince false.</summary>
        bool OdcKediKuyrukAn(float t, OdcKediYer k, out int kare, out float d)
        {
            float kal = odcKediBoy;
            const float Iceride = -0.09f;
            if (t < 0f) { kare = 0; d = OdcKediDisari; return true; }   // önceki sahneyle arasındaki boşluk: kedi dışarıda dönüyor
            kare = (int)(t * 7f) % k.kuyruk;
            if (t < OdcKediUza) d = Mathf.Lerp(OdcKediDisari, Iceride, 1f - Mathf.Pow(1f - t / OdcKediUza, 3f));
            else if (t < OdcKediUza + kal) d = Iceride;
            else
            {
                float u = Mathf.Clamp01((t - OdcKediUza - kal) / OdcKediCekil);
                d = Mathf.Lerp(Iceride, OdcKediDisari, u * u);
            }
            return t < OdcKediUza + kal + OdcKediCekil;
        }

        /// <summary>
        /// OdcKediYaz'dan (gerçek kedi), kedi sahnedeyken her kare: seçilen sahnenin zaman çizelgesi; kareyi, yeri, aynalamayı ve
        /// (karanlıkta) gözlerin parıltısını yazar. Kedi kenarın dışından kayarak girer / çıkar (saydamlık yok); kırpan kutu
        /// sahnenin dışını gizler. Lambaların parlaklığına göre hafifçe boyanır (kareler lambalar yanarken çizildi).
        /// </summary>
        void OdcKediKareliYaz(float simdi, float karanlik)
        {
            var k = odcYer.kedi;
            float t = simdi - odcKediBas;
            if (t < 0f) return;   // fare gitti; kedi henüz gelmedi
            if (odcKediKareG < 1f) OdcKediYerles(odcDg);

            int kare = 0;
            float d = OdcKediDisari;       // gövdenin kenara göre yeri (m; + içeri)
            bool ayna = false, suruyor = true, gozSahnesi = false;
            float titre = 0f;
            switch (odcKediSenaryo)
            {
                case OdcKediSPati:
                    if (t < OdcKediKPati)
                    {
                        const float PatiIceride = -0.13f;
                        float cik = OdcKediKPati - 0.24f;   // (blok içinde: öteki sahnelerin 'cik'iyle çakışmaz)
                        d = t < 0.30f ? Mathf.Lerp(OdcKediDisari, PatiIceride, 1f - Mathf.Pow(1f - t / 0.30f, 3f))
                            : t < cik ? PatiIceride : Mathf.Lerp(PatiIceride, OdcKediDisari, OdcYumusak((t - cik) / 0.24f));
                        // uzanır; iki kez kaldırır – vurur – bastırır
                        int p = t < 0.42f ? 0 : t < 0.56f ? 1 : t < 0.70f ? 2 : t < 0.86f ? 3 : t < 1.00f ? 1 : t < 1.14f ? 2 : 3;
                        kare = k.PatiBas + Mathf.Min(k.pati - 1, p);
                    }
                    else suruyor = OdcKediKuyrukAn(t - OdcKediKPati - OdcKediKAra, k, out kare, out d);
                    break;
                case OdcKediSBakis:
                case OdcKediSGoz:
                    if (t < OdcKediKBakis)
                    {
                        const float BakisIceride = -0.02f;
                        float bakisCik = OdcKediKBakis - 0.30f;
                        d = t < 0.55f ? Mathf.Lerp(OdcKediDisari, BakisIceride, OdcYumusak(t / 0.55f))
                            : t < bakisCik ? BakisIceride : Mathf.Lerp(BakisIceride, OdcKediDisari, OdcYumusak((t - bakisCik) / 0.30f));
                        int b = 0;
                        if (odcKediSenaryo == OdcKediSBakis)
                            b = t < 0.75f ? 3 : t >= 1.25f && t < 1.37f ? 1 : t >= 1.60f && t < 2.00f ? 2 : 0;   // süzülür, bakar, kırpar, kulak
                        kare = k.BakisBas + Mathf.Min(k.bakis - 1, b);
                        gozSahnesi = odcKediSenaryo == OdcKediSGoz;
                    }
                    else suruyor = OdcKediKuyrukAn(t - OdcKediKBakis - OdcKediKAra, k, out kare, out d);
                    break;
                case OdcKediSZipla:
                    {
                        // kenarda büzülür – fırlar – havada – iner – konar – döner – (aynalı) büzülür – fırlar – havada – iner – çıkar
                        const float Kon = 0.58f;
                        int z;
                        if (t < 0.45f) { z = 0; d = Mathf.Lerp(OdcKediDisari, -0.12f, OdcYumusak(t / 0.30f)); titre = t > 0.26f ? Mathf.Sin(t * 42f) : 0f; }
                        else if (t < 0.55f) { z = 1; d = Mathf.Lerp(-0.12f, 0.02f, (t - 0.45f) / 0.10f); }
                        else if (t < 0.85f) { z = 2; d = Mathf.Lerp(0.02f, 0.40f, (t - 0.55f) / 0.30f); }
                        else if (t < 0.97f) { z = 3; d = Mathf.Lerp(0.40f, 0.54f, (t - 0.85f) / 0.12f); }
                        else if (t < 1.50f) { z = 4; d = Mathf.Lerp(0.54f, Kon, Mathf.Clamp01((t - 0.97f) / 0.08f)); }
                        else if (t < 1.62f) { z = -1; d = Kon; }
                        else
                        {
                            ayna = true;
                            if (t < 1.85f) { z = 0; d = Kon; titre = t > 1.70f ? Mathf.Sin(t * 42f) : 0f; }
                            else if (t < 1.95f) { z = 1; d = Mathf.Lerp(Kon, 0.46f, (t - 1.85f) / 0.10f); }
                            else if (t < 2.25f) { z = 2; d = Mathf.Lerp(0.46f, 0.08f, (t - 1.95f) / 0.30f); }
                            else if (t < 2.37f) { z = 3; d = Mathf.Lerp(0.08f, -0.08f, (t - 2.25f) / 0.12f); }
                            else { z = 4; d = Mathf.Lerp(-0.08f, OdcKediDisari - 0.1f, (t - 2.37f) / (OdcKediKZipla - 2.37f)); }
                        }
                        kare = z < 0 ? k.DonusBas : k.ZiplaBas + Mathf.Min(k.zipla - 1, z);
                        if (z < 0 && k.donus <= 0) kare = k.ZiplaBas + Mathf.Min(k.zipla - 1, 4);
                        suruyor = t < OdcKediKZipla;
                    }
                    break;
                default:
                    suruyor = OdcKediKuyrukAn(t, k, out kare, out d);
                    break;
            }
            if (!suruyor) { OdcKediBitir(); return; }

            // sahnenin ekranda görünen kenarı ve alt sınırı (tuval pikseli)
            float ekranG = odPerde.layout.width, ekranY = odPerde.layout.height;
            if (float.IsNaN(ekranG) || ekranG < 10f) ekranG = odcOx + odcDg;
            if (float.IsNaN(ekranY) || ekranY < 10f) ekranY = odcOy + odcDy;
            float kenarX = odcKediKenar < 0f ? Mathf.Max(0f, -odcOx) : Mathf.Min(odcDg, ekranG - odcOx);
            float pm = Mathf.Max(1f, k.m * odcDg);
            float zemin = Mathf.Min(k.zemin * odcDy, Mathf.Min(odcDy, ekranY - odcOy) - 0.02f * pm);
            float yon = -odcKediKenar;                       // içeri doğru: sol kenarda +1 (sağa), sağ kenarda −1
            float bakar = ayna ? -yon : yon;                 // karenin baktığı yön (atlas sağa bakar)
            bool gorunur = d > OdcKediDisari + 0.001f;
            if (gorunur)
            {
                OdcKediKareYaz(kare, bakar);
                float govde = bakar > 0f ? k.orta : 1f - k.orta;
                float x = kenarX + yon * d * pm + titre * 0.004f * pm;
                odcKediKare.style.translate = new Translate(Mathf.Round(x - govde * odcKediKareG), Mathf.Round(zemin - k.taban * odcKediKareY));
                // lambaların parlaklığı: sönükken biraz koyu (karartma katmanı ayrıca biner)
                float isik = 0f;
                foreach (var i in odIsiklar) isik = Mathf.Max(isik, i.seviye);
                float ton = Mathf.Round(Mathf.Lerp(0.66f, 1f, Mathf.Clamp01(isik)) * 50f) / 50f;
                if (ton != odcKediYazilanTon)
                {
                    odcKediYazilanTon = ton;
                    odcKediResim.style.unityBackgroundImageTintColor = OdToon.Boya(Color.white, ton);
                }
                ScOpak(odcKediKare, 1f);
            }
            else AmcGizle(odcKediKare);

            // gözler: yalnız karanlık sahnesinde, baş içerideyken; belirir, bir kez kırpar, söner (gözün yeri kareden)
            var g = odcKediGoz;
            if (g == null) return;
            float guc = 0f;
            if (gozSahnesi && k.GozVar && gorunur)
                guc = Mathf.Clamp01((t - 0.45f) / 0.3f) * Mathf.Clamp01((OdcKediKBakis - 0.32f - t) / 0.25f) * Mathf.Clamp01((karanlik - 0.35f) / 0.4f);
            if (guc <= 0.004f) { AmcGizle(g); return; }
            float sol = kenarX + yon * d * pm - (bakar > 0f ? k.orta : 1f - k.orta) * odcKediKareG;
            float ust = zemin - k.taban * odcKediKareY;
            g.ozel = true;
            g.g0 = new Vector2(sol + (bakar > 0f ? k.gozX0 : 1f - k.gozX0) * odcKediKareG, ust + k.gozY0 * odcKediKareY);
            g.g1 = new Vector2(sol + (bakar > 0f ? k.gozX1 : 1f - k.gozX1) * odcKediKareG, ust + k.gozY1 * odcKediKareY);
            g.yon = yon;
            g.pm = pm;
            g.guc = guc;
            float kirp = Mathf.Abs(t - 1.30f) / 0.075f;                   // 1,30 sn'de göz kapağı iner, kalkar (~0,15 sn)
            g.acik = kirp < 1f ? Mathf.Lerp(0.08f, 1f, kirp * kirp) : 1f;
            g.bakis = OdcYumusak((t - 0.9f) / 0.5f);
            ScOpak(g, 1f);
            g.MarkDirtyRepaint();
        }

        /// <summary>
        /// Kedinin kuyruğu ve patisi (Painter2D). Durumu GameUI yazar (OdcKediYaz), sonra MarkDirtyRepaint. Öğe alt tuvali
        /// kaplar; 'kenar': sahnenin görünen kenarında kedinin zemine bastığı nokta (tuval pikseli), 'yon': içeri doğru (+1 sağa).
        /// Ölçüler metre (pm: 1 m kaç piksel). Kuyruk kökten uca 24 parçalı bir zincir: her parçanın yönü köke göre biraz daha
        /// döner (uçta kıvrım, boyunca yavaş dalga, seğirme); kenarın dışından kaydırılarak içeri sokulur ('uzama': boyun ne
        /// kadarı içeride). Saydam olmayan kısımlar yuvarlak uçlu, üst üste binen parçalarla çizilir (sivrilen düzgün gövde);
        /// yarı saydam olanlar (gölge, ışık şeridi) tek yol olarak (üst üste binip koyulaşmasın).
        /// </summary>
        class OdcKediCizim : VisualElement
        {
            public Vector2 kenar;
            public float yon = 1f, pm = 300f, uzama, kivrim, seg, zaman, isik = 1f, pati, patiVur;

            /// <summary>Kuyruğun boyu, kökteki ve uçtaki yarıçapı, kökün zeminden yüksekliği (m).</summary>
            const float Boy = 0.30f, KokR = 0.0165f, UcR = 0.0105f, KokYukseklik = 0.235f;
            const int N = 24;
            static readonly Vector2[] nokta = new Vector2[N + 1];

            // tekir: gri-kahve tüy, koyu halkalar ve koyu uç, üstte ışığın vurduğu açık şerit; pati açık renk "çoraplı"
            static readonly Color Tuy = new Color(0.47f, 0.41f, 0.34f), Halka = new Color(0.19f, 0.16f, 0.135f), Acik = new Color(0.80f, 0.74f, 0.64f);
            static readonly Color PatiRenk = new Color(0.80f, 0.77f, 0.72f), PatiGolge = new Color(0.50f, 0.46f, 0.42f);

            public OdcKediCizim()
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("odc-kedi");
                generateVisualContent += Ciz;
            }

            // toon denemesinde düz, kademeli renk ve lacivert gölge (UiAlbumToon.cs > OdToon; kapalıyken c × carpan aynen)
            static Color Boya(Color c, float carpan) => OdToon.Boya(c, carpan);

            static void Elips(Painter2D p, Vector2 m, float rx, float ry, Color renk)
            {
                const int K = 18;
                p.fillColor = renk;
                p.BeginPath();
                for (int i = 0; i < K; i++)
                {
                    float q = i * (2f * Mathf.PI / K);
                    Vector2 v = m + new Vector2(rx * Mathf.Cos(q), ry * Mathf.Sin(q));
                    if (i == 0) p.MoveTo(v); else p.LineTo(v);
                }
                p.ClosePath();
                p.Fill();
            }

            static void Cizgi(Painter2D p, Vector2 a, Vector2 b, float kalinlik, Color renk)
            {
                p.strokeColor = renk;
                p.lineWidth = kalinlik;
                p.BeginPath();
                p.MoveTo(a);
                p.LineTo(b);
                p.Stroke();
            }

            static float Yaricap(float s) => Mathf.Lerp(KokR, UcR, Mathf.Pow(s, 0.8f));

            void Ciz(MeshGenerationContext mgc)
            {
                var r = contentRect;
                if (!(r.width > 4f) || !(r.height > 4f) || pm < 1f) return;
                var p = mgc.painter2D;
                p.lineJoin = LineJoin.Round;
                // sahnenin loşluğuna uyan boya: lambalar yanarken ~0,8, sönükken ~0,5 (karartma katmanı ayrıca biner)
                float ortam = Mathf.Lerp(0.50f, 0.80f, isik);
                if (pati > 0.003f) PatiCiz(p, ortam);
                if (uzama > 0.003f) KuyrukCiz(p, ortam);
            }

            void KuyrukCiz(Painter2D p, float ortam)
            {
                float L = Boy * pm, adim = L / N;
                // kökün yönü: içeri ve hafif yukarı (~18°), yavaşça salınır. Açı artınca parça yukarı / geriye kıvrılır.
                float a0 = (18f + 6f * Mathf.Sin(zaman * 1.7f)) * Mathf.Deg2Rad;
                Vector2 d0 = new Vector2(yon * Mathf.Cos(a0), -Mathf.Sin(a0));
                // kök kenarın dışında: boyun (1 − uzama) kadarı dışarıda kalacak biçimde geri çekilmiş
                Vector2 kok = new Vector2(kenar.x, kenar.y - KokYukseklik * pm) - d0 * (L * (1f - uzama));
                nokta[0] = kok;
                float gorunen = Mathf.Clamp01(uzama * 1.25f);   // kuyruk daha yeni girerken kıvrım küçük
                for (int i = 0; i < N; i++)
                {
                    float s = (i + 0.5f) / N;
                    float a = a0
                        + kivrim * gorunen * s * s                                              // uçta soru işareti
                        + 0.22f * s * Mathf.Sin(2f * Mathf.PI * 0.7f * s - 2.4f * zaman)        // boyunca yavaş dalga
                        + 0.55f * seg * s * s * s * Mathf.Sin(2f * Mathf.PI * 4.5f * zaman);    // ucun seğirmesi
                    nokta[i + 1] = nokta[i] + new Vector2(yon * Mathf.Cos(a), -Mathf.Sin(a)) * adim;
                }

                // zemindeki gölge: tavandaki floresanların altında yayvan ve soluk; kuyruğun izdüşümü boyunca tek, basık yol
                if (isik > 0.05f)
                {
                    p.lineCap = LineCap.Round;
                    p.strokeColor = OdToon.Golge(0.13f * isik);
                    p.lineWidth = Mathf.Max(2f, 0.040f * pm);
                    p.BeginPath();
                    bool ilk = true;
                    for (int i = 0; i <= N; i += 3)
                    {
                        // yükseklik farkı zeminde derinliğe döner (çok basık)
                        Vector2 v = new Vector2(nokta[i].x + yon * 0.02f * pm, kenar.y + 0.012f * pm + (nokta[i].y - kok.y) * 0.06f);
                        if (ilk) { p.MoveTo(v); ilk = false; } else p.LineTo(v);
                    }
                    p.Stroke();
                }

                // gövde: yuvarlak uçlu, üst üste binen parçalar (kökten uca incelir); son %15 koyu uç
                p.lineCap = LineCap.Round;
                Color tuy = Boya(Tuy, ortam), halka = Boya(Halka, ortam);
                for (int i = 0; i < N; i++)
                {
                    float s = (i + 0.5f) / N;
                    Cizgi(p, nokta[i], nokta[i + 1], Mathf.Max(1.5f, 2f * Yaricap(s) * pm), s > 0.85f ? halka : tuy);
                }
                // tekir halkaları: gövdenin enine koyu bantlar (düz uçlu kısa parçalar; gövdeden bir tık dar: kenarı taşmaz)
                p.lineCap = LineCap.Butt;
                for (int i = 2; i < N - 4; i += 4)
                {
                    float s = (i + 1f) / N;
                    Vector2 a = Vector2.Lerp(nokta[i], nokta[i + 1], 0.35f), b = Vector2.Lerp(nokta[i + 1], nokta[i + 2], 0.25f);
                    p.strokeColor = halka;
                    p.lineWidth = Mathf.Max(1.2f, 2f * Yaricap(s) * pm * 0.93f);
                    p.BeginPath();
                    p.MoveTo(a);
                    p.LineTo(nokta[i + 1]);
                    p.LineTo(b);
                    p.Stroke();
                }
                // ışığın vurduğu üst kenar: ekranda yukarı bakan yanda ince, açık, yarı saydam şerit (tek yol)
                if (isik > 0.05f)
                {
                    p.lineCap = LineCap.Round;
                    var ac = Boya(Acik, OdToon.Acik ? Mathf.Min(1f, ortam + 0.2f) : ortam);
                    p.strokeColor = new Color(ac.r, ac.g, ac.b, OdToon.Acik ? 0.85f : 0.30f * isik);   // toon: düz, sert ışık şeridi
                    p.lineWidth = Mathf.Max(1f, 0.008f * pm);
                    p.BeginPath();
                    bool ilk = true;
                    for (int i = 0; i <= N - 2; i++)
                    {
                        Vector2 t = nokta[Mathf.Min(N, i + 1)] - nokta[Mathf.Max(0, i - 1)];
                        float m = t.magnitude;
                        if (m < 1e-4f) continue;
                        Vector2 n = new Vector2(-t.y, t.x) / m;
                        if (n.y > 0f) n = -n;                                   // ekranda yukarı bakan normal
                        float guc = Mathf.Clamp01(-n.y * 1.4f);                 // yana bakan yerde şerit gövdenin ortasına çekilir
                        Vector2 v = nokta[i] + n * (Yaricap((float)i / N) * pm * 0.52f * guc);
                        if (ilk) { p.MoveTo(v); ilk = false; } else p.LineTo(v);
                    }
                    p.Stroke();
                }
            }

            void PatiCiz(Painter2D p, float ortam)
            {
                // ön bacak: kenarın dışından zemin hizasında içeri uzanır; ucu pati. Yoklarken pati kalkar, ileri uzanır, iner.
                float uzan = (0.115f * pati + 0.030f * patiVur) * pm;
                float kalk = 0.022f * patiVur * pm;
                float rPati = 0.021f * pm;
                Vector2 uc = new Vector2(kenar.x + yon * (uzan - 0.035f * pm), kenar.y - 0.016f * pm - kalk);
                Vector2 dirsek = new Vector2(kenar.x - yon * 0.07f * pm, kenar.y - 0.060f * pm);
                // zemindeki gölge (pati kalkınca küçülür ve solar)
                if (isik > 0.05f)
                    Elips(p, new Vector2(uc.x + yon * 0.004f * pm, kenar.y + 0.004f * pm), rPati * (1.25f - 0.3f * patiVur), rPati * 0.30f,
                        OdToon.Golge(0.20f * isik * (1f - 0.45f * patiVur)));
                p.lineCap = LineCap.Round;
                Color bacak = Boya(Tuy, ortam), cizgili = Boya(Halka, ortam), ak = Boya(PatiRenk, ortam);
                Cizgi(p, dirsek, uc, 0.034f * pm, bacak);
                // bacakta bir tekir halkası
                p.lineCap = LineCap.Butt;
                Vector2 h0 = Vector2.Lerp(dirsek, uc, 0.52f), h1 = Vector2.Lerp(dirsek, uc, 0.62f);
                Cizgi(p, h0, h1, 0.032f * pm, cizgili);
                p.lineCap = LineCap.Round;
                // pati: bilekten öne doğru yayvan, açık renk; önde üç parmak ayrımı
                Vector2 ileri = (uc - dirsek).normalized;
                Vector2 yanV = new Vector2(-ileri.y, ileri.x);
                Vector2 pm0 = uc + ileri * (0.006f * pm);
                Cizgi(p, uc - ileri * (0.012f * pm), pm0, 2f * rPati, ak);
                for (int k = -1; k <= 1; k += 2)
                {
                    Vector2 a = pm0 + ileri * (rPati * 0.95f) + yanV * (k * rPati * 0.30f);
                    Vector2 b = pm0 + ileri * (rPati * 0.30f) + yanV * (k * rPati * 0.36f);
                    var pg = Boya(PatiGolge, ortam);
                    Cizgi(p, a, b, Mathf.Max(1f, 0.0035f * pm), new Color(pg.r, pg.g, pg.b, 0.75f));
                }
            }
        }

        /// <summary>
        /// Karanlıkta kedinin gözleri (Painter2D; üst tuvalde, karartmanın üstünde). Kedi kenarın hemen dışında çömelmiş, yüzü
        /// içeri dönük: kenarın 3 ve 7,5 cm içinde, zeminden ~17 cm yukarıda iki küçük disk. Göz değil yansıması görünür (göz
        /// dibinin yeşil-sarı parıltısı): soluk hale, disk, ortasında bakışla kayan daha açık çekirdek. 'acik': göz kapağı
        /// (kırpma), 'bakis': 0–1 farenin gittiği yöne (içeri) kayma, 'guc': saydamlık (en çok ~0,8: ölçülü).
        /// </summary>
        class OdcKediGozCizim : VisualElement
        {
            public Vector2 kenar;
            public float yon = 1f, pm = 300f, guc, acik = 1f, bakis;
            /// <summary>Gerçek kedide (kedi.png) gözlerin yeri kareden gelir (tuval pikseli); false: eski vektör kedinin yerleri.</summary>
            public bool ozel;
            public Vector2 g0, g1;

            static readonly Color Disk = new Color(0.62f, 0.90f, 0.40f), Cekirdek = new Color(0.90f, 1f, 0.72f);

            public OdcKediGozCizim()
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("odc-kedi");
                generateVisualContent += Ciz;
            }

            static void Elips(Painter2D p, Vector2 m, float rx, float ry, Color renk)
            {
                const int K = 16;
                p.fillColor = renk;
                p.BeginPath();
                for (int i = 0; i < K; i++)
                {
                    float q = i * (2f * Mathf.PI / K);
                    Vector2 v = m + new Vector2(rx * Mathf.Cos(q), ry * Mathf.Sin(q));
                    if (i == 0) p.MoveTo(v); else p.LineTo(v);
                }
                p.ClosePath();
                p.Fill();
            }

            void Ciz(MeshGenerationContext mgc)
            {
                var r = contentRect;
                if (!(r.width > 4f) || !(r.height > 4f) || pm < 1f || guc <= 0f) return;
                var p = mgc.painter2D;
                float rx = Mathf.Max(2.2f, 0.0105f * pm), ry = Mathf.Max(0.6f, 0.0090f * pm * acik);
                float y = kenar.y - 0.17f * pm;
                for (int k = 0; k < 2; k++)
                {
                    // dıştaki göz (kenara yakın olan) biraz daha yukarıda: baş hafif eğik
                    Vector2 m = ozel ? (k == 0 ? g0 : g1)
                        : new Vector2(kenar.x + yon * (k == 0 ? 0.030f : 0.075f) * pm, y - (k == 0 ? 0.004f : 0f) * pm);
                    if (!OdToon.Acik)   // toon denemesinde yumuşak hale yok: tek sert halka (aşağıda)
                    {
                        Elips(p, m, rx * 2.1f, ry * 2.1f + rx * 0.5f, new Color(Disk.r, Disk.g, Disk.b, 0.07f * guc));
                        Elips(p, m, rx * 1.35f, ry * 1.35f, new Color(Disk.r, Disk.g, Disk.b, 0.16f * guc));
                    }
                    else Elips(p, m, rx * 1.45f, ry * 1.45f + rx * 0.2f, new Color(Disk.r * 0.55f, Disk.g * 0.6f, Disk.b * 0.9f, 0.45f * guc));
                    Elips(p, m, rx, ry, new Color(Disk.r, Disk.g, Disk.b, 0.80f * guc));
                    Vector2 c = m + new Vector2(yon * rx * 0.30f * bakis, -ry * 0.12f);
                    Elips(p, c, rx * 0.48f, ry * 0.52f, new Color(Cekirdek.r, Cekirdek.g, Cekirdek.b, 0.85f * guc));
                }
            }
        }
    }
}
