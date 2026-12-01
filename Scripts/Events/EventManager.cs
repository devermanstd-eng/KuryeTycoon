using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    public class EventChoice
    {
        public string label;
        public System.Action action;
    }

    /// <summary>Kartın üstünde büyük yazılan özet sayısı (rapor kartlarında). ton: 0 düz, 1 iyi, 2 kötü, 3 dikkat.</summary>
    public class KartOzeti
    {
        public string baslik, deger;
        public int ton;
        public KartOzeti(string baslik, string deger, int ton = 0) { this.baslik = baslik; this.deger = deger; this.ton = ton; }
    }

    /// <summary>
    /// u88: gün sonu ekranının verisi (Bills Must Be Paid'deki run özeti gibi tam ekran çizilir). Kayda girmez: kart kapanınca biter.
    /// </summary>
    public class GunSonuVerisi
    {
        public string tarih;
        public int teslimat, iptal;
        public float iptalOrani;
        public long gelir, komisyon, ucret, digerGelir, gider, kuryeHakedis, net, kasa, kasaDegisim, serbest;
        public bool kasaDegisimVar;
        public float itibar, itibarDegisim;
        public bool itibarVar;
        public string gununKuryesi;       // "Ad — 12 paket, 3 200 Ft" ya da null
        public int gununKuryesiPaket;
    }

    /// <summary>u88: "Birini seç" ekranında bir kartın görünümü (olayın seçenekleriyle aynı sırada).</summary>
    public class KartGorunumu
    {
        public string ad, aciklama, sure, oncekiAd, once, sonra;
        public int simge;                 // Icons.Kind (int)
        public int tur;                   // 0 kalıcı, 1 geçici, 2 anlık
    }

    /// <summary>Oyuncuya karar sunan olay kartı.</summary>
    public class GameEvent
    {
        public string title;
        public string body;
        public readonly List<EventChoice> choices = new List<EventChoice>();
        /// <summary>
        /// u88: boşsa olay kartı olarak çizilir. Doluysa arayüz kendi tam ekran görünümünü çizer (UiMasa.cs): "gunsonu" (veri: GunSonuVerisi),
        /// "kartsec" (veri: List&lt;KartGorunumu&gt;), "fatura" (veri: Fatura), "donusum" (iflas: ödenen faturaların tecrübeye dönüşümü).
        /// Seçenekler aynı kalır (test botu ve klavye onları kullanır).
        /// </summary>
        public string gorunum;
        public object veri;

        public GameEvent Gorunum(string g, object v = null)
        {
            gorunum = g;
            veri = v;
            return this;
        }
        /// <summary>Doluysa başlığın altında büyük sayılar olarak gösterilir; gövde metni "ayrıntı" olarak küçük yazılır.</summary>
        public List<KartOzeti> ozet;

        public GameEvent Ozet(string baslik, string deger, int ton = 0)
        {
            if (ozet == null) ozet = new List<KartOzeti>();
            ozet.Add(new KartOzeti(baslik, deger, ton));
            return this;
        }

        public GameEvent(string title, string body)
        {
            this.title = title;
            this.body = body;
        }

        public GameEvent Add(string label, System.Action action)
        {
            choices.Add(new EventChoice { label = label, action = action });
            return this;
        }
    }

    /// <summary>Olay kartları kuyruğu, haber akışı ve rastgele olaylar.</summary>
    public class EventManager : MonoBehaviour
    {
        public static EventManager I { get; private set; }

        public GameEvent Current { get; private set; }
        public readonly List<string> Feed = new List<string>();
        readonly Queue<GameEvent> queue = new Queue<GameEvent>();

        static string Ft(long v) => GameData.Ft(v);

        void Awake() { I = this; }

        void Start() { GameClock.I.OnNewDay += OnNewDay; }

        /// <summary>
        /// Doğruysa sıradaki kart açılmaz, bekler (Gelişim ağacı açıkken gün sonu raporu ve olay kartları ağacın üstüne çıkmasın;
        /// ağaçtan çıkınca sırayla açılır). Arayüz ayarlar.
        /// </summary>
        public static System.Func<bool> Beklet;

        /// <summary>u88: doğruysa oyun durur (kart açık değilken de): ör. masada kâğıt fatura açıkken. Arayüz ayarlar.</summary>
        public static System.Func<bool> Durdur;

        /// <summary>Sırada bekleyen kart sayısı (açık olan hariç).</summary>
        public int Bekleyen => queue.Count;

        void Update()
        {
            if (Current == null && queue.Count > 0 && !(Beklet != null && Beklet())) Current = queue.Dequeue();
            if (GameClock.I != null) GameClock.I.EventPause = Current != null || (Durdur != null && Durdur());
        }

        /// <summary>Açık ya da sırada bekleyen olay kartı yok (kayıt sistemi bekleyen kararları kaybetmemek için bakar).</summary>
        public bool Idle => Current == null && queue.Count == 0;

        public void Push(GameEvent e)
        {
            // Bölge müdürünün işi olan kartlar açılmaz: müdür seçer, haber akışına yazar (u68)
            if (BolgeMudurleri.I != null && BolgeMudurleri.I.KartiUstlen(e)) return;
            Telemetry.Add("Karar kartı: " + e.title);
            if (e.choices.Count == 0) e.Add("Tamam", null);
            queue.Enqueue(e);
        }

        /// <summary>Her bildirimde çağrılır (arayüzdeki bildirim kartları için).</summary>
        public static System.Action<string> Notified;

        public void Notify(string msg)
        {
            Notified?.Invoke(msg);
            var c = GameClock.I;
            Feed.Insert(0, c != null ? $"[{c.Hour:00}:{c.Minute:00}] {msg}" : msg);
            if (Feed.Count > 40) Feed.RemoveAt(Feed.Count - 1);
        }

        /// <summary>Sessiz bildirimler için (otomatik test bunları da kaydeder).</summary>
        public static System.Action<string> NotifiedQuiet;

        /// <summary>
        /// Sık olan, önemsiz bildirim (asansör arızası, küçük bahşiş, destek araması...): haber akışına ve kartlara düşmez,
        /// sadece hata ayıklama günlüğüne yazılır. 60 günlük testte 10 000'den fazla bildirim çıkıyordu, önemliler kayboluyordu.
        /// </summary>
        public void NotifyQuiet(string msg)
        {
            NotifiedQuiet?.Invoke(msg);
            Telemetry.Line(msg);
        }

        public void Choose(int index)
        {
            if (Current == null || index < 0 || index >= Current.choices.Count) return;
            var choice = Current.choices[index];
            Current = null;
            choice.action?.Invoke();
        }

        // ---------- Teslimat sonrası olaylar ----------

        /// <summary>
        /// Teslimattan sonra küçük bir ihtimalle sorun çıkar (gerçek hayattaki gibi nadir):
        ///  • Dükkanda eksik ürün (en sık): ürün dükkanda yokmuş / paketlenmemiş. Dükkan müşteriye bildirir ve
        ///    ücretini kendisi iade eder: şirkete ve kuryeye maliyeti yok, sadece bilgi. Markette (çok ürün) daha sık.
        ///  • Kurye kaynaklı sorun: içecek döküldü, paket ezildi / ıslandı ya da kurye bir poşeti dükkanda unuttu.
        ///    Dikkatsiz kuryede daha sık. Müşteri isterse (yaklaşık %60) desteğe ulaşır; iade tutarı kuryenin
        ///    hesabından düşülür (Wolt kuralı). Desteğe ulaşmayan müşteri sadece düşük puan verir.
        /// </summary>
        public void RollDeliveryIncident(Order o, Courier c)
        {
            KacakCalisma.Teslimat(o, c);   // hesabını kiralayan kurye: müşteri şikayeti, hız ipucu
            Dolandiricilik.Teslimat(o, c); // iade talebi (haklı ya da yalan) ve iade politikası
            // Dükkan kaynaklı eksik ürün: market ~%1,5, restoran/kafe ~%0,7
            float shopMissing = (o.shop.def.isMarket ? 0.015f : 0.007f) * UpgradeManager.I.ShopMissingMultiplier;
            // Kurye kaynaklı: dikkatli kuryede ~%0,5, dikkatsizde ~%1,5
            float careRisk = 1f - c.care;
            float courierFault = 0.003f + careRisk * 0.025f;
            // Yağmurluğu olmayan açık araçlı kuryenin paketi ıslanır; termal çanta korur
            if (WeatherSystem.I.IsRainy && c.V.exposed && !c.Has(EquipmentKind.Yagmurluk)) courierFault *= 1.6f;
            if (c.Has(EquipmentKind.TermalCanta)) courierFault *= 0.6f;

            float r = Random.value;
            if (r < shopMissing) { if (!o.shop.own) ShopMissingItem(o); }   // kendi marketinde eksik ürün stok sisteminde
            else if (r < shopMissing + courierFault) CourierFault(o, c);
        }

        /// <summary>Dükkanda eksik ürün: dükkan müşteriye bildirir ve ürünün ücretini iade eder. Kimse bir şey ödemez.</summary>
        void ShopMissingItem(Order o)
        {
            Telemetry.Add("Olay: dükkan ürün eksik verdi");
            string item = o.items != null && o.items.Count > 0 ? o.items[Random.Range(0, o.items.Count)].name : "bir ürün";
            int value = o.items != null && o.items.Count > 0 ? GameData.Round10(o.items.Find(i => i.name == item).unitPrice) : GameData.Round10(o.basket * 0.2f);
            Notify($"#{o.id}: {o.shop.Name}'da \"{item}\" kalmamış. {o.shop.Name} müşteriye bildirdi ve ücretini ({Ft(value)}) kendisi iade etti; " +
                   "sana ve kuryeye maliyeti yok.");
        }

        /// <summary>Kurye kaynaklı sorun: müşteri desteğe ulaşırsa tutar kuryenin hesabından düşülür.</summary>
        void CourierFault(Order o, Courier c)
        {
            Telemetry.Add("Olay: kurye hatası (dökülme / ezilme / unutma)");
            bool forgot = Random.value < 0.3f;
            bool wet = WeatherSystem.I.IsRainy && c.V.exposed && !c.Has(EquipmentKind.Yagmurluk);
            bool spill = !forgot && !wet && Random.value < 0.55f;
            string kind = forgot ? "forgot" : spill ? "spill" : "crush";
            // İade sadece etkilenen ürünün fiyatı (siparişin tamamı değil)
            int value = GameData.Round10(Mathf.Max(100, Menus.DamagedValue(o.items, kind, out string item)));
            string what = forgot ? $"\"{item}\" poşetini dükkanda unuttu"
                        : spill ? $"\"{item}\" döküldü"
                        : wet ? $"\"{item}\" yağmurda ıslandı"
                        : (o.shop.def.isMarket ? $"poşet yırtıldı, \"{item}\" ezildi / kırıldı" : $"\"{item}\" ezildi");

            // Müşterilerin çoğu desteğe yazmaz, sadece düşük puan verir
            if (Random.value > 0.6f)
            {
                o.rating = Mathf.Max(1f, o.rating - 1f);
                CompanyProfile.AddReputation(-0.01f);
                Notify($"#{o.id}: {c.ShortName} teslimatında {what}. Müşteri şikayet etmedi ama düşük puan verdi ({o.rating:0.0}★).");
                return;
            }

            if (RivalCompany.I != null) RivalCompany.I.OnIncident(o);

            // Destek ekibi varsa kuralı uygular: iade, kuryenin hesabından düşülür
            var agent = SupportManager.I.OnDutyAgent();
            if (agent != null)
            {
                agent.handledTotal++;
                SupportManager.I.handledThisMonth++;
                long taken = ChargeCourier(o, c, value);
                Notify($"#{o.id}: {c.ShortName} teslimatında {what}. Müşteri desteğe yazdı; destek ürünün ücretini ({Ft(value)}) iade etti, " +
                       (taken >= value ? $"tutar {c.ShortName}'ın hesabından düşüldü." : $"{Ft(taken)}'ı {c.ShortName}'ın hesabından düşüldü, kalanı şirket ödedi."));
                return;
            }

            // Küçük tutarda (5 €'ya kadar) kart açılmaz: kural uygulanır, iade kuryeden düşülür
            if (value <= SmallRefund)
            {
                long kesilen = ChargeCourier(o, c, value);
                Notify($"#{o.id}: {c.ShortName} teslimatında {what}. Müşteriye {Ft(value)} iade edildi" +
                       (kesilen >= value ? $", kural gereği {c.ShortName}'ın hesabından düşüldü." : $"; {Ft(kesilen)}'ı {c.ShortName}'ın hesabından düşüldü, kalanı şirket ödedi."));
                return;
            }

            Push(new GameEvent(forgot ? "Eksik teslimat (kurye)" : "Hasarlı sipariş",
                    $"#{o.id} · {o.shop.Name}: kurye {c.courierName} teslimatında {what}. Müşteri desteğe yazdı ve bu ürünün ücretini ({Ft(value)}) istiyor.\n" +
                    "Kural: kurye kaynaklı sorunlarda iade kuryenin hesabından düşülür. İstersen şirket olarak üstlenebilirsin.")
                .Add($"İade et, kuryeden düş (kural, moral biraz düşer)", () => ChargeCourier(o, c, value))
                .Add($"İade et, şirket karşılasın (−{Ft(value)}, kuryenin morali artar)", () =>
                {
                    EconomyManager.I.Spend(value, $"İade #{o.id} (şirket üstlendi)", ExpenseCategory.Iade);
                    c.morale = Mathf.Min(1f, c.morale + 0.05f);
                })
                .Add($"%50 kupon ver, kimseden düşme (−{Ft(value / 2)}, itibar −0.03)", () =>
                {
                    EconomyManager.I.Spend(value / 2, $"Kupon #{o.id}", ExpenseCategory.Iade);
                    CompanyProfile.AddReputation(-0.03f);
                })
                .Add("Reddet (itibar −0.15)", () => CompanyProfile.AddReputation(-0.15f)));
        }

        /// <summary>Bu tutara kadar kurye kaynaklı iadeler için karar kartı açılmaz (2 000 Ft = 5 €).</summary>
        const int SmallRefund = 2000;

        /// <summary>Müşteriye iade yapılır, tutar kuryenin hesabındaki kazançtan düşülür (yetmezse kalanı şirket öder).</summary>
        long ChargeCourier(Order o, Courier c, int value)
        {
            EconomyManager.I.Spend(value, $"İade #{o.id}", ExpenseCategory.Iade);
            long taken = System.Math.Min(c.balance, (long)value);
            c.balance -= taken;   // şirketin kuryeye borcu azalır: iade fiilen kuryeden çıkar
            c.morale = Mathf.Max(0f, c.morale - 0.05f);
            c.AddInbox($"#{o.id} iadesi: {Ft(taken)} hesabından düşüldü ({o.shop.Name} siparişi).");
            return taken;
        }

        /// <summary>
        /// Kirli çanta (hijyen %45'in altı): yemek kokusu fark edilir. Müşteri çoğunlukla sadece düşük puan verir;
        /// nadiren şikayet eder (çok kirli çantada teslimat başına en fazla ~%4, paketli market ürününde yarısı).
        /// Şikayet platform kuralıyla kendiliğinden işlenir: kurye uyarılır ve ilk boşlukta çantasını temizler.
        /// Aynı kurye bir haftada 3. şikayeti alırsa karar şirkete gelir.
        /// </summary>
        public void RollHygieneComplaint(Order o, Courier c)
        {
            if (c.hygiene >= Courier.HygieneLimit) return;
            float chance = (Courier.HygieneLimit - c.hygiene) * 0.1f;
            if (o.shop.def.isMarket || !o.shop.def.hotFood) chance *= 0.5f;
            if (Random.value >= chance) return;

            c.hygieneComplaintsWeek++;
            o.rating = Mathf.Max(1f, o.rating - 0.8f);
            CompanyProfile.AddReputation(-0.01f);
            CourierManager.I.RequestCleaning(c, false);

            if (c.hygieneComplaintsWeek < 3)
            {
                Notify($"#{o.id}: müşteri {c.ShortName}'ın çantasının koktuğunu bildirdi (hijyen %{c.hygiene * 100f:0}). " +
                       $"{c.ShortName} uyarıldı, paketi bitince çantasını temizleyecek.");
                return;
            }

            c.hygieneComplaintsWeek = 0;
            var e = GameData.Equip(EquipmentKind.TermalCanta);
            string worn = c.BagWorn ? " Çantası yıpranmış: temizlense de tam temiz olmuyor." : "";
            var ev = new GameEvent("Tekrarlayan hijyen şikayeti",
                    $"{c.courierName} bu hafta 3. kez hijyen şikayeti aldı (çanta hijyeni %{c.hygiene * 100f:0}, titizlik {c.tidiness:0.00}).{worn}\n" +
                    "Çanta temizliği kuryenin sorumluluğu; şirket olarak nasıl davranacağına sen karar ver.")
                .Add("Ciddi uyarı yap (moral biraz düşer)", () => { c.morale = Mathf.Max(0f, c.morale - 0.05f); c.AddInbox("Son uyarı: çanta temizliği şikayetleri tekrarlarsa hesabın dondurulabilir."); });
            if (c.BagWorn)
                ev.Add($"Yeni termal çanta ver (−{Ft(e.price)})", () => CourierManager.I.ReplaceBag(c));
            ev.Add("Hesabını 1 gün dondur (bugün çalışamaz, moral düşer)", () => CourierManager.I.SuspendForDay(c))
              .Add("Görmezden gel (itibar −0.05)", () => CompanyProfile.AddReputation(-0.05f));
            Push(ev);
        }

        /// <summary>Test: Play sırasında Inspector'da bu bileşenin ⋮ menüsünden hemen bir zor karar kartı çıkarır.</summary>
        [ContextMenu("Zor karar olayı dene")]
        void TestDilemma()
        {
            if (!DilemmaEvents.RollNow()) Notify("Şu an uygun zor karar olayı yok (kurye ya da anlaşmalı dükkan az).");
        }

        // ---------- Günlük rastgele olaylar ----------

        void OnNewDay()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;

            DilemmaEvents.TryRoll();   // iki seçeneği de olumsuz zor kararlar (DilemmaEvents.cs)
            Anlatici.YeniGun();        // sakin anlatıcı: zor günlerden sonra küçük yardım
            Senaryo.YeniGun();         // senaryo hedefi tuttu mu, süresi doldu mu

            var map = CityMap.I;
            foreach (var s in map.Shops) s.prepMultiplier = 1f;

            var contracted = new List<Shop>();
            foreach (var s in map.Shops)
                if (s.contracted && !s.own && map.IsUnlocked(s.tile)) contracted.Add(s);

            if (contracted.Count == 0 || Random.value > 0.45f * Anlatici.OlayCarpani) return;
            var shop = contracted[Random.Range(0, contracted.Count)];

            switch (Random.Range(0, 3))
            {
                // Bilgi olayları oyunu durduran kart değil, bildirim (60 günde 22 "Tamam" kartı çıkıyordu)
                case 0:
                    shop.prepMultiplier = 2f;
                    Notify($"{shop.Name} bugün personel eksikliği yaşıyor: siparişler 2 kat geç hazırlanacak, kuryeler dükkanda bekleyebilir.");
                    break;

                case 1:
                {
                    // Viral yorum dünkü servise göre: iyi gün övülür, kötü gün yerilir (itibara göre değil; yoksa kendini besliyordu)
                    var gunler = StatsHistory.I != null ? StatsHistory.I.Days : null;
                    var dun = gunler != null && gunler.Count > 0 ? gunler[gunler.Count - 1] : null;
                    if (dun == null || dun.deliveries < 20) break;
                    float iptal = dun.cancelled / (float)(dun.deliveries + dun.cancelled);
                    float gec = dun.late / (float)dun.deliveries;
                    if (iptal < 0.03f && gec < 0.25f)
                    {
                        CompanyProfile.AddReputation(0.1f);
                        Notify($"Viral övgü: bir müşteri {CompanyProfile.Name} kuryesinin hızını sosyal medyada övdü. İtibar +0,1");
                    }
                    else if (iptal > 0.10f)
                    {
                        CompanyProfile.AddReputation(-0.1f);
                        Notify("Kötü yorum viral oldu: iptal edilen bir sipariş çok paylaşıldı. İtibar −0,1. Daha çok kurye almayı düşün.");
                    }
                    break;
                }

                case 2:
                    const int adCost = 30000;
                    Push(new GameEvent("Komisyon teklifi",
                            $"{shop.Name}, ortak reklam kampanyası karşılığında komisyonu %2 artırmayı teklif ediyor.")
                        .Add($"Kabul et (−{Ft(adCost)}, komisyon +%2)", () =>
                        {
                            if (EconomyManager.I.TrySpend(adCost, $"Reklam: {shop.Name}", ExpenseCategory.Reklam))
                                shop.commissionBonus += 0.02f;
                        })
                        .Add("Reddet", null));
                    break;
            }
        }
    }
}
