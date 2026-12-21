using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u374: anahtar askılığının ahşap tahtası (yerlesim.json > canli > askilik; Tools/Blender/kayitlar_sahne.py > kys_canli,
    /// KYS_ASKI / KYS_ASKI_YAZI). Hepsi sahne resmine göre 0–1: x0..y1 tahtanın ön yüzü, yx0..yy1 kazınan başlığın yazı alanı
    /// (iki vidanın arası, kanca pullarının üstü, tahtanın üst kenarının hemen altı).
    /// </summary>
    [System.Serializable]
    public class KycAskilik
    {
        public float x0, y0, x1, y1, yx0, yy0, yx1, yy1;
        public bool Gecerli => x1 - x0 > 0.001f && y1 - y0 > 0.001f && yx1 - yx0 > 0.001f && yy1 - yy0 > 0.001f;
    }

    /// <summary>
    /// u372 DENEME (Erman: "başlık tabelasını şimdilik kaldırıp anahtarların olduğu tahtaya kazıma usulü yazsak? beğenirsem buna
    /// geçelim"): Kayıtlı oyunlar ekranının başlığı ayrı bir tabela yerine duvardaki ANAHTAR ASKISININ TAHTASINA kazınmış gibi
    /// yazılır. Tek anahtar: <see cref="KysBaslikKazima"/> (false → eski tabela / üst satırdaki başlık, hiçbir şey değişmez).
    ///
    /// YER: tahtanın kendisi yerlesim.json'da yok ama üstündeki kancalar var (canli > anahtarlar: px, py; "← Ana menü" etiketi
    /// de orta kancaya bunlarla asılıyor). Tahta kancalara göre sabit bir cisim olduğu için ölçüleri KANCA ARALIĞI (d) cinsinden
    /// verilir (iki render'da da, klasik ve toon, aynı oranlar ölçüldü: tahta soldaki kancadan 0,50 d sola, sağdakinden 0,61 d
    /// sağa, kancanın 0,88 d üstüne uzanır; iki vida kancaların dışında, kancaların ucu py'nin 0,39 d üstünde). Yazı alanı:
    /// iki vidanın ARASI, tahtanın üst kenarı ile kanca uçlarının arası: anahtarlara, kancalara, vidalara ve askıdaki mavi
    /// "Ana menü" etiketine değmez. Sahne yeniden üretilip kamera değişse de kancalarla birlikte gider.
    /// u374 (Erman: "anahtarlığı biraz daha genişlet ve çok hafif yukarıya taşı"): tahta Blender'da genişledi (toon +%43, klasik
    /// +%11: klasikte kadrajın sol kenarına dayalı), 2 cm yukarı çıktı, 4 mm boylandı; tahta / kanca aralığı oranı artık iki
    /// render'da FARKLI. Bu yüzden yazı alanı önce dosyadan okunur (canli > askilik: betik tahtanın gerçek ölçülerinden yazar);
    /// yukarıdaki oranlar yalnız dosyada askilik yoksa (u374 öncesi üretim: eski, dar tahta) kullanılır. Yazı boyunun üst
    /// sınırı 14 → 18 px (KysKazimaEnCokBoy): geniş tahtada yazı daha büyük durur.
    ///
    /// ÇİZİM: metin tabanlı (dil değişebilir; PNG yok). Üst üste üç Label, aynı metin ve boy (UiKayitlarYazi.cs'in 1920 px'lik
    /// tasarım kabında: sahneyle birlikte ölçeklenir, toon'da fırça filtresinin dışında, karanlık örtünün altında):
    ///   1) "golge": 1 px YUKARI kaymış koyu kopya (oyuğun üst iç kenarına düşen gölge),
    ///   2) "isik": 1 px AŞAĞI kaymış açık kopya (oyuğun alt kenarında ışığı yakalayan pah),
    ///   3) asıl yazı: koyu ahşap içi (hafif saydam: damar altından seçilir).
    /// SIĞDIRMA: gerçek yazı tipiyle ölçülür (SigOlc / SigSatir, UiRozetToonArayuz.cs): önce tek satır, olabildiğince büyük;
    /// uzun dillerde küçülür, hâlâ sığmıyorsa iki satır. Hiçbiri sığmıyorsa, tahta ekranın dışında kalıyorsa ya da yazı ekranda
    /// okunmayacak kadar küçülüyorsa (KysKazimaEnAzEkran) kazıma gizlenir ve ESKİ başlık geri gelir (başlıksız kalmaz).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>u372: başlık anahtar askısının tahtasına kazınır. false → eski görünüm (toon: lacivert plastik levha; klasik:
        /// üst satırdaki krem başlık). Erman beğenmezse yalnız bunu false yapmak yeter. (const değil: "erişilemeyen kod"
        /// uyarısı vermesin, KysEtiketDugmeler gibi.)</summary>
        static readonly bool KysBaslikKazima = true;

        // Tahtanın ölçüleri, kanca aralığı (d) cinsinden (iki render'dan ölçüldü; bkz. sınıf açıklaması)
        /// <summary>Yazı alanının sol / sağ kenarı: soldaki kancadan sola, sağdaki kancadan sağa (vidaların iç kenarı + pay).</summary>
        const float KysKazimaSol = 0.13f, KysKazimaSag = 0.17f;
        /// <summary>Yazı alanının üst / alt kenarı, kanca noktasının (py) üstünde: tahtanın üst kenarının hemen altı, kanca uçlarının hemen üstü.</summary>
        const float KysKazimaUst = 0.84f, KysKazimaAlt = 0.41f;
        /// <summary>Tahtanın sol kenarı (soldaki kancadan sola): ekranda görünüyor mu denetimi için.</summary>
        const float KysKazimaTahtaSol = 0.50f;
        /// <summary>Yazı ekranda (panel px) bundan küçük kalacaksa kazıma yerine eski başlık gösterilir.</summary>
        const float KysKazimaEnAzEkran = 6f;
        /// <summary>Tasarım pikselinde (1920'lik sahne) en küçük yazı boyu; tek satır bundan büyük sığıyorsa iki satıra kırılmaz.</summary>
        const float KysKazimaEnAzBoy = 6.5f, KysKazimaTekSatirEnAz = 8f;
        /// <summary>Tasarım pikselinde en büyük yazı boyu (u374: 14 → 18; tahta genişledi ve boylandı).</summary>
        const float KysKazimaEnCokBoy = 18f;

        VisualElement kysKazimaKutu, kysKazimaBaslik;
        readonly Label[] kysKazimaYazi = new Label[3];   // 0 gölge (üst), 1 ışık (alt), 2 asıl
        /// <summary>Yazı alanı (tasarım px) ve tahtanın sol kenarı / yazı alanının üstü (sahneye göre 0–1).</summary>
        float kysKazimaEn, kysKazimaBoyY, kysKazimaTahtaX, kysKazimaUstY;
        /// <summary>Seçilen yazı boyu (tasarım px; 0: henüz ölçülmedi) ve sığdı mı.</summary>
        float kysKazimaBoy;
        /// <summary>Tuvalin ekrandaki sol üst köşesi (panel px; KysOlcekle'nin son yazdığı).</summary>
        float kysKazimaTuvalX, kysKazimaTuvalY;
        bool kysKazimaSigdi;
        string kysKazimaSigAnahtar, kysKazimaKararAnahtar;

        /// <summary>
        /// KysEkranKur'dan, üst satır kurulduktan sonra: kazıma yazısını kurar (anahtar kapalıysa, yerleşimde en az iki kanca
        /// yoksa ya da yazıların tasarım kabı kurulmadıysa hiçbir şey yapmaz: eski başlık kalır). baslik: eski başlık öğesi
        /// (kazıma görünürken gizlenir).
        /// </summary>
        void KysKazimaKur(VisualElement baslik, string metin)
        {
            KysKazimaSifirla();
            if (!KysBaslikKazima || !kysAktif || baslik == null || string.IsNullOrEmpty(metin)) return;
            var kap = kyzNotKap ?? kyzKap;   // toon: filtresiz tasarım kabı; klasik: alt kaptaki tasarım kabı (UiKayitlarYazi.cs)
            var a = kycYer != null ? kycYer.anahtarlar : null;
            if (kap == null || a == null || a.Length < 2) return;
            ScKesit ilk = a[0], son = a[a.Length - 1];
            if (ilk == null || son == null) return;
            float tg = KyzTasarimG, ty = KyzTasarimY;
            float d = (son.px - ilk.px) * tg / (a.Length - 1);   // kanca aralığı (tasarım px)
            if (float.IsNaN(d) || d < 8f) return;
            float py = (ilk.py + son.py) * 0.5f * ty;
            float x0 = ilk.px * tg - KysKazimaSol * d, x1 = son.px * tg + KysKazimaSag * d;
            float y0 = py - KysKazimaUst * d, y1 = py - KysKazimaAlt * d;
            float tahtaX = (ilk.px * tg - KysKazimaTahtaSol * d) / tg;
            // u374: yeni üretim tahtayı ve yazı alanını dosyaya yazar (iki render'da tahta / kanca oranı farklı); yoksa oranlar
            var ask = kycYer.askilik;
            if (ask != null && ask.Gecerli)
            {
                x0 = ask.yx0 * tg; x1 = ask.yx1 * tg;
                y0 = ask.yy0 * ty; y1 = ask.yy1 * ty;
                tahtaX = ask.x0;
            }
            if (x1 - x0 < 20f || y1 - y0 < 6f) return;
            kysKazimaEn = x1 - x0;
            kysKazimaBoyY = y1 - y0;
            kysKazimaTahtaX = tahtaX;
            kysKazimaUstY = y0 / ty;
            kysKazimaBaslik = baslik;

            var katman = U.Gecirgen(kap, "kyz-katman");
            kysKazimaKutu = U.Gecirgen(katman, "kys-kazima-kutu");
            kysKazimaKutu.style.left = x0;
            kysKazimaKutu.style.top = y0;
            kysKazimaKutu.style.width = kysKazimaEn;
            kysKazimaKutu.style.height = kysKazimaBoyY;
            string[] ek = { "golge", "isik", "asil" };   // dil:yok
            float ilkBoy = Mathf.Clamp(kysKazimaBoyY * 0.70f, KysKazimaEnAzBoy, KysKazimaEnCokBoy);
            for (int i = 0; i < 3; i++)
            {
                var l = U.Kalin(kysKazimaKutu, metin, "kyz-yazi", "kys-kazima", ek[i]);
                l.style.fontSize = ilkBoy;
                kysKazimaYazi[i] = l;
            }
            if (kysToon) AmToonYaziUygula(kysKazimaKutu);   // el yazısı (Comic Relief Bold; dil kendi yazı tipini istiyorsa dokunmaz)
            // kenar kopyalarının kayması: 1 tasarım px (küçük pencerede sahneyle birlikte incelir)
            kysKazimaYazi[0].style.translate = new Translate(0f, -1f);
            kysKazimaYazi[1].style.translate = new Translate(0.4f, 1f);
            kysKazimaYazi[2].RegisterCallback<GeometryChangedEvent>(_ => { KysKazimaSigdir(); KysKazimaGoster(); });
            // ilk kare: henüz ölçülmedi, kazıma gizli (KysKazimaGoster ölçümden sonra karar verir). Toon'da eski tabela da o ana
            // kadar gizli (ekran açılırken bir kare görünüp kaybolmasın; sahnede serbest durduğu için yerleşimi etkilemez);
            // klasikte başlık üst satırın boyunu belirlediği için karar verilene kadar yerinde kalır.
            kysKazimaKutu.style.visibility = Visibility.Hidden;
            if (kysToon) baslik.style.display = DisplayStyle.None;
        }

        /// <summary>
        /// Yazıyı alana sığdırır (tasarım px): tek satırda en büyük boy; KysKazimaTekSatirEnAz'ın altına düşecekse iki satır;
        /// o da olmuyorsa daha küçük tek satır; hiçbiri olmuyorsa sığmadı (eski başlık). Metin, alan ya da yazı tipi değişmedikçe
        /// yeniden ölçülmez (boy değişince gelen yerleşim olayı döngüye girmez).
        /// </summary>
        void KysKazimaSigdir()
        {
            var l = kysKazimaYazi[2];
            if (l == null || l.panel == null || kysKazimaKutu == null) return;
            var fd = l.resolvedStyle.unityFontDefinition;
            string yaziTipi = (fd.fontAsset != null ? fd.fontAsset.name : "") + "/" + (fd.font != null ? fd.font.name : "");
            string anahtar = l.text + "|" + kysKazimaEn.ToString("F1") + "|" + kysKazimaBoyY.ToString("F1") + "|" + yaziTipi;
            if (anahtar == kysKazimaSigAnahtar) return;
            var o = SigOlc(l);
            if (o == null) return;   // henüz yerleşmedi: sonraki yerleşim olayında yeniden
            kysKazimaSigAnahtar = anahtar;
            float en = kysKazimaEn * 0.97f;
            float satirOran = o.satirY / o.f0;   // satır yüksekliği / yazı boyu (yazı tipine göre ~1,2–1,4)
            // tek satır: harfin gövdesi alana sığsın (satır kutusunun üst / alt boşluğu taşabilir: kutu kırpmaz)
            float tekEnCok = Mathf.Min(KysKazimaEnCokBoy, kysKazimaBoyY / Mathf.Max(0.9f, satirOran * 0.78f));
            float ikiEnCok = kysKazimaBoyY * 1.10f / (2f * satirOran);
            float tek = 0f, iki = 0f;
            for (float f = tekEnCok; f >= KysKazimaEnAzBoy - 0.01f; f -= 0.25f)
                if (SigSatir(o, f, en) == 1) { tek = f; break; }
            for (float f = ikiEnCok; f >= KysKazimaEnAzBoy - 0.01f; f -= 0.25f)
            {
                int n = SigSatir(o, f, en);
                if (n >= 1 && n <= 2) { iki = f; break; }
            }
            bool ikiSatir = tek < KysKazimaTekSatirEnAz && iki > tek;
            float secilen = ikiSatir ? iki : tek;
            kysKazimaSigdi = secilen > 0f;
            kysKazimaBoy = secilen;
            if (!kysKazimaSigdi) return;
            foreach (var y in kysKazimaYazi)
            {
                if (y == null) continue;
                y.style.fontSize = secilen;
                y.style.whiteSpace = ikiSatir ? WhiteSpace.Normal : WhiteSpace.NoWrap;
            }
        }

        /// <summary>KysOlcekle'den (sahnenin ekrandaki yeri: tuvalin sol üst köşesi, panel px): kazıma mı, eski başlık mı
        /// gösterilecek, ekran boyu değiştiyse yeniden karar verilir.</summary>
        void KysKazimaYerles(float sol, float tepe)
        {
            kysKazimaTuvalX = sol;
            kysKazimaTuvalY = tepe;
            KysKazimaSigdir();   // henüz ölçülmediyse (ekran yeni göründü) şimdi; ölçüldüyse bir şey yapmaz
            KysKazimaGoster();
        }

        /// <summary>
        /// Kazıma yalnız şu üçü birlikte doğruysa görünür: yazı sığdı; tahta ekranın içinde (çok dar pencerede sahnenin solu
        /// kırpılabilir; klasikte ayrıca üst satırın altında); yazı ekranda okunacak boyda. Değilse eski başlık geri gelir.
        /// Klasikte başlığı gizlemek üst satırı kısaltıp sahneyi kaydırır: karar ekran boyu değişmedikçe bir kez verilir
        /// (gidip gelmesin).
        /// </summary>
        void KysKazimaGoster()
        {
            if (kysKazimaKutu == null || kysKazimaBaslik == null || kysKok == null || kysTuval == null) return;
            if (kysKazimaBoy <= 0f && kysKazimaSigAnahtar == null) return;   // henüz ölçülmedi
            float g = kysKok.layout.width, y = kysKok.layout.height;
            if (float.IsNaN(g) || float.IsNaN(y) || kysDg < 2f) return;
            string anahtar = g.ToString("F0") + "|" + y.ToString("F0") + "|" + kysKazimaBoy.ToString("F2") + "|" + (kysKazimaSigdi ? "1" : "0");
            if (anahtar == kysKazimaKararAnahtar) return;
            kysKazimaKararAnahtar = anahtar;
            float sol = kysKazimaTuvalX, tepe = kysKazimaTuvalY;
            float olcek = kysDg / KyzTasarimG;
            bool gorunur = kysKazimaSigdi
                && kysKazimaBoy * olcek >= KysKazimaEnAzEkran
                && sol + kysKazimaTahtaX * kysDg >= -1f
                && tepe + kysKazimaUstY * kysDy >= 0f;
            if (gorunur && !kysToon && kysUst != null)
            {
                // klasik: tahta üst satırın (geri düğmesi, açıklama) arkasında kalmasın
                float ust = kysUst.layout.height;
                if (!float.IsNaN(ust) && tepe + kysKazimaUstY * kysDy < ust * 0.5f) gorunur = false;
            }
            kysKazimaKutu.style.visibility = gorunur ? Visibility.Visible : Visibility.Hidden;
            kysKazimaBaslik.style.display = gorunur ? DisplayStyle.None : DisplayStyle.Flex;
        }

        /// <summary>KysSifirla'dan ve yeniden kurulurken.</summary>
        void KysKazimaSifirla()
        {
            kysKazimaKutu = kysKazimaBaslik = null;
            kysKazimaYazi[0] = kysKazimaYazi[1] = kysKazimaYazi[2] = null;
            kysKazimaEn = kysKazimaBoyY = kysKazimaTahtaX = kysKazimaUstY = kysKazimaBoy = 0f;
            kysKazimaTuvalX = kysKazimaTuvalY = 0f;
            kysKazimaSigdi = false;
            kysKazimaSigAnahtar = kysKazimaKararAnahtar = null;
        }
    }
}
