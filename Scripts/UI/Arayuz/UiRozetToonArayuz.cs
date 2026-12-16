using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u276: toon rozet panosunun arayüz eşyaları (görünüm RozetToon.uss sonundaki bölüm, resimler Resources/UI/ArayuzToon/:
    /// Tools/Blender/kurulum_form.py, KURYE_FORM_SADECE=esya). Puanın yıldız simgesi yerine altın jeton; "vurgu" düğmesinin satır
    /// içi oyun mavisi (VurguDugme) temizlenir: düğme sarı kargo etiketi (USS). Resimler yoksa hiçbir şey değişmez.
    /// u297: masadaki eşyalar: başlık sarı not bloğu, puan deri para tabağı, "Nasıl çalışır?" uzun termal fiş, Geri ataşlı kart,
    /// "Puanları geri al" silgi (onayda kırmızı kılıf), ana eylem araba anahtarlı sarı etiket (rp-silgi / rp-anahtar sınıfları).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>u299: rozet / geliştirme odağındaki açıklama kartı termal fiş (RozetToon.uss u299). Kodun yazdığı satır içi
        /// renkler (vurgu düğmesinin oyun mavisi, açık yeşil "✓ Alındı", açık kırmızı "… puan daha gerekli") kâğıtta okunmuyordu:
        /// düğmede temizlenir (USS'teki sarı etiket görünür), yazılarda kâğıda uygun koyu tonlar.</summary>
        void RkToonOdakArayuz(VisualElement panel)
        {
            if (panel == null || Resources.Load<Texture2D>("UI/ArayuzToon/termal_fis") == null) return;
            // u307: rozet kartı (lacivert karton, yaldız çerçeve; rozet_kart.png) varsa o, yoksa termal fiş
            bool kart = Resources.Load<Texture2D>("UI/ArayuzToon/rozet_kart") != null;
            panel.AddToClassList(kart ? "rp-kart" : "rp-fis");
            panel.Query<Button>(className: "vurgu").ForEach(b =>
            {
                void Temizle()
                {
                    b.style.backgroundColor = StyleKeyword.Null;
                    b.style.color = StyleKeyword.Null;
                    foreach (var c in b.Children()) if (c is Label l) l.style.color = StyleKeyword.Null;
                }
                Temizle();
                b.RegisterCallback<PointerEnterEvent>(_ => Temizle());
                b.RegisterCallback<PointerLeaveEvent>(_ => Temizle());
            });
            panel.Query<Label>(className: "rk-odak-eksik").ForEach(l => l.style.color = kart ? new Color(1.00f, 0.66f, 0.42f) : new Color(0.70f, 0.16f, 0.12f));
            panel.Query<Label>(className: "rk-odak-durum").ForEach(l => l.style.color = kart ? new Color(0.56f, 0.88f, 0.56f) : new Color(0.14f, 0.46f, 0.18f));
            panel.Query(className: "rk-odak-yildiz").ForEach(e => e.style.unityBackgroundImageTintColor = kart ? new Color(0.96f, 0.78f, 0.36f) : new Color(0.86f, 0.62f, 0.12f));
        }

        /// <summary>u322'nin pirinç isimlik / kurye çantası / pense eşyaları (u323: Erman beğenmedi, kapalı).</summary>
        static readonly bool RpU322Esyalar = false;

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
            // u297: masadaki eşyalar (RozetToon.uss > u297): "Puanları geri al" silgi, ana eylem araba anahtarlı sarı etiket.
            // Resimler yoksa düğmeler eski kargo etiketi kalır.
            bool masaEsya = Resources.Load<Texture2D>("UI/ArayuzToon/silgi_mavi") != null;
            bool zarfVar = Resources.Load<Texture2D>("UI/ArayuzToon/zarf") != null;
            // u322 (Erman: not bloğu, zarf ve silgi "alakasız / dandik"): başlık pirinç masa isimliği, ana eylem kurye çantası,
            // sıfırlama rozet sökme pensesi (RozetToon.uss > u322). Resimler yoksa önceki eşyalar kalır.
            // u323: Erman üçünü de beğenmedi; yenileri hazır olana kadar kapalı (önceki not bloğu, zarf, silgi görünür)
            bool cantaVar = RpU322Esyalar && Resources.Load<Texture2D>("UI/ArayuzToon/kurye_canta") != null;
            bool penseVar = RpU322Esyalar && Resources.Load<Texture2D>("UI/ArayuzToon/pense") != null;
            panoPerde?.EnableInClassList("rp-isimlikli", RpU322Esyalar && Resources.Load<Texture2D>("UI/ArayuzToon/isimlik") != null);
            // u306: "Geri" bardak altında: ok yok (Erman), yazı tam ortada
            if (Resources.Load<Texture2D>("UI/ArayuzToon/bardak_alti") != null)
                panoPerde?.Query<Button>(className: "pano-geri").ForEach(g => g.text = g.text.TrimStart('\u2190', ' ').Trim());
            alt?.Query<Button>(className: "masa-dg").ForEach(b =>
            {
                if (masaEsya)
                {
                    if (b.ClassListContains("ilk")) b.AddToClassList(penseVar ? "rp-pense" : "rp-silgi");
                    else if (b.ClassListContains("vurgu")) b.AddToClassList(cantaVar ? "rp-canta" : zarfVar ? "rp-zarf" : "rp-anahtar");   // u305: mühürlü zarf
                }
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
