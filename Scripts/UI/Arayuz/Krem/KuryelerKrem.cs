using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Ekip › Kuryeler (Ornek 2). Üstte araç süzgeci, saat ve sıralama; altta yaka kartları (4 sütun, yalnız görünenler
    /// kurulur); sağda seçili kuryenin bugünü, seviyesi, sıradaki eğitimi ve en önemli eksiği. Alt şeritte ekip özeti ve hesap sınırı.
    /// Bütün ayrıntılar "Kartını aç" ile büyük kartta (KuryeKartiKrem.cs). Hesaplar eski pencereyle (UiKuryeler.cs) aynı.
    /// Stil: Resources/UI/Arayuz/Krem/KuryelerKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiKuryeler) görünür.</summary>
        static UiSekme KuryelerKremKur() => new KuryelerKrem();

        /// <summary>••• menüsü: kuryenin nadir ve geri alınamaz işleri (Kuryeler ve kurye kartı ortak).</summary>
        List<K.MenuOge> KremKuryeMenusu(Courier c, bool karttan)
        {
            var l = new List<K.MenuOge>();
            var ks = KayitSistemi.I;
            bool bos = c.OrderCount == 0, askida = ks != null && ks.Askida(c);
            l.Add(new K.MenuOge(Dil.L("Ekipman"), () =>
            {
                if (karttan) CloseBigCard();
                selectedCourier = c; tab = Tab.Ekipman; panelOpen = true; scroll = Vector2.zero;
            }));
            l.Add(new K.MenuOge(Dil.F("Yeni çanta (−{0})", Ft(GameData.Equip(EquipmentKind.TermalCanta).price)), () => CourierManager.I.ReplaceBag(c), c.BagWorn,
                                false, Dil.F("Çanta kullanımı: {0} / {1}", c.bagUses, Courier.BagWornUses)));
            if (KacakCalisma.Supheli(c))
                l.Add(new K.MenuOge(Dil.L("Selfie iste"), () => KacakCalisma.SelfieIste(c), KacakCalisma.SelfieIstenebilir(c), false, c.kacakIpucu));
            l.Add(new K.MenuOge(askida ? Dil.L("Askıda") : Dil.F("Askıya al ({0} gün)", KayitSistemi.AskiGun), () => AskConfirm(Dil.L("Hesabı askıya al"),
                Dil.F("{0} hesabı {1} gün askıya alınsın mı? Bu sürede sipariş alamaz, morali düşer. ", c.courierName, KayitSistemi.AskiGun) +
                Dil.L("60 gün içinde 3. askıda hesap kendiliğinden kapanır."),
                Dil.L("Evet, askıya al"), () => ks.AskiyaAl(c, Dil.L("operasyon kararı"), true)), ks != null && bos && !askida, true));
            l.Add(new K.MenuOge(bos ? Dil.L("Hesabı kapat") : Dil.L("Hesabı kapat (paketi var)"), () => AskConfirm(Dil.L("Kurye hesabını kapat"),
                Dil.F("{0} ({1}, {2} teslimat) kurye hesabı kapatılsın mı? ", c.courierName, c.V.name, c.deliveries) +
                Dil.F("Hesabında bekleyen {0} ve varsa depozitosu ödenir. Bu geri alınamaz.", Ft(c.balance)),
                Dil.L("Evet, hesabı kapat"), () => CourierManager.I.Fire(c)), bos, true));
            return l;
        }

        /// <summary>Platform paketi (kurye hesabı) alım düğmesi: Kuryeler ve Başvurular ortak. Son pakette gizlenir.</summary>
        static void KremHesapDugmesi(K.AlP al)
        {
            var up = UpgradeManager.I;
            int bedel = up.NextCost(UpgradeKind.Platform);
            U.Goster(al.kok, bedel >= 0);
            if (bedel < 0) return;
            al.parlak = up.CourierCapFull;
            bool kilit = up.IsLocked(UpgradeKind.Platform);
            string ne = Dil.F("+{0} hesap", up.PlatformEkHesap);
            al.Ayarla(bedel, EconomyManager.I.FreeCash, kilit ? ne : null, ne);
        }

        void KremHesapAl()
        {
            var up = UpgradeManager.I;
            const UpgradeKind kind = UpgradeKind.Platform;
            int cost = up.NextCost(kind);
            if (cost < 0 || up.IsLocked(kind)) return;
            var d = UpgradeManager.Def(kind);
            int lv = up.Level(kind);
            ConfirmIfExpensive(cost, Dil.L("Geliştirme"),
                Dil.F("{0}. Kurulum {1}, sonra günlük {2} gider. Serbest kasan {3}. Kurulum bedeli geri gelmez.", d.name + ": " + d.LevelText(lv + 1), Ft(cost), Ft(d.DailyAt(lv + 1)), Ft(EconomyManager.I.FreeCash)),
                () => { up.Buy(kind); UiSekmeyiYenile(); });
        }

        static string KremHesapIpucu()
        {
            var up = UpgradeManager.I;
            if (up == null) return "";
            string kilit = up.LockReason(UpgradeKind.Platform);
            return up.PlatformName + (kilit.Length > 0 ? "\n" + kilit : "") + (up.CourierCapFull ? "\n" + up.CourierCapHint : "");
        }

        /// <summary>Durum noktasının rengi: yolda yeşil, boşta sarı, molada mavi, evde gri, sorunlu kırmızı.</summary>
        static Color KremDurumRengi(Courier c)
        {
            if (c.cashBlocked) return K.Kirmizi;
            switch (c.State)
            {
                case CourierState.Cevrimdisi: return new Color32(179, 168, 154, 255);
                case CourierState.Bosta: return K.Sari;
                case CourierState.Mola: return new Color32(143, 203, 232, 255);
                case CourierState.Izinli: case CourierState.AdresSorunu: return K.Kirmizi;
                default: return K.Yesil;
            }
        }

        /// <summary>Kuryenin işine yarayıp eksik olan ekipmanı (en yararlısı); yoksa null.</summary>
        static EquipmentKind? KremEksik(Courier c)
        {
            EquipmentKind? k = null;
            float en = 0.49f;
            foreach (var e in GameData.Equipment)
            {
                if (c.Has(e.kind)) continue;
                float y = CourierManager.Usefulness(c, e.kind);
                if (y > en) { en = y; k = e.kind; }
            }
            return k;
        }

        static bool KremEgitimUygun(Courier c, KuryeEgitim.Tur t) =>
            t != KuryeEgitim.Tur.Catering || c.vehicle == VehicleKind.Motosiklet || c.vehicle == VehicleKind.Araba;

        class KuryelerKrem : KremSekme
        {
            int arac = -1, sira;
            readonly bool[] saat = new bool[4];
            K.SecenekP filtre;
            K.SimgeliP saatDg, siraDg;
            K.Sanal<Courier, Courier, Kart> kartlar;
            VisualElement bosKutu, detay;
            K.SayiSimgeP bosYazi, cevrim, moral, sorunlu;
            Label hesap;
            K.AlP hesapAl;
            Courier secili;
            readonly List<Courier> liste = new List<Courier>();

            // sağ panel
            K.PortreP dYuz;
            Label dAd, dAlt, dSeviye, dSonra, dEgitimAd, dEgitimAlt, dEksikAd, dEksikAlt, dHatirlatildi;
            K.YildizP dYildiz;
            K.SayiP dBugun, dPuan, dKazanc;
            K.CubukP dXp;
            VisualElement dEgitim, dEksik, dEksikSimge;
            K.AlP dEgitimAl;
            Button dHatirlat;
            KuryeEgitim.Tur dTur;
            K.UyariP dSorun;

            class Kart
            {
                public VisualElement kok, kart, bant, arac, uyari, nokta;
                public K.PortreP yuz;
                public Label sv, ad, durum;
                public K.CubukP moral, enerji;
                public Courier c;
            }

            public override ScrollView AnaKaydir => kartlar.kaydir;

            protected override void Kur()
            {
                var (sol, sag) = K.IkiBolme(kok);
                var ust = K.Sira(sol, "kk-ust");
                filtre = K.Secenek(ust, new[] { Dil.L("Hepsi"), "0", "0", "0", "0" }, () => arac + 1, v => { arac = v - 1; Yenile(); },
                                   new[] { null, "ag_bisiklet", "skuter", "motor", "ag_araba" });
                for (int i = 1; i < 5; i++) { int v = i - 1; ui.Ipucu(filtre.ogeler[i], () => GameData.Vehicle((VehicleKind)v).name); }
                K.Bosluk(ust);
                saatDg = K.SimgeliDugme(ust, "saat", Dil.L("Tüm saatler"), SaatMenusu, "k-ara");
                siraDg = K.SimgeliDugme(ust, "filtre", UiKuryeler.SiraAdlari[0], SiraMenusu, "k-ara");

                kartlar = new K.Sanal<Courier, Courier, Kart>(K.Kaydir(sol), 188f, c => c, KartKur, k => k.kok, KartYenile, 4, 160f);
                bosYazi = K.BosDurum(sol, "kart", "");
                bosKutu = bosYazi.kok;

                var alt = K.Sira(sol, "kk-alt");
                cevrim = K.SayiSimge(alt, "tik");
                moral = K.SayiSimge(alt, "kalp");
                moral.kok.AddToClassList("kk-alt-oge");
                sorunlu = K.SayiSimge(alt, "uyari");
                sorunlu.kok.AddToClassList("kk-alt-oge");
                ui.Ipucu(cevrim.kok, Dil.L("Kuryeler serbest çalışır, istedikleri saatte çevrimiçi olurlar. Saatte iyi kazanınca mutlu olurlar; uzun günler yorgunluk biriktirir. ") +
                                     Dil.L("Asıl mesleklerine, yorgunluklarına ve günlük hayatlarına göre çevrimiçi/çevrimdışı olurlar; onları zorlayamazsın. ") +
                                     Dil.L("Kendi araçlarını ve sigortalarını kendi kazançlarından öderler."));
                ui.Ipucu(sorunlu.kok, SorunluIpucu);
                K.Bosluk(alt);
                hesap = K.Yazi(alt, "", "k-orta", "k-sabit");
                hesapAl = K.Al(alt, ui.KremHesapAl);
                hesapAl.kok.AddToClassList("kk-hesap");
                ui.Ipucu(hesapAl.kok, KremHesapIpucu);

                DetayKur(sag);
            }

            void DetayKur(VisualElement sag)
            {
                detay = K.Kolon(sag, "kk-detay");
                var kisi = K.Sira(detay);
                dYuz = K.Portre(kisi, 86f);
                var g = K.Kolon(kisi, "k-esnek", "kk-kisi");
                dAd = K.Yazi(g, "", "k-orta", "k-tek");
                dAlt = K.Yazi(g, "", "k-soluk", "k-tek");
                dYildiz = K.Yildiz(g, 21f);
                ui.Ipucu(dYildiz.kok, () => Dil.L("Müşterilerin bu kuryeye verdiği puanların ortalaması (son ~30 teslimat)."));
                ui.Ipucu(dAlt, () => dAlt.text);

                var sayilar = K.Sayilar(detay);
                sayilar.AddToClassList("kk-sayilar");
                dBugun = K.BuyukSayi(sayilar, Dil.L("bugün teslimat"));
                dPuan = K.BuyukSayi(sayilar, Dil.L("puan"));
                dKazanc = K.BuyukSayi(sayilar, Dil.L("kazancı"));

                var sv = K.Sira(detay);
                dSeviye = K.Yazi(sv, "", "k-esnek");
                dSonra = K.Yazi(sv, "", "k-iyi", "k-sabit");
                ui.Ipucu(sv, () => secili == null ? null : Dil.F("Tecrübe {0}: teslimat yaptıkça artar; her seviye biraz daha hızlı.", secili.level));
                dXp = K.Cubuk(detay);
                K.Cizgi(detay);

                dSorun = K.UyariSeridi(detay);

                dEgitim = K.Sira(detay, "kk-is");
                K.Simge(dEgitim, "enerji", 32f);
                var e = K.Kolon(dEgitim, "k-esnek", "kk-is-yazi");
                dEgitimAd = K.Yazi(e, "", "k-orta", "k-tek");
                dEgitimAlt = K.Yazi(e, "", "k-iyi", "k-tek");
                dEgitimAl = K.Al(dEgitim, () => { if (secili != null) { KuryeEgitim.Ver(secili, dTur); Yenile(); } });
                dEgitimAl.parlak = true;
                ui.Ipucu(dEgitim, () => KuryeEgitim.Adlar[(int)dTur] + "\n" + KuryeEgitim.Aciklamalar[(int)dTur]);

                dEksik = K.Sira(detay, "kk-is");
                dEksikSimge = K.Simge(dEksik, "kask", 32f);
                var x = K.Kolon(dEksik, "k-esnek", "kk-is-yazi");
                dEksikAd = K.Yazi(x, "", "k-orta", "k-tek");
                dEksikAlt = K.Yazi(x, "", "k-kotu", "k-tek");
                dHatirlat = K.Dugme(dEksik, Dil.L("Hatırlat"), () =>
                {
                    var k = secili != null ? KremEksik(secili) : null;
                    if (k != null) { CourierManager.I.RemindGear(secili, k.Value); Yenile(); }
                });
                dHatirlatildi = K.Yazi(dEksik, Dil.L("hatırlatıldı"), "k-soluk", "k-sabit");
                ui.Ipucu(dEksik, () => secili == null ? null : string.Join("\n", secili.ActivePenalties()));

                sag = K.Altlik(sag);
                var alt = K.Sira(sag, "kk-dugmeler");
                K.Dugme(alt, Dil.L("Kartını aç"), () => { if (secili != null) ui.OpenBigCard(secili); }, "k-esnek");
                K.Dugme(alt, Dil.L("Telefon"), () => { if (secili != null) ui.TelefonAc(secili); }, "k-esnek", "k-ara");
                K.MenuDugmesi(alt, () => secili != null ? ui.KremKuryeMenusu(secili, false) : new List<K.MenuOge>()).AddToClassList("k-ara");
                dDugmeler = alt;
            }

            VisualElement dDugmeler;

            // ------------------------------------------------------------------ süzgeçler

            bool SaatSecili => saat[0] || saat[1] || saat[2] || saat[3];

            bool SaatUygun(Courier c)
            {
                if (!SaatSecili) return true;
                var parts = ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).parts;
                for (int i = 0; i < 4; i++) if (saat[i] && !parts[i]) return false;
                return true;
            }

            void SaatMenusu()
            {
                K.Balon(saatDg.kok, k =>
                {
                    k.AddToClassList("kk-saatler");
                    for (int i = 0; i < 4; i++)
                    {
                        int b = i, n = 0;
                        foreach (var c in CourierManager.I.Couriers)
                            if (PassesFilter(arac, c.vehicle) && ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).parts[i]) n++;
                        var s = K.Sira(k, "kk-saat");
                        K.Yazi(s, WorkPartNames[i]);
                        K.Yazi(s, WorkPartRange(i), "k-soluk", "k-esnek", "k-ara");
                        K.Yazi(s, n.ToString(), "k-sabit", "kk-saat-sayi");
                        K.Anahtar(s, () => saat[b], v => { saat[b] = v; Yenile(); });
                        ui.Ipucu(s, Dil.F("{0} {1}: bu saatlerde çalışan kuryeler. Birden fazla seçersen hepsinde çalışanlar kalır; tekrar tıklayınca kalkar.", WorkPartNames[i], WorkPartRange(i)));
                    }
                }, 320f);
            }

            void SiraMenusu()
            {
                var l = new List<K.MenuOge>();
                for (int i = 0; i < UiKuryeler.SiraAdlari.Length; i++) { int n = i; l.Add(new K.MenuOge(UiKuryeler.SiraAdlari[i], () => sira = n)); }
                K.Menu(siraDg.kok, l);
            }

            string SorunluIpucu()
            {
                int y = 0, b = 0;
                foreach (var c in CourierManager.I.Couriers) { if (c.burnout >= 0.5f) y++; if (c.morale < Denge.BirakmaMoralSiniri) b++; }
                return Dil.F("{0} kurye yorgun", y) + "\n" + Dil.F("{0} kurye bırakabilir", b);
            }

            // ------------------------------------------------------------------ kart

            Kart KartKur()
            {
                var k = new Kart { kok = U.Gecirgen(null, "kk-hucre") };
                k.kart = U.Tikla(K.Kart(k.kok, "kk-kart", "tiklanir"), () => { secili = k.c; Yenile(); });
                k.bant = U.Gecirgen(k.kart, "kk-bant");
                U.Gecirgen(k.bant, "kk-delik");
                var a = K.Sira(k.kart);
                k.yuz = K.Portre(a, 66f);
                var s = K.Kolon(a, "k-esnek", "kk-kart-sag");
                k.sv = K.Yazi(s, "", "kk-sv");
                k.arac = K.Simge(s, "ag_bisiklet", 38f);
                var b = K.Sira(k.kart, "kk-ad");
                k.ad = K.Yazi(b, "", "k-orta", "k-tek", "k-esnek");
                k.uyari = K.Simge(b, "uyari", 22f);
                ui.Ipucu(k.uyari, () => k.c != null ? string.Join("\n", UiKuryeler.Sorunlar(k.c)) : null);
                var d = K.Sira(k.kart, "kk-durum");
                k.nokta = U.Gecirgen(d, "kk-nokta");
                k.durum = K.Yazi(d, "", "k-soluk", "k-tek");
                var o = K.Sira(k.kart, "kk-olcu");
                K.Simge(o, "kalp", 18f);
                k.moral = K.Cubuk(o, "ince", "k-esnek");
                K.Simge(o, "enerji", 18f, "kk-enerji");
                k.enerji = K.Cubuk(o, "ince", "k-esnek");
                ui.Ipucu(o, () => k.c == null ? null : Dil.F("Moral %{0:0} · yorgunluk %{1:0}", k.c.morale * 100f, k.c.fatigue * 100f));
                return k;
            }

            void KartYenile(Kart k, Courier c)
            {
                k.c = c;
                U.Zemin(k.bant, CompanyProfile.Primary);
                U.Sinif(k.kart, "secili", c == secili);
                k.yuz.Ayarla(c);
                U.Metin(k.sv, Dil.F("Sv {0}", c.level));
                K.SimgeAyarla(k.arac, K.AracSimgesi(c.vehicle));
                U.Metin(k.ad, c.ShortName);
                U.Goster(k.uyari, c.cashBlocked || c.morale < Denge.BirakmaMoralSiniri || c.burnout >= 0.5f || c.BagWorn || KacakCalisma.Supheli(c));
                U.Zemin(k.nokta, KremDurumRengi(c));
                U.Metin(k.durum, ShortState(c));
                k.moral.Ayarla(c.morale, K.OranRengi(c.morale));
                k.enerji.Ayarla(1f - c.fatigue, K.OranRengi(1f - c.fatigue));
            }

            // ------------------------------------------------------------------ yenileme

            void DetayYenile()
            {
                var c = secili;
                U.Goster(detay, c != null);
                U.Goster(dDugmeler, c != null);
                if (c == null) return;
                dYuz.Ayarla(c);
                U.Metin(dAd, c.courierName);
                U.Metin(dAlt, c.OccupationName + " · " + c.V.name);
                bool puan = c.puanAdet >= 5;
                dYildiz.Ayarla(puan ? Mathf.RoundToInt(c.puanOrt) : 0);
                dBugun.Ayarla(c.deliveriesToday.ToString());
                dPuan.Ayarla(puan ? c.puanOrt.ToString("0.0", Dil.Kultur) : "–", puan && c.puanOrt < 3.8f ? "k-kotu" : null);
                dKazanc.Ayarla(Ft(c.earnedToday));
                U.Metin(dSeviye, Dil.F("Seviye {0}", c.level));
                U.Metin(dSonra, Dil.F("{0}. seviye: hız +%4", c.level + 1));
                dXp.Ayarla(c.xp / Mathf.Max(1f, c.level * 10f), K.Yesil);

                // en önemli sorun (ekipman eksikleri aşağıda ayrı)
                string sorun = null, dugme = null;
                System.Action tik = null;
                if (c.cashBlocked) sorun = Dil.L("Hesabı kilitli: nakit borcunu kapatması gerekiyor");
                else if (KacakCalisma.Supheli(c)) { sorun = Dil.L("Başkası kullanıyor olabilir"); if (KacakCalisma.SelfieIstenebilir(c)) { dugme = Dil.L("Selfie iste"); tik = SelfieIste; } }
                else if (c.morale < Denge.BirakmaMoralSiniri) { sorun = Dil.L("Moral düşük, bırakabilir"); }
                else if (c.BagWorn) { sorun = Dil.L("Çantası yıprandı"); dugme = Ft(GameData.Equip(EquipmentKind.TermalCanta).price); tik = CantaAl; }
                else if (c.burnout >= 0.5f) sorun = c.burnout >= Denge.ZorunluIzinSiniri ? Dil.L("Tükenmiş: izin günü yapacak") : Dil.L("Yorgunluk birikti");
                sorunListe.Clear();
                if (sorun != null) sorunListe.Add(new K.UyariOge { metin = sorun, dugme = dugme, tik = tik, ipucu = string.Join("\n", UiKuryeler.Sorunlar(c)) });
                dSorun.Ayarla(sorunListe);

                // alınmamış ilk uygun eğitim
                bool var_ = false;
                foreach (var t in turler)
                    if (!KuryeEgitim.Var(c, t) && KremEgitimUygun(c, t)) { dTur = t; var_ = true; break; }
                U.Goster(dEgitim, var_);
                if (var_)
                {
                    U.Metin(dEgitimAd, KuryeEgitim.KisaAdlar[(int)dTur]);
                    U.Metin(dEgitimAlt, KremEgitimEtkisi(dTur));
                    dEgitimAl.Ayarla(KuryeEgitim.Bedel((int)dTur), EconomyManager.I.FreeCash);
                }

                var ek = KremEksik(c);
                U.Goster(dEksik, ek != null);
                if (ek != null)
                {
                    K.SimgeAyarla(dEksikSimge, K.EkipmanSimgesi(ek.Value));
                    U.Metin(dEksikAd, GameData.Equip(ek.Value).name);
                    U.Metin(dEksikAlt, Dil.L("yok"));
                    bool h = GameClock.I.TotalMinutes < c.gearNudgeUntil;
                    U.Goster(dHatirlat, !h);
                    U.Goster(dHatirlatildi, h);
                }
            }

            static readonly KuryeEgitim.Tur[] turler = { KuryeEgitim.Tur.Rota, KuryeEgitim.Tur.Iletisim, KuryeEgitim.Tur.GuvenliSurus, KuryeEgitim.Tur.Catering, KuryeEgitim.Tur.Ilac };
            readonly List<K.UyariOge> sorunListe = new List<K.UyariOge>();

            void SelfieIste() { if (secili != null) { KacakCalisma.SelfieIste(secili); Yenile(); } }
            void CantaAl() { if (secili != null) { CourierManager.I.ReplaceBag(secili); Yenile(); } }

            public override void Acildi()
            {
                if (ui.selectedCourier != null && CourierManager.I != null && CourierManager.I.Couriers.Contains(ui.selectedCourier)) secili = ui.selectedCourier;
            }

            public override void Yenile()
            {
                var cm = CourierManager.I;
                var up = UpgradeManager.I;
                if (cm == null || up == null || GameClock.I == null || EconomyManager.I == null) return;
                float om = 0f; int sorun = 0;
                foreach (var c in cm.Couriers)
                {
                    om += c.morale;
                    if (c.burnout >= 0.5f || c.morale < Denge.BirakmaMoralSiniri) sorun++;
                }
                if (cm.Couriers.Count > 0) om /= cm.Couriers.Count;
                cevrim.Ayarla(Dil.F("{0} çevrimiçi", cm.OnlineCount));
                U.Goster(moral.kok, cm.Couriers.Count > 0);
                moral.Ayarla(Dil.F("moral %{0:0}", om * 100f));
                U.Goster(sorunlu.kok, sorun > 0);
                sorunlu.Ayarla(sorun.ToString());
                U.Metin(hesap, Dil.F("Hesap {0} / {1}", cm.Couriers.Count, up.CourierCap));
                KremHesapDugmesi(hesapAl);

                filtre.Metin(0, Dil.F("Hepsi {0}", cm.Couriers.Count));
                for (int i = 1; i < 5; i++)
                {
                    int n = ui.CourierCountByVehicle((VehicleKind)(i - 1));
                    filtre.Metin(i, n.ToString());
                    filtre.Goster(i, n > 0 || arac == i - 1);
                }
                filtre.Yenile();
                int secSaat = 0, son = 0;
                for (int i = 0; i < 4; i++) if (saat[i]) { secSaat++; son = i; }
                U.Metin(saatDg.yazi, secSaat == 0 ? Dil.L("Tüm saatler") : secSaat == 1 ? WorkPartNames[son] : WorkPartNames[son] + " +" + (secSaat - 1));
                U.Sinif(saatDg.kok, "k-ana", secSaat > 0);
                U.Metin(siraDg.yazi, UiKuryeler.SiraAdlari[sira]);

                liste.Clear();
                foreach (var c in cm.Couriers) if (PassesFilter(arac, c.vehicle) && SaatUygun(c)) liste.Add(c);
                int s = sira;
                liste.Sort((a, b) => UiKuryeler.Kiyasla(a, b, s));
                if (secili == null || !liste.Contains(secili)) secili = liste.Count > 0 ? liste[0] : null;
                U.Goster(kartlar.kaydir, liste.Count > 0);
                U.Goster(bosKutu, liste.Count == 0);
                if (liste.Count == 0)
                    bosYazi.Ayarla(cm.Couriers.Count == 0 ? Dil.L("Henüz kurye yok.") : SaatSecili ? Dil.L("Bu araç ve saatlerde çalışan kurye yok.") : Dil.L("Bu araçla çalışan kurye yok."));
                kartlar.Esitle(liste);
                DetayYenile();
            }
        }

        /// <summary>Eğitimin tek satırlık etkisi (uzun açıklaması ipucunda).</summary>
        static string KremEgitimEtkisi(KuryeEgitim.Tur t)
        {
            switch (t)
            {
                case KuryeEgitim.Tur.Iletisim: return Dil.L("daha yüksek puan");
                case KuryeEgitim.Tur.Rota: return Dil.L("daha hızlı");
                case KuryeEgitim.Tur.GuvenliSurus: return Dil.L("daha az hasar");
                case KuryeEgitim.Tur.Ilac: return Dil.L("eczane siparişleri");
                default: return Dil.L("ofis siparişleri");
            }
        }
    }
}
