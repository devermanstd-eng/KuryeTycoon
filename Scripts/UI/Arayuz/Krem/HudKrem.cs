using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem HUD'ın sade parçaları (Ornek 6); çatısı UiOyunKrem.cs'te. Stil: Resources/UI/Arayuz/Krem/HudKrem.uss.
    ///  • Hedef kartı: bitmeye en yakın haftalık hedef (senaryo varsa üstünde senaryonun ilerlemesi). Tık: Hedefler.
    ///  • Sıradaki alım: serbest kasanın yettiği en pahalı açık geliştirme, yoksa en yakını ve dolan çubuğu. Düğme alır, kartın
    ///    kendisi Geliştirme'yi açar. Fatura iki günden yakınsa ve alım onu ödenemez yapacaksa düğme parlamaz.
    ///  • Haberler kapalıyken en önemli iki kart. • Saatin gökyüzü (<see cref="KremGokyuzu"/>): yağmur, kar ve fırtınada güneş yok.
    /// </summary>
    public partial class GameUI
    {
        VisualElement kremHedef, kremAlim, kremAlimSimge;
        Label kremSenaryo, kremHedefAd, kremHedefSayi, kremHedefAlt, kremHedefOdul, kremAlimAd, kremAlimEtki;
        K.CubukP kremHedefCubuk;
        K.AlP kremAl;
        UpgradeKind? kremSiradaki;
        float kremAlimAni;

        /// <summary>Sol üstteki hedef kutusu (krem ya da eski): bildirim ve rehber onun üstüne binmez.</summary>
        VisualElement HedefKutusu => kremPara != null ? kremHedef : hedefKok;

        void KremHedefKur()
        {
            kremHedef = U.Tikla(U.El(katHud, "krem-kutu", "krem-hedef"), () => OpenTab(Tab.Hedefler));
            kremSenaryo = K.Yazi(kremHedef, "", "k-vur", "k-sar", "krem-senaryo");
            var s = K.Sira(kremHedef);
            K.Simge(s, "bayrak", 28f);
            kremHedefAd = K.Yazi(s, "", "k-orta", "k-tek", "k-esnek", "k-ara");
            kremHedefSayi = K.Yazi(s, "", "k-orta", "k-sabit", "k-ara");
            kremHedefCubuk = K.Cubuk(kremHedef);
            var a = K.Sira(kremHedef);
            kremHedefAlt = K.Yazi(a, "", "k-soluk", "k-tek", "k-esnek");
            kremHedefOdul = K.Yazi(a, "", "k-iyi", "k-sabit");
            Ipucu(kremHedef, KremHedefIpucu);

            kremAlim = U.Tikla(U.El(katHud, "krem-kutu", "krem-alim"), () => SekmeyeGit(Tab.Gelistirmeler));
            kremAlimSimge = K.Simge(kremAlim, "rota", 40f);
            var g = K.Kolon(kremAlim, "k-esnek", "krem-alim-yazi");
            kremAlimAd = K.Yazi(g, "", "k-tek");
            kremAlimEtki = K.Yazi(g, "", "k-iyi", "k-tek");
            kremAl = K.Al(kremAlim, KremSiradakiniAl);
            Ipucu(kremAlim, KremAlimIpucu);
        }

        string KremHedefIpucu()
        {
            var gm = GoalManager.I;
            if (gm == null) return "";
            var sb = new System.Text.StringBuilder(Dil.F("Haftalık hedefler · {0} gün kaldı", gm.DaysLeft));
            foreach (var g in gm.Goals) sb.Append('\n').Append(g.Title).Append(" · ").Append(g.done ? Dil.L("alındı") : g.ProgressText);
            return sb.ToString();
        }

        string KremAlimIpucu()
        {
            var up = UpgradeManager.I;
            if (up == null || kremSiradaki == null) return "";
            var d = UpgradeManager.Def(kremSiradaki.Value);
            int lv = up.Level(d.kind);
            return lv >= d.MaxLevel ? d.name : d.name + ": " + d.LevelText(lv + 1) + "\n" + d.summary;
        }

        /// <summary>Haftalık hedefin kısa adı (kart ve HUD); uzun hâli Goal.Title ipucunda.</summary>
        static string KremHedefAdi(Goal g)
        {
            int n = g.target;
            switch (g.kind)
            {
                case GoalKind.Teslimat: return Dil.F("{0} teslimat yap", n);
                case GoalKind.YuksekPuan: return Dil.F("{0} kez 4,5+ puan al", n);
                case GoalKind.IptalsizGun: return Dil.F("{0} gün iptalsiz geçir", n);
                case GoalKind.SicakYemek: return Dil.F("{0} sıcak yemek ulaştır", n);
                case GoalKind.YeniSozlesme: return n > 1 ? Dil.F("{0} dükkanla anlaş", n) : Dil.L("Yeni bir dükkanla anlaş");
                case GoalKind.BoostTeslimat: return Dil.F("Boost'ta {0} teslimat", n);
                case GoalKind.YeniKurye: return n > 1 ? Dil.F("{0} yeni kurye katılsın", n) : Dil.L("Yeni bir kurye katılsın");
                case GoalKind.UzakTeslimat: return Dil.F("{0} uzak teslimat", n);
                case GoalKind.MarketTeslimat: return Dil.F("{0} market siparişi", n);
                case GoalKind.GeceTeslimat: return Dil.F("Gece {0} teslimat", n);
                case GoalKind.YagmurTeslimat: return Dil.F("Yağmurda {0} teslimat", n);
                case GoalKind.Bahsis: return Dil.F("{0} bahşiş toplansın", Ft(n));
                case GoalKind.Kar: return Dil.F("{0} teslimat kârı", Ft(n));
                case GoalKind.TopluTeslimat: return Dil.F("{0} toplu teslimat", n);
                default: return Dil.F("{0} zamanında teslimat", n);
            }
        }

        static string KremHedefSimgesi(GoalKind k)
        {
            switch (k)
            {
                case GoalKind.YuksekPuan: return "itibar";
                case GoalKind.IptalsizGun: return "tik";
                case GoalKind.YeniSozlesme: return "isletme";
                case GoalKind.BoostTeslimat: return "enerji";
                case GoalKind.YeniKurye: return "kart";
                case GoalKind.UzakTeslimat: return "rota";
                case GoalKind.MarketTeslimat: case GoalKind.TopluTeslimat: return "koli";
                case GoalKind.GeceTeslimat: return "ay";
                case GoalKind.YagmurTeslimat: return "yagmur";
                case GoalKind.Bahsis: case GoalKind.Kar: return "para";
                case GoalKind.Teslimat: case GoalKind.SicakYemek: return "canta";
                default: return "saat";
            }
        }

        /// <summary>Uzun etki metninin ilk parçası (tamamı ipucunda).</summary>
        static string KremKisa(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            int en = s.Length;
            foreach (var a in kremKesiciler)
            {
                int i = s.IndexOf(a, 1, System.StringComparison.Ordinal);
                if (i > 1 && i < en) en = i;
            }
            return s.Substring(0, en);
        }

        static readonly string[] kremKesiciler = { ", ", "、", "،", "，", " · ", " (", "; ", ". " };

        static string KremGelisimSimgesi(UpgradeKind k)
        {
            switch (k)
            {
                case UpgradeKind.Platform: return "kart";
                case UpgradeKind.Dispatcher: case UpgradeKind.Adres: return "rota";
                case UpgradeKind.Dinlenme: return "kalp";
                case UpgradeKind.Bakim: case UpgradeKind.Otomasyon: return "cark";
                case UpgradeKind.Hijyen: return "canta";
                case UpgradeKind.Reklam: return "megafon";
                case UpgradeKind.Uygulama: return "telefon";
                case UpgradeKind.Ofis: return "sirket";
                case UpgradeKind.Restoran: return "isletme";
                case UpgradeKind.Hub: return "bayrak";
                case UpgradeKind.EFilo: return "motor";
                case UpgradeKind.KargoBisikleti: return "ag_bisiklet";
                case UpgradeKind.Robot: return "pil";
                case UpgradeKind.Akademi: return "kupa";
                case UpgradeKind.Isletme: return "cicek";
                default: return "koli";   // Kargo, PaketDolabi
            }
        }

        /// <summary>HUD'daki alım kartına sığan ad (tamı ipucunda).</summary>
        static string KremGelisimAdi(UpgradeDef d)
        {
            switch (d.kind)
            {
                case UpgradeKind.Platform: return Dil.L("Kurye hesabı");
                case UpgradeKind.Dispatcher: return Dil.L("Dağıtım");
                case UpgradeKind.Dinlenme: return Dil.L("Avantajlar");
                case UpgradeKind.Bakim: return Dil.L("Servisler");
                case UpgradeKind.Hijyen: return Dil.L("Çanta kontrolü");
                case UpgradeKind.Restoran: return Dil.L("Dükkan tableti");
                case UpgradeKind.Adres: return Dil.L("Adres kontrolü");
                case UpgradeKind.Reklam: return Dil.L("Reklam");
                case UpgradeKind.Hub: return Dil.L("Kurye merkezi");
                case UpgradeKind.EFilo: return Dil.L("Elektrikli filo");
                case UpgradeKind.Robot: return Dil.L("Robotlar");
                case UpgradeKind.Kargo: return Dil.L("Kargo");
                case UpgradeKind.Isletme: return Dil.L("İşletmelere");
                case UpgradeKind.Otomasyon: return Dil.L("Otomasyon");
                default: return d.name;
            }
        }

        /// <summary>Alımın iki üç kelimelik yararı; sayılar ve ayrıntı ipucunda (UpgradeManager.effect).</summary>
        static string KremGelisimEtkisi(UpgradeDef d, int lv)
        {
            switch (d.kind)
            {
                case UpgradeKind.Platform: return Dil.F("+{0} hesap", UpgradeManager.I.PlatformEkHesap);
                case UpgradeKind.Ofis: return Dil.L("daha çok destek");
                case UpgradeKind.Dispatcher: return Dil.L("daha az red");
                case UpgradeKind.Uygulama: case UpgradeKind.EFilo: return Dil.L("daha hızlı");
                case UpgradeKind.Dinlenme: case UpgradeKind.Akademi: return Dil.L("moral artar");
                case UpgradeKind.Bakim: return Dil.L("daha az arıza");
                case UpgradeKind.Hijyen: return Dil.L("temiz çanta");
                case UpgradeKind.Restoran: return Dil.L("daha az sıra");
                case UpgradeKind.Adres: return Dil.L("doğru adres");
                case UpgradeKind.Reklam: return Dil.L("daha çok sipariş");
                case UpgradeKind.Hub: return Dil.L("daha az yorgun");
                case UpgradeKind.KargoBisikleti: return Dil.L("+2 paket");
                case UpgradeKind.PaketDolabi: return Dil.L("dolaba teslim");
                case UpgradeKind.Kargo: return Dil.F("günde ~{0} paket", KargoAnlasmasi.GunlukPaket(lv));
                case UpgradeKind.Isletme: return Dil.L("yeni müşteriler");
                case UpgradeKind.Otomasyon: return Dil.L("otomatik ayar");
                default: return KremKisa(d.effect(lv));
            }
        }

        void KremHedefYenile()
        {
            var gm = GoalManager.I;
            bool gor = TrackerVisible;
            U.Goster(kremHedef, gor);
            if (gor)
            {
                bool senaryo = Senaryo.HedefVar;
                U.Goster(kremSenaryo, senaryo);
                if (senaryo)
                {
                    U.Metin(kremSenaryo, Senaryo.IlerlemeYazisi);
                    K.Ton(kremSenaryo, Senaryo.Durum == 1 ? "k-iyi" : Senaryo.Durum == 2 ? "k-kotu" : "k-vur");
                }
                int biten = 0;
                foreach (var x in gm.Goals) if (x.done) biten++;
                var g = TrackerGoals()[0];   // bitmemişler içinde en yakını; hepsi bittiyse sonuncusu
                bool hepsi = biten == gm.Goals.Count;
                U.Metin(kremHedefAd, hepsi ? Dil.L("Bu haftanın hedefleri bitti") : KremHedefAdi(g));
                U.Metin(kremHedefSayi, hepsi ? "" : g.ProgressText);
                kremHedefCubuk.Ayarla(hepsi ? 1f : g.Progress01, K.Yesil);
                U.Metin(kremHedefAlt, Dil.F("Haftanın hedefi {0}/{1}", biten, gm.Goals.Count));
                U.Metin(kremHedefOdul, hepsi ? "" : Dil.F("ödül {0}", Ft(g.reward)));
            }

            // sıradaki alım: saniyede bir seçilir, düğme her yenilemede
            var up = UpgradeManager.I;
            var eco = EconomyManager.I;
            bool acik = !panelOpen && up != null && eco != null && TabOpen(Tab.Gelistirmeler);
            if (acik && Time.unscaledTime >= kremAlimAni)
            {
                kremAlimAni = Time.unscaledTime + 1f;
                KremSiradakiniSec(up, eco);
            }
            int bedel = acik && kremSiradaki != null ? up.NextCost(kremSiradaki.Value) : -1;
            U.Goster(kremAlim, bedel >= 0);
            if (bedel < 0) return;
            // hedef kartının altında (senaryo satırı kartı uzatabilir)
            float y = gor && kremHedef.layout.height > 1f ? kremHedef.layout.yMax + 12f : 112f;
            if (kremAlim.style.top != y) kremAlim.style.top = y;
            var f = Faturalar.I != null && Faturalar.Etkin ? Faturalar.I.Siradaki : null;
            bool fatura = f != null && Faturalar.I.KalanGun(f) <= 2 && eco.FreeCash - bedel < f.Kalan;
            kremAl.parlak = !fatura;
            kremAl.Ayarla(bedel, eco.FreeCash);
        }

        void KremSiradakiniSec(UpgradeManager up, EconomyManager eco)
        {
            UpgradeKind? al = null, yakin = null;
            int enPahali = -1, enUcuz = int.MaxValue;
            foreach (var d in UpgradeManager.Defs)
            {
                int c = up.NextCost(d.kind);
                if (c < 0 || up.IsLocked(d.kind)) continue;
                if (c <= eco.FreeCash) { if (c > enPahali) { enPahali = c; al = d.kind; } }
                else if (c < enUcuz) { enUcuz = c; yakin = d.kind; }
            }
            kremSiradaki = al ?? yakin;
            if (kremSiradaki == null) return;
            var s = UpgradeManager.Def(kremSiradaki.Value);
            K.SimgeAyarla(kremAlimSimge, KremGelisimSimgesi(s.kind));
            U.Metin(kremAlimAd, KremGelisimAdi(s));
            U.Metin(kremAlimEtki, KremGelisimEtkisi(s, up.Level(s.kind) + 1));
        }

        void KremSiradakiniAl()
        {
            var up = UpgradeManager.I;
            if (up == null || kremSiradaki == null) return;
            var kind = kremSiradaki.Value;
            int cost = up.NextCost(kind);
            if (cost < 0 || up.IsLocked(kind)) return;
            var d = UpgradeManager.Def(kind);
            int lv = up.Level(kind);
            ConfirmIfExpensive(cost, Dil.L("Geliştirme"),
                Dil.F("{0}. Kurulum {1}, sonra günlük {2} gider. Serbest kasan {3}. Kurulum bedeli geri gelmez.", d.name + ": " + d.LevelText(lv + 1), Ft(cost), Ft(d.DailyAt(lv + 1)), Ft(EconomyManager.I.FreeCash)),
                () => { up.Buy(kind); kremAlimAni = 0f; });
        }

        // ------------------------------------------------------------------ haber kartları

        DurumOge kremUyariOge;
        readonly List<DurumOge> kremKartSecim = new List<DurumOge>();

        /// <summary>Haberler kapalıyken sağda yalnız en önemli iki kart kalır; yer varsa "Dikkat" listesinin ilk uyarısı da kart olur.</summary>
        void KremKartlariKisalt()
        {
            kremKartSecim.Clear();
            // elle atama kartı varken "kurye bekliyor" uyarısı aynı şeyi ikinci kez söyler: sıradaki uyarı gelir
            bool elle = false;
            foreach (var o in durumGoster) if (o.anahtar == "elle") elle = true;
            int sec = -1;
            for (int i = 0; i < uyarilar.Count && sec < 0; i++) if (!(elle && uyarilar[i].bekleyen)) sec = i;
            if (sec >= 0)
            {
                var ilk = uyarilar[sec];
                if (kremUyariOge == null) kremUyariOge = new DurumOge { anahtar = "dikkat0", simge = Icons.Kind.Warning };
                kremUyariOge.tik = () => UyariyaGit(ilk);
                kremUyariOge.baslik = ilk.metin;
                kremUyariOge.renk = ilk.renk == UITheme.Bad ? U.Kotu : Turuncu;
                durumGoster.Insert(0, kremUyariOge);
            }
            for (int onem = 0; onem < 3; onem++)
                foreach (var o in durumGoster)
                    if (kremKartSecim.Count < 2 && o != durumDaha && DurumOnemi(o) == onem) kremKartSecim.Add(o);
            durumGoster.Clear();
            durumGoster.AddRange(kremKartSecim);
        }

        // ------------------------------------------------------------------ saatin gökyüzü

        /// <summary>
        /// Yuvarlak saatin üst dilimindeki hava. Güneş / ay yalnız açık havada tam görünür, bulutluda bulutun arkasında kalır; yağmur, kar
        /// ve fırtınada çizilmez, yerine damla, tane ya da şimşek. Konumlar 240 birimlik taslağın noktaları (merkez 120, yarıçap 115).
        /// </summary>
        static class KremGokyuzu
        {
            static readonly Color Murekkep = new Color32(43, 29, 58, 255), Sari = new Color32(255, 195, 31, 255), Ay = new Color32(236, 236, 250, 255),
                BulutOn = new Color32(232, 235, 242, 255), BulutArka = new Color32(205, 211, 224, 255), Koyu = new Color32(168, 175, 194, 255),
                KoyuArka = new Color32(142, 150, 172, 255), Damla = new Color32(59, 110, 166, 255);

            static Painter2D p;
            static Vector2 o;
            static float k;

            static Vector2 N(float x, float y) => o + new Vector2(x - 120f, y - 120f) * k;

            static void Daire(Vector2 m, float y, Color c) { p.fillColor = c; p.BeginPath(); p.Arc(m, y, 0f, 360f); p.Fill(); }

            static void Boya(Color c)
            {
                p.ClosePath();
                p.fillColor = c; p.Fill();
                p.strokeColor = Murekkep; p.lineWidth = 3.4f * k; p.lineJoin = LineJoin.Round; p.Stroke();
            }

            // bulut = üst üste daireler + düz taban (x, y, yarıçap); önce kontur boyunda koyu, sonra dolgu.
            // Eğri yolun konturu oyunda sivri üçgen taşırıyordu; daireler taşmaz.
            static readonly float[] onBulut = { 74, 55, 13, 95, 45, 19, 116, 51, 14, 128, 58, 10 },
                                    arkaBulut = { 140, 47, 12, 155, 50, 13, 168, 57, 8 };

            static void Bulut(float[] d, float x0, float x1, float y0, float y1, Color c)
            {
                for (int kat = 0; kat < 2; kat++)
                {
                    float e = kat == 0 ? 3f : 0f;
                    var renk = kat == 0 ? Murekkep : c;
                    for (int i = 0; i < d.Length; i += 3) Daire(N(d[i], d[i + 1]), (d[i + 2] + e) * k, renk);
                    p.fillColor = renk;
                    p.BeginPath(); p.MoveTo(N(x0, y0)); p.LineTo(N(x1, y0)); p.LineTo(N(x1, y1 + e)); p.LineTo(N(x0, y1 + e)); p.ClosePath(); p.Fill();
                }
            }

            static void Bulutlar(Color on, Color arka)
            {
                Bulut(arkaBulut, 140, 168, 50, 65, arka);
                Bulut(onBulut, 74, 128, 50, 68, on);
            }

            /// <summary>Güneş ya da ay; gok: ayın lekelerine karışan gökyüzü rengi.</summary>
            static void Gokcismi(Vector2 m, bool gece, Color gok, bool soguk)
            {
                float y = 16f * k;
                Daire(m, y, Murekkep);
                Daire(m, y - 2.6f * k, gece ? Ay : soguk ? Color.Lerp(Sari, Color.white, 0.45f) : Sari);
                if (gece) { Daire(m + new Vector2(4f, -3f) * k, 4.5f * k, Color.Lerp(Ay, gok, 0.35f)); Daire(m + new Vector2(-5f, 4f) * k, 3f * k, Color.Lerp(Ay, gok, 0.35f)); }
            }

            internal static void Ciz(Painter2D painter, Vector2 merkez, float r, float g, float saat, WeatherKind hava, Color gok)
            {
                p = painter; o = merkez; k = r / 115f;
                bool gece = saat < 6f || saat >= 20f;
                bool kapali = hava == WeatherKind.Yagmurlu || hava == WeatherKind.Karli || hava == WeatherKind.Firtina;
                if (!kapali)
                {
                    bool bulutlu = hava == WeatherKind.Bulutlu;
                    // güneş 6–20 arası soldan sağa, gece ay; bulutluda bulutların arkasında sabit
                    float u = gece ? Mathf.Repeat(saat - 20f, 24f) / 10f : (saat - 6f) / 14f;
                    float ac = Mathf.Lerp(212f, 328f, Mathf.Clamp01(u)) * Mathf.Deg2Rad;
                    var m = bulutlu ? N(140, 38) : o + new Vector2(Mathf.Cos(ac), Mathf.Sin(ac)) * (g * 0.76f);
                    Gokcismi(m, gece, gok, hava == WeatherKind.Soguk);
                    if (bulutlu) Bulutlar(BulutOn, BulutArka);
                    else if (hava == WeatherKind.Soguk)
                        for (int i = 0; i < 3; i++) Daire(u < 0.5f ? N(142 + i * 17, 60 + (i % 2) * 14) : N(66 + i * 17, 60 + (i % 2) * 14), 3f * k, Color.white);
                    return;
                }
                bool firtina = hava == WeatherKind.Firtina;
                Bulutlar(firtina ? Koyu : BulutOn, firtina ? KoyuArka : BulutArka);
                if (hava == WeatherKind.Karli)
                {
                    for (int i = 0; i < 5; i++) Daire(N(72 + i * 21, i % 2 == 0 ? 76 : 83), 3.6f * k, Color.white);
                    return;
                }
                p.strokeColor = Damla; p.lineWidth = 4.4f * k; p.lineCap = LineCap.Round;
                for (int i = 0; i < 5; i++)
                {
                    if (firtina && i == 2) continue;   // ortada şimşek
                    p.BeginPath(); p.MoveTo(N(72 + i * 20.5f, 74)); p.LineTo(N(68 + i * 20.5f, 84)); p.Stroke();
                }
                if (!firtina) return;
                p.BeginPath();
                p.MoveTo(N(116, 58)); p.LineTo(N(102, 77)); p.LineTo(N(111, 77)); p.LineTo(N(106, 91)); p.LineTo(N(125, 71)); p.LineTo(N(115, 71)); p.LineTo(N(122, 58));
                Boya(Sari);
            }
        }
    }
}
