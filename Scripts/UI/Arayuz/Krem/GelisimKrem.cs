using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Şirket › Geliştirme. İki görünüm: Ağaç ve Liste (ilk açılışta ağaç, son seçim hatırlanır).
    ///  • Ağaç pencerenin içinde: ortada ofis, sağda ve solda dörder ana dal; dalın devamı yuvarlak düğümler. Veri ve satın alma
    ///    GelisimAgaci / UiAgac.cs ile ortak (AgacDurumu, AgacAl); yalnız yerleşim buraya özgü: görünen düğümlere göre hesaplanır,
    ///    yeni düğüm açılınca ötekiler yumuşakça yer açar. Alınmamış bir düğümün arkasında yalnız bir "?" görünür.
    ///  • Sürükle: kaydır · tekerlek: yakınlaştır · tıkla: seç · çift tıkla: al. Elle oynatılana dek ağaç alana kendisi sığar.
    ///  • Sağda seçilinin ayrıntısı ve tek ana düğme; küçültme ••• menüsünde. Altta sıradaki bölge ve şirketi satma.
    /// Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/GelisimKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme GelisimKremKur() => new GelisimKrem();

        /// <summary>Geliştirme düğümünün küçük simgesi.</summary>
        static string GelisimSimgesi(AgacDugum d)
        {
            if (d.argeMerkez) return "deney";
            if (d.arge != null)
                switch (d.arge)
                {
                    case "rota": return "rota";
                    case "termal": return "canta";
                    case "batarya": return "pil";
                    case "talep": return "grafik";
                    case "uygulama2": return "telefon";
                    case "uzaktan": return "saat";
                    case "fiyat": return "para";
                    case "bulut": return "cark";
                    default: return "deney";
                }
            if (!d.buyuk)
                switch (d.tip)
                {
                    case BonusTip.Komisyon: return "para";
                    case BonusTip.Siparis: return "canta";
                    case BonusTip.Hiz: return "enerji";
                    case BonusTip.Basvuru: return "kart";
                    case BonusTip.Moral: return "mutlu";
                    default: return "saat";
                }
            switch (d.kind)
            {
                case UpgradeKind.Platform: return "kart";
                case UpgradeKind.Ofis: return "sirket";
                case UpgradeKind.Dispatcher: return "rota";
                case UpgradeKind.Uygulama: return "telefon";
                case UpgradeKind.Dinlenme: return "kalp";
                case UpgradeKind.Bakim: return "ag_ekipman";
                case UpgradeKind.Hijyen: return "canta";
                case UpgradeKind.Restoran: return "isletme";
                case UpgradeKind.Adres: return "bayrak";
                case UpgradeKind.Reklam: return "megafon";
                case UpgradeKind.Hub: return "dukkan";
                case UpgradeKind.EFilo: return "ag_bisiklet";
                case UpgradeKind.KargoBisikleti: return "skuter";
                case UpgradeKind.PaketDolabi: return "koli";
                case UpgradeKind.Robot: return "pil";
                case UpgradeKind.Kargo: return "koli";
                case UpgradeKind.Akademi: return "kupa";
                case UpgradeKind.Otomasyon: return "cark";
                default: return "cicek";
            }
        }

        /// <summary>Ağaçtaki dal kartının kısa adı (tam adı ipucunda ve sağ panelde).</summary>
        static string GelisimKisaAd(AgacDugum d)
        {
            if (d.argeMerkez) return "Ar-Ge";
            if (!d.buyuk) return d.Ad;   // küçük düğüm ve Ar-Ge projesinde kind boş
            switch (d.kind)
            {
                case UpgradeKind.Platform: return Dil.L("Kurye hesabı");
                case UpgradeKind.Dispatcher: return Dil.L("Dağıtım");
                case UpgradeKind.Dinlenme: return Dil.L("Avantajlar");
                case UpgradeKind.Restoran: return Dil.L("Tablet");
                case UpgradeKind.Reklam: return Dil.L("Reklam");
                case UpgradeKind.Kargo: return Dil.L("Kargo");
                case UpgradeKind.Isletme: return Dil.L("İşletmelere");
                default: return d.Ad;
            }
        }

        /// <summary>"{0} kalır · {1} gün sonra fatura var": alımdan sonra ne kaldığı. riskli: alım yaklaşan faturayı ödenemez yapıyor.</summary>
        static string AlimdanSonra(long bedel, out bool riskli)
        {
            riskli = false;
            long serbest = EconomyManager.I.FreeCash;
            var f = Faturalar.I;
            var s = f != null && Faturalar.Etkin ? f.Siradaki : null;
            string m = serbest >= bedel ? Dil.F("{0} kalır", Ft(serbest - bedel)) : Dil.F("{0} eksik", Ft(bedel - serbest));
            if (s == null || serbest < bedel) return m;
            int gun = Mathf.Max(0, f.KalanGun(s));
            riskli = gun <= 2 && serbest >= s.Kalan && serbest - bedel < s.Kalan;
            return m + " · " + (gun == 0 ? Dil.L("fatura bugün") : Dil.F("{0} gün sonra fatura", gun));
        }

        class GelisimKrem : KremSekmeB
        {
            const string GorunumAnahtari = "KuryeTycoon.GelistirmeGorunumu";   // 0 ağaç, 1 liste
            const float EnKucukZoom = 0.92f;   // yazılar 16,7 birim: bundan küçülmez (1080p'de 18 px), sığmayan ağaç kaydırılır
            const float SatirAra = 92f, KartX = 184f, YuvarX = 336f, YuvarAra = 92f, KartEn = 214f, KartBoy = 78f, YuvarBoy = 50f, GizliBoy = 38f, MerkezBoy = 98f;
            const float Orta = 1600f;   // tuvalin ortası (merkez düğüm)

            int gorunum;
            AgacDugum secili;
            bool seciliGizli;
            K.SecenekP gorunumSec;

            // ---- ağaç
            class Dugum
            {
                public string anahtar;
                public AgacDugum d, ust;
                public bool gizli, kart, merkez;
                public VisualElement kok, hale, simge, kilit;
                public Label ad, alt, fiyat;
                public K.SeviyeP sev;
                public Vector2 yer, hedef;
                public AgDurum durum;
                public float patlama = -10f, sallanma = -10f;
                public bool canli;
            }

            VisualElement agac, tuval, cizgi, efekt;
            Button ortala;
            readonly VisualElement[] kenarOk = new VisualElement[4];   // sol, sağ, üst, alt: ağaç o yanda sürüyor
            float agX0, agX1, agY0, agY1;   // ağacın kapladığı yer (merkeze göre)
            readonly Dictionary<string, Dugum> dugumler = new Dictionary<string, Dugum>();
            readonly List<Dugum> gorunen = new List<Dugum>();
            readonly List<string> silinecek = new List<string>();
            readonly Dictionary<string, List<AgacDugum>> cocuklar = new Dictionary<string, List<AgacDugum>>();
            static readonly List<AgacDugum> cocukYok = new List<AgacDugum>();
            string yerlesimImza = "";
            float zoom = 1f;
            Vector2 kay;
            bool elle, basildi, surukluyor, sigdir = true;
            Vector2 basYer, basKay;
            readonly List<Vector2> akis = new List<Vector2>();
            float akisBas = -10f, sonKare;
            readonly List<(VisualElement e, Vector2 p, Vector2 v, float bas, float omur)> parcalar = new List<(VisualElement, Vector2, Vector2, float, float)>();

            // ---- liste
            class ListeSatiri { public K.SatirP s; public VisualElement simge; public K.SeviyeP sev; public Label a, b; public VisualElement ok; public K.AlP al; public AgacDugum d; }
            VisualElement listeKap;
            K.Sanal<string, AgacDugum, ListeSatiri> liste;
            readonly List<AgacDugum> listeOge = new List<AgacDugum>();
            AgacDugum hijyen;   // ağaçta yeri kapalıyken alınmış çanta kontrolü (Sade.Hijyen) listede kalır

            // ---- sağ panel
            KB.BaslikP bas;
            K.SeviyeP basSev;
            Label soru;
            string soruMetni = "";
            Button menu;
            K.SimdiSonraP ss;
            string ssIpucu = "";
            KB.BilgiP ek, gider, sure;
            VisualElement projeKap;
            U.Liste<string, ArGe.Proje, KB.KutucukP> projeler;
            K.AlP al;
            Label alAlt;

            // ---- alt şerit
            K.HedefP hedef;
            VisualElement satKart;
            Label satAlt;

            protected override void Kur()
            {
                gorunum = Mathf.Clamp(PlayerPrefs.GetInt(GorunumAnahtari, 0), 0, 1);
                gorunumSec = K.Secenek(Sag(), new[] { Dil.L("Ağaç"), Dil.L("Liste") }, () => gorunum, v =>
                {
                    gorunum = v;
                    PlayerPrefs.SetInt(GorunumAnahtari, v);
                    PlayerPrefs.Save();
                    Hemen();
                });

                var (sol, sag) = K.IkiBolme(kok);
                AgacKur(sol);
                ListeKur(sol);
                SagKur(sag);

                var serit = U.Gecirgen(kok, "gk-alt");
                hedef = K.HedefCubugu(serit, "bayrak");
                hedef.kok.AddToClassList("gk-hedef");
                U.Tikla(hedef.kok, () => ui.SekmeyeGit(Tab.Dukkanlar));
                satKart = U.Tikla(K.Kart(serit, "k-serit", "gk-sat"), () => ui.KremDokum(Dil.L("Şirketin değeri"), SirketDokumu));
                K.Simge(satKart, "itibar", 28f);
                K.Yazi(satKart, Dil.L("Şirketi sat"), "gk-sat-ad");
                satAlt = K.Yazi(satKart, "", "k-soluk", "k-tek", "gk-sat-alt");
                ui.Ipucu(satKart, () => { string e = Marka.SatisEngeli; return e.Length > 0 ? Dil.F("Satış için: {0}.", e) : satAlt.text; });
            }

            public override void Acildi()
            {
                base.Acildi();
                sigdir = !elle;
                if (secili == null || GelisimAgaci.Sahip(secili.id)) Sec(OnerilenDugum(), false);
            }

            /// <summary>Paranın yettiği en pahalı açık geliştirme; yoksa en ucuzu.</summary>
            AgacDugum OnerilenDugum()
            {
                AgacDugum en = null, ucuz = null;
                long enB = -1, ucuzB = long.MaxValue;
                foreach (var d in GelisimAgaci.Dugumler)
                {
                    var dr = Durum(d);
                    if (dr != AgDurum.Alinir && dr != AgDurum.Pahali) continue;
                    long b = ui.AgacBedel(d);
                    if (dr == AgDurum.Alinir && b > enB) { en = d; enB = b; }
                    if (b < ucuzB) { ucuz = d; ucuzB = b; }
                }
                return en ?? ucuz ?? GelisimAgaci.Bul(GelisimAgaci.Merkez);
            }

            void Sec(AgacDugum d, bool gizli)
            {
                secili = d;
                seciliGizli = gizli;
            }

            /// <summary>Düğümün durumu; merkezdeki ofis de öteki geliştirmeler gibi (alınır, pahalı, kilitli, en üst).</summary>
            AgDurum Durum(AgacDugum d)
            {
                if (d.id != GelisimAgaci.Merkez) return ui.AgacDurumu(d);
                var up = UpgradeManager.I;
                long b = up.NextCost(d.kind);
                return b < 0 ? AgDurum.Max : up.IsLocked(d.kind) ? AgDurum.Kilit : EconomyManager.I.FreeCash >= b ? AgDurum.Alinir : AgDurum.Pahali;
            }

            static string KilitNedeni(AgacDugum d)
            {
                if (d.arge != null) { var p = ArGe.Bul(d.arge); return ArGe.I != null && p != null ? ArGe.I.Engel(p) : ""; }
                return d.buyuk ? UpgradeManager.I.LockReason(d.kind) : "";
            }

            /// <summary>Bölge bekliyorsa "2. bölge", değilse nedenin kendisi.</summary>
            static string KilitKisa(AgacDugum d)
            {
                if (d.buyuk)
                {
                    var def = UpgradeManager.Def(d.kind);
                    int sonraki = UpgradeManager.I.Level(d.kind) + 1;
                    int b = sonraki <= def.MaxLevel ? def.ReqDistrict(sonraki) : 0;
                    if (b > CityMap.I.UnlockLevel) return Dil.F("{0}. bölge", b);
                }
                return KilitNedeni(d);
            }

            void Al(AgacDugum d)
            {
                if (d == null || d.argeMerkez) return;
                var dr = Durum(d);
                if (dr == AgDurum.Surer)
                {
                    // Sıradaki projeye basmak onu sıradan çıkarır; araştırılan proje durdurulamaz
                    if (d.arge != null && ArGe.I != null && ArGe.I.Sira.Contains(d.arge)) { ArGe.I.SiradanCikar(d.arge); Hemen(); }
                    return;
                }
                if (dr != AgDurum.Alinir) { Olmadi(d); if (dr == AgDurum.Pahali) GameSounds.Play(Sfx.Kotu); return; }
                ui.AgacAl(d, () => Oldu(d), () => Olmadi(d));
            }

            void Olmadi(AgacDugum d) { if (dugumler.TryGetValue(d.id, out var g)) g.sallanma = Time.unscaledTime; }

            void Oldu(AgacDugum d)
            {
                int lv = ui.AgacSeviye(d, out int mx);
                GameSounds.Play(lv >= mx ? Sfx.Buyuk : Sfx.Iyi);
                if (dugumler.TryGetValue(d.id, out var g))
                {
                    float t = Time.unscaledTime;
                    g.patlama = t;
                    Color c = d.dal >= 0 ? GelisimAgaci.DalRenkleri[d.dal] : UITheme.Accent;
                    for (int i = 0; i < 14; i++)
                    {
                        float a = i / 14f * Mathf.PI * 2f + UnityEngine.Random.Range(-0.2f, 0.2f), hiz = UnityEngine.Random.Range(90f, 170f), s = UnityEngine.Random.Range(6f, 11f);
                        var e = U.Gecirgen(efekt, "gk-parca");
                        e.style.width = s; e.style.height = s;
                        e.style.backgroundColor = i % 3 == 0 ? K.Sari : c;
                        parcalar.Add((e, g.hedef, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * hiz, t, UnityEngine.Random.Range(0.5f, 0.8f)));
                    }
                    // Merkezden düğüme akan ışık
                    akis.Clear();
                    for (var x = d; x != null; x = UstOf(x))
                    {
                        if (dugumler.TryGetValue(x.id, out var y)) akis.Insert(0, y.hedef);
                        if (x.id == GelisimAgaci.Merkez) break;
                    }
                    akisBas = t;
                }
                Hemen();
            }

            static AgacDugum UstOf(AgacDugum d) => d.id == GelisimAgaci.Merkez ? null : GelisimAgaci.Bul(d.ust ?? GelisimAgaci.Merkez);

            // ================================================================== ağaç

            void AgacKur(VisualElement ust)
            {
                agac = K.Kart(ust, "gk-agac");
                tuval = U.Gecirgen(agac, "gk-tuval");
                tuval.style.transformOrigin = new TransformOrigin(0, 0);
                cizgi = U.Gecirgen(tuval, "gk-tuval");
                cizgi.generateVisualContent += CizgileriCiz;
                efekt = U.Gecirgen(tuval, "gk-tuval");
                ortala = K.Dugme(agac, Dil.L("Ortala"), () => { elle = false; sigdir = true; }, "gk-ortala");

                cocuklar.Clear();
                foreach (var d in GelisimAgaci.Dugumler)
                {
                    if (d.ust == null) continue;
                    if (!cocuklar.TryGetValue(d.ust, out var l)) cocuklar[d.ust] = l = new List<AgacDugum>();
                    l.Add(d);
                }

                for (int i = 0; i < 4; i++)
                {
                    int yon = i;
                    kenarOk[i] = U.Tikla(U.El(agac, "gk-kenar", new[] { "sol", "sag", "ust", "alt" }[i]), () => KenaraKay(yon));
                    K.Simge(kenarOk[i], "ok", 20f);
                    U.Goster(kenarOk[i], false);
                }

                agac.RegisterCallback<PointerDownEvent>(e =>
                {
                    basildi = true; surukluyor = false;
                    basYer = e.position; basKay = kay;
                }, TrickleDown.TrickleDown);
                agac.RegisterCallback<PointerMoveEvent>(e =>
                {
                    if (!basildi) return;
                    Vector2 fark = (Vector2)e.position - basYer;
                    if (!surukluyor && fark.magnitude > 6f) { surukluyor = true; elle = true; sigdir = false; agac.CapturePointer(e.pointerId); }
                    if (surukluyor) { kay = basKay + fark; GorunumYaz(); }
                });
                agac.RegisterCallback<PointerUpEvent>(e =>
                {
                    basildi = false;
                    if (agac.HasPointerCapture(e.pointerId)) agac.ReleasePointer(e.pointerId);
                });
                agac.RegisterCallback<PointerCaptureOutEvent>(_ => basildi = false);
                agac.RegisterCallback<WheelEvent>(e =>
                {
                    float yeni = Mathf.Clamp(zoom * (e.delta.y > 0 ? 0.9f : 1.1f), EnKucukZoom, 1.6f);
                    Vector2 m = agac.WorldToLocal((Vector2)e.mousePosition), q = (m - kay) / zoom;
                    zoom = yeni;
                    kay = m - q * zoom;
                    elle = true;
                    sigdir = false;
                    GorunumYaz();
                    e.StopPropagation();
                });
                agac.RegisterCallback<GeometryChangedEvent>(_ => { if (!elle) sigdir = true; });
                agac.schedule.Execute(Kare).Every(16);
            }

            void AlaniOlc()
            {
                agX0 = agX1 = agY0 = agY1 = 0f;
                foreach (var g in gorunen)
                {
                    float a = En(g) / 2f, b = Boy(g) / 2f;
                    agX0 = Mathf.Min(agX0, g.hedef.x - a); agX1 = Mathf.Max(agX1, g.hedef.x + a);
                    agY0 = Mathf.Min(agY0, g.hedef.y - b); agY1 = Mathf.Max(agY1, g.hedef.y + b + (g.fiyat != null ? 22f : 0f));
                }
            }

            const float KenarPay = 13f;

            /// <summary>Bir eksende kaydırma: ağaç sığıyorsa ortada, sığmıyorsa kenarı görünür alanın içine girmez.</summary>
            static float EksenSinirla(float k, float en, float a0, float a1, float z)
            {
                float enCok = KenarPay - (Orta + a0) * z, enAz = en - KenarPay - (Orta + a1) * z;
                return enAz >= enCok ? (enAz + enCok) / 2f : Mathf.Clamp(k, enAz, enCok);
            }

            Vector2 Sinirla(Vector2 k, float z) =>
                new Vector2(EksenSinirla(k.x, agac.layout.width, agX0, agX1, z), EksenSinirla(k.y, agac.layout.height, agY0, agY1, z));

            void KenaraKay(int yon)
            {
                float w = agac.layout.width * 0.6f, h = agac.layout.height * 0.6f;
                kay += yon == 0 ? new Vector2(w, 0f) : yon == 1 ? new Vector2(-w, 0f) : yon == 2 ? new Vector2(0f, h) : new Vector2(0f, -h);
                elle = true;
                sigdir = false;
                GorunumYaz();
            }

            void GorunumYaz()
            {
                float w = agac.layout.width, h = agac.layout.height;
                if (w > 10f && h > 10f)
                {
                    if (!sigdir) kay = Sinirla(kay, zoom);
                    U.Goster(kenarOk[0], kay.x + (Orta + agX0) * zoom < -2f);
                    U.Goster(kenarOk[1], kay.x + (Orta + agX1) * zoom > w + 2f);
                    U.Goster(kenarOk[2], kay.y + (Orta + agY0) * zoom < -2f);
                    U.Goster(kenarOk[3], kay.y + (Orta + agY1) * zoom > h + 2f);
                }
                tuval.style.translate = new Translate(kay.x, kay.y);
                tuval.style.scale = new Scale(new Vector3(zoom, zoom, 1f));
                U.Goster(ortala, elle);
            }

            Dugum DugumAl(string anahtar, AgacDugum d, AgacDugum ust, bool gizli, bool kart, Vector2 hedefYer)
            {
                if (!dugumler.TryGetValue(anahtar, out var g))
                {
                    g = new Dugum { anahtar = anahtar, d = d, ust = ust, gizli = gizli, kart = kart, merkez = d.id == GelisimAgaci.Merkez };
                    DugumKur(g);
                    // Yeni açılan düğüm üst düğümünün yerinden çıkıp yerine kayar
                    g.yer = yerlesimImza.Length > 0 && ust != null && dugumler.TryGetValue(ust.id, out var u) ? u.yer : hedefYer;
                    dugumler[anahtar] = g;
                    Konumla(g);
                }
                g.hedef = hedefYer;
                g.canli = true;
                gorunen.Add(g);
                return g;
            }

            void DugumKur(Dugum g)
            {
                g.hale = U.Gecirgen(tuval, "gk-hale");
                g.kok = U.El(tuval, "gk-dugum", g.merkez ? "merkez" : g.kart ? "kart" : "yuvar");
                if (g.gizli) g.kok.AddToClassList("kucuk");
                g.kok.AddToClassList(GameSounds.TiklanirSinifi);
                g.kok.style.transformOrigin = new TransformOrigin(Length.Percent(50), Length.Percent(50));
                float en = En(g), boy = Boy(g);
                g.hale.style.width = en + 14f; g.hale.style.height = boy + 14f;
                U.Goster(g.hale, false);
                if (g.gizli) K.Yazi(g.kok, "?", "k-orta", "k-soluk");
                else if (g.merkez)
                {
                    g.simge = K.Simge(g.kok, GelisimSimgesi(g.d), 58f);
                    g.ad = K.Yazi(g.kok, "", "gk-merkez-ad");
                }
                else if (g.kart)
                {
                    g.simge = K.Simge(g.kok, GelisimSimgesi(g.d), 44f);
                    var k = K.Kolon(g.kok, "gk-kart-yazi");
                    g.ad = K.Yazi(k, GelisimKisaAd(g.d), "k-tek", "gk-kart-ad");
                    var r = K.Sira(k);
                    g.kilit = K.Simge(r, "kilit", 17f);
                    g.alt = K.Yazi(r, "", "k-tek", "gk-kart-alt");
                    g.sev = K.Seviye(r);
                    g.sev.kok.AddToClassList("kb-sev");
                }
                else g.simge = K.Simge(g.kok, GelisimSimgesi(g.d), 30f);
                if (!g.kart && !g.merkez) g.fiyat = K.Yazi(tuval, "", "gk-fiyat");
                ui.Ipucu(g.kok, () => g.gizli && g.ust.argeMerkez ? Dil.L("proje seç") : g.gizli ? Dil.F("Önce \"{0}\" al; sonra ne olduğu görünür.", g.ust.Ad)
                                       : g.durum == AgDurum.Kilit && !g.merkez ? g.d.Ad + "\n" + KilitNedeni(g.d) : g.d.Ad);
                g.kok.RegisterCallback<ClickEvent>(e =>
                {
                    if (e.button != 0 || surukluyor) return;
                    Sec(g.gizli ? g.ust : g.d, g.gizli && !g.ust.argeMerkez);
                    if (seciliGizli) g.sallanma = Time.unscaledTime;
                    else if (!g.gizli && e.clickCount == 2) Al(g.d);
                    Hemen();
                    e.StopPropagation();
                });
                efekt.BringToFront();
            }

            static float En(Dugum g) => g.merkez ? MerkezBoy : g.kart ? KartEn : g.gizli ? GizliBoy : YuvarBoy;
            static float Boy(Dugum g) => g.merkez ? MerkezBoy : g.kart ? KartBoy : g.gizli ? GizliBoy : YuvarBoy;

            void Konumla(Dugum g)
            {
                float x = Orta + g.yer.x, y = Orta + g.yer.y, en = En(g), boy = Boy(g);
                g.kok.style.left = x - en / 2f; g.kok.style.top = y - boy / 2f;
                g.hale.style.left = x - en / 2f - 7f; g.hale.style.top = y - boy / 2f - 7f;
                if (g.fiyat != null) { g.fiyat.style.left = x - 48f; g.fiyat.style.top = y + boy / 2f + 1f; }
            }

            /// <summary>Alt ağacı yerleştirir, düğümün y'sini döndürür. Yaprak her satırı bir düğüm: hiçbir şey üst üste binmez.</summary>
            float Yerlestir(AgacDugum d, int yan, int derinlik, ref float satir)
            {
                float X(int der) => yan * (der == 0 ? KartX : YuvarX + (der - 1) * YuvarAra);
                var l = cocuklar.TryGetValue(d.id, out var c) ? c : cocukYok;
                // Ar-Ge: hiç proje başlamadıysa projeler laboratuvarın sağ panelinde seçilir, ağaçta tek "?" durur
                bool kapali = d.argeMerkez && ArGe.I != null && ArGe.I.TamamSayisi == 0 && string.IsNullOrEmpty(ArGe.I.aktif) && ArGe.I.Sira.Count == 0;
                AgacDugum gizli = null;
                float ilk = float.NaN, son = 0f;
                foreach (var x in l)
                {
                    if (kapali || !GelisimAgaci.Acik(x)) { if (gizli == null) gizli = x; continue; }
                    son = Yerlestir(x, yan, derinlik + 1, ref satir);
                    if (float.IsNaN(ilk)) ilk = son;
                }
                if (gizli != null)
                {
                    son = satir;
                    satir += SatirAra;
                    if (float.IsNaN(ilk)) ilk = son;
                    DugumAl("?" + d.id, gizli, d, true, false, new Vector2(X(derinlik + 1) - yan * 12f, son));   // küçük "?" karta yakın durur
                }
                float y;
                if (float.IsNaN(ilk)) { y = satir; satir += SatirAra; }
                else y = (ilk + son) / 2f;
                DugumAl(d.id, d, UstOf(d), false, derinlik == 0, new Vector2(X(derinlik), y));
                return y;
            }

            static readonly string[] SolDallar = { "platform", "dispatcher", "dinlenme", GelisimAgaci.ArGeLab }, SagDallar = { "restoran", "reklam", "kargo", "isletme" };

            void Yerlesim()
            {
                gorunen.Clear();
                foreach (var g in dugumler.Values) g.canli = false;
                DugumAl(GelisimAgaci.Merkez, GelisimAgaci.Bul(GelisimAgaci.Merkez), null, false, false, Vector2.zero);
                for (int yan = -1; yan <= 1; yan += 2)
                {
                    int bas = gorunen.Count;
                    float satir = 0f;
                    foreach (var id in yan < 0 ? SolDallar : SagDallar)
                    {
                        var d = GelisimAgaci.Bul(id);
                        if (d != null) Yerlestir(d, yan, 0, ref satir);
                    }
                    float kayma = (satir - SatirAra) / 2f;   // iki yan da merkeze göre dikeyde ortalı
                    for (int i = bas; i < gorunen.Count; i++) gorunen[i].hedef.y -= kayma;
                }
                bool ilkKez = yerlesimImza.Length == 0;
                silinecek.Clear();
                foreach (var kv in dugumler) if (!kv.Value.canli) silinecek.Add(kv.Key);
                foreach (var k in silinecek)
                {
                    var g = dugumler[k];
                    g.kok.RemoveFromHierarchy(); g.hale.RemoveFromHierarchy(); g.fiyat?.RemoveFromHierarchy();
                    dugumler.Remove(k);
                }
                if (ilkKez) foreach (var g in gorunen) { g.yer = g.hedef; Konumla(g); }
                AlaniOlc();
                if (!elle) sigdir = true;
                cizgi.MarkDirtyRepaint();
            }

            /// <summary>Hangi düğümler açık (değişmediyse yerleşim yeniden hesaplanmaz).</summary>
            static string YerlesimImzasi()
            {
                var sb = new System.Text.StringBuilder("a");
                foreach (var d in GelisimAgaci.Dugumler) sb.Append(GelisimAgaci.Acik(d) ? '1' : '0');
                if (ArGe.I != null) sb.Append(ArGe.I.TamamSayisi).Append(ArGe.I.aktif).Append(ArGe.I.Sira.Count);
                return sb.ToString();
            }

            void AgacYenile()
            {
                string imza = YerlesimImzasi();
                if (imza != yerlesimImza) { Yerlesim(); yerlesimImza = imza; }
                foreach (var g in gorunen)
                {
                    g.kok.EnableInClassList("secili", secili != null && (g.gizli ? seciliGizli && g.ust == secili : !seciliGizli && g.d == secili));
                    if (g.gizli) { g.kok.AddToClassList("gizli"); continue; }
                    var dr = g.durum = Durum(g.d);
                    bool lab = g.d.argeMerkez;
                    g.kok.EnableInClassList("alinir", dr == AgDurum.Alinir);
                    g.kok.EnableInClassList("max", dr == AgDurum.Max);
                    g.kok.EnableInClassList("kilit", dr == AgDurum.Kilit && !g.merkez);
                    g.kok.EnableInClassList("surer", dr == AgDurum.Surer || lab && ArGe.I != null && ArGe.I.Aktif != null);
                    U.Goster(g.hale, dr == AgDurum.Alinir);
                    int lv = ui.AgacSeviye(g.d, out int mx);
                    if (g.merkez) { U.Metin(g.ad, Dil.F("Ofis Sv {0}", lv + 1)); continue; }
                    string y = DurumYazisi(g.d, dr, lv, mx, out string ton);
                    var hedefYazi = g.kart ? g.alt : g.fiyat;
                    U.Metin(hedefYazi, y);
                    K.Ton(hedefYazi, ton);
                    if (!g.kart) continue;
                    U.Goster(g.kilit, dr == AgDurum.Kilit);
                    bool sev = !lab && dr != AgDurum.Kilit && dr != AgDurum.Max && mx > 1 && mx <= 4 && y.Length < 8;   // uzun fiyatta yer yok
                    U.Goster(g.sev.kok, sev);
                    if (sev) g.sev.Ayarla(lv, mx);
                    U.Metin(g.ad, GelisimKisaAd(g.d) + (dr == AgDurum.Kilit && lv > 0 ? Dil.F(" Sv {0}", lv) : ""));
                }
            }

            /// <summary>Düğümün altındaki kısa yazı: fiyat, "en üst", kilit, araştırmanın yüzdesi.</summary>
            string DurumYazisi(AgacDugum d, AgDurum dr, int lv, int mx, out string ton)
            {
                ton = null;
                var a = ArGe.I;
                if (d.argeMerkez)
                {
                    ton = "k-soluk";
                    return a == null ? "" : a.Aktif != null ? $"%{a.Oran * 100f:0} · {lv}/{mx}" : lv >= mx ? Dil.L("tamam") : Dil.L("proje seç");
                }
                switch (dr)
                {
                    case AgDurum.Max: ton = "k-iyi"; return d.buyuk ? Dil.L("en üst") : Dil.L("alındı");
                    case AgDurum.Kilit: ton = "k-soluk"; return KilitKisa(d);
                    case AgDurum.Surer: return a != null && a.aktif == d.arge ? $"%{a.Oran * 100f:0}" : Dil.L("sırada");
                    case AgDurum.Pahali: ton = "k-kotu"; return Ft(ui.AgacBedel(d));
                    default: return Ft(ui.AgacBedel(d));
                }
            }

            /// <summary>Her karede (yalnız pencere açıkken): sığdırma, kayan düğümler, satın alma efektleri. Bir şey oynamıyorsa iş yok.</summary>
            void Kare()
            {
                if (gorunum != 0 || gorunen.Count == 0) return;
                float t = Time.unscaledTime, dt = Mathf.Min(0.05f, t - sonKare);
                sonKare = t;
                float w = agac.layout.width, h = agac.layout.height;
                if (!(w > 10f) || !(h > 10f)) return;
                if (sigdir && !basildi)
                {
                    float hz = Mathf.Clamp(Mathf.Min((w - 26f) / Mathf.Max(1f, agX1 - agX0), (h - 26f) / Mathf.Max(1f, agY1 - agY0)), EnKucukZoom, 1.1f);
                    // sığmıyorsa seçili düğüm görünsün, ağacın kenarı boşluk bırakmasın
                    var odak = secili != null && dugumler.TryGetValue(secili.id, out var sd) ? sd.hedef : Vector2.zero;
                    var hk = Sinirla(new Vector2(w / 2f - (Orta + odak.x) * hz, h / 2f - (Orta + odak.y) * hz), hz);
                    float k = 1f - Mathf.Exp(-dt * 10f);
                    if (tuval.style.translate.keyword == StyleKeyword.Null || Mathf.Abs(zoom - hz) < 0.002f && (kay - hk).sqrMagnitude < 0.3f) { zoom = hz; kay = hk; sigdir = false; }
                    else { zoom = Mathf.Lerp(zoom, hz, k); kay = Vector2.Lerp(kay, hk, k); }
                    GorunumYaz();
                }
                bool oynadi = false;
                foreach (var g in gorunen)
                {
                    if ((g.yer - g.hedef).sqrMagnitude > 0.05f)
                    {
                        g.yer = Vector2.Lerp(g.yer, g.hedef, 1f - Mathf.Exp(-dt * 9f));
                        if ((g.yer - g.hedef).sqrMagnitude < 0.3f) g.yer = g.hedef;
                        Konumla(g);
                        oynadi = true;
                    }
                    float pk = (t - g.patlama) / 0.4f, sk = (t - g.sallanma) / 0.35f;
                    if (pk < 0f || pk > 1.3f && sk > 1.3f) continue;
                    float s = pk < 1f ? 1f + 0.3f * (1f - pk) * (1f - pk) : 1f;
                    g.kok.style.scale = new Scale(new Vector3(s, s, 1f));
                    g.kok.style.translate = new Translate(sk >= 0f && sk < 1f ? Mathf.Sin(sk * 30f) * 6f * (1f - sk) : 0f, 0f);
                }
                for (int i = parcalar.Count - 1; i >= 0; i--)
                {
                    var (e, p, v, bas0, omur) = parcalar[i];
                    float k = (t - bas0) / omur;
                    if (k >= 1f) { e.RemoveFromHierarchy(); parcalar.RemoveAt(i); continue; }
                    var q = p + v * (t - bas0) * (1f - 0.5f * k);
                    e.style.left = Orta + q.x; e.style.top = Orta + q.y;
                    e.style.opacity = 1f - k;
                }
                if (oynadi || t - akisBas < 0.8f) cizgi.MarkDirtyRepaint();
            }

            void CizgileriCiz(MeshGenerationContext ctx)
            {
                var p = ctx.painter2D;
                p.lineCap = LineCap.Round;
                var o = new Vector2(Orta, Orta);
                foreach (var g in gorunen)
                {
                    if (g.merkez || g.ust == null || !dugumler.TryGetValue(g.ust.id, out var u)) continue;
                    float yan = Mathf.Sign(g.hedef.x);
                    Vector2 a = o + u.yer + (u.merkez ? Vector2.zero : new Vector2(yan * En(u) / 2f, 0f)), b = o + g.yer - new Vector2(yan * En(g) / 2f, 0f);
                    bool acik = !g.gizli && g.durum != AgDurum.Kilit;
                    float mx = (a.x + b.x) / 2f;
                    if (acik)
                    {
                        p.strokeColor = K.Murekkep;
                        p.lineWidth = 4.2f;
                        p.BeginPath(); p.MoveTo(a); p.BezierCurveTo(new Vector2(mx, a.y), new Vector2(mx, b.y), b); p.Stroke();
                        continue;
                    }
                    // Kapalı yol: noktalı çizgi
                    p.fillColor = new Color32(181, 168, 152, 255);
                    float boy = Vector2.Distance(a, b);
                    int n = Mathf.Clamp(Mathf.RoundToInt(boy / 10f), 3, 40);
                    for (int i = 1; i < n; i++)
                    {
                        float k = i / (float)n, m = 1f - k;
                        var q = a * (m * m * m) + new Vector2(mx, a.y) * (3f * m * m * k) + new Vector2(mx, b.y) * (3f * m * k * k) + b * (k * k * k);
                        p.BeginPath(); p.Arc(q, 1.9f, 0f, 360f); p.Fill();
                    }
                }
                float ak = (Time.unscaledTime - akisBas) / 0.7f;
                if (ak < 0f || ak >= 1f || akis.Count < 2) return;
                float toplam = 0f;
                for (int i = 1; i < akis.Count; i++) toplam += Vector2.Distance(akis[i - 1], akis[i]);
                var son = o + YolNoktasi(ak * toplam);
                p.fillColor = K.Sari;
                p.BeginPath(); p.Arc(son, 8f, 0f, 360f); p.Fill();
            }

            Vector2 YolNoktasi(float uzaklik)
            {
                for (int i = 1; i < akis.Count; i++)
                {
                    float l = Vector2.Distance(akis[i - 1], akis[i]);
                    if (uzaklik <= l || i == akis.Count - 1) return Vector2.Lerp(akis[i - 1], akis[i], l > 0f ? Mathf.Clamp01(uzaklik / l) : 1f);
                    uzaklik -= l;
                }
                return akis[akis.Count - 1];
            }

            // ================================================================== liste

            void ListeKur(VisualElement ust)
            {
                listeKap = K.Kolon(ust, "gk-liste");
                liste = new K.Sanal<string, AgacDugum, ListeSatiri>(KB.TamSatirKaydir(listeKap, 68f, out _), 68f, d => d.id, SatirKur, s => s.s.kok, SatirYaz);
            }

            public override ScrollView AnaKaydir => gorunum == 1 ? liste.kaydir : null;

            ListeSatiri SatirKur()
            {
                var r = new ListeSatiri();
                r.s = K.Satir(null, () => { Sec(r.d, false); Hemen(); });
                r.simge = K.Simge(r.s.sol, "cark", 38f);
                r.sev = K.Seviye(r.s.altSira);
                var e = K.Sira(r.s.orta, "gk-etki");
                r.a = K.Yazi(e, "", "k-soluk", "k-tek", "gk-etki-a");
                r.ok = K.Simge(e, "ok", 15f);
                r.b = K.Yazi(e, "", "k-iyi", "k-tek", "gk-etki-b");
                ui.Ipucu(e, () => r.d == null || !r.d.buyuk ? null : EtkiIpucu(r.d));
                r.al = K.Al(r.s.sag, () => { Sec(r.d, false); Al(r.d); });
                r.al.yazi.AddToClassList("k-tek");
                ui.Ipucu(r.al.dg, () => r.d == null ? null : KilitNedeni(r.d));
                return r;
            }

            void SatirYaz(ListeSatiri r, AgacDugum d)
            {
                r.d = d;
                var dr = Durum(d);
                int lv = ui.AgacSeviye(d, out int mx);
                r.s.Secili = d == secili && !seciliGizli;
                r.s.Soluk = dr == AgDurum.Kilit;
                K.SimgeAyarla(r.simge, GelisimSimgesi(d));
                U.Metin(r.s.ad, d.Ad);
                bool kutu = d.buyuk && mx <= 5;
                U.Goster(r.sev.kok, kutu);
                if (kutu) r.sev.Ayarla(lv, mx);
                U.Goster(r.s.alt, !kutu);
                if (!kutu) U.Metin(r.s.alt, d.buyuk ? Dil.F("Seviye {0} / {1}", lv, mx) : d.arge != null ? "Ar-Ge" : Dil.L("kalıcı bonus"));
                Etki(d, lv, mx, out string a, out string b);
                U.Metin(r.a, a);
                U.Metin(r.b, b);
                U.Goster(r.ok, !string.IsNullOrEmpty(a) && !string.IsNullOrEmpty(b));
                AlDugmesi(r.al, d, dr, null);
            }

            /// <summary>Etkinin kısa hali: şimdi ve sonra.</summary>
            void Etki(AgacDugum d, int lv, int mx, out string simdi, out string sonra)
            {
                if (d.buyuk)
                {
                    var def = UpgradeManager.Def(d.kind);
                    simdi = KB.IlkParca(def.effect(lv));
                    sonra = lv < mx ? KB.IlkParca(def.effect(lv + 1)) : "";
                    return;
                }
                if (d.arge != null) { simdi = ""; sonra = ArGe.Bul(d.arge)?.etki ?? ""; return; }
                string m = AgacBonusMetni(d);
                int i = m.IndexOf('›');
                simdi = i > 0 ? m.Substring(0, i).Trim() : m;
                sonra = i > 0 ? m.Substring(i + 1).Trim() : "";
            }

            static string EtkiIpucu(AgacDugum d)
            {
                var def = UpgradeManager.Def(d.kind);
                int lv = UpgradeManager.I.Level(d.kind);
                return Dil.F("Şimdi: {0}", def.LevelText(lv)) + (lv < def.MaxLevel ? "\n" + Dil.F("Sonraki: {0}", def.LevelText(lv + 1)) : "");
            }

            void AlDugmesi(K.AlP a, AgacDugum d, AgDurum dr, string onEk)
            {
                long bedel = ui.AgacBedel(d);
                var ag = ArGe.I;
                if (dr == AgDurum.Surer)
                {
                    if (ag != null && ag.aktif == d.arge) a.Ayarla(Dil.F("%{0:0} · {1:0.#} gün", ag.Oran * 100f, ag.KalanGun), K.AlDurum.Pahali, ag.Oran);
                    else a.Ayarla(Dil.L("Sıradan çıkar"), K.AlDurum.Alinir);
                    return;
                }
                if (dr == AgDurum.Alinir && d.arge != null && ag != null && !string.IsNullOrEmpty(ag.aktif)) { a.Ayarla(Dil.L("Sıraya ekle") + " · " + Ft(bedel), K.AlDurum.Alinir); return; }
                a.Ayarla(Math.Max(0L, bedel), EconomyManager.I.FreeCash, dr == AgDurum.Kilit ? KilitKisa(d) : null, onEk, dr == AgDurum.Max);
            }

            void ListeYenile()
            {
                listeOge.Clear();
                foreach (var d in GelisimAgaci.Dugumler)
                {
                    if (d.argeMerkez || !GelisimAgaci.Acik(d)) continue;
                    if (!d.buyuk && GelisimAgaci.Sahip(d.id)) continue;   // alınmış küçük bonuslar ağaçta
                    listeOge.Add(d);
                }
                if (GelisimAgaci.Bul(UpgradeKind.Hijyen) == null && UpgradeManager.I.Level(UpgradeKind.Hijyen) > 0)
                {
                    if (hijyen == null) hijyen = new AgacDugum { id = "hijyen", buyuk = true, kind = UpgradeKind.Hijyen, dal = 1 };
                    listeOge.Add(hijyen);
                }
                listeOge.Sort((a, b) =>
                {
                    int s = Sirasi(Durum(a)).CompareTo(Sirasi(Durum(b)));
                    if (s != 0) return s;
                    s = ui.AgacBedel(a).CompareTo(ui.AgacBedel(b));
                    return s != 0 ? s : string.CompareOrdinal(a.id, b.id);
                });
                liste.Esitle(listeOge);
            }

            /// <summary>Alınabilir olan üstte, sonra süren araştırma, para biriktirilen, kilitli, en üstte olan.</summary>
            static int Sirasi(AgDurum d) => d == AgDurum.Alinir ? 0 : d == AgDurum.Surer ? 1 : d == AgDurum.Pahali ? 2 : d == AgDurum.Kilit ? 3 : 4;

            // ================================================================== sağ panel

            void SagKur(VisualElement sag)
            {
                bas = KB.Baslik(sag, "cark");
                basSev = K.Seviye(bas.altSira);
                basSev.kok.AddToClassList("kb-sev");
                soru = K.Soru(bas.sag, () => soruMetni);
                menu = K.MenuDugmesi(bas.sag, MenuOgeleri);
                K.Cizgi(sag);
                ss = K.SimdiSonra(sag);
                foreach (var l in new[] { ss.simdi, ss.sonra }) { l.RemoveFromClassList("k-tek"); l.AddToClassList("kb-ss-yazi"); }
                ui.Ipucu(ss.kok, () => ssIpucu);
                ek = KB.Bilgi(sag, "tik", "");
                gider = KB.Bilgi(sag, "para", Dil.L("Günlük gider"));
                sure = KB.Bilgi(sag, "saat", Dil.L("Süre"));
                projeKap = K.Kolon(sag, "gk-projeler");
                projeler = new U.Liste<string, ArGe.Proje, KB.KutucukP>(projeKap, p => p.id, p =>
                {
                    string id = "arge_" + p.id;
                    var k = KB.Kutucuk(projeKap, "deney", () => Al(GelisimAgaci.Bul(id)));
                    U.Tikla(k.kok, () => { Sec(GelisimAgaci.Bul(id), false); Hemen(); });
                    return k;
                }, k => k.kok, ProjeYaz);
                sag = K.Altlik(sag);
                al = K.Al(sag, () => Al(secili), true);
                al.yazi.AddToClassList("k-tek");
                alAlt = K.Yazi(sag, "", "k-soluk", "k-sar", "kb-al-alt");
            }

            List<K.MenuOge> MenuOgeleri()
            {
                var l = new List<K.MenuOge>();
                if (secili == null || !secili.buyuk) return l;
                var up = UpgradeManager.I;
                var kind = secili.kind;
                var d = UpgradeManager.Def(kind);
                int lv = up.Level(kind);
                string engel = up.DowngradeBlock(kind);
                l.Add(new K.MenuOge(engel.Length == 0 ? Dil.F("Küçült (−{0}/gün)", Ft(d.DailyAt(lv) - d.DailyAt(lv - 1))) : Dil.F("Küçültülemez: {0}", engel), () =>
                    ui.AskConfirm(Dil.L("Geliştirmeyi küçült"),
                        Dil.F("{0}. Günlük gider azalır ama kurulum bedeli geri gelmez; tekrar yükseltmek için yeniden ödersin.", $"{d.name}: {d.levelNames[lv]} → {d.levelNames[lv - 1]}"),
                        Dil.L("Evet, küçült"), () => up.Downgrade(kind)), engel.Length == 0, true));
                return l;
            }

            static bool Kuculur(AgacDugum d)
            {
                if (!d.buyuk) return false;
                var def = UpgradeManager.Def(d.kind);
                int lv = UpgradeManager.I.Level(d.kind);
                return lv > 0 && def.canDowngrade && def.DailyAt(lv) > def.DailyAt(lv - 1);
            }

            void ProjeYaz(KB.KutucukP k, ArGe.Proje p)
            {
                var d = GelisimAgaci.Bul("arge_" + p.id);
                if (d == null) return;
                var dr = Durum(d);
                K.SimgeAyarla(k.simge, GelisimSimgesi(d));
                k.ipucu = p.aciklama;
                k.Ayarla(p.ad, KB.IlkParca(p.etki), dr == AgDurum.Kilit ? null : Ft(p.bedel), dr == AgDurum.Alinir, dr == AgDurum.Alinir, "k-iyi");
            }

            void SagYenile()
            {
                var d = secili;
                if (d == null) return;
                bool lab = d.argeMerkez && !seciliGizli;
                var dr = Durum(d);
                int lv = ui.AgacSeviye(d, out int mx);
                var a = ArGe.I;
                U.Goster(menu, !seciliGizli && Kuculur(d));
                if (seciliGizli)
                {
                    bas.Ayarla(GelisimSimgesi(d), "?", Dil.F("Önce \"{0}\" al", d.Ad));
                    soruMetni = Dil.F("Önce \"{0}\" al; sonra ne olduğu görünür.", d.Ad);
                }
                else
                {
                    bas.Ayarla(GelisimSimgesi(d), d.Ad, lab ? Dil.F("{0} / {1} proje", lv, mx) : d.buyuk ? Dil.F("Seviye {0}", lv) : d.arge != null ? "Ar-Ge" : Dil.L("kalıcı bonus"));
                    if (d.buyuk) soruMetni = UpgradeManager.Def(d.kind).summary;
                    else if (lab)
                        soruMetni = Dil.L("Araştırma projeleri: bedeli peşin, oyun günleriyle ilerler, bitince kalıcı etki. Oyun kapalıyken de ilerler ") +
                                    Dil.F("(gerçek her saat {0:0.#} oyun günü). Aynı anda bir proje; {1} proje sıraya konabilir.", ArGe.CevrimdisiGunSaatBasi, ArGe.SiraSiniri) +
                                    (a != null && a.Sira.Count > 0 ? Dil.F("\nSırada: {0}", string.Join(", ", a.Sira.ConvertAll(x => ArGe.Bul(x)?.ad ?? x))) : "");
                    else if (d.arge != null) soruMetni = ProjeAciklamasi(d.arge);
                    else soruMetni = Dil.F("{0} dalında küçük, kalıcı bonus. Günlük gideri yok.", GelisimAgaci.DalAdlari[d.dal]);
                }
                bool sev = d.buyuk && !seciliGizli && mx <= 8;
                U.Goster(basSev.kok, sev);
                if (sev) basSev.Ayarla(lv, mx);

                bool etkiVar = !lab && !seciliGizli;
                U.Goster(ss.kok, etkiVar && (d.arge == null));
                if (etkiVar)
                {
                    Etki(d, lv, mx, out string simdi, out string sonra);
                    ss.Ayarla(simdi, null, string.IsNullOrEmpty(sonra) ? "—" : sonra, null);
                    ssIpucu = d.buyuk ? EtkiIpucu(d) : AgacBonusMetni(d);
                }
                // Etkinin öteki parçaları (ör. "teklif beklentisi %10 düşük")
                string kalan = "";
                if (etkiVar && d.buyuk && lv < mx) { string t = UpgradeManager.Def(d.kind).effect(lv + 1), ilk = KB.IlkParca(t); kalan = t.Substring(ilk.Length).TrimStart(',', ' ', '·', '、', '،', '，'); }
                else if (etkiVar && d.arge != null) kalan = ArGe.Bul(d.arge)?.etki ?? "";
                U.Goster(ek.kok, kalan.Length > 0);
                if (kalan.Length > 0) U.Metin(ek.ad, kalan);

                U.Goster(gider.kok, etkiVar && d.buyuk);
                if (etkiVar && d.buyuk)
                {
                    int g0 = UpgradeManager.I.DailyCost(d.kind), g1 = lv < mx ? UpgradeManager.Def(d.kind).DailyAt(lv + 1) : g0;
                    gider.Ayarla(g1 != g0 ? $"{Ft(g0)} → {Ft(g1)}" : Ft(g0), g1 > g0 ? "k-vur" : null);
                }
                var pr = d.arge != null ? ArGe.Bul(d.arge) : null;
                bool surerLab = lab && a != null && a.Aktif != null;
                U.Goster(sure.kok, !seciliGizli && (pr != null && dr != AgDurum.Max || surerLab));
                if (surerLab) { U.Metin(sure.ad, a.Aktif.ad); sure.Ayarla(Dil.F("%{0:0} · {1:0.#} gün", a.Oran * 100f, a.KalanGun)); }
                else if (pr != null) { U.Metin(sure.ad, Dil.L("Süre")); sure.Ayarla(a != null && a.aktif == pr.id ? Dil.F("{0:0.#} gün kaldı", a.KalanGun) : Dil.F("{0:0} gün", pr.gun)); }

                U.Goster(projeKap, lab);
                if (lab)
                {
                    projeListe.Clear();
                    foreach (var p in ArGe.Projeler)
                    {
                        var x = GelisimAgaci.Bul("arge_" + p.id);
                        if (x == null || !GelisimAgaci.Acik(x)) continue;
                        var xd = ui.AgacDurumu(x);
                        if (xd != AgDurum.Max && xd != AgDurum.Surer) projeListe.Add(p);
                        if (projeListe.Count == 5) break;
                    }
                    projeler.Esitle(projeListe);
                }

                bool alVar = !lab && !seciliGizli;
                U.Goster(al.kok, alVar);
                U.Goster(alAlt, alVar && (dr == AgDurum.Alinir || dr == AgDurum.Pahali || dr == AgDurum.Kilit));
                if (!alVar) return;
                long bedel = ui.AgacBedel(d);
                string alt = AlimdanSonra(Math.Max(0L, bedel), out bool riskli);
                if (dr == AgDurum.Kilit) { alt = KilitNedeni(d); riskli = false; }
                al.parlak = !riskli;
                AlDugmesi(al, d, dr, d.buyuk ? Dil.L("Yükselt") : d.arge != null ? Dil.L("Araştır") : Dil.L("Al"));
                U.Metin(alAlt, alt);
                K.Ton(alAlt, dr == AgDurum.Kilit || riskli ? "k-vur" : "k-soluk");
            }

            readonly List<ArGe.Proje> projeListe = new List<ArGe.Proje>();

            static string ProjeAciklamasi(string id)
            {
                var a = ArGe.I;
                var p = ArGe.Bul(id);
                if (a == null || p == null) return "";
                string m = p.aciklama;
                if (p.onKosul.Length == 0) return m;
                var adlar = new List<string>();
                foreach (var k in p.onKosul) adlar.Add((a.Tamam(k) ? "✓ " : "") + ArGe.Bul(k).ad);
                return m + Dil.F("\nÖnce: {0}", string.Join(", ", adlar));
            }

            // ================================================================== alt şerit ve yenileme

            protected override void Guncelle(bool agir)
            {
                gorunumSec.Yenile();
                U.Goster(agac, gorunum == 0);
                U.Goster(listeKap, gorunum == 1);
                if (gorunum == 0) AgacYenile();
                else if (agir) ListeYenile();
                SagYenile();
                if (!agir) return;

                var map = CityMap.I;
                bool bolge = map.UnlockLevel < map.MaxLevel;
                U.Goster(hedef.kok, bolge);
                if (bolge)
                {
                    long b = CityMap.BolgeBedeli(map.UnlockLevel + 1), s = Math.Max(0L, EconomyManager.I.FreeCash);
                    hedef.Ayarla(Dil.F("Sıradaki: {0}", CityMap.DistrictNames[map.UnlockLevel + 1]), s / (float)Math.Max(1L, b), $"{Ft(s)} / {Ft(b)}", s >= b ? K.Yesil : K.Sari);
                }
                string engel = Marka.SatisEngeli;
                satKart.EnableInClassList("soluk", engel.Length > 0);
                U.Metin(satAlt, engel.Length > 0 ? SatisEngeliKisa(engel) : Dil.F("+{0} tecrübe", Marka.SatisTecrubesi));
                K.Ton(satAlt, engel.Length > 0 ? "k-soluk" : "k-iyi");
            }

            /// <summary>Satışın önündeki engelin şeride sığan hali; tamamı ipucunda ve dökümde.</summary>
            static string SatisEngeliKisa(string engel)
            {
                if (TestModu.Aktif || Senaryo.Secili != Senaryo.Tur.Klasik) return engel;
                return GameClock.I.CompanyDay < Marka.EnErkenSatisGunu ? Dil.F("{0}. günde", Marka.EnErkenSatisGunu) : Dil.F("değer {0} olunca", Ft(Marka.PuanBirimi));
            }

            /// <summary>Şirketin değeri, kazancı ve satışı (eski ağaç ekranının sol üstü ile Büyüme kartı).</summary>
            void SirketDokumu(Yazici y)
            {
                var up = UpgradeManager.I;
                long ort = Buyume.OrtalamaNet(7), deger = Marka.SirketDegeri;
                float eg = Buyume.Egilim;
                y.KutularBasla();
                y.Kutu(Dil.L("Şirketin değeri"), Ft(deger), Marka.Pay < 0.999f ? Dil.F("payın %{0:0}", Marka.Pay * 100f) : null);
                y.Kutu(Dil.L("Günlük kâr"), KB.Isaretli(ort), Dil.L("7 günün ortalaması"), MoneyColor(ort));
                y.Kutu(Dil.L("Satarsan"), Dil.F("+{0} tecrübe", Marka.SatisTecrubesi), Dil.F("cebinde {0}", Tecrube.Veri.puan), U.Iyi);
                y.KutularBitir();
                if (Mathf.Abs(eg) > 0.05f) y.KV(Dil.L("Son 3 gün"), $"%{Mathf.Abs(eg) * 100f:0} " + (eg > 0 ? Dil.L("yükselişte") : Dil.L("düşüşte")), eg > 0 ? U.Iyi : U.Kotu);
                y.KV(Dil.L("Komisyon çarpanı"), $"×{Buyume.KomisyonCarpani:0.00}");
                y.Kucuk(Buyume.CarpanAciklama);
                y.KV(Dil.L("Geliştirmelerin günlük gideri"), Ft(up.TotalDailyCost));
                y.KV(Dil.L("Kurye hesapları"), $"{CourierManager.I.Couriers.Count}/{up.CourierCap}");
                if (Denge.FiyatCarpani > 1f)
                    y.Kucuk(Dil.F("Fiyat seviyesi ×{0:0.00}: son 14 günün ortalama gelirine göre (şirket büyüdükçe tedarikçiler de fiyat artırır).", Denge.FiyatCarpani));
                if (Marka.Veri.satilan > 0 || Marka.Veri.puan > 0) y.Kucuk(Dil.F("Marka: {0}. ", Marka.Ozet));
                y.Kucuk(Dil.F("Şehir: {0}. Değer = 7 günlük ort. kâr × 90 + serbest kasa + dükkanlar + bölgeler − kalan kredi.", Marka.SehirAdi));
                string engel = Marka.SatisEngeli;
                if (engel.Length > 0) y.Uyari(Dil.F("Satış için: {0}.", engel));
                else y.Dugme(Dil.F("Şirketi sat ve yeni şehre geç — {0} tecrübe", Marka.SatisTecrubesi), () => { K.HepsiniKapat(); ui.AgacSatisSor(); }, true, "vurgu");
            }
        }
    }
}
