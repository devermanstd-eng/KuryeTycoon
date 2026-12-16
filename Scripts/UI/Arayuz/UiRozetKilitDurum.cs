using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u298: rozet masasındaki telefonun kilit ekranında durum satırı (sağ üst): eskiden render'a basılı, sabit beyaz sinyal
    /// çubukları ve pildi. Şimdi arayüz çizer (yeri yazilar.json > ekranlar > "tel_durum"; rozet_kutusu.py > kilit_ekrani):
    ///  • Wifi / sinyal: üç çubuk; kaç tanesinin dolu olduğu (1, 2 ya da 3) 6–20 sn'de bir rastgele değişir (çoğunlukla tam),
    ///    boş çubuklar soluk.
    ///  • Pil: telefon şarj kablosuna takılı olduğu için iPhone'daki gibi şarj oluyor: yeşil dolgu, ortasında beyaz yıldırım,
    ///    ucunda küçük çıkıntı. Dolgu çok yavaş artar (%100'de durur).
    /// Çizim Painter2D ile (generateVisualContent); boyutlar satırın yüksekliğine göre.
    /// </summary>
    public partial class GameUI
    {
        static readonly Color RkdBeyaz = new Color(1f, 1f, 1f, 0.95f);
        static readonly Color RkdSoluk = new Color(1f, 1f, 1f, 0.32f);
        static readonly Color RkdYesil = new Color(0.20f, 0.80f, 0.35f, 1f);

        void RkKilitDurumKur(VisualElement ic, Rect r)
        {
            var d = new VisualElement { name = "rk-kilit-durum", pickingMode = PickingMode.Ignore };
            ic.Add(d);
            RkKutuyaKoy(d, r);

            int cubuk = 3;
            float pil = Random.Range(0.55f, 0.85f);
            double sonraki = Time.realtimeSinceStartupAsDouble + Random.Range(6f, 20f);

            d.generateVisualContent += mgc =>
            {
                var rr = d.contentRect;
                float h = rr.height, w = rr.width;
                if (h < 2f || w < 2f) return;
                var p = mgc.painter2D;
                // pilin yeri (sağda) önce: sinyal çubukları onun hemen solunda (eski render'daki gibi: çubuklar + küçük boşluk + pil)
                float pw0 = h * 1.75f;
                float pilX = w - pw0 - h * 0.16f;
                // sinyal çubukları: tabanları hizalı, pilin solunda (u299: eskiden satırın en solundaydı, pilden uzak)
                float bw = h * 0.36f, ara = h * 0.17f;
                float x0 = pilX - h * 0.85f - (3f * bw + 2f * ara);
                for (int i = 0; i < 3; i++)
                {
                    float bh = h * (0.45f + 0.275f * i);
                    float x = x0 + i * (bw + ara);
                    p.fillColor = i < cubuk ? RkdBeyaz : RkdSoluk;
                    YuvarlakKutu(p, x, h - bh, bw, bh, bw * 0.35f);
                    p.Fill();
                }
                // pil: sağda; gövde çerçevesi, yeşil dolgu, yıldırım, uç çıkıntısı
                float pw = pw0, ph = h * 0.86f, cizgi = Mathf.Max(1f, h * 0.075f);
                float px = pilX, py = (h - ph) * 0.5f;
                p.strokeColor = new Color(1f, 1f, 1f, 0.55f);
                p.lineWidth = cizgi;
                YuvarlakKutu(p, px, py, pw, ph, ph * 0.28f);
                p.Stroke();
                float ic_ = cizgi * 1.6f;
                float dw = (pw - 2f * ic_) * Mathf.Clamp01(pil);
                p.fillColor = RkdYesil;
                YuvarlakKutu(p, px + ic_, py + ic_, Mathf.Max(dw, ph * 0.2f), ph - 2f * ic_, (ph - 2f * ic_) * 0.25f);
                p.Fill();
                p.fillColor = new Color(1f, 1f, 1f, 0.55f);
                YuvarlakKutu(p, px + pw + cizgi * 0.6f, py + ph * 0.32f, h * 0.10f, ph * 0.36f, h * 0.04f);
                p.Fill();
                // yıldırım (gövdenin ortasında, beyaz)
                float cx = px + pw * 0.5f, cy = py + ph * 0.5f, s = ph * 0.42f;
                p.fillColor = Color.white;
                p.BeginPath();
                p.MoveTo(new Vector2(cx + s * 0.18f, cy - s));
                p.LineTo(new Vector2(cx - s * 0.48f, cy + s * 0.12f));
                p.LineTo(new Vector2(cx - s * 0.02f, cy + s * 0.12f));
                p.LineTo(new Vector2(cx - s * 0.18f, cy + s));
                p.LineTo(new Vector2(cx + s * 0.48f, cy - s * 0.12f));
                p.LineTo(new Vector2(cx + s * 0.02f, cy - s * 0.12f));
                p.ClosePath();
                p.Fill();
            };

            d.schedule.Execute(() =>
            {
                double t = Time.realtimeSinceStartupAsDouble;
                bool degisti = false;
                if (t >= sonraki)
                {
                    float z = Random.value;
                    int yeni = z < 0.55f ? 3 : (z < 0.85f ? 2 : 1);   // çoğunlukla tam, ara sıra zayıf
                    if (yeni != cubuk) { cubuk = yeni; degisti = true; }
                    sonraki = t + Random.Range(6f, 20f);
                }
                if (pil < 1f) { pil = Mathf.Min(1f, pil + 0.0004f); degisti = true; }   // ~25 sn'de %1
                if (degisti) d.MarkDirtyRepaint();
            }).Every(100);
        }

        static void YuvarlakKutu(Painter2D p, float x, float y, float w, float h, float r)
        {
            r = Mathf.Min(r, w * 0.5f, h * 0.5f);
            p.BeginPath();
            p.MoveTo(new Vector2(x + r, y));
            p.LineTo(new Vector2(x + w - r, y));
            p.ArcTo(new Vector2(x + w, y), new Vector2(x + w, y + r), r);
            p.LineTo(new Vector2(x + w, y + h - r));
            p.ArcTo(new Vector2(x + w, y + h), new Vector2(x + w - r, y + h), r);
            p.LineTo(new Vector2(x + r, y + h));
            p.ArcTo(new Vector2(x, y + h), new Vector2(x, y + h - r), r);
            p.LineTo(new Vector2(x, y + r));
            p.ArcTo(new Vector2(x, y), new Vector2(x + r, y), r);
            p.ClosePath();
        }
    }
}
