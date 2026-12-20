using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Işıkta süzülen toz taneleri: kurulum sahnesindeki güneş hüzmesi (UiKurulumEtkilesim.cs) ve ödül duvarındaki floresanların
    /// altı (UiAlbum.cs) aynı kodu kullanır. Taneler bir kabın (konumu ve boyu çağıranın; overflow: hidden) çocuklarıdır: küçük,
    /// yuvarlak, mutlak konumlu öğeler (görünümü USS'te: .ke-toz-tane / .od-toz-tane). Her kare Yaz çağrılır: taneler yavaşça
    /// sağa ve aşağı kayar, hafifçe salınır, parlayıp söner; kenardan çıkan öbür kenardan girer. Yerleşimi değil, yalnız
    /// kaydırmayı (translate) ve saydamlığı değiştirir. Durum tutmaz (her şey zamandan hesaplanır): çağrılmadığı sürece durur.
    /// </summary>
    static class UiToz
    {
        /// <summary>Kabın içinde (x, y) (0–1; sol üst 0, 0) noktasındaki tanenin ışıkta ne kadar göründüğü (0–1).</summary>
        public delegate float Isik(float x, float y);

        /// <summary>Kabın içine adet kadar tane koyar (liste önce boşaltılır; eski öğeleri kaldırmak çağıranın işi).</summary>
        public static void Kur(VisualElement kap, List<VisualElement> taneler, int adet, string taneSinifi)
        {
            taneler.Clear();
            if (kap == null) return;
            for (int i = 0; i < adet; i++) taneler.Add(U.Gecirgen(kap, taneSinifi));
        }

        /// <summary>
        /// Her kare: tanelerin yeri ve saydamlığı. simdi: saniye (Time.unscaledTime). isik: tanenin bulunduğu yerde ışık (0–1).
        /// carpan: bütün tanelerin saydamlık çarpanı. tohum: tanelerin dizilişini değiştirir (yan yana alanlar aynı görünmesin).
        /// gorunen: yalnız ilk bu kadar tane görünür (eksi: hepsi). kaymaX: rüzgârın biriktirdiği yatay kayma (kabın eni = 1; eksi: sola);
        /// çağıran zamanla biriktirir (taneler farklı hızda sürüklenir).
        /// </summary>
        public static void Yaz(VisualElement kap, List<VisualElement> taneler, float simdi, Isik isik, float carpan = 1f, int tohum = 0, int gorunen = -1, float kaymaX = 0f)
        {
            if (kap == null || taneler == null || taneler.Count == 0) return;
            float w = kap.resolvedStyle.width, h = kap.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w < 2f || h < 2f) return;
            for (int i = 0; i < taneler.Count; i++)
            {
                var el = taneler[i];
                if (gorunen >= 0 && i >= gorunen) { el.style.opacity = 0f; continue; }
                int k = i + tohum;
                float a = k * 12.9898f, b = k * 78.233f;
                float fx = Mathf.Repeat(Mathf.Sin(a) * 43758.5453f, 1f), fy = Mathf.Repeat(Mathf.Sin(b) * 24634.6345f, 1f);
                float hiz = 0.006f + 0.010f * fy;
                float x = Mathf.Repeat(fx + simdi * hiz * 0.6f + 0.02f * Mathf.Sin(simdi * 0.4f + a) + kaymaX * (0.6f + 0.8f * fy), 1f);
                float y = Mathf.Repeat(fy + simdi * hiz + 0.015f * Mathf.Sin(simdi * 0.55f + b), 1f);
                float isikli = isik != null ? isik(x, y) : 1f;
                float pir = 0.5f + 0.5f * Mathf.Sin(simdi * (0.9f + fx) + a);
                el.style.translate = new Translate(x * w, y * h);
                el.style.opacity = isikli * (0.15f + 0.55f * pir * pir) * carpan;
            }
        }
    }
}
