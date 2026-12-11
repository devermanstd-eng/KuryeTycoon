using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Garaj sahnesinde bir dikdörtgen (0–1; x sağa, y aşağı).</summary>
    [Serializable]
    public class AmgAlan
    {
        public float x0, y0, x1, y1;
        public bool Gecerli => x1 > x0 && y1 > y0;
    }

    /// <summary>Şirket rengine boyanan katman: garaj_katman_&lt;kod&gt;.png, renk 0 = ana / 1 = ikincil, garaj.png içindeki yeri (0–1).</summary>
    [Serializable]
    public class AmgKatman { public string kod; public int renk; public float x0, y0, x1, y1; }

    /// <summary>Güneş hüzmesi: alanı (x0..y1), ekseni (ax, ay → bx, by; kepenk aralığından zemine) ve yarı eni (resim genişliğinin oranı).</summary>
    [Serializable]
    public class AmgHuzme { public float x0, y0, x1, y1, ax, ay, bx, by, genislik; }

    /// <summary>
    /// Çantadaki basılı arma (önü / yanı): arayüz son oyunun şirket harfini bu dörtgene yazar (kurulumdaki KsArma ile aynı alanlar).
    /// cx, cy merkez; ux, uy merkezden sağ kenar ortasına; vx, vy merkezden alt kenar ortasına (0–1; x genişliğe, y yüksekliğe
    /// göre); r, g, b armanın ışığı (harfin rengi ana renk × bu ışık).
    /// </summary>
    [Serializable]
    public class AmgArma { public string kod; public float cx, cy, ux, uy, vx, vy; public float r = 1f, g = 1f, b = 1f; }

    /// <summary>
    /// u225: kurulum ekranındaki şirket tabelasının garaj sahnesindeki (sağ yan duvar) resim köşeleri: a sol üst, b sağ üst, c sağ alt,
    /// d sol alt (tabelanın önünde durana göre; 0–1). oran: tabelanın eni / boyu; r, g, b levhanın ışığı (yazı renkleri bununla
    /// çarpılır). Tabela eğik durduğu için logo ve ad bu dörtgene perspektifle (homografi) yazılır.
    /// </summary>
    [Serializable]
    public class AmgTabela
    {
        public float ax, ay, bx, by, cx, cy, dx, dy;
        public float oran = 3.78f;
        public float r = 1f, g = 1f, b = 1f;
        public bool Gecerli => (Mathf.Abs(bx - ax) + Mathf.Abs(by - ay)) > 1e-4f && (Mathf.Abs(dx - ax) + Mathf.Abs(dy - ay)) > 1e-4f
                               && (Mathf.Abs(cx - ax) + Mathf.Abs(cy - ay)) > 1e-4f;
    }

    /// <summary>
    /// Ana menü garaj sahnesinin yerleşimi (Resources/UI/AnaMenu/garaj_yerlesim.json). Dosyayı Blender betiği
    /// (Tools/Blender/ana_menu_garaj.py) yazar. Yoksa ya da okunamazsa betiğin kamerasından hesaplanmış varsayılanlar kullanılır.
    /// </summary>
    [Serializable]
    public class AnaMenuGarajYerlesim
    {
        public int surum, genislik = 1920, yukseklik = 1080;
        /// <summary>Pencere oranı resimden farklıyken taşan kısmın ne kadarı soldan / üstten kırpılır (0–1).</summary>
        public float hizaX = 0.5f, hizaY = 0.35f;
        public AmgKatman[] katmanlar;
        /// <summary>garaj_floresan.png'nin (floresan sönükken o bölge) yeri.</summary>
        public AmgAlan floresan;
        /// <summary>Floresan tüpün yeri (parıltı).</summary>
        public AmgAlan floresanTup;
        /// <summary>Kepenk aralığı (akşam güneşinin girdiği yer).</summary>
        public AmgAlan kapi;
        public AmgHuzme huzme;
        /// <summary>Çantadaki armalar (harf yazılır); eski garaj_yerlesim.json'da yok (boş: armalar harfsiz kalır).</summary>
        public AmgArma[] armalar;
        /// <summary>u225: kurulum tabelası (sağ yan duvarda); eski garaj_yerlesim.json'da yok (geçersiz: tabelaya yazı yazılmaz).</summary>
        public AmgTabela tabela;
        /// <summary>u227: gün dönemi / yağmur yamalarının (garaj_isik_&lt;kod&gt;.png) yeri; eski dosyada yok (yamasız: taban).</summary>
        public AmgAlan isik;
        /// <summary>u227: yazılan varyant kodları (sabah, ogle, ikindi, aksam, gece, yagmur, yagmur_gece).</summary>
        public string[] isikVaryantlar;

        public static AnaMenuGarajYerlesim Yukle()
        {
            AnaMenuGarajYerlesim y = null;
            var ta = Resources.Load<TextAsset>("UI/AnaMenu/garaj_yerlesim");
            if (ta != null)
            {
                try { y = JsonUtility.FromJson<AnaMenuGarajYerlesim>(ta.text); }
                catch (Exception ex) { Debug.LogWarning("Ana menü garajı: garaj_yerlesim.json okunamadı, varsayılan yerleşim: " + ex.Message); }   // dil:yok
            }
            if (y == null) y = new AnaMenuGarajYerlesim();
            if (y.katmanlar == null) y.katmanlar = new AmgKatman[0];
            if (y.armalar == null) y.armalar = new AmgArma[0];
            if (y.isik == null) y.isik = new AmgAlan();
            if (y.isikVaryantlar == null) y.isikVaryantlar = new string[0];
            if (y.floresan == null) y.floresan = new AmgAlan();
            if (y.floresanTup == null || !y.floresanTup.Gecerli) y.floresanTup = new AmgAlan { x0 = 0.428f, y0 = 0.046f, x1 = 0.549f, y1 = 0.066f };
            if (y.kapi == null || !y.kapi.Gecerli) y.kapi = new AmgAlan { x0 = 0.389f, y0 = 0.422f, x1 = 0.585f, y1 = 0.613f };
            if (y.huzme == null || y.huzme.x1 <= y.huzme.x0 || y.huzme.y1 <= y.huzme.y0)
                y.huzme = new AmgHuzme { x0 = 0.064f, y0 = 0.422f, x1 = 0.585f, y1 = 0.952f, ax = 0.492f, ay = 0.513f, bx = 0.426f, by = 0.724f, genislik = 0.088f };
            y.hizaX = Mathf.Clamp01(y.hizaX);
            y.hizaY = Mathf.Clamp01(y.hizaY);
            if (y.genislik <= 0) y.genislik = 1920;
            if (y.yukseklik <= 0) y.yukseklik = 1080;
            return y;
        }
    }

    /// <summary>
    /// Ana menünün garaj arka planı: kurulum ekranı ve ödül duvarıyla aynı garajın kepenkli duvarı, akşam (Blender'da önceden
    /// render edilmiş; Unity'de Kurye Tycoon > Blender > Ana menü garajını üret, Tools/Blender/ana_menu_garaj.py).
    /// Dosyalar Resources/UI/AnaMenu/: garaj.png (sahne), garaj_bulanik.png (alt ekranlar), garaj_katman_ana / _ikincil.png
    /// (bisiklet ve çanta: son oyunun şirket rengine boyanır), garaj_floresan.png (floresan sönükken; kırpışma), garaj_yerlesim.json.
    /// ŞİMDİLİK ANAHTARI: <see cref="Kullan"/>. false ya da garaj.png yoksa ana menü eski sokak görünümüyle kurulur (statik
    /// arka.png ve ayar açıksa hareketli 3D sahne, AnaMenuKosu.cs). Garaj kullanılırken 3D sokak sahnesi hiç kurulmaz.
    /// </summary>
    public static class AnaMenuGaraj
    {
        /// <summary>true: ana menü garaj arka planıyla (varsayılan). false: eski sokak (statik görsel + hareketli 3D sahne).</summary>
        public static readonly bool Kullan = true;

        static bool arandi;
        static Texture2D sahne, bulanik, floresanSonuk;
        static AnaMenuGarajYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> katmanlar = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; sahne = null; bulanik = null; floresanSonuk = null; yerlesim = null; katmanlar.Clear(); isikYamalari.Clear(); }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            if (!Kullan) return;
            sahne = Resources.Load<Texture2D>("UI/AnaMenu/garaj");
            if (sahne == null) return;   // henüz render edilmedi: sessizce eski görünüm
            bulanik = Resources.Load<Texture2D>("UI/AnaMenu/garaj_bulanik");
            floresanSonuk = Resources.Load<Texture2D>("UI/AnaMenu/garaj_floresan");
            yerlesim = AnaMenuGarajYerlesim.Yukle();
        }

        /// <summary>Ana menü garajla kurulacak mı: anahtar açık, garaj.png ve ana menü stili (AnaMenu.uss) var.</summary>
        public static bool Aktif { get { Ara(); return sahne != null && AnaMenuGorselleri.Stil != null; } }
        public static Texture2D Sahne { get { Ara(); return sahne; } }
        /// <summary>Sahnenin bulanık, karartılmış kopyası (Kayıtlı oyunlar ve Ayarlar'ın arka planı). Yoksa null.</summary>
        public static Texture2D Bulanik { get { Ara(); return bulanik; } }
        /// <summary>Floresan sönükken onun yaktığı bölge (yoksa null: kırpışma yalnız parıltıyla).</summary>
        public static Texture2D FloresanSonuk { get { Ara(); return floresanSonuk; } }
        public static AnaMenuGarajYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        static readonly Dictionary<string, Texture2D> isikYamalari = new Dictionary<string, Texture2D>();

        /// <summary>u227: Resources/UI/AnaMenu/garaj_isik_&lt;kod&gt;.png (gün dönemi / yağmur yaması; yoksa null).</summary>
        public static Texture2D IsikYamasi(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (isikYamalari.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/AnaMenu/garaj_isik_" + kod);
            isikYamalari[kod] = t;
            return t;
        }

        /// <summary>Resources/UI/AnaMenu/garaj_katman_&lt;kod&gt;.png (yoksa null: o katman çizilmez).</summary>
        public static Texture2D Katman(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (katmanlar.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/AnaMenu/garaj_katman_" + kod);
            katmanlar[kod] = t;
            return t;
        }
    }

    /// <summary>
    /// Ana menünün garaj görünümü (UiAnaMenu.cs çağırır; yalnız <see cref="AnaMenuGaraj.Aktif"/> iken):
    ///  • Sahne ekranı "cover" kaplar (tuval; yeri ve boyu AmgOlcekle'den), şirket rengi katmanları tuvalin içinde yüzdeyle.
    ///  • Canlılık (AmgCanlandir, menü açıkken her ~33 ms): sahnede çok yavaş yakınlaşma; ortadaki floresan menü açılınca
    ///    kırpışarak yanar, sonra arada bir kısa kırpışır (garaj_floresan.png'nin saydamlığı + tüpte serin parıltı); kepenk
    ///    aralığından giren akşam güneşi yavaşça "nefes alır" (bulut geçiyor gibi) ve hüzmede toz taneleri süzülür (UiToz).
    ///  • Menü paneli, ipucu ve son oyun kartı kurulum ekranı / ödül duvarıyla aynı koyu sıcak cam ve pirinç kenarla
    ///    (AnaMenu.uss > "am-garaj"). Düğmeler, işlevleri ve sıraları değişmez.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Ana menü bu kurulumda garaj arka planıyla kuruldu (AnaMenuKur belirler).</summary>
        bool amGaraj;
        VisualElement amgTuval, amgFlYama, amgFlParilti, amgKapiParilti, amgTozKap;
        readonly List<VisualElement> amgKatmanEl = new List<VisualElement>();
        readonly List<int> amgKatmanRenk = new List<int>();
        readonly List<VisualElement> amgToz = new List<VisualElement>();
        AnaMenuGarajYerlesim amgYer;
        Texture2D amgDoku;
        Color amgSonAna, amgSonIkinci;
        bool amgBoyandi;
        float amgYanmaBas, amgDipBas = -10f, amgDipSonraki, amgFlYazilan = -1f;
        System.Random amgRastgele;
        UiToz.Isik amgTozIsik;
        /// <summary>Çanta armasındaki harf: dış (döndür) > orta (ölçekle) > iç (döndür) > harf (kurulumdaki KsArmaEl gibi).</summary>
        class AmgArmaEl { public AmgArma a; public VisualElement dis, orta, ic; public Label harf; }
        readonly List<AmgArmaEl> amgArmalar = new List<AmgArmaEl>();
        string amgSonHarf;
        /// <summary>Kayıt yoksa armaya yazılan harf (oyunun adı; renkler de varsayılan turuncu / krem).</summary>
        const string AmgVarsayilanHarf = "O";   // dil:yok
        /// <summary>Kayıt yoksa tabelaya yazılan ad (oyunun adı).</summary>
        const string AmgVarsayilanAd = "Order Please";   // dil:yok
        /// <summary>Tabeladaki bir öğe (logo karesi ya da tek harf): dış (döndür) > orta (ölçekle) > iç (döndür; logoda zemin) > harf.</summary>
        class AmgKutuEl { public VisualElement dis, orta, ic; public Label harf; }
        AmgKutuEl amgTabLogo;
        readonly List<AmgKutuEl> amgTabHarfler = new List<AmgKutuEl>();
        string amgTabAd;
        float amgDg, amgDy;

        const int AmgTozAdet = 34;
        static readonly Color AmgVarsayilanAna = new Color(0.94f, 0.48f, 0.10f), AmgVarsayilanIkinci = new Color(1f, 0.95f, 0.85f);
        // Floresanın yanması: [an, an) aralıklarında parlaklık (starter birkaç kez çakar), sonra 0,35 sn'de tam parlaklığa ısınır
        static readonly float[] amgYanmaAn = { 0f, 0.08f, 0.20f, 0.26f, 0.40f, 0.47f, 0.56f };
        static readonly float[] amgYanmaSev = { 0.75f, 0.0f, 0.9f, 0.12f, 0.7f, 0.3f };

        static void AmgYuzde(VisualElement e, float x0, float y0, float x1, float y1)
        {
            e.style.left = Length.Percent(x0 * 100f);
            e.style.top = Length.Percent(y0 * 100f);
            e.style.width = Length.Percent((x1 - x0) * 100f);
            e.style.height = Length.Percent((y1 - y0) * 100f);
        }

        /// <summary>Alanı merkezinden genişletip (gx, gy kat) yüzdeyle yerleştirir (parıltılar alanın dışına taşsın).</summary>
        static void AmgYuzdeGenis(VisualElement e, AmgAlan a, float gx, float gy)
        {
            float cx = (a.x0 + a.x1) * 0.5f, cy = (a.y0 + a.y1) * 0.5f;
            float w = (a.x1 - a.x0) * gx * 0.5f, h = (a.y1 - a.y0) * gy * 0.5f;
            AmgYuzde(e, cx - w, cy - h, cx + w, cy + h);
        }

        /// <summary>AnaMenuKur'dan (amGaraj iken): sahne tuvali, katmanlar, floresan yaması ve parıltıları, toz. kok: ana menü kökü.</summary>
        void AmgKur(VisualElement kok)
        {
            amgDoku = AnaMenuGaraj.Sahne;
            amgYer = AnaMenuGaraj.Yerlesim ?? AnaMenuGarajYerlesim.Yukle();
            amgKatmanEl.Clear();
            amgKatmanRenk.Clear();
            amgToz.Clear();
            amgArmalar.Clear();
            amgSonHarf = null;
            amgBoyandi = false;
            amgFlYama = amgFlParilti = amgKapiParilti = amgTozKap = null;
            kok.style.backgroundColor = new Color(0.047f, 0.035f, 0.027f);   // sahne yerleşene kadar garajın loş tonu

            amgTuval = U.Gecirgen(kok, "am-garaj-tuval");
            amgTuval.style.backgroundImage = new StyleBackground(amgDoku);
            AmgIsikKur();   // u227: gün dönemi / yağmur yamaları (tabanın hemen üstünde, katmanların altında)
            foreach (var k in amgYer.katmanlar)
            {
                if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                var kd = AnaMenuGaraj.Katman(k.kod);
                if (kd == null) continue;
                var e = U.Gecirgen(amgTuval, "am-garaj-katman");
                e.style.backgroundImage = new StyleBackground(kd);
                AmgYuzde(e, k.x0, k.y0, k.x1, k.y1);
                amgKatmanEl.Add(e);
                amgKatmanRenk.Add(k.renk == 1 ? 1 : 0);
            }
            // Çantanın armalarına şirketin harfi (yer ve perspektif AmgArmaYerles'te; harf ve renk AmgRenkYaz'da)
            foreach (var a in amgYer.armalar)
            {
                if (a == null || (Mathf.Abs(a.ux) + Mathf.Abs(a.uy)) < 1e-5f || (Mathf.Abs(a.vx) + Mathf.Abs(a.vy)) < 1e-5f) continue;
                var k = new AmgArmaEl { a = a, dis = U.Gecirgen(amgTuval, "am-garaj-arma") };
                k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
                k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
                k.harf = U.Kalin(k.ic, AmgVarsayilanHarf, "am-garaj-arma-harf");
                k.harf.style.whiteSpace = WhiteSpace.NoWrap;
                amgArmalar.Add(k);
            }
            // u225: kurulumdaki tabela (sağ yan duvar): son oyunun logosu ve adı, perspektifle (AmgTabelaYerles)
            amgTabLogo = null;
            amgTabHarfler.Clear();
            amgTabAd = null;
            if (amgYer.tabela != null && amgYer.tabela.Gecerli)
            {
                amgTabLogo = AmgKutuKur("am-garaj-tabela-logo");
                U.Metin(amgTabLogo.harf, AmgVarsayilanHarf);
            }
            // Kepenk aralığından giren akşam güneşi: sıcak, yumuşak parıltı (saydamlığı yavaşça değişir)
            amgKapiParilti = U.Gecirgen(amgTuval, "am-garaj-parilti", "kapi");
            amgKapiParilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            AmgYuzdeGenis(amgKapiParilti, amgYer.kapi, 1.5f, 1.7f);
            AmgYagmurKur();   // u227
            // Floresan: sönük yama (yanıkken saydam) ve tüpün serin parıltısı
            var sonuk = AnaMenuGaraj.FloresanSonuk;
            if (sonuk != null && amgYer.floresan.Gecerli)
            {
                amgFlYama = U.Gecirgen(amgTuval, "am-garaj-yama");
                amgFlYama.style.backgroundImage = new StyleBackground(sonuk);
                AmgYuzde(amgFlYama, amgYer.floresan.x0, amgYer.floresan.y0, amgYer.floresan.x1, amgYer.floresan.y1);
            }
            amgFlParilti = U.Gecirgen(amgTuval, "am-garaj-parilti", "floresan");
            amgFlParilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            AmgYuzdeGenis(amgFlParilti, amgYer.floresanTup, 1.35f, 9f);
            // Hüzmede süzülen toz (kurulum ekranındaki ve ödül duvarındaki kod: UiToz)
            var h = amgYer.huzme;
            amgTozKap = U.Gecirgen(amgTuval, "am-garaj-toz");
            AmgYuzde(amgTozKap, h.x0, h.y0, h.x1, h.y1);
            UiToz.Kur(amgTozKap, amgToz, AmgTozAdet, "am-garaj-toz-tane");
            float oran = amgYer.yukseklik / (float)Mathf.Max(1, amgYer.genislik);
            amgTozIsik = (x, y) =>
            {
                // tanenin resimdeki yeri → hüzmenin eksenine (ab) uzaklık (resim genişliği biriminde)
                float ix = h.x0 + x * (h.x1 - h.x0), iy = h.y0 + y * (h.y1 - h.y0);
                float dx = h.bx - h.ax, dy = (h.by - h.ay) * oran;
                float px = ix - h.ax, py = (iy - h.ay) * oran;
                float l2 = dx * dx + dy * dy;
                float s = l2 > 1e-6f ? Mathf.Clamp01((px * dx + py * dy) / l2) : 0f;
                float ex = px - s * dx, ey = py - s * dy;
                float k = Mathf.Clamp01(1f - Mathf.Sqrt(ex * ex + ey * ey) / Mathf.Max(1e-4f, h.genislik));
                return k * k * Mathf.Lerp(1f, 0.4f, s);   // kepenge yakın parlak, zemine doğru söner
            };

            amgRastgele = new System.Random();
            float simdi = Time.unscaledTime;
            amgYanmaBas = simdi + 0.5f;   // menü açılınca floresan kırpışarak yanar
            amgDipBas = -10f;
            amgDipSonraki = amgYanmaBas + 10f + (float)amgRastgele.NextDouble() * 10f;
            amgFlYazilan = -1f;
        }

        /// <summary>Sahneyi ekrana "cover" serer (oran korunur, taşan kısım hizaX / hizaY'ye göre kırpılır). Ekran boyu değişince.</summary>
        void AmgOlcekle()
        {
            if (!amGaraj || amMenu == null || amgTuval == null || amgDoku == null || amgYer == null) return;
            float g = amMenu.layout.width, y = amMenu.layout.height;
            if (float.IsNaN(g) || float.IsNaN(y) || g < 1f || y < 1f) return;
            float dg0 = Mathf.Max(1, amgDoku.width), dy0 = Mathf.Max(1, amgDoku.height);
            float s = Mathf.Max(g / dg0, y / dy0);
            float dg = dg0 * s, dy = dy0 * s;
            amgTuval.style.left = -(dg - g) * amgYer.hizaX;
            amgTuval.style.top = -(dy - y) * amgYer.hizaY;
            amgTuval.style.width = dg;
            amgTuval.style.height = dy;
            amgDg = dg;
            amgDy = dy;
            AmgArmaYerles(dg, dy);
            AmgTabelaYerles();
        }

        /// <summary>Tuvalde perspektifle yerleştirilecek boş öğe (dış > orta > iç > harf); iç'e ek sınıf verilebilir.</summary>
        AmgKutuEl AmgKutuKur(string icSinif = null)
        {
            var k = new AmgKutuEl { dis = U.Gecirgen(amgTuval, "am-garaj-arma") };
            k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
            k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic", icSinif);
            k.harf = U.Kalin(k.ic, "", "am-garaj-arma-harf");
            k.harf.style.whiteSpace = WhiteSpace.NoWrap;
            return k;
        }

        /// <summary>
        /// Birim kareyi (s, t ∈ 0–1; (0,0) a sol üst, (1,0) b, (1,1) c, (0,1) d) tabelanın resimdeki dörtgenine götüren homografi
        /// (0–1 resim koordinatı).
        /// </summary>
        static Vector2 AmgHomografi(AmgTabela T, float s, float t)
        {
            float x0 = T.ax, y0 = T.ay, x1 = T.bx, y1 = T.by, x2 = T.cx, y2 = T.cy, x3 = T.dx, y3 = T.dy;
            float sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3;
            float a11, a21, a31, a12, a22, a32, g = 0f, h = 0f;
            if (Mathf.Abs(sx) < 1e-7f && Mathf.Abs(sy) < 1e-7f)
            {
                a11 = x1 - x0; a21 = x3 - x0; a31 = x0;
                a12 = y1 - y0; a22 = y3 - y0; a32 = y0;
            }
            else
            {
                float dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2;
                float pay = dx1 * dy2 - dx2 * dy1;
                if (Mathf.Abs(pay) < 1e-9f) pay = 1e-9f;
                g = (sx * dy2 - dx2 * sy) / pay;
                h = (dx1 * sy - sx * dy1) / pay;
                a11 = x1 - x0 + g * x1; a21 = x3 - x0 + h * x3; a31 = x0;
                a12 = y1 - y0 + g * y1; a22 = y3 - y0 + h * y3; a32 = y0;
            }
            float w = g * s + h * t + 1f;
            if (Mathf.Abs(w) < 1e-6f) w = 1e-6f;
            return new Vector2((a11 * s + a21 * t + a31) / w, (a12 * s + a22 * t + a32) / w);
        }

        /// <summary>
        /// Öğeyi tabelanın yüzeyinde (s, t) merkezli, kenarı q (tabela boyu = 1 birim) olan kareye oturtur: karenin resimdeki
        /// paralelkenarı (o noktadaki yerel türev) arma gibi döndür · ölçekle · döndür'e ayrılır. Döner: karenin ekrandaki eni (px).
        /// </summary>
        float AmgKutuYerles(AmgKutuEl k, AmgTabela T, float s, float t, float q)
        {
            float W = Mathf.Max(0.5f, T.oran);
            Vector2 p = AmgHomografi(T, s, t);
            Vector2 sol = AmgHomografi(T, s - q * 0.5f / W, t), sag = AmgHomografi(T, s + q * 0.5f / W, t);
            Vector2 ust = AmgHomografi(T, s, t - q * 0.5f), alt = AmgHomografi(T, s, t + q * 0.5f);
            float ux = (sag.x - sol.x) * amgDg, uy = (sag.y - sol.y) * amgDy, vx = (alt.x - ust.x) * amgDg, vy = (alt.y - ust.y) * amgDy;
            float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
            float m00 = ux / L, m01 = vx / L, m10 = uy / L, m11 = vy / L;
            float e = (m00 + m11) * 0.5f, f = (m00 - m11) * 0.5f, g = (m10 + m01) * 0.5f, h = (m10 - m01) * 0.5f;
            float qq = Mathf.Sqrt(e * e + h * h), rr = Mathf.Sqrt(f * f + g * g);
            float a1 = Mathf.Atan2(g, f), a2 = Mathf.Atan2(h, e);
            float teta = (a2 + a1) * 0.5f, fi = (a2 - a1) * 0.5f;
            k.dis.style.left = p.x * amgDg - L * 0.5f;
            k.dis.style.top = p.y * amgDy - L * 0.5f;
            k.dis.style.width = L;
            k.dis.style.height = L;
            k.dis.style.rotate = new Rotate(new Angle(teta * Mathf.Rad2Deg, AngleUnit.Degree));
            k.orta.style.scale = new Scale(new Vector3(qq + rr, qq - rr, 1f));
            k.ic.style.rotate = new Rotate(new Angle(fi * Mathf.Rad2Deg, AngleUnit.Degree));
            return L;
        }

        /// <summary>Harfin yaklaşık eni (yazı boyunun oranı; Inter SemiBold'a yakın): dar, geniş, büyük, boşluk, diğer.</summary>
        static float AmgHarfEni(char c)
        {
            if (c == ' ') return 0.28f;
            if ("iIl.,'!|:;jtfr1".IndexOf(c) >= 0) return 0.32f;
            if ("mwMW".IndexOf(c) >= 0) return 0.86f;
            if (char.IsUpper(c) || char.IsDigit(c)) return 0.66f;
            return 0.56f;
        }

        /// <summary>
        /// Tabeladaki logo ve ad (kurulumdaki KsTabelaBoy ile aynı oranlar: iç en 0.84, logo 0.50 boy, ara 0.14 boy, yazı en çok 0.40
        /// boy; uzun ad küçülür): satır ortalanır, her öğe kendi yerindeki perspektife oturtulur.
        /// </summary>
        void AmgTabelaYerles()
        {
            var T = amgYer?.tabela;
            if (T == null || !T.Gecerli || amgTabLogo == null || amgDg < 1f || amgDy < 1f) return;
            float W = Mathf.Max(0.5f, T.oran);
            string ad = amgTabAd ?? "";
            float ic = W * 0.84f, logo = 0.50f, ara = 0.14f;
            float birim = 0f;
            foreach (char c in ad) birim += AmgHarfEni(c);
            float yazi = Mathf.Min(0.40f, (ic - logo - ara) / Mathf.Max(birim, 5f * 0.62f));
            float toplam = logo + (ad.Length > 0 ? ara + birim * yazi : 0f);
            float x = (W - toplam) * 0.5f;
            float L = AmgKutuYerles(amgTabLogo, T, (x + logo * 0.5f) / W, 0.5f, logo);
            amgTabLogo.harf.style.fontSize = L * 0.62f;
            float yay = L * 0.22f;
            amgTabLogo.ic.style.borderTopLeftRadius = yay;
            amgTabLogo.ic.style.borderTopRightRadius = yay;
            amgTabLogo.ic.style.borderBottomLeftRadius = yay;
            amgTabLogo.ic.style.borderBottomRightRadius = yay;
            x += logo + ara;
            const float kare = 1.3f;   // harf kutusunun kenarı / yazı boyu
            for (int i = 0; i < amgTabHarfler.Count && i < ad.Length; i++)
            {
                float en = AmgHarfEni(ad[i]) * yazi;
                float Lh = AmgKutuYerles(amgTabHarfler[i], T, (x + en * 0.5f) / W, 0.5f, yazi * kare);
                amgTabHarfler[i].harf.style.fontSize = Lh / kare;
                x += en;
            }
        }

        /// <summary>Tabelanın adı değişti: harf öğelerini yeniden kurar ve yerleştirir.</summary>
        void AmgTabelaAdYaz(string ad)
        {
            if (amgTabLogo == null || ad == amgTabAd) return;
            amgTabAd = ad;
            foreach (var k in amgTabHarfler) k.dis.RemoveFromHierarchy();
            amgTabHarfler.Clear();
            foreach (char c in ad)
            {
                var k = AmgKutuKur();
                U.Metin(k.harf, c.ToString());
                amgTabHarfler.Add(k);
            }
            U.Metin(amgTabLogo.harf, ad.Length > 0 ? ad.Substring(0, 1).ToUpper() : AmgVarsayilanHarf);
            AmgTabelaYerles();
            amgBoyandi = false;   // yeni harflerin rengi de yazılsın
        }

        /// <summary>
        /// Çanta armalarındaki harfi armanın perspektifine oturtur (kurulumdaki KsArmaYerles ile aynı yöntem). Arma resimde bir
        /// paralelkenar: yerel kare (L x L px) → [U V] / L doğrusal dönüşümü; UI Toolkit'te eğme yok, dönüşüm 2x2 tekil değer
        /// ayrışımıyla döndür(θ) · ölçekle(s1, s2) · döndür(φ) yazılıp iç içe üç elemana dağıtılır. dg, dy: tuvalin boyu (px).
        /// </summary>
        void AmgArmaYerles(float dg, float dy)
        {
            foreach (var k in amgArmalar)
            {
                var a = k.a;
                float ux = 2f * a.ux * dg, uy = 2f * a.uy * dy, vx = 2f * a.vx * dg, vy = 2f * a.vy * dy;
                float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
                float m00 = ux / L, m01 = vx / L, m10 = uy / L, m11 = vy / L;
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

        /// <summary>
        /// Bisiklet ve çanta: son oyunun şirket renkleri (kayıt yoksa varsayılan turuncu / krem); çanta armalarında şirket adının
        /// ilk harfi (kayıt yoksa "O"), baskı gibi ana renk × armanın ışığı. Değişince boyar / yazar.
        /// </summary>
        void AmgRenkYaz(int sonYuva)
        {
            if (amgKatmanEl.Count == 0 && amgArmalar.Count == 0 && amgTabLogo == null) return;
            var sd = sonYuva >= 0 ? slotSaves[sonYuva] : null;
            Color ana = AmgVarsayilanAna, ikinci = AmgVarsayilanIkinci;
            if (sd != null && sd.primary.a > 0.01f) { ana = sd.primary; ikinci = sd.secondary; }
            string ad = sd != null && !string.IsNullOrEmpty(sd.companyName) ? sd.companyName.Trim() : "";
            string harf = ad.Length > 0 ? ad.Substring(0, 1).ToUpper() : AmgVarsayilanHarf;
            if (harf != amgSonHarf)
            {
                amgSonHarf = harf;
                foreach (var k in amgArmalar) U.Metin(k.harf, harf);
            }
            AmgTabelaAdYaz(ad.Length > 0 ? ad : AmgVarsayilanAd);
            ana.a = 1f; ikinci.a = 1f;
            if (amgBoyandi && ana == amgSonAna && ikinci == amgSonIkinci) return;
            amgBoyandi = true;
            amgSonAna = ana;
            amgSonIkinci = ikinci;
            for (int i = 0; i < amgKatmanEl.Count; i++)
            {
                Color c = amgKatmanRenk[i] == 1 ? ikinci : ana;
                // tam siyahta bile gölge / parlama biraz seçilsin (kurulum ekranındaki gibi)
                amgKatmanEl[i].style.unityBackgroundImageTintColor = new Color(c.r * 0.94f + 0.06f, c.g * 0.94f + 0.06f, c.b * 0.94f + 0.06f, 1f);
            }
            // armadaki harf: baskı gibi ana renk, armanın ışığıyla (ikincil katman da aynı ışıkla boyanır; kurulumdaki gibi)
            var ton = new Color(ana.r * 0.94f + 0.06f, ana.g * 0.94f + 0.06f, ana.b * 0.94f + 0.06f, 1f);
            foreach (var k in amgArmalar)
                k.harf.style.color = new Color(ton.r * k.a.r, ton.g * k.a.g, ton.b * k.a.b, 0.96f);
            // tabela: kurulumdaki renkler (ad ve logo zemini ikincil, logodaki harf ana), levhanın ışığıyla
            var T = amgYer?.tabela;
            if (amgTabLogo != null && T != null)
            {
                Color isik = new Color(T.r, T.g, T.b, 1f);
                Color yazi = Color.Lerp(ikinci, Color.black, 0.10f) * isik;
                yazi.a = 0.96f;
                Color logoHarf = Color.Lerp(ana, Color.black, 0.12f) * isik;
                logoHarf.a = 1f;
                amgTabLogo.ic.style.backgroundColor = yazi;
                amgTabLogo.harf.style.color = logoHarf;
                foreach (var k in amgTabHarfler) k.harf.style.color = yazi;
            }
        }

        /// <summary>Floresan t saniye önce yakıldı: parlaklığı (0–1). Birkaç hızlı çakma, sonra sabit.</summary>
        static float AmgYanma(float t)
        {
            if (t < 0f) return 0f;
            int son = amgYanmaAn.Length - 1;
            if (t >= amgYanmaAn[son])
            {
                float u = Mathf.Clamp01((t - amgYanmaAn[son]) / 0.35f);
                return Mathf.Lerp(0.85f, 1f, u * u * (3f - 2f * u));
            }
            for (int k = son - 1; k >= 0; k--)
                if (t >= amgYanmaAn[k]) return amgYanmaSev[k];
            return 0f;
        }

        /// <summary>Seyrek kırpışma (çarpan; t kırpışmanın başından beri geçen süre): iki kısa sönme, sonra tam.</summary>
        static float AmgDip(float t)
        {
            if (t < 0f || t >= 0.30f) return 1f;
            if (t < 0.05f) return 0.2f;
            if (t < 0.10f) return 1f;
            if (t < 0.14f) return 0.45f;
            if (t < 0.22f) return 1f;
            return 0.75f;
        }

        /// <summary>AnaMenuCanlandir'dan (ana menü görünürken): yakınlaşma, floresan, güneşin nefesi, toz.</summary>
        void AmgCanlandir(float t)
        {
            if (amgTuval == null) return;
            float z = 1.006f + 0.026f * (0.5f - 0.5f * Mathf.Cos(t * (2f * Mathf.PI / 60f)));
            amgTuval.style.scale = new Scale(new Vector3(z, z, 1f));

            float simdi = Time.unscaledTime;
            if (simdi >= amgDipSonraki)
            {
                amgDipBas = simdi;
                amgDipSonraki = simdi + 14f + (float)amgRastgele.NextDouble() * 22f;   // 14–36 sn'de bir
            }
            float fl = AmgYanma(simdi - amgYanmaBas) * AmgDip(simdi - amgDipBas);
            if (Mathf.Abs(fl - amgFlYazilan) > 0.004f)
            {
                amgFlYazilan = fl;
                if (amgFlYama != null) amgFlYama.style.opacity = 1f - fl;
                if (amgFlParilti != null) amgFlParilti.style.opacity = 0.32f * fl;
            }

            // akşam güneşi: iki yavaş dalganın toplamı (bulut geçiyor gibi); toz da onunla parlar
            float n = 0.5f + 0.5f * (0.6f * Mathf.Sin(t * (2f * Mathf.PI / 23f)) + 0.4f * Mathf.Sin(t * (2f * Mathf.PI / 9.7f) + 1.3f));
            AmgIsikCanlandir(simdi, n);   // u227: dönem / yağmur, kapı parıltısının rengi ve gücü, yağmur çizgileri
            UiToz.Yaz(amgTozKap, amgToz, simdi, amgTozIsik, (0.55f + 0.45f * n) * amgTozGuc, 211);
        }

        /// <summary>AnaMenuKaldir'dan: elemanlar ekranla birlikte gitti.</summary>
        void AmgSifirla()
        {
            amGaraj = false;
            amgTuval = amgFlYama = amgFlParilti = amgKapiParilti = amgTozKap = null;
            amgKatmanEl.Clear();
            amgKatmanRenk.Clear();
            amgToz.Clear();
            amgArmalar.Clear();
            amgSonHarf = null;
            amgTabLogo = null;
            amgTabHarfler.Clear();
            amgTabAd = null;
            amgDg = amgDy = 0f;
            amgYer = null;
            amgDoku = null;
            amgBoyandi = false;
            amgTozIsik = null;
            amgIsikKap = amgYagmurKap = amgIsikOn = null;
            amgIsikEl.Clear();
            amgIsikSev.Clear();
            amgYagmurCizgi.Clear();
            amgDamla.Clear();
            amgIsikKod = null;
            amgSonCanlandir = 0f;
            OrtamSesleri.AnaMenuYagmur(0f);
        }

        // ------------------------------------------------------------------ u227: gerçek zamanlı ışık (gün dönemi, yağmur)

        VisualElement amgIsikKap, amgYagmurKap;
        readonly Dictionary<string, VisualElement> amgIsikEl = new Dictionary<string, VisualElement>();
        readonly Dictionary<VisualElement, float> amgIsikSev = new Dictionary<VisualElement, float>();
        VisualElement amgIsikOn;           // en üstteki (hedef) yama; null: taban (yalnız iç lambalar)
        string amgIsikKod;
        float amgIsikKontrol, amgSonCanlandir;
        bool amgIsikIlk;
        Color amgKapiRenk = new Color(1f, 0.69f, 0.38f), amgKapiRenkHedef = new Color(1f, 0.69f, 0.38f);
        float amgKapiGuc = 1f, amgKapiGucHedef = 1f, amgTozGuc = 1f, amgTozGucHedef = 1f, amgYagmurSev;
        readonly List<VisualElement> amgYagmurCizgi = new List<VisualElement>(), amgDamla = new List<VisualElement>();
        const int AmgYagmurCizgiAdet = 46, AmgDamlaAdet = 6;

        /// <summary>Varyantın kapı parıltısı rengi, gücü ve hüzmedeki tozun gücü (Blender'daki VARYANT ile uyumlu).</summary>
        static void AmgVaryantAyar(string kod, out Color renk, out float guc, out float toz)
        {
            switch (kod)
            {
                case "sabah": renk = new Color(0.78f, 0.86f, 1f); guc = 0.9f; toz = 0.25f; break;
                case "ogle": renk = new Color(1f, 0.97f, 0.9f); guc = 1f; toz = 0.6f; break;
                case "aksam": renk = new Color(0.45f, 0.55f, 1f); guc = 0.55f; toz = 0.1f; break;
                case "gece": renk = new Color(1f, 0.72f, 0.42f); guc = 0.35f; toz = 0.05f; break;
                case "yagmur": renk = new Color(0.78f, 0.82f, 0.88f); guc = 0.6f; toz = 0f; break;
                case "yagmur_gece": renk = new Color(1f, 0.72f, 0.42f); guc = 0.3f; toz = 0f; break;
                default: renk = new Color(1f, 0.69f, 0.38f); guc = 1f; toz = 1f; break;   // ikindi (eski render da böyle)
            }
        }

        /// <summary>AmgKur'dan: varyant yamalarının kabı (tuvalin ilk çocuğu: katmanların altında) ve yağmur çizgileri.</summary>
        void AmgIsikKur()
        {
            amgIsikEl.Clear();
            amgIsikSev.Clear();
            amgIsikOn = null;
            amgIsikKod = null;
            amgIsikKontrol = 0f;
            amgIsikIlk = true;
            amgYagmurSev = 0f;
            amgYagmurCizgi.Clear();
            amgDamla.Clear();
            amgIsikKap = U.Gecirgen(amgTuval, "am-garaj-isik");
            var a = amgYer.isik;
            if (a != null && a.Gecerli) AmgYuzde(amgIsikKap, a.x0, a.y0, a.x1, a.y1);
            else U.Goster(amgIsikKap, false);
        }

        /// <summary>AmgKur'un sonunda (kapı parıltısının üstünde): kepenk aralığında yağmur çizgileri ve kepenkten düşen damlalar.</summary>
        void AmgYagmurKur()
        {
            amgYagmurKap = U.Gecirgen(amgTuval, "am-garaj-yagmur");
            AmgYuzde(amgYagmurKap, amgYer.kapi.x0, amgYer.kapi.y0, amgYer.kapi.x1, amgYer.kapi.y1);
            amgYagmurKap.style.opacity = 0f;
            for (int i = 0; i < AmgYagmurCizgiAdet; i++)
            {
                var c = U.Gecirgen(amgYagmurKap, "am-garaj-yagmur-cizgi");
                c.style.rotate = new Rotate(new Angle(7f, AngleUnit.Degree));
                amgYagmurCizgi.Add(c);
            }
            for (int i = 0; i < AmgDamlaAdet; i++) amgDamla.Add(U.Gecirgen(amgYagmurKap, "am-garaj-yagmur-damla"));
        }

        /// <summary>Varyantın yaması (yoksa null). Öğe ilk istendiğinde kurulur (doku yalnız gerekince yüklenir).</summary>
        VisualElement AmgIsikEl(string kod)
        {
            if (amgIsikKap == null || amgYer == null || amgYer.isik == null || !amgYer.isik.Gecerli) return null;
            if (amgIsikEl.TryGetValue(kod, out var el)) return el;
            var doku = AnaMenuGaraj.IsikYamasi(kod);
            if (doku == null) { amgIsikEl[kod] = null; return null; }
            el = U.Gecirgen(amgIsikKap, "am-garaj-isik-yama");
            el.style.backgroundImage = new StyleBackground(doku);
            el.style.opacity = 0f;
            amgIsikSev[el] = 0f;
            amgIsikEl[kod] = el;
            return el;
        }

        /// <summary>Dönem ya da yağmur değişti: yeni yama en üste çıkar ve belirir (ilk açılışta hemen), alttakiler sonra söner.</summary>
        void AmgIsikGec(string kod)
        {
            amgIsikKod = kod;
            bool yamaVar = amgYer.isikVaryantlar != null && amgYer.isikVaryantlar.Length > 0;
            AmgVaryantAyar(yamaVar ? kod : "ikindi", out amgKapiRenkHedef, out amgKapiGucHedef, out amgTozGucHedef);
            if (!yamaVar && kod.StartsWith("yagmur")) AmgVaryantAyar(kod, out amgKapiRenkHedef, out amgKapiGucHedef, out amgTozGucHedef);   // dil:yok
            var el = AmgIsikEl(kod);
            amgIsikOn = el;
            if (el != null)
            {
                el.BringToFront();
                if (amgIsikIlk) { amgIsikSev[el] = 1f; el.style.opacity = 1f; }
            }
            if (amgIsikIlk)
            {
                amgKapiRenk = amgKapiRenkHedef; amgKapiGuc = amgKapiGucHedef; amgTozGuc = amgTozGucHedef;
                amgYagmurSev = kod.StartsWith("yagmur") ? 1f : 0f;   // dil:yok
            }
            amgIsikIlk = false;
        }

        /// <summary>AmgCanlandir'dan: saniyede bir dönemi / yağmuru denetler; geçişler, kapı parıltısının rengi, yağmur.</summary>
        void AmgIsikCanlandir(float simdi, float n)
        {
            float dt = amgSonCanlandir > 0f ? Mathf.Clamp(simdi - amgSonCanlandir, 0f, 0.2f) : 0f;
            amgSonCanlandir = simdi;
            if (simdi >= amgIsikKontrol)
            {
                amgIsikKontrol = simdi + 1f;
                string kod = AnaMenuIsik.SimdikiKod();
                if (kod != amgIsikKod) AmgIsikGec(kod);
            }
            // yamalar: üstteki belirir (1,6 sn); tamamen görününce alttakiler söner. Üstte yama yoksa hepsi söner (taban).
            bool ustTam = amgIsikOn == null || amgIsikSev.TryGetValue(amgIsikOn, out var us) && us >= 1f;
            var anahtarlar = new List<VisualElement>(amgIsikSev.Keys);
            foreach (var el in anahtarlar)
            {
                float s = amgIsikSev[el];
                float h = el == amgIsikOn ? 1f : (amgIsikOn == null ? 0f : (ustTam ? 0f : s));
                float y = el == amgIsikOn || amgIsikOn == null ? Mathf.MoveTowards(s, h, dt / 1.6f) : h;
                if (Mathf.Abs(y - s) > 1e-4f) { amgIsikSev[el] = y; el.style.opacity = y; }
            }
            // kapı parıltısı ve toz varyanta göre (yumuşak geçiş)
            amgKapiRenk = Color.Lerp(amgKapiRenk, amgKapiRenkHedef, Mathf.Clamp01(dt * 1.2f));
            amgKapiGuc = Mathf.MoveTowards(amgKapiGuc, amgKapiGucHedef, dt * 0.7f);
            amgTozGuc = Mathf.MoveTowards(amgTozGuc, amgTozGucHedef, dt * 0.7f);
            if (amgKapiParilti != null)
            {
                amgKapiParilti.style.unityBackgroundImageTintColor = amgKapiRenk;
                amgKapiParilti.style.opacity = amgKapiGuc * (0.10f + 0.16f * n);
            }
            // yağmur: kepenk aralığında çizgiler ve damlalar; ses (OrtamSesleri)
            bool yagmur = amgIsikKod != null && amgIsikKod.StartsWith("yagmur");   // dil:yok
            amgYagmurSev = Mathf.MoveTowards(amgYagmurSev, yagmur ? 1f : 0f, dt * 0.5f);
            OrtamSesleri.AnaMenuYagmur(amgYagmurSev);
            if (amgYagmurKap == null) return;
            amgYagmurKap.style.opacity = amgYagmurSev;
            if (amgYagmurSev <= 0.001f) return;
            float w = amgYagmurKap.resolvedStyle.width, h0 = amgYagmurKap.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h0) || w < 2f || h0 < 2f) return;
            for (int i = 0; i < amgYagmurCizgi.Count; i++)
            {
                float a = i * 12.9898f, b = i * 78.233f;
                float fx = Mathf.Repeat(Mathf.Sin(a) * 43758.5453f, 1f), fy = Mathf.Repeat(Mathf.Sin(b) * 24634.6345f, 1f);
                float hiz = 1.3f + 0.7f * fy;
                float y = Mathf.Repeat(fy + simdi * hiz, 1f) * (h0 + 40f) - 40f;
                float x = fx * (w + 20f) - 10f - (y + 40f) * 0.12f;
                var c = amgYagmurCizgi[i];
                c.style.translate = new Translate(x, y);
                c.style.opacity = 0.25f + 0.35f * Mathf.Repeat(fx * 7.3f, 1f);
            }
            // kepengin alt kenarından düşen damlalar: kenarda biraz durur, sonra ivmeyle düşer
            for (int i = 0; i < amgDamla.Count; i++)
            {
                float per = 1.6f + 0.9f * Mathf.Repeat(i * 0.618f, 1f);
                float faz = Mathf.Repeat(simdi / per + i * 0.37f, 1f);
                float tau = Mathf.Max(0f, faz - 0.45f) * per;
                float y = 0.5f * 900f * tau * tau;
                var d = amgDamla[i];
                d.style.translate = new Translate(w * (0.08f + 0.84f * Mathf.Repeat(i * 0.381f, 1f)), Mathf.Min(y, h0 + 10f));
                d.style.opacity = faz < 0.45f ? 0.35f + 0.6f * (faz / 0.45f) : (y < h0 ? 0.9f : 0f);
            }
        }
    }
}
