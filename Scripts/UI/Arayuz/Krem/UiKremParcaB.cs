using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem görünümde İşletme ve Şirket pencerelerinin ortak küçük parçaları (KremBilesen.cs'teki K'nın üstüne; görünüm
    /// Resources/UI/Arayuz/Krem/GelisimKrem.uss'in başında, sınıflar "kb-"): bilgi satırı, düğmeli kutucuk ve döküm kutusu.
    /// Döküm kutusu eski pencerelerin ayrıntılarını Yazıcı ile gösterir: sade pencerede yeri olmayan hiçbir bilgi kaybolmaz.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>İşletme ve Şirket sekmelerinin tabanı: ağır işi (süzme, sıralama) yarım saniyede bir yapar.</summary>
        abstract class KremSekmeB : KremSekme
        {
            float sonAgir = -10f;

            /// <summary>8 Hz. agir: yarım saniyede bir ve oyuncu bir şey yapınca.</summary>
            protected abstract void Guncelle(bool agir);

            public sealed override void Yenile()
            {
                if (GameClock.I == null || EconomyManager.I == null || CityMap.I == null || UpgradeManager.I == null || CourierManager.I == null) return;
                bool agir = Time.unscaledTime - sonAgir >= 0.5f;
                if (agir) sonAgir = Time.unscaledTime;
                Guncelle(agir);
            }

            /// <summary>Oyuncu seçti ya da aldı: beklemeden bütünüyle yenile.</summary>
            protected void Hemen() { sonAgir = -10f; Yenile(); }

            public override void Acildi() { sonAgir = -10f; }
        }

        /// <summary>
        /// Döküm kutusu: pencerenin üstünde açılır, içi Yazıcı ile yazılır ve saniyede birkaç kez güncellenir (elemanlar yeniden kurulmaz,
        /// kaydırma yeri korunur). Esc, "Tamam" ya da dışına basmak kapatır.
        /// </summary>
        void KremDokum(string baslik, Action<Yazici> yaz)
        {
            Yazici y = null;
            float son = -10f;
            K.KuralPenceresi(baslik, ust => y = new Yazici(this, ust), () =>
            {
                if (y == null || EconomyManager.I == null || Time.unscaledTime - son < 0.2f) return;
                son = Time.unscaledTime;
                y.Basla();
                yaz(y);
                y.Bitir();
            });
        }

        static class KB
        {
            public static string ParaTonu(long v) => v < 0 ? "k-kotu" : v > 0 ? "k-iyi" : null;
            public static string Isaretli(long v) => (v < 0 ? "−" : v > 0 ? "+" : "") + Ft(Math.Abs(v));

            /// <summary>Yüksekliği satırın katı olan kaydırma alanı: en altta yarım satır görünmez. satirBoy: satır + aralık (K.Sanal ile aynı).</summary>
            public static ScrollView TamSatirKaydir(VisualElement ust, float satirBoy, out VisualElement kap)
            {
                var k = K.Kolon(ust, "kb-liste-kap");
                var s = K.Kaydir(k);
                k.RegisterCallback<GeometryChangedEvent>(_ =>
                {
                    float h = k.layout.height;
                    if (!(h > 1f)) return;
                    float en = Mathf.Max(1, Mathf.FloorToInt((h + 3f) / satirBoy)) * satirBoy - 3f;   // 3: satırlar arası boşluk
                    if (s.style.maxHeight != en) s.style.maxHeight = en;
                });
                kap = k;
                return s;
            }

            static readonly string[] kesiciler = { ", ", "、", "،", "，", " · ", " (", " + " };

            /// <summary>Uzun etki metninin ilk parçası ("dükkanda sıra −%40, …" → "dükkanda sıra −%40"); tamamı ipucunda gösterilir.</summary>
            public static string IlkParca(string s)
            {
                if (string.IsNullOrEmpty(s)) return "";
                int en = s.Length;
                foreach (var a in kesiciler)
                {
                    int i = s.IndexOf(a, 1, StringComparison.Ordinal);
                    if (i > 1 && i < en) en = i;
                }
                return s.Substring(0, en);
            }

            /// <summary>Simge · ad · sağda değer. İpucu sonradan verilebilir.</summary>
            public class BilgiP
            {
                public VisualElement kok, simge;
                public Label ad, deger;
                public string ipucu;
                public void Ayarla(string d, string ton = null) { U.Metin(deger, d); K.Ton(deger, ton); }
            }

            public static BilgiP Bilgi(VisualElement ust, string simge, string ad, string ipucu = null)
            {
                var b = new BilgiP { kok = K.Sira(ust, "kb-bilgi"), ipucu = ipucu };
                if (simge != null) b.simge = K.Simge(b.kok, simge, 28f, "kb-bilgi-simge");
                b.ad = K.Yazi(b.kok, ad, "kb-bilgi-ad", "k-sar");
                b.deger = K.Yazi(b.kok, "", "kb-bilgi-deger");
                K.ui.Ipucu(b.kok, () => b.ipucu);
                return b;
            }

            /// <summary>Yazı · değer · aç-kapa anahtarı.</summary>
            public class AyarP { public VisualElement kok; public Label deger; public K.AnahtarP anahtar; }

            public static AyarP Ayar(VisualElement ust, string ad, Func<bool> oku, Action<bool> yaz)
            {
                var a = new AyarP { kok = K.Sira(ust, "kb-bilgi") };
                K.Yazi(a.kok, ad, "kb-bilgi-ad", "k-sar");
                a.deger = K.Yazi(a.kok, "", "k-soluk", "kb-bilgi-deger", "kb-ayar-deger");
                a.anahtar = K.Anahtar(a.kok, oku, yaz);
                return a;
            }

            /// <summary>Küçük kart: simge, ad, alt yazı, sağda düğme.</summary>
            public class KutucukP
            {
                public VisualElement kok, simge;
                public Label ad, alt;
                public Button d;
                public Action tik;
                public string ipucu;
                public void Ayarla(string a, string b, string dg, bool etkin = true, bool ana = false, string altTon = "k-soluk")
                {
                    U.Metin(ad, a);
                    U.Goster(alt, !string.IsNullOrEmpty(b)); U.Metin(alt, b); K.Ton(alt, altTon);
                    U.Goster(d, !string.IsNullOrEmpty(dg)); U.Metin(d, dg);
                    if (d.enabledSelf != etkin) d.SetEnabled(etkin);
                    d.EnableInClassList("k-ana", ana && etkin);
                    d.EnableInClassList("k-pasif", !etkin);
                }
            }

            public static KutucukP Kutucuk(VisualElement ust, string simge, Action tik)
            {
                var k = new KutucukP { kok = K.Kart(ust, "kb-kutucuk"), tik = tik };
                k.simge = K.Simge(k.kok, simge, 28f);
                var g = K.Kolon(k.kok, "kb-kutucuk-yazi");
                k.ad = K.Yazi(g, "", "k-tek");
                k.alt = K.Yazi(g, "", "k-soluk", "k-tek");
                k.d = K.Dugme(k.kok, "", () => k.tik?.Invoke(), "kb-kutucuk-dg");
                // Kısalan ad ya da alt yazı ipucunda bütün görünür
                K.ui.Ipucu(k.kok, () => !string.IsNullOrEmpty(k.ipucu) ? k.ipucu : k.ad.isElided || k.alt.isElided ? k.ad.text + "\n" + k.alt.text : null);
                return k;
            }

            /// <summary>Seçili öğenin başlığı: büyük simge, ad, altında bir satır, sağda çağıranın eklediği düğmeler.</summary>
            public class BaslikP { public VisualElement kok, simge, altSira, sag; public Label ad, alt; public void Ayarla(string s, string a, string b) { if (s != null) K.SimgeAyarla(simge, s); U.Metin(ad, a); U.Metin(alt, b); U.Goster(alt, !string.IsNullOrEmpty(b)); } }

            public static BaslikP Baslik(VisualElement ust, string simge, float boy = 50f)
            {
                var b = new BaslikP { kok = K.Sira(ust, "kb-baslik") };
                b.simge = K.Simge(b.kok, simge, boy);
                var g = K.Kolon(b.kok, "kb-kutucuk-yazi");
                b.ad = K.Yazi(g, "", "k-orta", "k-sar");
                b.altSira = K.Sira(g);
                b.alt = K.Yazi(b.altSira, "", "k-soluk", "k-tek");
                b.sag = K.Sira(b.kok, "kb-baslik-sag");
                return b;
            }
        }
    }
}
