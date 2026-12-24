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
    ///  • Işıklar: iki faz; bekleyen yoksa yeşil uzar, karşı fazda bekleyen varsa değişir. Yanan merceği burası çizer.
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
            public bool yolVer, halka;
            public int[] son, cak;
            public readonly List<int> kardes = new List<int>(), once = new List<int>(), cep = new List<int>();
            public readonly List<int> ar = new List<int>();   // araçlar, önden arkaya
            public readonly List<int> rez = new List<int>();  // bu bağlantıyı ayıran araçlar
        }

        struct Cep { public int yol, kim; public float s, aci; public Vector2 p; public bool dolu; }
        struct Sinyal { public Vector3 p; public float aci, aralik; public int dug, faz; }

        class Dugum
        {
            public int faz, hal;                              // hal: 0 yeşil, 1 sarı, 2 hepsi kırmızı
            public float t;
            public readonly List<int>[] gir = { new List<int>(), new List<int>() };
            public readonly List<int> cember = new List<int>();
            public int sinir;
        }

        enum Durum { Suruyor, ParkaGiriyor, Parkta, Cikiyor, Disarida }

        class Arac
        {
            public Transform t;
            public int yol = -1, onceki = -1, nx = -1, cep = -1;
            public float s, v, boy, kat, sayac, bekle, yolculuk, hedefYol, duran;
            public bool agir, isikta, oturdu;
            public Durum durum;
            public Vector2 cepYer; public float cepAci;
            public readonly List<int> rez = new List<int>();
        }

        static Yol[] yollar;
        static Cep[] cepler;
        static Sinyal[] sinyaller;
        static int dugumSayisi;
        public static bool Var => yollar != null && yollar.Length > 0;

        Dugum[] dugumler;
        readonly List<Arac> araclar = new List<Arac>();
        readonly List<int> girisler = new List<int>();
        System.Random rng;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { yollar = null; cepler = null; sinyaller = null; }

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
                for (int k = 0; k < n; k++) r.h[k] = b[q++] / 30f / M;
                for (int k = 1; k < n; k++) r.a[k] = r.a[k - 1] + (r.p[k] - r.p[k - 1]).magnitude;
                r.L = r.a[n - 1];
                r.hiz = F(); r.dug = S(); r.isikDug = S(); r.faz = (sbyte)b[q++];
                int bay = b[q++];
                r.yolVer = (bay & 1) != 0; r.halka = (bay & 2) != 0; r.sinif = bay >> 2;
                r.son = new int[b[q++]]; for (int k = 0; k < r.son.Length; k++) r.son[k] = I();
                r.cak = new int[b[q++]]; for (int k = 0; k < r.cak.Length; k++) r.cak[k] = I();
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
            var g = new Sinyal[I()];
            for (int i = 0; i < g.Length; i++)
            {
                float x = F(), z = F(), h = F();
                g[i].p = new Vector3(x, z, h); g[i].aci = F(); g[i].dug = S(); g[i].faz = b[q++]; g[i].aralik = F();
            }
            p = q;
            yollar = y; cepler = c; sinyaller = g;
        }

        // ---------------------------------------------------------------- kurulum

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
            foreach (var y in yollar) { y.ar.Clear(); y.rez.Clear(); }
            for (int i = 0; i < cepler.Length; i++) cepler[i].kim = -1;
            dugumler = new Dugum[dugumSayisi];
            for (int i = 0; i < dugumler.Length; i++) dugumler[i] = new Dugum { t = R() * 14f, faz = rng.Next(2) };
            for (int i = 0; i < yollar.Length; i++)
            {
                var y = yollar[i];
                if (y.faz >= 0) dugumler[y.isikDug].gir[y.faz].Add(i);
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
                if (y.dug < 0 && y.L >= 12f / M) top += y.L * (y.hiz * M > 20f ? 0.75f : y.sinif == 1 ? 1.6f : y.sinif == 2 ? 1.1f : 0.3f);
                pay[i] = top;
            }
            for (int n = 0; n < AracSayisi; n++)
            {
                float z = R();
                var a = Yeni(z < 0.83f ? "araba" : z < 0.93f ? "ticari" : z < 0.97f ? "otobus" : "kamyon");
                if (a == null) break;
                a.hedefYol = (200f + R() * 1500f) / M;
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
            Debug.Log($"Kurye Tycoon · trafik: {yollar.Length} şerit yolu, {araclar.Count} araç, {cepler.Length} park cebi, {sinyaller.Length} ışık başlığı");
        }

        readonly Dictionary<string, List<int>> gruplar = new Dictionary<string, List<int>>();
        readonly Queue<int> sonModeller = new Queue<int>();

        Arac Yeni(string grup)
        {
            if (!gruplar.TryGetValue(grup, out var l)) gruplar[grup] = l = HedefSehir.Grup(grup);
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
            sonModeller.Enqueue(m);
            if (sonModeller.Count > 9) sonModeller.Dequeue();
            var go = new GameObject(grup == "otobus" ? "Otobüs" : "Araba");      // FarHuzmeleri adlara bakar
            go.transform.SetParent(transform, false);
            if (!HedefSehir.TrafikAraci(m, go.transform)) { Destroy(go); return null; }
            AracKiri.TrafikEkle(go.transform, m);
            float boy = HedefSehir.SablonBilgisi(m).en;
            var a = new Arac { t = go.transform, boy = boy / M, kat = 0.88f + R() * 0.24f, agir = boy > 6.5f };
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
            else if (s < 0f && a.onceki >= 0) { s += yollar[a.onceki].L; y = a.onceki; }
            return Nokta(y, s, out yon, out h);
        }

        int Isik(int dug, int faz) { var d = dugumler[dug]; return d.faz != faz || d.hal == 2 ? 2 : d.hal; }

        int Talep(Dugum d, int faz)
        {
            int n = 0;
            foreach (int y in d.gir[faz]) foreach (int k in yollar[y].ar) if (yollar[y].L - araclar[k].s < 32f / M) n++;
            return n;
        }

        void IsikAdim(float dt)
        {
            foreach (var d in dugumler)
            {
                if (d.gir[0].Count == 0 && d.gir[1].Count == 0) continue;
                d.t += dt;
                if (d.hal == 0)
                {
                    if (d.t < 7f) continue;
                    int a = Talep(d, d.faz), b = Talep(d, 1 - d.faz);
                    if (b > 0 && (a == 0 || d.t > 22f)) { d.hal = 1; d.t = 0f; isikKirli = true; }
                }
                else if (d.hal == 1) { if (d.t > 2.6f) { d.hal = 2; d.t = 0f; isikKirli = true; } }
                else if (d.t > 1.4f) { d.hal = 0; d.t = 0f; d.faz = 1 - d.faz; isikKirli = true; }
            }
        }

        readonly List<float> agirlik = new List<float>();

        int Sec(Arac a, int yol)
        {
            var s = yollar[yol].son;
            if (s.Length == 0) return -1;
            agirlik.Clear();
            float top = 0f;
            foreach (int c in s)
            {
                int h = yollar[c].son.Length == 0 ? c : yollar[c].son[0];
                float g = 1f;
                if (yollar[c].halka || yollar[h].halka) g = 1.6f;
                else if (yollar[h].sinif == 3) g = a.agir ? 0.04f : 0.22f;
                else if (yollar[h].sinif == 1) g = 1.3f;
                float u = yollar[c].hiz * M;
                if (u < 4f) g *= 0.15f; else if (u < 7f) g *= 0.6f;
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
                if (h >= 0 && yollar[h].ar.Count > 0 && a.bekle < 40f)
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
                        if (z.faz >= 0 && Isik(z.isikDug, z.faz) == 2) continue;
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

        void RezBirak(int no, Arac a)
        {
            foreach (int c in a.rez) yollar[c].rez.Remove(no);
            a.rez.Clear();
        }

        void Parkta(Arac a)
        {
            a.durum = Durum.Parkta; a.v = 0f; a.oturdu = false;
            a.t.name = "Park";          // farları sönük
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
            IsikAdim(dt);
            for (int i = 0; i < araclar.Count; i++)
            {
                var a = araclar[i];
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
                if (nx >= 0 && yollar[nx].dug >= 0 && !a.rez.Contains(nx))
                {
                    float fren = a.v * a.v * M / (2f * 2.6f) + 7f / M;
                    bool kirmizi = false;
                    if (y.faz >= 0)
                    {
                        int q = Isik(y.isikDug, y.faz);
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

                // park
                if (a.durum == Durum.Suruyor && a.cep < 0 && !a.agir && a.yolculuk > a.hedefYol)
                    foreach (int c in y.cep)
                    {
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
                    a.onceki = o; a.yol = a.nx; a.s = kalan;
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
            var yukari = HedefSehir.Egim((on.x + arka.x) * 0.5f, (on.y + arka.y) * 0.5f) * Vector3.back;
            yukari = Vector3.ProjectOnPlane(ho + ha > 0.01f ? Vector3.back : yukari, ileri).normalized;
            a.t.localPosition = (po + pa) * 0.5f;      // model asfalt yüzeyine göre (şablonda 8,5 cm yukarıda)
            a.t.localRotation = Quaternion.LookRotation(-yukari, Vector3.Cross(-yukari, ileri));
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
            if (saat != null && !saat.Paused)
            {
                float hiz = Mathf.Clamp(Mathf.Sqrt(saat.SpeedMultiplier), 1f, 3f);
                float dt = Mathf.Min(Time.deltaTime, 0.1f) * hiz;
                int n = Mathf.Max(1, Mathf.CeilToInt(dt / 0.05f));
                for (int k = 0; k < n; k++) Adim(dt / n);
                foreach (var a in araclar)
                {
                    if (a.durum == Durum.Disarida || (a.durum == Durum.Parkta && a.oturdu)) continue;
                    Yerlestir(a);
                    if (a.durum == Durum.Parkta) a.oturdu = true;      // park eden araç bir kez yerleşir
                }
            }
            IsikCiz();
        }

        // ---------------------------------------------------------------- yanan ışıklar

        Mesh isikMesh;
        MeshRenderer isikCizer;
        Vector3[] isikV;
        Color32[] isikC;
        bool isikKirli = true;
        const int Kose = 6;
        static readonly Color32 Kirmizi = new Color32(255, 84, 62, 255), Sari = new Color32(255, 190, 64, 255), Yesil = new Color32(96, 232, 150, 255);

        void IsikKur()
        {
            if (sinyaller.Length == 0) return;
            var ornek = SpriteFactory.Create("malzeme", transform, false, Color.white, Vector3.zero, 1f, 0);
            var mat = ornek.sharedMaterial;
            Destroy(ornek.gameObject);
            var go = new GameObject("Trafik ışıkları");
            go.transform.SetParent(transform, false);
            isikMesh = new Mesh { name = "Trafik ışıkları", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            isikMesh.MarkDynamic();
            isikV = new Vector3[sinyaller.Length * Kose];
            isikC = new Color32[isikV.Length];
            var t = new int[sinyaller.Length * (Kose - 2) * 6];
            int q = 0;
            for (int i = 0; i < sinyaller.Length; i++)
                for (int k = 1; k + 1 < Kose; k++)
                {
                    int b = i * Kose;       // iki yüz: sprite malzemesi yön ayırmasa da garanti
                    t[q++] = b; t[q++] = b + k; t[q++] = b + k + 1;
                    t[q++] = b; t[q++] = b + k + 1; t[q++] = b + k;
                }
            isikMesh.vertices = isikV;
            isikMesh.uv = new Vector2[isikV.Length];
            isikMesh.triangles = t;
            isikMesh.bounds = new Bounds(new Vector3(CityMap.Width * 0.5f, CityMap.Height * 0.5f, 0f), new Vector3(400f, 400f, 40f));
            go.AddComponent<MeshFilter>().sharedMesh = isikMesh;
            isikCizer = go.AddComponent<MeshRenderer>();
            isikCizer.sharedMaterial = mat;
            isikCizer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            isikCizer.receiveShadows = false;
            isikKirli = true;
        }

        void IsikCiz()
        {
            if (isikMesh == null) return;
            bool gorunur = MapCamera.I == null || MapCamera.I.Zoom > 0.3f;
            if (isikCizer.enabled != gorunur) isikCizer.enabled = gorunur;
            if (!gorunur || !isikKirli) return;
            isikKirli = false;
            for (int i = 0; i < sinyaller.Length; i++)
            {
                var g = sinyaller[i];
                var d = dugumler[g.dug];
                int hal = d.gir[0].Count + d.gir[1].Count == 0 ? 0 : Isik(g.dug, g.faz);      // 0 yeşil (alt), 1 sarı (orta), 2 kırmızı (üst)
                float h = g.p.z + hal * g.aralik, r = 0.13f / M;
                var o = new Vector3(g.p.x, g.p.y, Arazi.Z(g.p.x, g.p.y) - h);
                var yan = new Vector3(-Mathf.Sin(g.aci), Mathf.Cos(g.aci), 0f);
                o += new Vector3(Mathf.Cos(g.aci), Mathf.Sin(g.aci), 0f) * (0.02f / M);
                var c = hal == 2 ? Kirmizi : hal == 1 ? Sari : Yesil;
                for (int k = 0; k < Kose; k++)
                {
                    float f = k * Mathf.PI * 2f / Kose;
                    isikV[i * Kose + k] = o + yan * (Mathf.Cos(f) * r) + Vector3.back * (Mathf.Sin(f) * r);
                    isikC[i * Kose + k] = c;
                }
            }
            isikMesh.vertices = isikV;
            isikMesh.colors32 = isikC;
        }

        void OnDestroy() { if (isikMesh != null) Destroy(isikMesh); }
    }
}
