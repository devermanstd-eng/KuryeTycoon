using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Destek penceresi (UI Toolkit, Yazıcı ile; eski IMGUI DrawSupport + DrawOperations yerine).
    /// Üstte sayı kutuları (bugünkü kapsama, vardiyadaki kişi, aylık maaş, bu ay çözülen), 24 saatlik kapsama şeridi;
    /// destek ekibi, başvurular (vardiya ve gün seçimiyle), operasyon sorumlusu ve onun kuralları.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Yetenek yıldızları (zengin metin): dolu sarı, boş soluk.</summary>
        static string YildizYazi(int n)
        {
            n = Mathf.Clamp(n, 0, 5);
            return $"<color=#FFC94D>{new string('★', n)}</color><color=#FFFFFF33>{new string('★', 5 - n)}</color>";
        }

        static readonly string[] VardiyaAdlari = { SupportManager.ShiftLabel((SupportShift)0), SupportManager.ShiftLabel((SupportShift)1), SupportManager.ShiftLabel((SupportShift)2) };
        static string[] _GunAdlari_d; static int _GunAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] GunAdlari => Dil.Kur(ref _GunAdlari_d, ref _GunAdlari_s, () => new string[] { Dil.L("Pazartesi–Cuma"), Dil.L("Çarşamba–Pazar") });

        /// <summary>Destek başvuruları (Destek ve Kayıtlar pencereleri ortak).</summary>
        void UiDestekAdaylari(Yazici y)
        {
            var sm = SupportManager.I;
            var eco = EconomyManager.I;
            if (sm == null || eco == null) return;
            y.Bolum(Dil.F("Destek başvuruları ({0})", sm.Candidates.Count),
                    Dil.F("Destek personeli maaşlıdır ve sabit vardiyada çalışır. Her başvuru {0} gün geçerli; ", SupportManager.CandidateValidDays) +
                    Dil.L("reddedilen ya da süresi dolanın yerine ertesi gün yenisi gelir."));
            if (sm.Candidates.Count == 0) y.Kucuk(Dil.L("Şu an destek başvurusu yok; ertesi gün yenisi gelir."));
            foreach (var cand in sm.Candidates)
            {
                var c = cand;
                long sonra = TotalPayroll + c.monthlySalary;
                y.KartBasla();
                y.Tablo(new[] { $"<b>{c.name}</b>", Dil.F("{0}/ay", Ft(c.monthlySalary)) });
                if (!string.IsNullOrEmpty(c.note)) y.Not($"\"{c.note}\"");
                y.Yazi(Dil.F("Yetenek {0} · işe alırsan aylık maaşlar {1}", YildizYazi(Stars(c.skill, 0.5f, 1f)), Ft(sonra)),
                       sonra > eco.FreeCash ? "kucuk uyari-renk" : "kucuk");
                y.Secim(VardiyaAdlari, (int)c.chosenShift, v => c.chosenShift = (SupportShift)v);
                y.Secim(GunAdlari, c.chosenDays == WorkDays.PztCum ? 0 : 1, v => c.chosenDays = v == 0 ? WorkDays.PztCum : WorkDays.CarPaz);
                y.Kucuk(ExpiryText(c.expiresAt));
                y.SatirBasla();
                y.Dugme(Dil.F("İşe al ({0}, {1})", SupportManager.ShiftLabel(c.chosenShift), (c.chosenDays == WorkDays.PztCum ? Dil.L("Pzt–Cum") : Dil.L("Çar–Paz"))), () => AskConfirm(
                    Dil.L("Destek personelini işe al"),
                    Dil.F("{0} {1}/ay maaşla, {2} vardiyasında ", c.name, Ft(c.monthlySalary), SupportManager.ShiftLabel(c.chosenShift)) +
                    Dil.F("{0} çalışmak üzere işe alınsın mı? ", (c.chosenDays == WorkDays.PztCum ? Dil.L("Pazartesi–Cuma") : Dil.L("Çarşamba–Pazar"))) +
                    Dil.F("Aylık toplam maaşın {0} olur.", Ft(TotalPayroll + c.monthlySalary)),
                    Dil.L("Evet, işe al"), () => sm.Hire(c)), true, "vurgu");
                y.Dugme(Dil.L("Reddet"), () => sm.Reject(c), true, "kucuk-dg");
                y.SatirBitir();
                y.KartBitir();
            }
        }

        class UiDestek : UiSekme
        {
            Yazici y;
            readonly List<string> ekipmanAdlari = new List<string>();
            static string[] _SormaAdlari_d; static int _SormaAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
            static string[] SormaAdlari => Dil.Kur(ref _SormaAdlari_d, ref _SormaAdlari_s, () => new string[] { Dil.L("Hemen"), Dil.L("10 teslimattan sonra"), Dil.L("30 teslimattan sonra"), Dil.L("60 teslimattan sonra") });
            static readonly int[] SormaDegerleri = { 0, 10, 30, 60 };

            protected override void Kur() { y = new Yazici(ui, kok); }

            public override void Yenile()
            {
                var sm = SupportManager.I;
                var clock = GameClock.I;
                var eco = EconomyManager.I;
                if (sm == null || clock == null || eco == null) return;
                y.Basla();

                y.Yazi(Dil.L("Maaşlı destek ekibi vardiyasında şikayetleri senin yerine çözer. Vardiyada kimse yoksa kararlar sana kalır."));
                y.Yardim(Dil.L("Sabit vardiyada, haftada 5 gün çalışırlar. Eksik ürün/hasarlı sipariş şikayetlerini pazarlıkla çözerler (sana kart gelmez), ") +
                         Dil.L("kurye bulunamayan siparişlerde müşteriyi arayıp ek süre alırlar, yanlış adreste müşteriyi arayıp doğru adresi bulurlar."));

                int kapsama = sm.CoveredHours(clock.DayOfWeek);
                var nobetci = sm.OnDutyAgent();
                y.KutularBasla();
                y.Kutu(Dil.L("Bugün kapsama"), Dil.F("{0}/24 saat", kapsama), null, kapsama >= 16 ? U.Iyi : kapsama >= 8 ? (Color?)null : U.Uyari);
                y.Kutu(Dil.L("Şu an"), nobetci != null ? nobetci.name.Split(' ')[0] : Dil.L("kimse yok"), nobetci != null ? Dil.L("vardiyada") : Dil.L("kararlar sana"),
                       nobetci != null ? U.Iyi : U.Uyari);
                y.Kutu(Dil.L("Aylık maaş"), Ft(sm.MonthlyPayroll), Dil.F("bu ay birikmiş {0}", Ft(sm.AccruedThisMonth)), null, Dil.L("Ay sonunda ödenir."));
                y.Kutu(Dil.L("Bu ay çözülen"), sm.handledThisMonth.ToString(), Dil.L("şikayet"));
                y.KutularBitir();
                y.Ozel("kapsama", () => new SaatCizelgesi()).Ayarla(h => sm.CoveredAt(clock.DayOfWeek, h), clock.Hour);
                if (sm.AccruedThisMonth > 0 && sm.AccruedThisMonth > eco.FreeCash)
                    y.Uyari(Dil.F("Ay sonu maaşı ({0}) serbest kasandan ({1}) fazla, aynı günlerde kurye ödemeleri de var: iflas riski!", Ft(sm.AccruedThisMonth), Ft(eco.FreeCash)));

                // Ekip
                y.Bolum(Dil.F("Destek ekibi ({0})", sm.Agents.Count));
                if (sm.Agents.Count == 0) y.Kucuk(Dil.L("Henüz destek personelin yok. Aşağıdaki başvurulardan birini işe al."));
                foreach (var a in sm.Agents)
                {
                    bool nobette = a.IsOnDuty(clock);
                    y.KartBasla();
                    y.Tablo(new[] { $"<b>{a.name}</b>", nobette ? "vardiyada" : Dil.L("dışarıda") }, false, nobette ? U.Iyi : U.Soluk,
                            new Color?[] { null, nobette ? U.Iyi : U.Soluk });
                    y.Kucuk(Dil.F("{0} · {1} · {2}/ay", a.ShiftText, a.DaysText, Ft(a.monthlySalary)));
                    y.Yazi(Dil.F("Yetenek {0} · çözdüğü {1} · kazandırdığı {2}", YildizYazi(Stars(a.skill, 0.5f, 1f)), a.handledTotal, Ft(a.savedTotal)), "kucuk");
                    y.Yardim(Dil.L("Yetenekli personel şikayetleri daha ucuza kapatır (iade değerinin %30'u ile %60'ı arası)."));
                    var agent = a;
                    y.Dugme(Dil.L("İşten çıkar"), () => ui.AskConfirm(Dil.L("Destek personelini çıkar"),
                        Dil.F("{0} işten çıkarılsın mı? Bu ay çalıştığı günlerin maaşı ({1}) hemen ödenir. ", agent.name, Ft(SupportManager.ProratedSalary(agent))) +
                        Dil.L("Vardiyası boş kalır."), Dil.L("Evet, işten çıkar"), () => sm.Fire(agent)), true, "kucuk-dg tehlike");
                    y.KartBitir();
                }

                ui.UiDestekAdaylari(y);
                Operasyon(eco);
                y.Bitir();
            }

            void Operasyon(EconomyManager eco)
            {
                var ops = OperationsManager.I;
                if (ops == null) return;
                y.Bolum(Dil.L("Operasyon sorumlusu"),
                        Dil.L("Maaşlı tek kişi. Her sabah 09:00'da eksik ve işine yarayacak ekipmanı kuryelere hatırlatır (kuryeler depozitoyla alır), ") +
                        Dil.L("yıpranan çantaları yeniler (bütçeden) ve gün içinde çantası kirlenen kuryeleri uyarır. Yetenekli sorumlu işleri ertelemez. ") +
                        Dil.L("Ne yaptığı gün sonu raporunda yazar. Az kuryen varken maaşına değmeyebilir."));
                if (ops.HasManager)
                {
                    var m = ops.Manager;
                    y.KartBasla();
                    y.Tablo(new[] { $"<b>{m.name}</b>", Dil.F("{0}/ay", Ft(m.monthlySalary)) });
                    y.KutularBasla();
                    y.Kutu(Dil.L("Yetenek"), $"%{m.skill * 100f:0}");
                    y.Kutu(Dil.L("İkna"), $"+%{ops.Persuasion * 100f:0}", Dil.L("kabul ihtimali"));
                    y.Kutu(Dil.L("Ertelemez"), $"%{ops.Reliability * 100f:0}", ops.Discount > 0f ? Dil.L("toplu alım −%10") : null);
                    y.KutularBitir();
                    y.Kucuk(Dil.F("Bu ay birikmiş maaş {0} (ay başında ödenir)", Ft(ops.AccruedThisMonth)));
                    if (!string.IsNullOrEmpty(ops.lastPassSummary)) y.Kucuk(Dil.L("Son sabah turu: ") + ops.lastPassSummary);
                    y.Dugme(Dil.L("İşten çıkar"), () => ui.AskConfirm(Dil.L("Operasyon sorumlusunu çıkar"),
                        Dil.F("{0} işten çıkarılsın mı? Bu ay çalıştığı günlerin maaşı ({1}) hemen ödenir; ", m.name, Ft(ops.AccruedThisMonth)) +
                        Dil.L("eksik ekipman teklifleri ve çanta işleri yine sana kalır."),
                        Dil.L("Evet, işten çıkar"), () => ops.Fire()), true, "kucuk-dg tehlike");
                    y.KartBitir();
                }
                else
                {
                    if (ops.Candidates.Count == 0) y.Kucuk(Dil.L("Şu an başvuru yok; yenisi gelecek."));
                    foreach (var cand in ops.Candidates)
                    {
                        var c = cand;
                        long sonra = ui.TotalPayroll + c.monthlySalary;
                        y.KartBasla();
                        y.Tablo(new[] { $"<b>{c.name}</b>", Dil.F("{0}/ay", Ft(c.monthlySalary)) });
                        if (!string.IsNullOrEmpty(c.note)) y.Not($"\"{c.note}\"");
                        y.Cubuk(Dil.L("Yetenek"), c.skill, new Color(0.4f, 0.75f, 1f), $"%{c.skill * 100f:0}");
                        y.Yazi(Dil.F("İşe alırsan aylık maaşlar {0} · serbest kasan {1}", Ft(sonra), Ft(eco.FreeCash)), sonra > eco.FreeCash ? "kucuk uyari-renk" : "kucuk soluk");
                        y.Kucuk(ExpiryText(c.expiresAt));
                        y.SatirBasla();
                        y.Dugme(Dil.L("İşe al"), () => ui.AskConfirm(Dil.L("Operasyon sorumlusunu işe al"),
                            Dil.F("{0} {1}/ay maaşla işe alınsın mı? Maaş ay başında, çalıştığı gün kadar ödenir. ", c.name, Ft(c.monthlySalary)) +
                            Dil.F("Aylık toplam maaşın {0} olur.", Ft(ui.TotalPayroll + c.monthlySalary)),
                            Dil.L("Evet, işe al"), () => ops.Hire(c)), true, "vurgu");
                        y.Dugme(Dil.L("Reddet"), () => ops.Reject(c), true, "kucuk-dg");
                        y.SatirBitir();
                        y.KartBitir();
                    }
                }

                // Kurallar (işe almadan önce de ayarlanabilir)
                y.Bolum(Dil.L("Kurallar"), Dil.L("Giyecekleri sadece mevsimi gelince ya da yaklaşınca sorar (ör. montu sonbahar ve kışın); arabalı kuryelere giyecek ve kask sormaz."));
                y.Kucuk(Dil.L("Hangi ekipmanları teklif etsin:"));
                ekipmanAdlari.Clear();
                foreach (var e in GameData.Equipment) ekipmanAdlari.Add(e.name);
                y.CokluSecim(ekipmanAdlari, i => ops.offerKinds[(int)GameData.Equipment[i].kind],
                             i => { int ki = (int)GameData.Equipment[i].kind; ops.offerKinds[ki] = !ops.offerKinds[ki]; });
                y.Onay(Dil.F("Yıpranan çantayı yenile ({0}, şirket öder)", Ft(GameData.Equip(EquipmentKind.TermalCanta).price)), ops.replaceWornBags, v => ops.replaceWornBags = v);
                if (Sade.Hijyen) y.Onay(Dil.L("Çantası kirlenen kuryeyi uyar (ücretsiz, moral biraz düşer)"), ops.warnDirtyBags, v => ops.warnDirtyBags = v);
                y.Kucuk(Dil.L("Yeni kuryeye ekipman ne zaman sorulsun:"));
                y.Secim(SormaAdlari, System.Array.IndexOf(SormaDegerleri, ops.minDeliveries), v => ops.minDeliveries = SormaDegerleri[v], true);
                y.Kaydirici(Dil.L("Aylık bütçe"), ops.monthlyBudget, 0, 300000, Ft(ops.monthlyBudget), v => ops.monthlyBudget = Mathf.RoundToInt(v / 5000f) * 5000);
                y.Yazi(Dil.F("Bu ay çanta yenilemeye harcanan: {0} / {1}", Ft(ops.spentThisMonth), Ft(ops.monthlyBudget)), ops.BudgetLeft == 0 ? "kucuk uyari-renk" : "kucuk soluk");
            }
        }
    }
}
