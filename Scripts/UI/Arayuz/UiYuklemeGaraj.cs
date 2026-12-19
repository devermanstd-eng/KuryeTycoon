using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Yükleme perdesindeki (YuklemePerdesi.cs) garaj: ana menü garajının sahnesi (garaj.png) ve üstünde şirketin görünümü:
    /// şirket rengine boyanan katmanlar (bisiklet, çanta, mont), çantadaki ve monttaki basılı arma ve ad, tabeladaki arma ve ad.
    /// Perde eskiden yalnız garaj.png'yi gösteriyordu: resimde mont beyaz, çanta gri, tabela boştur (renk ve yazı arayüzde
    /// eklenir), bu yüzden yükleme ekranında şirket görünmüyordu. Ana menünün öğeleri GameUI'nin kendi alanlarında ve kendi
    /// panelinde yaşar (ana menü kalkınca gider); perde ayrı bir panel olduğu için burada kendi öğelerini kurar. Yerleştirme ve
    /// boyama ana menüyle aynı koddur (UiAnaMenuGaraj.cs: AmgTabelaDiz, AmgSirketBoya; UiKurulumSahne.cs: KsYazi*, KsEgikYerles).
    /// Duvar saatinin ibreleri ve duvar takvimi de burada çizilir (render'da ibresiz kadran ve boş sayfa: AmgSaat*, AmgTakvim*).
    /// Işık yamaları, floresan kırpışması ve hava efektleri yok: perde karartılmış, durağan bir görüntü.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>
        /// Kayıt yüklenirken perdede gösterilecek şirket (kaydın adı, renkleri, arması; ana menü garajındaki varsayılanlarla).
        /// Kayıt yoksa null (perde şirketi yükleme bitince CompanyProfile'dan alır).
        /// </summary>
        internal static ArmaVeri? PerdeSirketi(SaveData sd)
        {
            if (sd == null) return null;
            var v = ArmaVeri.Kayittan(sd, AmgVarsayilanAna, AmgVarsayilanIkinci);
            if (string.IsNullOrEmpty(v.ad) || v.ad.Trim().Length == 0) v.ad = AmgVarsayilanAd;
            return v;
        }

        internal sealed class PerdeGaraj
        {
            VisualElement cerceve, tuval, sirketKap;
            /// <summary>Toon: okunması gereken yazıların (saat, takvim, LCD, tahta başlıkları, çanta / mont yazısı, tabela) FİLTRESİZ
            /// kopya kapları: çerçevenin hemen üstünde ekran boyunda kırpan kap, içinde tuvalle aynı yer ve boyda tuval ve şirket kabı
            /// (Olcekle / Yaz birlikte yazar). Fırça filtresi çerçeveye takılır. Klasikte tuval ve sirketKap'ın kendileri.</summary>
            VisualElement yaziCerceve, yaziTuval, yaziSirketKap;
            AnaMenuGarajYerlesim yer;
            Texture2D doku;
            readonly List<VisualElement> katmanEl = new List<VisualElement>();
            readonly List<int> katmanRenk = new List<int>();
            readonly List<AmgArmaEl> armalar = new List<AmgArmaEl>();
            readonly List<KsYaziEl> yazilar = new List<KsYaziEl>();
            readonly List<KsYaziEl> altYazilar = new List<KsYaziEl>();   // montta adın altındaki küçük sabit satır (yazilar > mont_alt)
            AmgTakvimEl takvim;   // duvar takvimi (render'da boş sayfa; gerçek tarih: UiAnaMenuTakvim.cs)
            AmgSaatEl saat;   // duvar saatinin ibreleri (render ibresiz; yerleşimde saat yoksa null)
            AmeDurum esya;   // güç istasyonunun LCD'si, sayaç, tahta başlıkları (render'da boş; UiAnaMenuEsya.cs; yoksa null)
            AmgKutuEl tabLogo;
            readonly List<AmgKutuEl> tabHarfler = new List<AmgKutuEl>();
            string ad = "";
            float dg, dy;

            /// <summary>
            /// Perdenin arka planını garajla kurar (ust: perdenin kökü; ilk çocuk olarak eklenmeli, karartma üstüne gelir).
            /// Garaj görselleri yoksa null (perde eski düz arka planını kullanır).
            /// </summary>
            public static PerdeGaraj Kur(VisualElement ust)
            {
                if (ust == null || !AnaMenuGaraj.Aktif) return null;
                var g = new PerdeGaraj();
                g.doku = AnaMenuGaraj.Sahne;
                g.yer = AnaMenuGaraj.Yerlesim ?? AnaMenuGarajYerlesim.Yukle();
                g.cerceve = U.Gecirgen(ust, "yukleme-arka");
                g.cerceve.style.overflow = Overflow.Hidden;   // tuval ekrandan taşar ("cover")
                g.tuval = U.Gecirgen(g.cerceve, "am-garaj-tuval");
                g.tuval.style.backgroundImage = new StyleBackground(g.doku);
                // şirketin görünümü tuvalle aynı boyda bir kapta: şirket bilinmiyorken topluca gizlenir
                g.sirketKap = U.Gecirgen(g.tuval);
                g.sirketKap.style.position = Position.Absolute;
                g.sirketKap.style.left = 0f;
                g.sirketKap.style.top = 0f;
                g.sirketKap.style.width = Length.Percent(100f);
                g.sirketKap.style.height = Length.Percent(100f);
                g.sirketKap.style.display = DisplayStyle.None;
                g.yaziTuval = g.tuval;
                g.yaziSirketKap = g.sirketKap;
                if (AnaMenuGaraj.ToonEtkin)
                {
                    g.yaziCerceve = U.Gecirgen(ust, "yukleme-arka");   // çerçevenin hemen ardından: sahnenin üstünde, karartmanın altında
                    g.yaziCerceve.style.overflow = Overflow.Hidden;
                    g.yaziTuval = U.Gecirgen(g.yaziCerceve, "am-garaj-tuval");
                    g.yaziSirketKap = U.Gecirgen(g.yaziTuval);
                    g.yaziSirketKap.style.position = Position.Absolute;
                    g.yaziSirketKap.style.left = 0f;
                    g.yaziSirketKap.style.top = 0f;
                    g.yaziSirketKap.style.width = Length.Percent(100f);
                    g.yaziSirketKap.style.height = Length.Percent(100f);
                    g.yaziSirketKap.style.display = DisplayStyle.None;
                }
                foreach (var k in g.yer.katmanlar)
                {
                    if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                    var kd = AnaMenuGaraj.Katman(k.kod);
                    if (kd == null) continue;
                    var e = U.Gecirgen(g.sirketKap, "am-garaj-katman");
                    e.style.backgroundImage = new StyleBackground(kd);
                    AmgYuzde(e, k.x0, k.y0, k.x1, k.y1);
                    g.katmanEl.Add(e);
                    g.katmanRenk.Add(k.renk == 1 ? 1 : 0);
                }
                foreach (var a in g.yer.yazilar)
                {
                    var k = KsYaziKur(g.yaziSirketKap, a, "am-garaj-yazi");   // toon: filtresiz kapta
                    if (k == null) continue;
                    if (AmgMontAltMi(a)) g.altYazilar.Add(k);
                    else g.yazilar.Add(k);
                }
                KsYaziMetin(g.altYazilar, AmgMontAltMetin);
                foreach (var a in g.yer.armalar)
                {
                    if (a == null || (Mathf.Abs(a.ux) + Mathf.Abs(a.uy)) < 1e-5f || (Mathf.Abs(a.vx) + Mathf.Abs(a.vy)) < 1e-5f) continue;
                    var k = new AmgArmaEl { a = a, dis = U.Gecirgen(g.sirketKap, "am-garaj-arma") };
                    k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
                    k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
                    k.simge = UiArma.KurSimge(k.ic, "am-garaj-arma-simge");
                    k.simge.pickingMode = PickingMode.Ignore;
                    g.armalar.Add(k);
                }
                if (g.yer.tabela != null && g.yer.tabela.Gecerli)
                {
                    g.tabLogo = AmgKutuKur(g.yaziSirketKap, "am-garaj-tabela-logo");
                    g.tabLogo.harf.RemoveFromHierarchy();
                    g.tabLogo.arma = UiArma.Kur(g.tabLogo.ic, "am-garaj-tabela-arma");
                    g.tabLogo.arma.pickingMode = PickingMode.Ignore;
                }
                g.saat = AmgSaatKur(g.yaziTuval, g.yer.saat);   // şirketten bağımsız: hep görünür
                g.takvim = AmgTakvimKur(g.yaziTuval, g.yer.takvim);   // şirketten bağımsız: hep görünür (boş sayfa kalmasın)
                g.esya = AmeKur(g.yaziTuval, g.yer);   // şirketten bağımsız: ekranlar ve tahta başlıkları boş kalmasın
                g.cerceve.RegisterCallback<GeometryChangedEvent>(_ => g.Olcekle());
                return g;
            }

            /// <summary>Sahneyi perdeye "cover" serer (ana menüdeki AmgOlcekle ile aynı hiza) ve yazıları / armaları yerleştirir.</summary>
            void Olcekle()
            {
                float g = cerceve.layout.width, y = cerceve.layout.height;
                if (float.IsNaN(g) || float.IsNaN(y) || g < 1f || y < 1f || doku == null) return;
                float dg0 = Mathf.Max(1, doku.width), dy0 = Mathf.Max(1, doku.height);
                float s = Mathf.Max(g / dg0, y / dy0);
                dg = dg0 * s;
                dy = dy0 * s;
                tuval.style.left = -(dg - g) * yer.hizaX;
                tuval.style.top = -(dy - y) * yer.hizaY;
                tuval.style.width = dg;
                tuval.style.height = dy;
                if (yaziTuval != null && yaziTuval != tuval)
                {
                    yaziTuval.style.left = tuval.style.left;
                    yaziTuval.style.top = tuval.style.top;
                    yaziTuval.style.width = dg;
                    yaziTuval.style.height = dy;
                }
                AmgSaatYerles(saat, dg, dy);
                AmgTakvimYerles(takvim, dg, dy);
                AmeYerles(esya, dg, dy);
                Yerles();
            }

            /// <summary>Sahnenin çizildiği tuval (ekrandan büyük ve kaydırılmış: "cover").</summary>
            public VisualElement Tuval => tuval;
            /// <summary>Tuvalin ekran boyundaki kırpan çerçevesi: toon'da fırça filtresi buna takılır (yazı ve çubuk net kalır).
            /// Filtre doğrudan taşan tuvale takılınca altta filtresiz bir şerit kalıyordu (ana menüdeki amgFiltreKap düzeltmesi).</summary>
            public VisualElement FiltreKap => cerceve;

            /// <summary>Perde açıkken her kare: duvar saati gerçek saati gösterir (saniye değişince yazar).</summary>
            public void Canlandir()
            {
                AmgSaatYaz(saat);
                AmgTakvimGunKontrol(takvim);
                AmeCanlandir(esya, Time.unscaledTime);
            }

            void Yerles()
            {
                if (dg < 1f || dy < 1f) return;
                foreach (var k in armalar)
                {
                    var a = k.a;
                    float ux = 2f * a.ux * dg, uy = 2f * a.uy * dy, vx = 2f * a.vx * dg, vy = 2f * a.vy * dy;
                    float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
                    KsEgikYerles(k.dis, k.orta, k.ic, a.cx * dg, a.cy * dy, L, L, ux, uy, vx, vy);
                    k.simge.style.width = L * KsArmaSimgeOran;
                    k.simge.style.height = L * KsArmaSimgeOran;
                }
                KsYaziYerles(yazilar, dg, dy, ad);
                KsYaziYerles(altYazilar, dg, dy, AmgMontAltMetin);
                AmgTabelaDiz(yer.tabela, tabLogo, tabHarfler, ad, dg, dy);
            }

            /// <summary>
            /// Garajı verilen şirketle boyar ve yazar (renkler, arma, ad). null: şirket bilinmiyor; şirket öğeleri gizlenir
            /// (boyasız sahne), yükleme bitince CompanyProfile ile yeniden çağrılır.
            /// </summary>
            public void Yaz(ArmaVeri? sirket)
            {
                if (sirket == null)
                {
                    sirketKap.style.display = DisplayStyle.None;
                    yaziSirketKap.style.display = DisplayStyle.None;
                    return;
                }
                var v = sirket.Value;
                v.ad = (v.ad ?? "").Trim();
                if (v.ad.Length == 0) v.ad = AmgVarsayilanAd;
                v.ana.a = 1f;
                v.ikincil.a = 1f;
                if (v.ad != ad || (tabLogo != null && tabHarfler.Count != v.ad.Length))
                {
                    ad = v.ad;
                    foreach (var k in tabHarfler) k.dis.RemoveFromHierarchy();
                    tabHarfler.Clear();
                    if (tabLogo != null)
                        foreach (char c in ad)
                        {
                            var k = AmgKutuKur(yaziSirketKap, null);
                            U.Metin(k.harf, c.ToString());
                            tabHarfler.Add(k);
                        }
                    KsYaziMetin(yazilar, ad);
                    Yerles();
                }
                AmgSirketBoya(katmanEl, katmanRenk, armalar, yazilar, yer.tabela, tabLogo, tabHarfler, v.ana, v.ikincil, v);
                AmgMontYaziBoya(yazilar, altYazilar, v.ana);
                sirketKap.style.display = DisplayStyle.Flex;
                yaziSirketKap.style.display = DisplayStyle.Flex;
            }
        }
    }
}
