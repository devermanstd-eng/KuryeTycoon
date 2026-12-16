using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Toon kurulum ekranının panelleri garajın masasındaki kartonlar gibi (u265; görünümü KurulumToon.uss sonundaki "KRAFT
    /// KARTON" bölümü): her panelin üstüne iki yapışkan bant ve hafif, birbirinden farklı bir eğiklik. Yalnız toon'da.
    /// </summary>
    public partial class GameUI
    {
        static readonly float[] KagitEgik = { -0.5f, 0.45f, -0.35f, 0.3f, -0.25f };

        void KsKagitKur(VisualElement kok)
        {
            if (kok == null || kok.panel == null) return;
            int i = 0;
            kok.Query(className: "ks-cam").ForEach(e => KsKagitTak(e, i++));
            kok.Query(className: "kurulum-kutu").ForEach(e => KsKagitTak(e, i++));
        }

        static void KsKagitTak(VisualElement e, int i)
        {
            if (e == null || e.ClassListContains("modal-kart") || e.Q(className: "ks-bant") != null) return;
            e.style.rotate = new Rotate(new Angle(KagitEgik[i % KagitEgik.Length], AngleUnit.Degree));
            e.style.overflow = Overflow.Visible;
            for (int k = 0; k < 2; k++)
            {
                var b = U.Gecirgen(e, "ks-bant");
                b.style.left = Length.Percent(k == 0 ? 30f + 4f * (i % 3) : 70f - 3f * (i % 2));
                b.style.rotate = new Rotate(new Angle(k == 0 ? -4f - i % 3 : 3f + i % 2, AngleUnit.Degree));
            }
        }
    }
}
