using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Hedefler menüsü. Haftalık (Ornek 7), Büyük hedefler (22), Başarımlar ve kilometre taşları (8), Koleksiyon:
    /// efsaneler ve rütbeler (9). Ödüller kendiliğinden yatar: "al" düğmesi yoktur. Hesaplar eski pencerelerle (UiGelisim.cs >
    /// UiHedefler, UiFaturalar.cs, UiBasarimlar.cs, UiFinans.cs, UiBolgelerEfsaneler.cs) aynı. Stil: Krem/HedeflerKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme HaftalikKremKur() => new HaftalikKrem();
        static UiSekme BuyukHedeflerKremKur() => new BuyukHedeflerKrem();
        static UiSekme BasarimlarKremKur() => new BasarimlarKrem();
        static UiSekme KoleksiyonKremKur() => new KoleksiyonKrem();

        // ================================================================== Haftalık

        class HaftalikKrem : KremSekme
        {
            VisualElement sezon;
            Label sezonAd, sezonAlt, sezonSayi;
            K.CubukP sezonCubuk;
            Button hazirlan;
            string sezonIpucu = "";
            ScrollView kaydir;
            readonly List<Kart> kartlar = new List<Kart>();
            Label toplamAlt, toplamSayi, toplamGun;
            K.CubukP toplamCubuk;

            class Kart { public VisualElement kok, simge, para, itibar, tik; public Label ad, sayi, odul; public K.CubukP cubuk; public string ipucu; }

            public override ScrollView AnaKaydir => kaydir;

            protected override void Kur()
            {
                sezon = K.Kart(kok, "k-serit", "mavi", "kh-sezon");
                K.Simge(sezon, "takvim", 30f, "k-serit-simge");
                sezonAd = K.Yazi(sezon, "", "k-orta", "k-sabit");
                sezonAlt = K.Yazi(sezon, "", "k-soluk", "k-tek", "k-esnek", "kh-sezon-alt");
                sezonCubuk = K.Cubuk(sezon, "kh-sezon-cubuk");
                sezonSayi = K.Yazi(sezon, "", "k-sabit");
                hazirlan = K.Dugme(sezon, Dil.L("Hazırlan"), () => ui.SekmeyeGit(Tab.Kampanyalar), "k-ara");
                ui.Ipucu(sezonAlt, () => sezonIpucu);
                ui.Ipucu(sezonAd, () => sezonIpucu);

                kaydir = K.Kaydir(kok);
                VisualElement sira = null;
                for (int i = 0; i < 6; i++)
                {
                    if (i % 3 == 0) sira = K.Sira(kaydir.contentContainer, "kh-sira");
                    KartKur(sira);
                }

                var t = K.Kart(kok, "kh-toplam");
                K.Simge(t, "kupa", 38f);
                var g = K.Kolon(t, "kh-toplam-yazi");
                K.Yazi(g, Dil.L("Bu haftanın hedefleri"), "k-orta");
                toplamAlt = K.Yazi(g, Dil.L("Pazartesi 6 yeni hedef gelir"), "k-soluk");
                toplamCubuk = K.Cubuk(t, "k-esnek");
                toplamSayi = K.Yazi(t, "", "k-orta", "k-sabit", "kh-bosluklu");
                toplamGun = K.Yazi(t, "", "k-vur", "k-sabit");
                ui.Ipucu(t, () => Dil.L("Her pazartesi 6 yeni hedef gelir. Tamamladığın hedefin ödülü hemen kasaya girer. ") +
                                  Dil.L("Hedefler şirketinin büyüklüğüne göre seçilir; yarım kalan hedef için ceza yok.") + "\n" +
                                  Dil.F("Bugüne kadar tamamlanan hedef: {0}", GoalManager.I != null ? GoalManager.I.completedTotal : 0));
            }

            void KartKur(VisualElement ust)
            {
                var k = new Kart { kok = K.Kart(ust, "kh-kart") };
                if (kartlar.Count % 3 == 2) k.kok.AddToClassList("son");
                var b = K.Sira(k.kok, "kh-kart-bas");
                k.simge = K.Simge(b, "canta", 38f);
                k.ad = K.Yazi(b, "", "k-orta", "k-tek", "k-esnek", "kh-kart-ad");
                k.cubuk = K.Cubuk(k.kok);
                var a = K.Sira(k.kok, "kh-kart-alt");
                k.sayi = K.Yazi(a, "", "k-orta", "k-tek", "k-esnek");
                k.tik = K.Simge(a, "tik", 22f);
                k.para = K.Simge(a, "para", 22f);
                k.odul = K.Yazi(a, "", "k-orta", "k-sabit", "kh-odul");
                k.itibar = K.Simge(a, "itibar", 24f, "kh-odul");
                ui.Ipucu(k.kok, () => k.ipucu);
                kartlar.Add(k);
            }

            public override void Yenile()
            {
                var gm = GoalManager.I;
                if (gm == null) return;
                SezonYenile();
                while (kartlar.Count < gm.Goals.Count)
                {
                    var s = kartlar.Count % 3 == 0 ? K.Sira(kaydir.contentContainer, "kh-sira") : kartlar[kartlar.Count - 1].kok.parent;
                    KartKur(s);
                }
                int biten = 0;
                for (int i = 0; i < kartlar.Count; i++)
                {
                    var k = kartlar[i];
                    bool v = i < gm.Goals.Count;
                    k.kok.style.visibility = v ? Visibility.Visible : Visibility.Hidden;   // satırdaki genişlikler bozulmasın
                    if (!v) continue;
                    var g = gm.Goals[i];
                    if (g.done) biten++;
                    U.Sinif(k.kok, "soluk", g.done);
                    K.SimgeAyarla(k.simge, KremHedefSimgesi(g.kind));
                    U.Metin(k.ad, KremHedefAdi(g));
                    k.cubuk.Ayarla(g.Progress01, g.done ? K.Yesil : K.Sari);
                    U.Metin(k.sayi, g.ProgressText);
                    U.Goster(k.tik, g.done);
                    U.Goster(k.para, !g.done);
                    U.Metin(k.odul, g.done ? Dil.L("alındı") : Ft(g.reward));
                    K.Ton(k.odul, g.done ? "k-soluk" : "k-iyi");
                    U.Goster(k.itibar, !g.done && g.reputation > 0f);
                    k.ipucu = g.Title + "\n" + Dil.F("Ödül: {0}", Ft(g.reward)) + (g.reputation > 0f ? Dil.L(" + itibar") : "") + (g.done ? Dil.L(" · alındı") : "");
                }
                toplamCubuk.Ayarla(gm.Goals.Count > 0 ? biten / (float)gm.Goals.Count : 0f, K.Yesil);
                U.Metin(toplamSayi, biten + " / " + gm.Goals.Count);
                U.Metin(toplamGun, Dil.F("{0} gün kaldı", gm.DaysLeft));
            }

            void SezonYenile()
            {
                var se = SezonEtkinlikleri.I;
                var a = se != null ? se.Aktif : null;
                int bas = 0;
                var y = a == null && se != null ? se.Yaklasan(out bas) : null;
                U.Goster(sezon, a != null || y != null);
                U.Goster(hazirlan, y != null && TabOpen(Tab.Kampanyalar));
                U.Goster(sezonCubuk.kok, a != null && se.hedefli);
                if (a != null)
                {
                    bool gercek = se.GercekTakvimde(a);
                    U.Metin(sezonAd, a.ad);
                    U.Metin(sezonAlt, a.aciklama);
                    if (se.hedefli)
                    {
                        float v = se.hedefTeslimat > 0 ? Mathf.Clamp01(se.BugunkuTeslimat / (float)se.hedefTeslimat) : 0f;
                        sezonCubuk.Ayarla(v, v >= 1f ? K.Yesil : K.Sari);
                        U.Metin(sezonSayi, Dil.F("{0} / {1} teslimat · {2} gün", se.BugunkuTeslimat, se.hedefTeslimat, se.KalanGun));
                        sezonIpucu = a.aciklama + "\n" + Dil.F("İptal + kaçan en fazla %{0:0}. Ödül: para, itibar, kalıcı +%1 komisyon", se.kayipSiniri * 100f) +
                                     (gercek ? " (×1,5)" : "") + (se.kampanya ? Dil.L(" · kampanya yayında") : "") + (se.prim ? Dil.L(" · kurye primi") : "") + ".";
                    }
                    else
                    {
                        U.Metin(sezonSayi, Dil.F("{0} gün", se.KalanGun));
                        sezonIpucu = Dil.L("Şirket yeni kurulduğu için hedefi yok: sadece talep değişiyor. ") + a.aciklama;
                    }
                    if (gercek) sezonIpucu += Dil.L(" · gerçek takvimde de!");
                }
                else if (y != null)
                {
                    U.Metin(sezonAd, y.ad);
                    U.Metin(sezonAlt, Dil.F("{0} gün sonra", bas - GameClock.I.Day) + " · " + KremKisa(y.aciklama));
                    U.Metin(sezonSayi, "");
                    sezonIpucu = Dil.F("{0} gün sonra · {1} gün", bas - GameClock.I.Day, y.gun) + "\n" + y.aciklama + Dil.L(" Başlamadan 3 gün önce hazırlık kartı gelir.");
                }
            }
        }

        // ================================================================== Büyük hedefler

        class BuyukHedeflerKrem : KremSekme
        {
            ScrollView kaydir;
            readonly List<Satir> satirlar = new List<Satir>();

            class Satir { public BuyukHedefler.Hedef h; public K.SatirP s; public K.CubukP cubuk; public Label sayi, puan; public VisualElement tik; }

            public override ScrollView AnaKaydir => kaydir;

            static string Simgesi(string id)
            {
                switch (id)
                {
                    case "borc": return "fis";
                    case "denetim": return "uyari";
                    case "pazar": return "grafik";
                    case "bolge": return "bayrak";
                    case "rakip": return "el";
                    default: return "ekip";
                }
            }

            /// <summary>Satırdaki kısa koşul; tamı ipucunda.</summary>
            static string Kisa(BuyukHedefler.Hedef h)
            {
                switch (h.id)
                {
                    case "borc": return Dil.F("{0} haftalık fatura", Faturalar.SonFatura);
                    case "denetim": return Dil.L("borç bitince gelir");
                    case "pazar": return Dil.L("bir hafta %70 pazar payı");
                    case "bolge": return Dil.F("{0} bölge", CityMap.I != null ? CityMap.I.MaxLevel : 5);
                    case "rakip": return Dil.L("60. günden sonra");
                    case "filo": return Dil.F("{0} kurye", 60);
                    default: return h.aciklama;
                }
            }

            /// <summary>Çubuğun yanındaki sayı ("1 / 6"); açıklamalı hâli ipucunda.</summary>
            static string Sayi(BuyukHedefler.Hedef h)
            {
                var rv = RivalCompany.I;
                var f = Faturalar.I;
                switch (h.id)
                {
                    case "borc": return f != null ? f.BorcOdenen + " / " + Faturalar.SonFatura : "–";
                    case "denetim":
                        if (f == null || !f.Ozgur) return "–";
                        if (f.DenetimGunu > 0 && GameClock.I != null) return Dil.F("{0} gün", Mathf.Max(0, f.DenetimGunu - GameClock.I.CompanyDay));
                        foreach (var x in f.Liste) if (x.tur == 3 && !x.kapandi) return Dil.F("{0} gün", Mathf.Max(0, f.KalanGun(x)));
                        return "–";
                    case "pazar": return rv != null && rv.myDeliveriesLastWeek + rv.deliveriesLastWeek > 0 ? $"%{rv.MarketShare * 100f:0}" : "–";
                    case "bolge": return CityMap.I != null ? CityMap.I.UnlockLevel + " / " + CityMap.I.MaxLevel : "–";
                    case "rakip": return rv != null ? (rv.Rakipler.Count - rv.AktifRakip) + " / " + rv.Rakipler.Count : "–";
                    case "filo": return CourierManager.I != null ? CourierManager.I.Couriers.Count + " / 60" : "–";
                    default: return h.ilerleme != null ? h.ilerleme() : "";
                }
            }

            /// <summary>Çubuğun oranı (yalnız görüntü); denetimin ölçülebilir ilerlemesi yok.</summary>
            static float Oran(string id)
            {
                var rv = RivalCompany.I;
                switch (id)
                {
                    case "borc": return Faturalar.I != null ? Faturalar.I.BorcOdenen / (float)Faturalar.SonFatura : 0f;
                    case "pazar": return rv != null && rv.myDeliveriesLastWeek + rv.deliveriesLastWeek > 0 ? rv.MarketShare / 0.70f : 0f;
                    case "bolge": return CityMap.I != null ? CityMap.I.UnlockLevel / (float)Mathf.Max(1, CityMap.I.MaxLevel) : 0f;
                    case "rakip": return rv != null && rv.Rakipler.Count > 0 ? (rv.Rakipler.Count - rv.AktifRakip) / (float)rv.Rakipler.Count : 0f;
                    case "filo": return CourierManager.I != null ? CourierManager.I.Couriers.Count / 60f : 0f;
                    default: return 0f;
                }
            }

            protected override void Kur()
            {
                kaydir = K.Kaydir(kok);
                foreach (var h in BuyukHedefler.Liste)
                {
                    var s = new Satir { h = h, s = K.Satir(kaydir.contentContainer) };
                    s.s.kok.AddToClassList("kh-buyuk");
                    K.Simge(s.s.sol, Simgesi(h.id), 46f);
                    U.Metin(s.s.ad, h.ad);
                    U.Metin(s.s.alt, Kisa(h));
                    s.cubuk = K.Cubuk(s.s.orta, "kh-buyuk-cubuk");
                    s.sayi = K.Yazi(s.s.orta, "", "k-orta", "k-tek", "kh-buyuk-sayi");
                    s.tik = K.Simge(s.s.sag, "tik", 26f);
                    K.Simge(s.s.sag, "itibar", 28f);
                    s.puan = K.Yazi(s.s.sag, "+" + h.puan, "k-orta", "k-iyi", "kh-buyuk-puan");
                    var hh = h;
                    ui.Ipucu(s.s.kok, () => hh.ad + ": " + hh.aciklama + "\n" + (hh.ilerleme != null && !BuyukHedefler.Tamam(hh.id) ? hh.ilerleme() + "\n" : "") + (BuyukHedefler.Tamam(hh.id) ? Dil.F("tamam · {0} · +{1}", BuyukHedefler.TarihOf(hh.id), hh.puan) : Dil.F("+{0} tecrübe puanı", hh.puan)));
                    satirlar.Add(s);
                }
                var alt = K.Sira(kok, "kh-buyuk-alt");
                K.Simge(alt, "kupa", 26f);
                ozet = K.Yazi(alt, "", "k-tek", "k-ara");
                K.Soru(alt, () => Dil.F("Her biri bir kez tecrübe puanı verir (döngü kapanınca kalıcı). Hepsi tamamlanınca ya da {0}. gün ", BuyukHedefler.ZaferGunu) +
                                  Dil.F("batmadan gelirse oyunu kazanırsın (bugün {0}. gün).", GameClock.I != null ? GameClock.I.CompanyDay : 0));
            }

            Label ozet;

            public override void Yenile()
            {
                foreach (var s in satirlar)
                {
                    bool t = BuyukHedefler.Tamam(s.h.id);
                    U.Sinif(s.s.kok, "secili", t);
                    s.cubuk.Ayarla(t ? 1f : Oran(s.h.id), t ? K.Yesil : K.Sari);
                    U.Metin(s.sayi, t ? Dil.L("tamam") : Sayi(s.h));
                    U.Goster(s.tik, t);
                }
                U.Metin(ozet, Dil.F("Büyük hedefler · {0} / {1}", BuyukHedefler.TamamSayisi, BuyukHedefler.Liste.Count) + (BuyukHedefler.Zafer ? Dil.L(" · kazandın") : ""));
            }
        }

        // ================================================================== Başarımlar ve kilometre taşları

        class BasarimlarKrem : KremSekme
        {
            int kategori;   // 0 yakın, 1..n kategori, n+1 kilometre taşları
            float son = -10f;
            readonly List<string> kategoriler = new List<string>();
            K.SecenekP suzgec;
            Label sayi;
            K.CubukP cubuk;
            K.Sanal<string, Oge, Kart> liste;
            readonly List<Oge> ogeler = new List<Oge>();

            class Oge { public string id, ad, aciklama, kisa, metin, simge, tarih, ek; public float oran; public bool acik, olculur; }
            class Kart { public VisualElement kok, kart, yuva, simge, altSira, tik; public Label ad, alt, metin; public K.CubukP cubuk; public Oge o; }

            public override ScrollView AnaKaydir => liste.kaydir;
            public override void Acildi() { son = -10f; }

            protected override void Kur()
            {
                foreach (var t in Basarimlar.Tanimlar) if (!kategoriler.Contains(t.kategori)) kategoriler.Add(t.kategori);
                var ust = K.Sira(kok, "kh-bas-ust");
                var kutu = K.Kart(ust, "kh-bas-kutu");
                K.Simge(kutu, "kupa", 34f);
                sayi = K.Yazi(kutu, "", "k-buyuk", "kh-bas-sayi");
                ui.Ipucu(kutu, () => Dil.L("Başarımlar bütün oyunlarında geçerlidir: şirketi satıp yeni şehirde başlasan da kaybolmaz. ") +
                                     (TestModu.Aktif ? Dil.L("Otomatik testte açılanlar sadece bu test için sayılır, kaydedilmez.") : Dil.L("Steam sürümünde aynı başarımlar Steam'de de açılır.")));
                var adlar = new string[kategoriler.Count + 2];
                adlar[0] = Dil.L("Yakın");
                for (int i = 0; i < kategoriler.Count; i++) adlar[i + 1] = KategoriAdi(i);
                adlar[adlar.Length - 1] = Dil.L("Taşlar");
                suzgec = K.Secenek(ust, adlar, () => kategori, v => { kategori = v; son = -10f; liste.kaydir.scrollOffset = Vector2.zero; Yenile(); });
                suzgec.kok.AddToClassList("k-esnek");
                suzgec.kok.AddToClassList("kh-bas-suzgec");
                for (int i = 0; i < kategoriler.Count; i++)
                {
                    string kat = kategoriler[i];
                    ui.Ipucu(suzgec.ogeler[i + 1], () =>
                    {
                        int n = 0, a = 0;
                        foreach (var x in Basarimlar.Tanimlar) if (x.kategori == kat) { n++; if (Basarimlar.AcikMi(x.id)) a++; }
                        return $"{Dil.L(kat)} · {a}/{n}";
                    });
                }
                ui.Ipucu(suzgec.ogeler[adlar.Length - 1], Dil.L("Kilometre taşları"));
                liste = new K.Sanal<string, Oge, Kart>(K.Kaydir(kok), 107f, o => o.id, KartKur, k => k.kok, KartYenile, 4, 218f);
            }

            Kart KartKur()
            {
                var k = new Kart { kok = U.Gecirgen(null, "kh-hucre") };
                k.kart = K.Kart(k.kok, "kh-basarim");
                var b = K.Sira(k.kart);
                k.yuva = U.Gecirgen(b, "kh-yuva");
                k.simge = K.Simge(k.yuva, "kupa", 27f);
                var g = K.Kolon(b, "k-esnek", "kh-basarim-yazi");
                k.ad = K.Yazi(g, "", "k-tek");
                k.alt = K.Yazi(g, "", "k-soluk", "k-tek");
                k.altSira = U.Gecirgen(k.kart, "kh-basarim-alt");
                k.tik = K.Simge(k.altSira, "tik", 18f);
                k.cubuk = K.Cubuk(k.altSira, "ince", "k-esnek");
                k.metin = K.Yazi(k.altSira, "", "k-tek");
                ui.Ipucu(k.kart, () => k.o == null ? null : k.o.ad + "\n" + k.o.aciklama + (string.IsNullOrEmpty(k.o.ek) ? "" : "\n" + k.o.ek));
                return k;
            }

            static void KartYenile(Kart k, Oge o)
            {
                k.o = o;
                U.Sinif(k.kart, "secili", o.acik);
                U.Sinif(k.yuva, "acik", o.acik);
                K.SimgeAyarla(k.simge, o.simge);
                U.Metin(k.ad, o.ad);
                U.Metin(k.alt, o.kisa);
                U.Goster(k.tik, o.acik);
                U.Goster(k.cubuk.kok, !o.acik && o.olculur);
                if (o.olculur) k.cubuk.Ayarla(o.oran, K.Sari);
                U.Metin(k.metin, o.acik ? (o.tarih.Length > 0 ? o.tarih : Dil.L("açıldı")) : string.IsNullOrEmpty(o.metin) ? Dil.L("henüz değil") : o.metin);
                K.Ton(k.metin, o.acik ? "k-soluk" : null);
                U.Sinif(k.kart, "uzun", !o.acik && o.olculur && k.metin.text.Length > 13);   // uzun sayı çubuğun altına iner
            }

            /// <summary>Süzgeçteki kısa kategori adı (tam adı ipucunda).</summary>
            string KategoriAdi(int i)
            {
                switch (kategoriler[i])
                {
                    case "Para ve büyüme": return Dil.L("Para");
                    case "Yeni iş kolları": return Dil.L("Yenilik");
                    case "Şirket ve şehirler": return Dil.L("Şirket");
                    default: return Dil.L(kategoriler[i]);
                }
            }

            /// <summary>Karta sığan koşul; tam açıklama ipucunda.</summary>
            static string Kisa(BasarimTanimi t)
            {
                switch (t.id)
                {
                    case "TESLIMAT_100000": return Dil.F("{0} teslimat", "100 000");
                    case "YASA_KARMA": return Dil.L("karma modeli seç");
                    case "CALISAN_50": return Dil.L("50 çalışan kurye");
                    case "SADAKAT_ORTAK": return Dil.F("{0} Ortak dükkan", 1);
                    case "ORTAK_5": return Dil.F("{0} Ortak dükkan", 5);
                    case "DEGER_1M": return Dil.L("1 milyon € değer");
                    case "BORC_BITTI": return Dil.L("aile kredisini öde");
                    case "YATIRIM_TOHUM": return Dil.F("{0} yatırım turu", 1);
                    case "YATIRIM_C": return Dil.F("{0} yatırım turu", 4);
                    case "PAY_50": return Dil.F("pazar payı %{0:0}", 50);
                    case "PAY_70": return Dil.F("pazar payı %{0:0}", 70);
                    case "KUSURSUZ_GUN": return Dil.L("200 teslimat, 0 kayıp");
                    case "HIZLI_GUN": return Dil.L("ortalama 28 dk altı");
                    case "GEC_YOK": return Dil.L("100 teslimat, 0 geç");
                    case "ABONE_1000": return Dil.L("1 000 üye");
                    case "KARGO_1000": return Dil.L("1 000 kargo paketi");
                    case "ISLETME_500": return Dil.L("500 işletme paketi");
                    case "OTOMASYON_3": return Dil.L("otomasyon en üstte");
                    case "AGAC_TAM": return Dil.L("bütün küçük düğümler");
                    case "SEZON_1": return Dil.F("{0} sezon etkinliği", 1);
                    case "SEZON_5": return Dil.F("{0} sezon etkinliği", 5);
                    case "MUTFAK_4": return Dil.L("4 mutfak markası");
                    case "MUTFAK_1000": return Dil.L("1 000 mutfak siparişi");
                    case "ARGE_5": return Dil.F("{0} Ar-Ge projesi", 5);
                    case "ARGE_HEPSI": return Dil.F("{0} Ar-Ge projesi", ArGe.Projeler.Count);
                    case "DRONE": return Dil.L("drone pilotu");
                    case "YIL_1": return Dil.L("365 gün ayakta");
                    case "SATIS_1": return Dil.F("{0} şirket sat", 1);
                    case "SATIS_3": return Dil.F("{0} şirket sat", 3);
                    case "BUDAPESTE": return Dil.L("Kingsport'a taşın");
                    case "SERI_100": return Dil.F("{0} zamanında seri", 100);
                    case "SERI_500": return Dil.F("{0} zamanında seri", 500);
                    case "REKOR_10": return Dil.L("10 rekor gün");
                    case "USTA_10": return Dil.L("10 usta kurye");
                    case "EFSANE_1": return Dil.F("{0} efsane kurye", 1);
                    case "EFSANE_HEPSI": return Dil.F("{0} efsane kurye", KuryeKariyer.EfsaneSayisi);
                    case "MUDUR_1": return Dil.F("{0} bölge müdürü", 1);
                    case "MUDUR_5": return Dil.F("{0} bölge müdürü", 5);
                    default: return (t.aciklama ?? "").TrimEnd('.', '。');
                }
            }

            static string KategoriSimgesi(int i)
            {
                switch (i)
                {
                    case 0: return "canta";
                    case 1: return "ekip";
                    case 2: return "isletme";
                    case 3: return "para";
                    case 4: return "itibar";
                    case 5: return "deney";
                    default: return "sirket";
                }
            }

            void Ekle(BasarimTanimi t)
            {
                float v = 0f;
                string m = "";
                bool acik = Basarimlar.AcikMi(t.id);
                if (!acik)
                {
                    try { if (t.ilerleme != null) v = Mathf.Clamp01(t.ilerleme()); if (t.ilerlemeMetni != null) m = t.ilerlemeMetni(); }
                    catch (System.Exception) { v = 0f; m = ""; }   // sistem henüz kurulmadı: eski pencere de sessizce 0 gösteriyordu
                }
                ogeler.Add(new Oge
                {
                    id = t.id, ad = t.ad, aciklama = t.aciklama, kisa = Kisa(t), simge = KategoriSimgesi(kategoriler.IndexOf(t.kategori)), acik = acik, olculur = t.ilerleme != null,
                    oran = v, metin = m, tarih = acik ? TarihCevir(Basarimlar.Tarih(t.id)) : ""
                });
            }

            public override void Yenile()
            {
                if (Time.unscaledTime - son < 1f) return;
                son = Time.unscaledTime;
                U.Metin(sayi, Basarimlar.AcikSayisi + " / " + Basarimlar.Tanimlar.Count);
                suzgec.Yenile();
                ogeler.Clear();
                if (kategori == kategoriler.Count + 1)
                {
                    var ms = Milestones.I;
                    if (ms != null)
                        foreach (var m in ms.Defs)
                        {
                            bool v = ms.IsReached(m.id);
                            string odul = m.RewardText, odulYazi = odul.Length > 0 ? (v ? Dil.F("ödül alındı: {0}", odul) : Dil.F("ödül: {0}", odul)) : null;
                            ogeler.Add(new Oge
                            {
                                id = "tas_" + m.id, ad = m.title, aciklama = m.text ?? "", kisa = odulYazi ?? "", simge = "bayrak", acik = v, metin = m.progress != null && !v ? m.progress() : "",
                                tarih = v ? TarihCevir(ms.ReachedDate(m.id)) : "", ek = odulYazi
                            });
                        }
                }
                else
                {
                    foreach (var t in Basarimlar.Tanimlar) if (kategori == 0 || t.kategori == kategoriler[kategori - 1]) Ekle(t);
                    if (kategori == 0) ogeler.Sort((a, b) => a.acik != b.acik ? a.acik.CompareTo(b.acik) : a.oran != b.oran ? b.oran.CompareTo(a.oran) : string.CompareOrdinal(a.id, b.id));
                }
                liste.Esitle(ogeler);
            }
        }

        // ================================================================== Koleksiyon: efsaneler ve rütbeler

        class KoleksiyonKrem : KremSekme
        {
            Label efsaneSayi, enIyi, usta, ustaEtki, ustaKim, ustaKalan;
            K.SayiSimgeP seri;
            K.CubukP ustaCubuk;
            VisualElement ustaSerit;
            ScrollView kaydir;
            readonly Efsane[] efsaneler = new Efsane[KuryeKariyer.EfsaneSayisi];
            Rutbe[] rutbeler;
            readonly List<Courier> sirali = new List<Courier>();

            class Efsane { public VisualElement kok, soru; public K.PortreP yuz; public Label ad, alt; }
            class Rutbe { public VisualElement kok; public Label sayi; }

            public override ScrollView AnaKaydir => kaydir;

            protected override void Kur()
            {
                kaydir = K.Kaydir(kok);
                var ic = kaydir.contentContainer;
                var b = K.Sira(ic);
                K.Yazi(b, Dil.L("Efsane kuryeler"), "k-orta");
                efsaneSayi = K.Yazi(b, "", "k-orta", "k-iyi", "k-esnek", "k-ara");
                K.Yazi(b, Dil.L("Başvurular arasında çok nadir çıkar"), "k-soluk", "k-tek");
                K.Soru(b, () => Dil.L("Seviye hızı artırır (seviye başı +%4); rütbeler küçük ayrıcalıklar ekler. Efsaneler başvuruların yaklaşık %1'i (şirketin 5. gününden sonra), ") +
                                Dil.L("kayıt sürecinde neredeyse hiç vazgeçmez. İşe aldığın efsaneler bu bilgisayardaki koleksiyona yazılır."));
                var s = K.Sira(ic, "kh-efsaneler");
                for (int i = 0; i < efsaneler.Length; i++)
                {
                    int n = i;
                    var e = efsaneler[i] = new Efsane { kok = K.Kart(s, "kh-efsane") };
                    if (i == efsaneler.Length - 1) e.kok.AddToClassList("son");
                    e.yuz = K.Portre(e.kok, 73f);
                    e.soru = K.Yazi(e.kok, "?", "k-buyuk", "k-soluk", "kh-soru");
                    e.ad = K.Yazi(e.kok, KuryeKariyer.EfsaneLakaplari[i], "k-orta", "k-tek", "kh-efsane-ad");
                    e.alt = K.Yazi(e.kok, "", "k-sar", "k-ort");
                    ui.Ipucu(e.kok, () => KuryeKariyer.EfsaneLakaplari[n] + "\n" + (KuryeKariyer.Koleksiyonda(n) ? KuryeKariyer.EfsaneAciklamalari[n] : Dil.L("Henüz tanışmadın. Başvurular arasında bir gün çıkabilir.")));
                }
                K.Cizgi(ic);

                var r = K.Sira(ic);
                K.Yazi(r, Dil.L("Rütbeler"), "k-orta", "k-esnek");
                seri = K.SayiSimge(r, "enerji", 22f);
                ui.Ipucu(seri.kok, () => ui.gSeri.ipucu());
                var iy = K.Sira(r, "kh-eniyi");
                K.Simge(iy, "itibar", 22f);
                enIyi = K.Yazi(iy, "", "k-ara");
                ui.Ipucu(iy, EnIyilerIpucu);
                var rs = K.Sira(ic, "kh-rutbeler");
                rutbeler = new Rutbe[KuryeKariyer.Rutbeler.Length];
                for (int i = 0; i < rutbeler.Length; i++)
                {
                    int n = i;
                    var x = rutbeler[i] = new Rutbe { kok = K.Kart(rs, "kh-rutbe") };
                    if (i == rutbeler.Length - 1) x.kok.AddToClassList("son");
                    K.Yazi(x.kok, KuryeKariyer.Rutbeler[i], "k-tek", "kh-rutbe-ad");
                    K.Yazi(x.kok, Dil.F("Sv {0}+", RutbeSeviyesi(i)), "k-soluk");
                    x.sayi = K.Yazi(x.kok, "", "k-buyuk", "kh-rutbe-sayi");
                    ui.Ipucu(x.kok, () => KuryeKariyer.Rutbeler[n] + "\n" + (KuryeKariyer.RutbeAyricaliklari[n] == "—" ? Dil.L("seviye hız bonusu") : KuryeKariyer.RutbeAyricaliklari[n]));
                }

                ustaSerit = K.Kart(ic, "k-serit", "kh-usta");
                K.Simge(ustaSerit, "tik", 24f, "k-serit-simge");
                usta = K.Yazi(ustaSerit, "", "k-sabit");
                ustaEtki = K.Yazi(ustaSerit, "", "k-iyi", "k-tek", "k-esnek", "k-ara");
                ustaKim = K.Yazi(ustaSerit, "", "k-sabit", "k-ara");
                ustaCubuk = K.Cubuk(ustaSerit, "kh-usta-cubuk");
                ustaKalan = K.Yazi(ustaSerit, "", "k-soluk", "k-sabit");
                ui.Ipucu(ustaEtki, () => ustaEtki.text);
            }

            static int RutbeSeviyesi(int r)
            {
                for (int lv = 1; lv < 40; lv++) if (KuryeKariyer.Rutbe(lv) == r) return lv;
                return 0;
            }

            string EnIyilerIpucu()
            {
                var sb = new System.Text.StringBuilder(Dil.L("Ekipteki en tecrübeliler"));
                for (int i = 0; i < sirali.Count && i < 8; i++)
                    sb.Append('\n').Append(Dil.F("{0} · {1} (seviye {2}) · {3} teslimat", sirali[i].courierName, KuryeKariyer.RutbeAdi(sirali[i].level), sirali[i].level, sirali[i].deliveries));
                return sb.ToString();
            }

            public override void Yenile()
            {
                var cm = CourierManager.I;
                if (cm == null) return;
                U.Metin(efsaneSayi, KuryeKariyer.KoleksiyonSayisi + " / " + KuryeKariyer.EfsaneSayisi);
                for (int i = 0; i < efsaneler.Length; i++)
                {
                    var e = efsaneler[i];
                    bool v = KuryeKariyer.Koleksiyonda(i);
                    Courier ekipte = null;
                    foreach (var c in cm.Couriers) if (c.efsane == i) { ekipte = c; break; }
                    U.Sinif(e.kok, "secili", ekipte != null);
                    U.Sinif(e.kok, "soluk", !v);
                    U.Goster(e.yuz.kok, v);
                    U.Goster(e.soru, !v);
                    if (v) e.yuz.Ayarla(ekipte != null ? ekipte.courierName : KuryeKariyer.EfsaneLakaplari[i], 2, CompanyProfile.Primary);
                    U.Metin(e.alt, v ? (ekipte != null ? Dil.L("ekipte") + " · " : "") + KremKisa(KuryeKariyer.EfsaneAciklamalari[i]) : Dil.L("henüz görülmedi"));
                    K.Ton(e.alt, v ? "k-iyi" : "k-soluk");
                }

                sirali.Clear();
                sirali.AddRange(cm.Couriers);
                sirali.Sort((a, b) => b.level != a.level ? b.level.CompareTo(a.level) : b.deliveries != a.deliveries ? b.deliveries.CompareTo(a.deliveries) : a.courierId.CompareTo(b.courierId));
                int enUst = sirali.Count > 0 ? KuryeKariyer.Rutbe(sirali[0].level) : -1;
                for (int i = 0; i < rutbeler.Length; i++)
                {
                    int n = 0;
                    foreach (var c in cm.Couriers) if (KuryeKariyer.Rutbe(c.level) == i) n++;
                    U.Metin(rutbeler[i].sayi, n > 0 ? n.ToString() : "–");
                    U.Sinif(rutbeler[i].kok, "soluk", n == 0);
                    U.Sinif(rutbeler[i].kok, "secili", i == enUst);
                }
                var k = Kutlama.I;
                U.Goster(seri.kok, k != null && k.seri > 0);
                if (k != null) seri.Ayarla(Dil.L("Seri ") + "×" + k.seri);
                U.Goster(enIyi.parent, sirali.Count > 0);
                bool serit = false;
                if (sirali.Count > 0)
                {
                    var c = sirali[0];
                    U.Metin(enIyi, Dil.F("En tecrübeli: {0}, seviye {1}", c.ShortName, c.level));
                    int sonraki = KuryeKariyer.SonrakiRutbeSeviyesi(c.level);
                    serit = sonraki > 0;
                    if (serit)
                    {
                        int r = KuryeKariyer.Rutbe(c.level) + 1, bas = RutbeSeviyesi(r - 1);
                        string ay = KuryeKariyer.RutbeAyricaliklari[r];
                        U.Metin(usta, Dil.F("{0} olunca:", KuryeKariyer.Rutbeler[r]));
                        U.Metin(ustaEtki, ay == "—" ? Dil.L("seviye hız bonusu") : ay);
                        U.Metin(ustaKim, c.ShortName);
                        ustaCubuk.Ayarla((c.level - bas + c.xp / Mathf.Max(1f, c.level * 10f)) / Mathf.Max(1, sonraki - bas), K.Yesil);
                        U.Metin(ustaKalan, Dil.F("{0} seviye kaldı", sonraki - c.level));
                    }
                }
                U.Goster(ustaSerit, serit);
            }
        }
    }
}
