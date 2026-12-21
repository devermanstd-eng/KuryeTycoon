using System;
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
                    b.Query<Label>().ForEach(l => l.style.color = StyleKeyword.Null);   // u324: damgada yazılar formun içinde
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
            // u323: ana eylem Kurulum ekranındaki 3B lastik damga + ıstampa, sıfırlama kutunun küçük pirinç anahtarı
            bool damgaVar = Resources.Load<Texture2D>("UI/KurulumToon/form_damga") != null && Resources.Load<Texture2D>("UI/KurulumToon/form_istampa") != null;
            bool kutuAnahtarVar = Resources.Load<Texture2D>("UI/ArayuzToon/kutu_anahtar") != null;
            // u306: "Geri" bardak altında: ok yok (Erman), yazı tam ortada
            if (Resources.Load<Texture2D>("UI/ArayuzToon/bardak_alti") != null)
                panoPerde?.Query<Button>(className: "pano-geri").ForEach(g => g.text = g.text.TrimStart('\u2190', ' ').Trim());
            alt?.Query<Button>(className: "masa-dg").ForEach(b =>
            {
                if (masaEsya)
                {
                    if (b.ClassListContains("ilk")) b.AddToClassList(kutuAnahtarVar ? "rp-anahtar-kutu" : penseVar ? "rp-pense" : "rp-silgi");
                    else if (b.ClassListContains("vurgu"))
                    {
                        if (damgaVar) RpDamgaKur(b);   // u323: Kurulum'daki lastik damga ve ıstampa
                        else b.AddToClassList(cantaVar ? "rp-canta" : zarfVar ? "rp-zarf" : "rp-anahtar");   // u305: mühürlü zarf
                    }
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

        /// <summary>u367: kapağın üstüne konan anahtar etiketinin tasarım boyu (RozetToon.uss > .rp-anahtar-ust ile aynı).</summary>
        const float RpAnahtarUstG = 300f, RpAnahtarUstY = 89f;
        /// <summary>u367: anahtar bundan çok küçülecekse (çok basık pencere) kapağın üstüne konmaz, alt şeritteki eski yerinde kalır.</summary>
        const float RpAnahtarEnAzOlcek = 0.72f;

        /// <summary>
        /// u367 (Erman: "Puanları geri al" anahtarı ve ipli etiketi kahve kupasının üstüne binmiş): toon sahnede anahtar alt şeritten
        /// çıkar, kutunun KAPAĞININ ÜSTÜNDEKİ boş masaya (yeşil keçe altlığın üst kenarı; render'da orada eşya yok) konur: yatayda
        /// kutunun ortasında, dikeyde kapağın ucunun hemen üstünde. Yer sahneyle birlikte (RkSahneOlcekle'nin kutuya yazdığı yer ve
        /// ölçekten) her boyut değişiminde yeniden hesaplanır: pencere oranı ne olursa olsun kutuya, Geri'ye, başlığa ve puan
        /// tabağına binmez (çakışırsa yana kayar), ekrandan taşmaz; bant dar kalırsa biraz küçülür, çok darsa (RpAnahtarEnAzOlcek)
        /// alt şeritteki eski yerine döner. Onay akışı ("Emin misin?") ve tıklama aynı düğmede, değişmez.
        /// </summary>
        void RpAnahtarKapagaKoy(Button b, VisualElement kutu, VisualElement sahne, VisualElement ust, VisualElement[] solEngeller,
                                VisualElement sagEngel, VisualElement alt, float kg, float ky2, float kapakUcu)
        {
            if (b == null || kutu == null || sahne == null || alt == null || panoPerde == null) return;
            var perde = panoPerde;
            bool yukarida = false;

            void UsteAl()
            {
                if (yukarida) return;
                yukarida = true;
                b.AddToClassList("rp-anahtar-ust");
                // bilgi kutusu ve odak katmanı (sonradan eklenir) anahtarın üstünde kalsın
                int sira = panoIpucu != null && panoIpucu.parent == perde ? perde.IndexOf(panoIpucu) : -1;
                if (sira >= 0) perde.Insert(sira, b); else perde.Add(b);
            }
            void AltaDon()
            {
                if (!yukarida) return;
                yukarida = false;
                b.RemoveFromClassList("rp-anahtar-ust");
                b.style.left = StyleKeyword.Null;
                b.style.top = StyleKeyword.Null;
                b.style.scale = StyleKeyword.Null;
                alt.Insert(0, b);
                b.style.visibility = StyleKeyword.Null;
            }
            Rect? Engel(VisualElement e)
            {
                if (e == null || e.panel == null || e.resolvedStyle.display == DisplayStyle.None) return null;
                var wb = e.worldBound;
                if (float.IsNaN(wb.width) || float.IsNaN(wb.height) || wb.width < 1f || wb.height < 1f) return null;
                return perde.WorldToLocal(wb);
            }
            void Yerles()
            {
                if (b.panel == null || perde.panel == null) return;
                float W = perde.layout.width, H = perde.layout.height;
                if (float.IsNaN(W) || float.IsNaN(H) || W < 1f || H < 1f) return;
                if (kutu.style.visibility.value != Visibility.Visible) return;   // sahne henüz ölçeklenmedi
                float k = kutu.style.scale.value.value.x;
                if (float.IsNaN(k) || k <= 0f) return;
                float kx = kutu.style.left.value.value, ky = kutu.style.top.value.value;
                float kw = kg * k, kh = ky2 * k;
                // kapağın ucu (ekranda): üstündeki bant boş masa
                float bant = ky + Mathf.Max(0f, kapakUcu) * kh;
                float sc = Mathf.Min(1f, (bant - 8f) / (RpAnahtarUstY + 4f));
                if (sc < RpAnahtarEnAzOlcek) { AltaDon(); return; }
                float w = RpAnahtarUstG * sc, h = RpAnahtarUstY * sc;
                // kapağa yakın dursun: bant genişse kapağın ucunun 14 px üstünde, darsa bandın ortasında
                float bosluk = bant - h;
                float ustY = Mathf.Max(4f, bant - h - Mathf.Min(14f, bosluk * 0.5f));
                float x = kx + kw * 0.5f - w * 0.5f;
                // soldaki (Geri, başlık) ve sağdaki (puan tabağı) eşyalara binmesin
                float solSinir = 12f, sagSinir = W - 12f;
                foreach (var e in solEngeller)
                {
                    var r = Engel(e);
                    if (r.HasValue && r.Value.yMax > ustY && r.Value.yMin < ustY + h) solSinir = Mathf.Max(solSinir, r.Value.xMax + 14f);
                }
                var rs = Engel(sagEngel);
                if (rs.HasValue && rs.Value.yMax > ustY && rs.Value.yMin < ustY + h) sagSinir = Mathf.Min(sagSinir, rs.Value.xMin - 14f);
                if (sagSinir - solSinir < w) { AltaDon(); return; }
                x = Mathf.Clamp(x, solSinir, sagSinir - w);
                UsteAl();
                // ölçek elemanın ortasından (USS'te transform-origin varsayılan): görünen kutu (x, ustY, w, h) olsun
                b.style.left = x - (RpAnahtarUstG - w) * 0.5f;
                b.style.top = ustY - (RpAnahtarUstY - h) * 0.5f;
                b.style.scale = new Scale(new Vector3(sc, sc, 1f));
                b.style.visibility = Visibility.Visible;
            }

            UsteAl();
            b.style.visibility = Visibility.Hidden;   // ilk yerleşimden önce sol üstte görünmesin
            // sahnenin ölçeklenmesinden (RkSahneOlcekle, aynı olaya daha önce kaydedildi) SONRA; başlık / puan satırı değişince de
            sahne.RegisterCallback<GeometryChangedEvent>(_ => Yerles());
            ust?.RegisterCallback<GeometryChangedEvent>(_ => Yerles());
            perde.schedule.Execute(Yerles);   // ilk karede olaylar gelmeden kurulduysa
        }

        /// <summary>
        /// u323: "Şirketi kurmaya geç" düğmesini Kurulum ekranındaki 3B lastik damga ve ıstampaya çevirir (form_damga.png,
        /// form_istampa.png; aynı render). Solda küçük kuruluş formu (not kâğıdı; düğmenin yazıları bunun üstünde), sağda ıstampanın
        /// üstünde damga. Üstüne gelince damga kalkar; tıklanınca RpDamgaBas forma basar.
        /// </summary>
        static void RpDamgaKur(Button b)
        {
            if (b == null || b.ClassListContains("rp-damga")) return;
            b.AddToClassList("rp-damga");
            var kagit = new VisualElement { pickingMode = PickingMode.Ignore };
            kagit.AddToClassList("rp-damga-kagit");
            // başlık ve alt yazı formun üstünde: kopyaları (asıllarının rengini VurguDugme satır içi yazıyor; asıllar gizli kalır)
            foreach (var c in b.Children())
            {
                if (!(c is Label l)) continue;
                var k = new Label(l.text) { pickingMode = PickingMode.Ignore };
                foreach (var sinif in l.GetClasses()) k.AddToClassList(sinif);
                k.style.unityFontStyleAndWeight = l.style.unityFontStyleAndWeight;   // U.Kalinlastir satır içi
                k.style.unityFontDefinition = l.style.unityFontDefinition;
                kagit.Add(k);
                l.style.display = DisplayStyle.None;
            }
            var iz = new Label(Dil.L("ONAYLANDI")) { pickingMode = PickingMode.Ignore };
            iz.AddToClassList("rp-damga-iz");
            kagit.Add(iz);
            b.Add(kagit);
            var istampa = new VisualElement { pickingMode = PickingMode.Ignore };
            istampa.AddToClassList("rp-damga-istampa");
            istampa.style.backgroundImage = new StyleBackground(Resources.Load<Texture2D>("UI/KurulumToon/form_istampa"));
            b.Add(istampa);
            var damga = new VisualElement { pickingMode = PickingMode.Ignore };
            damga.AddToClassList("rp-damga-govde");
            damga.style.backgroundImage = new StyleBackground(Resources.Load<Texture2D>("UI/KurulumToon/form_damga"));
            b.Add(damga);
        }

        /// <summary>u323: damga ıstampadan kalkar, formun üstüne gider, basar (iz düşer, KurulumSesleri "damga"), geri döner;
        /// sonra son() (kuruluma geçiş). ~0,75 sn; basarken ikinci tık yok sayılır.</summary>
        static void RpDamgaBas(Button b, Action son)
        {
            var damga = b?.Q(className: "rp-damga-govde");
            var iz = b?.Q(className: "rp-damga-iz");
            if (damga == null || b.ClassListContains("basiyor")) { son?.Invoke(); return; }
            b.AddToClassList("basiyor");
            float bas = Time.unscaledTime;
            bool bitti = false, izDustu = false;
            const float git = 0.22f, in_ = 0.08f, dur = 0.10f, don = 0.20f;
            const float dx = -148f, dy = -8f;
            b.schedule.Execute(() =>
            {
                if (bitti) return;
                float t = Time.unscaledTime - bas;
                float x, y, sk = 1f;
                if (t < git) { float u = Mathf.SmoothStep(0f, 1f, t / git); x = dx * u; y = dy * u - 26f * Mathf.Sin(Mathf.PI * u); }
                else if (t < git + in_) { float u = (t - git) / in_; x = dx; y = dy + 10f * u; sk = 1f - 0.06f * u; }
                else if (t < git + in_ + dur)
                {
                    x = dx; y = dy + 10f; sk = 0.94f;
                    if (!izDustu)
                    {
                        izDustu = true;
                        if (iz != null) iz.AddToClassList("dustu");
                        KurulumSesleri.Cal("damga");   // dil:yok
                    }
                }
                else if (t < git + in_ + dur + don) { float u = Mathf.SmoothStep(0f, 1f, (t - git - in_ - dur) / don); x = dx * (1f - u); y = (dy + 10f) * (1f - u) - 20f * Mathf.Sin(Mathf.PI * u); }
                else
                {
                    bitti = true;
                    damga.style.translate = new Translate(0f, 0f);
                    damga.style.scale = new Scale(Vector3.one);
                    b.RemoveFromClassList("basiyor");
                    son?.Invoke();
                    return;
                }
                damga.style.translate = new Translate(x, y);
                damga.style.scale = new Scale(new Vector3(sk, sk, 1f));
            }).Every(16);
        }
    }
}
