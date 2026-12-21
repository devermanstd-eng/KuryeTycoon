using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEngine;

namespace KuryeTycoon
{
    [System.Serializable]
    public class TelemetrySave
    {
        public List<string> keys = new List<string>();
        public List<int> values = new List<int>();
        public List<string> log = new List<string>();
    }

    /// <summary>
    /// Hata ayıklama sayaçları: oyunda neler olduğunu (neden iptal, neden kaçan sipariş, olaylar, kararlar) sayar.
    /// Kayda yazılır, böylece uzun oynanmış bir oyunun raporunda "neden" soruları cevaplanabilir.
    /// Ayrıca bütün bildirimlerin son 400 satırı (oyun içi saatiyle) tutulur.
    /// </summary>
    public static class Telemetry
    {
        public static readonly Dictionary<string, int> Counts = new Dictionary<string, int>();
        public static readonly List<string> Log = new List<string>();
        const int MaxLog = 400;

        public static void Add(string key, int n = 1)
        {
            if (string.IsNullOrEmpty(key)) return;
            Counts.TryGetValue(key, out int v);
            Counts[key] = v + n;
        }

        public static void Line(string msg)
        {
            var c = GameClock.I;
            Log.Add(c != null ? $"{c.Day}. gün {c.Hour:00}:{c.Minute:00} · {msg}" : msg);
            if (Log.Count > MaxLog) Log.RemoveRange(0, Log.Count - MaxLog);
        }

        // Günlük teslimat kalitesi (gün sonunda StatsHistory'ye yazılır, sonra sıfırlanır)
        public static int DayLate, DayLate15, DayCold, DayDelivered;
        public static int DayColdTezgah, DayColdHava;   // soğuk gidenlerden restoranda bekleyen / hava yüzünden (SicakYemek)
        public static float DayMinutes, DayAssignWait, DayPickupWait;

        public static void ResetDay()
        {
            DayLate = DayLate15 = DayCold = DayDelivered = 0;
            DayColdTezgah = DayColdHava = 0;
            DayMinutes = DayAssignWait = DayPickupWait = 0f;
        }

        public static void Reset() { Counts.Clear(); Log.Clear(); ResetDay(); }

        public static TelemetrySave Capture()
        {
            var s = new TelemetrySave();
            foreach (var kv in Counts) { s.keys.Add(kv.Key); s.values.Add(kv.Value); }
            s.log.AddRange(Log);
            return s;
        }

        public static void Restore(TelemetrySave s)
        {
            Reset();
            if (s == null) return;
            for (int i = 0; i < s.keys.Count && i < s.values.Count; i++) Counts[s.keys[i]] = s.values[i];
            if (s.log != null) Log.AddRange(s.log);
        }
    }

    /// <summary>
    /// Hata ayıklama raporu (F9 ya da Ayarlar > Gelişmiş > "Hata ayıklama raporu oluştur"):
    /// oyunun o anki bütün durumunu, otomatik kontrolleri (şüpheli değerler, denge sorunları) ve kaydın tamamını
    /// tek bir metin dosyasına yazar. Dosya kayıt klasöründeki "hata_ayiklama" klasörüne gider.
    /// Bu dosya geliştiriciye gönderilir: oyunun eksikleri ve sorunları ondan bulunur.
    /// </summary>
    public class DebugReport : MonoBehaviour
    {
        public static DebugReport I { get; private set; }
        /// <summary>Raporda hangi kodla oynandığını görmek için; her önemli güncellemede değişir.</summary>
        public const string CodeVersion = "2026-12-21 u391 (Kurulum evrak: 3B Blender kâğıtları, kat izi yok, oyun türü 2 sütun sığdırma, Nasıl oynanır evrak; u390 Kurulum sağ sütunu evrak: Şirket Kuruluş Başvuru Formu, kalemle seçim, mürekkep kartelası, onay kuponuna damga, KrlEvrak; u389 Ayarlar Dil altındaki Language yazısı kaldırıldı; ödül duvarı ? tıklayınca ortada odakta, ?siz etiket; Ayarlar renk temaları altyapısı AysRenkTema; u388 Kayıtlar bezindeki yazı kanaviçe nakış: dil başına önceden üretilmiş X dikişi resimleri, KysBezNakis; u387 Ayarlar kamerası aksiyon kamerası (Osmo Action 4 referanslı, logosuz), mini tripod, yalnız kamera hızlı render; u386 Ayarlar küresi çevrildiği yerde kalır, tıklayınca rastgele bir yüze döner, yalnız dil seçilince ülkesine; u385 Ödül duvarı Geri: ışıklı yeşil acil çıkış tabelası, ara sıra kırpışır, karanlıkta yanar; u384 Ödül duvarı üstü ödül ailesinden: başlık çerçeveli mühürlü belge, Geri yeşil-sarı kurdeleli oklu altın madalya; u383 Ödül duvarı üstü kargo etiketi ailesi: başlık çivili büyük etiket, Geri asılı küçük etiket, açıklama ? etiketinin büyümüş hali, örümcek ağı başlıkta yok; u382 Ödül duvarı üstü sahnede 3B: ceviz+pirinç onur levhası, zincirli pirinç Geri plakası, ? kargo etiketi, kazıma yazı, OdUstStil 3; u381 Ödül duvarı üstü ödül kurdelesi: bordo saten başlık bandı, rozetli Geri, ? madalyonu ile mühürlü belge açıklama, OdUstStil; u380 Kayıtlar: açıklama bezi gerçekçi saçaklı ham kanvas, sarkık üst kenar, kırışıklar, kıvrık köşe, KysBezGercekci; u379 Kayıtlar: açıklama bezi arkadan tek görünmez bantla, köşe bandı yok, sürekli hafif salınır, KysBezTutturma; u378 Kayıtlar: anahtarlık yukarı (toon 8 cm, klasik 5 cm), açıklama bezi ipsiz, altında duvara bantla yapışık, KysBezIpli; u377 Kayıtlar: açıklama bezi başlığın altında dikdörtgen pano, deneme, KysAfisBaslikAlti; u376 Ayarlar: Ana menü Milki Delivery dilinde krem hap düğme, kalın kontur, kabarık alt kalınlık, hover kalkar / basılı iner; u375 Ana menü hover beyaz aydınlanma, sarı yok; ödül plakaları çelik; u374 Ayarlar: sade Ana menü düğmesi; kayıtlar anahtarlığı genişledi ve yukarı taşındı; u373 kayıtlar başlığı anahtar tahtasına kazıma (deneme); ödül duvarı plaka yazıları sığdırılır, plaka rengi seçeneği; u372 Ayarlar: Ana menü işlemeli pirinç plaka; u371 küre hızlı ve akıcı; Ana menü çiviye asılı kontrplak tabela; ödül duvarı üstü boyalı ahşap tabela + kraft Geri + bantlı not, yakın görünüm çerçeveleri dokulu, Kazanıldı / Kapat / sayfa satırları kaldırıldı; u370 ayarlar: gerçek Dünya küresi dile göre döner, fare klavyenin sağında, Ana menü tabelası antrasit emaye; ödül duvarı: açıklama paneli ödülün çerçevesinde, üst kısım garajın yeşil tabelalarıyla; rozet anahtar etiketi sığar ve sarkaç gibi sallanır; ipucu notu sabit boy; u369 ödül duvarı açıklama künyesi tabelanın sağında, Faturalar başlığını örtmüyor; u368 menü ekranları: ayarlar atölye formu, Ana menü emaye tabela, DİL başlığı seçili dilde; ayarlar sahnesinde AirPods Max kulaklık, HomePod mini hoparlör, %60 retro klavye (arka ışık yok); ödül duvarı pirinç / ceviz sergi künyeleri; kayıtlar damga düğmeleri; rozet panosu Geri sabit, anahtar kapağın üstünde; ana menü ipucu notu sahne kâğıdı; u365 yeni şehir: tuğla örgüsü yalnız dikey duvarda, çatıda yok; harç koyulaştı; u364 yeni şehir: arsalara önce elle tasarlanmış Atölye binaları, sıra ev / çarşıda 1–3 arsalık şerit kuralı, yalın sürümde bina süsleri; yeni şehir tuğla paleti ve örgü, gece kararması, GarajStil tanı satırı; u363 menülerde açık ayar işaretli, Tamamen boş / Boş şehir açıkken uyarı; u362 C4-3 yeni şehir görüntüsü, varsayılan kapalı (PlayerPrefs KuryeTycoon.YeniSehir, Kurye Tycoon > Yeni şehir menüsü): oyun.json yolları ve kaldırımları, arsalara mahalle tipine göre Atölye binaları (yalın sürüm, ön yöne bakar, ikiz evler çift), dükkân ve merkez ofis kapı arsasına, YolOturt ile kurye / rakip kurye / araç görüntüsü soldan akışla sürüş şeridine; c4_oyun.py JsonUtility verisi ve Python sınaması; u361 C4-2 arsalar: mahalle tipine göre arsa bölünmesi, ön yön ve köşe arsaları, kısa döşeme bağları kalktı; Atölye: alan korkuluğu zemin kat ölçeğinden bağımsız (eş parça __korkuluk), L çatının iç köşesinde tek oluk iç köşe parçası, kiosk tabelası saçak alın tahtasına asılı; u360 C4-0 sözleşme imzası menüsü; C4-1 yerleşim: yol grafiği, kavşaklar, bağlantı yolları, dar kaldırım + YolOturt şerit ofsetleri ve kare dizini, Londra işaret konumları, Budapeşte köprü türleri; u359 C2-b zemin: tarla, otopark, rıhtım türleri; Londra yolları: T kavşağında yol ver çizgisi, iki şeritli zebra, yuvarlatılmış kavşak bordürü, düz kaldırım plağı; londra_ornek sahnesi; u358 Atölye: oluk, 3,6 m zemin kat, camda yaldız ve saçak harfi, perakende kutusu ve kiosk; C2-a zemin malzemeleri: döşeme, asfalt agregası, toon su; askıdaki kask referans fotoğraftaki yol kaskı: şirket ana renginde kabuk, siyah siperlik / şerit / kayışlar, yanında beyaz eğik şirket adı (Kurulum ve ana menü garajı); u357 yan cephelerde her üç akstan biri sağır; Victorian kapı ve zemindeki ön bahçe duvarı, kapı babaları, karo yol yok; u356 pazar çift kapı; u355 market, fast food, hastane tabelaları düz harf (Montserrat), öbürleri serif; u354 pub köşesinde çıkma tabela; tenteler üç boyda (kısa / orta / uzun); u353 kapalı pazar 2 kat; u352 çatı ve mansart pencereleri çatıya gömülü oturur; u351 Atölye önizlemesi oyundaki gerçekçi paletle; u350 müstakil ticari yapılar: Go Fuel akaryakıt istasyonu, drive-thru McDanold's ve Burger Queen, tek katlı Starbocks; u349 düz çatılarda çıkış (çatı kapağı, 3+ katta merdiven kulesi) ve ışıklıklar; u348 beşik ve kırma çatılarda mahya kapağı, arduvaz sıra izleri sıklaştı; u347 çiftlik yapıları ahir türünde: tek büyük kapı, samanlık kapağı kapının üstünde, üst kat taş eteksiz, içi bölme ve saman (eskiden ev gibi döşeliydi); u346 ikiz kule; u345 gotik portal küçüldü, üst kata ve tabelaya girmiyor; yüksek portallı binada tabela kapıyı atlar; u344 Atölye T4 tabela: gerçek serif yazı tipi, orantılı ve ortalı dizgi, harf bandın ~%55'i, uzun ad iki satır, konsol yalnız bant uçlarında; u343 T3: iniş boruları, books / ince_kule beşik çatı; u338–u342 Atölye gerçekçi malzeme, gömme pencere ve kapı, vitrin, saçak, yalnız bina; u333 gerçekçi ağaç kiti şehirde, yapraklar iki yüzlü ve desenli; u332 gölgedeki düz yüzeyler ara kademede; u331 B1: fırça filtresi şehirde tam ekran, maket bulanıklığı kapalı; u330 B1 garaj stili: şehir malzemeleri yerinde GarajToon, konturlar kalktı, kademe sınırları ekranın ışık yüzdeliklerinden; A0: GarajToon Blender karşılaştırma aracı, kademe ölçüsü; u327 GarajToon.shader: ana menü garajının toon kuralları gerçek zamanlı; u326 yeni şehir: doğa küçük örneği ana menü garajının toon yöntemiyle, gerçek dallı ağaçlar; u325 yeni şehir adım 1: doğa örneği render menüsü; u324 rozet masası: başlık kutu kapağında, damga + ıstampa ana eylem, kutu anahtarı sıfırlama; u321 kilit ekranı simge kutuları render simgesinin ölçülmüş merkezine, %15 büyük; u320 buzlu cam bildirim; u317 kasa fişi önde: dükkân fişinin yazıları ve kalkan şeridi onun kenarından başlar; ilk kartın simgesi hemen yeni bildirimle; u316; u314 menü düzeltmeleri: akşam takvim tonu, son oyun fişi, hover halkası yok, kasket ışığı, yuva etiketleri, kâğıt sesi, Ana menü ilk tıkta, bildirim üstte)";
        public static string Folder => Path.Combine(Application.persistentDataPath, "hata_ayiklama");
        public string lastPath = "";

        void Awake()
        {
            I = this;
            EventManager.Notified += OnNotified;
        }

        void OnDestroy() { EventManager.Notified -= OnNotified; }
        static void OnNotified(string m) => Telemetry.Line(m);

        /// <summary>P tuşunun kasaya eklediği para (yalnız Unity editöründe ve geliştirme derlemesinde): 1 milyon €.</summary>
        public const long DebugPara = (long)(1000000 * GameData.FtPerEuro);

        // F9: IMGUI klavye olayı (proje yeni Input System kullanıyor; eski UnityEngine.Input hata verir)
        // P (yalnız editör / geliştirme derlemesi): kasaya 1 milyon € sermaye ekler; sistemleri denemek için (u69)
        void OnGUI()
        {
            var e = Event.current;
            if (e == null || e.type != EventType.KeyDown) return;
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;
            if (e.keyCode == KeyCode.F9)
            {
                e.Use();
                Write(true);
                return;
            }
            if (e.keyCode == KeyCode.P && (Application.isEditor || Debug.isDebugBuild) && EconomyManager.I != null)
            {
                e.Use();
                EconomyManager.I.AddSermaye(DebugPara, "Debug: P tuşu");
                Telemetry.Add("Debug: P ile para");   // test özetinde ve hata raporunda görünsün
                EventManager.I.Notify($"Debug: kasaya {GameData.Ft(DebugPara)} eklendi (P tuşu, yalnız editörde).");
            }
        }

        // ------------------------------------------------------------------ rapor

        public string Write(bool notify)
        {
            var sb = new StringBuilder();
            try
            {
                Header(sb);
                Checks(sb);
                Economy(sb);
                History(sb);
                Couriers(sb);
                Shops(sb);
                Orders(sb);
                Systems(sb);
                TelemetrySection(sb);
                FeedSection(sb);
                RawSave(sb);
            }
            catch (System.Exception ex)
            {
                sb.AppendLine();
                sb.AppendLine("!!! RAPOR YAZILIRKEN HATA: " + ex);
            }

            try
            {
                Directory.CreateDirectory(Folder);
                string name = $"rapor_{System.DateTime.Now:yyyyMMdd_HHmmss}.txt";
                lastPath = Path.Combine(Folder, name);
                File.WriteAllText(lastPath, sb.ToString(), new UTF8Encoding(false));
                if (notify) EventManager.I.Notify($"Hata ayıklama raporu yazıldı: {lastPath}");
                Debug.Log($"[KuryeTycoon] Hata ayıklama raporu: {lastPath}");
            }
            catch (System.Exception ex)
            {
                Debug.LogError("Rapor yazılamadı: " + ex.Message);
                if (notify) EventManager.I.Notify("Hata ayıklama raporu yazılamadı: " + ex.Message);
            }
            return lastPath;
        }

        public static void OpenFolder()
        {
            Directory.CreateDirectory(Folder);
            Application.OpenURL(new System.Uri(Folder).AbsoluteUri);
        }

        static string Ft(long v) => GameData.Ft(v);

        static void H(StringBuilder sb, string title)
        {
            sb.AppendLine();
            sb.AppendLine("==================================================================");
            sb.AppendLine("  " + title);
            sb.AppendLine("==================================================================");
        }

        void Header(StringBuilder sb)
        {
            var clock = GameClock.I;
            var eco = EconomyManager.I;
            sb.AppendLine("ORDER PLEASE — HATA AYIKLAMA RAPORU");
            sb.AppendLine($"Kod sürümü: {CodeVersion}");
            sb.AppendLine($"Rapor zamanı (gerçek): {System.DateTime.Now:yyyy-MM-dd HH:mm:ss}");
            sb.AppendLine($"Unity {Application.unityVersion} · {SystemInfo.operatingSystem} · {Screen.width}x{Screen.height}");
            sb.AppendLine($"Kayıt yuvası: {SaveSystem.Slot + 1} · kayıt dosyası: {SaveSystem.SavePath}");
            H(sb, "ÖZET");
            sb.AppendLine($"Şirket: {CompanyProfile.Name} · zorluk: {Difficulty.Level}");
            sb.AppendLine($"Tarih: {clock.DateOf(clock.Day)} {clock.Hour:00}:{clock.Minute:00} · şirketin {clock.CompanyDay}. günü · mevsim {clock.Season}");
            sb.AppendLine($"Hız: {clock.SpeedMultiplier}× (etkin {clock.EffectiveSpeed}×) · duraklatıldı: {clock.Paused}");
            sb.AppendLine($"Kasa: {Ft(eco.money)} · serbest kasa: {Ft(eco.FreeCash)} · vergi borcu: {Ft(eco.taxDebt)}");
            sb.AppendLine($"İtibar: {CompanyProfile.Reputation:0.00} · açık bölge seviyesi: {CityMap.I.UnlockLevel} ({CityMap.DistrictNames[CityMap.I.UnlockLevel]})");
            sb.AppendLine($"Hava: {(WeatherSystem.I != null ? WeatherSystem.I.Current.ToString() : "-")}");
            int online = 0;
            foreach (var c in CourierManager.I.Couriers) if (c.IsOnline) online++;
            int contracted = 0, own = 0;
            foreach (var s in CityMap.I.Shops) { if (s.contracted) contracted++; if (s.own) own++; }
            sb.AppendLine($"Kurye: {CourierManager.I.Couriers.Count} (çevrimiçi {online}, sınır {UpgradeManager.I.CourierCap}) · sözleşmeli dükkan: {contracted}/{CityMap.I.Shops.Count}" +
                          (own > 0 ? " · kendi marketin açık" : ""));
        }

        // ------------------------------------------------------------------ otomatik kontroller

        void Checks(StringBuilder sb)
        {
            H(sb, "OTOMATİK KONTROLLER (şüpheli durumlar)");
            var warn = new List<string>();
            var eco = EconomyManager.I;
            var om = OrderManager.I;
            var hist = StatsHistory.I != null ? StatsHistory.I.Days : new List<DayRecord>();

            if (eco.money < 0) warn.Add($"Kasa eksi: {Ft(eco.money)}");
            if (eco.FreeCash < 0) warn.Add($"Serbest kasa eksi: {Ft(eco.FreeCash)} (kurye hakedişleri kasadan fazla)");
            if (eco.taxDebt > 0) warn.Add($"Vergi borcu var: {Ft(eco.taxDebt)}");

            // Son 7 gün
            int n = Mathf.Min(7, hist.Count);
            if (n > 0)
            {
                long net = 0; int del = 0, can = 0, lost = 0;
                for (int i = hist.Count - n; i < hist.Count; i++) { net += hist[i].net; del += hist[i].deliveries; can += hist[i].cancelled; lost += hist[i].lost; }
                float cancelRate = del + can > 0 ? can / (float)(del + can) : 0f;
                sb.AppendLine($"Son {n} gün: {del} teslimat, {can} iptal (%{cancelRate * 100f:0.0}), {lost} kaçan, net {Ft(net)} (günlük ort. {Ft(net / n)})");
                if (cancelRate > 0.05f) warn.Add($"İptal oranı yüksek: son {n} günde %{cancelRate * 100f:0.0} (gerçekte %1,5–3)");
                if (net < 0) warn.Add($"Son {n} gün toplam zarar: {Ft(net)}");
                if (lost > del * 0.3f) warn.Add($"Kaçan sipariş çok: {lost} (teslimatın %{lost * 100f / Mathf.Max(1, del):0}'i) — ücret pahalı ya da stok yok");
                // Gelir/gider sıçraması
                for (int i = Mathf.Max(1, hist.Count - 14); i < hist.Count; i++)
                    if (hist[i - 1].deliveries > 10 && hist[i].deliveries < hist[i - 1].deliveries * 0.4f)
                        warn.Add($"Teslimat ani düştü: {hist[i - 1].date} {hist[i - 1].deliveries} → {hist[i].date} {hist[i].deliveries}");
            }
            else warn.Add("Gün geçmişi boş (ilk gün sonu henüz olmadı ya da kayıt eski)");

            long fixedDaily = UpgradeManager.I.TotalDailyCost + (DarkStore.I != null && DarkStore.I.IsOpen ? DarkStore.I.DailyCost : 0);
            sb.AppendLine($"Sabit günlük gider: geliştirmeler {Ft(UpgradeManager.I.TotalDailyCost)}" +
                          (DarkStore.I != null && DarkStore.I.IsOpen ? $" + kendi marketin {Ft(DarkStore.I.DailyCost)}" : "") + $" = {Ft(fixedDaily)}");
            if (n > 0)
            {
                long avgIncome = 0;
                for (int i = hist.Count - n; i < hist.Count; i++) avgIncome += hist[i].income;
                avgIncome /= n;
                if (fixedDaily > avgIncome * 0.5f) warn.Add($"Sabit günlük gider ({Ft(fixedDaily)}) günlük gelirin yarısından fazla ({Ft(avgIncome)})");
            }

            // Aranan bekleyen sipariş: planlı olup saati gelmemiş ve kargo paketleri sayılmaz (onlar bilerek bekler)
            float simdi = GameClock.I.TotalMinutes;
            int aranan = 0;
            foreach (var o in om.Pending) if (!o.kargo && o.holdUntil <= simdi) aranan++;

            // Kuryeler
            foreach (var c in CourierManager.I.Couriers)
            {
                if (c.morale < 0.3f) warn.Add($"Kurye morali düşük: {c.courierName} ({c.morale:0.00})");
                if (c.fatigue > 0.85f) warn.Add($"Kurye çok yorgun: {c.courierName} ({c.fatigue:0.00})");
                if (c.hygiene < Courier.HygieneLimit) warn.Add($"Kurye çantası kirli: {c.courierName} ({c.hygiene:0.00})");
                if (c.IsOnline && c.State == CourierState.Bosta && c.OrderCount == 0 && aranan > 3)
                    warn.Add($"Bekleyen sipariş varken boşta kurye: {c.courierName} ({c.V.name}) — atama / kâr eşiği?");
            }
            if (CourierManager.I.Couriers.Count == 0) warn.Add("Hiç kurye yok");

            // Dükkanlar
            foreach (var s in CityMap.I.Shops)
            {
                if (!s.contracted || s.own) continue;
                if (s.satisfaction < 35f) warn.Add($"Dükkan memnuniyeti düşük: {s.Name} ({s.satisfaction:0})");
                if (!CityMap.I.IsUnlocked(s.tile)) warn.Add($"Sözleşmeli dükkan kilitli bölgede: {s.Name}");
            }

            // Siparişler
            float now = GameClock.I.TotalMinutes;
            foreach (var o in om.Pending)
            {
                if (o.kargo) continue;   // kargo: akşama kadar teslim, beklemesi normal
                float bas = Mathf.Max(o.createdAt, o.holdUntil);   // planlı: saati gelince aranmaya başlar
                if (now - bas > om.pendingTimeout * 0.8f) warn.Add($"Bekleyen sipariş iptale yakın: #{o.id} {o.shop.Name} ({now - bas:0} dk)");
            }
            foreach (var o in om.Active)
                if (now - o.createdAt > 150f) warn.Add($"Sipariş çok uzun süredir yolda: #{o.id} {o.shop.Name} ({now - o.createdAt:0} dk, durum {o.status})");

            if (warn.Count == 0) sb.AppendLine("Şüpheli bir durum bulunmadı.");
            foreach (var w in warn) sb.AppendLine(" ! " + w);
        }

        // ------------------------------------------------------------------ ekonomi

        void Economy(StringBuilder sb)
        {
            H(sb, "EKONOMİ");
            var eco = EconomyManager.I;
            Period(sb, "Bu yıl", eco.Year);
            Period(sb, "Bugün", eco.Today);
            if (eco.Yesterday != null) Period(sb, "Dün", eco.Yesterday);
            sb.AppendLine();
            sb.AppendLine($"Kurye bakiyeleri toplamı: {Ft(eco.TotalCourierBalances)} · bekleyen hakediş: {Ft(eco.TotalPendingPayouts)} · kuryelerdeki nakit: {Ft(eco.TotalCashHeld)}");
            sb.AppendLine("Son hesap hareketleri:");
            for (int i = 0; i < Mathf.Min(40, eco.Ledger.Count); i++) sb.AppendLine("   " + eco.Ledger[i]);
        }

        static void Period(StringBuilder sb, string name, PeriodStats p)
        {
            if (p == null) return;
            sb.AppendLine($"[{name}] teslimat {p.deliveries} · gelir {Ft(p.Income)} (komisyon {Ft(p.commission)}, ücret {Ft(p.fees)}, diğer {Ft(p.otherIncome)})");
            sb.AppendLine($"   kurye ödemesi {Ft(p.courierPay)} · boost {Ft(p.boosts)} · ödüller {Ft(p.rewards)} · cezalar {Ft(p.penalties)} · nakit sipariş {p.cashOrders}");
            var parts = new List<string>();
            for (int i = 0; i < p.byCategory.Length && i < PeriodStats.CategoryNames.Length; i++)
                if (p.byCategory[i] != 0) parts.Add($"{PeriodStats.CategoryNames[i]} {Ft(p.byCategory[i])}");
            if (parts.Count > 0) sb.AppendLine("   giderler: " + string.Join(" · ", parts));
        }

        // ------------------------------------------------------------------ geçmiş

        void History(StringBuilder sb)
        {
            H(sb, "GÜNLÜK GEÇMİŞ (her gün sonu)");
            var hist = StatsHistory.I != null ? StatsHistory.I.Days : null;
            if (hist == null || hist.Count == 0) { sb.AppendLine("(boş)"); return; }
            sb.AppendLine(Fields(hist[0], true));
            foreach (var d in hist) sb.AppendLine(Fields(d, false));
        }

        // ------------------------------------------------------------------ kuryeler

        void Couriers(StringBuilder sb)
        {
            H(sb, "KURYELER");
            foreach (var c in CourierManager.I.Couriers)
            {
                sb.AppendLine($"- {c.courierName} · {c.V.name} · durum {c.State} · elinde {c.OrderCount} sipariş · çevrimiçi {c.IsOnline}");
                sb.AppendLine("  " + Fields(c, false, true));
            }
            sb.AppendLine($"Başvurular: {CourierManager.I.Applications.Count}");
        }

        // ------------------------------------------------------------------ dükkanlar

        void Shops(StringBuilder sb)
        {
            H(sb, "DÜKKANLAR");
            foreach (var s in CityMap.I.Shops)
            {
                sb.AppendLine($"- {s.Name} · bölge {CityMap.RegionOf(s.tile)} {(CityMap.I.IsUnlocked(s.tile) ? "açık" : "KİLİTLİ")} · " +
                              $"{(s.own ? "SENİN" : s.exclusive ? "münhasır" : s.contracted ? "sözleşmeli" : "sözleşmesiz")} · " +
                              $"{ShopHours.StatusText(s.def)} ({ShopHours.HoursText(s.def)}) · ağırlık {s.def.weight:0.00} · komisyon %{s.Commission * 100f:0.#}");
                sb.AppendLine("  " + Fields(s, false, true));
            }
        }

        // ------------------------------------------------------------------ siparişler

        void Orders(StringBuilder sb)
        {
            H(sb, "SİPARİŞLER (şu an)");
            var om = OrderManager.I;
            float now = GameClock.I.TotalMinutes;
            sb.AppendLine($"Bekleyen {om.Pending.Count} · yolda {om.Active.Count} · bugün iptal {om.cancelledToday} (gecikme {om.cancelledDelayToday}), dükkan iptali {om.cancelledShopToday}, müşteri vazgeçti {om.cancelledCustomerToday}, kaçan {om.lostToday} · otomatik atama {om.autoAssign}");
            var hours = new List<string>();
            for (int h = 0; h < 24; h++) if (om.cancelledByHour[h] > 0) hours.Add($"{h:00}:00={om.cancelledByHour[h]}");
            if (hours.Count > 0) sb.AppendLine("Bugünkü iptaller saat saat: " + string.Join(", ", hours));
            foreach (var o in om.Pending)
                sb.AppendLine($"  bekliyor #{o.id} {o.shop.Name} · {now - o.createdAt:0} dk · {GameData.KmText(o.distance)} · gelir {Ft(o.CompanyIncome)} · red {o.priceDeclines}/{o.rejectedBy.Count}" +
                              (o.holdUntil > now ? $" · planlı, {o.holdUntil - now:0} dk sonra aranacak" : o.planli ? " · planlı" : "") +
                              (o.kargo ? " · kargo" : "") + (o.ekspres ? " · ekspres" : "") + (o.abone ? " · abone" : ""));
            foreach (var o in om.Active)
                sb.AppendLine($"  yolda #{o.id} {o.shop.Name} · {o.status} · {now - o.createdAt:0} dk · kurye {(o.courier != null ? o.courier.courierName : "-")}");
        }

        // ------------------------------------------------------------------ diğer sistemler

        void Systems(StringBuilder sb)
        {
            H(sb, "GELİŞTİRMELER VE DİĞER SİSTEMLER");
            var um = UpgradeManager.I;
            foreach (UpgradeKind t in System.Enum.GetValues(typeof(UpgradeKind)))
                sb.AppendLine($"  {t}: seviye {um.Level(t)}");
            sb.AppendLine($"  Toplam günlük geliştirme gideri: {Ft(um.TotalDailyCost)}");

            if (GoalManager.I != null)
            {
                sb.AppendLine($"Haftalık hedefler (tamamlanan toplam {GoalManager.I.completedTotal}):");
                foreach (var g in GoalManager.I.Goals) sb.AppendLine($"  {(g.done ? "[x]" : "[ ]")} {g.Title} · {g.ProgressText} · ödül {Ft(g.reward)}");
            }
            if (DarkStore.I != null && DarkStore.I.IsOpen)
            {
                var ds = DarkStore.I;
                sb.AppendLine($"Kendi marketin: boyut {ds.size} · stok {Ft(ds.TotalStock)}/{Ft(ds.Capacity)} · günlük gider {Ft(ds.DailyCost)} · " +
                              $"toplam {ds.ordersTotal} sipariş, satış {Ft(ds.salesTotal)}, brüt kâr {Ft(ds.profitTotal)}, bozulan {Ft(ds.spoiledTotal)}, kaçan {ds.lostTotal}");
            }
            if (CityEvents.I != null)
            {
                sb.AppendLine("Şehir etkinlikleri:");
                foreach (var e in CityEvents.I.Events) sb.AppendLine($"  {e.day}. gün {e.TimeText} {e.title} (talep ×{e.demand:0.00}, yemek ×{e.food:0.00}, market ×{e.market:0.00})");
            }
            if (RivalCompany.I != null) sb.AppendLine("Rakip: " + Fields(RivalCompany.I, false, true));
            if (RivalCompany.I != null)
            {
                var rv = RivalCompany.I;
                sb.AppendLine("Rakip özeti: " + rv.ReportLine);
                foreach (var r in rv.Rakipler)
                    sb.AppendLine($"  {r.ad}: saldırganlık {r.aggression:0.00} · kalite {r.quality:0.00} · yatırım turu {r.fundingRounds} · kasa {GameData.Ft(r.money)} · " +
                                  $"reklam {r.marketingDays} gün · hizmet {r.avgMinutes:0.0} dk / %{r.lateRate * 100f:0} geç → ×{r.Service:0.00} · iş yükü {r.load:0.00}");
                sb.AppendLine($"  fiyat savaşı {rv.priceWarDays} gün (bölge {rv.warDistrict}, ×{rv.warFactor:0.00}, açan {rv.warOwner}) · " +
                              $"hizmet: sen {rv.myAvgMinutes:0.0} dk / %{rv.myLateRate * 100f:0} geç → ×{rv.MyService:0.00} · talep ×{rv.ServiceDemandFactor:0.00}");
                if (rv.shareHistory.Count > 0)
                {
                    var hs = new System.Text.StringBuilder("  haftalık pazar payın:");
                    foreach (var v in rv.shareHistory) hs.Append($" %{v * 100f:0}");
                    sb.AppendLine(hs.ToString());
                }
            }
            if (CrisisManager.I != null) sb.AppendLine("Krizler:\n  " + CrisisManager.I.StatusText.Replace("\n", "\n  "));
            sb.AppendLine($"Yıl sonu vergisi (tahmini, kademeli): {GameData.Ft(EconomyManager.ProgressiveTax(System.Math.Max(0L, EconomyManager.I.Year.Profit)))}");
            if (SupportManager.I != null) sb.AppendLine("Destek: " + Fields(SupportManager.I, false, true));
            if (CampaignManager.I != null) sb.AppendLine("Kampanya: " + Fields(CampaignManager.I, false, true));
        }

        void TelemetrySection(StringBuilder sb)
        {
            H(sb, "SAYAÇLAR (bu güncellemeden sonra oynanan süre için)");
            if (Telemetry.Counts.Count == 0) { sb.AppendLine("(henüz sayaç yok)"); return; }
            var keys = new List<string>(Telemetry.Counts.Keys);
            keys.Sort(System.StringComparer.Ordinal);
            foreach (var k in keys) sb.AppendLine($"  {k}: {Telemetry.Counts[k]}");
        }

        void FeedSection(StringBuilder sb)
        {
            H(sb, "BİLDİRİMLER (en eski üstte)");
            if (Telemetry.Log.Count > 0) foreach (var l in Telemetry.Log) sb.AppendLine("  " + l);
            else
            {
                var feed = EventManager.I.Feed;
                for (int i = feed.Count - 1; i >= 0; i--) sb.AppendLine("  " + feed[i]);
            }
        }

        void RawSave(StringBuilder sb)
        {
            H(sb, "KAYDIN TAMAMI (JSON)");
            var d = SaveSystem.I != null ? SaveSystem.I.CaptureForDebug() : null;
            sb.AppendLine(d != null ? JsonUtility.ToJson(d, true) : "(kayıt alınamadı)");
        }

        // ------------------------------------------------------------------ yansıma ile alan dökümü

        /// <summary>Nesnenin basit (sayı, metin, bool, enum) public alanlarını "ad=değer" olarak yazar.</summary>
        static string Fields(object o, bool header, bool named = false)
        {
            if (o == null) return "";
            var parts = new List<string>();
            foreach (var f in o.GetType().GetFields(BindingFlags.Public | BindingFlags.Instance))
            {
                var t = f.FieldType;
                if (!(t.IsPrimitive || t.IsEnum || t == typeof(string))) continue;
                if (header) { parts.Add(f.Name); continue; }
                object v;
                try { v = f.GetValue(o); } catch { continue; }
                string s = v is float fl ? fl.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture) : v?.ToString() ?? "";
                parts.Add(named ? $"{f.Name}={s}" : s);
            }
            return string.Join(named ? " · " : ";", parts);
        }
    }
}
