using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurye telefonunda aktif görev ekranı (UI Toolkit; eski IMGUI PhoneTask.cs yerine), gerçek kurye uygulaması gibi:
    ///  • Teslim alma: "Teslim alınacak yer", dükkan adı ve adresi; "Siparişi al" kartları (#numara, müşterinin kısa adı,
    ///    sipariş içeriği). Kartın okuna basınca "Teslimatta sorun mu var?": Gecikme bildir · Destek.
    ///    Altta "Bu teslimatı iptal et" (onaylı) ve "Destekle iletişime geç".
    ///  • Teslimat: "Teslim edilecek kişi", müşteri ve adres; Bilgi sekmesi (kapı kodu, zil/interkom, kat, daire, notlar ve
    ///    Çevir, nakit, temassız teslimat uyarısı), Ürünler sekmesi (ürünler, teslimat zaman çizelgesi, çevrimdışı saatini
    ///    ayarla, önceki görev).
    ///  • Altta sabit durum hapı (Dükkana gidiyor / Siparişleri al / Sipariş teslim ediliyor): UiTelefon.cs çizer, yazısı burada.
    /// Düğmeler gerçekten çalışır: gecikme bildirmek söz verilen süreyi uzatır, destek dükkanı hızlandırır ya da adres
    /// sorununu hemen çözmeye çalışır, iptal siparişi başka kuryeye verir, çevrimdışı saati kuryeyi o saatte eve gönderir.
    /// </summary>
    public partial class GameUI
    {
        int phoneTaskTab;                                   // 0 Bilgi, 1 Ürünler
        readonly HashSet<int> phoneExpanded = new HashSet<int>();
        readonly HashSet<int> phoneTranslated = new HashSet<int>();
        bool phoneOfflineEdit;
        int phoneConfirmCancel = -1;

        static readonly Color PWarnBg = new Color(0.25f, 0.16f, 0.08f);
        static readonly Color PWarnText = new Color(1f, 0.65f, 0.35f);
        static readonly Color PCancelBg = new Color(0.32f, 0.08f, 0.06f);
        static readonly Color PLate = new Color(1f, 0.74f, 0.48f);
        static readonly Color PLateText = new Color(0.08f, 0.06f, 0.04f);
        static string[] _GorevSekmeleri_d; static int _GorevSekmeleri_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] GorevSekmeleri => Dil.Kur(ref _GorevSekmeleri_d, ref _GorevSekmeleri_s, () => new string[] { Dil.L("Bilgi"), Dil.L("Ürünler") });

        static string Hm(float totalMinutes)
        {
            int m = Mathf.Max(0, Mathf.RoundToInt(totalMinutes));
            return $"{(m / 60) % 24:00}:{m % 60:00}";
        }

        static string ShopAddress(Shop s) => $"{Addresses.StreetOf(s.door)} {Addresses.Number(s.tile, s.door)}, {Marka.PostaKodu} {Marka.SehirAdi}";
        static string CustomerAddress(Order o) => $"{o.street} {o.number}" + (o.blocks > 1 ? Dil.F(" {0} Blok", o.block) : "") + $", {Marka.PostaKodu} {Marka.SehirAdi}";

        static bool InPickupPhase(Courier c) =>
            c.State == CourierState.DukkanaGidiyor || c.State == CourierState.Bekliyor;

        // ====================================================================== görev ekranı

        void HomeTaskApp(Yazici y, Courier c)
        {
            var cur = c.CurrentOrder;
            if (cur == null)
            {
                // Sipariş arası (bir sonrakine geçiyor)
                y.Yazi(Dil.L("Sıradaki görev hazırlanıyor"), "tel-baslik");
                float now = GameClock.I.TotalMinutes;
                foreach (var o in c.CarryingList) OrderCard(y, o, c, true, now);
                foreach (var o in c.ToPickList) OrderCard(y, o, c, false, now);
                return;
            }
            if (InPickupPhase(c)) PickupView(y, c, cur);
            else DropoffView(y, c, cur);
        }

        // ---------------------------------------------------------------------- teslim alma

        void PickupView(Yazici y, Courier c, Order cur)
        {
            y.Yazi(Dil.L("Teslim alınacak yer"), "tel-kalin14");
            y.Yazi(cur.shop.Name, "tel-buyuk", PAccent);
            y.Yazi(ShopAddress(cur.shop));
            TelCizgi(y);

            y.Yazi(Dil.L("Siparişi al"), "tel-baslik");
            y.Bosluk(4);
            // Bu dükkandan alınacak bütün siparişler (toplu siparişte birden fazla)
            foreach (var o in c.ToPickList)
                if (o.shop == cur.shop) CollectCard(y, c, o);

            y.Bosluk(6);
            TelCizgi(y);
            y.Yazi(Dil.L("Teslimatta sorun mu var?"), "tel-baslik");
            y.Bosluk(6);
            var siparis = cur;
            if (phoneConfirmCancel == cur.id)
            {
                y.Yazi(Dil.F("#{0} iptal edilsin mi? Sipariş başka kuryeye verilir; müşteri biraz daha bekler.", cur.id), "tel-soluk");
                y.SatirBasla();
                TelDugme(y, Dil.L("Evet, iptal et"), () => { c.CancelTask(siparis); phoneConfirmCancel = -1; }, PCancelBg, PRed, true, "genis");
                TelDugme(y, Dil.L("Vazgeç"), () => phoneConfirmCancel = -1, PCard, Color.white, true, "genis");
                y.SatirBitir();
            }
            else TelDugme(y, Dil.L("Bu teslimatı iptal et"), () => phoneConfirmCancel = siparis.id, PCancelBg, PRed, true, "tel-dg-buyuk");
            y.Bosluk(4);
            TelBaglanti(y, Dil.L("Destekle iletişime geç"), () => SupportForPickup(c, siparis));
        }

        void CollectCard(Yazici y, Courier c, Order o)
        {
            y.KartBasla("tel-kart");
            y.Yazi($"#{o.id}", "tel-dev24");
            y.Yazi(o.ShortCustomerName);
            TelCizgi(y);
            y.Yazi(Dil.L("SİPARİŞ DETAYI"), "tel-kucuk");
            foreach (var it in o.items) y.Yazi($"{it.qty} x {it.name}", "tel-soluk");
            if (o.markedLate) y.Yazi(Dil.L("Gecikme bildirildi: müşteriye haber verildi (+10 dk)."), "tel-soluk", PLate);
            if (o.shopQueue && c.State == CourierState.Bekliyor && c.CurrentOrder == o)
                y.Yazi(Dil.F("Dükkanda sıra var · hazır olmasına ~{0:0} dk", Mathf.Max(1f, o.readyAt - GameClock.I.TotalMinutes)), "tel-soluk", PLate);

            bool open = phoneExpanded.Contains(o.id);
            var ord = o;
            if (open)
            {
                TelCizgi(y);
                y.Yazi(Dil.L("Teslimatta sorun mu var?"), "tel-kalin14");
                y.Bosluk(4);
                y.SatirBasla();
                TelDugme(y, o.markedLate ? Dil.L("Bildirildi") : Dil.L("Gecikme bildir"), () => MarkLate(c, ord), PLate, PLateText, !o.markedLate, "genis tel-dg-orta");
                TelBaglanti(y, Dil.L("Destek"), () => SupportForPickup(c, ord), "tel-baglanti-satir");
                y.SatirBitir();
            }
            TelCizgi(y);
            string status = c.CurrentOrder == o && c.State == CourierState.Bekliyor ? Dil.L("Hazırlanıyor") : Dil.L("Teslim alınacak");
            var alt = y.Ozel("topla-alt", () => new TelToplaAlt());
            int id = o.id;
            alt.tik = () => { if (!phoneExpanded.Remove(id)) phoneExpanded.Add(id); telKirli = true; };
            alt.Ayarla(status, open);
            y.KartBitir();
        }

        // ---------------------------------------------------------------------- teslimat

        void DropoffView(Yazici y, Courier c, Order cur)
        {
            y.Yazi(Dil.L("Teslim edilecek kişi"), "tel-kalin14");
            y.Yazi(cur.ShortCustomerName, "tel-buyuk", PGreen);
            y.Yazi(CustomerAddress(cur));
            y.Bosluk(8);

            // Bilgi | Ürünler
            var seg = y.Ozel("segment", () => new TelSegment());
            seg.sec = i => { phoneTaskTab = i; telKirli = true; };
            seg.Ayarla(GorevSekmeleri, phoneTaskTab);
            y.Bosluk(8);

            if (phoneTaskTab == 0) DropoffInfo(y, c, cur);
            else DropoffItems(y, c, cur);
        }

        void DropoffInfo(Yazici y, Courier c, Order o)
        {
            // Adres sorunu: hemen destek
            if (c.State == CourierState.AdresSorunu)
            {
                WarnBox(y, o.addressIssue == AddressIssue.YanlisAdres ? Dil.L("ADRES YANLIŞ İŞARETLENMİŞ") : Dil.L("MÜŞTERİ KAPIYI AÇMIYOR"),
                        o.addressIssue == AddressIssue.YanlisAdres ? Dil.L("Kurye binayı bulamıyor. Destek müşteriyi arayıp doğru adresi öğrenebilir.")
                                                                   : Dil.L("Kurye kapıda bekliyor. Destek müşteriyi arayabilir."));
                var ord = o;
                TelDugme(y, Dil.L("Desteği hemen ara"), () =>
                {
                    if (c.ContactSupportNow()) EventManager.I.Notify(Dil.F("{0} #{1} için desteği aradı.", c.ShortName, ord.id));
                }, PLate, PLateText, true, "tel-dg-orta");
                y.Bosluk(6);
            }

            y.Yazi(Dil.L("Adres detayları"), "tel-baslik");
            y.Bosluk(2);
            if (o.doorCode != null)
                DetailRow(y, Dil.L("Bina kapı kodu"), o.codeMissing ? Dil.L("Müşteri yazmamış · kapıda arayacak (+1,5 dk)") : o.doorCode, o.codeMissing ? PLate : (Color?)null);
            else DetailRow(y, Dil.L("Bina kapı kodu"), Dil.L("Yok (müstakil / küçük bina)"));
            DetailRow(y, Dil.L("Zil / İnterkom"), o.intercom);
            y.KutularBasla();
            y.Kutu(Dil.L("Kat"), Addresses.FloorText(o.floor) + (o.blocks > 1 ? Dil.F(" · {0} Blok", o.block) : ""));
            y.Kutu(Dil.L("Daire"), o.flat > 0 ? o.flat.ToString() : "—");
            y.KutularBitir();
            TelCizgi(y);
            y.Yazi(o.BuildingText, "tel-soluk", o.UsesStairs && o.floor >= 4 ? PLate : (Color?)null);

            if (!string.IsNullOrEmpty(o.customerNote))
            {
                TelCizgi(y);
                y.Yazi(Dil.L("Notlar"), "tel-baslik");
                bool tr = phoneTranslated.Contains(o.id);
                y.Yazi(tr && o.noteTranslation != "" ? o.noteTranslation : o.customerNote);
                if (o.noteTranslation != "")
                {
                    int id = o.id;
                    TelBaglanti(y, tr ? Dil.L("Orijinali göster") : Dil.L("Çevir"), () => { if (!phoneTranslated.Remove(id)) phoneTranslated.Add(id); }, "tel-baglanti-sol");
                }
            }

            if (o.cashPay)
            {
                TelCizgi(y);
                y.Yazi(Dil.L("Ödeme"), "tel-baslik");
                DetailRow(y, Dil.L("Nakit tahsil edilecek"), Ft(o.CashAmount), PLate);
                DetailRow(y, Dil.L("Müşteri verecek / para üstü"), $"{Ft(o.cashGiven)} / {Ft(o.CashChange)}");
            }

            y.Bosluk(6);
            y.Yazi(Dil.L("Sipariş detayı"), "tel-baslik");
            if (o.noContact) WarnBox(y, Dil.L("TEMASSIZ TESLİMAT"), Dil.L("Lütfen siparişi müşterinin kapısına bırak. Müşteri evde olmasa da teslim edilir."));
            float left = o.deadlineAt - GameClock.I.TotalMinutes;
            DetailRow(y, Dil.L("Söz verilen süre"), left >= 0 ? Dil.F("{0:0} dk kaldı · {1}", left, Hm(o.deadlineAt)) : Dil.F("{0:0} dk gecikmede", -left), left >= 0 ? (Color?)null : PRed);
            DetailRow(y, Dil.L("Kazanç"), Ft(o.courierPay + o.boostPay));
            if (!o.markedLate && left < 8f)
            {
                var ord = o;
                TelDugme(y, Dil.L("Gecikme bildir (+10 dk)"), () => MarkLate(c, ord), PLate, PLateText, true, "tel-dg-orta");
            }

            // Çantadaki diğer siparişler
            int others = 0;
            foreach (var x in c.CarryingList) if (x != o) others++;
            others += c.ToPickList.Count;
            if (others > 0)
            {
                TelCizgi(y);
                y.Yazi(Dil.L("Sıradaki siparişler"), "tel-baslik");
                float now = GameClock.I.TotalMinutes;
                foreach (var x in c.CarryingList) if (x != o) OrderCard(y, x, c, true, now);
                foreach (var x in c.ToPickList) OrderCard(y, x, c, false, now);
            }
        }

        void DropoffItems(Yazici y, Courier c, Order o)
        {
            y.Yazi(Dil.L("Ürünler"), "tel-baslik");
            y.Bosluk(2);
            foreach (var it in o.items) y.Yazi($"{it.qty} ×  {it.name}", "tel-kalin14");
            y.Yazi(Dil.F("{0} ürün · {1} · sepet {2}", o.ItemCount, GameData.KgText(o.weightKg), Ft(o.basket)), "tel-soluk");
            TelCizgi(y);

            // Zaman çizelgesi
            y.Yazi(Dil.L("Teslimat zaman çizelgesi"), "tel-baslik");
            y.Bosluk(4);
            float now = GameClock.I.TotalMinutes;
            bool picked = o.pickedAt > 0f;
            TimelineRow(y, picked ? Hm(o.pickedAt) : Hm(Mathf.Max(now, o.readyAt)), picked, PAccent, Dil.F("{0}'dan teslim alma", o.shop.Name));
            float eta = c.CurrentOrder == o ? now + EtaMinutes(c) + (c.State == CourierState.KataCikiyor ? c.DoorMinutesLeft : o.DoorMinutes(c.stamina, true)) : o.deadlineAt;
            TimelineRow(y, Hm(eta), false, PGreen, Dil.F("{0}'ya teslimat", o.ShortCustomerName));
            y.Bosluk(8);

            // Çevrimdışı saati
            if (c.plannedOfflineAt > 0f)
                y.Yazi(Dil.F("Planlanan çevrimdışı saati: {0}", Hm(c.plannedOfflineAt)), "tel-soluk", PLate);
            if (!phoneOfflineEdit)
                TelDugme(y, Dil.L("Çevrimdışı saatini ayarla"), () => phoneOfflineEdit = true, PCancelBg, PRed, true, "tel-dg-buyuk");
            else
            {
                y.Yazi(Dil.L("Ne zaman çevrimdışı olsun? Elindeki siparişleri her zaman bitirir."), "tel-soluk");
                y.SatirBasla();
                TelDugme(y, Dil.L("Bu görevden sonra"), () =>
                {
                    c.plannedOfflineAt = -1f; c.EndShiftEarly(Dil.L("Uygulamadan: bu görevden sonra çevrimdışı")); phoneOfflineEdit = false;
                    EventManager.I.Notify(Dil.F("{0} bu görevden sonra çevrimdışı olacak.", c.ShortName));
                }, PCard, Color.white, true, "genis tel-dg-kucuk");
                TelDugme(y, Dil.L("1 saat sonra"), () =>
                {
                    c.plannedOfflineAt = GameClock.I.TotalMinutes + 60f; phoneOfflineEdit = false;
                    EventManager.I.Notify(Dil.F("{0} {1}'da çevrimdışı olacak.", c.ShortName, Hm(c.plannedOfflineAt)));
                }, PCard, Color.white, true, "genis tel-dg-kucuk");
                y.SatirBitir();
                y.SatirBasla();
                TelDugme(y, Dil.L("2 saat sonra"), () =>
                {
                    c.plannedOfflineAt = GameClock.I.TotalMinutes + 120f; phoneOfflineEdit = false;
                    EventManager.I.Notify(Dil.F("{0} {1}'da çevrimdışı olacak.", c.ShortName, Hm(c.plannedOfflineAt)));
                }, PCard, Color.white, true, "genis tel-dg-kucuk");
                TelDugme(y, c.plannedOfflineAt > 0f ? Dil.L("Planı kaldır") : Dil.L("Vazgeç"), () => { c.plannedOfflineAt = -1f; phoneOfflineEdit = false; },
                         PCard, PDim, true, "genis tel-dg-kucuk");
                y.SatirBitir();
            }
            TelCizgi(y);

            y.Yazi(Dil.L("Hızlı bağlantılar"), "tel-baslik");
            var r = y.Ozel("menu-satir", () => new TelMenuSatir());
            r.tik = () => TelefonSayfa(PhoneScreen.PrevTask);
            r.Ayarla(null, Dil.L("Önceki görev"), null, Icons.Kind.Clock);
        }

        static void TimelineRow(Yazici y, string time, bool done, Color c, string text)
        {
            y.Ozel("zaman", () => new TelZaman()).Ayarla(time, done, c, text);
        }

        static void DetailRow(Yazici y, string k, string v, Color? vc = null, bool line = true)
        {
            y.Yazi(k, "tel-soluk");
            y.Yazi(v, "tel-deger", vc);
            if (line) TelCizgi(y);
        }

        static void WarnBox(Yazici y, string head, string text)
        {
            y.Ozel("uyari", () => new TelUyari()).Ayarla(head, text);
        }

        /// <summary>Alt paneldeki sabit durum hapının yazısı.</summary>
        static string TaskStatusText(Courier c)
        {
            var cur = c.CurrentOrder;
            if (cur == null) return Dil.L("Sıradaki görev");
            if (c.State == CourierState.DukkanaGidiyor) return Dil.F("Dükkana gidiyor · {0:0} dk", EtaMinutes(c));
            if (c.State == CourierState.Bekliyor) return Dil.L("Siparişleri al · hazırlanıyor");
            if (c.State == CourierState.KataCikiyor) return Dil.F("Sipariş teslim ediliyor · {0:0} dk", c.DoorMinutesLeft);
            if (c.State == CourierState.AdresSorunu) return Dil.L("Adreste sorun var");
            return Dil.F("Teslimata {0:0} dk", EtaMinutes(c));
        }

        // ====================================================================== işlemler

        void MarkLate(Courier c, Order o)
        {
            if (o == null || o.markedLate) return;
            o.markedLate = true;
            o.deadlineAt += 10f;
            EventManager.I.Notify(Dil.F("{0} #{1} için gecikme bildirdi: müşteriye haber verildi, söz verilen süre +10 dk.", c.ShortName, o.id));
        }

        /// <summary>Teslim almada destek: dükkanda bekliyorsa destek dükkanı arar (hazırlık hızlanır).</summary>
        void SupportForPickup(Courier c, Order o)
        {
            if (o == null) return;
            float now = GameClock.I.TotalMinutes;
            float wait = o.readyAt - now;
            if (wait <= 0.5f)
            {
                EventManager.I.Notify(Dil.F("Destek: #{0} dükkanda hazır görünüyor, kurye vardığında teslim alabilir.", o.id));
                return;
            }
            if (o.shopPinged)
            {
                EventManager.I.Notify(Dil.F("Destek #{0} için dükkanı zaten aradı. Hazır olmasına ~{1:0} dk.", o.id, wait));
                return;
            }
            o.shopPinged = true;
            var agent = SupportManager.I != null ? SupportManager.I.OnDutyAgent() : null;
            if (agent != null)
            {
                o.readyAt = now + wait * 0.5f;
                EventManager.I.Notify(Dil.F("Destek ({0}) {1}'ı aradı: #{2} öne alındı, ~{3:0} dk sonra hazır.", agent.name.Split(' ')[0], o.shop.Name, o.id, wait * 0.5f));
            }
            else if (Random.value < 0.35f)
            {
                o.readyAt = now + wait * 0.75f;
                EventManager.I.Notify(Dil.F("Vardiyada destek yok; {0} dükkanla kendisi konuştu, #{1} biraz hızlandı (~{2:0} dk).", c.ShortName, o.id, wait * 0.75f));
            }
            else EventManager.I.Notify(Dil.F("Vardiyada destek personeli yok. {0} beklemeye devam ediyor (~{1:0} dk). Ekip > Destek'ten personel alabilirsin.", c.ShortName, wait));
        }

        // ====================================================================== önceki görev

        void PagePrevTask(Yazici y, Courier c)
        {
            var o = c.lastDelivered;
            if (o == null)
            {
                y.Yazi(Dil.L("Bugün henüz tamamlanan görev yok."), "tel-soluk");
                return;
            }
            y.Yazi($"#{o.id} · {o.shop.Name}", "tel-baslik");
            y.Yazi($"{o.ShortCustomerName} · {CustomerAddress(o)}", "tel-soluk");
            TelCizgi(y);
            foreach (var it in o.items) y.Yazi($"{it.qty} × {it.name}");
            TelCizgi(y);
            TimelineRow(y, o.pickedAt > 0f ? Hm(o.pickedAt) : "—", true, PAccent, Dil.F("{0}'dan teslim alındı", o.shop.Name));
            TimelineRow(y, Hm(o.deliveredAt), true, PGreen, o.keptByCourier ? Dil.L("Müşteriye ulaşılamadı") : Dil.F("{0}'ya teslim edildi", o.ShortCustomerName));
            TelCizgi(y);
            PRow(y, Dil.L("Kazanç"), Ft(o.courierPay + o.boostPay));
            if (o.tip > 0) PRow(y, Dil.L("Bahşiş"), Ft(o.tip), PGreen);
            PRow(y, Dil.L("Mesafe"), GameData.KmText(o.distance));
            PRow(y, Dil.L("Müşteri puanı"), o.rating > 0f ? $"{o.rating:0.0} ★" : "—");
            if (o.deliveredCold) y.Yazi(SicakYemek.Aciklama(o), "tel-soluk", PRed);
            if (o.markedLate) y.Yazi(Dil.L("Gecikme bildirilmişti."), "tel-soluk", PLate);
        }
    }
}
