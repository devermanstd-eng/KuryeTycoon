using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Otomatik testin "akıllı oyuncu" botu (Tur = Akilli). Gerçek bir oyuncu gibi:
    ///   • Karar kartını okur: seçeneklerdeki tutarı, itibar/moral etkisini ve şirketin durumunu tartıp seçer; nedenini yazar.
    ///   • Her sabah 07:00'de dünün raporuna bakar: iptallerin yoğun olduğu saatlere uygun kurye alır, servis yetiyorsa
    ///     en kârlı dükkanla anlaşır, dükkan kalmayınca bölge açar, ihtiyaca göre geliştirme seçer.
    ///   • Telefon kapanması, yağmur, kaza gibi olaylara göre ekipman teklif eder; memnun dükkanla pazarlık yapar.
    ///   • Kaçan sipariş çoksa teslimat ücretini düşürür, kuryeler teklif reddediyorsa bonusu artırır (haftada bir).
    ///   • Borcu vadesinden önce öder, kasa rahatsa borcun tamamını kapatır; sonra kendi marketini açar.
    /// Kampanya ayarlarından yalnızca yoğun saat primini açıp kapatır (TestModuYeni); diğer boost varsayılanları zaten açık.
    /// </summary>
    public partial class TestModu
    {
        // ------------------------------------------------------------------ gözlem (bildirimlerden ve gün sonlarından)

        int bugunTelefon, bugunAriza, bugunKaza, bugunAdres;
        int dunTelefon, dunAriza, dunKaza, dunAdres;
        readonly float[] iptalProfili = new float[24];   // son günlerin iptalleri saat saat (üstel ortalama)
        int sonProfilGun = -1, sonSabahGun = -1, sonHaftaGun = -1;
        int iptalRedDun, iptalRedBugun;

        void AkilliBildirim(string m)
        {
            if (m.Contains("telefonu kapandı")) bugunTelefon++;
            else if (m.Contains("arızalandı")) bugunAriza++;
            else if (m.Contains("kaza geçirdi")) bugunKaza++;
            else if (m.Contains("evde değil") || m.Contains("doğru adresi")) bugunAdres++;
        }

        /// <summary>Saatte bir (oyun saati). Sabah 07:00 planlama, 23:00 günün iptal profilini kaydetme; diğer saatlerde acil işler.</summary>
        void AkilliKararlar()
        {
            var clk = GameClock.I;
            if (clk.Hour == 23 && sonProfilGun != clk.Day)
            {
                sonProfilGun = clk.Day;
                var byHour = OrderManager.I.cancelledByHour;
                for (int h = 0; h < 24; h++) iptalProfili[h] = iptalProfili[h] * 0.6f + byHour[h] * 0.4f;
                iptalRedBugun = OrderManager.I.cancelledRejectedToday;
            }
            if (clk.Hour == 0 && sonSabahGun != clk.Day)
            {
                // gün değişti: dünün olay sayıları
                dunTelefon = bugunTelefon; dunAriza = bugunAriza; dunKaza = bugunKaza; dunAdres = bugunAdres;
                bugunTelefon = bugunAriza = bugunKaza = bugunAdres = 0;
                iptalRedDun = iptalRedBugun; iptalRedBugun = 0;
            }

            AkilliBorc();
            if (FaturaDahil && Faturalar.Etkin) Faturalar.I.TestBotu(Eylem);   // u83: faturalar (oyuncu gibi öder, gerekirse tefeci)
            AkilliKurumsal();
            // Kurye açığı çok büyükse gün içinde de alır (oyuncu bildirimleri görüp İşe Alım'a bakar)
            if (clk.Hour >= 9 && clk.Hour <= 20) AkilliIseAlim(true);
            if (clk.Hour == 11 || clk.Hour == 18) AkilliHucum();

            if (clk.Hour == 7 && sonSabahGun != clk.Day)
            {
                sonSabahGun = clk.Day;
                AkilliIseAlim(false);
                AkilliDolandiricilik();
                AkilliRakipSatinAlma();
                AkilliSozlesme();
                AkilliBolge();
                AkilliGelistirme();
                AkilliSonsuzBuyume();
                AkilliDestek();
                AkilliOperasyon();
                AkilliEkipman();
                AkilliDukkanBakimi();
                AkilliMarket();
                AkilliEgitim();
                AkilliHizmet();
                AkilliMutfakArGe();
                if (clk.DayOfWeek == 0 && sonHaftaGun != clk.Day) { sonHaftaGun = clk.Day; AkilliFiyat(); }
            }
        }

        // ------------------------------------------------------------------ sonsuz büyüme (u68): filo merkezi, müdür, dükkan seviyesi

        /// <summary>
        /// Kurye hesapları doluyken filo merkezi: sıradaki platform paketi alınamıyorsa (kilitli, son paket) ya da hesap başına
        /// filo merkezinden pahalıysa, en az seviyeli açık bölgede merkez kurar/büyütür.
        /// </summary>
        bool FiloKur(long para, string neden)
        {
            if (!FiloMerkezi.Acik) return false;
            var up = UpgradeManager.I;
            long bedel = FiloMerkezi.Bedel;
            if (bedel > para) return false;
            int pc = up.NextCost(UpgradeKind.Platform);
            int ek = up.PlatformEkHesap;
            if (pc > 0 && ek > 0 && up.LockReason(UpgradeKind.Platform).Length == 0 &&
                pc / (float)ek <= bedel / (float)FiloMerkezi.HesapPerSeviye) return false;   // paket hesap başına daha ucuz: önce paket
            int enB = -1;
            for (int b = 1; b <= CityMap.I.UnlockLevel; b++)
                if (FiloMerkezi.Kilit(b).Length == 0 && (enB < 0 || FiloMerkezi.Seviye(b) < FiloMerkezi.Seviye(enB))) enB = b;
            if (enB < 0 || !FiloMerkezi.Kur(enB)) return false;
            Eylem("Filo", $"{CityMap.DistrictNames[enB]} filo merkezi {FiloMerkezi.Seviye(enB)}. seviye ({Ft(bedel)}), kurye sınırı {up.CourierCap} · neden: {neden}");
            return true;
        }

        /// <summary>
        /// Her sabah: bölge müdürü (bölgede ≥ 3 sözleşmeli dükkan, boş para işe alım bedelinin 4 katı; en yetenekli aday),
        /// müdürü olmayan bölgelerde dükkan seviyeleri (boş paranın 1/4'ü, en ucuz seviyeler, en çok 10). Birikim yaparken dokunmaz.
        /// </summary>
        void AkilliSonsuzBuyume()
        {
            if (Biriktir || RakipBiriktir) return;
            var bm = BolgeMudurleri.I;
            var map = CityMap.I;
            if (bm != null && BolgeMudurleri.Acik)
            {
                for (int b = 1; b <= map.UnlockLevel; b++)
                {
                    if (bm.MuduruOf(b) != null || bm.DukkanSayisi(b, true) < 3) continue;
                    if (bm.Adaylar.Count == 0) bm.AdaylariYenile();
                    BolgeMuduru en = null;
                    foreach (var a in bm.Adaylar) if (en == null || a.yetenek > en.yetenek) en = a;
                    if (en == null) break;
                    long bedel = BolgeMudurleri.IseAlimBedeli(en);
                    if (Bos < bedel * 4) break;
                    string ad = en.ad;
                    int dukkan = bm.DukkanSayisi(b, true);
                    if (bm.Ata(en, b))
                        Eylem("Müdür", $"{CityMap.DistrictNames[b]}: {ad} ({BolgeMudurleri.UzmanlikAdlari[en.uzmanlik]}, yetenek %{en.yetenek * 100f:0}, {Ft(bedel)}) · neden: bölgede {dukkan} sözleşmeli dükkan");
                }
            }

            long butce = Bos / 4;
            if (butce <= 0 || !DukkanSeviyesi.Acik || !DukkanSeviyesi.KuryeYetiyor) return;
            int alinan = 0, donum = 0;
            long harcanan = 0;
            for (int k = 0; k < 10; k++)
            {
                Shop en = null;
                long enBedel = long.MaxValue;
                foreach (var s in map.Shops)
                {
                    if (!DukkanSeviyesi.Uygun(s)) continue;
                    if (bm != null && bm.MuduruOf(CityMap.RegionOf(s.tile)) != null) continue;   // müdür kendisi yatırıyor
                    long bd = DukkanSeviyesi.Bedel(s);
                    if (bd < enBedel) { en = s; enBedel = bd; }
                }
                if (en == null || harcanan + enBedel > butce) break;
                int eski = DukkanSeviyesi.DonumSayisi(en.seviye);
                if (!DukkanSeviyesi.SeviyeAtla(en, true)) break;
                harcanan += enBedel;
                alinan++;
                if (DukkanSeviyesi.DonumSayisi(en.seviye) > eski) donum++;
            }
            if (alinan > 0)
                Eylem("Seviye", $"{alinan} dükkan ortaklık seviyesi ({Ft(harcanan)})" + (donum > 0 ? $", {donum} dönüm noktası" : "") + $" · neden: boş para {Ft(Bos + harcanan)}");
        }

        /// <summary>Öğle (11:00) ve akşam (18:00) yoğunluğundan önce: kurye açığı yoksa hazır müdürlerin hücumunu başlatır.</summary>
        void AkilliHucum()
        {
            var bm = BolgeMudurleri.I;
            if (bm == null || bm.Mudurler.Count == 0) return;
            if (IptalOrani(1) > 0.06f || KayipOrani(1) > 0.12f) return;   // kurye yetmiyor: fazla sipariş kaçar
            foreach (var m in bm.Mudurler)
                if (BolgeMudurleri.HucumHazir(m) && bm.HucumBaslat(m))
                {
                    Eylem("Hücum", $"{CityMap.DistrictNames[m.bolge]} sipariş hücumu ({m.ad}) · neden: yoğun saat öncesi, iptal %{IptalOrani(1) * 100f:0}");
                    break;   // bir seferde bir bölge
                }
        }

        // ------------------------------------------------------------------ sanal mutfak ve Ar-Ge

        /// <summary>
        /// Sanal mutfak: East Side açık, en az 15 kurye ve boş para kurulumun 4 katıysa kurar; markalar popülerse (≥ 0,8) yenisini
        /// açar, menüyü boş paranın 1/5'iyle geliştirir. Ar-Ge: boş para bedelin 4 katıysa en ucuz başlatılabilir projeyi başlatır.
        /// Kurye hesapları doluyken (platform paketine birikim) ikisine de dokunmaz.
        /// </summary>
        void AkilliMutfakArGe()
        {
            if (Biriktir) return;
            long bos = Bos;
            var sm = SanalMutfak.I;
            var cm = CourierManager.I;
            if (sm != null && Guide.I != null && Guide.I.IsOpen(Feature.Market))
            {
                if (!sm.IsOpen)
                {
                    if (sm.KilitNedeni.Length == 0 && cm.Couriers.Count >= 15 && bos >= SanalMutfak.KurulumBedeli * 4 && sm.Kur())
                        Eylem("Mutfak", $"sanal mutfak kuruldu ({Ft(SanalMutfak.KurulumBedeli)}) · neden: {cm.Couriers.Count} kurye, boş para {Ft(bos)}");
                }
                else
                {
                    bool hepsiPopuler = true;
                    foreach (var m in sm.Acik) if (m.populerlik < 0.8f) hepsiPopuler = false;
                    SanalMutfak.MarkaDurum enAz = null;
                    foreach (var m in sm.Acik) if (m.menu < 3 && (enAz == null || m.menu < enAz.menu)) enAz = m;
                    if (sm.SiradakiMarka >= 0 && hepsiPopuler && bos >= SanalMutfak.MarkaBedeli * 4 && sm.MarkaAc())
                        Eylem("Mutfak", $"yeni sanal marka: {sm.Acik[sm.Acik.Count - 1].T.ad} · neden: mevcut markalar popüler, boş para {Ft(bos)}");
                    else if (enAz != null && sm.MenuBedel(enAz) <= bos / 5 && sm.MenuGelistir(enAz))
                        Eylem("Mutfak", $"{enAz.T.ad} menüsü {enAz.menu}. seviyeye · neden: boş para {Ft(bos)}");
                }
            }
            var a = ArGe.I;
            if (a != null && string.IsNullOrEmpty(a.aktif) && Guide.I != null && Guide.I.IsOpen(Feature.Gelisim))
            {
                ArGe.Proje en = null;
                foreach (var p in ArGe.Projeler)
                {
                    if (a.Engel(p).Length > 0) continue;
                    bool hazir = true;
                    foreach (var k in p.onKosul) if (!a.Tamam(k)) hazir = false;
                    if (!hazir || p.bedel * 4 > Bos) continue;
                    if (en == null || p.bedel < en.bedel) en = p;
                }
                if (en != null && a.Baslat(en))
                    Eylem("Ar-Ge", $"{en.ad} başlatıldı ({Ft(en.bedel)}, {en.gun:0} gün) · etki: {en.etki}");
            }
        }

        // ------------------------------------------------------------------ eğitim ve kurumsal siparişler

        /// <summary>
        /// Eğitim: eczaneyle çalışıyorsa çevrimiçi saatleri en uzun 2–3 kuryeye ilaç sertifikası; kurumsal teklif geliyorsa
        /// bir motorlu/arabalı kuryeye catering eğitimi; para bolsa iletişim eğitimi (puanı düşük kuryeye).
        /// </summary>
        void AkilliEgitim()
        {
            var cm = CourierManager.I;
            if (cm == null || cm.Couriers.Count == 0) return;
            bool eczane = false;
            foreach (var s in CityMap.I.Shops) if (s.contracted && s.def.eczane) eczane = true;
            int istenenIlac = eczane ? Mathf.Clamp(cm.Couriers.Count / 6, 2, 4) : 0;
            if (KuryeEgitim.Sayi(KuryeEgitim.Tur.Ilac) < istenenIlac)
                foreach (var c in cm.Couriers)
                    if (!KuryeEgitim.Var(c, KuryeEgitim.Tur.Ilac) && c.occupation == Occupation.TamZamanli &&
                        KuryeEgitim.Bedel((int)KuryeEgitim.Tur.Ilac) * 3L < Bos)
                    {
                        if (KuryeEgitim.Ver(c, KuryeEgitim.Tur.Ilac)) Eylem("Eğitim", $"{c.courierName}: ilaç sertifikası (eczane siparişleri için)");
                        break;
                    }
            bool kurumsalVar = KurumsalSiparisler.I != null && KurumsalSiparisler.I.Teklifler.Count > 0;
            if ((kurumsalVar || cm.Couriers.Count >= 12) && KuryeEgitim.Sayi(KuryeEgitim.Tur.Catering) < 2)
                foreach (var c in cm.Couriers)
                    if (!KuryeEgitim.Var(c, KuryeEgitim.Tur.Catering) && (c.vehicle == VehicleKind.Motosiklet || c.vehicle == VehicleKind.Araba) &&
                        KuryeEgitim.Bedel((int)KuryeEgitim.Tur.Catering) * 3L < Bos)
                    {
                        if (KuryeEgitim.Ver(c, KuryeEgitim.Tur.Catering)) Eylem("Eğitim", $"{c.courierName}: catering (kurumsal siparişler için)");
                        break;
                    }
            if (Bos > 2000000 && !Biriktir)
                foreach (var c in cm.Couriers)
                    if (c.politeness < 0.75f && !KuryeEgitim.Var(c, KuryeEgitim.Tur.Iletisim))
                    {
                        if (KuryeEgitim.Ver(c, KuryeEgitim.Tur.Iletisim)) Eylem("Eğitim", $"{c.courierName}: müşteri iletişimi (nezaket {c.politeness:0.00})");
                        break;
                    }
        }

        /// <summary>
        /// Kurumsal teklifler: teslim saatinde çalışacak catering eğitimli kurye varsa kabul, yoksa geç.
        /// Eskiden yalnızca teklifin geldiği an (08:00–10:00) çevrimiçi olanlara bakılıyordu: 16.11 testinde eğitimli iki kurye
        /// (biri 09:00'da başlayan ebeveyn) varken 33 teklifin hepsi reddedildi.
        /// </summary>
        void AkilliKurumsal()
        {
            var ks = KurumsalSiparisler.I;
            var clk = GameClock.I;
            if (ks == null || clk == null) return;
            foreach (var t in ks.Teklifler)
            {
                if (t.kabul || t.bitti) continue;
                int saat = Mathf.FloorToInt(t.teslimAt % 1440f / 60f);
                int egitimli = 0, calisacak = 0;
                foreach (var c in CourierManager.I.Couriers)
                {
                    if (!KuryeEgitim.Var(c, KuryeEgitim.Tur.Catering)) continue;
                    egitimli++;
                    if (c.dayOff || c.State == CourierState.Izinli) continue;
                    // Teslimden bir saat önce ya da teslim saatinde çalışmak istiyorsa (çevrimiçi olma kararı da buna bakar)
                    float p = Mathf.Max(Courier.PreferenceAt(c.occupation, c.scheduleSeed, clk, clk.DayOfWeek, Mathf.Max(0, saat - 1)),
                                        Courier.PreferenceAt(c.occupation, c.scheduleSeed, clk, clk.DayOfWeek, saat));
                    if (c.IsOnline || p >= 0.5f) calisacak++;
                }
                string ne = $"{t.ofisAdi}, {t.kisi} kişi, teslim {KurumsalSiparisler.SaatYazi(t.teslimAt)}";
                if (calisacak > 0) { ks.KabulEt(t); Eylem("Kurumsal", $"{ne}: kabul ({calisacak} eğitimli kurye o saatte çalışıyor)"); }
                else
                {
                    ks.Reddet(t);
                    Eylem("Kurumsal", egitimli == 0 ? $"{ne}: reddedildi (catering eğitimli kurye yok)"
                                                    : $"{ne}: reddedildi ({egitimli} eğitimli kurye var ama o saatte çalışmıyor)");
                }
            }
        }

        // ------------------------------------------------------------------ yardımcılar

        /// <summary>Serbest kasadan sabit giderlere ve yaklaşan taksite ayrılan pay düşülünce harcanabilecek para.</summary>
        long Bos => EconomyManager.I.FreeCash - Rezerv();
        /// <summary>Darboğazı çözen alım (platform paketi, onun istediği bölge/ofis) için: ince yedek (InceRezerv) düşülünce kalan.</summary>
        long BosDar => EconomyManager.I.FreeCash - InceRezerv();

        /// <summary>Son n günün ortalaması (DayRecord alanından).</summary>
        float Ort(int n, System.Func<DayRecord, float> f)
        {
            var d = StatsHistory.I != null ? StatsHistory.I.Days : null;
            if (d == null || d.Count == 0) return 0f;
            int k = Mathf.Min(n, d.Count);
            float t = 0f;
            for (int i = d.Count - k; i < d.Count; i++) t += f(d[i]);
            return t / k;
        }

        float IptalOrani(int n) => Ort(n, d => d.deliveries + d.cancelled > 0 ? d.cancelled / (float)(d.deliveries + d.cancelled) : 0f);
        /// <summary>Kayıp oranı: iptaller + hiç gelmeyen (kaçan) siparişler.</summary>
        float KayipOrani(int n) => Ort(n, d =>
        {
            int t = d.deliveries + d.cancelled + d.lost;
            return t > 0 ? (d.cancelled + d.lost) / (float)t : 0f;
        });

        /// <summary>Yoğunluk kaybı: bütün kuryeler meşgulken gelen müşterinin vazgeçtiği siparişlerin oranı (kurye eksikliğinin doğrudan işareti).</summary>
        float YogunKayipOrani(int n) => Ort(n, d =>
        {
            int t = d.deliveries + d.cancelled + d.lost;
            return t > 0 ? d.yogunKacan / (float)t : 0f;
        });

        /// <summary>
        /// Kurye darboğazı: kurye hesapları dolu, kayıtta hesap bekleyen var ve siparişler kaçıyor (ya da atama uzun sürüyor).
        /// 14.11 testinde kurye sayısı 35 gün 22'de kaldı (139 kişi bekliyordu, günde 50–190 sipariş kaçtı): bot bir sonraki
        /// platform paketini "boş paranın yarısı" kuralı yüzünden alamadı, parayı başka geliştirmelere ve erken borç ödemesine harcadı.
        /// </summary>
        bool KuryeDarbogazi
        {
            get
            {
                var up = UpgradeManager.I;
                var ks = KayitSistemi.I;
                if (!up.CourierCapFull || ks == null || ks.HesapBekleyen == 0) return false;
                // Yoğunluk kaybı sürüyorsa kurye eksik: yağmurda, etkinlikte kurye başı teslimat 8'in altına düşse de.
                // (15.11 testi: 32 kuryede kötü günlerde kurye başı 6 teslimat görülünce darboğaz "bitti" sanıldı; bot o gün
                // "iş lazım" diye yeni dükkan, reklam ve başka geliştirmeler aldı, platform paketi 30 gün gecikti.)
                if (YogunKayipOrani(3) > 0.04f && Ort(3, d => d.deliveries / (float)Mathf.Max(1, d.couriers)) >= 6f) return true;
                var son = SonGun();
                // Kuryeler gerçekten yoğun olmalı: kurye başı az teslimat varsa kayıplar kurye eksikliğinden değil
                // (dükkan sırası, düşük moral, az dükkan); yeni platform paketi değil yeni dükkan lazım.
                // (14.11 Mac testi: 22 kurye, 2 dükkan, kurye başı ~2.5 teslimat; bot 30 gün platform için biriktirdi,
                // hiç dükkan almadı, iki dükkan da memnuniyetsizlikten gitti.)
                if (son == null || son.deliveries / (float)Mathf.Max(1, son.couriers) < 8f) return false;
                return KayipOrani(3) > 0.05f || son.avgAssignWait > 8f;
            }
        }

        /// <summary>Darboğaz bu kadar gün görülmese de (aynı hesap sınırında) sürüyor sayılır (u220).</summary>
        const int DarbogazHafizaGun = 3;
        int darbogazGun = -100, darbogazTavan = -1;

        /// <summary>
        /// Kurye darboğazı bugün var ya da son <see cref="DarbogazHafizaGun"/> günde, aynı hesap sınırında görüldü (u220).
        /// KuryeDarbogazi günlük kayba bakar ve yağmur, hafta sonu, hücum gibi günlere göre bir gün var bir gün yok olur; birikim
        /// de onunla açılıp kapanıyordu. 10.12 testinde (u207) 21.–34. günlerde birikim beş kez yeniden başladı; aradaki günlerde
        /// bölge müdürü, abonelik, dükkan seviyesi ve gelişim ağacına ~5 400 € gitti (hedef 5 500 €'luk 45 paketiydi), paket
        /// ~8–10 gün gecikti (32 hesapta 16 gün dolu). Oyuncu bir gün sakin geçti diye biriktirdiği parayı harcamaz.
        /// </summary>
        bool DarbogazSuruyor
        {
            get
            {
                var up = UpgradeManager.I;
                int gun = GameClock.I != null ? GameClock.I.Day : 0;
                if (KuryeDarbogazi)
                {
                    darbogazGun = gun;
                    darbogazTavan = up.CourierCap;
                    return true;
                }
                return up.CourierCapFull && up.CourierCap == darbogazTavan && gun - darbogazGun <= DarbogazHafizaGun;
            }
        }

        /// <summary>
        /// Darboğaz var ve çözümü (sıradaki platform paketi, ya da onun istediği bölge/ofis) para bekliyor: bölge, sözleşme,
        /// market, iletişim eğitimi, diğer geliştirmeler ve erken borç ödemesi durur. Taksitler ve zorunlu giderler sürer.
        /// </summary>
        bool Biriktir
        {
            get
            {
                if (!DarbogazSuruyor) return false;
                var up = UpgradeManager.I;
                if (up.NextCost(UpgradeKind.Platform) <= 0) return false;   // son paket
                string kilit = up.LockReason(UpgradeKind.Platform);
                return kilit.Length == 0 || kilit.Contains("bölge") || kilit.Contains("ofis");
            }
        }
        bool biriktiriyordu;

        /// <summary>
        /// u132: açık rakip satış teklifi (RivalCompany.SatilikAcik, 21 gün). Bedel 4 günlük gelirden azsa oyuncu gibi para biriktirir
        /// (dükkan seviyesi ve geliştirme alımları bekler), yetince satın alır. 365 günlük testte 4 teklif geldi, hepsi "param yetmiyor"
        /// diye kaçtı; "Rakip satın al" hedefi hiç tutmadı.
        /// </summary>
        bool RakipBiriktir
        {
            get
            {
                var rv = RivalCompany.I;
                if (rv == null || !rv.SatilikAcik) return false;
                return rv.SatinAlmaBedeli(rv.satilikRakip) <= OrtalamaGelir(7) * 4;
            }
        }
        bool rakipBiriktiriyordu;

        void AkilliRakipSatinAlma()
        {
            var rv = RivalCompany.I;
            if (rv == null || !rv.SatilikAcik) { rakipBiriktiriyordu = false; return; }
            var r = rv.RakipAt(rv.satilikRakip);
            long bedel = rv.SatinAlmaBedeli(rv.satilikRakip);
            if (BosDar >= bedel)
            {
                rv.SatinAl(rv.satilikRakip);
                Eylem("Rakip", $"{r.ad} satın alındı ({Ft(bedel)}) · neden: satış teklifi açıktı, serbest kasa yetti");
                rakipBiriktiriyordu = false;
                return;
            }
            bool b = RakipBiriktir;
            if (b && !rakipBiriktiriyordu)
                Eylem("Birikim", $"{r.ad} satılık ({Ft(bedel)}, {rv.SatilikKalanGun} gün): para biriktiriliyor; dükkan seviyesi ve geliştirmeler bekliyor");
            rakipBiriktiriyordu = b;
        }

        /// <summary>
        /// Sıradaki platform paketi yakında gerekecek mi: son paket değil ve (hesaplar dolu ya da dolmasına 3 kurye kaldı,
        /// ya da kayıtta hesap bekleyen var, ya da darboğaz). Bir kuryenin ayrılması bunu değiştirmez.
        /// </summary>
        bool PlatformParasiLazim
        {
            get
            {
                var up = UpgradeManager.I;
                if (up == null || up.NextCost(UpgradeKind.Platform) <= 0) return false;
                var ks = KayitSistemi.I;
                bool dolmakUzere = CourierManager.I.Couriers.Count >= up.CourierCap - 3;
                bool bekleyen = ks != null && ks.HesapBekleyen > 0;
                return dolmakUzere || bekleyen || KuryeDarbogazi;
            }
        }
        long HaftalikKuryeOdemesi => (long)(Ort(7, d => d.courierPay) * 7f);
        long GunlukTeslimatKari => (long)Ort(7, d => d.deliveryProfit);
        float OrtMoral
        {
            get
            {
                var cs = CourierManager.I.Couriers;
                if (cs.Count == 0) return 1f;
                float t = 0f; foreach (var c in cs) t += c.morale;
                return t / cs.Count;
            }
        }

        static readonly CultureInfo Tr = CultureInfo.InvariantCulture;
        static readonly Regex TutarKalibi = new Regex(@"([−\-+])\s?(\d[\d   ]*(?:[.,]\d+)?)\s?(€|Ft)");
        static readonly Regex YuzdeKalibi = new Regex(@"%\s?(\d+)");

        /// <summary>Seçenek metnindeki tutarlar (forint), işaretiyle: "−75 €" → −30000. Gösterilen para birimi ne olursa olsun.</summary>
        static List<long> Tutarlar(string s)
        {
            var l = new List<long>();
            if (string.IsNullOrEmpty(s)) return l;
            foreach (Match m in TutarKalibi.Matches(s))
            {
                string sayi = m.Groups[2].Value.Replace(" ", "").Replace(" ", "").Replace(" ", "");
                double v;
                if (m.Groups[3].Value == "€")
                {
                    if (!double.TryParse(sayi.Replace(',', '.'), NumberStyles.Float, Tr, out v)) continue;
                    v *= GameData.FtPerEuro;
                }
                else if (!double.TryParse(sayi.Replace(".", "").Replace(",", ""), NumberStyles.Float, Tr, out v)) continue;
                l.Add((long)(m.Groups[1].Value == "+" ? v : -v));
            }
            return l;
        }

        /// <summary>Metindeki ilk gideri (pozitif) verir; yoksa 0.</summary>
        static long Gider(string s)
        {
            foreach (var t in Tutarlar(s)) if (t < 0) return -t;
            return 0;
        }

        /// <summary>Metindeki son yüzde ("kabul ihtimali %40" gibi; öndeki komisyon oranı atlanır).</summary>
        static float Yuzde(string s)
        {
            var ms = YuzdeKalibi.Matches(s ?? "");
            return ms.Count > 0 ? float.Parse(ms[ms.Count - 1].Groups[1].Value, Tr) / 100f : -1f;
        }

        static readonly Regex IsaretsizTutar = new Regex(@"(\d[\d\u00A0\u202F ]*(?:[.,]\d+)?)\s?(€|Ft)");

        /// <summary>Metindeki ilk tutar, işaret aranmadan ("Şimdi öde (1 250 €)" → 500000).</summary>
        static long IlkTutar(string s)
        {
            var m = IsaretsizTutar.Match(s ?? "");
            if (!m.Success) return 0;
            var l = Tutarlar("−" + m.Value);
            return l.Count > 0 ? -l[0] : 0;
        }

        static int Bul(GameEvent ev, List<int> izinli, params string[] parcalar)
        {
            foreach (int i in izinli)
            {
                string l = (ev.choices[i].label ?? "").ToLowerInvariant();
                foreach (var p in parcalar) if (l.Contains(p.ToLowerInvariant())) return i;
            }
            return -1;
        }

        static Shop DukkanBul(string metin)
        {
            Shop en = null;
            foreach (var s in CityMap.I.Shops)
                if (!string.IsNullOrEmpty(s.Name) && metin.Contains(s.Name) && (en == null || s.Name.Length > en.Name.Length)) en = s;
            return en;
        }

        static Courier KuryeBul(string metin)
        {
            foreach (var c in CourierManager.I.Couriers) if (metin.Contains(c.courierName)) return c;
            foreach (var c in CourierManager.I.Couriers) if (metin.Contains(c.ShortName)) return c;
            return null;
        }

        /// <summary>Dükkanın son ayda (yoksa bu ay) teslimatlarımızdaki payı.</summary>
        static float DukkanPayi(Shop s)
        {
            long top = 0, bu = 0;
            foreach (var x in CityMap.I.Shops)
            {
                if (!x.contracted) continue;
                int n = Mathf.Max(x.lastMonthOrders, x.monthOrders);
                top += n;
                if (x == s) bu = n;
            }
            return top > 0 ? bu / (float)top : 0f;
        }

        // ------------------------------------------------------------------ karar kartları

        /// <summary>Kartı okuyup seçer. Bilmediği kartta seçenekleri tutar ve itibar/moral etkisine göre puanlar.</summary>
        int AkilliKart(GameEvent ev, List<int> izinli, out string neden)
        {
            string t = ev.title ?? "";
            string metin = t + "\n" + (ev.body ?? "");
            var eco = EconomyManager.I;
            long bos = Bos;
            int i;

            // Raporlar ve bilgi kartları
            if (t.StartsWith("Gün sonu raporu") || t.StartsWith("Haftalık rapor")) { neden = "rapor"; return izinli[0]; }

            if (t == "Yarın taksit günü")
            {
                var loan = FamilyLoan.I;
                long kalan = loan != null && loan.NextDue != null ? loan.NextDue.Remaining : 0;
                if (eco.money >= kalan + 40000) { neden = $"kasada {Ft(eco.money)} var, taksit ({Ft(kalan)}) şimdi ödenir"; return Bul(ev, izinli, "şimdi öde"); }
                neden = "kasa yetmiyor, yarına kadar kazanılacak"; return Bul(ev, izinli, "yarına");
            }

            if (t == "Kasa krizi!")
            {
                i = Bul(ev, izinli, "kredi");
                if (i >= 0) { neden = "kasa eksi: acil kredi alınır"; return i; }
            }

            if (t.Contains("Vergi Zamanı"))
            {
                long vergi = IlkTutar(ev.choices[0].label);
                if (eco.money >= vergi) { neden = "vergi kasadan ödenir (ertelemek ceza ve faiz)"; return Bul(ev, izinli, "şimdi öde"); }
                neden = "kasa yetmiyor, ertelenir"; return Bul(ev, izinli, "ertele");
            }

            if (t == "Yerel işletme vergisi" || t == "Belediye harcı")
            {
                long tutar = Gider(ev.choices[0].label);
                if (bos > tutar) { neden = "harcanabilir para yetiyor, ceza ödememek için hemen ödenir"; return Bul(ev, izinli, "öde"); }
                neden = "para dar, %10 cezayla ertelenir"; return Bul(ev, izinli, "ertele");
            }

            if (t.StartsWith("KDV"))
            {
                long tutar = Gider(ev.choices[0].label);
                // İtiraz: %50 sıfır, %50 1,5 kat → beklenen 0,75 kat
                if (bos > tutar * 3 / 2 || bos < tutar) { neden = "itirazın beklenen maliyeti %75, daha ucuz"; return Bul(ev, izinli, "tiraz"); }
                neden = "1,5 katını kaldıramaz, ödenir"; return Bul(ev, izinli, "öde");
            }

            if (t == "Vergi müfettişi kapıda")
            {
                long uzlas = Gider(ev.choices[0].label);
                var itiraz = Tutarlar(ev.choices.Count > 1 ? ev.choices[1].label : "");
                long avukat = itiraz.Count > 0 ? -itiraz[0] : 0, buyuk = itiraz.Count > 1 ? -itiraz[1] : uzlas * 3 / 2;
                long beklenen = avukat + buyuk / 2 + GunlukTeslimatKari / 4;   // itibar düşüşü de bir maliyet
                if (beklenen < uzlas) { neden = $"itirazın beklenen maliyeti {Ft(beklenen)} < uzlaşma {Ft(uzlas)}"; return Bul(ev, izinli, "tiraz"); }
                neden = $"uzlaşma {Ft(uzlas)} itirazın beklenen maliyetinden ({Ft(beklenen)}) ucuz"; return Bul(ev, izinli, "uzlaş");
            }

            if (t.Contains("dükkanına göz dikti"))
            {
                var s = DukkanBul(t);
                float pay = s != null ? DukkanPayi(s) : 0f;
                int hic = Bul(ev, izinli, "bir şey yapma"), karsi = Bul(ev, izinli, "karşı teklif"), mun = Bul(ev, izinli, "münhasırlık");
                float kal = hic >= 0 ? Yuzde(ev.choices[hic].label) : 0f, munSans = mun >= 0 ? Yuzde(ev.choices[mun].label) : 0f;
                if (kal >= 0.75f) { neden = $"dükkanın kalma ihtimali %{kal * 100f:0}, komisyon feda edilmez"; return hic; }
                if (mun >= 0 && munSans >= 0.6f && pay >= 0.1f) { neden = $"önemli dükkan (siparişlerin %{pay * 100f:0}'i), münhasırlık şansı %{munSans * 100f:0}"; return mun; }
                if (karsi >= 0 && pay >= 0.12f) { neden = $"önemli dükkan (siparişlerin %{pay * 100f:0}'i): karşı teklif garanti tutar"; return karsi; }
                neden = $"dükkan küçük (siparişlerin %{pay * 100f:0}'i), risk alınır"; return hic >= 0 ? hic : izinli[0];
            }

            if (t.Contains("kuryelerini ayartıyor"))
            {
                bool kuryeAz = IptalOrani(3) > 0.05f || CourierManager.I.Couriers.Count <= 6;
                int prim = Bul(ev, izinli, "prim ver"), birak = Bul(ev, izinli, "bırak"), zam = Bul(ev, izinli, "artır");
                long primBedel = prim >= 0 ? Gider(ev.choices[prim].label) : long.MaxValue;
                long zamBedel = HaftalikKuryeOdemesi * 4 / 10;   // 4 hafta %10
                if (!kuryeAz) { neden = "kurye yeterli, gidenlerin yerine yeni başvuru var"; return birak; }
                if (primBedel <= zamBedel && primBedel < bos) { neden = $"kurye açığı var; prim ({Ft(primBedel)}) 4 haftalık zamdan ({Ft(zamBedel)}) ucuz"; return prim; }
                if (zam >= 0 && zamBedel < bos) { neden = $"kurye açığı var; 4 haftalık zam ~{Ft(zamBedel)}"; return zam; }
                neden = "para yok, risk alınır"; return birak;
            }

            if (t.StartsWith("Fiyat savaşı"))
            {
                int karsi = Bul(ev, izinli, "karşı kampanya");
                long bedel = karsi >= 0 ? Gider(ev.choices[karsi].label) : 0;
                long kayip = GunlukTeslimatKari * 7 * 15 / 100 / Mathf.Max(1, CityMap.I.UnlockLevel);   // bölgedeki kâr × (%25 − %10)
                if (karsi >= 0 && bedel < kayip && bedel < bos) { neden = $"kampanya {Ft(bedel)} < tahmini kayıp {Ft(kayip)}"; return karsi; }
                neden = $"kampanya ({Ft(bedel)}) tahmini kayıptan ({Ft(kayip)}) pahalı"; return Bul(ev, izinli, "görmezden");
            }

            if (t.Contains("reklam atağında"))
            {
                int rek = Bul(ev, izinli, "reklam ver");
                long bedel = rek >= 0 ? Gider(ev.choices[rek].label) : 0;
                float pay = RivalCompany.I != null ? RivalCompany.I.MarketShare : 0.5f;
                if (rek >= 0 && pay < 0.55f && bedel < bos / 3) { neden = $"pazar payı %{pay * 100f:0}, reklam karşılanabilir"; return rek; }
                neden = $"pazar payı %{pay * 100f:0} ya da para dar"; return Bul(ev, izinli, "görmezden");
            }

            if (t.EndsWith("indirim istiyor"))
            {
                var s = DukkanBul(t);
                float pay = s != null ? DukkanPayi(s) : 0f;
                if (s != null && (s.satisfaction < 50f || pay >= 0.2f)) { neden = $"memnuniyet {s.satisfaction:0}, pay %{pay * 100f:0}: dükkanı kaybetmemek için"; return Bul(ev, izinli, "kabul"); }
                neden = s != null ? $"memnuniyet {s.satisfaction:0} yeterli, komisyon korunur" : "dükkan bulunamadı"; return Bul(ev, izinli, "reddet");
            }

            if (t == "Sözleşme yenileme: rakip teklifi")
            {
                var s = DukkanBul(ev.body ?? "");
                float pay = s != null ? DukkanPayi(s) : 0f;
                int mun = Bul(ev, izinli, "münhasırlık"), esit = Bul(ev, izinli, "eşitle"), israr = Bul(ev, izinli, "ısrar");
                if (s != null && s.satisfaction >= 85f && israr >= 0) { neden = $"memnuniyet {s.satisfaction:0}, büyük ihtimalle kalır"; return israr; }
                if (mun >= 0) { neden = "münhasırlık: komisyon −3 puan ama siparişler +%15 ve rakip çıkar (toplamda daha kârlı)"; return mun; }
                neden = $"rakibe kaptırmamak için eşitlenir (pay %{pay * 100f:0})"; return esit >= 0 ? esit : izinli[0];
            }

            if (t == "Komisyon teklifi")
            {
                var s = DukkanBul(ev.body ?? "");
                long bedel = Gider(ev.choices[0].label);
                float gunluk = s != null ? Mathf.Max(s.lastMonthOrders / 30f, s.monthOrders / (float)Mathf.Max(1, GameClock.I.DayOfMonth)) : 0f;
                float sepet = s != null ? (s.def.basketMin + s.def.basketMax) / 2f : 4000f;
                long kazanc = (long)(gunluk * sepet * 0.02f * 90f);
                if (kazanc > bedel * 3 / 2 && bedel < bos) { neden = $"3 ayda ~{Ft(kazanc)} ek komisyon > {Ft(bedel)}"; return Bul(ev, izinli, "kabul"); }
                neden = $"3 ayda ~{Ft(kazanc)} ek komisyon, bedele ({Ft(bedel)}) değmez"; return Bul(ev, izinli, "reddet");
            }

            if (t == "Eksik teslimat (kurye)" || t == "Hasarlı sipariş")
            {
                var c = KuryeBul(ev.body ?? "");
                if (c != null && c.morale < 0.5f) { neden = $"{c.ShortName}'ın morali düşük ({c.morale:0.00}), şirket üstlenir"; return Bul(ev, izinli, "şirket karşılasın"); }
                neden = "kural: kurye kaynaklı iade kuryeden düşülür"; return Bul(ev, izinli, "kuryeden düş");
            }

            if (t == "Tekrarlayan hijyen şikayeti")
            {
                i = Bul(ev, izinli, "yeni termal çanta");
                if (i >= 0) { neden = "çanta yıpranmış, temizlik yetmez"; return i; }
                neden = "ilk ciddi uyarı"; return Bul(ev, izinli, "ciddi uyarı");
            }

            if (t == "Kuryeler paket başı ücret artışı istiyor")
            {
                float moral = OrtMoral;
                if (moral < 0.65f || IptalOrani(3) > 0.06f) { neden = moral < 0.65f ? $"ort. moral {moral:0.00}, kurye kaybı göze alınamaz" : $"iptal %{IptalOrani(3) * 100f:0}, kurye açığı var: moral düşürülmez"; return Bul(ev, izinli, "kabul"); }
                neden = $"ort. moral {moral:0.00}, −12 kaldırılabilir"; return Bul(ev, izinli, "reddet");
            }

            if (t == "Dükkan komisyon indirimi istiyor")
            {
                var s = DukkanBul(ev.body ?? "");
                float pay = s != null ? DukkanPayi(s) : 0f;
                if (s != null && s.satisfaction - 30f < 40f && pay >= 0.1f) { neden = $"memnuniyet {s.satisfaction:0}: reddedersen dükkan gider (siparişlerin %{pay * 100f:0}'i)"; return Bul(ev, izinli, "kabul"); }
                neden = s != null ? $"memnuniyet {s.satisfaction:0}, pay %{pay * 100f:0}: kalıcı indirim verilmez" : "dükkan bulunamadı"; return Bul(ev, izinli, "reddet");
            }

            if (t == "Belediyeden toplu park cezası")
            {
                long ceza = Gider(ev.choices[0].label);
                if (ceza < bos / 4) { neden = "ceza küçük, kuryelerin morali korunur"; return Bul(ev, izinli, "şirket ödesin"); }
                neden = "ceza büyük, kuryelerle paylaşılır"; return Bul(ev, izinli, "kes");
            }

            if (t == "Ekipman noktasında hırsızlık")
            {
                long kamera = Gider(ev.choices[0].label);
                if (kamera < bos / 3) { neden = "kamera karşılanabilir, moral düşmesin"; return Bul(ev, izinli, "kamera"); }
                neden = "para dar, kontrol yapılır"; return Bul(ev, izinli, "kontrol");
            }

            if (t == "Pahalı sipariş kayboldu")
            {
                long iade = Gider(ev.choices[0].label);
                var c = KuryeBul(ev.body ?? "");
                if (iade < bos / 10 || (c != null && c.morale < 0.55f)) { neden = "iade küçük ya da kuryenin morali düşük, şirket öder"; return Bul(ev, izinli, "şirket ödesin"); }
                neden = "iade büyük, yarısı kuryeden"; return Bul(ev, izinli, "yarı yarıya");
            }

            if (t == "Kuryeler grev hazırlığında")
            {
                long hafta = HaftalikKuryeOdemesi, gun = GunlukTeslimatKari;
                long kabul = hafta * 6 * 15 / 100, uzlas = hafta * 6 * 7 / 100 + gun / 3, red = gun * 2 + gun;   // red: 2 gün iş yok + itibar
                if (kabul <= uzlas && kabul <= red) { neden = $"kabul {Ft(kabul)} en ucuzu (uzlaş {Ft(uzlas)}, grev {Ft(red)})"; return Bul(ev, izinli, "kabul"); }
                if (uzlas <= red) { neden = $"uzlaş {Ft(uzlas)} en ucuzu (kabul {Ft(kabul)}, grev {Ft(red)})"; return Bul(ev, izinli, "uzlaş"); }
                neden = $"grev {Ft(red)} en ucuzu (kabul {Ft(kabul)}, uzlaş {Ft(uzlas)})"; return Bul(ev, izinli, "reddet");
            }

            if (t == "Uygulama çöktü!")
            {
                int sunucu = Bul(ev, izinli, "yedekli sunucu"), kupon = Bul(ev, izinli, "kupon");
                if (sunucu >= 0 && Gider(ev.choices[sunucu].label) < bos / 3) { neden = "yedekli sunucu karşılanabilir, bir daha çökmesin"; return sunucu; }
                if (kupon >= 0 && Gider(ev.choices[kupon].label) < bos / 5) { neden = "kupon ucuz, itibar korunur"; return kupon; }
                neden = "para dar, sadece duyuru"; return Bul(ev, izinli, "duyuru");
            }

            if (t == "Akaryakıt zammı")
            {
                int kart = Bul(ev, izinli, "yakıt kartı");
                long bedel = kart >= 0 ? Gider(ev.choices[kart].label) : long.MaxValue;
                long destek = HaftalikKuryeOdemesi * 3 * 12 / 100 / 2;   // motor/araba payı yaklaşık yarısı
                if (bedel <= destek && bedel < bos) { neden = $"yakıt kartı {Ft(bedel)} ≤ 3 haftalık destek ~{Ft(destek)}"; return kart; }
                neden = $"yakıt desteği ~{Ft(destek)} daha ucuz ya da kasa dar"; return Bul(ev, izinli, "yakıt desteği");
            }

            if (t == "Sıcak dalgası")
            {
                int paket = Bul(ev, izinli, "su ve soğutma");
                if (paket >= 0 && Gider(ev.choices[paket].label) < bos / 4) { neden = "soğutma paketi karşılanabilir, kuryeler daha az yorulur"; return paket; }
                neden = "para dar, sıcak primiyle daha çok kurye çıkar"; return Bul(ev, izinli, "sıcak primi");
            }

            if (t == "Platform Çalışanları Yasası")
            {
                // Üç modelin aylık beklenen maliyeti: hepsi çalışan · karma (tam zamanlılar çalışan) · serbest (uyum + beklenen ceza)
                int n = CourierManager.I.Couriers.Count;
                long hepsi = CrisisManager.EmployeeDailyCost(n) * 30;
                long karma = CrisisManager.KarmaGunlukMaliyet(true) * 30 + CrisisManager.KarmaAylikUyum(true);
                long serbestM = CrisisManager.SerbestAylikUyum(n) + (long)(CrisisManager.SerbestDenetimIhtimali() * CrisisManager.DenetimCezasi());
                int iHepsi = Bul(ev, izinli, "bütün kuryeleri çalışan"), iKarma = Bul(ev, izinli, "karma model"), iSerbest = Bul(ev, izinli, "serbest çalışan");
                string ozet = $"aylık: hepsi çalışan ~{Ft(hepsi)}, karma ~{Ft(karma)}, serbest ~{Ft(serbestM)} (beklenen ceza dahil)";
                // Çalışan kuryenin moral ve sadakat avantajı var: karma, serbestten %15'e kadar pahalıysa yine karma
                if (iKarma >= 0 && karma <= serbestM * 1.15f && karma <= hepsi) { neden = ozet + " → karma model"; return iKarma; }
                if (iHepsi >= 0 && hepsi < serbestM && hepsi < karma) { neden = ozet + " → hepsi çalışan"; return iHepsi; }
                neden = ozet + " → serbest";
                return iSerbest >= 0 ? iSerbest : iKarma;
            }

            if (t.StartsWith("Yaklaşan etkinlik:"))
            {
                long kb = SezonEtkinlikleri.KampanyaBedeli, b = Bos;
                if (kb <= b / 6) { neden = $"kampanya {Ft(kb)} rahat karşılanır, prim de verilir: hedef için talep ve kurye"; return Bul(ev, izinli, "ikisi de"); }
                if (kb <= b / 3) { neden = $"kampanya {Ft(kb)} karşılanır"; return Bul(ev, izinli, "kampanyası"); }
                neden = "kasa dar: sadece kurye primi";
                return Bul(ev, izinli, "primi");
            }

            // Bilinmeyen kart: her seçeneği puanla
            return GenelPuan(ev, izinli, out neden);
        }

        /// <summary>
        /// Bilinmeyen kart: gider (haftalık teslimat kârına oranla), itibar ve moral etkisi, "reddet/görmezden" cezası.
        /// Parası yetmeyen seçenek seçilmez.
        /// </summary>
        int GenelPuan(GameEvent ev, List<int> izinli, out string neden)
        {
            long bos = Bos;
            float olcek = Mathf.Max(100000f, GunlukTeslimatKari * 7f);
            int en = izinli[0];
            float enPuan = float.MinValue;
            var sb = new System.Text.StringBuilder();
            foreach (int i in izinli)
            {
                string l = ev.choices[i].label ?? "";
                string k = l.ToLowerInvariant();
                float p = 0f;
                long gider = Gider(l);
                p -= gider / olcek;
                if (gider > 0 && gider > bos) p -= 10f;
                foreach (var tt in Tutarlar(l)) if (tt > 0) p += tt / olcek;
                var im = Regex.Match(l, @"itibar\s?([−\-+])\s?(\d+[.,]?\d*)");
                if (im.Success)
                {
                    float v = float.Parse(im.Groups[2].Value.Replace(',', '.'), Tr);
                    p += (im.Groups[1].Value == "+" ? v : -v) * 8f;
                }
                else if (k.Contains("itibar düşer")) p -= 0.5f;
                if (k.Contains("moral")) p += k.Contains("artar") || k.Contains("moral +") ? 0.15f : -0.2f;
                if (k.StartsWith("reddet") || k.StartsWith("görmezden") || k.StartsWith("bir şey yapma")) p -= 0.05f;
                sb.Append($"{i + 1}:{p:0.00} ");
                if (p > enPuan) { enPuan = p; en = i; }
            }
            neden = "puanlama (gider, itibar, moral) → " + sb.ToString().Trim();
            return en;
        }

        // ------------------------------------------------------------------ borç

        void AkilliBorc()
        {
            var loan = FamilyLoan.I;
            if (loan == null || loan.Finished || loan.Failed) return;
            var eco = EconomyManager.I;
            var due = loan.NextDue;
            // Kasa çok rahatsa borcun tamamını kapat (riski sıfırla). Faiz baştan sabit, erken ödemek para kazandırmaz:
            // sıradaki platform paketi yakında gerekecekse (hesaplar dolu ya da dolmak üzere, hesap bekleyen var) onun parası ayrılır.
            // 14.11 testinde bir kurye ayrılınca hesaplar bir anlığına boş göründü ve bot 36. gün paketin parasını krediye gömdü.
            long sabit = 200000 + UpgradeManager.I.TotalDailyCost * 7L;
            // Sıradaki platform paketi varken hiç erken kapatılmaz (15.11 testinde paket alındıktan hemen sonra hesaplar bir an boş
            // göründü, bot 5 185 €'yu krediye yatırdı, iki gün sonra 17 115 €'luk paket için biriktirmeye başladı).
            bool paketVar = UpgradeManager.I.NextCost(UpgradeKind.Platform) > 0;
            long platformPayi = PlatformParasiLazim ? System.Math.Max(0, UpgradeManager.I.NextCost(UpgradeKind.Platform)) : 0;
            if (!paketVar && eco.FreeCash > loan.Remaining + sabit + 400000 + platformPayi)
            {
                long kalan = loan.Remaining;
                if (loan.Pay(kalan)) { Eylem("Borç", $"Kasa rahat (serbest {Ft(eco.FreeCash + kalan)}): borcun tamamı kapatıldı ({Ft(kalan)})"); return; }
            }
            if (due == null) return;
            int gunKaldi = loan.DaysUntil(due);
            if (gunKaldi <= 3 && eco.money >= due.Remaining + 50000)
            {
                long tutar = due.Remaining;
                if (loan.Pay(tutar)) Eylem("Borç", $"{due.DueText} taksiti {gunKaldi} gün önceden ödendi: {Ft(tutar)}");
            }
            else if (gunKaldi <= 0 && eco.money > 150000)
            {
                long tutar = System.Math.Min(due.Remaining, eco.money - 100000);
                if (loan.Pay(tutar)) Eylem("Borç", $"{due.DueText} taksitine para yetmedi, kısmi ödendi: {Ft(tutar)}");
            }
        }

        // ------------------------------------------------------------------ işe alım

        /// <summary>Mesleğe göre o saatte çalışma isteği (Courier.Preference'ın sadeleştirilmiş hali; hafta içi).</summary>
        static float SaatUygunlugu(Occupation o, int h)
        {
            switch (o)
            {
                case Occupation.OfisCalisani: return h >= 17 && h < 23 ? 0.85f : 0.05f;
                case Occupation.HaftaSonu: return 0.25f * (h >= 9 && h < 23 ? 0.9f : 0.05f);   // haftanın 2 günü
                case Occupation.Ogrenci: return h >= 10 && h < 23 ? 0.6f : 0.05f;
                case Occupation.Vardiyali: return (h >= 7 && h < 13) || (h >= 15 && h < 23) ? 0.45f : 0.03f;
                case Occupation.Emekli: return h >= 8 && h < 15 ? 0.85f : 0.05f;
                case Occupation.Ebeveyn: return h >= 9 && h < 15 ? 0.8f : 0.03f;
                case Occupation.GeceKuryesi: return h >= 20 || h < 3 ? 0.85f : 0.05f;
                default: return (h >= 10 && h < 15) || (h >= 17 && h < 22) ? 0.9f : 0.2f;
            }
        }

        int bugunAlinan, alimGunu = -1;

        /// <summary>
        /// Kayıt politikası (eski işe alım yerine): kurye lazımsa kayıtları açar, yeni kurye bonusu, reklam ve tavsiye primi kullanır;
        /// kuryeler boştaysa bonusu kapatır, çok boştaysa bisiklet kaydını kapatır. Günde en fazla bir karar.
        /// </summary>
        void AkilliIseAlim(bool acilMi)
        {
            var ks = KayitSistemi.I;
            if (ks == null) return;
            var cm = CourierManager.I;
            var clk = GameClock.I;
            if (alimGunu != clk.Day) { alimGunu = clk.Day; bugunAlinan = 0; }
            if (bugunAlinan > 0) return;

            var son = SonGun();
            int kurye = cm.Couriers.Count, dukkan = SozlesmeliDukkan();
            float iptal = son != null && son.deliveries + son.cancelled > 0 ? son.cancelled / (float)(son.deliveries + son.cancelled) : 0f;
            float kuryeBasi = son != null ? son.deliveries / (float)Mathf.Max(1, son.couriers) : 0f;
            int bugunIptal = OrderManager.I.cancelledToday;

            string neden = null;
            if (kurye < Mathf.CeilToInt(dukkan * 2.5f)) neden = $"dükkan başına kurye az ({kurye}/{dukkan}, hedef 2,5)";
            else if (iptal > 0.03f) neden = $"dün iptal %{iptal * 100f:0}";
            else if (son != null && son.avgAssignWait > 5f) neden = $"atama bekleme {son.avgAssignWait:0.0} dk";
            if (acilMi) { if (bugunIptal < 15) return; neden = $"bugün şimdiden {bugunIptal} iptal"; }

            if (neden != null)
            {
                bugunAlinan = 1;
                for (int v = 0; v < 4; v++)
                    if (!ks.acik[v]) { ks.acik[v] = true; Eylem("Kayıt", $"{GameData.Vehicle((VehicleKind)v).name} kaydı açıldı · neden: {neden}"); }
                if (ks.yeniBonus == 0 && EconomyManager.I.FreeCash > 200000)
                { ks.yeniBonus = 1; Eylem("Kayıt", $"yeni kurye bonusu açıldı (+{GameData.Ft(ks.YeniKuryeBonusu)}/paket) · neden: {neden} · süreçte {ks.Adaylar.Count} aday"); }
                if (!ks.ReklamAktif && iptal > 0.06f && !UpgradeManager.I.CourierCapFull && ks.Adaylar.Count < 8 && EconomyManager.I.FreeCash > ks.ReklamBedeli * 4)
                { ks.ReklamVer(); Eylem("Kayıt", $"sosyal medya reklamı ({GameData.Ft(ks.ReklamBedeli)}) · neden: {neden}"); }
                if (ks.tavsiyePrim == 0 && kurye >= 6)
                { ks.tavsiyePrim = 1; Eylem("Kayıt", $"tavsiye primi açıldı ({GameData.Ft(ks.TavsiyePrimi)})"); }
                return;
            }

            // Kuryeler boşta: bonusu kapat, çok boştaysa en kalabalık tür olan bisiklet kaydını kapat
            if (!acilMi && kuryeBasi > 0f && kuryeBasi < 8f && iptal < 0.03f)
            {
                if (ks.yeniBonus > 0) { ks.yeniBonus = 0; bugunAlinan = 1; Eylem("Kayıt", $"yeni kurye bonusu kapatıldı: kurye başı dün {kuryeBasi:0.#} teslimat"); }
                if (kuryeBasi < 5f && ks.acik[(int)VehicleKind.Bisiklet])
                { ks.acik[(int)VehicleKind.Bisiklet] = false; bugunAlinan = 1; Eylem("Kayıt", $"bisiklet kaydı kapatıldı: kurye başı dün {kuryeBasi:0.#} teslimat"); }
            }
        }

        // ------------------------------------------------------------------ dükkanlar ve bölge

        /// <summary>Dükkanın günlük beklenen katkısı: yoğunluk × sepet × komisyon, merkeze uzaklıkla azalır.</summary>
        static float DukkanDegeri(Shop s)
        {
            float sepet = (s.def.basketMin + s.def.basketMax) / 2f;
            int mesafe = CityMap.Manhattan(s.door, CityMap.I.HQDoor);
            return s.def.weight * sepet * s.Commission / (1f + mesafe / 25f);
        }

        /// <summary>
        /// u127: oyuncu gibi dolandırıcılığa karşı ayar yapar (Siparişler ekranı). Şaka siparişi bildirimi "Kara liste açılırsa bu adres
        /// tekrar sipariş veremez" diyor: iki şaka adresi bilinince kara listeyi açar. Günlük özette "dolandırıcılar platformunu konuşuyor"
        /// görünce (ün ≥ 0,3) iade politikasını Esnek'ten Kanıt iste'ye çeker. 120 günlük faturalı testte bot ikisini de hiç
        /// açmamıştı: 1 384 şaka siparişi, 404 yalan "gelmedi" iadesi; iade kategorisi 29 450 € (kurye ödemesinden sonra en büyük gider).
        /// </summary>
        void AkilliDolandiricilik()
        {
            if (!Dolandiricilik.KaraListe && Dolandiricilik.BilinenAdres >= 2)
            {
                Dolandiricilik.KaraListe = true;
                Eylem("Dolandırıcılık", $"Kara liste açıldı: {Dolandiricilik.BilinenAdres} şaka adresi biliniyor, bu adreslerden sipariş alınmayacak");
            }
            if (Dolandiricilik.Politika == 0 && Dolandiricilik.Un >= 0.3f)
            {
                Dolandiricilik.Politika = 1;
                Eylem("Dolandırıcılık", $"İade politikası Esnek → Kanıt iste: yalan iade talepleri yayılıyor (ün {Dolandiricilik.Un:0.00})");
            }
            // u131: hesap paylaşımı (kaçak çalışma). Oyuncu gibi: kartlarda iki "Şüpheli" kurye görünce ya da ekip 40 kişiyi geçince
            // Kayıtlar > Hesap kuralları > Kimlik doğrulama: Ara sıra. 365 günlük testte bot bunu hiç açmadı; ay sonu denetimleri
            // 9 ve 12 kaçak buldu.
            var ks = KayitSistemi.I;
            if (ks != null && ks.kimlikKontrol == 0)
            {
                int supheli = 0;
                foreach (var c in CourierManager.I.Couriers) if (KacakCalisma.Supheli(c)) supheli++;
                int kurye = CourierManager.I.Couriers.Count;
                if (supheli >= 2 || kurye >= 40)
                {
                    ks.kimlikKontrol = 1;
                    Eylem("Kaçak çalışma", $"Kimlik doğrulama: Ara sıra · neden: {(supheli >= 2 ? $"{supheli} şüpheli kurye" : $"{kurye} kurye")}");
                }
            }
        }

        void AkilliSozlesme()
        {
            var clk = GameClock.I;
            var map = CityMap.I;
            var son = SonGun();
            if (son == null) return;   // ilk gün bitmeden yok
            if (Biriktir) return;      // kurye yetmiyor: yeni dükkan daha çok kaçan sipariş demek
            if (YogunKayipOrani(3) > 0.03f) return;   // siparişler yoğunluktan kaçıyor: kuryeler boş değil, iş lazım değil
            float iptal = IptalOrani(2);
            int kurye = CourierManager.I.Couriers.Count, dukkan = SozlesmeliDukkan();
            float kuryeBasi = son.deliveries / (float)Mathf.Max(1, son.couriers);
            bool servisIyi = iptal < 0.04f && son.avgAssignWait < 5f;
            // kuryeler boş kalıyor: iş lazım. Kurye başı çok azsa iptaller kurye eksikliğinden değil (tek tük dükkanın sırası):
            // yeni dükkan siparişleri dağıtır, iptal oranına bakılmaz
            bool kuryeBos = kuryeBasi < 14f && (iptal < 0.06f || kuryeBasi < 6f);
            if (!servisIyi && !kuryeBos) return;
            if (kurye < Mathf.CeilToInt((dukkan + 1) * 2f) && !(UpgradeManager.I.CourierCapFull && servisIyi)) return;   // yeni dükkana yetecek kurye yok

            Shop en = null;
            float enDeger = 0f;
            foreach (var s in map.Shops)
            {
                if (s.contracted || s.own || !map.IsUnlocked(s.tile) || clk.Day < s.resignBlockedUntil) continue;
                // Eczane: ilaç sertifikalı kurye yoksa siparişlerinin hepsi kaçar (14.11 testinde son kalan dükkan buydu)
                if (s.def.eczane && KuryeEgitim.Sayi(KuryeEgitim.Tur.Ilac, false) == 0) continue;
                // 60 günlük beklenen katkı − imza bedeli
                float deger = DukkanDegeri(s) * 60f - s.def.contractCost;
                if (en == null || deger > enDeger) { en = s; enDeger = deger; }
            }
            if (en == null || en.def.contractCost > Bos) return;
            if (map.SignContract(en))
                Eylem("Sözleşme", $"{en.Name} ({Ft(en.def.contractCost)}, komisyon %{en.Commission * 100f:0.#}, yoğunluk {en.def.weight:0.00}, " +
                                   $"merkeze {CityMap.Manhattan(en.door, map.HQDoor)} kare) · neden: {(servisIyi ? $"servis iyi (iptal %{iptal * 100f:0})" : $"kurye başı {kuryeBasi:0} teslimat, iş lazım")} · dükkan {SozlesmeliDukkan()}");
        }

        int sonBolgeAcmaGun = -100;

        void AkilliBolge()
        {
            var clk = GameClock.I;
            var map = CityMap.I;
            if (clk.Day - sonBolgeAcmaGun < 7 || map.UnlockLevel >= map.MaxLevel) return;
            // Açık bölgede değerli dükkan kaldıysa önce onlar
            float enIyiKalan = 0f, ortalama = 0f; int n = 0;
            foreach (var s in map.Shops)
            {
                if (!map.IsUnlocked(s.tile) || s.own) continue;
                float d = DukkanDegeri(s);
                if (s.contracted) { ortalama += d; n++; }
                else if (d > enIyiKalan) enIyiKalan = d;
            }
            ortalama = n > 0 ? ortalama / n : 0f;
            var up = UpgradeManager.I;
            bool platformBolgeBekliyor = up.CourierCapFull && up.IsLocked(UpgradeKind.Platform) && up.LockReason(UpgradeKind.Platform).Contains("bölge");
            if (Biriktir && !platformBolgeBekliyor) return;   // para platform paketine
            if (enIyiKalan > ortalama * 0.5f && !platformBolgeBekliyor) return;
            if (IptalOrani(3) > 0.05f && !platformBolgeBekliyor) return;   // servis oturmadan büyüme yok
            long bedel = CityMap.BolgeBedeli(map.UnlockLevel + 1);
            // Darboğazı çözen bölge için boş paranın tamamı (ince yedekle) kullanılabilir; diğer bölgeler için yarısı
            if (bedel > (platformBolgeBekliyor && DarbogazSuruyor ? BosDar : Bos / 2)) return;
            if (map.TryUnlockNext())
            {
                sonBolgeAcmaGun = clk.Day;
                Eylem("Bölge", $"{CityMap.DistrictNames[map.UnlockLevel]} açıldı ({Ft(bedel)}) · " +
                               (platformBolgeBekliyor ? "kurye hesapları dolu, bir sonraki platform paketi bu bölgeyi istiyor" : "açık bölgede değerli dükkan kalmadı, servis iyi"));
            }
        }

        int sonPazarlikGun = -100;

        /// <summary>Haftada en fazla bir pazarlık: şansı yüksek dükkanla komisyon artışı ya da münhasırlık.</summary>
        void AkilliDukkanBakimi()
        {
            var rv = RivalCompany.I;
            var clk = GameClock.I;
            if (rv == null) return;
            // Rakip bir dükkana teklif hazırlıyorsa (önceden duyurulur): şansı makulse münhasırlık öner, rakip geri çekilir
            foreach (var t in rv.Tehditler)
            {
                var ts = rv.TehditDukkani(t);
                if (ts == null || ts.exclusive || !rv.CanOfferExclusive(ts)) continue;
                // Şans düşükse ve kasa rahatsa primli teklif (prim sadece kabul ederse ödenir)
                bool primT = rv.ExclusiveChance(ts) < 0.4f && rv.CanOfferExclusivePrim(ts) && BosDar >= DukkanSadakati.Prim(ts) * 4 &&
                             rv.ExclusiveChance(ts, true) >= 0.5f;
                if (rv.ExclusiveChance(ts) < 0.4f && !primT) continue;
                var tr = rv.RakipAt(t.rakip);
                Eylem("Pazarlık", $"{ts.Name}'a {(primT ? $"primli ({Ft(DukkanSadakati.Prim(ts))}) " : "")}münhasırlık önerildi: {(tr != null ? tr.ad : "rakip")} teklif hazırlıyor " +
                                  $"(şans %{rv.ExclusiveChance(ts, primT) * 100f:0}, sadakat {DukkanSadakati.Ad(ts)})");
                rv.OfferExclusive(ts, primT);
                sonPazarlikGun = clk.Day;
                return;
            }
            // Rakipler tetikteyken/saldırıdayken senin dükkanlarına sık girer (#33): münhasırlıkla geri almak 3 günde bir ve biraz daha
            // düşük şansla da denenir, en çok sipariş getiren paylaşılan dükkandan başlanır. Komisyon pazarlığı yine haftada bir.
            int sev = rv.TehditSeviyesi;
            int gecen = clk.Day - sonPazarlikGun;
            if (gecen < (sev >= 1 ? 3 : 7)) return;
            float esikM = sev >= 1 ? 0.55f : 0.65f;
            Shop enM = null, enP = null;
            bool enMPrim = false;
            foreach (var s in CityMap.I.Shops)
            {
                if (!s.contracted || s.own) continue;
                bool primS = rv.ExclusiveChance(s) < esikM && rv.CanOfferExclusivePrim(s) && BosDar >= DukkanSadakati.Prim(s) * 4;
                if (s.rivalContracted && rv.CanOfferExclusive(s) && rv.ExclusiveChance(s, primS) >= esikM && DukkanPayi(s) >= 0.1f)
                {
                    if (enM == null || DukkanPayi(s) > DukkanPayi(enM)) { enM = s; enMPrim = primS; }
                }
                else if (rv.CanNegotiate(s) && rv.NegotiateChance(s) >= 0.5f && (enP == null || DukkanPayi(s) > DukkanPayi(enP))) enP = s;
            }
            if (enM == null && gecen < 7) return;
            if (enM != null)
            {
                sonPazarlikGun = clk.Day;
                Eylem("Pazarlık", $"{enM.Name}'a {(enMPrim ? $"primli ({Ft(DukkanSadakati.Prim(enM))}) " : "")}münhasırlık önerildi " +
                                  $"(şans %{rv.ExclusiveChance(enM, enMPrim) * 100f:0}, rakip de çalışıyor, sadakat {DukkanSadakati.Ad(enM)})");
                rv.OfferExclusive(enM, enMPrim);
            }
            else if (enP != null)
            {
                sonPazarlikGun = clk.Day;
                Eylem("Pazarlık", $"{enP.Name} ile komisyon pazarlığı (şans %{rv.NegotiateChance(enP) * 100f:0}, memnuniyet {enP.satisfaction:0})");
                rv.Negotiate(enP);
            }
        }

        // ------------------------------------------------------------------ geliştirme, personel, ekipman, market, fiyat

        int sonAkilliGelistirmeGun = -100;

        void AkilliGelistirme()
        {
            if (Guide.I != null && !Guide.I.IsOpen(Feature.Gelisim)) return;
            if (RakipBiriktir) return;   // u132: satılık rakip için para biriktiriliyor
            var up = UpgradeManager.I;
            var clk = GameClock.I;
            var cm = CourierManager.I;
            var son = SonGun();
            long bos = Bos;

            // Kurye darboğazı: en iyi yatırım sıradaki platform paketi. Parası yetiyorsa hemen (boş paranın tamamı kullanılır),
            // kilidi ofisteyse önce ofis; yetmiyorsa başka geliştirme alınmaz, para biriktirilir.
            bool darbogaz = DarbogazSuruyor;   // u220: dün sakin geçtiyse de biriktirilen para pakete gider
            if (darbogaz)
            {
                var ks = KayitSistemi.I;
                string neden = $"kurye hesapları dolu ({up.CourierCap}), {ks.HesapBekleyen} kişi hesap bekliyor, son 3 günde siparişlerin %{KayipOrani(3) * 100f:0}'i kaçtı" +
                               $" (yoğunluktan %{YogunKayipOrani(3) * 100f:0})";
                string kilit = up.LockReason(UpgradeKind.Platform);
                long bosDar = BosDar;
                if (kilit.Length == 0 && Al(UpgradeKind.Platform, bosDar, neden, true)) { biriktiriyordu = false; return; }
                if (kilit.Contains("ofis") && Al(UpgradeKind.Ofis, bosDar, "platform paketi daha büyük ofis istiyor · " + neden, true)) return;
                if (FiloKur(bosDar, neden)) { biriktiriyordu = false; return; }
            }
            else if (up.CourierCapFull && KayitSistemi.I != null && KayitSistemi.I.HesapBekleyen > 0 && IptalOrani(2) > 0.03f &&
                     Al(UpgradeKind.Platform, bos, "kurye hesapları dolu, iptaller sürüyor")) return;

            // Hesaplar doluyken sıradaki paketin ön koşulunu (ofis, dağıtım merkezi, dispeçer) hemen al: ucuzdur ve paket gelince beklemez.
            // (23.11 testi: 100 hesap paketi "Kat ofisi" istiyordu; ofis darboğaz görülene kadar alınmadı, 80 hesap 19 gün dolu kaldı.)
            if (up.CourierCapFull && up.NextCost(UpgradeKind.Platform) > 0)
            {
                string kilit = up.LockReason(UpgradeKind.Platform);
                foreach (var on in new[] { UpgradeKind.Ofis, UpgradeKind.Hub, UpgradeKind.Dispatcher })
                    if (kilit.ToLowerInvariant().Contains(UpgradeManager.Def(on).name.ToLowerInvariant()) &&
                        Al(on, BosDar, $"kurye hesapları dolu ({up.CourierCap}); sıradaki platform paketi için {kilit}", true)) return;
            }

            bool biriktir = Biriktir;
            if (biriktir && !biriktiriyordu)
            {
                int pb = up.NextCost(UpgradeKind.Platform);
                string kilit = up.LockReason(UpgradeKind.Platform);
                Eylem("Birikim", $"Kurye hesapları dolu, {KayitSistemi.I.HesapBekleyen} kişi bekliyor: sıradaki platform paketi ({Ft(pb)}" +
                                 (kilit.Length > 0 ? $"; {kilit}" : "") + ") için para biriktiriliyor. Bölge, sözleşme, market, diğer geliştirmeler ve erken borç ödemesi bekliyor.");
            }
            biriktiriyordu = biriktir;
            if (biriktir)
            {
                // Gelir getiren ucuz alımlar birikimi bozmaz: işletme teslimatı (boş kuryeye komisyonsuz iş) ve otomasyon,
                // bedeli boş paranın %15'ini geçmiyorsa. (24.11 testi: hesaplar 30 gün doluydu, ikisi de hiç alınmadı.)
                if (son == null || clk.Day - sonAkilliGelistirmeGun < 3) return;
                if (cm.Couriers.Count >= 12 && UcuzAl(UpgradeKind.Isletme, bos, "kurye hesapları dolu ama sakin saatlerde boş kurye var: işletme paketleri komisyonsuz gelir")) return;
                if (cm.Couriers.Count >= 8 && UcuzAl(UpgradeKind.Otomasyon, bos, "günlük ayarları otomasyona bırak, oyun kapalıyken kazanç")) return;
                return;
            }

            if (son == null || clk.Day - sonAkilliGelistirmeGun < 3) return;
            long gelir = OrtalamaGelir(7);
            float iptal = IptalOrani(3);
            float kuryeBasi = son.deliveries / (float)Mathf.Max(1, son.couriers);

            // İhtiyaca göre öncelik sırası
            var adaylar = new List<(UpgradeKind k, string neden)>();
            if (son.avgAssignWait > 5f || iptalRedDun >= 3) adaylar.Add((UpgradeKind.Dispatcher, $"atama bekleme {son.avgAssignWait:0.0} dk, dün {iptalRedDun} teklif reddi"));
            if (iptalRedDun >= 3) adaylar.Add((UpgradeKind.Uygulama, $"kuryeler teklif reddediyor ({iptalRedDun}/gün)"));
            if (dunTelefon + dunAriza >= 2) adaylar.Add((UpgradeKind.Bakim, $"dün {dunTelefon} telefon kapanması, {dunAriza} arıza"));
            if (son.avgPickupWait > 12f) adaylar.Add((UpgradeKind.Restoran, $"dükkanda bekleme {son.avgPickupWait:0.0} dk"));
            if (dunAdres >= 3) adaylar.Add((UpgradeKind.Adres, $"dün {dunAdres} adres/evde yok sorunu"));
            if (OrtMoral < 0.6f) adaylar.Add((UpgradeKind.Dinlenme, $"ort. moral {OrtMoral:0.00}"));
            // Otomasyon her gün iş görür ve kalıcıdır: sürekli geçerli adayların (dolap, merkez, robot) arkasında kalıp hiç alınmıyordu
            if (cm.Couriers.Count >= 8) adaylar.Add((UpgradeKind.Otomasyon, $"{cm.Couriers.Count} kurye: günlük ayarları otomasyona bırak, oyun kapalıyken kazanç"));
            if (cm.Couriers.Count >= 12 && iptal < 0.08f) adaylar.Add((UpgradeKind.Isletme, $"kurye başı {kuryeBasi:0} teslimat: öğleden önce ve öğleden sonra boş kurye, işletme paketleri komisyonsuz gelir"));
            bool hesapBekleyen = up.CourierCapFull && KayitSistemi.I != null && KayitSistemi.I.HesapBekleyen > 0;
            if (iptal < 0.03f && kuryeBasi < 12f && cm.Couriers.Count >= 5 && YogunKayipOrani(3) < 0.02f && !hesapBekleyen)
                adaylar.Add((UpgradeKind.Reklam, $"servis iyi, kurye başı {kuryeBasi:0} teslimat: talep lazım"));
            if (SupportManager.I != null && SupportManager.I.Agents.Count >= up.SupportCap && cm.Couriers.Count >= 15) adaylar.Add((UpgradeKind.Ofis, "destek ekibi sınırda"));
            if (cm.Couriers.Count >= 15) adaylar.Add((UpgradeKind.Hub, $"{cm.Couriers.Count} kurye: dağıtım merkezi"));
            // Geç oyun: kargo bisikleti (bisikletli kurye çoksa), paket dolabı (adres sorunu), robot (büyük ekip, kısa siparişler)
            int bisikletli = 0;
            foreach (var c in cm.Couriers) if (c.vehicle == VehicleKind.Bisiklet) bisikletli++;
            if (bisikletli >= 3 && (iptal > 0.03f || kuryeBasi > 14f)) adaylar.Add((UpgradeKind.KargoBisikleti, $"{bisikletli} bisikletli kurye, iptal %{iptal * 100f:0}, kurye başı {kuryeBasi:0}"));
            if (dunAdres >= 2 || cm.Couriers.Count >= 10) adaylar.Add((UpgradeKind.PaketDolabi, $"dün {dunAdres} adres sorunu, {cm.Couriers.Count} kurye"));
            if (cm.Couriers.Count >= 12 && iptal < 0.08f) adaylar.Add((UpgradeKind.Robot, $"{cm.Couriers.Count} kurye: kısa siparişleri robotlar alsın"));
            // Yeni iş kolu ve kurye akademisi
            if (OrtMoral < 0.55f && cm.Couriers.Count >= 10) adaylar.Add((UpgradeKind.Akademi, $"ort. moral {OrtMoral:0.00}, {cm.Couriers.Count} kurye: bırakma ve ayartılma riski"));
            if (cm.Couriers.Count >= 10 && iptal < 0.06f && kuryeBasi < 11f) adaylar.Add((UpgradeKind.Kargo, $"kurye başı {kuryeBasi:0} teslimat: sakin saatlerde boş kapasite var"));

            foreach (var a in adaylar)
            {
                if (up.IsLocked(a.k) || up.NextCost(a.k) <= 0) continue;
                var d = UpgradeManager.Def(a.k);
                int lv = up.Level(a.k);
                long ekGunluk = d.DailyAt(lv + 1) - d.DailyAt(lv);
                if (gelir > 0 && ekGunluk > gelir * 0.08f) continue;   // günlük gideri gelire göre ağır
                if (Al(a.k, bos, a.neden)) { sonAkilliGelistirmeGun = clk.Day; return; }
            }
        }

        /// <summary>Birikim sırasında: bedeli boş paranın %15'ini geçmeyen geliştirme.</summary>
        bool UcuzAl(UpgradeKind k, long bos, string neden)
        {
            var up = UpgradeManager.I;
            int bedel = up.NextCost(k);
            if (bedel <= 0 || up.IsLocked(k) || bedel > bos * 0.15f) return false;
            if (!Al(k, bos, neden + " (birikim sürerken ucuz alım)")) return false;
            sonAkilliGelistirmeGun = GameClock.I.Day;
            return true;
        }

        /// <summary>Geliştirmeyi alır: normalde boş paranın en fazla yarısı; darboğazı çözen alımda (tamami) boş paranın tamamı.</summary>
        bool Al(UpgradeKind k, long bos, string neden, bool tamami = false)
        {
            var up = UpgradeManager.I;
            int bedel = up.NextCost(k);
            if (bedel <= 0 || up.IsLocked(k) || bedel > (tamami ? bos : bos / 2)) return false;
            if (!up.Buy(k)) return false;
            var def = UpgradeManager.Def(k);
            Eylem("Geliştirme", $"{def.name} → {def.levelNames[up.Level(k)]} ({Ft(bedel)}, günlük gider {Ft(up.DailyCost(k))}) · neden: {neden}");
            return true;
        }

        void AkilliDestek()
        {
            if (Guide.I != null && !Guide.I.IsOpen(Feature.Destek)) return;
            var sm = SupportManager.I;
            var cm = CourierManager.I;
            if (sm == null || sm.Candidates.Count == 0) return;
            int istenen = cm.Couriers.Count >= 14 ? 2 : cm.Couriers.Count >= 6 ? 1 : 0;
            if (sm.Agents.Count >= istenen || sm.Agents.Count >= UpgradeManager.I.SupportCap) return;
            SupportCandidate en = null;
            foreach (var c in sm.Candidates) if (en == null || c.skill > en.skill) en = c;
            if (en == null || en.monthlySalary * 2L > Bos) return;
            // İlk eleman akşam yoğunluğunu (14–22), ikincisi sabahı kapsar
            en.chosenShift = sm.Agents.Count == 0 ? SupportShift.Ogle : SupportShift.Sabah;
            int once = sm.Agents.Count;
            sm.Hire(en);
            if (sm.Agents.Count > once)
                Eylem("Destek", $"{en.name} işe alındı ({SupportManager.ShiftLabel(en.chosenShift)}, beceri {en.skill:0.00}, aylık {Ft(en.monthlySalary)}) · {cm.Couriers.Count} kurye");
        }

        void AkilliOperasyon()
        {
            var om = OperationsManager.I;
            if (om == null || om.HasManager || om.Candidates.Count == 0 || CourierManager.I.Couriers.Count < 10) return;
            OpsPerson en = null;
            foreach (var c in om.Candidates) if (en == null || c.skill > en.skill) en = c;
            if (en == null || en.monthlySalary * 2L > Bos) return;
            om.Hire(en);
            if (om.HasManager) Eylem("Operasyon", $"{en.name} operasyon sorumlusu oldu (beceri {en.skill:0.00}, aylık {Ft(en.monthlySalary)}): ekipmanı artık o teklif eder");
        }

        int sonPowerbankGun = -100, sonYagmurlukGun = -100, sonKaskGun = -100;

        void AkilliEkipman()
        {
            var cm = CourierManager.I;
            var clk = GameClock.I;
            if (OperationsManager.I != null && OperationsManager.I.HasManager) return;   // sorumlu varsa o yapar
            if (Bos < 100000) return;
            if (dunTelefon >= 2 && clk.Day - sonPowerbankGun >= 3)
            {
                sonPowerbankGun = clk.Day;
                int n = cm.OfferToAll(EquipmentKind.Powerbank);
                Eylem("Ekipman", $"Dün {dunTelefon} kuryenin telefonu kapandı: herkese powerbank teklif edildi, {n} kabul");
            }
            bool yagmurMevsimi = clk.Season == Season.Ilkbahar || clk.Season == Season.Sonbahar || (WeatherSystem.I != null && WeatherSystem.I.IsRainy);
            if (yagmurMevsimi && clk.Day - sonYagmurlukGun >= 7)
            {
                int eksik = 0;
                foreach (var c in cm.Couriers) if (c.V.exposed && !c.Has(EquipmentKind.Yagmurluk)) eksik++;
                if (eksik >= 2)
                {
                    sonYagmurlukGun = clk.Day;
                    int n = cm.OfferToAll(EquipmentKind.Yagmurluk);
                    Eylem("Ekipman", $"Yağmur mevsimi, {eksik} açık araçlı kuryede yağmurluk yok: teklif edildi, {n} kabul");
                }
            }
            if (dunKaza >= 1 && clk.Day - sonKaskGun >= 7)
            {
                sonKaskGun = clk.Day;
                int n = cm.OfferToAll(EquipmentKind.Kask);
                Eylem("Ekipman", $"Dün kaza oldu: kaskı olmayanlara kask teklif edildi, {n} kabul");
            }
        }

        void AkilliMarket()
        {
            var ds = DarkStore.I;
            var clk = GameClock.I;
            if (ds == null || (Guide.I != null && !Guide.I.IsOpen(Feature.Market))) return;
            if (ds.IsOpen)
            {
                long alinan = ds.RestockAll(0.8f, false);
                if (alinan > 0) Eylem("Market", $"Raflar %80'e tamamlandı ({Ft(alinan)} stok)");
                return;
            }
            var loan = FamilyLoan.I;
            bool borcBitti = loan == null || loan.Finished;
            long bedel = DarkStore.SizeCost[1];
            if (clk.CompanyDay < 21 || !borcBitti || IptalOrani(7) > 0.07f || Biriktir) return;
            if (Bos < bedel * 2) return;   // açılış + ilk stok + birkaç günlük gider
            if (ds.Open())
            {
                long stok = ds.RestockAll(0.8f, false);
                Eylem("Market", $"Kendi marketin açıldı ({Ft(bedel)}) ve {Ft(stok)} stok alındı · borç bitti, servis iyi, kasa rahat");
            }
        }

        int baslangicTaban = -1;
        float baslangicBonus = -1f;
        int kacanPahaliHaftaBasi;

        /// <summary>Haftada bir (pazartesi sabahı): kaçan siparişe göre teslimat ücreti, teklif reddine göre bonus.</summary>
        void AkilliFiyat()
        {
            var eco = EconomyManager.I;
            if (baslangicTaban < 0) { baslangicTaban = eco.baseFee; baslangicBonus = eco.bonusMultiplier; }
            int kacan = Sayac("Kaçan sipariş: teslimat ücreti pahalı") - kacanPahaliHaftaBasi;
            kacanPahaliHaftaBasi = Sayac("Kaçan sipariş: teslimat ücreti pahalı");
            float teslimat = Ort(7, d => d.deliveries) * 7f;
            if (teslimat <= 0f) return;
            float oran = kacan / teslimat;
            if (oran > 0.06f && eco.baseFee > baslangicTaban * 0.7f)
            {
                int eski = eco.baseFee;
                eco.baseFee = Mathf.Max(200, Mathf.RoundToInt(eco.baseFee * 0.9f / 10f) * 10);
                Eylem("Fiyat", $"Geçen hafta {kacan} müşteri ücreti pahalı bulup vazgeçti (teslimatın %{oran * 100f:0}): taban ücret {Ft(eski)} → {Ft(eco.baseFee)}");
            }
            else if (YogunKayipOrani(7) > 0.05f && UpgradeManager.I.CourierCapFull && oran < 0.04f && eco.baseFee < baslangicTaban * 1.3f)
            {
                // Kurye hesapları dolu, kuryeler yetişmiyor: zaten kaçan talebin bir kısmını fiyatla karşıla (sipariş başı gelir artar,
                // biraz talep düşer, yoğunluk azalır). Platform paketi parası daha çabuk birikir.
                int eski = eco.baseFee;
                eco.baseFee = Mathf.RoundToInt(eco.baseFee * 1.05f / 10f) * 10;
                Eylem("Fiyat", $"Kuryeler yetişmiyor (son 7 günde siparişlerin %{YogunKayipOrani(7) * 100f:0}'i yoğunluktan kaçtı), hesaplar dolu: " +
                               $"taban ücret {Ft(eski)} → {Ft(eco.baseFee)}");
            }
            else if (oran < 0.01f && IptalOrani(7) < 0.04f && eco.baseFee < baslangicTaban * 1.2f)
            {
                int eski = eco.baseFee;
                eco.baseFee = Mathf.RoundToInt(eco.baseFee * 1.05f / 10f) * 10;
                Eylem("Fiyat", $"Fiyattan vazgeçen yok denecek kadar az (%{oran * 100f:0.0}), servis iyi: taban ücret {Ft(eski)} → {Ft(eco.baseFee)}");
            }
            if (OrtMoral < 0.45f && eco.bonusMultiplier < baslangicBonus + 0.5f)
            {
                float eski = eco.bonusMultiplier;
                eco.bonusMultiplier = Mathf.Min(2f, eco.bonusMultiplier + 0.1f);
                Eylem("Fiyat", $"Kuryelerin morali düşük (ort. {OrtMoral:0.00}): bonus çarpanı {eski:0.0} → {eco.bonusMultiplier:0.0}");
            }
            else if (iptalRedDun >= 4 && eco.bonusMultiplier < baslangicBonus + 0.5f)
            {
                float eski = eco.bonusMultiplier;
                eco.bonusMultiplier = Mathf.Min(2f, eco.bonusMultiplier + 0.1f);
                Eylem("Fiyat", $"Kuryeler teklifleri reddediyor (dün {iptalRedDun}): bonus çarpanı {eski:0.0} → {eco.bonusMultiplier:0.0}");
            }
        }
    }
}
