using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u269: toon Kurulum ekranında "Şirketi Kur ve Başla" düğmesinin yerine masadaki 3B lastik damga (Blender render:
    /// Resources/UI/KurulumToon/form_damga.png, Tools/Blender/kurulum_form.py). Tıklanınca damga basılır, alt panonun kâğıdına
    /// kırmızı "ONAYLANDI" izi düşer ve oyun başlar (KurulumBasla). Resim yoksa eski düğme kalır. Yalnız toon'da.
    /// </summary>
    public partial class GameUI
    {
        const float DamgaIzGecikme = 0.12f, DamgaBaslaGecikme = 0.55f;

        void KsDamgaKur(VisualElement kok)
        {
            if (kok == null || kok.Q(className: "ks-damga") != null) return;
            var eski = kok.Q<Button>(className: "kurulum-basla");
            if (eski == null || eski.parent == null) return;
            var tex = Resources.Load<Texture2D>("UI/KurulumToon/form_damga");
            if (tex == null) return;
            var ust = eski.parent;
            var kart = ust.parent;

            var d = new VisualElement();
            d.AddToClassList("ks-damga");
            var yazilar = new VisualElement { pickingMode = PickingMode.Ignore };
            yazilar.AddToClassList("ks-damga-yazilar");
            d.Add(yazilar);
            U.Kalin(yazilar, Dil.L("Şirketi kur ve başla"), "ks-damga-baslik");
            U.Yazi(yazilar, Dil.L("formu damgala"), "ks-damga-ipucu");
            // "2. yuvaya kaydedilir": gizli düğmedeki yazıyı izler (o yazının rengini KurVurguBoya her an şirket rengine boyuyor)
            var yuvaYazi = U.Yazi(yazilar, kurBaslaAlt != null ? kurBaslaAlt.text : "", "ks-damga-yuva");
            yazilar.schedule.Execute(() => { if (kurBaslaAlt != null && yuvaYazi.text != kurBaslaAlt.text) yuvaYazi.text = kurBaslaAlt.text; }).Every(250);
            var resim = new VisualElement { pickingMode = PickingMode.Ignore };
            resim.AddToClassList("ks-damga-resim");
            resim.style.backgroundImage = new StyleBackground(tex);
            d.Add(resim);
            ust.Insert(ust.IndexOf(eski), d);
            eski.style.display = DisplayStyle.None;

            VisualElement iz = null;
            if (kart != null)
            {
                iz = new VisualElement { pickingMode = PickingMode.Ignore };
                iz.AddToClassList("ks-damga-iz");
                U.Kalin(iz, Dil.L("ONAYLANDI"), "ks-damga-iz-yazi");
                U.Yazi(iz, string.IsNullOrEmpty(companyName) ? "" : companyName.ToUpperInvariant(), "ks-damga-iz-ad");
                kart.Add(iz);
            }

            bool basildi = false;
            d.RegisterCallback<ClickEvent>(e =>
            {
                e.StopPropagation();
                if (basildi) return;
                basildi = true;
                resim.AddToClassList("basiliyor");
                d.schedule.Execute(() =>
                {
                    if (iz != null)
                    {
                        var ad = iz.Q<Label>(className: "ks-damga-iz-ad");
                        if (ad != null) ad.text = string.IsNullOrEmpty(companyName) ? "" : companyName.ToUpperInvariant();
                        iz.AddToClassList("gorunur");
                    }
                    resim.RemoveFromClassList("basiliyor");
                }).StartingIn((long)(DamgaIzGecikme * 1000f));
                d.schedule.Execute(KurulumBasla).StartingIn((long)(DamgaBaslaGecikme * 1000f));
            });
        }
    }
}
