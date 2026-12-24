using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kuryeler penceresi (UI Toolkit). Üstte ekibin özeti, araç filtresi ve sıralama; her kurye sade bir kart:
    /// profil resmi (tecrübe rozeti) · isim ve araç · tek durum etiketi · moral ve yorgunluk çubukları · bugünkü iş.
    /// Sorunlar (yorgunluk, nakit, çanta, eksikler, bırakma riski) tek bir uyarı simgesinde toplanır; üstüne gelince listesi.
    /// Karta tıklayınca ayrıntı açılır (sade): dört sayı kutusu (puan, hesap, kapasite, toplam), 2×2 beceri yıldızları,
    /// üç kısa bilgi satırı (meslek, sigorta, ekipman), eğitim çipleri ve işlemler (büyüt, telefon, ekipman, çanta, askı, kapat).
    /// Ayrıntılar (kazanç formülü, ders programı, seçicilik…) kutuların ipucunda.
    /// Araç filtresinin altında saat filtresi (Sabah / Öğlen / Akşam / Gece, birden fazla seçilebilir): seçilen bölümlerin
    /// hepsinde çalışan kuryeler kalır, araç filtresiyle birlikte çalışır. Ayrıntıda "Saatler" satırı (WorkHoursView.cs).
    /// </summary>
    public partial class GameUI
    {
        class UiKuryeler : UiSekme
        {
            VisualElement ozet, kartKap;
            Label bosNot;
            U.Secenekler filtre, siralama;
            U.Liste<Courier, Courier, Kart> kartlar;
            readonly HashSet<Courier> acik = new HashSet<Courier>();
            int arac = -1;           // -1 hepsi, yoksa (int)VehicleKind
            int sira;                // 0 durum, 1 moral, 2 yorgunluk, 3 bugün, 4 ad
            readonly bool[] saat = new bool[4];   // saat filtresi: Sabah, Öğlen, Akşam, Gece (hiçbiri = filtre yok)
            readonly List<Label> saatOgeler = new List<Label>();
            string ozetImza = "";
            VisualElement kremSag;   // krem görünüm (UiOyunKrem.cs): yaka kartı ızgarası, seçilinin ayrıntısı sağda

            static string[] _SiraAdlari_d; static int _SiraAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
            internal static string[] SiraAdlari => Dil.Kur(ref _SiraAdlari_d, ref _SiraAdlari_s, () => new string[] { Dil.L("Durum"), Dil.L("Moral"), Dil.L("Yorgunluk"), Dil.L("Bugün"), Dil.L("Ad") });

            class Kart
            {
                public Courier c;
                public VisualElement kok, ust, portre, sorun, aracSimge, ayrinti, yildizlar;
                public Label ad, durum, yildiz, bugun, moralDeger, yorgDeger, aracAd;
                public U.Cubuk moral, yorgunluk;
                public Label eksikler;
                public Button cantaDugme, cikarDugme, askiDugme, selfieDugme;
                public Label puan, puanAlt, hesap, hesapAlt, kapasite, kapasiteAlt, toplam, toplamAlt;
                public string puanIpucu = "", hesapIpucu = "", kapasiteIpucu = "", toplamIpucu = "", meslekIpucu = "";
                public VisualElement hedefSatir;
                public Label meslek, sigorta, ekipman, hedef, saatler, menzil;
                public int portreRuh = -1;
                public VisualElement bant, detYuz;
                public Label detAd, detAlt;
                public VisualElement ozellikSatir;
                public readonly List<(Button b, Label durum, KuryeEgitim.Tur t)> egitimler = new List<(Button, Label, KuryeEgitim.Tur)>();
            }

            protected override void Kur()
            {
                var ust = Ust();   // özet, filtre ve sıralama kaymaz
                ozet = U.El(ust, "cipler");
                ui.Ipucu(ozet, Dil.L("Kuryeler serbest çalışır, istedikleri saatte çevrimiçi olurlar. Saatte iyi kazanınca mutlu olurlar; uzun günler yorgunluk biriktirir. ") +
                               Dil.L("Asıl mesleklerine, yorgunluklarına ve günlük hayatlarına göre çevrimiçi/çevrimdışı olurlar; onları zorlayamazsın. ") +
                               Dil.L("Kendi araçlarını ve sigortalarını kendi kazançlarından öderler."));

                var filtreler = U.El(ust, "satir");
                filtreler.style.marginTop = 6;
                filtreler.style.marginBottom = 6;
                filtre = U.SecenekEkle(filtreler, new[] { Dil.L("Hepsi"), Dil.L("Bisiklet"), Dil.L("Scooter"), Dil.L("Motor"), Dil.L("Araba") }, () => arac + 1, v => arac = v - 1);
                filtre.kok.style.flexGrow = 1;

                // Saat filtresi: birden fazla seçilebilir
                var ss = U.El(ust, "satir");
                ss.style.marginBottom = 6;
                U.Yazi(ss, Dil.L("Saat:"), "kucuk", "soluk").style.marginRight = 8;
                var saatKok = U.El(ss, "secenekler");
                saatKok.style.flexGrow = 1;
                for (int i = 0; i < 4; i++)
                {
                    int b = i;
                    var l = U.Kalin(saatKok, WorkPartNames[i], "secenek");
                    l.pickingMode = PickingMode.Position;
                    U.Tikla(l, () => { saat[b] = !saat[b]; SaatYenile(CourierManager.I); });
                    ui.Ipucu(l, Dil.F("{0} {1}: bu saatlerde çalışan kuryeler. Birden fazla seçersen hepsinde çalışanlar kalır; tekrar tıklayınca kalkar.", WorkPartNames[i], WorkPartRange(i)));
                    saatOgeler.Add(l);
                }

                var sr = U.El(ust, "satir");
                sr.style.marginBottom = 8;
                U.Yazi(sr, Dil.L("Sırala:"), "kucuk", "soluk").style.marginRight = 8;
                siralama = U.SecenekEkle(sr, SiraAdlari, () => sira, v => sira = v);
                siralama.kok.style.flexGrow = 1;

                bosNot = U.Yazi(kok, "", "kucuk", "soluk");
                if (U.Krem)
                {
                    kok.AddToClassList("krem-iki");
                    var sol = U.El(kok, "krem-sol");
                    sol.Add(bosNot);
                    kartKap = U.El(sol, "krem-izgara");
                    kremSag = U.El(kok, "krem-sag");
                    ui.pencereKaydir.verticalScroller.valueChanged += v =>
                    {
                        // Ayrıntı pencereye sığıyorsa liste kayarken yerinde kalır; uzunsa listeyle kayar
                        if (kremSag.panel == null) return;
                        float bos = Mathf.Max(0f, kok.layout.height - kremSag.layout.height);
                        kremSag.style.translate = new Translate(0f, Mathf.Min(v, bos));
                    };
                }
                else kartKap = U.El(kok, "kolon");
                kartlar = new U.Liste<Courier, Courier, Kart>(kartKap, c => c, KartKur, k => k.kok, KartYenile);
            }

            Kart KartKur(Courier c)
            {
                var k = new Kart { c = c };
                k.kok = U.El(null, "kart");
                k.ust = U.Tikla(U.El(k.kok, "satir"), () =>
                {
                    if (kremSag != null) { acik.Clear(); acik.Add(k.c); Yenile(); return; }
                    if (!acik.Remove(k.c)) acik.Add(k.c);
                    KartYenile(k, k.c);
                });
                k.ust.style.alignItems = Align.FlexStart;
                if (kremSag != null)
                {
                    k.ust.style.flexDirection = FlexDirection.Column;
                    k.ust.style.alignItems = Align.Stretch;
                    k.bant = U.Gecirgen(k.kok, "krem-bant");   // şirket renginde yaka kartı bandı
                    U.Gecirgen(k.bant, "krem-delik");
                }

                k.portre = U.Gecirgen(k.ust, "portre");
                k.yildiz = U.Kalin(k.portre, "", "yildiz");
                ui.Ipucu(k.yildiz, () => Dil.F("Tecrübe {0}: teslimat yaptıkça artar; her seviye biraz daha hızlı.", k.c.level));

                var ana = U.Gecirgen(k.ust, "kurye-ana");
                var ilk = U.Gecirgen(ana, "satir");
                k.ad = U.Kalin(ilk, "", "buyuk", "tek-satir");
                k.ad.style.flexShrink = 1;
                k.sorun = U.Simge(ilk, Icons.Kind.Warning, U.Uyari, 15f);
                k.sorun.style.marginLeft = 6;
                ui.Ipucu(k.sorun, () => string.Join("\n", Sorunlar(k.c)));
                U.Gecirgen(ilk, "bosluk");
                k.aracSimge = U.Simge(ilk, Icons.Kind.Bike, U.Soluk, 14f);
                k.aracAd = U.Yazi(ilk, "", "minik", "soluk");
                k.aracAd.style.marginLeft = 4;

                var ikinci = U.Gecirgen(ana, "satir");
                ikinci.style.marginTop = 3;
                k.durum = U.Kalin(ikinci, "", "cip");
                k.bugun = U.Yazi(ikinci, "", "minik", "soluk", "tek-satir");
                k.bugun.style.marginLeft = 4;

                if (kremSag != null) { U.Goster(k.aracAd, false); U.Goster(k.bugun, false); k.aracSimge.style.width = 38; k.aracSimge.style.height = 38; k.aracSimge.style.marginTop = -6; k.aracSimge.style.marginBottom = -8; }

                // Kalıcı özellikler (gece kuşu, güler yüzlü...): üstüne gelince ne yaptığı
                k.ozellikSatir = U.Gecirgen(ana, "cipler");
                foreach (int t in c.ozellikler)
                {
                    int tt = t;
                    var cip = U.Cip(k.ozellikSatir, KuryeOzellik.Ad(t), KuryeOzellik.OlumluMu(t) ? U.Iyi : U.Uyari);
                    ui.Ipucu(cip, () => $"{KuryeOzellik.Ad(tt)}: {KuryeOzellik.Aciklama(tt)}");
                }

                var m = U.Gecirgen(ana, "olcu");
                U.Yazi(m, Dil.L("Moral"), "olcu-ad");
                k.moral = U.CubukEkle(m, 0f, U.Iyi);
                k.moralDeger = U.Yazi(m, "", "olcu-deger");
                var y = U.Gecirgen(ana, "olcu");
                U.Yazi(y, Dil.L("Yorgunluk"), "olcu-ad");
                k.yorgunluk = U.CubukEkle(y, 0f, FatigueColor);
                k.yorgDeger = U.Yazi(y, "", "olcu-deger");

                // Ayrıntı (sade): sayı kutuları, beceriler, kısa bilgi, eğitim çipleri, işlemler
                k.ayrinti = U.El(kremSag ?? k.kok, "kolon");
                k.ayrinti.style.marginTop = kremSag != null ? 0 : 8;
                if (kremSag != null)
                {
                    k.ayrinti.userData = c;
                    var kisi = U.Gecirgen(k.ayrinti, "krem-det-kisi");
                    k.detYuz = U.Gecirgen(kisi, "krem-yuz");
                    var ky = U.Gecirgen(kisi, "kolon", "esnek");
                    k.detAd = U.Kalin(ky, "", "krem-det-ad");
                    k.detAlt = U.Yazi(ky, "", "kucuk", "soluk");
                    k.detAlt.style.whiteSpace = WhiteSpace.Normal;
                    k.ayrinti.Add(k.ozellikSatir);
                }
                k.eksikler = U.Yazi(k.ayrinti, "", "kucuk", "uyari-renk");
                k.eksikler.style.marginBottom = 4;
                var kutular = U.Gecirgen(k.ayrinti, "yz-kutular");
                (k.puan, k.puanAlt) = MetrikKutu(kutular, Dil.L("PUAN"), () => k.puanIpucu);
                (k.hesap, k.hesapAlt) = MetrikKutu(kutular, Dil.L("HESABI"), () => k.hesapIpucu);
                (k.kapasite, k.kapasiteAlt) = MetrikKutu(kutular, Dil.L("KAPASİTE"), () => k.kapasiteIpucu);
                (k.toplam, k.toplamAlt) = MetrikKutu(kutular, Dil.L("TOPLAM"), () => k.toplamIpucu);

                k.yildizlar = U.Gecirgen(k.ayrinti, "beceri-izgara");
                BeceriSatiri(k.yildizlar, k, Dil.L("Hız"), c2 => SpeedStars(c2.speedSkill), Dil.L("teslimatları daha çabuk bitirir."));
                BeceriSatiri(k.yildizlar, k, Dil.L("Dikkat"), c2 => CareStars(c2.care), Dil.L("siparişte eksik ve hasar az olur."));
                BeceriSatiri(k.yildizlar, k, Dil.L("Nezaket"), c2 => CareStars(c2.politeness), Dil.L("müşteriler daha yüksek puan verir."));
                BeceriSatiri(k.yildizlar, k, Dil.L("Dayanıklılık"), c2 => StaminaStars(c2.stamina), Dil.L("geç yorulur, kapıya ve kata daha çabuk çıkar."));

                k.meslek = BilgiSatiri(k.ayrinti, Dil.L("Meslek"), out var meslekSatir);
                ui.Ipucu(meslekSatir, () => k.meslekIpucu);
                k.sigorta = BilgiSatiri(k.ayrinti, Dil.L("Sigorta"), out _);
                k.ekipman = BilgiSatiri(k.ayrinti, Dil.L("Ekipman"), out _);
                k.saatler = BilgiSatiri(k.ayrinti, Dil.L("Saatler"), out _);
                k.menzil = BilgiSatiri(k.ayrinti, Dil.L("Menzil"), out _);
                k.hedef = BilgiSatiri(k.ayrinti, Dil.L("Hedefler"), out k.hedefSatir);

                // Eğitimler: şirket öder, beceri artar ya da yeni sipariş türü açılır. Alınanlar yeşil çip, alınmayanlar düğme.
                var egitim = U.El(k.ayrinti, "satir");
                egitim.style.flexWrap = Wrap.Wrap;
                egitim.style.marginTop = 6;
                U.Yazi(egitim, Dil.L("Eğitim"), "kucuk", "soluk").style.width = 72;
                foreach (KuryeEgitim.Tur t in System.Enum.GetValues(typeof(KuryeEgitim.Tur)))
                {
                    var tt = t;
                    var durum = U.Cip(egitim, "✓ " + KuryeEgitim.Adlar[(int)t], U.Iyi);
                    ui.Ipucu(durum, () => KuryeEgitim.Aciklamalar[(int)tt]);
                    var b = U.Dugme(egitim, "", () => KuryeEgitim.Ver(k.c, tt), "kucuk-dg", "ilk");
                    b.style.marginRight = 4;
                    b.style.marginBottom = 3;
                    ui.Ipucu(b, () => KuryeEgitim.Aciklamalar[(int)tt]);
                    k.egitimler.Add((b, durum, t));
                }

                var dugmeler = U.El(k.ayrinti, "satir");
                dugmeler.style.marginTop = 8;
                dugmeler.style.flexWrap = Wrap.Wrap;
                U.Dugme(dugmeler, Dil.L("Büyük kart"), () => ui.OpenBigCard(k.c), "kucuk-dg", "ilk");
                U.Dugme(dugmeler, Dil.L("Telefon"), () => ui.TelefonAc(k.c), "kucuk-dg");
                U.Dugme(dugmeler, Dil.L("Ekipman"), () => { ui.selectedCourier = k.c; ui.tab = Tab.Ekipman; ui.panelOpen = true; ui.scroll = Vector2.zero; }, "kucuk-dg");
                k.cantaDugme = U.Dugme(dugmeler, Dil.L("Yeni çanta"), () => CourierManager.I.ReplaceBag(k.c), "kucuk-dg");
                k.selfieDugme = U.Dugme(dugmeler, Dil.L("Selfie iste"), () => KacakCalisma.SelfieIste(k.c), "kucuk-dg");
                U.Gecirgen(dugmeler, "bosluk");
                k.askiDugme = U.Dugme(dugmeler, Dil.L("Askıya al"), () =>
                {
                    var cr = k.c;
                    var ks = KayitSistemi.I;
                    if (ks == null) return;
                    ui.AskConfirm(Dil.L("Hesabı askıya al"),
                        Dil.F("{0} hesabı {1} gün askıya alınsın mı? Bu sürede sipariş alamaz, morali düşer. ", cr.courierName, KayitSistemi.AskiGun) +
                        Dil.L("60 gün içinde 3. askıda hesap kendiliğinden kapanır."),
                        Dil.L("Evet, askıya al"), () => ks.AskiyaAl(cr, Dil.L("operasyon kararı"), true));
                }, "kucuk-dg");
                k.cikarDugme = U.Dugme(dugmeler, Dil.L("Hesabı kapat"), () =>
                {
                    var cr = k.c;
                    ui.AskConfirm(Dil.L("Kurye hesabını kapat"),
                        Dil.F("{0} ({1}, {2} teslimat) kurye hesabı kapatılsın mı? ", cr.courierName, cr.V.name, cr.deliveries) +
                        Dil.F("Hesabında bekleyen {0} ve varsa depozitosu ödenir. Bu geri alınamaz.", Ft(cr.balance)),
                        Dil.L("Evet, hesabı kapat"), () => CourierManager.I.Fire(cr));
                }, "kucuk-dg", "tehlike");
                return k;
            }

            (Label deger, Label alt) MetrikKutu(VisualElement ust, string baslik, System.Func<string> ipucu)
            {
                var e = U.Gecirgen(ust, "yz-kutu");
                U.Yazi(e, baslik, "yz-kutu-baslik");
                var d = U.Kalin(e, "", "yz-kutu-deger");
                var a = U.Yazi(e, "", "yz-kutu-alt");
                ui.Ipucu(e, ipucu);
                return (d, a);
            }

            static Label BilgiSatiri(VisualElement ust, string ad, out VisualElement satir)
            {
                satir = U.Gecirgen(ust, "kurye-bilgi");
                U.Yazi(satir, ad, "kurye-bilgi-ad");
                return U.Yazi(satir, "", "kurye-bilgi-deger");
            }

            void BeceriSatiri(VisualElement ust, Kart k, string ad, System.Func<Courier, int> yildiz, string aciklama)
            {
                var s = U.Gecirgen(ust, "beceri");
                var l = U.Yazi(s, ad, "beceri-ad");
                var y = U.Gecirgen(s, "satir");
                for (int i = 0; i < 5; i++)
                {
                    var st = U.Simge(y, Icons.Kind.Star, StarOff, 13f);
                    st.style.marginRight = 2;
                }
                s.userData = (System.Func<Courier, int>)yildiz;
                ui.Ipucu(s, () => $"{ad} {yildiz(k.c)}/5: {aciklama}");
            }

            bool SaatSecili => saat[0] || saat[1] || saat[2] || saat[3];

            /// <summary>Kurye seçilen bölümlerin hepsinde çalışıyor mu (seçim yoksa hep evet).</summary>
            bool SaatUygun(Courier c)
            {
                if (!SaatSecili || GameClock.I == null) return true;
                var parts = ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).parts;
                for (int i = 0; i < 4; i++) if (saat[i] && !parts[i]) return false;
                return true;
            }

            /// <summary>Saat düğmeleri: seçili olan vurgulu, yanında o saatte çalışan (araç filtresine uyan) kurye sayısı.</summary>
            void SaatYenile(CourierManager cm)
            {
                if (cm == null || GameClock.I == null) return;
                for (int i = 0; i < saatOgeler.Count; i++)
                {
                    int n = 0;
                    foreach (var c in cm.Couriers)
                        if (PassesFilter(arac, c.vehicle) && ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).parts[i]) n++;
                    var l = saatOgeler[i];
                    bool sec = saat[i];
                    U.Metin(l, $"{(sec ? "✓ " : "")}{WorkPartNames[i]} {n}");
                    l.EnableInClassList("secili", sec);
                    U.Zemin(l, sec ? U.SeciliZemin : new Color(0, 0, 0, 0));
                    U.Renk(l, sec ? U.SeciliYazi : U.Soluk);
                }
            }

            internal static List<string> Sorunlar(Courier c)
            {
                var l = new List<string>();
                if (c.cashBlocked) l.Add(Dil.L("Hesabı kilitli: nakit borcunu kapatması gerekiyor"));
                if (c.morale < Denge.BirakmaMoralSiniri) l.Add(Dil.L("Bırakmayı düşünüyor (moral düşük)"));
                if (c.burnout >= 0.5f) l.Add(c.burnout >= Denge.ZorunluIzinSiniri ? Dil.L("Tükenmiş: izin günü yapacak") : Dil.L("Yorgunluk birikti"));
                else if (c.fatigue >= 0.6f) l.Add(Dil.L("Yorgun"));
                if (c.cashHeld >= Courier.CashLimit * 0.7f && !c.cashBlocked && Sade.NakitBorcu) l.Add(Dil.L("Nakit borcu yüksek"));
                if (Sade.Hijyen && c.hygiene < Courier.HygieneLimit) l.Add(Dil.L("Çanta kirli"));
                if (c.BagWorn) l.Add(Dil.L("Çanta yıpranmış: yenisi gerekiyor"));
                if (KacakCalisma.Supheli(c)) l.Add(Dil.F("Şüpheli: {0}", c.kacakIpucu));
                string soguk = SicakYemek.KuryeSatiri(c);
                if (soguk != null) l.Add(soguk);
                foreach (var p in c.ActivePenalties()) l.Add(p);
                if (c.RejectChance > 0f) l.Add(Dil.F("Teklif reddedebilir (%{0:0})", c.RejectChance * 100f));
                return l;
            }

            void KartYenile(Kart k, Courier c)
            {
                k.c = c;
                var tex = Portraits.Doku(c.courierName, Portraits.MoodOf(c.morale), CompanyProfile.Primary);
                int ruh = Portraits.MoodOf(c.morale);
                if (tex != null && (k.portreRuh != ruh || k.portre.style.backgroundImage.value.texture != tex))
                {
                    k.portre.style.backgroundImage = new StyleBackground(tex);
                    k.portreRuh = ruh;
                }
                U.Metin(k.yildiz, "★" + c.level);
                U.Metin(k.ad, c.courierName);
                var sorunlar = Sorunlar(c);
                U.Goster(k.sorun, sorunlar.Count > 0);
                U.SimgeAyarla(k.sorun, Icons.Kind.Warning, c.cashBlocked || c.morale < Denge.BirakmaMoralSiniri ? U.Kotu : U.Uyari);
                U.SimgeAyarla(k.aracSimge, Icons.Of(c.vehicle), U.Soluk);
                U.Metin(k.aracAd, c.V.name);
                U.Metin(k.durum, ShortState(c));
                U.CipRengi(k.durum, CourierStateColor(c));
                U.Metin(k.bugun, Dil.F("Bugün {0} teslimat · {1}", c.deliveriesToday, Ft(c.earnedToday)));
                k.moral.Ayarla(c.morale, Icons.MoodColor(c.morale));
                U.Metin(k.moralDeger, $"%{c.morale * 100f:0}");
                k.yorgunluk.Ayarla(c.fatigue, FatigueColor);
                U.Metin(k.yorgDeger, $"%{c.fatigue * 100f:0}");

                bool ac = acik.Contains(c);
                U.Goster(k.ayrinti, ac);
                if (kremSag != null)
                {
                    U.Zemin(k.bant, CompanyProfile.Primary);
                    U.Sinif(k.kok, "secili", ac);
                }
                if (!ac) return;
                if (kremSag != null)
                {
                    if (tex != null && k.detYuz.style.backgroundImage.value.texture != tex) k.detYuz.style.backgroundImage = new StyleBackground(tex);
                    U.Metin(k.detAd, c.courierName);
                    U.Metin(k.detAlt, c.V.name + "\n" + Dil.F("Bugün {0} teslimat · {1}", c.deliveriesToday, Ft(c.earnedToday)));
                }
                var pens = c.ActivePenalties();
                U.Goster(k.eksikler, pens.Count > 0);
                if (pens.Count > 0) U.Metin(k.eksikler, string.Join("\n", pens));
                foreach (var satir in k.yildizlar.Children())
                {
                    if (!(satir.userData is System.Func<Courier, int> f)) continue;
                    int n = f(c);
                    var yildizKap = satir[1];
                    for (int i = 0; i < yildizKap.childCount; i++) U.SimgeAyarla(yildizKap[i], Icons.Kind.Star, i < n ? StarOn : StarOff);
                }
                // Sayı kutuları
                var ks = KayitSistemi.I;
                bool askida = ks != null && ks.Askida(c);
                U.Metin(k.puan, c.puanAdet >= 5 ? $"{c.puanOrt:0.0}★" : "—");
                U.Renk(k.puan, c.puanAdet < 5 ? U.YaziRengi : c.puanOrt >= 4.5f ? U.Iyi : c.puanOrt >= 3.8f ? U.YaziRengi : U.Uyari);
                string puanAlt = askida ? Dil.F("askıda · {0} gün", c.askiBitis - GameClock.I.Day)
                               : c.aktifGun > 0 && !c.ilkHaftaTamam ? Dil.L("ilk haftası")
                               : c.puanAdet >= 5 ? Dil.L("son ~30 teslimat") : Dil.L("az teslimat");
                U.Metin(k.puanAlt, puanAlt);
                U.Renk(k.puanAlt, askida ? U.Kotu : U.Soluk);
                k.puanIpucu = Dil.L("Müşterilerin bu kuryeye verdiği puanların ortalaması (son ~30 teslimat).") +
                              (c.askiSayisi > 0 && GameClock.I.Day - c.sonAskiGun <= 60 ? Dil.F(" Son 60 günde {0} kez askıya alındı.", c.askiSayisi) : "");

                U.Metin(k.hesap, Ft(c.balance));
                U.Metin(k.hesapAlt, c.pendingPayout > 0 ? Dil.F("yatacak {0}", Ft(c.pendingPayout)) : Dil.F("kesim {0}", EconomyManager.I.NextCutText));
                k.hesapIpucu = Dil.F("Hesabında biriken kazanç; kesim {0}. Bugüne kadar yatan {1}.", EconomyManager.I.NextCutText, Ft(c.receivedTotal)) +
                               Dil.F("\nKazanç: {0}/paket + {1}/km + bonus", Ft(c.V.basePay), Ft(c.V.payPerKm)) +
                               (c.tipsTotal > 0 ? Dil.F(" · bahşiş toplamı {0}", Ft(c.tipsTotal)) : "");

                string capNote = "";
                if (c.morale >= 0.8f) capNote += Dil.L(", moral yüksek +1");
                if (c.morale < 0.35f) capNote += Dil.L(", moral düşük −1");
                if (c.fatigue >= 0.6f) capNote += Dil.L(", yorgun −1");
                if (UpgradeManager.I.KargoBisikletiVar(c)) capNote += Dil.L(", kargo bisikleti +2");
                int fark = c.EffectiveCapacity - c.V.capacity;
                U.Metin(k.kapasite, Dil.F("{0} paket", c.EffectiveCapacity));
                U.Metin(k.kapasiteAlt, fark == 0 ? Dil.F("araç {0}", c.V.capacity) : Dil.F("araç {0} ({1}{2})", c.V.capacity, (fark > 0 ? "+" : "−"), Mathf.Abs(fark)));
                U.Renk(k.kapasiteAlt, fark > 0 ? U.Iyi : fark < 0 ? U.Uyari : U.Soluk);
                k.kapasiteIpucu = Dil.F("Aynı anda {0} paket (araç {1}{2}). Taşır: {3}.", c.EffectiveCapacity, c.V.capacity, capNote, GameData.CarryText(c.V)) +
                                  Dil.F("\nTeklif seçiciliği: {0}", c.PickinessText);

                U.Metin(k.toplam, $"{c.deliveries}");
                U.Metin(k.toplamAlt, "teslimat");
                k.toplamIpucu = Dil.F("Bugüne kadar {0} teslimat. Araçları: {1}.", c.deliveries, c.VehiclesText);

                // Kısa bilgi
                U.Metin(k.meslek, Dil.F("{0} · bugün {1}", c.OccupationName, c.OccupationStatus) + (c.dayOff ? Dil.L(" · izin günü") : "") +
                                    (CrisisManager.CalisanMi(c) ? Dil.L(" · çalışan statüsü") : CrisisManager.YasaKararVerildi ? Dil.L(" · serbest") : "") +
                                    (CrisisManager.TamZamanli(c) ? Dil.F(" · günde ~{0:0.#} sa (tam zamanlı)", c.ortSaat) : ""));
                k.meslekIpucu = c.occupation == Occupation.Ogrenci ? Dil.F("Ders programı: {0}", Courier.ScheduleText(c.scheduleSeed, GameClock.I)) : null;
                U.Metin(k.sigorta, c.insured ? Dil.F("var · {0} · {1}/hafta", (c.insuredViaCompany ? EconomyManager.I.Plan.name : Dil.L("dışarıdan")), Ft(c.CurrentPremium))
                                             : Dil.L("yok (kazada masrafını kendi öder, daha uzun süre çalışamaz)"));
                U.Renk(k.sigorta, c.insured ? U.YaziRengi : U.Uyari);
                U.Metin(k.ekipman, Dil.F("{0} · çanta {1}/{2}", EquipmentText(c), c.bagUses, Courier.BagWornUses) + (c.BagWorn ? Dil.L(" (yıprandı)") : ""));
                if (GameClock.I != null)
                    U.Metin(k.saatler, string.Join("  ·  ", ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).lines));
                U.Metin(k.menzil, c.V.maxKm <= 0f ? Dil.F("{0}: sınırsız (her uzaklığa gider)", c.V.name) : Dil.F("{0}: tek teslimatta en çok {1}", c.V.name, c.V.MenzilYazi));
                var camp = CampaignManager.I;
                var hedefler = new List<string>();
                if (camp.weeklyChallenge) hedefler.Add(c.weeklyRewardClaimed ? Dil.L("haftalık tamam") : Dil.F("haftalık {0}/{1}", c.weekDeliveries, camp.weeklyTarget));
                if (camp.monthlyChallenge) hedefler.Add(c.monthlyRewardClaimed ? Dil.L("aylık tamam") : Dil.F("aylık {0}/{1}", c.monthDeliveries, camp.monthlyTarget));
                U.Goster(k.hedefSatir, hedefler.Count > 0);
                U.Metin(k.hedef, string.Join(" · ", hedefler));
                k.cantaDugme.SetEnabled(c.BagWorn);
                U.Goster(k.selfieDugme, KacakCalisma.Supheli(c));
                k.selfieDugme.SetEnabled(KacakCalisma.SelfieIstenebilir(c));
                U.Metin(k.cantaDugme, Dil.F("Yeni çanta (−{0})", Ft(GameData.Equip(EquipmentKind.TermalCanta).price)));
                long serbest = EconomyManager.I.FreeCash;
                foreach (var (b, durum, t) in k.egitimler)
                {
                    bool alindi = KuryeEgitim.Var(c, t);
                    U.Goster(durum, alindi);
                    U.Goster(b, !alindi);
                    if (alindi) continue;
                    int bedel = KuryeEgitim.Bedel((int)t);
                    bool aracUygun = t != KuryeEgitim.Tur.Catering || c.vehicle == VehicleKind.Motosiklet || c.vehicle == VehicleKind.Araba;
                    string ad = KuryeEgitim.Adlar[(int)t];
                    U.Metin(b, aracUygun ? $"{ad} · {Ft(bedel)}" : Dil.F("{0} · motor/araba gerekir", ad));
                    b.SetEnabled(aracUygun && serbest >= bedel);
                }
                k.cikarDugme.SetEnabled(c.OrderCount == 0);
                U.Metin(k.cikarDugme, c.OrderCount == 0 ? Dil.L("Hesabı kapat") : Dil.L("Hesabı kapat (paketi var)"));
                k.askiDugme.SetEnabled(ks != null && c.OrderCount == 0 && !askida);
                U.Metin(k.askiDugme, askida ? Dil.L("Askıda") : Dil.F("Askıya al ({0} gün)", KayitSistemi.AskiGun));
            }

            internal static int Kiyasla(Courier a, Courier b, int sira)
            {
                int r;
                switch (sira)
                {
                    case 1: r = a.morale.CompareTo(b.morale); break;
                    case 2: r = b.fatigue.CompareTo(a.fatigue); break;
                    case 3: r = b.deliveriesToday.CompareTo(a.deliveriesToday); break;
                    case 4: r = 0; break;
                    default: r = StateRank(a).CompareTo(StateRank(b)); break;
                }
                if (r == 0) r = string.CompareOrdinal(a.courierName, b.courierName);
                if (r == 0) r = a.courierId.CompareTo(b.courierId);
                return r;
            }

            public override void Yenile()
            {
                var cm = CourierManager.I;
                if (cm == null) return;
                var up = UpgradeManager.I;

                // Ekibin özeti (değişince yeniden kurulur)
                float om = 0f; int yorgun = 0, birakacak = 0;
                foreach (var c in cm.Couriers)
                {
                    om += c.morale;
                    if (c.burnout >= 0.5f) yorgun++;
                    if (c.morale < Denge.BirakmaMoralSiniri) birakacak++;
                }
                if (cm.Couriers.Count > 0) om /= cm.Couriers.Count;
                string imza = $"{cm.Couriers.Count}/{up.CourierCap}|{cm.OnlineCount}|{om:0.00}|{yorgun}|{birakacak}|{up.CourierCapFull}";
                if (imza != ozetImza)
                {
                    ozetImza = imza;
                    ozet.Clear();
                    U.Cip(ozet, Dil.F("{0}/{1} hesap", cm.Couriers.Count, up.CourierCap), up.CourierCapFull ? U.Uyari : U.Notr);
                    U.Cip(ozet, Dil.F("{0} çevrimiçi", cm.OnlineCount), cm.OnlineCount > 0 ? U.Iyi : U.Notr);
                    if (cm.Couriers.Count > 0)
                        U.Cip(ozet, Dil.F("ort. moral %{0:0}", om * 100f), om >= 0.6f ? U.Iyi : om >= 0.4f ? U.Uyari : U.Kotu);
                    if (yorgun > 0) U.Cip(ozet, Dil.F("{0} kurye yorgun", yorgun), U.Uyari);
                    if (birakacak > 0) U.Cip(ozet, Dil.F("{0} kurye bırakabilir", birakacak), U.Kotu);
                }

                // Filtre adlarında sayılar
                string[] adlar = { Dil.L("Hepsi"), Dil.L("Bisiklet"), Dil.L("Scooter"), Dil.L("Motor"), Dil.L("Araba") };
                for (int i = 0; i < filtre.ogeler.Count; i++)
                {
                    int n = i == 0 ? cm.Couriers.Count : ui.CourierCountByVehicle((VehicleKind)(i - 1));
                    U.Metin(filtre.ogeler[i], $"{adlar[i]} {n}");
                }
                filtre.Yenile();
                siralama.Yenile();
                SaatYenile(cm);

                var liste = new List<Courier>();
                foreach (var c in cm.Couriers) if (PassesFilter(arac, c.vehicle) && SaatUygun(c)) liste.Add(c);
                int s = sira;
                liste.Sort((a, b) => Kiyasla(a, b, s));
                U.Goster(bosNot, liste.Count == 0);
                if (liste.Count == 0)
                    U.Metin(bosNot, cm.Couriers.Count == 0 ? Dil.L("Henüz kurye yok: Kayıtlar sekmesinden kayıt sürecine bak.")
                                                           : SaatSecili ? Dil.L("Bu araç ve saatlerde çalışan kurye yok.") : Dil.L("Bu araçla çalışan kurye yok."));
                if (kremSag != null)
                {
                    acik.RemoveWhere(c => !liste.Contains(c));
                    if (acik.Count == 0 && liste.Count > 0) acik.Add(liste[0]);
                    for (int i = kremSag.childCount - 1; i >= 0; i--)
                        if (kremSag[i].userData is Courier eski && !liste.Contains(eski)) kremSag.RemoveAt(i);
                    U.Goster(kremSag, liste.Count > 0);
                }
                kartlar.Esitle(liste);
                acik.RemoveWhere(c => !cm.Couriers.Contains(c));
            }
        }
    }
}
