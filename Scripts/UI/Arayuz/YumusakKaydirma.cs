using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u280: fare tekerleği ve dokunmatik yüzeyle yumuşak kaydırma (bütün ScrollView'ler). Unity'nin ScrollView'i tekerleği
    /// anında ve "delta × 18 px" olarak uygular: Mac'te ivmeli fare ve dokunmatik yüzey büyük delta verdiği için sayfa
    /// zıplıyordu. Burada panel köküne bir kez bağlanılır (Bagla): tekerlek olayı ScrollView'e ulaşmadan yakalanır, adım
    /// sınırlanır, hedef birikir ve her karede hedefe üstel olarak yaklaşılır. Kaydırma çubuğu sürüklenir ya da kod
    /// kaydırmayı değiştirirse (ör. pencere açılınca başa dönme) o kaydırıcının animasyonu bırakılır.
    /// İç içe kaydırıcılarda en içteki, o yöne gidebilen kaydırıcı kayar; gidemiyorsa dıştaki.
    /// Kendi tekerlek davranışı olan öğeler "tekerlek-kendi" sınıfını alırsa dokunulmaz.
    /// </summary>
    public static class YumusakKaydirma
    {
        const float Adim = 14f;           // tekerlek deltası başına piksel (× oyuncu çarpanı)
        const float OlayBasinaEnFazla = 90f;   // tek olayda en fazla: ivmeli fare / dokunmatik yüzey patlamaları
        const float OndeEnFazla = 0.8f;   // hedef, görünen yüksekliğin en fazla bu katı kadar önde olabilir
        const float Yaklasma = 15f;       // 1/sn: büyük = daha çabuk oturur

        const string Anahtar = "KuryeTycoon.KaydirmaHizi";
        static float carpan = -1f;

        /// <summary>Ayarlar > Arayüz > Kaydırma hızı (×0,5 – ×2).</summary>
        public static float HizCarpani
        {
            get { if (carpan < 0f) carpan = Mathf.Clamp(PlayerPrefs.GetFloat(Anahtar, 1f), 0.5f, 2f); return carpan; }
            set { carpan = Mathf.Clamp(value, 0.5f, 2f); PlayerPrefs.SetFloat(Anahtar, carpan); }
        }

        class Durum
        {
            public ScrollView sv;
            public float hedef, son;
        }

        static readonly List<Durum> aktif = new List<Durum>();
        static readonly HashSet<VisualElement> bagli = new HashSet<VisualElement>();

        /// <summary>Bir panel köküne bağlar (UIDocument.rootVisualElement). Aynı köke ikinci kez bağlanmaz.</summary>
        public static void Bagla(VisualElement kok)
        {
            if (kok == null || !bagli.Add(kok)) return;
            kok.RegisterCallback<WheelEvent>(Tekerlek, TrickleDown.TrickleDown);
            kok.schedule.Execute(Ilerle).Every(0);
        }

        static void Tekerlek(WheelEvent e)
        {
            float dy = e.delta.y;
            if (Mathf.Abs(dy) < 0.0001f) return;
            var sv = Bul(e.target as VisualElement, dy);
            if (sv == null) return;   // kayacak kaydırıcı yok: olay olduğu gibi devam etsin

            float max = EnFazla(sv);
            float simdi = sv.scrollOffset.y;
            Durum d = null;
            foreach (var x in aktif) if (x.sv == sv) { d = x; break; }
            float baz = d != null ? d.hedef : simdi;
            float px = Mathf.Clamp(dy * Adim * HizCarpani, -OlayBasinaEnFazla, OlayBasinaEnFazla);
            float onde = Mathf.Max(60f, sv.contentViewport.layout.height * OndeEnFazla);
            float hedef = Mathf.Clamp(Mathf.Clamp(baz + px, simdi - onde, simdi + onde), 0f, max);
            if (d == null) { d = new Durum { sv = sv, son = simdi }; aktif.Add(d); }
            d.hedef = hedef;
            e.StopPropagation();   // ScrollView'in kendi (anlık) kaydırması çalışmasın
        }

        /// <summary>Hedefin üstündeki, dy yönünde gidebilen ilk dikey kaydırıcı.</summary>
        static ScrollView Bul(VisualElement e, float dy)
        {
            for (var x = e; x != null; x = x.hierarchy.parent)
            {
                if (x.ClassListContains("tekerlek-kendi")) return null;
                if (!(x is ScrollView sv) || sv.mode == ScrollViewMode.Horizontal) continue;
                float max = EnFazla(sv);
                if (max <= 0.5f) continue;
                float y = HedefYa(sv);
                if (dy > 0f ? y < max - 0.5f : y > 0.5f) return sv;
            }
            return null;
        }

        static float HedefYa(ScrollView sv)
        {
            foreach (var x in aktif) if (x.sv == sv) return x.hedef;
            return sv.scrollOffset.y;
        }

        static float EnFazla(ScrollView sv) =>
            Mathf.Max(0f, sv.contentContainer.layout.height - sv.contentViewport.layout.height);

        static void Ilerle()
        {
            if (aktif.Count == 0) return;
            float k = 1f - Mathf.Exp(-Time.unscaledDeltaTime * Yaklasma);
            for (int i = aktif.Count - 1; i >= 0; i--)
            {
                var d = aktif[i];
                var sv = d.sv;
                if (sv == null || sv.panel == null || Mathf.Abs(sv.scrollOffset.y - d.son) > 1f)
                {
                    aktif.RemoveAt(i);   // kapandı ya da çubuk / kod kaydırdı: animasyonu bırak
                    continue;
                }
                float hedef = Mathf.Clamp(d.hedef, 0f, EnFazla(sv));
                float y = Mathf.Lerp(sv.scrollOffset.y, hedef, k);
                bool bitti = Mathf.Abs(hedef - y) < 0.5f;
                if (bitti) y = hedef;
                sv.scrollOffset = new Vector2(sv.scrollOffset.x, y);
                d.son = sv.scrollOffset.y;
                if (bitti) aktif.RemoveAt(i);
            }
        }
    }
}
