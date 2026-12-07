using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    public class MilestoneDef
    {
        public string id;
        public string title;
        public string text;
        public bool card;                     // ulaşınca kart mı (büyük hedef), bildirim mi
        public System.Func<bool> reached;
        public System.Func<string> progress;  // ilerleme metni (yoksa boş)
        public long reward;                   // ulaşınca kasaya giren ödül (basın ilgisi, sponsorluk...)
        public float reputation;              // ek itibar

        public string RewardText
        {
            get
            {
                if (reward <= 0 && reputation <= 0f) return "";
                if (reward <= 0) return Dil.L("itibar");
                return GameData.Ft(reward) + (reputation > 0f ? Dil.L(" + itibar") : "");
            }
        }
    }

    /// <summary>
    /// Kilometre taşları (GDD: 100 teslimat, 10 kurye, şehir lideri...). Oyun sırasında saniyede bir kontrol edilir;
    /// ulaşılınca kart ya da bildirim çıkar ve Finans sekmesindeki listede tarihiyle görünür.
    /// Her taşın bir ödülü var (para ve/veya itibar): ulaşıldığı an bir kez ödenir, yüklenen kayıtta tekrar ödenmez.
    /// İleride Steam başarımlarına bağlanabilir.
    /// </summary>
    public class Milestones : MonoBehaviour
    {
        public static Milestones I { get; private set; }

        public readonly List<MilestoneDef> Defs = new List<MilestoneDef>();
        readonly Dictionary<string, string> reachedOn = new Dictionary<string, string>(); // id → tarih
        float timer;

        static string Ft(long v) => GameData.Ft(v);
        /// <summary>1000 → "1 000" (cihazın dil ayarından bağımsız).</summary>
        static string N(long v) => v.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture).Replace(',', ' ');

        void Awake()
        {
            I = this;
            BuildDefs();
        }

        /// <summary>Şirketin bugüne kadarki toplam teslimatı (geçmiş günler + bugün).</summary>
        public static long TotalDeliveries
        {
            get
            {
                long n = EconomyManager.I != null ? EconomyManager.I.Today.deliveries : 0;
                if (StatsHistory.I != null) foreach (var d in StatsHistory.I.Days) n += d.deliveries;
                return n;
            }
        }

        static int CourierCount => CourierManager.I != null ? CourierManager.I.Couriers.Count : 0;

        void Deliveries(string id, long target, bool card, long reward, float reputation = 0f)
        {
            Defs.Add(new MilestoneDef
            {
                id = id, card = card, reward = reward, reputation = reputation,
                title = target == 1 ? Dil.L("İlk teslimat") : Dil.F("{0} teslimat", N(target)),
                text = target == 1
                    ? Dil.L("Şirketin ilk siparişini teslim etti. Her büyük şirket bir paketle başlar.")
                    : Dil.F("Şirketin toplam {0} siparişi teslim etti.", N(target)),
                reached = () => TotalDeliveries >= target,
                progress = () => $"{N(System.Math.Min(TotalDeliveries, target))} / {N(target)}"
            });
        }

        void Couriers(string id, int target, long reward)
        {
            Defs.Add(new MilestoneDef
            {
                id = id, card = true, reward = reward,
                title = Dil.F("{0} kurye", target),
                text = Dil.F("Ekibinde aynı anda {0} kurye çalışıyor.", target),
                reached = () => CourierCount >= target,
                progress = () => $"{Mathf.Min(CourierCount, target)} / {target}"
            });
        }

        static int SozlesmeliDukkan
        {
            get
            {
                if (CityMap.I == null) return 0;
                int n = 0;
                foreach (var s in CityMap.I.Shops) if (s.contracted && !s.own) n++;
                return n;
            }
        }

        void Dukkanlar(string id, int target, long reward)
        {
            Defs.Add(new MilestoneDef
            {
                id = id, card = true, reward = reward,
                title = Dil.F("{0} sözleşmeli dükkan", target),
                text = Dil.F("{0} dükkan siparişlerini senin kuryelerinle gönderiyor.", target),
                reached = () => SozlesmeliDukkan >= target,
                progress = () => $"{Mathf.Min(SozlesmeliDukkan, target)} / {target}"
            });
        }

        void GunlukKar(string id, long target, long reward)
        {
            Defs.Add(new MilestoneDef
            {
                id = id, card = true, reward = reward,
                title = Dil.F("Günde {0} kâr", Ft(target)),
                text = Dil.F("Bir günde {0} net kâr ettin.", Ft(target)),
                reached = () =>
                {
                    var h = StatsHistory.I;
                    if (h == null) return false;
                    foreach (var d in h.Days) if (d.net >= target) return true;
                    return false;
                }
            });
        }

        void BuildDefs()
        {
            Defs.Clear();
            // Ödüller: erken taşlar küçük bir itme, büyükler bir sonraki büyüme adımına katkı (bölge açmak 150 000 – 900 000 Ft)
            Deliveries("teslimat_1", 1, false, 2000);
            Deliveries("teslimat_100", 100, true, 10000);
            Deliveries("teslimat_1000", 1000, true, 50000, 0.05f);
            Deliveries("teslimat_5000", 5000, true, 120000);
            Deliveries("teslimat_10000", 10000, true, 250000, 0.1f);
            Deliveries("teslimat_25000", 25000, true, 500000);
            Deliveries("teslimat_50000", 50000, true, 900000);
            Deliveries("teslimat_100000", 100000, true, 1600000, 0.1f);
            Couriers("kurye_5", 5, 10000);
            Couriers("kurye_10", 10, 30000);
            Couriers("kurye_20", 20, 80000);
            Couriers("kurye_40", 40, 200000);
            Couriers("kurye_80", 80, 500000);
            Couriers("kurye_150", 150, 1200000);
            Dukkanlar("dukkan_5", 5, 40000);
            Dukkanlar("dukkan_10", 10, 100000);
            Dukkanlar("dukkan_20", 20, 300000);
            GunlukKar("gunluk_kar_2", 400000, 120000);
            GunlukKar("gunluk_kar_3", 1200000, 400000);
            GunlukKar("gunluk_kar_4", 4000000, 1200000);
            Defs.Add(new MilestoneDef
            {
                id = "bolge_2", card = true, title = Dil.L("Yeni ilçe"), reward = 40000,
                text = Dil.F("{0} açıldı. Şirket mahalleden çıkıp ilçeye yayıldı.", CityMap.DistrictNames[2]),
                reached = () => CityMap.I != null && CityMap.I.UnlockLevel >= 2
            });
            Defs.Add(new MilestoneDef
            {
                id = "bolge_3", card = true, title = Dil.L("Bütün şehir"), reward = 200000, reputation = 0.05f,
                text = Dil.L("Haritanın tamamında teslimat yapıyorsun."),
                reached = () => CityMap.I != null && CityMap.I.UnlockLevel >= CityMap.I.MaxLevel
            });
            Defs.Add(new MilestoneDef
            {
                id = "itibar_4", card = true, title = Dil.L("İtibar 4,0"), reward = 25000,
                text = Dil.L("Müşteriler şirketini seviyor: itibarın 4,0'a ulaştı."),
                reached = () => CompanyProfile.Reputation >= 4f,
                progress = () => $"{CompanyProfile.Reputation:0.00} / 4,00"
            });
            Defs.Add(new MilestoneDef
            {
                id = "itibar_45", card = true, title = Dil.L("İtibar 4,5"), reward = 75000,
                text = Dil.L("Şehrin en sevilen kurye şirketlerinden birisin: itibarın 4,5'e ulaştı."),
                reached = () => CompanyProfile.Reputation >= 4.5f,
                progress = () => $"{CompanyProfile.Reputation:0.00} / 4,50"
            });
            Defs.Add(new MilestoneDef
            {
                id = "gunluk_kar", card = true, title = Dil.L("Büyük gün"), reward = 30000,
                text = Dil.F("Bir günde {0} net kâr ettin.", Ft(100000)),
                reached = () =>
                {
                    var h = StatsHistory.I;
                    if (h == null) return false;
                    foreach (var d in h.Days) if (d.net >= 100000) return true;
                    return false;
                }
            });
            Defs.Add(new MilestoneDef
            {
                id = "sehir_lideri", card = true, title = Dil.L("Şehrin lideri"), reward = 100000, reputation = 0.05f,
                text = Dil.L("Geçen hafta bütün rakiplerinden daha çok teslimat yaptın: pazarın lideri sensin."),
                reached = () => RivalCompany.I != null && RivalCompany.I.myDeliveriesLastWeek > 0 && RivalCompany.I.Lideriz,
                progress = () => RivalCompany.I != null ? Dil.F("pazar payı %{0:0}", RivalCompany.I.MarketShare * 100f) : ""
            });
            Defs.Add(new MilestoneDef
            {
                id = "kurumsal", card = true, title = Dil.L("Kurumsal"), reward = 150000,
                text = Dil.L("Kurye platformunun Kurumsal paketine geçtin."),
                reached = () => UpgradeManager.I != null && UpgradeManager.I.Level(UpgradeKind.Platform) >= 7
            });
            Defs.Add(new MilestoneDef
            {
                id = "pazar_lideri", card = true, title = Dil.L("Pazar lideri"), reward = 400000,
                text = Dil.L("Kurye platformunun en büyük paketine geçtin: 180 kurye hesabı."),
                reached = () => UpgradeManager.I != null &&
                                UpgradeManager.I.Level(UpgradeKind.Platform) >= UpgradeManager.Def(UpgradeKind.Platform).MaxLevel
            });
            Defs.Add(new MilestoneDef
            {
                id = "aile_borcu", card = true, title = Dil.L("Söz tutuldu"), reputation = 0.1f,
                text = Dil.L("Kurulum kredisini faiziyle kuruşu kuruşuna geri ödedin."),
                reached = () => FamilyLoan.I != null && FamilyLoan.I.Finished && FamilyLoan.I.principal > 0   // u83: kredisiz başlangıçta (sıfırdan, serbest mod) verilmez
            });
        }

        public bool IsReached(string id) => reachedOn.ContainsKey(id);
        public string ReachedDate(string id) => reachedOn.TryGetValue(id, out string d) ? d : "";
        public int ReachedCount => reachedOn.Count;

        void Update()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || GameClock.I == null || EventManager.I == null) return;
            timer -= Time.unscaledDeltaTime;
            if (timer > 0f) return;
            timer = 1f;

            foreach (var m in Defs)
            {
                if (reachedOn.ContainsKey(m.id) || !m.reached()) continue;
                reachedOn[m.id] = GameClock.I.DateOf(GameClock.I.Day);
                string reward = PayReward(m);
                if (m.card)
                {
                    EventManager.I.Push(new GameEvent(Dil.F("Kilometre taşı: {0}", m.title), m.text + reward));
                    GameSounds.Play(Sfx.Buyuk);
                }
                else EventManager.I.Notify(Dil.F("Kilometre taşı: {0}. {1}{2}", m.title, m.text, reward));
            }
        }

        /// <summary>Büyük taşların kalıcı ödülü (Buyume.TasCarpani).</summary>
        static string KaliciMetin =>
            Dil.F("\nKalıcı ödül: komisyon geliri +%{0:0} (şimdi toplam ×{1:0.00}).", Buyume.TasBasi * 100f, Buyume.KomisyonCarpani);

        /// <summary>Ödülü öder; kart/bildirim için açıklama döner.</summary>
        static string PayReward(MilestoneDef m)
        {
            if (m.reward > 0 && EconomyManager.I != null) EconomyManager.I.AddIncome(m.reward, Dil.F("Kilometre taşı ödülü: {0}", m.title));
            if (m.reputation > 0f) CompanyProfile.AddReputation(m.reputation);
            if (m.reward <= 0 && m.reputation <= 0f) return "";
            if (m.reward <= 0) return m.card ? Dil.L("\n\nÖdül: itibarın arttı.") + KaliciMetin : Dil.L(" Ödül: itibar.");
            string rep = m.reputation > 0f ? Dil.L(" ve itibar") : "";
            return m.card
                ? Dil.F("\n\nÖdül: {0}{1} (basın ilgisi ve sponsorluk). Kasana eklendi.{2}", Ft(m.reward), rep, KaliciMetin)
                : Dil.F(" Ödül: {0}{1}.", Ft(m.reward), rep);
        }

        // ---------- Kayıt ----------

        public List<string> SaveIds() => new List<string>(reachedOn.Keys);

        public List<string> SaveDates()
        {
            var list = new List<string>();
            foreach (var id in reachedOn.Keys) list.Add(reachedOn[id]);
            return list;
        }

        public void Restore(List<string> ids, List<string> dates)
        {
            reachedOn.Clear();
            if (ids == null) return;
            for (int i = 0; i < ids.Count; i++)
                reachedOn[ids[i]] = dates != null && i < dates.Count ? dates[i] : "";
        }
    }
}
