using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem HUD'ın yuvarlak saati: üst yarısı havaya ve saate göre yaşayan küçük gökyüzü (çizimi ve hareketi: SaatSahnesi.cs), alt yarısı
    /// saat, tarih ve hava. Yaklaşan (en çok iki gün) ya da geciken fatura kadranın altına asılı rozettir; tık faturayı açar.
    ///  • Saniyede en çok 15 kare. Katmanlar kaydırılır ve saydamlaşır; şekil yalnız rengi değişince yeniden çizilir.
    ///  • Oyun durunca (Paused, EventPause) sahne de durur. Sahnenin hızı gerçek süreye bağlıdır: oyun hızlanınca bulut ve yağış hızlanmaz.
    ///  • Rakamlar beş ayrı etikettedir: yazı tipi ne olursa olsun saat titremez.
    /// Önizleme (Unity gerekmez): python3 Tools/krem_saat_onizleme.py KLASOR
    /// </summary>
    public partial class GameUI
    {
        VisualElement kremFaturaKutu;
        Label kremFatura;
        string kremFaturaIpucu;
        KremSaat kremSaat;

        void KremSaatKur()
        {
            kremSaat = new KremSaat();
            katHud.Add(kremSaat);
            Ipucu(kremSaat, KremSaatIpucu);
            kremFaturaKutu = U.Tikla(U.El(kremSaat, "sa-fatura"), () => FaturaKagidiniAc());
            Ipucu(kremFaturaKutu, () => kremFaturaIpucu);
            K.Simge(kremFaturaKutu, "fis", 18f);
            kremFatura = K.Yazi(kremFaturaKutu, "");
            U.Goster(kremFaturaKutu, false);
        }

        void KremSaatYenile()
        {
            kremSaat.TarihYaz(GameClock.I);
            var fat = Faturalar.I;
            var fs = fat != null && Faturalar.Etkin ? fat.Siradaki : null;
            int gun = fs != null ? fat.KalanGun(fs) : 99;
            kremFaturaIpucu = fs != null ? fs.ad + " · " + Ft(fs.Kalan) : "";
            U.Goster(kremFaturaKutu, gun <= 2);
            if (gun > 2) return;
            U.Metin(kremFatura, gun < 0 ? Dil.F("{0} gün gecikti", -gun) : gun == 0 ? Dil.L("bugün son gün") : Dil.F("{0} gün", gun));
            U.Sinif(kremFaturaKutu, "gecikti", gun < 0);
        }

        /// <summary>Tarih, şimdiki hava ve etkisi, sıradaki hava, sıradaki fatura.</summary>
        string KremSaatIpucu()
        {
            string s = gZaman.ipucu();
            var w = WeatherSystem.I;
            var clock = GameClock.I;
            if (w != null && clock != null)
            {
                s += "\n" + w.Name;
                if (w.DemandFactor > 1f) s += Dil.F(" · siparişler %{0:0} artar", (w.DemandFactor - 1f) * 100f);
                if (w.WeatherBonus > 0) s += Dil.F(" · kurye hava bonusu +{0}", Ft(w.WeatherBonus));
                if (w.CustomerSurcharge > 0) s += Dil.F(" · müşteriye kötü hava ücreti +{0}", Ft(w.CustomerSurcharge));
                float boost = CampaignManager.I != null ? CampaignManager.I.WeatherBoostPercent : 0f;
                if (boost > 0f) s += Dil.F(" · hava boostu %{0:0}", boost * 100f);
                for (float dk = 10f; dk <= 1440f; dk += 10f)
                {
                    float t = clock.TotalMinutes + dk;
                    var k = w.At(t);
                    if (k == w.Current) continue;
                    s += "\n" + Dil.F("{0:00}:00'ten itibaren {1}", Mathf.FloorToInt(t % 1440f / 60f), WeatherSystem.Ad(k));
                    break;
                }
            }
            if (!string.IsNullOrEmpty(kremFaturaIpucu)) s += "\n" + kremFaturaIpucu;
            return s;
        }

        /// <summary>Saatin kendisi: 208 × 214 birim (panel ölçeği büyütüp küçültür; çizim vektör olduğu için her çözünürlükte keskin).</summary>
        class KremSaat : VisualElement
        {
            /// <summary>Sahnenin bir katmanı. merkez: 0 ise kadran boyunda; değilse kendi (0,0)'ı ortasında olan kare (güneş, ay, bulut, şimşek).</summary>
            class Katman : VisualElement
            {
                readonly Action ciz;
                readonly float merkez;
                Color r1, r2;
                float r3 = -9f, x, y, op = -1f, olcek = 1f, aci;
                bool gorunur = true;

                internal Katman(VisualElement ust, Action ciz, float yari = 0f)
                {
                    this.ciz = ciz;
                    merkez = yari;
                    pickingMode = PickingMode.Ignore;
                    usageHints = UsageHints.DynamicTransform;
                    style.position = Position.Absolute;
                    style.left = -yari; style.top = -yari;
                    style.width = yari > 0f ? yari * 2f : 208f;
                    style.height = yari > 0f ? yari * 2f : 214f;
                    generateVisualContent += Boya;
                    ust.Add(this);
                }

                void Boya(MeshGenerationContext mgc)
                {
                    SaatSahnesi.Basla(mgc.painter2D, merkez, merkez);
                    ciz();
                }

                /// <summary>Yer ve saydamlık; görünmeyen katman hiç çizilmez.</summary>
                internal bool Koy(float saydam, float yeniX = 0f, float yeniY = 0f, float yeniOlcek = 1f, float yeniAci = 0f)
                {
                    bool g = saydam > 0.004f && yeniOlcek > 0.01f;
                    if (g != gorunur) { gorunur = g; style.display = g ? DisplayStyle.Flex : DisplayStyle.None; }
                    if (!g) return false;
                    if (Mathf.Abs(saydam - op) > 0.004f) { op = saydam; style.opacity = saydam; }
                    if (Mathf.Abs(yeniX - x) + Mathf.Abs(yeniY - y) > 0.05f) { x = yeniX; y = yeniY; style.translate = new Translate(x, y); }
                    if (Mathf.Abs(yeniOlcek - olcek) > 0.004f) { olcek = yeniOlcek; style.scale = new Scale(new Vector3(olcek, olcek, 1f)); }
                    if (Mathf.Abs(yeniAci - aci) > 0.2f) { aci = yeniAci; style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree)); }
                    return true;
                }

                /// <summary>Şeklin bağlı olduğu renkler; gözle görülür değişince yeniden çizilir.</summary>
                internal void Renkler(Color a, Color b, float c)
                {
                    if (!SaatSahnesi.Farkli(a, r1) && !SaatSahnesi.Farkli(b, r2) && Mathf.Abs(c - r3) < 0.015f) return;
                    r1 = a; r2 = b; r3 = c;
                    MarkDirtyRepaint();
                }
            }

            static readonly string[] rakam = { "0", "1", "2", "3", "4", "5", "6", "7", "8", "9" };
            static readonly ushort[] gokDizin = { 0, 1, 2, 2, 3, 0, 1, 4, 5, 5, 2, 1 };

            readonly Label[] hane = new Label[4];
            readonly int[] haneDeger = { -1, -1, -1, -1 };
            readonly Label tarih, havaAdi;
            readonly VisualElement gok, parlama;
            readonly Katman yildiz1, yildiz2, isin, gunes, ay, uzak, titreme, sehir, catiKar, isik1, isik2, yagmur, saganak, karUzak, tavan, simsek,
                            bulutC, bulutB, bulutA, karYakin, buz, ruzgar;
            Color gokUst, gokOrta, gokAlt;
            float sonSaat = -99f, sonKare;
            int sonHava = -1, tarihGun = -1;
            string tarihAy;

            internal KremSaat()
            {
                AddToClassList("krem-saat");
                new Katman(this, SaatSahnesi.ZeminCiz);

                // gökyüzü: yuvarlak kırpma; kenarının pürüzünü çerçevenin halkası örter
                gok = U.Gecirgen(this, "sa-gok");
                gok.generateVisualContent += GokCiz;
                var ic = U.Gecirgen(gok, "sa-ic");   // katmanların (0,0)'ı kadranın köşesi
                yildiz1 = new Katman(ic, () => SaatSahnesi.YildizCiz(0));
                yildiz2 = new Katman(ic, () => SaatSahnesi.YildizCiz(1));
                isin = new Katman(ic, SaatSahnesi.IsinCiz, 40f);
                gunes = new Katman(ic, SaatSahnesi.GunesCiz, 40f);
                ay = new Katman(ic, SaatSahnesi.AyCiz, 40f);
                uzak = new Katman(ic, SaatSahnesi.UzakCiz);
                titreme = new Katman(ic, SaatSahnesi.TitremeCiz);
                sehir = new Katman(ic, SaatSahnesi.SehirCiz);
                catiKar = new Katman(ic, SaatSahnesi.CatiKarCiz);
                isik1 = new Katman(ic, () => SaatSahnesi.IsiklarCiz(1));
                isik2 = new Katman(ic, () => SaatSahnesi.IsiklarCiz(2));
                yagmur = new Katman(ic, () => SaatSahnesi.YagmurCiz(0));
                saganak = new Katman(ic, () => SaatSahnesi.YagmurCiz(1));
                karUzak = new Katman(ic, () => SaatSahnesi.KarCiz(0));
                tavan = new Katman(ic, SaatSahnesi.TavanCiz);
                simsek = new Katman(ic, SaatSahnesi.SimsekCiz, 40f);
                bulutC = new Katman(ic, () => SaatSahnesi.BulutCiz(2), 40f);
                bulutB = new Katman(ic, () => SaatSahnesi.BulutCiz(1), 40f);
                bulutA = new Katman(ic, () => SaatSahnesi.BulutCiz(0), 40f);
                karYakin = new Katman(ic, () => SaatSahnesi.KarCiz(1));
                buz = new Katman(ic, SaatSahnesi.BuzCiz);
                ruzgar = new Katman(ic, SaatSahnesi.RuzgarCiz);
                parlama = U.Gecirgen(ic, "sa-parlama");

                new Katman(this, SaatSahnesi.CerceveCiz);

                for (int i = 0; i < 4; i++) hane[i] = U.Kalin(this, "", "sa-hane", "sa-h" + i);
                U.Kalin(this, ":", "sa-hane", "sa-iki");
                tarih = K.Yazi(this, "", "k-soluk", "sa-alt", "sa-tarih");
                havaAdi = K.Yazi(this, "", "k-soluk", "sa-alt", "sa-hava");
                schedule.Execute(Kare).Every(66);
            }

            internal void TarihYaz(GameClock c)
            {
                if (c == null) return;
                string ayAdi = c.MonthName;
                if (c.Day == tarihGun && ReferenceEquals(ayAdi, tarihAy)) return;   // dil değişince ayın adı başka dizedir
                tarihGun = c.Day;
                tarihAy = ayAdi;
                tarih.text = c.DayOfMonth + " " + KisaAy(ayAdi) + " · " + KisaGun(c.DayName);
                sonHava = -1;
            }

            void GokCiz(MeshGenerationContext mgc)
            {
                // üç renkli dikey geçiş: tepe, orta, ufuk
                float w = gok.contentRect.width, orta = SaatSahnesi.GokR * 0.5f, alt = SaatSahnesi.GokR + 1f;
                if (w < 1f) return;
                var md = mgc.Allocate(6, 12);
                Kose(md, 0f, orta, gokOrta); Kose(md, 0f, 0f, gokUst); Kose(md, w, 0f, gokUst); Kose(md, w, orta, gokOrta);
                Kose(md, 0f, alt, gokAlt); Kose(md, w, alt, gokAlt);
                for (int i = 0; i < gokDizin.Length; i++) md.SetNextIndex(gokDizin[i]);
            }

            static void Kose(MeshWriteData md, float x, float y, Color c) =>
                md.SetNextVertex(new Vertex { position = new Vector3(x, y, Vertex.nearZ), tint = c });

            void Hane(int i, int deger)
            {
                if (haneDeger[i] == deger) return;
                haneDeger[i] = deger;
                hane[i].text = rakam[deger];
            }

            void Kare()
            {
                var clock = GameClock.I;
                if (clock == null) return;
                float simdi = Time.unscaledTime, dt = Mathf.Clamp(simdi - sonKare, 0f, 0.2f);
                sonKare = simdi;
                if (clock.Paused || clock.EventPause) dt = 0f;

                float saat = DayNight.HourF;
                int h = Mathf.Clamp((int)saat, 0, 23), m = Mathf.Clamp((int)((saat - h) * 60f), 0, 59);
                Hane(0, h / 10); Hane(1, h % 10); Hane(2, m / 10); Hane(3, m % 10);

                var ws = WeatherSystem.I;
                int hava = ws != null ? (int)ws.Current : 0;
                float fark = Mathf.Abs(saat - sonSaat);
                bool sicrama = Mathf.Min(fark, 24f - fark) > 1.5f || fark > 24f;   // ilk açılış, kayıttan yükleme
                bool havaDegisti = hava != sonHava;
                if (dt == 0f && !havaDegisti && fark < 0.001f) return;   // duraklatıldı: hiçbir şey değişmiyor
                if (sicrama || (dt == 0f && havaDegisti)) SaatSahnesi.HavaKoy(hava);
                if (havaDegisti) { sonHava = hava; U.Metin(havaAdi, ws != null ? ws.Name : ""); }
                sonSaat = saat;
                SaatSahnesi.Hesapla(saat, hava, dt);
                Yerlestir();
            }

            void Yerlestir()
            {
                Color ust = SaatSahnesi.gokUst, orta = SaatSahnesi.gokOrta, alt = SaatSahnesi.gokAlt, bos = default;
                float gece = SaatSahnesi.gece;
                if (SaatSahnesi.Farkli(ust, gokUst) || SaatSahnesi.Farkli(orta, gokOrta) || SaatSahnesi.Farkli(alt, gokAlt))
                {
                    gokUst = ust; gokOrta = orta; gokAlt = alt;
                    gok.MarkDirtyRepaint();
                }
                yildiz1.Koy(SaatSahnesi.yildiz1);
                yildiz2.Koy(SaatSahnesi.yildiz2);
                float gx = SaatSahnesi.gunX, gy = SaatSahnesi.gunY, go = SaatSahnesi.gunOlcek;
                float gunVar = gy < 124f ? 1f : 0f, ayVar = SaatSahnesi.ayY < 124f ? 1f : 0f;   // ufkun altındaki çizilmez
                if (isin.Koy(gunVar, gx, gy, go, SaatSahnesi.isinDon)) isin.Renkler(SaatSahnesi.gunRenk, bos, 0f);
                if (gunes.Koy(gunVar, gx, gy, go)) gunes.Renkler(SaatSahnesi.gunRenk, bos, 0f);
                ay.Koy(ayVar, SaatSahnesi.ayX, SaatSahnesi.ayY, SaatSahnesi.ayOlcek);

                uzak.Renkler(SaatSahnesi.uzakRenk, bos, 0f);
                sehir.Renkler(SaatSahnesi.sehirTon, bos, gece + SaatSahnesi.sehirGri * 3f);
                if (titreme.Koy(SaatSahnesi.titremeOp, 0f, SaatSahnesi.titremeY)) titreme.Renkler(bos, bos, gece);
                if (catiKar.Koy(SaatSahnesi.catiKar)) catiKar.Renkler(bos, bos, gece);
                isik1.Koy(SaatSahnesi.pencere1);
                isik2.Koy(SaatSahnesi.pencere2);

                if (yagmur.Koy(SaatSahnesi.yagOp, SaatSahnesi.yagX, SaatSahnesi.yagY)) yagmur.Renkler(bos, bos, gece);
                if (saganak.Koy(SaatSahnesi.sagOp, SaatSahnesi.sagX, SaatSahnesi.sagY)) saganak.Renkler(bos, bos, gece);
                karUzak.Koy(SaatSahnesi.karOp, SaatSahnesi.kar2X, SaatSahnesi.kar2Y);
                karYakin.Koy(SaatSahnesi.karOp, SaatSahnesi.kar1X, SaatSahnesi.kar1Y);

                Color on = SaatSahnesi.bulutOn, golge = SaatSahnesi.bulutGolge;
                if (tavan.Koy(SaatSahnesi.tavanY > -45f ? 1f : 0f, 0f, SaatSahnesi.tavanY)) tavan.Renkler(golge, ust, on.r);
                simsek.Koy(SaatSahnesi.simsekOp, SaatSahnesi.simsekX, 56f);
                BulutKoy(bulutC, SaatSahnesi.cX, SaatSahnesi.cY, on, golge, gece);
                BulutKoy(bulutB, SaatSahnesi.bX, SaatSahnesi.bY, on, golge, gece);
                BulutKoy(bulutA, SaatSahnesi.aX, SaatSahnesi.aY, on, golge, gece);

                if (buz.Koy(SaatSahnesi.buzOp, 0f, SaatSahnesi.buzY)) buz.Renkler(bos, bos, gece);
                if (ruzgar.Koy(SaatSahnesi.ruzgarOp, SaatSahnesi.ruzgarX)) ruzgar.Renkler(bos, bos, gece);
                float pr = SaatSahnesi.parlama;
                if (parlama.style.opacity.value != pr || parlama.style.opacity.keyword != StyleKeyword.Undefined) parlama.style.opacity = pr;
            }

            static void BulutKoy(Katman b, float x, float y, Color on, Color golge, float gece)
            {
                if (b.Koy(x > -48f && x < 256f ? 1f : 0f, x, y)) b.Renkler(on, golge, gece);
            }
        }
    }
}
