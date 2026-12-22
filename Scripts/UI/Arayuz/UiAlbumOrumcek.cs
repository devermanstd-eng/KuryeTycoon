using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Örümceğin çıkıp girebildiği bir yer (Tools/Blender/odul_duvari.py > orumcek_yerleri; canli.json > orumcekYerler): x, y
    /// sahne.png'de 0–1, m ölçek. kenar: örümceği gizleyen kenarın GÖRÜNEN yanı (0 aşağısı görünür: borunun / panonun / takvimin
    /// altı; 1 yukarısı: süpürgeliğin üstü; 2 sağı: sahnenin sol kenarı, panonun sağ kenarı; 3 solu). bolge: içinde olduğu boş
    /// duvar bölgelerinin bit maskesi (0: buradan yalnız ipe asılır). ip: buradan sarkabileceği en uzun ip (m; 0: sarkmaz).
    /// </summary>
    [Serializable]
    public class OdcOrumcekYer
    {
        public float x, y, m, ip;
        public int kenar, bolge;
        public bool Gecerli => m > 0f;
    }

    /// <summary>
    /// Ödül duvarındaki örümcek (UiAlbumCanli.cs'in parçası; "Odc"). Küçük bir ev örümceği; render yok: gövde, sekiz eklemli
    /// bacak ve ipek her adımda vektör olarak çizilir (OdcOrumcekCizim; Painter2D). Alt tuvalde durur (karartma katmanının
    /// altında): ışık kapalıyken sahneyle birlikte kararır.
    ///
    /// ESKİDEN hep aynı noktadan (soldaki borunun altı) aynı programla inip çıkıyordu. ŞİMDİ her gelişinde bir DAVRANIŞ ve bir
    /// YER seçilir; aynı davranış ve aynı yer üst üste gelmez (OdcOrumcekBaslat):
    ///  • İniş: borunun altından ipek ipiyle baş aşağı iner (duraklaya duraklaya), dipte bacaklarını toplayıp asılı kalır,
    ///    dönüp baş yukarı tırmanır. İp boyu, durak sayısı ve hız her seferinde başka; bazen yarı yoldan döner.
    ///  • Sallanma: tek seferde iner, hava akımına kapılıp geniş geniş sallanır (gerçek sarkaç), sonra hızla tırmanır.
    ///  • Yürüyüş: duvarda bir yerden çıkar (borunun altı, panonun kenarı / altı, takvimin altı, afişin kenarı, süpürgeliğin
    ///    üstü, rafın dikmesi, sahnenin kenarı), kesik kesik yürür (koşar – durur – bakınır), başka bir yerden girer.
    ///  • Keşif: çıkar, biraz ilerler, durur, etrafına bakınır, geldiği yere geri döner.
    ///  • Ağ örme: köşelerdeki ağlardan birine (UiAlbumAg.cs) çıkar; ağın iki kolu arasında mekik dokur, arkasında ışığı
    ///    yakalayan taze iplik bırakır (iplikler o gidince yavaşça söner), sonra köşesine çekilir.
    ///  • Kaçış: yürürken birden donar (bacaklar açılır), sonra en yakın deliğe fırlar.
    ///  Işık anahtarına basılınca (tık) o an ortadaysa ürker: asılıysa hızla tırmanır, duvardaysa en yakın yere kaçar.
    ///
    /// Yerler ve yürünebilen boş duvar bölgeleri betikten gelir (canli.json > orumcekYerler / orumcekBolgeler); dosyada yoksa
    /// (eski canli.json) yalnız eski nokta (canli.json > orumcek) ve ağlar kullanılır. Saydamlıkla belirmez / kaybolmaz: hep bir
    /// kenarın ARKASINDAN çıkar ve arkasına girer (kırpan kutu: çıktığı ve gireceği kenarların görünen yanlarının kesişimi).
    /// Yol: aynı bölgedeki iki yer arasında yumuşak bir eğri; komşu bölgeler arasında kesişimin içinden geçer (panoların ve
    /// eşyaların üstüne çıkmaz).
    ///
    /// Çizim: gövde baş-göğüs + iri karın (açık renk desen, ışıkta küçük parlaklık); bacaklar üç parça, dizden kırık, iki
    /// kemikli ters kinematik; yürürken karşılıklı bacaklar sırayla adım atar (faz kat edilen yola bağlı: ayak kaymaz); duvara
    /// düşen soluk gölge (asılıyken uzakta, yürürken dibinde). İp: ince, yarı saydam; üstünde yanıp sönen kısa parlak parçalar.
    /// Sallanma gerçek sarkaç (açı ve açısal hız her karede; ip uzarken salınım küçülür). Boyu ~2 cm.
    /// Seyrek (28–75 sn'de bir; ekran açıldıktan 12–26 sn sonra ilki). Grafik kalitesi Düşük'ken kurulmaz.
    /// Deneme (yalnız Unity editöründe): ışık anahtarına Shift ile tıklanınca sıradaki davranış hemen başlar.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Gövde uzunluğu (m); ipte iniş / tırmanış hızı ve duvarda yürüme hızı (m / sn).</summary>
        const float OdcOrumcekBoy = 0.021f, OdcOrInisHiz = 0.058f, OdcOrCikisHiz = 0.039f, OdcOrYuruHiz = 0.085f;
        /// <summary>Bir kenarın arkasında tamamen gizlenmesi için kenardan uzaklığı (gövde boyu).</summary>
        const float OdcOrumcekGizliBoy = 3.0f;
        const int OdcOrAdimEnCok = 12, OdcOrYolEnCok = 96, OdcOrDugumEnCok = 8, OdcOrIplikEnCok = 8, OdcOrBolgeEnCok = 16;
        /// <summary>Davranışlar.</summary>
        const int OdcOrInis = 0, OdcOrSallanma = 1, OdcOrYuruyus = 2, OdcOrKesif = 3, OdcOrAgOrme = 4, OdcOrKacis = 5, OdcOrDavranisSayisi = 6;
        static readonly float[] OdcOrAgirlik = { 3f, 2f, 3f, 2f, 2f, 1.5f };

        OdcOrumcekCizim odcOrumcek;
        VisualElement odcOrumcekKirp;
        OdcOrumcekYer[] odcOrYerler;
        ScKesit[] odcOrBolgeler;
        OdcAg[] odcOrAglar;
        /// <summary>Program: sırayla varılacak yerler (m: ipte derinlik, duvarda yol boyunca uzaklık), varınca bekleme, hız çarpanı.</summary>
        readonly float[] odcOrHedef = new float[OdcOrAdimEnCok], odcOrBekle = new float[OdcOrAdimEnCok], odcOrHizC = new float[OdcOrAdimEnCok];
        /// <summary>Duvardaki yol: noktalar (en birimi: x sahnenin eni = 1, y aynı ölçekte) ve her noktaya kadarki uzunluk (m).</summary>
        readonly Vector2[] odcOrYol = new Vector2[OdcOrYolEnCok], odcOrDugum = new Vector2[OdcOrDugumEnCok];
        readonly float[] odcOrYolS = new float[OdcOrYolEnCok];
        readonly int[] odcOrBolgeYol = new int[OdcOrBolgeEnCok], odcOrOnceki = new int[OdcOrBolgeEnCok], odcOrKuyruk = new int[OdcOrBolgeEnCok];
        bool odcOrAktif, odcOrKaciyor, odcOrSallanir, odcOrZorla;
        int odcOrAdim, odcOrAdimSayisi, odcOrMod, odcOrYolN, odcOrSegBacak, odcOrUrkmeAdim = -1, odcOrAgDugum;
        int odcOrDavranis = -1, odcOrSonDavranis = -1, odcOrSonYer = -1, odcOrSonAg = -1;
        float odcOrumcekSonraki, odcOrSon, odcOrQ, odcOrHiz, odcOrHizGenel = 1f, odcOrBekleBitis, odcOrBekleSure;
        float odcOrFaz, odcOrAci, odcOrAciHiz, odcOrAciSinir = 0.10f, odcOrDonus, odcOrKivrim, odcOrGerilim, odcOrSegBas = -99f, odcOrSegSonraki;
        float odcOrTx, odcOrTy, odcOrM = 0.16f, odcOrGizli, odcOrBakis, odcOrRuzgarSonraki, odcOrIplikBitis = -99f;
        /// <summary>Kırpan kutu (sahnede 0–1).</summary>
        float odcOrKx0, odcOrKy0 = 0f, odcOrKx1 = 1f, odcOrKy1 = 1f;

        float OdcOrR() => (float)odRastgele.NextDouble();
        float OdcOrR(float a, float b) => a + (b - a) * (float)odRastgele.NextDouble();
        float OdcOrOran => odcDg > 1f ? odcDy / odcDg : 0.5625f;
        /// <summary>Sahne (0–1) → en birimi (x aynı, y enin kesri: iki eksende aynı ölçek).</summary>
        Vector2 OdcOrEn(float u, float v) => new Vector2(u, v * OdcOrOran);

        /// <summary>Kenarın görünen yanına doğru birim yön (ekranda; y aşağı).</summary>
        static Vector2 OdcOrKenarYon(int kenar) =>
            kenar == 0 ? new Vector2(0f, 1f) : kenar == 1 ? new Vector2(0f, -1f) : kenar == 2 ? new Vector2(1f, 0f) : new Vector2(-1f, 0f);

        /// <summary>OdcSifirla'dan: öğeler perdeyle birlikte gitti.</summary>
        void OdcOrumcekSifirla()
        {
            odcOrumcek = null;
            odcOrumcekKirp = null;
            odcOrYerler = null;
            odcOrBolgeler = null;
            odcOrAglar = null;
            odcOrAktif = false;
            odcOrIplikBitis = -99f;
        }

        /// <summary>
        /// OdcKur'dan (ağlardan sonra; kalite Düşük değilken): yerleri okur, kırpan kutuyu ve çizimi kurar. Kırpan kutunun yeri
        /// her davranışta yeniden yazılır; çizim öğesi kutunun içinde bütün tuvali kaplar (koordinatı tuval pikseli).
        /// </summary>
        void OdcOrumcekKur(OdcYerler y)
        {
            OdcOrumcekSifirla();
            if (y == null || odcAlt == null) return;
            // yerler: betikten; yoksa eski tek nokta (borunun altı)
            var liste = new System.Collections.Generic.List<OdcOrumcekYer>();
            if (y.orumcekYerler != null)
                foreach (var o in y.orumcekYerler)
                    if (o != null && o.Gecerli && o.kenar >= 0 && o.kenar <= 3) liste.Add(o);
            if (liste.Count == 0 && y.orumcek != null && y.orumcek.Gecerli)
                liste.Add(new OdcOrumcekYer { x = y.orumcek.x, y = y.orumcek.y, m = y.orumcek.m, kenar = 0, bolge = 0, ip = 0.34f });
            odcOrYerler = liste.ToArray();
            var bolgeler = new System.Collections.Generic.List<ScKesit>();
            if (y.orumcekBolgeler != null)
                foreach (var b in y.orumcekBolgeler)
                {
                    if (bolgeler.Count >= OdcOrBolgeEnCok) break;
                    bolgeler.Add(b != null && b.Gecerli ? b : new ScKesit());   // sıra korunur (maskedeki bit = sıra); geçersizse boş
                }
            odcOrBolgeler = bolgeler.ToArray();
            odcOrAglar = OdUstAglar(y.aglar);   // sahnedeki levhanın üstüne binen ağ yok (UiAlbumUstSahne.cs)
            if (odcOrYerler.Length == 0 && odcOrAglar.Length == 0) return;
            odcOrumcekKirp = U.Gecirgen(odcAlt, "odc-orumcek-kirp");
            odcOrumcek = new OdcOrumcekCizim();
            odcOrumcekKirp.Add(odcOrumcek);
        }

        /// <summary>Yalnız Unity editöründe (anahtara Shift + tık): sıradaki davranış hemen başlar.</summary>
        void OdcOrumcekDene()
        {
            odcOrZorla = true;
            odcOrumcekSonraki = Time.unscaledTime;
        }

        /// <summary>Gövdenin ekrandaki boyu (piksel) ve o derinlikte 1 m'nin pikseli.</summary>
        float OdcOrPm => Mathf.Max(1f, odcOrM * odcDg);
        float OdcOrGovde => Mathf.Clamp(OdcOrumcekBoy * OdcOrPm, 6f, 15f);

        /// <summary>Kırpan kutuyu (sahnede 0–1) tuvale yazar; çizim öğesi kutunun içinde tuvalin bütününe oturur.</summary>
        void OdcOrKirpYaz()
        {
            if (odcOrumcek == null || odcOrumcekKirp == null || odcDg < 2f) return;
            float sol = Mathf.Round(odcOrKx0 * odcDg), ust = Mathf.Round(odcOrKy0 * odcDy);
            odcOrumcekKirp.style.left = sol;
            odcOrumcekKirp.style.top = ust;
            odcOrumcekKirp.style.width = Mathf.Max(1f, Mathf.Round(odcOrKx1 * odcDg) - sol);
            odcOrumcekKirp.style.height = Mathf.Max(1f, Mathf.Round(odcOrKy1 * odcDy) - ust);
            odcOrumcek.style.left = -sol;
            odcOrumcek.style.top = -ust;
            odcOrumcek.style.width = odcDg;
            odcOrumcek.style.height = odcDy;
            odcOrumcek.boy = OdcOrGovde;
        }

        /// <summary>OdcOlcekle'den (ekran boyu değişince): kırpan kutu ve gövde boyu yeniden.</summary>
        void OdcOrumcekYerles(float dg, float dy)
        {
            OdcOrKirpYaz();
        }

        /// <summary>Kırpan kutu = verilen kenarların görünen yanlarının kesişimi (sahnenin biraz dışına taşar).</summary>
        void OdcOrKirpSifirla()
        {
            odcOrKx0 = -0.02f; odcOrKy0 = -0.02f; odcOrKx1 = 1.02f; odcOrKy1 = 1.02f;
        }

        void OdcOrKirpDaralt(int kenar, float x, float y)
        {
            if (kenar == 0) odcOrKy0 = Mathf.Max(odcOrKy0, y);
            else if (kenar == 1) odcOrKy1 = Mathf.Min(odcOrKy1, y);
            else if (kenar == 2) odcOrKx0 = Mathf.Max(odcOrKx0, x);
            else odcOrKx1 = Mathf.Min(odcOrKx1, x);
        }

        bool OdcOrKirpIcinde(float x, float y, float pay = 0.003f) =>
            x >= odcOrKx0 - pay && x <= odcOrKx1 + pay && y >= odcOrKy0 - pay && y <= odcOrKy1 + pay;

        /// <summary>Sahnedeki üst kısım (levha, Geri tabelası, "?" etiketi) görünürken onun dikdörtgenine binen yer kullanılmaz.</summary>
        bool OdcOrUstCakisir(float x0, float y0, float x1, float y1)
        {
            if (!OdUstSahnede || odUstYer == null || odUstYer.yama == null || !odUstYer.yama.Gecerli) return false;
            var k = odUstYer.yama;
            return x0 < k.x1 && x1 > k.x0 && y0 < k.y1 && y1 > k.y0;
        }

        // ------------------------------------------------------------------ davranış seçimi

        /// <summary>Yeni bir geliş: ağırlıklı rastgele bir davranış (bir öncekinden farklı); kurulamazsa sıradaki denenir.</summary>
        bool OdcOrumcekBaslat(float simdi)
        {
            if (odcOrumcek == null || odcDg < 2f) return false;
            // ağırlıklı karışık sıra (bellek ayırmadan): her turda kalanlardan biri çekilir
            uint denenen = 0;
            for (int tur = 0; tur < OdcOrDavranisSayisi; tur++)
            {
                float toplam = 0f;
                for (int d = 0; d < OdcOrDavranisSayisi; d++)
                    if ((denenen & (1u << d)) == 0 && d != odcOrSonDavranis) toplam += OdcOrAgirlik[d];
                int sec = -1;
                if (toplam > 0f)
                {
                    float z = OdcOrR() * toplam;
                    for (int d = 0; d < OdcOrDavranisSayisi; d++)
                    {
                        if ((denenen & (1u << d)) != 0 || d == odcOrSonDavranis) continue;
                        sec = d;
                        z -= OdcOrAgirlik[d];
                        if (z <= 0f) break;
                    }
                }
                else if ((denenen & (1u << Mathf.Max(0, odcOrSonDavranis))) == 0 && odcOrSonDavranis >= 0)
                    sec = odcOrSonDavranis;   // başka hiçbiri kurulamadı: son çare aynısı
                if (sec < 0) break;
                denenen |= 1u << sec;
                OdcOrProgramSifirla(simdi);
                bool oldu = sec == OdcOrInis ? OdcOrAsiliKur(false)
                    : sec == OdcOrSallanma ? OdcOrAsiliKur(true)
                    : sec == OdcOrYuruyus ? OdcOrYuruyusKur(false)
                    : sec == OdcOrKacis ? OdcOrYuruyusKur(true)
                    : sec == OdcOrKesif ? OdcOrKesifKur()
                    : OdcOrAgKur();
                if (!oldu || odcOrAdimSayisi <= 0) continue;
                odcOrDavranis = odcOrSonDavranis = sec;
                odcOrAktif = true;
                OdcOrKirpYaz();
                return true;
            }
            return false;
        }

        void OdcOrProgramSifirla(float simdi)
        {
            odcOrAdim = 0;
            odcOrAdimSayisi = 0;
            odcOrHiz = 0f;
            odcOrHizGenel = OdcOrR(0.8f, 1.3f);
            odcOrBekleBitis = simdi;
            odcOrBekleSure = 0f;
            odcOrFaz = OdcOrR() * 6.28f;
            odcOrAci = odcOrAciHiz = 0f;
            odcOrAciSinir = 0.10f;
            odcOrDonus = 0f;
            odcOrKivrim = 0.8f;                 // toplanmış çıkar, yürürken / inerken açılır
            odcOrGerilim = 0f;
            odcOrSegBas = -99f;
            odcOrSegSonraki = simdi + 1f;
            odcOrSon = simdi;
            odcOrKaciyor = odcOrSallanir = false;
            odcOrUrkmeAdim = -1;
            odcOrAgDugum = 0;
            odcOrYolN = 0;
            odcOrIplikBitis = -99f;
            if (odcOrumcek != null) odcOrumcek.iplikSayisi = 0;
        }

        void OdcOrAdimEkle(float hedef, float bekle, float hizC = 1f)
        {
            if (odcOrAdimSayisi >= OdcOrAdimEnCok) return;
            odcOrHedef[odcOrAdimSayisi] = hedef;
            odcOrBekle[odcOrAdimSayisi] = bekle;
            odcOrHizC[odcOrAdimSayisi] = hizC;
            odcOrAdimSayisi++;
        }

        /// <summary>Koşulu sağlayan yerlerden rastgele biri (bir önceki yer hariç; başka yoksa o da olur). Yoksa −1.</summary>
        int OdcOrYerSec(Func<OdcOrumcekYer, bool> uygun)
        {
            if (odcOrYerler == null) return -1;
            int adet = 0, son = -1;
            for (int i = 0; i < odcOrYerler.Length; i++)
                if (uygun(odcOrYerler[i])) { if (i == odcOrSonYer) son = i; else adet++; }
            if (adet == 0) return son;
            int sira = odRastgele.Next(adet);
            for (int i = 0; i < odcOrYerler.Length; i++)
                if (i != odcOrSonYer && uygun(odcOrYerler[i]) && sira-- == 0) return i;
            return son;
        }

        // ------------------------------------------------------------------ ipte: iniş ve sallanma

        /// <summary>İpe asılan davranışlar (kenarı "aşağısı görünür" ve ipi olan bir yerden). sallan: tek iniş + geniş salınım.</summary>
        bool OdcOrAsiliKur(bool sallan)
        {
            int i = OdcOrYerSec(o => o.kenar == 0 && o.ip > 0.05f
                && !OdcOrUstCakisir(o.x - 0.03f, o.y, o.x + 0.03f, o.y + o.ip * o.m / Mathf.Max(0.1f, OdcOrOran)));
            if (i < 0) return false;
            var yer = odcOrYerler[i];
            odcOrSonYer = i;
            odcOrMod = 0;
            odcOrTx = yer.x; odcOrTy = yer.y; odcOrM = yer.m;
            odcOrGizli = OdcOrumcekGizliBoy * OdcOrGovde / OdcOrPm;   // kenarın arkasında dururkenki "eksi derinlik" (m)
            OdcOrKirpSifirla();
            OdcOrKirpDaralt(0, yer.x, yer.y);
            float D = yer.ip * OdcOrR(0.62f, 1f);
            if (sallan)
            {
                odcOrSallanir = true;
                odcOrAciSinir = 0.30f;
                D = yer.ip * OdcOrR(0.75f, 1f);
                OdcOrAdimEkle(D, OdcOrR(5f, 8f), 1.25f);                    // tek seferde iner, sallanır
                if (OdcOrR() < 0.5f) OdcOrAdimEkle(D * OdcOrR(0.55f, 0.75f), OdcOrR(1.2f, 2.4f));
                OdcOrAdimEkle(-odcOrGizli, 0f, 1.5f);
            }
            else if (OdcOrR() < 0.3f)
            {
                // yarım iniş: biraz iner, bakar, vazgeçer
                D = yer.ip * OdcOrR(0.30f, 0.48f);
                OdcOrAdimEkle(D, OdcOrR(1.4f, 2.6f));
                OdcOrAdimEkle(-odcOrGizli, 0f);
            }
            else
            {
                int durak = odRastgele.Next(3);                              // inerken 0–2 durak
                if (durak >= 1) OdcOrAdimEkle(D * OdcOrR(0.28f, 0.45f), OdcOrR(0.5f, 1.1f));
                if (durak >= 2) OdcOrAdimEkle(D * OdcOrR(0.60f, 0.80f), OdcOrR(0.4f, 0.9f));
                OdcOrAdimEkle(D, OdcOrR(2.6f, 4.6f));                        // dipte uzun uzun asılı kalır
                if (OdcOrR() < 0.7f) OdcOrAdimEkle(D * OdcOrR(0.82f, 0.92f), OdcOrR(0.8f, 1.7f));   // biraz çıkar, yine durur
                if (OdcOrR() < 0.6f) OdcOrAdimEkle(D * OdcOrR(0.40f, 0.58f), OdcOrR(0.5f, 1.2f));
                OdcOrAdimEkle(-odcOrGizli, 0f);                              // kenarın arkasına döner
            }
            odcOrQ = -odcOrGizli;
            odcOrRuzgarSonraki = 0f;
            return true;
        }

        /// <summary>İpi dürter: salınımın tepe açısı yaklaşık 'tepe' radyan olacak kadar açısal hız ekler (yon 0: rastgele).</summary>
        void OdcOrumcekDurt(float tepe, float yon = 0f)
        {
            float ip = Mathf.Max(0.035f, odcOrQ);
            if (yon == 0f) yon = odRastgele.Next(2) == 0 ? -1f : 1f;
            odcOrAciHiz += yon * tepe * Mathf.Sqrt(9.81f / ip);
        }

        // ------------------------------------------------------------------ duvarda: yol

        void OdcOrYolEkle(Vector2 p)
        {
            if (odcOrYolN >= OdcOrYolEnCok) return;
            float s = 0f;
            if (odcOrYolN > 0)
            {
                float d = (p - odcOrYol[odcOrYolN - 1]).magnitude;
                if (d < 1e-6f) return;
                s = odcOrYolS[odcOrYolN - 1] + d / Mathf.Max(0.01f, odcOrM);   // en birimi → metre
            }
            odcOrYol[odcOrYolN] = p;
            odcOrYolS[odcOrYolN] = s;
            odcOrYolN++;
        }

        /// <summary>
        /// İki düğüm arasında kübik Bezier (uçlardaki yönler ta / tb; ilk nokta eklenmez: önceki parçanın sonu). sinirA / sinirB:
        /// o uçtaki kolun en uzun boyu (en birimi; kenardan çıkış / girişte kısa tutulur: yol bölgenin dışına bombe yapmasın).
        /// </summary>
        void OdcOrEgriEkle(Vector2 a, Vector2 ta, Vector2 b, Vector2 tb, int parca, float sinirA = 1f, float sinirB = 1f)
        {
            float d = (b - a).magnitude * 0.36f;
            Vector2 c1 = a + ta * Mathf.Min(d, sinirA), c2 = b - tb * Mathf.Min(d, sinirB);
            for (int i = 1; i <= parca; i++)
            {
                float t = i / (float)parca, u = 1f - t;
                OdcOrYolEkle(a * (u * u * u) + c1 * (3f * u * u * t) + c2 * (3f * u * t * t) + b * (t * t * t));
            }
        }

        float OdcOrYolBoy => odcOrYolN > 0 ? odcOrYolS[odcOrYolN - 1] : 0f;

        /// <summary>Yolun s metresindeki nokta (en birimi) ve ilerleme yönü.</summary>
        Vector2 OdcOrYolNokta(float s, out Vector2 yon)
        {
            yon = new Vector2(1f, 0f);
            if (odcOrYolN < 2) return odcOrYolN == 1 ? odcOrYol[0] : Vector2.zero;
            s = Mathf.Clamp(s, 0f, OdcOrYolBoy);
            int i = 1;
            while (i < odcOrYolN - 1 && odcOrYolS[i] < s) i++;
            Vector2 a = odcOrYol[i - 1], b = odcOrYol[i];
            float aralik = odcOrYolS[i] - odcOrYolS[i - 1];
            Vector2 d = b - a;
            if (d.sqrMagnitude > 1e-12f) yon = d.normalized;
            return aralik > 1e-6f ? Vector2.Lerp(a, b, (s - odcOrYolS[i - 1]) / aralik) : a;
        }

        /// <summary>
        /// İki yer arasında bölgelerden geçen düğümler (odcOrDugum: a, ara geçitler, b; sahnede 0–1). Aynı bölgedeyseler ara
        /// düğüm yok; değilse komşu (üst üste binen) bölgeler üzerinden en kısa zincir, geçit = kesişimin içinde rastgele bir
        /// nokta. Yol yoksa 0.
        /// </summary>
        int OdcOrRota(OdcOrumcekYer a, OdcOrumcekYer b)
        {
            int n = odcOrBolgeler != null ? Mathf.Min(odcOrBolgeler.Length, OdcOrBolgeEnCok) : 0;
            if (n == 0 || a.bolge == 0 || b.bolge == 0) return 0;
            int adet = 0;
            odcOrDugum[adet++] = new Vector2(a.x, a.y);
            if ((a.bolge & b.bolge) == 0)
            {
                // enine arama: a'nın bölgelerinden b'nin bölgelerinden birine
                for (int i = 0; i < n; i++) odcOrOnceki[i] = -2;
                int bas = 0, son = 0;
                for (int i = 0; i < n; i++)
                    if ((a.bolge & (1 << i)) != 0) { odcOrOnceki[i] = -1; odcOrKuyruk[son++] = i; }
                int varis = -1;
                while (bas < son && varis < 0)
                {
                    int r = odcOrKuyruk[bas++];
                    if ((b.bolge & (1 << r)) != 0) { varis = r; break; }
                    for (int j = 0; j < n; j++)
                    {
                        if (odcOrOnceki[j] != -2 || !OdcOrKesisim(r, j, out _, out _, out _, out _)) continue;
                        odcOrOnceki[j] = r;
                        odcOrKuyruk[son++] = j;
                    }
                }
                if (varis < 0) return 0;
                int uzunluk = 0;
                for (int r = varis; r >= 0; r = odcOrOnceki[r]) odcOrBolgeYol[uzunluk++] = r;   // sondan başa
                if (uzunluk + 1 > OdcOrDugumEnCok) return 0;
                for (int k = uzunluk - 1; k >= 1; k--)
                {
                    OdcOrKesisim(odcOrBolgeYol[k], odcOrBolgeYol[k - 1], out float x0, out float y0, out float x1, out float y1);
                    odcOrDugum[adet++] = new Vector2(Mathf.Lerp(x0, x1, OdcOrR(0.3f, 0.7f)), Mathf.Lerp(y0, y1, OdcOrR(0.3f, 0.7f)));
                }
            }
            odcOrDugum[adet++] = new Vector2(b.x, b.y);
            return adet;
        }

        /// <summary>İki bölgenin kesişimi (alanı varsa true).</summary>
        bool OdcOrKesisim(int i, int j, out float x0, out float y0, out float x1, out float y1)
        {
            var p = odcOrBolgeler[i];
            var q = odcOrBolgeler[j];
            x0 = Mathf.Max(p.x0, q.x0); x1 = Mathf.Min(p.x1, q.x1);
            y0 = Mathf.Max(p.y0, q.y0); y1 = Mathf.Min(p.y1, q.y1);
            return i != j && p.Gecerli && q.Gecerli && x1 - x0 > 0.004f && y1 - y0 > 0.004f;
        }

        /// <summary>
        /// Duvarda bir yerden çıkıp başka bir yerden girer. kacis: yolun ortasında donar, sonra en yakın uca fırlar.
        /// Uygun çift: rota var, bütün düğümler iki kenarın görünen yanlarının kesişiminde, yol 0,3–3,4 m.
        /// </summary>
        bool OdcOrYuruyusKur(bool kacis)
        {
            if (odcOrYerler == null || odcOrYerler.Length < 2) return false;
            for (int deneme = 0; deneme < 14; deneme++)
            {
                int ia = OdcOrYerSec(o => o.bolge != 0);
                if (ia < 0) return false;
                int ib = odRastgele.Next(odcOrYerler.Length);
                if (ib == ia || odcOrYerler[ib].bolge == 0) continue;
                var a = odcOrYerler[ia];
                var b = odcOrYerler[ib];
                int dugum = OdcOrRota(a, b);
                if (dugum < 2) continue;
                OdcOrKirpSifirla();
                OdcOrKirpDaralt(a.kenar, a.x, a.y);
                OdcOrKirpDaralt(b.kenar, b.x, b.y);
                bool icinde = true;
                for (int k = 0; k < dugum && icinde; k++) icinde = OdcOrKirpIcinde(odcOrDugum[k].x, odcOrDugum[k].y);
                if (!icinde) continue;
                odcOrM = (a.m + b.m) * 0.5f;
                float gizli = OdcOrumcekGizliBoy * OdcOrGovde / Mathf.Max(1f, odcDg);   // en birimi
                Vector2 na = OdcOrKenarYon(a.kenar), nb = OdcOrKenarYon(b.kenar);
                odcOrYolN = 0;
                Vector2 pa = OdcOrEn(a.x, a.y), pb = OdcOrEn(b.x, b.y);
                OdcOrYolEkle(pa - na * gizli);
                OdcOrYolEkle(pa);
                for (int k = 0; k < dugum - 1; k++)
                {
                    Vector2 p0 = OdcOrEn(odcOrDugum[k].x, odcOrDugum[k].y), p1 = OdcOrEn(odcOrDugum[k + 1].x, odcOrDugum[k + 1].y);
                    Vector2 t0 = k == 0 ? na : (p1 - OdcOrEn(odcOrDugum[k - 1].x, odcOrDugum[k - 1].y)).normalized;
                    Vector2 t1 = k == dugum - 2 ? -nb : (OdcOrEn(odcOrDugum[k + 2].x, odcOrDugum[k + 2].y) - p0).normalized;
                    OdcOrEgriEkle(p0, t0, p1, t1, 12, k == 0 ? 0.035f : 1f, k == dugum - 2 ? 0.035f : 1f);
                }
                OdcOrYolEkle(pb - nb * gizli);
                float boy = OdcOrYolBoy, gizliM = gizli / Mathf.Max(0.01f, odcOrM);
                if (boy < 0.3f + 2f * gizliM || boy > 3.4f) continue;
                odcOrSonYer = ia;
                odcOrMod = 1;
                odcOrGizli = gizliM;
                odcOrQ = 0f;
                OdcOrYolNokta(0f, out Vector2 ilk);
                odcOrBakis = Mathf.Atan2(ilk.y, ilk.x);
                float acik0 = gizliM + 0.04f, acik1 = boy - gizliM - 0.04f;
                if (kacis)
                {
                    float dur = Mathf.Lerp(acik0, acik1, OdcOrR(0.32f, 0.62f));
                    if (OdcOrR() < 0.5f) OdcOrAdimEkle(Mathf.Lerp(acik0, dur, OdcOrR(0.4f, 0.7f)), OdcOrR(0.3f, 0.8f), OdcOrR(0.8f, 1.2f));
                    odcOrUrkmeAdim = odcOrAdimSayisi;                     // bu adıma varınca donar
                    OdcOrAdimEkle(dur, OdcOrR(0.55f, 1.0f), OdcOrR(0.8f, 1.1f));
                    OdcOrAdimEkle(dur < boy * 0.5f || OdcOrR() < 0.7f ? 0f : boy, 0f, 3.8f);   // çoğunlukla geldiği yere
                }
                else
                {
                    // kesik kesik: 1–4 durak, her koşu başka hızda
                    int durak = 1 + odRastgele.Next(Mathf.Clamp(Mathf.RoundToInt(boy / 0.45f), 1, 4));
                    float onceki = acik0;
                    for (int k = 0; k < durak; k++)
                    {
                        float pay = (acik1 - onceki) / (durak - k + 0.4f);
                        float yer = onceki + pay * OdcOrR(0.55f, 1.25f);
                        if (yer >= acik1) break;
                        OdcOrAdimEkle(yer, OdcOrR() < 0.25f ? OdcOrR(1.6f, 3.2f) : OdcOrR(0.35f, 1.3f), OdcOrR(0.7f, 1.5f));
                        onceki = yer;
                    }
                    OdcOrAdimEkle(boy, 0f, OdcOrR(0.9f, 1.5f));
                }
                return true;
            }
            return false;
        }

        /// <summary>Bir yerden çıkar, 12–32 cm ilerler, durur, bakınır, geri döner.</summary>
        bool OdcOrKesifKur()
        {
            if (odcOrYerler == null) return false;
            for (int deneme = 0; deneme < 10; deneme++)
            {
                int ia = OdcOrYerSec(o => o.bolge != 0);
                if (ia < 0) return false;
                var a = odcOrYerler[ia];
                odcOrM = a.m;
                Vector2 n = OdcOrKenarYon(a.kenar), yanV = new Vector2(-n.y, n.x);
                float uzak = OdcOrR(0.12f, 0.32f) * a.m, yana = OdcOrR(-0.5f, 0.5f) * uzak;   // en birimi
                Vector2 pa = OdcOrEn(a.x, a.y), q = pa + n * uzak + yanV * yana;
                // varış noktası a'nın bölgelerinden birinin içinde mi (eşyanın üstüne çıkmasın)
                float qu = q.x, qv = q.y / Mathf.Max(0.1f, OdcOrOran);
                bool icinde = false;
                for (int k = 0; odcOrBolgeler != null && k < odcOrBolgeler.Length && !icinde; k++)
                {
                    var bl = odcOrBolgeler[k];
                    icinde = (a.bolge & (1 << k)) != 0 && bl.Gecerli && qu >= bl.x0 && qu <= bl.x1 && qv >= bl.y0 && qv <= bl.y1;
                }
                if (!icinde) continue;
                OdcOrKirpSifirla();
                OdcOrKirpDaralt(a.kenar, a.x, a.y);
                float gizli = OdcOrumcekGizliBoy * OdcOrGovde / Mathf.Max(1f, odcDg);
                odcOrYolN = 0;
                OdcOrYolEkle(pa - n * gizli);
                OdcOrYolEkle(pa);
                OdcOrEgriEkle(pa, n, q, (q - pa).normalized, 10);
                float boy = OdcOrYolBoy;
                odcOrSonYer = ia;
                odcOrMod = 1;
                odcOrGizli = gizli / Mathf.Max(0.01f, odcOrM);
                odcOrQ = 0f;
                odcOrBakis = Mathf.Atan2(n.y, n.x);
                OdcOrAdimEkle(Mathf.Lerp(odcOrGizli, boy, OdcOrR(0.35f, 0.6f)), OdcOrR(0.3f, 0.9f), OdcOrR(0.8f, 1.2f));
                OdcOrAdimEkle(boy, OdcOrR(1.6f, 3.4f), OdcOrR(0.7f, 1.1f));                   // durur, bakınır
                if (OdcOrR() < 0.4f) OdcOrAdimEkle(boy * OdcOrR(0.7f, 0.85f), OdcOrR(0.5f, 1.2f), 0.8f);
                OdcOrAdimEkle(0f, 0f, OdcOrR(1.0f, 1.7f));                                    // geldiği yere
                return true;
            }
            return false;
        }

        /// <summary>
        /// Ağ örme: ağlardan birinin köşesinden çıkar (iki koldan eksene daha yakın olan "kenar"; öteki kolun yanı görünür), iki
        /// kol arasında 3–5 kez gidip gelir; her geçişte arkasında bir iplik kalır (çizim: OdcOrumcekCizim.iplik*).
        /// </summary>
        bool OdcOrAgKur()
        {
            if (odcOrAglar == null || odcOrAglar.Length == 0) return false;
            int i = odRastgele.Next(odcOrAglar.Length);
            if (i == odcOrSonAg && odcOrAglar.Length > 1) i = (i + 1 + odRastgele.Next(odcOrAglar.Length - 1)) % odcOrAglar.Length;
            var ag = odcOrAglar[i];
            if (ag == null || !ag.Gecerli) return false;
            Vector2 c = OdcOrEn(ag.x, ag.y), ka = OdcOrEn(ag.ax, ag.ay), kb = OdcOrEn(ag.bx, ag.by);
            float sa = Mathf.Max(Mathf.Abs(ka.x), Mathf.Abs(ka.y)) / Mathf.Max(1e-6f, ka.magnitude);
            float sb = Mathf.Max(Mathf.Abs(kb.x), Mathf.Abs(kb.y)) / Mathf.Max(1e-6f, kb.magnitude);
            Vector2 e = sa >= sb ? ka : kb, o = sa >= sb ? kb : ka;    // e: gizleyen kenar boyunca kol, o: öteki kol
            int kenar = Mathf.Abs(e.x) >= Mathf.Abs(e.y) ? (o.y > 0f ? 0 : 1) : (o.x > 0f ? 2 : 3);
            // gizleyen kenarın çizgisi: kol tam yatay / dikey değilse kolun en dışta kalan ucundan geçer (tutunma noktaları kırpılmasın)
            float eu = sa >= sb ? ag.ax : ag.bx, ev = sa >= sb ? ag.ay : ag.by;
            float kenarU = kenar == 2 ? Mathf.Min(ag.x, ag.x + eu) : Mathf.Max(ag.x, ag.x + eu);
            float kenarV = kenar == 0 ? Mathf.Min(ag.y, ag.y + ev) : Mathf.Max(ag.y, ag.y + ev);
            odcOrM = ag.m;
            OdcOrKirpSifirla();
            OdcOrKirpDaralt(kenar, kenarU, kenarV);
            Vector2 n = OdcOrKenarYon(kenar);
            float gizli = OdcOrumcekGizliBoy * OdcOrGovde / Mathf.Max(1f, odcDg);
            // çıkış noktası: kenar kolunun ortasına yakın, kenarın tam üstünde (köşenin hizasında)
            float te = OdcOrR(0.35f, 0.6f);
            Vector2 cik = kenar <= 1 ? new Vector2(c.x + e.x * te, kenarV * OdcOrOran) : new Vector2(kenarU, c.y + e.y * te);
            Vector2 ic = (ka + kb) * 0.06f;                              // ipliklerin tutunduğu yer kolun biraz içinde
            odcOrYolN = 0;
            OdcOrYolEkle(cik - n * gizli);
            OdcOrYolEkle(cik);
            int gecis = 3 + odRastgele.Next(3);
            odcOrAgDugum = 0;
            float tA = OdcOrR(0.80f, 0.95f), tB = OdcOrR(0.75f, 0.92f);
            for (int k = 0; k <= gecis; k++)
            {
                // sırayla bir kolda, bir öteki kolda; her seferinde köşeye biraz daha yakın
                bool kolA = (k & 1) == 0;
                float t = kolA ? tA : tB;
                OdcOrYolEkle(c + (kolA ? e : o) * t + ic);
                OdcOrAdimEkle(OdcOrYolBoy, OdcOrR(0.35f, 0.85f), OdcOrR(0.7f, 1.0f));
                odcOrAgDugum++;
                if (kolA) tA *= OdcOrR(0.68f, 0.82f); else tB *= OdcOrR(0.68f, 0.82f);
            }
            OdcOrYolEkle(cik + n * (gizli * 0.4f));
            OdcOrYolEkle(cik - n * gizli);
            OdcOrAdimEkle(OdcOrYolBoy, 0f, 1.1f);
            odcOrSonAg = i;
            odcOrMod = 1;
            odcOrGizli = gizli / Mathf.Max(0.01f, odcOrM);
            odcOrQ = 0f;
            odcOrBakis = Mathf.Atan2(n.y, n.x);
            return true;
        }

        /// <summary>
        /// Işık anahtarının tıkı (OdcAnahtarTikla): örümcek ortadaysa ürker. İpteyse kısa bir an donup hızla tırmanır;
        /// duvardaysa en yakın uca (çıktığı ya da gireceği yer) fırlar. Ağ örüyorsa köşesine kaçar.
        /// </summary>
        void OdcOrumcekUrkut()
        {
            if (!odcOrAktif || odcOrKaciyor || odcOrumcek == null) return;
            float simdi = Time.unscaledTime;
            float hedef;
            if (odcOrMod == 0)
            {
                if (odcOrQ <= 0f) return;                                  // zaten kenarın arkasında
                hedef = -odcOrGizli;
                OdcOrumcekDurt(0.05f);
            }
            else
            {
                float boy = OdcOrYolBoy;
                if (odcOrQ <= odcOrGizli || odcOrQ >= boy - odcOrGizli) return;
                hedef = odcOrDavranis == OdcOrAgOrme || odcOrDavranis == OdcOrKesif || odcOrQ < boy * 0.5f ? 0f : boy;
                if (odcOrDavranis == OdcOrAgOrme) odcOrIplikBitis = simdi + 14f;   // yarım kalan iplikler de söner
            }
            odcOrAdim = 0;
            odcOrAdimSayisi = 0;
            OdcOrAdimEkle(hedef, 0f, odcOrMod == 0 ? 2.8f : 3.8f);
            odcOrKaciyor = true;
            odcOrSallanir = false;
            odcOrUrkmeAdim = -1;
            odcOrGerilim = 1f;
            odcOrHiz = 0f;
            odcOrBekleSure = 0.18f;                                       // bir an donar
            odcOrBekleBitis = simdi + odcOrBekleSure;
        }

        void OdcOrumcekBitir(float simdi)
        {
            odcOrAktif = false;
            if (odcOrumcek == null) return;
            if (odcOrDavranis == OdcOrAgOrme && odcOrumcek.iplikSayisi > 0)
            {
                // gövde gitti; iplikler bir süre ışıldayıp söner (OdcOrumcekYaz seyrek adımda yazar)
                if (odcOrIplikBitis < simdi) odcOrIplikBitis = simdi + 22f;
                odcOrumcek.govdeVar = false;
                odcOrumcek.iplikCanli = false;
                odcOrumcekSonraki = Mathf.Max(odcOrumcekSonraki, odcOrIplikBitis + 4f);
                odcOrumcek.MarkDirtyRepaint();
            }
            else AmcGizle(odcOrumcek);
        }

        /// <summary>Sahnedeyken her kare, beklerken seyrek adımda: programı ilerletir, duruşunu çizime yazar. Bitince gizler.</summary>
        void OdcOrumcekYaz(float simdi, float karanlik)
        {
            if (odcOrumcek == null || odcYer == null || odcDg < 2f) return;
            if (!odcOrAktif)
            {
                // ağdan kalan iplikler sönüyor
                if (odcOrIplikBitis > 0f && odcOrumcek.iplikSayisi > 0)
                {
                    float kalan = odcOrIplikBitis - simdi;
                    if (kalan <= 0f)
                    {
                        odcOrumcek.iplikSayisi = 0;
                        odcOrIplikBitis = -99f;
                        AmcGizle(odcOrumcek);
                    }
                    else
                    {
                        odcOrumcek.iplikAlfa = Mathf.Clamp01(kalan / 12f);
                        odcOrumcek.isik = 1f - karanlik;
                        odcOrumcek.zaman = simdi;
                        odcOrumcek.MarkDirtyRepaint();
                    }
                }
                if (simdi < odcOrumcekSonraki) return;
                odcOrumcekSonraki = simdi + 28f + OdcOrR() * 47f;
                if (odcOrZorla) odcOrSonDavranis = odcOrDavranis;
                odcOrZorla = false;
                if (!OdcOrumcekBaslat(simdi)) return;
            }
            float dt = Mathf.Clamp(simdi - odcOrSon, 0f, 0.1f);
            odcOrSon = simdi;
            bool asili = odcOrMod == 0;

            // program: sıradaki hedefe gider, varınca bekler
            float hedef = odcOrHedef[odcOrAdim];
            bool bekliyor = simdi < odcOrBekleBitis;
            bool geri = hedef < odcOrQ - 0.0004f;                          // ipte: yukarı; duvarda: yolun başına doğru
            float hizC = odcOrHizC[odcOrAdim] * odcOrHizGenel;
            float azami = (asili ? (geri ? OdcOrCikisHiz : OdcOrInisHiz) : OdcOrYuruHiz) * hizC;
            float uzaklik = Mathf.Abs(hedef - odcOrQ);

            // duvarda: gövde gideceği yöne döner; dönüş büyükse önce durup döner
            Vector2 konumEn = Vector2.zero;
            bool donuyor = false;
            if (!asili)
            {
                konumEn = OdcOrYolNokta(odcOrQ, out Vector2 yon);
                if (geri) yon = -yon;
                if (!bekliyor || uzaklik > 0.004f)
                {
                    float istenenAci = Mathf.Atan2(yon.y, yon.x) * Mathf.Rad2Deg, simdiki = odcOrBakis * Mathf.Rad2Deg;
                    float fark = Mathf.Abs(Mathf.DeltaAngle(simdiki, istenenAci));
                    // beklemenin sonuna doğru (ya da yürürken) döner
                    if (!bekliyor || odcOrBekleBitis - simdi < 0.6f)
                    {
                        odcOrBakis = Mathf.MoveTowardsAngle(simdiki, istenenAci, (odcOrKaciyor ? 900f : 380f) * dt) * Mathf.Deg2Rad;
                        donuyor = fark > 38f;
                    }
                }
            }
            float yavasBolge = asili ? 0.024f : 0.03f;
            float istenen = bekliyor || donuyor ? 0f : azami * Mathf.Clamp(uzaklik / yavasBolge, 0.12f, 1f);   // hedefe yaklaşırken yavaşlar
            float ivme = (asili ? 0.15f : 0.7f) * Mathf.Max(1f, hizC * hizC);
            odcOrHiz = Mathf.MoveTowards(odcOrHiz, istenen, dt * ivme * (bekliyor || donuyor ? 2.6f : 1f));
            float oncekiQ = odcOrQ;
            if (!bekliyor)
            {
                odcOrQ = Mathf.MoveTowards(odcOrQ, hedef, odcOrHiz * dt);
                if (Mathf.Abs(hedef - odcOrQ) < 0.0004f)
                {
                    odcOrQ = hedef;
                    odcOrBekleSure = odcOrBekle[odcOrAdim];
                    odcOrBekleBitis = simdi + odcOrBekleSure;
                    if (odcOrAdim == odcOrUrkmeAdim) odcOrGerilim = 1f;   // kaçış: burada donar
                    odcOrAdim++;
                    odcOrHiz = 0f;
                    if (asili) OdcOrumcekDurt(0.022f);                     // durunca ip biraz sallanır (hız dürtüsü: açı sıçramaz)
                    odcOrSegSonraki = simdi + 0.35f + 0.5f * OdcOrR();
                    if (odcOrAdim >= odcOrAdimSayisi)
                    {
                        OdcOrumcekBitir(simdi);
                        return;
                    }
                    hedef = odcOrHedef[odcOrAdim];
                    bekliyor = true;
                    geri = hedef < odcOrQ - 0.0004f;
                }
            }
            float oran = azami > 0f ? Mathf.Clamp01(odcOrHiz / azami) : 0f;
            // gerilim (ürkme): beklerken kalır, koşarken söner
            if (!bekliyor && !odcOrKaciyor) odcOrGerilim = Mathf.MoveTowards(odcOrGerilim, 0f, dt * 2.5f);

            // ipte: baş aşağı iner; tırmanmadan önce (beklemenin sonunda) olduğu yerde döner, baş yukarı çıkar
            bool donmeli = asili && geri && (!bekliyor || odcOrBekleBitis - simdi < 0.85f);
            odcOrDonus = Mathf.MoveTowards(odcOrDonus, donmeli ? 1f : 0f, dt / (odcOrKaciyor ? 0.25f : 0.7f));
            // dururken bacaklarını toplar (uzun beklemede daha çok), yürürken açar; ürkünce iyice açar
            float kivrimHedef = odcOrGerilim > 0.5f ? -0.3f : bekliyor ? (odcOrBekleSure > 2f && !odcOrSallanir ? 0.85f : 0.45f) : 0.12f;
            odcOrKivrim = Mathf.MoveTowards(odcOrKivrim, kivrimHedef, dt * (odcOrGerilim > 0.5f ? 6f : 1.1f));
            // adım fazı: ipte hıza, duvarda kat edilen yola bağlı (bir gövde boyunda ~yarım tur: ayak kaymaz)
            if (asili) odcOrFaz += dt * oran * (odcOrDonus > 0.5f ? 9.5f : 5.5f);
            else odcOrFaz += Mathf.Abs(odcOrQ - oncekiQ) / OdcOrumcekBoy * 3.1f;

            // ara sıra bir bacağını oynatır (yalnız dururken)
            if (bekliyor && odcOrGerilim < 0.5f && simdi >= odcOrSegSonraki)
            {
                odcOrSegBas = simdi;
                odcOrSegBacak = odRastgele.Next(8);
                odcOrSegSonraki = simdi + 0.45f + 1.3f * OdcOrR();
                if (asili) OdcOrumcekDurt(0.005f);
            }
            float seg = Mathf.Sin(Mathf.PI * Mathf.Clamp01((simdi - odcOrSegBas) / 0.34f));

            var c = odcOrumcek;
            float pm = OdcOrPm;
            c.boy = OdcOrGovde;
            c.mod = odcOrMod;
            if (asili)
            {
                // sallanma davranışı: dipte beklerken hava akımı ipi ara ara iter (hep aynı yönde değil; söner, yeniden gelir)
                if (odcOrSallanir && bekliyor && odcOrQ > 0.08f && simdi >= odcOrRuzgarSonraki)
                {
                    odcOrRuzgarSonraki = simdi + OdcOrR(0.9f, 1.9f);
                    OdcOrumcekDurt(OdcOrR(0.07f, 0.15f), odcOrAciHiz >= 0f ? 1f : -1f);   // salınımın yönünde iter (büyütür)
                }
                // sarkaç (açı radyan): θ'' = −(g / L)·θ − (2·L' / L + sönüm)·θ' + hava. L ipin boyu (m), L' uzama hızı: ip uzarken
                // salınım küçülür (açısal momentum), kısalırken büyümesi sınırlı tutulur. Hava: dengeyi çok yavaş gezdiren zayıf kuvvet.
                float ipMetre = Mathf.Max(0.035f, odcOrQ);
                float ipHiz = dt > 1e-5f ? (odcOrQ - oncekiQ) / dt : 0f;
                float w2 = 9.81f / ipMetre;
                float surtunme = Mathf.Max(-0.5f, 2f * ipHiz / ipMetre) + (odcOrSallanir ? 0.32f : 0.55f);
                float havaDenge = 0.011f * (Mathf.PerlinNoise(simdi * 0.45f, 3.7f) - 0.5f) * 2f;
                int altAdim = Mathf.Clamp(Mathf.CeilToInt(dt / 0.008f), 1, 13);
                float h = dt / altAdim;
                for (int i = 0; i < altAdim; i++)
                {
                    odcOrAciHiz += (-w2 * (odcOrAci - havaDenge) - surtunme * odcOrAciHiz) * h;
                    odcOrAci += odcOrAciHiz * h;
                }
                odcOrAci = Mathf.Clamp(odcOrAci, -odcOrAciSinir, odcOrAciSinir);
                c.tutunma = new Vector2(odcOrTx * odcDg, odcOrTy * odcDy);
                c.ip = pm * odcOrQ;
                c.aci = odcOrAci * Mathf.Clamp01(odcOrQ / 0.057f);        // kenarın dibinde ip yok: sallanmaz
                c.iplikSayisi = 0;
                c.iplikCanli = false;
            }
            else
            {
                c.konum = konumEn * odcDg;
                // beklerken hafifçe sağa sola bakınır
                float bakin = bekliyor && odcOrBekleSure > 1.2f && odcOrGerilim < 0.5f
                    ? 0.30f * Mathf.Sin((simdi - (odcOrBekleBitis - odcOrBekleSure)) * 2.1f) * Mathf.Clamp01((odcOrBekleBitis - simdi) / 0.5f)
                    : 0f;
                c.bakis = odcOrBakis + bakin;
                c.ip = 0f;
                c.aci = 0f;
                // ağ örme: tamamlanan iplikler ve o an çekilen iplik
                if (odcOrDavranis == OdcOrAgOrme)
                {
                    int varilan = Mathf.Min(odcOrAdim, odcOrAgDugum);     // kaç tutunma noktasına varıldı
                    if (!odcOrKaciyor)
                    {
                        int adet = Mathf.Clamp(varilan - 1, 0, OdcOrIplikEnCok);
                        for (int i = 0; i < adet; i++)
                        {
                            c.iplikA[i] = odcOrYol[2 + i] * odcDg;
                            c.iplikB[i] = odcOrYol[3 + i] * odcDg;
                        }
                        c.iplikSayisi = adet;
                        c.iplikCanli = varilan >= 1 && varilan < odcOrAgDugum;
                        if (c.iplikCanli) c.iplikBas = odcOrYol[1 + varilan] * odcDg;
                    }
                    else c.iplikCanli = false;
                    c.iplikAlfa = 1f;
                }
                else
                {
                    c.iplikSayisi = 0;
                    c.iplikCanli = false;
                }
            }
            c.govdeVar = true;
            c.donus = Mathf.SmoothStep(0f, 1f, odcOrDonus);
            c.kivrim = odcOrKivrim;
            c.yuru = oran;
            c.faz = odcOrFaz;
            c.seg = seg;
            c.segBacak = odcOrSegBacak;
            c.isik = 1f - karanlik;
            c.zaman = simdi;
            c.MarkDirtyRepaint();
            ScOpak(c, 1f);   // kenarın arkasından çıkar / oraya girer: kırpan kutu gizler (saydamlık yok)
        }

        /// <summary>
        /// Örümceğin, ipinin ve ördüğü ipliklerin çizimi (Painter2D). Durumu GameUI yazar (OdcOrumcekYaz), sonra MarkDirtyRepaint.
        /// Öğe kırpan kutunun içinde bütün tuvali kaplar: koordinatlar tuval pikseli. mod 0: ipe asılı (tutunma noktası, ip boyu,
        /// sarkaç açısı); mod 1: duvarda (gövdenin yeri ve baktığı yön). Gövdenin kendi eksenleri: "ileri" başın baktığı yön,
        /// "yan" ona dik; ölçü birimi gövde uzunluğu (boy). Bacaklar sağ yan için tanımlı, sol yan aynalanır (duruş farkları Sapma'da).
        /// </summary>
        class OdcOrumcekCizim : VisualElement
        {
            /// <summary>0 ipe asılı, 1 duvarda.</summary>
            public int mod;
            /// <summary>İpe asılıyken: tutunma noktası (piksel), ipin boyu (piksel), sarkaç açısı (radyan).</summary>
            public Vector2 tutunma;
            public float ip, aci;
            /// <summary>Duvardayken: gövdenin yeri (piksel) ve baktığı yön (radyan; 0 sağa, +π/2 aşağı).</summary>
            public Vector2 konum;
            public float bakis;
            /// <summary>Gövde uzunluğu (piksel).</summary>
            public float boy = 8f;
            /// <summary>0 baş aşağı (iniş) … 1 baş yukarı (tırmanış); −0,3 bacaklar gergin … 0 açık … 1 toplanmış; yürüme gücü 0–1 ve fazı.</summary>
            public float donus, kivrim, yuru, faz;
            /// <summary>Tek bacağın oynaması 0–1 ve hangi bacak (0–7); 1 aydınlık … 0 karanlık; zaman (sn).</summary>
            public float seg, isik = 1f, zaman;
            public int segBacak;
            /// <summary>Gövde çizilsin mi (ağ örüp gittikten sonra yalnız iplikler kalır).</summary>
            public bool govdeVar = true;
            /// <summary>Ağ örerken bıraktığı iplikler (uçları piksel), saydamlıkları; o an çekilen ipliğin başı (ucu örümceğin arkası).</summary>
            public readonly Vector2[] iplikA = new Vector2[OdcOrIplikEnCok], iplikB = new Vector2[OdcOrIplikEnCok];
            public int iplikSayisi;
            public float iplikAlfa = 1f;
            public bool iplikCanli;
            public Vector2 iplikBas;

            // Sağ yanın dört bacağı (önden arkaya): kalça, ucun durduğu yer, parça boyları (uyluk, baldır, ayak), dizin yönü
            static readonly Vector2[] Kalca = { new Vector2(0.15f, 0.40f), new Vector2(0.18f, 0.31f), new Vector2(0.18f, 0.21f), new Vector2(0.15f, 0.12f) };
            static readonly Vector2[] Uc = { new Vector2(0.50f, 1.38f), new Vector2(1.10f, 0.80f), new Vector2(1.05f, -0.22f), new Vector2(0.62f, -1.08f) };
            static readonly float[] Uyluk = { 0.62f, 0.56f, 0.46f, 0.60f }, Baldir = { 0.60f, 0.52f, 0.42f, 0.56f }, Ayak = { 0.42f, 0.38f, 0.32f, 0.42f };
            static readonly float[] DizYon = { -1f, -1f, 1f, 1f };
            // Bacaktan bacağa fark (0–3 sağ, 4–7 sol): ucun kayması ve boy çarpanı (simetrik durmasın)
            static readonly Vector2[] Sapma =
            {
                new Vector2(0.06f, -0.05f), new Vector2(-0.07f, 0.09f), new Vector2(0.05f, 0.06f), new Vector2(-0.04f, -0.08f),
                new Vector2(-0.08f, 0.07f), new Vector2(0.09f, -0.06f), new Vector2(-0.05f, -0.09f), new Vector2(0.07f, 0.05f),
            };
            static readonly float[] BoyCarpan = { 1.03f, 0.96f, 1.05f, 0.98f, 0.97f, 1.04f, 0.95f, 1.02f };

            static readonly Color IpRenk = new Color(0.90f, 0.92f, 0.94f), IpParlak = new Color(1f, 1f, 0.98f);
            static readonly Color BacakRenk = new Color(0.135f, 0.10f, 0.08f), EklemRenk = new Color(0.36f, 0.27f, 0.19f);
            static readonly Color KarinRenk = new Color(0.165f, 0.12f, 0.095f), GogusRenk = new Color(0.24f, 0.175f, 0.13f);
            static readonly Color DesenRenk = new Color(0.50f, 0.38f, 0.26f, 0.62f), IsiltiRenk = new Color(1f, 0.95f, 0.86f);

            public OdcOrumcekCizim()
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("odc-orumcek");
                generateVisualContent += Ciz;
            }

            /// <summary>İki kemikli ters kinematik: kalça h, istenen uç t, kemik boyları a ve b. Dizin yeri döner; uc: erişilebilen uç.</summary>
            static Vector2 Diz(Vector2 h, Vector2 t, float a, float b, float yon, out Vector2 uc)
            {
                Vector2 d = t - h;
                float m = d.magnitude;
                Vector2 n = m > 1e-4f ? d / m : Vector2.up;
                float mm = Mathf.Clamp(m, Mathf.Abs(a - b) + 0.02f, a + b - 0.02f);
                uc = h + n * mm;
                float x = (a * a - b * b + mm * mm) / (2f * mm);
                float y = Mathf.Sqrt(Mathf.Max(0f, a * a - x * x));
                return h + n * x + new Vector2(-n.y, n.x) * (y * yon);
            }

            static void Elips(Painter2D p, Vector2 m, Vector2 a, Vector2 b, Color renk)
            {
                const int N = 16;
                p.fillColor = renk;
                p.BeginPath();
                for (int i = 0; i < N; i++)
                {
                    float q = i * (2f * Mathf.PI / N);
                    Vector2 v = m + a * Mathf.Cos(q) + b * Mathf.Sin(q);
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

            /// <summary>İpek: ince, yarı saydam çizgi; üstünde yavaşça yanıp sönen kısa parlak parçalar (ışığı yakalar).</summary>
            void Ipek(Painter2D p, Vector2 a, Vector2 b, float alfa, int tohum)
            {
                Vector2 d = b - a;
                float boyu = d.magnitude;
                if (boyu < 0.5f || alfa <= 0.003f) return;
                Vector2 yon = d / boyu;
                Cizgi(p, a, b, 1f, new Color(IpRenk.r, IpRenk.g, IpRenk.b, (0.16f + 0.12f * isik) * alfa));
                for (int j = 0; j < 3; j++)
                {
                    float yer = Mathf.Repeat(0.17f + 0.31f * j + 0.13f * tohum + 0.021f * zaman, 1f);
                    float s = Mathf.Sin(zaman * (0.8f + 0.17f * j) + j * 2.1f + tohum * 1.7f);
                    float ap = isik * 0.55f * Mathf.Max(0f, s) * Mathf.Max(0f, s) * Mathf.Sin(yer * Mathf.PI) * alfa;
                    if (ap < 0.02f) continue;
                    float yari = Mathf.Max(1.5f, 0.045f * boyu);
                    float u0 = Mathf.Max(0f, yer * boyu - yari), u1 = Mathf.Min(boyu, yer * boyu + yari);
                    Cizgi(p, a + yon * u0, a + yon * u1, 1f, new Color(IpParlak.r, IpParlak.g, IpParlak.b, ap));
                }
            }

            void Ciz(MeshGenerationContext mgc)
            {
                var r = contentRect;
                if (!(r.width > 4f) || !(r.height > 4f) || boy < 1f) return;
                var p = mgc.painter2D;
                p.lineCap = LineCap.Round;
                p.lineJoin = LineJoin.Round;
                float L = boy;
                bool asili = mod == 0;

                // ağ örerken bıraktığı iplikler (gövdenin altında)
                for (int i = 0; i < iplikSayisi && i < iplikA.Length; i++) Ipek(p, iplikA[i], iplikB[i], iplikAlfa, i + 3);
                if (!govdeVar) return;

                // toon denemesi (UiAlbumToon.cs): gövde düz, doygun renkler; gölge lacivert; parlaklık sert benek. Kapalıyken aynen.
                Color bacakR = OdToon.Duz(BacakRenk), eklemR = OdToon.Duz(EklemRenk), karinR = OdToon.Duz(KarinRenk);
                Color gogusR = OdToon.Duz(GogusRenk), desenR = OdToon.Duz(DesenRenk);

                Vector2 ileri, merkez;
                if (asili)
                {
                    // ip: tutunma noktasından aşağı, sarkaç açısıyla
                    Vector2 o = tutunma;
                    Vector2 yon = new Vector2(Mathf.Sin(aci), Mathf.Cos(aci));
                    Vector2 bag = o + yon * ip;   // ipin gövdeye bağlandığı yer
                    // gövdenin eksenleri: baş aşağıyken "ileri" ipin yönü; dönerken 180° çevrilir (hafif yalpa ile)
                    float cev = donus * Mathf.PI + 0.07f * Mathf.Sin(zaman * 0.83f) * (0.4f + 0.6f * Mathf.Max(0f, kivrim));
                    float cs = Mathf.Cos(cev), sn = Mathf.Sin(cev);
                    ileri = new Vector2(yon.x * cs - yon.y * sn, yon.x * sn + yon.y * cs);
                    // ip baş aşağıyken karnın ucundaki ağ memesine, baş yukarıyken göğsün önüne bağlı
                    float bagY = Mathf.Lerp(-0.72f, 0.50f, donus);
                    merkez = bag - ileri * (bagY * L);
                    if (ip > 0.5f) Ipek(p, o, bag, 1f, 0);
                }
                else
                {
                    ileri = new Vector2(Mathf.Cos(bakis), Mathf.Sin(bakis));
                    merkez = konum;
                }
                Vector2 yan = new Vector2(-ileri.y, ileri.x);
                Vector2 Y(Vector2 v) => merkez + yan * (v.x * L) + ileri * (v.y * L);

                // o an çekilen iplik: son tutunma noktasından karnın ucundaki ağ memesine
                if (!asili && iplikCanli) Ipek(p, iplikBas, Y(new Vector2(0f, -0.72f)), 1f, 1);

                // duvardaki gölge (ışık sağdan ve yukarıdan): gövdenin soluk, kaymış kopyası. İpteyken duvardan ~3 cm önde
                // (gölge uzakta ve soluk); duvarda yürürken dibinde (yakın ve biraz daha koyu)
                if (isik > 0.05f)
                {
                    Vector2 kay = asili ? new Vector2(-0.62f * L, 0.34f * L) : new Vector2(-0.16f * L, 0.11f * L);
                    Color gr = OdToon.Golge((asili ? 0.11f : 0.17f) * isik);
                    Elips(p, Y(new Vector2(0f, -0.30f)) + kay, yan * (0.36f * L), ileri * (0.47f * L), gr);
                    Elips(p, Y(new Vector2(0f, 0.27f)) + kay, yan * (0.26f * L), ileri * (0.31f * L), gr);
                    Elips(p, Y(new Vector2(0f, 0f)) + kay, yan * (0.85f * L), ileri * (0.95f * L), OdToon.Golge((asili ? 0.035f : 0.05f) * isik));
                }

                // bacaklar (gövdenin altında kalsın diye önce)
                float inis = asili ? 1f - donus : (iplikCanli ? 0.8f : 0f);   // arka bacak ipi salar (ipte inerken / ağ örerken)
                float tirman = asili ? donus : 0f;
                float adimX = asili ? 0.05f : 0.08f, adimY = asili ? 0.17f : 0.27f;
                for (int k = 0; k < 8; k++)
                {
                    int i = k & 3;
                    float taraf = k < 4 ? 1f : -1f;
                    float carpan = BoyCarpan[k];
                    float a = Uyluk[i] * carpan, b = (Baldir[i] + Ayak[i] * 0.92f) * carpan;
                    Vector2 h = Kalca[i];
                    Vector2 t = Uc[i] + Sapma[k];
                    // dururken bacaklarını gövdeye çeker; ürkünce (kivrim < 0) iyice açar
                    t = h + (t - h) * (1f - 0.30f * kivrim);
                    // yürüme: karşılıklı bacaklar sırayla (uç ileri geri, hafif yana)
                    float bf = faz + ((i & 1) == 0 ? 0f : Mathf.PI) + (taraf > 0f ? 0f : Mathf.PI);
                    t += new Vector2(adimX * Mathf.Cos(bf), adimY * Mathf.Sin(bf)) * yuru;
                    // hiç kıpırdamayan canlı olmaz: çok küçük oynama
                    t += new Vector2(Mathf.Sin(zaman * 1.3f + k * 1.9f), Mathf.Cos(zaman * 1.1f + k * 2.3f)) * 0.018f;
                    if (k == segBacak) t += new Vector2(0.10f, i < 2 ? 0.24f : -0.24f) * seg;
                    // inerken / ağ örerken sağ arka bacak ipi salar; tırmanırken ön bacaklar ipi sırayla tutar
                    if (k == 3)
                        t = Vector2.Lerp(t, new Vector2(0.03f, -1.22f + 0.09f * Mathf.Sin(faz * 2f)), inis * (0.55f + 0.45f * yuru));
                    if (i == 0)
                        t = Vector2.Lerp(t, new Vector2(0.04f, 1.02f + 0.30f * Mathf.Sin(faz + (taraf > 0f ? 0f : Mathf.PI))), tirman * (0.35f + 0.65f * yuru));
                    Vector2 diz = Diz(h, t, a, b, DizYon[i], out Vector2 uc);
                    // baldır ile ayak arasındaki bilek: dizle aynı yana hafif kırık
                    Vector2 alt = uc - diz;
                    float am = alt.magnitude;
                    Vector2 an = am > 1e-4f ? alt / am : Vector2.up;
                    Vector2 bilek = diz + alt * (Baldir[i] / (Baldir[i] + Ayak[i] * 0.92f)) + new Vector2(-an.y, an.x) * (0.10f * am * DizYon[i]);
                    if (taraf < 0f)
                    {
                        h.x = -h.x; diz.x = -diz.x; bilek.x = -bilek.x; uc.x = -uc.x;
                    }
                    Vector2 ph = Y(h), pd = Y(diz), pb = Y(bilek), pu = Y(uc);
                    Cizgi(p, ph, pd, Mathf.Max(1f, 0.15f * L), bacakR);
                    Cizgi(p, pd, pb, Mathf.Max(0.9f, 0.11f * L), bacakR);
                    Cizgi(p, pb, pu, Mathf.Max(0.8f, 0.075f * L), bacakR);
                    if (L >= 8f)
                    {
                        // eklemlerde açık renk halka (iri çizimde)
                        Elips(p, pd, yan * (0.075f * L), ileri * (0.075f * L), eklemR);
                    }
                }

                // çeneler (pedipalp): başın önünde iki kısa çıkıntı
                for (int s = -1; s <= 1; s += 2)
                    Cizgi(p, Y(new Vector2(0.07f * s, 0.50f)), Y(new Vector2(0.10f * s, 0.66f + 0.03f * Mathf.Sin(zaman * 2.3f + s))), Mathf.Max(0.9f, 0.09f * L), bacakR);

                // karın (iri, arkada) ve baş-göğüs (küçük, önde)
                Elips(p, Y(new Vector2(0f, -0.30f)), yan * (0.31f * L), ileri * (0.42f * L), karinR);
                Elips(p, Y(new Vector2(0f, 0.27f)), yan * (0.215f * L), ileri * (0.265f * L), gogusR);
                // karındaki desen: ortada açık renk uzun leke ve iki benek
                Elips(p, Y(new Vector2(0f, -0.26f)), yan * (0.075f * L), ileri * (0.24f * L), desenR);
                if (L >= 8f)
                {
                    Elips(p, Y(new Vector2(0.14f, -0.40f)), yan * (0.05f * L), ileri * (0.07f * L), desenR);
                    Elips(p, Y(new Vector2(-0.14f, -0.40f)), yan * (0.05f * L), ileri * (0.07f * L), desenR);
                }
                // ışıkta karnın üstünde küçük, yumuşak parlaklık (ekranda hep sol üstte: ışık yukarıdan)
                if (isik > 0.05f)
                {
                    Vector2 km = Y(new Vector2(0f, -0.30f)) + new Vector2(-0.10f * L, -0.13f * L);
                    Elips(p, km, new Vector2(0.11f * L, 0f), new Vector2(0f, 0.08f * L), new Color(IsiltiRenk.r, IsiltiRenk.g, IsiltiRenk.b, (OdToon.Acik ? 0.62f : 0.20f) * isik));
                }
            }
        }
    }
}
