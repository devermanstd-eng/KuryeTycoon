using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// u144: atölye binalarının hesaplanmış ham mesh verisinin (<see cref="AtolyeKurucu.HamBina"/>) disk önbelleği.
    /// Şehir kurulurken her bina şablonu tasarımından baştan hesaplanıyordu (bütün şehir ~70 sn, arka planda); hesap bir kez
    /// yapılınca sonuç bu bilgisayara yazılır (Application.persistentDataPath/atolye_onbellek, şablon başına bir dosya, sıkıştırılmış)
    /// ve sonraki açılışlarda okunur. Anahtar: tasarımın JSON metni + parça kütüphanesi + <see cref="UreticiSurum"/> + renk
    /// birleştirme ayarı; biri değişince dosya adı değişir, eski dosyalar açılışta silinir.
    /// <b>Bina üretim kodu (AtolyeKurucu: yerleşim, mesh, renk birleştirme, tamponlar) değişirse UreticiSurum'u bir artır</b>;
    /// yoksa oyuncular eski modelleri görür. Elle silmek: Kurye Tycoon > Atölye önbelleğini sil.
    /// Okuma ve yazma arka plan iş parçacığında çalışır (Unity API'si kullanmaz; klasör ve imza ana iş parçacığında hazırlanır).
    /// Kapatmak: Acik = false.
    /// </summary>
    public static class AtolyeOnbellek
    {
        public static bool Acik = true;
        /// <summary>Bina üretim kodunun sürümü: AtolyeKurucu'nun ürettiği mesh değişince artır (önbellek geçersiz olur).</summary>
        public const int UreticiSurum = 3;   // u361: alan korkuluğu eşi, oluk iç köşesi, kiosk asılı tabelası (u358: zemin kat yüksekliği (C1a), oluk, plan.zeminKat önbellekte)
        const int Surum = 2;          // dosya biçimi (u146: 2 = köşe ve indeks baytları karıştırılmış, indeksler fark olarak)
        const uint Imza = 0x4B54414F; // "OATK"

        static string klasor;
        static string ortakImza;      // kütüphane + kod sürümü + ayarlar
        static int okunan, yazilan, kacan;
        static long okunanBayt, yazilanBayt;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { klasor = null; ortakImza = null; imzaEki = null; okunan = yazilan = kacan = 0; okunanBayt = yazilanBayt = 0; }

        /// <summary>Ana iş parçacığında bir kez: klasör ve ortak imza. Önbellek kullanılamıyorsa false.</summary>
        public static bool Hazirla()
        {
            if (!Acik) return false;
            if (klasor != null)
            {
                // u364: yeni şehir paleti (GercekciMalzeme.OnbellekEki) oturum içinde değişirse imza da değişir
                if (imzaEki != GercekciMalzeme.OnbellekEki) ImzaKur();
                return true;
            }
            try
            {
                klasor = Path.Combine(Application.persistentDataPath, "atolye_onbellek");
                Directory.CreateDirectory(klasor);
                ImzaKur();
                // başka imzalı (eski sürüm, eski kütüphane) dosyalar silinir: önbellek büyümesin. u364: eski şehrin ve yeni şehrin
                // imzaları birlikte korunur (ayar değişince öbürü baştan hesaplanmasın)
                string taban = Ozet(TabanImza).Substring(0, 8), yeni = Ozet(TabanImza + YeniEk).Substring(0, 8);
                foreach (var f in Directory.GetFiles(klasor, "*.bin"))
                {
                    string ad = Path.GetFileName(f);
                    if (!ad.StartsWith(taban) && !ad.StartsWith(yeni)) { try { File.Delete(f); } catch { } }
                }
                return true;
            }
            catch (Exception ex)
            {
                Debug.LogWarning("Kurye Tycoon · atölye önbelleği kullanılamıyor: " + ex.Message);
                klasor = null;
                Acik = false;
                return false;
            }
        }

        static string imzaEki;
        const string YeniEk = GercekciMalzeme.YeniOnbellekEki;
        static string TabanImza => AtolyeKurucu.KutImza + "|" + UreticiSurum + "|" + AtolyeKurucu.RenkBirlestirAcik + "|" + Surum;

        /// <summary>u364: ortak imza; eski şehirde eskisiyle aynı (ek boş), yeni şehir paletinde ayrı.</summary>
        static void ImzaKur()
        {
            imzaEki = GercekciMalzeme.OnbellekEki;
            ortakImza = Ozet(TabanImza + imzaEki).Substring(0, 8);
        }

        /// <summary>Önbellek klasörünü siler (Kurye Tycoon > Atölye önbelleğini sil).</summary>
        public static int Sil()
        {
            string k = Path.Combine(Application.persistentDataPath, "atolye_onbellek");
            int n = 0;
            if (Directory.Exists(k))
            {
                n = Directory.GetFiles(k).Length;
                Directory.Delete(k, true);
            }
            klasor = null; ortakImza = null; imzaEki = null;
            return n;
        }

        /// <summary>Tasarım metninin önbellek anahtarı (dosya adı). Önbellek kapalıysa null.</summary>
        public static string Anahtar(string tasarimMetni, string ek = "")
        {
            if (!Hazirla() || string.IsNullOrEmpty(tasarimMetni)) return null;
            return ortakImza + "_" + Ozet(tasarimMetni + "|" + ek) + ".bin";
        }

        /// <summary>64 bit FNV-1a, onaltılık.</summary>
        public static string Ozet(string s)
        {
            ulong h = 14695981039346656037UL;
            if (s != null)
                foreach (char c in s) { h ^= c; h *= 1099511628211UL; }
            return h.ToString("x16");
        }

        /// <summary>u146: önbellekte bulunamayan (hesaplanan) şablon sayısı (yükleme ekranı "ilk açılış" notu).</summary>
        public static int Kacan => kacan;

        /// <summary>u146: anahtarın dosyası var mı (iş parçacığından çağrılabilir).</summary>
        public static bool Var(string anahtar) => anahtar != null && klasor != null && File.Exists(Path.Combine(klasor, anahtar));

        public static string Durum => $"önbellekten {okunan} ({okunanBayt / (1024 * 1024)} MB), yazılan {yazilan} ({yazilanBayt / (1024 * 1024)} MB), kaçan {kacan}";

        // ------------------------------------------------------------------ u158: yerel bellek kaydı
        // Önbellekten okunan köşe / indeks verisi yerel bellekte (NativeArray, Persistent) durur ve mesh kurulunca bırakılır.
        // Kurulmadan kalanlar (uzaktaki sanal binaların ertelenmiş yakın modelleri, yarıda kalan yükleme) oyun kapanınca ya da
        // editörde Play durunca bırakılmıyordu: Console'da "Leak Detected : Persistent allocates ..." çıkıyordu. Artık hepsi
        // burada kayıtlı; Application.quitting (editörde Play'den çıkış da) kalanları bırakır.
        static readonly System.Collections.Concurrent.ConcurrentDictionary<AtolyeKurucu.MeshVeri, byte> yereller =
            new System.Collections.Concurrent.ConcurrentDictionary<AtolyeKurucu.MeshVeri, byte>();

        /// <summary>MeshVeri.YerelBirak çağırır: kayıttan çıkar.</summary>
        public static void YerelKayitSil(AtolyeKurucu.MeshVeri v) { if (v != null) yereller.TryRemove(v, out _); }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void KapanisKaydi()
        {
            Application.quitting -= KalanlariBirak;
            Application.quitting += KalanlariBirak;
        }

        static void KalanlariBirak()
        {
            foreach (var v in yereller.Keys)
            {
                try { v.YerelBirak(); } catch (Exception) { }
            }
            yereller.Clear();
        }

        // ------------------------------------------------------------------ okuma

        /// <summary>Önbellekteki ham veri; yoksa ya da okunamazsa null. Arka plan iş parçacığında çağrılabilir.</summary>
        public static AtolyeKurucu.HamBina Oku(string anahtar)
        {
            if (anahtar == null || klasor == null) return null;
            string yol = Path.Combine(klasor, anahtar);
            try
            {
                if (!File.Exists(yol)) { System.Threading.Interlocked.Increment(ref kacan); return null; }
                using (var fs = new FileStream(yol, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 14))
                using (var ds = new DeflateStream(fs, CompressionMode.Decompress))
                using (var r = new BinaryReader(ds))
                {
                    if (r.ReadUInt32() != Imza || r.ReadInt32() != Surum) return null;
                    var h = new AtolyeKurucu.HamBina();
                    h.gruplu = r.ReadBoolean();
                    int gn = r.ReadInt32();
                    if (gn >= 0)
                    {
                        h.grup = new Dictionary<string, AtolyeKurucu.MeshVeri>();
                        for (int i = 0; i < gn; i++) { string k = r.ReadString(); h.grup[k] = MeshOku(r); }
                    }
                    if (r.ReadBoolean()) h.plan = PlanOku(r);
                    if (r.ReadBoolean()) h.tur = AtolyeKurucu.TurAdla(r.ReadString());
                    h.tek = MeshOku(r); h.hafif = MeshOku(r); h.uzak = MeshOku(r); h.uzakBina = MeshOku(r);
                    System.Threading.Interlocked.Increment(ref okunan);
                    System.Threading.Interlocked.Add(ref okunanBayt, fs.Length);
                    return h;
                }
            }
            catch (Exception)
            {
                try { File.Delete(yol); } catch { }   // bozuk dosya: yeniden hesaplanır
                return null;
            }
        }

        static AtolyeKurucu.MeshVeri MeshOku(BinaryReader r)
        {
            if (!r.ReadBoolean()) return null;
            var v = new AtolyeKurucu.MeshVeri { ad = r.ReadString(), hazir = true };
            int mn = r.ReadInt32();
            v.malzemeAdlari = new List<string>(mn);
            for (int i = 0; i < mn; i++) v.malzemeAdlari.Add(r.ReadString());
            var c = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
            var e = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
            v.sinir = new Bounds(c, e * 2f);
            int an = r.ReadInt32();
            v.altlar = new SubMeshDescriptor[an];
            for (int i = 0; i < an; i++)
            {
                var d = new SubMeshDescriptor(r.ReadInt32(), r.ReadInt32(), (MeshTopology)r.ReadInt32())
                {
                    baseVertex = r.ReadInt32(), firstVertex = r.ReadInt32(), vertexCount = r.ReadInt32()
                };
                var bc = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                var be = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                d.bounds = new Bounds(bc, be * 2f);
                v.altlar[i] = d;
            }
            // u145: köşe ve indeks verisi yerel belleğe (NativeArray): çöp toplayıcıya yük olmaz
            bool d4 = r.ReadBoolean();
            int kn = r.ReadInt32();
            int koseBoy = kn * (d4 ? Marshal.SizeOf<AtolyeKurucu.KoseD4>() : Marshal.SizeOf<AtolyeKurucu.KoseD2>());
            v.yerelD4 = d4; v.yerelKoseSayisi = kn;
            v.yerelKose = new Unity.Collections.NativeArray<byte>(koseBoy, Unity.Collections.Allocator.Persistent, Unity.Collections.NativeArrayOptions.UninitializedMemory);
            KarisikOku(r, v.yerelKose.AsSpan(), koseBoy / Math.Max(1, kn));
            bool i32 = r.ReadBoolean();
            int ixn = r.ReadInt32();
            v.yerelI32 = i32; v.yerelIndeksSayisi = ixn;
            v.yerelIndeks = new Unity.Collections.NativeArray<byte>(ixn * (i32 ? 4 : 2), Unity.Collections.Allocator.Persistent, Unity.Collections.NativeArrayOptions.UninitializedMemory);
            var ix = v.yerelIndeks.AsSpan();
            KarisikOku(r, ix, i32 ? 4 : 2);
            // fark olarak yazılmıştı: toplam alınır (taşma kasıtlı)
            if (i32) { var a = MemoryMarshal.Cast<byte, int>(ix); for (int i = 1; i < a.Length; i++) a[i] = unchecked(a[i] + a[i - 1]); }
            else { var a = MemoryMarshal.Cast<byte, ushort>(ix); for (int i = 1; i < a.Length; i++) a[i] = unchecked((ushort)(a[i] + a[i - 1])); }
            yereller.TryAdd(v, 0);   // u158: oyun kapanırken bırakılmamışsa bırakılır
            return v;
        }

        // u146: köşe dizisinin baytları "adım" (köşe boyu) kadar gruba ayrılıp sırayla yazılır (önce bütün köşelerin 0. baytı,
        // sonra 1. ...): benzer baytlar yan yana gelir, Deflate ~%40 daha iyi sıkıştırır. Kayıpsız.
        [ThreadStatic] static byte[] gecici;
        static byte[] GeciciAl(int n)
        {
            if (gecici == null || gecici.Length < n) gecici = new byte[Math.Max(n, 1 << 20)];
            return gecici;
        }

        static void KarisikOku(BinaryReader r, Span<byte> hedef, int adim)
        {
            int boy = hedef.Length;
            if (boy == 0) return;
            if (adim <= 1) { Doldur(r, hedef); return; }
            var t = GeciciAl(boy);
            Doldur(r, t.AsSpan(0, boy));
            int n = boy / adim;
            for (int j = 0; j < adim; j++)
            {
                int k = j * n;
                for (int i = 0; i < n; i++) hedef[i * adim + j] = t[k + i];
            }
        }

        static void KarisikYaz(BinaryWriter w, ReadOnlySpan<byte> veri, int adim)
        {
            int boy = veri.Length;
            if (boy == 0) return;
            if (adim <= 1) { w.Write(veri); return; }
            var t = GeciciAl(boy);
            int n = boy / adim;
            for (int j = 0; j < adim; j++)
            {
                int k = j * n;
                for (int i = 0; i < n; i++) t[k + i] = veri[i * adim + j];
            }
            w.Write(t, 0, boy);
        }

        // u149: okuma sabit bir tampondan: Mono'nun DeflateStream'i Read(Span) çağrısında her okuma için okunan boyda yeni bir dizi
        // ayırıyordu (binlerce şablonun bütün köşe verisi kadar çöp; yükleme ekranında GB'larca).
        [ThreadStatic] static byte[] okumaTamponu;

        static void Doldur(BinaryReader r, Span<byte> hedef)
        {
            var t = okumaTamponu ?? (okumaTamponu = new byte[1 << 16]);
            while (hedef.Length > 0)
            {
                int n = r.Read(t, 0, Math.Min(t.Length, hedef.Length));
                if (n <= 0) throw new EndOfStreamException();
                t.AsSpan(0, n).CopyTo(hedef);
                hedef = hedef.Slice(n);
            }
        }

        static AtolyeKurucu.IcPlani PlanOku(BinaryReader r)
        {
            var p = new AtolyeKurucu.IcPlani();
            int n = r.ReadInt32();
            for (int i = 0; i < n; i++) p.hucreler.Add(V2(r));
            n = r.ReadInt32();
            for (int i = 0; i < n; i++) p.gecit.Add(V2(r));
            n = r.ReadInt32();
            for (int i = 0; i < n; i++) { var k = V2(r); p.mobilya[k] = r.ReadString(); }
            p.kasaVar = r.ReadBoolean();
            p.kasa = V2(r); p.kapi = V2(r);
            n = r.ReadInt32();
            for (int i = 0; i < n; i++) p.ekKapilar.Add(V2(r));
            p.esikZ = r.ReadSingle();
            p.zeminKat = r.ReadSingle();       // u358 (C1a)
            return p;
        }

        static Vector2Int V2(BinaryReader r) => new Vector2Int(r.ReadInt32(), r.ReadInt32());

        // ------------------------------------------------------------------ yazma

        /// <summary>Ham veriyi önbelleğe yazar (bütün mesh'ler hazır tamponluysa). Arka plan iş parçacığında çağrılabilir.</summary>
        public static void Yaz(string anahtar, AtolyeKurucu.HamBina h)
        {
            if (anahtar == null || klasor == null || h == null) return;
            if (!Yazilabilir(h.tek) || !Yazilabilir(h.hafif) || !Yazilabilir(h.uzak) || !Yazilabilir(h.uzakBina)) return;
            if (h.grup != null) foreach (var gv in h.grup.Values) if (!Yazilabilir(gv)) return;
            string yol = Path.Combine(klasor, anahtar);
            string gecici = yol + "." + System.Threading.Thread.CurrentThread.ManagedThreadId + ".tmp";
            try
            {
                long boy;
                using (var fs = new FileStream(gecici, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 16))
                {
                    using (var ds = new DeflateStream(fs, System.IO.Compression.CompressionLevel.Optimal, true))
                    using (var w = new BinaryWriter(new BufferedStream(ds, 1 << 16)))
                    {
                        w.Write(Imza); w.Write(Surum);
                        w.Write(h.gruplu);
                        w.Write(h.grup != null ? h.grup.Count : -1);
                        if (h.grup != null) foreach (var kv in h.grup) { w.Write(kv.Key); MeshYaz(w, kv.Value); }
                        w.Write(h.plan != null);
                        if (h.plan != null) PlanYaz(w, h.plan);
                        w.Write(h.tur != null && h.tur.ad != null);
                        if (h.tur != null && h.tur.ad != null) w.Write(h.tur.ad);
                        MeshYaz(w, h.tek); MeshYaz(w, h.hafif); MeshYaz(w, h.uzak); MeshYaz(w, h.uzakBina);
                    }
                    boy = fs.Length;
                }
                if (File.Exists(yol)) File.Delete(gecici);
                else File.Move(gecici, yol);
                System.Threading.Interlocked.Increment(ref yazilan);
                System.Threading.Interlocked.Add(ref yazilanBayt, boy);
            }
            catch (Exception)
            {
                try { if (File.Exists(gecici)) File.Delete(gecici); } catch { }
            }
        }

        static bool Yazilabilir(AtolyeKurucu.MeshVeri v) =>
            v == null || (v.hazir && v.altlar != null && (v.tampon2 != null || v.tampon4 != null) && (v.indeks16 != null || v.indeks32 != null));

        static void MeshYaz(BinaryWriter w, AtolyeKurucu.MeshVeri v)
        {
            w.Write(v != null);
            if (v == null) return;
            w.Write(v.ad ?? "");
            var adlar = v.malzemeAdlari ?? new List<string>();
            w.Write(adlar.Count);
            foreach (var a in adlar) w.Write(a ?? "");
            Vec(w, v.sinir.center); Vec(w, v.sinir.extents);
            w.Write(v.altlar.Length);
            foreach (var d in v.altlar)
            {
                w.Write(d.indexStart); w.Write(d.indexCount); w.Write((int)d.topology);
                w.Write(d.baseVertex); w.Write(d.firstVertex); w.Write(d.vertexCount);
                Vec(w, d.bounds.center); Vec(w, d.bounds.extents);
            }
            bool d4 = v.tampon4 != null;
            w.Write(d4);
            if (d4) { w.Write(v.tampon4.Length); KarisikYaz(w, MemoryMarshal.AsBytes(v.tampon4.AsSpan()), Marshal.SizeOf<AtolyeKurucu.KoseD4>()); }
            else { w.Write(v.tampon2.Length); KarisikYaz(w, MemoryMarshal.AsBytes(v.tampon2.AsSpan()), Marshal.SizeOf<AtolyeKurucu.KoseD2>()); }
            bool i32 = v.indeks32 != null;
            w.Write(i32);
            // indeksler fark olarak (ardışık üçgenler yakın köşeleri kullanır: farklar küçük, iyi sıkışır)
            if (i32)
            {
                var a = v.indeks32; var f = new int[a.Length];
                for (int i = 0; i < a.Length; i++) f[i] = i == 0 ? a[0] : unchecked(a[i] - a[i - 1]);
                w.Write(a.Length); KarisikYaz(w, MemoryMarshal.AsBytes(f.AsSpan()), 4);
            }
            else
            {
                var a = v.indeks16; var f = new ushort[a.Length];
                for (int i = 0; i < a.Length; i++) f[i] = i == 0 ? a[0] : unchecked((ushort)(a[i] - a[i - 1]));
                w.Write(a.Length); KarisikYaz(w, MemoryMarshal.AsBytes(f.AsSpan()), 2);
            }
        }

        static void PlanYaz(BinaryWriter w, AtolyeKurucu.IcPlani p)
        {
            w.Write(p.hucreler.Count); foreach (var k in p.hucreler) V2(w, k);
            w.Write(p.gecit.Count); foreach (var k in p.gecit) V2(w, k);
            w.Write(p.mobilya.Count); foreach (var kv in p.mobilya) { V2(w, kv.Key); w.Write(kv.Value ?? ""); }
            w.Write(p.kasaVar); V2(w, p.kasa); V2(w, p.kapi);
            w.Write(p.ekKapilar.Count); foreach (var k in p.ekKapilar) V2(w, k);
            w.Write(p.esikZ);
            w.Write(p.zeminKat);               // u358 (C1a)
        }

        static void V2(BinaryWriter w, Vector2Int v) { w.Write(v.x); w.Write(v.y); }
        static void Vec(BinaryWriter w, Vector3 v) { w.Write(v.x); w.Write(v.y); w.Write(v.z); }
    }
}
