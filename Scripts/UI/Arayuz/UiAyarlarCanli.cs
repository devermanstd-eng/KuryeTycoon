using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinde hareketli katmanların tutunduğu yerler (Tools/Blender/ayarlar_sahne.py > ays_canli). Kutular ve
    /// noktalar resimde 0–1: floresan tüpü, kupanın ağzı, çoklu prizin ışıklı düğmesi, sigorta kutusunun penceresi, masa
    /// küresinin merkezi, tabletin ekranı (harita) ve üstündeki rotanın köşeleri, hoparlörün üstü ve ön yüzü, monitörün
    /// ekranı ve güç ışığı, fotoğraf makinesinin ön merceği (merkezi ve kutusu) ve gövdesindeki küçük ışık, klavyenin tuş
    /// alanı (kutusu, dört köşesi: sol üst, sağ üst, sol alt, sağ alt; tuş ızgarasının satır ve sütun sayısı). Eski yerleşimde
    /// (sürüm 1–3) yeni anahtarlar yoktur: o nesnelerin efekti kurulmaz, gerisi çalışır.
    /// </summary>
    [Serializable]
    public class AycYerler
    {
        public KsAlan floresan, harita, monitor, objektifKutu, klavye;
        /// <summary>Tabletteki mavi rotanın üç ara köşesi ve varış pininin başı (yoksa haritanın kutusundaki sabit oranlar).</summary>
        public ScNokta[] rota;
        public ScNokta kupa, prizDugme, sigorta, kure, hoparlor, hoparlorOn, monitorIsik, objektif, kameraIsik;
        /// <summary>Klavyenin tuş alanının köşeleri (sol üst, sağ üst, sol alt, sağ alt) ve tuş ızgarası (arka ışık hücreleri).</summary>
        public ScNokta[] klavyeKose;
        public int klavyeSatir, klavyeSutun;
    }

    /// <summary>yerlesim.json'un yalnız "canli" bölümü (dosyanın gerisini UiAyarlarSahne.cs > AyarlarSahneYerlesim okur).</summary>
    [Serializable]
    public class AycDosya
    {
        public AycYerler canli;

        /// <summary>Okur; dosya ya da "canli" bölümü yoksa null (ekran çalışır, yalnız sahne hareketsiz kalır).</summary>
        public static AycYerler Yukle()
        {
            var ta = Resources.Load<TextAsset>(AyarlarSahneGorselleri.Onek + "yerlesim");   // gösterilen render'ın klasörü (orijinal / toon)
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
    ///    buhar tüter; çoklu prizin düğmesi, monitörün güç ışığı, hoparlörün ışık halkası, fotoğraf makinesinin küçük ışığı
    ///    ve sigorta kutusundaki küçük ışık hafifçe yanar / yanıp söner; seçili sekmenin ışık yaması (vurgu_&lt;kod&gt;.png)
    ///    nefes alır; günün saatine göre ince renk tonu (AnaMenuIsik). 22.12: akşam / gece düz ton yerine iç ışık haritaları
    ///    (floresanın altı aydınlık, uzak köşeler koyu: aycIcIsik; UiSahneCanli.cs > ScIcIsik).
    ///  • Seçili sekmenin nesnesi canlanır (yumuşak geçişle): Dil = kürenin üstünde dolaşan ışık; Şehir = tabletteki haritada
    ///    sırayla yanan rota noktaları ve nabız atan pin; Ses = hoparlörün ışık halkası ritimle atar, önünden ses dalgaları
    ///    yayılır, üstünden nota işaretleri süzülür; Ekran = monitörün ekranı ışır, üstünden yumuşak bir parıltı kayar;
    ///    Grafik = fotoğraf makinesinin objektifinde renk değiştiren bir yansıma döner, ara sıra netleme halkası daralır,
    ///    kayıt ışığı yanıp söner; Klavye = tuşların arka ışığı dalga dalga yanıp söner, ara sıra tek bir tuş (basılmış gibi)
    ///    parlar, klavyenin çevresinde hafif bir hale.
    /// Parlaklıklar ölçülü: seçili nesne okunur ama göz almaz (ışık yaması yarı güçte, haleler dar). Ekran açık değilken
    /// adım hemen döner. Grafik kalitesi Düşük'ken adımların yarısı atlanır, toz, buhar ve ses dalgası azalır. Görünüm:
    /// Resources/UI/Arayuz/AyarlarSahne.uss ("ayc-").
    /// </summary>
    public partial class GameUI
    {
        const int AycTozAdet = 20, AycBuharAdet = 3, AycNotaAdet = 4, AycRotaAdet = 3, AycDalgaAdet = 3;
        /// <summary>Haritadaki rota: üç ara nokta ve sondaki pin (haritanın yüzünde 0–1; x sağa, y aşağı). Yerleşimde
        /// canli.rota varsa o kullanılır (render'daki mavi rotanın köşeleri); bu oranlar yalnız yedek.</summary>
        static readonly Vector2[] AycRotaYer = { new Vector2(0.20f, 0.50f), new Vector2(0.36f, 0.36f), new Vector2(0.55f, 0.44f), new Vector2(0.73f, 0.27f) };

        /// <summary>22.12: akşam / gece iç ışık haritaları (ScIcIsik) ve ışık haritasının rengi (floresan: serin beyaz; sıcak
        /// değil) ile akşam / gece gücü. Yalnız haritası olan klasörde (toon) kurulur.</summary>
        ScIcIsik aycIcIsik;
        AnaMenuIsik.Donem aycDonem = AnaMenuIsik.Donem.Ogle;
        static readonly Color AycIcIsikRenk = new Color(0.95f, 0.97f, 1f);
        const float AycIcIsikAksam = 0.04f, AycIcIsikGece = 0.06f;   // çok düşük: havuz render'daki rengiyle kalır

        AycYerler aycYer;
        VisualElement aycKap, aycKis, aycTon, aycTahtaIsik, aycTup, aycTozKap, aycPriz, aycMonitorIsik, aycSigorta;
        VisualElement aycHoparlor, aycMonitor, aycMonitorHale, aycMonitorParilti, aycObjektif, aycOdak, aycKameraIsik, aycKure, aycPin, aycPinHalka;
        readonly List<VisualElement> aycToz = new List<VisualElement>(), aycBuhar = new List<VisualElement>(), aycNota = new List<VisualElement>();
        readonly List<VisualElement> aycDalga = new List<VisualElement>(), aycRota = new List<VisualElement>();
        /// <summary>Klavyenin arka ışık hücreleri (satır satır, soldan sağa) ve çevresindeki hale.</summary>
        readonly List<VisualElement> aycTus = new List<VisualElement>();
        VisualElement aycKlavyeHale;
        int aycTusSatir, aycTusSutun;
        /// <summary>Bölümlerin (0 Dil … 5 Klavye) canlılığı: seçili olan 1'e, ötekiler 0'a yumuşakça gider.</summary>
        readonly float[] aycSev = new float[AmAyarBolumSayisi];
        readonly bool[] aycVurguYazildi = new bool[AmAyarBolumSayisi];
        System.Random aycRastgele;
        float aycDg, aycDy, aycSon, aycKontrol, aycDipBas = -10f, aycDipSonraki, aycSecimBas, aycDalgaBoy, aycOdakBoy;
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
        /// tahtanın ışığı ve tozu, tüpün parıltısı, tezgâhtaki ışıklar, sekme nesnelerinin efektleri.
        /// </summary>
        void AycKur()
        {
            AycSifirla();
            if (aysKok == null || aysTuval == null || aysYer == null) return;
            aycYer = AycDosya.Yukle();
            aycRastgele = new System.Random();
            // toon denemesi: yumuşak pus yerine iki kademeli, sert kenarlı düz leke (AyarlarSahneGorselleri.ToonLeke)
            var pus = aysToon ? AyarlarSahneGorselleri.ToonLeke : AnaMenuGaraj.Pus;
            var sicak = AnaMenuGorselleri.Parilti;
            var y = aycYer;

            aycKap = U.Gecirgen(aysTuval, "ayc-kap");
            aycKis = U.Gecirgen(aycKap, "ayc-kis");
            aycTon = U.Gecirgen(aycKap, "ayc-ton");
            // 22.12: akşam / gece iç ışık haritaları (tonun hemen üstünde, lekelerin ve tozun altında); harita yoksa null
            aycIcIsik = ScIcIsikKur(aycTon, AyarlarSahneGorselleri.Onek, "ayc-ic-isik", AycIcIsikRenk);
            aycTahtaIsik = ScLeke(aycKap, "ayc-leke", pus, new Color(0.86f, 0.93f, 1f));
            if (aysToon) aycTahtaIsik.style.display = DisplayStyle.None;   // toon: sayfada nefes alan yumuşak ışık yok (düz kâğıt)
            aycTozKap = U.Gecirgen(aycKap, "ayc-toz");
            UiToz.Kur(aycTozKap, aycToz, AycTozAdet, "ayc-toz-tane");
            if (y == null) { AycBasla(); return; }   // yerler yok: yalnız tahtanın ışığı, tozu, ton ve yamaların nefesi

            if (AyarlarSahneYerlesim.Gecerli(y.floresan)) aycTup = ScLeke(aycKap, "ayc-leke", pus, new Color(0.86f, 0.93f, 1f));
            if (y.kupa != null && y.kupa.Gecerli)
                for (int i = 0; i < AycBuharAdet; i++) aycBuhar.Add(ScLeke(aycKap, "ayc-leke", pus, new Color(0.95f, 0.95f, 0.95f), 16f));
            if (y.prizDugme != null && y.prizDugme.Gecerli) aycPriz = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.26f, 0.14f));
            if (y.monitorIsik != null && y.monitorIsik.Gecerli) aycMonitorIsik = ScLeke(aycKap, "ayc-leke", pus, new Color(0.62f, 0.86f, 1f));
            if (y.sigorta != null && y.sigorta.Gecerli) aycSigorta = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.66f, 0.20f));
            // Dil: kürenin üstünde dolaşan ışık
            if (y.kure != null && y.kure.Gecerli) aycKure = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.96f, 0.84f), 16f);
            // Şehir: tabletteki haritada rota noktaları, pin ve nabzı
            if (AyarlarSahneYerlesim.Gecerli(y.harita))
            {
                for (int i = 0; i < AycRotaAdet; i++) aycRota.Add(U.Gecirgen(aycKap, "ayc-rota"));
                aycPinHalka = U.Gecirgen(aycKap, "ayc-pin-halka");
                aycPin = U.Gecirgen(aycKap, "ayc-pin");
            }
            // Ses: hoparlörün ışık halkası, önünden yayılan ses dalgaları ve üstünden süzülen notalar
            if (y.hoparlor != null && y.hoparlor.Gecerli)
            {
                aycHoparlor = ScLeke(aycKap, "ayc-leke", pus, new Color(0.70f, 0.62f, 1f));   // u368: HomePod mini üst ışığı (mavi-mor)
                for (int i = 0; i < AycNotaAdet; i++) aycNota.Add(AycNotaKur(aycKap, i % 2 == 1));
            }
            if (y.hoparlorOn != null && y.hoparlorOn.Gecerli)
                for (int i = 0; i < AycDalgaAdet; i++) aycDalga.Add(U.Gecirgen(aycKap, "ayc-dalga"));
            // Ekran: monitörün çevresindeki hale, ekranın ışıması ve üstünden kayan parıltı
            if (AyarlarSahneYerlesim.Gecerli(y.monitor))
            {
                aycMonitorHale = ScLeke(aycKap, "ayc-leke", pus, new Color(0.62f, 0.72f, 1f));
                aycMonitor = U.Gecirgen(aycKap, "ayc-monitor");
                aycMonitorParilti = U.Gecirgen(aycMonitor, "ayc-monitor-parilti");
            }
            // Grafik: fotoğraf makinesinin objektifinde dönen yansıma, netleme halkası ve gövdedeki kayıt ışığı
            if (y.objektif != null && y.objektif.Gecerli)
            {
                aycObjektif = ScLeke(aycKap, "ayc-leke", pus, Color.white, 16f);
                aycOdak = U.Gecirgen(aycKap, "ayc-odak");
            }
            if (y.kameraIsik != null && y.kameraIsik.Gecerli) aycKameraIsik = ScLeke(aycKap, "ayc-leke", pus, new Color(1f, 0.24f, 0.16f));
            // Klavye: tuşların arka ışığı (ızgara hücreleri) ve çevresindeki hale
            if (AycKlavyeVar(y))
            {
                aycTusSatir = y.klavyeSatir;
                aycTusSutun = y.klavyeSutun;
                aycKlavyeHale = ScLeke(aycKap, "ayc-leke", pus, new Color(0.50f, 0.89f, 1f));
                for (int i = 0; i < aycTusSatir * aycTusSutun; i++) aycTus.Add(U.Gecirgen(aycKap, "ayc-tus"));
            }
            AycBasla();
        }

        /// <summary>Yerleşimde klavyenin dört köşesi ve akla yatkın bir tuş ızgarası var mı.</summary>
        static bool AycKlavyeVar(AycYerler y)
        {
            if (y == null || y.klavyeKose == null || y.klavyeKose.Length != 4) return false;
            foreach (var n in y.klavyeKose) if (n == null || !n.Gecerli) return false;
            return y.klavyeSatir >= 1 && y.klavyeSatir <= 8 && y.klavyeSutun >= 1 && y.klavyeSutun <= 24;
        }

        void AycBasla()
        {
            aysKok.schedule.Execute(AycCanlandir).Every(ScAdimMs);
        }

        /// <summary>AysKur'un başında: önceki kurulumun öğeleri ekranla birlikte gitti.</summary>
        void AycSifirla()
        {
            aycYer = null;
            aycKap = aycKis = aycTon = aycTahtaIsik = aycTup = aycTozKap = aycPriz = aycMonitorIsik = aycSigorta = null;
            aycIcIsik = null;
            aycDonem = AnaMenuIsik.Donem.Ogle;
            aycHoparlor = aycMonitor = aycMonitorHale = aycMonitorParilti = aycObjektif = aycOdak = aycKameraIsik = aycKure = aycPin = aycPinHalka = null;
            aycToz.Clear(); aycBuhar.Clear(); aycNota.Clear(); aycDalga.Clear(); aycRota.Clear(); aycTus.Clear();
            aycKlavyeHale = null;
            aycTusSatir = aycTusSutun = 0;
            Array.Clear(aycSev, 0, aycSev.Length);
            Array.Clear(aycVurguYazildi, 0, aycVurguYazildi.Length);
            aycDg = aycDy = aycSon = aycKontrol = 0f;
            aycDipBas = -10f;
            aycDipSonraki = aycSecimBas = aycDalgaBoy = aycOdakBoy = 0f;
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
            AycKoy(aycMonitorIsik, y.monitorIsik, 0.035f, 0.035f);
            AycKoy(aycSigorta, y.sigorta, 0.045f, 0.045f);
            AycKoy(aycHoparlor, y.hoparlor, 0.13f, 0.055f);
            AycKoy(aycKameraIsik, y.kameraIsik, 0.03f, 0.03f);
            // ses dalgası halkaları: boyu USS'te sabit değil, hoparlörün ekrandaki boyuna göre (ölçek koddan)
            if (aycDalga.Count > 0)
            {
                aycDalgaBoy = Mathf.Max(8f, 0.06f * y.hoparlorOn.m * dg);
                foreach (var e in aycDalga)
                {
                    e.style.width = e.style.height = aycDalgaBoy;
                    e.style.borderTopLeftRadius = e.style.borderTopRightRadius = e.style.borderBottomLeftRadius = e.style.borderBottomRightRadius = aycDalgaBoy * 0.5f;
                    e.style.left = y.hoparlorOn.x * dg - aycDalgaBoy * 0.5f;
                    e.style.top = y.hoparlorOn.y * dy - aycDalgaBoy * 0.5f;
                }
            }
            if (aycMonitor != null)
            {
                var k = y.monitor;
                float eg = (k.x1 - k.x0) * dg, ey = (k.y1 - k.y0) * dy;
                ScKoy(aycMonitor, (k.x0 + k.x1) * 0.5f * dg, (k.y0 + k.y1) * 0.5f * dy, eg, ey);
                ScKoy(aycMonitorHale, (k.x0 + k.x1) * 0.5f * dg, (k.y0 + k.y1) * 0.5f * dy, eg * 1.3f, ey * 1.35f);   // dar hale: ekranın hemen çevresi
            }
            if (aycOdak != null)
            {
                // netleme halkası: merceğin ekrandaki boyunda daire (kutusu yoksa merceğin yarıçapından)
                var k = y.objektifKutu;
                aycOdakBoy = AyarlarSahneYerlesim.Gecerli(k) ? Mathf.Max((k.x1 - k.x0) * dg, (k.y1 - k.y0) * dy) : 0.072f * y.objektif.m * dg;
                aycOdakBoy = Mathf.Max(8f, aycOdakBoy);
                aycOdak.style.width = aycOdak.style.height = aycOdakBoy;
                aycOdak.style.borderTopLeftRadius = aycOdak.style.borderTopRightRadius = aycOdak.style.borderBottomLeftRadius = aycOdak.style.borderBottomRightRadius = aycOdakBoy * 0.5f;
                aycOdak.style.left = y.objektif.x * dg - aycOdakBoy * 0.5f;
                aycOdak.style.top = y.objektif.y * dy - aycOdakBoy * 0.5f;
            }
            if (aycTus.Count > 0)
            {
                // hücreler tuş alanının dört köşesi arasına dizilir (klavye arkaya yatık: üst ve alt kenar aynı hizada değil)
                var k = y.klavyeKose;
                float hg = Mathf.Abs(k[1].x - k[0].x) * dg / aycTusSutun * 0.80f, hy = Mathf.Abs(k[2].y - k[0].y) * dy / aycTusSatir * 0.74f;
                hg = Mathf.Max(2f, hg);
                hy = Mathf.Max(2f, hy);
                for (int r = 0; r < aycTusSatir; r++)
                {
                    float v = (r + 0.5f) / aycTusSatir;
                    for (int c = 0; c < aycTusSutun; c++)
                    {
                        float u = (c + 0.5f) / aycTusSutun;
                        float x = Mathf.Lerp(Mathf.Lerp(k[0].x, k[1].x, u), Mathf.Lerp(k[2].x, k[3].x, u), v);
                        float yy = Mathf.Lerp(Mathf.Lerp(k[0].y, k[1].y, u), Mathf.Lerp(k[2].y, k[3].y, u), v);
                        ScKoy(aycTus[r * aycTusSutun + c], x * dg, yy * dy, hg, hy);
                    }
                }
                float kg = Mathf.Abs(k[3].x - k[0].x) * dg, ky = Mathf.Abs(k[3].y - k[0].y) * dy;
                ScKoy(aycKlavyeHale, (k[0].x + k[3].x) * 0.5f * dg, (k[0].y + k[3].y) * 0.5f * dy, kg * 1.35f, ky * 1.9f);
            }
            if (aycPin != null)
            {
                var h = y.harita;
                for (int i = 0; i < AycRotaYer.Length; i++)
                {
                    var e = i < aycRota.Count ? aycRota[i] : aycPin;
                    float cx = Mathf.Lerp(h.x0, h.x1, AycRotaYer[i].x) * dg, cy = Mathf.Lerp(h.y0, h.y1, AycRotaYer[i].y) * dy;
                    if (y.rota != null && y.rota.Length == AycRotaYer.Length && y.rota[i] != null && y.rota[i].Gecerli)
                    {
                        cx = y.rota[i].x * dg;
                        cy = y.rota[i].y * dy;
                    }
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
                aycDonem = AnaMenuIsik.SimdikiDonem();
                // 22.12: haritalar varsa akşam / gece düz ton yok (bütün resmi aynı oranda solduruyordu); haritalar boyar
                aycTon.style.backgroundColor = aycIcIsik != null && ScIcIsikDonemi(aycDonem) ? new Color(1f, 1f, 1f, 0f) : ScDonemTonu(aycDonem);
            }
            if (amAyarBolum != aycSecili)
            {
                aycSecili = amAyarBolum;
                aycSecimBas = simdi;
            }
            for (int i = 0; i < aycSev.Length; i++) aycSev[i] = Mathf.MoveTowards(aycSev[i], i == aycSecili ? 1f : 0f, dt * 2.5f);

            AycOrtamYaz(simdi, dusuk);
            // 22.12: iç ışık haritaları; floresan kırpışırken (AmgDip) ışık haritası da onunla kısılır
            ScIcIsikYaz(aycIcIsik, aycDonem, dt, AycIcIsikAksam, AycIcIsikGece, AmgDip(simdi - aycDipBas));
            AycVurguNefes(simdi);
            if (aycYer == null) return;
            AycDilSehirYaz(simdi, aycSev[0], aycSev[1]);
            AycSesYaz(simdi, aycSev[2], dusuk);
            AycEkranYaz(simdi, aycSev[3]);
            AycGrafikYaz(simdi, aycSev[4]);
            AycKlavyeYaz(simdi, aycSev[AmKlavyeBolumu], dusuk);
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
            // monitörün güç ışığı: beklemede yavaşça nefes alır, Ekran seçiliyken sürekli yanar
            float bekleme = 0.22f + 0.16f * Mathf.Sin(simdi * 1.6f);
            ScOpak(aycMonitorIsik, Mathf.Lerp(bekleme, 0.45f, aycSev[3]));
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
                // toon: yama tam opak, nefessiz (yarı saydam yama iki kademenin arasında ara ton üretirdi; AyarlarToon.uss)
                bool nefes = !aysToon && k.bolum == aycSecili && simdi - aycSecimBas > 0.5f;
                if (nefes)
                {
                    aycVurguYazildi[k.bolum] = true;
                    // yama = sahne + (yanık − sönük): 0,5 saydamlık ışığın yarısı demek (USS'teki .secili değeriyle aynı düzey)
                    k.vurgu.style.opacity = 0.50f + 0.05f * Mathf.Sin((simdi - aycSecimBas - 0.5f) * 1.15f + Mathf.PI * 0.5f);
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
                    aycKure.style.opacity = dil * 0.20f * Mathf.Clamp01(0.5f + 0.75f * Mathf.Sin(a));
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

        /// <summary>
        /// Ses: hoparlörün ışık halkası (her zaman çok hafif, seçiliyken ritimle atar), önünden yayılıp sönen ses dalgası
        /// halkaları, üstünden süzülüp sönen notalar.
        /// </summary>
        void AycSesYaz(float simdi, float ses, bool dusuk)
        {
            // ritim: saniyede ~2 vuruş; her vuruşta hızlı yükselip yavaş söner
            float vurus = Mathf.Repeat((simdi - aycSecimBas) * 2.0f, 1f);
            float atim = Mathf.Exp(-vurus * 4.5f);
            ScOpak(aycHoparlor, 0.05f + ses * (0.09f + 0.16f * atim));
            for (int i = 0; i < aycDalga.Count; i++)
            {
                var e = aycDalga[i];
                if (ses <= 0f || (dusuk && i > 0)) { AmcGizle(e); continue; }
                float u = Mathf.Repeat((simdi - aycSecimBas) / 1.5f + i / (float)aycDalga.Count, 1f);
                float olcek = 0.5f + 2.3f * u;
                e.style.scale = new Scale(new Vector3(olcek, olcek * 0.82f, 1f));
                e.style.opacity = ses * 0.38f * Mathf.Clamp01(u * 6f) * (1f - u) * (1f - u);
            }
            if (aycNota.Count == 0) return;
            var n = aycYer.hoparlor;
            float pm = n.m * aycDg;
            for (int i = 0; i < aycNota.Count; i++)
            {
                var e = aycNota[i];
                if (ses <= 0f) { AmcGizle(e); continue; }
                float f = AmgKarma(i + 11, 12.9898f);
                float u = Mathf.Repeat(simdi / (3.8f + 1.2f * f) + i / (float)aycNota.Count, 1f);
                float yon = i % 2 == 0 ? -1f : 1f;
                float x = n.x * aycDg + (yon * (0.012f + 0.05f * u) + 0.012f * Mathf.Sin(u * 7f + i * 1.9f)) * pm;
                float yy = n.y * aycDy - (0.02f + 0.125f * u) * pm;   // defterin yazı yüzeyinin altında kalır
                float olcek = Mathf.Clamp(0.05f * pm / 18f * (0.8f + 0.35f * u), 0.5f, 2.4f);
                e.style.translate = new Translate(x - 7f, yy - 9f);
                e.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
                e.style.rotate = new Rotate(new Angle(yon * 6f + 9f * Mathf.Sin(u * 6f + i), AngleUnit.Degree));
                e.style.opacity = ses * 0.8f * Mathf.Clamp01(u * 5f) * (1f - Mathf.SmoothStep(0.55f, 1f, u));
            }
        }

        /// <summary>Ekran: monitörün ekranı yumuşakça ışır (hafif nefes); 5 sn'de bir üstünden soldan sağa bir parıltı kayar.</summary>
        void AycEkranYaz(float simdi, float ekran)
        {
            if (aycMonitor == null) return;
            if (ekran <= 0f) { AmcGizle(aycMonitor); AmcGizle(aycMonitorHale); return; }
            float nefes = 0.5f + 0.5f * Mathf.Sin(simdi * 0.9f);
            aycMonitor.style.opacity = ekran * (0.06f + 0.025f * nefes);
            aycMonitorHale.style.opacity = ekran * (0.04f + 0.015f * nefes);
            float en = aycMonitor.resolvedStyle.width;
            if (float.IsNaN(en) || en < 2f) return;
            float u = Mathf.Repeat((simdi - aycSecimBas) / 5f, 1f);
            // döngünün ilk %28'inde ekranı geçer, gerisinde ekranın dışında bekler
            aycMonitorParilti.style.translate = new Translate((Mathf.Clamp01(u / 0.28f) * 1.5f - 0.35f) * en, 0f);
        }

        /// <summary>
        /// Klavye: tuşların arka ışığı hafifçe yanıp söner. Soldan sağa, hafif çapraz ilerleyen yavaş bir dalga (hücreler sırayla
        /// parlar), üstüne bütün klavyenin nefesi; ~0,3 sn'de bir rastgele tek bir tuş basılmış gibi parlayıp söner. Render'daki
        /// arka ışık sabit ve soluk: hareket yalnız buradan. Parlaklık ölçülü (en çok ~0,45). Düşük kalitede tek tuş parlaması yok.
        /// </summary>
        /// <summary>u368: klavye arka ışığı (eski RGB'li klavye render'ı için). Retro gri-beyaz klavyede kapalı.</summary>
        const bool KlavyeArkaIsik = false;

        void AycKlavyeYaz(float simdi, float klavye, bool dusuk)
        {
            if (aycTus.Count == 0) return;
            // u368 (Erman: "RGB olmasına gerek yok"): yeni retro klavyede arka ışık yok; hücreler ve hale hep gizli
            if (!KlavyeArkaIsik || klavye <= 0f)
            {
                foreach (var e in aycTus) AmcGizle(e);
                AmcGizle(aycKlavyeHale);
                return;
            }
            float t = simdi - aycSecimBas;
            float nefes = 0.5f + 0.5f * Mathf.Sin(t * 1.3f);
            ScOpak(aycKlavyeHale, klavye * (0.05f + 0.035f * nefes));
            // basılan tuş: her 0,32 sn'lik dilimde bir hücre; dilimin başında parlak, sonuna doğru söner
            float dilim = t / 0.32f;
            int sira = Mathf.FloorToInt(dilim);
            int basili = dusuk ? -1 : Mathf.FloorToInt(AmgKarma(sira + 7, 12.9898f) * aycTus.Count);
            float basis = Mathf.Exp(-(dilim - sira) * 3.2f);
            for (int r = 0; r < aycTusSatir; r++)
                for (int c = 0; c < aycTusSutun; c++)
                {
                    int i = r * aycTusSutun + c;
                    float dalga = 0.5f + 0.5f * Mathf.Sin(t * 2.4f - c * 0.52f - r * 0.35f);
                    float a = 0.07f + 0.06f * nefes + 0.20f * dalga * dalga * dalga;
                    if (i == basili) a += 0.30f * basis;
                    ScOpak(aycTus[i], klavye * Mathf.Min(0.48f, a));
                }
        }

        /// <summary>
        /// Grafik: fotoğraf makinesinin objektifinde küçük bir yansıma merceğin içinde döner ve yavaşça renk değiştirir
        /// (mor, turkuaz, kehribar: mercek kaplaması); 4,2 sn'de bir netleme halkası merceğin çevresinden içeri daralıp söner;
        /// gövdedeki küçük kırmızı ışık beklemede çok soluk, seçiliyken kayıt ışığı gibi yanıp söner.
        /// </summary>
        void AycGrafikYaz(float simdi, float grafik)
        {
            ScOpak(aycKameraIsik, 0.06f + grafik * (Mathf.Repeat(simdi - aycSecimBas, 1.2f) < 0.7f ? 0.50f : 0.10f));
            if (aycObjektif == null) return;
            if (grafik <= 0f) { AmcGizle(aycObjektif); AmcGizle(aycOdak); return; }
            var n = aycYer.objektif;
            float pm = n.m * aycDg, a = simdi * 0.9f;
            // yansımanın boyu ve yörüngesi merceğin ekrandaki yarıçapına göre (yerlesim.json > objektifKutu; eski fotoğraf
            // makinesinde 0,036 m: önceki sabit 0,034 / 0,017 / 0,015 m ile aynı; küçük aksiyon kamerasında merceğin içinde kalır)
            float yr = aycOdakBoy > 8f ? aycOdakBoy * 0.5f : 0.036f * pm;
            float boy = 0.94f * yr;
            aycObjektif.style.translate = new Translate(n.x * aycDg + 0.47f * yr * Mathf.Cos(a) - 8f, n.y * aycDy - 0.42f * yr * Mathf.Sin(a) - 8f);
            aycObjektif.style.scale = new Scale(new Vector3(boy / 16f, boy / 16f, 1f));
            aycObjektif.style.unityBackgroundImageTintColor = Color.HSVToRGB(Mathf.Repeat(0.55f + 0.35f * Mathf.Sin(simdi * 0.33f), 1f), 0.45f, 1f);
            aycObjektif.style.opacity = grafik * (0.30f + 0.06f * Mathf.Sin(simdi * 1.3f));
            // netleme: halka 1,35 kattan 0,62 kata daralır, sonunda kısa bir an parlayıp söner
            float u = Mathf.Repeat((simdi - aycSecimBas) / 4.2f, 1f);
            float q = Mathf.Clamp01(u / 0.22f);
            float olcek = Mathf.Lerp(1.35f, 0.62f, Mathf.SmoothStep(0f, 1f, q));
            aycOdak.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
            aycOdak.style.opacity = u > 0.30f ? 0f : grafik * 0.42f * Mathf.Clamp01(q * 4f) * (u < 0.22f ? 1f : 1f - (u - 0.22f) / 0.08f);
        }
    }
}
