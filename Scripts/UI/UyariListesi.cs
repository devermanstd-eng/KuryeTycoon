using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Sağ üstte "Dikkat" listesi: o an ilgilenilmesi gereken şeyler. Saniyede bir yenilenir, en önemlisi üstte, en fazla 5 satır.
    ///  • kurye bulunamayan siparişler • geç kalan siparişler • memnuniyeti düşen dükkanlar
    ///  • bırakmayı düşünen ya da çok yorgun kuryeler • (nakit borcu açıksa) üzerinde çok nakit olan kuryeler
    /// Satıra tıklayınca harita oraya gider ve ilgili kart (dükkan bilgisi ya da kuryenin telefonu) açılır.
    /// Başlığa tıklayınca küçülür (tercih saklanır). Sağda bir kart açıkken gizlenir.
    /// </summary>
    public partial class GameUI
    {
        struct Uyari
        {
            public string metin;
            public Color renk;
            public Vector2 yer;
            public Courier kurye;
            public Shop dukkan;
            public float oncelik;   // büyük olan üstte
            public bool kayitlar;   // tıklayınca Kayıtlar açılır (kurye kapsaması)
            public bool ekipman;    // u171: tıklayınca Ekipman açılır (termal çanta)
            public int kapsamaBolum;
            public bool bekleyen;   // "kurye bekleyen sipariş" uyarısı (krem HUD'da elle atama kartı varken tekrarlanmaz)
        }

        readonly List<Uyari> uyarilar = new List<Uyari>();
        const int UyariMax = 5;
        const float UyariW = 310f, UyariSatir = 24f;
        const string UyariKey = "KuryeTycoon.DikkatListesiKucuk";

        static bool UyariKucuk
        {
            get { return PlayerPrefs.GetInt(UyariKey, 0) == 1; }
            set { PlayerPrefs.SetInt(UyariKey, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        bool UyariGorunur => uyarilar.Count > 0 && !InfoOpen && popupCourier == null;

        Rect UyariRect(float sw)
        {
            int n = UyariKucuk ? 0 : Mathf.Min(UyariMax, uyarilar.Count);
            return new Rect(sw - UyariW - 14f, TopBar + 10f, UyariW, 30f + n * UyariSatir + (n > 0 ? 6f : 0f));
        }

        void UyarilariTopla()
        {
            uyarilar.Clear();
            var om = OrderManager.I;
            var cm = CourierManager.I;
            if (om == null || cm == null || GameClock.I == null || CityMap.I == null) return;
            float now = GameClock.I.TotalMinutes;

            // 1) Kurye bulunamayan siparişler (8 dk'dan uzun bekleyen)
            Order enEski = null;
            int bekleyen = 0;
            foreach (var o in om.Pending)
            {
                if (o.courier != null || now - o.createdAt < 8f) continue;
                bekleyen++;
                if (enEski == null || o.createdAt < enEski.createdAt) enEski = o;
            }
            if (enEski != null)
            {
                float w = now - enEski.createdAt;
                uyarilar.Add(new Uyari
                {
                    metin = bekleyen == 1 ? Dil.F("#{0} {1}: {2:0} dk'dır kurye bekliyor", enEski.id, enEski.shop.Name, w)
                                          : Dil.F("{0} sipariş kurye bekliyor (en eskisi {1:0} dk)", bekleyen, w),
                    renk = UITheme.Warn, yer = enEski.shop.tile, dukkan = enEski.shop, bekleyen = true,
                    oncelik = 3f + Mathf.Min(1f, w / 30f),
                });
            }

            // 2) Söz verilen saati geçen siparişler
            Order enGec = null;
            int gec = 0;
            foreach (var o in om.Active)
            {
                if (now <= o.deadlineAt) continue;
                gec++;
                if (enGec == null || o.deadlineAt < enGec.deadlineAt) enGec = o;
            }
            if (enGec != null)
            {
                float fark = now - enGec.deadlineAt;
                string kim = enGec.courier != null ? " · " + enGec.courier.ShortName : "";
                uyarilar.Add(new Uyari
                {
                    metin = gec == 1 ? Dil.F("#{0} geç kalıyor (+{1:0} dk){2}", enGec.id, fark, kim) : Dil.F("{0} sipariş geç kalıyor (en çok +{1:0} dk)", gec, fark),
                    renk = UITheme.Bad, yer = enGec.customerTile, kurye = enGec.courier,
                    oncelik = 3.5f + Mathf.Min(1f, fark / 20f),
                });
            }

            // 3) Memnuniyeti düşen dükkanlar (%35'in altında sözleşmeyi bozabilir)
            foreach (var s in CityMap.I.Shops)
            {
                if (!s.contracted || s.own || s.satisfaction >= 40f) continue;
                uyarilar.Add(new Uyari
                {
                    metin = Dil.F("{0}: memnuniyet %{1:0}", s.Name, s.satisfaction) + (s.satisfaction < 25f ? Dil.L(", ayrılabilir") : ""),
                    renk = s.satisfaction < 25f ? UITheme.Bad : UITheme.Warn, yer = s.tile, dukkan = s,
                    oncelik = 2f + (40f - s.satisfaction) / 40f,
                });
            }

            // 3b) u171: sıcak yemeği sık soğuk giden dükkanlar (son günler %25+, en az 3 soğuk)
            foreach (var s in CityMap.I.Shops)
            {
                if (!s.contracted || !s.def.hotFood) continue;
                float sr = SicakYemek.DukkanOrani(s);
                if (sr < SicakYemek.DukkanEsik || s.sogukYol + s.sogukTezgah + s.sogukHava < 3f) continue;
                uyarilar.Add(new Uyari
                {
                    metin = SicakYemek.DukkanUyarisi(s),
                    renk = UITheme.Warn, yer = s.tile, dukkan = s,
                    oncelik = 1.6f + sr,
                });
            }
            int sogukCantasiz = 0;
            foreach (var c in cm.Couriers) if (SicakYemek.KuryeSoguk(c) && !c.Has(EquipmentKind.TermalCanta)) sogukCantasiz++;
            if (sogukCantasiz > 0)
                uyarilar.Add(new Uyari
                {
                    metin = Dil.F("{0} kurye yemeği soğuk götürüyor: termal çanta yok", sogukCantasiz),
                    renk = UITheme.Warn, yer = CityMap.I.HQTile, ekipman = true, oncelik = 1.4f,
                });

            // 4) Kuryeler: bırakmak üzere, çok yorgun, (nakit borcu açıksa) çok nakit taşıyan
            foreach (var c in cm.Couriers)
            {
                if (c.morale < Denge.BirakmaMoralSiniri)
                    uyarilar.Add(new Uyari
                    {
                        metin = Dil.F("{0} bırakmayı düşünüyor (moral %{1:0})", c.ShortName, c.morale * 100f),
                        renk = UITheme.Bad, yer = c.Position, kurye = c, oncelik = 2.5f,
                    });
                else if (c.IsOnline && (c.burnout >= 0.6f || c.fatigue >= 0.85f))
                    uyarilar.Add(new Uyari
                    {
                        metin = Dil.F("{0} çok yorgun: dinlendir ya da izin ver", c.ShortName),
                        renk = UITheme.Warn, yer = c.Position, kurye = c, oncelik = 1.5f + c.burnout,
                    });
                if (Sade.NakitBorcu && c.cashHeld >= Courier.CashLimit * 0.7f)
                    uyarilar.Add(new Uyari
                    {
                        metin = Dil.F("{0}: üzerinde {1} nakit", c.ShortName, GameData.Ft(c.cashHeld)),
                        renk = UITheme.Warn, yer = c.Position, kurye = c, oncelik = 1.2f,
                    });
            }

            // 5) Haftalık kurye kapsaması: sipariş beklenen ama hiç kurye olmayan saatler (KapsamaTablosu.cs)
            KapsamaUyarilari();

            // 6) Araç menzili: bugün menzile giden kurye olmadığı için kaçan uzak siparişler
            var omz = OrderManager.I;
            if (omz != null && omz.menzilLostToday > 0)
                uyarilar.Add(new Uyari
                {
                    metin = Dil.F("Bugün {0} uzak sipariş kaçtı: motorlu/arabalı kurye yok", omz.menzilLostToday),
                    renk = UITheme.Warn, yer = CityMap.I != null ? (Vector2)CityMap.I.HQTile : Vector2.zero,
                    kayitlar = true, kapsamaBolum = -1, oncelik = 1.5f,
                });

            uyarilar.Sort((a, b) => b.oncelik.CompareTo(a.oncelik));
        }

        /// <summary>Uyarının yerine gider; kuryeyse telefonunu, dükkansa bilgi kartını açar.</summary>
        void UyariyaGit(Uyari u)
        {
            if (u.ekipman) { tab = Tab.Ekipman; panelOpen = true; scroll = Vector2.zero; return; }
            if (u.kayitlar)
            {
                // Kayıtlar'ı aç, o gün bölümünde çalışan adayları göster
                System.Array.Clear(workParts, 0, 4);
                if (u.kapsamaBolum >= 0) workParts[Mathf.Min(u.kapsamaBolum, 3)] = true;   // -1: saat filtresi yok (ör. menzil uyarısı)
                applicationFilter = -1;
                tab = Tab.IseAlim;
                panelOpen = true;
                scroll = Vector2.zero;
                return;
            }
            if (MapCamera.I != null) MapCamera.I.FocusOn(u.yer, 0.7f);
            if (u.kurye != null && CourierManager.I.Couriers.Contains(u.kurye))
            {
                TelefonAc(u.kurye);
            }
            else if (u.dukkan != null) DukkanKartiAc(u.dukkan);
        }
    }
}
