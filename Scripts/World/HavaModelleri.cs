using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Hava modelleri: bulut, yağmur damlası, sıçrama tacı, kar kristali, dolu, yaprak, şimşek, rüzgâr çizgisi, gökkuşağı, sis.
    /// Hepsi çalışma anında kurulur (dosya yok). Ağır olan bulutlar arka plan iş parçacığında hesaplanır: <see cref="Ag"/> yalnız
    /// listelerdir, Mesh'e ana iş parçacığında çevrilir (<see cref="Ag.Kur"/>). Çizen: <see cref="HavaVfx"/>.
    ///
    /// Bulut: topaklar (küreler) işaretli uzaklık alanında yumuşak birleştirilir, tabanı düz kesilir, yüzey ağı (surface nets) ile
    /// örülür: iç içe geçen küre görünmez, aradaki boğumlar yumuşak ve koyudur. Dünya düzeni: yer XY, yukarı −Z; genişlik 1.
    ///
    /// Tane modelleri (damla, kristal, yaprak...) <see cref="Cogalt"/> ile tek mesh'te yüzlerce kopyadır; kopyanın yeri ve hareketi
    /// gölgelendiricide (Resources/Gorsel/HavaVfx.hlsl). Köşe düzeni: TEXCOORD0 = kopyanın 4 rastgele sayısı,
    /// TEXCOORD1 = (çeşit, sıra 0-1, şekle özel, şekle özel), COLOR = şekle özel (aşağıda her modelin yanında).
    /// </summary>
    public static class HavaModelleri
    {
        public const int BeyazSayi = 12, FirtinaSayi = 5, TulSayi = 3, SisSayi = 3;
        public const int BulutSayi = BeyazSayi + FirtinaSayi + TulSayi + SisSayi;
        public const int LodSayi = 3;
        public const int KristalSayi = 8, SimsekSayi = 6;

        /// <summary>Tekrarlanabilir rastgele sayı (her oyunda aynı modeller).</summary>
        public class Zar
        {
            uint d;
            public Zar(int tohum) { d = (uint)tohum * 2654435761u + 12345u; }
            public float S() { d ^= d << 13; d ^= d >> 17; d ^= d << 5; return (d & 0xFFFFFFu) / 16777216f; }
            public float A(float a, float b) { return a + (b - a) * S(); }
        }

        /// <summary>Mesh verisi; Unity nesnesi değildir, arka planda doldurulabilir.</summary>
        public class Ag
        {
            public List<Vector3> v = new List<Vector3>();
            public List<Vector3> n = new List<Vector3>();
            public List<Color32> c = new List<Color32>();
            public List<Vector4> u0 = new List<Vector4>();
            public List<Vector4> u1 = new List<Vector4>();
            public List<Vector3> k1 = new List<Vector3>();     // sıçrama tacının 2., 3. ve 4. karesi
            public List<Vector3> k2 = new List<Vector3>();
            public List<Vector3> k3 = new List<Vector3>();
            public List<int> t = new List<int>();

            public int Kose(Vector3 p, Vector3 nr, Color32 renk, float z, float w)
            {
                v.Add(p); n.Add(nr); c.Add(renk);
                u0.Add(new Vector4(0f, 0f, 0f, 0f));
                u1.Add(new Vector4(0f, 0f, z, w));
                return v.Count - 1;
            }

            public void Uc(int a, int b, int d) { t.Add(a); t.Add(b); t.Add(d); }

            public void Dort(int a, int b, int d, int e) { Uc(a, b, d); Uc(a, d, e); }

            /// <summary>Üçgenin ön yüzünü köşe normaline çevirir (Unity: ön yüz normali (b−a)×(c−a)).</summary>
            public void UcYonlu(int a, int b, int d)
            {
                Vector3 y = Vector3.Cross(v[b] - v[a], v[d] - v[a]);
                if (Vector3.Dot(y, n[a] + n[b] + n[d]) < 0f) Uc(a, d, b); else Uc(a, b, d);
            }

            public Mesh Kur(string ad)
            {
                var m = new Mesh { name = ad, hideFlags = HideFlags.HideAndDontSave };
                if (v.Count > 65000) m.indexFormat = IndexFormat.UInt32;
                m.SetVertices(v);
                m.SetNormals(n);
                m.SetColors(c);
                m.SetUVs(0, u0);
                m.SetUVs(1, u1);
                if (k1.Count == v.Count) { m.SetUVs(2, k1); m.SetUVs(3, k2); m.SetUVs(4, k3); }
                m.SetTriangles(t, 0);
                m.RecalculateBounds();
                m.UploadMeshData(true);
                return m;
            }
        }

        static Color32 Renk(int hex, int a) { return new Color32((byte)((hex >> 16) & 255), (byte)((hex >> 8) & 255), (byte)(hex & 255), (byte)a); }
        static float Sikistir(float x) { return x < 0f ? 0f : x > 1f ? 1f : x; }

        // ================================================================ BULUT

        const float Tau = 6.2831853f;

        static void Top(List<Vector4> k, float x, float y, float z, float r) { k.Add(new Vector4(x, y, z, r)); }

        /// <summary>Bulutun ana topakları (x en, y yukarı, z derinlik).</summary>
        static void Topaklar(int tur, Zar z, List<Vector4> k)
        {
            if (tur < 3)                       // küçük küme
            {
                int say = 3 + tur;
                for (int i = 0; i < say; i++)
                {
                    float a = (i + 0.5f) / say * 2f - 1f;
                    float r = 0.27f * (1f - 0.35f * a * a) * z.A(0.85f, 1.1f);
                    Top(k, a * 0.36f, r * 0.42f, z.A(-0.10f, 0.10f), r);
                }
            }
            else if (tur < 6)                  // uzun yassı
            {
                int say = 6 + tur - 3;
                float faz = z.A(0f, 6f);
                for (int i = 0; i < say; i++)
                {
                    float a = (i + 0.5f) / say * 2f - 1f;
                    float r = (0.145f - 0.07f * a * a) * z.A(0.8f, 1.2f);
                    Top(k, a * 0.5f, r * 0.5f, Mathf.Sin(a * 2.2f + faz) * 0.07f, r);
                }
            }
            else if (tur < BeyazSayi)          // kabarık kümülüs: geniş etek, üstüne yığılan kule
            {
                int cesit = tur - 6;
                int etek = 6 + cesit % 3;
                for (int i = 0; i < etek; i++)
                {
                    float a = (i + z.A(-0.25f, 0.25f)) / etek * Tau;
                    float r = z.A(0.13f, 0.19f);
                    Top(k, Mathf.Cos(a) * 0.33f, r * 0.4f, Mathf.Sin(a) * 0.20f, r);
                }
                Top(k, 0f, 0.13f, 0f, 0.24f);
                float kx = cesit == 4 ? -0.17f : z.A(-0.12f, 0.12f);
                float boy = cesit < 2 ? 0.34f : cesit < 4 ? 0.26f : 0.30f;
                Top(k, kx, boy * 0.72f, z.A(-0.05f, 0.05f), 0.20f);
                Top(k, kx * 1.3f + 0.03f, boy, z.A(-0.03f, 0.03f), 0.15f);
                if (cesit == 4) { Top(k, 0.20f, 0.22f, 0.02f, 0.17f); Top(k, 0.22f, 0.32f, 0f, 0.11f); }   // iki tepeli
                if (cesit == 5) { Top(k, -0.33f, 0.09f, 0.16f, 0.13f); Top(k, 0.36f, 0.08f, 0.17f, 0.12f); }
                if (cesit == 0) Top(k, kx + 0.05f, boy + 0.13f, 0f, 0.105f);
            }
            else if (tur < BeyazSayi + FirtinaSayi)
            {
                int cesit = tur - BeyazSayi;
                if (cesit < 3)                 // örs: taban, gövde, tepede yayvan tabla
                {
                    for (int i = 0; i < 7; i++)
                    {
                        float a = (i + z.A(-0.2f, 0.2f)) / 7f * Tau;
                        float r = z.A(0.12f, 0.16f);
                        Top(k, Mathf.Cos(a) * 0.27f, r * 0.45f, Mathf.Sin(a) * 0.19f, r);
                    }
                    Top(k, 0f, 0.12f, 0f, 0.24f);
                    Top(k, 0.02f, 0.28f, 0f, 0.20f);
                    Top(k, 0.04f, 0.41f, 0f, 0.17f);
                    float yay = 0.33f + 0.05f * cesit;
                    for (int i = 0; i < 11; i++)
                    {
                        float a = i / 11f * Tau;
                        float r = z.A(0.075f, 0.105f);
                        Top(k, 0.07f + Mathf.Cos(a) * yay, 0.52f + z.A(-0.012f, 0.012f), Mathf.Sin(a) * yay * 0.62f, r);
                    }
                    for (int i = 0; i < 6; i++)
                    {
                        float a = (i + 0.5f) / 6f * Tau;
                        Top(k, 0.06f + Mathf.Cos(a) * yay * 0.52f, 0.535f, Mathf.Sin(a) * yay * 0.34f, z.A(0.10f, 0.13f));
                    }
                    Top(k, 0.05f, 0.56f, 0f, 0.14f);
                }
                else                           // geniş, alçak yağmur bulutu
                {
                    int say = 13;
                    for (int i = 0; i < say; i++)
                    {
                        float a = i * 2.39996f, q = Mathf.Sqrt((i + 0.5f) / say);
                        float r = (0.20f - 0.07f * q) * z.A(0.85f, 1.15f);
                        Top(k, Mathf.Cos(a) * q * 0.40f, r * 0.42f + 0.05f * (1f - q), Mathf.Sin(a) * q * (cesit == 3 ? 0.27f : 0.20f), r);
                    }
                }
            }
            else if (tur < BeyazSayi + FirtinaSayi + TulSayi)      // ince tül: yan yana uzun teller
            {
                int tel = 8 + (tur - BeyazSayi - FirtinaSayi);
                for (int j = 0; j < tel; j++)
                {
                    float zz = ((j + z.A(0.2f, 0.8f)) / tel - 0.5f) * 0.52f, uzun = z.A(0.42f, 0.78f), bas = z.A(-0.5f, 0.5f - uzun);
                    float egri = z.A(0.03f, 0.09f), kalin = z.A(0.022f, 0.044f);
                    for (int i = 0; i < 22; i++)
                    {
                        float a = i / 21f;
                        // başı topak, kuyruğu ince uzar; hepsi aynı yöne kıvrılır
                        float r = kalin * (0.35f + 0.9f * Mathf.Sin(Mathf.Sqrt(a) * 3.14159f)) * z.A(0.85f, 1.15f);
                        Top(k, bas + uzun * a, 0.012f, zz + egri * a * a * 2f + 0.006f * Mathf.Sin(a * 14f + j), r);
                    }
                }
            }
            else                               // sis kümesi: yere yayılan alçak öbek
            {
                int say = 9;
                for (int i = 0; i < say; i++)
                {
                    float a = i * 2.39996f + tur, q = Mathf.Sqrt((i + 0.5f) / say);
                    float r = (0.17f - 0.07f * q) * z.A(0.85f, 1.2f);
                    Top(k, Mathf.Cos(a) * q * 0.40f, r * 0.2f, Mathf.Sin(a) * q * 0.24f, r);
                }
            }
        }

        /// <summary>Topakların üst yanına küçük kabarcıklar (karnabahar dokusu).</summary>
        static void Kabarcik(int tur, Zar z, List<Vector4> k)
        {
            bool firtina = tur >= BeyazSayi && tur < BeyazSayi + FirtinaSayi;
            if (tur >= BeyazSayi + FirtinaSayi) return;
            int ana = k.Count;
            for (int i = 0; i < ana; i++)
            {
                Vector4 m = k[i];
                if (m.w < 0.088f) continue;
                int say = m.w > 0.18f ? 10 : m.w > 0.13f ? 7 : 5;
                float faz = z.A(0f, Tau);
                for (int j = 0; j < say; j++)
                {
                    float a = faz + j * 2.39996f;
                    float yuk = z.A(0.06f, 0.92f);                 // yönün yukarı payı
                    float yat = Mathf.Sqrt(1f - yuk * yuk);
                    float r = m.w * z.A(0.33f, firtina ? 0.44f : 0.50f);
                    float u = m.w * 0.93f;
                    Top(k, m.x + Mathf.Cos(a) * yat * u, m.y + yuk * u, m.z + Mathf.Sin(a) * yat * u, r);
                }
            }
        }

        /// <summary>Bulutun içine uzaklık (eksi: içeride). ks: birleşme yumuşaklığı.</summary>
        static float Alan(List<Vector4> k, float ks, float basik, Vector3 p)
        {
            float d = 9f;
            float py = p.y / basik;
            for (int i = 0; i < k.Count; i++)
            {
                Vector4 s = k[i];
                float x = p.x - s.x, y = py - s.y, z = p.z - s.z;
                float e = d + ks + s.w;
                float q = x * x + y * y + z * z;
                if (e <= 0f || q > e * e) continue;                // bu topak sonucu değiştirmez
                float b = Mathf.Sqrt(q) - s.w;
                float h = ks - Mathf.Abs(d - b);
                float en = d < b ? d : b;
                d = h > 0f ? en - h * h / (ks * 4f) : en;
            }
            float tb = -p.y;                                        // düz taban: y < 0 dışarıda
            float ht = 0.05f - Mathf.Abs(d - tb);
            float ust = d > tb ? d : tb;
            return ht > 0f ? ust + ht * ht / 0.2f : ust;
        }

        static Vector3 Egim(List<Vector4> k, float ks, float basik, Vector3 p)
        {
            const float E = 0.004f;
            float a = Alan(k, ks, basik, new Vector3(p.x + E, p.y - E, p.z - E));
            float b = Alan(k, ks, basik, new Vector3(p.x - E, p.y - E, p.z + E));
            float c = Alan(k, ks, basik, new Vector3(p.x - E, p.y + E, p.z - E));
            float d = Alan(k, ks, basik, new Vector3(p.x + E, p.y + E, p.z + E));
            return Vector3.Normalize(new Vector3(a - b - c + d, -a - b + c + d, -a + b - c + d));
        }

        /// <summary>
        /// Bulut mesh'i. lod 0 yakın, 1 orta, 2 uzak ve gölge. COLOR: r = boğum açıklığı (0 kuytu, 1 açık), g = yükseklik (0 taban, 1 tepe),
        /// b = topak tonu. TEXCOORD1.z = kenara yakınlık (merkeze yatay uzaklık).
        /// </summary>
        public static Ag Bulut(int tur, int lod)
        {
            var z = new Zar(101 + tur * 37);
            var k = new List<Vector4>();
            Topaklar(tur, z, k);
            Kabarcik(tur, z, k);
            bool tul = tur >= BeyazSayi + FirtinaSayi && tur < BeyazSayi + FirtinaSayi + TulSayi;
            bool sis = tur >= BeyazSayi + FirtinaSayi + TulSayi;
            float ks = tul ? 0.03f : sis ? 0.09f : 0.026f;
            float basik = tul ? 0.55f : sis ? 0.7f : 1f;

            float x0 = 9f, x1 = -9f, y1 = 0f, z0 = 9f, z1 = -9f;
            for (int i = 0; i < k.Count; i++)
            {
                Vector4 s = k[i];
                x0 = Mathf.Min(x0, s.x - s.w); x1 = Mathf.Max(x1, s.x + s.w);
                z0 = Mathf.Min(z0, s.z - s.w); z1 = Mathf.Max(z1, s.z + s.w);
                y1 = Mathf.Max(y1, (s.y + s.w) * basik);
            }
            float en = x1 - x0, ortX = (x0 + x1) * 0.5f, ortZ = (z0 + z1) * 0.5f;
            float h = en / (lod == 0 ? 44f : lod == 1 ? 24f : 13f);
            if (tul) h *= 0.62f;
            float pay = h * 1.6f;
            int nx = Mathf.CeilToInt((en + pay * 2f) / h) + 1, ny = Mathf.CeilToInt((y1 + pay * 2f) / h) + 1, nz = Mathf.CeilToInt((z1 - z0 + pay * 2f) / h) + 1;
            float bx = x0 - pay, by = -pay, bz = z0 - pay;

            var alan = new float[nx * ny * nz];
            for (int c = 0; c < nz; c++)
                for (int b = 0; b < ny; b++)
                    for (int a = 0; a < nx; a++)
                        alan[(c * ny + b) * nx + a] = Alan(k, ks, basik, new Vector3(bx + a * h, by + b * h, bz + c * h));

            // yüzey ağı: işaret değişen her hücreye bir köşe
            var ag = new Ag();
            var no = new int[nx * ny * nz];
            for (int c = 0; c + 1 < nz; c++)
                for (int b = 0; b + 1 < ny; b++)
                    for (int a = 0; a + 1 < nx; a++)
                    {
                        int q = (c * ny + b) * nx + a;
                        no[q] = -1;
                        int ic = 0;
                        for (int i = 0; i < 8; i++) if (alan[KoseNo(q, i, nx, ny)] < 0f) ic++;
                        if (ic == 0 || ic == 8) continue;
                        float sx = 0f, sy = 0f, sz = 0f;
                        int say = 0;
                        for (int i = 0; i < 8; i++)
                            for (int e = 0; e < 3; e++)
                            {
                                int j = i | (1 << e);
                                if (j == i) continue;
                                float di = alan[KoseNo(q, i, nx, ny)], dj = alan[KoseNo(q, j, nx, ny)];
                                if ((di < 0f) == (dj < 0f)) continue;
                                float o = di / (di - dj);
                                sx += (i & 1) + (e == 0 ? o : 0f);
                                sy += ((i >> 1) & 1) + (e == 1 ? o : 0f);
                                sz += ((i >> 2) & 1) + (e == 2 ? o : 0f);
                                say++;
                            }
                        var p = new Vector3(bx + (a + sx / say) * h, by + (b + sy / say) * h, bz + (c + sz / say) * h);
                        Vector3 nr = Egim(k, ks, basik, p);
                        for (int i = 0; i < 2; i++)                 // yüzeye oturt
                        {
                            float d = Alan(k, ks, basik, p);
                            p = p - nr * Mathf.Clamp(d, -h * 0.5f, h * 0.5f);
                            nr = Egim(k, ks, basik, p);
                        }
                        // boğumlar: normalin yönünde az ilerleyince alan ne kadar açılıyor
                        float ac = Alan(k, ks, basik, p + nr * 0.05f) / 0.05f * 0.55f + Alan(k, ks, basik, p + nr * 0.11f) / 0.11f * 0.45f;
                        float ton = 0.5f + 0.5f * Mathf.Sin(p.x * 23f + tur) * Mathf.Sin(p.z * 19f + p.y * 11f);
                        var renk = new Color32((byte)(Sikistir(ac) * 255f), (byte)(Sikistir(p.y / y1) * 255f), (byte)(ton * 255f), 255);
                        float ux = (p.x - ortX) / en * 2f, uz = (p.z - ortZ) / (z1 - z0) * 2f;
                        // dünya: yer XY, yukarı −Z; genişlik 1
                        no[q] = ag.Kose(new Vector3((p.x - ortX) / en, (p.z - ortZ) / en, -p.y / en), new Vector3(nr.x, nr.z, -nr.y), renk, Mathf.Sqrt(ux * ux + uz * uz), 0f);
                    }
            for (int c = 1; c + 1 < nz; c++)
                for (int b = 1; b + 1 < ny; b++)
                    for (int a = 1; a + 1 < nx; a++)
                    {
                        int q = (c * ny + b) * nx + a;
                        bool ic = alan[q] < 0f;
                        if (ic != (alan[q + 1] < 0f)) DortYonlu(ag, no[q], no[q - nx], no[q - nx - nx * ny], no[q - nx * ny]);
                        if (ic != (alan[q + nx] < 0f)) DortYonlu(ag, no[q], no[q - 1], no[q - 1 - nx * ny], no[q - nx * ny]);
                        if (ic != (alan[q + nx * ny] < 0f)) DortYonlu(ag, no[q], no[q - 1], no[q - 1 - nx], no[q - nx]);
                    }
            return ag;
        }

        // ---------------------------------------------------------------- hazır bulutlar

        /// <summary>
        /// Önceden üretilmiş bulut mesh'leri (Tools/HavaBulut~/uret.py → Resources/YeniSehir/hava_bulut.bytes): açılışta hesap yok, okuma
        /// arka planda. Köşe 16 bayt: konum SNorm16 ×4, normal SNorm8 ×4, renk UNorm8 ×4 (HavaBulut.shader'ın okuduğu kadar).
        /// </summary>
        public class HazirBulut
        {
            public byte[] kose;            // bütün mesh'ler arka arkaya
            public ushort[] ucgen;
            public int[] koseBas, koseSay, ucBas, ucSay;

            /// <summary>Dosyayı çözer (arka plan iş parçacığında çağrılabilir). Biçim tutmazsa hata fırlatır.</summary>
            public static HazirBulut Coz(byte[] gz)
            {
                byte[] d;
                using (var g = new System.IO.MemoryStream(gz))
                using (var ac = new System.IO.Compression.GZipStream(g, System.IO.Compression.CompressionMode.Decompress))
                using (var c = new System.IO.MemoryStream(4 * 1024 * 1024)) { ac.CopyTo(c); d = c.ToArray(); }
                if (d.Length < 8 || d[0] != 'H' || d[1] != 'V' || d[2] != 'B' || d[3] != '1') throw new System.Exception("bulut dosyası imzası");
                int say = System.BitConverter.ToInt32(d, 4);
                if (say != BulutSayi * LodSayi) throw new System.Exception("bulut sayısı");
                var r = new HazirBulut { koseBas = new int[say], koseSay = new int[say], ucBas = new int[say], ucSay = new int[say] };
                int p = 8, kt = 0, ut = 0;
                for (int i = 0; i < say; i++)
                {
                    int n = System.BitConverter.ToInt32(d, p), t = System.BitConverter.ToInt32(d, p + 4);
                    r.koseBas[i] = kt; r.koseSay[i] = n; r.ucBas[i] = ut; r.ucSay[i] = t;
                    kt += n; ut += t;
                    p += 8 + n * 12 + t * 2;
                }
                if (p != d.Length) throw new System.Exception("bulut dosyası boyu");
                r.kose = new byte[kt * 16];
                r.ucgen = new ushort[ut];
                p = 8;
                for (int i = 0; i < say; i++)
                {
                    int n = r.koseSay[i], t = r.ucSay[i];
                    p += 8;
                    unchecked
                    {
                        for (int k = 0; k < 3; k++)                     // konum: alt ve üst bayt düzlemi, fark
                        {
                            short son = 0;
                            for (int j = 0; j < n; j++)
                            {
                                int z = d[p + j] | d[p + n + j] << 8;
                                son += (short)((z >> 1) ^ -(z & 1));
                                int h = (r.koseBas[i] + j) * 16 + k * 2;
                                r.kose[h] = (byte)son; r.kose[h + 1] = (byte)(son >> 8);
                            }
                            p += n * 2;
                        }
                        for (int k = 0; k < 6; k++)                     // normal (3), renk (3)
                        {
                            byte son = 0;
                            for (int j = 0; j < n; j++) { son += d[p + j]; r.kose[(r.koseBas[i] + j) * 16 + (k < 3 ? 8 + k : 9 + k)] = son; }
                            p += n;
                        }
                        ushort s = 0;
                        for (int j = 0; j < t; j++)
                        {
                            int z = d[p + j] | d[p + t + j] << 8;
                            s += (ushort)((z >> 1) ^ -(z & 1));
                            r.ucgen[r.ucBas[i] + j] = s;
                        }
                        p += t * 2;
                    }
                }
                return r;
            }

            static readonly VertexAttributeDescriptor[] Duzen =
            {
                new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.SNorm16, 4),
                new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4),
                new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4)
            };

            /// <summary>i. mesh (tur × 3 + lod). Ana iş parçacığında.</summary>
            public Mesh Kur(int i, string ad)
            {
                const MeshUpdateFlags B = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices;
                var m = new Mesh { name = ad, hideFlags = HideFlags.HideAndDontSave };
                m.SetVertexBufferParams(koseSay[i], Duzen);
                m.SetVertexBufferData(kose, koseBas[i] * 16, 0, koseSay[i] * 16, 0, B);
                m.SetIndexBufferParams(ucSay[i], IndexFormat.UInt16);
                m.SetIndexBufferData(ucgen, ucBas[i], 0, ucSay[i], B);
                m.subMeshCount = 1;
                m.SetSubMesh(0, new SubMeshDescriptor(0, ucSay[i]), B);
                m.bounds = new Bounds(new Vector3(0f, 0f, -0.35f), new Vector3(1.2f, 1.2f, 0.9f));
                m.UploadMeshData(true);
                return m;
            }
        }

        static int KoseNo(int q, int i, int nx, int ny) { return q + (i & 1) + ((i >> 1) & 1) * nx + ((i >> 2) & 1) * nx * ny; }

        static void DortYonlu(Ag ag, int a, int b, int c, int d)
        {
            if (a < 0 || b < 0 || c < 0 || d < 0) return;
            // kısa köşegenden böl: boğumlarda testere dişi olmasın
            if (Vector3.SqrMagnitude(ag.v[a] - ag.v[c]) <= Vector3.SqrMagnitude(ag.v[b] - ag.v[d])) { ag.UcYonlu(a, b, c); ag.UcYonlu(a, c, d); }
            else { ag.UcYonlu(a, b, d); ag.UcYonlu(b, c, d); }
        }

        // ================================================================ ÇOĞALTMA

        /// <summary>
        /// Çeşitleri sırayla koyarak tek mesh'te sayi kopya. Yatay rastgelelik düşük sapmalı diziden (taneler öbekleşmez, delik kalmaz).
        /// </summary>
        public static Ag Cogalt(List<Ag> cesit, int sayi, int tohum)
        {
            var r = new Ag();
            var z = new Zar(tohum);
            for (int i = 0; i < sayi; i++)
            {
                int ck = i % cesit.Count;
                Ag s = cesit[ck];
                var rs = new Vector4(Kesir(i * 0.754877666f + tohum * 0.137f), Kesir(i * 0.569840291f + tohum * 0.311f), z.S(), z.S());
                float sira = (Kesir(i * 0.618033989f) * 0.98f) + 0.01f;
                int bas = r.v.Count;
                for (int j = 0; j < s.v.Count; j++)
                {
                    r.v.Add(s.v[j]); r.n.Add(s.n[j]); r.c.Add(s.c[j]);
                    r.u0.Add(rs);
                    Vector4 u = s.u1[j];
                    r.u1.Add(new Vector4(ck, sira, u.z, u.w));
                    if (s.k1.Count > 0) { r.k1.Add(s.k1[j]); r.k2.Add(s.k2[j]); r.k3.Add(s.k3[j]); }
                }
                for (int j = 0; j < s.t.Count; j++) r.t.Add(bas + s.t[j]);
            }
            return r;
        }

        static float Kesir(float x) { return x - Mathf.Floor(x); }

        // ================================================================ YAĞMUR

        static readonly Vector3 Arka = new Vector3(0f, 0f, 1f);

        /// <summary>Uzayan damla (düz; kameraya dönük çizilir): x −1..1 en, y 0 baş .. 1 kuyruk. COLOR.r: 0 kenar, 1 öz.</summary>
        public static Ag Damla()
        {
            var g = new Ag();
            int bas = g.Kose(new Vector3(0f, 0f, 0f), Arka, Renk(0x400000, 255), 0f, 0f);
            int a0 = g.Kose(new Vector3(-1f, 0.09f, 0f), Arka, Renk(0x000000, 255), 0f, 0f);
            int a1 = g.Kose(new Vector3(0.1f, 0.07f, 0f), Arka, Renk(0xFF0000, 255), 0f, 0f);
            int a2 = g.Kose(new Vector3(1f, 0.09f, 0f), Arka, Renk(0x400000, 255), 0f, 0f);
            int b0 = g.Kose(new Vector3(-0.72f, 0.36f, 0f), Arka, Renk(0x000000, 220), 0f, 0f);
            int b1 = g.Kose(new Vector3(0.1f, 0.36f, 0f), Arka, Renk(0xFF0000, 220), 0f, 0f);
            int b2 = g.Kose(new Vector3(0.72f, 0.36f, 0f), Arka, Renk(0x400000, 220), 0f, 0f);
            int son = g.Kose(new Vector3(0f, 1f, 0f), Arka, Renk(0x800000, 0), 0f, 0f);
            g.Uc(bas, a0, a1); g.Uc(bas, a1, a2);
            g.Dort(a0, b0, b1, a1); g.Dort(a1, b1, b2, a2);
            g.Uc(b0, son, b1); g.Uc(b1, son, b2);
            return g;
        }

        /// <summary>Gerçek damla biçimi (döndürme yüzeyi): y 0 baş .. 2,4 sivri uç, en geniş yarıçap 1.</summary>
        public static Ag DamlaYakin(int dilim, int kat)
        {
            var g = new Ag();
            for (int i = 0; i <= kat; i++)
            {
                float a = i / (float)kat * 3.14159f;
                float r = Mathf.Sin(a) * Mathf.Sin(a * 0.5f);          // r = sin a · sin(a/2): gözyaşı eğrisi
                float y = 1f + Mathf.Cos(a);
                r *= 1.299f; y *= 1.2f;                                                   // sin a·sin(a/2) en çok 0,7698
                for (int j = 0; j < dilim; j++)
                {
                    float b = j / (float)dilim * Tau;
                    // eğim yaklaşık: küre normali, uca doğru yana yatar
                    var nr = Vector3.Normalize(new Vector3(Mathf.Cos(b) * Mathf.Max(r, 0.05f), y < 0.9f ? (y - 0.9f) : 0.35f * r, Mathf.Sin(b) * Mathf.Max(r, 0.05f)));
                    g.Kose(new Vector3(Mathf.Cos(b) * r, y, Mathf.Sin(b) * r), nr, Renk(0xFFFFFF, 255), 0f, 0f);
                }
            }
            for (int i = 0; i < kat; i++)
                for (int j = 0; j < dilim; j++)
                {
                    int a = i * dilim + j, b = i * dilim + (j + 1) % dilim, c = a + dilim, d = b + dilim;
                    if (i > 0) g.UcYonlu(a, b, c);
                    if (i < kat - 1) g.UcYonlu(b, d, c);
                }
            return g;
        }

        /// <summary>
        /// Sıçrama tacı: dört kare (POSITION, TEXCOORD2, 3, 4): vuruş, yükselen taç, açılan taç, dağılan damlalar. Yer XY, yukarı −Z,
        /// son yarıçap 1. COLOR.r: 0 kenar .. 1 öz; TEXCOORD1.z: 1 kopan damla.
        /// </summary>
        public static Ag Tac()
        {
            var g = new Ag();
            const int D = 20;
            float[] yr = { 0.22f, 0.46f, 0.70f, 0.92f }, yh = { 0.10f, 0.50f, 0.42f, 0.05f }, ys = { 0.16f, 0.55f, 0.72f, 0.10f }, yd = { 1.0f, 1.25f, 1.42f, 1.22f };
            for (int j = 0; j < D; j++)
            {
                float a = j / (float)D * Tau;
                bool uc = j % 2 == 0;
                float cs = Mathf.Cos(a), sn = Mathf.Sin(a), oy = 0.85f + 0.3f * Kesir(j * 0.618f);
                for (int s = 0; s < 3; s++)
                {
                    // s 0: dip, 1: duvarın ortası, 2: uç
                    float yk = s == 0 ? 0f : s == 1 ? 0.55f : 1f;
                    var p = new Vector3[4];
                    for (int f = 0; f < 4; f++)
                    {
                        float boy = s == 2 ? (uc ? yh[f] + ys[f] * 0.55f * oy : yh[f] * 0.55f) : yh[f] * yk * 0.6f;
                        float rr = yr[f] * (1f + (yd[f] - 1f) * yk);
                        p[f] = new Vector3(cs * rr, sn * rr, -boy);
                    }
                    g.Kose(p[0], new Vector3(cs, sn, 0f), Renk(s == 0 ? 0x700000 : s == 1 ? 0xFF0000 : 0x000000, 255), 0f, 0f);
                    g.k1.Add(p[1]); g.k2.Add(p[2]); g.k3.Add(p[3]);
                }
            }
            for (int j = 0; j < D; j++)
            {
                int a = j * 3, b = (j + 1) % D * 3;
                g.Dort(a, b, b + 1, a + 1);
                g.Dort(a + 1, b + 1, b + 2, a + 2);
            }
            // kopan damlalar: sekizyüzlü
            float[] kr = { 0.18f, 0.62f, 1.05f, 1.35f }, kh = { 0.25f, 1.05f, 1.15f, 0.30f }, kb = { 0.02f, 0.085f, 0.095f, 0.06f };
            for (int j = 0; j < 7; j++)
            {
                float a = j / 7f * Tau + 0.35f * Kesir(j * 0.618f), oy = 0.75f + 0.5f * Kesir(j * 0.754f + 0.2f);
                int bas = g.v.Count;
                for (int i = 0; i < 6; i++)
                {
                    var y = i == 0 ? new Vector3(1f, 0f, 0f) : i == 1 ? new Vector3(0f, 1f, 0f) : i == 2 ? new Vector3(-1f, 0f, 0f) : i == 3 ? new Vector3(0f, -1f, 0f) : i == 4 ? new Vector3(0f, 0f, -1.35f) : new Vector3(0f, 0f, 1f);
                    var p = new Vector3[4];
                    for (int f = 0; f < 4; f++) p[f] = new Vector3(Mathf.Cos(a) * kr[f], Mathf.Sin(a) * kr[f], -kh[f] * oy) + y * kb[f];
                    g.Kose(p[0], y, Renk(i == 4 || i == 2 ? 0xFF0000 : 0x500000, 255), 1f, 0f);
                    g.k1.Add(p[1]); g.k2.Add(p[2]); g.k3.Add(p[3]);
                }
                for (int i = 0; i < 4; i++) { g.UcYonlu(bas + i, bas + (i + 1) % 4, bas + 4); g.UcYonlu(bas + i, bas + (i + 1) % 4, bas + 5); }
            }
            return g;
        }

        /// <summary>
        /// Yer halkası: birim çember; TEXCOORD1.z = kenar (−1 iç, 0 orta, 1 dış), w = kalınlık payı (yayın uçlarında 0).
        /// cesit 0: tam halka, 1-2: elle çizilmiş gibi kesik yaylar.
        /// </summary>
        public static Ag Halka(int cesit)
        {
            var g = new Ag();
            int yay = cesit == 0 ? 1 : cesit + 1, dilim = cesit == 0 ? 20 : 8;
            for (int k = 0; k < yay; k++)
            {
                float a0 = k / (float)yay * Tau, a1 = a0 + (cesit == 0 ? Tau : Tau / yay * 0.72f);
                for (int i = 0; i <= dilim; i++)
                {
                    float s = i / (float)dilim, a = a0 + (a1 - a0) * s;
                    float kal = cesit == 0 ? 1f : Mathf.Sqrt(Mathf.Max(0f, Mathf.Sin(s * 3.14159f)));
                    var p = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f);
                    int no = g.Kose(p, new Vector3(0f, 0f, -1f), Renk(0x000000, 255), -1f, kal);
                    g.Kose(p, new Vector3(0f, 0f, -1f), Renk(0xFF0000, 255), 0.25f, kal);
                    g.Kose(p, new Vector3(0f, 0f, -1f), Renk(0x600000, 255), 1f, kal);
                    if (i == 0) continue;
                    g.Dort(no - 3, no, no + 1, no - 2);
                    g.Dort(no - 2, no + 1, no + 2, no - 1);
                }
            }
            return g;
        }

        // ================================================================ KAR

        static void Cubuk(Ag g, float don, float x0, float y0, float x1, float y1, float w0, float w1, float pay, Color32 renk)
        {
            float cs = Mathf.Cos(don), sn = Mathf.Sin(don);
            float dx = x1 - x0, dy = y1 - y0, l = Mathf.Max(1e-5f, Mathf.Sqrt(dx * dx + dy * dy));
            dx /= l; dy /= l;
            x0 -= dx * pay; y0 -= dy * pay; x1 += dx * pay; y1 += dy * pay;
            w0 += pay; w1 += pay;
            float ox = -dy, oy = dx;
            int a = Nokta(g, cs, sn, x0 + ox * w0, y0 + oy * w0, renk), b = Nokta(g, cs, sn, x1 + ox * w1, y1 + oy * w1, renk);
            int c = Nokta(g, cs, sn, x1 - ox * w1, y1 - oy * w1, renk), d = Nokta(g, cs, sn, x0 - ox * w0, y0 - oy * w0, renk);
            g.Dort(a, b, c, d);
        }

        static int Nokta(Ag g, float cs, float sn, float x, float y, Color32 renk)
        {
            return g.Kose(new Vector3(x * cs - y * sn, x * sn + y * cs, 0f), Arka, renk, 0f, 0f);
        }

        /// <summary>Baklava (sivri uç ya da taç yaprağı): (0,y0) ile (0,y1) arasında, en geniş yeri w.</summary>
        static void Baklava(Ag g, float don, float y0, float ym, float y1, float w, float pay, Color32 renk)
        {
            float cs = Mathf.Cos(don), sn = Mathf.Sin(don);
            int a = Nokta(g, cs, sn, 0f, y0 - pay * 1.4f, renk), b = Nokta(g, cs, sn, w + pay * 1.2f, ym, renk);
            int c = Nokta(g, cs, sn, 0f, y1 + pay * 1.4f, renk), d = Nokta(g, cs, sn, -w - pay * 1.2f, ym, renk);
            g.Dort(a, b, c, d);
        }

        static void Altigen(Ag g, float r, float don, Color32 renk)
        {
            int o = g.Kose(new Vector3(0f, 0f, 0f), Arka, renk, 0f, 0f);
            for (int i = 0; i < 6; i++) Nokta(g, Mathf.Cos(don + i * Tau / 6f), Mathf.Sin(don + i * Tau / 6f), 0f, r, renk);
            for (int i = 0; i < 6; i++) g.Uc(o, o + 1 + i, o + 1 + (i + 1) % 6);
        }

        /// <summary>
        /// Altıgen kar kristali (düz, yarıçap ~1), sekiz çeşit. Önce koyu mavi-mor kontur, üstüne beyaz gövde, en üstte buz mavisi ayrıntı.
        /// COLOR: gerçek renk (sRGB).
        /// </summary>
        public static Ag Kristal(int cesit)
        {
            var g = new Ag();
            Color32 kontur = Renk(0x7C8CC4, 255), beyaz = Renk(0xFFFFFF, 255), buz = Renk(0xBFD9F7, 255);
            for (int gec = 0; gec < 2; gec++)
            {
                float p = gec == 0 ? 0.050f : 0f;
                Color32 r = gec == 0 ? kontur : beyaz;
                for (int i = 0; i < 6; i++)
                {
                    float d = i * Tau / 6f;
                    if (cesit == 0)            // yıldız dal
                    {
                        Cubuk(g, d, 0f, 0f, 0f, 0.95f, 0.055f, 0.035f, p, r);
                        for (int s = -1; s <= 1; s += 2)
                        {
                            Cubuk(g, d, 0f, 0.36f, s * 0.23f, 0.58f, 0.036f, 0.026f, p, r);
                            Cubuk(g, d, 0f, 0.60f, s * 0.19f, 0.78f, 0.034f, 0.024f, p, r);
                        }
                    }
                    else if (cesit == 1)       // baklava uçlu yıldız
                    {
                        Cubuk(g, d, 0f, 0f, 0f, 0.62f, 0.045f, 0.045f, p, r);
                        Baklava(g, d, 0.52f, 0.76f, 1.0f, 0.13f, p, r);
                        Baklava(g, d + Tau / 12f, 0.05f, 0.26f, 0.44f, 0.075f, p, r);
                    }
                    else if (cesit == 2)       // levha
                    {
                        if (i == 0) Altigen(g, 0.80f + p * 1.2f, 0f, r);
                        Cubuk(g, d, 0f, 0.70f, 0f, 0.92f, 0.05f, 0.05f, p, r);
                    }
                    else if (cesit == 3)       // taç yapraklı levha
                    {
                        Baklava(g, d, 0.04f, 0.62f, 0.98f, 0.27f, p, r);
                    }
                    else if (cesit == 4)       // eğrelti
                    {
                        Cubuk(g, d, 0f, 0f, 0f, 1.0f, 0.045f, 0.022f, p * 0.9f, r);
                        for (int s = -1; s <= 1; s += 2)
                            for (int j = 0; j < 4; j++)
                            {
                                float y = 0.28f + j * 0.17f, u = 0.25f - j * 0.045f;
                                Cubuk(g, d, 0f, y, s * u * 0.80f, y + u * 0.62f, 0.026f, 0.018f, p * 0.8f, r);
                            }
                    }
                    else if (cesit == 5)       // ok uçlu
                    {
                        Cubuk(g, d, 0f, 0f, 0f, 0.92f, 0.05f, 0.04f, p, r);
                        for (int s = -1; s <= 1; s += 2)
                        {
                            Cubuk(g, d, 0f, 0.95f, s * 0.22f, 0.70f, 0.040f, 0.034f, p, r);
                            Cubuk(g, d, 0f, 0.52f, s * 0.15f, 0.36f, 0.036f, 0.030f, p, r);
                        }
                    }
                    else if (cesit == 6)       // on iki kollu
                    {
                        Cubuk(g, d, 0f, 0f, 0f, 0.96f, 0.045f, 0.03f, p, r);
                        Baklava(g, d, 0.66f, 0.80f, 1.0f, 0.085f, p, r);
                        Cubuk(g, d + Tau / 12f, 0f, 0f, 0f, 0.60f, 0.04f, 0.028f, p, r);
                        for (int s = -1; s <= 1; s += 2) Cubuk(g, d, 0f, 0.40f, s * 0.14f, 0.54f, 0.030f, 0.024f, p, r);
                    }
                    else                       // levha göbekli, kısa çatal kollu
                    {
                        if (i == 0) Altigen(g, 0.42f + p * 1.2f, Tau / 12f, r);
                        Cubuk(g, d, 0f, 0.30f, 0f, 0.80f, 0.06f, 0.05f, p, r);
                        for (int s = -1; s <= 1; s += 2) Cubuk(g, d, 0f, 0.72f, s * 0.16f, 0.94f, 0.045f, 0.035f, p, r);
                    }
                }
            }
            // buz mavisi iç çizgiler
            for (int i = 0; i < 6; i++)
            {
                float d = i * Tau / 6f;
                if (cesit == 2)
                {
                    float x = 0.52f * 0.5f, y = 0.52f * 0.866f;
                    Cubuk(g, d + Tau / 12f, -x, y, x, y, 0.03f, 0.03f, 0f, buz);
                    Cubuk(g, d, 0f, 0.14f, 0f, 0.62f, 0.022f, 0.022f, 0f, buz);
                }
                else if (cesit == 3) Cubuk(g, d, 0f, 0.18f, 0f, 0.80f, 0.03f, 0.018f, 0f, buz);
                else if (cesit == 1) Cubuk(g, d, 0f, 0.66f, 0f, 0.88f, 0.03f, 0.012f, 0f, buz);
                else if (cesit == 7) Cubuk(g, d + Tau / 12f, 0f, 0.08f, 0f, 0.30f, 0.028f, 0.02f, 0f, buz);
            }
            Altigen(g, cesit == 2 ? 0.16f : 0.11f, Tau / 12f, buz);
            return g;
        }

        /// <summary>Yumuşak kar topağı: kontur, gölgeli gövde, aydınlık yüz (düz, kameraya dönük). COLOR gerçek renk.</summary>
        public static Ag Topak(int cesit)
        {
            var g = new Ag();
            var z = new Zar(500 + cesit);
            const int D = 9;
            var ry = new float[D];
            for (int i = 0; i < D; i++) ry[i] = z.A(0.82f, 1.08f);
            for (int k = 0; k < 3; k++)
            {
                float r = k == 0 ? 1.0f : k == 1 ? 0.84f : 0.62f, kx = k == 2 ? -0.10f : 0f, ky = k == 2 ? 0.14f : 0f;
                Color32 renk = k == 0 ? Renk(0x8D9AC8, 255) : k == 1 ? Renk(0xD5DFF4, 255) : Renk(0xFFFFFF, 255);
                int o = g.Kose(new Vector3(kx, ky, 0f), Arka, renk, 0f, 0f);
                for (int i = 0; i < D; i++)
                {
                    float a = i / (float)D * Tau;
                    g.Kose(new Vector3(kx + Mathf.Cos(a) * r * ry[i], ky + Mathf.Sin(a) * r * ry[i], 0f), Arka, renk, 0f, 0f);
                }
                for (int i = 0; i < D; i++) g.Uc(o, o + 1 + i, o + 1 + (i + 1) % D);
            }
            return g;
        }

        /// <summary>Uzaktaki tane: yalnız kontur ve gövde (8 üçgen).</summary>
        public static Ag TopakUzak()
        {
            var g = new Ag();
            for (int k = 0; k < 2; k++)
            {
                float r = k == 0 ? 1f : 0.74f, ky = k == 0 ? 0f : 0.10f;
                Color32 renk = k == 0 ? Renk(0x9FB0DA, 255) : Renk(0xFFFFFF, 255);
                int b = g.v.Count;
                for (int i = 0; i < 6; i++)
                {
                    float a = i / 6f * Tau;
                    g.Kose(new Vector3(Mathf.Cos(a) * r, ky + Mathf.Sin(a) * r, 0f), Arka, renk, 0f, 0f);
                }
                for (int i = 1; i < 5; i++) g.Uc(b, b + i, b + i + 1);
            }
            return g;
        }

        // ================================================================ DOLU

        /// <summary>Dolu tanesi: pürüzlü yirmiyüzlü (80 üçgen, yarıçap ~1).</summary>
        public static Ag Dolu(int cesit)
        {
            var g = new Ag();
            var z = new Zar(700 + cesit);
            const float T = 1.6180340f;
            float[] k = { -1, T, 0, 1, T, 0, -1, -T, 0, 1, -T, 0, 0, -1, T, 0, 1, T, 0, -1, -T, 0, 1, -T, T, 0, -1, T, 0, 1, -T, 0, -1, -T, 0, 1 };
            int[] y = { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
            for (int i = 0; i < 12; i++) DoluKose(g, new Vector3(k[i * 3], k[i * 3 + 1], k[i * 3 + 2]), z.A(0.90f, 1.06f));
            for (int i = 0; i < 60; i += 3)
            {
                int a = y[i], b = y[i + 1], c = y[i + 2];
                int ab = DoluOrta(g, a, b), bc = DoluOrta(g, b, c), ca = DoluOrta(g, c, a);
                g.UcYonlu(a, ab, ca); g.UcYonlu(ab, b, bc); g.UcYonlu(ca, bc, c); g.UcYonlu(ab, bc, ca);
            }
            return g;
        }

        static int DoluKose(Ag g, Vector3 p, float r)
        {
            Vector3 b = Vector3.Normalize(p);
            return g.Kose(b * r, b, Renk(0xFFFFFF, 255), 0f, 0f);
        }

        static int DoluOrta(Ag g, int a, int b)
        {
            Vector3 o = Vector3.Normalize(g.v[a] + g.v[b]);
            for (int i = 12; i < g.v.Count; i++) if (Vector3.SqrMagnitude(g.n[i] - o) < 1e-4f) return i;
            return DoluKose(g, o, 0.97f + 0.09f * Kesir(o.x * 7.3f + o.y * 3.1f));
        }

        // ================================================================ YAPRAK, ÇİÇEK, KÂĞIT

        /// <summary>
        /// Yıldız biçimli dış çizgiden bükük yaprak: ortadan V katlı, ucu kıvrık; iki yarı iki ton, dışta koyu kontur, ortada damar.
        /// kx: sağ yarının köşeleri (x, y çiftleri, dipten uca); sol yarı aynası.
        /// </summary>
        static Ag YaprakKur(float[] kx, int acik, int koyu, int kontur, float kat, float kivrim, bool sap)
        {
            var g = new Ag();
            int m = kx.Length / 2;
            for (int gec = 0; gec < 2; gec++)
            {
                float b = gec == 0 ? 1.13f : 1f, oy = 0.02f;
                for (int s = -1; s <= 1; s += 2)
                {
                    Color32 r = gec == 0 ? Renk(kontur, 255) : Renk(s < 0 ? koyu : acik, 255);
                    int o = YaprakKose(g, 0f, oy, kat, kivrim, gec, r);
                    for (int i = 0; i < m; i++) YaprakKose(g, kx[i * 2] * b * s, oy + (kx[i * 2 + 1] - oy) * b, kat, kivrim, gec, r);
                    for (int i = 0; i + 1 < m; i++) g.Uc(o, o + 1 + i, o + 2 + i);
                }
            }
            if (sap)
            {
                int a = YaprakKose(g, -0.05f, -0.98f, kat, kivrim, 2, Renk(kontur, 255)), b = YaprakKose(g, 0.05f, -0.98f, kat, kivrim, 2, Renk(kontur, 255));
                int c = YaprakKose(g, 0.03f, 0.55f, kat, kivrim, 2, Renk(kontur, 255)), d = YaprakKose(g, -0.03f, 0.55f, kat, kivrim, 2, Renk(kontur, 255));
                int e = YaprakKose(g, -0.06f, -1.38f, kat, kivrim, 2, Renk(kontur, 255)), f = YaprakKose(g, 0.05f, -1.40f, kat, kivrim, 2, Renk(kontur, 255));
                g.Dort(a, b, c, d); g.Dort(e, f, b, a);
            }
            return g;
        }

        // Katlar iki yüzden de görünür: sıra (kontur, gövde, damar) aynı düzlemde, derinlik yazılmadığı için çizim sırası belirler
        static int YaprakKose(Ag g, float x, float y, float kat, float kivrim, int sira, Color32 r)
        {
            float z = -Mathf.Abs(x) * kat + y * y * kivrim;
            return g.Kose(new Vector3(x, y, z), Vector3.Normalize(new Vector3(x < 0f ? -kat : kat, 0f, 1f)), r, sira, 0f);
        }

        /// <summary>0 çınar / akçaağaç, 1 oval (kavak), 2 meşe, 3 söğüt; 4-5 çiçek yaprağı; 6 kâğıt parçası. Boy ~2 (−1..1).</summary>
        public static Ag Yaprak(int cesit)
        {
            if (cesit == 0)
            {
                float[] k = { 0f, -0.78f, 0.10f, -0.62f, 0.52f, -0.80f, 0.46f, -0.52f, 0.98f, -0.30f, 0.72f, -0.06f, 0.96f, 0.30f, 0.56f, 0.22f, 0.52f, 0.46f, 0.30f, 0.38f, 0.32f, 0.66f, 0.16f, 0.62f, 0f, 1.02f };
                return YaprakKur(k, 0xE8873A, 0xC9602C, 0x5A2A34, 0.35f, 0.22f, true);
            }
            if (cesit == 1)
            {
                float[] k = { 0f, -0.86f, 0.30f, -0.72f, 0.55f, -0.40f, 0.62f, -0.05f, 0.52f, 0.32f, 0.30f, 0.66f, 0.10f, 0.90f, 0f, 1.02f };
                return YaprakKur(k, 0xF0C24A, 0xD49A32, 0x5E3F2C, 0.40f, 0.28f, true);
            }
            if (cesit == 2)
            {
                float[] k = { 0f, -0.90f, 0.16f, -0.74f, 0.36f, -0.62f, 0.24f, -0.42f, 0.54f, -0.26f, 0.56f, -0.10f, 0.32f, 0.00f, 0.60f, 0.20f, 0.58f, 0.38f, 0.32f, 0.42f, 0.40f, 0.68f, 0.26f, 0.88f, 0f, 1.00f };
                return YaprakKur(k, 0xB9793C, 0x96582F, 0x4A2B2E, 0.30f, 0.20f, true);
            }
            if (cesit == 3)
            {
                float[] k = { 0f, -1.0f, 0.12f, -0.72f, 0.22f, -0.25f, 0.21f, 0.20f, 0.12f, 0.66f, 0f, 1.12f };
                return YaprakKur(k, 0xA9B84E, 0x7F9440, 0x3F4A34, 0.45f, 0.34f, true);
            }
            if (cesit == 4)
            {
                float[] k = { 0f, -0.90f, 0.26f, -0.62f, 0.58f, -0.10f, 0.66f, 0.34f, 0.50f, 0.74f, 0.24f, 0.90f, 0f, 0.62f };
                return YaprakKur(k, 0xFFC9DC, 0xF7A6C4, 0xB0628E, 0.30f, 0.30f, false);
            }
            if (cesit == 5)
            {
                float[] k = { 0f, -0.80f, 0.34f, -0.60f, 0.60f, -0.12f, 0.62f, 0.30f, 0.40f, 0.70f, 0f, 0.84f };
                return YaprakKur(k, 0xFFFFFF, 0xF3E3F0, 0xA889B4, 0.25f, 0.34f, false);
            }
            // kâğıt: iki yöne kıvrılmış yaprak, üstünde yazı satırları
            var g = new Ag();
            KagitYama(g, -0.76f, -1.02f, 0.76f, 1.02f, Renk(0x6A6078, 255));
            KagitYama(g, -0.70f, -0.95f, 0.70f, 0.95f, Renk(0xF7F1E4, 255));
            for (int i = 0; i < 5; i++) KagitYama(g, -0.50f, 0.52f - i * 0.27f, i == 4 ? 0.05f : 0.50f, 0.60f - i * 0.27f, Renk(i == 0 ? 0xD9694A : 0xA9A2B4, 255));
            return g;
        }

        static void KagitYama(Ag g, float x0, float y0, float x1, float y1, Color32 r)
        {
            int bas = g.v.Count;
            for (int j = 0; j < 4; j++)
                for (int i = 0; i < 3; i++)
                {
                    float x = x0 + (x1 - x0) * i / 2f, y = y0 + (y1 - y0) * j / 3f;
                    g.Kose(new Vector3(x, y, 0.22f * Mathf.Sin(y * 2.2f) + 0.10f * x * x), new Vector3(0f, 0f, 1f), r, 0f, 0f);
                }
            for (int j = 0; j < 3; j++)
                for (int i = 0; i < 2; i++) { int a = bas + j * 3 + i; g.Dort(a, a + 1, a + 4, a + 3); }
        }

        // ================================================================ ŞERİTLER: rüzgâr, sıcak hava, şimşek

        /// <summary>
        /// Rüzgâr çizgisi (düz şerit; x ilerleme yönü 0..1, y yana): dalgalı gövde, ucunda kıvrım. NORMAL.xy = genişleme yönü,
        /// TEXCOORD1.z = yol payı 0..1, w = yan (−1, 1). cesit 0 düz dalga, 1 tek kıvrım, 2 geniş kıvrım.
        /// </summary>
        public static Ag RuzgarCizgi(int cesit)
        {
            var g = new Ag();
            int say = cesit == 0 ? 18 : 34;
            var px = new float[say + 1];
            var py = new float[say + 1];
            for (int i = 0; i <= say; i++)
            {
                float u = i / (float)say, d = cesit == 0 ? 1f : 0.55f;
                if (u <= d)
                {
                    float s = u / d;
                    px[i] = s * (cesit == 0 ? 1f : 0.72f);
                    py[i] = 0.035f * Mathf.Sin(s * 5.2f + cesit);
                }
                else
                {
                    // sarmal: yarıçap küçülerek içeri döner
                    float s = (u - d) / (1f - d), r0 = cesit == 1 ? 0.105f : 0.15f;
                    float a = -1.5708f + s * (cesit == 1 ? 5.0f : 4.2f), r = r0 * (1f - 0.62f * s);
                    float bas = 0.035f * Mathf.Sin(5.2f + cesit);
                    px[i] = 0.72f + Mathf.Cos(a) * r;
                    py[i] = bas + r0 + Mathf.Sin(a) * r;
                }
            }
            for (int i = 0; i <= say; i++)
            {
                int a = Mathf.Max(0, i - 1), b = Mathf.Min(say, i + 1);
                var yn = Vector3.Normalize(new Vector3(-(py[b] - py[a]), px[b] - px[a], 0f));
                float u = i / (float)say;
                int no = g.Kose(new Vector3(px[i], py[i], 0f), yn, Renk(0xFFFFFF, 255), u, -1f);
                g.Kose(new Vector3(px[i], py[i], 0f), yn, Renk(0xFFFFFF, 255), u, 1f);
                if (i > 0) g.Dort(no - 2, no, no + 1, no - 1);
            }
            return g;
        }

        /// <summary>Sıcak hava çizgisi: yukarı uzanan şerit; dalgası gölgelendiricide. TEXCOORD1.z = boy payı, w = yan.</summary>
        public static Ag SicakCizgi()
        {
            var g = new Ag();
            for (int i = 0; i <= 10; i++)
            {
                float u = i / 10f;
                int no = g.Kose(new Vector3(0f, u, 0f), new Vector3(1f, 0f, 0f), Renk(0xFFFFFF, 255), u, -1f);
                g.Kose(new Vector3(0f, u, 0f), new Vector3(1f, 0f, 0f), Renk(0xFFFFFF, 255), u, 1f);
                if (i > 0) g.Dort(no - 2, no, no + 1, no - 1);
            }
            return g;
        }

        /// <summary>
        /// Şimşek: buluttan (0,0,−1) yere (0,0,0) inen dallı şerit; gölgelendiricide kameraya döner. NORMAL = çizginin yönü,
        /// TEXCOORD1.z = ulaşma zamanı 0..1, w = yan × yarı genişlik, COLOR: r = kat (0 parıltı, 128 mor kılıf, 255 beyaz öz),
        /// g = dal düzeyi (0 ana, 128 dal, 255 ince dal), b = 255: yerdeki çarpma yıldızı. TEXCOORD0.x = yan (−1, 1).
        /// </summary>
        public static Ag Simsek(int cesit)
        {
            var g = new Ag();
            var z = new Zar(900 + cesit * 13);
            for (int kat = 0; kat < 3; kat++)
            {
                z = new Zar(900 + cesit * 13);
                float ba = z.A(0f, Tau), by = z.A(0.22f, 0.40f);                 // kamera yukarıdan bakar: eğik inen kol daha okunur
                var bas = new Vector3(Mathf.Cos(ba) * by, Mathf.Sin(ba) * by, -1f);
                Dal(g, z, kat, 0, bas, new Vector3(0f, 0f, 0f), 0f, 1f, cesit == 5 ? 0.020f : 0.016f, 34, 5 + cesit % 3);
                if (cesit == 4) Dal(g, z, kat, 0, bas, new Vector3(0.24f, 0.10f, 0f), 0f, 1f, 0.011f, 28, 2);    // çift inen
            }
            // çarpma yıldızı
            for (int kat = 0; kat < 2; kat++)
            {
                Color32 r = new Color32((byte)(kat == 0 ? 0 : 255), 0, 255, 255);
                float b = kat == 0 ? 0.15f : 0.055f;
                int o = g.Kose(new Vector3(0f, 0f, -0.004f), Arka, r, 1f, 0f);
                for (int i = 0; i < 18; i++)
                {
                    float a = i / 18f * Tau, y = b * (i % 2 == 0 ? z.A(0.75f, 1.1f) : 0.42f);
                    g.Kose(new Vector3(Mathf.Cos(a) * y, Mathf.Sin(a) * y, -0.004f), Arka, r, 1f, 1f);
                }
                for (int i = 0; i < 18; i++) g.Uc(o, o + 1 + i, o + 1 + (i + 1) % 18);
            }
            return g;
        }

        static void Dal(Ag g, Zar z, int kat, int duzey, Vector3 a, Vector3 b, float t0, float t1, float kal, int say, int dalSayi)
        {
            var p = new Vector3[say + 1];
            float uzun = Vector3.Magnitude(b - a);
            float sx = 0f, sy = 0f;
            for (int i = 0; i <= say; i++)
            {
                float s = i / (float)say, orta = Mathf.Sin(s * 3.14159f);
                // zikzak: her adımda yön değişir, uçlarda söner
                float gk = duzey == 0 ? (i % 4 == 0 ? 0.085f : 0.026f) : 0.085f;       // ana kol: büyük kırılmalar arasında ince titreme
                sx = sx * (duzey == 0 ? 0.80f : 0.45f) + z.A(-1f, 1f) * uzun * gk;
                sy = sy * (duzey == 0 ? 0.80f : 0.45f) + z.A(-1f, 1f) * uzun * gk;
                float son = duzey == 0 ? Mathf.Min(1f, orta * 2.2f) : Mathf.Min(1f, s * 4f);
                p[i] = a + (b - a) * s + new Vector3(sx * son, sy * son, (i == 0 || i == say) ? 0f : z.A(-0.25f, 0.25f) * uzun / say);
            }
            int gen = kat == 0 ? 7 : kat == 1 ? 2 : 1;
            float w = kal * (kat == 2 ? 0.55f : gen * 0.62f);
            var renk = new Color32((byte)(kat == 0 ? 0 : kat == 1 ? 128 : 255), (byte)(duzey == 0 ? 0 : duzey == 1 ? 128 : 255), 0, 255);
            for (int i = 0; i <= say; i++)
            {
                float s = i / (float)say;
                var yon = Vector3.Normalize(p[Mathf.Min(say, i + 1)] - p[Mathf.Max(0, i - 1)]);
                float wi = w * (duzey == 0 ? 1.1f - 0.45f * s : Mathf.Max(0f, 1f - s));      // dal ucu sivri
                float t = t0 + (t1 - t0) * s;
                int no = g.Kose(p[i], yon, renk, t, -wi);
                g.Kose(p[i], yon, renk, t, wi);
                g.u0[no] = new Vector4(-1f, s, 0f, 0f);
                g.u0[no + 1] = new Vector4(1f, s, 0f, 0f);
                if (i > 0) g.Dort(no - 2, no, no + 1, no - 1);
            }
            for (int d = 0; d < dalSayi; d++)
            {
                float yer = duzey == 0 ? 0.12f + 0.68f * (d + z.A(0f, 0.8f)) / dalSayi : z.A(0.3f, 0.75f);
                int i = Mathf.Clamp((int)(yer * say), 1, say - 1);
                float aci = z.A(0f, Tau), boy = uzun * (duzey == 0 ? z.A(0.26f, 0.46f) : z.A(0.34f, 0.55f));
                var uc = p[i] + new Vector3(Mathf.Cos(aci) * boy * 0.9f, Mathf.Sin(aci) * boy * 0.9f, boy * z.A(0.30f, 0.65f));
                if (uc.z > -0.03f) uc.z = -0.03f;
                float t = t0 + (t1 - t0) * i / say;
                Dal(g, z, kat, duzey + 1, p[i], uc, t, Mathf.Min(1f, t + 0.3f), kal * 0.55f, duzey == 0 ? 7 : 4, duzey == 0 ? 2 : 0);
            }
        }

        // ================================================================ GÖKKUŞAĞI

        /// <summary>Yarım çember kuşak (x yana, yukarı −Z; dış yarıçap 1): yedi bant, dışta ve içte ışıltı. TEXCOORD1.z = uçtan uca 0..1, w = bant payı.</summary>
        public static Ag Gokkusagi()
        {
            var g = new Ag();
            int[] renk = { 0xF2675E, 0xF79A4E, 0xF9DD5F, 0x7FD069, 0x55BFE0, 0x5C82DE, 0x9A6BD3 };
            const int D = 56;
            for (int b = -1; b <= 7; b++)
            {
                float r1 = b < 0 ? 1.022f : 1f - b * 0.021f, r0 = b < 0 ? 1f : b == 7 ? r1 - 0.022f : r1 - 0.021f;
                int hex = b < 0 ? 0xF9B7A0 : b == 7 ? 0xC9A8EC : renk[b];
                for (int i = 0; i <= D; i++)
                {
                    float u = i / (float)D, a = u * 3.14159265f, cs = Mathf.Cos(a), sn = Mathf.Sin(a);
                    int no = g.Kose(new Vector3(cs * r1, 0f, -sn * r1), Arka, Renk(hex, b < 0 ? 0 : b == 7 ? 110 : 255), u, 0f);
                    g.Kose(new Vector3(cs * r0, 0f, -sn * r0), Arka, Renk(hex, b < 0 ? 110 : b == 7 ? 0 : 255), u, 1f);
                    if (i > 0) g.Dort(no - 2, no, no + 1, no - 1);
                }
            }
            return g;
        }
    }
}
