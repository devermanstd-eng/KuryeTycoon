using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Ekip › Başvurular (Ornek 3) ve kuralları (Ornek 11). Kayıt süreci dört sütunlu panoda (Form · Belge · Kontrol ·
    /// Hazır; sütunda en çok üç aday, kalanı "+N kişi"). Sağda üç sayı ve haftalık kapsama; adaya basınca onun ayrıntısı.
    /// Altta reklam ve üniversite ilanı. Kayıt durumu, kontrol sıkılığı, primler ve hesap kuralları "Kurallar" penceresinde.
    /// Hesaplar eski pencereyle (UiKayitlar.cs, KapsamaTablosu.cs) aynı. Stil: Krem/BasvurularKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiKayitlar) görünür.</summary>
        static UiSekme BasvurularKremKur() => new BasvurularKrem();

        class BasvurularKrem : KremSekme
        {
            static readonly KayitAsamasi[] asamalar = { KayitAsamasi.Kayit, KayitAsamasi.Belge, KayitAsamasi.Kontrol, KayitAsamasi.Ekipman };
            const int SutunMax = 3;

            K.UyariP uyari;
            readonly List<K.UyariOge> uyariListe = new List<K.UyariOge>();
            readonly Sutun[] sutunlar = new Sutun[4];
            K.SimgeliP suzgec;
            Duyuru reklam, ilan;
            KayitAdayi secili;

            // sağ
            VisualElement genel, detay, bosPano;
            K.SayiP hiz, hesap, sirada;
            readonly Label[,] hucre = new Label[7, 4];
            readonly Label[] bolumAd = new Label[4];
            VisualElement eksikSira, eksikSimge;
            Label eksikAd, eksikGun;
            Button eksikDg;
            int eksikBolum = -1;
            K.PortreP dYuz;
            Label dAd, dAlt, dAsama, dTur, dNot, dSaat, dSecici, dSigorta;
            readonly K.YildizP[] dYildiz = new K.YildizP[4];

            class Sutun { public VisualElement kok, kap; public Label sayi; public Button fazla; public U.Liste<KayitAdayi, KayitAdayi, AdayKarti> liste; public readonly List<KayitAdayi> hepsi = new List<KayitAdayi>(), gorunen = new List<KayitAdayi>(); public Label bos; }
            class AdayKarti { public VisualElement kok, arac; public K.PortreP yuz; public Label ad, sv, sure; public KayitAdayi a; }
            class Duyuru { public VisualElement kok; public Label ad, alt; public K.AlP al; public Label suruyor; }

            protected override void Kur()
            {
                suzgec = K.SimgeliDugme(Sag(), "filtre", Dil.L("Süz"), SuzgecAc);
                K.KurallarDugmesi(Sag(), Kurallar).kok.AddToClassList("k-ara");
                uyari = K.UyariSeridi(kok);
                var (sol, sag) = K.IkiBolme(kok, 355f);

                var pano = K.Sira(sol, "kb2-pano");
                string[] adlar = { Dil.L("Form"), Dil.L("Belge"), Dil.L("Kontrol"), Dil.L("Hazır") };
                string[] renkler = { "mavi", "mavi", "sari", "yesil" };
                for (int i = 0; i < 4; i++)
                {
                    int n = i;
                    var s = sutunlar[i] = new Sutun { kok = K.Kolon(pano, "kb2-sutun") };
                    if (i == 3) s.kok.AddToClassList("son");
                    var b = K.Sira(s.kok, "kb2-baslik", renkler[i]);
                    K.Yazi(b, adlar[i], "k-tek", "k-esnek");
                    s.sayi = K.Yazi(b, "", "k-orta", "k-sabit");
                    ui.Ipucu(b, () => AsamaIpucu(n));
                    s.kap = K.Kolon(s.kok);
                    s.liste = new U.Liste<KayitAdayi, KayitAdayi, AdayKarti>(s.kap, a => a, _ => AdayKur(), k => k.kok, AdayYenile);
                    s.fazla = K.Dugme(s.kok, "", () => FazlaAc(n), "kb2-fazla");
                    s.bos = K.Yazi(s.kok, Dil.L("boş"), "k-soluk", "k-ort", "kb2-bos");
                }
                bosPano = K.BosDurum(sol, "kart", Dil.L("Şu an süreçte kimse yok. Yeni kayıtlar zamanla gelir.")).kok;

                var alt = K.Sira(sol, "kb2-alt");
                reklam = DuyuruKur(alt, "megafon", Dil.L("Sosyal medya"), Dil.L("kayıt +%60 · 7 gün"), () =>
                {
                    var ks = KayitSistemi.I;
                    ui.ConfirmIfExpensive(ks.ReklamBedeli, Dil.L("Kurye reklamı"), Dil.F("7 gün sosyal medya reklamı {0} karşılığında verilsin mi?", Ft(ks.ReklamBedeli)), () => { ks.ReklamVer(); ui.UiSekmeyiYenile(); });
                });
                ilan = DuyuruKur(alt, "selfie", Dil.L("Üniversite ilanı"), Dil.L("öğrenci ×2 · 7 gün"), () =>
                {
                    var ks = KayitSistemi.I;
                    ui.ConfirmIfExpensive(ks.IlanBedeli, Dil.L("Üniversite ilanı"), Dil.F("7 gün üniversite ilanı {0} karşılığında asılsın mı?", Ft(ks.IlanBedeli)), () => { ks.IlanVer(); ui.UiSekmeyiYenile(); });
                });
                ilan.kok.AddToClassList("son");

                GenelKur(sag);
                DetayKur(sag);
            }

            Duyuru DuyuruKur(VisualElement ust, string simge, string ad, string alt, System.Action tik)
            {
                var d = new Duyuru { kok = K.Kart(ust, "kb2-duyuru") };
                K.Simge(d.kok, simge, 36f);
                var g = K.Kolon(d.kok, "k-esnek", "kb2-duyuru-yazi");
                d.ad = K.Yazi(g, ad, "k-orta", "k-tek");
                d.alt = K.Yazi(g, alt, "k-iyi", "k-tek");
                d.al = K.Al(d.kok, tik);
                d.suruyor = K.Yazi(d.kok, "", "k-iyi", "k-sabit");
                ui.Ipucu(g, () => ad + "\n" + alt);
                return d;
            }

            // ------------------------------------------------------------------ pano

            AdayKarti AdayKur()
            {
                var k = new AdayKarti { kok = K.Kart(null, "kb2-aday", "tiklanir") };
                U.Tikla(k.kok, () => { secili = secili == k.a ? null : k.a; Yenile(); });
                k.yuz = K.Portre(k.kok, 45f);
                var g = K.Kolon(k.kok, "k-esnek", "kb2-aday-yazi");
                var u = K.Sira(g);
                k.ad = K.Yazi(u, "", "k-orta", "k-tek", "k-esnek");
                k.arac = K.Simge(u, "ag_bisiklet", 25f);
                var a = K.Sira(g, "kb2-aday-alt");
                k.sv = K.Yazi(a, "", "k-soluk", "k-sabit", "k-esnek");
                k.sure = K.Yazi(a, "", "k-sabit");
                return k;
            }

            void AdayYenile(AdayKarti k, KayitAdayi a)
            {
                k.a = a;
                k.yuz.Ayarla(a.aday.name, 2);
                int b = a.aday.name.IndexOf(' ');
                U.Metin(k.ad, b > 0 ? a.aday.name.Substring(0, b) : a.aday.name);
                K.SimgeAyarla(k.arac, K.AracSimgesi(a.aday.vehicle));
                U.Metin(k.sv, Dil.F("Sv {0}", Mathf.Max(1, a.aday.level)));
                U.Metin(k.sure, SureYazi(a));
                K.Ton(k.sure, a.hesapBekliyor ? "k-vur" : "k-soluk");
                U.Sinif(k.kok, "secili", a == secili);
            }

            static string SureYazi(KayitAdayi a)
            {
                if (a.hesapBekliyor) return Dil.L("hazır");
                float h = Mathf.Max(0f, (a.asamaBitis - GameClock.I.TotalMinutes) / 60f);
                return h < 1f ? Dil.L("yakında") : h < 24f ? Dil.F("{0:0} saat", h) : Dil.F("{0:0.#} gün", h / 24f);
            }

            string AsamaIpucu(int i)
            {
                var ks = KayitSistemi.I;
                if (ks == null) return null;
                int b = ks.haftaBirakan[(int)asamalar[i]];
                return KayitSistemi.AsamaAdi(asamalar[i]) + "\n" + Dil.F("Bu hafta bu aşamada vazgeçen: {0}", b);
            }

            void FazlaAc(int i)
            {
                var s = sutunlar[i];
                K.Balon(s.fazla, k =>
                {
                    var sv = K.Kaydir(k);
                    sv.AddToClassList("kb2-hepsi");
                    sv.style.height = Mathf.Min(6, s.hepsi.Count) * 67f;
                    var satirlar = new List<AdayKarti>();
                    foreach (var a in s.hepsi)
                    {
                        var x = AdayKur();
                        AdayYenile(x, a);
                        x.kok.RegisterCallback<ClickEvent>(_ => K.Kapat());
                        sv.Add(x.kok);
                        satirlar.Add(x);
                    }
                    // yüzler karede birkaç tane çizilir: gelmeyenler sonraki turlarda yerine oturur
                    sv.schedule.Execute(() => { foreach (var x in satirlar) AdayYenile(x, x.a); }).Every(250);
                }, 250f);
            }

            // ------------------------------------------------------------------ süzgeç

            bool Suzulu => ui.applicationFilter >= 0 || ui.AnyWorkPart;

            void SuzgecAc()
            {
                K.Balon(suzgec.kok, k =>
                {
                    var adlar = new string[5];
                    var simgeler = new string[5];
                    adlar[0] = Dil.L("Hepsi");
                    for (int v = 0; v < 4; v++)
                    {
                        int n = 0;
                        foreach (var a in KayitSistemi.I.Adaylar) if ((int)a.aday.vehicle == v) n++;
                        adlar[v + 1] = n.ToString();
                        simgeler[v + 1] = K.AracSimgesi((VehicleKind)v);
                    }
                    K.Secenek(k, adlar, () => ui.applicationFilter + 1, v => { ui.applicationFilter = v - 1; Yenile(); }, simgeler);
                    for (int i = 0; i < 4; i++)
                    {
                        int b = i, n = BolumAday(i);
                        var s = K.Sira(k, "kk-saat");
                        K.Yazi(s, WorkPartNames[i]);
                        K.Yazi(s, WorkPartRange(i), "k-soluk", "k-esnek", "k-ara");
                        K.Yazi(s, n.ToString(), "k-sabit", "kk-saat-sayi");
                        K.Anahtar(s, () => ui.workParts[b], v => { ui.workParts[b] = v; Yenile(); });
                    }
                }, 380f);
            }

            int BolumAday(int bolum)
            {
                int n = 0;
                foreach (var a in KayitSistemi.I.Adaylar) if (ui.WorkInfoFor(a.aday.occupation, a.aday.scheduleSeed, GameClock.I).parts[bolum]) n++;
                return n;
            }

            // ------------------------------------------------------------------ sağ: sayılar ve kapsama

            void GenelKur(VisualElement sag)
            {
                genel = K.Kolon(sag, "kb2-genel");
                var s = K.Sayilar(genel);
                hiz = K.BuyukSayi(s, Dil.L("kayıt / gün"));
                hesap = K.BuyukSayi(s, Dil.L("hesap"));
                sirada = K.BuyukSayi(s, Dil.L("sırada"));
                ui.Ipucu(hiz.kok, HizIpucu);
                ui.Ipucu(hesap.kok, KremHesapIpucu);
                ui.Ipucu(sirada.kok, () => Dil.L("Kapalı araç türünde yeni kayıtlar bekleme listesine yazılır. Açınca bekleyenler saatte bir kişi sürece girer."));
                K.Cizgi(genel);
                var b = K.Sira(genel);
                K.Yazi(b, Dil.L("Kim ne zaman çalışıyor?"), "k-orta", "k-tek", "k-esnek");
                K.Soru(b, () => Dil.L("Sayılar: haftanın o günü o saatlerde çalışan kurye. Kırmızı: sipariş var ama kurye yok. Sarı: kurye az. ") +
                                Dil.L("Gri: o saatlerde sipariş az. Kuryeler çalışma saatlerine göre sayılır (Ekip > Başvurular'daki adaylar dahil değil)."));
                string[] gunler = { Dil.L("Pzt"), Dil.L("Sal"), Dil.L("Çar"), Dil.L("Per"), Dil.L("Cum"), Dil.L("Cmt"), Dil.L("Paz") };
                var g = K.Sira(genel, "kb2-gunler");
                K.Yazi(g, "", "kb2-bolum");
                foreach (var x in gunler) K.Yazi(g, x, "k-soluk", "k-ort", "kb2-gun");
                for (int p = 0; p < 4; p++)
                {
                    int pp = p;
                    var r = K.Sira(genel, "kb2-kapsama");
                    bolumAd[p] = K.Yazi(r, WorkPartNames[p], "k-tek", "kb2-bolum", "tiklanir");
                    U.Tikla(bolumAd[p], () => { bool v = ui.workParts[pp]; System.Array.Clear(ui.workParts, 0, 4); ui.workParts[pp] = !v; Yenile(); });
                    for (int d = 0; d < 7; d++) hucre[d, p] = K.Yazi(r, "", "k-ort", "kb2-hucre");
                    ui.Ipucu(r, () => BolumIpucu(pp));
                }
                K.Bosluk(genel);
                eksikSira = K.Sira(genel, "kb2-eksik");
                eksikSimge = K.Simge(eksikSira, "ay", 32f);
                var e = K.Kolon(eksikSira, "k-esnek", "kb2-duyuru-yazi");
                eksikAd = K.Yazi(e, "", "k-tek");
                eksikGun = K.Yazi(e, "", "k-kotu", "k-tek");
                eksikDg = K.Dugme(eksikSira, "", () =>
                {
                    if (eksikBolum < 0) return;
                    System.Array.Clear(ui.workParts, 0, 4);
                    ui.workParts[eksikBolum] = true;
                    ui.applicationFilter = -1;
                    Yenile();
                });
                ui.Ipucu(e, () => eksikBolum >= 0 ? KapsamaIpucu(eksikBolum) : null);
            }

            string BolumIpucu(int p)
            {
                var k = ui.Kapsama();
                return k == null ? null : Dil.F("{0} {1}: sipariş {2} (hafta içi), {3} (hafta sonu)", WorkPartNames[p], WorkPartRange(p), TalepAdi(k.talep[0, p]), TalepAdi(k.talep[5, p]));
            }

            string HizIpucu()
            {
                var ks = KayitSistemi.I;
                if (ks == null) return null;
                string s = Dil.L("Tahmini günlük kayıt: itibar, bonus çarpanı ve kampanyalara göre.") + "\n" +
                           Dil.F("Bu hafta: {0} kayıt · {1} hesap açıldı · {2} kontrolde elendi · ", ks.haftaKayit, ks.haftaAktif, ks.haftaElenen) +
                           Dil.F("{0} ilk haftada bıraktı · {1} askı", ks.haftaIlkHafta, ks.haftaAski);
                if (ks.gecenHaftaKayit + ks.gecenHaftaAktif == 0) return s;
                int gb = 0;
                foreach (var x in ks.gecenHaftaBirakan) gb += x;
                return s + "\n" + Dil.F("Geçen hafta: {0} kayıt · {1} hesap açıldı · {2} vazgeçti · ", ks.gecenHaftaKayit, ks.gecenHaftaAktif, gb) +
                       Dil.F("{0} elendi · {1} ilk haftada bıraktı", ks.gecenHaftaElenen, ks.gecenHaftaIlkHafta);
            }

            void KapsamaYenile()
            {
                var k = ui.Kapsama();
                eksikBolum = -1;
                if (k != null)
                {
                    int enCok = 0;
                    for (int p = 0; p < 4; p++)
                    {
                        int eksik = 0;
                        for (int d = 0; d < 7; d++)
                        {
                            var du = k.durum[d, p];
                            var h = hucre[d, p];
                            U.Metin(h, k.kurye[d, p].ToString());
                            U.Sinif(h, "eksik", du == KapsamaDurum.Eksik);
                            U.Sinif(h, "az", du == KapsamaDurum.Az);
                            U.Sinif(h, "tamam", du == KapsamaDurum.Tamam);
                            if (du == KapsamaDurum.Eksik) eksik += 10; else if (du == KapsamaDurum.Az) eksik++;
                        }
                        if (eksik > enCok) { enCok = eksik; eksikBolum = p; }
                        U.Sinif(bolumAd[p], "secili", ui.workParts[p]);
                    }
                }
                U.Goster(eksikSira, eksikBolum >= 0);
                if (eksikBolum < 0) return;
                bool yok = false;
                for (int d = 0; d < 7; d++) yok |= k.durum[d, eksikBolum] == KapsamaDurum.Eksik;
                K.SimgeAyarla(eksikSimge, eksikBolum == 3 ? "ay" : eksikBolum == 2 ? "saat" : "gunes");
                U.Metin(eksikAd, yok ? Dil.F("{0}: kurye yok", WorkPartNames[eksikBolum]) : Dil.F("{0}: kurye az", WorkPartNames[eksikBolum]));
                U.Metin(eksikGun, ui.KapsamaEksikGunler(k, eksikBolum, yok));
                int n = BolumAday(eksikBolum);
                U.Goster(eksikDg, n > 0);
                U.Metin(eksikDg, Dil.F("{0} aday göster", n));
            }

            // ------------------------------------------------------------------ sağ: aday ayrıntısı

            void DetayKur(VisualElement sag)
            {
                detay = K.Kolon(sag, "kb2-genel");
                var b = K.Sira(detay);
                dYuz = K.Portre(b, 76f);
                var g = K.Kolon(b, "k-esnek", "kk-kisi");
                dAd = K.Yazi(g, "", "k-orta", "k-tek");
                dAlt = K.Yazi(g, "", "k-soluk", "k-tek");
                dAsama = K.Yazi(g, "", "k-vur", "k-tek");
                K.Cizgi(detay);
                string[] ad = { Dil.L("Hız"), Dil.L("Dikkat"), Dil.L("Nezaket"), Dil.L("Dayanıklılık") };
                for (int i = 0; i < 4; i++)
                {
                    var s = K.Sira(detay, "kb2-beceri");
                    K.Yazi(s, ad[i], "k-esnek", "k-tek");
                    dYildiz[i] = K.Yildiz(s, 20f);
                }
                K.Cizgi(detay);
                dSaat = K.Yazi(detay, "", "k-sar");
                dSecici = K.KV(detay, Dil.L("Seçicilik"), "");
                dSigorta = K.KV(detay, Dil.L("Sigorta"), "");
                dTur = K.Yazi(detay, "", "k-soluk", "k-sar", "k-alt-ara");
                dNot = K.Yazi(detay, "", "k-sar", "k-alt-ara");
                K.Bosluk(detay);
                K.Dugme(detay, Dil.L("Geri"), () => { secili = null; Yenile(); }, "k-alt-ara");
            }

            void DetayYenile()
            {
                var a = secili;
                var c = a.aday;
                dYuz.Ayarla(c.name, 2);
                U.Metin(dAd, c.name);
                U.Metin(dAlt, Courier.OccupationLabel(c.occupation) + " · " + GameData.Vehicle(c.vehicle).name);
                U.Metin(dAsama, KayitSistemi.AsamaAdi(a.asama) + " · " + (a.hesapBekliyor ? Dil.L("Hesap sınırı dolu") : SureYazi(a)));
                dYildiz[0].Ayarla(SpeedStars(c.speedSkill));
                dYildiz[1].Ayarla(CareStars(c.care));
                dYildiz[2].Ayarla(CareStars(c.politeness));
                dYildiz[3].Ayarla(StaminaStars(c.stamina));
                U.Metin(dSaat, string.Join("\n", ui.WorkInfoFor(c.occupation, c.scheduleSeed, GameClock.I).lines));
                U.Metin(dSecici, c.pickiness >= 0.75f ? Dil.L("çok seçici") : c.pickiness >= 0.45f ? Dil.L("normal") : Dil.L("pek seçici değil"));
                U.Metin(dSigorta, c.insured ? Dil.L("var") : Dil.L("yok"));
                U.Metin(dTur, KayitSistemi.TurAdi(a.tur) + ": " + KayitSistemi.TurAciklama(a.tur) + (a.tavsiyeEdenAd.Length > 0 ? Dil.F(" Tavsiye eden: {0}.", a.tavsiyeEdenAd) : ""));
                U.Goster(dNot, !string.IsNullOrEmpty(c.note));
                U.Metin(dNot, "\"" + c.note + "\"");
            }

            // ------------------------------------------------------------------ Kurallar

            void Kurallar()
            {
                var ks = KayitSistemi.I;
                if (ks == null) return;
                Label kontrolAlt = null, kimlikAlt = null;
                var araclar = new VisualElement[4];
                K.KuralPenceresi(Dil.L("Başvuru kuralları"), ust =>
                {
                    var b = K.Sira(ust, "kb2-kimler");
                    K.Yazi(b, Dil.L("Kimler başvurabilir?"), "k-orta");
                    K.Soru(b, () => Dil.L("Kapalı araç türünde yeni kayıtlar bekleme listesine yazılır. Açınca bekleyenler saatte bir kişi sürece girer."));
                    var a = K.Sira(ust, "kb2-araclar");
                    for (int v = 0; v < 4; v++)
                    {
                        int vv = v;
                        var k = araclar[v] = K.Kart(a, "kb2-arac");
                        K.Simge(k, K.AracSimgesi((VehicleKind)v), 42f);
                        K.Bosluk(k);
                        K.Anahtar(k, () => ks.acik[vv], x => { ks.acik[vv] = x; K.KuralTik(); });
                        ui.Ipucu(k, () => GameData.Vehicle((VehicleKind)vv).name + (ks.bekleme[vv] > 0 ? Dil.F(" ({0} bekliyor)", ks.bekleme[vv]) : ""));
                    }
                    K.Cizgi(ust);
                    kontrolAlt = Kural(ust, "tik", Dil.L("Belge kontrolü"), " ", Dil.L("Belgeler, ehliyet ve sigorta (motorlu araç), çalışma izni kontrol edilir."),
                                       KayitSistemi.KontrolAdlari, () => ks.kontrol, v => { ks.kontrol = v; K.KuralTik(); }).alt;
                    var bonus = new string[3];
                    var prim = new string[3];
                    for (int k = 0; k < 3; k++)
                    {
                        bonus[k] = k == 0 ? Dil.L("Yok") : "+" + Ft(KayitSistemi.BonusTutar[k]);
                        prim[k] = k == 0 ? Dil.L("Yok") : Ft(KayitSistemi.PrimTutar[k]);
                    }
                    Kural(ust, "para", Dil.L("Hoş geldin primi"), Dil.F("ilk {0} paket", KayitSistemi.BonusAdet),
                          Dil.L("Kayıtları artırır, süreçte ve ilk haftada vazgeçeni azaltır. Bedeli kampanya gideri olarak ödenir."), bonus, () => ks.yeniBonus, v => ks.yeniBonus = v);
                    Kural(ust, "kalp", Dil.L("Tavsiye ödülü"), Dil.L("arkadaş getirene"),
                          Dil.F("Tavsiye primi (tavsiye edilen {0} teslimata ulaşınca, tavsiye edene)", KayitSistemi.BonusAdet) + "\n" +
                          Dil.L("Morali iyi kuryeler arkadaşlarını getirir. Tavsiyeyle gelenler süreçte yarı yarıya daha az vazgeçer."), prim, () => ks.tavsiyePrim, v => ks.tavsiyePrim = v);
                    K.Cizgi(ust);
                    string aski = Dil.F("Kurala uymayan kuryenin hesabı otomatik olarak {0} gün askıya alınır; 60 gün içinde 3. askıda hesap kapanır.", KayitSistemi.AskiGun);
                    var puan = new string[4];
                    var iptal = new string[3];
                    for (int k = 0; k < 4; k++) puan[k] = k == 0 ? Dil.L("Kural yok") : KayitSistemi.PuanSinir[k].ToString("0.0", Dil.Kultur);
                    for (int k = 0; k < 3; k++) iptal[k] = k == 0 ? Dil.L("Kural yok") : (KayitSistemi.IptalSinir[k] - 1).ToString();
                    Kural(ust, "itibar", Dil.L("En düşük puan"), Dil.L("altı askıya alınır"), Dil.L("Müşteri puanı en az (son ~30 teslimat):") + "\n" + aski, puan, () => ks.puanKurali, v => ks.puanKurali = v);
                    Kural(ust, "saat", Dil.L("Aylık iptal sınırı"), null, Dil.L("Ayda teslim almayı iptal en fazla:") + "\n" + aski, iptal, () => ks.iptalKurali, v => ks.iptalKurali = v);
                    Kural(ust, "selfie", Dil.L("Selfie kontrolü"), null, Dil.L("Kimlik doğrulama (selfie): hesabını başkasına kullandıranları yakalar:"),
                          KacakCalisma.KontrolAdlari, () => ks.kimlikKontrol, v => { ks.kimlikKontrol = v; K.KuralTik(); });
                    kimlikAlt = K.Yazi(ust, "", "k-soluk", "k-sar", "ks-aciklama");
                }, () =>
                {
                    if (kontrolAlt != null) U.Metin(kontrolAlt, ks.kontrol == 0 ? Dil.L("birkaç saat") : ks.kontrol == 1 ? Dil.L("0,5–1,5 gün") : Dil.L("1,5–3 gün"));
                    if (kimlikAlt != null) U.Metin(kimlikAlt, KacakCalisma.KontrolAciklama(ks.kimlikKontrol));
                    for (int v = 0; v < 4; v++) if (araclar[v] != null) U.Sinif(araclar[v], "soluk", !ks.acik[v]);
                });
            }

            static K.KuralP Kural(VisualElement ust, string simge, string ad, string alt, string ipucu, IList<string> adlar, System.Func<int> oku, System.Action<int> yaz) =>
                K.KuralSatiri(ust, simge, ad, alt, ipucu, adlar, oku, yaz);

            // ------------------------------------------------------------------ yenileme

            void UyariYenile(KayitSistemi ks)
            {
                var up = UpgradeManager.I;
                var eco = EconomyManager.I;
                uyariListe.Clear();
                if (up.CourierCapFull && ks.HesapBekleyen > 0)
                {
                    int bedel = up.NextCost(UpgradeKind.Platform);
                    bool alinir = bedel >= 0 && !up.IsLocked(UpgradeKind.Platform) && eco.FreeCash >= bedel;
                    uyariListe.Add(new K.UyariOge
                    {
                        metin = Dil.F("Hesaplar dolu, {0} kişi seni bekliyor", ks.HesapBekleyen),
                        ipucu = Dil.F("Kurye hesapları dolu: süreci bitiren {0} kişi hesap bekliyor. {1}", ks.HesapBekleyen, up.CourierCapHint) +
                                (ks.Dolu ? "\n" + Dil.F("Kurye hesapları dolu ve süreçte {0} kişi var: yeni kayıtlar kendiliğinden bekleme listesine yazılıyor ", ks.Adaylar.Count) +
                                           Dil.F("({0} kişi). Şirket > Geliştirme'den kurye hesabı sınırını artırınca sürece girerler.", ks.BeklemeListesi) : ""),
                        dugme = bedel < 0 ? null : Dil.F("+{0} hesap", up.PlatformEkHesap) + " · " + Ft(bedel),
                        tik = bedel < 0 ? null : alinir ? ui.KremHesapAl : (System.Action)GelistirmeyeGit,
                    });
                }
                int supheli = 0, risk = 0, askida = 0;
                foreach (var c in CourierManager.I.Couriers)
                {
                    if (KacakCalisma.Supheli(c)) supheli++;
                    if (ks.Askida(c)) { askida++; continue; }
                    if (ks.MinPuan > 0f && c.puanAdet >= 20 && c.puanOrt < ks.MinPuan + 0.15f) risk++;
                }
                if (supheli > 0) uyariListe.Add(new K.UyariOge { metin = Dil.F("{0} kuryenin hesabını başkası kullanıyor olabilir", supheli), dugme = Dil.L("Bak"), tik = KuryelereGit,
                                                                 ipucu = Dil.F("{0} kurye şüpheli: hesabını başkası kullanıyor olabilir (Ekip > Kuryeler > \"Selfie iste\").", supheli) });
                if (risk > 0) uyariListe.Add(new K.UyariOge { metin = Dil.F("{0} kuryenin puanı sınıra yakın.", risk), dugme = Dil.L("Bak"), tik = KuryelereGit });
                if (askida > 0) uyariListe.Add(new K.UyariOge { metin = Dil.F("Hesabı askıda: {0} kurye", askida), dugme = Dil.L("Bak"), tik = KuryelereGit });
                uyari.Ayarla(uyariListe);
            }

            void KuryelereGit() => ui.SekmeyeGit(Tab.Kuryeler);
            void GelistirmeyeGit() => ui.SekmeyeGit(Tab.Gelistirmeler);

            static void DuyuruYenile(Duyuru d, bool surer, int kalan, long bedel)
            {
                U.Goster(d.al.kok, !surer);
                U.Goster(d.suruyor, surer);
                U.Sinif(d.kok, "secili", surer);
                if (surer) U.Metin(d.suruyor, Dil.F("{0} gün kaldı", kalan));
                else d.al.Ayarla(bedel, EconomyManager.I.FreeCash);
            }

            public override void Yenile()
            {
                var ks = KayitSistemi.I;
                var cm = CourierManager.I;
                var up = UpgradeManager.I;
                if (ks == null || cm == null || up == null || GameClock.I == null || EconomyManager.I == null) return;
                UyariYenile(ks);

                if (ks.Adaylar.Count < 5) ui.applicationFilter = -1;
                if (ks.Adaylar.Count < 1) System.Array.Clear(ui.workParts, 0, 4);
                U.Goster(suzgec.kok, ks.Adaylar.Count >= 5 || Suzulu);
                U.Sinif(suzgec.kok, "k-ana", Suzulu);
                if (secili != null && !ks.Adaylar.Contains(secili)) secili = null;

                foreach (var s in sutunlar) s.hepsi.Clear();
                foreach (var a in ks.Adaylar)
                {
                    if (!PassesFilter(ui.applicationFilter, a.aday.vehicle) || !ui.PassesWorkFilter(a.aday)) continue;
                    int i = a.asama == KayitAsamasi.Kayit ? 0 : a.asama == KayitAsamasi.Belge ? 1 : a.asama == KayitAsamasi.Kontrol ? 2 : 3;
                    sutunlar[i].hepsi.Add(a);
                }
                bool bos = ks.Adaylar.Count == 0;
                U.Goster(bosPano, bos);
                U.Goster(sutunlar[0].kok.parent, !bos);
                foreach (var s in sutunlar)
                {
                    U.Metin(s.sayi, s.hepsi.Count.ToString());
                    s.gorunen.Clear();
                    for (int i = 0; i < s.hepsi.Count && i < SutunMax; i++) s.gorunen.Add(s.hepsi[i]);
                    s.liste.Esitle(s.gorunen);
                    int fazla = s.hepsi.Count - SutunMax;
                    U.Goster(s.fazla, fazla > 0);
                    if (fazla > 0) U.Metin(s.fazla, Dil.F("+{0} kişi", fazla));
                    U.Goster(s.bos, s.hepsi.Count == 0);
                }
                int gun = GameClock.I.Day;
                DuyuruYenile(reklam, ks.ReklamAktif, ks.reklamBitis - gun + 1, ks.ReklamBedeli);
                DuyuruYenile(ilan, ks.IlanAktif, ks.ilanBitis - gun + 1, ks.IlanBedeli);

                U.Goster(genel, secili == null);
                U.Goster(detay, secili != null);
                if (secili != null) { DetayYenile(); return; }
                hiz.Ayarla((24f * 60f / 210f * ks.KayitCarpani).ToString("0.#", Dil.Kultur));
                hesap.Ayarla(cm.Couriers.Count + " / " + up.CourierCap, up.CourierCapFull ? "k-vur" : null);
                sirada.Ayarla(ks.BeklemeListesi.ToString());
                KapsamaYenile();
            }
        }
    }
}
