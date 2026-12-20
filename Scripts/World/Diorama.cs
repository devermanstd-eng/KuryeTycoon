using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// Minyatür maket (diorama) görünümü: Gorsel3D'nin ekran efektleri profilinin oyun içi kopyasını her karede ayarlar.
    ///  • Tilt-shift: alan derinliği odağı her karede ekranın ortasındaki zemine konur; ekranın üstü (uzak taraf) hafif bulanık,
    ///    ortadaki kurye ve binalar net. Hızlı Gaussian; iki kenarlı Bokeh yalnız DioramaAyari.bokehTiltShift ile (M2 Air'de kare
    ///    hızını yarıya indirdi). Düşük kalitede ve düz haritada kapalı.
    ///  • Saate göre renk: gündüz bal rengi, altın saatte sıcak turuncu, gece derin lacivert gölge + sıcak parlaklar.
    ///    Işıma eşiği gündüz yüksek (güneşli çatı parlamaz), gece düşük (yalnız pencere, vitrin ve lambalar parlar).
    ///  • Ekrana yarı saydam ton bindirmez: eskiden 2D gece/bulut/güneş perdesi haritayı grileştiriyor, güneş parlaması
    ///    ekranın üstüne biniyordu. Bu açıkken DayNight ve WeatherFx tam ekran tonları çizmez (<see cref="RenkAktif"/>).
    ///  • Ağaç salınımı ve far huzmeleri için ortak gölgelendirici değerleri (_KuryeSalinim, _KuryeRuzgarYon), ıslak yol.
    /// Ayarlar DioramaAyari'nda (Resources/Gorsel/Diorama.asset; yoksa koddaki varsayılanlar).
    /// </summary>
    public static class Diorama
    {
        static VolumeProfile profil;
        static DepthOfField dof;
        static ColorAdjustments renk;
        static WhiteBalance beyaz;
        static SplitToning bolunmus;
        static Bloom isima;

        static float sonIslak = -1f, islakZamani;

        static readonly int SalinimId = Shader.PropertyToID("_KuryeSalinim");
        static readonly int RuzgarYonId = Shader.PropertyToID("_KuryeRuzgarYon");
        static readonly int RuzgarId = Shader.PropertyToID("_KuryeRuzgar");

        /// <summary>
        /// Renk derecelendirmesi çalışıyor mu? Açıkken DayNight ve WeatherFx ekrana tam ekran ton (gece perdesi, bulut grisi,
        /// güneş sıcaklığı, güneş parlaması) çizmez: aynı iş ekran efektlerinde, kontrastı ve doygunluğu bozmadan yapılır.
        /// </summary>
        public static bool RenkAktif => profil != null && Gorsel3D.Active && DioramaAyari.Gecerli.renkDerecelendirme;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            profil = null;
            dof = null; renk = null; beyaz = null; bolunmus = null; isima = null;
            sonIslak = -1f;
        }

        /// <summary>Gorsel3D profili her kurduğunda (açılışta, "Atmosferi Güncelle"de): eksik efektleri kopyaya ekler.</summary>
        public static void ProfilHazirla(VolumeProfile p)
        {
            profil = p;
            if (p == null) return;
            dof = Al<DepthOfField>(p);
            renk = Al<ColorAdjustments>(p);
            beyaz = Al<WhiteBalance>(p);
            bolunmus = Al<SplitToning>(p);
            p.TryGet(out isima);          // ışımayı Gorsel3D kurar (kalite ayarı açıp kapatır)
            dof.mode.Override(DepthOfFieldMode.Off);
        }

        static T Al<T>(VolumeProfile p) where T : VolumeComponent
        {
            if (!p.TryGet(out T c)) c = p.Add<T>(true);
            c.active = true;
            return c;
        }

        /// <summary>Gorsel3D.UpdateLighting'den, her karede.</summary>
        public static void Guncelle(Camera cam, float saat, float gece, float bulut)
        {
            var a = DioramaAyari.Gecerli;
            KuresellDegerler(a);
            IslakYol(a);
            if (profil == null) return;
            TiltShift(cam, a);
            if (a.renkDerecelendirme) Renk(a, saat, gece, bulut);
        }

        // ---------------------------------------------------------------- tilt-shift

        /// <summary>Kenardaki derinliğin odak uzaklığına oranı (kamera 38–50° eğik, 30° görüş): üst kenar ~1,3 kat uzak.</summary>
        const float KenarOrani = 0.26f;

        static void TiltShift(Camera cam, DioramaAyari a)
        {
            int mod = GrafikKalitesi.TiltShiftModu;    // 0 kapalı, 1 hızlı (Gaussian), 2 Bokeh (yalnız istenirse)
            var mc = MapCamera.I;
            // Yakınlaşınca tilt-shift söner (u62): yakın planda yüksek bina ekranın büyük kısmını kaplar, çatısı ve arkasındaki
            // bina odak düzleminin ötesine düşüp bulanıklaşıyordu. Zoom 0,62'den sonra azalır, 0,85'te kapalı.
            float yakin = mc != null ? 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.62f, 0.85f, mc.Zoom)) : 1f;
            // u251 (deneme, yeni görünüm): bulanıklık daha uzakta başlar ve daha hafif: ekranın üst yarısındaki binalar
            // fırça filtresiyle birleşince hâlelenip silikleşiyordu
            bool yeni = YeniGorunum.Acik;
            // u315: güç 0,55 → 0,35 (ekranın üst yarısı buğulu duruyordu)
            float yeniBas = yeni ? 1.35f : 1f, yeniGuc = yeni ? 0.35f : 1f;
            if (mod == 0 || a.tiltShiftPiksel <= 0.01f || cam == null || cam.orthographic || mc == null || mc.FlatMode ||
                yakin < 0.03f || !OdakUzakligi(cam, out float P))
            {
                if (dof.mode.value != DepthOfFieldMode.Off) dof.mode.Override(DepthOfFieldMode.Off);
                return;
            }
            if (mod == 2)
            {
                // URP Bokeh: CoC = (1 − P/derinlik) · maxCoC, maxCoC = (A·F)/(P − F), A = odak/diyafram, F = odak/1000 (m).
                // Bulanıklık yarıçapı = CoC · 14 px. Kenarda istenen piksele göre diyafram hesaplanır (odak en uzun: 300 mm).
                const float odak = 300f, F = odak / 1000f;
                float M = a.tiltShiftPiksel * yeniGuc * yakin / 14f / KenarOrani;
                float diyafram = Mathf.Clamp(odak * odak / 1000f / (M * Mathf.Max(0.5f, P - F)), 1f, 32f);
                dof.mode.Override(DepthOfFieldMode.Bokeh);
                dof.focusDistance.Override(P);
                dof.focalLength.Override(odak);
                dof.aperture.Override(diyafram);
                dof.bladeCount.Override(6);
                dof.bladeCurvature.Override(1f);
            }
            else
            {
                // Hızlı: yalnız uzak taraf (ekranın üstü) bulanıklaşır
                dof.mode.Override(DepthOfFieldMode.Gaussian);
                dof.gaussianStart.Override(P * Mathf.Lerp(2.2f, 1.07f, yakin) * yeniBas);
                dof.gaussianEnd.Override(P * Mathf.Lerp(3.5f, 1.5f, yakin) * yeniBas);
                dof.gaussianMaxRadius.Override(Mathf.Max(0.5f, a.hizliBulaniklik * yeniGuc));
                dof.highQualitySampling.Override(false);
            }
        }

        /// <summary>Kameradan ekranın ortasındaki zemin noktasına uzaklık (görüş doğrultusunda).</summary>
        static bool OdakUzakligi(Camera cam, out float P)
        {
            P = 10f;
            var ray = cam.ViewportPointToRay(new Vector3(0.5f, 0.5f, 0f));
            if (ray.direction.z < 1e-4f) return false;            // kamera +Z'ye (yere) bakmıyor
            float t = -ray.origin.z / ray.direction.z;
            if (t <= 0.1f) return false;
            // Şehir tepeli (u58): odak düzlem z = 0'a değil, arazinin kendisine (birkaç adımda yaklaşır)
            if (CityMap.Organik)
                for (int i = 0; i < 4; i++)
                {
                    Vector3 h = ray.origin + ray.direction * t;
                    float t2 = (Arazi.Z(h.x, h.y) - ray.origin.z) / ray.direction.z;
                    if (t2 <= 0.1f) break;
                    t = t2;
                }
            P = t * Vector3.Dot(ray.direction, cam.transform.forward);
            return P > 0.2f;
        }

        // ---------------------------------------------------------------- renk ve ışıma

        static void Renk(DioramaAyari a, float saat, float gece, float bulut)
        {
            float g1 = (saat - a.sabahAltin) / Mathf.Max(0.1f, a.altinGenislik);
            float g2 = (saat - a.aksamAltin) / Mathf.Max(0.1f, a.altinGenislik);
            float altin = Mathf.Max(Mathf.Exp(-g1 * g1), Mathf.Exp(-g2 * g2)) * (1f - gece) * (1f - bulut * 0.6f);
            var t = DioramaAyari.Ton.Lerp(a.gunduz, a.altinSaat, altin);
            t = DioramaAyari.Ton.Lerp(t, a.gece, gece);
            t.sicaklik -= bulut * a.bulutluSerinlik;
            t.isimaGucu *= 1f - 0.4f * bulut * (1f - gece);
            MevsimHavasi(ref t, gece);
            // u251 (deneme, yeni görünüm): gündüz daha kontrastlı (resimdeki gibi net), akşamın turuncusu sınırlı
            // (sıcaklık en çok 12; eskiden altın saatte 24, her şeyi turuncuya boğuyordu)
            if (YeniGorunum.Acik)
            {
                float gun = 1f - gece;
                t.kontrast += 12f * gun;                                            // u315: 6 → 12
                t.sicaklik = Mathf.Min(t.sicaklik, Mathf.Lerp(t.sicaklik, 7f, gun));   // u254: 12 → 7
                // u315: "buğulu, soluk" harita. Gündüz: doygunluk biraz artar; gölgelerin mor bölünmüş tonu yarıdan fazla
                // nötre (gölgeler lavanta tül gibi açılıyordu), denge ortaya; ışıma yalnız gerçekten parlak yerde ve yarı güçte
                // (güneşli açık zemin parlayıp bütün ekrana süt gibi bir perde indiriyordu). Gece olduğu gibi.
                var gri = new Color(0.5f, 0.5f, 0.5f);
                // u324: +6 → −4. Renk zinciri (malzemede karikatür ×1,35, burada gündüz +12, mevsim, yeni görünüm, sonda
                // YeniGorunum.doygunluk) ilkbaharda ortada ×1,38'e, uzakta ×1,49'a varıyordu; hedef ortada ~×1,10, uzakta ~×1,16
                // (ekran ortalaması 0,50 → ~0,40: renkli ama göz yormayan; vurgu renkleri öne çıksın)
                t.doygunluk -= 4f * gun;
                t.golgeTonu = Color.Lerp(t.golgeTonu, gri, 0.6f * gun);
                t.parlakTonu = Color.Lerp(t.parlakTonu, gri, 0.3f * gun);
                t.tonDengesi = Mathf.Lerp(t.tonDengesi, 0f, 0.6f * gun);
                t.isimaGucu *= Mathf.Lerp(1f, 0.5f, gun);
                t.isimaEsigi += 0.2f * gun;
                // u316: uzak görünüm (bütün şehir) hâlâ gri kalıyordu: binalar küçülünce renkleri birbirine karışıp ortalamaya
                // (bej-gri) döner. Uzaklaştıkça doygunluk ve kontrast biraz daha artar (yakında 0, en uzakta +10 / +5).
                var mc = MapCamera.I;
                float uzak = mc != null ? 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.05f, 0.5f, mc.Zoom)) : 0f;
                t.doygunluk += 6f * uzak * gun;   // u324: 10 → 6
                t.kontrast += 5f * uzak * gun;
            }
            // Haritayı grileştiren ayarlara izin yok: doygunluk eksiye, pozlama −0,25'in altına inmez
            t.doygunluk = Mathf.Max(0f, t.doygunluk);
            t.pozlama = Mathf.Max(-0.25f, t.pozlama);

            renk.postExposure.Override(t.pozlama);
            renk.contrast.Override(t.kontrast);
            renk.saturation.Override(t.doygunluk);
            renk.colorFilter.Override(Color.white);       // sıcaklık beyaz ayarından: filtre her şeyi (pencereleri de) boyuyordu
            beyaz.temperature.Override(t.sicaklik);
            beyaz.tint.Override(t.renkKaymasi);
            bolunmus.shadows.Override(t.golgeTonu);
            bolunmus.highlights.Override(t.parlakTonu);
            bolunmus.balance.Override(t.tonDengesi);
            if (isima != null)
            {
                isima.threshold.Override(t.isimaEsigi);
                isima.intensity.Override(t.isimaGucu);
                isima.tint.Override(t.isimaRengi);
                isima.scatter.Override(0.62f);
                isima.clamp.Override(8f);                  // tek parlak piksel (güneş parıltısı) ekranı yakmasın
            }
        }

        /// <summary>
        /// (u77) Mevsimin havası (boyalı tarz): sonbahar sıcak, doygun, gölgeler mor, parlaklar turuncu; kış serin, soluk, gölgeler
        /// mavi; ilkbahar taze ve canlı; yaz olduğu gibi. Ağırlıklar KirDurum'dan (takvim ya da deneme menüsü), gece etkisi azalır.
        /// </summary>
        static void MevsimHavasi(ref DioramaAyari.Ton t, float gece)
        {
            var w = KirDurum.Agirliklar();
            float gun = 1f - gece;
            float son = (w[KirDurum.Sonbahar] + w[KirDurum.Kurak] * 0.35f) * gun;
            float kis = w[KirDurum.Kis] * gun;
            float taze = w[KirDurum.Taze] * gun;
            // u324: ilkbahar +1 / +5 → −3 / +2 (tazelik yeşilden gelsin: beyaz ayarı sarıya kayınca açık renkli duvarların hepsi
            // sarı görünüyordu); kışın doygunluk cezası −12 → −6 (kış "soluk harita"ydı)
            t.sicaklik += son * 3f - kis * 11f - taze * 3f;
            t.doygunluk += son * 3f + taze * 2f - kis * 6f;
            t.kontrast += son * 3f;
            t.golgeTonu = Color.Lerp(t.golgeTonu, new Color(0.40f, 0.34f, 0.62f), son * 0.8f);   // u78: örnek diorama
            t.golgeTonu = Color.Lerp(t.golgeTonu, new Color(0.36f, 0.45f, 0.64f), kis * 0.6f);
            t.parlakTonu = Color.Lerp(t.parlakTonu, new Color(0.60f, 0.54f, 0.46f), son * 0.35f);
            t.parlakTonu = Color.Lerp(t.parlakTonu, new Color(0.52f, 0.54f, 0.58f), kis * 0.5f);
            t.isimaGucu += son * 0.04f;
        }

        // ---------------------------------------------------------------- gölgelendirici değerleri

        static void KuresellDegerler(DioramaAyari a)
        {
            var fx = WeatherFx.I;
            float ruzgar = fx != null && WeatherFx.Enabled ? Mathf.Clamp01(fx.WindAmt + fx.StormAmt * 0.6f) : 0.15f;
            Shader.SetGlobalFloat(SalinimId, Mathf.Lerp(a.salinimSakin, a.salinimFirtina, ruzgar));
            Shader.SetGlobalFloat(RuzgarId, ruzgar);
            Shader.SetGlobalVector(RuzgarYonId, new Vector4(0.94f, 0.34f, 0f, 0f));   // ekranda soldan sağa (yağmur da öyle eğik)
        }

        /// <summary>Islak asfalt: koyulaşır ve parlar (güneş, lamba ve gökyüzü yansır). Saniyede iki kez, değiştiyse.</summary>
        static void IslakYol(DioramaAyari a)
        {
            if (Time.unscaledTime < islakZamani) return;
            islakZamani = Time.unscaledTime + 0.5f;
            float islak = CityMap.I != null ? CityMap.I.Islaklik : 0f;
            if (Mathf.Abs(islak - sonIslak) < 0.01f) return;
            sonIslak = islak;
            OrganikSehir3D.Islat(islak, a.islakParlaklik, a.islakKoyuluk);
        }
    }
}
