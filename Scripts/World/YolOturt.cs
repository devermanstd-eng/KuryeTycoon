using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u362 (C4-3): kurye ve araç GÖRÜNTÜSÜNÜ yeni şehrin en yakın sürüş şeridine oturtur (Resources/YeniSehir/OKU.md > YolOturt).
    /// Mantık konumu (CityMap kare yolu, FindPath, Yumusat) hiç değişmez; yalnız transform'a yazılan nokta kayar.
    ///  • Konumun karesinden aday kenarlar (oyun.json dizin_bas / dizin_k) → her birinin orta çizgisine izdüşüm, en yakını.
    ///    Önceki kenar en yakından en çok <see cref="Gecikme"/> uzaksa o kalır (kavşakta titremesin).
    ///  • Sağdan akış (u411): veri (siniflar[s].ileri) soldan akışa göre "sol" ofset tutar, burada işareti çevrilir. İlk değer en dış
    ///    (kaldırım yanındaki) şerit: kurye ve yavaş araç. Hareket yoksa ya da kenara dikse önceki yön kalır.
    ///  • Şerit noktası menzilden (oyun.json menzil, 1,6 kare) uzaksa oturtulmaz.
    /// Yeni şehir kapalıyken (<see cref="YeniSehir.Acik"/> false) hiçbir şey yapmaz: çağıranlar eski satırı aynen çalıştırır.
    /// Python karşılığı (aynı kural, sınama): Tools/YeniSehir/c4_oyun.py > Oturt.
    /// </summary>
    public static class YolOturt
    {
        /// <summary>Kişi / araç başına durum (görsel; kayda girmez).</summary>
        public struct Durum
        {
            public bool var;          // en az bir kez oturtuldu (ofset başladı)
            public int kenar;         // son oturtulan kenar (−1 yok; ilk kullanımda 0 olabilir: kenarVar ile)
            public bool kenarVar;
            public float isaret;      // +1 a → b, −1 b → a
            public Vector2 ofset;     // yumuşatılmış görüntü kayması (şerit noktası − mantık konumu)
        }

        const float Gecikme = 0.12f;      // kare: önceki kenar bu kadar uzaksa da kalır
        const float DikEsik = 0.3f;       // hareketin kenar yönüne izdüşümü bundan küçükse (dik) yön değişmez
        const float Yumusatma = 12f;      // ofsetin hedefe yaklaşma hızı (1/sn, gerçek zaman)

        /// <summary>
        /// Mantık konumu p için şerit noktası (yumuşatmasız). Bulunamazsa ya da menzil dışındaysa false (nokta = p).
        /// hareket: bu karedeki hareket (sıfır olabilir). serit: 0 kaldırım yanındaki şerit. teget: şeridin hareket yönündeki birim yönü.
        /// </summary>
        public static bool Nokta(Vector2 p, Vector2 hareket, ref Durum d, int serit, out Vector2 nokta, out Vector2 teget)
        {
            nokta = p; teget = Vector2.zero;
            var v = YeniSehir.V;
            if (v == null) return false;
            int x = Mathf.Clamp(Mathf.RoundToInt(p.x), 0, v.W - 1), y = Mathf.Clamp(Mathf.RoundToInt(p.y), 0, v.H - 1);
            int i = y * v.W + x;
            int enK = -1; float enD = float.MaxValue; Vector2 enQ = default, enU = default;
            int onK = d.kenarVar ? d.kenar : -1; float onD = float.MaxValue; Vector2 onQ = default, onU = default;
            for (int j = v.dizin_bas[i]; j < v.dizin_bas[i + 1]; j++)
            {
                int k = v.dizin_k[j];
                for (int m = v.kenar_bas[k]; m < v.kenar_bas[k + 1] - 1; m++)
                {
                    float ax = v.nx[m], ay = v.ny[m];
                    float abx = v.nx[m + 1] - ax, aby = v.ny[m + 1] - ay;
                    float L2 = abx * abx + aby * aby;
                    if (L2 < 1e-10f) continue;
                    float t = Mathf.Clamp01(((p.x - ax) * abx + (p.y - ay) * aby) / L2);
                    var q = new Vector2(ax + abx * t, ay + aby * t);
                    float dd = (q - p).magnitude;
                    float L = Mathf.Sqrt(L2);
                    if (dd < enD) { enK = k; enD = dd; enQ = q; enU = new Vector2(abx / L, aby / L); }
                    if (k == onK && dd < onD) { onD = dd; onQ = q; onU = new Vector2(abx / L, aby / L); }
                }
            }
            if (enK < 0) return false;
            if (onK >= 0 && onD <= enD + Gecikme) { enK = onK; enD = onD; enQ = onQ; enU = onU; }
            float dot = Vector2.Dot(hareket, enU);
            float hl = hareket.magnitude;
            float isaret;
            if (enK == onK && (hl < 1e-6f || Mathf.Abs(dot) < DikEsik * hl)) isaret = d.isaret != 0f ? d.isaret : 1f;
            else if (hl < 1e-6f) isaret = d.isaret != 0f ? d.isaret : 1f;
            else isaret = dot >= 0f ? 1f : -1f;
            var il = v.siniflar[v.kenar_s[enK]].ileri;
            float o = -il[Mathf.Clamp(serit, 0, il.Length - 1)] * isaret;      // eksi: sağdan akış
            var lane = enQ + new Vector2(-enU.y, enU.x) * o;            // sol normal × ofset
            if ((lane - p).magnitude > v.menzil) return false;
            d.kenar = enK; d.kenarVar = true; d.isaret = isaret;
            nokta = lane;
            teget = enU * isaret;
            HedefSehir.DonelIt(ref nokta, ref teget);   // u404: dönel kavşakta adanın çevresinden
            return true;
        }

        /// <summary>
        /// Görüntünün dünya konumu: şerit noktasına yumuşak kayarak (kavşakta kenar değişince sıçramasın) ve araziye oturarak.
        /// Yeni şehir kapalıysa CityMap.ToWorld(p) (eskisiyle aynı). dt: gerçek zaman (Time.deltaTime).
        /// </summary>
        public static Vector3 Dunya(Vector2 p, Vector2 hareket, ref Durum d, float dt, int serit = 0)
        {
            if (!YeniSehir.Acik) return CityMap.ToWorld(p);
            Vector2 hedef = Nokta(p, hareket, ref d, serit, out var n, out _) ? n - p : Vector2.zero;
            if (!d.var) { d.ofset = hedef; d.var = true; }
            else d.ofset = Vector2.Lerp(d.ofset, hedef, 1f - Mathf.Exp(-Yumusatma * Mathf.Max(0f, dt)));
            return CityMap.ToWorld(p + d.ofset);
        }
    }
}
