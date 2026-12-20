using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// fare.png atlasının düzeni (Tools/Blender/odul_duvari.py > render_fare; canli.json > fare): önce 'kosu' karelik koşu döngüsü,
    /// sonra 'bakis' karelik durup bakma pozları (0 başını çevirirken, 1 bakıyor, 2 ve 3 koklarken); 'sutun' × 'satir' kare.
    /// en: karenin sahnedeki eni (m; boyu yarısı). taban: karede farenin zemine bastığı çizgi (üstten kesir), orta: gövdesinin
    /// yatay yeri (soldan kesir; fare sağa bakar).
    /// </summary>
    [Serializable]
    public class OdcFareYer
    {
        public int kosu, bakis, sutun, satir;
        public float en, taban, orta;
        public bool Gecerli => kosu > 0 && sutun > 0 && satir > 0 && en > 0.01f;
    }

    /// <summary>
    /// Ödül duvarının süpürgeliğinin dibinden geçen ev faresi (UiAlbumCanli.cs'in parçası; "Odc"). Fare Blender'da gerçek bir
    /// model olarak kurulup farklı pozlarda küçük karelere çizilir (fare.png: gri-kahve tüy, pembe kulak ve kuyruk, bıyıklar,
    /// parlak gözler, zemindeki gölgesi); burada kareler sırayla oynatılır:
    ///  • Sahnenin bir kenarının DIŞINDAN girer, duvar dibinden koşar, öteki kenarın dışına çıkana kadar görünür (yaklaşık
    ///    1,9 m/sn). Yolda soldaki kolilerin, süpürgenin ve kovanın, sağda rafın ön dikmesinin ve alt tablasının ARKASINDAN
    ///    geçer: sahnenin o şeridinde fareden önde duran eşyaların kopyası (fare_on.png; lamba yanarken üstüne
    ///    fare_on_isik_&lt;sayfa&gt;.png) farenin üstüne konur (yalnız fare geçerken görünür; arka planla piksel piksel aynı).
    ///    Koşu döngüsünün karesi kat ettiği yola bağlıdır (ayaklar kaymaz), sola koşarken kare aynalanır.
    ///  • Seyrek (ortalama altı geçişte bir, rastgele) açık zeminde bir yerde durur, başını ekrana çevirir, 1–2 sn bıyıklarını
    ///    oynatıp koklar, sonra başını çevirip kaçmaya devam eder.
    /// Eskiden yol kovanın sağında başlayıp rafın solunda bitiyordu: fare açık zeminde bir anda belirip bir anda kayboluyordu;
    /// ayrıca ~30 kare / sn'lik adımla koştuğu için kesik kesik görünüyordu. Şimdi koşarken her karede ilerler. Kırpan kutu
    /// aynalanmaz (eksi ölçekli kutunun kırpması güvenilmez): sola koşarken içteki atlas aynalanır.
    /// Alt tuvalde durur (karartmanın altında): ışık kapalıyken sahneyle birlikte kararır. 40–100 sn'de bir geçer (ekran
    /// açıldıktan 25–55 sn sonra ilki). Örtme yaması (fare_on.png) henüz üretilmemişse eski kısa yolu koşar (açık zeminin iki
    /// ucu arasında; uçlarda saydamlaşarak). fare.png hiç yoksa eski basit gölge çizilir (UiAlbumCanli.cs > OdcFareYaz).
    /// Düşük grafik kalitesinde fare yok. Çok seyrek (geçişlerin ~1/12'si) fare gittikten sonra girdiği kenardan onu kovalayan
    /// kedinin kuyruğu görünür (UiAlbumKedi.cs).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Koşu hızı (m / sn) ve koşu döngüsünün bir turunda alınan yol (m).</summary>
        const float OdcFareHiz = 1.9f, OdcFareAdim = 0.105f;

        VisualElement odcFareKare, odcFareResim, odcFareOn;
        /// <summary>Örtme yamasının üstündeki ışık katmanları (sayfa numarasıyla): lamba yanarken öndeki eşyalar da aydınlanır.</summary>
        readonly List<KeyValuePair<int, VisualElement>> odcFareOnIsiklar = new List<KeyValuePair<int, VisualElement>>();
        int odcFareYazilanKare = -1;
        float odcFareKareG, odcFareKareY, odcFareDurX, odcFareBakisSure, odcFareYazilanYon;
        bool odcFareBakar, odcFareAktif;

        /// <summary>OdcKur'dan: atlas ve düzeni varsa kare oynatıcıyı kurar (kırpan kutu ve içinde bütün atlas). Yoksa false.</summary>
        bool OdcFareKur(OdcYerler y)
        {
            odcFareKare = odcFareResim = odcFareOn = null;
            odcFareOnIsiklar.Clear();
            odcFareYazilanKare = -1;
            odcFareYazilanYon = 0f;
            odcFareAktif = false;
            if (y == null || y.fare == null || !y.fare.Gecerli || odcAlt == null) return false;
            var doku = OdulDuvariYerlesim.Doku("fare");
            if (doku == null) return false;
            // sahneyi kaplayan kırpan kutu: sahne ekrandan darsa (kenarda koyu boşluk) fare sahnenin dışında görünmez
            var kirp = U.Gecirgen(odcAlt, "odc-fare-kirp");
            odcFareKare = U.Gecirgen(kirp, "odc-fare-kare");
            odcFareResim = U.Gecirgen(odcFareKare, "odc-fare-resim");
            OdResim(odcFareResim, doku);
            // farenin önündeki eşyalar (fareden SONRA eklenir: üstünde çizilir); yama yoksa fare eski kısa yolu koşar
            var onDoku = y.fareOn != null && y.fareOn.Gecerli ? OdulDuvariYerlesim.Doku("fare_on") : null;
            if (onDoku != null)
            {
                odcFareOn = U.Gecirgen(odcAlt, "odc-yama", "odc-sonuk");
                OdResim(odcFareOn, onDoku);
                foreach (var i in odIsiklar)
                {
                    var isikDoku = OdulDuvariYerlesim.Doku("fare_on_isik_" + i.s.ToString(CultureInfo.InvariantCulture));
                    if (isikDoku == null) continue;
                    var e = U.Gecirgen(odcFareOn, "odc-fare-on-isik");
                    OdResim(e, isikDoku);
                    odcFareOnIsiklar.Add(new KeyValuePair<int, VisualElement>(i.s, e));
                }
            }
            return true;
        }

        /// <summary>OdcOlcekle'den: karenin ekrandaki boyu (karenin eni metre × o derinlikteki ölçek; çift sayı: yarısı tam piksel).</summary>
        void OdcFareYerles(float dg)
        {
            if (odcFareKare == null || odcYer == null) return;
            var f = odcYer.fare;
            float pm = odcYer.fareSol.m * dg;
            odcFareKareG = Mathf.Max(36f, 2f * Mathf.Round(f.en * pm * 0.5f));
            odcFareKareY = odcFareKareG * 0.5f;
            odcFareKare.style.width = odcFareKareG;
            odcFareKare.style.height = odcFareKareY;
            odcFareResim.style.width = odcFareKareG * f.sutun;
            odcFareResim.style.height = odcFareKareY * f.satir;
            odcFareYazilanKare = -1;
        }

        /// <summary>
        /// Atlasın k. karesini gösterir (yalnız değişince yazar). yon &lt; 0: atlasın bütünü yatayda aynalanır (kırpan kutu değil);
        /// aynalanmış atlasta c. sütun sağdan c. sırada durur.
        /// </summary>
        void OdcFareKareYaz(int k, float yon)
        {
            if (k == odcFareYazilanKare && yon == odcFareYazilanYon) return;
            var f = odcYer.fare;
            if (yon != odcFareYazilanYon) odcFareResim.style.scale = new Scale(new Vector3(yon < 0f ? -1f : 1f, 1f, 1f));
            odcFareYazilanKare = k;
            odcFareYazilanYon = yon;
            int sutun = k % f.sutun;
            if (yon < 0f) sutun = f.sutun - 1 - sutun;
            odcFareResim.style.left = -sutun * odcFareKareG;
            odcFareResim.style.top = -(k / f.sutun) * odcFareKareY;
        }

        /// <summary>Geçiş bitti (ya da ekran yeniden kuruldu): fare ve önündeki yama gizlenir.</summary>
        void OdcFareBitir()
        {
            odcFareAktif = false;
            if (odcFareKare != null) AmcGizle(odcFareKare);
            if (odcFareOn != null) AmcGizle(odcFareOn);
        }

        /// <summary>Geçiş sürerken her kare, beklerken seyrek adımda: geçişi başlatır / ilerletir, kareyi ve yeri yazar.</summary>
        void OdcFareKareliYaz(float simdi)
        {
            if (odcFareKare == null || odcYer == null || odcFareKareG < 1f || odcDg < 2f) return;
            var f = odcYer.fare;
            var a = odcYer.fareSol;
            var b = odcYer.fareSag;
            if (simdi >= odcFareSonraki)
            {
                odcFareSonraki = simdi + 40f + (float)odRastgele.NextDouble() * 60f;
                odcFareBas = simdi;
                odcFareYon = odRastgele.Next(2) == 0 ? 1f : -1f;
                odcFareBakar = f.bakis >= 2 && odRastgele.Next(6) == 0;   // seyrek: durup ekrana bakar
                // durduğu yer: açık zeminde (kovayla raf arasında, uçlardan biraz içeride); sahnede 0–1
                odcFareDurX = Mathf.Lerp(a.x, b.x, 0.22f + 0.56f * (float)odRastgele.NextDouble());
                odcFareBakisSure = 1.1f + 0.9f * (float)odRastgele.NextDouble();
                odcFareAktif = true;
                OdcKediZarAt();   // çok seyrek: bu geçişin ardından kedi de görünür (UiAlbumKedi.cs)
            }
            if (!odcFareAktif) return;

            float pm = Mathf.Max(1f, a.m * odcDg);            // o derinlikte 1 m kaç piksel
            bool tamYol = odcFareOn != null;                  // örtme yaması var: sahnenin kenarından kenarına
            // gövdenin yolu (tuval pikseli): tam yolda kare iki uçta da bütünüyle sahnenin dışında
            float xSol = tamYol ? -odcFareKareG : a.x * odcDg, xSag = tamYol ? odcDg + odcFareKareG : b.x * odcDg;
            float yol = Mathf.Max(1f, xSag - xSol);
            float kosuSure = yol / pm / OdcFareHiz;
            // duraklama: başını çevirir (0,18 sn), bakar / koklar, başını geri çevirir (0,14 sn)
            const float Don = 0.18f, Geri = 0.14f;
            float durYol = Mathf.Clamp(odcFareYon > 0f ? odcFareDurX * odcDg - xSol : xSag - odcFareDurX * odcDg, 0f, yol);
            float durakBas = durYol / pm / OdcFareHiz;
            float durak = odcFareBakar ? Don + odcFareBakisSure + Geri : 0f;
            float toplam = kosuSure + durak;
            float t = simdi - odcFareBas;
            if (t < 0f || t >= toplam)
            {
                OdcFareBitir();
                if (t >= toplam) OdcKediFareGecti(simdi, odcFareYon);   // fare gitti: zar tuttuysa peşindeki kedi kenarda belirir
                return;
            }

            float s;       // kat edilen yol (piksel)
            int kare;
            if (odcFareBakar && t >= durakBas && t < durakBas + durak)
            {
                s = durYol;
                float d = t - durakBas;
                if (d < Don || d >= Don + odcFareBakisSure) kare = f.kosu;                       // başı yarı dönük
                else
                {
                    // bakar; arada koklar (bıyıklar ve burun oynar): 0,15 sn'lik adımlarla bak – kokla – bak – kokla (öteki yana)
                    int adim = (int)((d - Don) / 0.15f);
                    int[] sira = OdcFareBakisSira;
                    kare = f.kosu + Mathf.Min(f.bakis - 1, sira[adim % sira.Length]);
                }
            }
            else
            {
                float tk = t < durakBas || !odcFareBakar ? t : t - durak;
                s = Mathf.Clamp(tk * OdcFareHiz * pm, 0f, yol);
                kare = (int)(s / pm / OdcFareAdim * f.kosu) % f.kosu;
            }
            float x = odcFareYon > 0f ? xSol + s : xSag - s;
            float yer = Mathf.InverseLerp(a.x * odcDg, b.x * odcDg, x);   // zemin çizgisinin yüksekliği (iki uç aynı derinlikte)
            OdcFareKareYaz(kare, odcFareYon);
            // gövdenin karedeki yeri: sağa bakarken soldan 'orta'; aynalanınca sağdan
            float govde = odcFareYon > 0f ? f.orta : 1f - f.orta;
            odcFareKare.style.translate = new Translate(Mathf.Round(x - govde * odcFareKareG),
                Mathf.Round(Mathf.LerpUnclamped(a.y, b.y, yer) * odcDy - f.taban * odcFareKareY));
            // tam yolda sahnenin dışından girer / çıkar: saydamlaşma yok. Kısa yolda (yama yok) uçlarda belirir / kaybolur.
            ScOpak(odcFareKare, tamYol ? 1f : Mathf.Clamp01(t * 7f) * Mathf.Clamp01((toplam - t) * 7f));
            if (odcFareOn != null)
            {
                ScOpak(odcFareOn, 1f);
                OdcFareOnIsikYaz();
            }
        }

        /// <summary>Örtme yamasının ışık katmanları: sayfa lambasının o anki parlaklığıyla (arka plandaki ışık katmanıyla aynı).</summary>
        void OdcFareOnIsikYaz()
        {
            for (int i = 0; i < odcFareOnIsiklar.Count; i++)
                ScOpak(odcFareOnIsiklar[i].Value, OdSayfaSeviye(odcFareOnIsiklar[i].Key));
        }

        /// <summary>Bakış karelerinin sırası (bakış pozlarının numarası: 1 bakıyor, 2 ve 3 koklarken).</summary>
        static readonly int[] OdcFareBakisSira = { 1, 1, 2, 1, 3, 1, 1, 2, 3, 1 };
    }
}
