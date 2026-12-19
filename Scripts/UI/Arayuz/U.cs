using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// UI Toolkit için küçük yapı taşları: eleman, yazı, düğme, simge, çip, çubuk, seviye, onay kutusu, seçenek şeridi.
    /// Görünüm Resources/UI/Arayuz/Kurye.uss'te; burada sadece ağaç kurulur ve değerler güncellenir.
    /// Değer güncelleyen yardımcılar (Metin, Goster, Zemin...) değişmeyen değeri yeniden yazmaz: düzen boşuna yenilenmesin.
    /// </summary>
    public static class U
    {
        // ------------------------------------------------------------------ kurulum

        public static VisualElement El(VisualElement ust, params string[] siniflar)
        {
            var e = new VisualElement();
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) e.AddToClassList(s);
            ust?.Add(e);
            return e;
        }

        /// <summary>Tıklamayı geçiren kapsayıcı (haritaya giden fare olaylarını tutmaz).</summary>
        public static VisualElement Gecirgen(VisualElement ust, params string[] siniflar)
        {
            var e = El(ust, siniflar);
            e.pickingMode = PickingMode.Ignore;
            return e;
        }

        public static Label Yazi(VisualElement ust, string metin, params string[] siniflar)
        {
            var l = new Label(metin ?? "");
            l.AddToClassList("yazi");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) l.AddToClassList(s);
            l.pickingMode = PickingMode.Ignore;
            ust?.Add(l);
            return l;
        }

        public static Label Kalin(VisualElement ust, string metin, params string[] siniflar)
        {
            var l = Yazi(ust, metin, siniflar);
            Kalinlastir(l);
            return l;
        }

        /// <summary>Inter SemiBold (yoksa Unity'nin kalın yazısı).</summary>
        public static void Kalinlastir(TextElement t)
        {
            var f = UITheme.UIFontBold;
            if (Toon) { var tf = AnaMenuGorselleri.ToonYaziKalin; if (tf != null) f = tf; }   // toon: Comic Relief Bold (dil izin veriyorsa)
            if (f != null) t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(f));
            else t.style.unityFontStyleAndWeight = FontStyle.Bold;
        }

        public static Button Dugme(VisualElement ust, string metin, Action tik, params string[] siniflar)
        {
            var b = new Button(tik) { text = metin ?? "" };
            b.AddToClassList("dg");
            // Odak almasın: odaktaki düğme Boşluk/Enter ile yeniden basılır (Boşluk = duraklat; ör. "Yükselt" iki kez alınmasın)
            b.focusable = false;
            // Düğme bir satırın / kartın içindeyse tıklama satıra geçmesin (satır açılıp kapanmasın)
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) b.AddToClassList(s);
            Kalinlastir(b);
            ust?.Add(b);
            return b;
        }

        /// <summary>Tıklanınca çalışan herhangi bir eleman (kart, satır, simge).</summary>
        public static T Tikla<T>(T e, Action tik) where T : VisualElement
        {
            e.pickingMode = PickingMode.Position;
            e.AddToClassList(GameSounds.TiklanirSinifi);   // u163: tıklama sesi (GameSounds.ButonSesiBagla)
            e.RegisterCallback<ClickEvent>(ev =>
            {
                if (ev.button != 0) return;
                tik?.Invoke();
                ev.StopPropagation();
            });
            return e;
        }

        public static VisualElement Simge(VisualElement ust, Icons.Kind k, Color renk, float boy, params string[] siniflar)
        {
            var e = El(ust, siniflar);
            e.pickingMode = PickingMode.Ignore;
            if (boy > 0f) { e.style.width = boy; e.style.height = boy; e.style.flexShrink = 0; }
            SimgeAyarla(e, k, renk);
            return e;
        }

        /// <summary>
        /// Simgeler elle çizilmiş renkli PNG'lerdir (Resources/UI/Ikonlar/&lt;Ad&gt;.png, Icons.ElCizimi): kendi
        /// renkleriyle çizilir, verilen rengin yalnızca saydamlığı kullanılır. PNG'si olmayan simge ve Kapat (×) eskisi gibi tek
        /// renk (soluk) çizilir: küçük kapat düğmesinde renkli daire okunmuyor.
        /// </summary>
        public static bool ElCizimiSimge = true;

        public static void SimgeAyarla(VisualElement e, Icons.Kind k, Color renk)
        {
            string ad3 = GameUI.HudV2Acik ? Simge3DAdi(k, renk) : null;
            Texture2D tex = ad3 != null ? IkonSec(e, ad3) : null;   // u313: ekrandaki boyuna uygun sürüm
            Color ton;
            if (tex != null)
                ton = new Color(1f, 1f, 1f, ad3 == "itibar_bos" ? 1f : renk.a);
            else
            {
                tex = ElCizimiSimge && k != Icons.Kind.Close ? Icons.ElCizimi(k) : null;
                ton = tex != null ? new Color(1f, 1f, 1f, renk.a) : renk;
                if (tex == null) tex = Icons.Get(k);
            }
            if (e.userData is Icons.Kind eski && eski == k && e.style.unityBackgroundImageTintColor.value == ton
                && e.style.backgroundImage.value.texture == tex) return;
            e.userData = k;
            e.style.backgroundImage = new StyleBackground(tex);
            e.style.unityBackgroundImageTintColor = ton;
            if (ad3 != null) IkonBoyunuIzle(e);
#if UNITY_2022_2_OR_NEWER
            e.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
#endif
        }

        // ------------------------------------------------------------------ 3D simgeler (u142)

        static readonly Dictionary<string, Texture2D> hud3D = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Hud3DSifirla() { hud3D.Clear(); ikonAdi.Clear(); }

        /// <summary>Arayüz ikonu (Hud3DDoku ile aynı; ad tarihî). Seçili ikon stilinin klasöründen: IkonStili.</summary>
        public static Texture2D Hud3DDoku(string ad) => ArayuzIkonu(ad);

        // u312: ikon stili. 0 = çizim: kalın konturlu düz renkli (Resources/UI/Ikonlar/Kontur; Tools/Arayuz/ikon_cizim.py; küçük
        // boylar ayrı dosya, u313). 1 = 3B: Blender'da çizilenler (Resources/UI/Ikonlar/Hud3D). Adlar iki klasörde aynı.
        const string IkonStiliKey = "KuryeTycoon.IkonStili";
        static int ikonStiliCache = -1;

        /// <summary>u312: 0 çizim (varsayılan), 1 3B. Bu bilgisayarda kalıcı. Değişince açık arayüzdeki ikonlar GameUI.IkonlariYenile ile değişir.</summary>
        public static int IkonStili
        {
            get
            {
                if (ikonStiliCache < 0) ikonStiliCache = Mathf.Clamp(PlayerPrefs.GetInt(IkonStiliKey, 0), 0, 1);
                return ikonStiliCache;
            }
            set
            {
                ikonStiliCache = Mathf.Clamp(value, 0, 1);
                PlayerPrefs.SetInt(IkonStiliKey, ikonStiliCache);
                PlayerPrefs.Save();
            }
        }

        // u313: Resources/UI altındaki dokular mipmap'siz içe aktarılır (Editor/ArayuzDokuAyari.cs; .meta'daki ayarı ezer):
        // 256'lık doku 30–50 piksele bilinear inince kalın konturlar kırılıyordu ("piksel piksel"). Çizim ikonların 32 / 64 / 128'lik
        // sürümleri de var (Kontur/<boy>/, vektörden doğrudan o boyda çizilmiş: mipmap'ten de keskin); ikonun ekranda kapladığı
        // piksele en yakın (≥) sürüm seçilir. 3B'lerin küçük sürümü yok: 256.
        static readonly int[] IkonBoylari = { 32, 64, 128 };
        /// <summary>Yüklü ikon dokusu → adı (boy sürümleri dahil): öğedeki doku hangi ikon, yeniden seçerken bakılır.</summary>
        static readonly Dictionary<Texture2D, string> ikonAdi = new Dictionary<Texture2D, string>();

        /// <summary>u313: oyun içi arayüz panelinin ölçeği (ekran pikseli / arayüz birimi; UiKok her karede yazar).</summary>
        public static float IkonPikselOlcegi = 1f;

        /// <summary>Resources/UI/Ikonlar/&lt;Kontur|Hud3D&gt;/ic_&lt;ad&gt;.png (256): önce seçili stil, yoksa öbürü. İkisi de yoksa null (bir kez uyarır).</summary>
        public static Texture2D ArayuzIkonu(string ad) => ArayuzIkonu(ad, 0);

        /// <summary>u313: px: ikonun ekranda kaplayacağı en büyük kenar (piksel); 0 = bilinmiyor (256). Seçili stilin o boydaki
        /// sürümü yoksa 256'lık.</summary>
        public static Texture2D ArayuzIkonu(string ad, int px)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            int boy = 256;
            if (px > 0)
                foreach (int b in IkonBoylari)
                    if (b >= px) { boy = b; break; }
            string anahtar = boy == 256 ? ad : ad + "@" + boy;
            if (hud3D.TryGetValue(anahtar, out var t)) return t;
            if (boy < 256)
            {
                t = Resources.Load<Texture2D>("UI/Ikonlar/" + (IkonStili == 0 ? "Kontur/" : "Hud3D/") + boy + "/ic_" + ad);
                if (t == null) t = ArayuzIkonu(ad, 0);
                else ikonAdi[t] = ad;
                hud3D[anahtar] = t;
                return t;
            }
            string ilk = IkonStili == 0 ? "Kontur" : "Hud3D", ikinci = IkonStili == 0 ? "Hud3D" : "Kontur";
            t = Resources.Load<Texture2D>("UI/Ikonlar/" + ilk + "/ic_" + ad);
            if (t == null) t = Resources.Load<Texture2D>("UI/Ikonlar/" + ikinci + "/ic_" + ad);
            if (t == null) Debug.LogWarning("Arayüz ikonu bulunamadı: Resources/UI/Ikonlar/" + ilk + "/ic_" + ad + ".png");
            else ikonAdi[t] = ad;
            hud3D[ad] = t;
            return t;
        }

        /// <summary>u313: öğenin ekranda kapladığı en büyük kenar (piksel; ata ölçekleri ve dönme dahil) + %15 pay (üstüne gelince
        /// büyüme). Henüz yerleşmemişse 0.</summary>
        public static int IkonPx(VisualElement e)
        {
            if (e == null || e.panel == null) return 0;
            var r = e.worldBound;
            float k = Mathf.Max(r.width, r.height);
            if (float.IsNaN(k) || float.IsInfinity(k) || k < 1f) return 0;
            return Mathf.CeilToInt(k * IkonPikselOlcegi * 1.15f);
        }

        /// <summary>
        /// u313: öğe için ikonun uygun boydaki dokusu. Öğede aynı ikonun yeterli bir sürümü zaten varsa (boyu ≥ gereken ve en çok
        /// 2,2 katı; boy bilinmiyorsa her sürümü) o kalır: üstüne gelme / yakınlaştırma sınırda gidip gelince doku her karede değişmesin.
        /// </summary>
        public static Texture2D IkonSec(VisualElement e, string ad)
        {
            int px = IkonPx(e);
            if (e.style.backgroundImage.keyword == StyleKeyword.Undefined)
            {
                // boyu bilinmiyorsa (gizli, yerleşmemiş) aynı ikonun mevcut sürümü kalır
                var mevcut = e.style.backgroundImage.value.texture;
                if (mevcut != null && (px == 0 || (mevcut.width >= px && mevcut.width <= px * 2.2f))
                    && ikonAdi.TryGetValue(mevcut, out var mAd) && mAd == ad) return mevcut;
            }
            return ArayuzIkonu(ad, px);
        }

        /// <summary>u313: öğenin boyu (yerleşim) değişince ikonu yeniden seçer. Bir öğeye bir kez bağlanır ("ikon-boy" sınıfı işaret).</summary>
        public static void IkonBoyunuIzle(VisualElement e)
        {
            if (e == null || e.ClassListContains("ikon-boy")) return;
            e.AddToClassList("ikon-boy");
            e.RegisterCallback<GeometryChangedEvent>(_ => IkonuYenidenSec(e));
        }

        static void IkonuYenidenSec(VisualElement e)
        {
            if (e.style.backgroundImage.keyword != StyleKeyword.Undefined) return;
            var tex = e.style.backgroundImage.value.texture;
            if (tex == null || !ikonAdi.TryGetValue(tex, out var ad)) return;
            var yeni = IkonSec(e, ad);
            if (yeni != null && yeni != tex) e.style.backgroundImage = new StyleBackground(yeni);
        }

        /// <summary>u313: köklerin altındaki bütün ikonları ekrandaki boylarına göre yeniden seçer (arayüz ölçeği ya da ağaç
        /// yakınlaştırması değişince: ikisi de yerleşimi değiştirmez, GeometryChangedEvent gelmez).</summary>
        public static void IkonlariYenidenSec(params VisualElement[] kokler)
        {
            foreach (var kok in kokler)
                if (kok != null) kok.Query<VisualElement>().ForEach(e => { IkonuYenidenSec(e); });
        }

        /// <summary>
        /// u312: ikon stili değişince: yüklü ikonları bırakır; verilen köklerin altında satır içi arka planı eski bir ikon olan
        /// her öğeye aynı adlı yeni ikonu (u313: ekrandaki boyuna uygun sürümüyle) koyar (bir kez kurulan HUD, pencere ve ağaç
        /// simgeleri de değişsin).
        /// </summary>
        public static void IkonlariDegistir(params VisualElement[] kokler)
        {
            var eski = new Dictionary<Texture2D, string>(ikonAdi);
            hud3D.Clear();
            ikonAdi.Clear();
            foreach (var kok in kokler)
            {
                if (kok == null) continue;
                kok.Query<VisualElement>().ForEach(e =>
                {
                    if (e.style.backgroundImage.keyword != StyleKeyword.Undefined) return;
                    var tex = e.style.backgroundImage.value.texture;
                    if (tex == null || !eski.TryGetValue(tex, out var ad)) return;
                    var yeni = ArayuzIkonu(ad, IkonPx(e));
                    if (yeni != null && yeni != tex) e.style.backgroundImage = new StyleBackground(yeni);
                });
            }
        }

        /// <summary>
        /// u142: HUD v2'de pencere, liste ve kartlardaki simgeler de Blender'da çizilmiş 3D simgeler
        /// (Tools/Blender/hud_simgeler.py ve gelisim_simgeler.py). Karşılığı olmayan (Kapat ×) eski düz simgeyle çizilir.
        /// Yıldız: rengi soluksa (StarOff) boş yıldız simgesi.
        /// </summary>
        public static string Simge3DAdi(Icons.Kind k, Color renk)
        {
            switch (k)
            {
                case Icons.Kind.Orders: return "siparisler";
                case Icons.Kind.Couriers: return "kurye";
                case Icons.Kind.Hiring: return "ag_isealim";
                case Icons.Kind.Support: return "mesaj";
                case Icons.Kind.Upgrades: return "ag_gelisim";
                case Icons.Kind.Shops: return "isletme";
                case Icons.Kind.Equipment: return "ag_ekipman";
                case Icons.Kind.Campaigns: return "ag_kampanya";
                case Icons.Kind.Finance: return "sirket";   // menüde "Şirket"
                case Icons.Kind.Settings: return "ayarlar";
                case Icons.Kind.Wallet: case Icons.Kind.Coins: return "kasa";
                case Icons.Kind.Star: return renk.a < 0.5f ? "itibar_bos" : "itibar";
                case Icons.Kind.Clock: return "ag_saat";
                case Icons.Kind.Sun: return "hava_gunesli";
                case Icons.Kind.Cloud: return "hava_bulutlu";
                case Icons.Kind.Rain: return "hava_yagmurlu";
                case Icons.Kind.Snow: return "hava_karli";
                case Icons.Kind.Storm: return "hava_firtina";
                case Icons.Kind.Bolt: return "boost";
                case Icons.Kind.Pause: return "duraklat";
                case Icons.Kind.Play: return "oynat";
                case Icons.Kind.Warning: return "dikkat";
                case Icons.Kind.Heart: return "ag_kalp";
                case Icons.Kind.Flag: return "ag_bayrak";
                case Icons.Kind.Phone: return "ag_telefon";
                case Icons.Kind.Basket: return "ag_sepet";
                case Icons.Kind.Chart: return "kar";
                case Icons.Kind.Moon: return "ay";
                case Icons.Kind.Calendar: return "takvim";
                case Icons.Kind.Bike: return "ag_bisiklet";
                case Icons.Kind.Scooter: return "ag_scooter";
                case Icons.Kind.Moto: return "motor";
                case Icons.Kind.Car: return "ag_araba";
                case Icons.Kind.Smile: return "ag_gulen";
                case Icons.Kind.Meh: return "notr";
                case Icons.Kind.Frown: return "uzgun";
                default: return null;   // Close, Save
            }
        }

        public static Label Cip(VisualElement ust, string metin, Color renk)
        {
            var l = Yazi(ust, metin, "cip");
            Kalinlastir(l);
            CipRengi(l, renk);
            return l;
        }

        /// <summary>Çip: rengin saydam tonu zemin, rengin açığı yazı (koyu panel üstünde okunur).</summary>
        public static void CipRengi(VisualElement l, Color renk)
        {
            Zemin(l, A(renk, Acik ? 0.2f : 0.18f));
            Renk(l, Acik ? Okunur(renk) : Okunur(Color.Lerp(renk, Color.white, 0.35f)));
        }

        // ------------------------------------------------------------------ u275: pencere içleri (Pencereler.uss)

        /// <summary>Özet şeridindeki tek gösterge: büyük sayı, altında küçük büyük harfli ad (Siparişler: bekleyen, yolda, …).</summary>
        public class OzetHap
        {
            public VisualElement kok;
            public Label sayi, ad;
            /// <summary>Durum rengi: "uyari" / "kotu" / "iyi" sınıfı (yalnız biri), boşsa düz.</summary>
            public void Durum(string sinif)
            {
                foreach (var s in new[] { "uyari", "kotu", "iyi" }) kok.EnableInClassList(s, s == sinif);
            }
        }

        /// <summary>Özet şeridi: yan yana eşit genişlikte göstergeler (OzetHapEkle ile doldurulur).</summary>
        public static VisualElement OzetSeridi(VisualElement ust) => El(ust, "ozet-serit");

        public static OzetHap OzetHapEkle(VisualElement serit, string ad)
        {
            var h = new OzetHap();
            h.kok = El(serit, "ozet-hap");
            h.sayi = Kalin(h.kok, "0", "ozet-sayi");
            h.ad = Yazi(h.kok, ad, "ozet-ad", "tek-satir");
            return h;
        }

        /// <summary>
        /// Katlanır bölüm: başlığa tıklayınca gövde açılır / kapanır (seyrek değişen ayarlar listenin altında kapalı durur).
        /// Açık / kapalı durumu oturum boyunca anahtara göre hatırlanır (pencere yeniden kurulsa da).
        /// </summary>
        public class Katlanir
        {
            public VisualElement kok, bas, govde;
            public Label yazi, ok;
            internal string anahtar;
            internal static readonly Dictionary<string, bool> Durumlar = new Dictionary<string, bool>();
            public bool Acik => Durumlar.TryGetValue(anahtar, out var a) && a;
            public void Uygula()
            {
                bool a = Acik;
                Goster(govde, a);
                if (ok.text != (a ? "▲" : "▼")) ok.text = a ? "▲" : "▼";
                kok.EnableInClassList("acik", a);
            }
        }

        public static Katlanir KatlanirEkle(VisualElement ust, string anahtar, string baslik)
        {
            var k = new Katlanir { anahtar = anahtar };
            k.kok = El(ust, "katlanir");
            k.bas = Tikla(El(k.kok, "katlanir-bas"), () => { Katlanir.Durumlar[anahtar] = !k.Acik; k.Uygula(); });
            k.yazi = Kalin(k.bas, baslik, "katlanir-yazi", "esnek");
            k.ok = Kalin(k.bas, "▼", "katlanir-ok");
            k.govde = El(k.kok, "katlanir-govde");
            k.Uygula();
            return k;
        }

        /// <summary>
        /// u277: ayar satırı (telefon ayarları gibi): solda kalın başlık ve altında en çok bir kısa satır, sağda denetim
        /// (onay kutusu ya da hiçbir şey). Uzun açıklama yazılmaz: ipucuna konur. Onay verilirse satırın tamamı tıklanır.
        /// </summary>
        public class AyarSatiri
        {
            public VisualElement kok, sag;
            public Label baslik, alt;
            public Onay onay;
            public void Yenile() { onay?.Yenile(); }
        }

        public static AyarSatiri AyarSatiriEkle(VisualElement ust, string baslik, string alt, Func<bool> oku = null, Action<bool> yaz = null)
        {
            var a = new AyarSatiri();
            a.kok = El(ust, "ayar-satir");
            var sol = Gecirgen(a.kok, "ayar-sol");
            a.baslik = Kalin(sol, baslik, "ayar-baslik");
            a.alt = Yazi(sol, alt, "ayar-alt");
            Goster(a.alt, !string.IsNullOrEmpty(alt));
            a.sag = Gecirgen(a.kok, "ayar-sag");
            if (oku != null && yaz != null)
            {
                a.onay = OnayEkle(a.sag, "", oku, yaz);
                Goster(a.onay.yazi, false);
                a.kok.AddToClassList("tiklanir");
                var o = a.onay;
                a.kok.RegisterCallback<ClickEvent>(e =>
                {
                    if (e.target is VisualElement t && (t == o.kok || o.kok.Contains(t))) return;   // kutunun kendisi zaten değiştirir
                    o.yaz(!o.oku());
                    o.Yenile();
                });
            }
            return a;
        }

        /// <summary>Küçük sayı hapları satırı (ör. "2 iade · 1 şaka"): boşsa gizli.</summary>
        public static VisualElement HapSatiri(VisualElement ust) => El(ust, "hap-satir");

        /// <summary>Uyarı şeridi: solda renkli kenar, kısa tek cümle (ayrıntı ipucunda).</summary>
        public static Label UyariSeridi(VisualElement ust, string metin, out VisualElement serit)
        {
            serit = El(ust, "uyari-serit");
            return Yazi(serit, metin, "uyari-serit-yazi");
        }

        public static Label Bolum(VisualElement ust, string metin)
        {
            var s = El(ust, "bolum");
            var l = Kalin(s, metin, "bolum-yazi");
            El(s, "bolum-cizgi");
            return l;
        }

        public class Cubuk
        {
            public VisualElement kok, dolu;
            public void Ayarla(float v, Color c)
            {
                v = Mathf.Clamp01(v);
                var w = new Length(v * 100f, LengthUnit.Percent);
                if (dolu.style.width != w) dolu.style.width = w;
                Zemin(dolu, c);
            }
        }

        public static Cubuk CubukEkle(VisualElement ust, float v, Color c)
        {
            var k = El(ust, "cubuk");
            var d = El(k, "cubuk-dolu");
            var cb = new Cubuk { kok = k, dolu = d };
            cb.Ayarla(v, c);
            return cb;
        }

        /// <summary>Seviye noktaları: dolu olanlar renkli.</summary>
        public static VisualElement Seviyeler(VisualElement ust, int dolu, int toplam, Color renk)
        {
            var k = El(ust, "seviyeler");
            SeviyeAyarla(k, dolu, toplam, renk);
            return k;
        }

        public static void SeviyeAyarla(VisualElement k, int dolu, int toplam, Color renk)
        {
            while (k.childCount < toplam) El(k, "seviye");
            while (k.childCount > toplam) k.RemoveAt(k.childCount - 1);
            for (int i = 0; i < toplam; i++)
                Zemin(k[i], i < dolu ? renk : Ton(0.14f));
        }

        /// <summary>Kendi çizdiğimiz onay kutusu (varsayılan Toggle tema ile uyumsuz).</summary>
        public class Onay
        {
            public VisualElement kok, kutu, isaret;
            public Label yazi;
            public Func<bool> oku;
            public Action<bool> yaz;
            /// <summary>u196: renk satır içi değil; işaretliyken kutu yalnız "secili" sınıfını alır (Yazici.SinifliSecim, giriş ekranı Ayarlar).</summary>
            public bool sinifli;
            public void Yenile()
            {
                bool v = oku();
                Goster(isaret, v);
                if (sinifli)
                {
                    kutu.EnableInClassList("secili", v);
                    if (kutu.style.backgroundColor.keyword != StyleKeyword.Null)
                    {
                        kutu.style.backgroundColor = StyleKeyword.Null;
                        kutu.style.borderTopColor = kutu.style.borderBottomColor = kutu.style.borderLeftColor = kutu.style.borderRightColor = StyleKeyword.Null;
                    }
                    return;
                }
                // u312: kutunun kenarı panelle ayrışan şirket rengi (beyaz / krem şirket renginde de görünsün), işaret renkli zeminde okunur renk
                Zemin(kutu, v ? UITheme.Accent : new Color(0, 0, 0, 0));
                kutu.style.borderTopColor = kutu.style.borderBottomColor = kutu.style.borderLeftColor = kutu.style.borderRightColor =
                    v ? UITheme.AccentCizgi : Ton(0.4f);
                if (v) isaret.style.unityBackgroundImageTintColor = UITheme.AccentText;   // doku OnayIsareti'nin tik çizimi; yalnız tonu
            }
        }

        public static Onay OnayEkle(VisualElement ust, string metin, Func<bool> oku, Action<bool> yaz)
        {
            var o = new Onay { oku = oku, yaz = yaz };
            o.kok = El(ust, "onay");
            o.kutu = El(o.kok, "onay-kutu");
            o.isaret = Simge(o.kutu, Icons.Kind.Close, Color.white, 0f, "onay-isaret");
            OnayIsareti(o.isaret);
            o.yazi = Yazi(o.kok, metin, "onay-yazi");
            Tikla(o.kok, () => { o.yaz(!o.oku()); o.Yenile(); });
            o.Yenile();
            return o;
        }

        static Texture2D onayTex;

        /// <summary>Tik işareti (çalışma anında çizilir).</summary>
        static void OnayIsareti(VisualElement e)
        {
            if (onayTex == null)
            {
                const int n = 48;
                onayTex = new Texture2D(n, n, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
                var px = new Color32[n * n];
                Vector2 a = new Vector2(0.18f, 0.52f), b = new Vector2(0.42f, 0.28f), c = new Vector2(0.84f, 0.74f);
                for (int y = 0; y < n; y++)
                    for (int x = 0; x < n; x++)
                    {
                        var p = new Vector2((x + 0.5f) / n, (y + 0.5f) / n);
                        float d = Mathf.Min(SegMesafe(p, a, b), SegMesafe(p, b, c));
                        float al = Mathf.Clamp01((0.085f - d) * n * 0.6f);
                        px[y * n + x] = new Color32(255, 255, 255, (byte)(al * 255f));
                    }
                onayTex.SetPixels32(px);
                onayTex.Apply();
            }
            e.userData = null;
            e.style.backgroundImage = new StyleBackground(onayTex);
            e.style.unityBackgroundImageTintColor = Color.white;
        }

        static float SegMesafe(Vector2 p, Vector2 a, Vector2 b)
        {
            var ab = b - a;
            float t = Mathf.Clamp01(Vector2.Dot(p - a, ab) / ab.sqrMagnitude);
            return Vector2.Distance(p, a + ab * t);
        }

        /// <summary>Seçenek şeridi (radyo düğmeleri).</summary>
        public class Secenekler
        {
            public VisualElement kok;
            public readonly List<Label> ogeler = new List<Label>();
            public Func<int> oku;
            public void Yenile()
            {
                int s = oku();
                for (int i = 0; i < ogeler.Count; i++)
                {
                    bool sec = i == s;
                    ogeler[i].EnableInClassList("secili", sec);
                    Zemin(ogeler[i], sec ? UITheme.Accent : new Color(0, 0, 0, 0));
                    Renk(ogeler[i], sec ? UITheme.AccentText : Soluk);
                }
            }
        }

        public static Secenekler SecenekEkle(VisualElement ust, string[] adlar, Func<int> oku, Action<int> yaz)
        {
            var s = new Secenekler { oku = oku };
            s.kok = El(ust, "secenekler");
            for (int i = 0; i < adlar.Length; i++)
            {
                int k = i;
                var l = Kalin(s.kok, adlar[i], "secenek");
                l.pickingMode = PickingMode.Position;
                Tikla(l, () => { yaz(k); s.Yenile(); });
                s.ogeler.Add(l);
            }
            s.Yenile();
            return s;
        }

        // ------------------------------------------------------------------ güncelleme

        public static void Metin(TextElement l, string m)
        {
            m = Dil.Yuzde(m ?? "");   // u174: "%41" → "41%" (Türkçe dışında)
            if (l.text != m) l.text = m;
        }

        public static void Goster(VisualElement e, bool goster)
        {
            var d = goster ? DisplayStyle.Flex : DisplayStyle.None;
            if (e.style.display != d) e.style.display = d;
        }

        // u98: boş öğe görünmez sayılır (oyundan ana menüye dönünce arayüz kaldırılırken gelen fare olayı NullReferenceException veriyordu)
        public static bool Gorunur(VisualElement e) => e != null && e.style.display != DisplayStyle.None;

        public static void Zemin(VisualElement e, Color c)
        {
            if (e.style.backgroundColor != c) e.style.backgroundColor = c;
        }

        public static void Renk(VisualElement e, Color c)
        {
            if (e.style.color != c) e.style.color = c;
        }

        public static void Sinif(VisualElement e, string s, bool var) => e.EnableInClassList(s, var);

        public static Color A(Color c, float a) { c.a = a; return c; }

        // ------------------------------------------------------------------ koyu mürekkep teması (16.11 akşam)
        // Kurye.uss'in :root değişkenleriyle aynı renkler. Koddan satır içi verilen renkler buradan gelir: koyu kömür panel
        // üstünde okunur açık tonlar. UITheme.Text/Good/Bad/Warn IMGUI için (harita etiketleri) kaldı;
        // UI Toolkit kodu onların yerine bunları kullanır. (Önce krem kâğıt denendi; açık haritada eridiği için koyu seçildi.)

        /// <summary>
        /// u103: açık tema (HUD v2 "Neşeli tycoon"). Açıkken palet krem panel üstünde okunur koyu tonları verir; kapalıyken
        /// eski koyu mürekkep teması aynen. GameUI.HudV2 ayarını izler (UiHudV2.cs > HudV2Uygula); HudV2.uss'teki
        /// değişkenlerle aynı renkler. Klasik değerler aşağıda K ile başlayan sabitlerde.
        /// </summary>
        public static bool Acik;

        /// <summary>
        /// Toon turu (deneme): oyun içi toon arayüzü açık (GameUI.OyunToon; AnaMenuGaraj.ToonEtkin'i izler, yalnız oyun sürerken).
        /// Açıkken palet düz lacivert panel üstünde okunur doygun / açık tonları verir (aşağıda T ile başlayanlar; OyunToon.uss
        /// değişkenleriyle aynı) ve <see cref="Acik"/> kapalı tutulur (koyu zemin: "koyu tema" kolları çalışır). Kapalıyken
        /// palet bayt bayt eskisi gibi (K / A sabitleri).
        /// </summary>
        public static bool Toon;

        static readonly Color TPanel = new Color32(30, 28, 66, 255), TSerit = new Color32(16, 14, 40, 255), TYazi = new Color32(244, 244, 255, 255),
                              TCerceve = new Color32(104, 102, 178, 255), TSoluk = new Color32(190, 190, 236, 255), TIyi = new Color32(112, 226, 128, 255),
                              TKotu = new Color32(255, 120, 104, 255), TUyari = new Color32(255, 180, 88, 255), THardal = new Color32(252, 206, 96, 255);

        static readonly Color KPanel = new Color32(30, 27, 25, 255), KSerit = new Color32(20, 18, 16, 255), KYazi = new Color32(245, 238, 226, 255),
                              KCerceve = new Color32(8, 7, 6, 255), KSoluk = new Color32(178, 166, 152, 255), KIyi = new Color32(132, 204, 118, 255),
                              KKotu = new Color32(238, 110, 88, 255), KUyari = new Color32(245, 165, 80, 255), KHardal = new Color32(242, 196, 84, 255);
        static readonly Color APanel = new Color32(255, 251, 239, 255), ASerit = new Color32(244, 236, 216, 255), AYazi = new Color32(30, 28, 48, 255),
                              ACerceve = new Color32(150, 140, 116, 255), ASoluk = new Color32(78, 76, 100, 255), AIyi = new Color32(24, 128, 56, 255),
                              AKotu = new Color32(200, 44, 34, 255), AUyari = new Color32(196, 104, 0, 255), AHardal = new Color32(176, 122, 0, 255);

        /// <summary>Panel zemini (pencere, yüzen kutular): kömür; açık temada krem.</summary>
        public static Color PanelRengi => Toon ? TPanel : Acik ? APanel : KPanel;
        /// <summary>Şerit (sol menü, pencerenin arkası): en koyu; açık temada çukur krem.</summary>
        public static Color SeritRengi => Toon ? TSerit : Acik ? ASerit : KSerit;
        /// <summary>Yazı: açık krem; açık temada koyu mürekkep.</summary>
        public static Color YaziRengi => Toon ? TYazi : Acik ? AYazi : KYazi;
        /// <summary>Çerçeve: siyah mürekkep; açık temada yumuşak bej.</summary>
        public static Color Cerceve => Toon ? TCerceve : Acik ? ACerceve : KCerceve;
        /// <summary>Soluk yazı (sıcak gri; açık temada mor-gri).</summary>
        public static Color Soluk => Toon ? TSoluk : Acik ? ASoluk : KSoluk;
        public static Color Notr => Soluk;
        /// <summary>Adaçayı yeşili: kâr, artış, tamam (açık temada koyu yeşil).</summary>
        public static Color Iyi => Toon ? TIyi : Acik ? AIyi : KIyi;
        /// <summary>Kiremit kırmızısı: zarar, hata (açık temada koyu kırmızı).</summary>
        public static Color Kotu => Toon ? TKotu : Acik ? AKotu : KKotu;
        /// <summary>Terracotta turuncu: uyarı, fiyat savaşı (açık temada koyu turuncu).</summary>
        public static Color Uyari => Toon ? TUyari : Acik ? AUyari : KUyari;
        /// <summary>Hardal sarısı (açık temada koyu hardal).</summary>
        public static Color Hardal => Toon ? THardal : Acik ? AHardal : KHardal;

        /// <summary>İnce katman: koyu panelde açık krem, açık panelde koyu mürekkep (üstüne gelme, boş seviye noktası, ince zemin ve çizgi).</summary>
        public static Color Ton(float a) => Toon ? new Color(0.78f, 0.78f, 1f, a) : Acik ? new Color(0.165f, 0.141f, 0.271f, Mathf.Min(0.6f, a * 1.15f)) : new Color(1f, 0.94f, 0.87f, a);

        static float Parlaklik(Color c) => 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;

        /// <summary>
        /// Panel üstünde okunur yazı rengi. Koyu temada: açık renkler aynen kalır; koyu renkler tonu korunarak açılır, koyu gri/siyah
        /// yazı rengine ya da soluğa döner. Açık temada tersi: koyu renkler aynen kalır, açık / pastel renkler tonu korunarak
        /// koyulaştırılır, açık gri/beyaz yazı rengine ya da soluğa döner. Oyun verisinden gelen (dükkan, olay, etkinlik) renkler için.
        /// Renkli zemin üstündeki yazıya (şirket rengi düğme, açık hap) uygulanmaz.
        /// </summary>
        public static Color Okunur(Color c)
        {
            float l = Parlaklik(c);
            float doy = Mathf.Max(c.r, Mathf.Max(c.g, c.b)) - Mathf.Min(c.r, Mathf.Min(c.g, c.b));
            Color r;
            if (Acik)
            {
                if (l <= 0.30f) return c;
                if (doy < 0.15f) r = l > 0.75f ? YaziRengi : Soluk;
                else r = Color.Lerp(c, new Color(0.08f, 0.06f, 0.14f), Mathf.Clamp01((l - 0.24f) / Mathf.Max(0.05f, l)));
                r.a = c.a;
                return r;
            }
            if (l >= 0.42f) return c;
            if (doy < 0.15f) r = l < 0.2f ? YaziRengi : Soluk;
            else r = Color.Lerp(c, Color.white, (0.5f - l) / (1f - l));
            r.a = c.a;
            return r;
        }

        public static string Ft(long v) => GameData.Ft(v);

        /// <summary>
        /// Anahtarlı liste eşitleyici: listedeki her öğe için bir satır tutar; yeni öğeye satır açar, gideni siler,
        /// sırayı listeye uydurur ve her satırı günceller. Satırlar yeniden kurulmadığı için üstüne gelme ve tıklama bozulmaz.
        /// </summary>
        public class Liste<TAnahtar, TOge, TSatir> where TSatir : class
        {
            readonly VisualElement kap;
            readonly Func<TOge, TAnahtar> anahtar;
            readonly Func<TOge, TSatir> kur;
            readonly Func<TSatir, VisualElement> eleman;
            readonly Action<TSatir, TOge> guncelle;
            readonly Dictionary<TAnahtar, TSatir> satirlar = new Dictionary<TAnahtar, TSatir>();
            readonly HashSet<TAnahtar> gorulen = new HashSet<TAnahtar>();
            readonly List<TAnahtar> silinecek = new List<TAnahtar>();

            public Liste(VisualElement kap, Func<TOge, TAnahtar> anahtar, Func<TOge, TSatir> kur,
                         Func<TSatir, VisualElement> eleman, Action<TSatir, TOge> guncelle)
            {
                this.kap = kap; this.anahtar = anahtar; this.kur = kur; this.eleman = eleman; this.guncelle = guncelle;
            }

            public int Sayi => satirlar.Count;

            public void Esitle(IEnumerable<TOge> ogeler)
            {
                gorulen.Clear();
                int i = 0;
                foreach (var o in ogeler)
                {
                    var k = anahtar(o);
                    if (!gorulen.Add(k)) continue;
                    if (!satirlar.TryGetValue(k, out var s))
                    {
                        s = kur(o);
                        satirlar[k] = s;
                    }
                    var e = eleman(s);
                    if (e.parent != kap || kap.IndexOf(e) != i)
                    {
                        if (e.parent != null) e.RemoveFromHierarchy();
                        kap.Insert(Mathf.Min(i, kap.childCount), e);
                    }
                    guncelle(s, o);
                    i++;
                }
                silinecek.Clear();
                foreach (var kv in satirlar) if (!gorulen.Contains(kv.Key)) silinecek.Add(kv.Key);
                foreach (var k in silinecek)
                {
                    eleman(satirlar[k]).RemoveFromHierarchy();
                    satirlar.Remove(k);
                }
            }

            public void Temizle()
            {
                foreach (var s in satirlar.Values) eleman(s).RemoveFromHierarchy();
                satirlar.Clear();
            }
        }
    }
}
