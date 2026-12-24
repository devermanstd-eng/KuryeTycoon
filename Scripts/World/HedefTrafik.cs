using System;
using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehrin canlı araç trafiği (u405; yalnız görüntü: kurye, sipariş, denge ve kayıt bilmez). Ağ hedef_sehir.bytes'tan gelir
    /// (Tools/HedefSehir~/trafik.h): şerit yolları, kavşak bağlantıları, çatışma listeleri, ışıklar, park cepleri.
    ///  • Takip: öndekine göre hızlanma / yavaşlama (IDM). Dönüşe ve durma çizgisine yaklaşırken yavaşlar.
    ///  • Kavşak: araç bağlantıya girmeden onu ayırır; yolu kesişen bir bağlantı doluysa bekler. Tali yol ve karşıdan geleni kesen dönüş
    ///    yol verir. Çıkışta yer yoksa kavşağa girilmez. Dönel kavşakta içerdeki öncelikli, ada dolunca yeni araç giremez.
    ///  • Yön (u411): sağdan akış (şeritler üreticiden; Tools/HedefSehir~/core.h SAG).
    ///  • Işıklar (u411): her kavşağın evre düzeni veriden gelir, durum yalnız (kavşak, <see cref="Zaman"/>) ile hesaplanır
    ///    (<see cref="AracIsigi"/>, <see cref="YayaIsigi"/>): kırmızı+sarı 1 sn → yeşil → sarı 3 sn → hepsi kırmızı 2 sn → sıradaki evre;
    ///    sonda bütün araçlara kırmızı yaya evresi. Kesişen kollar hiç aynı anda yeşil değil. Araçlar, yayalar ve lambalar aynı yeri okur.
    ///    Zaman trafiğin kendi saatidir: oyun saatiyle başlar, onunla durur; hızlanması araçlarınki kadardır (en çok 3×), yoksa 32×'te
    ///    ışıklar araçların yetişemeyeceği hızda dönerdi. Kuryelerin yolculuk süresi (denge) ışıktan etkilenmez: ışıkta beklemezler.
    ///  • Sinyal ve stop lambası: dönüşten 30 m önce, park ederken, duraktan kalkarken ve dönel kavşaktan çıkarken sinyal (1,5 Hz); frende ve
    ///    dururken stop. Kameraya yakın araçların lambaları tek mesh'te toplanır (<see cref="LambaCiz"/>).
    ///  • Otobüsler duraklara yanaşır, kısa süre bekler; ışıksız geçitte yaya varsa araçlar durur (<see cref="GecitDolu"/>).
    ///  • Park: bir süre dolaşan otomobil boş cebe girer, bir süre durur, arkası boşken çıkar.
    ///  • Dünya kenarından çıkan araç başka bir yoldan geri girer. 80 sn kımıldamayan araç görüntü dışındaysa oradan alınır (kilit kalmasın).
    /// Birim kare (14 m). Aynı kurallar C++'ta denendi: 460 araç bir saat kilitlenmeden döner.
    /// </summary>
    public partial class HedefTrafik : MonoBehaviour
    {
        const float M = 14f;
        /// <summary>Yoldaki araç sayısı (park cepleri ayrı).</summary>
        public static int AracSayisi = 460;

        class Yol
        {
            public Vector2[] p; public float[] a, h;          // noktalar, yay uzunluğu, zeminden yükseklik (üst geçit)
            public float L, hiz;
            public int dug, isikDug, faz, sinif;
            public int tur;                                   // u420: 1 sanayi bölgesi, 2 gar yolu
            public bool yolVer, halka, ustte;                 // ustte: bir bölümü üst geçitte
            public float kurp = 1e6f;                         // u424: dönüş bağlantısının yaklaşık yarıçapı (m)
            public int donus;                                 // kavşak bağlantısı: -1 sola, 1 sağa, 0 düz
            public int[] son, cak;
            public int[] gecNo; public float[] gecS;          // ışıksız yaya geçitleri: numarası, durulacak yer
            public float[] durS, durKay;                      // otobüs durakları: yeri, bordüre kayma
            public readonly List<int> kardes = new List<int>(), once = new List<int>(), cep = new List<int>();
            public readonly List<int> ar = new List<int>();   // araçlar, önden arkaya
            public readonly List<int> rez = new List<int>();  // bu bağlantıyı ayıran araçlar
        }

        struct Cep { public int yol, kim; public float s, aci; public Vector2 p; public bool dolu; }
        /// <summary>Bir mercek: direğin tabanı, tabandan kayma (z yukarı), baktığı yön, yarıçap. tur: 0 kırmızı 1 sarı 2 yeşil 3 duran 4 yürüyen adam.</summary>
        struct Sinyal { public Vector2 taban; public Vector3 kay; public float aci, r; public int tur, dug, grup; }

        /// <summary>Yaya geçidi: yolun ekseninde orta nokta, yolun yönü, taşıt yolunun yarı eni, zebranın boyu; dug: ışıklı düğüm (−1 ışıksız).</summary>
        public struct Gecit { public Vector2 p, yon; public float yari, boy; public int dug; public bool ada; }

        class Evre { public int[] yesil; public bool yaya; public float kay, cevrim; }

        // evre süreleri (sn); üretici çevrimi aynı sayılarla kaydırır (trafik.h > evreKur)
        const float KirmiziSari = 1f, SariSure = 3f, HepsiKirmizi = 2f, YayaYesil = 8f, YayaYanip = 4f, YayaBosalt = 5f;

        class Dugum
        {
            public readonly List<int> cember = new List<int>();
            public int sinir;
        }

        enum Durum { Suruyor, ParkaGiriyor, Parkta, Cikiyor, Disarida }

        class Arac
        {
            public Transform t;
            public int yol = -1, onceki = -1, onceki2 = -1, nx = -1, cep = -1;      // onceki2 yalnız onceki varken geçerli
            public float s, v, boy, kat, sayac, bekle, yolculuk, hedefYol, duran;
            public bool agir, isikta, oturdu;
            // u423: polis ve ambulans; cakar görevde (mavi ışık döner), cakarSure: hâlin bitmesine kalan, cakarU / cakarV: tavan çubuğunun yeri (kare)
            public bool gorevli, cakar;
            public float cakarSure, cakarU, cakarV;
            // u424 körüklü otobüs: t ön parça, arka ve halkalar onun altında; onBoy: t'nin ortasından burna (kare)
            public bool midi;
            public Transform arka;
            public Transform[] halka;
            public float onBoy;
            public int filo;                                  // u420: 1 fabrikaların tırı / kamyonu, 2 garın taksisi / otobüsü
            // otobüs: yanaştığı durak (yolun durS sırası), bekleme; kayYol / kayS / kayD: bordüre kayan izi
            public bool otobus;
            public float en, yuk;                             // kare; lambaların yeri
            public int sinyal;                                // -1 sol, 1 sağ, 0 yok
            public bool fren;
            public int durak = -1, sonDurak = -1, sonDurakYol = -1, kayYol = -1;
            public float durakSure, kayS, kayD;
            public Durum durum;
            // en son yerleştirildiği hâl (Update): durum aynı ve yol farkı gözle görülmüyorsa yeniden hesaplanmaz
            public int sonYol = -2; public float sonS; public Vector3 yer;
            public Vector2 cepYer; public float cepAci;
            public readonly List<int> rez = new List<int>();
        }

        static Yol[] yollar;
        static Cep[] cepler;
        static Sinyal[] sinyaller;
        static Gecit[] gecitler;
        // hizmet araçlarının şablonları (veriden; Tools/HedefSehir~/arac_hizmet.h). Sayıları sabit, rastgele otomobil havuzuna girmezler
        static int[] taksiler = new int[0], uygulamalar = new int[0], polisler = new int[0], ambulanslar = new int[0];
        // otobüsler (arac_otobus.h): 12 m, midibüs, tur otobüsü; körüklünün önü, arkası (aynı sıra = aynı hat) ve körük halkası
        static int[] sehirOto = new int[0], midiler = new int[0], turlar = new int[0], korukOn = new int[0], korukArka = new int[0], korukHalka = new int[0];
        static Evre[] evreler;                                // düğüm → evre düzeni (ışıksız null)
        static int dugumSayisi;
        public static bool Var => yollar != null && yollar.Length > 0;

        Dugum[] dugumler;
        readonly List<Arac> araclar = new List<Arac>();
        readonly List<int> girisler = new List<int>();
        System.Random rng;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { yollar = null; cepler = null; sinyaller = null; gecitler = null; evreler = null; GecitDolu = null; zaman = 0.0; }

        // ---------------------------------------------------------------- ışıkların durumu (tek kaynak)

        static double zaman;
        /// <summary>Trafiğin saati (sn). Yalnız trafik adımı ilerletir; duraklatınca durur.</summary>
        public static double Zaman => zaman;

        /// <summary>Yaya geçitleri (HedefYaya da okur). GecitDolu[i]: ışıksız geçitte karşıya geçen ya da geçmek üzere olan yaya var.</summary>
        public static Gecit[] Gecitler => gecitler;
        public static bool[] GecitDolu;

        static float EvreZamani(Evre e) { double t = (zaman + e.kay) % e.cevrim; return (float)t; }

        /// <summary>Bir evrenin araç ışığı: 0 yeşil, 1 sarı, 2 kırmızı, 3 kırmızı + sarı.</summary>
        public static int AracIsigi(int dug, int evre)
        {
            var e = dug >= 0 && dug < evreler.Length ? evreler[dug] : null;
            if (e == null) return 0;
            float t = EvreZamani(e);
            for (int i = 0; i < e.yesil.Length; i++)
            {
                float sure = KirmiziSari + e.yesil[i] + SariSure + HepsiKirmizi;
                if (t < sure)
                {
                    if (i != evre) return 2;
                    return t < KirmiziSari ? 3 : t < KirmiziSari + e.yesil[i] ? 0 : t < sure - HepsiKirmizi ? 1 : 2;
                }
                t -= sure;
            }
            return 2;       // yaya evresi
        }

        /// <summary>Yaya ışığı: 0 kırmızı, 1 yeşil, 2 yeşil yanıp sönüyor (başlama, geçiyorsan bitir).</summary>
        public static int YayaIsigi(int dug)
        {
            var e = dug >= 0 && dug < evreler.Length ? evreler[dug] : null;
            if (e == null || !e.yaya) return 0;
            float t = EvreZamani(e) - (e.cevrim - (YayaYesil + YayaYanip + YayaBosalt));
            return t < 0f ? 0 : t < YayaYesil ? 1 : t < YayaYesil + YayaYanip ? 2 : 0;
        }

        // ---------------------------------------------------------------- veri

        /// <summary>Trafik ağını okur (HedefSehir.Yukle çağırır); p ağın sonuna ilerler.</summary>
        public static void Oku(byte[] b, ref int p)
        {
            int q = p;
            int I() { int v = BitConverter.ToInt32(b, q); q += 4; return v; }
            float F() { float v = BitConverter.ToSingle(b, q); q += 4; return v; }
            int S() { int v = BitConverter.ToInt16(b, q); q += 2; return v; }
            var y = new Yol[I()];
            dugumSayisi = I();
            for (int i = 0; i < y.Length; i++)
            {
                int n = BitConverter.ToUInt16(b, q); q += 2;
                var r = y[i] = new Yol { p = new Vector2[n], h = new float[n], a = new float[n] };
                for (int k = 0; k < n; k++) { float x = F(); r.p[k] = new Vector2(x, F()); }
                for (int k = 0; k < n; k++) { r.h[k] = b[q++] / 30f / M; r.ustte |= r.h[k] > 0f; }
                for (int k = 1; k < n; k++) r.a[k] = r.a[k - 1] + (r.p[k] - r.p[k - 1]).magnitude;
                r.L = r.a[n - 1];
                r.hiz = F(); r.dug = S(); r.isikDug = S(); r.faz = (sbyte)b[q++];
                int bay = b[q++];
                r.yolVer = (bay & 1) != 0; r.halka = (bay & 2) != 0; r.sinif = (bay >> 2) & 7; r.tur = bay >> 5;
                r.son = new int[b[q++]]; for (int k = 0; k < r.son.Length; k++) r.son[k] = I();
                r.gecNo = new int[b[q++]]; r.gecS = new float[r.gecNo.Length];
                for (int k = 0; k < r.gecNo.Length; k++) { r.gecNo[k] = S(); r.gecS[k] = F(); }
                r.durS = new float[b[q++]]; r.durKay = new float[r.durS.Length];
                for (int k = 0; k < r.durS.Length; k++) { r.durS[k] = F(); r.durKay[k] = F(); }
                r.cak = new int[b[q++]]; for (int k = 0; k < r.cak.Length; k++) r.cak[k] = I();
            }
            foreach (var r in y)
            {
                if (r.dug < 0 || r.halka) continue;
                Vector2 u = r.p[1] - r.p[0], w = r.p[r.p.Length - 1] - r.p[r.p.Length - 2];
                float aciFark = Vector2.SignedAngle(u, w);          // artı: sola
                r.donus = aciFark > 28f ? -1 : aciFark < -28f ? 1 : 0;
                if (r.donus != 0) r.kurp = r.L * M / (Mathf.Abs(aciFark) * Mathf.Deg2Rad);
            }
            for (int i = 0; i < y.Length; i++)
                foreach (int s in y[i].son)
                {
                    y[s].once.Add(i);
                    foreach (int z in y[i].son) if (z != s) y[s].kardes.Add(z);
                }
            var c = new Cep[I()];
            for (int i = 0; i < c.Length; i++)
            {
                c[i].yol = I(); c[i].s = F(); float x = F(); c[i].p = new Vector2(x, F()); c[i].aci = F(); c[i].dolu = b[q++] != 0; c[i].kim = -1;
                y[c[i].yol].cep.Add(i);
            }
            var ev = new Evre[dugumSayisi];
            int evSay = I();
            for (int i = 0; i < evSay; i++)
            {
                int d = S();
                var e = new Evre { yesil = new int[b[q++]] };
                for (int k = 0; k < e.yesil.Length; k++) { e.yesil[k] = b[q++]; e.cevrim += KirmiziSari + e.yesil[k] + SariSure + HepsiKirmizi; }
                e.yaya = b[q++] != 0;
                if (e.yaya) e.cevrim += YayaYesil + YayaYanip + YayaBosalt;
                e.kay = F();
                if (d >= 0 && d < ev.Length && e.cevrim > 0f) ev[d] = e;
            }
            var g = new Sinyal[I()];
            for (int i = 0; i < g.Length; i++)
            {
                float x = F(), z = F(), kx = F(), kz = F(), h = F();
                g[i].taban = new Vector2(x, z); g[i].kay = new Vector3(kx, kz, h); g[i].aci = F(); g[i].r = F();
                g[i].tur = b[q++]; g[i].dug = S(); g[i].grup = b[q++];
            }
            var gc = new Gecit[I()];
            for (int i = 0; i < gc.Length; i++)
            {
                float x = F(), z = F(), aci = F();
                gc[i].p = new Vector2(x, z); gc[i].yon = new Vector2(Mathf.Cos(aci), Mathf.Sin(aci));
                gc[i].yari = F(); gc[i].boy = F(); gc[i].dug = S(); gc[i].ada = b[q++] != 0;
            }
            int[] Liste() { var l = new int[I()]; for (int i = 0; i < l.Length; i++) l[i] = I(); return l; }
            int[] tk = Liste(), uy = Liste(), po = Liste();
            sehirOto = Liste(); midiler = Liste(); turlar = Liste(); korukOn = Liste(); korukArka = Liste(); korukHalka = Liste(); ambulanslar = Liste();
            taksiler = tk; uygulamalar = uy; polisler = po;
            p = q;
            yollar = y; cepler = c; sinyaller = g; evreler = ev; gecitler = gc; GecitDolu = new bool[gc.Length];
        }

        // ---------------------------------------------------------------- kurulum

        /// <summary>Şeritlerin orta çizgileri (kare) ve kavşak bağlantısı olup olmadıkları; hava izleri (HedefHavaIz) tekerlek izini bunlardan çizer.</summary>
        public static IEnumerable<(Vector2[] p, bool kavsak)> SeritCizgileri()
        {
            if (yollar == null) yield break;
            foreach (var y in yollar) yield return (y.p, y.dug >= 0);
        }

        public static void Kur(Transform kok)
        {
            if (!HedefSehir.Acik || !Var) return;
            YikamaCepleri();         // HedefTrafik.Yikama.cs
            kok.gameObject.AddComponent<HedefTrafik>().Hazirla();
        }

        float R() => (float)rng.NextDouble();

        void Hazirla()
        {
            rng = new System.Random(9001);
            var modeller = new List<int>();
            foreach (var g in new[] { "araba", "ticari", "otobus", "otobuskoruk", "kamyon" }) modeller.AddRange(HedefSehir.Grup(g));
            HedefSehir.TopluDoldur(modeller);        // yakın modeller birlikte, iş parçacıklarında
            foreach (var y in yollar) { y.ar.Clear(); y.rez.Clear(); }
            for (int i = 0; i < cepler.Length; i++) cepler[i].kim = -1;
            dugumler = new Dugum[dugumSayisi];
            for (int i = 0; i < dugumler.Length; i++) dugumler[i] = new Dugum();
            zaman = GameClock.I != null ? GameClock.I.TotalMinutes * 30.0 % 86400.0 : 0.0;
            for (int i = 0; i < yollar.Length; i++)
            {
                var y = yollar[i];
                if (y.halka) dugumler[y.dug].cember.Add(i);
                if (y.once.Count == 0 && y.hiz * M > 15f) girisler.Add(i);
            }
            foreach (var d in dugumler)
            {
                float l = 0f;
                foreach (int y in d.cember) l += yollar[y].L;
                d.sinir = Mathf.Max(2, (int)(l * M / 10.5f));
            }

            // araçlar yol uzunluğuna göre dağılır (ana yollar daha kalabalık)
            var pay = new float[yollar.Length];
            float top = 0f;
            for (int i = 0; i < yollar.Length; i++)
            {
                var y = yollar[i];
                if (y.dug < 0 && y.L >= 12f / M && y.tur == 0) top += y.L * (y.hiz * M > 20f ? 0.75f : y.sinif == 1 ? 1.6f : y.sinif == 2 ? 1.1f : 0.3f);
                pay[i] = top;
            }
            int filo = FiloKur();
            for (int n = filo; n < AracSayisi; n++)
            {
                float z = R();
                int hz = n - filo;                                // önce polis, taksi, uygulama aracı; kalanı karışık
                var hl = hz < Polis ? polisler : hz < Polis + Taksi ? taksiler : hz < Polis + Taksi + Uygulama ? uygulamalar : hz < Polis + Taksi + Uygulama + Ambulans ? ambulanslar : null;
                var a = hl != null && hl.Length > 0 ? Yeni("araba", hl[rng.Next(hl.Length)]) : z >= 0.91f && z < 0.97f ? YeniOtobus(true) : Yeni(z < 0.82f ? "araba" : z < 0.91f ? "ticari" : "kamyon");
                if (a == null) break;
                a.hedefYol = (200f + R() * 1500f) / M;
                if (hl != null && hl.Length > 0 && (hl == polisler || hl == ambulanslar))
                {
                    bool pol = hl == polisler;
                    a.gorevli = true;
                    a.cakarU = pol ? -0.08f / M : a.onBoy - 2.15f / M;       // arac_hizmet.h HZ_CAKAR, arac_ambulans.h AM_CUBUK
                    a.cakarV = (pol ? 0.33f : 0.42f) / M;
                    a.hedefYol = float.MaxValue;                  // sokağa park etmez: yoldaki sayısı değişmez
                    a.cakar = hz < 2 || hz == Polis + Taksi + Uygulama; a.cakarSure = CakarSuresi(a.cakar);
                }
                for (int d = 0; d < 200 && a.yol < 0; d++)
                {
                    int y = Array.BinarySearch(pay, R() * top);
                    if (y < 0) y = ~y;
                    y = Mathf.Clamp(y, 0, yollar.Length - 1);
                    if (yollar[y].dug >= 0 || yollar[y].L < 12f / M) continue;
                    float s = 4f / M + R() * (yollar[y].L - 8f / M);
                    bool bos = true;
                    foreach (int k in yollar[y].ar) if (Mathf.Abs(araclar[k].s - s) < 14f / M + a.boy * 0.5f) bos = false;
                    if (!bos) continue;
                    a.yol = y; a.s = s; a.v = yollar[y].hiz * 0.5f;
                }
                int no = araclar.Count - 1;
                if (a.yol < 0) { a.durum = Durum.Disarida; a.sayac = R() * 20f; a.t.gameObject.SetActive(false); continue; }
                a.nx = Sec(a, a.yol);
                Gir(no, a.yol);
            }
            for (int i = 0; i < cepler.Length; i++)
            {
                if (!cepler[i].dolu) continue;
                var a = Yeni("araba");
                if (a == null) break;
                a.cep = i; a.sayac = R() * 200f; a.cepYer = cepler[i].p; a.cepAci = cepler[i].aci;
                cepler[i].kim = araclar.Count - 1;
                Parkta(a);
            }
            for (int i = 0; i < araclar.Count; i++) if (araclar[i].durum != Durum.Disarida) Yerlestir(araclar[i]);
            IsikKur();
            Debug.Log($"Kurye Tycoon · trafik: {yollar.Length} şerit yolu, {araclar.Count} araç, {cepler.Length} park cebi, {sinyaller.Length} ışık merceği, {gecitler.Length} yaya geçidi");
        }

        const int SanayiFilo = 26, GarTaksi = 7, GarOtobus = 4;
        /// <summary>Yoldaki polis, taksi, uygulama aracı (gar taksileriyle 30 taksi : 20 uygulama) ve ambulans. Toplam araç sayısının içinde.</summary>
        const int Polis = 10, Taksi = 23, Uygulama = 20, Ambulans = 3;

        // körüklünün ölçüleri (m; arac_otobus.h ile aynı): burundan ön dingil, orta dingil, eklem, arka dingil; parçaların boyu
        const float KorukBoy = 17.95f, KorukD1 = 2.72f, KorukD2 = 8.62f, KorukEklem = 10.10f, KorukD3 = 14.59f, KorukOnBoy = 9.65f, KorukArkaBoy = 7.40f, KorukAra = 0.45f;
        int korukluSay;

        /// <summary>Hat otobüsü: çoğu 12 m, bir kısmı midibüs, en çok 5 körüklü (yalnız genel trafikte; garın dar dönüşüne girmez), tek tük tur otobüsü.</summary>
        Arac YeniOtobus(bool genel)
        {
            float z = R();
            if (genel && korukluSay < 5 && z < 0.30f && korukOn.Length > 0 && korukArka.Length == korukOn.Length && korukHalka.Length > 0) return YeniKoruklu();
            if (genel && z > 0.92f && turlar.Length > 0) return Yeni("otobus", turlar[rng.Next(turlar.Length)]);
            if (z < 0.50f && midiler.Length > 0)
            {
                var m = Yeni("otobus", midiler[rng.Next(midiler.Length)]);
                if (m != null) m.midi = true;
                return m;
            }
            return sehirOto.Length > 0 ? Yeni("otobus", sehirOto[rng.Next(sehirOto.Length)]) : Yeni("otobus");
        }

        Arac YeniKoruklu()
        {
            int k = rng.Next(korukOn.Length);
            // parçalar kir kaydından önce asılır: AracKiri hepsini tek araç sayar
            var a = Yeni("otobus", korukOn[k], (kok, arac) =>
            {
                arac.arka = Parca(kok, korukArka[k], "Arka");
                arac.halka = new Transform[3];
                for (int i = 0; i < 3; i++) arac.halka[i] = Parca(kok, korukHalka[0], "Körük");
            });
            if (a == null) return null;
            korukluSay++;
            a.boy = KorukBoy / M; a.onBoy = KorukOnBoy * 0.5f / M;
            return a;
        }

        static Transform Parca(Transform kok, int sablon, string ad)
        {
            var t = new GameObject(ad).transform;
            t.SetParent(kok, false);
            HedefSehir.TrafikAraci(sablon, t);
            AracKiri.Olc(sablon);
            return t;
        }

        /// <summary>Görev 25-60 sn, sonra 100-260 sn devriye: aynı anda birkaç aracın ışığı döner.</summary>
        float CakarSuresi(bool gorevde) => gorevde ? 25f + R() * 35f : 100f + R() * 160f;

        /// <summary>
        /// Fabrika bölgelerinin kamyonları ile garın taksi ve otobüsleri (u420): bölge yollarına yayılarak başlar, <see cref="Sec"/> onları
        /// dönüp dolaşıp yine oraya götürür. Toplam araç sayısı değişmez. Kurulan araç sayısını döndürür.
        /// </summary>
        int FiloKur()
        {
            var yer = new List<int>[3];
            for (int k = 1; k < 3; k++) yer[k] = new List<int>();
            for (int i = 0; i < yollar.Length; i++) if (yollar[i].tur > 0 && yollar[i].tur < 3 && yollar[i].dug < 0 && yollar[i].L > 24f / M) yer[yollar[i].tur].Add(i);
            int n = 0;
            for (int k = 0; k < SanayiFilo + GarTaksi + GarOtobus; k++)
            {
                int f = k < SanayiFilo ? 1 : 2;
                if (yer[f].Count == 0) continue;
                bool taksi = f == 2 && k < SanayiFilo + GarTaksi && taksiler.Length > 0;
                var a = taksi ? Yeni("araba", taksiler[rng.Next(taksiler.Length)]) : f == 1 ? Yeni("kamyon") : YeniOtobus(false);
                if (a == null) continue;
                a.filo = f;
                a.hedefYol = float.MaxValue;              // filo aracı sokağa park etmez
                n++;
                for (int d = 0; d < 40 && a.yol < 0; d++)
                {
                    int y = yer[f][(k + d) % yer[f].Count];
                    float s = a.boy * 0.5f + 1f / M + R() * Mathf.Max(0f, yollar[y].L - a.boy - 4f / M);
                    bool bos = true;
                    foreach (int o in yollar[y].ar) if (Mathf.Abs(araclar[o].s - s) < 6f / M + (a.boy + araclar[o].boy) * 0.5f) bos = false;
                    if (bos) { a.yol = y; a.s = s; a.v = yollar[y].hiz * 0.5f; }
                }
                if (a.yol < 0) { a.durum = Durum.Disarida; a.sayac = R() * 40f; a.t.gameObject.SetActive(false); continue; }
                a.nx = Sec(a, a.yol);
                Gir(araclar.Count - 1, a.yol);
            }
            return n;
        }

        readonly Dictionary<string, List<int>> gruplar = new Dictionary<string, List<int>>();
        readonly Queue<int> sonModeller = new Queue<int>();

        Arac Yeni(string grup, int model = -1, Action<Transform, Arac> ek = null)
        {
            if (!gruplar.TryGetValue(grup, out var l))
            {
                gruplar[grup] = l = HedefSehir.Grup(grup);
                l.RemoveAll(k => Array.IndexOf(taksiler, k) >= 0 || Array.IndexOf(uygulamalar, k) >= 0 || Array.IndexOf(polisler, k) >= 0 || Array.IndexOf(ambulanslar, k) >= 0);
            }
            if (l.Count == 0 && grup != "araba") return Yeni("araba");
            if (l.Count == 0) return null;
            // benzer araçlar arka arkaya gelmesin (aynı modelin çeşitleri yan yana numaralı)
            int m = l[rng.Next(l.Count)];
            for (int d = 0; d < 10; d++)
            {
                bool yakin = false;
                foreach (int s in sonModeller) if (Mathf.Abs(s - m) < 6) yakin = true;
                if (!yakin) break;
                m = l[rng.Next(l.Count)];
            }
            if (model >= 0) m = model;
            sonModeller.Enqueue(m);
            if (sonModeller.Count > 9) sonModeller.Dequeue();
            var go = new GameObject(grup == "otobus" ? "Otobüs" : "Araba");      // FarHuzmeleri adlara bakar
            go.transform.SetParent(transform, false);
            if (!HedefSehir.TrafikAraci(m, go.transform)) { Destroy(go); return null; }
            var bilgi = HedefSehir.SablonBilgisi(m);
            float boy = bilgi.en;
            var a = new Arac { onBoy = boy * 0.5f / M, t = go.transform, boy = boy / M, kat = 0.88f + R() * 0.24f, agir = boy > 6.5f, otobus = grup == "otobus", en = bilgi.derin / M, yuk = bilgi.boy / M };
            ek?.Invoke(go.transform, a);
            AracKiri.TrafikEkle(go.transform, m);
            araclar.Add(a);
            return a;
        }

        // ---------------------------------------------------------------- benzetim

        Vector2 Nokta(int yol, float s, out Vector2 yon, out float h)
        {
            var y = yollar[yol];
            int lo = 1, hi = y.a.Length - 1;
            while (lo < hi) { int o = (lo + hi) >> 1; if (y.a[o] < s) lo = o + 1; else hi = o; }
            float l = y.a[lo] - y.a[lo - 1], t = l > 1e-6f ? Mathf.Clamp01((s - y.a[lo - 1]) / l) : 0f;
            Vector2 d = y.p[lo] - y.p[lo - 1];
            yon = l > 1e-6f ? d / l : Vector2.right;
            h = Mathf.Lerp(y.h[lo - 1], y.h[lo], t);
            return y.p[lo - 1] + d * t;
        }

        /// <summary>Aracın önündeki / arkasındaki nokta (yol sınırını aşarsa komşu yolda).</summary>
        Vector2 Uzak(Arac a, float fark, out Vector2 yon, out float h)
        {
            float s = a.s + fark;
            int y = a.yol;
            if (s > yollar[y].L && a.nx >= 0) { s -= yollar[y].L; y = a.nx; }
            else if (s < 0f && a.onceki >= 0)
            {
                s += yollar[a.onceki].L; y = a.onceki;
                if (s < 0f && a.onceki2 >= 0) { s += yollar[a.onceki2].L; y = a.onceki2; }     // körüklünün arkası iki yol geride olabilir
            }
            var p = Nokta(y, s, out yon, out h);
            if (s < 0f) p += yon * s;                                                          // yolun başından önce: düz uzatılır
            if (a.kayD > 0f && y == a.kayYol)
            {
                // durağa yanaşan otobüs: 16 m önceden bordüre kayar, kalkınca 18 m'de şeride döner
                float u = (s - a.kayS) * M;
                float k = u < 0f ? Mathf.SmoothStep(0f, 1f, (u + 18f) / 13f) : 1f - Mathf.SmoothStep(0f, 1f, (u - 7f) / 13f);
                p += new Vector2(yon.y, -yon.x) * (a.kayD * Mathf.Clamp01(k));
            }
            return p;
        }

        /// <summary>Şeridin sonundaki ışık araç için: 0 geç, 1 sarı, 2 dur (kırmızı + sarı da dur).</summary>
        static int Isik(Yol y) { int h = AracIsigi(y.isikDug, y.faz); return h == 3 ? 2 : h; }

        readonly List<float> agirlik = new List<float>();

        int Sec(Arac a, int yol)
        {
            var s = yollar[yol].son;
            if (s.Length == 0) return -1;
            agirlik.Clear();
            float top = 0f;
            int yikama = s.Length > 1 ? YikamaYonu(a, s) : -1;      // kirli araç yakındaki yıkamaya yönelir
            foreach (int c in s)
            {
                int h = yollar[c].son.Length == 0 ? c : yollar[c].son[0];
                float g = 1f;
                if (yollar[c].halka || yollar[h].halka) g = 1.6f;
                else if (yollar[h].sinif == 3) g = a.midi ? 0.18f : a.agir ? 0.04f : 0.22f;
                else if (yollar[h].sinif == 1) g = 1.3f;
                float u = yollar[c].hiz * M;
                if (u < 4f) g *= 0.15f; else if (u < 7f) g *= 0.6f;
                int tr = yollar[h].tur;
                if (tr == 1) g *= a.filo == 1 ? 14f : a.agir && !a.otobus ? 0.8f : 0.08f;
                else if (tr == 2) g *= a.filo == 2 ? 12f : a.agir ? 0.02f : 0.3f;
                else if (a.filo == 1) g *= yollar[h].hiz * M > 18f ? 3f : 0.4f;             // fabrika kamyonu çevre yolunda kalır
                if (a.arka != null) g *= yollar[c].kurp < 10f ? 0.03f : yollar[h].sinif == 3 || tr != 0 ? 0.01f : 1f;      // körüklü: geniş dönüş, ana yollar
                if (c == yikama) g *= 5f;
                // sıkışık yola az girilir
                var l = yollar[h].ar;
                if (l.Count > 0 && araclar[l[l.Count - 1]].v < 1f / M && araclar[l[l.Count - 1]].s < 16f / M) g *= 0.12f;
                else g /= 1f + l.Count * (16f / M) / Mathf.Max(yollar[h].L, 0.5f);
                agirlik.Add(g); top += g;
            }
            float r = R() * top;
            for (int i = 0; i < s.Length; i++) { r -= agirlik[i]; if (r <= 0f) return s[i]; }
            return s[s.Length - 1];
        }

        void Gir(int no, int yol)
        {
            var l = yollar[yol].ar;
            int k = 0;
            while (k < l.Count && araclar[l[k]].s >= araclar[no].s) k++;
            l.Insert(k, no);
        }

        /// <summary>Araç c bağlantısına girebilir mi.</summary>
        bool Izin(int no, int c)
        {
            var a = araclar[no]; var y = yollar[c];
            if (!y.halka)
            {
                int h = y.son.Length == 0 ? -1 : y.son[0];
                if (h >= 0 && yollar[h].ar.Count > 0 && (a.bekle < 40f || yollar[a.yol].faz >= 0))      // ışıklı kavşak hiç tıkanmaz
                {
                    var o = araclar[yollar[h].ar[yollar[h].ar.Count - 1]];
                    if (o.s - o.boy * 0.5f < a.boy + 2f / M && o.v < 1.5f / M) return false;      // çıkışta yer yok
                }
                var d = dugumler[y.dug];
                if (d.cember.Count > 0 && !yollar[a.yol].halka)
                {
                    int n = 0;
                    foreach (int k in d.cember)
                    {
                        n += yollar[k].ar.Count;
                        foreach (int g in yollar[k].once) if (!yollar[g].halka) n += yollar[g].ar.Count;
                    }
                    if (n >= d.sinir) return false;
                }
            }
            if (a.bekle < 28f)
                foreach (int d in y.cak)
                {
                    foreach (int k in yollar[d].rez) if (k != no) return false;
                    foreach (int k in yollar[d].ar) if (k != no) return false;
                }
            if (y.yolVer && a.bekle < 14f)
                foreach (int d in y.cak)
                {
                    if (yollar[d].yolVer && !yollar[d].halka) continue;
                    foreach (int o in yollar[d].once)
                    {
                        if (o == a.yol) continue;
                        var z = yollar[o];
                        if (z.faz >= 0 && Isik(z) == 2) continue;
                        foreach (int k in z.ar)
                        {
                            var b = araclar[k];
                            if (b.nx == d)
                            {
                                float u = z.L - b.s;
                                if (z.halka ? u < 7f / M : u < b.v * 2.6f + 4f / M && b.v > 1f / M) return false;
                            }
                            if (!z.halka) break;
                        }
                    }
                }
            return true;
        }

        /// <summary>Aracın yakması gereken sinyal. D: şeridin sonuna kalan yol.</summary>
        int SinyalSec(Arac a, Yol y, float D)
        {
            if (a.durum == Durum.Cikiyor) return -1;                                   // park yerinden çıkış
            if (a.cep >= 0) return 1;                                                  // sağdaki boş yere girecek
            if (a.durak >= 0) return a.durakSure < 1.6f ? -1 : 1;                      // durağa yanaşan / kalkmak üzere olan otobüs
            if (a.kayD > 0f && a.kayYol == a.yol && a.s > a.kayS && a.s < a.kayS + 14f / M) return -1;
            if (y.halka) return a.nx >= 0 && !yollar[a.nx].halka ? 1 : 0;              // dönel kavşaktan çıkış
            if (y.dug >= 0) return y.donus;
            if (a.nx < 0 || D > 30f / M) return 0;
            return yollar[a.nx].donus;
        }

        void RezBirak(int no, Arac a)
        {
            foreach (int c in a.rez) yollar[c].rez.Remove(no);
            a.rez.Clear();
        }

        void Parkta(Arac a)
        {
            a.durum = Durum.Parkta; a.v = 0f; a.oturdu = false;
            a.t.name = "Park";          // farları sönük
            a.sinyal = 0; a.fren = false;
        }

        void Disari(int no, Arac a, float sure)
        {
            RezBirak(no, a);
            if (a.cep >= 0) { cepler[a.cep].kim = -1; a.cep = -1; }
            if (a.yol >= 0) yollar[a.yol].ar.Remove(no);
            a.yol = a.onceki = a.nx = -1;
            a.durum = Durum.Disarida; a.sayac = sure; a.duran = 0f; a.bekle = 0f;
            a.t.gameObject.SetActive(false);
        }

        static float Takip(float v, float bosluk, float ondeki, float s0)
        {
            const float A = 1.9f / M, B = 2.6f / M;
            bosluk = Mathf.Max(bosluk, 0.05f / M);
            float s = s0 + Mathf.Max(0f, v * 1.15f + v * (v - ondeki) / (2f * Mathf.Sqrt(A * B)));
            return s * s / (bosluk * bosluk);
        }

        static bool Gorunur(Vector3 p)
        {
            var cam = Camera.main;
            if (cam == null) return false;
            var v = cam.WorldToViewportPoint(p);
            return v.z > 0f && v.x > -0.05f && v.x < 1.05f && v.y > -0.05f && v.y < 1.05f && (MapCamera.I == null || MapCamera.I.Zoom > 0.25f);
        }

        void Adim(float dt)
        {
            zaman += dt;
            for (int i = 0; i < araclar.Count; i++)
            {
                var a = araclar[i];
                // yalnız ışık: görevdeki araç da trafik kurallarına uyar
                if (a.gorevli && (a.cakarSure -= dt) <= 0f) { a.cakar = !a.cakar; a.cakarSure = CakarSuresi(a.cakar); }
                if (a.durum == Durum.Disarida)
                {
                    a.sayac -= dt;
                    if (a.sayac > 0f || girisler.Count == 0) continue;
                    int g = girisler[rng.Next(girisler.Count)];
                    var l0 = yollar[g].ar;
                    if (l0.Count > 0 && araclar[l0[l0.Count - 1]].s < 25f / M) { a.sayac = 1f; continue; }
                    a.yol = g; a.onceki = -1; a.s = 0f; a.v = yollar[g].hiz * 0.8f; a.durum = Durum.Suruyor;
                    a.nx = Sec(a, g);
                    Gir(i, g);
                    a.t.gameObject.SetActive(true);
                    continue;
                }
                if (a.durum == Durum.Parkta)
                {
                    a.sayac -= dt;
                    if (a.sayac > 0f) continue;
                    var c = cepler[a.cep]; var yc = yollar[c.yol];
                    float s = c.s + 5.5f / M;
                    bool ok = s < yc.L - 3f / M;
                    foreach (int k in yc.ar)
                    {
                        float u = araclar[k].s - s;
                        if (u > -(araclar[k].v * 3.2f + 9f / M) && u < 8f / M) { ok = false; break; }
                    }
                    if (!ok) { a.sayac = 0.5f; continue; }
                    a.yol = c.yol; a.onceki = -1; a.s = s; a.v = 1f / M; a.durum = Durum.Cikiyor; a.sayac = 0f;
                    a.nx = Sec(a, a.yol);
                    Gir(i, a.yol);
                    cepler[a.cep].kim = -1; a.cep = -1;
                    a.yolculuk = 0f; a.hedefYol = (400f + R() * 1500f) / M;
                    a.t.name = "Araba";
                    continue;
                }

                var y = yollar[a.yol];
                float vm = y.hiz * a.kat, bosluk = 1e9f, onHiz = 0f;
                int sira = y.ar.IndexOf(i);
                if (sira > 0) { var o = araclar[y.ar[sira - 1]]; bosluk = o.s - a.s - (o.boy + a.boy) * 0.5f; onHiz = o.v; }
                float D = y.L - a.s;
                int nx = a.nx;
                if (y.dug >= 0)         // aynı yerden ayrılan komşu bağlantıdaki araç
                    foreach (int k in y.kardes) foreach (int o in yollar[k].ar)
                    {
                        var b = araclar[o];
                        if (b.s <= a.s || b.s >= a.s + 7f / M || b.s >= 9f / M) continue;
                        float g = b.s - a.s - (b.boy + a.boy) * 0.5f;
                        if (g < bosluk) { bosluk = g; onHiz = b.v; }
                    }
                if (sira == 0 && nx >= 0)
                {
                    float u = D;
                    int c = nx;
                    for (int z = 0; z < 3 && c >= 0 && u < 60f / M; z++)
                    {
                        var q = yollar[c];
                        if (q.ar.Count > 0)
                        {
                            var o = araclar[q.ar[q.ar.Count - 1]];
                            float g = u + o.s - (o.boy + a.boy) * 0.5f;
                            if (g < bosluk) { bosluk = g; onHiz = o.v; }
                            break;
                        }
                        if (z == 0)
                            foreach (int k in q.kardes) foreach (int o in yollar[k].ar)
                            {
                                var b = araclar[o];
                                if (b.s >= 8f / M) continue;
                                float g = u + b.s - (b.boy + a.boy) * 0.5f;
                                if (g < bosluk) { bosluk = g; onHiz = b.v; }
                            }
                        u += q.L;
                        c = q.son.Length == 1 ? q.son[0] : -1;
                    }
                    float vn = yollar[nx].hiz * a.kat;
                    vm = Mathf.Min(vm, Mathf.Sqrt(vn * vn + 2f * 2.2f / M * Mathf.Max(0f, D)));
                }
                float dur = 1e9f;
                a.isikta = false;
                // u411: yeşilde ayırdığı kavşağa daha girmeden kırmızı yandıysa (kuyrukta kaldı) hakkını bırakır
                // u420: tren ya da tramvay için kapanan geçitte de (duracak yeri varsa)
                if (nx >= 0 && a.rez.Contains(nx) && ((y.faz >= 0 && Isik(y) != 0) || HedefRay.GecitKapali(yollar[nx].dug)) && D > a.v * a.v * M / (2f * 3.5f) + a.boy * 0.5f)
                {
                    yollar[nx].rez.Remove(i);
                    a.rez.Remove(nx);
                }
                if (nx >= 0 && yollar[nx].dug >= 0 && !a.rez.Contains(nx))
                {
                    float fren = a.v * a.v * M / (2f * 2.6f) + 7f / M;
                    bool kirmizi = false;
                    if (y.faz >= 0)
                    {
                        int q = Isik(y);
                        kirmizi = q == 2 || (q == 1 && D > a.v * a.v * M / (2f * 3.5f));
                    }
                    kirmizi |= HedefRay.GecitKapali(yollar[nx].dug);      // tren ya da tramvay geçiyor
                    if (kirmizi) { dur = D; a.bekle = 0f; a.isikta = true; }
                    else if (D < fren && sira == 0)
                    {
                        if (Izin(i, nx)) { yollar[nx].rez.Add(i); a.rez.Add(nx); }
                        else { dur = D; if (a.v < 0.4f / M) a.bekle += dt; }
                    }
                    else if (D < fren * 1.6f) dur = D;
                }

                // u411: ışıksız yaya geçidi: yaya varsa çizgide dur (duramayacak kadar yakınsa geçer)
                float frenYolu = a.v * a.v * M / (2f * 4f) + a.boy * 0.5f - 0.4f / M;
                for (int k = 0; k < y.gecNo.Length; k++)
                {
                    float u = y.gecS[k] - a.s;
                    if (u > frenYolu && u < 40f / M && GecitDolu[y.gecNo[k]]) dur = Mathf.Min(dur, u);
                }
                if (sira == 0 && nx >= 0 && D < 40f / M)
                {
                    var q = yollar[nx];
                    for (int k = 0; k < q.gecNo.Length; k++)
                        if (GecitDolu[q.gecNo[k]] && D + q.gecS[k] > frenYolu) dur = Mathf.Min(dur, D + q.gecS[k]);
                }

                // u411: otobüs durağı
                if (a.otobus && a.durum == Durum.Suruyor && y.durS.Length > 0)
                {
                    if (a.durak < 0)
                        for (int k = 0; k < y.durS.Length; k++)
                        {
                            if (a.sonDurakYol == a.yol && a.sonDurak == k) continue;
                            float u = y.durS[k] - a.s;
                            if (u < a.v * a.v * M / (2f * 1.8f) + 2f / M || u > 60f / M) continue;
                            a.durak = k; a.durakSure = 7f + R() * 7f;
                            a.kayYol = a.yol; a.kayS = y.durS[k]; a.kayD = y.durKay[k];
                            break;
                        }
                    if (a.durak >= 0)
                    {
                        float u = y.durS[a.durak] - a.s;
                        dur = Mathf.Min(dur, u + a.boy * 0.5f - 0.3f / M);
                        vm = Mathf.Min(vm, Mathf.Sqrt(2f * 1.3f / M * Mathf.Max(0f, u)) + 1f / M);
                        if (u < 2.5f / M && a.v < 0.25f / M)
                        {
                            a.isikta = true;                  // bekleyiş: "sıkıştı" sayılmaz
                            a.durakSure -= dt;
                            if (a.durakSure <= 0f) { a.sonDurak = a.durak; a.sonDurakYol = a.yol; a.durak = -1; }
                        }
                    }
                }

                // park
                if (a.durum == Durum.Suruyor && a.cep < 0 && !a.agir && y.cep.Count > 0)
                    foreach (int c in y.cep)
                    {
                        // çok kirli araç yolunun bitmesini beklemeden yıkamaya girer
                        if (a.yolculuk <= a.hedefYol && !(c >= yikamaBas && AracKiri.TrafikKiri(a.t) > CokKirli)) continue;
                        if (cepler[c].kim >= 0 || !YikamaUygun(c, a.t)) continue;
                        float u = cepler[c].s - 6.5f / M - a.s;
                        if (u > 6f / M && u < 30f / M) { cepler[c].kim = i; a.cep = c; a.cepYer = cepler[c].p; a.cepAci = cepler[c].aci; break; }
                    }
                if (a.durum == Durum.Suruyor && a.cep >= 0)
                {
                    float u = cepler[a.cep].s - 6.5f / M - a.s;
                    if (u < 1f / M || (u < 4f / M && a.v < 0.3f / M)) { a.durum = Durum.ParkaGiriyor; a.sayac = 0f; }
                    else dur = Mathf.Min(dur, u + a.boy * 0.5f + 0.3f / M);
                    vm = Mathf.Min(vm, 5f / M);
                }
                if (a.durum == Durum.ParkaGiriyor)
                {
                    a.sinyal = 1; a.fren = true;
                    a.sayac += dt / 3.2f; a.v = 0f;
                    if (a.sayac >= 1f)
                    {
                        a.sayac = ParkSuresi(a.cep, 40f + R() * 200f);
                        y.ar.Remove(i);
                        RezBirak(i, a);
                        a.yol = a.onceki = a.nx = -1;
                        Parkta(a);
                    }
                    continue;
                }
                if (a.durum == Durum.Cikiyor)
                {
                    a.sayac += dt / 2.6f;
                    vm = Mathf.Min(vm, 3.5f / M);
                    if (a.sayac >= 1f) a.durum = Durum.Suruyor;
                }

                float w = a.v / Mathf.Max(vm, 0.1f / M);
                float ac = 1f - w * w * w * w, e = 0f;
                if (bosluk < 1e8f) e = Takip(a.v, bosluk, onHiz, 2f / M);
                if (dur < 1e8f) e = Mathf.Max(e, Takip(a.v, dur - a.boy * 0.5f + 0.3f / M, 0f, 0.6f / M));
                float ivme = Mathf.Max(1.9f / M * (Mathf.Max(ac, -3f) - e), -7f / M);
                a.v = Mathf.Max(0f, a.v + ivme * dt);
                a.fren = ivme < -0.7f / M || a.v < 0.15f / M;
                a.sinyal = SinyalSec(a, y, D);
                float ds = a.v * dt;
                if (bosluk < 1e8f) ds = Mathf.Min(ds, Mathf.Max(0f, bosluk - 0.3f / M));
                a.s += ds; a.yolculuk += ds;
                if (a.v > 1f / M) a.bekle = 0f;
                a.duran = a.v < 0.1f / M && !a.isikta ? a.duran + dt : 0f;
                if (a.duran > 80f && a.cep < 0)
                {
                    if (!Gorunur(a.t.position)) { Disari(i, a, 1f); continue; }
                    a.duran = 70f;
                }

                while (a.s >= yollar[a.yol].L)
                {
                    int o = a.yol;
                    float kalan = a.s - yollar[o].L;
                    if (a.nx < 0) { Disari(i, a, 2f + R() * 10f); break; }
                    if (yollar[a.nx].dug >= 0 && !a.rez.Contains(a.nx)) { a.s = yollar[o].L - 0.01f / M; a.v = 0f; break; }
                    yollar[o].ar.Remove(i);
                    a.onceki2 = a.onceki; a.onceki = o; a.yol = a.nx; a.s = kalan;
                    a.durak = -1;
                    Gir(i, a.yol);
                    a.nx = Sec(a, a.yol);
                }
                if (a.yol >= 0 && a.s > a.boy * 0.5f + 0.5f / M)
                    for (int k = a.rez.Count - 1; k >= 0; k--)
                    {
                        int c = a.rez[k];
                        if (c == a.yol || c == a.nx) continue;
                        yollar[c].rez.Remove(i);
                        a.rez.RemoveAt(k);
                    }
            }
        }

        // ---------------------------------------------------------------- görüntü

        /// <summary>Aracı yoluna koyar: ön ve arka dingilin yerinden yön ve eğim (dönüşte arka teker içten gelir, rampada burnu kalkar).</summary>
        void Yerlestir(Arac a)
        {
            if (a.arka != null) { YerlestirKoruklu(a); return; }
            Vector2 on, arka;
            float ho = 0f, ha = 0f;
            float yari = a.boy * 0.31f;
            if (a.durum == Durum.Parkta)
            {
                var d = new Vector2(Mathf.Cos(a.cepAci), Mathf.Sin(a.cepAci));
                on = a.cepYer + d * yari; arka = a.cepYer - d * yari;
            }
            else
            {
                on = Uzak(a, yari, out _, out ho);
                arka = Uzak(a, -yari, out _, out ha);
                if (a.durum == Durum.ParkaGiriyor || a.durum == Durum.Cikiyor)
                {
                    // cep ile şerit arasında S: önce burun, sonra kuyruk
                    var d = new Vector2(Mathf.Cos(a.cepAci), Mathf.Sin(a.cepAci));
                    Vector2 co = a.cepYer + d * yari, ca = a.cepYer - d * yari;
                    float t = Mathf.Clamp01(a.sayac);
                    if (a.durum == Durum.ParkaGiriyor)
                    {
                        on = S(on, co, d, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(t * 1.25f)));
                        arka = S(arka, ca, d, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(t * 1.25f - 0.25f)));
                    }
                    else
                    {
                        on = S(co, on, d, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(t * 1.25f)));
                        arka = S(ca, arka, d, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(t * 1.25f - 0.25f)));
                    }
                }
            }
            var po = new Vector3(on.x, on.y, Arazi.Z(on.x, on.y) - ho);
            var pa = new Vector3(arka.x, arka.y, Arazi.Z(arka.x, arka.y) - ha);
            var ileri = po - pa;
            if (ileri.sqrMagnitude < 1e-8f) return;
            ileri.Normalize();
            // yerel +X ileri, −Z yukarı
            a.yer = (po + pa) * 0.5f;
            a.t.localPosition = a.yer;      // model asfalt yüzeyine göre (şablonda 8,5 cm yukarıda)
            a.t.localRotation = Durus(ileri, (on + arka) * 0.5f, ho + ha > 0.01f);
        }

        /// <summary>Yerel +X ileri, −Z yukarı duruş; üst geçitte eğim araziden okunmaz.</summary>
        static Quaternion Durus(Vector3 ileri, Vector2 p, bool ustte)
        {
            var yukari = Vector3.ProjectOnPlane(ustte ? Vector3.back : HedefSehir.Egim(p.x, p.y) * Vector3.back, ileri).normalized;
            return Quaternion.LookRotation(-yukari, Vector3.Cross(-yukari, ileri));
        }

        /// <summary>
        /// Körüklü otobüs (u424): ön parçanın iki dingili ve arka parçanın dingili şeridin izinde, arka parça eklemden çekilir; dönemeçte
        /// kırılır. Körüğün üç halkası iki parçanın arasını açıya göre bölüşür.
        /// </summary>
        void YerlestirKoruklu(Arac a)
        {
            Vector3 Iz(float burundan, out float h)
            {
                var p = Uzak(a, (KorukBoy * 0.5f - burundan) / M, out _, out h);
                return new Vector3(p.x, p.y, Arazi.Z(p.x, p.y) - h);
            }
            Vector3 p1 = Iz(KorukD1, out float h1), p2 = Iz(KorukD2, out float h2), p3 = Iz(KorukD3, out float h3);
            var u = p1 - p2;
            if (u.sqrMagnitude < 1e-8f) return;
            u.Normalize();
            var eklem = p1 - u * ((KorukEklem - KorukD1) / M);
            var v = eklem - p3;
            v = v.sqrMagnitude < 1e-8f ? u : v.normalized;
            a.yer = p1 - u * ((KorukOnBoy * 0.5f - KorukD1) / M);
            a.t.localPosition = a.yer;
            a.t.localRotation = Durus(u, a.yer, h1 + h2 > 0.01f);
            var ters = Quaternion.Inverse(a.t.localRotation);
            var orta = eklem - v * ((KorukAra + KorukArkaBoy * 0.5f) / M);
            var don = ters * Durus(v, orta, h2 + h3 > 0.01f);
            a.arka.localPosition = ters * (orta - a.yer);
            a.arka.localRotation = don;
            var ara = (u + v).normalized;
            for (int k = 0; k < 3; k++)
            {
                a.halka[k].localPosition = ters * (eklem + ara * ((1 - k) * 0.29f / M) - a.yer);
                a.halka[k].localRotation = Quaternion.Slerp(Quaternion.identity, don, (k + 1) * 0.25f);
            }
        }

        static Vector2 S(Vector2 a, Vector2 b, Vector2 d, float t)
        {
            float k = Mathf.Abs(Vector2.Dot(b - a, d)) * 0.5f, u = 1f - t;
            return a * (u * u * u) + (a + d * k) * (3f * u * u * t) + (b - d * k) * (3f * u * t * t) + b * (t * t * t);
        }

        void Update()
        {
            if (dugumler == null) return;
            var saat = GameClock.I;
            if (saat != null && !saat.Paused && !saat.EventPause)
            {
                float hiz = Mathf.Clamp(Mathf.Sqrt(saat.SpeedMultiplier), 1f, 3f);
                float dt = Mathf.Min(Time.deltaTime, 0.1f) * hiz;
                int n = Mathf.Max(1, Mathf.CeilToInt(dt / 0.05f));
                for (int k = 0; k < n; k++) Adim(dt / n);
                float esik = GorusHazirla();
                yerKare++;
                for (int i = 0; i < araclar.Count; i++)
                {
                    var a = araclar[i];
                    if (a.durum == Durum.Disarida) { a.sonYol = -2; continue; }
                    if (a.durum == Durum.Parkta && a.oturdu) continue;
                    if (a.durum == Durum.Suruyor)
                    {
                        // duran araç ve pikselin beşte birinden az ilerleyen: görüntü aynı; ekran dışındaki sekiz karede bir yerleşir
                        if (a.sonYol == a.yol && Mathf.Abs(a.s - a.sonS) <= esik) continue;
                        if (a.sonYol != -2 && (yerKare + i) % 8 != 0 && !Gorus(a.yer)) continue;
                        a.sonYol = a.yol; a.sonS = a.s;
                    }
                    else a.sonYol = -2;
                    Yerlestir(a);
                    if (a.durum == Durum.Parkta) a.oturdu = true;      // park eden araç bir kez yerleşir
                }
            }
            IsikCiz();
            LambaCiz();
        }

        int yerKare;
        bool gorusVar;
        readonly Plane[] duzlemler = new Plane[6];

        /// <summary>Kameranın görüş düzlemlerini hazırlar; döner: ekranda pikselin beşte birine denk gelen yol (kare, en yakın zeminde).</summary>
        float GorusHazirla()
        {
            var cam = Camera.main;
            gorusVar = cam != null;
            if (!gorusVar) return 0f;
            GeometryUtility.CalculateFrustumPlanes(cam, duzlemler);
            float boy = cam.orthographic ? cam.orthographicSize * 2f
                      : Mathf.Max(0f, -cam.transform.position.z - 4f) * 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            return 0.2f * boy / Mathf.Max(1, cam.pixelHeight);
        }

        /// <summary>Nokta görüşte ya da yakınında mı (4 kare pay: aracın gövdesi, alçak güneşte uzun gölgesi ve atlanan karelerdeki yolu).</summary>
        bool Gorus(Vector3 p)
        {
            if (!gorusVar) return true;
            for (int i = 0; i < 6; i++) if (duzlemler[i].GetDistanceToPoint(p) < -4f) return false;
            return true;
        }

        // ---------------------------------------------------------------- far huzmeleri

        Arac farArac;                             // huzmesi çizilen araç (temsilci bir kez kurulur, kare başına çöp yok)
        Func<float, float> farYuksek;

        /// <summary>Yolda giden ve ekranda olan her aracın huzmesini verir (u420). Park eden araç sönüktür.</summary>
        public static void Farlar(FarHuzmeleri far) { if (ornek != null) ornek.FarlarCiz(far); }

        void FarlarCiz(FarHuzmeleri far)
        {
            if (dugumler == null) return;
            GorusHazirla();
            if (farYuksek == null) farYuksek = d => OnYukseklik(farArac, farArac.boy * 0.5f + d);
            foreach (var a in araclar)
            {
                if (a.durum == Durum.Disarida || a.durum == Durum.Parkta || !Gorus(a.yer)) continue;
                Vector3 ileri = a.t.localRotation * Vector3.right;
                var yon = new Vector2(ileri.x, ileri.y);
                if (yon.sqrMagnitude < 1e-6f) continue;
                yon.Normalize();
                // önündeki üç yoldan biri üst geçitteyse yükseklik şeritten okunur
                bool ustte = false;
                for (int y = a.yol, k = 0; y >= 0 && k < 3 && !ustte; k++) { ustte = yollar[y].ustte; y = Sonraki(a, y); }
                farArac = a;
                far.Ekle((Vector2)a.yer + yon * (a.onBoy - 0.1f / M), yon, a.agir ? 0.8f : 0.62f, Mathf.Max(0.30f, a.en * 2.1f), ustte ? farYuksek : null);
            }
            farArac = null;
        }

        int Sonraki(Arac a, int yol) => yol == a.yol ? a.nx : yollar[yol].son.Length > 0 ? yollar[yol].son[0] : -1;

        /// <summary>Aracın ortasından fark kadar ilerideki yolun araziden yüksekliği (üst geçit).</summary>
        float OnYukseklik(Arac a, float fark)
        {
            int y = a.yol;
            float s = a.s + fark;
            for (int k = 0; k < 4 && s > yollar[y].L; k++)
            {
                int c = Sonraki(a, y);
                if (c < 0) break;
                s -= yollar[y].L; y = c;
            }
            Nokta(y, Mathf.Min(s, yollar[y].L), out _, out float h);
            return h;
        }

        // ---------------------------------------------------------------- sinyal ve stop lambaları

        Mesh lambaMesh;
        MeshRenderer lambaCizer;
        readonly List<Vector3> lambaV = new List<Vector3>(), lambaN = new List<Vector3>(), lambaU1 = new List<Vector3>();
        readonly List<Vector2> lambaU0 = new List<Vector2>();
        readonly List<Color32> lambaC = new List<Color32>();
        readonly List<int> lambaT = new List<int>();
        const float LambaMenzil = 13f;            // kare: kameranın baktığı yerden uzaklık
        static readonly Color32 SinyalRenk = new Color32(255, 150, 24, 255), StopRenk = new Color32(255, 34, 26, 255), CakarRenk = new Color32(44, 112, 255, 255);

        void LambaCiz()
        {
            if (!isikGolgelendirici || isikMat == null) return;
            var cam = Camera.main;
            bool gorunur = cam != null && (MapCamera.I == null || MapCamera.I.Zoom > 0.4f);
            if (lambaMesh == null)
            {
                if (!gorunur) return;
                lambaMesh = new Mesh { name = "Araç lambaları" };
                lambaMesh.MarkDynamic();
                var go = new GameObject("Araç lambaları");
                go.transform.SetParent(transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = lambaMesh;
                lambaCizer = go.AddComponent<MeshRenderer>();
                lambaCizer.sharedMaterial = isikMat;
                lambaCizer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                lambaCizer.receiveShadows = false;
            }
            lambaV.Clear(); lambaN.Clear(); lambaU0.Clear(); lambaU1.Clear(); lambaC.Clear(); lambaT.Clear();
            if (gorunur)
            {
                // bakılan yer: kamera ışınının zemini (z = 0) kestiği nokta
                Vector3 kp = cam.transform.position, kf = cam.transform.forward;
                Vector2 odak = Mathf.Abs(kf.z) > 0.05f ? (Vector2)(kp + kf * (-kp.z / kf.z)) : (Vector2)kp;
                bool yan = zaman * 1.5 % 1.0 < 0.55;                // 1,5 Hz
                foreach (var a in araclar)
                {
                    if (a.durum == Durum.Disarida || a.durum == Durum.Parkta) continue;
                    bool sinyal = a.sinyal != 0 && yan;
                    if (!sinyal && !a.fren && !a.cakar) continue;
                    var p = a.t.localPosition;
                    if (((Vector2)p - odak).sqrMagnitude > LambaMenzil * LambaMenzil) continue;
                    // yerel +X ileri, −Z yukarı; +Y sola
                    Vector3 ileri = a.t.localRotation * Vector3.right, yukari = a.t.localRotation * Vector3.back, sol = a.t.localRotation * Vector3.up;
                    float uc = a.onBoy - 0.05f / M, yari = a.en * 0.5f - 0.17f / M;
                    float hOn = (a.yuk > 2.4f / M ? 0.85f : 0.70f) / M, hArka = (a.yuk > 2.4f / M ? 1.05f : 0.86f) / M;
                    // arka lambalar: körüklüde arka parçanın kuyruğu
                    Vector3 kuyruk = p - ileri * uc, geri = -ileri, solA = sol, yukA = yukari;
                    if (a.arka != null)
                    {
                        var q = a.t.localRotation * a.arka.localRotation;
                        geri = q * Vector3.left; solA = q * Vector3.up; yukA = q * Vector3.back;
                        kuyruk = p + a.t.localRotation * a.arka.localPosition + geri * ((KorukArkaBoy * 0.5f - 0.05f) / M);
                    }
                    if (sinyal)
                    {
                        Lamba(p + ileri * uc + sol * (-a.sinyal * yari) + yukari * hOn, ileri, 0.085f / M, SinyalRenk);
                        Lamba(kuyruk + solA * (-a.sinyal * yari) + yukA * hArka, geri, 0.085f / M, SinyalRenk);
                    }
                    if (a.cakar)
                    {
                        // sol ve sağ sırayla ikişer kez çakar (araçtan araca kaymış)
                        float t = (float)((zaman * 1.35 + a.kat * 7.0) % 1.0);
                        float yari2 = t < 0.5f ? t : t - 0.5f;
                        if (yari2 < 0.11f || (yari2 > 0.18f && yari2 < 0.29f))
                        {
                            var k = p + ileri * a.cakarU + sol * (t < 0.5f ? a.cakarV : -a.cakarV) + yukari * (a.yuk - 0.045f / M);
                            Lamba(k + ileri * (0.13f / M), ileri, 0.10f / M, CakarRenk);
                            Lamba(k - ileri * (0.13f / M), -ileri, 0.10f / M, CakarRenk);
                        }
                    }
                    if (a.fren)
                        for (int z = -1; z < 2; z += 2)
                            Lamba(kuyruk + solA * (z * (yari - (a.otobus ? 0f : 0.17f / M))) + yukA * hArka, geri, 0.095f / M, StopRenk);
                }
            }
            bool dolu = lambaV.Count > 0;
            if (lambaCizer.enabled != dolu) lambaCizer.enabled = dolu;
            if (!dolu) return;
            lambaMesh.Clear();
            lambaMesh.SetVertices(lambaV);
            lambaMesh.SetNormals(lambaN);
            lambaMesh.SetUVs(0, lambaU0);
            lambaMesh.SetUVs(1, lambaU1);
            lambaMesh.SetColors(lambaC);
            lambaMesh.SetTriangles(lambaT, 0, false);
            lambaMesh.bounds = new Bounds(new Vector3(CityMap.Width * 0.5f, CityMap.Height * 0.5f, 0f), new Vector3(400f, 400f, 40f));
        }

        void Lamba(Vector3 p, Vector3 yon, float r, Color32 c)
        {
            for (int h = 0; h < 2; h++)
            {
                int b = lambaV.Count;
                for (int k = 0; k < 4; k++)
                {
                    lambaV.Add(p); lambaN.Add(yon); lambaC.Add(c);
                    lambaU0.Add(new Vector2(k == 0 || k == 3 ? -1f : 1f, k < 2 ? -1f : 1f));
                    lambaU1.Add(new Vector3(r, 0f, h));
                }
                lambaT.Add(b); lambaT.Add(b + 1); lambaT.Add(b + 2); lambaT.Add(b); lambaT.Add(b + 2); lambaT.Add(b + 3);
            }
        }

        // ---------------------------------------------------------------- yanan ışıklar

        // Bütün mercekler tek mesh: mercek başına 8 köşe (göz + hale). Konumlar sabit; durum yalnız köşe renginin a'sı
        // (0 sönük, 128 yanıp sönen, 255 yanık). Yalnız durumu değişen kavşağın köşeleri yazılır, renk dizisi değiştiği karede yüklenir.

        Mesh isikMesh;
        MeshRenderer isikCizer;
        Material isikMat;
        bool isikGolgelendirici;
        Color32[] isikC;
        int[][] dugSinyal;                                    // düğüm → mercekleri
        int[] dugDurum;                                       // düğümün son yazılan durumu
        static readonly int GeceId = Shader.PropertyToID("_Gece"), ZamanId = Shader.PropertyToID("_Zaman");
        static readonly Color32[] IsikRenk =
        {
            new Color32(255, 62, 44, 0), new Color32(255, 178, 40, 0), new Color32(64, 236, 132, 0), new Color32(255, 62, 44, 0), new Color32(64, 236, 132, 0)
        };

        void IsikKur()
        {
            int n = sinyaller.Length;
            if (n == 0) return;
            var sh = Shader.Find("KuryeTycoon/HedefIsik");
            isikGolgelendirici = sh != null && sh.isSupported;
            if (isikGolgelendirici) isikMat = new Material(sh) { name = "Trafik ışıkları" };
            else
            {
                Debug.LogWarning("Kurye Tycoon · trafik: KuryeTycoon/HedefIsik bulunamadı ya da derlenmedi, ışıklar düz karelerle çizilir.");
                var ornek = SpriteFactory.Create("malzeme", transform, false, Color.white, Vector3.zero, 1f, 0);
                isikMat = new Material(ornek.sharedMaterial);
                Destroy(ornek.gameObject);
            }
            var v = new Vector3[n * 8];
            var nr = new Vector3[n * 8];
            var u0 = new Vector2[n * 8];
            var u1 = new Vector3[n * 8];
            isikC = new Color32[n * 8];
            var t = new int[n * 12];
            var say = new int[dugumSayisi];
            foreach (var g in sinyaller) say[g.dug]++;
            dugSinyal = new int[dugumSayisi][];
            dugDurum = new int[dugumSayisi];
            for (int i = 0; i < dugumSayisi; i++) { dugSinyal[i] = new int[say[i]]; dugDurum[i] = -1; say[i] = 0; }
            for (int i = 0; i < n; i++)
            {
                var g = sinyaller[i];
                dugSinyal[g.dug][say[g.dug]++] = i;
                float z = Arazi.Z(g.taban.x, g.taban.y) - g.kay.z;      // yükseklik direğin tabanından (kol yokuşta da düz)
                var yon = new Vector3(Mathf.Cos(g.aci), Mathf.Sin(g.aci), 0f);
                var orta = new Vector3(g.taban.x + g.kay.x, g.taban.y + g.kay.y, z);
                var yan = Vector3.Cross(yon, Vector3.back);
                for (int h = 0; h < 2; h++)
                    for (int k = 0; k < 4; k++)
                    {
                        int q = i * 8 + h * 4 + k;
                        var kose = new Vector2(k == 0 || k == 3 ? -1f : 1f, k < 2 ? -1f : 1f);
                        // gölgelendirici yoksa köşe doğrudan yerinde (hale dörtgeni çizilmez)
                        v[q] = isikGolgelendirici ? orta : orta + (yan * kose.x + Vector3.back * kose.y) * (h == 0 ? g.r * 0.8f : 0f);
                        nr[q] = yon;
                        u0[q] = isikGolgelendirici ? kose : Vector2.one * 0.5f;
                        u1[q] = new Vector3(g.r, g.tur < 3 ? 0f : g.tur - 2f, h);
                        isikC[q] = IsikRenk[g.tur];
                    }
                for (int h = 0; h < 2; h++)
                {
                    int b = i * 8 + h * 4, q = i * 12 + h * 6;
                    t[q] = b; t[q + 1] = b + 1; t[q + 2] = b + 2; t[q + 3] = b; t[q + 4] = b + 2; t[q + 5] = b + 3;
                }
            }
            isikMesh = new Mesh { name = "Trafik ışıkları", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            isikMesh.MarkDynamic();
            isikMesh.vertices = v;
            isikMesh.normals = nr;
            isikMesh.uv = u0;
            isikMesh.SetUVs(1, u1);
            isikMesh.colors32 = isikC;
            isikMesh.triangles = t;
            isikMesh.bounds = new Bounds(new Vector3(CityMap.Width * 0.5f, CityMap.Height * 0.5f, 0f), new Vector3(400f, 400f, 40f));
            var go = new GameObject("Trafik ışıkları");
            go.transform.SetParent(transform, false);
            go.AddComponent<MeshFilter>().sharedMesh = isikMesh;
            isikCizer = go.AddComponent<MeshRenderer>();
            isikCizer.sharedMaterial = isikMat;
            isikCizer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            isikCizer.receiveShadows = false;
        }

        void IsikCiz()
        {
            if (isikMesh == null) return;
            bool gorunur = MapCamera.I == null || MapCamera.I.Zoom > 0.22f;
            if (isikCizer.enabled != gorunur) isikCizer.enabled = gorunur;
            if (!gorunur) return;
            if (isikGolgelendirici)
            {
                isikMat.SetFloat(GeceId, DayNight.Night01);
                isikMat.SetFloat(ZamanId, (float)(zaman % 1000.0));
            }
            bool kirli = false;
            for (int d = 0; d < dugumSayisi; d++)
            {
                var liste = dugSinyal[d];
                var e = evreler[d];
                if (liste.Length == 0 || e == null) continue;
                // durum özeti: evre başına 2 bit, yaya 2 bit
                int yaya = YayaIsigi(d), oz = yaya;
                for (int k = 0; k < e.yesil.Length; k++) oz = oz << 2 | AracIsigi(d, k);
                if (oz == dugDurum[d]) continue;
                dugDurum[d] = oz;
                kirli = true;
                foreach (int i in liste)
                {
                    var g = sinyaller[i];
                    byte a;
                    if (g.tur >= 3) a = g.tur == 3 ? (byte)(yaya == 0 ? 255 : 0) : (byte)(yaya == 1 ? 255 : yaya == 2 ? (isikGolgelendirici ? 128 : 255) : 0);
                    else
                    {
                        int h = AracIsigi(d, g.grup);
                        a = (byte)((g.tur == 0 ? h >= 2 : g.tur == 1 ? h == 1 || h == 3 : h == 0) ? 255 : 0);
                    }
                    for (int k = 0; k < 8; k++) isikC[i * 8 + k].a = a;
                }
            }
            if (kirli) isikMesh.colors32 = isikC;
        }

        void OnDestroy()
        {
            if (isikMesh != null) Destroy(isikMesh);
            if (lambaMesh != null) Destroy(lambaMesh);
            if (isikMat != null) Destroy(isikMat);
        }
    }
}
