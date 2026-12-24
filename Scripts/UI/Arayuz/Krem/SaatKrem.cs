using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem HUD'ın yuvarlak saati: seramik çerçeveli, camlı bir kadran. Üst yarısında havaya ve saate göre yaşayan 3B gökyüzü, alt
    /// yarısındaki plakada saat, tarih ve hava. Yaklaşan (en çok iki gün) ya da geciken fatura kadranın altına asılı rozettir; tık faturayı açar.
    ///  • Resimler önceden çizilmiş katmanlardır (Resources/UI/Ikonlar/Krem/Saat, kaynağı Tools/KremSaat~); burada yalnız kayar, döner,
    ///    kaynaşır ve renklenirler. Nerede ne kadar görünecekleri SaatSahnesi.cs'te.
    ///  • Saniyede en çok 15 kare. Oyun durunca (Paused, EventPause) sahne de durur. Sahnenin hızı gerçek süreye bağlıdır: oyun hızlanınca
    ///    bulut ve yağış hızlanmaz.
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
                s += "\n" + KremHavaAdi(w);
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

        /// <summary>Havanın adı; güneş yokken "Güneşli" yerine "Açık".</summary>
        static string KremHavaAdi(WeatherSystem w)
        {
            if (w == null) return "";
            float saat = DayNight.HourF;
            // "Açık " (sonu boşluklu): boşluksuz anahtar ayarlardaki açık / kapalı
            return w.Current == WeatherKind.Gunesli && (saat < DayNight.Sunrise || saat >= DayNight.Sunset) ? Dil.L("Açık ").Trim() : w.Name;
        }

        static readonly string[] SaatIsiklari = { "_gunduz", "_sabah", "_aksam", "_gece" };

        /// <summary>Saatin kendisi: 208 × 214 birim; resimler birim başına 2,5 piksel.</summary>
        class KremSaat : VisualElement
        {
            /// <summary>Sahnenin bir katmanı: merkezi (0,0)'da duran resim; yeri kaydırmayla verilir.</summary>
            class Katman : VisualElement
            {
                float x, y, op = -1f, olcek = 1f, aci;
                Color renk = Color.white;
                bool gorunur = true;

                internal Katman(VisualElement ust, string resim, float en, float boy)
                {
                    pickingMode = PickingMode.Ignore;
                    usageHints = UsageHints.DynamicTransform;
                    style.position = Position.Absolute;
                    style.left = -en * 0.5f; style.top = -boy * 0.5f;
                    style.width = en; style.height = boy;
                    if (resim != null)
                    {
                        var doku = KremDoku("Saat/" + resim);
                        if (doku != null) style.backgroundImage = new StyleBackground(doku);
                        style.backgroundSize = new BackgroundSize(Length.Percent(100f), Length.Percent(100f));
                    }
                    ust.Add(this);
                }

                /// <summary>Yer ve saydamlık; görünmeyen katman hiç çizilmez.</summary>
                internal void Koy(float saydam, float yeniX, float yeniY, float yeniOlcek = 1f, float yeniAci = 0f)
                {
                    bool g = saydam > 0.004f;
                    if (g != gorunur) { gorunur = g; style.display = g ? DisplayStyle.Flex : DisplayStyle.None; }
                    if (!g) return;
                    if (Mathf.Abs(saydam - op) > 0.004f || (saydam >= 1f && op < 1f)) { op = saydam; style.opacity = saydam; }
                    if (Mathf.Abs(yeniX - x) + Mathf.Abs(yeniY - y) > 0.05f) { x = yeniX; y = yeniY; style.translate = new Translate(x, y); }
                    if (Mathf.Abs(yeniOlcek - olcek) > 0.003f) { olcek = yeniOlcek; style.scale = new Scale(new Vector3(olcek, olcek, 1f)); }
                    if (Mathf.Abs(yeniAci - aci) > 0.1f) { aci = yeniAci; style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree)); }
                }

                /// <summary>Resmin üstüne çarpılan renk.</summary>
                internal void Renk(Color c)
                {
                    if (!gorunur || !SaatSahnesi.Farkli(c, renk)) return;
                    renk = c;
                    style.unityBackgroundImageTintColor = c;
                }
            }

            /// <summary>Bir bulut: aynı biçimin dört gün ışığındaki çizimi üst üste, istenirse içten aydınlatan şimşek.</summary>
            class Bulut
            {
                readonly Katman[] isikta = new Katman[4];
                readonly Katman simsekli;

                internal Bulut(VisualElement ust, string ad, float en, float boy, bool simsek)
                {
                    for (int i = 0; i < 4; i++) isikta[i] = new Katman(ust, ad + SaatIsiklari[i], en, boy);
                    if (simsek) simsekli = new Katman(ust, ad + "_x", en, boy);
                }

                internal void Koy(float op, float x, float y, Color renk, float parlama = 0f, float olcek = 1f)
                {
                    for (int i = 0; i < 4; i++)
                    {
                        isikta[i].Koy(op * SaatSahnesi.isik[i], x, y, olcek);
                        isikta[i].Renk(renk);
                    }
                    if (simsekli != null) simsekli.Koy(op * parlama, x, y, olcek);
                }
            }

            /// <summary>Yağış: tek ağda aynı resimden çok sayıda damla ya da tane. Yalnız rengi değişince yeniden kurulur, hareketi kaydırmadır.</summary>
            class Yagis : VisualElement
            {
                readonly Texture2D doku;
                readonly bool damla;
                readonly int tur;
                float x, y, op = -1f;
                bool gorunur = true;
                Color renk = Color.white;

                internal Yagis(VisualElement ust, bool damla, int tur)
                {
                    this.damla = damla;
                    this.tur = tur;
                    doku = KremDoku(damla ? "Saat/damla" : "Saat/kar");
                    pickingMode = PickingMode.Ignore;
                    usageHints = UsageHints.DynamicTransform;
                    style.position = Position.Absolute;
                    style.left = 0; style.top = 0; style.width = 208f; style.height = 108f;
                    generateVisualContent += Ciz;
                    ust.Add(this);
                }

                internal void Koy(float saydam, float yeniX, float yeniY, Color c)
                {
                    bool g = saydam > 0.004f && doku != null;
                    if (g != gorunur) { gorunur = g; style.display = g ? DisplayStyle.Flex : DisplayStyle.None; }
                    if (!g) return;
                    if (Mathf.Abs(saydam - op) > 0.004f) { op = saydam; style.opacity = saydam; }
                    if (Mathf.Abs(yeniX - x) + Mathf.Abs(yeniY - y) > 0.05f) { x = yeniX; y = yeniY; style.translate = new Translate(x, y); }
                    if (SaatSahnesi.Farkli(c, renk)) { renk = c; MarkDirtyRepaint(); }
                }

                void Ciz(MeshGenerationContext mgc)
                {
                    if (doku == null) return;
                    int n = damla ? SaatSahnesi.DamlaSayisi : SaatSahnesi.KarSayisi, bas = damla ? -2 : -1, adet = n * (3 - bas);
                    var md = mgc.Allocate(adet * 4, adet * 6, doku);
                    var bolge = md.uvRegion;   // doku atlasa konduysa uv'ler onun bölgesine
                    int k = 0;
                    for (int s = bas; s < 3; s++)
                        for (int i = 0; i < n; i++)
                        {
                            if (damla) SaatSahnesi.DamlaYeri(i, s, tur); else SaatSahnesi.KarYeri(i, s, tur);
                            float hx = SaatSahnesi.yEn * 0.5f, hy = SaatSahnesi.yBoy * 0.5f, kay = SaatSahnesi.yEgim * hy;
                            Kose(md, SaatSahnesi.yX - hx + kay, SaatSahnesi.yY + hy, renk, bolge, 0f, 0f);
                            Kose(md, SaatSahnesi.yX - hx - kay, SaatSahnesi.yY - hy, renk, bolge, 0f, 1f);
                            Kose(md, SaatSahnesi.yX + hx - kay, SaatSahnesi.yY - hy, renk, bolge, 1f, 1f);
                            Kose(md, SaatSahnesi.yX + hx + kay, SaatSahnesi.yY + hy, renk, bolge, 1f, 0f);
                        }
                    for (int q = 0; q < adet; q++, k += 4)
                    {
                        md.SetNextIndex((ushort)k); md.SetNextIndex((ushort)(k + 1)); md.SetNextIndex((ushort)(k + 2));
                        md.SetNextIndex((ushort)(k + 2)); md.SetNextIndex((ushort)(k + 3)); md.SetNextIndex((ushort)k);
                    }
                }
            }

            static void Kose(MeshWriteData md, float x, float y, Color c, Rect bolge, float u, float v) =>
                md.SetNextVertex(new Vertex
                {
                    position = new Vector3(x, y, Vertex.nearZ), tint = c,
                    uv = new Vector2(bolge.x + u * bolge.width, bolge.y + v * bolge.height)
                });

            static readonly string[] rakam = { "0", "1", "2", "3", "4", "5", "6", "7", "8", "9" };
            static readonly ushort[] gokDizin = { 0, 1, 2, 2, 3, 0, 4, 0, 3, 3, 5, 4 };
            static readonly Rect tam = new Rect(0f, 0f, 1f, 1f);
            static readonly Color ayIsigi = new Color32(191, 203, 255, 255), simsekIsigi = new Color32(255, 240, 176, 255), gunSicagi = new Color32(255, 233, 160, 255), altin = new Color32(255, 194, 74, 255);

            readonly Label[] hane = new Label[4];
            readonly int[] haneDeger = { -1, -1, -1, -1 };
            readonly Label tarih, havaAdi;
            readonly VisualElement gok;
            readonly Katman yildiz1, yildiz2, gunIsilti, gunCekirdek, gunes, ayIsilti, ay, simsekIsilti, simsek, altinIsik, yigin, camBuz, camDamla;
            readonly Bulut deniz, tavan, bulutA, bulutB, bulutC, bulutE;
            readonly Yagis karUzak, karYakin, yagmur, saganak;
            Color gokUst, gokOrta, gokAlt;
            float sonSaat = -99f, sonKare;
            int sonHava = -1, tarihGun = -1;
            bool sonGunduz;
            string tarihAy;

            internal KremSaat()
            {
                AddToClassList("krem-saat");

                // cam: yuvarlak kırpma; kenarının pürüzünü çerçeve örter. Sıra önizleme aracındakiyle aynı.
                gok = U.Gecirgen(this, "sa-gok");
                gok.generateVisualContent += GokCiz;
                var ic = U.Gecirgen(gok, "sa-ic");   // katmanların (0,0)'ı kadranın köşesi
                yildiz1 = new Katman(ic, "yildiz1", 190.4f, 88f);
                yildiz2 = new Katman(ic, "yildiz2", 190.4f, 88f);
                gunIsilti = new Katman(ic, "isilti", 150f, 150f);
                gunCekirdek = new Katman(ic, "isilti", 74f, 74f);
                gunes = new Katman(ic, "gunes", 43.2f, 43.2f);
                ayIsilti = new Katman(ic, "isilti", 92f, 92f);
                ay = new Katman(ic, "ay", 36.8f, 36.8f);
                bulutE = new Bulut(ic, "bulutC", 59.2f, 35.2f, false);
                bulutC = new Bulut(ic, "bulutC", 59.2f, 35.2f, false);
                deniz = new Bulut(ic, "bulutD", 200f, 44.8f, false);
                tavan = new Bulut(ic, "bulutT", 200f, 52.8f, true);
                karUzak = new Yagis(ic, false, 0);
                bulutB = new Bulut(ic, "bulutB", 78.4f, 48f, true);
                bulutA = new Bulut(ic, "bulutA", 104f, 62.4f, true);
                simsekIsilti = new Katman(ic, "isilti", 150f, 130f);
                simsek = new Katman(ic, "simsek", 56f, 72f);
                altinIsik = new Katman(ic, "isilti", 280f, 240f);
                yagmur = new Yagis(ic, true, 0);
                saganak = new Yagis(ic, true, 1);
                karYakin = new Yagis(ic, false, 1);
                yigin = new Katman(ic, "yigin", 184f, 28.8f);
                camBuz = new Katman(ic, "cam_buz", 180.8f, 92.8f);
                camDamla = new Katman(ic, "cam_damla", 180.8f, 92.8f);

                new Katman(this, "cerceve", 208f, 214.4f).Koy(1f, 104f, 107.2f);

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
                havaAdi.text = KremHavaAdi(WeatherSystem.I);
            }

            void GokCiz(MeshGenerationContext mgc)
            {
                // üç renkli dikey geçiş: tepe, orta, ufuk
                float w = gok.contentRect.width, orta = SaatSahnesi.GokR * 0.5f, alt = SaatSahnesi.GokR + 3f;
                if (w < 1f) return;
                var md = mgc.Allocate(6, 12);
                Kose(md, 0f, orta, gokOrta, tam, 0f, 0f); Kose(md, 0f, 0f, gokUst, tam, 0f, 0f);
                Kose(md, w, 0f, gokUst, tam, 0f, 0f); Kose(md, w, orta, gokOrta, tam, 0f, 0f);
                Kose(md, 0f, alt, gokAlt, tam, 0f, 0f); Kose(md, w, alt, gokAlt, tam, 0f, 0f);
                for (int i = 0; i < gokDizin.Length; i++) md.SetNextIndex(gokDizin[i]);
            }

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
                bool havaDegisti = hava != sonHava, gunduz = saat >= DayNight.Sunrise && saat < DayNight.Sunset;
                if (dt == 0f && !havaDegisti && fark < 0.001f) return;   // duraklatıldı: hiçbir şey değişmiyor
                if (sicrama || (dt == 0f && havaDegisti)) SaatSahnesi.HavaKoy(hava);
                if (havaDegisti || gunduz != sonGunduz) { sonHava = hava; sonGunduz = gunduz; havaAdi.text = KremHavaAdi(ws); }
                sonSaat = saat;
                SaatSahnesi.Hesapla(saat, hava, dt);
                Yerlestir();
            }

            void Yerlestir()
            {
                Color ust = SaatSahnesi.gokUst, orta = SaatSahnesi.gokOrta, alt = SaatSahnesi.gokAlt;
                if (SaatSahnesi.Farkli(ust, gokUst) || SaatSahnesi.Farkli(orta, gokOrta) || SaatSahnesi.Farkli(alt, gokAlt))
                {
                    gokUst = ust; gokOrta = orta; gokAlt = alt;
                    gok.MarkDirtyRepaint();
                }
                yildiz1.Koy(SaatSahnesi.yildiz1, 104f, 56f);
                yildiz2.Koy(SaatSahnesi.yildiz2, 104f, 56f);

                float gx = SaatSahnesi.gunX, gy = SaatSahnesi.gunY, ax = SaatSahnesi.ayX, ay_ = SaatSahnesi.ayY;
                gunIsilti.Koy(SaatSahnesi.isiltiOp * 0.75f, gx, gy, SaatSahnesi.isiltiBoy);
                gunIsilti.Renk(SaatSahnesi.gunRenk);
                gunCekirdek.Koy(SaatSahnesi.isiltiOp, gx, gy, SaatSahnesi.gunOlcek);
                gunCekirdek.Renk(gunSicagi);
                gunes.Koy(SaatSahnesi.gunOp, gx, gy, SaatSahnesi.gunOlcek);
                ayIsilti.Koy(SaatSahnesi.ayOp * 0.5f, ax, ay_);
                ayIsilti.Renk(ayIsigi);
                ay.Koy(SaatSahnesi.ayOp, ax, ay_);

                float par = SaatSahnesi.parlama * 0.9f;
                Color bulut = SaatSahnesi.bulutRenk;
                bulutE.Koy(SaatSahnesi.eOp, SaatSahnesi.eX, 38f, bulut, 0f, 0.72f);
                bulutC.Koy(SaatSahnesi.cOp, SaatSahnesi.cX, 62f, bulut);
                deniz.Koy(1f, SaatSahnesi.denizX, 91f, SaatSahnesi.denizRenk);
                tavan.Koy(SaatSahnesi.tavanY > -20f ? 1f : 0f, 104f, SaatSahnesi.tavanY, SaatSahnesi.tavanRenk, par);
                simsekIsilti.Koy(SaatSahnesi.simsekOp * 0.6f, SaatSahnesi.simsekX, 74f);
                simsekIsilti.Renk(simsekIsigi);
                simsek.Koy(SaatSahnesi.simsekOp, SaatSahnesi.simsekX, 72f, 0.95f);
                bulutB.Koy(SaatSahnesi.bOp, SaatSahnesi.bX, 56f, bulut, par, 0.9f);
                bulutA.Koy(SaatSahnesi.aOp, SaatSahnesi.aX, 66f, bulut, par, 0.9f);

                Color yagis = SaatSahnesi.yagisRenk;
                karUzak.Koy(SaatSahnesi.karOp * 0.9f, SaatSahnesi.kar2X, SaatSahnesi.kar2Y, yagis);
                altinIsik.Koy(SaatSahnesi.altinOp, gx, 60f);
                altinIsik.Renk(altin);
                yagmur.Koy(SaatSahnesi.yagOp, SaatSahnesi.yagX, SaatSahnesi.yagY, yagis);
                saganak.Koy(SaatSahnesi.sagOp, SaatSahnesi.sagX, SaatSahnesi.sagY, yagis);
                karYakin.Koy(SaatSahnesi.karOp, SaatSahnesi.kar1X, SaatSahnesi.kar1Y, yagis);
                yigin.Koy(SaatSahnesi.yiginY < 125.5f ? 1f : 0f, 104f, SaatSahnesi.yiginY);
                yigin.Renk(SaatSahnesi.yiginRenk);
                camBuz.Koy(SaatSahnesi.buzOp, 104f, 60f);
                camDamla.Koy(SaatSahnesi.damlaOp, 104f, 60f);
            }
        }
    }
}
