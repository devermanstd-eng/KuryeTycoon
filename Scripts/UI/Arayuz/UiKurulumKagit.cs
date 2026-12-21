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
            if (ksEvrak) { KsEvrakKur(kok); return; }   // evrak görünümü (UiKurulumEvrak.cs): pano / kıskaç yerine kâğıtlar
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
                // u271: dış form hiç kaymaz (tekerlek, odak, sürükleme ne olursa olsun)
                dis.contentContainer.style.overflow = Overflow.Hidden;
                dis.verticalScroller.valueChanged += _ => { if (dis.scrollOffset.y != 0f) dis.scrollOffset = Vector2.zero; };
                dis.RegisterCallback<WheelEvent>(e => { e.StopPropagation(); dis.schedule.Execute(() => dis.scrollOffset = Vector2.zero); }, TrickleDown.NoTrickleDown);
            }
            kok.Query(className: "kurulum-sutun").ForEach(kart =>
            {
                if (kart.Q(className: "ks-kart-kaydir") != null) return;
                var ic = new ScrollView(ScrollViewMode.Vertical);
                ic.AddToClassList("kaydir");
                ic.AddToClassList("ks-kart-kaydir");
                ic.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                ic.verticalScrollerVisibility = ScrollerVisibility.Hidden;   // u269: çubuk yok (tekerlekle kayar)
                // u271: panonun başlığı ("Şirketin", "Oyun") yerinde kalır; yalnız altındakiler kayar
                var cocuklar = new System.Collections.Generic.List<VisualElement>();
                VisualElement baslik = null;
                foreach (var c in kart.Children())
                {
                    if (c.ClassListContains("ks-klips")) continue;
                    if (baslik == null && cocuklar.Count == 0 && c.ClassListContains("kurulum-kutu-baslik")) { baslik = c; continue; }
                    cocuklar.Add(c);
                }
                foreach (var c in cocuklar) ic.Add(c);      // Add eski ebeveynden çıkarır
                kart.Insert(baslik != null ? 1 : 0, ic);
                // tekerlek içte kalır: içerik sonuna gelince dıştaki form (iki pano) kaymasın
                ic.RegisterCallback<WheelEvent>(e => e.StopPropagation());
                ic.mouseWheelScrollSize = 40f;
                KsKaydirIsaret(kart, ic);
            });
        }

        // u270: kâğıdın içinde kayan içerik kenarda kesik durmasın: üstte / altta kâğıt rengine solan şerit ve devamı olan yönde
        // küçük basılı ok (tıklanınca bir sayfa kaydırır). Ok yalnız o yönde içerik varsa görünür.
        static Texture2D ksSolma;

        static Texture2D KsSolmaDoku()
        {
            if (ksSolma != null) return ksSolma;
            const int n = 32;
            ksSolma = new Texture2D(1, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var kagit = KsEvrakAcik ? KsEvrakKagitRenk : new Color(211f / 255f, 195f / 255f, 171f / 255f);   // evrak: kâğıdın düz orta rengi
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);              // 0 alt (dokunun alt satırı) → 1 üst
                kagit.a = Mathf.SmoothStep(0f, 1f, 1f - t);
                ksSolma.SetPixel(0, i, kagit);
            }
            ksSolma.Apply();
            return ksSolma;
        }

        static void KsKaydirIsaret(VisualElement kart, ScrollView ic)
        {
            var doku = KsSolmaDoku();
            var alt = new VisualElement { pickingMode = PickingMode.Ignore };
            alt.AddToClassList("ks-kaydir-solma");
            alt.AddToClassList("alt");
            alt.style.backgroundImage = new StyleBackground(doku);           // alt kenarda koyu (kâğıt rengi), yukarı saydam
            var ust = new VisualElement { pickingMode = PickingMode.Ignore };
            ust.AddToClassList("ks-kaydir-solma");
            ust.AddToClassList("ust");
            ust.style.backgroundImage = new StyleBackground(doku);
            ust.style.scale = new Scale(new Vector3(1f, -1f, 1f));          // aynı doku ters
            var okAlt = new Label(Dil.L("▼ devamı"));
            okAlt.AddToClassList("ks-kaydir-ok");
            okAlt.AddToClassList("alt");
            var okUst = new Label("▲");
            okUst.AddToClassList("ks-kaydir-ok");
            okUst.AddToClassList("ust");
            foreach (var e in new[] { alt, ust }) kart.Add(e);
            foreach (var e in new[] { okAlt, okUst }) kart.Add(e);
            okAlt.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); KsKaydirSayfa(ic, 1f); });
            okUst.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); KsKaydirSayfa(ic, -1f); });

            System.Action guncelle = () =>
            {
                float en = Mathf.Max(0f, ic.contentContainer.layout.height - ic.contentViewport.layout.height);
                float y = ic.scrollOffset.y;
                bool asagi = en > 2f && y < en - 2f, yukari = en > 2f && y > 2f;
                alt.style.opacity = asagi ? 1f : 0f;
                okAlt.style.display = asagi ? DisplayStyle.Flex : DisplayStyle.None;
                ust.style.opacity = yukari ? 1f : 0f;
                okUst.style.display = yukari ? DisplayStyle.Flex : DisplayStyle.None;
            };
            ic.verticalScroller.valueChanged += _ => guncelle();
            ic.contentContainer.RegisterCallback<GeometryChangedEvent>(_ => guncelle());
            ic.contentViewport.RegisterCallback<GeometryChangedEvent>(_ => guncelle());
            ic.schedule.Execute(guncelle).Every(300);
        }

        static void KsKaydirSayfa(ScrollView ic, float yon)
        {
            float en = Mathf.Max(0f, ic.contentContainer.layout.height - ic.contentViewport.layout.height);
            float y = Mathf.Clamp(ic.scrollOffset.y + yon * ic.contentViewport.layout.height * 0.8f, 0f, en);
            ic.scrollOffset = new Vector2(0f, y);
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
