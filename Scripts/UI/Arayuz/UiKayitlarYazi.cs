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
    /// ilk: ilk yazılabilir satırın üstü (kâğıdın üstünden, boya oran).
    /// </summary>
    [Serializable]
    public class KyzNot
    {
        public string tur;
        public float x, y, g, b, aci, satir, ilk;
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
    ///    basılı ad ve unvan, çizgili kâğıtta "Yapılacaklar" listesi (yazı çizgilere oturur, bir madde üstü çizili), bir fişte
    ///    kırmızı "ÖDENDİ" damgası.
    ///  • Klasör sırt etiketleri: "Faturalar 2026" (yıl gerçek tarihten), "Vergi", "Kurye sözleşmeleri", "Sigorta"…
    ///  • Duvar takvimi: üstte o AYIN resmi (on iki ayrı çizim: takvim_01..12.png), gerçek bugünün ayı ve yılı, haftanın ilk günü dile göre (Dil.Kultur), gün ızgarası (ayın 1'i doğru
    ///    sütunda; 4–6 satır), geçen günler kalemle çizili, bugün kırmızı halkalı; ödeme günleri (1: kira, 15: maaş, ay sonu: vergi,
    ///    cuma: fatura) ve tatiller keçeli kalemle işaretli, altta küçük açıklama satırı (TakvimIsaretleri.cs). Gün değişince (gece yarısı ekran açıkken de)
    ///    yeniden kurulur. Sayfanın kıpırdayan sağ alt köşesinde (sahne kesiti) aynı çizimin bir kopyası durur: köşe oynarken
    ///    rakamlar da kâğıtla birlikte döner.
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

        /// <summary>Notların, etiketlerin ve takvimin kabı (kycAlt'ın ilk çocuğu) ve takvim köşesi kesitinin içindeki kopya kabı.</summary>
        VisualElement kyzKap, kyzKoseKap;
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
            kyzNotlar = U.Gecirgen(kyzKap, "kyz-katman");
            kyzTakvim = U.Gecirgen(kyzKap, "kyz-katman");
            KyzIcerikKur();
        }

        /// <summary>
        /// KycKur'dan, takvim köşesinin kesiti kurulunca: kesitin içine takvim çiziminin bir kopyası konur (kesit taşanı
        /// kırpar). Köşe oynarken kesit görünür olur ve altındaki asıl çizimi örter; rakamlar kâğıtla birlikte döner.
        /// </summary>
        void KyzTakvimKosesi(VisualElement kesit)
        {
            if (kesit == null || kyzKap == null || !KyzTakvimVar()) return;
            kesit.style.overflow = Overflow.Hidden;
            kyzKoseKap = U.Gecirgen(kesit, "kyz-kap");
            kyzKoseKap.style.width = KyzTasarimG;
            kyzKoseKap.style.height = KyzTasarimY;
            kyzTakvimKopya = U.Gecirgen(kyzKoseKap, "kyz-katman");
            KyzTakvimCiz(kyzTakvimKopya);
        }

        /// <summary>KycYerles'ten (ekran boyu değişti): kaplar tuvalin yeni enine ölçeklenir; köşe kopyası kesitin içinde tuvalin başına hizalanır.</summary>
        void KyzYerles()
        {
            if (kyzKap == null || kysDg < 2f) return;
            float s = kysDg / KyzTasarimG;
            kyzKap.style.scale = new Scale(new Vector3(s, s, 1f));
            if (kyzKoseKap != null && kycTakvim != null)
            {
                kyzKoseKap.style.left = -kycTakvim.k.x0 * kysDg;
                kyzKoseKap.style.top = -kycTakvim.k.y0 * kysDy;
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
            kyzKap = kyzKoseKap = kyzTakvim = kyzTakvimKopya = kyzNotlar = null;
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
            foreach (var n in notlar)
            {
                if (n == null || !n.Gecerli) continue;
                float g = n.g * W, y = n.b * W, cx = n.x * W, cy = n.y * H;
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
                        if (i != 2) break;   // yalnız panonun altındaki uzun fişte damga
                        var k = KyzKutu(kap, cx - g * 0.08f, cy + y * 0.10f, g, y * 0.3f, n.aci - 14f, "kyz-damga-kap");   // sağındaki fişe taşmasın: biraz solda
                        string s = Dil.L("ÖDENDİ");
                        var l = KyzYazi(k, s, KyzTekSatir(s, g * 0.74f, 12f, 5f), KyzKirmizi, false, "kyz-damga");
                        U.Kalinlastir(l);
                        l.style.borderLeftColor = l.style.borderRightColor = l.style.borderTopColor = l.style.borderBottomColor = KyzKirmizi;
                        break;
                    }
                }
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

            // üstteki resim: o ayın çizimi (takvim_01..12.png; betik sahnedeki kâğıdın ışığıyla çarpıp yazar). Yeri ya da dosyası
            // yoksa kâğıt boş kalır. Alt kapta olduğu için ışık kapanınca sahneyle birlikte kararır.
            var gr = kycYer.takvimGorsel;
            if (gr != null && gr.x1 - gr.x0 > 0.01f && gr.y1 - gr.y0 > 0.01f)
            {
                var resim = Resources.Load<Texture2D>("UI/Kayitlar/takvim_" + ay.ToString("00"));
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
