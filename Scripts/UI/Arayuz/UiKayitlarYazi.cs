using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kayıtlı oyunlar sahnesinde panoya iğnelenmiş bir kâğıt (yerlesim.json > canli > notlar; Blender betiği yazar:
    /// kayitlar_sahne.py > kys_notlar). tur: "postit" | "kart" | "liste" | "fis". x, y: merkez (resimde 0–1); g, b: en ve boy
    /// (ikisi de resim GENİŞLİĞİNE oran); aci: eğim (derece, saat yönü +). Listede satir: çizgi aralığının kâğıt boyuna oranı,
    /// ilk: ilk yazılabilir satırın üstü (kâğıdın üstünden, boya oran). Fişte icerik: "yakit" | "teslimat" | "kasa" | "dukkan" |
    /// "kira" (arayüz o fişin basılı metnini yazar); gorunen / sag: kâğıdın üstten / soldan görünen oranı (gerisi başka bir
    /// eşyanın ya da fişin arkasında: yazı oraya taşmaz; 0 = dosyada yok: tamamı).
    /// </summary>
    [Serializable]
    public class KyzNot
    {
        public string tur, icerik;
        public float x, y, g, b, aci, satir, ilk, gorunen, sag;
        public bool Gecerli => g > 0.002f && b > 0.002f && !string.IsNullOrEmpty(tur);
    }

    /// <summary>
    /// Klasör sırtındaki etiket (yerlesim.json > canli > klasorler): x, y merkez; g, b en ve boy (resim genişliğine oran); aci
    /// eğim (derece); dik = 1 ise yazı etiketin uzun kenarı boyunca aşağıdan yukarı yazılır.
    /// </summary>
    [Serializable]
    public class KyzEtiket
    {
        public float x, y, g, b, aci;
        public int dik;
    }

    /// <summary>
    /// Kayıtlı oyunlar sahnesinde DİLE ve TARİHE bağlı yazılar (UiKayitlarCanli.cs çağırır: KyzKur, KyzTakvimKosesi, KyzYerles,
    /// KyzGunKontrol, KyzSifirla). Blender render'ında bu kâğıtlar BOŞ çizilir; yazıyı arayüz seçili dilde yazar, yerleri
    /// yerlesim.json > canli'dan (Tools/Blender/kayitlar_sahne.py yazar). Kamera duvara dik baktığı için kâğıtlar resimde düz
    /// dikdörtgendir: perspektif yok, yalnız kâğıdın eğimi kadar dönme.
    ///  • Pano notları: post-it'lerde tükenmez kalemle kısa notlar (bir kurye şirketi sahibinin yazacağı işler), kartvizitlerde
    ///    basılı ad ve unvan, çizgili kâğıtta "Yapılacaklar" listesi (yazı çizgilere oturur, bir madde üstü çizili). Fişler
    ///    (render'da boş termal kâğıt) basılı fiş olarak yazılır (KyzFisKur): yakıt fişi, teslimat fişi, ORDER PLEASE kasa fişi
    ///    (kalemler, fiyatlar, toplam; üstünde kırmızı "ÖDENDİ" damgası), Burger Queen sipariş fişi, garaj kira makbuzu; altlarında
    ///    barkod. Fiyatlar Dil.Para ile (dile göre biçim); sahnede karalama yazı kalmadı.
    ///  • Klasör sırt etiketleri: "Faturalar 2026" (yıl gerçek tarihten), "Vergi", "Kurye sözleşmeleri", "Sigorta"…
    ///  • Duvar takvimi: üstte o AYIN resmi (on iki illüstrasyon: Resources/UI/Takvim/ay_01..12.png tek set, ana menü takvimiyle ortak; burada sahnenin ışığıyla çarpılmış kopyası takvim_01..12.png), gerçek bugünün ayı ve yılı, haftanın ilk günü dile göre (Dil.Kultur), gün ızgarası (ayın 1'i doğru
    ///    sütunda; 4–6 satır), geçen günler kalemle çizili, bugün kırmızı halkalı; ödeme günleri (1: kira, 15: maaş, ay sonu: vergi,
    ///    cuma: fatura) ve tatiller keçeli kalemle işaretli, altta küçük açıklama satırı (TakvimIsaretleri.cs). Gün değişince (gece yarısı ekran açıkken de)
    ///    yeniden kurulur. Sayfanın kıvrılan sağ alt köşesinde (UiKayitlarKivrim.cs) aynı çizimin bir kopyası durur: köşe
    ///    kalkarken rakamlar da kâğıtla birlikte kısalır.
    /// El yazısı: Resources/Fonts/ComicRelief-Regular (SIL OFL; Latin + Kiril). Bu harfleri içermeyen dillerde (Japonca, Çince,
    /// Korece, Arapça) arayüzün o dil için seçtiği sistem yazı tipi kullanılır.
    /// Hepsi alt kapta (kycAlt) durur: günün tonu, lambanın ışığı ve IŞIK ANAHTARININ karanlık örtüsü üstlerinden geçer
    /// (ışık kapanınca yazılar da sahneyle birlikte kararır). İçerik sabit tasarım eninde (KyzTasarimG) dizilir ve tuvalin
    /// ekrandaki enine ölçeklenir: yazı sahneyle birlikte büyür / küçülür. Görünüm: KayitlarSahne.uss ("kyz-").
    /// Eski yerlesim.json'da (notlar / klasorler / takvimIzgara yok) hiçbir şey çizilmez: sahne render'daki hâliyle kalır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Yazıların dizildiği tasarım eni (px): sahne.png'nin eni. Tuval bu enden farklıysa kap ölçeklenir.</summary>
        const float KyzTasarimG = 1920f;

        /// <summary>Notların, etiketlerin ve takvimin kabı (kycAlt'ın ilk çocuğu) ve takvim köşesi kıvrımının içindeki kopya kabı.</summary>
        VisualElement kyzKap, kyzKoseKap;
        /// <summary>Toon: pano notlarının ve klasör etiketlerinin FİLTRESİZ kabı (kyzKap'ın eşi; tuvalin ilk çocuğu, kyc-kap
        /// sarmalayıcısında: sahnenin ve fırça filtresinin üstünde, kartların ve karanlık örtünün altında). Fırça filtresi küçük
        /// yazıları dişleyip okunmaz yapıyordu. Takvim kıvrımla örtüştüğü için alt kapta kalır. Klasikte null (notlar kyzKap'ta).</summary>
        VisualElement kyzNotKap;
        /// <summary>Takvim çizimleri: asıl olan ve köşe kesitindeki kopya (gün değişince ikisi de yeniden kurulur).</summary>
        VisualElement kyzTakvim, kyzTakvimKopya;
        /// <summary>Pano notlarının ve klasör etiketlerinin kabı (yıl değişince yeniden kurulur).</summary>
        VisualElement kyzNotlar;
        /// <summary>İçeriğin kurulduğu gün (gün değişince takvim ve yıl içeren etiketler yenilenir).</summary>
        DateTime kyzGun;
        static Font kyzElYazisi;
        static bool kyzElYazisiArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void KyzOyunBasi() { kyzElYazisi = null; kyzElYazisiArandi = false; }

        /// <summary>Tükenmez mavisi, siyah tükenmez, keçeli kalem, damga kırmızısı, takvim baskısı (turuncu) ve soluk baskı grisi.</summary>
        static readonly Color KyzMavi = new Color(0.13f, 0.21f, 0.50f, 0.88f), KyzSiyah = new Color(0.13f, 0.13f, 0.16f, 0.86f),
                              KyzKeceli = new Color(0.09f, 0.09f, 0.11f, 0.90f), KyzKirmizi = new Color(0.74f, 0.15f, 0.12f, 0.85f),
                              KyzBaski = new Color(0.72f, 0.31f, 0.06f, 0.95f), KyzGri = new Color(0.30f, 0.31f, 0.35f, 0.90f);

        /// <summary>El yazısı yazı tipi; etkin dil sistem yazı tipi kullanıyorsa (Japonca, Çince, Korece, Arapça) ya da dosya yoksa null.</summary>
        static Font KyzElYazisi()
        {
            if (UITheme.DilYaziTipi(Dil.Aktif) != null) return null;   // Comic Relief bu harfleri içermez: arayüzün yazı tipi kalır
            if (!kyzElYazisiArandi)
            {
                kyzElYazisiArandi = true;
                kyzElYazisi = Resources.Load<Font>("Fonts/ComicRelief-Regular");
            }
            return kyzElYazisi;
        }

        /// <summary>Tasarım boyu (px): en sabit, boy sahne.png'nin oranından.</summary>
        float KyzTasarimY => kysYer != null && kysYer.genislik > 0 ? KyzTasarimG * kysYer.yukseklik / kysYer.genislik : KyzTasarimG * 0.5625f;

        /// <summary>
        /// KycKur'dan, alt kap kurulur kurulmaz (kesitlerden ve gölgelerden ÖNCE: yazılar onların altında kalır). Yerleşimde
        /// yazı yerleri yoksa (eski yerlesim.json) kap boş kalır.
        /// </summary>
        void KyzKur()
        {
            KyzSifirla();
            if (kycAlt == null || kycYer == null) return;
            kyzKap = U.Gecirgen(kycAlt, "kyz-kap");
            kyzKap.style.width = KyzTasarimG;
            kyzKap.style.height = KyzTasarimY;
            kyzNotKap = null;
            if (kysToon && kysTuval != null)
            {
                var sar = U.Gecirgen(kysTuval, "kyc-kap");
                sar.SendToBack();   // tuvalin ilk çocuğu: kartların, anahtar tıklama alanlarının ve karanlık örtünün altında
                kyzNotKap = U.Gecirgen(sar, "kyz-kap");
                kyzNotKap.style.width = KyzTasarimG;
                kyzNotKap.style.height = KyzTasarimY;
            }
            kyzNotlar = U.Gecirgen(kyzNotKap ?? kyzKap, "kyz-katman");
            kyzTakvim = U.Gecirgen(kyzKap, "kyz-katman");
            KyzIcerikKur();
        }

        /// <summary>
        /// KkvKur'dan (UiKayitlarKivrim.cs), takvim köşesinin kıvrımı kurulunca: kıvrımın en içteki kabına takvim çiziminin bir
        /// kopyası konur (kıvrım kat çizgisinin ötesini kırpar ve çizgiye doğru kısaltır). Köşe kalkarken kıvrımın ağı altındaki
        /// asıl çizimi örter; kopyadaki rakamlar kâğıtla birlikte kısalır.
        /// </summary>
        void KyzTakvimKosesi(VisualElement kap)
        {
            if (kap == null || kyzKap == null || !KyzTakvimVar()) return;
            kyzKoseKap = U.Gecirgen(kap, "kyz-kap");
            kyzKoseKap.style.width = KyzTasarimG;
            kyzKoseKap.style.height = KyzTasarimY;
            kyzTakvimKopya = U.Gecirgen(kyzKoseKap, "kyz-katman");
            KyzTakvimCiz(kyzTakvimKopya);
        }

        /// <summary>KycYerles'ten (ekran boyu değişti): kaplar tuvalin yeni enine ölçeklenir; köşe kopyası kıvrımın kat çizgisinin ortasına göre hizalanır (kkvKat tuvalde → kabın (0, kkvYari) noktası).</summary>
        void KyzYerles()
        {
            if (kyzKap == null || kysDg < 2f) return;
            float s = kysDg / KyzTasarimG;
            kyzKap.style.scale = new Scale(new Vector3(s, s, 1f));
            if (kyzNotKap != null) kyzNotKap.style.scale = new Scale(new Vector3(s, s, 1f));
            if (kyzKoseKap != null && kkvKok != null)
            {
                kyzKoseKap.style.left = -kkvKat.x;
                kyzKoseKap.style.top = kkvYari - kkvKat.y;
                kyzKoseKap.style.scale = new Scale(new Vector3(s, s, 1f));
            }
        }

        /// <summary>KycCanlandir'dan saniyede bir: gün değiştiyse takvim (ve yıl yazan etiketler) yeniden kurulur.</summary>
        void KyzGunKontrol()
        {
            if (kyzKap == null || DateTime.Now.Date == kyzGun) return;
            KyzIcerikKur();
            if (kyzTakvimKopya != null) KyzTakvimCiz(kyzTakvimKopya);
        }

        /// <summary>KycSifirla'dan: öğeler ekranla birlikte gitti.</summary>
        void KyzSifirla()
        {
            kyzKap = kyzKoseKap = kyzTakvim = kyzTakvimKopya = kyzNotlar = kyzNotKap = null;
            kyzGun = default;
        }

        bool KyzTakvimVar()
        {
            var a = kycYer != null ? kycYer.takvimIzgara : null;
            return a != null && a.x1 - a.x0 > 0.01f && a.y1 - a.y0 > 0.01f;
        }

        /// <summary>Notları, klasör etiketlerini ve takvimi bugünün tarihiyle baştan kurar.</summary>
        void KyzIcerikKur()
        {
            kyzGun = DateTime.Now.Date;
            kyzNotlar.Clear();
            KyzNotlariKur(kyzNotlar);
            KyzKlasorleriKur(kyzNotlar);
            KyzTakvimCiz(kyzTakvim);
        }

        // ------------------------------------------------------------------ küçük yardımcılar

        /// <summary>Harfin yaklaşık eni (yazı boyuna oran): Latin / Kiril el yazısında ~0,56; Çince / Japonca / Korece tam kare.</summary>
        static float KyzHarfEni(string s)
        {
            if (string.IsNullOrEmpty(s)) return 0.56f;
            int genis = 0;
            foreach (char c in s) if (c >= 0x2E80) genis++;
            return Mathf.Lerp(0.56f, 1.02f, genis / (float)s.Length);
        }

        /// <summary>En uzun sözcüğün harf sayısı (satıra bölünemeyen parça).</summary>
        static int KyzEnUzunSozcuk(string s)
        {
            int en = 0, n = 0;
            foreach (char c in s ?? "")
            {
                if (c == ' ' || c == '\n') { en = Mathf.Max(en, n); n = 0; }
                else if (c >= 0x2E80) { en = Mathf.Max(en, Mathf.Max(n, 1)); n = 0; }   // CJK: her harfte bölünebilir
                else n++;
            }
            return Mathf.Max(en, n);
        }

        /// <summary>
        /// Metin (g × y) kutusuna satırlara bölünerek sığacak en büyük yazı boyu (enCok'tan enAz'a iner): çeviri Türkçesinden
        /// uzunsa yazı küçülür, kâğıttan taşmaz. Ölçüm yaklaşık (harf eni × harf sayısı): düzen beklenmeden karar verilir.
        /// </summary>
        static float KyzSigdir(string s, float g, float y, float enCok, float enAz)
        {
            if (string.IsNullOrEmpty(s)) return enCok;
            float he = KyzHarfEni(s);
            int uzun = KyzEnUzunSozcuk(s);
            for (float fs = enCok; fs > enAz; fs -= 0.5f)
            {
                int satir = Mathf.FloorToInt(y / (fs * 1.24f));
                if (satir < 1) continue;
                float satirHarf = g / (fs * he);
                if (uzun <= satirHarf && s.Length <= satir * satirHarf * 0.82f) return fs;
            }
            return enAz;
        }

        /// <summary>Tek satırlık metnin g enine sığacağı yazı boyu (enCok'u aşmaz).</summary>
        static float KyzTekSatir(string s, float g, float enCok, float enAz)
        {
            if (string.IsNullOrEmpty(s)) return enCok;
            return Mathf.Clamp(g / (s.Length * KyzHarfEni(s)), enAz, enCok);
        }

        /// <summary>Kâğıdın / etiketin kutusu: merkezi (cx, cy), boyu (g × y), eğimi (derece); tasarım pikseli.</summary>
        /// <summary>
        /// u314: sağı yandaki fişin altında kalan fişin (sag &lt; 1) görünen sağ kenarı, kutunun yerel x'i (0..g) olarak, yerel
        /// yüksekliğe (0..y, üstten) göre. Öndeki kâğıt listede bu kâğıttan sonra gelen ve üst üste binen ilk kâğıttır; iki fiş farklı
        /// eğik olduğu için sabit oran (sag) üstte öndeki fişin üstüne yazdırıyordu (Erman: "yazılar üst üste geçmiş"). Öndeki
        /// kâğıdın boyunun dışında tam en. Öndeki yoksa null (çağıran sabit sag oranını kullanır). W, H: tasarım tuvali.
        /// </summary>
        /// <summary>u315: sira'daki kâğıdın önündeki (listede sonra gelen, üst üste binen ilk) kâğıdın sırası; yoksa −1.</summary>
        static int KyzOndekiSira(IList<KyzNot> notlar, int sira, float W, float H)
        {
            var a = notlar[sira];
            if (a == null) return -1;
            Vector2 ac = new Vector2(a.x * W, a.y * H);
            for (int j = sira + 1; j < notlar.Count; j++)
            {
                var o = notlar[j];
                if (o == null || !o.Gecerli) continue;
                if ((new Vector2(o.x * W, o.y * H) - ac).magnitude <= (a.g + o.g + a.b + o.b) * W * 0.5f) return j;
            }
            return -1;
        }

        static Func<float, float> KyzGorunenKenar(IList<KyzNot> notlar, int sira, float W, float H)
        {
            var a = notlar[sira];
            if (a == null || a.sag <= 0.01f || a.sag >= 0.999f) return null;
            Vector2 ac = new Vector2(a.x * W, a.y * H);
            float ag = a.g * W, ab = a.b * W, ar = a.aci * Mathf.Deg2Rad;
            Vector2 aux = new Vector2(Mathf.Cos(ar), Mathf.Sin(ar)), auy = new Vector2(-Mathf.Sin(ar), Mathf.Cos(ar));
            for (int j = sira + 1; j < notlar.Count; j++)
            {
                var o = notlar[j];
                if (o == null || !o.Gecerli) continue;
                Vector2 oc = new Vector2(o.x * W, o.y * H);
                float og = o.g * W, ob = o.b * W, orr = o.aci * Mathf.Deg2Rad;
                if ((oc - ac).magnitude > (ag + og + ab + ob) * 0.5f) continue;
                Vector2 oux = new Vector2(Mathf.Cos(orr), Mathf.Sin(orr)), ouy = new Vector2(-Mathf.Sin(orr), Mathf.Cos(orr));
                float dLy = Vector2.Dot(ouy, auy);
                if (Mathf.Abs(dLy) < 0.2f) return null;
                Vector2 p0 = oc - oux * (og * 0.5f);
                return yUst =>
                {
                    float ly = yUst - ab * 0.5f;
                    float t = (ly - Vector2.Dot(p0 - ac, auy)) / dLy;
                    if (t < -ob * 0.5f - 2f || t > ob * 0.5f + 2f) return ag;
                    return Mathf.Clamp(Vector2.Dot(p0 + ouy * t - ac, aux) + ag * 0.5f, ag * 0.2f, ag);
                };
            }
            return null;
        }

        static VisualElement KyzKutu(VisualElement kap, float cx, float cy, float g, float y, float aci, params string[] siniflar)
        {
            var e = U.Gecirgen(kap, siniflar);
            e.AddToClassList("kyz-kutu");
            e.style.left = cx - g * 0.5f;
            e.style.top = cy - y * 0.5f;
            e.style.width = g;
            e.style.height = y;
            if (Mathf.Abs(aci) > 0.01f) e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            return e;
        }

        /// <summary>Yazı: sınıflar USS'ten (kyz-yazi + ek), boy / renk / yazı tipi koddan. elYazisi: el yazısı yazı tipi (varsa).</summary>
        static Label KyzYazi(VisualElement kap, string metin, float boy, Color renk, bool elYazisi, params string[] siniflar)
        {
            var l = U.Yazi(kap, metin, siniflar);
            l.AddToClassList("kyz-yazi");
            l.style.fontSize = boy;
            l.style.color = renk;
            var f = elYazisi ? KyzElYazisi() : null;
            if (f != null) l.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(f));
            return l;
        }

        /// <summary>Kalemle çekilmiş çizgi: merkezi (cx, cy), uzunluğu, kalınlığı, eğimi (derece).</summary>
        static VisualElement KyzCizgi(VisualElement kap, float cx, float cy, float uzunluk, float kalinlik, float aci, Color renk)
        {
            var e = U.Gecirgen(kap, "kyz-cizgi");
            e.style.left = cx - uzunluk * 0.5f;
            e.style.top = cy - kalinlik * 0.5f;
            e.style.width = uzunluk;
            e.style.height = kalinlik;
            e.style.backgroundColor = renk;
            if (Mathf.Abs(aci) > 0.01f) e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            return e;
        }

        // ------------------------------------------------------------------ pano notları

        /// <summary>
        /// Panodaki boş kâğıtlara yazı: türüne göre sırayla (yerleşimdeki sıra = betikteki KYS_NOTLAR sırası). Yerleşimde
        /// metinden çok kâğıt varsa fazlası boş kalır; az varsa fazla metin yazılmaz.
        /// </summary>
        void KyzNotlariKur(VisualElement kap)
        {
            var notlar = kycYer.notlar;
            if (notlar == null) return;
            float W = KyzTasarimG, H = KyzTasarimY;
            string[] postit =
            {
                Dil.L("Faturayı cuma öde!"), Dil.L("Burger Queen ile görüş"), Dil.L("Yağmurda bonus ver"), Dil.L("Yeni bisiklet: 2 adet"),
            };
            // kartvizit: ad (basılı, kalın) ve altındaki satır
            const string markaAd = "ORDER PLEASE", dukkanAd = "Burger Queen", telefon = "06 30 555 0142";   // dil:yok (özel adlar, uydurma numara)
            string[] kartAd = { markaAd, dukkanAd, Dil.L("Bisiklet tamiri") };
            string[] kartAlt = { Dil.L("Kurye hizmetleri"), Dil.L("Şube müdürü"), telefon };
            string[] liste =
            {
                Dil.L("Yapılacaklar"), Dil.L("Kurye maaşları 15'inde"), Dil.L("Kira: ayın 1'i"), Dil.L("Kask siparişi ver"), Dil.L("Vergi beyanı"),
            };
            int nPostit = 0, nKart = 0, nFis = 0, nListe = 0;
            KdkNotOgeleriKaydet(null, kap, -1);   // KANCA: kâğıtların yazıları baştan (UiKayitlarDokunus.cs: kâğıtla birlikte kısalır)
            foreach (var n in notlar)
            {
                if (n == null || !n.Gecerli) continue;
                float g = n.g * W, y = n.b * W, cx = n.x * W, cy = n.y * H;
                int kdkOnce = kap.childCount;
                switch (n.tur)
                {
                    case "postit":
                    {
                        int i = nPostit++;
                        if (i >= postit.Length) break;
                        // iğnenin / bandın altından başlar; alt kenar kalkık olduğu için alttan da pay; yazı kâğıda göre hafif eğri
                        var k = KyzKutu(kap, cx, cy, g, y, n.aci, "kyz-postit");
                        k.style.paddingTop = y * 0.33f;
                        float ig = g * 0.80f, iy = y * 0.52f;
                        var l = KyzYazi(k, postit[i], KyzSigdir(postit[i], ig, iy, 14f, 7f) * 0.92f, i % 2 == 0 ? KyzMavi : KyzSiyah, true, "kyz-el");
                        l.style.width = ig;
                        l.style.height = iy;
                        l.style.rotate = new Rotate(new Angle(-3f + 2.5f * (i % 3), AngleUnit.Degree));
                        break;
                    }
                    case "kart":
                    {
                        int i = nKart++;
                        if (i >= kartAd.Length) break;
                        var k = KyzKutu(kap, cx, cy, g, y, n.aci, "kyz-kart");
                        k.style.paddingBottom = y * 0.13f;
                        bool yatay = g >= y;
                        float ig = g * 0.88f;
                        var ad = KyzYazi(k, kartAd[i], yatay ? KyzTekSatir(kartAd[i], ig, 10f, 5f) : KyzSigdir(kartAd[i], ig, y * 0.3f, 9f, 5f), KyzKeceli, false, "kyz-kart-ad");
                        U.Kalinlastir(ad);
                        ad.style.width = ig;
                        var alt = KyzYazi(k, kartAlt[i], KyzTekSatir(kartAlt[i], ig, 7f, 4f), KyzGri, false, "kyz-kart-alt");
                        alt.style.width = ig;
                        break;
                    }
                    case "liste":
                    {
                        if (nListe++ > 0 || n.satir <= 0f) break;
                        // çizgili kâğıt: her satır bir çizgi aralığı; yazı aralığın altındaki çizgiye oturur
                        var k = KyzKutu(kap, cx, cy, g, y, n.aci, "kyz-liste");
                        float aralik = n.satir * y, ust = n.ilk * y, ig = g * 0.84f;
                        for (int r = 0; r < liste.Length; r++)
                        {
                            if (ust + (r + 1) * aralik > y * 0.86f) break;   // kâğıdın kalkık alt kenarına yazılmaz
                            string s = r == 0 ? liste[r] + ":" : "– " + liste[r];   // dil:yok (noktalama)
                            float fs = KyzTekSatir(s, ig, aralik * 0.74f, 5f);
                            var l = KyzYazi(k, s, fs, r == 0 ? KyzSiyah : KyzMavi, true, "kyz-satir");
                            l.style.left = g * 0.08f;
                            l.style.top = ust + r * aralik;
                            l.style.width = ig;
                            l.style.height = aralik;
                            if (r == 0) KyzCizgi(k, g * 0.08f + Mathf.Min(ig, s.Length * fs * KyzHarfEni(s)) * 0.5f, ust + aralik * 1.02f, Mathf.Min(ig, s.Length * fs * KyzHarfEni(s)), 1.1f, -0.6f, KyzSiyah);
                            if (r == 2)   // yapılmış iş: üstü çizili
                                KyzCizgi(k, g * 0.08f + Mathf.Min(ig, s.Length * fs * KyzHarfEni(s)) * 0.5f, ust + (r + 0.62f) * aralik, Mathf.Min(ig, s.Length * fs * KyzHarfEni(s)) * 1.04f, 1.3f, -1.4f, KyzMavi);
                        }
                        break;
                    }
                    case "fis":
                    {
                        int i = nFis++;
                        int sira = Array.IndexOf(notlar, n);
                        var kenar = KyzGorunenKenar(notlar, sira, W, H);   // u314: öndeki fişin eğik kenarı
                        // u315: bu fiş başka bir fişin ÖNÜNDEyse (arkadaki sağı onun altında) yazıları solda biraz içeriden başlar:
                        // render'daki kâğıt kutudan dar, soldaki sütun arkadaki fişin üstüne taşıyordu (Erman)
                        bool ondeki = false;
                        for (int j = 0; j < sira && !ondeki; j++)
                            if (notlar[j] != null && notlar[j].tur == "fis" && KyzGorunenKenar(notlar, j, W, H) != null &&   // dil:yok
                                KyzOndekiSira(notlar, j, W, H) == sira) ondeki = true;
                        KyzFisKur(kap, n, cx, cy, g, y, kenar, ondeki ? g * 0.08f : 0f);   // basılı fiş metni (yerleşimde içerik yoksa boş kalır)
                        if (string.IsNullOrEmpty(n.icerik) ? i != 2 : n.icerik != "kasa") break;   // dil:yok  (damga yalnız kasa fişinde; eski yerleşimde üçüncü fiş)
                        string s = Dil.L("ÖDENDİ");
                        if (kysToon)
                        {
                            // u247 toon: damga fişin GÖRÜNEN kısmına sığar (sağı yandaki fişin altında: n.sag); eğim azaltıldı,
                            // çerçeve payı inceltildi. Dönmüş çerçevenin yatay eni görünen enin ~%80'ini geçmez.
                            float gorG = g * (n.sag > 0.01f ? Mathf.Min(1f, n.sag) : 1f);
                            if (kenar != null) gorG = Mathf.Min(kenar(y * 0.45f), kenar(y * 0.75f)) - 1.5f;   // u314: damganın satırlarında görünen en
                            float metinG = Mathf.Max(8f, gorG * 0.58f - 0.4f * s.Length);   // harf aralığı (USS 0.6px → 0.4px) payı
                            var kt = KyzKutu(kap, cx - (g - gorG) * 0.5f, cy + y * 0.10f, gorG, y * 0.3f, n.aci - 9f, "kyz-damga-kap");
                            var lt = KyzYazi(kt, s, KyzTekSatir(s, metinG, 9f, 3.5f), KyzKirmizi, false, "kyz-damga");
                            U.Kalinlastir(lt);
                            lt.style.paddingLeft = lt.style.paddingRight = 2f;
                            lt.style.paddingTop = lt.style.paddingBottom = 0.5f;
                            lt.style.borderLeftWidth = lt.style.borderRightWidth = lt.style.borderTopWidth = lt.style.borderBottomWidth = 1.2f;
                            lt.style.letterSpacing = 0.4f;
                            lt.style.borderLeftColor = lt.style.borderRightColor = lt.style.borderTopColor = lt.style.borderBottomColor = KyzKirmizi;
                            break;
                        }
                        var k = KyzKutu(kap, cx - g * 0.08f, cy + y * 0.10f, g, y * 0.3f, n.aci - 14f, "kyz-damga-kap");   // sağındaki fişe taşmasın: biraz solda
                        var l = KyzYazi(k, s, KyzTekSatir(s, g * 0.74f, 12f, 5f), KyzKirmizi, false, "kyz-damga");
                        U.Kalinlastir(l);
                        l.style.borderLeftColor = l.style.borderRightColor = l.style.borderTopColor = l.style.borderBottomColor = KyzKirmizi;
                        break;
                    }
                }
                KdkNotOgeleriKaydet(n, kap, kdkOnce);   // KANCA: bu kâğıdın yazı öğeleri (UiKayitlarDokunus.cs)
            }
        }

        // ------------------------------------------------------------------ fişler

        /// <summary>Fişin üstünde iğnenin kapladığı pay (tasarım pikseli; ~2 cm) ve barkod dokusu (koddan, bir kez).</summary>
        const float KyzFisUst = 20f;
        const string KyzMarka = "ORDER PLEASE", KyzDukkan = "Burger Queen";   // dil:yok (özel adlar)
        static Texture2D kyzBarkod;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void KyzBarkodOyunBasi() { kyzBarkod = null; }

        /// <summary>Barkod: 96 × 1 piksellik çizgili doku (beyaz çubuklar, arası saydam; rengi öğenin tonundan). Nokta süzme: çubuklar keskin.</summary>
        static Texture2D KyzBarkodDoku()
        {
            if (kyzBarkod != null) return kyzBarkod;
            const int w = 96;
            kyzBarkod = new Texture2D(w, 1, TextureFormat.RGBA32, false)
            {
                name = "Kayitlar_barkod",
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Point,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[w];
            int x = 0, sira = 0;
            while (x < w)
            {
                // çubuk ve boşluk enleri 1–3 piksel (sözde rastgele, hep aynı desen); iki uçta ve ortada koruma çubukları
                int en = 1 + Mathf.FloorToInt(AmgKarma(sira + 5, 9.731f) * 2.99f);
                bool dolu = sira % 2 == 0;
                for (int k = 0; k < en && x < w; k++, x++) px[x] = dolu ? new Color32(255, 255, 255, 255) : new Color32(255, 255, 255, 0);
                sira++;
            }
            kyzBarkod.SetPixels32(px);
            kyzBarkod.Apply(false, true);
            return kyzBarkod;
        }

        /// <summary>
        /// Boş fiş kâğıdına basılı fiş metni (render'daki karalamanın yerine): başlık, kalemler ve fiyatlar (sol / sağ yaslı
        /// iki sütun), kesik ayraçlar, toplam, barkod. İçerik n.icerik'e göre (betikteki KYS_FISLER); metinler seçili dilde,
        /// fiyatlar Dil.Para ile. Yazı iğnenin altından başlar ve kâğıdın GÖRÜNEN kısmında kalır (n.gorunen / n.sag: gerisi
        /// başka eşyanın arkasında); sığmayan satır yazılmaz, uzun çeviri küçülür. Fiş ekranda ~40–60 px genişliğinde:
        /// yazı 1080p'de doku gibi okunur, 4K'da seçilir.
        /// </summary>
        void KyzFisKur(VisualElement kap, KyzNot n, float cx, float cy, float g, float y, Func<float, float> kenar = null, float solPay = 0f)
        {
            if (string.IsNullOrEmpty(n.icerik)) return;
            float gor = n.gorunen > 0.01f ? Mathf.Min(1f, n.gorunen) : 1f, sagOran = n.sag > 0.01f ? Mathf.Min(1f, n.sag) : 1f;
            var k = KyzKutu(kap, cx, cy, g, y, n.aci, "kyz-fis");
            float ix = g * 0.09f + solPay, ig = g * sagOran - g * (sagOran < 0.999f ? 0.12f : 0.18f) - solPay;
            float alt = gor < 0.999f ? y * gor : y * 0.93f;   // tam görünen fişin alt kenarı kalkık: oraya yazılmaz
            float boy = Mathf.Clamp(g * 0.098f, 3.4f, 6.5f), yy = KyzFisUst;
            Color murekkep = new Color(0.16f, 0.16f, 0.20f, 0.82f), soluk = new Color(0.24f, 0.25f, 0.30f, 0.62f);

            // u314: satırın görünen eni (öndeki fişin eğik kenarına kadar; kenar yoksa sabit ig)
            float Ig(float ust, float h) => kenar == null ? ig : Mathf.Max(4f, Mathf.Min(ig, Mathf.Min(kenar(ust), kenar(ust + h)) - ix - g * 0.06f));
            void Orta(string s, float b, bool kalin)
            {
                float h = b * 1.26f;
                if (yy + h > alt) { yy = alt + 1f; return; }
                float igS = Ig(yy, h);
                var l = KyzYazi(k, s, KyzTekSatir(s, igS, b, 2.4f), murekkep, false, "kyz-fis-satir");
                l.style.left = ix;
                l.style.top = yy;
                l.style.width = igS;
                l.style.height = h;
                l.style.unityTextAlign = TextAnchor.MiddleCenter;
                if (kalin) U.Kalinlastir(l);
                yy += h;
            }
            void Cift(string sol, string sag, bool kalin)
            {
                float h = boy * 1.26f;
                if (yy + h > alt) { yy = alt + 1f; return; }
                float igS = Ig(yy, h), sg = igS * 0.62f, rg = igS * 0.38f;
                float fs = Mathf.Min(KyzTekSatir(sol, sg, boy, 2.4f), KyzTekSatir(sag, rg, boy, 2.4f));   // satırın iki yanı aynı boyda
                var a = KyzYazi(k, sol, fs, murekkep, false, "kyz-fis-satir");
                a.style.left = ix;
                a.style.top = yy;
                a.style.width = sg;
                a.style.height = h;
                a.style.unityTextAlign = TextAnchor.MiddleLeft;
                var b2 = KyzYazi(k, sag, fs, murekkep, false, "kyz-fis-satir");
                b2.style.left = ix + sg;
                b2.style.top = yy;
                b2.style.width = rg;
                b2.style.height = h;
                b2.style.unityTextAlign = TextAnchor.MiddleRight;
                if (kalin) { U.Kalinlastir(a); U.Kalinlastir(b2); }
                yy += h;
            }
            void Ayrac()
            {
                if (yy + 3f > alt) { yy = alt + 1f; return; }
                // kesik çizgi: kısa parçalar (termal yazıcının "- - - -" satırı)
                float igS = Ig(yy, 3f);
                int adet = Mathf.Max(4, Mathf.RoundToInt(igS / 3.2f));
                float parca = igS / adet;
                for (int i = 0; i < adet; i++) KyzCizgi(k, ix + (i + 0.5f) * parca, yy + 1.5f, parca * 0.56f, 0.7f, 0f, soluk);
                yy += 3f;
            }
            void Barkod(string numara)
            {
                float h = Mathf.Clamp(g * 0.20f, 6f, 12f);
                if (yy + h + 2f > alt) { yy = alt + 1f; return; }
                var e = U.Gecirgen(k, "kyz-barkod");
                float igS = Ig(yy, h + 2f);
                e.style.left = ix + igS * 0.08f;
                e.style.top = yy + 1.5f;
                e.style.width = igS * 0.84f;
                e.style.height = h;
                e.style.backgroundImage = new StyleBackground(KyzBarkodDoku());
                e.style.unityBackgroundImageTintColor = murekkep;
                yy += h + 2.5f;
                if (!string.IsNullOrEmpty(numara)) Orta(numara, boy * 0.78f, false);
            }
            string X(int adet, string ad) => adet + " × " + ad;   // dil:yok (adet işareti)
            string sipNo = Dil.L("Sipariş no"), tarih = Dil.L("Tarih"), mesafe = Dil.L("Mesafe");

            switch (n.icerik)
            {
                case "yakit":
                    Orta(BuyukHarf(Dil.L("Yakıt")), boy * 1.15f, true);
                    Orta(Dil.F("Pompa {0}", 3), boy, false);
                    Ayrac();
                    Orta(Dil.L("Kurşunsuz 95"), boy, false);
                    Orta((18.40).ToString("0.00", Dil.Kultur) + " L", boy, false);   // dil:yok (birim)
                    Orta("× " + Dil.Para(1.62, false), boy, false);   // dil:yok
                    Ayrac();
                    Cift(Dil.L("Toplam"), Dil.Para(29.81, false), true);
                    Cift(Dil.L("KDV"), Dil.Para(6.34, false), false);
                    Orta(Dil.L("Nakit"), boy, false);
                    Ayrac();
                    Orta("12.03  08:14", boy * 0.9f, false);   // dil:yok
                    Barkod("0142 7781 3");   // dil:yok
                    Orta(Dil.L("Teşekkürler!"), boy, false);
                    break;
                case "teslimat":
                    Orta(KyzMarka, boy * 1.05f, true);
                    Orta(Dil.L("Teslimat fişi"), boy, false);
                    Ayrac();
                    Cift(sipNo, "48213", false);   // dil:yok
                    Cift(mesafe, (3.2).ToString("0.0", Dil.Kultur) + " km", false);   // dil:yok (birim)
                    Cift(Dil.L("Teslimat ücreti"), Dil.Para(2.90, false), false);
                    Cift(Dil.L("Bahşiş"), Dil.Para(1.00, false), false);
                    Ayrac();
                    Orta(Dil.L("Teslim edildi"), boy, true);
                    Orta("12.03  19:42", boy * 0.9f, false);   // dil:yok
                    Barkod("48213 07");   // dil:yok
                    break;
                case "kasa":
                    Orta(KyzMarka, boy * 1.15f, true);
                    Orta(Dil.L("Kurye ve teslimat hizmetleri"), boy * 0.82f, false);
                    Ayrac();
                    Cift(sipNo, "48213", false);   // dil:yok
                    Cift(tarih, "12.03", false);   // dil:yok
                    Ayrac();
                    Cift(X(2, Dil.L("Burger")), Dil.Para(17.80, false), false);
                    Cift(X(1, Dil.L("Pizza dilimi")), Dil.Para(4.50, false), false);
                    Cift(X(2, Dil.L("Patates")), Dil.Para(7.00, false), false);
                    Cift(X(3, Dil.L("Ayran")), Dil.Para(5.40, false), false);
                    Cift(Dil.L("Teslimat ücreti"), Dil.Para(2.90, false), false);
                    Ayrac();
                    Cift(Dil.L("Toplam"), Dil.Para(37.60, false), true);
                    Cift(Dil.L("KDV"), Dil.Para(6.27, false), false);
                    Ayrac();
                    Barkod("8 690142 048213");   // dil:yok
                    Orta(Dil.L("Teşekkürler!"), boy, false);
                    break;
                case "dukkan":
                    Orta(KyzDukkan, boy * 1.15f, true);
                    Cift(sipNo, "0142", false);   // dil:yok
                    Ayrac();
                    Cift(X(1, Dil.L("Menü")), Dil.Para(9.90, false), false);
                    Cift(X(1, Dil.L("Burger")), Dil.Para(8.90, false), false);
                    Cift(X(2, Dil.L("Ayran")), Dil.Para(3.60, false), false);
                    Ayrac();
                    Cift(Dil.L("Toplam"), Dil.Para(22.40, false), true);
                    Cift(Dil.L("Nakit"), Dil.Para(25.00, false), false);
                    Ayrac();
                    Barkod("0142 2240");   // dil:yok
                    Orta(Dil.L("Teşekkürler!"), boy, false);
                    break;
                case "kira":
                    Orta(BuyukHarf(Dil.L("Kira makbuzu")), boy * 1.05f, true);
                    Ayrac();
                    Cift(Dil.L("Garaj kirası"), Dil.Para(850, true), false);
                    Cift(tarih, "01.03", false);   // dil:yok
                    Ayrac();
                    Cift(Dil.L("Toplam"), Dil.Para(850, true), true);
                    Barkod(null);
                    break;
            }
        }

        // ------------------------------------------------------------------ klasör sırt etiketleri

        /// <summary>
        /// Klasör sırtlarındaki etiketlere keçeli kalemle yazı (sıra: dik klasörler, sonra yatık yığın). Dik etikette yazı
        /// aşağıdan yukarı okunur. Kadrajın kenarında kesilen etiket yazılmaz (yarım yazı görünmesin).
        /// </summary>
        void KyzKlasorleriKur(VisualElement kap)
        {
            var et = kycYer.klasorler;
            if (et == null) return;
            float W = KyzTasarimG, H = KyzTasarimY;
            string[] yazi =
            {
                Dil.L("Banka"), Dil.L("Vergi"), Dil.F("Faturalar {0}", DateTime.Now.Year), Dil.L("Kurye sözleşmeleri"), Dil.L("Sigorta"),
            };
            for (int i = 0; i < et.Length && i < yazi.Length; i++)
            {
                var e = et[i];
                if (e == null || e.g <= 0.002f || e.b <= 0.002f) continue;
                float yariG = e.g * 0.5f, yariY = e.b * 0.5f * W / H;
                if (e.x - yariG < 0.003f || e.x + yariG > 0.997f || e.y - yariY < 0.003f || e.y + yariY > 0.997f) continue;
                float g = e.g * W, y = e.b * W;
                bool dik = e.dik == 1;
                // dik etiket: kutu yan yatırılıp (-90°) kurulur; uzun kenarı yazının satırı olur
                float uzun = dik ? y : g, kisa = dik ? g : y;
                var k = KyzKutu(kap, e.x * W, e.y * H, uzun, kisa, e.aci - (dik ? 90f : 0f), "kyz-etiket");
                float fs = Mathf.Min(kisa * (dik ? 0.46f : 0.66f), KyzTekSatir(yazi[i], uzun * 0.86f, 18f, 5f));
                KyzYazi(k, yazi[i], fs, KyzKeceli, true, "kyz-etiket-yazi");
            }
        }

        // ------------------------------------------------------------------ duvar takvimi

        /// <summary>
        /// Takvimi (ay / yıl başlığı, gün adları, ızgara, günler, işaretler) verilen kaba bugünün tarihiyle çizer. Önemli günler
        /// (ödeme günleri, tatiller) ve ızgaranın altındaki açıklama satırı ana menü garajındaki takvimle ortak: TakvimIsaretleri.cs. Yerler
        /// yerlesim.json > canli > takvimBaslik / takvimIzgara (render'da boş kâğıt). Haftanın ilk günü etkin dilin kültüründen
        /// (Türkçe ve Avrupa dillerinde Pazartesi, İngilizce'de Pazar); ay 4–6 hafta satırına göre ızgara boyu ayarlanır.
        /// </summary>
        void KyzTakvimCiz(VisualElement kap)
        {
            if (kap == null) return;
            kap.Clear();
            if (!KyzTakvimVar()) return;
            float W = KyzTasarimG, H = KyzTasarimY;
            var bugun = DateTime.Now;
            int yil = bugun.Year, ay = bugun.Month, gunSayisi = DateTime.DaysInMonth(yil, ay);
            int haftaBasi = (int)DayOfWeek.Monday;   // Türkçe: Pazartesi (tr-TR kültürü her platformda olmayabilir: sorulmaz)
            if (!Dil.Turkce)
            {
                try { haftaBasi = (int)Dil.Kultur.DateTimeFormat.FirstDayOfWeek; } catch (Exception) { }
            }
            int kayma = (((int)new DateTime(yil, ay, 1).DayOfWeek - haftaBasi) % 7 + 7) % 7;   // ayın 1'inin sütunu
            int hafta = (kayma + gunSayisi + 6) / 7;

            // üstteki resim: o ayın illüstrasyonu (takvim_01..12.png: Resources/UI/Takvim/ay_NN.png × sahnedeki kâğıdın ışığı; betik yazar). Yeri ya da dosyası
            // yoksa kâğıt boş kalır. Alt kapta olduğu için ışık kapanınca sahneyle birlikte kararır.
            var gr = kycYer.takvimGorsel;
            if (gr != null && gr.x1 - gr.x0 > 0.01f && gr.y1 - gr.y0 > 0.01f)
            {
                var resim = Resources.Load<Texture2D>(KayitlarSahneGorselleri.Onek + "takvim_" + ay.ToString("00"));   // seçili stilin klasöründen (orijinal / toon)
                if (resim == null) resim = Resources.Load<Texture2D>("UI/Takvim/ay_" + ay.ToString("00"));   // ışıklı kopya yoksa asıl resim (tek set; ana menü takvimiyle ortak)
                if (resim != null)
                {
                    var ge = U.Gecirgen(kap, "kyz-takvim-gorsel");
                    ge.style.left = gr.x0 * W;
                    ge.style.top = gr.y0 * H;
                    ge.style.width = (gr.x1 - gr.x0) * W;
                    ge.style.height = (gr.y1 - gr.y0) * H;
                    ge.style.backgroundImage = new StyleBackground(resim);
                }
            }

            // başlık: AY YIL (basılı, marka turuncusu)
            var b = kycYer.takvimBaslik;
            if (b != null && b.x1 - b.x0 > 0.01f && b.y1 - b.y0 > 0.002f)
            {
                float bg = (b.x1 - b.x0) * W, by = (b.y1 - b.y0) * H;
                string baslik = BuyukHarf(GameClock.MonthNameOf(ay)) + " " + yil;   // dil:yok (ayraç)
                var k = KyzKutu(kap, (b.x0 + b.x1) * 0.5f * W, (b.y0 + b.y1) * 0.5f * H, bg, by, 0f, "kyz-takvim-baslik");
                U.Kalinlastir(KyzYazi(k, baslik, Mathf.Min(by * 0.70f, KyzTekSatir(baslik, bg * 0.94f, 22f, 6f)), KyzBaski, false, "kyz-takvim-ay"));
            }

            // ızgara: üstte gün adları satırı (hücrenin 0,8'i kadar), altında hafta satırları
            var a = kycYer.takvimIzgara;
            float x0 = a.x0 * W, y0 = a.y0 * H, g = (a.x1 - a.x0) * W, y = (a.y1 - a.y0) * H;
            // açıklama satırı (lejant) ızgaranın altında: sayfanın alt boşluğu + ızgaradan alınan ince bir şerit (ızgara o kadar kısalır)
            var sayfa = kycYer.takvimSayfa;
            float altBosluk = sayfa != null && sayfa.y1 > a.y1 ? Mathf.Max(0f, (sayfa.y1 - a.y1) * H - 1.5f) : 0f;
            float lejantY = Mathf.Clamp(g * 0.09f, 9f, 16f), alinan = Mathf.Max(0f, lejantY - altBosluk);
            y -= alinan;
            TakvimIsaretleri.LejantCiz(kap, x0, y0 + y + 0.5f, g, lejantY, KyzGri, Color.white, KyzElYazisi());
            float sutun = g / 7f, satir = y / (hafta + 0.8f), adY = satir * 0.8f;
            string[] gunAdi = { Dil.L("Paz"), Dil.L("Pzt"), Dil.L("Sal"), Dil.L("Çar"), Dil.L("Per"), Dil.L("Cum"), Dil.L("Cmt") };   // DayOfWeek sırası (Pazar = 0)
            var cizgi = new Color(0.27f, 0.28f, 0.32f, 0.55f);
            for (int c = 0; c < 7; c++)
            {
                int dow = (haftaBasi + c) % 7;
                var k = KyzKutu(kap, x0 + (c + 0.5f) * sutun, y0 + adY * 0.5f, sutun, adY, 0f, "kyz-takvim-hucre");
                U.Kalinlastir(KyzYazi(k, gunAdi[dow], KyzTekSatir(gunAdi[dow], sutun * 0.70f, adY * 0.62f, 4f), dow == 0 ? KyzKirmizi : KyzGri, false, "kyz-takvim-gun-adi"));
            }
            for (int r = 0; r <= hafta; r++) KyzCizgi(kap, x0 + g * 0.5f, y0 + adY + r * satir, g, 1.1f, 0f, cizgi);
            for (int c = 0; c <= 7; c++) KyzCizgi(kap, x0 + c * sutun, y0 + adY + hafta * satir * 0.5f, 1.1f, hafta * satir, 0f, cizgi);

            float capraz = Mathf.Atan2(satir, sutun) * Mathf.Rad2Deg;
            for (int gun = 1; gun <= gunSayisi; gun++)
            {
                int h = kayma + gun - 1, c = h % 7, r = h / 7, dow = (haftaBasi + c) % 7;
                float cx = x0 + (c + 0.5f) * sutun, cy = y0 + adY + (r + 0.5f) * satir;
                var k = KyzKutu(kap, cx, cy, sutun, satir, 0f, "kyz-takvim-hucre");
                // önemli günler (TakvimIsaretleri.cs): tatilde rakam kırmızı; ödeme simgesi sağ altta olduğu için rakam biraz sol üste kayar
                var isaret = TakvimIsaretleri.Gun(yil, ay, gun, Dil.Aktif);
                var l = KyzYazi(k, gun.ToString(), Mathf.Min(satir * 0.56f, sutun * 0.5f),
                                dow == 0 || TakvimIsaretleri.TatilMi(isaret) ? KyzKirmizi : KyzKeceli, false, "kyz-takvim-gun");
                var kay = TakvimIsaretleri.RakamKaymasi(isaret, sutun, satir);
                if (kay != Vector2.zero) l.style.translate = new Translate(kay.x, kay.y);
                TakvimIsaretleri.HucreCiz(kap, isaret, gun, cx - sutun * 0.5f, cy - satir * 0.5f, sutun, satir, Color.white);
                if (gun < bugun.Day)
                {
                    // geçen gün: kalemle çapraz çizik (her gün biraz farklı: elle çizilmiş)
                    float f = AmgKarma(gun + 11, 7.131f), f2 = AmgKarma(gun + 3, 3.917f);
                    KyzCizgi(kap, cx + (f - 0.5f) * 1.6f, cy + (f2 - 0.5f) * 1.6f, Mathf.Sqrt(sutun * sutun + satir * satir) * (0.62f + 0.14f * f), 1.4f,
                             -capraz + (f2 - 0.5f) * 9f, KyzMavi);
                }
                else if (gun == bugun.Day)
                {
                    // bugün: kırmızı kalemle halka (hafif yamuk), rakam kalın
                    U.Kalinlastir(l);
                    var halka = U.Gecirgen(kap, "kyz-takvim-bugun");
                    float hg = sutun * 0.98f, hy = satir * 0.96f;
                    halka.style.left = cx - hg * 0.5f;
                    halka.style.top = cy - hy * 0.5f;
                    halka.style.width = hg;
                    halka.style.height = hy;
                    halka.style.borderLeftColor = halka.style.borderRightColor = halka.style.borderTopColor = halka.style.borderBottomColor = KyzKirmizi;
                    halka.style.rotate = new Rotate(new Angle(-9f, AngleUnit.Degree));
                }
            }
        }
    }
}
