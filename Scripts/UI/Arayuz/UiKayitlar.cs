using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kayıtlar penceresi (UI Toolkit, Yazıcı ile; eski IMGUI DrawKayit yerine). Oyuncu kimseyi tek tek işe almaz, kuralları belirler:
    ///  • Üstte hesap sınırı ve bu haftanın kayıt sayıları kutularda; kayıt hunisi aşama çubuklarıyla (parantezde bu hafta vazgeçenler).
    ///  • Kayıt durumu (araç türüne göre açık/kapalı), kontrol sıkılığı, kayıt kampanyaları (yeni kurye bonusu, tavsiye primi,
    ///    sosyal medya reklamı, üniversite ilanı), hesap kuralları (puan ve iptal sınırı: kurala uymayanın hesabı askıya alınır).
    ///  • Süreçteki adaylar: son aşamadakiler önce, araç filtresiyle; kartı açınca tür, not, beceriler, çalışma saatleri.
    ///  • Destek menüsü açıldıysa destek başvuruları da burada (Destek penceresiyle ortak).
    /// </summary>
    public partial class GameUI
    {
        static readonly Color[] AsamaRenk =
        {
            new Color(0.55f, 0.65f, 0.85f), new Color(0.45f, 0.70f, 0.90f), new Color(0.95f, 0.70f, 0.30f),
            new Color(0.60f, 0.80f, 0.45f), new Color(0.40f, 0.85f, 0.55f)
        };

        class UiKayitlar : UiSekme
        {
            Yazici y;
            readonly HashSet<CourierCandidate> acik = new HashSet<CourierCandidate>();
            readonly List<string> aracAdlari = new List<string>();
            readonly List<string> filtreAdlari = new List<string>();
            readonly List<string> saatAdlari = new List<string>();
            readonly List<string> cipAd = new List<string>();
            readonly List<Color> cipRenk = new List<Color>();
            static readonly string[] BonusAdlari = new string[3];
            static readonly string[] PrimAdlari = new string[3];
            static readonly string[] PuanAdlari = new string[4];
            static readonly string[] IptalAdlari = new string[3];

            protected override void Kur() { y = new Yazici(ui, kok); }

            public override void Yenile()
            {
                var ks = KayitSistemi.I;
                var cm = CourierManager.I;
                var up = UpgradeManager.I;
                var clock = GameClock.I;
                if (cm == null || up == null || clock == null) return;
                y.Basla();
                if (ks == null)
                {
                    y.Uyari(Dil.L("Kayıt sistemi bulunamadı."));
                    y.Bitir();
                    return;
                }
                float now = clock.TotalMinutes;

                // u278: giriş paragrafı görünür metin değil: bölüm başlığının "?" rozetinde (oyuncu önce sayıları görür)
                y.Bolum(Dil.L("Kurye hesapları"),
                        Dil.L("Kuryeler uygulamaya kendileri kaydolur; sen kimseyi tek tek seçmezsin, kuralları belirlersin.") + " " +
                        Dil.L("Kayıt olanlar sırayla formu doldurur, belgelerini yükler, kontrol edilir ve ekipmanını alır; ") +
                        Dil.L("sonra hesabı açılır. Her aşamada bir kısmı vazgeçer. Hesabı açılan kurye ilk haftasında yeterince iş bulamazsa bırakabilir. ") +
                        Dil.L("Kuryeler paket ve km başı kazanır, maaş yoktur. Çok kurye = kişi başı az paket = düşük moral: gerekirse kaydı kapat."));

                y.KutularBasla();
                y.Kutu(Dil.L("Kurye hesapları"), $"{cm.Couriers.Count}/{up.CourierCap}", up.CourierCapFull ? Dil.F("{0} kişi bekliyor", ks.HesapBekleyen) : Dil.L("açık yer var"),
                       up.CourierCapFull ? U.Uyari : (Color?)null, up.CourierCapFull ? up.CourierCapHint : null);
                y.Kutu(Dil.L("Süreçte"), ks.Adaylar.Count.ToString(), ks.BeklemeListesi > 0 ? Dil.F("bekleme listesi {0}", ks.BeklemeListesi) : Dil.L("aday"));
                y.Kutu(Dil.L("Bu hafta kayıt"), ks.haftaKayit.ToString(), Dil.F("{0} hesap açıldı", ks.haftaAktif));
                y.Kutu(Dil.L("Kayıt hızı"), Dil.F("~{0:0.#}/gün", 24f * 60f / 210f * ks.KayitCarpani), Dil.L("itibar, bonus, kampanya"), null,
                       Dil.L("Tahmini günlük kayıt: itibar, bonus çarpanı ve kampanyalara göre."));
                y.KutularBitir();
                // u279: hesaplar dolu bilgisi kutuda (sarı, ipucunda ne yapılacağı); kurallarla ilgili uyarılar burada kısa
                // (kurallar bölümü kapalı olsa da görünsün)
                Uyarilar(ks, cm);

                Kapsama();   // haftalık kurye kapsaması (KapsamaTablosu.cs)
                Huni(ks);
                KayitDurumu(ks);
                Kontrol(ks);
                Kampanyalar(ks);
                Kurallar(ks, cm);
                Adaylar(ks, now);

                // Destek personeli de buradan işe alınabilir (Destek menüsü açıldıktan sonra)
                if (TabOpen(Tab.Destek))
                {
                    y.Bosluk(6);
                    ui.UiDestekAdaylari(y);
                }
                y.Bitir();
            }

            static string[] _KapsamaBaslik_d; static int _KapsamaBaslik_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
            static string[] KapsamaBaslik => Dil.Kur(ref _KapsamaBaslik_d, ref _KapsamaBaslik_s, () => new string[] { "", Dil.L("Pzt"), Dil.L("Sal"), Dil.L("Çar"), Dil.L("Per"), Dil.L("Cum"), Dil.L("Cmt"), Dil.L("Paz") });
            readonly string[] kapsamaHucre = new string[8];
            readonly Color?[] kapsamaRenk = new Color?[8];

            void Kapsama()
            {
                var k = ui.Kapsama();
                if (k == null) return;
                y.Bolum(Dil.L("Haftalık kurye kapsaması"),
                        Dil.L("Sayılar: haftanın o günü o saatlerde çalışan kurye. Kırmızı: sipariş var ama kurye yok. Sarı: kurye az. ") +
                        Dil.L("Gri: o saatlerde sipariş az. Kuryeler çalışma saatlerine göre sayılır (Kayıtlar'daki adaylar dahil değil)."));
                y.KartBasla("kapsama-tablo");
                y.Tablo(KapsamaBaslik, true);
                for (int p = 0; p < 4; p++)
                {
                    kapsamaHucre[0] = WorkPartNames[p];
                    kapsamaRenk[0] = null;
                    for (int d = 0; d < 7; d++)
                    {
                        var du = k.durum[d, p];
                        kapsamaHucre[d + 1] = du == KapsamaDurum.Eksik ? "0 !" : k.kurye[d, p].ToString();
                        kapsamaRenk[d + 1] = du == KapsamaDurum.Eksik ? U.Kotu : du == KapsamaDurum.Az ? U.Uyari
                                           : du == KapsamaDurum.Sakin ? U.Soluk : U.Iyi;
                    }
                    y.Tablo(kapsamaHucre, false, null, kapsamaRenk,
                            Dil.F("{0} {1}: sipariş {2} (hafta içi), {3} (hafta sonu)", WorkPartNames[p], WorkPartRange(p), TalepAdi(k.talep[0, p]), TalepAdi(k.talep[5, p])));
                }
                y.KartBitir();

                bool hepsiTamam = true;
                for (int p = 0; p < 4; p++)
                {
                    string gunler = ui.KapsamaEksikGunler(k, p, false);
                    if (gunler.Length == 0) continue;
                    hepsiTamam = false;
                    int bolum = p;
                    y.Uyari(Dil.F("{0} eksik ({1})", WorkPartNames[p], gunler));   // u279: ne yapılacağı ? rozetinde
                    y.Yardim(KapsamaIpucu(p));
                    y.Dugme(Dil.F("{0} çalışan adayları göster", WorkPartNames[p]), () =>
                    {
                        System.Array.Clear(ui.workParts, 0, 4);
                        ui.workParts[bolum] = true;
                        ui.applicationFilter = -1;
                    }, true, "kucuk-dg");
                }
                if (hepsiTamam) y.Kucuk(Dil.L("Siparişin beklendiği bütün saatlerde yeterli kurye var."));
            }

            void Huni(KayitSistemi ks)
            {
                // u279: bu ve geçen haftanın sayıları görünür cümle değil: başlığın ? rozetinde
                string hafta = Dil.F("Bu hafta: {0} kayıt · {1} hesap açıldı · {2} kontrolde elendi · ", ks.haftaKayit, ks.haftaAktif, ks.haftaElenen) +
                               Dil.F("{0} ilk haftada bıraktı · {1} askı", ks.haftaIlkHafta, ks.haftaAski);
                if (ks.gecenHaftaKayit + ks.gecenHaftaAktif > 0)
                {
                    int gb = 0;
                    foreach (var x in ks.gecenHaftaBirakan) gb += x;
                    hafta += "\n" + Dil.F("Geçen hafta: {0} kayıt · {1} hesap açıldı · {2} vazgeçti · ", ks.gecenHaftaKayit, ks.gecenHaftaAktif, gb) +
                             Dil.F("{0} elendi · {1} ilk haftada bıraktı", ks.gecenHaftaElenen, ks.gecenHaftaIlkHafta);
                }
                y.Bolum(Dil.L("Kayıt süreci"), Dil.L("Her aşamada şu an kaç kişi var; parantez içinde bu hafta o aşamada vazgeçenler.") + "\n\n" + hafta);
                int toplam = ks.Adaylar.Count, sira = 0;
                for (int i = 0; i < 5; i++)
                {
                    var s = (KayitAsamasi)i;
                    if (s == KayitAsamasi.Egitim) continue;   // eğitim aşaması yok
                    sira++;
                    int n = ks.AsamadakiSayi(s);
                    int b = ks.haftaBirakan[i];
                    string ek = s == KayitAsamasi.Ekipman && ks.HesapBekleyen > 0 ? Dil.F(" · {0} hesap bekliyor", ks.HesapBekleyen) : "";
                    y.Cubuk($"{sira}. {KayitSistemi.AsamaAdi(s)}", toplam > 0 ? n / (float)Mathf.Max(4, toplam) : 0f, AsamaRenk[i],
                            $"{n}" + (b > 0 ? $" (−{b})" : "") + ek, 112f);
                }
            }

            void KayitDurumu(KayitSistemi ks)
            {
                y.Bolum(Dil.L("Kayıt durumu (araç türüne göre)"), Dil.L("Kapalı araç türünde yeni kayıtlar bekleme listesine yazılır. Açınca bekleyenler saatte bir kişi sürece girer."));
                aracAdlari.Clear();
                for (int v = 0; v < 4; v++)
                {
                    string ad = GameData.Vehicle((VehicleKind)v).name;
                    aracAdlari.Add(ks.acik[v] ? Dil.F("{0}: açık", ad) : Dil.F("{0}: kapalı", ad) + (ks.bekleme[v] > 0 ? Dil.F(" ({0} bekliyor)", ks.bekleme[v]) : ""));
                }
                y.CokluSecim(aracAdlari, v => ks.acik[v], v => ks.acik[v] = !ks.acik[v]);
                if (ks.Dolu)
                {
                    y.Uyari(Dil.F("Hesaplar dolu: yeni kayıtlar bekleme listesinde ({0})", ks.BeklemeListesi));   // u279: kısa; ayrıntı rozette
                    y.Yardim(Dil.F("Kurye hesapları dolu ve süreçte {0} kişi var: yeni kayıtlar kendiliğinden bekleme listesine yazılıyor ", ks.Adaylar.Count) +
                             Dil.F("({0} kişi). Gelişim'den kurye hesabı sınırını artırınca sürece girerler.", ks.BeklemeListesi));
                }
            }

            void Kontrol(KayitSistemi ks)
            {
                // u279: seyrek değişir: kapalı bölüm, başlığında seçili sıkılık; her seviyenin anlamı ipucunda
                if (y.KatlanirBasla("kayit-kontrol", Dil.L("Kontrol sıkılığı"), KayitSistemi.KontrolAdlari[ks.kontrol],
                                    Dil.L("Belgeler, ehliyet ve sigorta (motorlu araç), çalışma izni kontrol edilir.")))
                {
                    y.Secim(KayitSistemi.KontrolAdlari, ks.kontrol, v => ks.kontrol = v);
                    y.Yardim(ks.kontrol == 0 ? Dil.L("Hızlı: kontrol birkaç saat sürer, herkes geçer (özensiz kuryeler de).")
                           : ks.kontrol == 1 ? Dil.L("Normal: 0,5–1,5 gün; çok özensiz adaylar elenir.")
                           : Dil.L("Sıkı: 1,5–3 gün; özensiz ya da kaba adaylar elenir, uzun bekleyen bir kısmı vazgeçer."));
                }
                y.KatlanirBitir();
            }

            void Kampanyalar(KayitSistemi ks)
            {
                for (int k = 0; k < 3; k++)
                {
                    BonusAdlari[k] = k == 0 ? Dil.L("Yok") : $"+{Ft(KayitSistemi.BonusTutar[k])}";
                    PrimAdlari[k] = k == 0 ? Dil.L("Yok") : Ft(KayitSistemi.PrimTutar[k]);
                }
                int gun = GameClock.I.Day;
                // u279: kapalı bölüm; başlığında süren reklam / ilan
                string sag = ks.ReklamAktif || ks.IlanAktif ? Dil.L("kampanya sürüyor") : null;
                if (y.KatlanirBasla("kayit-kampanya", Dil.L("Kayıt kampanyaları"), sag))
                {
                    y.AyarBaslik(Dil.L("Yeni kurye bonusu"));
                    y.Yardim(Dil.F("Yeni kurye bonusu (ilk {0} teslimata paket başı)", KayitSistemi.BonusAdet) + ". " +
                             Dil.L("Kayıtları artırır, süreçte ve ilk haftada vazgeçeni azaltır. Bedeli kampanya gideri olarak ödenir."));
                    y.Secim(BonusAdlari, ks.yeniBonus, v => ks.yeniBonus = v);
                    y.AyarBaslik(Dil.L("Tavsiye primi"));
                    y.Yardim(Dil.F("Tavsiye primi (tavsiye edilen {0} teslimata ulaşınca, tavsiye edene)", KayitSistemi.BonusAdet) + ". " +
                             Dil.L("Morali iyi kuryeler arkadaşlarını getirir. Tavsiyeyle gelenler süreçte yarı yarıya daha az vazgeçer."));
                    y.Secim(PrimAdlari, ks.tavsiyePrim, v => ks.tavsiyePrim = v);
                    // u279: reklam ve ilan: ad + tek kısa satır, düğmede yalnız bedel ya da kalan gün
                    y.AyarBaslik(Dil.L("Sosyal medya reklamı"), Dil.L("7 gün, kayıt +%60"));
                    y.SatirBasla();
                    y.Dugme(ks.ReklamAktif ? Dil.F("{0} gün kaldı", ks.reklamBitis - gun + 1) : Dil.F("Başlat −{0}", Ft(ks.ReklamBedeli)),
                            () => ui.ConfirmIfExpensive(ks.ReklamBedeli, Dil.L("Kurye reklamı"),
                                Dil.F("7 gün sosyal medya reklamı {0} karşılığında verilsin mi?", Ft(ks.ReklamBedeli)), ks.ReklamVer),
                            !ks.ReklamAktif, "kucuk-dg");
                    y.SatirBitir();
                    y.AyarBaslik(Dil.L("Üniversite ilanı"), Dil.L("7 gün, öğrenci ×2"));
                    y.SatirBasla();
                    y.Dugme(ks.IlanAktif ? Dil.F("{0} gün kaldı", ks.ilanBitis - gun + 1) : Dil.F("Başlat −{0}", Ft(ks.IlanBedeli)),
                            () => ui.ConfirmIfExpensive(ks.IlanBedeli, Dil.L("Üniversite ilanı"),
                                Dil.F("7 gün üniversite ilanı {0} karşılığında asılsın mı?", Ft(ks.IlanBedeli)), ks.IlanVer),
                            !ks.IlanAktif, "kucuk-dg");
                    y.SatirBitir();
                }
                y.KatlanirBitir();
            }

            void Kurallar(KayitSistemi ks, CourierManager cm)
            {
                for (int k = 0; k < 4; k++) PuanAdlari[k] = k == 0 ? Dil.L("Kural yok") : $"{KayitSistemi.PuanSinir[k]:0.0}";
                for (int k = 0; k < 3; k++) IptalAdlari[k] = k == 0 ? Dil.L("Kural yok") : $"{KayitSistemi.IptalSinir[k] - 1}";
                // u279: kapalı bölüm; her kural tek satır başlık + seçenekler, açıklamaları ipucunda
                if (y.KatlanirBasla("kayit-kural", Dil.L("Hesap kuralları"), null,
                                    Dil.F("Kurala uymayan kuryenin hesabı otomatik olarak {0} gün askıya alınır; 60 gün içinde 3. askıda hesap kapanır.", KayitSistemi.AskiGun)))
                {
                    y.AyarBaslik(Dil.L("Müşteri puanı en az"));
                    y.Yardim(Dil.L("Müşteri puanı en az (son ~30 teslimat):").TrimEnd(':'));
                    y.Secim(PuanAdlari, ks.puanKurali, v => ks.puanKurali = v);
                    y.AyarBaslik(Dil.L("Ayda iptal en fazla"));
                    y.Yardim(Dil.L("Ayda teslim almayı iptal en fazla:").TrimEnd(':'));
                    y.Secim(IptalAdlari, ks.iptalKurali, v => ks.iptalKurali = v);
                    y.AyarBaslik(Dil.L("Kimlik doğrulama (selfie)"));
                    y.Yardim(Dil.L("Kimlik doğrulama (selfie): hesabını başkasına kullandıranları yakalar:") + " " + KacakCalisma.KontrolAciklama(ks.kimlikKontrol));
                    y.Secim(KacakCalisma.KontrolAdlari, ks.kimlikKontrol, v => ks.kimlikKontrol = v);
                }
                y.KatlanirBitir();
            }

            /// <summary>u279: kurallarla ilgili uyarılar (şüpheli, puanı sınıra yakın, askıda): kısa, kutuların hemen altında.</summary>
            void Uyarilar(KayitSistemi ks, CourierManager cm)
            {
                int supheli = 0, risk = 0, askida = 0;
                foreach (var c in cm.Couriers)
                {
                    if (KacakCalisma.Supheli(c)) supheli++;
                    if (ks.Askida(c)) { askida++; continue; }
                    if (ks.MinPuan > 0f && c.puanAdet >= 20 && c.puanOrt < ks.MinPuan + 0.15f) risk++;
                }
                if (supheli > 0) y.Uyari(Dil.F("{0} kurye şüpheli: hesabını başkası kullanıyor olabilir (Kuryeler > kart > \"Selfie iste\").", supheli));
                if (risk > 0) y.Uyari(Dil.F("{0} kuryenin puanı sınıra yakın.", risk));
                if (askida > 0) y.Kucuk(Dil.F("Şu an hesabı askıda: {0} kurye (Kuryeler penceresinde kartında yazar).", askida));
            }

            void Adaylar(KayitSistemi ks, float now)
            {
                y.Bolum(Dil.F("Süreçteki adaylar ({0})", ks.Adaylar.Count));
                if (ks.Adaylar.Count == 0)
                {
                    y.Kucuk(ks.BeklemeListesi > 0 ? Dil.F("Süreçte kimse yok; bekleme listesinde {0} kişi var (kaydı aç).", ks.BeklemeListesi)
                                                  : Dil.L("Şu an süreçte kimse yok. Yeni kayıtlar zamanla gelir."));
                    if (ui.AnyWorkPart)
                        y.Kucuk(Dil.L("Saat filtresi aday geldiğinde burada görünür. Kayıtları hızlandırmak için yukarıdaki kayıt kampanyalarına bak."));
                    return;
                }
                if (ks.Adaylar.Count >= 5)
                {
                    filtreAdlari.Clear();
                    filtreAdlari.Add(Dil.F("Hepsi ({0})", ks.Adaylar.Count));
                    foreach (var v in FilterKinds)
                    {
                        int n = 0;
                        foreach (var a in ks.Adaylar) if (a.aday.vehicle == v) n++;
                        filtreAdlari.Add($"{GameData.Vehicle(v).name} ({n})");
                    }
                    int sec = ui.applicationFilter < 0 ? 0 : System.Array.IndexOf(FilterKinds, (VehicleKind)ui.applicationFilter) + 1;
                    y.Secim(filtreAdlari, sec, v => ui.applicationFilter = v == 0 ? -1 : (int)FilterKinds[v - 1], true);
                }
                else ui.applicationFilter = -1;

                SaatFiltresi(ks);

                acik.RemoveWhere(c => !ks.Adaylar.Exists(a => a.aday == c));
                // Son aşamadakiler önce
                for (int s = 4; s >= 0; s--)
                    foreach (var a in ks.Adaylar)
                        if ((int)a.asama == s && PassesFilter(ui.applicationFilter, a.aday.vehicle) && ui.PassesWorkFilter(a.aday)) Aday(a, now);
            }

            /// <summary>
            /// Saat filtresi (WorkHoursView.cs): Sabah / Öğlen / Akşam / Gece; birden fazla seçilebilir, seçilenlerin hepsinde
            /// çalışan adaylar kalır. Süreçte en az 1 aday varken görünür.
            /// </summary>
            void SaatFiltresi(KayitSistemi ks)
            {
                if (ks.Adaylar.Count < 1 || GameClock.I == null)
                {
                    System.Array.Clear(ui.workParts, 0, 4);
                    return;
                }
                saatAdlari.Clear();
                for (int i = 0; i < 4; i++)
                {
                    int n = 0;
                    foreach (var a in ks.Adaylar) if (ui.WorkInfoFor(a.aday.occupation, a.aday.scheduleSeed, GameClock.I).parts[i]) n++;
                    saatAdlari.Add($"{WorkPartNames[i]} ({n})");
                }
                y.Kucuk(Dil.L("Çalışma saati"));   // u279: saat aralıkları ? rozetinde
                y.Yardim(Dil.L("Çalışma saati (birden fazla seçebilirsin) · Sabah 06–12 · Öğlen 12–17 · Akşam 17–22 · Gece 22–06"));
                y.CokluSecim(saatAdlari, i => ui.workParts[i], i => ui.workParts[i] = !ui.workParts[i]);
                if (!ui.AnyWorkPart) return;

                int kalan = 0;
                foreach (var a in ks.Adaylar)
                    if (PassesFilter(ui.applicationFilter, a.aday.vehicle) && ui.PassesWorkFilter(a.aday)) kalan++;
                var secilen = new List<string>();
                for (int i = 0; i < 4; i++) if (ui.workParts[i]) secilen.Add(WorkPartNames[i]);
                string ne = string.Join(" + ", secilen);
                y.Kucuk(kalan == 0 ? Dil.F("{0}: bu saatlerin hepsinde çalışan aday yok.", ne)
                                   : Dil.F("{0}: bu saatlerin hepsinde çalışan {1} aday gösteriliyor.", ne, kalan));
                y.Dugme(Dil.L("Saat filtresini kaldır"), () => System.Array.Clear(ui.workParts, 0, 4), true, "kucuk-dg");
            }

            void Aday(KayitAdayi a, float now)
            {
                var cand = a.aday;
                bool ac = acik.Contains(cand);
                y.KartBasla();
                y.AcilirBaslik(cand.name, $"{GameData.Vehicle(cand.vehicle).name}{(cand.level > 0 ? $" · ★{cand.level}" : "")}", null, ac,
                               () => { if (!acik.Remove(cand)) acik.Add(cand); });
                cipAd.Clear(); cipRenk.Clear();
                cipAd.Add(KayitSistemi.AsamaAdi(a.asama)); cipRenk.Add(AsamaRenk[(int)a.asama]);
                cipAd.Add(KayitSistemi.TurAdi(a.tur)); cipRenk.Add(NeutralTone);
                cipAd.Add(ShortLabel(Courier.OccupationLabel(cand.occupation))); cipRenk.Add(NeutralTone);
                if (a.hesapBekliyor) { cipAd.Add(Dil.L("Hesap sınırı dolu")); cipRenk.Add(U.Uyari); }
                else
                {
                    float h = Mathf.Max(0f, (a.asamaBitis - now) / 60f);
                    cipAd.Add(h < 1f ? Dil.L("az kaldı") : h < 24f ? Dil.F("~{0:0} saat", h) : Dil.F("~{0:0.#} gün", h / 24f));
                    cipRenk.Add(NeutralTone);
                }
                y.Cipler(cipAd, cipRenk);
                if (ac)
                {
                    y.Kucuk(KayitSistemi.TurAciklama(a.tur) + (a.tavsiyeEdenAd.Length > 0 ? Dil.F(" Tavsiye eden: {0}.", a.tavsiyeEdenAd) : ""));
                    if (!string.IsNullOrEmpty(cand.note)) y.Not($"\"{cand.note}\"");
                    y.Tablo(new[] { Dil.L("Hız"), YildizYazi(SpeedStars(cand.speedSkill)), Dil.L("Dikkat"), YildizYazi(CareStars(cand.care)) });
                    y.Tablo(new[] { Dil.L("Nezaket"), YildizYazi(CareStars(cand.politeness)), Dil.L("Dayanıklılık"), YildizYazi(StaminaStars(cand.stamina)) });
                    if (GameClock.I != null)
                        y.Kucuk(Dil.L("Çalışma saatleri: ") + string.Join("  ·  ", ui.WorkInfoFor(cand.occupation, cand.scheduleSeed, GameClock.I).lines));
                    y.KV(Dil.L("Seçicilik"), cand.pickiness >= 0.75f ? Dil.L("çok seçici") : cand.pickiness >= 0.45f ? Dil.L("normal") : Dil.L("pek seçici değil"));
                    y.KV(Dil.L("Sigorta"), cand.insured ? Dil.L("kendi sigortası var") : Dil.L("sigortasız"));
                }
                y.KartBitir();
            }
        }
    }
}
