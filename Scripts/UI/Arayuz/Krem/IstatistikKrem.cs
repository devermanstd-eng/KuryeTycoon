using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Şirket › İstatistik.
    ///  • Gidişat: sekiz küçük kutu (son değer ve küçük çizgi); tıklanan ortada büyük çizilir, üstüne gelince değer yazar. Gün / hafta / ay.
    ///  • Kaçanlar: bölge × saat dilimi tablosu (kaçan oranı, gelen sipariş ya da kurye açığı), teslim süresi ve düğmeli öneriler.
    /// Veri eski pencerelerle ortak: BuildStats, SaatAnalizi, UiAnalitik.Bul. Eski Analitik'in saatlik grafikleri "Saat saat" kutusunda.
    /// Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/IstatistikKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme IstatistikKremKur() => new IstatistikKrem();

        /// <summary>Küçük eğilim çizgisi (son değerler).</summary>
        class KremMiniCizgi : VisualElement
        {
            readonly List<float> v = new List<float>();
            public Color renk = new Color32(78, 127, 181, 255);
            public KremMiniCizgi() { pickingMode = PickingMode.Ignore; generateVisualContent += Ciz; }
            public void Ayarla(List<float> d, Color c)
            {
                v.Clear();
                for (int i = Mathf.Max(0, d.Count - 14); i < d.Count; i++) v.Add(d[i]);
                renk = c;
                MarkDirtyRepaint();
            }
            void Ciz(MeshGenerationContext ctx)
            {
                float w = contentRect.width, h = contentRect.height;
                if (!(w > 6f) || !(h > 6f) || v.Count < 2) return;
                float lo = float.MaxValue, hi = float.MinValue;
                foreach (var x in v) { lo = Mathf.Min(lo, x); hi = Mathf.Max(hi, x); }
                float fark = hi - lo;
                Vector2 N(int i) => new Vector2(3f + i * (w - 6f) / (v.Count - 1), fark < 1e-4f ? h / 2f : h - 3f - (v[i] - lo) / fark * (h - 6f));
                var p = ctx.painter2D;
                p.strokeColor = renk; p.lineWidth = 3.6f; p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round;
                p.BeginPath();
                p.MoveTo(N(0));
                for (int i = 1; i < v.Count; i++) p.LineTo(N(i));
                p.Stroke();
            }
        }

        /// <summary>Büyük grafik: çubuk (sıfır çizgili) ya da çizgi; solda yuvarlak değerli yatay çizgiler, altta dönem adları.</summary>
        class KremGrafik : VisualElement
        {
            readonly List<float> v = new List<float>();
            List<string> etiket = new List<string>();
            Func<float, string> bicim = x => x.ToString("0");
            Color arti = K.Yesil, eksi = K.Kirmizi;
            bool cubuk = true;
            int uzerinde = -1;
            float lo, hi, adim;
            readonly List<Label> yEtiket = new List<Label>(), xEtiket = new List<Label>();
            readonly Label deger;
            const float Sol = 100f, Alt = 25f, Ust = 42f, Sag = 8f;

            public KremGrafik()
            {
                AddToClassList("ik-grafik");
                pickingMode = PickingMode.Position;
                generateVisualContent += Ciz;
                deger = K.Yazi(this, "", "k-orta", "ik-deger");
                RegisterCallback<PointerMoveEvent>(e => Uzerinde(Sira(e.localPosition.x)));
                RegisterCallback<PointerLeaveEvent>(_ => Uzerinde(-1));
                RegisterCallback<GeometryChangedEvent>(_ => Yerlestir());
            }

            public void Ayarla(List<float> d, List<string> et, bool cubuk, Color arti, Func<float, string> bicim, float min = float.NaN, float max = float.NaN)
            {
                v.Clear();
                v.AddRange(d);
                etiket = et; this.cubuk = cubuk; this.arti = arti; this.bicim = bicim;
                uzerinde = -1;
                lo = float.MaxValue; hi = float.MinValue;
                foreach (var x in v) { lo = Mathf.Min(lo, x); hi = Mathf.Max(hi, x); }
                if (v.Count == 0) { lo = 0f; hi = 1f; }
                if (cubuk) { lo = Mathf.Min(0f, lo); hi = Mathf.Max(0f, hi); }
                if (!float.IsNaN(min)) lo = Mathf.Min(lo, min);
                if (!float.IsNaN(max)) hi = Mathf.Max(hi, max);
                if (hi - lo < 1e-3f) hi = lo + 1f;
                // Yuvarlak adım (1, 2, 5 × 10ⁿ): üç dört yatay çizgi
                float ham = (hi - lo) / 3.2f, on = Mathf.Pow(10f, Mathf.Floor(Mathf.Log10(ham))), o = ham / on;
                adim = (o <= 1f ? 1f : o <= 2f ? 2f : o <= 5f ? 5f : 10f) * on;
                if (!cubuk && float.IsNaN(min)) { lo = Mathf.Floor(lo / adim) * adim; hi = Mathf.Ceil(hi / adim) * adim; if (hi <= lo) hi = lo + adim; }
                Yerlestir();
            }

            int Sira(float x)
            {
                float w = contentRect.width - Sol - Sag;
                return v.Count == 0 || w <= 0f || x < Sol ? -1 : Mathf.Clamp((int)((x - Sol) / (w / v.Count)), 0, v.Count - 1);
            }

            void Uzerinde(int i)
            {
                if (i == uzerinde) return;
                uzerinde = i;
                DegerYaz();
                MarkDirtyRepaint();
            }

            float Y(float x) => Ust + (1f - (x - lo) / (hi - lo)) * (contentRect.height - Ust - Alt);
            float X(int i) => Sol + (i + 0.5f) * (contentRect.width - Sol - Sag) / Mathf.Max(1, v.Count);

            static Label Al(VisualElement ust, List<Label> l, int i, string sinif)
            {
                while (l.Count <= i) l.Add(K.Yazi(ust, "", "k-soluk", sinif));
                U.Goster(l[i], true);
                return l[i];
            }

            void Yerlestir()
            {
                float w = contentRect.width, h = contentRect.height;
                if (!(w > Sol + 20f) || !(h > Ust + Alt + 20f)) return;
                int n = 0;
                for (float t = Mathf.Ceil(lo / adim - 0.001f) * adim; t <= hi + adim * 0.001f && n < 8; t += adim)
                {
                    var l = Al(this, yEtiket, n++, "ik-y");
                    U.Metin(l, bicim(Mathf.Abs(t) < adim * 0.001f ? 0f : t));
                    l.style.top = Y(t) - 11f;
                }
                for (int i = n; i < yEtiket.Count; i++) U.Goster(yEtiket[i], false);
                float en = (w - Sol - Sag) / Mathf.Max(1, v.Count);
                int atla = Mathf.Max(1, Mathf.CeilToInt(78f / Mathf.Max(1f, en)));
                n = 0;
                for (int i = (v.Count - 1) % atla; i >= 0 && i < v.Count; i += atla)   // son dönem hep yazılır
                {
                    var l = Al(this, xEtiket, n++, "ik-x");
                    U.Metin(l, i < etiket.Count ? etiket[i] : "");
                    l.style.left = X(i) - 55f;
                }
                for (int i = n; i < xEtiket.Count; i++) U.Goster(xEtiket[i], false);
                DegerYaz();
                MarkDirtyRepaint();
            }

            void DegerYaz()
            {
                int i = uzerinde >= 0 ? uzerinde : v.Count - 1;
                U.Goster(deger, i >= 0 && i < v.Count);
                if (i < 0 || i >= v.Count) return;
                U.Metin(deger, bicim(v[i]));
                deger.style.left = Mathf.Clamp(X(i) - 80f, 0f, Mathf.Max(0f, contentRect.width - 160f));
                deger.style.top = Y(cubuk ? Mathf.Max(0f, v[i]) : v[i]) - 29f;
            }

            void Ciz(MeshGenerationContext ctx)
            {
                float w = contentRect.width, h = contentRect.height;
                if (!(w > Sol + 20f) || !(h > Ust + Alt + 20f) || v.Count == 0) return;
                var p = ctx.painter2D;
                int n = 0;
                for (float t = Mathf.Ceil(lo / adim - 0.001f) * adim; t <= hi + adim * 0.001f && n < 8; t += adim, n++)
                {
                    bool sifir = cubuk && Mathf.Abs(t) < adim * 0.001f;
                    p.strokeColor = sifir ? K.Murekkep : (Color)new Color32(220, 207, 178, 255);
                    p.lineWidth = sifir ? 2.6f : 1.8f;
                    p.BeginPath(); p.MoveTo(new Vector2(Sol, Y(t))); p.LineTo(new Vector2(w - Sag, Y(t))); p.Stroke();
                }
                float en = (w - Sol - Sag) / v.Count;
                if (cubuk)
                {
                    float c = Mathf.Min(74f, en * 0.62f);
                    for (int i = 0; i < v.Count; i++)
                    {
                        float x0 = X(i) - c / 2f, x1 = X(i) + c / 2f, y0 = Y(0f), y1 = Y(v[i]);
                        if (Mathf.Abs(y1 - y0) < 2f) y1 = y0 + (v[i] < 0f ? 2f : -2f);
                        var renk = v[i] < 0f ? eksi : arti;
                        if (uzerinde >= 0 && uzerinde != i) renk.a = 0.5f;
                        float r = Mathf.Min(6f, Mathf.Min(c / 2f, Mathf.Abs(y1 - y0)));
                        float s = v[i] < 0f ? -1f : 1f;   // yuvarlak köşe çubuğun ucunda
                        p.fillColor = renk;
                        p.BeginPath();
                        p.MoveTo(new Vector2(x0, y0));
                        p.LineTo(new Vector2(x0, y1 + s * r));
                        p.QuadraticCurveTo(new Vector2(x0, y1), new Vector2(x0 + r, y1));
                        p.LineTo(new Vector2(x1 - r, y1));
                        p.QuadraticCurveTo(new Vector2(x1, y1), new Vector2(x1, y1 + s * r));
                        p.LineTo(new Vector2(x1, y0));
                        p.ClosePath();
                        p.Fill();
                    }
                    return;
                }
                p.strokeColor = arti; p.lineWidth = 4.5f; p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round;
                if (v.Count > 1)
                {
                    p.BeginPath();
                    p.MoveTo(new Vector2(X(0), Y(v[0])));
                    for (int i = 1; i < v.Count; i++) p.LineTo(new Vector2(X(i), Y(v[i])));
                    p.Stroke();
                }
                for (int i = 0; i < v.Count; i++)
                {
                    bool b = i == uzerinde || uzerinde < 0 && i == v.Count - 1;
                    var o = new Vector2(X(i), Y(v[i]));
                    p.fillColor = K.Murekkep; p.BeginPath(); p.Arc(o, b ? 7.5f : 5f, 0f, 360f); p.Fill();
                    p.fillColor = arti; p.BeginPath(); p.Arc(o, b ? 5f : 2.8f, 0f, 360f); p.Fill();
                }
            }
        }

        class IstatistikKrem : KremSekmeB
        {
            int gorunum;   // 0 gidişat, 1 kaçanlar
            K.SecenekP gorunumSec;
            VisualElement gidisat, kacanlar;

            // ---- gidişat
            class Olcu { public string ad; public bool cubuk; public Color renk; public Func<StatRow, float> f; public Func<float, string> bicim; public float min = float.NaN, max = float.NaN;
                         public Func<float> simdi; public VisualElement kok; public Label ad_, deger; public KremMiniCizgi cizgi; public List<float> v = new List<float>(); }
            readonly List<Olcu> olculer = new List<Olcu>();
            int secili;
            KremGrafik grafik;
            Label grafikAd, grafikAlt;
            K.SecenekP donem;
            VisualElement grafikKart;
            K.SayiSimgeP bos;
            List<string> etiketler = new List<string>();
            string imza = "";

            // ---- kaçanlar
            class Hucre { public VisualElement kok; public Label a, b; }
            class Bolge { public VisualElement kok; public Label ad; public readonly List<Hucre> hucreler = new List<Hucre>(); }
            class Oneri { public string anahtar, simge, ad, alt, dugme; public Action tik; }
            int mod;   // 0 kaçan, 1 gelen, 2 kurye açığı
            K.SecenekP modSec;
            Label oran, oneriBaslik;
            VisualElement tablo, icerik;
            readonly List<Bolge> bolgeler = new List<Bolge>();
            readonly List<Label> sureler = new List<Label>();
            K.SayiSimgeP kacanBos;
            class OneriSatiri { public K.SatirP s; public VisualElement simge; public Button d; public Action tik; }
            U.Liste<string, Oneri, OneriSatiri> oneriler;
            readonly List<Oneri> oneriListe = new List<Oneri>();
            int sonAnahtar = -1;

            protected override void Kur()
            {
                gorunumSec = K.Secenek(Sag(), new[] { Dil.L("Gidişat"), Dil.L("Kaçanlar") }, () => gorunum, v => { gorunum = v; Hemen(); });
                gidisat = U.Gecirgen(kok, "k-govde");
                kacanlar = U.Gecirgen(kok, "k-govde");
                GidisatKur();
                KacanKur();
            }

            public override void Acildi()
            {
                base.Acildi();
                imza = "";
                sonAnahtar = -1;
            }

            protected override void Guncelle(bool agir)
            {
                if (ui.KremIstekAl(Tab.Analitik)) gorunum = 1;
                gorunumSec.Yenile();
                U.Goster(gidisat, gorunum == 0);
                U.Goster(kacanlar, gorunum == 1);
                if (gorunum == 0) GidisatYenile(); else KacanYenile();
            }

            // ================================================================== gidişat

            void GidisatKur()
            {
                Func<float, string> para = x => Ft((long)x), sayi = x => x.ToString("0", Dil.Kultur), isaretli = x => x < 0f ? "−" + Ft((long)-x) : Ft((long)x);
                var mavi = K.Mavi;
                olculer.Add(new Olcu { ad = Dil.L("Net kâr"), cubuk = true, renk = K.Yesil, f = r => r.net, bicim = isaretli });
                olculer.Add(new Olcu { ad = Dil.L("Gelir"), cubuk = true, renk = K.Yesil, f = r => r.income, bicim = para });
                olculer.Add(new Olcu { ad = Dil.L("Gider"), cubuk = true, renk = K.Turuncu, f = r => r.expenses, bicim = para });
                olculer.Add(new Olcu { ad = Dil.L("Teslimat"), cubuk = true, renk = mavi, f = r => r.deliveries, bicim = sayi });
                olculer.Add(new Olcu { ad = Dil.L("Kaçan sipariş"), cubuk = true, renk = K.Kirmizi, f = r => KacanOrani(r) * 100f, bicim = x => Dil.Yuzde($"%{x:0.#}") });
                olculer.Add(new Olcu { ad = Dil.L("İtibar"), renk = K.Sari, f = r => r.reputation, bicim = x => x.ToString("0.0", Dil.Kultur), min = 1f, max = 5f, simdi = () => CompanyProfile.Reputation });
                olculer.Add(new Olcu { ad = Dil.L("Kurye"), renk = mavi, f = r => r.couriers, bicim = sayi, min = 0f, simdi = () => CourierManager.I.Couriers.Count });
                olculer.Add(new Olcu { ad = Dil.L("Kasa"), renk = K.Yesil, f = r => r.cash, bicim = isaretli, simdi = () => EconomyManager.I.money });

                bos = K.BosDurum(gidisat, "grafik", Dil.L("Grafikler ilk gün sonundan sonra görünür."));
                Serit(gidisat, 0);
                grafikKart = K.Kart(gidisat, "ik-buyuk");
                var b = K.Sira(grafikKart, "ik-buyuk-bas");
                grafikAd = K.Yazi(b, "", "k-orta", "k-sabit");
                grafikAlt = K.Yazi(b, "", "k-soluk", "k-tek", "k-ara");
                K.Soru(b, () => Dil.L("Veriler her gece gün sonunda kaydedilir. Haftalık ve aylık görünümde değerler toplanır (itibar, kurye ve kasa dönem sonundaki değerdir). ") +
                                Dil.L("Grafiğin üstüne gelince o dönemin değeri başlıkta yazar."));
                K.Bosluk(b);
                donem = K.Secenek(b, new[] { Dil.L("Gün"), Dil.L("Hafta"), Dil.L("Ay") }, () => ui.statPeriod, v => { ui.statPeriod = v; Hemen(); });
                grafik = new KremGrafik();
                grafikKart.Add(grafik);
                Serit(gidisat, 4);
            }

            static float KacanOrani(StatRow r) => r.deliveries + r.cancelled + r.lost > 0 ? (r.cancelled + r.lost) / (float)(r.deliveries + r.cancelled + r.lost) : 0f;

            void Serit(VisualElement ust, int ilk)
            {
                var s = U.Gecirgen(ust, "ik-serit");
                for (int i = ilk; i < ilk + 4; i++)
                {
                    int n = i;
                    var o = olculer[i];
                    o.kok = U.Tikla(K.Kart(s, "ik-kutu", "tiklanir", i == ilk + 3 ? "kb-son" : ""), () => { secili = n; Hemen(); });
                    o.ad_ = K.Yazi(o.kok, o.ad, "k-soluk", "k-tek");
                    var r = K.Sira(o.kok, "ik-kutu-alt");
                    o.deger = K.Yazi(r, "", "k-orta", "k-tek", "k-esnek");
                    o.cizgi = new KremMiniCizgi();
                    o.cizgi.AddToClassList("ik-cizgi");
                    r.Add(o.cizgi);
                }
            }

            void GidisatYenile()
            {
                var h = StatsHistory.I;
                bool var1 = h != null && h.Days.Count > 0;
                U.Goster(bos.kok, !var1);
                U.Goster(grafikKart, var1);
                foreach (var o in olculer) U.Goster(o.kok.parent, var1);
                if (!var1) return;
                donem.Yenile();
                // İtibar, kurye ve kasa kutusu şimdiki değeri gösterir (üstteki kasayla aynı); öbürleri biten son dönemi, adıyla
                foreach (var o in olculer)
                    if (o.simdi != null)
                    {
                        float x = o.simdi();
                        U.Metin(o.deger, o.bicim(x));
                        if (o == olculer[7]) K.Ton(o.deger, x < 0f ? "k-kotu" : null);
                    }
                // Veri gece bir kez değişir: gün, dönem ya da seçim değişmediyse yeniden çizilmez
                string yeni = h.Days.Count + "|" + ui.statPeriod + "|" + secili;
                if (yeni == imza) return;
                imza = yeni;
                var satirlar = ui.BuildStats(h.Days, ui.statPeriod);
                etiketler = satirlar.ConvertAll(r => r.label);
                StatRow enIyi = null;
                foreach (var r in satirlar) if (enIyi == null || r.net > enIyi.net) enIyi = r;
                for (int i = 0; i < olculer.Count; i++)
                {
                    var o = olculer[i];
                    o.v.Clear();
                    foreach (var r in satirlar) o.v.Add(o.f(r));
                    float son = o.v.Count > 0 ? o.v[o.v.Count - 1] : 0f;
                    if (o.simdi == null)
                    {
                        U.Metin(o.ad_, o.ad + " · " + (ui.statPeriod == 0 ? Dil.L("dün") : etiketler.Count > 0 ? etiketler[etiketler.Count - 1] : ""));
                        U.Metin(o.deger, o.bicim(son));
                        K.Ton(o.deger, i == 0 ? KB.ParaTonu((long)son) : null);
                    }
                    o.cizgi.Ayarla(o.v, K.Mavi);
                    o.kok.EnableInClassList("secili", i == secili);
                }
                var s = olculer[secili];
                U.Metin(grafikAd, s.ad);
                float top = 0f;
                int gun = 0, kayip = 0, teslim = 0;
                foreach (var r in satirlar) { top += s.f(r); gun += r.days; kayip += r.cancelled + r.lost; teslim += r.deliveries; }
                U.Metin(grafikAlt, secili == 0 ? Dil.F("günde {0} · en iyi {1}", s.bicim(gun > 0 ? top / gun : 0f), enIyi != null ? enIyi.label : "")
                                 : secili == 4 ? Dil.F("ortalama %{0:0.#} · {1} sipariş", teslim + kayip > 0 ? kayip * 100f / (teslim + kayip) : 0f, kayip)
                                 : secili < 4 ? Dil.F("günde ~{0}", s.bicim(gun > 0 ? top / gun : 0f)) : Dil.L("dönem sonundaki değer"));
                grafik.Ayarla(s.v, etiketler, s.cubuk, s.renk, s.bicim, s.min, s.max);
            }

            // ================================================================== kaçanlar

            void KacanKur()
            {
                kacanBos = K.BosDurum(kacanlar, "saat", Dil.L("Veri birkaç saatlik oyundan sonra görünür."));
                icerik = U.Gecirgen(kacanlar, "k-govde");
                var k = K.Kart(icerik, "ik-tablo");
                var b = K.Sira(k, "ik-tablo-bas");
                K.Yazi(b, Dil.L("Hangi saatte sipariş kaçıyor?"), "k-orta", "k-tek");
                oran = K.Yazi(b, "", "k-buyuk", "k-ara", "k-sabit", "ik-oran");
                K.Soru(b, () => Dil.L("Hücrede kaçan sipariş oranı ve parantez içinde o dilimde gelen + kaçan sipariş sayısı (7 gün). ") +
                                Dil.L("Kırmızı %15+, sarı %7+. Son satır bütün şehrin ortalama teslim süresi."));
                K.Bosluk(b);
                modSec = K.Secenek(b, new[] { Dil.L("Kaçan"), Dil.L("Gelen"), Dil.L("Kurye açığı") }, () => mod, v => { mod = v; sonAnahtar = -1; Hemen(); });
                K.MenuDugmesi(b, () => new List<K.MenuOge>
                {
                    new K.MenuOge(Dil.L("Son 7 gün, saat saat"), () => ui.KremDokum(Dil.L("Son 7 gün, saat saat"), y => UiAnalitik.Dokum(ui, y))),
                    new K.MenuOge(Dil.L("Haritada göster"), () => { ui.SetHeat(HeatMode.Kacan); ui.panelOpen = false; }),
                }).AddToClassList("k-ara");
                var h = K.Sira(k, "ik-satir");
                K.Yazi(h, "", "ik-satir-ad");
                foreach (var ad in UiAnalitik.DilimAd) K.Yazi(h, ad, "k-soluk", "ik-baslik");
                tablo = K.Kolon(k);
                var s = K.Sira(k, "ik-satir");
                K.Yazi(s, Dil.L("Süre"), "k-soluk", "ik-satir-ad");
                for (int i = 0; i < UiAnalitik.DilimBas.Length; i++) sureler.Add(K.Yazi(s, "", "ik-baslik"));

                oneriBaslik = K.Yazi(icerik, Dil.L("Ne yapmalı?"), "k-orta", "ik-oneri-bas");
                var kap = K.Kaydir(icerik).contentContainer;
                oneriler = new U.Liste<string, Oneri, OneriSatiri>(kap, o => o.anahtar, _ =>
                {
                    var r = new OneriSatiri { s = K.Satir(kap) };
                    r.s.kok.AddToClassList("ik-oneri");
                    r.simge = K.Simge(r.s.sol, "saat", 38f);
                    r.d = K.Dugme(r.s.sag, "", () => r.tik?.Invoke());
                    ui.Ipucu(r.s.kok, () => r.s.ad.isElided || r.s.alt.isElided ? r.s.ad.text + "\n" + r.s.alt.text : null);
                    return r;
                }, r => r.s.kok, OneriYaz);
            }

            void OneriYaz(OneriSatiri r, Oneri o)
            {
                bool ilk = oneriListe.Count > 0 && oneriListe[0] == o;
                r.s.Secili = ilk;
                K.SimgeAyarla(r.simge, o.simge);
                U.Metin(r.s.ad, o.ad);
                U.Metin(r.s.alt, o.alt);
                U.Goster(r.d, o.dugme != null);
                U.Metin(r.d, o.dugme);
                r.d.EnableInClassList("k-ana", ilk);
                r.tik = o.tik;
            }

            Hucre HucreKur(VisualElement ust)
            {
                var h = new Hucre { kok = U.Gecirgen(ust, "ik-hucre") };
                h.a = K.Yazi(h.kok, "", "k-orta");
                h.b = K.Yazi(h.kok, "", "k-tek");
                return h;
            }

            static void HucreRengi(Hucre h, string ton)
            {
                h.kok.EnableInClassList("iyi", ton == "iyi");
                h.kok.EnableInClassList("orta", ton == "orta");
                h.kok.EnableInClassList("kotu", ton == "kotu");
            }

            void KacanYenile()
            {
                modSec.Yenile();
                // Veri saat başı değişir
                int anahtar = GameClock.I.Day * 24 + GameClock.I.Hour;
                if (anahtar == sonAnahtar) return;
                sonAnahtar = anahtar;
                var o = SaatAnalizi.Topla();
                bool var1 = o.gunSayisi > 0 && o.toplamSiparis + o.toplamKacan > 0;
                U.Goster(kacanBos.kok, !var1);
                U.Goster(icerik, var1);
                if (!var1) return;
                int acik = Mathf.Clamp(CityMap.I.UnlockLevel, 1, SaatAnalizi.Bolge - 1);
                float genel = o.toplamKacan / (float)Mathf.Max(1, o.toplamSiparis + o.toplamKacan);
                U.Metin(oran, $"%{genel * 100f:0.#}");
                K.Ton(oran, genel > 0.1f ? "k-kotu" : genel > 0.05f ? "k-vur" : "k-iyi");

                int satir = mod == 2 ? 1 : acik, dilim = UiAnalitik.DilimBas.Length;
                while (bolgeler.Count < satir)
                {
                    var y = new Bolge { kok = K.Sira(tablo, "ik-satir") };
                    y.ad = K.Yazi(y.kok, "", "ik-satir-ad", "k-tek");
                    for (int d = 0; d < dilim; d++) y.hucreler.Add(HucreKur(y.kok));
                    bolgeler.Add(y);
                }
                int enCok = 1;
                if (mod == 1) for (int b = 1; b <= acik; b++) for (int d = 0; d < dilim; d++) enCok = Mathf.Max(enCok, o.Hacim(b, UiAnalitik.DilimBas[d], UiAnalitik.DilimBit[d]));
                for (int i = 0; i < bolgeler.Count; i++)
                {
                    U.Goster(bolgeler[i].kok, i < satir);
                    if (i >= satir) continue;
                    int b = i + 1;
                    bolgeler[i].kok.EnableInClassList("alcak", satir > 2);
                    U.Metin(bolgeler[i].ad, mod == 2 ? Dil.L("Bütün şehir") : CityMap.DistrictNames[b]);
                    for (int d = 0; d < dilim; d++)
                    {
                        var h = bolgeler[i].hucreler[d];
                        int h0 = UiAnalitik.DilimBas[d], h1 = UiAnalitik.DilimBit[d];
                        if (mod == 2)
                        {
                            float t = 0f;
                            for (int s = h0; s < h1; s++) t += o.ortBekleyen[s % 24] - o.ortBosta[s % 24];
                            t /= h1 - h0;
                            U.Metin(h.a, t > 0.05f ? $"+{t:0.#}" : t < -0.05f ? $"−{-t:0.#}" : "0");
                            U.Metin(h.b, t > 0.5f ? Dil.L("kurye eksik") : t < -0.5f ? Dil.L("kurye boş") : Dil.L("dengede"));
                            HucreRengi(h, t >= 2f ? "kotu" : t > 0.5f ? "orta" : "iyi");
                            continue;
                        }
                        int n = o.Hacim(b, h0, h1);
                        float k = o.KacanOrani(b, h0, h1);
                        if (mod == 0)
                        {
                            U.Metin(h.a, n == 0 ? "—" : $"%{k * 100f:0}");
                            U.Metin(h.b, satir > 2 ? n == 0 ? "" : n.ToString() : Dil.F("{0} sipariş", n));
                            HucreRengi(h, n < 8 ? null : k >= 0.15f ? "kotu" : k >= 0.07f ? "orta" : "iyi");
                        }
                        else
                        {
                            U.Metin(h.a, n.ToString());
                            U.Metin(h.b, satir > 2 ? "" : Dil.L("sipariş"));
                            HucreRengi(h, n >= enCok * 0.6f ? "iyi" : null);
                        }
                    }
                }
                for (int d = 0; d < dilim; d++)
                {
                    int n = 0;
                    float t = 0f;
                    for (int b = 1; b <= acik; b++)
                        for (int h = UiAnalitik.DilimBas[d]; h < UiAnalitik.DilimBit[d]; h++) { n += o.teslimBS[b, h % 24]; t += o.dakikaBS[b, h % 24]; }
                    float ort = n > 0 ? t / n : 0f;
                    U.Metin(sureler[d], n > 0 ? Dil.F("{0:0} dk", ort) : "—");
                    K.Ton(sureler[d], n == 0 ? "k-soluk" : ort > 45f ? "k-kotu" : ort > 35f ? "k-vur" : null);
                }
                OnerileriTopla(o, acik);
                oneriler.Esitle(oneriListe);
            }

            /// <summary>Eski penceredeki önerilerle aynı eşikler; her birinin çözüm düğmesi var. En çok dört.</summary>
            void OnerileriTopla(SaatAnalizi.Ozet o, int acik)
            {
                oneriListe.Clear();
                var b = UiAnalitik.Bul(o, acik);
                var up = UpgradeManager.I;
                var c = CampaignManager.I;
                float gece = 0f;
                int geceN = 0;
                for (int i = 1; i <= acik; i++) { gece += o.KacanOrani(i, 23, 32) * o.Hacim(i, 23, 32); geceN += o.Hacim(i, 23, 32); }
                Action aday = () => ui.SekmeyeGit(Tab.IseAlim), kampanya = () => ui.SekmeyeGit(Tab.Kampanyalar);
                if (geceN >= 20 && gece / geceN >= 0.2f)
                    oneriListe.Add(new Oneri { anahtar = "gece", simge = "ay", ad = Dil.L("Gece kuryesi az"), alt = Dil.F("gece siparişlerinin %{0:0}'i kaçıyor", gece / geceN * 100f), dugme = Dil.L("Aday bul"), tik = aday });
                if (b.kotuD >= 0 && b.kotuO >= 0.12f && !(b.kotuD == 5 && oneriListe.Count > 0))
                {
                    bool hub = b.kotuB >= 3 && up.Level(UpgradeKind.Hub) == 0;
                    oneriListe.Add(new Oneri
                    {
                        anahtar = "kotu", simge = "uyari", ad = Dil.F("{0}, {1} arası", CityMap.DistrictNames[b.kotuB], UiAnalitik.DilimAd[b.kotuD]),
                        alt = Dil.F("siparişlerin %{0:0}'i kaçıyor", b.kotuO * 100f) + (hub ? " · " + Dil.L("mikro hub kuryeleri oraya yakın bekletir") : " · " + Dil.L("prim daha çok kuryeyi çevrimiçi yapar")),
                        dugme = hub ? Dil.L("Geliştirmeye bak") : Dil.L("Primi artır"), tik = hub ? (Action)(() => ui.SekmeyeGit(Tab.Gelistirmeler)) : kampanya
                    });
                }
                if (b.acikSaat >= 0 && b.enAcik >= 2f)
                    oneriListe.Add(new Oneri
                    {
                        anahtar = "acik", simge = "enerji", ad = Dil.F("{0:00}:00 civarı {1:0} kurye eksik", b.acikSaat, b.enAcik),
                        alt = c != null && c.aksamPrimi ? Dil.F("akşam primi şimdi %{0:0}", c.aksamPrimiYuzde * 100f) : Dil.L("akşam primi kapalı"), dugme = Dil.L("Kurye bul"), tik = aday
                    });
                if (b.bostaSaat >= 0 && b.enBosta >= 3f)
                {
                    bool isletme = up.Level(UpgradeKind.Isletme) == 0, kargo = up.Level(UpgradeKind.Kargo) == 0;
                    oneriListe.Add(new Oneri
                    {
                        anahtar = "bosta", simge = "saat", ad = Dil.F("{0:00}:00 civarı {1:0} kurye boş", b.bostaSaat, b.enBosta),
                        alt = isletme ? Dil.L("işletmelere teslimat bu saatlere paket getirir") : kargo ? Dil.L("Kargo teslimatı sakin saatleri doldurur.") : Dil.L("yeni dükkanla anlaş"),
                        dugme = isletme || kargo ? Dil.L("Geliştirmeye bak") : Dil.L("Dükkanlara bak"), tik = () => ui.SekmeyeGit(isletme || kargo ? Tab.Gelistirmeler : Tab.Dukkanlar)
                    });
                }
                if (oneriListe.Count == 0)
                    oneriListe.Add(new Oneri { anahtar = "iyi", simge = "tik", ad = Dil.L("Her şey yolunda"), alt = Dil.L("Kaçan sipariş az, kurye sayısı saatlere yetiyor.") });
            }
        }
    }
}
