using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Trafiğin raylı taşıtlarla ve oto yıkamalarla bağı (benzetimin kendisi HedefTrafik.cs'te):
    ///  • <see cref="DugumBos"/>: tramvay kavşağa girmeden önce sorar (içeride dönen araç var mı).
    ///  • Yıkama yeri bir şeridin hemen yanında ve ona paralelse orası sıradan bir park cebi gibi ağa eklenir: kirli otomobil girer,
    ///    kısa durur (AracKiri kirini alır), çıkar. Yola dik ya da uzak yıkamalar cep olmaz: oradan geçen kirli araç, görüntü
    ///    dışındayken temizlenir.
    /// </summary>
    public partial class HedefTrafik
    {
        static HedefTrafik ornek;
        static Yol[] dugumKaynak;                        // dugumYol hangi ağdan kuruldu
        static readonly Dictionary<int, List<int>> dugumYol = new Dictionary<int, List<int>>();
        static Yol[] yikamaKaynak;
        static int yikamaBas = int.MaxValue;             // bu numaradan sonraki cepler yıkama

        void OnEnable() { ornek = this; }
        void OnDisable() { if (ornek == this) ornek = null; }

        /// <summary>Düğümün içinde (bağlantı yollarında) araç yok ve girmek üzere yer ayırmış araç da yok. Trafik kapalıysa true.</summary>
        public static bool DugumBos(int dugum)
        {
            if (ornek == null || yollar == null || dugum < 0) return true;
            if (dugumKaynak != yollar)
            {
                dugumKaynak = yollar;
                dugumYol.Clear();
                for (int i = 0; i < yollar.Length; i++)
                {
                    if (yollar[i].dug < 0) continue;
                    if (!dugumYol.TryGetValue(yollar[i].dug, out var l)) dugumYol[yollar[i].dug] = l = new List<int>();
                    l.Add(i);
                }
            }
            if (!dugumYol.TryGetValue(dugum, out var yl)) return true;
            foreach (int y in yl) if (yollar[y].ar.Count > 0 || yollar[y].rez.Count > 0) return false;
            return true;
        }

        /// <summary>Yıkama yerlerini park cebi olarak ekler (ağ başına bir kez).</summary>
        static void YikamaCepleri()
        {
            if (yikamaKaynak == yollar) return;
            yikamaKaynak = yollar;
            yikamaBas = cepler.Length;
            var yeni = new List<Cep>();
            foreach (var y in AracKiri.Yikamalar)
            {
                var yon = new Vector2(Mathf.Cos(y.yaw), Mathf.Sin(y.yaw));
                int en = -1; float enS = 0f, enD = 12f / M;
                Vector2 enYon = yon;
                for (int i = 0; i < yollar.Length; i++)
                {
                    var r = yollar[i];
                    if (r.dug >= 0 || r.halka || r.hiz * M > 15f || r.L < 30f / M) continue;
                    for (int k = 1; k < r.p.Length; k++)
                    {
                        Vector2 a = r.p[k - 1], d = r.p[k] - a;
                        float l2 = d.sqrMagnitude;
                        if (l2 < 1e-9f) continue;
                        float t = Mathf.Clamp01(Vector2.Dot(y.p - a, d) / l2);
                        float uz = (y.p - a - d * t).magnitude;
                        if (uz >= enD || uz < 1.8f / M) continue;
                        float s = r.a[k - 1] + Mathf.Sqrt(l2) * t;
                        if (s < 14f / M || s > r.L - 14f / M) continue;
                        var u = d / Mathf.Sqrt(l2);
                        if (Mathf.Abs(Vector2.Dot(u, yon)) < 0.82f) continue;      // ~35°'den dik
                        en = i; enS = s; enD = uz; enYon = Vector2.Dot(u, yon) < 0f ? -yon : yon;
                    }
                }
                if (en < 0) continue;
                yollar[en].cep.Add(cepler.Length + yeni.Count);
                yeni.Add(new Cep { yol = en, kim = -1, s = enS, aci = Mathf.Atan2(enYon.y, enYon.x), p = y.p, dolu = false });
            }
            if (yeni.Count == 0) return;
            int n = cepler.Length;
            System.Array.Resize(ref cepler, n + yeni.Count);
            for (int i = 0; i < yeni.Count; i++) cepler[n + i] = yeni[i];
            Debug.Log($"Kurye Tycoon · oto yıkama: {AracKiri.Yikamalar.Count} yer, {yeni.Count} tanesine trafik girebiliyor");
        }

        /// <summary>Araç bu cebe girer mi: sıradan cebe her araç, yıkamaya yalnız kirli olan.</summary>
        static bool YikamaUygun(int cep, Transform arac) => cep < yikamaBas || AracKiri.TrafikKiri(arac) > 0.3f;

        static float ParkSuresi(int cep, float sure) => cep < yikamaBas ? sure : AracKiri.YikamaSuresi + 6f;
    }
}
