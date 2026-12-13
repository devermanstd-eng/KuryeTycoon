using System;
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
    ///  • Çoğu geçişte bir uçtan (kovanın yanı) ötekine (rafın dibi) hızla koşar: koşu döngüsünün karesi kat ettiği yola
    ///    bağlıdır (ayaklar kaymaz), sola koşarken kare aynalanır.
    ///  • Çok seyrek (ortalama sekiz geçişte bir, rastgele) yolun ortalarında durur, başını ekrana çevirir, 1–2 sn bıyıklarını
    ///    oynatıp koklar, sonra başını çevirip kaçmaya devam eder.
    /// Alt tuvalde durur (karartmanın altında): ışık kapalıyken sahneyle birlikte kararır. 40–100 sn'de bir geçer (ekran
    /// açıldıktan 25–55 sn sonra ilki). fare.png henüz üretilmemişse eski basit gölge çizilir (UiAlbumCanli.cs > OdcFareYaz).
    /// Düşük grafik kalitesinde fare yok.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Bir geçişin koşu süresi (sn; duraklama hariç) ve koşu döngüsünün bir turunda alınan yol (m).</summary>
        const float OdcFareKosuSure = 2.3f, OdcFareAdim = 0.105f;

        VisualElement odcFareKare, odcFareResim;
        int odcFareYazilanKare = -1;
        float odcFareKareG, odcFareKareY, odcFareDur, odcFareBakisSure;
        bool odcFareBakar;

        /// <summary>OdcKur'dan: atlas ve düzeni varsa kare oynatıcıyı kurar (kırpan kutu ve içinde bütün atlas). Yoksa false.</summary>
        bool OdcFareKur(OdcYerler y)
        {
            odcFareKare = odcFareResim = null;
            odcFareYazilanKare = -1;
            if (y == null || y.fare == null || !y.fare.Gecerli || odcAlt == null) return false;
            var doku = OdulDuvariYerlesim.Doku("fare");
            if (doku == null) return false;
            odcFareKare = U.Gecirgen(odcAlt, "odc-fare-kare");
            odcFareResim = U.Gecirgen(odcFareKare, "odc-fare-resim");
            OdResim(odcFareResim, doku);
            return true;
        }

        /// <summary>OdcOlcekle'den: karenin ekrandaki boyu (karenin eni metre × o derinlikteki ölçek).</summary>
        void OdcFareYerles(float dg)
        {
            if (odcFareKare == null || odcYer == null) return;
            var f = odcYer.fare;
            float pm = odcYer.fareSol.m * dg;
            odcFareKareG = Mathf.Max(36f, Mathf.Round(f.en * pm));
            odcFareKareY = odcFareKareG * 0.5f;
            odcFareKare.style.width = odcFareKareG;
            odcFareKare.style.height = odcFareKareY;
            odcFareResim.style.width = odcFareKareG * f.sutun;
            odcFareResim.style.height = odcFareKareY * f.satir;
            odcFareYazilanKare = -1;
        }

        /// <summary>Atlasın k. karesini gösterir (yalnız değişince yazar).</summary>
        void OdcFareKareYaz(int k)
        {
            if (k == odcFareYazilanKare) return;
            odcFareYazilanKare = k;
            var f = odcYer.fare;
            odcFareResim.style.left = -(k % f.sutun) * odcFareKareG;
            odcFareResim.style.top = -(k / f.sutun) * odcFareKareY;
        }

        /// <summary>Her adımda: geçişi başlatır / ilerletir, kareyi ve yeri yazar.</summary>
        void OdcFareKareliYaz(float simdi)
        {
            if (odcFareKare == null || odcYer == null || odcFareKareG < 1f) return;
            var f = odcYer.fare;
            if (simdi >= odcFareSonraki)
            {
                odcFareSonraki = simdi + 40f + (float)odRastgele.NextDouble() * 60f;
                odcFareBas = simdi;
                odcFareYon = odRastgele.Next(2) == 0 ? 1f : -1f;
                odcFareBakar = f.bakis >= 2 && odRastgele.Next(8) == 0;   // çok seyrek: durup ekrana bakar
                odcFareDur = 0.40f + 0.20f * (float)odRastgele.NextDouble();
                odcFareBakisSure = 1.1f + 0.9f * (float)odRastgele.NextDouble();
            }
            // duraklama: başını çevirir (0,18 sn), bakar / koklar, başını geri çevirir (0,14 sn)
            const float Don = 0.18f, Geri = 0.14f;
            float durakBas = odcFareDur * OdcFareKosuSure;
            float durak = odcFareBakar ? Don + odcFareBakisSure + Geri : 0f;
            float toplam = OdcFareKosuSure + durak;
            float t = simdi - odcFareBas;
            if (t < 0f || t >= toplam) { AmcGizle(odcFareKare); return; }

            float u;       // yolun kesri (0–1)
            int kare;
            var a = odcYer.fareSol;
            var b = odcYer.fareSag;
            float yolMetre = Mathf.Abs(b.x - a.x) * odcDg / Mathf.Max(1f, a.m * odcDg);
            if (odcFareBakar && t >= durakBas && t < durakBas + durak)
            {
                u = odcFareDur;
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
                u = Mathf.Clamp01(tk / OdcFareKosuSure);
                kare = (int)(u * yolMetre / OdcFareAdim * f.kosu) % f.kosu;
            }
            float uu = odcFareYon < 0f ? 1f - u : u;
            OdcFareKareYaz(kare);
            // gövdenin karedeki yeri: sağa bakarken soldan 'orta'; aynalanınca sağdan
            float govde = odcFareYon > 0f ? f.orta : 1f - f.orta;
            odcFareKare.style.translate = new Translate(Mathf.Lerp(a.x, b.x, uu) * odcDg - govde * odcFareKareG,
                Mathf.Lerp(a.y, b.y, uu) * odcDy - f.taban * odcFareKareY);
            odcFareKare.style.scale = new Scale(new Vector3(odcFareYon, 1f, 1f));
            ScOpak(odcFareKare, Mathf.Clamp01(t * 7f) * Mathf.Clamp01((toplam - t) * 7f));   // kovanın / rafın arkasından çıkar, girer
        }

        /// <summary>Bakış karelerinin sırası (bakış pozlarının numarası: 1 bakıyor, 2 ve 3 koklarken).</summary>
        static readonly int[] OdcFareBakisSira = { 1, 1, 2, 1, 3, 1, 1, 2, 3, 1 };
    }
}
