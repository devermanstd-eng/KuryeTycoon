using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u362 (C4-3, C4_PLAN.md): yeni şehir görüntüsünün ayarı ve verisi. Açıkken eski şehrin binaları ve yol mesh'i yerine
    /// <c>Resources/YeniSehir/oyun.json</c>'daki yollar / kaldırımlar (OrganikSehir3D.YeniYollar) ve arsalara Atölye binaları
    /// (City3D.YeniSehirBinalari) kurulur; kurye ve araç görüntüsü sürüş şeridine oturur (<see cref="YolOturt"/>).
    /// YALNIZ GÖRÜNTÜ: CityMap, FindPath, Yumusat, SehirPlani / plan.json ve oyun dengesi değişmez; kayda girmez.
    /// Ayar: PlayerPrefs "KuryeTycoon.YeniSehir" (varsayılan kapalı; ayar, kayıt değil). Editörde Kurye Tycoon > Yeni şehir >
    /// "C4: yeni şehir görüntüsü (aç - kapat)" ya da YeniSehirTest/bos_sehir.txt içinde "yeni ac" / "yeni kapat". Şehir açılışta
    /// kurulduğu için oyuna yeniden girince geçerli.
    /// oyun.json'u Tools/YeniSehir/c4_oyun.py üretir (yerlesim.json + arsalar.json'dan; c4_yerlesim.py her çalıştırmada çağırır):
    /// o dosyalar karışık türlü diziler içerdiği için JsonUtility okuyamıyordu, burada düz diziler. Alanlar Python ile sınanır.
    /// </summary>
    public static class YeniSehir
    {
        public const string Anahtar = "KuryeTycoon.YeniSehir";
        public const string Kaynak = "YeniSehir/oyun";

        // ------------------------------------------------------------------ oyun.json (c4_oyun.py ile alan alan aynı)
        [Serializable]
        public class Sinif
        {
            public float[] ileri;   // a → b yönünde sürüş şeritlerinin orta çizgiden sol ofsetleri (kare); b → a eksisi
            public float[] park;
        }

        [Serializable]
        public class Arsa
        {
            public string tur, tip;
            public int k, yan;
            public float s0, s1;
            public float x, y;      // ön yüz ortası (bina çizgisinde)
            public float aci;       // ön yön: arsadan yola, derece, +x'ten saat yönünün tersine
            public float en, derin, geri, bina;
            public int tx, ty;      // binanın kaydolduğu kare (kilitli bölge, küme, kare boyu)
            public int kose, adres;
            public int es;          // ikiz evin eşi (−1 yok)
            public float ex, ey;    // eşle ortak sınır (ön yüzde)
            public Vector2 On => new Vector2(x, y);
            public Vector2 Yon => new Vector2(Mathf.Cos(aci * Mathf.Deg2Rad), Mathf.Sin(aci * Mathf.Deg2Rad));
            public Vector2Int Kare => new Vector2Int(tx, ty);
        }

        [Serializable]
        public class Veri
        {
            public int surum;
            public string plan;
            public int W, H;
            public float menzil;
            public Sinif[] siniflar;
            public int[] kenar_s, kenar_bas;
            public float[] nx, ny;
            public int[] dizin_bas, dizin_k;
            public int[] cokgen_tur, cokgen_bas;
            public float[] cokgen_xy;
            public Arsa[] arsalar;
            public int[] adres_x, adres_y, adres_bas, adres_arsa, adres_kapi, adres_kapi_tur;
            public float[] adres_kx, adres_ky, adres_ken, adres_kaci;
            public string denetim;
        }

        /// <summary>Çokgen katmanları (cokgen_tur).</summary>
        public const int KatKaldirim = 0, KatKose = 1, KatTasit = 2, KatMews = 3, KatKavsak = 4;

        static bool acik;
        static Veri veri;
        static string veriPlan;
        static int[] adresSira;     // kare (y·W + x) → adres satırı (−1 yok)

        /// <summary>Yeni şehir görüntüsü açık mı (ayar açık ve veri bu planla uyumlu). Ana iş parçacığında <see cref="Yenile"/> ile okunur.</summary>
        public static bool Acik => acik;
        /// <summary>Ayar açık mı (veri yüklenmemiş olabilir).</summary>
        /// <remarks>u401: hedef şehir görünümü (varsayılan açık) yeni şehri de açar.</remarks>
        public static bool AyarAcik => HedefSehir.AyarAcik || PlayerPrefs.GetInt(Anahtar, 0) == 1;
        public static Veri V => acik ? veri : null;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { acik = false; veri = null; veriPlan = null; adresSira = null; }

        /// <summary>
        /// Ayarı okur, açıksa veriyi yükler (bir kez; plan değişirse yeniden). Şehir kurulurken ana iş parçacığında (City3D.Build başında)
        /// çağrılır: arka plan hesapları (OrganikSehir3D yol verisi) bayrağı oradan okur. Veri yoksa ya da başka plandansa kapalı kalır.
        /// </summary>
        public static void Yenile()
        {
            acik = false;
            if (!AyarAcik || !SehirPlani.Aktif) return;
            string kimlik = SehirPlani.Kimlik;
            if (veri == null || veriPlan != kimlik)
            {
                veri = null; veriPlan = null; adresSira = null;
                var ta = Resources.Load<TextAsset>(Kaynak);
                if (ta == null) { Debug.LogWarning("Kurye Tycoon · yeni şehir: Resources/" + Kaynak + ".json yok (python3 Tools/YeniSehir/c4_oyun.py). Eski şehir kurulur."); return; }
                Veri v;
                try { v = JsonUtility.FromJson<Veri>(ta.text); }
                catch (Exception e) { Debug.LogWarning("Kurye Tycoon · yeni şehir: oyun.json okunamadı: " + e.Message); return; }
                Resources.UnloadAsset(ta);
                string neden = "boş";
                if (v == null || !Gecerli(v, out neden))
                {
                    Debug.LogWarning("Kurye Tycoon · yeni şehir: oyun.json geçersiz (" + neden + "). Eski şehir kurulur.");
                    return;
                }
                if (v.plan != kimlik)
                {
                    Debug.LogWarning($"Kurye Tycoon · yeni şehir: oyun.json başka plan için ({v.plan}, şehir {kimlik}). Eski şehir kurulur.");
                    return;
                }
                veri = v; veriPlan = kimlik;
                adresSira = new int[v.W * v.H];
                for (int i = 0; i < adresSira.Length; i++) adresSira[i] = -1;
                for (int i = 0; i < v.adres_x.Length; i++) adresSira[v.adres_y[i] * v.W + v.adres_x[i]] = i;
                Debug.Log($"Kurye Tycoon · yeni şehir (C4-3): {v.arsalar.Length} arsa, {v.kenar_s.Length} kenar, {v.cokgen_tur.Length} çokgen. {v.denetim}");
            }
            acik = veri != null;
        }

        /// <summary>Dizi boylarını ve dizin aralıklarını denetler (bozuk dosya oyunu düşürmesin).</summary>
        static bool Gecerli(Veri v, out string neden)
        {
            neden = null;
            int nK = v.kenar_s != null ? v.kenar_s.Length : 0;
            if (v.W <= 0 || v.H <= 0 || v.W != CityMap.Width || v.H != CityMap.Height) { neden = "boyut"; return false; }
            if (v.siniflar == null || v.siniflar.Length < 5) { neden = "sınıflar"; return false; }
            for (int s = 1; s < 5; s++) if (v.siniflar[s] == null || v.siniflar[s].ileri == null || v.siniflar[s].ileri.Length == 0) { neden = "sınıf " + s; return false; }
            if (v.kenar_bas == null || v.kenar_bas.Length != nK + 1 || v.nx == null || v.ny == null || v.nx.Length != v.ny.Length ||
                v.kenar_bas[nK] != v.nx.Length) { neden = "kenarlar"; return false; }
            for (int k = 0; k < nK; k++) if (v.kenar_s[k] < 1 || v.kenar_s[k] > 4) { neden = "kenar sınıfı"; return false; }
            if (v.dizin_bas == null || v.dizin_bas.Length != v.W * v.H + 1 || v.dizin_k == null || v.dizin_bas[v.W * v.H] != v.dizin_k.Length) { neden = "dizin"; return false; }
            foreach (int k in v.dizin_k) if (k < 0 || k >= nK) { neden = "dizin kenarı"; return false; }
            int nC = v.cokgen_tur != null ? v.cokgen_tur.Length : 0;
            if (v.cokgen_bas == null || v.cokgen_bas.Length != nC + 1 || v.cokgen_xy == null || v.cokgen_bas[nC] * 2 != v.cokgen_xy.Length) { neden = "çokgenler"; return false; }
            if (v.arsalar == null) { neden = "arsalar"; return false; }
            int nA = v.arsalar.Length;
            foreach (var a in v.arsalar)
                if (a == null || a.tx < 0 || a.ty < 0 || a.tx >= v.W || a.ty >= v.H || a.k < 0 || a.k >= nK || a.es >= nA) { neden = "arsa"; return false; }
            int nR = v.adres_x != null ? v.adres_x.Length : -1;
            if (nR < 0 || v.adres_y == null || v.adres_y.Length != nR || v.adres_kapi == null || v.adres_kapi.Length != nR ||
                v.adres_kapi_tur == null || v.adres_kapi_tur.Length != nR || v.adres_kx == null || v.adres_kx.Length != nR ||
                v.adres_ky == null || v.adres_ky.Length != nR || v.adres_ken == null || v.adres_ken.Length != nR ||
                v.adres_kaci == null || v.adres_kaci.Length != nR || v.adres_bas == null || v.adres_bas.Length != nR + 1 ||
                v.adres_arsa == null || v.adres_bas[nR] != v.adres_arsa.Length) { neden = "adresler"; return false; }
            for (int i = 0; i < nR; i++)
                if (v.adres_x[i] < 0 || v.adres_y[i] < 0 || v.adres_x[i] >= v.W || v.adres_y[i] >= v.H || v.adres_kapi[i] < 0 || v.adres_kapi[i] >= nA)
                { neden = "adres"; return false; }
            foreach (int j in v.adres_arsa) if (j < 0 || j >= nA) { neden = "adres arsası"; return false; }
            return true;
        }

        /// <summary>Karenin adres satırı (yola bakan yapı karesi değilse −1).</summary>
        public static int AdresSatiri(Vector2Int t)
        {
            if (!acik || adresSira == null || t.x < 0 || t.y < 0 || t.x >= veri.W || t.y >= veri.H) return -1;
            return adresSira[t.y * veri.W + t.x];
        }
    }
}
