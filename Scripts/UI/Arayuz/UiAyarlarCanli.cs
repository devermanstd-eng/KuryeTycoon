using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinde hareketli katmanların tutunduğu yerler (Tools/Blender/ayarlar_sahne.py > ays_canli). Kutular ve
    /// noktalar resimde 0–1: floresan tüpü, kupanın ağzı, çoklu prizin ışıklı düğmesi, televizyonun güç ışığı ve ekranı,
    /// sigorta kutusunun penceresi, radyonun kadranı ve hoparlörünün üstü, fotoğraf makinesinin objektifi ve üstü, kürenin
    /// merkezi, katlı haritanın yüzü.
    /// </summary>
    [Serializable]
    public class AycYerler
    {
        public KsAlan floresan, kadran, tvEkran, harita;
        public ScNokta kupa, prizDugme, tvIsik, sigorta, radyo, objektif, flas, kure;
    }

    /// <summary>yerlesim.json'un yalnız "canli" bölümü (dosyanın gerisini UiAyarlarSahne.cs > AyarlarSahneYerlesim okur).</summary>
    [Serializable]
    public class AycDosya
    {
        public AycYerler canli;

        /// <summary>Okur; dosya ya da "canli" bölümü yoksa null (ekran çalışır, yalnız sahne hareketsiz kalır).</summary>
        public static AycYerler Yukle()
        {
            var ta = Resources.Load<TextAsset>("UI/Ayarlar/yerlesim");
            if (ta == null) return null;
            try { return JsonUtility.FromJson<AycDosya>(ta.text)?.canli; }
            catch (Exception) { return null; }
        }
    }

    /// <summary>
    /// Ana menüdeki Ayarlar sahnesinin (atölye köşesi) "canlılığı" (UiAyarlarSahne.cs çağırır: AycKur, AycOlcekle). Ana menü
    /// garajındaki dil (UiAnaMenuCanli.cs): yeni render yok, hepsi arayüz öğesi; yerleri Blender betiğinin yazdığı
    /// yerlesim.json > canli'dan. Kap ışık yamalarının üstünde, kara tahtanın içeriğinin ve sekme düğmelerinin ALTINDA durur
    /// (yazının üstüne hiçbir şey gelmez).
    ///  • Her zaman: floresan vızıldar (tüpün parıltısı hafifçe oynar), 16–40 sn'de bir ve ekran açılınca kısa bir an kırpışır
    ///    (oda bir an kararır: AmgDip); tahtaya düşen ışık nefes alır; tahtanın önünde tebeşir tozu süzülür (UiToz); kupadan
    ///    buhar tüter; çoklu prizin düğmesi, televizyonun güç ışığı ve sigorta kutusundaki küçük ışık yanıp söner; seçili
    ///    sekmenin ışık yaması (vurgu_&lt;kod&gt;.png) nefes alır; günün saatine göre ince renk tonu (AnaMenuIsik).
    ///  • Seçili sekmenin nesnesi canlanır (yumuşak geçişle): Dil = kürenin üstünde dolaşan ışık; Şehir = haritada sırayla
    ///    yanan rota noktaları ve nabız atan pin; Ses = radyonun kadranı sıcak ışır, hoparlörden nota işaretleri süzülür;
    ///    Ekran = televizyonun ekranı ışır, parazit çizgileri kayar; Grafik = objektif parlar, ara sıra flaş patlar.
    /// Ekran açık değilken adım hemen döner. Grafik kalitesi Düşük'ken adımların yarısı atlanır, toz ve buhar azalır, flaş
    /// odayı aydınlatmaz. Görünüm: Resources/UI/Arayuz/AyarlarSahne.uss ("ayc-").
    /// </summary>
    public partial class GameUI
    {
        const int AycTozAdet = 20, AycBuharAdet = 3, AycNotaAdet = 4, AycRotaAdet = 3;
        /// <summary>Haritadaki rota: üç ara nokta ve sondaki pin (haritanın yüzünde 0–1; x sağa, y aşağı).</summary>
        static readonly Vector2[] AycRotaYer = { new Vector2(0.20f, 0.50f), new Vector2(0.36f, 0.36f), new Vector2(0.55f, 0.44f), new Vector2(0.73f, 0.27f) };

        AycYerler aycYer;
        VisualElement aycKap, aycKis, aycTon, aycTahtaIsik, aycTup, aycTozKap, aycPriz, aycTvIsik, aycSigorta;
        VisualElement aycKadran, aycTv, aycTvHale, aycObjektif, aycFlas, aycOdaFlas, aycKure, aycPin, aycPinHalka;
        readonly List<VisualElement> aycToz = new List<VisualElement>(), aycBuhar = new List<VisualElement>(), aycNota = new List<VisualElement>();
        readonly List<VisualElement> aycTvCizgi = new List<VisualElement>(), aycRota = new List<VisualElement>();
        /// <summary>Bölümlerin (0 Dil … 4 Grafik) canlılığı: seçili olan 1'e, ötekiler 0'a yumuşakça gider.</summary>
        readonly float[] aycSev = new float[AmAyarBolumSayisi];
        readonly bool[] aycVurguYazildi = new bool[AmAyarBolumSayisi];
        System.Random aycRastgele;
        float aycDg, aycDy, aycSon, aycKontrol, aycDipBas = -10f, aycDipSonraki, aycFlasBas = -10f, aycFlasSonraki, aycSecimBas;
        int aycSecili = -1;
        bool aycAcik, aycAtla;

        static float AycTozIsik(float x, float y)
        {
            // floresan tahtanın üstünde, ortada: üstte ve ortada parlak, aşağı ve kenarlara doğru söner
            float yan = Mathf.Clamp01(1f - Mathf.Abs(x - 0.5f) * 1.7f);
            float ust = Mathf.Clamp01(1f - y * 1.15f);
            return yan * ust * ust;
        }

        /// <summary>Küçük nota işareti (yazı tipine bağlı değil: baş, sap ve isteğe bağlı bayrak üç öğe). Yeri ve saydamlığı koddan.</summary>
        static VisualElement AycNotaKur(VisualElement kap, bool bayrakli)
        {
            var n = U.Gecirgen(kap, "ayc-nota");
            U.Gecirgen(n, "ayc-nota-bas");
            U.Gecirgen(n, "ayc-nota-sap");
            if (bayrakli) U.Gecirgen(n, "ayc-nota-bayrak");
            return n;
        }

        /// <summary>
        /// AysKur'dan (ışık yamalarından sonra, kara tahtadan önce): hareketli katmanları kurar. Çizim sırası: karartma, ton,
        /// tahtanın ışığı ve tozu, tüpün parıltısı, tezgâhtaki ışıklar, sekme nesnelerinin efektleri, flaş.
        /// </summary>
        void AycKur()
        {
            AycSifirla();
            if (aysKok == null || aysTuval == null || aysYer == null) return;
            aycYer = AycDosya.Yukle();
            aycRastgele = new System.Random();
            var pus = AnaMenuGaraj.Pus;
            var sicak = AnaMenuGorselleri.Parilti;
            var y = aycYer;

            aycKap = U.Gecirgen(aysTuval, "ayc-kap");
            aycKis = U.Gecirgen(aycKap, "ayc-kis");
            aycTon = U.Gecirgen(aycKap, "ayc-ton");
            aycTahtaIsik = ScLeke(aycKap, "ayc-leke", pus, new Color(0.86f, 0.93f, 1f));
            aycTozKap = U.Gecirgen(aycKap, "ayc-toz");
            UiToz.Kur(aycTozKap, aycToz, AycTozAdet, "ayc-toz-tane");
            if (y == null) { AycBasla(); return; }   // yerler yok: yalnız tahtanın ışığı, tozu, ton ve yamaların nefesi

            if (AyarlarSahneYerlesim.Gecerli(y.floresan)) aycTup = ScLeke(aycKap, "ayc-leke", pus, new Color(0.86f, 0.93f, 1f));
            if (y.kupa != null && y.kupa.Gecerli)
                for (int i = 0; i < AycBuharAdet; i++) aycBuhar.Add(ScLeke(aycKap, "ayc-leke", pus, new Color(0.95f, 0.95f, 0.95f), 16f));
            if (y.prizDugme != null && y.prizDugme.Gecerli) aycPriz = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.26f, 0.14f));
            if (y.tvIsik != null && y.tvIsik.Gecerli) aycTvIsik = ScLeke(aycKap, "ayc-leke", pus, new Color(0.30f, 1f, 0.45f));
            if (y.sigorta != null && y.sigorta.Gecerli) aycSigorta = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.66f, 0.20f));
            // Dil: kürenin üstünde dolaşan ışık
            if (y.kure != null && y.kure.Gecerli) aycKure = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.96f, 0.84f), 16f);
            // Şehir: rota noktaları, pin ve nabzı
            if (AyarlarSahneYerlesim.Gecerli(y.harita))
            {
                for (int i = 0; i < AycRotaAdet; i++) aycRota.Add(U.Gecirgen(aycKap, "ayc-rota"));
                aycPinHalka = U.Gecirgen(aycKap, "ayc-pin-halka");
                aycPin = U.Gecirgen(aycKap, "ayc-pin");
            }
            // Ses: kadranın sıcak ışığı ve notalar
            if (AyarlarSahneYerlesim.Gecerli(y.kadran)) aycKadran = ScLeke(aycKap, "ayc-leke", sicak, Color.white);
            if (y.radyo != null && y.radyo.Gecerli)
                for (int i = 0; i < AycNotaAdet; i++) aycNota.Add(AycNotaKur(aycKap, i % 2 == 1));
            // Ekran: televizyonun çevresindeki hale, ekranın ışıması ve kayan parazit çizgileri
            if (AyarlarSahneYerlesim.Gecerli(y.tvEkran))
            {
                aycTvHale = ScLeke(aycKap, "ayc-leke", pus, new Color(0.62f, 0.86f, 1f));
                aycTv = U.Gecirgen(aycKap, "ayc-tv");
                for (int i = 0; i < 2; i++) aycTvCizgi.Add(U.Gecirgen(aycTv, "ayc-tv-cizgi"));
            }
            // Grafik: objektifteki parıltı, flaş ve odaya vuran ışığı
            if (y.objektif != null && y.objektif.Gecerli) aycObjektif = ScLeke(aycKap, "ayc-leke", pus, new Color(0.70f, 0.84f, 1f));
            if (y.flas != null && y.flas.Gecerli)
            {
                aycFlas = ScLeke(aycKap, "ayc-leke", pus, Color.white);
                aycOdaFlas = U.Gecirgen(aycKap, "ayc-oda-flas");
            }
            AycBasla();
        }

        void AycBasla()
        {
            aysKok.schedule.Execute(AycCanlandir).Every(ScAdimMs);
        }

        /// <summary>AysKur'un başında: önceki kurulumun öğeleri ekranla birlikte gitti.</summary>
        void AycSifirla()
        {
            aycYer = null;
            aycKap = aycKis = aycTon = aycTahtaIsik = aycTup = aycTozKap = aycPriz = aycTvIsik = aycSigorta = null;
            aycKadran = aycTv = aycTvHale = aycObjektif = aycFlas = aycOdaFlas = aycKure = aycPin = aycPinHalka = null;
            aycToz.Clear(); aycBuhar.Clear(); aycNota.Clear(); aycTvCizgi.Clear(); aycRota.Clear();
            Array.Clear(aycSev, 0, aycSev.Length);
            Array.Clear(aycVurguYazildi, 0, aycVurguYazildi.Length);
            aycDg = aycDy = aycSon = aycKontrol = 0f;
            aycDipBas = aycFlasBas = -10f;
            aycDipSonraki = aycFlasSonraki = aycSecimBas = 0f;
            aycSecili = -1;
            aycAcik = aycAtla = false;
        }

        /// <summary>Noktanın çevresine leke: eni / boyu metre (o derinlikteki piksele çevrilir).</summary>
        void AycKoy(VisualElement e, ScNokta n, float enM, float boyM)
        {
            if (e == null || n == null) return;
            float pm = n.m * aycDg;
            ScKoy(e, n.x * aycDg, n.y * aycDy, enM * pm, boyM * pm);
        }

        /// <summary>AysOlcekle'nin sonunda (ekran boyu değişince): yeri sabit öğeler tuvalin yeni boyuna oturur. dg, dy: tuvalin boyu.</summary>
        void AycOlcekle(float dg, float dy)
        {
            if (aycKap == null || aysYer == null || dg < 2f || dy < 2f) return;
            aycDg = dg;
            aycDy = dy;
            var t = aysYer.tahta;
            float tg = (t.x1 - t.x0) * dg, ty = (t.y1 - t.y0) * dy;
            ScKoy(aycTahtaIsik, (t.x0 + t.x1) * 0.5f * dg, t.y0 * dy + ty * 0.22f, tg * 1.05f, ty * 0.95f);
            aycTozKap.style.left = t.x0 * dg;
            aycTozKap.style.top = t.y0 * dy;
            aycTozKap.style.width = tg;
            aycTozKap.style.height = ty;
            var y = aycYer;
            if (y == null) return;
            if (aycTup != null)
            {
                var f = y.floresan;
                ScKoy(aycTup, (f.x0 + f.x1) * 0.5f * dg, (f.y0 + f.y1) * 0.5f * dy, (f.x1 - f.x0) * dg * 1.3f, Mathf.Max(24f, (f.y1 - f.y0) * dy * 12f));
            }
            AycKoy(aycPriz, y.prizDugme, 0.085f, 0.07f);
            AycKoy(aycTvIsik, y.tvIsik, 0.04f, 0.04f);
            AycKoy(aycSigorta, y.sigorta, 0.045f, 0.045f);
            AycKoy(aycObjektif, y.objektif, 0.085f, 0.085f);
            AycKoy(aycFlas, y.flas, 1.1f, 0.9f);
            if (aycKadran != null)
            {
                var k = y.kadran;
                ScKoy(aycKadran, (k.x0 + k.x1) * 0.5f * dg, (k.y0 + k.y1) * 0.5f * dy, (k.x1 - k.x0) * dg * 2.1f, (k.y1 - k.y0) * dy * 2.6f);
            }
            if (aycTv != null)
            {
                var k = y.tvEkran;
                float eg = (k.x1 - k.x0) * dg, ey = (k.y1 - k.y0) * dy;
                ScKoy(aycTv, (k.x0 + k.x1) * 0.5f * dg, (k.y0 + k.y1) * 0.5f * dy, eg, ey);
                float kose = Mathf.Min(eg, ey) * 0.16f;
                aycTv.style.borderTopLeftRadius = aycTv.style.borderTopRightRadius = aycTv.style.borderBottomLeftRadius = aycTv.style.borderBottomRightRadius = kose;
                ScKoy(aycTvHale, (k.x0 + k.x1) * 0.5f * dg, (k.y0 + k.y1) * 0.5f * dy, eg * 2.6f, ey * 2.4f);
                foreach (var c in aycTvCizgi) c.style.height = Mathf.Max(2f, ey * 0.09f);
            }
            if (aycPin != null)
            {
                var h = y.harita;
                for (int i = 0; i < AycRotaYer.Length; i++)
                {
                    var e = i < aycRota.Count ? aycRota[i] : aycPin;
                    float cx = Mathf.Lerp(h.x0, h.x1, AycRotaYer[i].x) * dg, cy = Mathf.Lerp(h.y0, h.y1, AycRotaYer[i].y) * dy;
                    // boyu USS'te; öğe merkezinden yerleşsin diye sol üst köşe = merkez (kaydırma USS'te: translate −%50)
                    e.style.left = cx;
                    e.style.top = cy;
                    if (e == aycPin) { aycPinHalka.style.left = cx; aycPinHalka.style.top = cy; }
                }
            }
        }

        /// <summary>Her ~33 ms; yalnız Ayarlar ekranı açıkken iş yapar.</summary>
        void AycCanlandir()
        {
            if (aysKok == null || aycKap == null || aycDg < 2f || aycDy < 2f) return;
            if (anaEkran != AnaEkran.Ayarlar) { aycAcik = false; return; }
            float simdi = Time.unscaledTime;
            if (!aycAcik)
            {
                // ekran yeni açıldı: floresan bir an kırpışır, sonraki kırpışma 16–40 sn sonra
                aycAcik = true;
                aycSon = 0f;
                aycKontrol = 0f;
                aycDipBas = simdi + 0.35f;
                aycDipSonraki = simdi + 16f + (float)aycRastgele.NextDouble() * 24f;
                aycSecili = -1;
            }
            aycAtla = !aycAtla;
            bool dusuk = ScDusuk;
            if (dusuk && aycAtla) return;
            float dt = aycSon > 0f ? Mathf.Clamp(simdi - aycSon, 0f, 0.2f) : 0f;
            aycSon = simdi;

            if (simdi >= aycKontrol)
            {
                aycKontrol = simdi + 1f;
                aycTon.style.backgroundColor = ScDonemTonu(AnaMenuIsik.SimdikiDonem());
            }
            if (amAyarBolum != aycSecili)
            {
                aycSecili = amAyarBolum;
                aycSecimBas = simdi;
                aycFlasSonraki = simdi + 0.9f;   // Grafik'e geçince ilk flaş hemen
            }
            for (int i = 0; i < aycSev.Length; i++) aycSev[i] = Mathf.MoveTowards(aycSev[i], i == aycSecili ? 1f : 0f, dt * 2.5f);

            AycOrtamYaz(simdi, dusuk);
            AycVurguNefes(simdi);
            if (aycYer == null) return;
            AycDilSehirYaz(simdi, aycSev[0], aycSev[1]);
            AycSesYaz(simdi, aycSev[2]);
            AycEkranYaz(simdi, aycSev[3]);
            AycGrafikYaz(simdi, aycSev[4], dusuk);
        }

        /// <summary>Her zaman olanlar: floresan (vızıltı, kırpışma), tahtanın ışığı ve tozu, kupanın buharı, küçük ışıklar.</summary>
        void AycOrtamYaz(float simdi, bool dusuk)
        {
            if (simdi >= aycDipSonraki)
            {
                aycDipBas = simdi;
                aycDipSonraki = simdi + 16f + (float)aycRastgele.NextDouble() * 24f;
            }
            float dip = AmgDip(simdi - aycDipBas);   // 1 = yanık; kırpışırken 0,2–0,75
            float vizilti = 1f - 0.05f * Mathf.PerlinNoise(simdi * 11f, 0.5f);
            ScOpak(aycKis, 0.20f * (1f - dip));
            ScOpak(aycTup, 0.11f * dip * vizilti);
            float nefes = 0.6f * Mathf.Sin(simdi * 0.45f) + 0.4f * Mathf.Sin(simdi * 1.07f + 1.3f);
            ScOpak(aycTahtaIsik, (0.045f + 0.02f * nefes) * dip * vizilti);
            UiToz.Yaz(aycTozKap, aycToz, simdi, AycTozIsik, (0.50f + 0.12f * nefes) * dip, 523, dusuk ? AycTozAdet / 2 : -1);

            var y = aycYer;
            if (y == null) return;
            // kupadan buhar: küçük lekeler yükselir, büyür, söner (ana menüdeki fincan gibi)
            float pmK = y.kupa != null ? y.kupa.m * aycDg : 0f;
            for (int i = 0; i < aycBuhar.Count; i++)
            {
                var e = aycBuhar[i];
                if (dusuk && i > 0) { AmcGizle(e); continue; }
                float u = Mathf.Repeat(simdi / 3.6f + i / (float)aycBuhar.Count, 1f);
                float boy = (0.035f + 0.055f * u) * pmK;
                e.style.translate = new Translate(y.kupa.x * aycDg + 0.014f * Mathf.Sin(u * 5f + i * 2f) * pmK - 8f, y.kupa.y * aycDy - (0.015f + 0.16f * u) * pmK - 8f);
                e.style.scale = new Scale(new Vector3(boy / 16f, boy / 16f, 1f));
                e.style.opacity = 0.15f * Mathf.Sin(Mathf.PI * u);
            }
            // çoklu prizin düğmesi: neon gibi hafifçe titrer; kırpışmada o da kısılır
            ScOpak(aycPriz, (0.34f + 0.07f * Mathf.Sin(simdi * 2.1f) + 0.05f * (Mathf.PerlinNoise(simdi * 9f, 7.1f) - 0.5f)) * (0.4f + 0.6f * dip));
            // televizyonun güç ışığı: beklemede yavaşça yanıp söner, Ekran seçiliyken sürekli yanar
            float bekleme = Mathf.Repeat(simdi, 2.4f) < 1.2f ? 0.46f : 0.10f;
            ScOpak(aycTvIsik, Mathf.Lerp(bekleme, 0.6f, aycSev[3]));
            // sigorta kutusu: 3,4 sn'de bir kısa çakan küçük ışık
            ScOpak(aycSigorta, Mathf.Repeat(simdi + 0.7f, 3.4f) < 0.16f ? 0.7f : 0.08f);
        }

        /// <summary>
        /// Seçili sekmenin ışık yaması nefes alır. Yamanın görünürlüğü USS'te (.ays-vurgu.secili, geçişli); seçim oturduktan
        /// sonra saydamlık satır içi yazılır (USS'i ezer), seçim değişince satır içi değer kaldırılır ve USS geçişi sürer.
        /// </summary>
        void AycVurguNefes(float simdi)
        {
            foreach (var k in aysSekmeler)
            {
                if (k == null || k.vurgu == null || k.bolum < 0 || k.bolum >= aycVurguYazildi.Length) continue;
                bool nefes = k.bolum == aycSecili && simdi - aycSecimBas > 0.5f;
                if (nefes)
                {
                    aycVurguYazildi[k.bolum] = true;
                    k.vurgu.style.opacity = 0.90f + 0.10f * Mathf.Sin((simdi - aycSecimBas - 0.5f) * 1.15f + Mathf.PI * 0.5f);
                }
                else if (aycVurguYazildi[k.bolum])
                {
                    aycVurguYazildi[k.bolum] = false;
                    k.vurgu.style.opacity = StyleKeyword.Null;
                }
            }
        }

        /// <summary>Dil: kürenin üstünde yavaşça dolaşan ışık (önden geçerken parlak, arkaya dönerken söner). Şehir: rota ve pin.</summary>
        void AycDilSehirYaz(float simdi, float dil, float sehir)
        {
            if (aycKure != null)
            {
                if (dil <= 0f) AmcGizle(aycKure);
                else
                {
                    var n = aycYer.kure;
                    float pm = n.m * aycDg, a = simdi * 0.7f;
                    float boy = 0.10f * pm;
                    aycKure.style.translate = new Translate(n.x * aycDg + 0.05f * Mathf.Cos(a) * pm - 8f, n.y * aycDy - (0.012f + 0.016f * Mathf.Sin(a)) * pm - 8f);
                    aycKure.style.scale = new Scale(new Vector3(boy / 16f, boy / 16f, 1f));
                    aycKure.style.opacity = dil * 0.34f * Mathf.Clamp01(0.5f + 0.75f * Mathf.Sin(a));
                }
            }
            if (aycPin == null) return;
            if (sehir <= 0f)
            {
                foreach (var e in aycRota) AmcGizle(e);
                AmcGizle(aycPin);
                AmcGizle(aycPinHalka);
                return;
            }
            // 4,6 sn'lik döngü: noktalar sırayla yanar, pin belirir, nabzı yayılır, hepsi söner
            float u = Mathf.Repeat((simdi - aycSecimBas) / 4.6f, 1f);
            float son = 1f - Mathf.SmoothStep(0.88f, 1f, u);
            for (int i = 0; i < aycRota.Count; i++)
                aycRota[i].style.opacity = sehir * 0.85f * Mathf.Clamp01((u - 0.05f - 0.14f * i) / 0.07f) * son;
            float pin = Mathf.Clamp01((u - 0.50f) / 0.07f);
            aycPin.style.opacity = sehir * pin * son;
            float q = Mathf.Clamp01((u - 0.56f) / 0.30f);
            float halka = 0.5f + 2.0f * q;
            aycPinHalka.style.scale = new Scale(new Vector3(halka, halka, 1f));
            aycPinHalka.style.opacity = u < 0.56f ? 0f : sehir * 0.75f * (1f - q) * (1f - q);
        }

        /// <summary>Ses: kadran sıcak ışır (her zaman çok hafif, seçiliyken belirgin), hoparlörden notalar süzülüp söner.</summary>
        void AycSesYaz(float simdi, float ses)
        {
            ScOpak(aycKadran, 0.05f + ses * (0.30f + 0.05f * Mathf.Sin(simdi * 1.7f) + 0.04f * (Mathf.PerlinNoise(simdi * 5f, 2.9f) - 0.5f)));
            if (aycNota.Count == 0) return;
            var n = aycYer.radyo;
            float pm = n.m * aycDg;
            for (int i = 0; i < aycNota.Count; i++)
            {
                var e = aycNota[i];
                if (ses <= 0f) { AmcGizle(e); continue; }
                float f = AmgKarma(i + 11, 12.9898f);
                float u = Mathf.Repeat(simdi / (3.8f + 1.2f * f) + i / (float)aycNota.Count, 1f);
                float yon = i % 2 == 0 ? -1f : 1f;
                float x = n.x * aycDg + (yon * (0.012f + 0.05f * u) + 0.012f * Mathf.Sin(u * 7f + i * 1.9f)) * pm;
                float yy = n.y * aycDy - (0.02f + 0.125f * u) * pm;   // tahtanın yazı yüzeyinin altında kalır
                float olcek = Mathf.Clamp(0.05f * pm / 18f * (0.8f + 0.35f * u), 0.5f, 2.4f);
                e.style.translate = new Translate(x - 7f, yy - 9f);
                e.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
                e.style.rotate = new Rotate(new Angle(yon * 6f + 9f * Mathf.Sin(u * 6f + i), AngleUnit.Degree));
                e.style.opacity = ses * 0.8f * Mathf.Clamp01(u * 5f) * (1f - Mathf.SmoothStep(0.55f, 1f, u));
            }
        }

        /// <summary>Ekran: televizyonun ekranı ışır ve hafifçe titrer; iki soluk parazit çizgisi yukarıdan aşağı kayar.</summary>
        void AycEkranYaz(float simdi, float ekran)
        {
            if (aycTv == null) return;
            if (ekran <= 0f) { AmcGizle(aycTv); AmcGizle(aycTvHale); return; }
            float kar = Mathf.PerlinNoise(simdi * 8f, 4.2f);
            float sicrama = Mathf.PerlinNoise(simdi * 1.1f, 9.3f) > 0.78f ? 0.07f * Mathf.PerlinNoise(simdi * 31f, 1.7f) : 0f;   // ara sıra parazit
            aycTv.style.opacity = ekran * (0.16f + 0.07f * kar + sicrama);
            aycTvHale.style.opacity = ekran * (0.09f + 0.03f * kar + sicrama * 0.5f);
            float boy = aycTv.resolvedStyle.height;
            if (float.IsNaN(boy) || boy < 2f) return;
            for (int i = 0; i < aycTvCizgi.Count; i++)
            {
                float u = Mathf.Repeat(simdi * (0.22f + 0.09f * i) + 0.47f * i, 1f);
                aycTvCizgi[i].style.translate = new Translate(0f, (u * 1.25f - 0.15f) * boy);
            }
        }

        /// <summary>Grafik: objektifte soluk parıltı; 7–14 sn'de bir (sekmeye geçince hemen) flaş patlar, oda bir an aydınlanır.</summary>
        void AycGrafikYaz(float simdi, float grafik, bool dusuk)
        {
            ScOpak(aycObjektif, grafik * (0.20f + 0.08f * Mathf.Sin(simdi * 1.3f)));
            if (aycFlas == null) return;
            if (aycSecili == 4 && simdi >= aycFlasSonraki)
            {
                aycFlasBas = simdi;
                aycFlasSonraki = simdi + 7f + (float)aycRastgele.NextDouble() * 7f;
            }
            float t = simdi - aycFlasBas;
            float f = t < 0f || t > 0.7f ? 0f : (t < 0.04f ? t / 0.04f : Mathf.Exp(-(t - 0.04f) / 0.11f));
            ScOpak(aycFlas, 0.85f * f);
            ScOpak(aycOdaFlas, dusuk ? 0f : 0.05f * f);
        }
    }
}
