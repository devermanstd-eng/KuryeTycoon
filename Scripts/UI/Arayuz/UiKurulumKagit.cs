using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Toon kurulum ekranının panelleri masadaki başvuru formu panoları (u266; görünümü KurulumToon.uss sonundaki "BAŞVURU FORMU"
    /// bölümü, resimleri Tools/kurulum_form.py): her panelin üst ortasına panonun metal kıskacı ve birbirinden biraz farklı,
    /// çok hafif bir eğiklik (elle bırakılmış gibi). Yalnız toon'da.
    /// </summary>
    public partial class GameUI
    {
        static readonly float[] KagitEgik = { -0.35f, 0.3f, -0.25f, 0.2f, -0.15f };

        void KsKagitKur(VisualElement kok)
        {
            if (kok == null || kok.panel == null) return;
            int i = 0;
            kok.Query(className: "ks-cam").ForEach(e => KsKagitTak(e, i++));
            kok.Query(className: "kurulum-kutu").ForEach(e => KsKagitTak(e, i++));
        }

        static void KsKagitTak(VisualElement e, int i)
        {
            if (e == null || e.ClassListContains("modal-kart") || e.Q(className: "ks-klips") != null) return;
            e.style.rotate = new Rotate(new Angle(KagitEgik[i % KagitEgik.Length], AngleUnit.Degree));
            e.style.overflow = Overflow.Visible;
            U.Gecirgen(e, "ks-klips");
        }
    }
}
