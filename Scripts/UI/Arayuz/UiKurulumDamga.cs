using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u269–u270: toon Kurulum ekranında "Şirketi Kur ve Başla" düğmesinin yerine masadaki 3B lastik damga (Blender render:
    /// Resources/UI/KurulumToon/form_istampa.png ve form_damga.png, aynı kadraj, üst üste; Tools/Blender/kurulum_form.py).
    /// Canlı: damga ara sıra istampada hafifçe kıpırdar, üstüne gelince kalkar ve eğilir. Tıklanınca damga istampadan kalkar,
    /// kâğıttaki boş yere gider, basar ("ONAYLANDI" izi düşer, kâğıt hafifçe sarsılır), istampaya döner ve oyun başlar
    /// (KurulumBasla). Resimler yoksa eski düğme kalır. Yalnız toon'da.
    /// </summary>
    public partial class GameUI
    {
        // basma animasyonunun evreleri (saniye, başlangıçtan): kalk, git, bas, bekle, dön
        const float DmKalk = 0.20f, DmGit = 0.46f, DmBas = 0.56f, DmBekle = 0.70f, DmDon = 0.98f, DmBasla = 1.9f;   // u271: iz okunsun diye başlama 1.05 → 1.9 sn
        const float DmKalkY = -38f, DmUzerindeY = -24f, DmEgim = -9f;

        void KsDamgaKur(VisualElement kok)
        {
            if (kok == null || kok.Q(className: "ks-damga") != null) return;
            var eski = kok.Q<Button>(className: "kurulum-basla");
            if (eski == null || eski.parent == null) return;
            var tDamga = Resources.Load<Texture2D>("UI/KurulumToon/form_damga");
            var tIstampa = Resources.Load<Texture2D>("UI/KurulumToon/form_istampa");
            if (tDamga == null || tIstampa == null) return;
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

            var yuva = new VisualElement();
            yuva.AddToClassList("ks-damga-resim");
            d.Add(yuva);
            var istampa = new VisualElement { pickingMode = PickingMode.Ignore };
            istampa.AddToClassList("ks-damga-katman");
            istampa.style.backgroundImage = new StyleBackground(tIstampa);
            yuva.Add(istampa);
            var damga = new VisualElement { pickingMode = PickingMode.Ignore };
            damga.AddToClassList("ks-damga-katman");
            damga.AddToClassList("ks-damga-sap");
            damga.style.backgroundImage = new StyleBackground(tDamga);
            yuva.Add(damga);
            ust.Insert(ust.IndexOf(eski), d);
            eski.style.display = DisplayStyle.None;

            VisualElement iz = null;
            Label izAd = null;
            if (kart != null)
            {
                iz = new VisualElement { pickingMode = PickingMode.Ignore };
                iz.AddToClassList("ks-damga-iz");
                U.Kalin(iz, Dil.L("ONAYLANDI"), "ks-damga-iz-yazi");
                izAd = U.Yazi(iz, "", "ks-damga-iz-ad");
                kart.Add(iz);
            }

            bool ustunde = false, basildi = false, deneme = false;
            float basT = -1f, kipir = 0f, sonraki = 3f;
            Vector2 hedef = Vector2.zero;
            float hx = 0f, hy = 0f, hr = 0f;          // üstüne gelme (yumuşak)
            d.RegisterCallback<PointerEnterEvent>(_ => ustunde = true);
            d.RegisterCallback<PointerLeaveEvent>(_ => ustunde = false);

            d.RegisterCallback<ClickEvent>(e =>
            {
                e.StopPropagation();
                if (basildi) return;
                basildi = true;
                // Editor'de Shift + tıklama: yalnız animasyon (oyun başlamaz, kayıt açılmaz; iz sonra silinir)
                deneme = Application.isEditor && e.shiftKey;
                basT = 0f;
                // hedef: izin merkezi, damganın yuvasının yerel koordinatında (lastik tabanı resmin alt üçte birinde)
                if (iz != null && iz.panel != null)
                {
                    Vector2 a = yuva.WorldToLocal(iz.worldBound.center);
                    Vector2 b = yuva.WorldToLocal(yuva.worldBound.center);
                    hedef = a - b - new Vector2(0f, yuva.layout.height * 0.16f);
                }
                else hedef = new Vector2(-160f, 0f);
                if (izAd != null) izAd.text = string.IsNullOrEmpty(companyName) ? "" : companyName.ToUpperInvariant();
            });

            float onceki = Time.unscaledTime;
            d.schedule.Execute(() =>
            {
                float simdi = Time.unscaledTime, dt = Mathf.Clamp(simdi - onceki, 0f, 0.1f);
                onceki = simdi;
                float x = 0f, y = 0f, r = 0f, s = 1f;
                if (basT >= 0f)
                {
                    basT += dt;
                    float t = basT;
                    // u272: iz, damga kâğıda değdiği an (bu karede ya da önceki karelerden birinde geçildiyse hemen) düşer. Önceden
                    // yalnız basma evresinin son %15'inde (15 ms) bakılıyordu: 16 ms'lik adımda çoğu zaman o an hiç yakalanmıyordu
                    if (t >= DmBas - 0.015f && iz != null && !iz.ClassListContains("gorunur"))
                    {
                        iz.AddToClassList("gorunur");
                        if (kart != null) kart.AddToClassList("ks-damga-sarsil");
                    }
                    if (t < DmKalk)
                    {
                        float k = Yumusak(t / DmKalk);
                        y = Mathf.Lerp(hy, DmKalkY, k); r = Mathf.Lerp(hr, DmEgim, k); x = hx * (1f - k);
                    }
                    else if (t < DmGit)
                    {
                        float k = Yumusak((t - DmKalk) / (DmGit - DmKalk));
                        x = hedef.x * k; y = Mathf.Lerp(DmKalkY, hedef.y + DmUzerindeY, k) - Mathf.Sin(k * Mathf.PI) * 18f;
                        r = Mathf.Lerp(DmEgim, 4f, k);
                    }
                    else if (t < DmBas)
                    {
                        float k = (t - DmGit) / (DmBas - DmGit);
                        k = k * k;                                   // hızlanarak iner
                        x = hedef.x; y = Mathf.Lerp(hedef.y + DmUzerindeY, hedef.y, k); r = Mathf.Lerp(4f, 0f, k);
                        s = Mathf.Lerp(1f, 0.93f, k);
                    }
                    else if (t < DmBekle)
                    {
                        float k = (t - DmBas) / (DmBekle - DmBas);
                        x = hedef.x; y = hedef.y + Mathf.Sin(k * Mathf.PI) * 1.5f; s = Mathf.Lerp(0.93f, 0.97f, k);
                        if (kart != null && k > 0.4f) kart.RemoveFromClassList("ks-damga-sarsil");
                    }
                    else if (t < DmDon)
                    {
                        float k = Yumusak((t - DmBekle) / (DmDon - DmBekle));
                        x = hedef.x * (1f - k); y = Mathf.Lerp(hedef.y, 0f, k) - Mathf.Sin(k * Mathf.PI) * 30f;
                        r = Mathf.Sin(k * Mathf.PI) * -6f; s = Mathf.Lerp(0.97f, 1f, k);
                    }
                    else if (basT - dt < DmBasla && basT >= DmBasla)
                    {
                        if (!deneme) KurulumBasla();
                        else
                        {
                            basT = -1f; basildi = false;
                            if (iz != null) iz.RemoveFromClassList("gorunur");
                        }
                    }
                }
                else
                {
                    // üstüne gelince kalkar ve eğilir; boşta arada bir istampada kıpırdar (mürekkebe batırır gibi)
                    float hedefY = ustunde ? -12f : 0f, hedefR = ustunde ? -5f : 0f;
                    float a = 1f - Mathf.Exp(-dt * 14f);
                    hy += (hedefY - hy) * a; hr += (hedefR - hr) * a; hx += (0f - hx) * a;
                    sonraki -= dt;
                    if (!ustunde && sonraki <= 0f) { kipir = 0.45f; sonraki = Random.Range(3.5f, 6.5f); }
                    float ky = 0f, kr = 0f;
                    if (kipir > 0f)
                    {
                        kipir -= dt;
                        float k = 1f - Mathf.Clamp01(kipir / 0.45f);
                        ky = -Mathf.Sin(k * Mathf.PI) * 6f;                  // hafif kalkıp istampaya bastırır
                        kr = Mathf.Sin(k * Mathf.PI * 2f) * 2.5f;
                    }
                    x = hx; y = hy + ky; r = hr + kr;
                }
                damga.style.translate = new Translate(x, y);
                damga.style.rotate = new Rotate(new Angle(r, AngleUnit.Degree));
                damga.style.scale = new Scale(new Vector3(s, s, 1f));
            }).Every(16);
        }

        static float Yumusak(float k)
        {
            k = Mathf.Clamp01(k);
            return k * k * (3f - 2f * k);
        }
    }
}
