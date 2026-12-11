using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Resimde bir dikdörtgen (0–1; x sağa, y aşağı).</summary>
    [Serializable]
    public class KsAlan { public float x0, y0, x1, y1; }

    /// <summary>Şirket rengine boyanan katman: katman_&lt;kod&gt;.png, renk 0 = ana / 1 = ikincil, sahne.png içindeki yeri (0–1).</summary>
    [Serializable]
    public class KsKatman { public string kod; public int renk; public float x0, y0, x1, y1; }

    /// <summary>
    /// Sahnedeki basılı arma (teslimat çantasının önü / yanı): arayüz şirketin harfini bu dörtgene yazar. cx, cy merkez; ux, uy
    /// merkezden sağ kenarın ortasına, vx, vy merkezden alt kenarın ortasına (0–1; x resmin genişliğine, y yüksekliğine göre).
    /// r, g, b: armanın ışığı (ikincil katmanın parlaklığı); harfin rengi ana renk × bu ışık.
    /// </summary>
    [Serializable]
    public class KsArma { public string kod; public float cx, cy, ux, uy, vx, vy; public float r = 1f, g = 1f, b = 1f; }

    /// <summary>
    /// Kurulum sahnesinin yerleşimi (Resources/UI/Kurulum/yerlesim.json). Dosyayı Blender betiği (Tools/Blender/kurulum_sahne.py)
    /// yazar: tabelanın yeri kameradan, katmanların yeri maskenin kırpıldığı dikdörtgenden. Dosya yoksa tabela varsayılan yerde,
    /// katman yok (sahne beyaz parçalarla görünür).
    /// </summary>
    [Serializable]
    public class KurulumSahneYerlesim
    {
        public int surum, genislik, yukseklik;
        /// <summary>Pencere oranı resimden farklıyken taşan kısmın ne kadarı soldan / üstten kırpılır (0–1).</summary>
        public float hizaX = 0.08f, hizaY = 0.30f;
        public KsAlan tabela;
        public KsKatman[] katmanlar;
        /// <summary>Tıklanabilir nesneler ve kare dizileri (UiKurulumEtkilesim.cs); eski yerlesim.json'da yok (boş).</summary>
        public KsEtkilesim[] etkilesimler;
        /// <summary>Güneş hüzmesinin resimdeki alanı (toz parıltıları); yoksa toz çizilmez.</summary>
        public KsAlan toz;
        /// <summary>Çantadaki armalar (şirketin harfi yazılır); eski yerlesim.json'da yok (boş).</summary>
        public KsArma[] armalar;

        public static KurulumSahneYerlesim Yukle()
        {
            KurulumSahneYerlesim y = null;
            var ta = Resources.Load<TextAsset>("UI/Kurulum/yerlesim");
            if (ta != null)
            {
                try { y = JsonUtility.FromJson<KurulumSahneYerlesim>(ta.text); }
                catch (Exception ex) { Debug.LogWarning("Kurulum sahnesi: yerlesim.json okunamadı, varsayılan yerleşim: " + ex.Message); }   // dil:yok
            }
            if (y == null) y = new KurulumSahneYerlesim();
            if (y.tabela == null || y.tabela.x1 <= y.tabela.x0 || y.tabela.y1 <= y.tabela.y0)
                y.tabela = new KsAlan { x0 = 0.1854f, y0 = 0.2072f, x1 = 0.4528f, y1 = 0.333f };
            if (y.katmanlar == null) y.katmanlar = new KsKatman[0];
            if (y.etkilesimler == null) y.etkilesimler = new KsEtkilesim[0];
            if (y.armalar == null) y.armalar = new KsArma[0];
            y.hizaX = Mathf.Clamp01(y.hizaX);
            y.hizaY = Mathf.Clamp01(y.hizaY);
            return y;
        }
    }

    /// <summary>
    /// "Kurye Şirketini Kur" ekranının 3D sahnesi: Resources/UI/Kurulum/sahne.png (garaj ofisi, 1920×1080), şirket rengine boyanan
    /// katman_*.png ve yerlesim.json. Unity'de Kurye Tycoon > Blender > Kurulum sahnesini üret (Tools/Blender/kurulum_sahne.py).
    /// sahne.png ya da stil (Resources/UI/Arayuz/Kurulum3D.uss) yoksa Sahne null döner ve ekran eski düz görünümle kurulur.
    /// </summary>
    public static class KurulumSahneGorselleri
    {
        static bool arandi;
        static Texture2D sahne;
        static StyleSheet stil;
        static KurulumSahneYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> katmanlar = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; sahne = null; stil = null; yerlesim = null; katmanlar.Clear(); }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            sahne = Resources.Load<Texture2D>("UI/Kurulum/sahne");
            stil = Resources.Load<StyleSheet>("UI/Arayuz/Kurulum3D");
            if (sahne == null) return;   // sessizce: eski görünüm
            if (stil == null) { Debug.LogWarning("Kurye Tycoon · kurulum sahnesi stili bulunamadı: Resources/UI/Arayuz/Kurulum3D.uss"); sahne = null; return; }   // dil:yok
            yerlesim = KurulumSahneYerlesim.Yukle();
        }

        public static Texture2D Sahne { get { Ara(); return sahne; } }
        public static StyleSheet Stil { get { Ara(); return stil; } }
        public static KurulumSahneYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        /// <summary>Resources/UI/Kurulum/katman_&lt;kod&gt;.png (yoksa null: o katman çizilmez).</summary>
        public static Texture2D Katman(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (katmanlar.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/Kurulum/katman_" + kod);
            katmanlar[kod] = t;
            return t;
        }
    }

    /// <summary>
    /// Yeni oyun ("Kurye Şirketini Kur") ekranının 3D sahneli görünümü. Blender'da önceden render edilmiş garaj ofisi
    /// (sahne.png) bütün ekranı kaplar ("cover"); form sağda koyu cam + pirinç kenarlı panellerde, sol yarı sahneye kalır.
    /// ŞİRKET RENGİ CANLI: boyanabilir parçalar (mont, çanta, bisiklet, tabela) ayrı saydam katmanlarda (gri tonlu ışık);
    /// katman sahnenin üstüne birebir oturur ve -unity-background-image-tint-color ile ana / ikincil renge boyanır. Tabelaya
    /// şirketin logosu (ilk harf) ve adı yazılır (arka duvar kameraya dik: tabela resimde düz bir dikdörtgen). Teslimat
    /// çantasının basılı armalarına (ikincil renk) da harf yazılır; arma eğik durduğu için harf armanın dörtgenine oturtulur.
    /// Form parçaları UiKurulum.cs'tekilerle aynı (SirketKutusuKur, OyunKutusuKur, RenkSatiriKur, KurSecimKur...): işlev birebir,
    /// yalnız yerleşim ve görünüm (Resources/UI/Arayuz/Kurulum3D.uss) farklı. Görseller yoksa KsKokKur false döner ve
    /// KurulumKokKur eski görünümü kurar.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Kurulum ekranı 3D sahneyle kuruldu (form parçaları renkleri USS'ten alır, satır içi boyamaz).</summary>
        bool ksAktif;
        VisualElement ksKok, ksTuval, ksTabela, ksTabelaLogo;
        Label ksTabelaHarf, ksTabelaAd;
        readonly List<VisualElement> ksKatmanEl = new List<VisualElement>();
        readonly List<int> ksKatmanRenk = new List<int>();
        Texture2D ksDoku;
        KurulumSahneYerlesim ksYer;
        Color ksSonAna, ksSonIkincil;
        string ksSonAd;
        bool ksBoyandi;
        float ksTabelaG, ksTabelaY;   // tabelanın ekrandaki boyu (panel px)

        /// <summary>Çanta armasına yazılan harf: dış (döndür) > orta (ölçekle) > iç (döndür) > harf.</summary>
        class KsArmaEl { public KsArma a; public VisualElement dis, orta, ic; public Label harf; }
        readonly List<KsArmaEl> ksArmalar = new List<KsArmaEl>();

        /// <summary>
        /// KurulumKokKur'dan: sahne görselleri varsa yeni oyun ekranını 3D sahneyle kurar (kurulumKok ve bütün "kur*" alanları
        /// dolar) ve true döner. Yoksa hiçbir şey kurmadan false döner.
        /// </summary>
        bool KsKokKur(VisualElement root)
        {
            ksAktif = false;
            var doku = KurulumSahneGorselleri.Sahne;
            var stil = KurulumSahneGorselleri.Stil;
            if (doku == null || stil == null) return false;
            ksAktif = true;
            ksDoku = doku;
            ksYer = KurulumSahneGorselleri.Yerlesim;
            ksBoyandi = false;
            ksSonAd = null;
            ksKatmanEl.Clear();
            ksKatmanRenk.Clear();

            var kok = U.El(root, "kurulum-zemin", "ks-kok");
            kok.styleSheets.Add(stil);
            kok.style.backgroundColor = new Color(0.047f, 0.035f, 0.027f);   // açık temadaki mavi-gri zemini ezer (sahnenin altında)
            ksKok = kok;

            // Sahne ve boyanan katmanlar (yer ve boy KsOlcekle'den; katmanlar tuvalin içinde yüzdeyle)
            ksTuval = U.Gecirgen(kok, "ks-tuval");
            ksTuval.style.backgroundImage = new StyleBackground(doku);
            foreach (var k in ksYer.katmanlar)
            {
                if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                var kd = KurulumSahneGorselleri.Katman(k.kod);
                if (kd == null) continue;
                var e = U.Gecirgen(ksTuval, "ks-katman");
                e.style.backgroundImage = new StyleBackground(kd);
                KsYuzdeYer(e, k.x0, k.y0, k.x1, k.y1);
                ksKatmanEl.Add(e);
                ksKatmanRenk.Add(k.renk == 1 ? 1 : 0);
            }
            ksTabela = U.Gecirgen(ksTuval, "ks-tabela");
            KsYuzdeYer(ksTabela, ksYer.tabela.x0, ksYer.tabela.y0, ksYer.tabela.x1, ksYer.tabela.y1);
            ksTabelaLogo = U.Gecirgen(ksTabela, "ks-tabela-logo");
            ksTabelaHarf = U.Kalin(ksTabelaLogo, "K", "ks-tabela-harf");
            ksTabelaAd = U.Kalin(ksTabela, "", "ks-tabela-ad");
            ksTabelaHarf.style.whiteSpace = WhiteSpace.NoWrap;   // ".yazi" (Kurye.uss) satır kırar; tabelada tek satır
            ksTabelaAd.style.whiteSpace = WhiteSpace.NoWrap;
            ksArmalar.Clear();
            foreach (var a in ksYer.armalar)
            {
                if (a == null || (Mathf.Abs(a.ux) + Mathf.Abs(a.uy)) < 1e-5f || (Mathf.Abs(a.vx) + Mathf.Abs(a.vy)) < 1e-5f) continue;
                var k = new KsArmaEl { a = a, dis = U.Gecirgen(ksTuval, "ks-arma") };
                k.orta = U.Gecirgen(k.dis, "ks-arma-orta");
                k.ic = U.Gecirgen(k.orta, "ks-arma-ic");
                k.harf = U.Kalin(k.ic, "K", "ks-arma-harf");
                k.harf.style.whiteSpace = WhiteSpace.NoWrap;
                ksArmalar.Add(k);
            }
            KeKur();   // etkileşimler: sıcak noktalar, kare yamaları, saat ibreleri, toz (UiKurulumEtkilesim.cs)

            // Sol: geri, "Nasıl oynanır?", yükleme hatası, tecrübe kutusu (varsa)
            var sol = U.Gecirgen(kok, "ks-sol");
            var solUst = U.Gecirgen(sol, "ks-sol-ust");
            U.Dugme(solUst, Dil.L("← Kayıtlar"), () => AnaEkranaGec(AnaEkran.Kayitlar), "anamenu-geri");
            NasilKutusuKur(solUst);
            kurHata = U.Yazi(sol, "", "kurulum-hata");
            TecrubeKutusuKur(sol);   // UiRozetPanosu.cs
            U.Gecirgen(kok, "ks-bos");

            // Sağ: başlık ve hikâye, form (iki panel), kayıt yuvası ve başlat
            var sag = U.Gecirgen(kok, "ks-sag");
            var baslik = U.El(sag, "ks-cam", "ks-baslik");
            var basliklar = U.Gecirgen(baslik, "kurulum-ust-yazilar");
            U.Kalin(basliklar, Dil.L("ORDER PLEASE · YENİ OYUN"), "masa-etiket", "kurulum-ust-etiket");
            U.Kalin(basliklar, Dil.L("Kurye Şirketini Kur"), "kurulum-baslik");
            kurHikaye = U.Yazi(basliklar, "", "kurulum-hikaye");
            bool gelistirici = Application.isEditor || Debug.isDebugBuild;
            if (gelistirici) U.Dugme(baslik, Dil.L("Geliştirici testi"), () => testBolumuAcik = true, "kucuk-dg", "kurulum-gelistirici");

            var form = KurKaydir(sag, "ks-form");
            var sira = U.El(form, "kurulum-form-sira");
            SirketKutusuKur(sira);
            OyunKutusuKur(sira);

            var alt = U.El(sag, "ks-cam", "ks-alt");
            var altSira = U.El(alt, "ks-alt-sira");
            var yuva = U.El(altSira, "kurulum-yuva");
            U.Kalin(yuva, Dil.L("YENİ OYUNUN KAYIT YUVASI"), "masa-etiket");
            var yuvalar = new string[SaveSystem.SlotCount];
            for (int i = 0; i < yuvalar.Length; i++) yuvalar[i] = Dil.F("{0}. yuva", i + 1);
            kurYuva = KurSecimKur(yuva, yuvalar, i => newGameSlot = i, false, 0);
            kurBaslaAlt = KurVurguDugme(altSira, Dil.L("Şirketi Kur ve Başla"), "", KurulumBasla, false, "kurulum-dg", "kurulum-basla").alt;
            kurYuvaUyari = U.Yazi(alt, "", "kurulum-yuva-uyari");

            // Pencereler (ekranın üstünde)
            kurNasilPerde = NasilPenceresiKur(kok);
            kurTestPerde = gelistirici ? TestPenceresiKur(kok) : null;

            kok.RegisterCallback<GeometryChangedEvent>(_ => KsOlcekle());
            kurulumKok = kok;
            return true;
        }

        static void KsYuzdeYer(VisualElement e, float x0, float y0, float x1, float y1)
        {
            e.style.left = Length.Percent(x0 * 100f);
            e.style.top = Length.Percent(y0 * 100f);
            e.style.width = Length.Percent((x1 - x0) * 100f);
            e.style.height = Length.Percent((y1 - y0) * 100f);
        }

        /// <summary>
        /// Sahneyi ekrana "cover" serer: oranı korur, ekranı tam kaplar; taşan kısım yerlesim.json'daki hizaya göre kırpılır
        /// (yatayda çoğu sağdan: sağ taraf zaten formun arkasında; dikeyde çoğu alttan: zemin). Katmanlar ve tabela tuvalin
        /// içinde yüzdeyle durduğu için birlikte ölçeklenir. Ekranın boyu değişince (GeometryChangedEvent).
        /// </summary>
        void KsOlcekle()
        {
            if (ksKok == null || ksTuval == null || ksDoku == null || ksYer == null) return;
            var r = ksKok.contentRect;
            if (float.IsNaN(r.width) || float.IsNaN(r.height) || r.width < 1f || r.height < 1f) return;
            float dg0 = Mathf.Max(1, ksDoku.width), dy0 = Mathf.Max(1, ksDoku.height);
            float s = Mathf.Max(r.width / dg0, r.height / dy0);
            float dg = dg0 * s, dy = dy0 * s;
            ksTuval.style.left = -(dg - r.width) * ksYer.hizaX;
            ksTuval.style.top = -(dy - r.height) * ksYer.hizaY;
            ksTuval.style.width = dg;
            ksTuval.style.height = dy;
            ksTabelaG = (ksYer.tabela.x1 - ksYer.tabela.x0) * dg;
            ksTabelaY = (ksYer.tabela.y1 - ksYer.tabela.y0) * dy;
            KsTabelaBoy();
            KsArmaYerles(dg, dy);
        }

        /// <summary>
        /// Çanta armalarındaki harfi armanın perspektifine oturtur. Arma resimde bir paralelkenar: yerel kare (L x L px) →
        /// [U V] / L doğrusal dönüşümü (U: sağ kenar, V: alt kenar yönü, px). UI Toolkit'te eğme yok; dönüşüm 2x2 tekil değer
        /// ayrışımıyla döndür(θ) · ölçekle(s1, s2) · döndür(φ) yazılır ve iç içe üç elemana dağıtılır (hepsinin dönme noktası merkez).
        /// </summary>
        void KsArmaYerles(float dg, float dy)
        {
            foreach (var k in ksArmalar)
            {
                var a = k.a;
                float ux = 2f * a.ux * dg, uy = 2f * a.uy * dy, vx = 2f * a.vx * dg, vy = 2f * a.vy * dy;
                float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
                float m00 = ux / L, m01 = vx / L, m10 = uy / L, m11 = vy / L;      // yerel (1,0) -> (m00, m10), (0,1) -> (m01, m11)
                float e = (m00 + m11) * 0.5f, f = (m00 - m11) * 0.5f, g = (m10 + m01) * 0.5f, h = (m10 - m01) * 0.5f;
                float q = Mathf.Sqrt(e * e + h * h), r = Mathf.Sqrt(f * f + g * g);
                float a1 = Mathf.Atan2(g, f), a2 = Mathf.Atan2(h, e);
                float teta = (a2 + a1) * 0.5f, fi = (a2 - a1) * 0.5f;
                k.dis.style.left = a.cx * dg - L * 0.5f;
                k.dis.style.top = a.cy * dy - L * 0.5f;
                k.dis.style.width = L;
                k.dis.style.height = L;
                k.dis.style.rotate = new Rotate(new Angle(teta * Mathf.Rad2Deg, AngleUnit.Degree));
                k.orta.style.scale = new Scale(new Vector3(q + r, q - r, 1f));
                k.ic.style.rotate = new Rotate(new Angle(fi * Mathf.Rad2Deg, AngleUnit.Degree));
                k.harf.style.fontSize = L * 0.62f;
            }
        }

        /// <summary>Tabeladaki logo ve yazının boyu: tabelanın ekrandaki boyuna ve adın uzunluğuna göre (uzun ad küçülür, taşmaz).</summary>
        void KsTabelaBoy()
        {
            if (ksTabela == null || ksTabelaG < 1f || ksTabelaY < 1f) return;
            float ic = ksTabelaG * 0.84f;                    // kenardaki çizginin içi
            float logo = ksTabelaY * 0.50f;
            float ara = ksTabelaY * 0.14f;
            int n = Mathf.Max(5, (ksSonAd ?? "").Length);
            float yazi = Mathf.Min(ksTabelaY * 0.40f, (ic - logo - ara) / (n * 0.62f));
            yazi = Mathf.Max(6f, yazi);
            ksTabelaLogo.style.width = logo;
            ksTabelaLogo.style.height = logo;
            float yay = logo * 0.22f;
            ksTabelaLogo.style.borderTopLeftRadius = yay;
            ksTabelaLogo.style.borderTopRightRadius = yay;
            ksTabelaLogo.style.borderBottomLeftRadius = yay;
            ksTabelaLogo.style.borderBottomRightRadius = yay;
            ksTabelaHarf.style.fontSize = logo * 0.62f;
            ksTabelaAd.style.fontSize = yazi;
            ksTabelaAd.style.marginLeft = ara;
        }

        /// <summary>Katmanı boyayan renk: şirket rengi, tam siyahta bile gölge / parlama biraz seçilsin diye tabanı hafif kaldırılmış.</summary>
        static Color KsTon(Color c) => new Color(c.r * 0.94f + 0.06f, c.g * 0.94f + 0.06f, c.b * 0.94f + 0.06f, 1f);

        /// <summary>KurulumYaz'dan her kare: renk ya da ad değiştiyse sahnedeki katmanları ve tabelayı günceller.</summary>
        void KsYaz()
        {
            if (!ksAktif || ksTuval == null) return;
            if (!ksBoyandi || ksSonAna != primary || ksSonIkincil != secondary)
            {
                ksBoyandi = true;
                ksSonAna = primary;
                ksSonIkincil = secondary;
                for (int i = 0; i < ksKatmanEl.Count; i++)
                    ksKatmanEl[i].style.unityBackgroundImageTintColor = KsTon(ksKatmanRenk[i] == 1 ? secondary : primary);
                // Tabela yazısı boyanmış (ışık almış) levhanın üstünde: düz arayüz rengi biraz kısılır, sahneye otursun
                Color yazi = U.A(Color.Lerp(secondary, Color.black, 0.10f), 0.96f);
                ksTabelaAd.style.color = yazi;
                ksTabelaLogo.style.backgroundColor = yazi;
                ksTabelaHarf.style.color = U.A(Color.Lerp(primary, Color.black, 0.12f), 1f);
                // çanta armasındaki harf: baskı gibi ana renk, armanın ışığıyla (ikincil katman da aynı ışıkla boyanır)
                var ton = KsTon(primary);
                foreach (var k in ksArmalar)
                    k.harf.style.color = new Color(ton.r * k.a.r, ton.g * k.a.g, ton.b * k.a.b, 0.96f);
            }
            string ad = companyName.Trim();
            if (ad != ksSonAd)
            {
                ksSonAd = ad;
                U.Metin(ksTabelaHarf, string.IsNullOrEmpty(ad) ? "K" : ad.Substring(0, 1).ToUpper());
                foreach (var k in ksArmalar) U.Metin(k.harf, string.IsNullOrEmpty(ad) ? "K" : ad.Substring(0, 1).ToUpper());
                U.Metin(ksTabelaAd, ad);
                KsTabelaBoy();
            }
            KeYaz();   // etkileşim kareleri (UiKurulumEtkilesim.cs)
        }

        /// <summary>KurulumKaldir'dan: sahne elemanları ekranla birlikte yok edildi.</summary>
        void KsSifirla()
        {
            ksAktif = false;
            ksKok = ksTuval = ksTabela = ksTabelaLogo = null;
            ksTabelaHarf = ksTabelaAd = null;
            ksKatmanEl.Clear();
            ksKatmanRenk.Clear();
            ksArmalar.Clear();
            ksDoku = null;
            ksYer = null;
            ksSonAd = null;
            ksBoyandi = false;
            KeSifirla();
        }
    }
}
