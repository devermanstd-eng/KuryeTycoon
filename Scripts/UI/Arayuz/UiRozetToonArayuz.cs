using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u276: toon rozet panosunun arayüz eşyaları (görünüm RozetToon.uss sonundaki bölüm, resimler Resources/UI/ArayuzToon/:
    /// Tools/Blender/kurulum_form.py, KURYE_FORM_SADECE=esya). Puanın yıldız simgesi yerine altın jeton; "vurgu" düğmesinin satır
    /// içi oyun mavisi (VurguDugme) temizlenir: düğme sarı kargo etiketi (USS). Resimler yoksa hiçbir şey değişmez.
    /// </summary>
    public partial class GameUI
    {
        void RkToonArayuz(VisualElement hap, VisualElement alt)
        {
            if (Resources.Load<Texture2D>("UI/ArayuzToon/etiket_kraft") == null) return;
            var jeton = Resources.Load<Texture2D>("UI/ArayuzToon/yildiz_jeton");
            if (hap != null && jeton != null && hap.childCount > 0)
            {
                hap[0].style.display = DisplayStyle.None;      // U.Simge (yıldız)
                var j = new VisualElement { pickingMode = PickingMode.Ignore };
                j.AddToClassList("rp-jeton");
                j.style.backgroundImage = new StyleBackground(jeton);
                hap.Insert(0, j);
            }
            alt?.Query<Button>(className: "masa-dg").ForEach(b =>
            {
                if (!b.ClassListContains("vurgu")) return;
                void Temizle()
                {
                    b.style.backgroundColor = StyleKeyword.Null;
                    b.style.color = StyleKeyword.Null;
                    foreach (var c in b.Children()) if (c is Label l) l.style.color = StyleKeyword.Null;
                }
                Temizle();
                // VurguDugme'nin üstüne gelme / çıkma geri çağrılarından SONRA çalışır (aynı olay, sonra kaydedildi)
                b.RegisterCallback<PointerEnterEvent>(_ => Temizle());
                b.RegisterCallback<PointerLeaveEvent>(_ => Temizle());
            });
        }
    }
}
