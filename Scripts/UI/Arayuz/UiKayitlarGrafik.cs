using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kayıt kartındaki mini sütun grafiğin çizimi (Painter2D): son günlerin günlük net kârı. Kâr eden gün yukarı (para yeşili),
    /// zarar eden gün aşağı (damga kırmızısı); ortada ince mürekkep sıfır çizgisi. Kâğıt kartın mürekkep renkleriyle çizilir
    /// (KayitlarSahne.uss'teki "para" / "eksi" satırlarıyla aynı tonlar), el çizimi taklidi yok: düz, temiz sütunlar.
    /// Veri yoksa (yeni kurulmuş şirket, gün sonu görmemiş kayıt, geçmişi yazılmamış eski kayıt) yalnız soluk taban çizgisi ve
    /// gün çentikleri çizilir. Fare bir sütunun üstündeyken o sütun vurgulanır ve vurguDegisti çağrılır (başlık o günü yazar).
    /// </summary>
    public class KygGrafikEl : VisualElement
    {
        /// <summary>Az günlük kayıtta sütunlar dev gibi olmasın: en az bu kadar sütun yeri ayrılır (veri soldan dizilir).</summary>
        public const int EnAzYer = 7;

        static readonly Color Arti = new Color(0.11f, 0.36f, 0.20f, 0.84f), Eksi = new Color(0.675f, 0.172f, 0.125f, 0.84f),
                              Murekkep = new Color(0.17f, 0.15f, 0.13f, 1f);
        /// <summary>Toon (KayitlarSahneGorselleri.Toon): düz, doygun renkler (yarı saydam mürekkep yerine); mürekkep lacivert.</summary>
        static readonly Color ArtiToon = new Color(0.10f, 0.58f, 0.32f, 1f), EksiToon = new Color(0.88f, 0.27f, 0.21f, 1f),
                              MurekkepToon = new Color(0.14f, 0.10f, 0.23f, 1f);

        readonly List<float> degerler = new List<float>();
        int vurgu = -1;
        public Action<int> vurguDegisti;

        public KygGrafikEl()
        {
            AddToClassList("kyg-cizim");
            pickingMode = PickingMode.Position;
            generateVisualContent += Ciz;
            RegisterCallback<PointerMoveEvent>(e => VurguAyarla(Sira(e.localPosition.x)));
            RegisterCallback<PointerLeaveEvent>(_ => VurguAyarla(-1));
        }

        public void Ayarla(IList<float> yeni)
        {
            degerler.Clear();
            if (yeni != null) degerler.AddRange(yeni);
            vurgu = -1;
            MarkDirtyRepaint();
        }

        int Yer => Mathf.Max(degerler.Count, EnAzYer);

        int Sira(float x)
        {
            float g = contentRect.width;
            if (degerler.Count == 0 || !(g > 1f)) return -1;
            int i = Mathf.FloorToInt((x - contentRect.xMin) / (g / Yer));
            return i >= 0 && i < degerler.Count ? i : -1;
        }

        void VurguAyarla(int i)
        {
            if (i == vurgu) return;
            vurgu = i;
            MarkDirtyRepaint();
            vurguDegisti?.Invoke(i);
        }

        static void Kutu(Painter2D p, float x0, float y0, float x1, float y1, Color c)
        {
            p.fillColor = c;
            p.BeginPath();
            p.MoveTo(new Vector2(x0, y0));
            p.LineTo(new Vector2(x1, y0));
            p.LineTo(new Vector2(x1, y1));
            p.LineTo(new Vector2(x0, y1));
            p.ClosePath();
            p.Fill();
        }

        void Ciz(MeshGenerationContext mgc)
        {
            var r = contentRect;
            if (!(r.width > 8f) || !(r.height > 8f)) return;
            var p = mgc.painter2D;
            bool toon = KayitlarSahneGorselleri.Toon;
            Color arti = toon ? ArtiToon : Arti, eksi = toon ? EksiToon : Eksi, murekkep = toon ? MurekkepToon : Murekkep;
            int n = degerler.Count, yer = Yer;
            float bw = r.width / yer;
            float ust = r.yMin + 2f, alt = r.yMax - 2f;

            float enCok = 0f, enAz = 0f;
            for (int i = 0; i < n; i++) { enCok = Mathf.Max(enCok, degerler[i]); enAz = Mathf.Min(enAz, degerler[i]); }
            float aralik = enCok - enAz;
            // sıfır çizgisinin yeri: artı ve eksi tarafın payına göre (hepsi artıysa altta, hepsi eksiyse üstte)
            float sifir = aralik > 0f ? Mathf.Lerp(ust, alt, enCok / aralik) : alt;
            sifir = Mathf.Round(sifir);

            // gün çentikleri (taban çizgisinin altında, soluk): her sütun yerinin ortası
            Color soluk = new Color(murekkep.r, murekkep.g, murekkep.b, 0.16f);
            if (n == 0)
                for (int i = 0; i < yer; i++)
                {
                    float cx = r.xMin + (i + 0.5f) * bw;
                    Kutu(p, cx - 0.5f, sifir - 3f, cx + 0.5f, sifir, soluk);
                }

            if (n > 0 && aralik > 0f)
            {
                float olcek = (alt - ust) / aralik;
                float bosluk = Mathf.Clamp(bw * 0.22f, 1f, 5f);
                for (int i = 0; i < n; i++)
                {
                    float v = degerler[i];
                    float x0 = r.xMin + i * bw + bosluk * 0.5f, x1 = r.xMin + (i + 1) * bw - bosluk * 0.5f;
                    if (i == vurgu) Kutu(p, r.xMin + i * bw, r.yMin, r.xMin + (i + 1) * bw, r.yMax, new Color(murekkep.r, murekkep.g, murekkep.b, 0.07f));
                    float h = Mathf.Max(1.5f, Mathf.Abs(v) * olcek);
                    var c = v >= 0f ? arti : eksi;
                    if (v == 0f) c = new Color(murekkep.r, murekkep.g, murekkep.b, 0.40f);
                    if (vurgu >= 0 && vurgu != i) c.a *= 0.55f;
                    else if (vurgu < 0 && i < n - 1) c.a *= toon ? 0.80f : 0.86f;   // son gün biraz daha koyu: göz oraya gider
                    if (v >= 0f) Kutu(p, x0, sifir - h, x1, sifir, c);
                    else Kutu(p, x0, sifir, x1, sifir + h, c);
                }
            }

            // sıfır / taban çizgisi
            Kutu(p, r.xMin, sifir - 0.5f, r.xMax, sifir + 0.5f, new Color(murekkep.r, murekkep.g, murekkep.b, n > 0 ? 0.42f : 0.26f));
        }
    }

    /// <summary>
    /// Kayıtlı oyunlar ekranı: dolu yuvanın kartındaki mini istatistik grafiği (UiKayitlarSahne.cs > KysKartlar çağırır).
    /// Veri kayıt dosyasının kendi gün geçmişinden (SaveData.history: StatsHistory'nin gün kayıtları, her gün sonunda bir satır;
    /// net = o günün net kârı) okunur; kart zaten slotSaves'teki kayıttan kurulduğu için ek okuma ya da kayda yeni alan yok.
    /// Son KygGun günün net kârı sütun olarak çizilir; başlıkta kaç gün olduğu ve toplamı, altında ilk ve son günün numarası.
    /// Fare bir sütunun üstündeyken başlık o günü ve o günün net kârını yazar. Geçmişi olmayan kayıtta (ilk gün sonu gelmemiş,
    /// ya da geçmişi yazılmamış eski kayıt) boş taban çizgisi ve kısa bir not. Görünüm: KayitlarSahne.uss ("kyg-").
    /// Kâğıda sığmazsa (küçük pencere, tecrübe satırı ve silme sorusu birlikte) grafik görünmez olur; yerleşim değişmez.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Grafikte en çok kaç gün (son günler).</summary>
        const int KygGun = 14;
        /// <summary>Grafik bu boydan (tasarım px) kısa kalırsa gizlenir: yarım çizilmiş sütun yerine boş kâğıt.</summary>
        const float KygEnAzBoy = 60f;

        static string KygIsaretli(long v) => (v > 0 ? "+" : "") + Ft(v);   // dil:yok

        /// <summary>Kartın gövdesine (bilgi satırlarının altına) mini grafiği kurar.</summary>
        void KygKur(VisualElement govde, SaveData sd)
        {
            if (govde == null || sd == null) return;
            var gunler = new List<DayRecord>();
            if (sd.history != null)
                for (int i = Mathf.Max(0, sd.history.Count - KygGun); i < sd.history.Count; i++)
                    if (sd.history[i] != null) gunler.Add(sd.history[i]);
            int n = gunler.Count;

            var kok = U.Gecirgen(govde, "kyg");
            var ust = U.Gecirgen(kok, "kyg-ust");
            var baslik = U.Yazi(ust, "", "kyg-baslik");
            // başlık boş yeri doldursun ve kesilmesin ("Son 4 gün · günlük net k…" diye üç noktayla kesiliyordu)
            baslik.style.flexGrow = 1;
            baslik.style.flexShrink = 1;
            baslik.style.letterSpacing = 0f;
            baslik.style.overflow = Overflow.Visible;
            baslik.style.textOverflow = TextOverflow.Clip;
            var toplam = U.Kalin(ust, "", "kyg-toplam");
            var cizim = new KygGrafikEl();
            kok.Add(cizim);
            var eksen = U.Gecirgen(kok, "kyg-eksen");
            var ilk = U.Yazi(eksen, "", "kyg-eksen-yazi");
            var son = U.Yazi(eksen, "", "kyg-eksen-yazi");

            if (n == 0)
            {
                baslik.text = Dil.L("Henüz kapanmış gün yok");
                cizim.Ayarla(null);
            }
            else
            {
                long net = 0;
                var degerler = new List<float>(n);
                foreach (var g in gunler) { net += g.net; degerler.Add(g.net); }
                string baslikYazi = Dil.F("Son {0} gün · günlük net kâr", n);
                string toplamYazi = KygIsaretli(net);
                Action<int> yaz = i =>
                {
                    bool gun = i >= 0 && i < gunler.Count;
                    long v = gun ? gunler[i].net : net;
                    baslik.text = gun ? Dil.F("{0}. gün", gunler[i].companyDay) : baslikYazi;
                    toplam.text = gun ? KygIsaretli(v) : toplamYazi;
                    toplam.EnableInClassList("eksi", v < 0);
                };
                yaz(-1);
                cizim.Ayarla(degerler);
                cizim.vurguDegisti = yaz;
                // eksen: ilk ve son günün numarası (az günde sütunlar soldan dizilir: sağ uçta gün yok, yalnız ilk gün yazılır)
                ilk.text = Dil.F("{0}. gün", gunler[0].companyDay);
                if (n >= KygGrafikEl.EnAzYer) son.text = Dil.F("{0}. gün", gunler[n - 1].companyDay);
            }

            // kâğıda sığmayıp ezilirse gizle (görünürlük: yerleşimi değiştirmez, döngüye girmez)
            kok.RegisterCallback<GeometryChangedEvent>(e =>
                kok.style.visibility = e.newRect.height >= KygEnAzBoy ? Visibility.Visible : Visibility.Hidden);
        }
    }
}
