using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: büyük kurye kartı (Ornek 10). UiBuyukKart.cs'teki açma / kapama (OpenBigCard, CloseBigCard, Esc) aynen; görünüm burada.
    /// Üstte kimlik ve en önemli sorun; ortada moral / enerji ve üç sayı; altında beceriler (eğitimleriyle) ve ekipman (eksikleri
    /// kırmızı). Kazanç, performans, sigorta ve özel eğitimler alttaki düğmelerde açılır. Stil: Krem/KuryeKartiKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        KremKuryeKarti kremKart;

        void KremKartYenile(Courier c, bool agir)
        {
            if (c == null)
            {
                if (kremKart == null || !U.Gorunur(kremKart.kok)) return;
                U.Goster(kremKart.kok, false);
                K.Kapat();
                return;
            }
            if (kremKart == null || kremKart.kok.parent != bkPerde.parent)
            {
                kremKart?.kok.RemoveFromHierarchy();
                kremKart = new KremKuryeKarti(this);
                bkPerde.parent.Insert(bkPerde.parent.IndexOf(bkPerde) + 1, kremKart.kok);
            }
            bool yeni = !U.Gorunur(kremKart.kok) || kremKart.c != c;
            U.Goster(kremKart.kok, true);
            if (yeni || agir || bkKirli) { bkKirli = false; kremKart.Yenile(c); }
        }

        class KremKuryeKarti
        {
            readonly GameUI ui;
            public readonly VisualElement kok;
            public Courier c;

            readonly K.PortreP yuz;
            readonly Label ad, sv, alt, moralYazi, enerjiYazi;
            readonly VisualElement arac, cipler;
            readonly K.UyariP uyari;
            readonly K.CubukP moral, enerji;
            readonly K.SayiP puan, teslimat, hesabi;
            readonly Beceri[] beceriler = new Beceri[4];
            readonly Gerec[] gerecler;
            readonly Button hatirlat, kazancDg, performansDg, sigortaDg, egitimDg;
            readonly List<K.UyariOge> sorunlar = new List<K.UyariOge>();
            readonly List<string> cipAd = new List<string>(), cipTon = new List<string>(), cipIpucu = new List<string>();

            class Beceri { public K.YildizP yildiz; public System.Func<Courier, int> deger; public KuryeEgitim.Tur? tur; public K.AlP al; public K.SayiSimgeP alindi; }
            class Gerec { public EquipmentDef e; public VisualElement kok, simge, tik; public Label unlem; }

            public KremKuryeKarti(GameUI g)
            {
                ui = g;
                kok = U.El(null, "k-kural-perde", "kc-perde");
                kok.RegisterCallback<PointerDownEvent>(e => { if (e.target == kok) ui.CloseBigCard(); });
                var kart = U.El(kok, "k-kural", "kc-kart");
                kart.RegisterCallback<PointerUpEvent>(_ => ui.bkKirli = true, TrickleDown.TrickleDown);

                // kimlik
                var bas = K.Sira(kart, "kc-bas");
                yuz = K.Portre(bas, 108f);
                var k1 = K.Kolon(bas, "k-esnek", "kc-kimlik");
                var s1 = K.Sira(k1);
                ad = K.Yazi(s1, "", "k-buyuk", "k-tek", "kc-ad");
                sv = K.Yazi(s1, "", "kk-sv", "kc-sv");
                var s2 = K.Sira(k1);
                arac = K.Simge(s2, "ag_bisiklet", 32f);
                alt = K.Yazi(s2, "", "k-soluk", "k-tek", "k-ara");
                cipler = K.Sira(k1, "kc-cipler");
                ui.Ipucu(sv, () => c == null ? null : Dil.F("Tecrübe {0}: teslimat yaptıkça artar; her seviye biraz daha hızlı.", c.level) + "\n" + KuryeKariyer.RutbeAdi(c.level));
                ui.Ipucu(alt, () => c == null ? null : c.V.name + " · " + Dil.F("{0} · bugün {1}", c.OccupationName, c.OccupationStatus) + (c.dayOff ? Dil.L(" · izin günü") : "") +
                    "\n" + Dil.L("Çalışma saatleri: ") + string.Join("  ·  ", ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).lines) +
                    (c.occupation == Occupation.Ogrenci ? "\n" + Dil.F("Ders programı: {0}", Courier.ScheduleText(c.scheduleSeed, GameClock.I)) : "") +
                    (CrisisManager.CalisanMi(c) ? Dil.L(" · çalışan statüsü") : CrisisManager.YasaKararVerildi ? Dil.L(" · serbest") : "") +
                    (CrisisManager.TamZamanli(c) ? Dil.F(" · günde ~{0:0.#} sa (tam zamanlı)", c.ortSaat) : ""));
                K.Dugme(bas, Dil.L("Telefon"), () => { var x = c; ui.CloseBigCard(); if (x != null) ui.TelefonAc(x); });
                K.MenuDugmesi(bas, () => ui.KremKuryeMenusu(c, true)).AddToClassList("k-ara");
                K.KapatDugmesi(bas, ui.CloseBigCard).AddToClassList("k-ara");

                var ic = K.Kaydir(kart).contentContainer;
                ic.AddToClassList("kc-ic");
                uyari = K.UyariSeridi(ic);

                // moral / enerji · üç sayı
                var r1 = K.Sira(ic, "kc-satir");
                var m = K.Kart(r1, "kc-kutu", "kc-ilk");
                (moral, moralYazi) = Olcu(m, "kalp", Dil.L("Moral"));
                (enerji, enerjiYazi) = Olcu(m, "enerji", Dil.L("Enerji"));
                ui.Ipucu(m, () => c != null ? MoralEtkisi.Aciklama(c) : null);
                var n = K.Kart(r1, "kc-kutu", "kc-sayilar");
                puan = K.BuyukSayi(n, Dil.L("puan"));
                teslimat = K.BuyukSayi(n, Dil.L("teslimat"));
                hesabi = K.BuyukSayi(n, Dil.L("hesabında"));
                ui.Ipucu(puan.kok, PuanIpucu);
                ui.Ipucu(teslimat.kok, () => c == null ? null : Dil.F("Bugüne kadar {0} teslimat. Araçları: {1}.", c.deliveries, c.VehiclesText));
                ui.Ipucu(hesabi.kok, () => c == null ? null : Dil.F("Hesabında biriken kazanç; kesim {0}. Bugüne kadar yatan {1}.", EconomyManager.I.NextCutText, Ft(c.receivedTotal)));

                // beceriler · ekipman
                var r2 = K.Sira(ic, "kc-satir", "kc-uzun");
                var b = K.Kart(r2, "kc-kutu", "kc-ilk");
                K.Yazi(b, Dil.L("Beceriler"), "k-orta");
                BeceriKur(b, 0, Dil.L("Hız"), x => SpeedStars(x.speedSkill), Dil.L("teslimatları daha çabuk bitirir."), KuryeEgitim.Tur.Rota);
                BeceriKur(b, 1, Dil.L("Dikkat"), x => CareStars(x.care), Dil.L("siparişte eksik ve hasar az olur, kaskını daha çok takar."), KuryeEgitim.Tur.GuvenliSurus);
                BeceriKur(b, 2, Dil.L("Nezaket"), x => CareStars(x.politeness), Dil.L("müşteriler daha yüksek puan verir."), KuryeEgitim.Tur.Iletisim);
                BeceriKur(b, 3, Dil.L("Dayanıklılık"), x => StaminaStars(x.stamina), Dil.L("geç yorulur, kapıya ve kata daha çabuk çıkar."), null);

                var eq = K.Kart(r2, "kc-kutu");
                var eb = K.Sira(eq, "kc-ekipman-bas");
                K.Yazi(eb, Dil.L("Ekipman"), "k-orta", "k-tek", "k-esnek");
                hatirlat = K.Dugme(eb, Dil.L("Eksikleri hatırlat"), EksikleriHatirlat, "k-ana");
                gerecler = new Gerec[GameData.Equipment.Length];
                VisualElement sira = null;
                for (int i = 0; i < gerecler.Length; i++)
                {
                    if (i % 3 == 0) sira = K.Sira(eq, "kc-gerecler");
                    gerecler[i] = GerecKur(sira, GameData.Equipment[i]);
                }

                // açılır dökümler (kaymaz, hep altta)
                var al = K.Sira(kart, "kc-alt");
                kazancDg = Acilir(al, Dil.L("Kazanç"), KazancAc);
                performansDg = Acilir(al, Dil.L("Performans"), PerformansAc);
                sigortaDg = Acilir(al, Dil.L("Sigorta"), SigortaAc);
                egitimDg = Acilir(al, Dil.L("Özel eğitimler"), EgitimAc);
                kazancDg.RemoveFromClassList("k-ara");
            }

            static (K.CubukP, Label) Olcu(VisualElement ust, string simge, string ad)
            {
                var s = K.Sira(ust, "kc-olcu");
                K.Simge(s, simge, 23f);
                K.Yazi(s, ad, "k-tek", "kc-olcu-ad");
                var b = K.Cubuk(s, "k-esnek");
                return (b, K.Yazi(s, "", "k-sag", "kc-olcu-deger"));
            }

            static Button Acilir(VisualElement ust, string ad, System.Action tik)
            {
                var d = K.SimgeliDugme(ust, "asagi", ad, tik, "k-esnek", "k-ara");
                d.simge.BringToFront();   // ok yazının sağında
                d.simge.style.width = 13f; d.simge.style.height = 13f; d.simge.style.marginLeft = 7f;
                return d.kok;
            }

            void BeceriKur(VisualElement ust, int i, string ad, System.Func<Courier, int> deger, string aciklama, KuryeEgitim.Tur? tur)
            {
                var b = beceriler[i] = new Beceri { deger = deger, tur = tur };
                var s = K.Sira(ust, "kc-beceri");
                K.Yazi(s, ad, "k-tek", "kc-beceri-ad");
                b.yildiz = K.Yildiz(s, 20f);
                ui.Ipucu(s, () => c == null ? null : $"{ad} {deger(c)}/5: {aciklama}");
                K.Bosluk(s);
                if (tur == null) return;
                var t = tur.Value;
                b.alindi = K.SayiSimge(s, "tik", 21f, "k-soluk");
                b.alindi.Ayarla(KuryeEgitim.KisaAdlar[(int)t]);
                b.al = K.Al(s, () => { KuryeEgitim.Ver(c, t); Yenile(c); });
                ui.Ipucu(b.al.kok, () => KuryeEgitim.Adlar[(int)t] + "\n" + KuryeEgitim.Aciklamalar[(int)t]);
                ui.Ipucu(b.alindi.kok, () => KuryeEgitim.Adlar[(int)t] + "\n" + KuryeEgitim.Aciklamalar[(int)t]);
            }

            Gerec GerecKur(VisualElement ust, EquipmentDef e)
            {
                var g = new Gerec { e = e };
                g.kok = U.Tikla(K.Kart(ust, "kc-gerec"), () => GerecBas(g));
                g.simge = K.Simge(g.kok, K.EkipmanSimgesi(e.kind), 38f);
                K.Yazi(g.kok, e.name, "k-tek", "kc-gerec-ad");
                g.tik = K.Simge(g.kok, "tik", 24f, "kc-rozet");
                g.unlem = K.Yazi(g.kok, "!", "k-rozet", "kc-rozet");
                ui.Ipucu(g.kok, () => c == null ? null : e.name + ": " + e.effect +
                    (e.kind == EquipmentKind.TermalCanta && c.Has(e.kind) ? "\n" + Dil.F("Çanta kullanımı: {0} / {1}", c.bagUses, Courier.BagWornUses) + (c.BagWorn ? Dil.L(" (yıprandı)") : "") : "") +
                    (Sade.Depozito && c.depositGear != null && c.depositGear.Contains(e.kind) ? Dil.L(" (depozitolu)") : "") +
                    (!c.Has(e.kind) ? "\n" + (GameClock.I.TotalMinutes < c.gearNudgeUntil ? Dil.L("hatırlatıldı") : Dil.L("Hatırlat")) : ""));
                return g;
            }

            /// <summary>Eksik gerece basınca hatırlatır; yıpranmış çantaya basınca yenisini alır.</summary>
            void GerecBas(Gerec g)
            {
                if (c == null) return;
                if (!c.Has(g.e.kind)) CourierManager.I.RemindGear(c, g.e.kind);
                else if (g.e.kind == EquipmentKind.TermalCanta && c.BagWorn) CourierManager.I.ReplaceBag(c);
                Yenile(c);
            }

            void EksikleriHatirlat()
            {
                bool ilk = true;
                foreach (var e in GameData.Equipment)
                    if (!c.Has(e.kind) && CourierManager.Usefulness(c, e.kind) >= 0.5f) { CourierManager.I.RemindGear(c, e.kind, ilk); ilk = false; }
                Yenile(c);
            }

            string PuanIpucu()
            {
                if (c == null) return null;
                var ks = KayitSistemi.I;
                string s = Dil.L("Müşterilerin bu kuryeye verdiği puanların ortalaması (son ~30 teslimat).");
                if (c.askiSayisi > 0 && GameClock.I.Day - c.sonAskiGun <= 60) s += Dil.F(" Son 60 günde {0} kez askıya alındı.", c.askiSayisi);
                if (ks != null && ks.Askida(c)) s += "\n" + Dil.F("askıda · {0} gün", c.askiBitis - GameClock.I.Day);
                else if (c.aktifGun > 0 && !c.ilkHaftaTamam) s += "\n" + Dil.L("ilk haftası");
                return s;
            }

            // ------------------------------------------------------------------ açılır dökümler

            void KazancAc() => K.Balon(kazancDg, k =>
            {
                K.KV(k, Dil.L("Hesabı"), Ft(c.balance));
                K.KV(k, Dil.L("Kesim"), EconomyManager.I.NextCutText);
                if (c.pendingPayout > 0) K.KV(k, Dil.L("Yatacak"), Ft(c.pendingPayout));
                K.KV(k, Dil.L("Bugüne kadar yatan"), Ft(c.receivedTotal));
                K.KV(k, Dil.L("Bahşiş (toplam)"), Ft(c.tipsTotal));
                K.Cizgi(k);
                K.KV(k, Dil.L("Paket başı"), Ft(c.V.basePay));
                K.KV(k, Dil.L("Km başı"), Dil.F("{0} + bonus", Ft(c.V.payPerKm)));
            }, 340f);

            void PerformansAc() => K.Balon(performansDg, k =>
            {
                K.KV(k, Dil.L("Bugün"), Dil.F("{0} teslimat · {1}", c.deliveriesToday, Ft(c.earnedToday)));
                K.KV(k, Dil.L("Bu hafta"), Dil.F("{0} teslimat · {1}", c.weekDeliveries, Ft(c.earnedWeek)));
                K.KV(k, Dil.L("Toplam"), Dil.F("{0} teslimat", c.deliveries));
                K.KV(k, Dil.L("Km"), Dil.F("bugün {0:0} · hafta {1:0}", c.kmToday, c.kmWeek));
                var camp = CampaignManager.I;
                if (camp != null && camp.weeklyChallenge) K.KV(k, Dil.L("Haftalık"), c.weeklyRewardClaimed ? Dil.L("haftalık tamam") : $"{c.weekDeliveries} / {camp.weeklyTarget}");
                if (camp != null && camp.monthlyChallenge) K.KV(k, Dil.L("Aylık"), c.monthlyRewardClaimed ? Dil.L("aylık tamam") : $"{c.monthDeliveries} / {camp.monthlyTarget}");
                K.Cizgi(k);
                int fark = c.EffectiveCapacity - c.V.capacity;
                K.KV(k, Dil.L("Aynı anda"), Dil.F("{0} paket", c.EffectiveCapacity), fark < 0 ? "k-kotu" : fark > 0 ? "k-iyi" : null);
                string not = "";
                if (c.morale >= 0.8f) not += Dil.L(", moral yüksek +1");
                if (c.morale < 0.35f) not += Dil.L(", moral düşük −1");
                if (c.fatigue >= 0.6f) not += Dil.L(", yorgun −1");
                if (UpgradeManager.I.KargoBisikletiVar(c)) not += Dil.L(", kargo bisikleti +2");
                K.Yazi(k, Dil.F("araç {0}", c.V.capacity) + not, "k-soluk", "k-sar");
                K.KV(k, Dil.L("Menzil"), c.V.maxKm <= 0f ? Dil.L("sınırsız") : c.V.MenzilYazi);
                K.Yazi(k, Dil.F("Seçicilik: {0}", c.PickinessText), "k-soluk", "k-sar");
                K.Yazi(k, Dil.L("Taşır: ") + GameData.CarryText(c.V), "k-soluk", "k-sar");
            }, 400f);

            void SigortaAc() => K.Balon(sigortaDg, k =>
            {
                K.Yazi(k, c.insured ? Dil.F("var · {0} · {1}/hafta", c.insuredViaCompany ? EconomyManager.I.Plan.name : Dil.L("dışarıdan"), Ft(c.CurrentPremium))
                                    : Dil.L("yok (kazada masrafını kendi öder, daha uzun süre çalışamaz)"), "k-sar");
                K.Cizgi(k);
                K.KV(k, Dil.L("Araçları"), c.VehiclesText);
            }, 380f);

            void EgitimAc() => K.Balon(egitimDg, k =>
            {
                foreach (var t in new[] { KuryeEgitim.Tur.Ilac, KuryeEgitim.Tur.Catering })
                {
                    var tt = t;
                    var s = K.Sira(k, "kc-ozel");
                    var g = K.Kolon(s, "k-esnek");
                    K.Yazi(g, KuryeEgitim.Adlar[(int)t], "k-sar");
                    K.Yazi(g, KuryeEgitim.Aciklamalar[(int)t], "k-soluk", "k-sar");
                    if (KuryeEgitim.Var(c, t)) { K.Simge(s, "tik", 28f, "k-ara"); continue; }
                    var al = K.Al(s, () => { KuryeEgitim.Ver(c, tt); K.Kapat(); Yenile(c); });
                    al.kok.style.marginLeft = 12f;
                    al.Ayarla(KuryeEgitim.Bedel((int)t), EconomyManager.I.FreeCash, KremEgitimUygun(c, t) ? null : Dil.L("motor ya da araba"));
                }
            }, 460f);

            // ------------------------------------------------------------------ yenileme

            void Cip(string m, string ton, string ipucu) { cipAd.Add(m); cipTon.Add(ton); cipIpucu.Add(ipucu); }

            void CiplerYenile()
            {
                cipAd.Clear(); cipTon.Clear(); cipIpucu.Clear();
                Cip(ShortState(c), c.cashBlocked ? "kirmizi" : c.IsOnline ? "yesil" : "notr", null);
                foreach (int t in c.ozellikler) Cip(KuryeOzellik.Ad(t), KuryeOzellik.OlumluMu(t) ? "yesil" : "sari", KuryeOzellik.Aciklama(t));
                if (KuryeKariyer.EfsaneMi(c)) Cip(KuryeKariyer.EfsaneLakaplari[c.efsane], "sari", KuryeKariyer.EfsaneAciklamalari[c.efsane]);
                if (c.fatigue >= 0.6f) Cip(Dil.L("Yorgun"), "sari", null);
                if (!c.insured) Cip(Dil.L("Sigortasız"), "notr", null);
                while (cipler.childCount < cipAd.Count)
                {
                    int i = cipler.childCount;
                    ui.Ipucu(K.Etiket(cipler, ""), () => i < cipIpucu.Count ? cipIpucu[i] : null);
                }
                for (int i = 0; i < cipler.childCount; i++)
                    K.EtiketAyarla((Label)cipler[i], i < cipAd.Count ? cipAd[i] : null, i < cipAd.Count ? cipTon[i] : null);
            }

            void Neden()
            {
                K.Balon(uyari.dg, k =>
                {
                    foreach (var s in UiKuryeler.Sorunlar(c)) K.Yazi(k, s, "k-sar", "kc-neden");
                    K.Cizgi(k);
                    K.Yazi(k, MoralEtkisi.Aciklama(c), "k-soluk", "k-sar");
                }, 430f);
            }

            public void Yenile(Courier yeni)
            {
                c = yeni;
                yuz.Ayarla(c);
                U.Metin(ad, c.courierName);
                U.Metin(sv, Dil.F("Sv {0}", c.level));
                K.SimgeAyarla(arac, K.AracSimgesi(c.vehicle));
                var saatler = ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).lines;
                U.Metin(alt, c.OccupationName + (saatler.Count > 0 ? " · " + saatler[0] : ""));
                CiplerYenile();

                sorunlar.Clear();
                foreach (var s in UiKuryeler.Sorunlar(c))
                {
                    if (sorunlar.Count == 0) sorunlar.Add(new K.UyariOge { metin = s, dugme = Dil.L("Neden?"), tik = Neden });
                    else sorunlar.Add(new K.UyariOge { metin = s });
                }
                uyari.Ayarla(sorunlar);

                moral.Ayarla(c.morale, K.OranRengi(c.morale));
                U.Metin(moralYazi, $"%{c.morale * 100f:0}");
                float en = 1f - c.fatigue;
                enerji.Ayarla(en, K.OranRengi(en));
                U.Metin(enerjiYazi, $"%{en * 100f:0}");
                bool pv = c.puanAdet >= 5;
                puan.Ayarla(pv ? c.puanOrt.ToString("0.0", Dil.Kultur) : "–", pv && c.puanOrt < 3.8f ? "k-kotu" : null);
                teslimat.Ayarla(c.deliveries.ToString());
                hesabi.Ayarla(Ft(c.balance));

                long serbest = EconomyManager.I.FreeCash;
                foreach (var b in beceriler)
                {
                    b.yildiz.Ayarla(b.deger(c));
                    if (b.tur == null) continue;
                    bool v = KuryeEgitim.Var(c, b.tur.Value);
                    U.Goster(b.alindi.kok, v);
                    U.Goster(b.al.kok, !v);
                    if (!v) b.al.Ayarla(KuryeEgitim.Bedel((int)b.tur.Value), serbest, null, KuryeEgitim.KisaAdlar[(int)b.tur.Value]);
                }

                bool eksik = false;
                foreach (var g in gerecler)
                {
                    bool v = c.Has(g.e.kind), lazim = !v && CourierManager.Usefulness(c, g.e.kind) >= 0.5f, eski = v && g.e.kind == EquipmentKind.TermalCanta && c.BagWorn;
                    eksik |= lazim;
                    U.Sinif(g.kok, "soluk", !v);
                    U.Sinif(g.kok, "eksik", lazim || eski);
                    U.Goster(g.tik, v && !eski);
                    U.Goster(g.unlem, lazim || eski);
                }
                bool h = GameClock.I.TotalMinutes < c.gearNudgeUntil;
                U.Goster(hatirlat, eksik);
                U.Metin(hatirlat, h ? Dil.L("hatırlatıldı") : Dil.L("Eksikleri hatırlat"));
                U.Sinif(hatirlat, "k-ana", !h);
            }
        }
    }
}
