using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>Oyun açıkken (Play) hızlı deneme komutları. Sadece editörde; oyuna girmez.</summary>
    public static class GelistiriciAraclari
    {
        /// <summary>u144: binaların disk önbelleğini siler (sonraki açılışta modeller yeniden hesaplanır ve yazılır).</summary>
        [MenuItem("Kurye Tycoon/Atölye önbelleğini sil")]
        static void AtolyeOnbellegiSil()
        {
            int n = AtolyeOnbellek.Sil();
            Debug.Log($"Kurye Tycoon · atölye önbelleği silindi ({n} dosya): {Application.persistentDataPath}/atolye_onbellek");
        }

        [MenuItem("Kurye Tycoon/Deneme: Kuruluş borcunu bitir (fatura testi)")]
        static void BorcuBitir()
        {
            if (!Application.isPlaying || Faturalar.I == null || !Faturalar.Etkin)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve Klasik bir oyun başlat (faturalar yalnız Klasik oyunda).", "Tamam");
                return;
            }
            Faturalar.I.DenemeBorcuBitir();
            Debug.Log("Kurye Tycoon: kuruluş borcu bitti sayıldı; haftalık işletme faturası ve aylık vergi aşaması başladı.");
        }

        [MenuItem("Kurye Tycoon/Deneme: İflas et (iflas akışı testi)")]
        static void IflasEt()
        {
            if (!Application.isPlaying || GameBootstrap.I == null || !GameBootstrap.I.Started || TestModu.Aktif)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat (test modunda değil). Bu kaydın yuvası silinir.", "Tamam");
                return;
            }
            if (!EditorUtility.DisplayDialog("Kurye Tycoon", $"Şirket iflas ettirilsin mi? {SaveSystem.Slot + 1}. yuvadaki kayıt silinir; tecrübe puanı yazılır.", "İflas et", "Vazgeç"))
                return;
            IflasAkisi.Baslat("deneme: geliştirici menüsünden iflas");
        }

        [MenuItem("Kurye Tycoon/Deneme: Tecrübe puanı ekle (+200, bu yuva)")]
        static void TecrubeEkle()
        {
            if (!Application.isPlaying)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas (kayıtlar ekranı da olur). Puan açık yuvanın tecrübesine eklenir.", "Tamam");
                return;
            }
            Tecrube.Veri.puan += 200;
            Tecrube.Veri.toplamPuan += 200;
            Tecrube.Kaydet();
            Debug.Log($"Kurye Tycoon: {Tecrube.Yuva + 1}. yuvanın tecrübesine 200 puan eklendi (harcanabilir {Tecrube.Veri.puan}).");
        }

        [MenuItem("Kurye Tycoon/Deneme: Kasayı eksiye düşür (kasa krizi testi)")]
        static void KasaKrizi()
        {
            if (!Application.isPlaying || GameBootstrap.I == null || !GameBootstrap.I.Started || EconomyManager.I == null)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat.", "Tamam");
                return;
            }
            var e = EconomyManager.I;
            e.money = e.bankruptcyLimit - 400000;   // sınırın 1 000 € altı: gece kontrolünde kasa krizi başlar
            Debug.Log($"Kurye Tycoon: kasa {GameData.Ft(e.money)} yapıldı; gece kasa krizi kartı gelir, toparlanmazsa {e.graceDays} gün sonra iflas.");
        }

        [MenuItem("Kurye Tycoon/Deneme: Bütün kuryeleri arabaya bindir")]
        static void HepsiArabali()
        {
            if (!Application.isPlaying || CourierManager.I == null)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat.", "Tamam");
                return;
            }
            int n = 0;
            foreach (var c in CourierManager.I.Couriers)
            {
                c.ownedVehicles.Add(VehicleKind.Araba);
                c.vehicle = VehicleKind.Araba;
                c.RebuildModel();
                n++;
            }
            Debug.Log($"Kurye Tycoon: {n} kurye arabaya bindirildi (araç modeli: {(CharacterVisuals.CarAvailable ? "var" : "YOK")}).");
        }

        [MenuItem("Kurye Tycoon/Deneme: Bütün kuryeleri bisiklete bindir")]
        static void HepsiBisikletli()
        {
            if (!Application.isPlaying || CourierManager.I == null)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat.", "Tamam");
                return;
            }
            int n = 0;
            foreach (var c in CourierManager.I.Couriers)
            {
                c.ownedVehicles.Add(VehicleKind.Bisiklet);
                c.vehicle = VehicleKind.Bisiklet;
                c.RebuildModel();
                n++;
            }
            Debug.Log($"Kurye Tycoon: {n} kurye bisiklete bindirildi (kese modeli: {(KeseGorsel.Var ? "var" : "YOK")}).");
        }

        [MenuItem("Kurye Tycoon/Deneme: Keseleri say (konsola yazar)")]
        static void KeseleriSay()
        {
            if (!Application.isPlaying || CourierManager.I == null) return;
            int tasiyan = 0, bekleyen = 0, kese = 0, hazirlik = 0;
            foreach (var c in CourierManager.I.Couriers)
            {
                if (c.CarryingList.Count > 0 && !c.ArabaModeli) tasiyan++;
                if (c.State == CourierState.Bekliyor) bekleyen++;
            }
#if UNITY_6000_4_OR_NEWER
            var hepsi = Object.FindObjectsByType<Transform>();
#else
            var hepsi = Object.FindObjectsByType<Transform>(FindObjectsSortMode.None);
#endif
            foreach (var go in hepsi)
            {
                if (go.name.StartsWith("Kese_") && go.gameObject.activeInHierarchy) kese++;
                if (go.name.StartsWith("Paket hazırlığı") && go.gameObject.activeInHierarchy) hazirlik++;
            }
            Debug.Log($"Kurye Tycoon: elinde paket olan (arabasız) {tasiyan} kurye, dükkanda bekleyen {bekleyen}, " +
                      $"görünen kese {kese}, dükkan önünde hazırlık {hazirlik} (yakınlaşınca görünür).");
        }

        [MenuItem("Kurye Tycoon/Deneme: Araç kapılarını açık tut (aç-kapa)")]
        static void KapilariAcikTut()
        {
            AracAnimasyon.AcikTut = !AracAnimasyon.AcikTut;
            Debug.Log("Kurye Tycoon: araç kapıları " + (AracAnimasyon.AcikTut ? "açık tutuluyor" : "normal"));
        }

        // Mevsim denemesi (u76): şehrin ve kırın mevsim rengi bu mevsime geçer (birkaç saniye içinde); kayda girmez
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/İlkbahar")] static void MevsimIlkbahar() => Mevsim(KirDurum.Taze);
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/Yaz")] static void MevsimYaz() => Mevsim(KirDurum.Yaz);
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/Yaz sonu (kurak)")] static void MevsimKurak() => Mevsim(KirDurum.Kurak);
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/Sonbahar")] static void MevsimSonbahar() => Mevsim(KirDurum.Sonbahar);
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/Kış")] static void MevsimKis() => Mevsim(KirDurum.Kis);
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/Takvime göre")] static void MevsimTakvim() => Mevsim(-1);

        // Görünüm denemesi (u78): havayı güneşliye, saati öğlene ya da akşamüstüne çeker (oyun açıkken; kayıt bir sonraki
        // otomatik kayıtta bu hâliyle yazılır)
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Güneşli")]
        static void HavaGunesli()
        {
            if (WeatherSystem.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            WeatherSystem.I.Restore(WeatherKind.Gunesli);
            Debug.Log("Kurye Tycoon: hava güneşli (deneme)");
        }
        // u112: HUD v2 bildirim kartlarını denemek için her türden bir örnek (gerçek bildirim akışından geçer; oyuna etkisi yok)
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/İptal")] static void BilIptal() => Bildir("#255 (Burger Queen) kurye bulunamadığı için iptal oldu. İtibar düştü. (Son bir saatte 4 iptal daha: Kayıtlar'a bak.)");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Dikkat (kaza)")] static void BilKaza() => Bildir("Lucas Walker küçük bir kaza geçirdi: motosiklet 2 saat serviste.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Para (ceza)")] static void BilCeza() => Bildir("Hız cezası: 45,00 € kasadan düştü.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Kurye ayrıldı")] static void BilAyrildi() => Bildir("Mia Chen istifa etti ve ekipten ayrıldı.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Rakip")] static void BilRakip() => Bildir("Rakip TurboDrop Downtown'da fiyat savaşı başlattı.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Kilometre taşı")] static void BilKupa() => Bildir("Kilometre taşı: 100. teslimat! Ödül +250,00 €");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Yeni kurye")] static void BilKurye() => Bildir("Noah Smith ekibe katıldı (bisiklet).");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Sözleşme")] static void BilSozlesme() => Bildir("Kebab King ile sözleşme imzalandı.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Boost")] static void BilBoost() => Bildir("Boost başladı: 11:30–13:30 siparişler %20 fazla.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Hava")] static void BilHava() => Bildir("Hava değişti: Yağmurlu · siparişler %35 artar · kurye hava bonusu +0,50 € · hava boostu %10");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/İpucu")] static void BilIpucu() => Bildir("İpucu: Yoğun saatlerde fazladan kurye çevrimiçi tutmak iptalleri azaltır.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Şehir")] static void BilSehir() => Bildir("Şehir etkinliği: Cumartesi stadyumda maç var, akşam siparişler artar.");
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Mesaj")] static void BilMesaj() => Bildir("Mesaj — Lucas: Yağmur çok kötü, biraz yavaş gidiyorum.");

        static void Bildir(string s)
        {
            if (EventManager.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            EventManager.I.Notify(s);
        }

        // u110: her hava türü (HUD v2'deki hava simgesini denemek için)
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Sıcak")] static void HavaSicak() => Hava(WeatherKind.Sicak);
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Bulutlu")] static void HavaBulutlu() => Hava(WeatherKind.Bulutlu);
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Yağmurlu")] static void HavaYagmurlu() => Hava(WeatherKind.Yagmurlu);
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Soğuk")] static void HavaSoguk() => Hava(WeatherKind.Soguk);
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Karlı")] static void HavaKarli() => Hava(WeatherKind.Karli);
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Fırtına")] static void HavaFirtina() => Hava(WeatherKind.Firtina);

        // u138: birleşik malzemelerin kar ve gece görünümünü denemek için (görüntü; kayıt bir sonraki otomatik kayıtta bu hâliyle yazılır)
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Tam kar (kar yağışı + kar örtüsü en çok)")]
        static void TamKar()
        {
            if (WeatherSystem.I == null || CityMap.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            WeatherSystem.I.Restore(WeatherKind.Karli);
            CityMap.I.SetSnowCover(0.55f);
            Debug.Log("Kurye Tycoon: tam kar (deneme)");
        }
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Saat 22:00 (gece)")] static void Saat22() => Saat(22f);

        // u151: sanal binaların bölge açılınca boyanmasını ve şehir yeniden kurulunca görünmesini denemek için
        // (bu yuvanın kaydına bir sonraki otomatik kayıtta yazılır)
        [MenuItem("Kurye Tycoon/Deneme: Şehir/Sonraki bölgeyi aç (bedelsiz, bu yuva)")]
        static void SonrakiBolge()
        {
            if (CityMap.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            CityMap.I.RestoreUnlockLevel(CityMap.I.UnlockLevel + 1);
            Debug.Log("Kurye Tycoon: bölge seviyesi " + CityMap.I.UnlockLevel + " (deneme)");
        }
        [MenuItem("Kurye Tycoon/Deneme: Şehir/DarkStore aç (kasadan öder, bu yuva)")]
        static void DarkStoreAc()
        {
            if (DarkStore.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            if (DarkStore.I.IsOpen) { Debug.Log("Kurye Tycoon: DarkStore zaten açık (deneme)"); return; }
            var sw = System.Diagnostics.Stopwatch.StartNew();
            bool ok = DarkStore.I.Open();
            Debug.Log($"Kurye Tycoon: DarkStore aç (deneme): {(ok ? "açıldı" : "açılamadı " + DarkStore.I.LockReason)}, {sw.Elapsed.TotalMilliseconds:0} ms");
        }
        [MenuItem("Kurye Tycoon/Deneme: Şehir/Şimdi kaydet (bu yuva)")]
        static void SimdiKaydet()
        {
            if (SaveSystem.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            Debug.Log("Kurye Tycoon: kaydet (deneme): " + (SaveSystem.I.Save(false) ? "kaydedildi" : "kaydedilemedi"));
        }
        [MenuItem("Kurye Tycoon/Deneme: Şehir/Şehri yeniden kur (ayar değişmiş gibi)")]
        static void SehriYenidenKur()
        {
            if (City3D.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            City3D.I.PerdeliYenidenKur();   // u153: ayarlardaki gibi yükleme ekranının arkasında
            Debug.Log("Kurye Tycoon: şehir yeniden kuruluyor (deneme)");
        }

        static void Hava(WeatherKind k)
        {
            if (WeatherSystem.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            WeatherSystem.I.Restore(k);
            Debug.Log("Kurye Tycoon: hava " + WeatherSystem.Ad(k) + " (deneme)");
        }

        // u110: HUD v2 durum paneli denemesi (yalnız görüntü; oyunun hesabı ve kayıt değişmez)
        [MenuItem("Kurye Tycoon/Deneme: HUD/Kâr eksi göster")] static void KarEksi() { GameUI.DenemeKarIsareti = -1; Debug.Log("Kurye Tycoon: kâr simgesi eksi (deneme)"); }
        [MenuItem("Kurye Tycoon/Deneme: HUD/Kâr artı göster")] static void KarArti() { GameUI.DenemeKarIsareti = 1; Debug.Log("Kurye Tycoon: kâr simgesi artı (deneme)"); }
        [MenuItem("Kurye Tycoon/Deneme: HUD/Pazar payı yüzde 15")] static void Pay15() => Pay(0.15f);
        [MenuItem("Kurye Tycoon/Deneme: HUD/Pazar payı yüzde 50")] static void Pay50() => Pay(0.50f);
        [MenuItem("Kurye Tycoon/Deneme: HUD/Pazar payı yüzde 85")] static void Pay85() => Pay(0.85f);
        [MenuItem("Kurye Tycoon/Deneme: HUD/İtibar düşüş oku göster")] static void ItibarDusus() { GameUI.DenemeItibarOk = -1; Debug.Log("Kurye Tycoon: itibar oku aşağı (deneme)"); }
        [MenuItem("Kurye Tycoon/Deneme: HUD/İtibar artış oku göster")] static void ItibarArtis() { GameUI.DenemeItibarOk = 1; Debug.Log("Kurye Tycoon: itibar oku yukarı (deneme)"); }
        [MenuItem("Kurye Tycoon/Deneme: HUD/Gerçek değerlere dön")]
        static void HudGercek() { GameUI.DenemeKarIsareti = 0; GameUI.DenemePazarPayi = -1f; GameUI.DenemeItibarOk = 0; Debug.Log("Kurye Tycoon: HUD gerçek değerler"); }
        static void Pay(float p) { GameUI.DenemePazarPayi = p; Debug.Log("Kurye Tycoon: pazar payı pastası %" + (p * 100f).ToString("0") + " (deneme)"); }

        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Saat 11:00")] static void Saat11() => Saat(11f);
        [MenuItem("Kurye Tycoon/Deneme: Hava ve saat/Saat 16:30")] static void Saat1630() => Saat(16.5f);

        static void Saat(float saat)
        {
            var c = GameClock.I;
            if (c == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            float gun = Mathf.Floor(c.TotalMinutes / 1440f) * 1440f;
            c.RestoreTime(gun + saat * 60f, c.StartDay);
            Debug.Log("Kurye Tycoon: saat " + saat.ToString("0.0") + " (deneme)");
        }

        // u138: "Otomatik atama açıldı" kartının görünümünü denemek için (kartın "aç" seçeneği otomatik atamayı açar)
        [MenuItem("Kurye Tycoon/Deneme: Bildirim/Otomatik atama açıldı kartı")]
        static void OtoAtamaKarti()
        {
            if (OrderManager.I == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            OrderManager.I.OtoAtamaKarti();
        }

        // u138: birleşik bitki malzemeleri (mevsim rengi gölgelendiricide) şehirde gerçekten kullanılıyor mu
        [MenuItem("Kurye Tycoon/Deneme: Mevsim/Birleşik bitki malzemelerini say (Console)")]
        static void BitkiSay()
        {
            if (City3D.I == null || City3D.I.Root == null) { Debug.LogWarning("Kurye Tycoon: oyun açık değil."); return; }
            var say = new System.Collections.Generic.Dictionary<string, int>();
            var ornek = new System.Collections.Generic.Dictionary<string, Material>();
            foreach (var r in City3D.I.Root.GetComponentsInChildren<Renderer>(true))
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null || !m.name.Contains("_Kose_")) continue;
                    string k = m.name + (m.HasProperty("_KoseMevsim") ? " mevsim=" + m.GetFloat("_KoseMevsim") : " (özellik yok)");
                    say.TryGetValue(k, out int c); say[k] = c + 1; ornek[k] = m;
                }
            var sb = new System.Text.StringBuilder("Kurye Tycoon · birleşik malzemeler (renderer sayısı): ");
            foreach (var kv in say) sb.Append(kv.Key).Append(' ').Append(kv.Value).Append(" | ");
            sb.Append(" _KuryeMevsimW=").Append(Shader.GetGlobalVector("_KuryeMevsimW")).Append(" kış=").Append(Shader.GetGlobalFloat("_KuryeMevsimKis"));
            Debug.Log(sb.ToString());
        }

        static void Mevsim(int durum)
        {
            KirDurum.Zorla = durum;
            Debug.Log("Kurye Tycoon: mevsim " + (durum < 0 ? "takvime göre" : KirDurum.Adlar[durum] + " (deneme)"));
        }

        [MenuItem("Kurye Tycoon/Deneme: Kasaya 1 milyon € ekle (P tuşu)")]
        static void ParaEkle()
        {
            if (!Application.isPlaying || EconomyManager.I == null || GameBootstrap.I == null || !GameBootstrap.I.Started)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat.", "Tamam");
                return;
            }
            EconomyManager.I.AddSermaye(DebugReport.DebugPara, "Debug: menü");
            Telemetry.Add("Debug: P ile para");
            EventManager.I.Notify($"Debug: kasaya {GameData.Ft(DebugReport.DebugPara)} eklendi (menü).");
            Debug.Log($"Kurye Tycoon: kasaya {GameData.Ft(DebugReport.DebugPara)} eklendi.");
        }

        [MenuItem("Kurye Tycoon/Deneme: Yazı tura animasyonu (para değişmez)")]
        static void YaziTuraDene()
        {
            if (!Application.isPlaying || Faturalar.YaziTuraGoster == null)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat.", "Tamam");
                return;
            }
            bool yazi = Random.value < 0.5f;
            Faturalar.YaziTuraGoster(yazi, 100000, () => Debug.Log("Kurye Tycoon: yazı tura denemesi bitti (" + (yazi ? "yazı" : "tura") + ")."));
        }

        [MenuItem("Kurye Tycoon/Deneme: Kutlama ve fatura damgası (u175)")]
        static void KutlamaDene()
        {
            if (!Application.isPlaying || OyunHissi.KutlaGoster == null)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat (HUD v2 görünümü).", "Tamam");
                return;
            }
            OyunHissi.DamgaGoster?.Invoke(OyunHissi.DamgaTur.Odendi, "Deneme faturası", "1 225 €");
            OyunHissi.KutlaGoster("Chloe artık Usta!", "Kolay kolay bırakmaz (bırakma ihtimali −%25).", "kurye");
            OyunHissi.KutlaGoster("East Side açıldı!", "Yeni dükkanlarla sözleşme yapabilirsin.", "isletme");
        }

        [MenuItem("Kurye Tycoon/Deneme: Albümde sıradaki kartı aç (u184)")]
        static void AlbumDene()
        {
            if (!Application.isPlaying || GameBootstrap.I == null || !GameBootstrap.I.Started)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve bir oyun başlat. Kart kalıcıdır (bu yuvanın tecrübe dosyası); hepsi açıksa menü hepsini kapatır.", "Tamam");
                return;
            }
            Debug.Log("Kurye Tycoon: albüm kartı: " + UstalikAlbumu.DenemeSiradaki());
        }

        [MenuItem("Kurye Tycoon/Deneme: Büyük Denetim'i şimdi getir (u184)")]
        static void DenetimDene()
        {
            if (!Application.isPlaying || Faturalar.I == null || !Faturalar.Etkin)
            {
                EditorUtility.DisplayDialog("Kurye Tycoon", "Önce Play'e bas ve Klasik bir oyun başlat (faturalar yalnız Klasik oyunda). Borç bitmemişse önce bitirilir.", "Tamam");
                return;
            }
            Faturalar.I.DenemeDenetim();
            Debug.Log("Kurye Tycoon: Büyük Denetim kesildi: " + GameData.Ft(Faturalar.DenetimTutari()) + " (şu anki hesapla).");
        }
    }
}
