using System.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Markanın çalışırken çizilen iki dokusu: 3D kuryenin çantasındaki ve montundaki "SirketLogo" / "SirketAd" malzemeleri
    /// bunları alır (Tools/Blender/varlik_uretici.py'deki levhalar; bağlama: <see cref="Bagla"/>).
    ///  • <see cref="Logo"/>: kare; ikincil renk zeminde üstte arma (UiArma), altında şirketin adı.
    ///  • <see cref="Ad"/>: 4:1 şerit; ana renk zeminde solda küçük arma, yanında ikincil renkle şirketin adı.
    /// Nasıl: görünmez iki UIDocument, PanelSettings.targetTexture ile ara dokuya çizilir (oyunun teması ve yazı tipiyle);
    /// birkaç kare sonra ara doku mipmap'li son dokuya kopyalanır ve belgeler kapatılır (her karede çizim yok).
    /// Son dokular hep aynı nesnedir: şirket değişince (CompanyProfile.Surum ya da ad / renk / arma) içleri yeniden çizilir,
    /// var olan kuryelerin malzemeleri kendiliğinden güncellenir. Sahneye bir şey yazılmaz.
    /// </summary>
    public class MarkaDokusu : MonoBehaviour
    {
        public const string LogoMalzemesi = "SirketLogo", AdMalzemesi = "SirketAd";   // dil:yok
        /// <summary>Doku boyları (piksel). Düzen bunun yarısı ölçüde kurulur (Olcek = 2): yazı keskin kalır.</summary>
        public const int LogoBoy = 512, AdEn = 1024, AdBoy = 256;
        const float Olcek = 2f;
        // Düzen ölçüleri (panel birimi = piksel / Olcek)
        const float LogoArma = 150f, LogoYaziEn = 236f, LogoYaziBoy = 58f, LogoYaziEnBuyuk = 44f, LogoYaziEnKucuk = 14f;
        const float AdArma = 92f, AdKenar = 20f, AdBosluk = 14f, AdYaziEnBuyuk = 60f, AdYaziEnKucuk = 18f;
        const float AdYaziEn = AdEn / Olcek - 2f * AdKenar - AdArma - AdBosluk;
        /// <summary>Doku modelde baş aşağı çıkarsa (platforma göre) true yap: son dokuya kopyalarken dikeyde çevrilir.</summary>
        public static bool DikeyCevir = false;
        /// <summary>Arma ve yazı kuralları için stil dosyaları (Resources; bulunmayan atlanır).</summary>
        static readonly string[] StilDosyalari = { "UI/Arayuz/Kurye", "UI/Arayuz/Arma" };   // dil:yok

        static MarkaDokusu I;
        static RenderTexture logo, ad;

        /// <summary>Kare marka dokusu (arma + ad). Grafik yoksa (toplu test) null.</summary>
        public static RenderTexture Logo { get { Hazirla(); return logo; } }
        /// <summary>4:1 ad şeridi (küçük arma + ad). Grafik yoksa null.</summary>
        public static RenderTexture Ad { get { Hazirla(); return ad; } }

        RenderTexture logoAra, adAra;
        PanelSettings logoPanel, adPanel;
        UIDocument logoBelge, adBelge;
        Label logoYazi, adYazi;
        Coroutine cizim;
        int cizilenImza;
        bool cizildi, hataYazildi;
        float imzaZamani;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            I = null;
            logo = ad = null;
        }

        /// <summary>Malzeme marka levhası mı (adı SirketLogo / SirketAd ile başlar)?</summary>
        public static bool MarkaMi(Material m)
        {
            return m != null && (m.name.StartsWith(LogoMalzemesi) || m.name.StartsWith(AdMalzemesi));
        }

        /// <summary>
        /// Malzeme marka levhasıysa dokusunu takar, rengini beyaz yapar ve true döner (değilse dokunmaz, false).
        /// Malzeme çağıranın kendi kopyası olmalı (r.materials ya da new Material): paylaşılan malzeme dosyası değişmesin.
        /// </summary>
        public static bool Bagla(Material m)
        {
            if (!MarkaMi(m)) return false;
            bool logoMu = m.name.StartsWith(LogoMalzemesi);
            Texture doku = logoMu ? Logo : Ad;
            Color renk = Color.white;
            if (doku == null) renk = logoMu ? CompanyProfile.Secondary : CompanyProfile.Primary;   // grafik yok: düz renk
            else if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", doku);   // dil:yok
            else if (m.HasProperty("_MainTex")) m.SetTexture("_MainTex", doku);   // dil:yok
            renk.a = 1f;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", renk);   // dil:yok
            else if (m.HasProperty("_Color")) m.SetColor("_Color", renk);   // dil:yok
            return true;
        }

        static void Hazirla()
        {
            if (I != null || !Application.isPlaying) return;
            if (SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null) return;   // toplu test (-nographics): doku yok
            var go = new GameObject("Marka dokusu (UI Toolkit)");   // dil:yok
            DontDestroyOnLoad(go);
            I = go.AddComponent<MarkaDokusu>();
            I.Kur();
        }

        void Kur()
        {
            logo = DokuYap("Marka logo", LogoBoy, LogoBoy, true);   // dil:yok
            ad = DokuYap("Marka ad", AdEn, AdBoy, true);   // dil:yok
            logoAra = DokuYap("Marka logo (ara)", LogoBoy, LogoBoy, false);   // dil:yok
            adAra = DokuYap("Marka ad (ara)", AdEn, AdBoy, false);   // dil:yok
            // İlk çizim birkaç kare sürer: o zamana kadar düz renk (logo ikincil, ad ana renk zeminde)
            Temizle(logo, CompanyProfile.Secondary);
            Temizle(ad, CompanyProfile.Primary);
            logoBelge = BelgeYap("Marka logo belgesi", logoAra, out logoPanel);   // dil:yok
            adBelge = BelgeYap("Marka ad belgesi", adAra, out adPanel);   // dil:yok
            Yenile();
        }

        static RenderTexture DokuYap(string adi, int en, int boy, bool son)
        {
            // Ara doku: UI Toolkit yuvarlak köşe kırpması için şablon (stencil) ister → 24 bit derinlik. Son doku: mipmap'li, derinliksiz.
            var rt = new RenderTexture(en, boy, son ? 0 : 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default)
            {
                name = adi,
                hideFlags = HideFlags.DontSave,
                useMipMap = son,
                autoGenerateMips = false,
                filterMode = son ? FilterMode.Trilinear : FilterMode.Bilinear,
                anisoLevel = son ? 8 : 0,
                wrapMode = TextureWrapMode.Clamp,
            };
            rt.Create();
            return rt;
        }

        static void Temizle(RenderTexture rt, Color renk)
        {
            renk.a = 1f;
            var once = RenderTexture.active;
            RenderTexture.active = rt;
            GL.Clear(true, true, QualitySettings.activeColorSpace == ColorSpace.Linear ? renk.linear : renk);
            RenderTexture.active = once;
            if (rt.useMipMap) rt.GenerateMips();
        }

        UIDocument BelgeYap(string adi, RenderTexture hedef, out PanelSettings panel)
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            panel.name = adi;
            panel.hideFlags = HideFlags.DontSave;
            panel.scaleMode = PanelScaleMode.ConstantPixelSize;
            panel.scale = Olcek;
            panel.sortingOrder = -1000;
            panel.clearColor = true;
            panel.colorClearValue = Color.black;
            panel.targetTexture = hedef;
            // Dokuya çizilen panel ekrandaki fareyi görmesin (yoksa ekranın köşesindeki tıklamaları kendi üstüne alabilir)
            panel.SetScreenToPanelSpaceFunction(_ => new Vector2(float.NaN, float.NaN));
            var tema = Resources.Load<ThemeStyleSheet>("UI/Arayuz/Tema");   // dil:yok
            if (tema != null) panel.themeStyleSheet = tema;

            var go = new GameObject(adi);
            go.SetActive(false);   // yalnız çizerken açık
            go.transform.SetParent(transform, false);
            var belge = go.AddComponent<UIDocument>();
            belge.panelSettings = panel;
            return belge;
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            Birak(ref logoAra);
            Birak(ref adAra);
            if (logoPanel != null) Destroy(logoPanel);
            if (adPanel != null) Destroy(adPanel);
            if (I == null)
            {
                Birak(ref logo);
                Birak(ref ad);
            }
        }

        static void Birak(ref RenderTexture rt)
        {
            if (rt == null) return;
            rt.Release();
            Destroy(rt);
            rt = null;
        }

        // ------------------------------------------------------------------ ne zaman yeniden çizilir

        /// <summary>Şirketin görünen her şeyi: Surum (İş 1'in Degisti çağrıları) + ad, renkler, arma (çağrı unutulsa da yakalansın).</summary>
        static int Imza()
        {
            unchecked
            {
                int h = CompanyProfile.Surum;
                h = h * 31 + (CompanyProfile.Name ?? "").GetHashCode();
                h = h * 31 + CompanyProfile.Primary.GetHashCode();
                h = h * 31 + CompanyProfile.Secondary.GetHashCode();
                h = h * 31 + CompanyProfile.ArmaSimge;
                h = h * 31 + CompanyProfile.ArmaDesen;
                h = h * 31 + CompanyProfile.ArmaSekil;
                h = h * 31 + CompanyProfile.ArmaRenk.GetHashCode();
                h = h * 31 + CompanyProfile.ArmaZeminRenk.GetHashCode();
                h = h * 31 + CompanyProfile.ArmaDesenRenk.GetHashCode();
                return h;
            }
        }

        void Update()
        {
            if (logo == null || ad == null) return;
            // Doku belleği düştüyse (ekran kartı sıfırlandı) yeniden çiz
            bool kayip = cizildi && cizim == null && (!logo.IsCreated() || !ad.IsCreated());
            if (!kayip && Time.unscaledTime < imzaZamani) return;
            imzaZamani = Time.unscaledTime + 0.25f;
            if (kayip || !cizildi || Imza() != cizilenImza) Yenile();
        }

        void Yenile()
        {
            if (cizim != null) StopCoroutine(cizim);
            cizilenImza = Imza();
            cizildi = true;
            cizim = StartCoroutine(Ciz());
        }

        IEnumerator Ciz()
        {
            // UIDocument her açılışta kökünü yeniden kurar: kapat-aç ile temiz kök
            logoBelge.gameObject.SetActive(false);
            adBelge.gameObject.SetActive(false);
            logoBelge.gameObject.SetActive(true);
            adBelge.gameObject.SetActive(true);
            for (int i = 0; i < 5 && (logoBelge.rootVisualElement == null || adBelge.rootVisualElement == null); i++) yield return null;
            var lk = logoBelge.rootVisualElement;
            var ak = adBelge.rootVisualElement;
            if (lk == null || ak == null) { Kapat(); yield break; }

            logoYazi = adYazi = null;
            try
            {
                var v = ArmaVeri.Simdiki;
                LogoKur(lk, v);
                AdKur(ak, v);
            }
            catch (System.Exception ex)
            {
                // Çizim kurulamadıysa düz renkte kalsın, oyun durmasın (her oyunda bir kez yazılır)
                if (!hataYazildi) Debug.LogError($"Marka dokusu çizilemedi: {ex.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
                hataYazildi = true;
                Temizle(logo, CompanyProfile.Secondary);
                Temizle(ad, CompanyProfile.Primary);
                Kapat();
                yield break;
            }

            // 1) düzen ve stil otursun, 2) ad sığacak boya getirilir, 3) arma harfi kendi boyunu ayarlar (GeometryChangedEvent),
            // 4) panel ara dokuya çizilir; bir sonraki karede son dokuya kopyalanır. İkinci kopya: geç oturan düzen için.
            yield return null;
            yield return null;
            Sigdir(logoYazi, LogoYaziEn, LogoYaziEnKucuk, LogoYaziEnBuyuk);
            Sigdir(adYazi, AdYaziEn, AdYaziEnKucuk, AdYaziEnBuyuk);
            yield return null;
            yield return null;
            yield return null;
            Aktar();
            for (int i = 0; i < 8; i++) yield return null;
            Aktar();
            Kapat();
        }

        void Kapat()
        {
            if (logoBelge != null) logoBelge.gameObject.SetActive(false);
            if (adBelge != null) adBelge.gameObject.SetActive(false);
            logoYazi = adYazi = null;
            cizim = null;
        }

        void Aktar()
        {
            var once = RenderTexture.active;
            Kopyala(logoAra, logo);
            Kopyala(adAra, ad);
            RenderTexture.active = once;
        }

        static void Kopyala(RenderTexture kaynak, RenderTexture hedef)
        {
            if (DikeyCevir) Graphics.Blit(kaynak, hedef, new Vector2(1f, -1f), new Vector2(0f, 1f));
            else Graphics.Blit(kaynak, hedef);
            hedef.GenerateMips();
        }

        // ------------------------------------------------------------------ çizim (UI Toolkit)

        static void KokHazirla(VisualElement kok)
        {
            kok.pickingMode = PickingMode.Ignore;
            foreach (var yol in StilDosyalari)
            {
                var uss = Resources.Load<StyleSheet>(yol);
                if (uss != null) kok.styleSheets.Add(uss);
            }
            kok.style.position = Position.Absolute;
            kok.style.left = 0; kok.style.top = 0; kok.style.right = 0; kok.style.bottom = 0;
            var font = UITheme.UIFont;
            if (font != null) kok.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(font));
        }

        /// <summary>Bütün dokuyu kaplayan düz zemin (içindekiler ortalanır).</summary>
        static VisualElement Zemin(VisualElement kok, Color renk, FlexDirection yon)
        {
            var z = new VisualElement { pickingMode = PickingMode.Ignore };
            z.style.position = Position.Absolute;
            z.style.left = 0; z.style.top = 0; z.style.right = 0; z.style.bottom = 0;
            renk.a = 1f;
            z.style.backgroundColor = renk;
            z.style.flexDirection = yon;
            z.style.alignItems = Align.Center;
            z.style.justifyContent = Justify.Center;
            z.style.overflow = Overflow.Hidden;
            kok.Add(z);
            return z;
        }

        /// <summary>Sabit boyda kutunun içinde arma (UiArma kendi boyunu dışarıdan alır).</summary>
        static void ArmaKoy(VisualElement ust, float boy, ArmaVeri v)
        {
            var kutu = new VisualElement { pickingMode = PickingMode.Ignore };
            kutu.style.width = boy; kutu.style.height = boy;
            kutu.style.flexShrink = 0;
            ust.Add(kutu);
            var arma = UiArma.Kur(kutu);
            arma.style.width = boy; arma.style.height = boy;
            UiArma.Boya(arma, v);
        }

        /// <summary>Tek satır kalın ad; boyu harf sayısından kestirilir, düzen oturunca Sigdir ölçüp düzeltir.</summary>
        static Label AdYazisi(VisualElement ust, string metin, Color renk, float en, float boy, float enKucuk, float enBuyuk)
        {
            var l = new Label(metin) { pickingMode = PickingMode.Ignore };
            U.Kalinlastir(l);
            renk.a = 1f;
            l.style.color = renk;
            l.style.width = en; l.style.height = boy;
            l.style.flexShrink = 0;
            l.style.marginLeft = 0; l.style.marginRight = 0; l.style.marginTop = 0; l.style.marginBottom = 0;
            l.style.paddingLeft = 0; l.style.paddingRight = 0; l.style.paddingTop = 0; l.style.paddingBottom = 0;
            l.style.whiteSpace = WhiteSpace.NoWrap;
            l.style.overflow = Overflow.Hidden;
            l.style.textOverflow = TextOverflow.Ellipsis;
            l.style.unityTextAlign = TextAnchor.MiddleCenter;
            l.style.fontSize = Mathf.Clamp(en / (Mathf.Max(1, metin.Length) * 0.6f), enKucuk, enBuyuk);
            ust.Add(l);
            return l;
        }

        void LogoKur(VisualElement kok, ArmaVeri v)
        {
            KokHazirla(kok);
            var zemin = Zemin(kok, v.ikincil, FlexDirection.Column);
            ArmaKoy(zemin, LogoArma, v);
            string metin = Metin(v);
            if (metin.Length == 0) return;
            logoYazi = AdYazisi(zemin, metin, Okunur(v.ana, v.ikincil), LogoYaziEn, LogoYaziBoy, LogoYaziEnKucuk, LogoYaziEnBuyuk);
            logoYazi.style.marginTop = 8;
        }

        void AdKur(VisualElement kok, ArmaVeri v)
        {
            KokHazirla(kok);
            var zemin = Zemin(kok, v.ana, FlexDirection.Row);
            ArmaKoy(zemin, AdArma, v);
            string metin = Metin(v);
            if (metin.Length == 0) return;
            adYazi = AdYazisi(zemin, metin, Okunur(v.ikincil, v.ana), AdYaziEn, AdBoy / Olcek, AdYaziEnKucuk, AdYaziEnBuyuk);
            adYazi.style.marginLeft = AdBosluk;
        }

        static string Metin(ArmaVeri v) => string.IsNullOrWhiteSpace(v.ad) ? "" : v.ad.Trim();

        /// <summary>Yazının gerçek enini ölçer ve tek satıra sığacak (ya da izin verilen en büyük) boya getirir.</summary>
        static void Sigdir(Label l, float en, float enKucuk, float enBuyuk)
        {
            if (l == null || l.panel == null || string.IsNullOrEmpty(l.text)) return;
            float boy = l.resolvedStyle.fontSize;
            if (boy <= 0f) return;
            Vector2 olcu = l.MeasureTextSize(l.text, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined);
            if (float.IsNaN(olcu.x) || olcu.x < 1f) return;
            l.style.fontSize = Mathf.Clamp(boy * en / olcu.x * 0.96f, enKucuk, enBuyuk);
        }

        static float Parlaklik(Color c) => 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;

        /// <summary>Yazı rengi zeminde okunuyorsa kendisi; iki renk birbirine yakınsa zemine göre koyu ya da açık.</summary>
        static Color Okunur(Color yazi, Color zemin)
        {
            if (Mathf.Abs(Parlaklik(yazi) - Parlaklik(zemin)) >= 0.25f) return yazi;
            return Parlaklik(zemin) > 0.55f ? new Color(0.12f, 0.10f, 0.09f) : new Color(0.97f, 0.95f, 0.90f);
        }
    }
}
