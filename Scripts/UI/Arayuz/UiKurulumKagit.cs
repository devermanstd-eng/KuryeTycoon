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
            KsKagitKaydir(kok);
            KsDamgaKur(kok);      // u269: başlat düğmesi yerine 3B lastik damga (UiKurulumDamga.cs)
        }

        /// <summary>u267: dış form (iki pano) kaydırılınca panoların üstü kesiliyordu. Toon'da dış kaydırma kapanır, her sütun
        /// panosunun içeriği kendi kâğıdının içindeki bir kaydırma alanına taşınır (pano, kıskaç ve kâğıt yerinde kalır).
        /// Bir kez: taşınmış pano yeniden taşınmaz.</summary>
        static void KsKagitKaydir(VisualElement kok)
        {
            var dis = kok.Q<ScrollView>(className: "ks-form");
            if (dis != null)
            {
                dis.verticalScrollerVisibility = ScrollerVisibility.Hidden;
                dis.scrollOffset = Vector2.zero;
                // içerik tam görünür alan boyunda (USS yüzdesi içerik kabında tutmuyor): panolar alanı doldurur, dış kaydırma olmaz
                var gorunur = dis.contentViewport;
                System.Action boyla = () =>
                {
                    float h = gorunur.layout.height;
                    if (float.IsNaN(h) || h < 10f) return;
                    dis.contentContainer.style.height = h;
                    dis.contentContainer.style.minHeight = h;
                    dis.contentContainer.style.maxHeight = h;
                    dis.scrollOffset = Vector2.zero;
                };
                gorunur.RegisterCallback<GeometryChangedEvent>(_ => boyla());
                boyla();
            }
            kok.Query(className: "kurulum-sutun").ForEach(kart =>
            {
                if (kart.Q(className: "ks-kart-kaydir") != null) return;
                var ic = new ScrollView(ScrollViewMode.Vertical);
                ic.AddToClassList("kaydir");
                ic.AddToClassList("ks-kart-kaydir");
                ic.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                ic.verticalScrollerVisibility = ScrollerVisibility.Hidden;   // u269: çubuk yok (tekerlekle kayar)
                var cocuklar = new System.Collections.Generic.List<VisualElement>();
                foreach (var c in kart.Children())
                    if (!c.ClassListContains("ks-klips")) cocuklar.Add(c);
                foreach (var c in cocuklar) ic.Add(c);      // Add eski ebeveynden çıkarır
                kart.Insert(0, ic);
            });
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
