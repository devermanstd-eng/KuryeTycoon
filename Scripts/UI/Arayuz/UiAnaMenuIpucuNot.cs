using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Garaj ana menüsünün sol altındaki ipucu notu (UiAnaMenuSutun.cs > AgMenuKur; görünüm AnaMenu.uss / AnaMenuToon.uss >
    /// "ag-not-"). 21.12 (Erman: "tarz olarak direkt ana sahnenin çizim ve tonlarına uygun"): not sahnedeki kâğıtlarla aynı dilde.
    /// Kâğıt ve bant dokusu Tools/ipucu_notu.py'den (Resources/UI/AnaMenu | AnaMenuToon/ipucu_not.png, ipucu_bant.png; renkler
    /// garaj.png'deki mantar pano notundan ve koli bandından örneklendi, gölge sahnenin ışığına göre sol alta gömülü).
    ///  • Yazı el yazısı (Comic Relief; dil izin veriyorsa, klasikte de): başlık kırmızı keçeli kalem, metin koyu tükenmez.
    ///  • Akşam / gece not sahneyle birlikte kararır: görünen ışık yamalarının tonu (toon: yerleşimdeki isikTon, çanta / mont
    ///    katmanlarıyla aynı, AmgKatmanTonGuncelle; klasik render'da isikTon yok: aşağıdaki ölçülmüş tablo) kâğıdın ve bandın
    ///    boyasına (çarpım) ve yazıların rengine (AmgTonla: doygunluk + çarpım) uygulanır. Yazıların asıl renkleri USS'ten,
    ///    ilk yerleşimden sonra bir kez okunur; sonra satır içi renk yazılır (USS'teki renk değişirse menü yeniden kurulunca alınır).
    ///  • u369 (Erman: "sabit bir boyuta sabit olsun; ipucunun uzunluğuna göre büyüklüğü değişiyor"): not SABİT boyda (AnaMenu.uss
    ///    > u369: 286 × 144 px; en uzun Türkçe ipucu 15,5 px el yazısıyla 4 satır, yazı alanı bu 4 satırlık yer). Metin alanın
    ///    üstünden başlar; uzun dillerde (Almanca, İspanyolca, Rusça... 5 satıra taşan) yazı boyu kademeli küçülür (AgNotSigdir).
    ///    İpucu değişince kutu hiç oynamaz; kâğıt dokusu da bu orana göre üretildi (Tools/ipucu_notu.py, gerilmez).
    /// </summary>
    public partial class GameUI
    {
        VisualElement agNotKagit, agNotBant;
        Label agNotEtiket;
        readonly List<VisualElement> agNotYazilar = new List<VisualElement>();   // rengi tonlanan: etiket, no, yazı (Label) ve süre çizgisi (zemin)
        readonly List<Color> agNotTaban = new List<Color>();
        bool agNotTabanAlindi, agNotTonYazildi;
        Vector4 agNotTon = Vector4.one;
        // u369: yazı boyu sığdırma: USS'teki asıl boy (satır içi boy yazılmadan önce okunur) ve son ölçülen metin / alan / yazı tipi
        float agNotTabanBoy;
        string agNotSigAnahtar;
        /// <summary>u369: uzun dillerde yazı bundan fazla küçülmez (asıl boyun oranı); yine sığmazsa alan kırpar (taşmaz).</summary>
        const float AgNotEnKucukOran = 0.66f;
        /// <summary>u398: sahnenin akşam / gece kararmasının nota geçen payı (1 = sahneyle aynı; sabah / öğle zaten 1'e yakın,
        /// değişmez). Kâğıt yarıdan az kararır, yazı daha da az: koyu mürekkep açık kâğıtta okunur kalır.</summary>
        const float AgNotKagitPayi = 0.4f, AgNotYaziPayi = 0.2f;

        /// <summary>Kâğıt ve bandın dokudaki ortalama rengi (Tools/ipucu_notu.py ile aynı): boya çarpanı bu rengin tonlanmış hâlinden.</summary>
        static readonly Color AgNotKagitKlasik = new Color(219f / 255f, 198f / 255f, 146f / 255f), AgNotBantKlasik = new Color(176f / 255f, 150f / 255f, 108f / 255f);
        static readonly Color AgNotKagitToon = new Color(1f, 234f / 255f, 114f / 255f), AgNotBantToon = new Color(205f / 255f, 180f / 255f, 145f / 255f);

        /// <summary>
        /// AgMenuKur'dan (not, kâğıt, bant ve içerik kurulduktan sonra): el yazısı ve tonlama listesi. Toon'da yazılar zaten ekranın
        /// AmToonYaziUygula'sıyla Comic Relief olur; klasikte burada (kalın başlık Comic Relief Bold). Dil Latin / Kiril değilse
        /// (ToonYazi null) dilin kendi yazı tipi kalır.
        /// </summary>
        void AgNotKur(VisualElement kagit, VisualElement bant)
        {
            agNotKagit = kagit;
            agNotBant = bant;
            agNotEtiket = amIpucu?.Q<Label>(className: "am-ipucu-etiket");
            agNotYazilar.Clear();
            agNotTaban.Clear();
            agNotTabanAlindi = false;
            agNotTonYazildi = false;
            agNotTon = Vector4.one;
            if (amIpucu == null) return;
            if (agNotEtiket != null) agNotYazilar.Add(agNotEtiket);
            if (amIpucuNo != null) agNotYazilar.Add(amIpucuNo);
            if (amIpucuYazi != null) agNotYazilar.Add(amIpucuYazi);
            if (amIpucuSure != null) agNotYazilar.Add(amIpucuSure);
            // u369: not sabit boyda; metin yazı alanına sığsın diye boyu ipucu değiştikçe (AmIpucuYaz) seçilir. Metin değişince
            // alanın boyu değişmediği için yerleşim olayı gelmez: ~60/sn yalnız metne bakılır (değişmediyse hiçbir şey yapmaz).
            agNotTabanBoy = 0f;
            agNotSigAnahtar = null;
            if (amIpucuYazi != null)
            {
                var yazi = amIpucuYazi;
                yazi.RegisterCallback<GeometryChangedEvent>(_ => AgNotSigdir());
                yazi.schedule.Execute(AgNotSigdir).Every(16);
            }
            bool toon = amMenu != null && amMenu.ClassListContains("am-toon");   // dil:yok
            if (toon) return;
            var normal = AnaMenuGorselleri.ToonYazi;
            var kalin = AnaMenuGorselleri.ToonYaziKalin;
            if (normal == null) return;
            if (amIpucuYazi != null) amIpucuYazi.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(normal));
            if (amIpucuNo != null) amIpucuNo.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(normal));
            if (agNotEtiket != null) agNotEtiket.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(kalin != null ? kalin : normal));
        }

        /// <summary>
        /// u369: ipucu metni notun yazı alanına (sabit boy) sığsın: asıl boyda (toon 15,5, klasik 14,5 px) sığıyorsa o, sığmıyorsa
        /// yarım piksel yarım piksel küçülür (en çok asıl boyun AgNotEnKucukOran'ı). Ölçü gerçek yazı tipiyle, sözcük sözcük
        /// (SigOlc / SigSatir, UiRozetToonArayuz.cs); metin, alan ya da yazı tipi değişmedikçe yeniden ölçülmez.
        /// </summary>
        void AgNotSigdir()
        {
            var l = amIpucuYazi;
            if (l == null || l.panel == null || amIpucu == null || !amIpucu.ClassListContains("ag-not")) return;
            var cr = l.contentRect;
            float w = cr.width, h = cr.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w < 20f || h < 10f) return;
            var fd = l.resolvedStyle.unityFontDefinition;
            string yaziTipi = (fd.fontAsset != null ? fd.fontAsset.name : "") + "/" + (fd.font != null ? fd.font.name : "");
            string metin = l.text ?? "";
            string anahtar = metin + "|" + w.ToString("F1") + "|" + h.ToString("F1") + "|" + yaziTipi;
            if (anahtar == agNotSigAnahtar) return;
            if (agNotTabanBoy <= 0f)
            {
                float rb = l.resolvedStyle.fontSize;
                if (float.IsNaN(rb) || rb <= 0f) return;
                agNotTabanBoy = rb;   // ilk ölçümde satır içi boy henüz yazılmadı: USS'teki asıl boy
            }
            agNotSigAnahtar = anahtar;
            if (metin.Length == 0) return;
            var o = SigOlc(l);
            if (o == null) { agNotSigAnahtar = null; return; }
            float taban = agNotTabanBoy, enAz = Mathf.Max(9f, taban * AgNotEnKucukOran);
            float secilen = enAz;
            // ölçü payı: yazı tipinin iç boşlukları ve yuvarlama için en %3, boy %2
            for (float f = taban; f >= enAz - 0.01f; f -= 0.5f)
            {
                int n = SigSatir(o, f, w * 0.97f);
                if (n >= 1 && n * o.satirY * f / o.f0 <= h * 0.98f) { secilen = f; break; }
            }
            if (Mathf.Abs(l.resolvedStyle.fontSize - secilen) > 0.01f) l.style.fontSize = secilen;
        }

        /// <summary>
        /// Klasik render'ın ışık yamalarının tonu (yerleşimde isikTon yok). Tools/ipucu_notu.py ile aynı gün ölçüldü: her yama
        /// garaj.png'ye bindirildi, yamanın alanındaki açık yüzeylerde (en açık %25: duvar, kâğıt, tahta) bindirilmiş / taban
        /// renk oranı ve doygunluk oranı alındı, ikindiye bölündü (not ikindi ışığına göre boyalı). x, y, z oran; w doygunluk.
        /// Klasik garaj içeriden lambayla aydınlık: gece / akşam farkı toon'daki kadar büyük değil (sahne de öyle kararıyor).
        /// </summary>
        static bool AgNotKlasikTon(string kod, out Vector4 t)
        {
            switch (kod)
            {
                case "sabah": t = new Vector4(0.97f, 1f, 1f, 0.75f); return true;               // dil:yok
                case "ogle": t = new Vector4(0.97f, 1f, 1f, 0.85f); return true;                // dil:yok
                case "ikindi": t = new Vector4(1f, 1f, 1f, 1f); return true;                    // dil:yok
                case "aksam": t = new Vector4(0.92f, 0.94f, 0.98f, 0.84f); return true;         // dil:yok
                case "gece": t = new Vector4(0.905f, 0.91f, 0.905f, 1f); return true;           // dil:yok
                case "yagmur": t = new Vector4(0.94f, 0.96f, 0.99f, 0.85f); return true;        // dil:yok
                case "yagmur_gece": t = new Vector4(0.90f, 0.905f, 0.90f, 1f); return true;     // dil:yok
                case "kar": t = new Vector4(0.985f, 1f, 1f, 0.78f); return true;                // dil:yok
                case "kar_gece": t = new Vector4(0.935f, 0.945f, 0.945f, 0.98f); return true;   // dil:yok
            }
            t = Vector4.one;
            return false;
        }

        /// <summary>
        /// AmgIsikCanlandir'dan (her karede): görünen ışık yamalarının tonu (alttan üste, saydamlıklarına göre; AmgKatmanTonGuncelle
        /// ile aynı karışım) belirgin değişince nota uygulanır.
        /// </summary>
        void AgNotTonGuncelle()
        {
            if (amIpucu == null || agNotKagit == null || amIpucu.panel == null || amgIsikKap == null) return;
            // yazıların USS'teki asıl renkleri: ilk yerleşimden sonra bir kez (satır içi renk yazılmadan önce)
            if (!agNotTabanAlindi)
            {
                if (float.IsNaN(amIpucu.layout.width) || amIpucu.layout.width < 1f) return;
                agNotTaban.Clear();
                foreach (var e in agNotYazilar) agNotTaban.Add(e is Label ? e.resolvedStyle.color : e.resolvedStyle.backgroundColor);
                agNotTabanAlindi = true;
            }
            var tonlar = amgYer?.isikTon;
            bool toonTon = tonlar != null && tonlar.Length > 0;
            Vector4 t = Vector4.one;
            for (int i = 0; i < amgIsikKap.childCount; i++)
            {
                var el = amgIsikKap[i];
                if (!amgIsikSev.TryGetValue(el, out var op) || op <= 0f) continue;
                string kod = null;
                foreach (var kv in amgIsikEl) if (kv.Value == el) { kod = kv.Key; break; }
                if (kod == null) continue;
                Vector4 v;
                bool bulundu = false;
                if (toonTon)
                {
                    v = Vector4.one;
                    foreach (var it in tonlar)
                        if (it != null && it.kod == kod) { v = AmgIsikTonDeger(it); bulundu = true; break; }
                }
                else bulundu = AgNotKlasikTon(kod, out v);
                if (bulundu) t = Vector4.Lerp(t, v, Mathf.Clamp01(op));
            }
            // u398 (Erman: "akşam ipucu notları tam belli olmuyor, ışık koyu geliyor"): not sahneyle birlikte kararır ama
            // okunurluk için yalnız bir kısmıyla: kâğıt kararmanın AgNotKagitPayi'sı kadar, yazı AgNotYaziPayi'sı kadar
            t = Vector4.Lerp(Vector4.one, t, AgNotKagitPayi);
            if (agNotTonYazildi && (t - agNotTon).sqrMagnitude < 1e-5f) return;
            agNotTon = t;
            agNotTonYazildi = true;
            bool toon = amMenu != null && amMenu.ClassListContains("am-toon");   // dil:yok
            agNotKagit.style.unityBackgroundImageTintColor = AgNotBoya(toon ? AgNotKagitToon : AgNotKagitKlasik, t);
            if (agNotBant != null) agNotBant.style.unityBackgroundImageTintColor = AgNotBoya(toon ? AgNotBantToon : AgNotBantKlasik, t);
            for (int i = 0; i < agNotYazilar.Count && i < agNotTaban.Count; i++)
            {
                var c = AmgTonla(agNotTaban[i], Vector4.Lerp(Vector4.one, t, AgNotYaziPayi / AgNotKagitPayi));
                c = new Color(Mathf.Min(1f, c.r), Mathf.Min(1f, c.g), Mathf.Min(1f, c.b), c.a);
                if (agNotYazilar[i] is Label l) l.style.color = c;
                else agNotYazilar[i].style.backgroundColor = c;
            }
        }

        /// <summary>
        /// Dokunun ortalama rengi (taban) tonlanınca ne olacaksa onu veren çarpan: doku yalnız çarpılabildiği için doygunluk
        /// kaybı da bu ortalamaya göre kanal kanal çarpana çevrilir (1'i geçemez: gündüz not olduğu gibi kalır).
        /// </summary>
        static Color AgNotBoya(Color taban, Vector4 t)
        {
            var c = AmgTonla(taban, t);
            return new Color(Mathf.Min(1f, c.r / Mathf.Max(0.01f, taban.r)), Mathf.Min(1f, c.g / Mathf.Max(0.01f, taban.g)),
                             Mathf.Min(1f, c.b / Mathf.Max(0.01f, taban.b)), 1f);
        }
    }
}
