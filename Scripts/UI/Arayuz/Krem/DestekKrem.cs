using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Ekip › Destek (Ornek 13). Solda bugünkü kapsama şeridi, destek ekibi (vardiyalarıyla), operasyon sorumlusu ve üç
    /// sayı; sağda başvurular: aday seç, vardiya ve günü belirle, işe al. Operasyon satırına basınca sağda onun adayları ya da kendisi.
    /// Operasyon sorumlusunun kuralları "Kurallar" penceresinde. Hesaplar eski pencereyle (UiDestek.cs) aynı. Stil: Krem/DestekKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiDestek) görünür.</summary>
        static UiSekme DestekKremKur() => new DestekKrem();

        class DestekKrem : KremSekme
        {
            K.UyariP uyari;
            Label kapsamaSayi;
            K.SaatP kapsama;
            ScrollView kaydir;
            U.Liste<SupportAgent, SupportAgent, Personel> ekip;
            K.SatirP ops;
            Button opsDg;
            K.SayiP maas, cozulen, kazanc;
            Label ekipBos;
            bool opsSecili;

            // sağ: destek başvuruları
            VisualElement basvuru, form;
            VisualElement alAlt;
            Label sureYazi, soru, etki, bos;
            U.Liste<SupportCandidate, SupportCandidate, Aday> adaylar;
            K.SecenekP vardiya, gun;
            K.AlP al;
            SupportCandidate secili;

            // sağ: operasyon
            VisualElement opsPanel, opsMudur, opsForm;
            Label opsSure, opsNot, opsBos, opsMudurAd, opsOzet;
            U.Liste<OpsPerson, OpsPerson, Aday> opsAdaylar;
            K.AlP opsAl;
            K.SayiP oYetenek, oIkna, oGuven;
            OpsPerson opsSec;

            class Personel { public VisualElement kok; public K.PortreP yuz; public Label ad, saat, durum, maas; public K.YildizP yildiz; public K.SaatP serit; public SupportAgent a; }
            class Aday { public VisualElement kok; public K.PortreP yuz; public Label ad, maas; public K.YildizP yildiz; public SupportCandidate c; public OpsPerson o; }

            public override ScrollView AnaKaydir => kaydir;

            protected override void Kur()
            {
                K.KurallarDugmesi(Sag(), Kurallar);
                var (sol, sag) = K.IkiBolme(kok);
                uyari = K.UyariSeridi(sol);

                var kk = K.Kart(sol, "kd-kapsama");
                var b = K.Sira(kk);
                K.Yazi(b, Dil.L("Bugün şikayetlere kim bakıyor?"), "k-orta", "k-tek", "k-esnek");
                kapsamaSayi = K.Yazi(b, "", "k-orta", "k-sabit");
                kapsama = K.SaatSeridi(kk);
                ui.Ipucu(kk, () => Dil.L("Maaşlı destek ekibi vardiyasında şikayetleri senin yerine çözer. Vardiyada kimse yoksa kararlar sana kalır.") + "\n" +
                                   Dil.L("Sabit vardiyada, haftada 5 gün çalışırlar. Eksik ürün/hasarlı sipariş şikayetlerini pazarlıkla çözerler (sana kart gelmez), ") +
                                   Dil.L("kurye bulunamayan siparişlerde müşteriyi arayıp ek süre alırlar, yanlış adreste müşteriyi arayıp doğru adresi bulurlar."));

                kaydir = K.Kaydir(sol);
                ekip = new U.Liste<SupportAgent, SupportAgent, Personel>(K.Kolon(kaydir.contentContainer), a => a, PersonelKur, p => p.kok, PersonelYenile);
                ekipBos = K.Yazi(kaydir.contentContainer, Dil.L("Henüz destek personelin yok. Sağdaki başvurulardan birini işe al."), "k-soluk", "k-sar", "kd-bos");
                ops = K.Satir(kaydir.contentContainer, () => { opsSecili = !opsSecili; Yenile(); });
                K.Simge(ops.sol, "cark", 37f);
                opsDg = K.Dugme(ops.sag, "", () => { opsSecili = !opsSecili; Yenile(); });
                ui.Ipucu(ops.govde, () => Dil.L("Maaşlı tek kişi. Her sabah 09:00'da eksik ve işine yarayacak ekipmanı kuryelere hatırlatır (kuryeler depozitoyla alır), ") +
                                          Dil.L("yıpranan çantaları yeniler (bütçeden) ve gün içinde çantası kirlenen kuryeleri uyarır. Yetenekli sorumlu işleri ertelemez. ") +
                                          Dil.L("Ne yaptığı gün sonu raporunda yazar. Az kuryen varken maaşına değmeyebilir."));

                var s = K.Sayilar(sol);
                s.AddToClassList("kd-sayilar");
                maas = K.BuyukSayi(s, Dil.L("aylık maaş"));
                cozulen = K.BuyukSayi(s, Dil.L("bu ay çözülen"));
                kazanc = K.BuyukSayi(s, Dil.L("kazandırdı"));
                ui.Ipucu(maas.kok, () => Dil.F("bu ay birikmiş {0}", Ft(SupportManager.I.AccruedThisMonth)) + ". " + Dil.L("Ay sonunda ödenir."));
                ui.Ipucu(kazanc.kok, Dil.L("Yetenekli personel şikayetleri daha ucuza kapatır (iade değerinin %30'u ile %60'ı arası)."));

                BasvuruKur(sag);
                OpsKur(sag);
            }

            // ------------------------------------------------------------------ ekip

            Personel PersonelKur(SupportAgent a)
            {
                var p = new Personel { a = a, kok = K.Kart(null, "kd-personel") };
                p.yuz = K.Portre(p.kok, 53f);
                var g = K.Kolon(p.kok, "kd-personel-ad");
                p.ad = K.Yazi(g, "", "k-orta", "k-tek");
                p.yildiz = K.Yildiz(g, 18f);
                var o = K.Kolon(p.kok, "k-esnek");
                p.serit = K.SaatSeridi(o, false);
                p.serit.kok.AddToClassList("ince");
                var s = K.Sira(o);
                p.saat = K.Yazi(s, "", "k-soluk", "k-tek", "k-esnek");
                p.durum = K.Yazi(s, "", "k-iyi", "k-sabit", "k-ara");
                p.maas = K.Yazi(p.kok, "", "k-sag", "kd-maas");
                K.MenuDugmesi(p.kok, () => new List<K.MenuOge>
                {
                    new K.MenuOge(Dil.L("İşten çıkar"), () => ui.AskConfirm(Dil.L("Destek personelini çıkar"),
                        Dil.F("{0} işten çıkarılsın mı? Bu ay çalıştığı günlerin maaşı ({1}) hemen ödenir. ", p.a.name, Ft(SupportManager.ProratedSalary(p.a))) +
                        Dil.L("Vardiyası boş kalır."), Dil.L("Evet, işten çıkar"), () => { SupportManager.I.Fire(p.a); ui.UiSekmeyiYenile(); }), true, true)
                }).AddToClassList("k-ara");
                ui.Ipucu(p.yildiz.kok, () => Dil.F("çözdüğü {0} · kazandırdığı {1}", p.a.handledTotal, Ft(p.a.savedTotal)));
                ui.Ipucu(o, () => p.a.ShiftText + " · " + p.a.DaysText);
                return p;
            }

            void PersonelYenile(Personel p, SupportAgent a)
            {
                p.a = a;
                var clock = GameClock.I;
                p.yuz.Ayarla(a.name, 2, CompanyProfile.Primary);
                U.Metin(p.ad, a.name);
                p.yildiz.Ayarla(Stars(a.skill, 0.5f, 1f));
                bool nobet = a.IsOnDuty(clock);
                p.serit.Ayarla(h => a.WorksShiftAt(clock.DayOfWeek, h), clock.Hour + clock.Minute / 60f, K.Bos);
                U.Metin(p.saat, a.ShiftText);
                U.Metin(p.durum, nobet ? Dil.L("vardiyada") : Dil.F("{0} çözdü", a.handledTotal));
                K.Ton(p.durum, nobet ? "k-iyi" : "k-soluk");
                U.Metin(p.maas, Dil.F("{0}/ay", Ft(a.monthlySalary)));
            }

            // ------------------------------------------------------------------ destek başvuruları

            Aday AdayKur(System.Action<Aday> tik)
            {
                var k = new Aday();
                k.kok = U.Tikla(K.Kart(null, "kd-aday", "tiklanir"), () => tik(k));
                k.yuz = K.Portre(k.kok, 47f);
                var g = K.Kolon(k.kok, "k-esnek", "kd-aday-ad");
                k.ad = K.Yazi(g, "", "k-orta", "k-tek");
                k.yildiz = K.Yildiz(g, 18f);
                k.maas = K.Yazi(k.kok, "", "k-sabit");
                ui.Ipucu(k.kok, () => k.c != null && !string.IsNullOrEmpty(k.c.note) ? "\"" + k.c.note + "\"" : null);
                return k;
            }

            static void AdayYaz(Aday k, string ad, float yetenek, long maas, bool sec)
            {
                k.yuz.Ayarla(ad, 2);
                U.Metin(k.ad, ad);
                k.yildiz.Ayarla(Stars(yetenek, 0.5f, 1f));
                U.Metin(k.maas, Dil.F("{0}/ay", Ft(maas)));
                U.Sinif(k.kok, "secili", sec);
            }

            void BasvuruKur(VisualElement sag)
            {
                basvuru = K.Kolon(sag, "kb2-genel");
                var b = K.Sira(basvuru, "kd-bas");
                K.Yazi(b, Dil.L("Başvurular"), "k-orta", "k-tek");
                K.Soru(b, () => Dil.F("Destek personeli maaşlıdır ve sabit vardiyada çalışır. Her başvuru {0} gün geçerli; ", SupportManager.CandidateValidDays) +
                                Dil.L("reddedilen ya da süresi dolanın yerine ertesi gün yenisi gelir."));
                K.Bosluk(b);
                sureYazi = K.Yazi(b, "", "k-vur", "k-sabit");
                adaylar = new U.Liste<SupportCandidate, SupportCandidate, Aday>(K.Kolon(basvuru), c => c, _ => AdayKur(k => { secili = k.c; Yenile(); }), k => k.kok,
                    (k, c) => { k.c = c; AdayYaz(k, c.name, c.skill, c.monthlySalary, c == secili); });
                bos = K.Yazi(basvuru, Dil.L("Şu an destek başvurusu yok; ertesi gün yenisi gelir."), "k-soluk", "k-sar", "kd-bos");
                form = K.Kolon(basvuru, "kb2-genel");
                K.Cizgi(form);
                soru = K.Yazi(form, "", "k-tek");
                vardiya = K.Secenek(form, new[] { Dil.L("Sabah"), Dil.L("Öğle"), Dil.L("Gece") }, () => secili != null ? (int)secili.chosenShift : 0,
                                    v => { if (secili != null) secili.chosenShift = (SupportShift)v; Yenile(); });
                vardiya.kok.AddToClassList("kd-secenek");
                gun = K.Secenek(form, new[] { Dil.L("Pzt–Cum"), Dil.L("Çar–Paz") }, () => secili != null && secili.chosenDays == WorkDays.CarPaz ? 1 : 0,
                                v => { if (secili != null) secili.chosenDays = v == 0 ? WorkDays.PztCum : WorkDays.CarPaz; Yenile(); });
                gun.kok.AddToClassList("kd-secenek");
                etki = K.Yazi(form, "", "k-iyi", "k-tek", "k-alt-ara");
                ui.Ipucu(etki, () => secili == null ? null : Dil.F("aylık maaşlar {0} olur", Ft(ui.TotalPayroll + secili.monthlySalary)));
                var d = alAlt = K.Sira(K.Altlik(sag), "kd-dugmeler");
                al = K.Al(d, IseAl, true);
                al.kok.AddToClassList("k-esnek");
                K.Dugme(d, Dil.L("Reddet"), () => { if (secili != null) SupportManager.I.Reject(secili); Yenile(); }, "k-byk", "kd-red");
            }

            void IseAl()
            {
                var c = secili;
                if (c == null) return;
                ui.AskConfirm(Dil.L("Destek personelini işe al"),
                    Dil.F("{0} {1}/ay maaşla, {2} vardiyasında ", c.name, Ft(c.monthlySalary), SupportManager.ShiftLabel(c.chosenShift)) +
                    Dil.F("{0} çalışmak üzere işe alınsın mı? ", c.chosenDays == WorkDays.PztCum ? Dil.L("Pazartesi–Cuma") : Dil.L("Çarşamba–Pazar")) +
                    Dil.F("Aylık toplam maaşın {0} olur.", Ft(ui.TotalPayroll + c.monthlySalary)),
                    Dil.L("Evet, işe al"), () => { SupportManager.I.Hire(c); ui.UiSekmeyiYenile(); });
            }

            // ------------------------------------------------------------------ operasyon sorumlusu

            void OpsKur(VisualElement sag)
            {
                opsPanel = K.Kolon(sag, "kb2-genel");
                var b = K.Sira(opsPanel, "kd-bas");
                K.Yazi(b, Dil.L("Operasyon sorumlusu"), "k-orta", "k-tek", "k-esnek");
                opsSure = K.Yazi(b, "", "k-vur", "k-sabit", "k-ara");

                opsMudur = K.Kolon(opsPanel, "kb2-genel");
                opsMudurAd = K.Yazi(opsMudur, "", "k-orta", "k-tek");
                var s = K.Sayilar(opsMudur);
                s.AddToClassList("k-alt-ara");
                oYetenek = K.BuyukSayi(s, Dil.L("yetenek"));
                oIkna = K.BuyukSayi(s, Dil.L("ikna"));
                oGuven = K.BuyukSayi(s, Dil.L("ertelemez"));
                ui.Ipucu(oIkna.kok, Dil.L("kabul ihtimali"));
                K.Cizgi(opsMudur);
                opsOzet = K.Yazi(opsMudur, "", "k-soluk", "k-sar");
                K.Bosluk(opsMudur);
                K.Dugme(opsMudur, Dil.L("İşten çıkar"), () =>
                {
                    var o = OperationsManager.I;
                    if (o == null || !o.HasManager) return;
                    ui.AskConfirm(Dil.L("Operasyon sorumlusunu çıkar"),
                        Dil.F("{0} işten çıkarılsın mı? Bu ay çalıştığı günlerin maaşı ({1}) hemen ödenir; ", o.Manager.name, Ft(o.AccruedThisMonth)) +
                        Dil.L("eksik ekipman teklifleri ve çanta işleri yine sana kalır."), Dil.L("Evet, işten çıkar"), () => { o.Fire(); ui.UiSekmeyiYenile(); });
                });

                opsForm = K.Kolon(opsPanel, "kb2-genel");
                opsAdaylar = new U.Liste<OpsPerson, OpsPerson, Aday>(K.Kolon(opsForm), c => c, _ => AdayKur(k => { opsSec = k.o; Yenile(); }), k => k.kok,
                    (k, c) => { k.o = c; AdayYaz(k, c.name, c.skill, c.monthlySalary, c == opsSec); });
                opsBos = K.Yazi(opsForm, Dil.L("Şu an başvuru yok; yenisi gelecek."), "k-soluk", "k-sar", "kd-bos");
                opsNot = K.Yazi(opsForm, "", "k-soluk", "k-sar", "k-alt-ara");
                var d = K.Sira(K.Altlik(sag), "kd-dugmeler");
                opsAl = K.Al(d, OpsIseAl, true);
                opsAl.kok.AddToClassList("k-esnek");
                K.Dugme(d, Dil.L("Reddet"), () => { if (opsSec != null) OperationsManager.I.Reject(opsSec); Yenile(); }, "k-byk", "kd-red");
            }

            void OpsIseAl()
            {
                var c = opsSec;
                if (c == null) return;
                ui.AskConfirm(Dil.L("Operasyon sorumlusunu işe al"),
                    Dil.F("{0} {1}/ay maaşla işe alınsın mı? Maaş ay başında, çalıştığı gün kadar ödenir. ", c.name, Ft(c.monthlySalary)) +
                    Dil.F("Aylık toplam maaşın {0} olur.", Ft(ui.TotalPayroll + c.monthlySalary)),
                    Dil.L("Evet, işe al"), () => { OperationsManager.I.Hire(c); ui.UiSekmeyiYenile(); });
            }

            // ------------------------------------------------------------------ Kurallar

            static readonly int[] sormaDegerleri = { 0, 10, 30, 60 };

            void Kurallar()
            {
                var o = OperationsManager.I;
                if (o == null) return;
                Yazici y = null;
                K.KuralPenceresi(Dil.L("Operasyon kuralları"), ust =>
                {
                    var b = K.Sira(ust, "kb2-kimler");
                    K.Yazi(b, Dil.L("Hangi ekipmanları hatırlatsın?"), "k-orta");
                    K.Soru(b, () => Dil.L("Giyecekleri sadece mevsimi gelince ya da yaklaşınca sorar (ör. montu sonbahar ve kışın); arabalı kuryelere giyecek ve kask sormaz."));
                    VisualElement s = null;
                    for (int i = 0; i < GameData.Equipment.Length; i++)
                    {
                        if (i % 3 == 0) s = K.Sira(ust, "kd-gerecler");
                        var e = GameData.Equipment[i];
                        int n = (int)e.kind;
                        var k = K.Kart(s, "kd-gerec");
                        K.Simge(k, K.EkipmanSimgesi(e.kind), 30f);
                        K.Yazi(k, e.name, "k-tek", "k-esnek", "k-ara");
                        K.Anahtar(k, () => o.offerKinds[n], v => o.offerKinds[n] = v);
                    }
                    K.Cizgi(ust);
                    K.KuralAnahtari(ust, "canta", Dil.L("Yıpranan çantayı yenile"), Dil.F("{0}, şirket öder", Ft(GameData.Equip(EquipmentKind.TermalCanta).price)), null,
                                    () => o.replaceWornBags, v => o.replaceWornBags = v);
                    if (Sade.Hijyen)
                        K.KuralAnahtari(ust, "uyari", Dil.L("Kirli çantayı uyar"), Dil.L("ücretsiz, moral biraz düşer"), null, () => o.warnDirtyBags, v => o.warnDirtyBags = v);
                    K.KuralSatiri(ust, "kart", Dil.L("Yeni kuryeye ne zaman?"), Dil.L("kaç teslimattan sonra"), Dil.L("Yeni kuryeye ekipman ne zaman sorulsun:"),
                                  new[] { Dil.L("Hemen"), "10", "30", "60" }, () => System.Array.IndexOf(sormaDegerleri, o.minDeliveries), v => o.minDeliveries = sormaDegerleri[v]);
                    y = new Yazici(ui, ust);
                }, () =>
                {
                    if (y == null) return;
                    y.Basla();
                    y.Kaydirici(Dil.L("Aylık bütçe"), o.monthlyBudget, 0, 300000, Ft(o.monthlyBudget), v => o.monthlyBudget = Mathf.RoundToInt(v / 5000f) * 5000);
                    y.Yazi(Dil.F("Bu ay çanta yenilemeye harcanan: {0} / {1}", Ft(o.spentThisMonth), Ft(o.monthlyBudget)), o.BudgetLeft == 0 ? "kucuk uyari-renk" : "kucuk soluk");
                    y.Bitir();
                });
            }

            // ------------------------------------------------------------------ yenileme

            public override void Acildi() { opsSecili = false; }

            public override void Yenile()
            {
                var sm = SupportManager.I;
                var clock = GameClock.I;
                var eco = EconomyManager.I;
                if (sm == null || clock == null || eco == null) return;
                bool risk = sm.AccruedThisMonth > 0 && sm.AccruedThisMonth > eco.FreeCash;
                uyari.Ayarla(risk ? Dil.L("Ay sonu maaşına kasa yetmiyor") : null, Dil.L("Bak"), ParayaGit);
                int saat = sm.CoveredHours(clock.DayOfWeek);
                U.Metin(kapsamaSayi, Dil.F("{0} / 24 saat", saat));
                K.Ton(kapsamaSayi, saat >= 16 ? "k-iyi" : saat < 8 ? "k-kotu" : null);
                kapsama.Ayarla(h => sm.CoveredAt(clock.DayOfWeek, h), clock.Hour + clock.Minute / 60f);
                ekip.Esitle(sm.Agents);
                U.Goster(ekipBos, sm.Agents.Count == 0);
                maas.Ayarla(Ft(sm.MonthlyPayroll));
                cozulen.Ayarla(sm.handledThisMonth.ToString());
                long k = 0;
                foreach (var a in sm.Agents) k += a.savedTotal;
                kazanc.Ayarla(Ft(k), k > 0 ? "k-iyi" : null);

                var o = OperationsManager.I;
                U.Goster(ops.kok, o != null);
                if (o == null) opsSecili = false;
                else
                {
                    U.Metin(ops.ad, o.HasManager ? o.Manager.name : Dil.L("Operasyon sorumlusu"));
                    U.Metin(ops.alt, o.HasManager ? Dil.L("Operasyon sorumlusu") + " · " + Dil.F("{0}/ay", Ft(o.Manager.monthlySalary)) : Dil.L("ekipmanı senin yerine hatırlatır"));
                    ops.Soluk = !o.HasManager && !opsSecili;
                    ops.Secili = opsSecili;
                    U.Goster(opsDg, !o.HasManager);
                    U.Metin(opsDg, opsSecili ? Dil.L("Geri") : Dil.F("{0} aday", o.Candidates.Count));
                }
                U.Goster(basvuru, !opsSecili);
                U.Goster(opsPanel, opsSecili);
                if (opsSecili) { U.Goster(alAlt, false); OpsYenile(o); }
                else { U.Goster(opsAl.kok.parent, false); BasvuruYenile(sm, eco); U.Goster(alAlt, secili != null); }
            }

            static string KalanSaat(float bitis) =>
                bitis <= 0f ? "" : Dil.F("{0:0} saat kaldı", Mathf.Max(0f, (bitis - GameClock.I.TotalMinutes) / 60f));

            void ParayaGit() { ui.financePage = 0; ui.SekmeyeGit(Tab.Finans); }

            void BasvuruYenile(SupportManager sm, EconomyManager eco)
            {
                if (secili == null || !sm.Candidates.Contains(secili)) secili = sm.Candidates.Count > 0 ? sm.Candidates[0] : null;
                adaylar.Esitle(sm.Candidates);
                U.Goster(bos, sm.Candidates.Count == 0);
                U.Goster(form, secili != null);
                U.Metin(sureYazi, secili != null ? KalanSaat(secili.expiresAt) : "");
                if (secili == null) return;
                var c = secili;
                int b = c.name.IndexOf(' ');
                U.Metin(soru, Dil.F("{0} ne zaman çalışsın?", b > 0 ? c.name.Substring(0, b) : c.name));
                vardiya.Yenile();
                gun.Yenile();
                long sonra = ui.TotalPayroll + c.monthlySalary;
                U.Metin(etki, SupportManager.ShiftLabel(c.chosenShift));
                K.Ton(etki, sonra > eco.FreeCash ? "k-vur" : "k-iyi");
                al.Ayarla(Dil.L("İşe al") + " · " + Dil.F("{0}/ay", Ft(c.monthlySalary)), K.AlDurum.Alinir);
            }

            void OpsYenile(OperationsManager o)
            {
                U.Goster(opsMudur, o.HasManager);
                U.Goster(opsForm, !o.HasManager);
                if (o.HasManager) U.Goster(opsAl.kok.parent, false);
                if (o.HasManager)
                {
                    var m = o.Manager;
                    U.Metin(opsSure, Dil.F("{0}/ay", Ft(m.monthlySalary)));
                    U.Metin(opsMudurAd, m.name);
                    oYetenek.Ayarla($"%{m.skill * 100f:0}");
                    oIkna.Ayarla($"+%{o.Persuasion * 100f:0}");
                    oGuven.Ayarla($"%{o.Reliability * 100f:0}");
                    U.Metin(opsOzet, Dil.F("Bu ay birikmiş maaş {0} (ay başında ödenir)", Ft(o.AccruedThisMonth)) + (o.Discount > 0f ? "\n" + Dil.L("toplu alım −%10") : "") +
                                     (!string.IsNullOrEmpty(o.lastPassSummary) ? "\n" + Dil.L("Son sabah turu: ") + o.lastPassSummary : ""));
                    return;
                }
                if (opsSec == null || !o.Candidates.Contains(opsSec)) opsSec = o.Candidates.Count > 0 ? o.Candidates[0] : null;
                opsAdaylar.Esitle(o.Candidates);
                U.Goster(opsBos, opsSec == null);
                U.Goster(opsNot, opsSec != null);
                U.Goster(opsAl.kok.parent, opsSec != null);
                U.Metin(opsSure, opsSec != null ? KalanSaat(opsSec.expiresAt) : "");
                if (opsSec == null) return;
                long sonra = ui.TotalPayroll + opsSec.monthlySalary;
                U.Metin(opsNot, (string.IsNullOrEmpty(opsSec.note) ? "" : "\"" + opsSec.note + "\"\n") + Dil.F("aylık maaşlar {0} olur", Ft(sonra)));
                opsAl.Ayarla(Dil.L("İşe al") + " · " + Dil.F("{0}/ay", Ft(opsSec.monthlySalary)), K.AlDurum.Alinir);
            }
        }
    }
}
