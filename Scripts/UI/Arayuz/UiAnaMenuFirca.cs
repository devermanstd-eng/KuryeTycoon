using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Fırça filtresi (deneme, u245): ana menü garajının tuvaline UI Toolkit özel filtresi olarak "elle boyanmış" görünüm
    /// verir: fırça gibi kaynayan kenarlar, düz boya lekeleri, ince gren, gölgede lacivert ton (Resources/Gorsel/FircaFiltre.shader).
    /// Açık / kapalı ve şiddet PlayerPrefs'te (ayar, kayıt değil); editörde Kurye Tycoon > Deneme: Fırça efekti menüsünden
    /// değiştirilir. Kapalıyken garaj eskisinin aynısıdır (filtre hiç takılmaz).
    /// </summary>
    public static class FircaFiltre
    {
        public const string AcikAnahtar = "KuryeTycoon.FircaEfekti";
        public const string SiddetAnahtar = "KuryeTycoon.FircaSiddet";

        /// <summary>Saniyedeki kaynama adımı (kenarların değişme sıklığı; elle çizilmiş animasyon gibi "ikişerli" his).</summary>
        public static float KaynamaHizi => AnaMenuGaraj.ToonEtkin ? 2f : 6f;   // 8'de titreşim gibi duruyordu; toon'da "titreşim çok" (14.12): saniyede 2

        public static bool Acik
        {
            get => PlayerPrefs.GetInt(AcikAnahtar, 1) == 1;
            set { PlayerPrefs.SetInt(AcikAnahtar, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        /// <summary>0 hafif, 1 orta, 2 güçlü.</summary>
        public static int Siddet
        {
            get => Mathf.Clamp(PlayerPrefs.GetInt(SiddetAnahtar, 1), 0, 2);
            set { PlayerPrefs.SetInt(SiddetAnahtar, Mathf.Clamp(value, 0, 2)); PlayerPrefs.Save(); }
        }

        // şiddete göre: kenar kaydırma (px), gren, düzleştirme adımı (px), gece tonu
        static readonly float[] Guc = { 1.8f, 3f, 4.5f };
        static readonly float[] Gren = { 0.03f, 0.05f, 0.07f };
        static readonly float[] Duz = { 1f, 1.5f, 2.2f };
        static readonly float[] Gece = { 0.2f, 0.3f, 0.4f };
        // toon render (AnaMenuGaraj.ToonEtkin): render zaten düz renkli ve gölgeleri lacivert: düzleştirme (Kuwahara) yok, gece
        // tonu daha düşük (üst üste binmesin); kenar kaydırma ve gren aynı
        static readonly float[] GeceToon = { 0.08f, 0.12f, 0.16f };
        // toon'da kenar dişleri daha ince ve gren daha az: düz render netliğini korusun ("titriyor, net değil")
        static readonly float[] GucToon = { 0.6f, 1f, 1.4f };   // ayrıntı kaybolmasın (küçük yazılar, etiketler)
        static readonly float[] GrenToon = { 0.015f, 0.025f, 0.035f };

        /// <summary>Filtre kurulurken hata çıktıysa oturumun sonuna dek kapalı (menü filtresiz çalışır).</summary>
        public static bool OturumdaKapali;

        static FilterFunctionDefinition tanim;
        static Material malzeme;
        static bool uyarildi;

        static FilterFunctionDefinition Tanim()
        {
            if (tanim != null) return tanim;
            var sh = Resources.Load<Shader>("Gorsel/FircaFiltre");
            if (sh == null || !sh.isSupported)
            {
                if (!uyarildi) { uyarildi = true; Debug.LogWarning("Kurye Tycoon: fırça filtresi yüklenemedi (Resources/Gorsel/FircaFiltre.shader); garaj filtresiz."); }
                return null;
            }
            malzeme = new Material(sh) { hideFlags = HideFlags.HideAndDontSave };
            tanim = ScriptableObject.CreateInstance<FilterFunctionDefinition>();
            tanim.hideFlags = HideFlags.HideAndDontSave;
            tanim.filterName = "firca";
            tanim.parameters = new[]
            {
                new FilterParameterDeclaration { interpolationDefaultValue = new FilterParameter(0f) },
                new FilterParameterDeclaration { interpolationDefaultValue = new FilterParameter(0f) },
                new FilterParameterDeclaration { interpolationDefaultValue = new FilterParameter(0f) },
                new FilterParameterDeclaration { interpolationDefaultValue = new FilterParameter(0f) },
            };   // UI Toolkit bir filtrede en çok 4 parametre kabul ediyor: gece tonu malzemenin kendi değeri
            tanim.passes = new[]
            {
                new PostProcessingPass
                {
                    material = malzeme,
                    passIndex = 0,
                    parameterBindings = new[]
                    {
                        new ParameterBinding { index = 0, name = "_Guc" },
                        new ParameterBinding { index = 1, name = "_Gren" },
                        new ParameterBinding { index = 2, name = "_Tohum" },
                        new ParameterBinding { index = 3, name = "_Duzlestir" },
                    }
                }
            };
            return tanim;
        }

        /// <summary>Verilen kaynama adımı için filtre listesi (null: filtre kurulamadı).</summary>
        public static List<FilterFunction> Liste(int tohum)
        {
            var t = Tanim();
            if (t == null) return null;
            int s = Siddet;
            var f = new FilterFunction(t);
            bool toonG = AnaMenuGaraj.ToonEtkin;
            f.AddParameter(new FilterParameter(toonG ? GucToon[s] : Guc[s]));
            f.AddParameter(new FilterParameter(toonG ? GrenToon[s] : Gren[s]));
            f.AddParameter(new FilterParameter((float)(tohum % 997)));
            bool toon = AnaMenuGaraj.ToonEtkin;
            f.AddParameter(new FilterParameter(toon ? 0f : Duz[s]));
            malzeme.SetFloat("_GeceTon", toon ? GeceToon[s] : Gece[s]);
            return new List<FilterFunction> { f };
        }

        // ---- diğer ekranlar için genel yardımcı (toon turu): her ekran kendi tuval öğesine çağırır
        static readonly System.Runtime.CompilerServices.ConditionalWeakTable<VisualElement, Durum> durumlar = new();
        sealed class Durum { public int tohum; public float sonraki; public bool takili; }

        /// <summary>Ekranın arka plan/tuval öğesine fırça filtresini takar ve kaynatır; her karede (ya da sık) çağrılabilir.
        /// Filtre kapalıysa ya da kurulamazsa söker. <paramref name="simdi"/>: Time.unscaledTime.</summary>
        public static void Uygula(VisualElement el, float simdi)
        {
            if (el == null) return;
            var d = durumlar.GetOrCreateValue(el);
            if (!Acik || OturumdaKapali) { Kaldir(el); return; }
            if (d.takili && simdi < d.sonraki) return;
            d.sonraki = simdi + 1f / KaynamaHizi;
            d.tohum++;
            List<FilterFunction> liste = null;
            try { liste = Liste(d.tohum); }
            catch (System.Exception ex)
            {
                Debug.LogWarning("Kurye Tycoon: fırça filtresi kurulamadı, kapatıldı: " + ex.Message);
                OturumdaKapali = true;
            }
            if (liste == null) { Kaldir(el); return; }
            el.style.filter = new StyleList<FilterFunction>(liste);
            d.takili = true;
        }

        /// <summary>Öğeden fırça filtresini söker.</summary>
        public static void Kaldir(VisualElement el)
        {
            if (el == null) return;
            if (durumlar.TryGetValue(el, out var d) && d.takili) { el.style.filter = StyleKeyword.Null; d.takili = false; }
        }
    }

    public partial class GameUI
    {
        int amfTohum;
        float amfSonraki;
        bool amfTakili;

        /// <summary>AmgCanlandir'dan (ana menü görünürken): fırça filtresini takar / söker ve kaynatır.</summary>
        void AmgFircaCanlandir(float simdi)
        {
            if (amgTuval == null) return;
            var hedef = amgFiltreKap ?? amgTuval;   // ekran boyundaki kap
            if (!FircaFiltre.Acik || FircaFiltre.OturumdaKapali)
            {
                if (amfTakili) { hedef.style.filter = StyleKeyword.Null; if (amLogoKap != null) amLogoKap.style.filter = StyleKeyword.Null; amfTakili = false; }
                return;
            }
            if (amfTakili && simdi < amfSonraki) return;
            amfSonraki = simdi + 1f / FircaFiltre.KaynamaHizi;
            amfTohum++;
            List<FilterFunction> liste = null;
            try { liste = FircaFiltre.Liste(amfTohum); }
            catch (System.Exception ex)
            {
                // deneme filtresi hiçbir zaman menüyü bozmasın: hata olursa bu oturumda kapanır
                Debug.LogWarning("Kurye Tycoon: fırça filtresi kurulamadı, kapatıldı: " + ex.Message);
                FircaFiltre.OturumdaKapali = true;
            }
            if (liste == null) { if (amfTakili) { hedef.style.filter = StyleKeyword.Null; amfTakili = false; } return; }
            hedef.style.filter = new StyleList<FilterFunction>(liste);
            // toon menüde logo da fırça kenarlı (yazılar ve düğmeler net kalır)
            if (amLogoKap != null && amMenu != null && amMenu.ClassListContains("am-toon")) amLogoKap.style.filter = new StyleList<FilterFunction>(FircaFiltre.Liste(amfTohum));
            amfTakili = true;
        }
    }
}
