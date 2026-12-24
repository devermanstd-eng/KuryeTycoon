using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehrin havası: bütün yoğunlukların TEK kaynağı. Hava türü, olasılıkları ve oyuna etkisi WeatherSystem'de (değişmedi);
    /// WeatherFx türü yumuşak yoğunluklara çevirir, bu sınıf onlardan görünümün ayrıntısını türetir ve hem ortak gölgelendirici
    /// değerlerini (_HH_..., HedefHava.hlsl) hem de C# tarafının (havadaki modeller: HavaVfx; farlar, lambalar, sesler) okuduğu
    /// özellikleri yazar.
    ///  • Aynı türün şiddeti oyun saatinden hesaplanan yavaş bir gürültüyle değişir (yağmur: çisenti ↔ sağanak, kar: hafif ↔ tipi);
    ///    rastgele çekiliş yok, UnityEngine.Random'a dokunulmaz, kayda bir şey yazılmaz.
    ///  • Birikenler (su birikintisi, kırağı, kıyı buzu, dolu, erime) oyun dakikasıyla değişir: oyun hızında tutarlı, duraklayınca durur.
    ///  • "Hava efektleri" ayarı kapalıysa bütün yoğunluklar 0'dır; yalnız günün ışığı kalır.
    ///  • Hedef şehir kapalıysa Acik = false: eski sistem (Hava3D, WeatherFx ekran efektleri) olduğu gibi çalışır.
    /// </summary>
    public static class HedefHava
    {
        // ---------------------------------------------------------------- ortak sözleşme (HavaVfx bunları okur; hepsi 0-1)

        /// <summary>Hedef şehir kurulu ve hava yeni sistemle çiziliyor.</summary>
        public static bool Acik { get; private set; }
        /// <summary>Oyun durdu: yağış ve hareket donar.</summary>
        public static bool Duraklat { get; private set; }
        /// <summary>Görüntü hızının çarpanı: oyun hızının karekökü, 1-3 (duraklatmada da 1; durmayı <see cref="Duraklat"/> söyler).</summary>
        public static float Hiz { get; private set; } = 1f;

        /// <summary>Yağmurun toplam gücü: çisentide ~0,2, sağanakta ~0,85, fırtınada 1.</summary>
        public static float Yagmur { get; private set; }
        /// <summary>Yağmurun ne kadarı çisenti (ince, kısa, seyrek damla). Sağanak ve fırtınada 0.</summary>
        public static float Cisenti { get; private set; }
        /// <summary>Kar yağışının gücü: hafif ~0,3, yoğun 1.</summary>
        public static float Kar { get; private set; }
        /// <summary>Tipi: yoğun karda savrulma ve görüşün kapanması.</summary>
        public static float Tipi { get; private set; }
        /// <summary>Fırtınanın kısa dolu anı.</summary>
        public static float Dolu { get; private set; }
        public static float Sis { get; private set; }
        public static float Firtina { get; private set; }
        public static float Ruzgar { get; private set; }
        public static float Sicak { get; private set; }
        public static float Soguk { get; private set; }
        public static float Kiragi { get; private set; }
        /// <summary>Göğün ne kadarı bulutlu: güneşlide ~0,18, bulutluda ~0,75, yağmurda ~0,95.</summary>
        public static float Bulut { get; private set; }
        /// <summary>Bulutların koyuluğu (yağmur bulutu 0,6, fırtına 1).</summary>
        public static float KoyuBulut { get; private set; }
        public static float Islaklik { get; private set; }
        /// <summary>Kar eriyor (saçak damlası, sulu kar). Kar yoksa 0.</summary>
        public static float Erime { get; private set; }
        public static float Gokkusagi { get; private set; }
        public static float YaprakDokum { get; private set; }
        public static float CicekYaprak { get; private set; }
        /// <summary>Şimşeğin o anki parlaması.</summary>
        public static float Simsek { get; private set; }
        /// <summary>Rüzgârın estiği yön (dünya düzlemi XY, birim).</summary>
        public static Vector2 RuzgarYon { get; private set; } = new Vector2(0.94f, 0.34f);
        /// <summary>Son şimşeğin yere değdiği nokta (dünya; −Z yukarı).</summary>
        public static Vector3 SimsekYeri { get; private set; }
        /// <summary>Renkler sRGB (Color): saate ve havaya göre.</summary>
        public static Color GokRengi { get; private set; } = new Color(0.56f, 0.74f, 0.90f);
        public static Color BulutAcik { get; private set; } = Color.white;
        public static Color BulutKoyu { get; private set; } = new Color(0.74f, 0.73f, 0.86f);

        // ---------------------------------------------------------------- ek değerler (yerdeki izler, ışık, trafik, ses)

        /// <summary>Kar örtüsü 0-1 (CityMap.KarOrtusu / 0,5).</summary>
        public static float KarOrtusu { get; private set; }
        /// <summary>Su birikintilerinin doluluğu: yağmurda büyür, ıslaklıktan geç kurur.</summary>
        public static float Birikinti { get; private set; }
        /// <summary>Yağış bitti, yer kuruyor (tekerlek izi önce kurur, kuruma lekeli).</summary>
        public static float Kuruma { get; private set; }
        /// <summary>Nehir kenarındaki ince buz.</summary>
        public static float Buz { get; private set; }
        /// <summary>Yerdeki yaprak birikintisi.</summary>
        public static float YerYaprak { get; private set; }
        /// <summary>Yerde duran dolu taneleri.</summary>
        public static float YerDolu { get; private set; }
        /// <summary>Gölgelerin silinmesi: 0 güneşli (keskin gölge), 1 tam kapalı gök.</summary>
        public static float Golgesiz { get; private set; }
        /// <summary>Gündüz farların yanma gereği (yağmur, sis, kar, fırtına).</summary>
        public static float Far { get; private set; }
        /// <summary>Gündüz karanlığı: sokak lambaları ve pencereler (Night01 gibi 0-1 okunur).</summary>
        public static float Karanlik { get; private set; }
        /// <summary>Sileceklerin çalışması.</summary>
        public static float Silecek { get; private set; }
        /// <summary>Çakan şimşek sayısı: değişince yeni şimşek (ses, model).</summary>
        public static int SimsekSayisi { get; private set; }
        /// <summary>Son şimşeğin kamera odağına uzaklığı (kare): gök gürültüsünün gecikmesi.</summary>
        public static float SimsekUzaklik { get; private set; }
        /// <summary>Görüntü saati (sn): duraklayınca durur, oyun hızıyla yumuşakça hızlanır.</summary>
        public static float Zaman { get; private set; }
        /// <summary>Bulut katmanının kayması (metre, dünya XY). Yerdeki bulut gölgesi bununla kayar.</summary>
        public static Vector2 BulutKayma { get; private set; }
        public static Color UfukRengi { get; private set; } = new Color(0.80f, 0.82f, 0.82f);
        public static Color SisRengi { get; private set; } = new Color(0.80f, 0.82f, 0.86f);
        /// <summary>Bulut modelleri kendi gölgesini basıyorsa true: yerdeki gürültü lekesi (HH_BulutGolge) çizilmez, iki gölge üst üste binmez.</summary>
        public static bool BulutGolgesiModelden;
        /// <summary>Günün ve havanın ekran çarpanı (sRGB, ~0,65-1,1).</summary>
        public static Color IsikTonu { get; private set; } = Color.white;

        // ---------------------------------------------------------------- iç durum

        static float sonDk = -1f, firtinaBas = -1f, yagmurSon = -1f, mevsimZaman;
        static float sonParlama, sisYumusak;
        static bool yagdi;
        static readonly float[] mevsim = { 0f, 1f, 0f, 0f, 0f };
        static System.Random zar = new System.Random(5);

        // Deneme menüsü (Editor/HedefHavaDeneme.cs): −1 kapalı, 0-1 zorla. Kayda girmez.
        public static float DeneSiddet = -1f, DeneSis = -1f, DeneDolu = -1f, DeneKiragi = -1f, DeneGokkusagi = -1f, DeneBirikinti = -1f;

        static readonly int SuId = Shader.PropertyToID("_HH_Su"), KarId = Shader.PropertyToID("_HH_Kar"), HavaId = Shader.PropertyToID("_HH_Hava"),
            ZamanId = Shader.PropertyToID("_HH_Zaman"), RuzgarId = Shader.PropertyToID("_HH_Ruzgar"), GokId = Shader.PropertyToID("_HH_Gok"),
            UfukId = Shader.PropertyToID("_HH_Ufuk"), SisId = Shader.PropertyToID("_HH_Sis"), TonId = Shader.PropertyToID("_HH_Ton"), GeceId = Shader.PropertyToID("_HH_Gece"),
            BulutId = Shader.PropertyToID("_HH_Bulut"), SimsekId = Shader.PropertyToID("_HH_Simsek"), YaprakId = Shader.PropertyToID("_HH_Yaprak");

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            Acik = false;
            BulutGolgesiModelden = false;
            sonDk = -1f;
            DeneSiddet = DeneSis = DeneDolu = DeneKiragi = DeneGokkusagi = DeneBirikinti = -1f;
            Zaman = 0f;
            BulutKayma = Vector2.zero;
            SimsekSayisi = 0;
            zar = new System.Random(5);
            Temizle();
            Shader.SetGlobalVector(YaprakId, Vector4.zero);     // w = 0: gölgelendirici hava izi çizmez
            Shader.SetGlobalVector(KamId, Vector4.zero);
            Shader.SetGlobalVector(GeceId, Vector4.zero);
        }

        /// <summary>Birikenleri sıfırlar (yeni oyun, başka kayıt, saat geri gitti).</summary>
        static void Temizle()
        {
            Yagmur = Cisenti = Kar = Tipi = Dolu = Sis = Firtina = Ruzgar = Sicak = Soguk = Kiragi = Bulut = KoyuBulut = Islaklik = Erime = 0f;
            Gokkusagi = YaprakDokum = CicekYaprak = Simsek = KarOrtusu = Birikinti = Kuruma = Buz = YerYaprak = YerDolu = Golgesiz = 0f;
            Far = Karanlik = Silecek = 0f;
            firtinaBas = yagmurSon = -1f;
            sonParlama = sisYumusak = 0f;
            yagdi = false;
            mevsimZaman = -99f;
            IsikTonu = Color.white;
        }

        // ---------------------------------------------------------------- yardımcılar

        static float Karma(int n)
        {
            unchecked
            {
                uint h = (uint)n * 374761393u + 668265263u;
                h = (h ^ (h >> 13)) * 1274126177u;
                h ^= h >> 16;
                return (h & 0xFFFFFFu) / 16777216f;
            }
        }

        /// <summary>Yavaş değişen 0-1 gürültü (oyun dakikasından: her yüklemede aynı saat aynı şiddet).</summary>
        static float Yavas(float x, int tohum)
        {
            int i = Mathf.FloorToInt(x);
            float t = x - i;
            t = t * t * (3f - 2f * t);
            return Mathf.Lerp(Karma(i + tohum * 7919), Karma(i + 1 + tohum * 7919), t);
        }

        static float Yum(float a, float b, float x) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, x));

        /// <summary>a'da başlar, b-c arası tam, d'de biter.</summary>
        static float Tepe(float a, float b, float c, float d, float x) => Mathf.Min(Yum(a, b, x), 1f - Yum(c, d, x));

        static Color Carp(Color a, Color b) => new Color(a.r * b.r, a.g * b.g, a.b * b.b, 1f);

        // ---------------------------------------------------------------- her kare (WeatherFx.Update çağırır)

        /// <summary>
        /// yagmur … sicak: WeatherFx'in yumuşak yoğunlukları; ortu: kar örtüsü (0-0,55), islak: yer ıslaklığı (0-1), parlama: şimşek,
        /// dt: gerçek kare süresi, dk: bu karede geçen oyun dakikası (duraklamada 0).
        /// </summary>
        public static void Guncelle(float yagmur, float kar, float ruzgar, float gunes, float bulut, float soguk, float firtina, float sicak,
                                    float ortu, float islak, float parlama, float dt, float dk, bool durdu)
        {
            bool acik = HedefSehir.Acik;
            if (!acik)
            {
                if (Acik) { Acik = false; Temizle(); Yaz(); }
                return;
            }
            Acik = true;
            Duraklat = durdu;
            var saat = GameClock.I;
            Hiz = saat != null ? Mathf.Clamp(Mathf.Sqrt(Mathf.Max(1f, saat.SpeedMultiplier)), 1f, 3f) : 1f;
            float simdi = saat != null ? saat.TotalMinutes : 0f;
            if (sonDk >= 0f && (simdi < sonDk - 1f || simdi > sonDk + 600f)) Temizle();
            sonDk = simdi;
            float gdt = durdu ? 0f : Mathf.Min(dt, 0.1f) * Hiz;
            Zaman += gdt;

            if (!WeatherFx.Enabled)
            {
                Temizle();
                Bulut = 0.12f;
                IsikHesapla(1f, 0f, 0f, 0f, 0f, 0f, 0f);
                Yaz();
                return;
            }

            float h = DayNight.Enabled ? DayNight.HourF : 14f;
            float gunduz = DayNight.Daylight01;
            if (Time.unscaledTime - mevsimZaman > 1f)
            {
                mevsimZaman = Time.unscaledTime;
                var w = KirDurum.Agirliklar();
                for (int i = 0; i < 5; i++) mevsim[i] = w[i];
            }

            // ---- yağış: aynı türün içinde yavaş değişen şiddet
            float sy = DeneSiddet >= 0f ? DeneSiddet : Yum(0.34f, 0.66f, Yavas(simdi / 80f, 1));
            float sk = DeneSiddet >= 0f ? DeneSiddet : Yum(0.30f, 0.70f, Yavas(simdi / 95f, 2));
            float yag = Mathf.Clamp01(yagmur / 0.6f);
            Firtina = firtina;
            Yagmur = Mathf.Lerp(yag * Mathf.Lerp(0.20f, 0.85f, sy), yagmur, firtina);
            Cisenti = yag * (1f - firtina) * (1f - Yum(0.25f, 0.60f, sy));
            Kar = kar * Mathf.Lerp(0.30f, 1f, sk);
            Tipi = kar * Yum(0.60f, 0.90f, sk);
            Soguk = soguk;
            Sicak = sicak * gunduz;

            // ---- rüzgâr: WeatherFx esintisi; tipi ve sağanak sertleştirir, yönü ağır ağır döner
            Ruzgar = Mathf.Clamp01(Mathf.Max(ruzgar, Tipi * (0.62f + 0.25f * Yavas(Zaman * 0.35f, 3))));
            float a = 0.35f + (Yavas(simdi / 210f, 4) - 0.5f) * 0.7f;
            RuzgarYon = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            BulutKayma += RuzgarYon * ((1.6f + Ruzgar * 7f) * gdt);

            // ---- bulut
            Bulut = Mathf.Clamp01(gunes * 0.18f * (1f - sicak * 0.6f) + bulut * 0.75f + yagmur * 0.35f + firtina * 0.25f + kar * 0.25f);
            KoyuBulut = Mathf.Clamp01(Yagmur * 0.55f + firtina * 0.55f + kar * 0.20f);
            Golgesiz = Mathf.Clamp01(bulut * 0.92f + yagmur * 0.2f + firtina * 0.1f - kar * 0.08f);     // karda yumuşak ama görünen gölge: beyaz yüzey düz kalmasın
            // soğuk havada (bulut 0,4) güneş süzülür: gölge yumuşar ama kaybolmaz

            // ---- dolu: fırtınanın içinde bir kez, kısa
            if (firtina > 0.6f) { if (firtinaBas < 0f) firtinaBas = simdi; }
            else if (firtina < 0.2f) firtinaBas = -1f;
            Dolu = 0f;
            if (firtinaBas >= 0f)
            {
                float bas = firtinaBas + 22f + Karma((int)(firtinaBas / 60f)) * 50f;
                Dolu = firtina * Tepe(bas, bas + 4f, bas + 15f, bas + 20f, simdi);
            }
            if (DeneDolu >= 0f) Dolu = DeneDolu;
            YerDolu = Mathf.MoveTowards(YerDolu, Dolu > 0.2f ? 1f : 0f, dk / (Dolu > 0.2f ? 10f : 35f));

            // ---- ıslaklık, birikinti, kuruma
            float ortu01 = Mathf.Clamp01(ortu / 0.5f);
            KarOrtusu = ortu01;
            bool eriyor = kar < 0.1f && ortu01 > 0.01f;
            float isinma = eriyor ? Mathf.Max(Mathf.Clamp01(yagmur * 1.6f), Mathf.Lerp(0.35f, 1f, gunes * gunduz) * (1f - soguk * 0.6f)) : 0f;
            Erime = Mathf.MoveTowards(Erime, isinma, dk / 25f);
            float erimeSuyu = Erime * Mathf.Clamp01(ortu01 * 2.5f);
            Islaklik = Mathf.Clamp01(Mathf.Max(islak, erimeSuyu * 0.75f));
            float dolus = Mathf.Max(Yagmur, erimeSuyu * 0.45f);
            if (dolus > 0.05f) Birikinti = Mathf.MoveTowards(Birikinti, Mathf.Clamp01(0.35f + dolus * 0.75f), dk * (0.15f + dolus) / 40f);
            else Birikinti = Mathf.MoveTowards(Birikinti, 0f, dk / (gunes > 0.5f && gunduz > 0.5f ? 150f : 330f));
            if (DeneBirikinti >= 0f) { Birikinti = DeneBirikinti; Islaklik = Mathf.Max(Islaklik, DeneBirikinti); }
            Kuruma = Mathf.MoveTowards(Kuruma, dolus < 0.05f && Islaklik > 0.01f ? 1f : 0f, dk / (dolus < 0.05f ? 12f : 4f));

            // ---- kırağı (soğuk gecede tutar, sabah güneşle çözülür) ve kıyı buzu
            float gecelik = h >= 20f || h < 8.5f ? 1f : 0f;
            float kirHedef = gecelik * Mathf.Clamp01(Mathf.Max(soguk * (1f - kar), mevsim[KirDurum.Kis] * gunes * 0.7f)) * (yagmur > 0.1f ? 0f : 1f);
            Kiragi = Mathf.MoveTowards(Kiragi, kirHedef, dk / (kirHedef > Kiragi ? 80f : Mathf.Lerp(130f, 60f, gunes)));
            if (DeneKiragi >= 0f) Kiragi = DeneKiragi;
            Buz = Mathf.MoveTowards(Buz, Mathf.Max(soguk, kar) > 0.5f ? 1f : 0f, dk / (soguk > 0.5f ? 260f : 200f));

            // ---- sis: soğuk ya da yağmur sonrası sabah, sonbahar ve kışın bazı sabahlar; yağışın pusu ayrıca
            float sabah = Tepe(3.5f, 5.5f, 7.6f, 10f, h);
            int gun = Mathf.FloorToInt(simdi / 1440f);
            float gunluk = Karma(gun + 131) < 0.30f ? 0.65f * Mathf.Clamp01(mevsim[KirDurum.Sonbahar] + mevsim[KirDurum.Kis]) : 0f;
            float yagSonu = Islaklik > 0.2f && Yagmur < 0.1f ? 0.8f : 0f;
            float sisHedef = sabah * Mathf.Max(soguk * 0.7f, Mathf.Max(yagSonu, gunluk)) * (1f - Mathf.Clamp01(Ruzgar * 1.1f - 0.3f)) * (1f - kar * 0.6f);
            sisYumusak = Mathf.MoveTowards(sisYumusak, sisHedef, dk / 30f);
            Sis = Mathf.Clamp01(Mathf.Max(sisYumusak, Yagmur * 0.20f + Cisenti * 0.12f + Kar * 0.18f + Tipi * 0.30f));
            if (DeneSis >= 0f) Sis = DeneSis;

            // ---- gökkuşağı: gündüz yağmur bittikten sonra
            if (Yagmur > 0.12f) { yagdi = true; yagmurSon = simdi; }
            float gecen = simdi - yagmurSon;
            Gokkusagi = yagdi ? Tepe(2f, 12f, 40f, 70f, gecen) * Yum(0.5f, 0.9f, gunduz) * Mathf.Lerp(0.35f, 1f, gunes) * (1f - Mathf.Clamp01(Yagmur * 6f)) : 0f;
            if (yagdi && gecen > 75f) yagdi = false;
            if (DeneGokkusagi >= 0f) Gokkusagi = DeneGokkusagi;

            // ---- yaprak
            float son = mevsim[KirDurum.Sonbahar];
            YaprakDokum = son * Mathf.Lerp(0.25f, 1f, Ruzgar) * (1f - kar);
            CicekYaprak = mevsim[KirDurum.Taze] * Mathf.Lerp(0.25f, 0.9f, Ruzgar) * (1f - Yagmur * 0.7f);
            YerYaprak = Mathf.Clamp01(son * 1.15f + mevsim[KirDurum.Kis] * 0.25f);

            // ---- şimşek
            Simsek = Mathf.Clamp01(parlama / 0.75f);
            if (Simsek > sonParlama + 0.25f) YeniSimsek();
            sonParlama = Simsek;

            // ---- şehrin tepkisi
            Far = Mathf.Clamp01(Mathf.Max(Mathf.Max(Yagmur * 1.5f, firtina), Mathf.Max(Kar * 1.6f, (Sis - 0.12f) * 1.8f)));
            float karanlik = Mathf.Max(Mathf.Max(firtina * 0.75f, (Yagmur - 0.45f) * 0.8f), Mathf.Max(Tipi * 0.55f, (sisYumusak - 0.3f) * 0.7f));
            Karanlik = Mathf.Clamp01(karanlik);
            Silecek = Mathf.Clamp01(Mathf.Max(Yagmur * 1.2f, Kar * 0.9f));

            float karli = Mathf.Clamp01(kar), yagisli = Mathf.Clamp01(yag * (1f - firtina));
            IsikHesapla(gunes * (1f - sicak), sicak, bulut * (1f - Mathf.Max(yagisli, Mathf.Max(firtina, Mathf.Max(karli, soguk)))),
                        yagisli * Mathf.Lerp(0.6f, 1f, sy), firtina, soguk * (1f - karli), karli);
            Yaz();
        }

        static void YeniSimsek()
        {
            SimsekSayisi++;
            var cam = Camera.main;
            var odak = new Vector2(CityMap.Width * 0.5f, CityMap.Height * 0.5f);
            float r = 12f;
            if (cam != null && MapCamera.I != null && MapCamera.I.GroundPoint(cam, new Vector2(Screen.width * 0.5f, Screen.height * 0.5f), out var o))
            {
                odak = o;
                if (MapCamera.I.GroundPoint(cam, new Vector2(Screen.width, Screen.height), out var k)) r = Mathf.Clamp(Vector2.Distance(o, k), 4f, 60f);
            }
            float a = (float)zar.NextDouble() * Mathf.PI * 2f, u = Mathf.Sqrt((float)zar.NextDouble()) * r * 0.75f;
            var p = odak + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * u;
            SimsekYeri = new Vector3(p.x, p.y, -HedefSehir.Yukseklik(p.x, p.y));
            SimsekUzaklik = u + r * 0.4f;
        }

        // ---------------------------------------------------------------- ışık ve gök (hava × günün bölümü)

        // Sütunlar: şafak, gündüz, akşam, gece. Değerler ekran çarpanı (sRGB); gecenin asıl karanlığı _GT_Gece'de.
        static readonly Color[,] Ton =
        {
            { R(1.03f, 0.95f, 0.93f), R(1.00f, 1.005f, 1.03f), R(1.07f, 0.95f, 0.84f), R(1.00f, 1.00f, 1.00f) },   // güneşli
            { R(1.05f, 0.97f, 0.90f), R(1.06f, 1.02f, 0.89f), R(1.09f, 0.94f, 0.79f), R(1.02f, 0.98f, 0.96f) },   // sıcak
            { R(0.93f, 0.92f, 0.96f), R(0.95f, 0.96f, 0.99f), R(0.95f, 0.90f, 0.93f), R(0.96f, 0.96f, 0.98f) },   // bulutlu
            { R(0.80f, 0.83f, 0.91f), R(0.82f, 0.86f, 0.93f), R(0.82f, 0.79f, 0.87f), R(0.93f, 0.93f, 0.97f) },   // yağmur
            { R(0.64f, 0.68f, 0.80f), R(0.66f, 0.71f, 0.82f), R(0.66f, 0.64f, 0.77f), R(0.86f, 0.86f, 0.92f) },   // fırtına
            { R(0.93f, 0.96f, 1.07f), R(0.95f, 0.99f, 1.07f), R(1.00f, 0.93f, 0.98f), R(0.98f, 0.99f, 1.03f) },   // soğuk
            { R(0.91f, 0.94f, 1.03f), R(0.93f, 0.96f, 1.02f), R(0.95f, 0.91f, 0.99f), R(1.06f, 1.06f, 1.08f) },   // karlı
        };
        static readonly Color[] GokAcik = { R(0.74f, 0.68f, 0.78f), R(0.55f, 0.73f, 0.88f), R(0.78f, 0.58f, 0.62f), R(0.22f, 0.21f, 0.38f) };
        static readonly Color[] GokKapali = { R(0.66f, 0.65f, 0.71f), R(0.70f, 0.74f, 0.79f), R(0.62f, 0.55f, 0.62f), R(0.22f, 0.21f, 0.35f) };
        static readonly Color[] UfukAcik = { R(0.98f, 0.80f, 0.70f), R(0.86f, 0.90f, 0.90f), R(1.00f, 0.74f, 0.52f), R(0.30f, 0.29f, 0.46f) };
        static readonly Color[] UfukKapali = { R(0.78f, 0.75f, 0.77f), R(0.82f, 0.84f, 0.86f), R(0.76f, 0.66f, 0.68f), R(0.29f, 0.28f, 0.42f) };
        static readonly Color[] BulutIsik = { R(1.00f, 0.87f, 0.82f), R(1.00f, 0.985f, 0.95f), R(1.00f, 0.82f, 0.69f), R(0.36f, 0.40f, 0.58f) };

        static Color R(float r, float g, float b) => new Color(r, g, b, 1f);

        static void IsikHesapla(float gunesli, float sicak, float bulutlu, float yagmurlu, float firtinali, float soguk, float karli)
        {
            float gece = DayNight.Enabled ? DayNight.Night01 : 0f;
            float safak = DayNight.Enabled ? DayNight.Dawn01 * (1f - gece * 0.6f) : 0f, aksam = DayNight.Enabled ? DayNight.Dusk01 * (1f - gece) : 0f;
            float gun = Mathf.Max(0f, 1f - gece - safak - aksam);
            float z = gece + safak + aksam + gun;
            var zv = new Vector4(safak, gun, aksam, gece) / Mathf.Max(z, 1e-3f);

            // geçişte toplam 1'den az olabilir: kalan bulutlu sayılır
            float top = gunesli + sicak + bulutlu + yagmurlu + firtinali + soguk + karli;
            if (top < 1f) { bulutlu += 1f - top; top = 1f; }
            Color c = Color.black;
            for (int s = 0; s < 4; s++)
            {
                if (zv[s] <= 0f) continue;
                c += (Ton[0, s] * gunesli + Ton[1, s] * sicak + Ton[2, s] * bulutlu + Ton[3, s] * yagmurlu + Ton[4, s] * firtinali + Ton[5, s] * soguk
                      + Ton[6, s] * karli) * (zv[s] / top);
            }
            c.a = 1f;
            IsikTonu = c;

            float kapali = Mathf.Clamp01((Bulut - 0.2f) / 0.6f);
            Color gokA = Karis(GokAcik, zv), gokK = Karis(GokKapali, zv), ufA = Karis(UfukAcik, zv), ufK = Karis(UfukKapali, zv), bl = Karis(BulutIsik, zv);
            var koyu = Color.Lerp(Color.white, new Color(0.60f, 0.64f, 0.72f), KoyuBulut);
            GokRengi = Carp(Color.Lerp(gokA, gokK, kapali), koyu);
            UfukRengi = Carp(Color.Lerp(ufA, ufK, kapali), Color.Lerp(Color.white, koyu, 0.7f));
            BulutAcik = Carp(bl, Color.Lerp(Color.white, new Color(0.56f, 0.60f, 0.68f), KoyuBulut));
            BulutKoyu = Carp(BulutAcik, new Color(0.74f, 0.73f, 0.86f));
            var sis = Color.Lerp(UfukRengi, Color.white, 0.45f * (1f - gece));
            // gece sis karın üstünde koyu perde olmasın: karda yerden yansıyan ışıkla açılır
            sis = Color.Lerp(sis, new Color(0.48f, 0.48f, 0.65f), gece * Mathf.Clamp01(Mathf.Max(karli, KarOrtusu)));
            SisRengi = new Color(sis.r, sis.g, sis.b, 1f);
        }

        static Color Karis(Color[] t, Vector4 w) => t[0] * w.x + t[1] * w.y + t[2] * w.z + t[3] * w.w;

        // ---------------------------------------------------------------- arayüz (saat göstergesi)

        /// <summary>
        /// Havanın arayüzdeki adı: türün o anki görünümü (yağmurda çisenti / sağanak, karda tipi, fırtınada dolu, açık havada sis).
        /// Simge ve oyuna etki türün kendisinden gelir (WeatherSystem.Current). Hedef şehir kapalıysa türün adı.
        /// </summary>
        public static string Ad(WeatherSystem ws)
        {
            if (ws == null) return "";
            if (!Acik || !WeatherFx.Enabled) return ws.Name;
            switch (ws.Current)
            {
                case WeatherKind.Yagmurlu: return Cisenti > 0.55f ? Dil.L("Çisenti") : Yagmur > 0.62f ? Dil.L("Sağanak") : ws.Name;
                case WeatherKind.Karli: return Tipi > 0.5f ? Dil.L("Tipi") : ws.Name;
                case WeatherKind.Firtina: return Dolu > 0.4f ? Dil.L("Dolu") : ws.Name;
                default: return Sis > 0.45f ? Dil.L("Sisli") : ws.Name;
            }
        }

        /// <summary>Simgenin rengi, görünen havaya göre: sağanakta ve siste donuklaşır (türün rengi verilir).</summary>
        public static Color ArayuzRengi(Color tur)
        {
            if (!Acik) return tur;
            var c = Color.Lerp(tur, new Color(0.45f, 0.60f, 0.90f, tur.a), Mathf.Clamp01(Yagmur - 0.5f) * (1f - Firtina));
            return Color.Lerp(c, new Color(0.78f, 0.80f, 0.86f, tur.a), Mathf.Clamp01((sisYumusak - 0.3f) * 1.4f) * 0.7f);
        }

        // ---------------------------------------------------------------- kamera (HedefCizgi'nin ekran geçişi)

        static readonly int KamId = Shader.PropertyToID("_HH_Kam"), Isin0Id = Shader.PropertyToID("_HH_Isin0"), IsinXId = Shader.PropertyToID("_HH_IsinX"),
            IsinYId = Shader.PropertyToID("_HH_IsinY"), HuzmeId = Shader.PropertyToID("_HH_Huzme");

        /// <summary>Şehir kamerasının ışınları ve güneş hüzmesinin ekrandaki yönü (GarajStil, kamera çizilmeden hemen önce).</summary>
        public static void KameraYaz(Camera cam)
        {
            if (!Acik || cam == null) { Shader.SetGlobalVector(KamId, Vector4.zero); return; }
            var t = cam.transform;
            // 1 birim göz derinliğindeki köşeler; ortografikte ışınlar paralel
            Vector3 k0 = cam.ViewportToWorldPoint(new Vector3(0f, 0f, 1f)), kx = cam.ViewportToWorldPoint(new Vector3(1f, 0f, 1f)), ky = cam.ViewportToWorldPoint(new Vector3(0f, 1f, 1f));
            var kok = cam.orthographic ? k0 - t.forward : t.position;
            float odak = 10f;
            if (t.forward.z > 0.05f) odak = Mathf.Max(1f, -t.position.z / t.forward.z);        // yere (z = 0) bakış uzaklığı
            Shader.SetGlobalVector(KamId, new Vector4(kok.x, kok.y, kok.z, odak * 14f));
            Shader.SetGlobalVector(Isin0Id, k0 - kok);
            Shader.SetGlobalVector(IsinXId, kx - k0);
            Shader.SetGlobalVector(IsinYId, ky - k0);

            // hüzme: açık havada, güneş alçakken belirgin
            var gunes = RenderSettings.sun;
            float guc = 0f;
            Vector2 yon = Vector2.up;
            if (gunes != null && WeatherFx.Enabled)
            {
                var g = -gunes.transform.forward;
                yon = new Vector2(Vector3.Dot(g, t.right), Vector3.Dot(g, t.up)).normalized;
                float alcak = 1f - Mathf.Clamp01((-g.z - 0.20f) / 0.45f);
                guc = (1f - Golgesiz) * DayNight.Daylight01 * Mathf.Lerp(0.030f, 0.105f, alcak) * (1f - Mathf.Clamp01(Yagmur * 3f));
            }
            Shader.SetGlobalVector(HuzmeId, new Vector4(yon.x, yon.y, guc, Zaman * 0.035f));
        }

        // ---------------------------------------------------------------- gölgelendirici değerleri

        /// <summary>Bulut gölgesinin eşiği: göğün kaplanan payından (HS_F'in dağılımı: 0,50 → %50, 0,62 → %20, 0,68 → %10, 0,74 → %4).</summary>
        static float BulutEsik => Mathf.Lerp(0.735f, 0.52f, Mathf.Clamp01(Bulut / 0.6f));

        const float ZamanTuru = 7200f;        // gölgelendiriciye giden saat sarar (uzun oturumda duyarlık kaybolmasın)

        static void Yaz()
        {
            int kalite = GrafikKalitesi.Seviye;
            Shader.SetGlobalVector(SuId, new Vector4(Islaklik, Birikinti, Yagmur, Kuruma));
            Shader.SetGlobalVector(KarId, new Vector4(KarOrtusu, Erime, Kiragi * (1f - KarOrtusu), Buz));
            Shader.SetGlobalVector(HavaId, new Vector4(Ruzgar, YerYaprak * (1f - KarOrtusu), Sis, Golgesiz));
            Shader.SetGlobalVector(ZamanId, new Vector4(Zaman % ZamanTuru, YerDolu, Simsek, kalite));
            Shader.SetGlobalVector(RuzgarId, new Vector4(RuzgarYon.x, RuzgarYon.y, Firtina, Sicak));
            Shader.SetGlobalVector(YaprakId, new Vector4(mevsim[KirDurum.Taze] * (1f - KarOrtusu), Tipi, Kar, Acik && WeatherFx.Enabled ? 1f : 0f));
            // Renkler gölgelendiricide sRGB uzayında kullanılır: SetGlobalVector (Unity rengi doğrusala çevirmesin)
            Shader.SetGlobalVector(GokId, GokRengi);
            Shader.SetGlobalVector(UfukId, UfukRengi);
            Shader.SetGlobalVector(SisId, SisRengi);
            float gece = DayNight.Enabled ? DayNight.Night01 : 0f;
            Shader.SetGlobalVector(TonId, new Vector4(IsikTonu.r, IsikTonu.g, IsikTonu.b, gece));
            Shader.SetGlobalVector(GeceId, Acik ? new Vector4(0.245f, 0.238f, 0.450f, 1f) : Vector4.zero);     // mor-lacivert, az doygun

            // Bulut gölgesi güneşin tersine düşer: gölge noktasından buluta (120 m yukarı) giden kayma
            var gunes = RenderSettings.sun;
            Vector2 kay = Vector2.zero;
            if (gunes != null)
            {
                var g = -gunes.transform.forward;                 // güneşe doğru, −Z yukarı
                float yuk = Mathf.Max(0.25f, -g.z);
                kay = new Vector2(g.x, g.y) / yuk * 120f;
            }
            float guc = Acik && WeatherFx.Enabled && !BulutGolgesiModelden ? (1f - Golgesiz) * DayNight.Daylight01 : 0f;
            Shader.SetGlobalVector(BulutId, new Vector4(kay.x - BulutKayma.x, kay.y - BulutKayma.y, BulutEsik, guc));
            Shader.SetGlobalVector(SimsekId, new Vector4(SimsekYeri.x * 14f, SimsekYeri.y * 14f, -SimsekYeri.z * 14f, Simsek));
        }
    }
}
