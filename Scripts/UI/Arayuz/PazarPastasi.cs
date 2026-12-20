using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// HUD v2 durum panelindeki pazar payı pastası (u110): Painter2D ile kodda çizilir, pay değiştikçe dilimler gerçekten
    /// büyür ve küçülür. Oyuncunun dilimi şirket renginde ve üstte (saat 12'den saat yönünde), rakipler kendi renklerinde,
    /// kalan pay nötr gri. Yanındaki 3B simgelerle uysun diye altta koyu bir "kalınlık" (aşağı kaydırılmış disk), koyu dış
    /// çizgi ve sol üstte ince parlama var. Veri yoksa ("—") gri boş disk ve ortada kısa çizgi.
    /// </summary>
    public class PazarPastasi : VisualElement
    {
        public struct Dilim { public Color renk; public float oran; }

        static readonly Color Murekkep = new Color32(42, 36, 69, 255);
        static readonly Color Notr = new Color32(214, 219, 230, 255);
        static readonly Color NotrKoyu = new Color32(150, 158, 178, 255);

        float pay = -1f;
        Color oyuncuRengi = new Color32(47, 134, 235, 255);
        readonly List<Dilim> rakipler = new List<Dilim>();
        readonly List<Dilim> yeni = new List<Dilim>();

        public PazarPastasi()
        {
            pickingMode = PickingMode.Ignore;
            generateVisualContent += Ciz;
        }

        /// <summary>pay &lt; 0: bilinmiyor (boş disk). Rakip dilimleri isteğe bağlı; toplamı 1'i geçerse kırpılır.</summary>
        public void Ayarla(float oyuncuPayi, Color oyuncu, IList<Dilim> rakipDilimleri)
        {
            yeni.Clear();
            if (rakipDilimleri != null) yeni.AddRange(rakipDilimleri);
            bool ayni = Mathf.Abs(oyuncuPayi - pay) < 0.0005f && oyuncu == oyuncuRengi && yeni.Count == rakipler.Count;
            if (ayni)
                for (int i = 0; i < yeni.Count; i++)
                    if (yeni[i].renk != rakipler[i].renk || Mathf.Abs(yeni[i].oran - rakipler[i].oran) > 0.0005f) { ayni = false; break; }
            if (ayni) return;
            pay = oyuncuPayi;
            oyuncuRengi = oyuncu;
            rakipler.Clear();
            rakipler.AddRange(yeni);
            MarkDirtyRepaint();
        }

        void Ciz(MeshGenerationContext mgc)
        {
            var r = contentRect;
            if (!(r.width > 4f) || !(r.height > 4f)) return;
            var p = mgc.painter2D;
            float kal = Mathf.Max(2f, r.height * 0.09f);           // diskin "kalınlığı"
            float R = Mathf.Min(r.width, r.height - kal) * 0.5f - 1.5f;
            var m = new Vector2(r.center.x, r.y + 1.5f + R);
            var alt = m + new Vector2(0f, kal);

            // gölge / kalınlık: aşağı kaydırılmış koyu disk
            p.fillColor = new Color(Murekkep.r, Murekkep.g, Murekkep.b, 0.85f);
            Daire(p, alt, R + 1.2f);
            p.Fill();

            // zemin: nötr gri (kalan pay)
            p.fillColor = Notr;
            Daire(p, m, R);
            p.Fill();

            if (pay >= 0f)
            {
                float a = -90f;
                a = DilimCiz(p, m, R, a, Mathf.Clamp01(pay), oyuncuRengi);
                float kalan = Mathf.Clamp01(1f - pay);
                foreach (var d in rakipler)
                {
                    float o = Mathf.Min(Mathf.Max(0f, d.oran), kalan);
                    if (o <= 0f) continue;
                    a = DilimCiz(p, m, R, a, o, d.renk);
                    kalan -= o;
                }
                // dilim araları: ince beyaz çizgi (oyuncu diliminin iki kenarı belirgin olsun)
                if (pay > 0.005f && pay < 0.995f)
                {
                    p.strokeColor = new Color(1f, 1f, 1f, 0.9f);
                    p.lineWidth = Mathf.Max(1f, R * 0.08f);
                    p.lineCap = LineCap.Round;
                    Yaricap(p, m, R, -90f);
                    Yaricap(p, m, R, -90f + 360f * pay);
                }
            }
            else
            {
                // bilinmiyor: ortada kısa koyu çizgi
                p.strokeColor = NotrKoyu;
                p.lineWidth = Mathf.Max(1.5f, R * 0.16f);
                p.lineCap = LineCap.Round;
                p.BeginPath();
                p.MoveTo(m + new Vector2(-R * 0.38f, 0f));
                p.LineTo(m + new Vector2(R * 0.38f, 0f));
                p.Stroke();
            }

            // parlama: sol üstte ince yay (toon'da yok: düz renk, parıltısız)
            if (!U.Toon)
            {
                p.strokeColor = new Color(1f, 1f, 1f, 0.55f);
                p.lineWidth = Mathf.Max(1f, R * 0.12f);
                p.lineCap = LineCap.Round;
                p.BeginPath();
                p.Arc(m, R * 0.72f, 200f, 250f);
                p.Stroke();
            }

            // koyu dış çizgi
            p.strokeColor = Murekkep;
            p.lineWidth = Mathf.Max(1.5f, R * 0.11f);
            Daire(p, m, R);
            p.Stroke();
        }

        static void Daire(Painter2D p, Vector2 m, float R)
        {
            p.BeginPath();
            p.Arc(m, R, 0f, 360f);
            p.ClosePath();
        }

        static float DilimCiz(Painter2D p, Vector2 m, float R, float a0, float oran, Color c)
        {
            if (oran <= 0.0005f) return a0;
            float a1 = a0 + 360f * oran;
            p.fillColor = c;
            p.BeginPath();
            if (oran < 0.9995f) p.MoveTo(m);
            p.Arc(m, R, a0, a1);
            p.ClosePath();
            p.Fill();
            return a1;
        }

        static void Yaricap(Painter2D p, Vector2 m, float R, float aci)
        {
            float rad = aci * Mathf.Deg2Rad;
            p.BeginPath();
            p.MoveTo(m);
            p.LineTo(m + new Vector2(Mathf.Cos(rad), Mathf.Sin(rad)) * R);
            p.Stroke();
        }
    }
}
