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
        public const float KaynamaHizi = 8f;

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
                new FilterParameterDeclaration { interpolationDefaultValue = new FilterParameter(0f) },
            };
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
                        new ParameterBinding { index = 4, name = "_GeceTon" },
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
            f.AddParameter(new FilterParameter(Guc[s]));
            f.AddParameter(new FilterParameter(Gren[s]));
            f.AddParameter(new FilterParameter((float)(tohum % 997)));
            f.AddParameter(new FilterParameter(Duz[s]));
            f.AddParameter(new FilterParameter(Gece[s]));
            return new List<FilterFunction> { f };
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
            if (!FircaFiltre.Acik)
            {
                if (amfTakili) { amgTuval.style.filter = StyleKeyword.Null; amfTakili = false; }
                return;
            }
            if (amfTakili && simdi < amfSonraki) return;
            amfSonraki = simdi + 1f / FircaFiltre.KaynamaHizi;
            amfTohum++;
            var liste = FircaFiltre.Liste(amfTohum);
            if (liste == null) { if (amfTakili) { amgTuval.style.filter = StyleKeyword.Null; amfTakili = false; } return; }
            amgTuval.style.filter = new StyleList<FilterFunction>(liste);
            amfTakili = true;
        }
    }
}
