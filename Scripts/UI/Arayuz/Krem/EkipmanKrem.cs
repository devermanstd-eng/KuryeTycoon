using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Ekip › Ekipman (Ornek 12). Solda altı ekipman (şu an en çok işe yarayan üstte): kaç kuryede var, kaç kişi eksik.
    /// Sağda seçilinin eksik kuryeleri; kişiye zil, hepsine tek düğme. Çanta yıpranması ve hijyeni Termal çantanın panelinde.
    /// Hesaplar eski pencereyle (UiEkipman.cs) aynı. Stil: Krem/EkipmanKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiEkipman) görünür.</summary>
        static UiSekme EkipmanKremKur() => new EkipmanKrem();

        /// <summary>Ekipmanın satırdaki kısa etkisi (uzunu ipucunda).</summary>
        static string KremEkipmanEtkisi(EquipmentKind k)
        {
            switch (k)
            {
                case EquipmentKind.KisMontu: return Dil.L("karda yavaşlamaz");
                case EquipmentKind.Yagmurluk: return Dil.L("yağmurda yavaşlamaz");
                case EquipmentKind.YazTisort: return Dil.L("sıcakta yavaşlamaz");
                case EquipmentKind.TermalCanta: return Dil.L("yemek sıcak kalır");
                case EquipmentKind.Kask: return Dil.L("kaza riski −%60");
                default: return Dil.L("telefonu kapanmaz");
            }
        }

        class EkipmanKrem : KremSekme
        {
            readonly List<Satir> satirlar = new List<Satir>();
            ScrollView kaydir;
            EquipmentKind secili;
            bool secildi;
            readonly List<Courier> eksikler = new List<Courier>();

            VisualElement dSimge, canta;
            Label dAd, dEtki, dBos, dCanta, dDepozito;
            K.SayiP dEksik, dDepo, dFiyat;
            K.Sanal<Courier, Courier, Kisi> kisiler;
            K.AlP hepsi;
            Button kirliDg, yipranmisDg;

            class Satir
            {
                public EquipmentDef e;
                public K.SatirP s;
                public Label mevsim, sayi;
                public K.CubukP cubuk;
                public Button dg;
                public K.SayiSimgeP tamam;
                public int var_, uygun, eksik;
                public float yarar;
            }

            class Kisi { public VisualElement kok; public K.PortreP yuz; public Label ad, not; public Button zil; public Courier c; }

            public override ScrollView AnaKaydir => kaydir;

            protected override void Kur()
            {
                var (sol, sag) = K.IkiBolme(kok, 373f);
                kaydir = K.Kaydir(sol);
                foreach (var e in GameData.Equipment) satirlar.Add(SatirKur(kaydir.contentContainer, e));

                // sağ
                var b = K.Sira(sag);
                dSimge = K.Simge(b, "kask", 58f);
                var g = K.Kolon(b, "k-esnek", "kk-kisi");
                dAd = K.Yazi(g, "", "k-orta", "k-tek");
                dEtki = K.Yazi(g, "", "k-iyi", "k-tek");
                ui.Ipucu(b, () => GameData.Equip(secili).name + ": " + GameData.Equip(secili).effect);
                var s = K.Sayilar(sag);
                s.AddToClassList("k-alt-ara");
                dEksik = K.BuyukSayi(s, Dil.L("eksik"));
                dDepo = K.BuyukSayi(s, Dil.L("depoda"));
                dFiyat = K.BuyukSayi(s, Dil.L("tanesi"));
                ui.Ipucu(dDepo.kok, DepoIpucu);
                ui.Ipucu(dFiyat.kok, FiyatIpucu);
                dDepozito = K.Yazi(sag, "", "k-soluk", "k-sar", "k-alt-ara");
                K.Cizgi(sag);

                canta = K.Kolon(sag, "ke-canta");
                dCanta = K.Yazi(canta, "", "k-sar");
                var cd = K.Sira(canta, "k-alt-ara");
                kirliDg = K.Dugme(cd, Dil.L("Kirli olanları uyar"), () => { CourierManager.I.WarnAllDirty(); Yenile(); }, "k-esnek");
                yipranmisDg = K.Dugme(cd, "", CantalariYenile, "k-esnek", "ke-yipranmis");
                ui.Ipucu(canta, () => Sade.Hijyen
                    ? Dil.L("Çanta temizliği kuryenin kendi sorumluluğu: her gece temizler, titiz olanlar gün içinde de temizler. ") +
                      Dil.L("Kirli çanta müşteri şikayeti ve düşük puan getirir; gün içinde kirlenenleri uyarabilirsin (ücretsiz, moral biraz düşer). ") +
                      Dil.F("{0} teslimattan sonra çanta yıpranır, yenisi gerekir.", Courier.BagWornUses)
                    : Dil.F("{0} teslimattan sonra termal çanta yıpranır; yenisi Kuryeler penceresinden alınır.", Courier.BagWornUses));

                var ks = K.Kaydir(sag);
                ks.AddToClassList("ke-kisiler");
                kisiler = new K.Sanal<Courier, Courier, Kisi>(ks, 56f, c => c, KisiKur, k => k.kok, KisiYenile);
                dBos = K.Yazi(sag, Dil.L("Herkeste var."), "k-soluk", "k-ort", "ke-bos");
                hepsi = K.Al(K.Altlik(sag), () => { CourierManager.I.RemindAll(secili); Yenile(); }, true);
                hepsi.kok.AddToClassList("k-alt-ara");
                ui.Ipucu(hepsi.kok, Dil.L("\"Hatırlat\" ücretsizdir: kuryenin 2 gün boyunca o ekipmanı isteme ihtimali artar."));
            }

            Satir SatirKur(VisualElement ust, EquipmentDef e)
            {
                var r = new Satir { e = e };
                r.s = K.Satir(ust, () => { secili = r.e.kind; secildi = true; Yenile(); });
                r.s.kok.AddToClassList("ke-satir");
                K.Simge(r.s.sol, K.EkipmanSimgesi(e.kind), 45f);
                U.Metin(r.s.ad, e.name);
                U.Metin(r.s.alt, KremEkipmanEtkisi(e.kind));
                // ad ve "Mevsimi" etiketi yan yana
                var a = K.Sira(null, "ke-ad");
                r.s.govde.Insert(0, a);
                a.Add(r.s.ad);
                r.mevsim = K.Etiket(a, Dil.L("Mevsimi"), "mavi");
                var o = K.Kolon(r.s.orta);
                r.sayi = K.Yazi(o, "", "k-orta");
                r.cubuk = K.Cubuk(o, "ince", "ke-cubuk");
                r.dg = K.Dugme(r.s.sag, "", () => { secili = r.e.kind; secildi = true; CourierManager.I.RemindAll(r.e.kind); Yenile(); }, "ke-dg");
                r.tamam = K.SayiSimge(r.s.sag, "tik", 23f, "k-soluk");
                r.tamam.Ayarla(Dil.L("tamam"));
                ui.Ipucu(r.s.govde, () => r.e.name + ": " + r.e.effect);
                ui.Ipucu(o, () => Dil.F("{0} kuryede var · şu an işine yarayıp eksik olan: {1} · depoda {2}", r.var_, r.eksik, CourierManager.I.gearStock[(int)r.e.kind]));
                return r;
            }

            Kisi KisiKur()
            {
                var k = new Kisi { kok = K.Sira(null, "ke-kisi") };
                k.yuz = K.Portre(k.kok, 44f);
                k.ad = K.Yazi(k.kok, "", "k-orta", "k-tek", "k-esnek", "ke-kisi-ad");
                k.not = K.Yazi(k.kok, Dil.L("hatırlatıldı"), "k-soluk", "k-sabit");
                k.zil = K.SimgeliDugme(k.kok, "zil", null, () => { CourierManager.I.RemindGear(k.c, secili); Yenile(); }).kok;
                ui.Ipucu(k.zil, () => k.c != null ? Dil.F("{0}'a hatırlat", k.c.ShortName) : null);
                return k;
            }

            void KisiYenile(Kisi k, Courier c)
            {
                k.c = c;
                k.yuz.Ayarla(c);
                U.Metin(k.ad, c.ShortName);
                bool h = GameClock.I.TotalMinutes < c.gearNudgeUntil;
                U.Goster(k.not, h);
                U.Goster(k.zil, !h);
            }

            string DepoIpucu()
            {
                var cm = CourierManager.I;
                var sb = new System.Text.StringBuilder(Dil.L("Depo"));
                bool bos = true;
                foreach (var e in GameData.Equipment)
                    if (cm.gearStock[(int)e.kind] > 0) { bos = false; sb.Append('\n').Append(cm.gearStock[(int)e.kind]).Append("× ").Append(e.name); }
                if (bos) sb.Append(": ").Append(Dil.L("boş"));
                return sb.ToString();
            }

            static string FiyatIpucu() => Sade.Depozito
                ? Dil.L("Ekipman kısa vadede kârı düşürür ama gider olarak vergiden düşülür; hız, moral, puan ve daha az hastalık/kaza olarak geri döner. ") +
                  Dil.L("Kuryeler mevsime, yağmura ve dikkatlerine göre ister. Şirket depodan verir ya da depoda yoksa satın alır. ") +
                  Dil.L("Kurye ayrılırken ekipmanı iade ederse depozitosu geri ödenir ve ekipman depoya döner; iade etmezse depozito sende kalır. ") +
                  Dil.F("Yeni kuryeler işe başlarken {0} depozitoyla alır.", GameData.StarterKitText)
                : Dil.L("Ekipman kısa vadede kârı düşürür ama gider olarak vergiden düşülür; hız, moral, puan ve daha az hastalık/kaza olarak geri döner. ") +
                  Dil.L("Kuryeler mevsime, yağmura ve dikkatlerine göre ister. Ekipman şirketin malıdır: kurye ayrılırken çoğu zaman iade eder ve ekipman depoya döner, ") +
                  Dil.L("sıradaki kuryeye bedavaya verilir; iade etmezse o ekipman kayıptır. ") +
                  Dil.F("Yeni kuryeler işe başlarken {0} alır.", GameData.StarterKitText);

            /// <summary>Yıpranmış çantası olan kuryeler: basınca listesi açılır, kişi kişi yenilenir (tek tek ücretli).</summary>
            void CantalariYenile()
            {
                K.Balon(yipranmisDg, k =>
                {
                    int n = 0;
                    foreach (var c in CourierManager.I.Couriers)
                    {
                        if (!c.BagWorn || ++n > 8) continue;
                        var cc = c;
                        var s = K.Sira(k, "ke-kisi");
                        K.Yazi(s, c.ShortName, "k-orta", "k-tek", "k-esnek");
                        K.Dugme(s, Ft(GameData.Equip(EquipmentKind.TermalCanta).price), () => { CourierManager.I.ReplaceBag(cc); K.Kapat(); Yenile(); }, "k-ana");
                    }
                }, 300f);
            }

            static bool Mevsimi(EquipmentKind k)
            {
                var s = GameClock.I.Season;
                return k == EquipmentKind.KisMontu ? s == Season.Kis : k == EquipmentKind.YazTisort ? s == Season.Yaz
                     : k == EquipmentKind.Yagmurluk && (s == Season.Ilkbahar || s == Season.Sonbahar);
            }

            static string MevsimIpucu()
            {
                switch (GameClock.I.Season)
                {
                    case Season.Kis: return Dil.L("Kış: montsuz kuryeler yavaşlar, hastalanır, morali her gün düşer.");
                    case Season.Yaz: return Dil.L("Yaz: tişörtsüz kuryeler sıcakta yavaşlar, çabuk yorulur.");
                    case Season.Sonbahar: return Dil.L("Sonbahar: yağmur sezonu, kış yaklaşıyor. Yağmurluk ve mont zamanı.");
                    default: return Dil.L("İlkbahar: yağmur sezonu, yağmurluksuz kuryeler ıslanıp hastalanabilir.");
                }
            }

            public override void Acildi() { secildi = false; sirala = true; }

            bool sirala = true;

            public override void Yenile()
            {
                var cm = CourierManager.I;
                var eco = EconomyManager.I;
                if (cm == null || eco == null || GameClock.I == null) return;
                foreach (var r in satirlar)
                {
                    r.var_ = r.eksik = r.uygun = 0;
                    foreach (var c in cm.Couriers)
                    {
                        if (c.Has(r.e.kind)) { r.var_++; r.uygun++; }
                        else if (CourierManager.Usefulness(c, r.e.kind) >= 0.5f) { r.eksik++; r.uygun++; }
                    }
                    r.yarar = (Mevsimi(r.e.kind) && r.eksik > 0 ? 1000f : 0f) + r.eksik;
                }
                if (sirala)   // yalnız pencere açılırken: oyuncu tıklarken satırlar yer değiştirmesin
                {
                    sirala = false;
                    satirlar.Sort((a, b) => a.yarar != b.yarar ? b.yarar.CompareTo(a.yarar) : ((int)a.e.kind).CompareTo((int)b.e.kind));
                    foreach (var r in satirlar) r.s.kok.BringToFront();
                    if (!secildi) secili = satirlar[0].e.kind;
                }
                foreach (var r in satirlar)
                {
                    bool sec = r.e.kind == secili, m = Mevsimi(r.e.kind);
                    r.s.Secili = sec;
                    U.Goster(r.mevsim, m);
                    U.Metin(r.sayi, r.var_ + " / " + r.uygun);
                    float o = r.uygun > 0 ? r.var_ / (float)r.uygun : 1f;
                    r.cubuk.Ayarla(o, r.eksik == 0 ? K.Yesil : o >= 0.6f ? K.Sari : K.Kirmizi);
                    U.Goster(r.dg, r.eksik > 0);
                    U.Goster(r.tamam.kok, r.eksik == 0);
                    if (r.eksik > 0) U.Metin(r.dg, Dil.F("{0} eksik · Hatırlat", r.eksik));
                    U.Sinif(r.dg, "k-ana", sec);
                }
                DetayYenile(cm, eco);
            }

            void DetayYenile(CourierManager cm, EconomyManager eco)
            {
                var e = GameData.Equip(secili);
                K.SimgeAyarla(dSimge, K.EkipmanSimgesi(secili));
                U.Metin(dAd, e.name);
                U.Metin(dEtki, Mevsimi(secili) ? KremKisa(MevsimIpucu()) : KremEkipmanEtkisi(secili));
                eksikler.Clear();
                int bekleyen = 0;
                foreach (var c in cm.Couriers)
                {
                    if (c.Has(secili) || CourierManager.Usefulness(c, secili) < 0.5f) continue;
                    eksikler.Add(c);
                    if (GameClock.I.TotalMinutes >= c.gearNudgeUntil) bekleyen++;
                }
                dEksik.Ayarla(eksikler.Count.ToString(), eksikler.Count > 0 ? "k-kotu" : null);
                dDepo.Ayarla(cm.gearStock[(int)secili].ToString());
                dFiyat.Ayarla(Ft(e.price));
                bool dep = Sade.Depozito || eco.depositsHeld > 0;
                U.Goster(dDepozito, dep);
                if (dep)
                {
                    long borc = 0;
                    foreach (var c in cm.Couriers) borc += c.depositOwed;
                    U.Metin(dDepozito, Dil.L("Elindeki depozito (iade borcu)") + ": " + Ft(eco.depositsHeld) + (Sade.Depozito ? "\n" + Dil.L("Kuryelerden kesilecek") + ": " + Ft(borc) : ""));
                }

                bool c1 = secili == EquipmentKind.TermalCanta;
                int kirli = 0, yipranmis = 0;
                if (c1) foreach (var c in cm.Couriers) { if (c.hygiene < Courier.HygieneLimit) kirli++; if (c.BagWorn) yipranmis++; }
                if (!Sade.Hijyen) kirli = 0;
                U.Goster(canta, c1 && (kirli > 0 || yipranmis > 0));
                if (c1)
                {
                    U.Metin(dCanta, Sade.Hijyen ? Dil.F("{0} kuryenin çantası kirli · {1} çanta yıpranmış", kirli, yipranmis) : Dil.F("{0} çanta yıpranmış", yipranmis));
                    U.Goster(kirliDg, kirli > 0);
                    U.Goster(yipranmisDg, yipranmis > 0);
                    U.Metin(yipranmisDg, Dil.F("Yenile ({0})", yipranmis));
                }

                kisiler.Esitle(eksikler);
                U.Goster(kisiler.kaydir, eksikler.Count > 0);
                U.Goster(dBos, eksikler.Count == 0);
                U.Goster(hepsi.kok, eksikler.Count > 0);
                hepsi.Ayarla(bekleyen > 0 ? Dil.L("Hepsine hatırlat") : Dil.L("hatırlatıldı"), bekleyen > 0 ? K.AlDurum.Alinir : K.AlDurum.Tamam);
            }
        }
    }
}
