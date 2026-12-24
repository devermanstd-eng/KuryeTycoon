using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehir (u401): Erman'ın onayladığı örnek şehir görünümü oyunun kendi sokak ve arsa verisiyle. Yeni şehrin (C4-3) arsalarına
    /// Atölye binaları yerine bu görünümün binaları kurulur; sokak ağaçları, park etmiş araçlar, lambalar, bahçeler, bordür, yol
    /// çizgileri, rıhtım, köprü korkulukları, parklar ve meydan da buradan gelir.
    ///
    /// Veri: Resources/YeniSehir/hedef_sehir.bytes (gzip). Üretici: Tools/HedefSehir~ (C++; OKU.md). İçinde
    ///  1) şablonlar: bina / ağaç / araç / lamba, her biri üç ayrıntı düzeyiyle (LOD0 yakın, LOD1 orta, LOD2 uzak), metre;
    ///  2) yerleşim: şablon, konum (kare), ön yön (derece), ölçek, kaydolduğu kare, kapladığı arsalar;
    ///  3) kır ağaçları; 4) arazi yükseklik ızgarası (u404: nehir vadide, mahalleler yamaçta; büyük yapıların arsası düz).
    /// Sabit çevre (8 × 8 karelik parçalar) ayrı dosyada: hedef_cevre.bytes; yakın modeller (LOD0) hedef_yakin.bytes.
    /// Şablonların yapısı Atölye şablonlarıyla aynıdır (LOD0, LOD0Tek, LOD1, LOD2 "_UzakBina", Golge): sanal binalar, şehir kümeleri,
    /// kilitli semt tonu ve gece ışıkları değişmeden çalışır. Yakın modeller (LOD0Tek, LOD1) ilk gerektiğinde yazılır (Doldur).
    /// Hız (24.12): sıkıştırılmış dosyalar menüdeyken iş parçacıklarında tam boyunda açılır (OnYukle); köşe çözümü çok çekirdekte, yeniden
    /// kullanılan tamponlarda (MeshVeri, TopluDoldur, CevreKur); ana iş parçacığı yalnız mesh'leri yükler. Yaprak grubu yapıyla tek alt
    /// mesh (malzemeleri aynı, tür köşede): ağaç ve bahçeli bina başına bir çağrı az.
    /// Yalnız görüntü: CityMap, yol bulma, denge ve kayıt aynıdır. Dükkânlar ve merkez ofis yine kendi Atölye binalarıyla kurulur.
    /// Unity'de derlenmeden yazıldı (u401).
    /// </summary>
    public static class HedefSehir
    {
        public const string Anahtar = "KuryeTycoon.HedefSehir";
        const string Kaynak = "YeniSehir/hedef_sehir", CevreKaynak = "YeniSehir/hedef_cevre", YakinKaynak = "YeniSehir/hedef_yakin", YolKaynak = "YeniSehir/hedef_yol";
        const string GolgelendiriciAdi = "KuryeTycoon/HedefToon";
        const float Cozunurluk = 0.005f;      // konum birimi: 5 mm
        const float KareMetre = 14f;
        const int AltSayi = 7;                // malzeme grubu: yapı, cam ×3, vitrin, yaprak, lamba

        /// <summary>Ayar (kayıt değil), varsayılan açık. Kapalıyken yeni şehir eski haline (Atölye binaları) döner.</summary>
        public static bool AyarAcik => PlayerPrefs.GetInt(Anahtar, 1) == 1;

        static bool acik;
        /// <summary>Hedef şehir kuruluyor mu: ayar açık, yeni şehir açık, veri ve gölgelendirici var. <see cref="Yenile"/> yazar.</summary>
        public static bool Acik => acik;

        public class Sablon
        {
            public string ad;
            public float en, derin, boy;
            public readonly int[] lod = new int[3];     // verideki başlangıç
            public GameObject go;
            public Mesh yakin, orta;                    // ilk gerektiğinde yazılır
            public bool dolu;
            public Mesh uzak;                           // en uzak model
            public Material[] yakinMat, ortaMat, uzakMat;
        }

        public struct Yer
        {
            public short sablon, tx, ty, arsa0, arsa1;
            public float x, y, aci, olcek, ek;      // ek: zeminden ek yükseklik (yamaçta taban)
        }

        /// <summary>Kır ağacı (koru, çit boyu, nehir kıyısı): nesnesi yok, <see cref="HedefOrman"/> toplu çizer.</summary>
        public struct Agac
        {
            public short sablon;
            public float x, y, aci, olcek;
        }

        struct CevreParca { public float x, y; public int bas; }

        static byte[] veri;
        static int arsaSayisi;
        static Sablon[] sablonlar;
        static Yer[] yerler;
        static CevreParca[] cevre;
        static Agac[] kirAgaclari;
        static readonly Dictionary<GameObject, Sablon> sahip = new Dictionary<GameObject, Sablon>();
        static Transform kok;
        static Shader golgelendirici;
        static Material[] malzemeler, cevreMalzemeler;
        static readonly Dictionary<string, Material> zeminler = new Dictionary<string, Material>();

        public static Yer[] Yerler => yerler;
        public static Agac[] KirAgaclari => kirAgaclari;

        /// <summary>u411: yerleşimde şirketin garajı var mı (üretici: Tools/HedefSehir~/garaj.h).</summary>
        public static bool GarajVar
        {
            get
            {
                if (sablonlar == null || yerler == null) return false;
                foreach (var y in yerler) if (sablonlar[y.sablon].ad.StartsWith("sirket_garaj", StringComparison.Ordinal)) return true;
                return false;
            }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            acik = false; yollar = null; veri = null; cevreVeri = null; yakinVeri = null; yukseklik = null; sablonlar = null; yerler = null; cevre = null; kok = null; golgelendirici = null;
            malzemeler = null; cevreMalzemeler = null;
            sahip.Clear(); zeminler.Clear(); acilan.Clear();
        }

        /// <summary>Ayarı okur, açıksa veriyi yükler (YeniSehir.Yenile'den hemen sonra, City3D.Build başında). Sorun varsa kapalı kalır.</summary>
        public static void Yenile()
        {
            acik = false;
            if (!AyarAcik || !YeniSehir.Acik) return;
            if (golgelendirici == null) golgelendirici = Shader.Find(GolgelendiriciAdi);
            if (golgelendirici == null || !golgelendirici.isSupported)
            {
                Debug.LogWarning("Kurye Tycoon · hedef şehir: " + GolgelendiriciAdi + " bulunamadı ya da derlenmedi. Yeni şehir Atölye binalarıyla kurulur.");
                return;
            }
            if (sablonlar == null)
            {
                try { Yukle(); }
                catch (Exception e)
                {
                    Debug.LogWarning("Kurye Tycoon · hedef şehir: veri okunamadı (" + e.Message + "). Yeni şehir Atölye binalarıyla kurulur.");
                    veri = null; cevreVeri = null; yakinVeri = null; yukseklik = null; sablonlar = null;
                    acilan.Clear();
                    return;
                }
            }
            if (sablonlar == null) return;
            if (YeniSehir.V == null || YeniSehir.V.arsalar.Length != arsaSayisi)
            {
                Debug.LogWarning("Kurye Tycoon · hedef şehir: veri başka arsa düzeni için üretilmiş (Tools/HedefSehir~/OKU.md ile yeniden üret). Yeni şehir Atölye binalarıyla kurulur.");
                return;
            }
            acik = true;
        }

        // ---------------------------------------------------------------- okuma

        static int I32(ref int p) { int v = BitConverter.ToInt32(veri, p); p += 4; return v; }
        static float F32(ref int p) { float v = BitConverter.ToSingle(veri, p); p += 4; return v; }
        static short I16(ref int p) { short v = BitConverter.ToInt16(veri, p); p += 2; return v; }

        static void Yukle()
        {
            var olcum = System.Diagnostics.Stopwatch.StartNew();
            SureDosya = SureHazirlik = SureSablon = SureCozum = SureMesh = 0;
            AcmayaBasla();
            veri = Acilan(Kaynak);
            if (veri == null) return;
            cevreVeri = Acilan(CevreKaynak);
            yakinVeri = Acilan(YakinKaynak);
            if (cevreVeri == null || yakinVeri == null) { veri = null; return; }
            SureDosya = olcum.Elapsed.TotalMilliseconds;
            int p = 0;
            if (veri.Length < 16 || veri[0] != 'H' || veri[1] != 'D' || veri[2] != 'S' || veri[3] != '7') throw new Exception("imza");
            p = 4;
            arsaSayisi = I32(ref p);
            var s = new Sablon[I32(ref p)];
            for (int i = 0; i < s.Length; i++)
            {
                int n = veri[p++];
                var t = new Sablon { ad = System.Text.Encoding.ASCII.GetString(veri, p, n) };
                p += n;
                t.en = F32(ref p); t.derin = F32(ref p); t.boy = F32(ref p);
                for (int l = 1; l < 3; l++) { t.lod[l] = p; MeshAtla(ref p); }
                s[i] = t;
            }
            var y = new Yer[I32(ref p)];
            for (int i = 0; i < y.Length; i++)
            {
                Yer r;
                r.sablon = I16(ref p);
                r.x = F32(ref p); r.y = F32(ref p); r.aci = F32(ref p); r.olcek = F32(ref p);
                r.tx = I16(ref p); r.ty = I16(ref p); r.arsa0 = I16(ref p); r.arsa1 = I16(ref p);
                r.ek = I16(ref p) * 0.01f / KareMetre;
                y[i] = r;
            }
            var o = new Agac[I32(ref p)];
            for (int i = 0; i < o.Length; i++)
            {
                Agac r;
                r.sablon = I16(ref p);
                r.x = F32(ref p); r.y = F32(ref p); r.aci = F32(ref p); r.olcek = F32(ref p);
                o[i] = r;
            }
            // arazi ızgarası (santimetre, satırda bir öncekinden fark)
            yX0 = F32(ref p); yY0 = F32(ref p); yAdim = F32(ref p); yEn = I32(ref p); yBoy = I32(ref p);
            var yz = new float[yEn * yBoy];
            int son = 0;
            for (int i = 0; i < yz.Length; i++)
            {
                if (i % yEn == 0) son = 0;
                son += Zig(veri[p + i] | veri[p + yz.Length + i] << 8);
                yz[i] = son * 0.01f / KareMetre;
            }
            p += yz.Length * 2;
            var dn = new Vector4[I32(ref p)];
            for (int i = 0; i < dn.Length; i++) dn[i] = new Vector4(F32(ref p), F32(ref p), F32(ref p), F32(ref p));
            // nehir maskesi (u406): içeride artı uzaklık
            nX0 = F32(ref p); nY0 = F32(ref p); nAdim = F32(ref p); nEn = I32(ref p); nBoy = I32(ref p);
            suDerin = F32(ref p);
            var nm = new byte[nEn * nBoy];
            Buffer.BlockCopy(veri, p, nm, 0, nm.Length);
            p += nm.Length;
            HedefTrafik.Oku(veri, ref p);      // u405
            if (p != veri.Length) throw new Exception("boy");

            // yakın modeller
            var ana = veri;
            veri = yakinVeri;
            try
            {
                if (veri.Length < 4 || veri[0] != 'H' || veri[1] != 'D' || veri[2] != 'Y' || veri[3] != '3') throw new Exception("yakın model imzası");
                p = 4;
                foreach (var t in s) { t.lod[0] = p; MeshAtla(ref p); }
                if (p != veri.Length) throw new Exception("yakın model boyu");
            }
            finally { veri = ana; }

            // sabit çevre
            CevreParca[] c;
            veri = cevreVeri;
            try
            {
                if (veri.Length < 8 || veri[0] != 'H' || veri[1] != 'D' || veri[2] != 'C' || veri[3] != '3') throw new Exception("çevre imzası");
                p = 4;
                c = new CevreParca[I32(ref p)];
                for (int i = 0; i < c.Length; i++)
                {
                    c[i].x = F32(ref p); c[i].y = F32(ref p); c[i].bas = p;
                    MeshAtla(ref p);
                }
                if (p != veri.Length) throw new Exception("çevre boyu");
            }
            finally { veri = ana; }
            YolOku();
            yukseklik = yz;
            nehir = nm;
            doneller = dn;
            sablonlar = s; yerler = y; cevre = c; kirAgaclari = o;
            Debug.Log($"Kurye Tycoon · hedef şehir verisi: {s.Length} şablon, {y.Length} yerleşim, {c.Length} çevre parçası, {o.Length} kır ağacı");
        }

        // ---------------------------------------------------------------- yol yüzeyleri (u412)

        /// <summary>Üretilmiş yol yüzeyi: kare biriminde köşeler ve üçgenler (düz; araziye <see cref="AraziyeOturt"/> oturtur).</summary>
        public class YolYuzeyi { public Vector2[] v; public int[] t; }
        /// <summary>Yüzey sırası (Tools/HedefSehir~/yolson.h > YKM).</summary>
        public const int YolKaldirim = 0, YolAsfalt = 1, YolKupTas = 2, YolBanket = 3, YolCakil = 4, YolKirCizgi = 5, YolKirAsfalt = 6;
        static YolYuzeyi[] yollar;

        /// <summary>Şehir ve kır yolları hedef_yol.bytes'tan çizilir mi (bordür ve boya aynı alandan çıkar; dosya yoksa eski çokgenler).</summary>
        public static bool YolVar => acik && yollar != null;
        public static YolYuzeyi Yol(int i) => yollar[i];

        static void YolOku()
        {
            yollar = null;
            var d = Acilan(YolKaynak);
            if (d == null) return;
            var ana = veri;
            veri = d;
            try
            {
                if (d.Length < 8 || d[0] != 'H' || d[1] != 'D' || d[2] != 'R' || d[3] != '1') throw new Exception("yol imzası");
                int p = 4;
                var r = new YolYuzeyi[I32(ref p)];
                for (int i = 0; i < r.Length; i++)
                {
                    var y = new YolYuzeyi { v = new Vector2[I32(ref p)] };
                    for (int k = 0; k < y.v.Length; k++) y.v[k].x = F32(ref p);
                    for (int k = 0; k < y.v.Length; k++) y.v[k].y = F32(ref p);
                    y.t = new int[I32(ref p)];
                    Buffer.BlockCopy(d, p, y.t, 0, y.t.Length * 4);
                    p += y.t.Length * 4;
                    r[i] = y;
                }
                if (p != d.Length || r.Length <= YolKirAsfalt) throw new Exception("yol boyu");
                yollar = r;
            }
            catch (Exception e) { Debug.LogWarning("Kurye Tycoon · hedef şehir: yol yüzeyleri okunamadı (" + e.Message + "). Yollar oyun.json çokgenlerinden çizilir."); }
            finally { veri = ana; }
        }

        // Açılan (ya da açılmakta olan) dosyalar. Boş görev: dosya yok.
        static readonly Dictionary<string, Task<byte[]>> acilan = new Dictionary<string, Task<byte[]>>();

        /// <summary>Menüdeyken: şehir dosyaları (~208 MB açılmış) arka planda açılmaya başlar; "Devam et" yalnız bitmemiş olanı bekler.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void OnYukle()
        {
            if (!AyarAcik || !YeniSehir.AyarAcik || sablonlar != null) return;
            try { AcmayaBasla(); }
            catch (Exception e) { Debug.LogException(e); acilan.Clear(); }
        }

        static void AcmayaBasla()
        {
            foreach (var ad in new[] { YakinKaynak, CevreKaynak, Kaynak, YolKaynak }) if (!acilan.ContainsKey(ad)) acilan[ad] = Ac(ad);
        }

        /// <summary>Açılmış dosyayı alır (bitmediyse bekler) ve bırakır: ikinci istek dosyayı yeniden açar.</summary>
        static byte[] Acilan(string ad)
        {
            if (!acilan.TryGetValue(ad, out var g)) g = Ac(ad);
            acilan.Remove(ad);
            return g?.GetAwaiter().GetResult();
        }

        /// <summary>
        /// Veri dosyasını okur ve açma işini başlatır. u413: depo sınırı (10 MB) için sıkıştırılmış veri parçalara bölünür: ad.bytes,
        /// ad_2.bytes, ad_3.bytes … (uret.sh böler); parçalar sırayla birleştirilip tek gzip gibi açılır. Açılmış boy gzip'in son dört
        /// baytında: sonuç bir kez, tam boyunda ayrılır (eskiden büyüyen akış ve kopyası ~3 kat bellek harcıyordu).
        /// </summary>
        static Task<byte[]> Ac(string ad)
        {
            var parcalar = new List<byte[]>();
            int toplam = 0;
            for (int k = 1; ; k++)
            {
                var ta = Resources.Load<TextAsset>(k == 1 ? ad : ad + "_" + k);
                if (ta == null) break;
                var b = ta.bytes;
                Resources.UnloadAsset(ta);
                parcalar.Add(b);
                toplam += b.Length;
            }
            if (parcalar.Count == 0) { Debug.LogWarning("Kurye Tycoon · hedef şehir: Resources/" + ad + ".bytes yok."); return null; }
            return Task.Run(() =>
            {
                byte[] sikisik = parcalar[0];
                if (parcalar.Count > 1)
                {
                    sikisik = new byte[toplam];
                    int o = 0;
                    foreach (var b in parcalar) { Buffer.BlockCopy(b, 0, sikisik, o, b.Length); o += b.Length; }
                }
                if (sikisik.Length < 18) throw new Exception(ad + ": kısa dosya");
                int n = BitConverter.ToInt32(sikisik, sikisik.Length - 4);
                if (n < 0) throw new Exception(ad + ": boy");
                var r = new byte[n];
                using (var giris = new MemoryStream(sikisik, false))
                using (var ac = new GZipStream(giris, CompressionMode.Decompress))
                {
                    int dolu = 0;
                    while (dolu < n)
                    {
                        int okunan = ac.Read(r, dolu, n - dolu);
                        if (okunan <= 0) throw new Exception(ad + ": eksik veri");
                        dolu += okunan;
                    }
                }
                return r;
            });
        }

        // ---------------------------------------------------------------- arazi (u404)

        static byte[] cevreVeri, yakinVeri;
        static float[] yukseklik;                 // kare cinsinden; ızgara yAdim kare
        static float yX0, yY0, yAdim = 0.5f;
        static int yEn, yBoy;

        /// <summary>
        /// Arazinin yüksekliği (kare, artı = yukarı). Izgara hücresi iki üçgen (köşegen (1,0)-(0,1)): zemin mesh'leriyle birebir aynı yüzey.
        /// Nehirde ve kıyıda 0. Veri yoksa 0. Arka plan iş parçacığından çağrılabilir.
        /// </summary>
        public static float Yukseklik(float x, float y)
        {
            var g = yukseklik;
            if (g == null) return 0f;
            float a = Mathf.Clamp((x - yX0) / yAdim, 0f, yEn - 1.001f), b = Mathf.Clamp((y - yY0) / yAdim, 0f, yBoy - 1.001f);
            int i = (int)a, j = (int)b;
            a -= i; b -= j;
            int k = j * yEn + i;
            float h10 = g[k + 1], h01 = g[k + yEn];
            if (a + b <= 1f) { float h00 = g[k]; return h00 + (h10 - h00) * a + (h01 - h00) * b; }
            float h11 = g[k + yEn + 1];
            return h11 + (h01 - h11) * (1f - a) + (h10 - h11) * (1f - b);
        }

        /// <summary>
        /// Zemin mesh'lerinin normali, yükseklik ızgarasından: şehir ve kır zemini ayrı mesh; ortak kenarda normal iki yanda aynı
        /// olsun ki sınır ne ton farkı ne çizgi olarak görünsün. Hedef şehir kapalıysa dizi olduğu gibi döner.
        /// </summary>
        public static Vector3[] ZeminNormal(Vector3[] v, Vector3[] n)
        {
            if (!acik || yukseklik == null) return n;
            float a = yAdim;
            var r = new Vector3[v.Length];
            for (int i = 0; i < v.Length; i++)
            {
                float x = v[i].x, y = v[i].y;
                float ex = (Yukseklik(x + a, y) - Yukseklik(x - a, y)) / (2f * a), ey = (Yukseklik(x, y + a) - Yukseklik(x, y - a)) / (2f * a);
                r[i] = new Vector3(-ex, -ey, -1f).normalized;
            }
            return r;
        }

        /// <summary>Zeminin eğimine yatıran dönüş (araçlar): düz zeminde birim.</summary>
        public static Quaternion Egim(float x, float y)
        {
            const float D = 0.12f;
            float dx = (Yukseklik(x + D, y) - Yukseklik(x - D, y)) / (2f * D), dy = (Yukseklik(x, y + D) - Yukseklik(x, y - D)) / (2f * D);
            return Quaternion.FromToRotation(Vector3.back, new Vector3(-dx, -dy, -1f).normalized);
        }

        /// <summary>
        /// Düz çizilmiş yüzeyleri (yol, kaldırım, park) araziye oturtur: büyük üçgenler ızgara çizgilerinde bölünür, sonra her köşe
        /// arazinin yüksekliğini alır. Böylece üst üste duran katmanlar yokuşta birbirine gömülmez.
        /// </summary>
        public static void AraziyeOturt(List<Vector3> v, List<int> t)
        {
            if (yukseklik == null) return;
            var yv = new List<Vector3>(v.Count * 2);
            var yt = new List<int>(t.Count * 2);
            var a = new List<Vector3>(12); var b = new List<Vector3>(12); var c = new List<Vector3>(12); var d = new List<Vector3>(12);
            for (int q = 0; q + 2 < t.Count; q += 3)
            {
                Vector3 p0 = v[t[q]], p1 = v[t[q + 1]], p2 = v[t[q + 2]];
                if (Duzgun(p0, p1, p2))
                {
                    int k = yv.Count;
                    yv.Add(p0); yv.Add(p1); yv.Add(p2);
                    yt.Add(k); yt.Add(k + 1); yt.Add(k + 2);
                    continue;
                }
                int i0 = Mathf.FloorToInt((Mathf.Min(p0.x, Mathf.Min(p1.x, p2.x)) - yX0) / yAdim + 1e-4f), i1 = Mathf.CeilToInt((Mathf.Max(p0.x, Mathf.Max(p1.x, p2.x)) - yX0) / yAdim - 1e-4f);
                int j0 = Mathf.FloorToInt((Mathf.Min(p0.y, Mathf.Min(p1.y, p2.y)) - yY0) / yAdim + 1e-4f), j1 = Mathf.CeilToInt((Mathf.Max(p0.y, Mathf.Max(p1.y, p2.y)) - yY0) / yAdim - 1e-4f);
                for (int i = i0; i < Mathf.Max(i1, i0 + 1); i++)
                {
                    a.Clear(); a.Add(p0); a.Add(p1); a.Add(p2);
                    Kes(a, b, 1f, 0f, yX0 + i * yAdim); Kes(b, a, -1f, 0f, -(yX0 + (i + 1) * yAdim));
                    if (a.Count < 3) continue;
                    for (int j = j0; j < Mathf.Max(j1, j0 + 1); j++)
                    {
                        Kes(a, b, 0f, 1f, yY0 + j * yAdim); Kes(b, c, 0f, -1f, -(yY0 + (j + 1) * yAdim));
                        if (c.Count < 3) continue;
                        float kos = yX0 + yY0 + (i + j + 1) * yAdim;
                        for (int e = 0; e < 2; e++)
                        {
                            if (e == 0) Kes(c, d, 1f, 1f, kos); else Kes(c, d, -1f, -1f, -kos);
                            if (d.Count < 3) continue;
                            int k = yv.Count;
                            yv.AddRange(d);
                            for (int m = 1; m + 1 < d.Count; m++) { yt.Add(k); yt.Add(k + m); yt.Add(k + m + 1); }
                        }
                    }
                }
            }
            for (int i = 0; i < yv.Count; i++) { var p = yv[i]; p.z -= Yukseklik(p.x, p.y); yv[i] = p; }
            v.Clear(); v.AddRange(yv);
            t.Clear(); t.AddRange(yt);
        }

        // Üçgen araziden 4 mm'den az ayrılıyorsa bölmeye gerek yok. u412: tam fark. Üçgen de arazi de parça parça düz olduğundan en büyük
        // fark ya kenarın ızgara çizgisini kestiği yerde ya da üçgenin içindeki ızgara düğümündedir (eskiden 10 noktaya bakılıyordu).
        static bool Duzgun(Vector3 p0, Vector3 p1, Vector3 p2)
        {
            float x0 = Mathf.Min(p0.x, Mathf.Min(p1.x, p2.x)), x1 = Mathf.Max(p0.x, Mathf.Max(p1.x, p2.x));
            float y0 = Mathf.Min(p0.y, Mathf.Min(p1.y, p2.y)), y1 = Mathf.Max(p0.y, Mathf.Max(p1.y, p2.y));
            if (Mathf.Max(x1 - x0, y1 - y0) > 1.5f) return false;
            const float Pay = 0.0003f;
            float h0 = Yukseklik(p0.x, p0.y), h1 = Yukseklik(p1.x, p1.y), h2 = Yukseklik(p2.x, p2.y);
            if (!KenarTut(p0, p1, h0, h1, Pay) || !KenarTut(p1, p2, h1, h2, Pay) || !KenarTut(p2, p0, h2, h0, Pay)) return false;
            float d = (p1.x - p0.x) * (p2.y - p0.y) - (p1.y - p0.y) * (p2.x - p0.x);
            if (Mathf.Abs(d) < 1e-9f) return true;
            int j1 = Mathf.FloorToInt((y1 - yY0) / yAdim), i1 = Mathf.FloorToInt((x1 - yX0) / yAdim);
            for (int j = Mathf.CeilToInt((y0 - yY0) / yAdim); j <= j1; j++)
                for (int i = Mathf.CeilToInt((x0 - yX0) / yAdim); i <= i1; i++)
                {
                    float x = yX0 + i * yAdim, y = yY0 + j * yAdim;
                    float a = ((x - p0.x) * (p2.y - p0.y) - (y - p0.y) * (p2.x - p0.x)) / d, b = ((p1.x - p0.x) * (y - p0.y) - (p1.y - p0.y) * (x - p0.x)) / d;
                    if (a < 0f || b < 0f || a + b > 1f) continue;
                    if (Mathf.Abs(Yukseklik(x, y) - (h0 + (h1 - h0) * a + (h2 - h0) * b)) > Pay) return false;
                }
            return true;
        }

        /// <summary>Kenarın ızgarayı (yatay, düşey, köşegen) kestiği her noktada arazi farkı pay içinde mi.</summary>
        static bool KenarTut(Vector3 u, Vector3 v, float hu, float hv, float pay)
        {
            for (int e = 0; e < 3; e++)
            {
                float s = e == 0 ? (u.x - yX0) / yAdim : e == 1 ? (u.y - yY0) / yAdim : (u.x - yX0 + u.y - yY0) / yAdim;
                float t = e == 0 ? (v.x - yX0) / yAdim : e == 1 ? (v.y - yY0) / yAdim : (v.x - yX0 + v.y - yY0) / yAdim;
                if (Mathf.Abs(t - s) < 1e-5f) continue;
                int son = Mathf.FloorToInt(Mathf.Max(s, t));
                for (int n = Mathf.CeilToInt(Mathf.Min(s, t)); n <= son; n++)
                {
                    float w = (n - s) / (t - s);
                    if (Mathf.Abs(Yukseklik(u.x + (v.x - u.x) * w, u.y + (v.y - u.y) * w) - (hu + (hv - hu) * w)) > pay) return false;
                }
            }
            return true;
        }

        // Dışbükey çokgenin a·x + b·y >= c tarafı
        static void Kes(List<Vector3> g, List<Vector3> r, float a, float b, float c)
        {
            r.Clear();
            int n = g.Count;
            for (int i = 0; i < n; i++)
            {
                var p = g[i]; var q = g[(i + 1) % n];
                float dp = p.x * a + p.y * b - c, dq = q.x * a + q.y * b - c;
                if (dp >= -1e-6f) r.Add(p);   // u420: kıl payı dıştaki köşe de alınır; atılırsa parça eksilir, yolda delik kalırdı
                if ((dp > 1e-6f && dq < -1e-6f) || (dp < -1e-6f && dq > 1e-6f)) r.Add(Vector3.Lerp(p, q, dp / (dp - dq)));
            }
        }

        // ---------------------------------------------------------------- nehir (u406)

        static byte[] nehir;
        static float nX0, nY0, nAdim = 0.25f, suDerin;
        static int nEn, nBoy;

        /// <summary>Su yüzeyinin zeminden aşağısı (kare; −Z yukarı olduğu için z'ye eklenir). Hedef şehir kapalıysa 0.</summary>
        public static float SuInis => acik ? suDerin : 0f;

        /// <summary>Nehir maskesinin kendisi (HedefHavaIz: kıyı buzu, nehir sisi). Yoksa false.</summary>
        public static bool NehirVerisi(out byte[] m, out float x0, out float y0, out float adim, out int en, out int boy)
        {
            m = nehir; x0 = nX0; y0 = nY0; adim = nAdim; en = nEn; boy = nBoy;
            return acik && nehir != null && en > 1 && boy > 1;
        }

        /// <summary>Nehrin içinde artı, karada eksi (kıyıya uzaklık, kare; ±0,5'te kırpılı).</summary>
        static float NehirIc(float x, float y)
        {
            float a = Mathf.Clamp((x - nX0) / nAdim, 0f, nEn - 1.001f), b = Mathf.Clamp((y - nY0) / nAdim, 0f, nBoy - 1.001f);
            int i = (int)a, j = (int)b;
            a -= i; b -= j;
            int k = j * nEn + i;
            float u = Mathf.Lerp(nehir[k], nehir[k + 1], a), v = Mathf.Lerp(nehir[k + nEn], nehir[k + nEn + 1], a);
            return (Mathf.Lerp(u, v, b) - 128f) / 18f / KareMetre;
        }

        /// <summary>Su yüzeyi: maskede suya değen her 2 karelik hücre bir dörtgen (taşan yanı kıyı duvarının arkasında, toprağın altında).</summary>
        public static void SuKur(Action<float, float, float, float> dortgen)
        {
            if (nehir == null) return;
            const int H = 8;                    // maske adımı 1/4 kare
            for (int j = 0; j + 1 < nBoy; j += H)
                for (int i = 0; i + 1 < nEn; i += H)
                {
                    int i1 = Mathf.Min(i + H, nEn - 1), j1 = Mathf.Min(j + H, nBoy - 1);
                    bool su = false;
                    for (int y = j; y <= j1 && !su; y++)
                        for (int x = i; x <= i1 && !su; x++) su = nehir[y * nEn + x] > 118;
                    if (su) dortgen(nX0 + i * nAdim, nY0 + j * nAdim, nX0 + i1 * nAdim, nY0 + j1 * nAdim);
                }
        }

        /// <summary>
        /// Zemin mesh'inden nehri keser (su artık rıhtım duvarının dibinde): suyun içindeki üçgenler atılır, kıyıdakiler küçük parçalara
        /// bölünüp kıyı çizgisinde kesilir.
        /// </summary>
        public static void NehirKes(ref Vector3[] v, ref Vector2[] uv, ref int[] t)
        {
            if (!acik || nehir == null) return;
            var yv = new List<Vector3>(v);
            var yu = new List<Vector2>(uv);
            var yt = new List<int>(t.Length);
            const float Tam = 0.45f;            // maskenin kırpıldığı uzaklığa yakın: bütünüyle içeride / dışarıda
            for (int q = 0; q < t.Length; q += 3)
            {
                Vector3 a = v[t[q]], b = v[t[q + 1]], c = v[t[q + 2]];
                float da = NehirIc(a.x, a.y), db = NehirIc(b.x, b.y), dc = NehirIc(c.x, c.y);
                float enAz = Mathf.Min(da, Mathf.Min(db, dc)), enCok = Mathf.Max(da, Mathf.Max(db, dc));
                if (enCok <= -Tam) { yt.Add(t[q]); yt.Add(t[q + 1]); yt.Add(t[q + 2]); continue; }
                if (enAz >= Tam) continue;
                Bol(a, b, c, uv[t[q]], uv[t[q + 1]], uv[t[q + 2]], 0);
            }
            v = yv.ToArray(); uv = yu.ToArray(); t = yt.ToArray();

            void Bol(Vector3 a, Vector3 b, Vector3 c, Vector2 ua, Vector2 ub, Vector2 uc, int derin)
            {
                float uzun = Mathf.Max((a - b).sqrMagnitude, Mathf.Max((b - c).sqrMagnitude, (c - a).sqrMagnitude));
                if (uzun > 0.16f * 0.16f && derin < 7)
                {
                    Vector3 ab = (a + b) * 0.5f, bc = (b + c) * 0.5f, ca = (c + a) * 0.5f;
                    Vector2 uab = (ua + ub) * 0.5f, ubc = (ub + uc) * 0.5f, uca = (uc + ua) * 0.5f;
                    Bol(a, ab, ca, ua, uab, uca, derin + 1); Bol(ab, b, bc, uab, ub, ubc, derin + 1);
                    Bol(ca, bc, c, uca, ubc, uc, derin + 1); Bol(ab, bc, ca, uab, ubc, uca, derin + 1);
                    return;
                }
                // Sutherland-Hodgman: karada kalan (d <= 0) parça
                Vector3[] p = { a, b, c }; Vector2[] u = { ua, ub, uc };
                float[] d = { NehirIc(a.x, a.y), NehirIc(b.x, b.y), NehirIc(c.x, c.y) };
                int ilk = yv.Count;
                for (int i = 0; i < 3; i++)
                {
                    int j = (i + 1) % 3;
                    if (d[i] <= 0f) { yv.Add(p[i]); yu.Add(u[i]); }
                    if ((d[i] < 0f && d[j] > 0f) || (d[i] > 0f && d[j] < 0f))
                    {
                        float f = d[i] / (d[i] - d[j]);
                        yv.Add(Vector3.Lerp(p[i], p[j], f)); yu.Add(Vector2.Lerp(u[i], u[j], f));
                    }
                }
                for (int i = ilk + 1; i + 1 < yv.Count; i++) { yt.Add(ilk); yt.Add(i); yt.Add(i + 1); }
            }
        }

        static Vector4[] doneller;                // şehirdeki dönel kavşaklar: x, y, ada yarıçapı, dış yarıçap (kare)

        /// <summary>
        /// Dönel kavşak (u404): adanın üstünden geçecek noktayı şeridin halkasına iter; sağdan akışta araç adanın sağından, saat
        /// yönünün tersine dolanır (u411). teget halkanın yönüne döner. Yalnız görüntü.
        /// </summary>
        public static void DonelIt(ref Vector2 p, ref Vector2 teget)
        {
            if (!acik || doneller == null) return;
            foreach (var d in doneller)
            {
                float dx = p.x - d.x, dy = p.y - d.y;
                float serit = d.z + (d.w - d.z) * 0.45f, r2 = dx * dx + dy * dy;
                if (r2 >= serit * serit) continue;
                float r = Mathf.Sqrt(r2);
                var n = r > 1e-4f ? new Vector2(dx / r, dy / r) : new Vector2(-teget.y, teget.x);
                p = new Vector2(d.x, d.y) + n * serit;
                teget = new Vector2(-n.y, n.x);       // saat yönünün tersi
                return;
            }
        }

        static int Zig(int z) => (z >> 1) ^ -(z & 1);

        static void MeshAtla(ref int p)
        {
            int n = I32(ref p);
            p += n * 18;
            for (int m = 0; m < AltSayi; m++) { int k = I32(ref p); p += k * 4; }
        }

        /// <summary>
        /// Çözülmüş mesh: diziler büyüyerek yeniden kullanılır (<see cref="Kirala"/> / <see cref="Birak"/>), n ve ucgenSay geçerli boydur.
        /// </summary>
        internal sealed class MeshVeri
        {
            public int n;
            public Vector3[] v = new Vector3[0], nr = new Vector3[0];
            public Color32[] c = new Color32[0];
            public Vector2[] u0 = new Vector2[0], u1 = new Vector2[0];
            public Vector4[] u2 = new Vector4[0], u3 = new Vector4[0];      // araç ölçüleri (AracKiri.Isaretle)
            public bool arac;
            public readonly int[][] ucgen = new int[AltSayi][];
            public readonly int[] ucgenSay = new int[AltSayi];

            public static void Buyut<T>(ref T[] d, int n, bool koru = false)
            {
                if (d != null && d.Length >= n) return;
                var y = new T[Mathf.Max(n, d == null ? 0 : d.Length * 3 / 2)];
                if (koru && d != null) Array.Copy(d, y, d.Length);
                d = y;
            }

            public void Temizle() { n = 0; arac = false; Array.Clear(ucgenSay, 0, AltSayi); }
        }

        static readonly ConcurrentBag<MeshVeri> tamponlar = new ConcurrentBag<MeshVeri>();
        static MeshVeri Kirala() { if (!tamponlar.TryTake(out var m)) m = new MeshVeri(); m.Temizle(); return m; }
        static void Birak(MeshVeri m) { if (m != null) tamponlar.Add(m); }

        static int Int(byte[] d, int p) => d[p] | d[p + 1] << 8 | d[p + 2] << 16 | d[p + 3] << 24;

        /// <summary>
        /// Mesh'i çözüp m'nin sonuna ekler (iş parçacığından çağrılabilir). Şablonda (cevreMi false) köşeler olduğu gibi (metre, yukarı +Y,
        /// ön +Z). Çevrede dünya düzenine çevrilir: (x, yükseklik, z) metre → (x, z, −yükseklik) / 14 kare, araziye oturur; mesh (mx, my)
        /// noktasına göredir. Yaprak grubu yapıya katılır (malzeme değerleri aynı, tür köşede).
        /// </summary>
        static void Coz(byte[] veri, int p, MeshVeri m, bool cevreMi = false, float ox = 0f, float oy = 0f, float mx = 0f, float my = 0f)
        {
            int n = Int(veri, p), bas = m.n;
            p += 4;
            bool koru = bas > 0;
            MeshVeri.Buyut(ref m.v, bas + n, koru); MeshVeri.Buyut(ref m.nr, bas + n, koru); MeshVeri.Buyut(ref m.c, bas + n, koru);
            MeshVeri.Buyut(ref m.u0, bas + n, koru); MeshVeri.Buyut(ref m.u1, bas + n, koru);
            Vector3[] v = m.v, nr = m.nr; var c = m.c; Vector2[] u0 = m.u0, u1 = m.u1;
            // u404: diziler fark ve bayt düzlemi (int16: önce bütün alt baytlar, sonra üst baytlar)
            int px = p, py = p + n * 2, pz = p + n * 4, nx = p + n * 6, ny = nx + n, nz = ny + n, cr = nz + n, cg = cr + n, cb = cg + n;
            int uu = cb + n, uv = uu + n * 2, tur = uv + n * 2, toh = tur + n;
            short sx = 0, sy = 0, sz = 0, su = 0, sv = 0;
            byte bn = 0, bm = 0, bo = 0, kr = 0, kg = 0, kb = 0, bt = 0, bh = 0;
            for (int i = 0, h = bas; i < n; i++, h++)
            {
                unchecked
                {
                    sx += (short)Zig(veri[px + i] | veri[px + n + i] << 8);
                    sy += (short)Zig(veri[py + i] | veri[py + n + i] << 8);
                    sz += (short)Zig(veri[pz + i] | veri[pz + n + i] << 8);
                    su += (short)Zig(veri[uu + i] | veri[uu + n + i] << 8);
                    sv += (short)Zig(veri[uv + i] | veri[uv + n + i] << 8);
                    bn += veri[nx + i]; bm += veri[ny + i]; bo += veri[nz + i];
                    kr += veri[cr + i]; kg += veri[cg + i]; kb += veri[cb + i];
                    bt += veri[tur + i]; bh += veri[toh + i];
                }
                float x = sx * Cozunurluk, y = sy * Cozunurluk, z = sz * Cozunurluk;
                float a = (sbyte)bn / 127f, b = (sbyte)bm / 127f, d = (sbyte)bo / 127f;
                if (cevreMi)
                {
                    float wx = ox + x / KareMetre, wy = oy + z / KareMetre;
                    // nehir yatağına çökmez (köprü, rıhtım)
                    v[h] = new Vector3(wx - mx, wy - my, Mathf.Min(0f, Arazi.Z(wx, wy)) - y / KareMetre);
                    nr[h] = new Vector3(a, d, -b);
                }
                else { v[h] = new Vector3(x, y, z); nr[h] = new Vector3(a, b, d); }
                c[h] = new Color32(kr, kg, kb, 255);
                u0[h] = new Vector2(su * 0.01f, sv * 0.01f);
                u1[h] = new Vector2(bt, bh);
            }
            m.n = bas + n;
            p = toh + n;
            for (int g = 0; g < AltSayi; g++)
            {
                int k = Int(veri, p);
                p += 4;
                if (k == 0) continue;
                int hedef = Grup(g), o = m.ucgenSay[hedef];
                MeshVeri.Buyut(ref m.ucgen[hedef], o + k, o > 0);
                var t = m.ucgen[hedef];
                int son = 0;
                for (int i = 0; i < k; i++)
                {
                    uint q = veri[p + i] | (uint)veri[p + k + i] << 8 | (uint)veri[p + 2 * k + i] << 16 | (uint)veri[p + 3 * k + i] << 24;
                    son += (int)(q >> 1) ^ -(int)(q & 1);
                    t[o + i] = bas + son;
                }
                m.ucgenSay[hedef] = o + k;
                p += k * 4;
            }
        }

        /// <summary>Uzakta çizilmeyen ince üçgenlerin sınırı (metre): en kısa yüksekliği bundan küçük olanlar.</summary>
        public const float InceMetre = 0.25f;
        /// <summary>Pikselin karşılığı bu kadar metreyi geçince ince üçgenler çizilmez (yarım pikselden ince kalırlar).</summary>
        public const float IncePiksel = 0.5f;

        /// <summary>Üçgen (köşeler kare biriminde) InceMetre'den ince mi.</summary>
        public static bool InceMi(Vector3 a, Vector3 b, Vector3 c)
        {
            Vector3 u = b - a, w = c - a, z = c - b;
            float en = Mathf.Max(u.sqrMagnitude, Mathf.Max(w.sqrMagnitude, z.sqrMagnitude));
            const float S = InceMetre / KareMetre;
            return Vector3.Cross(u, w).sqrMagnitude < S * S * en;      // iki alan = taban × yükseklik
        }

        /// <summary>
        /// Çevrenin yapı grubundaki ince üçgenleri (çit çıtası, bordür yanı, direk) 5. gruba ayırır; açık renkli yatay çizgiler (yol
        /// boyası) yapıda kalır: uzaktan yolların çizgisi kaybolmasın. Grup mesh'te en sonda durur, uzakta malzemesi verilmeyince çizilmez.
        /// </summary>
        static void InceleriAyir(MeshVeri m)
        {
            var t = m.ucgen[0];
            int n = m.ucgenSay[0], kalin = 0, ince = 0;
            MeshVeri.Buyut(ref m.ucgen[5], n);
            var d = m.ucgen[5];
            for (int i = 0; i < n; i += 3)
            {
                int a = t[i], b = t[i + 1], c = t[i + 2];
                var r = m.c[a];
                bool cizgi = m.nr[a].z < -0.9f && r.r > 150 && r.g > 150 && r.b > 150;
                if (!cizgi && InceMi(m.v[a], m.v[b], m.v[c])) { d[ince++] = a; d[ince++] = b; d[ince++] = c; }
                else { t[kalin++] = a; t[kalin++] = b; t[kalin++] = c; }
            }
            m.ucgenSay[0] = kalin; m.ucgenSay[5] = ince;
        }

        static readonly int[] GrupSirasi = { 0, 1, 2, 3, 4, 6, 5 };      // ayrılmış ince üçgenler (5) en sonda

        /// <summary>Verideki malzeme grubunun çizimdeki grubu: yaprak (5) yapıyla (0) birlikte.</summary>
        static int Grup(int g) => g == 5 ? 0 : g;

        /// <summary>Çözülmüş veriyi mesh'e yazar (ana iş parçacığı). altlar: dolu malzeme gruplarının numaraları.</summary>
        static Mesh Yaz(MeshVeri d, string ad, Mesh m, List<int> altlar)
        {
            if (m == null) m = new Mesh();
            m.name = ad;
            if (d.n > 65000) m.indexFormat = IndexFormat.UInt32;
            m.SetVertices(d.v, 0, d.n);
            m.SetNormals(d.nr, 0, d.n);
            m.SetColors(d.c, 0, d.n);
            m.SetUVs(0, d.u0, 0, d.n);
            m.SetUVs(1, d.u1, 0, d.n);
            if (d.arac) { m.SetUVs(2, d.u2, 0, d.n); m.SetUVs(3, d.u3, 0, d.n); }
            int say = 0;
            foreach (int g in GrupSirasi) if (d.ucgenSay[g] > 0) { say++; altlar?.Add(g); }
            m.subMeshCount = say;
            int sira = 0;
            foreach (int g in GrupSirasi) if (d.ucgenSay[g] > 0) m.SetTriangles(d.ucgen[g], 0, d.ucgenSay[g], sira++, false);
            m.RecalculateBounds();
            return m;
        }

        static List<int> Altlar(byte[] veri, int p)
        {
            var l = new List<int>();
            int n = Int(veri, p);
            p += 4 + n * 18;
            int dolu = 0;
            for (int g = 0; g < AltSayi; g++) { int k = Int(veri, p); if (k > 0) dolu |= 1 << Grup(g); p += 4 + k * 4; }
            for (int g = 0; g < AltSayi; g++) if ((dolu & 1 << g) != 0) l.Add(g);
            return l;
        }

        // ---------------------------------------------------------------- malzemeler

        // Adlar gece ışıkları (Cam / Cam2 / Cam3 pencere, Vitrin dükkân, Isik lamba) ve kilitli semt tonu ("_Kose_") için.
        // "Isik_Sokak": sokak lambası, gerçek ışık kaynağı nesnenin yerinde (GeceIsiklari); çevre parçasındaki fenerler yalnız ışır.
        static readonly string[] MalzemeAd =
        {
            "Pastel_HedefYapi_Kose_ffffff", "Pastel_Cam_Kose_Hedef", "Pastel_Cam2_Kose_Hedef", "Pastel_Cam3_Kose_Hedef",
            "Pastel_Vitrin_Kose_Hedef", "Pastel_HedefYaprak_Kose_ffffff", "Pastel_Isik_Sokak_Kose_Hedef"
        };

        static Material Yap(string ad)
        {
            var m = new Material(golgelendirici) { name = ad, enableInstancing = true };
            m.SetColor("_EmissionColor", Color.black);
            return m;
        }

        static void MalzemeleriKur()
        {
            if (malzemeler != null && malzemeler[0] != null && cevreMalzemeler != null && cevreMalzemeler[0] != null) return;
            malzemeler = new Material[AltSayi];
            cevreMalzemeler = new Material[AltSayi];
            for (int i = 0; i < AltSayi; i++)
            {
                malzemeler[i] = Yap(MalzemeAd[i]);
                cevreMalzemeler[i] = Yap(i == 6 ? "Pastel_Isik_Kose_Hedef" : MalzemeAd[i]);
            }
        }

        static Material[] Malzemeler(List<int> altlar, bool cevreMi)
        {
            MalzemeleriKur();
            var hepsi = cevreMi ? cevreMalzemeler : malzemeler;
            var r = new Material[altlar.Count];
            for (int i = 0; i < r.Length; i++) r[i] = hepsi[altlar[i]];
            return r;
        }

        /// <summary>Bu şehrin şablon malzemesi mi (yalnız yüzey türü ve renk köşede; hepsi aynı değerlerde, kilitli semt ve gece hâli dışında).</summary>
        public static bool MalzemeMi(Material m) =>
            m != null && golgelendirici != null && m.shader == golgelendirici && m.GetFloat("_KoseRenk") > 0.5f && m.name.Contains("_Kose_");

        /// <summary>Şablonların yapı malzemesi (birleşik modellerin düz hâli bununla çizilir).</summary>
        public static Material YapiMalzemesi { get { MalzemeleriKur(); return malzemeler[0]; } }

        /// <summary>Yol ağının tek parça yüzeylerine (OrganikSehir3D) hedef boyama: asfalt, kaldırım, küp taş, park, su. Başka adda null.</summary>
        public static Material Zemin(string ad)
        {
            if (!acik) return null;
            if (zeminler.TryGetValue(ad, out var m) && m != null) return m;
            string renk;
            int tur;
            switch (ad)
            {
                case "OrganikAsfalt": renk = "#5D5A63"; tur = 17; break;
                case "OrganikKaldirim": renk = "#B0A69A"; tur = 18; break;
                case "OrganikArnavut": renk = "#8F8576"; tur = 8; break;
                case "KirZemin":        // kır ve şehir zemini (City3D.KirZeminiKur, OrganikZemin)
                case "OrganikPark": renk = "#7F8C5C"; tur = 7; break;
                case "OrganikSuCanli": renk = "#5F8086"; tur = 10; break;
                case "OrganikYolKenari": renk = "#8C935A"; tur = 7; break;
                case "OrganikCakil": renk = "#B3A384"; tur = 19; break;
                case "OrganikKum": renk = "#B5AA8A"; tur = 19; break;
                case "OrganikBalast": renk = "#8F857A"; tur = 19; break;
                case "OrganikPeron": renk = "#B0A69A"; tur = 18; break;
                case "OrganikCizgi": renk = "#E6DFD0"; tur = 0; break;
                case "OrganikSariCizgi": renk = "#B8984F"; tur = 0; break;
                case "OrganikKopru": renk = "#BCB09C"; tur = 0; break;
                case "OrganikGar": renk = "#9F6552"; tur = 0; break;
                case "OrganikGarCati": renk = "#69707D"; tur = 0; break;
                case "OrganikBahceDuvari": renk = "#B9B2A6"; tur = 0; break;
                case "OrganikTravers": renk = "#6D5546"; tur = 0; break;
                case "OrganikRay": renk = "#47454F"; tur = 0; break;
                default: return null;
            }
            m = Yap(ad);
            ColorUtility.TryParseHtmlString(renk, out var c);
            m.SetColor("_BaseColor", c);
            m.SetFloat("_KoseRenk", 0f);
            m.SetFloat("_Tur", tur);
            zeminler[ad] = m;
            return m;
        }

        // ---------------------------------------------------------------- şablonlar

        public static Sablon SablonBilgisi(int i) => sablonlar != null && i >= 0 && i < sablonlar.Length ? sablonlar[i] : null;

        /// <summary>Şablon nesnesi: kapalı bir kökte durur; uzak model ve gölge hemen, yakın modeller ilk kopyada (<see cref="Doldur"/>).</summary>
        public static GameObject Al(int i)
        {
            var s = SablonBilgisi(i);
            if (s == null) return null;
            if (s.go != null) return s.go;
            if (kok == null)
            {
                var g = new GameObject("Hedef şehir şablonları");
                g.SetActive(false);
                UnityEngine.Object.DontDestroyOnLoad(g);
                kok = g.transform;
            }
            var go = new GameObject("Hedef" + AtolyeAyari.Isaret + s.ad);
            go.transform.SetParent(kok, false);
            var altlar = new List<int>();
            var olcum = System.Diagnostics.Stopwatch.StartNew();
            if (!hazirlik.TryGetValue(i, out var hz)) hz = Hazirlik(s);
            else hazirlik.Remove(i);
            var cozum = hz.uzak;
            var uzak = Yaz(cozum, s.ad + "_UzakBina", null, altlar);
            var sinir = uzak.bounds;
            sinir.Encapsulate(new Vector3(0f, 0f, 0f));
            sinir.Encapsulate(new Vector3(0f, s.boy, 0f));

            s.yakin = new Mesh { name = s.ad + "_Tek", bounds = sinir };
            s.orta = new Mesh { name = s.ad + "_Hafif", bounds = sinir };
            s.dolu = false;

            // City3D.TekSurum: parçalı LOD0 (boş) atılır, LOD0Tek onun yerine geçer
            var bos = new GameObject("LOD0");
            bos.transform.SetParent(go.transform, false);
            s.uzak = uzak;
            s.yakinMat = Malzemeler(Altlar(yakinVeri, s.lod[0]), false);
            s.ortaMat = Malzemeler(Altlar(veri, s.lod[1]), false);
            s.uzakMat = Malzemeler(altlar, false);
            var r0 = Parca(go.transform, "LOD0Tek", s.yakin, s.yakinMat);
            r0.gameObject.SetActive(false);
            var r1 = Parca(go.transform, "LOD1", s.orta, s.ortaMat);
            var r2 = Parca(go.transform, "LOD2", uzak, s.uzakMat);

            // çatısı uzak modelinkinden farklı olan yapı: gölgeyi düzeltilmiş kopya düşürür. Araç ve ağaçta gerekmez; tek alt mesh'li
            // modelin de ayrı kopyası gerekmez
            Mesh gm = null;
            if (hz.golge != null)
            {
                gm = new Mesh { name = s.ad + "_UzakBina_Golge" };
                if (hz.golge.v.Count > 65000) gm.indexFormat = IndexFormat.UInt32;
                gm.SetVertices(hz.golge.v);
                gm.SetNormals(hz.golge.nr);
                gm.SetTriangles(hz.golge.t, 0, false);
                gm.RecalculateBounds();
            }
            else if (uzak.subMeshCount == 1) gm = uzak;
            else
            {
                gm = new Mesh { name = uzak.name + "_Golge" };
                gm.SetVertices(cozum.v, 0, cozum.n);
                gm.SetNormals(cozum.nr, 0, cozum.n);
                int ucSay = 0;
                for (int k = 0; k < AltSayi; k++)
                {
                    int n = cozum.ucgenSay[k];
                    MeshVeri.Buyut(ref golgeUcgen, ucSay + n, true);
                    if (n > 0) Array.Copy(cozum.ucgen[k], 0, golgeUcgen, ucSay, n);
                    ucSay += n;
                }
                gm.SetTriangles(golgeUcgen, 0, ucSay, 0, false);
                gm.RecalculateBounds();
            }
            Birak(cozum);
            var rg = Parca(go.transform, "Golge", gm, Malzemeler(new List<int> { 0 }, false));

            // u404: araç, lamba, sokak eşyası en uzak görünümde birkaç piksel; çizilmezse karedeki çağrı sayısı düşer (ağaçlar kalır)
            bool kucuk = Mathf.Max(sinir.size.x, Mathf.Max(sinir.size.y, sinir.size.z)) < 0.65f && !s.ad.StartsWith("agac");
            var lg = go.AddComponent<LODGroup>();
            lg.SetLODs(new[]
            {
                new LOD(0.12f, new Renderer[] { rg }),
                new LOD(AtolyeUretici.UzakBinaGecis, new Renderer[] { r1, rg }),
                new LOD(kucuk ? 0.011f : 0.0005f, new Renderer[] { r2 })
            });
            lg.localReferencePoint = sinir.center;
            lg.size = Mathf.Max(0.5f, Mathf.Max(sinir.size.x, Mathf.Max(sinir.size.y, sinir.size.z)));
            s.go = go;
            sahip[go] = s;
            SureSablon += olcum.Elapsed.TotalMilliseconds;
            return go;
        }

        static int[] golgeUcgen = new int[0];

        /// <summary>Yükleme süreleri (ms; YuklemePerdesi rapora yazar): dosya bekleme, şablon hazırlığı (çekirdekler), şablon kurma, yakın model çözme, yakın mesh yükleme.</summary>
        public static double SureDosya, SureHazirlik, SureSablon, SureCozum, SureMesh;

        class GolgeVeri { public readonly List<Vector3> v = new List<Vector3>(), nr = new List<Vector3>(); public readonly List<int> t = new List<int>(); }
        class SablonHazir { public MeshVeri uzak; public GolgeVeri golge; }
        static readonly Dictionary<int, SablonHazir> hazirlik = new Dictionary<int, SablonHazir>();

        // Şablonun iş parçacığında yapılabilen hesabı: uzak modelin ve orta modelin çözümü, gölge modeli
        static SablonHazir Hazirlik(Sablon s)
        {
            var h = new SablonHazir { uzak = Kirala() };
            Coz(veri, s.lod[2], h.uzak);
            if (!Arac(s.ad) && !s.ad.StartsWith("agac", StringComparison.Ordinal)) h.golge = GolgeModeli(s, h.uzak);
            return h;
        }

        /// <summary>Henüz kurulmamış şablonların hesabını bütün çekirdeklerde yapar; <see cref="Al"/> yalnız mesh ve nesne kurar.</summary>
        public static void TopluHazirla(IEnumerable<int> numaralar)
        {
            if (sablonlar == null || veri == null) return;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            var liste = new List<int>();
            var gorulen = new HashSet<int>();
            foreach (int i in numaralar)
            {
                var s = SablonBilgisi(i);
                if (s != null && s.go == null && !hazirlik.ContainsKey(i) && gorulen.Add(i)) liste.Add(i);
            }
            var d = new SablonHazir[liste.Count];
            Parallel.For(0, liste.Count, k => d[k] = Hazirlik(sablonlar[liste[k]]));
            for (int k = 0; k < d.Length; k++) hazirlik[liste[k]] = d[k];
            SureHazirlik += sw.Elapsed.TotalMilliseconds;
        }

        // Gölge modelinde: bundan alçaktaki yüzeyler (zemin, kaldırım) uzak modelden kalır (m); normali bundan dik olan yüzey çatı sayılır;
        // uzak modelin bundan alçak yan yüzleri (saçak kutusu, sundurma yanı) atılır (m)
        const float GolgeCatiAlt = 1f, GolgeCatiEgim = 0.35f, GolgeKutuBoy = 0.7f;

        /// <summary>
        /// Yakın ve orta modelin gölgesini düşüren model: uzak modelin duvarları + orta modelin çatıları. Uzak modelde düz çatı parapetin
        /// üstünde (gerçeğinden ~0,9 m yukarıda), sundurma da eğimsiz bir kutu: gölgeyi o düşürünce gerçek çatı bütünüyle gölgede kalıyor,
        /// sapmanın yüksekliğe denk geldiği uzaklıkta zebra ve testere dişi çıkıyordu. m: çözülmüş uzak model; sonuna orta model eklenir.
        /// Orta modelde çatı yoksa null.
        /// </summary>
        static GolgeVeri GolgeModeli(Sablon s, MeshVeri m)
        {
            int n0 = m.n;
            var say0 = new int[AltSayi];
            Array.Copy(m.ucgenSay, say0, AltSayi);
            Coz(veri, s.lod[1], m);
            int cati = 0, n = 0;
            var yeni = new int[m.n];        // eski köşe → yeni köşe + 1
            var sonuc = new GolgeVeri();
            for (int g = 0; g < AltSayi; g++)
            {
                var t = m.ucgen[g];
                for (int i = 0; i < m.ucgenSay[g]; i += 3)
                {
                    float y0 = m.v[t[i]].y, y1 = m.v[t[i + 1]].y, y2 = m.v[t[i + 2]].y;
                    float alt = Mathf.Min(y0, Mathf.Min(y1, y2)), ust = Mathf.Max(y0, Mathf.Max(y1, y2));
                    // üçgenin kendi eğimi: köşe normali yumuşatılmış pahta duvarı da çatı gösterebilir
                    Vector3 yuz = Vector3.Cross(m.v[t[i + 1]] - m.v[t[i]], m.v[t[i + 2]] - m.v[t[i]]);
                    bool catiMi = ust > GolgeCatiAlt && yuz.y > GolgeCatiEgim * yuz.magnitude, orta = i >= say0[g];
                    if (orta != catiMi || (!orta && alt > GolgeCatiAlt && ust - alt < GolgeKutuBoy)) continue;
                    if (orta) cati++;
                    for (int k = 0; k < 3; k++)
                    {
                        int e = t[i + k];
                        if (yeni[e] == 0) { sonuc.v.Add(m.v[e]); sonuc.nr.Add(m.nr[e]); yeni[e] = ++n; }
                        sonuc.t.Add(yeni[e] - 1);
                    }
                }
            }
            m.n = n0;                       // eklenen orta model bırakılır: çağıran uzak modeli görür
            Array.Copy(say0, m.ucgenSay, AltSayi);
            return cati == 0 ? null : sonuc;
        }

        static MeshRenderer Parca(Transform ust, string ad, Mesh mesh, Material[] ms)
        {
            var go = new GameObject(ad);
            go.transform.SetParent(ust, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterials = ms;
            return mr;
        }

        /// <summary>Şablonun yakın modellerini yazar (AtolyeUretici.MeshleriDoldur çağırır). Bu şehrin şablonu değilse false.</summary>
        public static bool Doldur(GameObject sablon)
        {
            if (sablon == null || !sahip.TryGetValue(sablon, out var s)) return false;
            if (s.dolu || veri == null) return true;
            s.dolu = true;
            var d = Kirala();
            Coz(yakinVeri, s.lod[0], d);
            Yaz(d, s.yakin.name, s.yakin, null);
            d.Temizle();
            Coz(veri, s.lod[1], d);
            Yaz(d, s.orta.name, s.orta, null);
            Birak(d);
            return true;
        }

        /// <summary>
        /// Birçok şablonun yakın modellerini birlikte yazar: çözüm (araçta kir ölçüleri de: AracKiri) iş parçacıklarında, 32'lik demetlerle;
        /// burada yalnız mesh'e yükleme.
        /// </summary>
        public static void TopluDoldur(IEnumerable<int> numaralar)
        {
            if (sablonlar == null || veri == null) return;
            var hepsi = new List<int>(numaralar);
            TopluHazirla(hepsi);
            var sw = new System.Diagnostics.Stopwatch();
            var liste = new List<int>();
            var gorulen = new HashSet<int>();
            foreach (int i in hepsi)
            {
                var s = SablonBilgisi(i);
                if (s != null && gorulen.Add(i) && Al(i) != null && !s.dolu) liste.Add(i);
            }
            const int Demet = 32;
            var d = new MeshVeri[Demet * 3];
            for (int bas = 0; bas < liste.Count; bas += Demet)
            {
                int say = Mathf.Min(Demet, liste.Count - bas), b0 = bas;
                sw.Restart();
                Parallel.For(0, say, k =>
                {
                    var s = sablonlar[liste[b0 + k]];
                    var y = d[k * 3] = Kirala(); Coz(yakinVeri, s.lod[0], y);
                    var o = d[k * 3 + 1] = Kirala(); Coz(veri, s.lod[1], o);
                    d[k * 3 + 2] = null;
                    if (!Arac(s.ad) || y.n == 0) return;
                    var u = d[k * 3 + 2] = Kirala(); Coz(veri, s.lod[2], u);
                    AracKiri.Isaretle(y, o, u, Mathf.Max(s.en, s.derin));
                });
                SureCozum += sw.Elapsed.TotalMilliseconds;
                sw.Restart();
                for (int k = 0; k < say; k++)
                {
                    int no = liste[bas + k];
                    var s = sablonlar[no];
                    s.dolu = true;
                    Yaz(d[k * 3], s.yakin.name, s.yakin, null);
                    Yaz(d[k * 3 + 1], s.orta.name, s.orta, null);
                    var u = d[k * 3 + 2];
                    if (u != null)
                    {
                        s.uzak.SetUVs(2, u.u2, 0, u.n);
                        s.uzak.SetUVs(3, u.u3, 0, u.n);
                        AracKiri.Olculdu(no);
                    }
                    for (int q = 0; q < 3; q++) { Birak(d[k * 3 + q]); d[k * 3 + q] = null; }
                }
                SureMesh += sw.Elapsed.TotalMilliseconds;
            }
        }

        /// <summary>Yükleme bitti: çözüm tamponları bırakılır (bellek).</summary>
        public static void TamponlariBirak() { while (tamponlar.TryTake(out _)) { } golgeUcgen = new int[0]; hazirlik.Clear(); }

        /// <summary>Bu nesne hedef şehrin şablonu mu (kökü zemin seviyesinde, duvarların altı yokuş için uzar).</summary>
        public static bool SablonMu(GameObject go) => go != null && sahip.ContainsKey(go);

        static bool Arac(string ad) => ad.StartsWith("araba") || ad.StartsWith("ticari") || ad.StartsWith("kamyon") || ad.StartsWith("otobus") || ad.StartsWith("motor");
        public static bool AracMi(GameObject go) => go != null && sahip.TryGetValue(go, out var s) && Arac(s.ad);

        /// <summary>Adı verilen gruptaki şablonların numaraları ("araba", "ticari", "kamyon", "otobus"). Kapalıysa boş.</summary>
        public static List<int> Grup(string grup)
        {
            var l = new List<int>();
            if (!acik || sablonlar == null) return l;
            for (int i = 0; i < sablonlar.Length; i++) if (sablonlar[i].ad.StartsWith(grup + "_")) l.Add(i);
            return l;
        }

        /// <summary>
        /// Trafik aracı (Traffic): şablonun üç ayrıntı düzeyi, tek LODGroup. ust'un yerel +X'i ileri, −Z yukarı; model metre → kare.
        /// </summary>
        public static bool TrafikAraci(int sablon, Transform ust)
        {
            var go = Al(sablon);
            if (go == null) return false;
            Doldur(go);
            var s = sablonlar[sablon];
            var k = new GameObject(s.ad).transform;
            k.SetParent(ust, false);
            k.localScale = Vector3.one / KareMetre;
            k.localRotation = Quaternion.Euler(0f, 0f, 180f) * Quaternion.Euler(-90f, 0f, 0f);     // veride ön −X (yazarken x ve z ters)
            var r0 = Parca(k, "LOD0", s.yakin, s.yakinMat);
            var r1 = Parca(k, "LOD1", s.orta, s.ortaMat);
            var r2 = Parca(k, "LOD2", s.uzak, s.uzakMat);
            r0.shadowCastingMode = r1.shadowCastingMode = ShadowCastingMode.On;
            r2.shadowCastingMode = ShadowCastingMode.Off;
            var lg = k.gameObject.AddComponent<LODGroup>();
            lg.SetLODs(new[] { new LOD(0.07f, new Renderer[] { r0 }), new LOD(0.018f, new Renderer[] { r1 }), new LOD(0.003f, new Renderer[] { r2 }) });
            lg.RecalculateBounds();
            return true;
        }

        // ---------------------------------------------------------------- sabit çevre

        const float CevreBoyu = 16f;      // kare: verideki 8 × 8'lik parçaların dördü tek mesh (çağrı sayısı dörtte bire iner)

        /// <summary>
        /// Sabit çevreyi (bahçe, bordür, yol çizgisi, rıhtım, köprü, park, meydan) verilen kökün altına kurar. Çözüm iş parçacıklarında,
        /// demetlerle. Kurulunca açılmış dosya bırakılır (66 MB); şehir yeniden kurulursa yeniden açılır.
        /// </summary>
        public static void CevreKur(Transform ust)
        {
            if (!acik || cevre == null) return;
            if (cevreVeri == null) cevreVeri = Acilan(CevreKaynak);
            if (cevreVeri == null) return;
            var g = new GameObject("Hedef şehir çevresi").transform;
            g.SetParent(ust, false);
            var dizin = new Dictionary<Vector2Int, int>();
            var gruplar = new List<List<CevreParca>>();
            var yerler_ = new List<Vector2>();
            foreach (var c in cevre)
            {
                var k = new Vector2Int(Mathf.FloorToInt(c.x / CevreBoyu), Mathf.FloorToInt(c.y / CevreBoyu));
                if (!dizin.TryGetValue(k, out int no))
                {
                    dizin[k] = no = gruplar.Count;
                    gruplar.Add(new List<CevreParca>(4));
                    yerler_.Add(new Vector2((k.x + 0.5f) * CevreBoyu, (k.y + 0.5f) * CevreBoyu));
                }
                gruplar[no].Add(c);
            }
            var uzakta = g.gameObject.AddComponent<HedefCevre>();
            var altlar = new List<int>();
            const int Demet = 24;
            var d = new MeshVeri[Demet];
            for (int bas = 0; bas < gruplar.Count; bas += Demet)
            {
                int say = Mathf.Min(Demet, gruplar.Count - bas), b0 = bas;
                Parallel.For(0, say, k =>
                {
                    var m = d[k] = Kirala();
                    var yer = yerler_[b0 + k];
                    foreach (var c in gruplar[b0 + k]) Coz(cevreVeri, c.bas, m, true, c.x, c.y, yer.x, yer.y);
                    InceleriAyir(m);
                });
                for (int k = 0; k < say; k++)
                {
                    altlar.Clear();
                    var yer = yerler_[bas + k];
                    var m = Yaz(d[k], "HedefCevre", null, altlar);
                    Birak(d[k]); d[k] = null;
                    var r = Parca(g, $"Çevre {yer.x:0},{yer.y:0}", m, Malzemeler(altlar, true));
                    r.transform.localPosition = new Vector3(yer.x, yer.y, 0f);
                    r.shadowCastingMode = ShadowCastingMode.On;
                    r.receiveShadows = true;
                    if (altlar.Count > 1 && altlar[altlar.Count - 1] == 5) uzakta.Ekle(r);
                    m.UploadMeshData(true);     // işlemcideki kopya bırakılır (kar kabuğu da eklenmez: kar gölgelendiricide)
                }
            }
            cevreVeri = null;
        }
    }

    /// <summary>
    /// Hedef şehrin sabit çevresi uzaktayken ince üçgenlerini bırakır (HedefSehir.InceleriAyir): 2,1 milyon üçgenin ~740 bini, alanın
    /// ~%2'si. Çizim listesinin sonundaki malzeme çıkarılınca o alt mesh çizilmez; ayrı mesh ve bellek yok.
    /// </summary>
    public class HedefCevre : MonoBehaviour
    {
        class Parca { public MeshRenderer r; public Material[] tam, uzak; public Bounds sinir; public bool ince; }
        readonly List<Parca> parcalar = new List<Parca>();

        public void Ekle(MeshRenderer r)
        {
            var tam = r.sharedMaterials;
            var uzak = new Material[tam.Length - 1];
            Array.Copy(tam, uzak, uzak.Length);
            parcalar.Add(new Parca { r = r, tam = tam, uzak = uzak, sinir = r.bounds });
        }

        /// <summary>Kameranın o uzaklıktaki pikselinin karşılığı (metre; çözünürlük ölçeğiyle çizilen piksel).</summary>
        public static float PikselMetre(Camera cam, float uzaklik) =>
            (cam.orthographic ? cam.orthographicSize * 2f : uzaklik * 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad)) * 14f / Mathf.Max(1f, cam.pixelHeight * GrafikKalitesi.GecerliOlcek * 0.01f);

        void LateUpdate()
        {
            var cam = Camera.main;
            if (cam == null) return;
            var kam = cam.transform.position;
            float birim = PikselMetre(cam, 1f);
            foreach (var p in parcalar)
            {
                float pm = cam.orthographic ? birim : birim * Mathf.Sqrt(p.sinir.SqrDistance(kam));
                bool ince = pm > (p.ince ? HedefSehir.IncePiksel * 0.92f : HedefSehir.IncePiksel);
                if (ince == p.ince || p.r == null) continue;
                p.ince = ince;
                p.r.sharedMaterials = ince ? p.uzak : p.tam;
            }
        }
    }
}
